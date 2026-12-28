#!/bin/bash
# finalize.sh MIX.wav SRC.mp4 OUT.mp4 — 2-pass loudnorm -14 LUFS / TP -1.5, copy video stream untouched
set -e
J=$(ffmpeg -hide_banner -i "$1" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$2" -i "$1" -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000,apad" -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$3"
