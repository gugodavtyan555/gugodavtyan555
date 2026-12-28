#!/bin/bash
# concat per-shot renders + mix -> final 1080p mp4 (2-pass 5 Mbps, AAC 192k, loudnorm -14 LUFS / -1.5 dBTP)
# usage: final.sh SHOTS_DIR MIX.wav OUT.mp4
set -e
SD=$1; MIX=$2; OUT=$3; T=/tmp/m1final; mkdir -p $T
ls $SD/*.mp4 | sort | sed "s/^/file '/; s/$/'/" > $T/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/list.txt -c copy $T/video.mp4
ffmpeg -v error -y -i $MIX -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 $T/mix48.wav
cd $T
ffmpeg -v error -y -i video.mp4 -c:v libx264 -preset slow -b:v 5M -pass 1 -an -f null /dev/null
ffmpeg -v error -y -i video.mp4 -i mix48.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 5M -maxrate 8M -bufsize 10M -pass 2 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k -shortest $OUT
ffprobe -v error -show_entries format=duration,size -of csv=p=0 $OUT
