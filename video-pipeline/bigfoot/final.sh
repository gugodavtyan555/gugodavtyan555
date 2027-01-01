#!/bin/bash
# final.sh WORKDIR OUTBASE — audio (voice stem -> Dark Phonk mix -> booms) + 2-pass 4.6 Mbps video + loudnorm -14
set -e; WD=$1; O=$2; H=$(cd "$(dirname "$0")" && pwd); M=/mnt/project-files/gta-gid/music/channel_track_dark_phonk.wav
DUR=$(python3 -c "import json;print(json.load(open('$O.timeline.json'))['total'])")
python3 $H/voice_stem.py $WD $O.timeline.json $O.voice.wav
python3 $H/../music_std/mix.py $O.voice.wav $M -1 $DUR $O.mix0.wav
python3 $H/sfx.py $O.mix0.wav $O.timeline.json $O.mix.wav
cd /tmp && ffmpeg -v error -y -i $O.mp4.video.mp4 -c:v libx264 -b:v 4600k -preset slow -pass 1 -an -f null /dev/null && ffmpeg -v error -y -i $O.mp4.video.mp4 -c:v libx264 -b:v 4600k -preset slow -pass 2 -pix_fmt yuv420p -an $O.v46.mp4
bash $H/../music_std/finalize.sh $O.mix.wav $O.v46.mp4 $O.final.mp4; echo FINAL_OK
