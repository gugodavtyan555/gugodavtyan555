#!/bin/bash
# Usage: bash shortrun.sh epNN — Short chain: tts → mandatory voice clean-up loop (until "flagged 0", max 4 rounds) → mix (no music) → checkd → checktr → render → cover.jpg
set -e; E=$1; cd "$(dirname "$0")"
/opt/cbvenv/bin/python tts.py $E 2>&1 | grep -a total
for n in 0 17 41 73; do
  /opt/asrvenv/bin/python checkvoice.py $E --fix 2>&1 | grep -E "^(TEXT|TAIL|HEAD)|clips" | tee $E/voicecheck.log
  grep -q "flagged 0" $E/voicecheck.log && break
  SEEDOFF=$n /opt/cbvenv/bin/python tts.py $E 2>&1 | grep -a total
done
/opt/asrvenv/bin/python checkvoice.py $E 2>&1 | grep -E "^(TEXT|TAIL|HEAD)|clips" | tee $E/voicecheck.log
python3 mix.py $E | tail -1
node checkd.js $E 2>&1 | tail -2
node checktr.js $E 2>&1 | tail -8
node render.js $E 2>&1 | tail -1
ffmpeg -y -v error -ss 0.05 -i $E/final.mp4 -frames:v 1 $E/cover.jpg
ffprobe -v error -show_entries format=duration -of csv=p=0 $E/final.mp4
