"""Original procedural 'sunny Vice Beach' tropical-house groove for the details Short (no samples):
soft four-on-floor, off-beat chord stabs, marimba arpeggio, shaker, round sub bass, warm pad. Fmaj7-Am7-Dm7-Bbmaj7.
usage: music.py OUT.wav SECONDS [BPM]"""
import sys, numpy as np, soundfile as sf
SR = 44100; out = sys.argv[1]; dur = float(sys.argv[2]); bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 102
rng = np.random.default_rng(19); N = int(dur * SR); L = np.zeros(N); R = np.zeros(N); beat = 60 / bpm
def add(sig, t, gl=1.0, gr=None):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or i < 0: return
    L[i:j] += sig[:j - i] * gl; R[i:j] += sig[:j - i] * (gl if gr is None else gr)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def ma(x, k): c = np.cumsum(np.concatenate([[0], x])); y = (c[k:] - c[:-k]) / k; return np.pad(y, (k // 2, len(x) - len(y) - k // 2), mode='edge')
def note(m): return 440 * 2 ** ((m - 69) / 12)
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 48 + 90 * np.exp(-t * 40); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) * 0.7
def clap():
    n = int(0.3 * SR); x = rng.standard_normal(n); x = x - ma(x, 5); e = sum(env(n, 0.001, 0.012) * (np.arange(n) >= int(k * 0.011 * SR)) for k in range(3)) + env(n, 0.002, 0.09) * 0.6
    return x * e * 0.16
def shaker(g=0.05):
    n = int(0.09 * SR); x = rng.standard_normal(n); x = x - ma(x, 2); t = np.arange(n) / SR; return x * np.sin(np.pi * np.minimum(1, t / 0.06)) ** 2 * g
def marimba(f, n):
    t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 3.9 * t) * np.exp(-t * 30)) * env(n, 0.001, 0.22)
def stab(ch, n):
    t = np.arange(n) / SR; s = sum(np.sign(np.sin(2 * np.pi * note(m) * t * (1 + d))) * 0.5 + np.sin(2 * np.pi * note(m) * t) for m in ch for d in (-0.004, 0.004))
    return ma(s, 14) * env(n, 0.004, 0.11) * 0.05
def sub(f, n):
    t = np.arange(n) / SR; return np.tanh(1.4 * np.sin(2 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.exp(-t / 0.35) * 0.32
K, C = kick(), clap()
prog = [(53, [64, 67, 69, 72]), (57, [64, 67, 69, 72]), (50, [62, 65, 69, 72]), (46, [62, 65, 69, 70])]   # Fmaj7 Am7 Dm7 Bbmaj7 (upper voicing)
arp = [0, 2, 1, 3, 2, 1, 3, 2]
bar = 4 * beat; nb = int(dur / bar) + 1
for b in range(nb):
    t0 = b * bar; root, ch = prog[b % 4]; intro = b == 0
    n = int(bar * SR); t = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * note(m - 12) * t * (1 + d)) for m in ch for d in (-0.002, 0.002)); pad = ma(pad, 40) * np.minimum(1, t / 0.8) * np.exp(-t / 7) * 0.022
    add(pad, t0, 1.0, 0.85); add(np.roll(pad, 900), t0, 0.85, 1.0)
    for q in range(16):
        tq = t0 + q * beat / 4
        if not intro:
            if q % 4 == 0: add(K, tq)
            if q in (4, 12): add(C, tq, 0.95, 1.0)
            add(shaker(0.045 if q % 2 else 0.03), tq, 0.8 if q % 4 == 2 else 1.0, 1.0 if q % 4 == 2 else 0.8)
            if q % 4 == 2: add(stab(ch, int(beat * 0.5 * SR)), tq, 0.9, 1.0)
            if q in (0, 3, 6, 10, 14): add(sub(note(root - 12), int(beat * 0.9 * SR)), tq)
        if q % 2 == 0:
            m = ch[arp[(q // 2) % 8]] + (12 if (b % 2 and q >= 8) else 0)
            add(marimba(note(m), int(0.5 * SR)) * 0.05, tq, 0.75 if q % 4 else 1.0, 1.0 if q % 4 else 0.75)
            add(marimba(note(m), int(0.5 * SR)) * 0.018, tq + beat * 0.75, 1.0, 0.55)   # echo
fade = int(1.5 * SR); g = np.ones(N); g[-fade:] = np.linspace(1, 0, fade); g[:int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
mix = np.stack([L * g, R * g], 1); mix = np.tanh(mix * 1.3); mix /= np.abs(mix).max() / 0.89
sf.write(out, mix.astype(np.float32), SR); print('beat', beat, 'bars', nb)
