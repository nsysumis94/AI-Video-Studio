"""Propose line timings from local Whisper. Keep reviewed timings intact by default."""

import argparse
import difflib
import json
import subprocess
from pathlib import Path

import numpy as np

p = argparse.ArgumentParser()
p.add_argument("project", type=Path)
p.add_argument("--asr", type=Path)
p.add_argument("--apply", action="store_true")
args = p.parse_args()
root = args.project
path = root / "story.json"
story = json.loads(path.read_text())
lines = (root / "lines.txt").read_text().strip().splitlines()
if not args.asr:
    subprocess.run(
        [
            "whisper",
            root / "voice.wav",
            "--language",
            "zh",
            "--model",
            "base",
            "--word_timestamps",
            "True",
            "--output_format",
            "json",
            "--output_dir",
            root,
            "--fp16",
            "False",
        ],
        check=True,
    )


def clean(s):
    return "".join(c.lower() for c in s if c.isalnum())


heard = []
for seg in json.loads((args.asr or root / "voice.json").read_text())["segments"]:
    for w in seg["words"]:
        chars = clean(w["word"])
        for j, c in enumerate(chars):
            heard.append((c, w["start"] + j * (w["end"] - w["start"]) / len(chars)))
parts = list(map(clean, lines))
match = difflib.SequenceMatcher(
    None, "".join(parts), "".join(c for c, t in heard), autojunk=False
)
if match.ratio() < 0.5:
    raise SystemExit("辨識與原稿差異太大，請檢查語言、漏句與音檔。")
pairs = [
    (a + j, heard[b + j][1])
    for a, b, n in match.get_matching_blocks()
    for j in range(n)
]
x, y = zip(*pairs)
starts = np.interp(np.cumsum([0] + list(map(len, parts[:-1]))), x, y).round(3).tolist()
starts[0] = 0
for t, s in zip(starts, lines):
    print(f"{t:7.3f}  {s}")
if any(b <= a for a, b in zip(starts, starts[1:])):
    raise SystemExit("有重疊時間，請手動校正。")
story["starts"] = starts
(path if args.apply else root / "story.suggested.json").write_text(
    json.dumps(story, ensure_ascii=False, indent=2) + "\n"
)
