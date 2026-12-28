"""«Детали GTA 6, от которых отвисла челюсть» Short renderer (1080x1920, 30 fps) — detective format with SMOOTH zooms.
Every shot opens on the whole 16:9 frame, then a virtual camera glides into the detail using the native 4K pixels.
Why the old zooms shook and what is different here:
  * camera = float centre + float scale; each output pixel maps to an exact source position (PIL resize with a float
    box computed back from the integer output rectangle) -> no integer rounding of crop/paste positions;
  * moves use smootherstep (zero velocity + acceleration at both ends) and log-scale zoom-to-point interpolation;
  * moving targets are followed with optical flow every frame, so the detail stays locked even in hand-held shots;
  * every output frame is one real source frame (no frame blending); short shots are slowed down with motion-compensated
    in-between frames (DIS optical flow at 1920x1080, warped at 4K) instead of duplicated or blended frames;
  * the lock uses sub-pixel phase correlation of the detail patch (optical-flow features as fallback).
usage: render.py WORKDIR OUT.mp4 [--sheet] [--check]
WORKDIR: tts/<id>.wav(+.words.json), dl/GTAVI_Trailer_{1,2}.mp4"""
import sys, os, json, subprocess, hashlib, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30; SW, SH = 1920, 1080; DL = WD + '/dl/'; CACHE = WD + '/cache/'; os.makedirs(CACHE, exist_ok=True)
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s); BK = lambda s: ImageFont.truetype(FD + 'InterDisplay-Black.otf', s)
INK = (10, 12, 20); YEL = (255, 214, 40); RED = (255, 48, 64); TEAL = (40, 230, 210)
SRC = {'A': (DL + 'GTAVI_Trailer_1.mp4', (0, 0, 3840, 2160), 'ТРЕЙЛЕР 1'), 'T': (DL + 'GTAVI_Trailer_2.mp4', (0, 216, 3840, 1944), 'ТРЕЙЛЕР 2'),
       'E': (DL + 'GTAVI_Trailer_2.mp4', (0, 0, 3840, 2160), 'ТРЕЙЛЕР 2')}
WIDE = None   # key centre placeholder = whole frame
# shot: dict(src, a, b, keys=[(u, cx, cy, w, track?)...], ring=index of keys that get the red marker, align='mid'|'start'|'end')
#   u = position in the shot 0..1 where the camera reaches that key; w = source pixels across the 1080-px output width
#   (3840 = whole frame). track=True: key point follows the picture (optical flow) — coordinates are at the shot start.
PLAN = {
 's00': [dict(src='T', a=6.40, b=8.10, keys=[(0, WIDE), (1, 1920, 1080, 3300, False)]),
         dict(src='E', a=162.3, b=164.6, still=True, keys=[(0, WIDE), (0.1, WIDE), (0.6, 1926, 1945, 700, False), (1, 1926, 1945, 620, False)], ring=[2], black=True),
         dict(src='A', a=24.85, b=27.40, keys=[(0, WIDE), (1, 1920, 1080, 3300, False)])],
 's01': [dict(src='T', a=11.50, b=13.64, keys=[(0, WIDE), (1, 1920, 1000, 3200, False)]),
         dict(src='T', a=23.30, b=26.25, tref=24.5, keys=[(0, WIDE), (0.12, WIDE), (0.6, 1650, 1150, 1500, True), (1, 1650, 1150, 1380, True)], ring=[2]),
         dict(src='T', a=18.86, b=20.44, tref=19.5, keys=[(0, WIDE), (0.08, WIDE), (0.55, 2000, 1270, 900, True), (1, 2000, 1290, 820, True)], ring=[2])],
 's02': [dict(src='A', a=18.39, b=19.15, keys=[(0, WIDE), (1, 1920, 900, 3200, False)]),
         dict(src='T', a=27.36, b=32.27, tref=28.5, keys=[(0, WIDE), (0.1, WIDE), (0.42, 1150, 880, 1350, True), (0.62, 1150, 880, 1300, True), (0.9, 2654, 560, 900, True), (1, 2654, 560, 860, True)], ring=[2, 4])],
 's03': [dict(src='A', a=10.95, b=14.30, keys=[(0, WIDE), (1, 1920, 1300, 3200, False)]),
         dict(src='T', a=38.40, b=41.57, keys=[(0, WIDE), (0.1, WIDE), (0.6, 1500, 1650, 1700, False), (1, 1500, 1650, 1600, False)], ring=[2]),
         dict(src='A', a=21.75, b=23.25, tref=22.5, keys=[(0, WIDE), (0.1, WIDE), (0.7, 1716, 1440, 1400, 14), (1, 1716, 1440, 1350, 14)], ring=[2])],
 's04': [dict(src='A', a=37.46, b=39.78, keys=[(0, WIDE), (1, 1920, 1000, 3100, False)]),
         dict(src='A', a=53.99, b=54.98, tref=54.5, sigma=6, keys=[(0, WIDE), (0.1, WIDE), (0.6, 1880, 1150, 1000, True), (1, 1880, 1150, 920, True)], ring=[2])],
 's05': [dict(src='T', a=13.70, b=18.80, keys=[(0, WIDE), (0.12, WIDE), (0.6, 900, 1000, 1300, False), (1, 900, 1000, 1220, False)], ring=[2]),
         dict(src='T', a=9.83, b=11.45, tref=10.3, keys=[(0, WIDE), (0.08, WIDE), (0.6, 2025, 1500, 1300, True), (1, 2025, 1500, 1250, True)], ring=[2])],
 's06': [dict(src='A', a=19.19, b=20.71, keys=[(0, WIDE), (1, 1920, 1080, 3300, False)]),
         dict(src='A', a=55.02, b=57.31, tref=55.6, keys=[(0, WIDE), (0.08, WIDE), (0.55, 2250, 1150, 2150, True), (1, 2250, 1150, 2050, True)], ring=[2])],
 's07': [dict(src='T', a=34.63, b=38.35, keys=[(0, WIDE), (1, 1920, 1080, 3400, False)]), dict(src='T', a=140.06, b=141.80, keys=[(0, WIDE), (1, 1920, 1080, 3400, False)]),
         dict(src='A', a=27.46, b=28.95, keys=[(0, WIDE), (1, 1920, 1080, 3400, False)]), dict(src='A', a=31.06, b=32.55, keys=[(0, WIDE), (1, 1920, 1080, 3400, False)])],
}
S = json.load(open(os.path.join(HERE, 'script.json')))
# cut to the next shot exactly when the line names what it shows (stem of the word)
ANCH = {'s00': {1: ('снят', -0.1), 2: ('смотри', -0.05)}, 's01': {1: ('смотри', -0.05), 2: ('груд', -0.45)}, 's02': {1: ('стекл', -0.45)}, 's03': {1: ('весь', -0.1), 2: ('даже', -0.35)}, 's04': {1: ('дедуш', -0.1)}, 's05': {1: ('песк', -0.5)}, 's06': {1: ('на', -0.1)}}
T0 = 0.4; GAP = 0.12
segs = []; t = T0
for s in S:
    d = sf.info(f"{WD}/tts/{s['id']}.wav").duration; words = json.load(open(f"{WD}/tts/{s['id']}.wav.words.json"))
    jt = ''; pos = []
    for w, a, b in words: w = w.strip(); st = len(jt) + (1 if jt else 0); jt += (' ' if jt else '') + w; pos += [(st, a), (len(jt), b)]
    xs = np.array([p[0] / len(jt) for p in pos]); ys = np.array([p[1] for p in pos]); disp = s['disp']; dw = []; i = 0
    for tok in disp.split(' '):
        st = disp.index(tok, i); i = st + len(tok)
        dw.append((tok, t + float(np.interp(st / len(disp), xs, ys)), t + float(np.interp(i / len(disp), xs, ys))))
    ww = [(w.strip(), t + a, t + b) for w, a, b in words]
    segs.append(dict(id=s['id'], cap=s['cap'], t=t, d=d, words=ww, disp=dw)); t += d + GAP
TOT = t + 0.8
shots = []
for i, sg in enumerate(segs):
    a = T0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    pl = PLAN[sg['id']]; L = [p['b'] - p['a'] for p in pl]; acc = a; cuts = [a]
    for k in range(len(pl) - 1): acc += (b - a) * L[k] / sum(L); cuts.append(acc)
    cuts.append(b)
    for k, (stem, dt) in ANCH.get(sg['id'], {}).items():
        wt = next((w[1] for w in sg['words'] if w[0].lower().strip('.,!?—–«»: ').startswith(stem)), None)
        if wt is not None and cuts[k - 1] + 0.8 < wt + dt < cuts[k + 1] - 0.8: cuts[k] = wt + dt
    for k, sh in enumerate(pl): shots.append(dict(seg=sg['id'], a=cuts[k], b=cuts[k + 1], spec=sh))
for sh in shots:   # integer frame boundaries, contiguous
    sh['f0'] = int(round(sh['a'] * FPS)); sh['f1'] = int(round(sh['b'] * FPS)); sh['n'] = sh['f1'] - sh['f0']
    sp = sh['spec']; need = sh['n']; have = int((sp['b'] - sp['a']) * FPS) - 1
    sh['k'] = 1 if (have >= need or sp.get('still')) else (need - 1) / (have - 1.02); assert sh['k'] <= 5, (sh['seg'], need, have)
json.dump(dict(segs=segs, shots=[{**x, 'spec': {**x['spec']}} for x in shots], total=TOT), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1, default=str)

def decode(path, ss, dur, vf, w, h):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', path, '-t', f'{dur:.3f}', '-vf', vf + ',fps=30', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fs = w * h * 3; return [raw[i:i + fs] for i in range(0, len(raw) - fs + 1, fs)]
def ss5(u): u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)   # smootherstep, C2

def track(g, sc, pt, ref=0, R=70, sigma=0.7):
    """optical-flow offset (4K px) of the picture around pt for every OUTPUT frame (g = the exact small grey pictures the
    output is made of, in-between frames included), relative to frame `ref`. Only lightly smoothed on purpose: the camera
    follows the detail frame by frame, so hand-held shake of the trailer camera (amplified 3-5x by a zoom) and any
    in-between-frame error are cancelled and the detail stays locked on screen."""
    import cv2
    from scipy.ndimage import gaussian_filter1d
    x, y = pt[0] / sc, pt[1] / sc; n = len(g); off = np.zeros((n, 2)); R = R * 4 / sc
    def seed(img, cx, cy):
        m = np.zeros_like(img); m[max(0, int(cy - R)):int(cy + R), max(0, int(cx - R)):int(cx + R)] = 255
        p = cv2.goodFeaturesToTrack(img, 60, 0.01, 2 if R < 30 else 4, mask=m); return p
    P = 320; win = cv2.createHanningWindow((P, P), cv2.CV_32F)
    for direction in (1, -1):
        cx, cy = x, y; p = seed(g[ref], cx, cy); rng_ = range(ref + 1, n) if direction == 1 else range(ref - 1, -1, -1); prev = ref
        for i in rng_:
            # 1) sub-pixel phase correlation of a 320x320 patch around the detail (very precise for a rigid detail)
            a_ = cv2.getRectSubPix(g[prev], (P, P), (cx, cy)).astype(np.float32); b_ = cv2.getRectSubPix(g[i], (P, P), (cx, cy)).astype(np.float32)
            (pdx, pdy), resp = cv2.phaseCorrelate(a_, b_, win)
            # 2) feature optical flow as a safety net (moving / turning subjects)
            if p is None or len(p) < 6: p = seed(g[prev], cx, cy)
            d = None
            if p is not None:
                q, st, _ = cv2.calcOpticalFlowPyrLK(g[prev], g[i], p, None, winSize=(31, 31), maxLevel=4, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 0.01))
                ok = st[:, 0] == 1
                if ok.sum() >= 3: d = np.median((q[ok] - p[ok]).reshape(-1, 2), 0); p = q[ok].reshape(-1, 1, 2)
                else: p = None
            if resp > 0.08 and (d is None or np.hypot(pdx - d[0], pdy - d[1]) < 4): d = np.array([pdx, pdy])
            if d is None: d = np.zeros(2)
            cx += d[0]; cy += d[1]; off[i] = off[prev] + d; prev = i
    return gaussian_filter1d(off, sigma, axis=0, mode='nearest') * sc

class Shot:
    def __init__(s, sh):
        sp = sh['spec']; s.sh = sh; s.sp = sp; s.path, s.box, s.label = SRC[sp['src']]; s.k = sh['k']; s.n = sh['n']
        dur = sp['b'] - sp['a']; s.fr = decode(s.path, sp['a'], dur, 'null', 3840, 2160)
        m = len(s.fr); span = (s.n - 1) / s.k + 1   # source frames needed
        if sp.get('still'): s.fr += [s.fr[-1]] * max(0, int(np.ceil(span)) - m); m = len(s.fr)
        assert m >= span - 1e-6, (sh['seg'], m, span)
        al = sp.get('align', 'mid'); s.o = 0.0 if al == 'start' else (m - span if al == 'end' else (m - span) / 2)   # first source position
        if float(s.k).is_integer(): s.o = float(np.floor(s.o * s.k + 1e-6)) / s.k   # land on real frames whenever possible
        s.keys = sp['keys']; s.tr = {}; s.sflow = {}; s.small = None
        tk = [i for i, k in enumerate(s.keys) if k[1] is not None and k[4]]
        if tk or s.k > 1: s.small = [np.frombuffer(f, np.uint8).reshape(SH, SW, 3) for f in decode(s.path, sp['a'], dur, f'scale={SW}:{SH}', SW, SH)[:m]]
        if tk:
            import cv2
            g = [cv2.cvtColor(s.small_image(s.pos(j)), cv2.COLOR_RGB2GRAY) for j in range(s.n)]
            tpos = (sp['tref'] - sp['a']) * FPS if 'tref' in sp else s.o   # key coordinates were measured at tref
            ref = int(np.argmin([abs(s.pos(j) - tpos) for j in range(s.n)]))
            s.g = g
            for i in tk: s.tr[i] = track(g, 3840 / SW, (s.keys[i][1], s.keys[i][2]), ref=ref, R=70 if s.keys[i][4] is True else s.keys[i][4], sigma=sp.get('sigma', 0.7))
        x0, y0, x1, y1 = s.box; s.full = ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0)
        s.i = 0
    def pos(s, j): return min(len(s.fr) - 1, s.o + j / s.k)
    def flow_small(s, i):
        """DIS optical flow between source frames i and i+1 (both directions) at SWxSH (only the last pair is kept)."""
        import cv2
        if i not in s.sflow:
            g = [cv2.cvtColor(s.small[q], cv2.COLOR_RGB2GRAY) for q in (i, i + 1)]
            dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0)
            s.sflow = {i: (dis.calc(g[0], g[1], None), dis.calc(g[1], g[0], None))}
        return s.sflow[i]
    def warp(s, A, B, ps, scale):
        """in-between picture at fractional position ps: the NEAREST real frame pushed along the optical flow (one warp,
        never a mix of two pictures, so no double edges)."""
        import cv2
        i0 = int(np.floor(ps + 1e-6)); t = ps - i0; fab, fba = s.flow_small(i0); h, w = A.shape[:2]
        if scale != 1: fab, fba = cv2.resize(fab, (w, h)) * scale, cv2.resize(fba, (w, h)) * scale
        gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
        if t <= 0.5: return cv2.remap(A, gx - t * fab[..., 0], gy - t * fab[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        return cv2.remap(B, gx - (1 - t) * fba[..., 0], gy - (1 - t) * fba[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    def small_image(s, ps):
        i0 = int(np.floor(ps + 1e-6)); t = ps - i0
        if t < 1e-3 or i0 + 1 >= len(s.small) or s.sp.get('still'): return s.small[min(i0, len(s.small) - 1)]
        return s.warp(s.small[i0], s.small[i0 + 1], ps, 1)
    def image(s, ps):
        """source picture (4K) at fractional frame position, made exactly like small_image so tracking matches it."""
        i0 = int(np.floor(ps + 1e-6)); t = ps - i0
        A = np.frombuffer(s.fr[i0], np.uint8).reshape(2160, 3840, 3)
        if t < 1e-3 or i0 + 1 >= len(s.fr) or s.sp.get('still'): return Image.fromarray(A)
        B = np.frombuffer(s.fr[i0 + 1], np.uint8).reshape(2160, 3840, 3)
        return Image.fromarray(s.warp(A, B, ps, 3840 / SW))
    def key_at(s, idx, j):
        k = s.keys[idx]
        if k[1] is None: return s.full
        cx, cy, w = k[1], k[2], k[3]
        x0, y0, x1, y1 = s.box; h = w * H / W   # keep the zoomed view inside the picture (base position only)
        if not s.sp.get('black'):
            cx = min(max(cx, x0 + w / 2), x1 - w / 2)
            cy = min(max(cy, y0 + h / 2), y1 - h / 2) if h <= y1 - y0 else (y0 + y1) / 2
        if idx in s.tr:   # then follow the detail without any clamping, so the lock is never broken
            tr = s.tr[idx][min(j, len(s.tr[idx]) - 1)]; cx += float(tr[0]); cy += float(tr[1])
        return cx, cy, w
    def cam(s, j):
        """camera (cx, cy, w) and segment progress for output frame j."""
        u = j / max(1, s.n - 1); fi = s.pos(j); K = s.keys
        if u <= K[0][0]: return s.key_at(0, j), (0, 1.0)
        for q in range(len(K) - 1):
            if K[q][0] <= u <= K[q + 1][0]: break
        p = ss5((u - K[q][0]) / max(1e-6, K[q + 1][0] - K[q][0]))
        A, B = s.key_at(q, j), s.key_at(q + 1, j)
        lw = np.exp(np.log(A[2]) * (1 - p) + np.log(B[2]) * p)
        f = p if abs(A[2] - B[2]) < 1 else (1 / lw - 1 / A[2]) / (1 / B[2] - 1 / A[2])   # zoom towards the point
        lw *= 1 - 0.035 * u   # very slow continuous push, keeps holds alive
        return (A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f, lw), (q + 1, p)
    def frame(s, j=None):
        j = s.i if j is None else j; s.i = j + 1; fi = s.pos(j)
        im = s.image(fi); (cx, cy, w), (q, p) = s.cam(j); sc = W / w
        x0, y0, x1, y1 = s.box
        X0 = max(0, int(np.ceil((x0 - cx) * sc + W / 2))); X1 = min(W, int(np.floor((x1 - cx) * sc + W / 2)))
        Y0 = max(0, int(np.ceil((y0 - cy) * sc + H / 2))); Y1 = min(H, int(np.floor((y1 - cy) * sc + H / 2)))
        bx = (cx + (X0 - W / 2) / sc, cy + (Y0 - H / 2) / sc, cx + (X1 - W / 2) / sc, cy + (Y1 - H / 2) / sc)
        fg = im.resize((X1 - X0, Y1 - Y0), Image.LANCZOS, box=bx).filter(SHARP)
        if X0 > 0 or Y0 > 0 or X1 < W or Y1 < H: out = Image.new('RGB', (W, H)) if s.sp.get('black') else blurfill(im.crop(s.box).reduce(8))
        else: out = Image.new('RGB', (W, H))
        out.paste(fg, (X0, Y0))
        ring = None
        if q in s.sp.get('ring', []) and p < 0.9:   # mark the hiding place while the camera travels to it
            kx, ky, kw = s.key_at(q, j); kh = kw * 0.42
            r = ((kx - kw * 0.28 - cx) * sc + W / 2, (ky - kh / 2 - cy) * sc + H / 2, (kx + kw * 0.28 - cx) * sc + W / 2, (ky + kh / 2 - cy) * sc + H / 2)
            r = (max(14, r[0]), max(14, r[1]), min(W - 14, r[2]), min(H - 14, r[3]))
            if r[2] - r[0] > 40 and r[3] - r[1] > 40: ring = (r, 1 - p / 0.9, j / max(1, s.n - 1))
        ts = s.sp['a'] + fi / FPS
        return out, ring, ts, (cx, cy, w)
SHARP = ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2)
def blurfill(small):
    bg = small.resize((int(small.width * H / small.height), H), Image.BILINEAR); x = (bg.width - W) // 2; bg = bg.crop((x, 0, x + W, H))
    bg = bg.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    return Image.eval(bg, lambda v: int(v * 0.45))

def pop(t, d=0.22):
    if t <= 0: return 0
    if t >= d: return 1.0
    u = t / d - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2
def place(ov, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1.0: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def eye(size):   # eye icon
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size / 2; r = size * 0.42
    d.ellipse((c - r, c - r * 0.6, c + r, c + r * 0.6), fill=(255, 255, 255), outline=INK, width=int(size * 0.08)); d.ellipse((c - r * 0.38, c - r * 0.38, c + r * 0.38, c + r * 0.38), fill=INK); return im
def tag(text, size=74, icon=True, fill=YEL, fg=INK):
    f = BI(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    while tw > W - 300: size -= 4; f = BI(size); tw = d.textlength(text, font=f)
    ic = int(size * 1.1) if icon else 0; im = Image.new('RGBA', (int(tw) + 80 + ic, size + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(18, 4), (im.width - 4, 4), (im.width - 18, im.height - 4), (4, im.height - 4)], fill=fill + (245,))
    if icon: im.alpha_composite(eye(ic), (28, (im.height - ic) // 2))
    d.text((42 + ic + tw / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor='mm')
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (30, 42), im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im, (30, 30)); return sh
def chip(text, size=38):
    f = BK(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 70, size + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=12, fill=(0, 0, 0, 170)); d.ellipse((18, im.height / 2 - 8, 34, im.height / 2 + 8), fill=RED)
    d.text((46, im.height / 2), text, font=f, fill=(255, 255, 255), anchor='lm'); return im
def big3d(text, size, stops, glow):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cover.text3d(im, H // 2, text, size, stops, glow=glow); return im.crop(im.getbbox())
WHITE = [(255, 255, 255), (225, 215, 255), (150, 130, 235)]; GOLD = [(255, 250, 170), (255, 205, 40), (255, 120, 20)]
CAP = {sg['id']: tag(sg['cap'], icon=sg['id'] not in ('s00', 's07')) for sg in segs}
HOOK = big3d('ЭТО НЕ КИНО', 170, WHITE, (255, 62, 150))
LOGO = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); LOGO = LOGO.resize((int(LOGO.width * 240 / LOGO.height), 240))
SUB = tag('ПОДПИШИСЬ', 92, icon=False, fill=RED, fg=(255, 255, 255))
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = Image.new('L', (1, H)); [g.putpixel((0, y), int(90 * max(0, 1 - y / 500) + 150 * max(0, (y - 1450) / 470) ** 1.2)) for y in range(H)]; SHADE.putalpha(g.resize((W, H)))
groups = []
for sg in segs:
    cur = []
    for w in sg['disp']:
        if cur and (len(cur) >= 3 or len(' '.join(x[0] for x in cur + [w])) > 20): groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
FC = BI(74); capcache = {}
def caption(gi, wi):
    if (gi, wi) in capcache: return capcache[(gi, wi)]
    g = groups[gi]; txt = [w[0].upper() for w in g]; d = ImageDraw.Draw(Image.new('L', (1, 1))); f = FC; sp = d.textlength(' ', font=f)
    ws = [d.textlength(x, font=f) for x in txt]; tw = sum(ws) + sp * (len(ws) - 1)
    if tw > W - 80: f = BI(int(74 * (W - 80) / tw)); ws = [d.textlength(x, font=f) for x in txt]; sp = d.textlength(' ', font=f); tw = sum(ws) + sp * (len(ws) - 1)
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = (W - tw) / 2
    for j, (s_, w_) in enumerate(zip(txt, ws)):
        hot = j == wi or any(c.isdigit() for c in s_)
        dd.text((x, 85), s_, font=f, fill=YEL if hot else (255, 255, 255), anchor='lm', stroke_width=9, stroke_fill=(0, 0, 0)); x += w_ + sp
    capcache[(gi, wi)] = im; return im
CAPY = 1590
def fmt(ts): return f"{int(ts // 60)}:{int(ts % 60):02d}"
def overlay(t, sg, sh, ring, ts, k):
    ov = SHADE.copy(); d = ImageDraw.Draw(ov)
    if ring:
        (x0, y0, x1, y1), al, u = ring; pul = 1 + 0.035 * np.sin(u * 28); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * pul + 10, (y1 - y0) / 2 * pul + 10
        a = int(255 * min(1, al * 1.6))
        for wd, col in ((16, (0, 0, 0, a // 2)), (8, RED + (a,))): d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=26, outline=col, width=wd)
    st = t - sg['t']; sid = sg['id']
    if sid == 's00': place(ov, HOOK, W / 2, 1220, pop(st))
    else: place(ov, CAP[sid], W / 2, 300, pop(st))
    if sid == 's07': place(ov, LOGO, W / 2, 820, pop(st - 0.15)); place(ov, SUB, W / 2, 1120, pop(st - 1.0))
    if ts is not None and sid != 's07':
        place(ov, chip(f"{SRC[sh['spec']['src']][2]} · {fmt(ts)}" + (' · ЗАМЕДЛЕНО' if k > 1.3 else '')), W / 2, 420 if sid != 's00' else 300)
    for gi, gr in enumerate(groups):
        if gr[0][1] - 0.05 <= t <= gr[-1][2] + 0.2:
            wi = max([j for j, w in enumerate(gr) if w[1] - 0.05 <= t] or [0]); place(ov, caption(gi, wi), W / 2, CAPY); break
    return ov
def seg_at(t):
    cur = segs[0]
    for sg in segs:
        if t >= sg['t'] - 0.08: cur = sg
    return cur

COVER = os.path.splitext(OUT)[0] + '_cover.jpg'
if SHEET:   # wide start, mid and landed frames of every shot, with overlays, to check at phone size
    tiles = []
    for sh in shots:
        src = Shot(sh)
        for q in (0.02, 0.5, 0.97):
            j = int(q * (sh['n'] - 1)); fr, ring, ts, _ = src.frame(j); tt = (sh['f0'] + j) / FPS
            im = fr.convert('RGBA'); im.alpha_composite(overlay(tt, seg_at(tt), sh, ring, ts, sh['k'])); tiles.append(im.convert('RGB').resize((270, 480)))
        del src
    cols = 9; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 270, rows * 480))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(os.path.splitext(OUT)[0] + '_sheet.jpg', quality=82); print('sheet', [(sh['seg'], sh['k'], sh['n']) for sh in shots]); sys.exit()

ONLY = [int(x) for x in sys.argv[sys.argv.index('--shots') + 1].split(',')] if '--shots' in sys.argv else None
if ONLY:   # quick test of a few shots: frames back to back, mini timeline with shifted f0
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    mini = []; fi = 0
    for k in ONLY:
        sh = shots[k]; src = Shot(sh); mini.append({**sh, 'f0': fi})
        for j in range(sh['n']):
            fr, ring, ts, _ = src.frame(j); t = (sh['f0'] + j) / FPS; im = fr.convert('RGBA'); im.alpha_composite(overlay(t, seg_at(t), sh, ring, ts, sh['k'])); enc.stdin.write(im.convert('RGB').tobytes()); fi += 1
        del src
    enc.stdin.close(); enc.wait(); json.dump(dict(shots=mini), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), default=str); sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', OUT + '.video.mp4'], stdin=subprocess.PIPE)
camlog = []; fi = 0
if not os.path.exists(COVER):
    cs = next(x for x in shots if x['seg'] == 's01' and x['spec']['a'] < 21); src = Shot(cs); src.frame(int(cs['n'] * 0.92))[0].save('/tmp/details_cover_frame.png'); del src
    cover.make3(COVER, '/tmp/details_cover_frame.png', 'ДЕТАЛИ', 'GTA 6', 'ЧЕЛЮСТЬ ОТВИСЛА')
coverim = Image.open(COVER).convert('RGB').resize((W, H))
while fi < shots[0]['f0']: enc.stdin.write(coverim.tobytes()); camlog.append([-1, 0, 0, 0]); fi += 1
for k, sh in enumerate(shots):
    if fi < sh['f0']: raise SystemExit('gap')
    src = Shot(sh)
    for j in range(sh['n']):
        t = fi / FPS; fr, ring, ts, cm = src.frame(j); camlog.append([k, *cm])
        if True:
            im = fr.convert('RGBA')
            if j < 3 and k > 0: im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.18 * (1 - j / 3))
            im.alpha_composite(overlay(t, seg_at(t), sh, ring, ts, sh['k'])); out = im.convert('RGB')
        enc.stdin.write(out.tobytes()); fi += 1
    del src; print(k, sh['seg'], sh['k'], sh['n'], flush=True)
enc.stdin.close(); enc.wait(); json.dump(camlog, open(os.path.splitext(OUT)[0] + '.cam.json', 'w')); print('frames', fi, 'dur', fi / FPS)
