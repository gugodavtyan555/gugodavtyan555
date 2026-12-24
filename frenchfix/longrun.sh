#!/bin/bash
# Usage: bash longrun.sh epNN — full long-video audio+render chain: tts → voice clean-up loop (checkvoice must reach "flagged 0" or 4 rounds) → mix (no music) → layout check → render.
set -e; E=$1; cd "$(dirname "$0")"
/opt/cbvenv/bin/python tts.py $E 2>&1 | grep -a total
for n in 0 17 41 73; do
  /opt/asrvenv/bin/python checkvoice.py $E --fix 2>&1 | grep -E "^(TEXT|TAIL|HEAD)|clips" | tee $E/voicecheck.log
  grep -q "flagged 0" $E/voicecheck.log && break
  SEEDOFF=$n /opt/cbvenv/bin/python tts.py $E 2>&1 | grep -a total
done
/opt/asrvenv/bin/python checkvoice.py $E 2>&1 | grep -E "^(TEXT|TAIL|HEAD)|clips" | tee $E/voicecheck.log
python3 mix.py $E | tail -1
node checkl.js $E 2>&1 | tail -1
node render_long.js $E | tail -1
ffprobe -v error -show_entries format=duration -of csv=p=0 $E/final.mp4
