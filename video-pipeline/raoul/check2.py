"""Visible shake of the zoomed detail: optical-flow tracks of the picture in the middle of the screen (y 500-1450),
around the screen centre (where the camera puts the detail), frame to frame, over the landed part of every zoom shot; reports what is left after a local cubic fit (= shake).
usage: check2.py TIMELINE.json VIDEO [VIDEO2 ...]"""
import sys, json, subprocess, numpy as np, cv2
from scipy.signal import savgol_filter
tl = json.load(open(sys.argv[1]))
def frames(v, f0, n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{f0 / 30 + 0.001:.3f}', '-i', v, '-frames:v', str(n), '-vf', 'crop=1080:950:0:500,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 950, 1080)
for v in sys.argv[2:]:
    print(v)
    for k, sh in enumerate(tl['shots']):
        sp = sh['spec']; R = sp.get('ring')
        if not R: continue
        u0 = sp['keys'][R[-1]][0] if sp['keys'][R[-1]][0] < 0.95 else sp['keys'][R[-1] - 1][0]
        a = sh['f0'] + int(sh['n'] * max(u0 - 0.05, 0)) + 1; n = sh['f0'] + sh['n'] - a - 1
        F = frames(v, a, n); d = []
        for i in range(len(F) - 1):
            msk = np.zeros_like(F[i]); msk[310:610, 390:690] = 255   # the detail sits in the middle of the screen
            p = cv2.goodFeaturesToTrack(F[i], 150, 0.01, 5, mask=msk)
            q, st, _ = cv2.calcOpticalFlowPyrLK(F[i], F[i + 1], p, None, winSize=(25, 25), maxLevel=3)
            ok = st[:, 0] == 1; d.append(np.median((q[ok] - p[ok]).reshape(-1, 2), 0))
        d = np.array(d)
        if len(d) < 12: print(f'{k:2d} {sh["seg"]} too short'); continue
        res = np.abs(d - savgol_filter(d, 9, 3, axis=0))[2:-2]
        print(f'{k:2d} {sh["seg"]} frames {len(d):3d}  shake max {res.max():5.2f}px  rms {np.sqrt((res ** 2).mean()):4.2f}px  mean motion {np.abs(d).mean():5.2f}px/f')
