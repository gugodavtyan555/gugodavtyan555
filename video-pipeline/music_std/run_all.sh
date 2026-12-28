#!/bin/bash
# run_all.sh — remix delivered Shorts with the channel track. Needs /home/user/sep/out/voc/<v>/vocals.wav (demucs htdemucs_ft vocals model 04573f0d).
set -e
T=/mnt/project-files/gta-gid/music/channel_track_hooptie.mp3
for v in "$@"; do
  D=/mnt/project-files/gta-gid/$v; SRC=$D/gta6_${v}_short.mp4; OLD=$D/gta6_${v}_short_oldmusic.mp4
  [ -f "$OLD" ] || cp "$SRC" "$OLD"
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OLD")
  python3 -I /home/user/tools/mix.py /home/user/sep/out/voc/$v/vocals.wav $T 15.07 $DUR /home/user/sep/mixed/$v.wav
  /home/user/tools/finalize.sh /home/user/sep/mixed/$v.wav "$OLD" /home/user/sep/new_$v.mp4
  a=$(ffmpeg -v error -i "$OLD" -map 0:v -c copy -f streamhash -hash md5 -); b=$(ffmpeg -v error -i /home/user/sep/new_$v.mp4 -map 0:v -c copy -f streamhash -hash md5 -)
  [ "$a" == "$b" ] || { echo "VIDEO MISMATCH $v"; exit 1; }
  cp /home/user/sep/new_$v.mp4 "$SRC"
  echo "$v done: $(ffmpeg -i "$SRC" -af ebur128 -f null - 2>&1 | grep -E '^ +I: ' | tail -1)"
done
