"""Remix a GTA GID Short with the standard channel track.
usage: mix.py VOICE.wav MUSIC MUSIC_START_SEC DURATION_SEC OUT.wav  (MUSIC_START_SEC = -1 → loop the file from its start)
Voice on top; music ducked to 11 LU below the voice under speech, 5 LU below in pauses (EBU R128 measured);
fade-in 0.2 s, fade-out 1.8 s. Final loudness done by ffmpeg loudnorm (-14 LUFS, TP -1.5)."""
import sys, numpy as np, soundfile as sf, subprocess, tempfile, os
V, M, ST, DUR, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
SR = 44100; N = int(DUR * SR)
def ma(x, k): c = np.cumsum(np.concatenate([[0], x])); y = (c[k:] - c[:-k]) / k; return np.pad(y, (k // 2, len(x) - len(y) - k // 2), mode='edge')
v, sr = sf.read(V, dtype='float32'); assert sr == SR
if v.ndim == 1: v = np.stack([v, v], 1)
v = v[:N]; v = np.pad(v, ((0, N - len(v)), (0, 0)))
vm = v.mean(1)
# clean residual bleed in pauses: soft gate on voice stem
env = ma(np.abs(vm), int(0.03 * SR)); thr = 0.012 * np.abs(vm).max() / 0.5
g = ma(np.clip((env - thr * 0.5) / (thr * 0.5 + 1e-9), 0, 1).astype(np.float32), int(0.02 * SR))
v = v * g[:, None]; vm = v.mean(1)
speech = vm[np.abs(vm) > 0]; vr = np.sqrt(np.mean(vm[ma(np.abs(vm), int(0.25*SR)) > 0.01 * np.abs(vm).max()] ** 2)) + 1e-9
v = v / vr * 0.11; vm = v.mean(1)
tmp = tempfile.mktemp(suffix='.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + (['-stream_loop', '-1'] if ST < 0 else []) + ['-ss', str(max(ST, 0)), '-t', str(DUR + 0.5), '-i', M, '-af', 'highpass=f=30', '-ac', '2', '-ar', str(SR), tmp], check=True)
m, _ = sf.read(tmp, dtype='float32'); os.remove(tmp)
m = m[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
m = m / (np.sqrt(np.mean(m ** 2)) + 1e-9) * 0.11  # music RMS = voice RMS before ducking
t = np.arange(N) / SR
fade = np.minimum(1, t / 0.2) * np.clip((DUR - t) / 1.8, 0, 1)
def lufs(x):
    p = tempfile.mktemp(suffix='.wav'); sf.write(p, x, SR)
    r = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; os.remove(p)
    return float([l for l in r.splitlines() if ' I: ' in l][-1].split()[1])
Lv, Lm = lufs(v), lufs(m)
UNDER, PAUSE = 11.0, 5.0   # music this many LU below the voice: under speech / in pauses
gs, gp = 10 ** ((Lv - UNDER - Lm) / 20), 10 ** ((Lv - PAUSE - Lm) / 20)
venv = ma(np.abs(vm), int(0.25 * SR))
duck = ma(np.where(venv > 0.01, gs, gp).astype(np.float32), int(0.15 * SR))
print('voice', Lv, 'music', Lm, 'gains', round(gs, 3), round(gp, 3))
mix = v + m * (duck * fade)[:, None]
mix = mix / max(1e-6, np.abs(mix).max()) * 0.95
sf.write(OUT, mix, SR); print('ok', OUT, DUR)
