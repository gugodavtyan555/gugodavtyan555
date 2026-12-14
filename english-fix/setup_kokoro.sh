#!/bin/bash
# Kokoro TTS (free, local) for English Fix: Python 3.12 venv at /root/kvenv (kokoro pins numpy 1.26 -> no py3.13 wheels).
set -e
[ -x /root/kvenv/bin/python ] && /root/kvenv/bin/python -c "import kokoro" 2>/dev/null && exit 0
command -v uv >/dev/null || pip install -q uv
uv venv -q -p 3.12 /root/kvenv
VIRTUAL_ENV=/root/kvenv uv pip install -q torch kokoro soundfile
