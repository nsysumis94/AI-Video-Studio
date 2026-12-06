#!/bin/sh
set -eu
cd "$(dirname "$0")"
python_bin=${PYTHON:-python3}
"$python_bin" -c 'import sys; assert sys.version_info >= (3, 10), "需要 Python 3.10 以上，建議 3.12"'
for tool in ffmpeg ffprobe whisper; do
    command -v "$tool" >/dev/null || { echo "缺少 $tool，請先依 docs/INSTALL.md 安裝"; exit 1; }
done
if [ ! -x .venv/bin/python ]; then
    "$python_bin" -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.txt
./studio doctor
