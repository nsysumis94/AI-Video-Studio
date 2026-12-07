"""Build a versioned episode from a Codex-authored plan and subscription assets."""

import argparse
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw

from diagram import validate_diagram

HERE = Path(__file__).resolve().parent
STYLE = "Native Taipei Taiwanese Mandarin, zh-TW. 台灣科技節目主持人，像坐在朋友旁邊分享自己的經驗。自然連音，避免兒化和廣告腔，問句稍停，重點詞輕輕強調。只念台詞。"


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def load(path):
    return json.loads(path.read_text())


def probe(path):
    return json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                path,
            ]
        )
    )


def validate(plan):
    if not plan["topic"] or not plan["sources"] or not plan["scenes"]:
        raise ValueError("請提供主題、背景來源與分鏡")
    if plan["scenes"][0]["layout"] != "hero":
        raise ValueError("第一幕請用 hero")
    captions = []
    spoken = []
    for i, board in enumerate(plan["scenes"]):
        layout = board["layout"]
        if board.get("transition", "auto") not in ("auto", "fade", "wipe", "cut"):
            raise ValueError("未知轉場")
        if "accent" in board:
            ImageColor.getrgb(board["accent"])
        solid = layout == "diagram" and "background" in board
        if solid and "image" in board:
            raise ValueError("diagram 請選擇 background 或 image")
        name = board.get("image", "")
        if not solid and (
            not re.fullmatch("[a-z][a-z0-9_-]*", name) or name not in plan["images"]
        ):
            raise ValueError("背景名稱錯誤 " + name)
        lines = board["lines"]
        if not lines and (i == 0 or i != len(plan["scenes"]) - 1 or layout != "hero"):
            raise ValueError("只允許最後一張結語無旁白")
        if not board["title"] or any(
            not line.strip() or "\n" in line for line in lines
        ):
            raise ValueError("請檢查標題與字幕")
        if any(not any(c.isalnum() for c in line) for line in lines):
            raise ValueError("每段字幕至少需要一個文字或數字")
        if layout == "diagram":
            validate_diagram(board)
        elif layout != "hero":
            if layout not in ("flow", "branch", "steps", "compare", "timeline"):
                raise ValueError(layout)
            items = board["items"]
            if not 1 <= len(items) <= 3:
                raise ValueError("每幕一至三個物件")
            indexes = [n for n, _, _ in items]
            if (
                any(type(n) is not int for n in indexes)
                or indexes != sorted(indexes)
                or min(indexes) < 1
                or max(indexes) > len(lines)
            ):
                raise ValueError("動畫觸發行號超出該幕字幕")
        captions.extend(lines)
        if lines:
            spoken.append(board.get("spoken") or "".join(lines))
    return captions, "\n".join(spoken)


def fallback_image(path):
    image = Image.new("RGB", (1920, 1080), "#091929")
    draw = ImageDraw.Draw(image)
    for r in range(90, 1200, 25):
        draw.ellipse((1530 - r, 540 - r, 1530 + r, 540 + r), outline="#155064", width=3)
    image.save(path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("episode", type=Path)
    parser.add_argument(
        "--prepare", action="store_true", help="只匯出配音稿、聲線指示和圖片描述"
    )
    parser.add_argument("--local-voice", action="store_true")
    parser.add_argument("--local-art", action="store_true")
    parser.add_argument(
        "--model", choices=["base", "small"], default="base", help="本機 Whisper 模型"
    )
    parser.add_argument(
        "--voice", default="Meijia", help="macOS say 聲線，搭配 --local-voice"
    )
    parser.add_argument(
        "--rate", type=int, help="macOS say 每分鐘字詞數，搭配 --local-voice"
    )
    parser.add_argument(
        "--preview", action="store_true", help="只輸出分鏡、字幕與時間資料"
    )
    args = parser.parse_args()
    root = args.episode.resolve()
    plan = load(root / "plan.json")
    if not args.local_voice and (args.voice != "Meijia" or args.rate is not None):
        parser.error("--voice 和 --rate 須搭配 --local-voice")
    if args.rate is not None and args.rate <= 0:
        parser.error("--rate 必須大於零")
    captions, spoken = validate(plan)
    (root / "speech.txt").write_text(spoken + "\n")
    (root / "direction.txt").write_text(STYLE + " " + plan.get("direction", "") + "\n")
    save(root / "art-prompts.json", plan["images"])
    save(
        root / "speaker.json",
        {
            "model": plan.get("tts_model", "Gemini 3.8 Flash TTS"),
            "voice": plan.get("voice", "Fola"),
        },
    )
    if args.prepare:
        print(root / "speech.txt")
        return
    builds = root / "builds"
    builds.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=".working-", dir=builds))
    print("工作目錄", work, flush=True)
    save(work / "plan.json", plan)
    for name in ["speech.txt", "direction.txt", "art-prompts.json", "speaker.json"]:
        shutil.copy(root / name, work / name)
    (work / "lines.txt").write_text("\n".join(captions) + "\n")
    boards = []
    first = 0
    fallback = []
    for scene in plan["scenes"]:
        if "image" not in scene:
            boards.append(dict(scene, first=first))
            first += len(scene["lines"])
            continue
        name = scene["image"]
        asset = name + ".png"
        if not (work / asset).exists():
            if (root / asset).is_file():
                with Image.open(root / asset) as img:
                    img.verify()
                shutil.copy(root / asset, work / asset)
            elif args.local_art:
                fallback_image(work / asset)
                fallback.append(asset)
            else:
                raise FileNotFoundError(root / asset)
        boards.append(dict(scene, asset=asset, first=first))
        first += len(scene["lines"])
    raw = root / "narration.wav"
    if args.local_voice:
        raw = work / "local.aiff"
        subprocess.run(
            [
                "say",
                "-v",
                args.voice,
                *(["-r", str(args.rate)] if args.rate else []),
                "-o",
                raw,
                "-f",
                work / "speech.txt",
            ],
            check=True,
        )
        fallback.append("macOS " + args.voice)
    length = float(probe(raw)["format"]["duration"])
    if length <= 0:
        raise ValueError("配音長度異常")
    lead = 0.75
    seconds = plan.get("seconds", max(5, math.ceil(length + lead + 2)))
    if type(seconds) is not int or seconds < 5:
        raise ValueError("片長請用整數秒")
    rate = length / (seconds - lead - 2) if "seconds" in plan else 1.0
    if not 0.90 <= rate <= 1.10:
        raise ValueError(
            f"配音 {length:.2f} 秒與目標 {seconds} 秒差距過大，請調整稿長再配音"
        )
    voice = work / "voice.wav"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            raw,
            "-af",
            f"atempo={rate:.8f}" if rate != 1 else "anull",
            "-ar",
            "24000",
            "-ac",
            "1",
            voice,
        ],
        check=True,
    )
    actual = float(probe(voice)["format"]["duration"])
    key = hashlib.sha256(voice.read_bytes()).hexdigest()
    story = dict(
        renderer="sequence",
        series=plan.get("series", "一分鐘看懂"),
        lead=lead,
        seconds=seconds,
        boards=boards,
        cover_time=0.65,
    )
    save(work / "story.json", story)
    override = root / "timings.json"
    if override.exists():
        edits = load(override)
        if edits["audio"] != key or edits["lines"] != captions:
            raise ValueError("校時檔與配音或字幕版本不符，請移開舊 timings.json")
        story["starts"] = edits["starts"]
        save(work / "story.json", story)
    else:
        cache = root / (key + "-" + args.model + ".json")
        if not cache.exists():
            subprocess.run(
                [
                    "whisper",
                    voice,
                    "--language",
                    "zh",
                    "--model",
                    args.model,
                    "--word_timestamps",
                    "True",
                    "--output_format",
                    "json",
                    "--output_dir",
                    work,
                    "--fp16",
                    "False",
                    "--initial_prompt",
                    "繁體中文。" + plan["topic"],
                ],
                check=True,
            )
            (work / "voice.json").replace(cache)
        subprocess.run(
            [sys.executable, HERE / "align.py", work, "--asr", cache, "--apply"],
            check=True,
        )
        story = load(work / "story.json")
    starts = story["starts"]
    if len(starts) != len(captions) or starts[0] < 0 or starts[-1] >= actual:
        raise ValueError("字幕時間超出音檔")
    save(work / "timings.json", dict(audio=key, lines=captions, starts=starts))
    chapters = []
    for i, b in enumerate(boards):
        at = 0 if i == 0 else int(lead + (starts + [actual])[b["first"]])
        title = b["title"]
        if b["layout"] == "hero":
            title += b.get("detail", "")
        chapters.append(f"{at // 60:02}:{at % 60:02} {title}")
    (work / "chapters.txt").write_text("\n".join(chapters) + "\n")
    (work / "sources.txt").write_text("\n".join(plan["sources"]) + "\n")
    command = [sys.executable, HERE / "render.py", work]
    subprocess.run(command + ["--preview"], check=True)
    final = builds / (datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + work.name[-6:])
    if args.preview:
        final = final.with_name("preview-" + final.name)
        work.rename(final)
        print(final / "preview.jpg")
        return
    subprocess.run(command, check=True)
    film = work / "film.mp4"
    streams = probe(film)["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    audio = next(s for s in streams if s["codec_type"] == "audio")
    if (video["width"], video["height"], int(video["nb_frames"])) != (
        1920,
        1080,
        seconds * 30,
    ) or abs(float(audio["duration"]) - seconds) > 0.05:
        raise ValueError("輸出影音規格不符")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", film, "-f", "null", "-"], check=True
    )
    save(
        work / "result.json",
        dict(
            seconds=seconds,
            frames=int(video["nb_frames"]),
            fallback=fallback,
            tempo=rate,
            audio_hash=key,
        ),
    )
    work.rename(final)
    print(final / "film.mp4")


if __name__ == "__main__":
    main()
