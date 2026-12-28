"""Original procedural dark-thriller trap bed for the Raul Short (no samples): 808 kick+sub, half-time snare,
1/8 hats with rolls, eerie plucked arpeggio in A harmonic minor (Am-F-Dm-E), low string pad, a riser + impact at the twist.
usage: music.py OUT.wav SECONDS [BPM] [TWIST_SECONDS]"""
import sys, numpy as np, soundfile as sf
SR = 44100; out = sys.argv[1]; dur = float(sys.argv[2]); bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 140
twist = float(sys.argv[4]) if len(sys.argv) > 4 else None
rng = np.random.default_rng(11); N = int(dur * SR); L = np.zeros(N); R = np.zeros(N); beat = 60 / bpm
def add(sig, t, gl=1.0, gr=None):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or i < 0: return
    L[i:j] += sig[:j - i] * gl; R[i:j] += sig[:j - i] * (gl if gr is None else gr)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def ma(x, k): c = np.cumsum(np.concatenate([[0], x])); y = (c[k:] - c[:-k]) / k; return np.pad(y, (k // 2, len(x) - len(y) - k // 2), mode='edge')
def note(m): return 440 * 2 ** ((m - 69) / 12)
def k808(f, n):
    t = np.arange(n) / SR; fr = f + 120 * np.exp(-t * 45); return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * np.exp(-t / 0.55) * np.minimum(1, t / 0.003) * 0.5
def snare():
    n = int(0.32 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); x = x - ma(x, 4)
    return (x * np.exp(-t * 16) * 0.22 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.25)
def hat(g=0.05):
    n = int(0.05 * SR); x = rng.standard_normal(n); x = x - ma(x, 2); x = x - ma(x, 2); return x * env(n, 0.0005, 0.012) * g
def pluck(f, n):
    t = np.arange(n) / SR; s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 12) + 0.15 * np.sign(np.sin(2 * np.pi * f * t))
    return ma(s, 6) * env(n, 0.002, 0.28)
prog = [(47, [71, 74, 78]), (43, [71, 74, 79]), (40, [71, 76, 79]), (42, [70, 73, 78])]   # Bm G Em F# (harmonic minor, Balkan colour for Niko)
arp = [0, 1, 2, 1, 0, 2, 1, 2]
bar = 4 * beat; nb = int(dur / bar) + 1; S = snare()
for b in range(nb):
    t0 = b * bar; root, ch = prog[(b // 1) % 4]; intro = b == 0
    n = int(bar * SR); t = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * note(m - 24) * t * (1 + d)) + 0.3 * np.sin(2 * np.pi * note(m - 12) * t * (1 + d)) for m in ch for d in (-0.003, 0.003))
    pad = ma(pad, 60) * np.minimum(1, t / 0.6) * np.minimum(1, (bar - t) / 0.3 + 0.2) * 0.018
    add(pad, t0, 1.0, 0.8); add(np.roll(pad, 1300), t0, 0.8, 1.0)
    for q in range(16):
        tq = t0 + q * beat / 4
        if not intro:
            if q in (0, 6, 10) or (b % 2 and q == 14): add(k808(note(root - 12), int(beat * 1.4 * SR)), tq)
            if q == 8: add(S, tq)
            if q % 2 == 0: add(hat(0.06 if q % 4 == 0 else 0.04), tq, 0.85, 1.0)
            if b % 4 == 3 and q >= 12: add(hat(0.035), tq + beat / 8, 1.0, 0.8)   # roll
        if q % 2 == 0:
            m = ch[arp[(q // 2) % 8]] + (12 if b % 2 and q >= 8 else 0)
            add(pluck(note(m), int(0.6 * SR)) * 0.045, tq, 0.7 if q % 4 else 1.0, 1.0 if q % 4 else 0.7)
            add(pluck(note(m), int(0.6 * SR)) * 0.015, tq + beat * 0.75, 1.0, 0.5)
if twist:
    n = int(2.0 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); x = ma(x, 30) * (t / t[-1]) ** 2 * 0.08
    add(x, twist - 2.0, 0.9, 1.0)
    n = int(1.6 * SR); t = np.arange(n) / SR; fr = 32 + 70 * np.exp(-t * 10); add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 2.5) * 0.45, twist)
fade = int(1.5 * SR); g = np.ones(N); g[-fade:] = np.linspace(1, 0, fade); g[:int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
mix = np.stack([L * g, R * g], 1); mix = np.tanh(mix * 1.4); mix /= np.abs(mix).max() / 0.89
sf.write(out, mix.astype(np.float32), SR); print('beat', beat, 'bars', nb)
