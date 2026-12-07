"""Light, cheerful background music synthesized from scratch (no samples, copyright-free).
music(path, dur): C-G-Am-F at 108 BPM: soft plucks, warm pad, bass, gentle kick + shaker. Stereo WAV."""
import numpy as np, wave
SR = 44100

def music(path, dur, bpm=108, seed=3):
    n = int(SR * (dur + 1)); out = np.zeros((n, 2)); beat = 60 / bpm; rng = np.random.default_rng(seed)
    def add(sig, start, g, pan=0.0):
        i = int(start * SR); j = min(n, i + len(sig))
        if i >= n: return
        out[i:j, 0] += sig[:j - i] * g * np.cos((pan + 1) * np.pi / 4); out[i:j, 1] += sig[:j - i] * g * np.sin((pan + 1) * np.pi / 4)
    def x(L): return np.arange(int(L * SR)) / SR
    def pluck(f, L=0.6):
        t = x(L); return sum(np.sin(2 * np.pi * f * k * t) * 0.55 ** k for k in range(1, 5)) * np.minimum(1, t / 0.004) * np.exp(-t * 6)
    def pad(fs, L):
        t = x(L); s = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 1.003 * t) for f in fs)
        return s * np.minimum(1, t / 0.4) * np.minimum(1, (L - t) / 0.4)
    def kick():
        t = x(0.3); return np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t * 30)) / SR) * np.exp(-t * 12)
    def shaker():
        t = x(0.08); return np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 50)
    C = [[261.63, 329.63, 392.0], [196.0, 246.94, 293.66], [220.0, 261.63, 329.63], [174.61, 220.0, 261.63]]
    B = [130.81, 98.0, 110.0, 87.31]
    melody = [0, 2, 1, 2, 0, 1, 2, 1]  # arpeggio index per 8th
    bar = 4 * beat; nb = int(dur / bar) + 2
    for b in range(nb):
        ch = C[b % 4]; t0 = b * bar
        add(pad(ch, bar), t0, 0.05)
        for e in range(8):
            add(pluck(ch[melody[e]] * 2), t0 + e * beat / 2, 0.12, -0.3 if e % 2 else 0.3)
        for q in range(4):
            add(pluck(B[b % 4], 0.5), t0 + q * beat, 0.18)
            if q in (0, 2): add(kick(), t0 + q * beat, 0.35)
            add(shaker(), t0 + q * beat + beat / 2, 0.06, 0.5)
    out = out[:int(SR * dur)]; L = len(out); fade = np.minimum(1, np.minimum(np.arange(L) / (SR * 1.0), (L - np.arange(L)) / (SR * 2.0)))
    out *= fade[:, None]; out /= np.abs(out).max() + 1e-9; out *= 0.9
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    return path

def num_sfx(path, dur, times):
    """Short 'whoosh + ding' at each numbered transition (synthesized)."""
    n = int(SR * dur) + SR; out = np.zeros(n); rng = np.random.default_rng(7)
    t = np.arange(int(0.45 * SR)) / SR
    ding = (np.sin(2 * np.pi * 1318.5 * t) + 0.6 * np.sin(2 * np.pi * 1975.5 * t) + 0.3 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 9) * np.minimum(1, t / 0.003)
    tw = np.arange(int(0.18 * SR)) / SR
    wh = np.convolve(rng.standard_normal(len(tw)), np.ones(8) / 8, "same") * np.sin(np.pi * tw / tw[-1]) ** 2
    for s in times:
        i = int(s * SR); j = min(n, i + len(ding)); out[i:j] += 0.5 * ding[:j - i]
        i2 = max(0, i - len(wh) // 2); j2 = min(n, i2 + len(wh)); out[i2:j2] += 0.35 * wh[:j2 - i2]
    out = out[:int(SR * dur)]; out = out / (np.abs(out).max() + 1e-9) * 0.7
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
    return path
