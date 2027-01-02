"""voice stem from the render timeline: voice_stem.py WORKDIR TIMELINE.json OUT.wav (44.1 kHz stereo)"""
import sys, json, numpy as np, soundfile as sf
WD, TL, OUT = sys.argv[1:4]; SR = 44100
tl = json.load(open(TL)); N = int(tl['total'] * SR); v = np.zeros(N, np.float32)
for sg in tl['segs']:
    w, sr = sf.read(f"{WD}/tts/{sg['id']}.wav", dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != SR: w = np.interp(np.linspace(0, len(w) - 1, int(len(w) * SR / sr)), np.arange(len(w)), w).astype(np.float32)
    i = int(sg['t'] * SR); v[i:i + len(w)] += w[:N - i]
sf.write(OUT, np.stack([v, v], 1), SR); print('ok', N / SR)
