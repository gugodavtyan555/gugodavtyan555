#!/bin/bash
# Usage: bash quizrun.sh qNN — QUIZ Short chain (mkquiz.py first): tts → mandatory voice clean-up loop (until "flagged 0", max 4 rounds) → mix (no music) → checkd → checktr → render → cover.jpg
set -e; E=$1; cd "$(dirname "$0")"
/opt/cbvenv/bin/python tts.py $E 2>&1 | grep -a total
for n in 0 17 41 73; do
  /opt/asrvenv/bin/python checkvoice.py $E --fix 2>&1 | grep -E "^(TEXT|TAIL|HEAD)|clips" | tee $E/voicecheck.log
  grep -q "flagged 0" $E/voicecheck.log && break
  SEEDOFF=$n /opt/cbvenv/bin/python tts.py $E 2>&1 | grep -a total
done
/opt/asrvenv/bin/python checkvoice.py $E 2>&1 | grep -E "^(TEXT|TAIL|HEAD)|clips" | tee $E/voicecheck.log
python3 mixquiz.py $E | tail -1
PAGE=quiz.html node render.js $E 2>&1 | tail -1
ffmpeg -y -v error -ss 0.05 -i $E/final.mp4 -frames:v 1 $E/cover.jpg
ffprobe -v error -show_entries format=duration -of csv=p=0 $E/final.mp4
