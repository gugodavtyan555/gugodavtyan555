"""soft low boom on the hook and the memory and the twist: sfx.py MIX.wav TIMELINE.json OUT.wav"""
import sys, json, numpy as np, soundfile as sf
M, TL, OUT = sys.argv[1:4]; SR = 44100
m, _ = sf.read(M, dtype='float32'); tl = json.load(open(TL)); N = len(m)
def boom():
    n = int(0.6 * SR); t = np.arange(n) / SR; fr = 34 + 70 * np.exp(-t * 12)
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 5.5) * np.minimum(1, t / 0.006)).astype(np.float32)
B = boom() * 0.22 * np.abs(m).max()
for sg in tl['segs']:
    if sg['id'] in ('s00', 's04', 's06', 's09'):
        i = int((sg['t'] - 0.02) * SR); m[i:i + len(B)] += B[:N - i, None]
m /= max(1e-6, np.abs(m).max()) / 0.95; sf.write(OUT, m, SR); print('ok')
