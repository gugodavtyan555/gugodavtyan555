"""Easter-eggs Short: voice + own synth music (ducked) + Jason's original trailer line (hook) + soft SFX.
usage: audio.py WORKDIR TIMELINE.json MUSIC.wav OUT.wav"""
import sys, json, subprocess, numpy as np, soundfile as sf
WD, TL, MU, OUT = sys.argv[1:5]; SR = 44100
tl = json.load(open(TL)); N = int(tl['total'] * SR)
def load(p):
    w, sr = sf.read(p, dtype='float32')
    if w.ndim > 1: w = w.mean(1)
    if sr != SR: w = np.interp(np.linspace(0, len(w) - 1, int(len(w) * SR / sr)), np.arange(len(w)), w).astype(np.float32)
    return w
def ma(x, k): c = np.cumsum(np.concatenate([[0], x])); y = (c[k:] - c[:-k]) / k; return np.pad(y, (k // 2, len(x) - len(y) - k // 2), mode='edge')
voice = np.zeros(N, np.float32)
for sg in tl['segs']:
    if sg['id'] == 'hook': continue
    w = load(f"{WD}/tts/{sg['id']}.wav"); w = w / (np.sqrt(np.mean(w ** 2)) + 1e-9) * 0.11
    i = int(sg['t'] * SR); voice[i:i + len(w)] += w[:N - i]
# hook: original Trailer 2 audio (Jason: «Well, just fixing some leaks.»), short fades
a, b = tl['hook']; hk = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', f"{WD}/dl/GTAVI_Trailer_2.mp4", '-t', str(b - a), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
hk = np.frombuffer(hk, np.float32).copy(); f = int(0.06 * SR); hk[:f] *= np.linspace(0, 1, f); hk[-f:] *= np.linspace(1, 0, f)
hk = hk / (np.sqrt(np.mean(hk ** 2)) + 1e-9) * 0.12; h0 = tl['segs'][0]['t']; i = int(h0 * SR); voice[i:i + len(hk)] += hk[:N - i]
m, sr = sf.read(MU, dtype='float32'); m = m[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
env = ma(np.abs(voice), int(0.25 * SR)); duck = ma(np.where(env > 0.01, 0.10, 0.30).astype(np.float32), int(0.12 * SR))
duck[:int((h0 + len(hk) / SR) * SR)] *= 0.55          # keep music low under the original line
mix = m * duck[:, None]
def boom():
    n = int(0.5 * SR); t = np.arange(n) / SR; fr = 36 + 60 * np.exp(-t * 14); return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6) * np.minimum(1, t / 0.008)).astype(np.float32) * 0.2
def ping():   # soft glassy 'found it' tone when the zoom lands
    n = int(0.6 * SR); t = np.arange(n) / SR; s = np.sin(2 * np.pi * 1318 * t) + 0.4 * np.sin(2 * np.pi * 1976 * t); return (s * np.exp(-t * 7) * np.minimum(1, t / 0.004)).astype(np.float32) * 0.035
def swish():  # very soft low swoosh into the zoom
    n = int(0.45 * SR); x = np.random.default_rng(3).standard_normal(n).astype(np.float32); x = ma(x, 90); t = np.arange(n) / SR
    return x * np.sin(np.pi * t / t[-1]) ** 2 * 0.06
B, P, S_ = boom(), ping(), swish()
def put(sig, t):
    i = int(t * SR)
    if 0 <= i < N: mix[i:i + len(sig)] += sig[:N - i, None]
for sg in tl['segs'][1:]: put(B, sg['t'] - 0.02)
for sh in tl['shots']:
    sp = sh['spec']
    if sp[0] == 'z':
        d = sh['b'] - sh['a']; put(S_, sh['a'] + sp[6] * d); put(P, sh['a'] + sp[7] * d)
mix += voice[:, None]
mix = np.tanh(mix * 1.1); mix /= max(1e-6, np.abs(mix).max()) / 0.93
sf.write(OUT, mix, SR); print('ok', N / SR)
