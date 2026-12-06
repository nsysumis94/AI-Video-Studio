"""Project entry point. Resolve code relative to the checkout, user inputs relative to cwd."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def doctor():
    from fonts import font

    print("Python", sys.version.split()[0])
    for name in ("ffmpeg", "ffprobe", "whisper"):
        path = shutil.which(name)
        if not path:
            raise SystemExit(f"缺少 {name}，請見 docs/INSTALL.md")
        print(name, path)
    encoders = subprocess.check_output(
        ["ffmpeg", "-hide_banner", "-encoders"], text=True
    )
    if not all(codec in encoders for codec in ("libx264", " aac ")):
        raise SystemExit("FFmpeg 需要 libx264 與 AAC 編碼器")
    print("繁中字型", font(32).getname())
    print("macOS 本機配音", shutil.which("say") or "請提供 narration.wav")
    print("環境檢查完成。首次對時會下載 Whisper 模型。")


def main():
    if sys.argv[1:2] == ["build"]:
        return subprocess.call([sys.executable, ROOT / "src/produce.py", *sys.argv[2:]])
    parser = argparse.ArgumentParser(description="AI Video Studio")
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("doctor", help="檢查環境")
    commands.add_parser("build", help="製片，完整參數請執行 ./studio build --help")
    init = commands.add_parser("init", help="建立工作目錄與可修改的最小分鏡")
    init.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.cmd == "doctor":
        doctor()
        return 0
    if args.folder.exists():
        parser.error("目錄已存在，請指定新路徑")
    plan = json.loads((ROOT / "examples/plan.json").read_text())
    args.folder.mkdir(parents=True)
    (args.folder / "plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2) + "\n"
    )
    print(args.folder / "plan.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
