"""Money Short: mix voice + own synth music (ducked) + soft SFX. usage: audio.py WORKDIR TIMELINE.json MUSIC.wav OUT.wav"""
import sys, json, numpy as np, soundfile as sf
WD, TL, MU, OUT = sys.argv[1:5]; SR = 44100
tl = json.load(open(TL)); N = int(tl['total'] * SR)
def load(p):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != SR: w = np.interp(np.linspace(0, len(w) - 1, int(len(w) * SR / sr)), np.arange(len(w)), w).astype(np.float32)
    return w
voice = np.zeros(N, np.float32)
for sg in tl['segs']:
    w = load(f"{WD}/tts/{sg['id']}.wav"); w = w / (np.sqrt(np.mean(w ** 2)) + 1e-9) * 0.11
    i = int(sg['t'] * SR); voice[i:i + len(w)] += w[:N - i]
m, sr = sf.read(MU, dtype='float32'); m = m[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
# ducking envelope from voice energy (moving average via cumsum)
e = np.abs(voice); k = int(0.25 * SR); c = np.cumsum(np.concatenate([[0], e])); env = (c[k:] - c[:-k]) / k; env = np.pad(env, (k // 2, N - len(env) - k // 2), mode='edge')
duck = np.where(env > 0.01, 0.09, 0.30).astype(np.float32); kk = int(0.12 * SR); c2 = np.cumsum(np.concatenate([[0], duck])); sm = (c2[kk:] - c2[:-kk]) / kk; duck = np.pad(sm, (kk // 2, N - len(sm) - kk // 2), mode='edge')
mix = m * duck[:, None]
# soft sub boom (sine sweep, gentle) at key moments
def boom():
    n = int(0.5 * SR); t = np.arange(n) / SR; f = 38 + 70 * np.exp(-t * 14); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * np.minimum(1, t / 0.008)).astype(np.float32) * 0.22
def air():  # very soft filtered rise
    n = int(0.35 * SR); x = np.random.default_rng(1).standard_normal(n).astype(np.float32); k = 60; c = np.cumsum(np.concatenate([[0], x])); x = (c[k:] - c[:-k]) / k
    t = np.arange(len(x)) / SR; return x * np.sin(np.pi * t / t[-1]) ** 2 * 0.05
B, A = boom(), air()
hits = [tl['segs'][0]['t'] - 0.02] + [sg['kw'] - 0.04 for sg in tl['segs'] if sg.get('kw')] + [sg['t'] - 0.02 for sg in tl['segs'][1:6]]
for h in sorted(set(round(x, 2) for x in hits)):
    i = int(h * SR); mix[i:i + len(B)] += B[:N - i, None]
for sg in tl['segs'][1:]:   # soft air rise only into each new item, not on every cut
    i = int((sg['t'] - 0.38) * SR)
    if i > 0: mix[i:i + len(A)] += A[:N - i, None]
mix += voice[:, None]
mix = np.tanh(mix * 1.1) ; mix /= max(1e-6, np.abs(mix).max()) / 0.93
sf.write(OUT, mix, SR); print('ok', N / SR)
