"""Long video mix: voice (equal loudness per line) + own score ducked under the voice + soft swoosh/ping on marked zooms.
usage: audio.py WORKDIR TIMELINE.json MUSIC.wav OUT.wav   (loudnorm to -14 LUFS is done at the final encode)"""
import sys, json, numpy as np, soundfile as sf
WD, TL, MU, OUT = sys.argv[1:5]; SR = 44100; FPS = 30
tl = json.load(open(TL)); N = int(tl['total'] * SR)
def load(p):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != SR: w = np.interp(np.linspace(0, len(w) - 1, int(len(w) * SR / sr)), np.arange(len(w)), w).astype(np.float32)
    return w
def ma(x, k): c = np.cumsum(np.concatenate([[0], x])); y = (c[k:] - c[:-k]) / k; return np.pad(y, (k // 2, len(x) - len(y) - k // 2), mode='edge')
voice = np.zeros(N, np.float32)
for sg in tl['segs']:
    w = load(f"{WD}/tts/{sg['id']}.wav"); act = w[np.abs(w) > 0.01]; w = w / (np.sqrt(np.mean(act ** 2)) + 1e-9) * 0.12
    i = int(sg['t'] * SR); voice[i:i + len(w)] += w[:max(0, N - i)]
m, sr = sf.read(MU, dtype='float32'); m = m[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
env = ma(np.abs(voice), int(0.25 * SR)); duck = ma(np.where(env > 0.008, 0.11, 0.38).astype(np.float32), int(0.18 * SR))
mix = m * duck[:, None]
def ping():
    n = int(0.7 * SR); t = np.arange(n) / SR; s = np.sin(2 * np.pi * 1568 * t) + 0.35 * np.sin(2 * np.pi * 2349 * t); return (s * np.exp(-t * 6) * np.minimum(1, t / 0.004)).astype(np.float32) * 0.025
def swish(d):
    n = int(d * SR); x = np.random.default_rng(5).standard_normal(n).astype(np.float32); x = ma(x, 110); t = np.arange(n) / SR
    return x * np.sin(np.pi * t / t[-1]) ** 2 * 0.06
P = ping()
def put(sig, t):
    i = int(t * SR)
    if 0 <= i < N: mix[i:i + len(sig)] += sig[:N - i, None]
for sh in tl['shots']:
    sp = sh['spec']; K = sp['keys']; t0 = sh['f0'] / FPS; d = sh['n'] / FPS
    for q in sp.get('ring', []):
        a, b = t0 + K[q - 1][0] * d, t0 + K[q][0] * d; put(swish(min(0.9, b - a)), a); put(P, b - 0.05)
mix += voice[:, None]
mix = np.tanh(mix * 1.05); mix /= max(1e-6, np.abs(mix).max()) / 0.93
sf.write(OUT, mix, SR); print('ok', N / SR)
