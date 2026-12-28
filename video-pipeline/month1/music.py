"""Original procedural score for the long «GTA 6 спустя месяц» video (no samples, no copyrighted material).
One continuous 100 bpm groove whose mood follows the chapters: dark pulse for the hook, sunny synthwave for release /
money / records, bright for awards, plucky 'tech' groove for patches, dark minimal for scandals, bells for snow,
suspense build for 'what next', full groove for the outro. Riser + soft impact into every chapter card.
usage: music.py TIMELINE.json OUT.wav"""
import sys, json, numpy as np, soundfile as sf
TL, out = sys.argv[1:3]; tl = json.load(open(TL)); SR = 44100; dur = tl['total']; bpm = 100.0; beat = 60 / bpm; bar = 4 * beat
rng = np.random.default_rng(7); N = int(dur * SR) + SR; L = np.zeros(N); R = np.zeros(N)
def add(sig, t, gl=1.0, gr=None):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N or i < 0: return
    L[i:j] += sig[:j - i] * gl; R[i:j] += sig[:j - i] * (gl if gr is None else gr)
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def ma(x, k): c = np.cumsum(np.concatenate([[0], x])); y = (c[k:] - c[:-k]) / k; return np.pad(y, (k // 2, len(x) - len(y) - k // 2), mode='edge')
def note(m): return 440 * 2 ** ((m - 69) / 12)
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR; f = 46 + 95 * np.exp(-t * 38); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8) * 0.7
def snare(g=0.16):
    n = int(0.3 * SR); x = rng.standard_normal(n); x = x - ma(x, 4); t = np.arange(n) / SR
    return (x * env(n, 0.001, 0.07) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)) * g
def hat(g=0.04, d=0.03):
    n = int(0.12 * SR); x = rng.standard_normal(n); x = x - ma(x, 2); return x * env(n, 0.001, d) * g
def pluck(f, n, br=0.6):
    t = np.arange(n) / SR; s = sum(np.sin(2 * np.pi * f * h * t) * (br ** (h - 1)) * np.exp(-t * (6 + 5 * h)) for h in range(1, 6)); return s * np.minimum(1, t / 0.002)
def bell(f, n):
    t = np.arange(n) / SR; m = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 3); return np.sin(2 * np.pi * f * t + m) * env(n, 0.002, 0.7)
def saw_pad(ch, n, oct_=-12):
    t = np.arange(n) / SR; s = sum(((t * note(m + oct_) * (1 + d)) % 1 * 2 - 1) for m in ch for d in (-0.003, 0.003))
    return ma(ma(s, 30), 30) * np.minimum(1, t / 0.6) * np.minimum(1, (n / SR - t) / 0.4 + 0.02)
def sub(f, n, g=0.3):
    t = np.arange(n) / SR; return np.tanh(1.5 * np.sin(2 * np.pi * f * t)) * np.minimum(1, t / 0.01) * np.exp(-t / 0.4) * g
def riser(d):
    n = int(d * SR); x = rng.standard_normal(n); t = np.arange(n) / SR
    y =ma(x, 20) * (t / d) ** 2 * 0.25 + ma(x, 4) * (t / d) ** 3 * 0.06; return y
def impact():
    n = int(1.6 * SR); t = np.arange(n) / SR; f = 34 + 50 * np.exp(-t * 9); x = rng.standard_normal(n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) * 0.55 + ma(x, 30) * np.exp(-t * 4) * 0.25
K = kick()
# mood per chapter: progression (root, chord), drums, lead, energy
Dm = [(50, [62, 65, 69]), (46, [62, 65, 70]), (48, [64, 67, 72]), (45, [61, 64, 69])]
Am = [(45, [60, 64, 69]), (41, [60, 65, 69]), (48, [60, 64, 67]), (43, [59, 62, 67])]
FM = [(41, [64, 67, 69, 72]), (45, [64, 67, 69, 72]), (38, [62, 65, 69, 72]), (46, [62, 65, 69, 70])]
CM = [(48, [64, 67, 72]), (43, [62, 67, 71]), (45, [64, 69, 72]), (41, [65, 69, 72])]
Em = [(40, [64, 67, 71]), (36, [64, 67, 72]), (43, [62, 67, 71]), (38, [62, 66, 69])]
MOOD = {0: (Dm, 'pulse', 'pluck', 0.8), 1: (FM, 'four', 'pluck', 1.0), 2: (Am, 'four', 'pluck', 1.0), 3: (CM, 'four', 'bell', 1.0),
        4: (CM, 'four', 'bell', 1.0), 5: (FM, 'half', 'pluck', 0.85), 6: (Dm, 'half', None, 0.7), 7: (Em, 'none', 'bell', 0.6),
        8: (Em, 'pulse', 'pluck', 0.85), 9: (FM, 'four', 'pluck', 1.0)}
starts = {}
for sg in tl['segs']: starts.setdefault(sg['ch'], sg['t'])
chap_t = sorted((c['t'], c['ch']) for c in tl['chapters'])
def chapter_at(t):
    c = 0
    for ch, st in sorted(starts.items(), key=lambda x: x[1]):
        if t >= st - 1.0: c = ch
    return c
nb = int(dur / bar) + 2
arp = [0, 1, 2, 1, 2, 0, 1, 2]
for b in range(nb):
    t0 = b * bar; ch = chapter_at(t0 + bar / 2); prog, dr, lead, en = MOOD.get(ch, MOOD[1])
    root, chd = prog[b % 4]; n = int(bar * SR)
    near = any(abs(t0 - (ct - 1.0)) < bar for ct, _ in chap_t)   # breakdown around chapter cards
    pad = saw_pad(chd, n) * 0.028 * (1.2 if dr == 'none' else 1.0); add(pad, t0, 1.0, 0.8); add(np.roll(pad, 700), t0, 0.8, 1.0)
    for q in range(16):
        tq = t0 + q * beat / 4
        if not near:
            if dr == 'four' and q % 4 == 0: add(K * en, tq)
            if dr in ('half', 'pulse') and q in (0, 10): add(K * en, tq)
            if dr in ('four', 'half') and q in ((4, 12) if dr == 'four' else (8,)): add(snare() * en, tq, 0.95, 1.0)
            if dr != 'none' and q % 2 == 1: add(hat(0.035 * en), tq, 0.8, 1.0)
            if dr == 'pulse': add(sub(note(root - 12), int(beat * 0.22 * SR), 0.18), tq)
            elif dr != 'none' and q in (0, 3, 6, 10, 14): add(sub(note(root - 12), int(beat * 0.8 * SR)) * en, tq)
        if lead and q % 2 == 0:
            m = chd[arp[(q // 2) % 8]] + 12 * (1 if (b % 2 and q >= 8) else 0)
            sig = pluck(note(m), int(0.45 * SR)) * 0.035 if lead == 'pluck' else bell(note(m + 12), int(0.9 * SR)) * 0.02
            if lead == 'bell' and q % 4: continue
            add(sig * (0.6 if near else 1.0), tq, 0.7 if q % 4 else 1.0, 1.0 if q % 4 else 0.7); add(sig * 0.35, tq + beat * 0.75, 1.0, 0.5)
for ct, _ in chap_t:   # riser into the card, impact on it
    if ct > 2: add(riser(2.2), ct - 2.2, 0.9, 1.0)
    add(impact(), ct)
fade = int(3 * SR); g = np.ones(N); g[-fade:] = np.linspace(1, 0, fade); g[:int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
end = int(dur * SR); g[end:] = 0; g[end - fade:end] = np.linspace(1, 0, fade)
mix = np.stack([L * g, R * g], 1)[:end]; mix = np.tanh(mix * 1.3); mix /= np.abs(mix).max() / 0.89
sf.write(out, mix.astype(np.float32), SR); print('bars', nb)
