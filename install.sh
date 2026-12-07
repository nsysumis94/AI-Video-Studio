#!/bin/sh
set -eu
cd "$(dirname "$0")"
. ./src/tool-path.sh
for tool in ffmpeg ffprobe whisper; do
    command -v "$tool" >/dev/null || { echo "缺少 $tool，請先依 docs/INSTALL.md 安裝"; exit 1; }
done
if [ ! -x .venv/bin/python ]; then
    python_bin=${PYTHON:-python3}
    if [ -z "${PYTHON:-}" ] && command -v brew >/dev/null; then
        brew_python="$(brew --prefix)/bin/python3"
        if [ -x "$brew_python" ]; then python_bin=$brew_python; fi
    fi
    if ! "$python_bin" -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
        echo "需要 Python 3.10 以上，請依 docs/INSTALL.md 安裝或設定 PYTHON" >&2
        exit 1
    fi
    "$python_bin" -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.txt
./studio doctor
