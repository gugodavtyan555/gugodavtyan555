"""Camera smoothness check for every rendered shot: speed and acceleration of the view in OUTPUT pixels per frame.
A jittery camera shows as large frame-to-frame acceleration; a smooth eased move stays well under 0.5 px/frame².
usage: check.py SHOTS_DIR"""
import sys, glob, json, numpy as np
worst = []
for f in sorted(glob.glob(sys.argv[1] + '/*.cam.json')):
    c = np.array([x[1:] for x in json.load(open(f))], float)
    if len(c) < 4: continue
    sc = 1920 / c[:, 2]; px = c[:, 0] * sc; py = c[:, 1] * sc; z = np.log(c[:, 2]) * 1920 / 2   # zoom as edge motion in px
    acc = max(np.abs(np.diff(px, 2)).max(), np.abs(np.diff(py, 2)).max(), np.abs(np.diff(z, 2)).max())
    spd = max(np.abs(np.diff(px)).max(), np.abs(np.diff(py)).max(), np.abs(np.diff(z)).max())
    worst.append((acc, spd, f.split('/')[-1]))
worst.sort(reverse=True)
print('shots', len(worst), 'max accel px/f²', round(worst[0][0], 3), 'max speed px/f', round(max(w[1] for w in worst), 2))
for w in worst[:5]: print(' ', w[2], 'acc', round(w[0], 3), 'speed', round(w[1], 2))
