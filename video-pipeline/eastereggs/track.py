"""track a point in an official video by template matching. usage: track.py VIDEO A B TREF X Y [HALF=120] -> prints [(t, x, y)] in 4K px"""
import sys, subprocess, numpy as np, cv2
f, a, b, tref, x, y = sys.argv[1], *map(float, sys.argv[2:7]); half = int(sys.argv[7]) if len(sys.argv) > 7 else 120
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', f, '-t', str(b - a), '-vf', 'scale=1920:1080,fps=10', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 1080, 1920); ts = a + np.arange(len(fr)) / 10
i0 = int(np.argmin(abs(ts - tref))); cx, cy = int(x / 2), int(y / 2); h = half // 2
tpl = fr[i0][cy - h:cy + h, cx - h:cx + h]; out = {i0: (cx, cy)}
for rng in (range(i0 + 1, len(fr)), range(i0 - 1, -1, -1)):
    px, py = cx, cy; t_ = tpl
    for i in rng:
        x0, y0 = max(0, px - 4 * h), max(0, py - 4 * h); reg = fr[i][y0:py + 4 * h, x0:px + 4 * h]
        r = cv2.matchTemplate(reg, t_, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        px, py = x0 + ml[0] + h, y0 + ml[1] + h; out[i] = (px, py)
        if mv > 0.6: t_ = fr[i][py - h:py + h, px - h:px + h] if py - h >= 0 and px - h >= 0 and py + h <= 1080 and px + h <= 1920 else t_
print([(round(float(ts[i]), 2), out[i][0] * 2, out[i][1] * 2) for i in sorted(out)])
