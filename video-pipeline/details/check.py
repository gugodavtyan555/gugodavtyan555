"""Smoothness check for the zooms. usage: check.py OUT.mp4  (needs OUT.cam.json + OUT.timeline.json next to it)
1) camera path: frame-to-frame motion of the screen in output pixels, high-pass residual (wobble) must stay tiny;
2) the detail itself: phase correlation of the centre 540x540 of consecutive output frames, residual after a local cubic fit."""
import sys, json, subprocess, numpy as np, cv2, os
V = sys.argv[1]; base = os.path.splitext(V)[0]; cam = np.array(json.load(open(base + '.cam.json'))); tl = json.load(open(base + '.timeline.json'))
W = 1080
def hp(x, k=7): c = np.convolve(x, np.ones(k) / k, mode='same'); return (x - c)[k:-k] if len(x) > 2 * k + 2 else np.zeros(1)
from scipy.signal import savgol_filter
def jit(x):   # what is left after a local cubic fit = shake (smooth eased motion leaves ~0)
    return np.abs(x - savgol_filter(x, 9, 3))[2:-2].max() if len(x) > 12 else 0
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vf', 'crop=540:540:270:690', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 540, 540).astype(np.float32); win = cv2.createHanningWindow((540, 540), cv2.CV_32F)
bad = 0
for k, sh in enumerate(tl['shots']):
    idx = np.where(cam[:, 0] == k)[0]; c = cam[idx]
    if len(c) < 20: continue
    sc = W / c[:, 3]; px = c[:, 1] * sc; py = c[:, 2] * sc   # screen-space position of the camera centre
    vx, vy, vz = np.diff(c[:, 1]) * sc[1:], np.diff(c[:, 2]) * sc[1:], np.diff(np.log(c[:, 3])) * W   # px/frame
    wob = max(jit(vx), jit(vy), jit(vz))
    m = [cv2.phaseCorrelate(F[i], F[i + 1], win)[0] for i in idx[2:-1]]; m = np.array(m)
    mw = max(jit(m[:, 0]), jit(m[:, 1])) if len(m) > 20 else 0
    flag = 'OK' if wob < 0.25 else 'WOBBLE'; bad += flag != 'OK'
    print(f"{k:2d} {sh['seg']} k={sh['k']} n={sh['n']:3d} camera shake {wob:.3f}px/f  detail shake (centre, output px) {mw:.2f}px/f  {flag}")
print('bad shots:', bad)
