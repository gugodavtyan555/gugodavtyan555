#!/bin/sh
# broadcast voice chain: in.wav out.wav
ffmpeg -y -v error -i "$1" -af "aresample=48000,afftdn=nr=10:nf=-48:tn=1,highpass=f=80,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3800:t=q:w=1.3:g=4,equalizer=f=7000:t=q:w=1:g=1.5,deesser=i=0.45:m=0.5:f=0.5,agate=threshold=0.012:ratio=3:attack=3:release=180,acompressor=threshold=-22dB:ratio=3.5:attack=4:release=90:makeup=5,alimiter=limit=0.89:level=false,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.08,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.12,areverse" -ar 44100 "$2"
