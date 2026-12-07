"""Render a prepared sequence and its subtitles."""

import json
import math
import subprocess as sp
import sys
from pathlib import Path

from PIL import Image

from fonts import font
from sequence import make_renderer

P = Path(sys.argv[1])
S = json.loads((P / "story.json").read_text())
lines = (P / "lines.txt").read_text().strip().splitlines()
lead = S["lead"]
D = S["seconds"]
fps = 30
audio = P / "voice.wav"
length = float(
    sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            audio,
        ]
    )
)
times = [lead + x for x in S["starts"]] + [lead + length]
if (
    len(times) != len(lines) + 1
    or any(b <= a for a, b in zip(times, times[1:]))
    or times[-1] > D
):
    raise ValueError("請檢查字幕數量、時間順序及片長")


def stamp(t):
    m = round(t * 1000)
    return f"{m // 3600000:02}:{m // 60000 % 60:02}:{m // 1000 % 60:02},{m % 1000:03}"


sub = "".join(
    f"{i + 1}\n{stamp(times[i])} --> {stamp(times[i + 1])}\n{s}\n\n"
    for i, s in enumerate(lines)
)
(P / "captions.srt").write_text(sub)
(P / "captions.vtt").write_text(
    "WEBVTT\n\n"
    + "\n".join(s.replace(",", ".") if "-->" in s else s for s in sub.splitlines())
    + "\n"
)
frame = make_renderer(P, S, times, lines, font)
cover = frame(S["cover_time"], cover=True)
cover.save(P / "cover.jpg", quality=95)
if "--preview" in sys.argv:
    sheet = Image.new("RGB", (960, 270 * math.ceil(len(S["boards"]) / 2)))
    for j, r in enumerate(S["boards"]):
        end = times[S["boards"][j + 1]["first"]] if j + 1 < len(S["boards"]) else D
        sheet.paste(
            frame(max(0, end - 0.05)).resize((480, 270)),
            (480 * (j % 2), 270 * (j // 2)),
        )
    sheet.save(P / "preview.jpg", quality=92)
    # Sample both movement and settled state. Paginate to bound memory for long scripts.
    for scene_number, board in enumerate(S["boards"], 1):
        if board["layout"] != "diagram":
            continue
        first = board["first"]
        count = len(board["lines"])
        for offset in range(0, count, 5):
            rows = min(5, count - offset)
            strip = Image.new("RGB", (960, 270 * rows))
            for row in range(rows):
                i = first + offset + row
                for col, fraction in enumerate((0.35, 0.9)):
                    at = times[i] + fraction * (times[i + 1] - times[i])
                    strip.paste(frame(at).resize((480, 270)), (480 * col, 270 * row))
            strip.save(
                P / f"motion-{scene_number:02}-{offset // 5 + 1:02}.jpg", quality=91
            )
    sys.exit()
cmd = [
    "ffmpeg",
    "-loglevel",
    "error",
    "-y",
    "-f",
    "rawvideo",
    "-pixel_format",
    "rgb24",
    "-video_size",
    "1920x1080",
    "-framerate",
    str(fps),
    "-i",
    "pipe:0",
    "-i",
    audio,
    "-af",
    f"loudnorm=I=-16:TP=-1.5:LRA=8,aresample=48000,adelay={round(lead * 1000)}:all=1,apad",
    "-t",
    str(D),
    "-c:v",
    "libx264",
    "-preset",
    "veryfast",
    "-crf",
    "17",
    "-pix_fmt",
    "yuv420p",
    "-c:a",
    "aac",
    "-b:a",
    "160k",
    "-movflags",
    "+faststart",
    P / "film.mp4",
]
with sp.Popen(cmd, stdin=sp.PIPE) as enc:
    for j in range(round(D * fps)):
        enc.stdin.write(frame(j / fps).tobytes())
if enc.returncode:
    raise SystemExit(enc.returncode)
