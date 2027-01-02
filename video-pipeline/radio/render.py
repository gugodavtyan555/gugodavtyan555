"""«Самое дикое на радио GTA 6» Short renderer (copy of pc/render.py: station pills that switch on the named word, credit chips, word-timed 3D slams) (1080x1920, 30 fps) — viral story format:
fast cuts on official Rockstar footage, full shot then perfectly smooth zoom (camera code from details/render.py),
word-by-word captions with yellow/pink key words, small game-UI overlays (trust meter, wanted stars, pills).
usage: render.py WORKDIR OUT.mp4 [--sheet] [--shots i,j]
WORKDIR: tts/<id>.wav(+.words.json), dl/GTAVI_*.mp4, dl/shz/People/... screenshots"""
import sys, os, json, subprocess, hashlib, math, numpy as np, soundfile as sf
ZCAP = 0.5   # max zoom speed, ln(width) per second
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30; SW, SH = 1920, 1080; DL = WD + '/dl/'; CACHE = WD + '/cache/'; os.makedirs(CACHE, exist_ok=True)
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s); BK = lambda s: ImageFont.truetype(FD + 'InterDisplay-Black.otf', s)
INK = (10, 12, 20); YEL = (255, 214, 40); RED = (255, 48, 64); TEAL = (40, 230, 210)
SRC = {'A': (DL + 'A.mp4', (0, 0, 3840, 2160), 'ТРЕЙЛЕР 1'), 'T': (DL + 'T.mp4', (0, 216, 3840, 1944), 'ТРЕЙЛЕР 2'),
       'L': (DL + 'L.mp4', (214, 120, 3626, 2040), 'ТРЕЙЛЕР К ВЫХОДУ'), 'O': (DL + 'O.mp4', (0, 0, 3840, 2160), 'OUT NOW'), 'X': (DL + 'X.mp4', (0, 0, 3840, 2160), 'ГЕЙМПЛЕЙ ROCKSTAR'),
       'V': (DL + 'V.mp4', (0, 0, 3840, 2160), 'ROCKSTAR'), 'Y': (DL + 'Y.mp4', (0, 0, 3840, 2160), 'ROCKSTAR'), 'C': (DL + 'C.mp4', (0, 0, 3840, 2160), 'ROCKSTAR')}   # V = Boobie_Ike_Video_Clip, 2160x2160 scaled+cropped to 16:9
def IMG(rel): return ('I', DL + rel)   # any still, fitted into 3840x2160 (cover crop keeps the aspect)
WIDE = None   # key centre placeholder = whole frame
# shot: dict(src, a, b, keys=[(u, cx, cy, w, track?)...], ring=index of keys that get the red marker, align='mid'|'start'|'end')
#   u = position in the shot 0..1 where the camera reaches that key; w = source pixels across the 1080-px output width
#   (3840 = whole frame). track=True: key point follows the picture (optical flow) — coordinates are at the shot start.
exec(open(os.path.join(HERE, 'plan.py')).read())   # PLAN, ANCH
S = json.load(open(os.path.join(HERE, 'script.json')))
# cut to the next shot exactly when the line names what it shows (stem of the word)
T0 = 0.15; GAP = 0.10
segs = []; t = T0
for s in S:
    d = sf.info(f"{WD}/tts/{s['id']}.wav").duration; words = json.load(open(f"{WD}/tts/{s['id']}.wav.words.json"))
    jt = ''; pos = []
    for w, a, b in words: w = w.strip(); st = len(jt) + (1 if jt else 0); jt += (' ' if jt else '') + w; pos += [(st, a), (len(jt), b)]
    xs = np.array([p[0] / len(jt) for p in pos]); ys = np.array([p[1] for p in pos]); disp = s['disp'].replace('*', ''); dw = []; i = 0
    hot = [tok.startswith('*') or tok.endswith('*') or tok.rstrip('.,!?:—').endswith('*') for tok in s['disp'].split(' ')]; inkey = False
    for qi, tok in enumerate(s['disp'].split(' ')):
        st_ = tok.startswith('*'); hot[qi] = inkey or st_
        if st_: inkey = True
        if tok.rstrip('.,!?:;—').endswith('*'): inkey = False
    for tok in disp.split(' '):
        st = disp.index(tok, i); i = st + len(tok)
        dw.append((tok, t + float(np.interp(st / len(disp), xs, ys)), t + float(np.interp(i / len(disp), xs, ys)), hot[len(dw)]))
    ww = [(w.strip(), t + a, t + b) for w, a, b in words]
    segs.append(dict(id=s['id'], t=t, d=d, words=ww, disp=dw)); t += d + GAP
TOT = t + 1.3
shots = []
for i, sg in enumerate(segs):
    a = T0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    pl = PLAN[sg['id']]; L = [p['b'] - p['a'] for p in pl]; acc = a; cuts = [a]
    for k in range(len(pl) - 1): acc += (b - a) * L[k] / sum(L); cuts.append(acc)
    cuts.append(b)
    for _ in range(len(pl)):   # repeat: an anchor blocked by a not-yet-anchored neighbour gets placed too
      for k, (stem, dt) in ANCH.get(sg['id'], {}).items():
        if k >= len(pl): continue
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
        sp = sh['spec']; s.sh = sh; s.sp = sp; s.k = sh['k']; s.n = sh['n']; dur = sp['b'] - sp['a']
        if isinstance(sp['src'], tuple):
            s.path = sp['src'][1]; s.box = (0, 0, 3840, 2160); s.label = ''; from PIL import ImageOps; s.fr = [np.asarray(ImageOps.fit(Image.open(s.path).convert('RGB'), (3840, 2160), Image.LANCZOS, centering=sp.get('fc', (0.5, 0.5)))).tobytes()]
        else:
            s.path, s.box, s.label = SRC[sp['src']]; s.fr = decode(s.path, sp['a'], dur, 'null', 3840, 2160)
        m = len(s.fr); span = (s.n - 1) / s.k + 1   # source frames needed
        if sp.get('still'): s.fr += [s.fr[-1]] * max(0, int(np.ceil(span)) - m); m = len(s.fr)
        assert m >= span - 1e-6, (sh['seg'], m, span)
        al = sp.get('align', 'mid'); s.o = 0.0 if al == 'start' else (m - span if al == 'end' else (m - span) / 2)   # first source position
        if float(s.k).is_integer(): s.o = float(np.floor(s.o * s.k + 1e-6)) / s.k   # land on real frames whenever possible
        s.keys = [list(k) for k in sp['keys']]; s.tr = {}; s.sflow = {}; s.small = None
        fw = s.box[2] - s.box[0] if not isinstance(sp['src'], tuple) else 3840   # cap the zoom speed (short shots otherwise 'snap')
        for kk in s.keys:
            if not sp.get('nocap') and len(kk) > 3 and kk[3] and math.log(fw / kk[3]) > ZCAP * s.n / FPS * 0.88: kk[3] = fw / math.exp(ZCAP * s.n / FPS * 0.88)
        tk = [i for i, k in enumerate(s.keys) if k[1] is not None and k[4]]
        if tk or s.k > 1: s.small = [np.frombuffer(f, np.uint8).reshape(SH, SW, 3) for f in decode(s.path, sp['a'], dur, f'scale={SW}:{SH}', SW, SH)[:m]]
        if tk and 'path' in sp:   # measured path of the detail (template match per source frame): (t, x, y) in 4K pixels
            from scipy.signal import savgol_filter
            P = np.array([p[:3] for p in json.load(open(os.path.join(HERE, sp['path'])))]); P[:, 1] = savgol_filter(P[:, 1], 9, 2); P[:, 2] = savgol_filter(P[:, 2], 9, 2)
            for i in tk:
                ts_ = [sp['a'] + s.pos(j) / FPS for j in range(s.n)]
                s.tr[i] = np.stack([np.interp(ts_, P[:, 0], P[:, 1]) - s.keys[i][1], np.interp(ts_, P[:, 0], P[:, 2]) - s.keys[i][2]], 1)
        elif tk:
            import cv2
            g = [cv2.cvtColor(s.small_image(s.pos(j)), cv2.COLOR_RGB2GRAY) for j in range(s.n)]
            tpos = (sp['tref'] - sp['a']) * FPS if 'tref' in sp else s.o   # key coordinates were measured at tref
            ref = int(np.argmin([abs(s.pos(j) - tpos) for j in range(s.n)]))
            s.g = g
            for i in tk: s.tr[i] = track(g, 3840 / SW, (s.keys[i][1], s.keys[i][2]), ref=ref, R=70 if s.keys[i][4] is True else s.keys[i][4], sigma=sp.get('sigma', 0.7))
        x0, y0, x1, y1 = s.box; s.full = ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0)
        lum = float(np.frombuffer(s.fr[len(s.fr) // 2], np.uint8).reshape(2160, 3840, 3)[::16, ::16].mean())   # lift dark shots so they read at phone size
        gm = 0.7 if lum < 55 else (0.82 if lum < 80 else 1.0); s.lut = None if gm == 1.0 else [int(255 * (v / 255) ** gm) for v in range(256)] * 3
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
        if s.sp.get('free'): cx = min(max(cx, x0 + w / 2), x1 - w / 2)   # free: fill the width, but may show blur above the picture
        if not s.sp.get('black') and not s.sp.get('free'):
            cx = min(max(cx, x0 + w / 2), x1 - w / 2)
            cy = min(max(cy, y0 + h / 2), y1 - h / 2) if h <= y1 - y0 else (y0 + y1) / 2
        if idx in s.tr:   # then follow the detail without any clamping, so the lock is never broken
            tr = s.tr[idx][min(j, len(s.tr[idx]) - 1)]; cx += float(tr[0]); cy += float(tr[1])
        return cx, cy, w
    def mark_at(s, idx, j):
        """where the hidden detail really is (key point + measured motion, never clamped like the camera)."""
        k = s.keys[idx]; cx, cy, w = k[1], k[2], k[3]
        if s.sp.get('mark'): cx, cy = s.sp['mark']
        if idx in s.tr: tr = s.tr[idx][min(j, len(s.tr[idx]) - 1)]; cx += float(tr[0]); cy += float(tr[1])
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
        if s.lut: fg = fg.point(s.lut)
        if X0 > 0 or Y0 > 0 or X1 < W or Y1 < H: out = Image.new('RGB', (W, H)) if s.sp.get('black') else blurfill(im.crop(s.box).reduce(8))
        else: out = Image.new('RGB', (W, H))
        out.paste(fg, (X0, Y0))
        ring = None
        if q in s.sp.get('ring', []) and (p < 0.9 or s.sp.get('ringhold')):   # mark the hiding place while the camera travels to it
            kx, ky, kw = s.mark_at(q, j); rx, ry = s.sp.get('rbox', (0.28, 0.21)); kh = kw * ry * 2
            r = ((kx - kw * rx - cx) * sc + W / 2, (ky - kh / 2 - cy) * sc + H / 2, (kx + kw * rx - cx) * sc + W / 2, (ky + kh / 2 - cy) * sc + H / 2)
            r = (max(14, r[0]), max(14, r[1]), min(W - 14, r[2]), min(H - 14, r[3]))
            if r[2] - r[0] > 40 and r[3] - r[1] > 40: ring = (r, 1.0 if s.sp.get('ringhold') else 1 - p / 0.9, j / max(1, s.n - 1))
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
WHITE = [(255, 255, 255), (225, 215, 255), (150, 130, 235)]
PINK = (255, 60, 170); GREEN = (60, 230, 120)
def icon(kind, size, col=INK):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s_ = size; lw = max(3, int(s_ * 0.09))
    if kind == 'warn':
        d.polygon([(s_ / 2, s_ * 0.08), (s_ * 0.95, s_ * 0.9), (s_ * 0.05, s_ * 0.9)], outline=col, width=lw); d.line((s_ / 2, s_ * 0.36, s_ / 2, s_ * 0.62), fill=col, width=lw); d.ellipse((s_ / 2 - lw * 0.7, s_ * 0.7, s_ / 2 + lw * 0.7, s_ * 0.7 + lw * 1.4), fill=col)
    elif kind == 'heart':
        r = s_ * 0.26; d.ellipse((s_ * 0.06, s_ * 0.14, s_ * 0.06 + 2 * r, s_ * 0.14 + 2 * r), fill=col); d.ellipse((s_ * 0.94 - 2 * r, s_ * 0.14, s_ * 0.94, s_ * 0.14 + 2 * r), fill=col)
        d.polygon([(s_ * 0.08, s_ * 0.44), (s_ * 0.92, s_ * 0.44), (s_ / 2, s_ * 0.92)], fill=col)
    elif kind == 'cash':
        d.rounded_rectangle((s_ * 0.04, s_ * 0.22, s_ * 0.96, s_ * 0.78), radius=int(s_ * 0.08), outline=col, width=lw); d.text((s_ / 2, s_ / 2), '$', font=BK(int(s_ * 0.5)), fill=col, anchor='mm')
    elif kind == 'disk':
        d.rounded_rectangle((s_ * 0.1, s_ * 0.18, s_ * 0.9, s_ * 0.82), radius=int(s_ * 0.1), outline=col, width=lw); d.ellipse((s_ * 0.66, s_ * 0.62, s_ * 0.78, s_ * 0.74), fill=col); d.line((s_ * 0.22, s_ * 0.36, s_ * 0.78, s_ * 0.36), fill=col, width=lw)
    elif kind == 'note':
        d.rectangle((s_ * 0.18, s_ * 0.08, s_ * 0.82, s_ * 0.92), outline=col, width=lw); [d.line((s_ * 0.3, s_ * y, s_ * 0.7, s_ * y), fill=col, width=max(2, lw // 2)) for y in (0.32, 0.5, 0.68)]
    elif kind == 'x':
        d.line((s_ * 0.18, s_ * 0.18, s_ * 0.82, s_ * 0.82), fill=col, width=lw + 2); d.line((s_ * 0.82, s_ * 0.18, s_ * 0.18, s_ * 0.82), fill=col, width=lw + 2)
    elif kind == 'check':
        d.line((s_ * 0.14, s_ * 0.52, s_ * 0.4, s_ * 0.78, s_ * 0.88, s_ * 0.22), fill=col, width=lw + 3, joint='curve')
    elif kind == 'mic':
        d.rounded_rectangle((s_ * 0.36, s_ * 0.06, s_ * 0.64, s_ * 0.58), radius=int(s_ * 0.14), fill=col); d.arc((s_ * 0.24, s_ * 0.24, s_ * 0.76, s_ * 0.72), 0, 180, fill=col, width=lw); d.line((s_ / 2, s_ * 0.72, s_ / 2, s_ * 0.9), fill=col, width=lw)
    elif kind == 'boat':
        d.polygon([(s_ * 0.05, s_ * 0.6), (s_ * 0.95, s_ * 0.6), (s_ * 0.78, s_ * 0.86), (s_ * 0.2, s_ * 0.86)], fill=col); d.rectangle((s_ * 0.3, s_ * 0.38, s_ * 0.62, s_ * 0.6), outline=col, width=lw)
    return im
def star(size, on):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size / 2
    pts = [(c + (size * (0.48 if k % 2 == 0 else 0.2)) * np.sin(k * np.pi / 5), c - (size * (0.48 if k % 2 == 0 else 0.2)) * np.cos(k * np.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=(255, 255, 255, 255) if on else (0, 0, 0, 120), outline=(0, 0, 0, 255), width=4); return im
def tag(text, size=60, ic=None, fill=YEL, fg=INK):
    f = BI(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    while tw > W - 300: size -= 4; f = BI(size); tw = d.textlength(text, font=f)
    isz = int(size * 1.05) if ic else 0; im = Image.new('RGBA', (int(tw) + 76 + (isz + 14 if ic else 0), size + 46), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, im.width - 4, im.height - 4), radius=(size + 40) // 2, fill=fill + (245,), outline=(0, 0, 0, 255), width=5)
    if ic: im.alpha_composite(icon(ic, isz, fg), (34, (im.height - isz) // 2))
    d.text((38 + (isz + 14 if ic else 0) + tw / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor='mm')
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (30, 40), im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (30, 30)); return sh
def chip(text, size=40):
    f = BK(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    while tw > W - 110: size -= 2; f = BK(size); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 50, size + 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=12, fill=(0, 0, 0, 175)); d.text((25, im.height / 2), text, font=f, fill=(255, 255, 255), anchor='lm'); return im
RED_ = (235, 40, 55)
W_ = (255, 255, 255)
PILL = {'s00': tag('РАДИО GTA 6', 66, 'mic'), 's01': tag('20+ СТАНЦИЙ', 70, None), 's02': tag('THE CHAMBER 106.6', 62, 'mic', RED_, W_),
        's03': tag('BACK COUNTRY RADIO', 60, 'mic'), 's04': tag('ТОК-РАДИО THE WIPE', 60, 'mic', RED_, W_), 's05': tag('АМБРОЗИЯ', 68, None),
        's06': tag('ПОДКАСТ', 70, 'mic'), 's07': tag('ПОВОРОТ', 72, 'warn', RED_, W_), 's08': tag('ТВОЯ СТАНЦИЯ?', 68, None)}
PILL2 = {'s00': ('бет', tag('COCOTEO FM', 66, 'mic', PINK, W_)), 's01': ('подкаст', tag('ПОДКАСТЫ', 66, 'mic', RED_, W_)),
         's03': ('вайс', tag('VICE CITY FM', 64, 'mic', PINK, W_)), 's04': ('джейсон', tag('ТОК-РАДИО WKTT', 62, 'mic', RED_, W_)),
         's05': ('реклам', tag('РЕКЛАМА ПО РАДИО', 60, 'warn', RED_, W_)), 's06': ('назван', tag('18+', 80, 'x', RED_, W_)),
         's07': ('калейдоскоп', tag('KALEIDOSCOPE FM', 62, 'mic'))}
SUBP = {'s00': chip('BAD BUNNY = ВЕДУЩИЙ EL MARTILLO • ТИТРЫ ROCKSTAR'), 's01': chip('РАДИО И ПОДКАСТЫ — ДАЖЕ ПЕШКОМ, В НАУШНИКАХ'),
        's02': chip('DJ KERRY И DJ TOM • ТИТРЫ ROCKSTAR'), 's03': chip('DELTA DAWNE = LANA DEL REY • DJ AL = «WEIRD AL»'),
        's04': chip('ASK DR. NITA = ANITTA • WKTT = JASON SUDEIKIS'), 's05': chip('ВЫБОРЫ МЭРА В АМБРОЗИИ'),
        's06': chip('ВЕДУЩИЕ: CHLOE FINEMAN И SARAH SHERMAN'), 's07': chip('DJ DICKY = JEREMY IRONS • ТИТРЫ ROCKSTAR')}
LOGO = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); LOGO = LOGO.resize((int(LOGO.width * 220 / LOGO.height), 220))
SUB = tag('ПОДПИШИСЬ', 84, None, RED_, (255, 255, 255))
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = Image.new('L', (1, H)); [g.putpixel((0, y), int(110 * max(0, 1 - y / 560) + 120 * max(0, (y - 1300) / 620) ** 1.3)) for y in range(H)]; SHADE.putalpha(g.resize((W, H)))
RANK = {}
BIG = [('s01', '20', big3d('20+', 300, WHITE, (255, 40, 70))), ('s07', 'оскар', big3d('«ОСКАР»', 210, WHITE, (255, 190, 40)))]
def wtime(sid, stem):
    sg = next(x for x in segs if x['id'] == sid); return next((w[1] for w in sg['words'] if w[0].lower().strip('.,!?—–«»: ').startswith(stem)), sg['t'])
def seg_t(sid, end=False):
    sg = next(x for x in segs if x['id'] == sid); return sg['t'] + (sg['d'] if end else 0)
# slider meter: «МИЛАЯ <-> ОПАСНАЯ» in the hook (jumps right on «второе»), «ПРОФИ <-> ПСИХ» in the twist (left on «сдерживаешься», right on «палишь»)
SL = []
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def slider(t):
    for t0, t1, title, lo, hi, ks in SL:
        if not (t0 <= t <= t1): continue
        p = ks[0][1]
        for (ta, pa), (tb, pb) in zip(ks, ks[1:]):
            if t >= tb: p = pb
            elif t > ta: p = pa + (pb - pa) * ease((t - ta) / (tb - ta)); break
        Wd, Hd = 780, 150; im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, Wd - 1, Hd - 1), radius=26, fill=(0, 0, 0, 165))
        d.text((Wd / 2, 30), title, font=BK(30), fill=(255, 255, 255), anchor='mm')
        x0, x1, y = 40, Wd - 40, 84
        for x in range(x0, x1):
            u = (x - x0) / (x1 - x0); col = tuple(int(GREEN[i] * (1 - u) + RED_[i] * u) for i in range(3)); d.line((x, y - 9, x, y + 9), fill=col + (255,))
        cx = x0 + p * (x1 - x0); d.ellipse((cx - 20, y - 20, cx + 20, y + 20), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=4)
        d.text((x0, 124), lo, font=BK(28), fill=GREEN if p < 0.5 else (200, 200, 200), anchor='lm'); d.text((x1, 124), hi, font=BK(28), fill=RED_ if p >= 0.5 else (200, 200, 200), anchor='rm')
        return im
    return None
def trust(t): return slider(t)
def sl_on(t): return max([x[0] for x in SL if x[0] <= t] or [0])
TRUST_DROP = 1e9
def shake(t, t0): return 8 * np.sin((t - t0) * 60) * max(0, 1 - (t - t0) / 0.5) if t > t0 else 0
groups = []
for sg in segs:
    cur = []
    for w in sg['disp']:
        if cur and (len(cur) >= 2 or len(' '.join(x[0] for x in cur + [w])) > 15): groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
capcache = {}; HOTC = [YEL, PINK]; hotn = 0; GCOL = {}
for gi, gr in enumerate(groups):
    if any(w[3] for w in gr): GCOL[gi] = HOTC[hotn % 2]; hotn += 1
def caption(gi):
    if gi in capcache: return capcache[gi]
    g = groups[gi]; txt = [w[0].upper() for w in g]; d = ImageDraw.Draw(Image.new('L', (1, 1))); sz = 92; f = BI(sz); sp = d.textlength(' ', font=f)
    ws = [d.textlength(x, font=f) for x in txt]; tw = sum(ws) + sp * (len(ws) - 1)
    if tw > W - 90: sz = int(92 * (W - 90) / tw); f = BI(sz); ws = [d.textlength(x, font=f) for x in txt]; sp = d.textlength(' ', font=f); tw = sum(ws) + sp * (len(ws) - 1)
    im = Image.new('RGBA', (W, 190), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = (W - tw) / 2
    for j, (s_, w_) in enumerate(zip(txt, ws)):
        dd.text((x, 95), s_, font=f, fill=GCOL.get(gi, YEL) if g[j][3] else (255, 255, 255), anchor='lm', stroke_width=10, stroke_fill=(0, 0, 0)); x += w_ + sp
    capcache[gi] = im; return im
CAPY = 1200
def overlay(t, sg, sh, ring, ts, k):
    ov = SHADE.copy(); d = ImageDraw.Draw(ov)
    if ring:
        (x0, y0, x1, y1), al, u = ring; pul = 1 + 0.035 * np.sin(u * 28); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * pul + 10, (y1 - y0) / 2 * pul + 10
        a = int(255 * min(1, al * 1.6))
        for wd, col in ((16, (0, 0, 0, a // 2)), (8, RED + (a,))): d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=26, outline=col, width=wd)
    st = t - sg['t']; sid = sg['id']
    if sid in PILL2 and t >= wtime(sid, PILL2[sid][0]) - 0.1: place(ov, PILL2[sid][1], W / 2, 330, pop(t - wtime(sid, PILL2[sid][0]) + 0.1))
    elif sid in PILL: place(ov, PILL[sid], W / 2, 330, pop(st))
    if sid in RANK and st < 1.1: place(ov, RANK[sid], W / 2, 760, pop(st + 0.04, 0.2) * (1.0 + 0.06 * st), min(1, (1.1 - st) / 0.25))
    if sid in SUBP: place(ov, SUBP[sid], W / 2, 440, pop(st - 0.25))
    for bs, stem, bim in BIG:
        if bs == sid:
            tb = t - wtime(bs, stem) + 0.05
            if 0 <= tb < 1.3: place(ov, bim, W / 2, 800, pop(tb, 0.2) * (1.0 + 0.05 * tb), min(1, (1.3 - tb) / 0.25))
    tr = trust(t)
    if tr is not None:
        dy = shake(t, TRUST_DROP)
        place(ov, tr, W / 2 + dy, 545, min(1, (t - sl_on(t)) / 0.25))
    if t > TOT - 2.6: place(ov, LOGO, W / 2, 640, pop(t - (TOT - 2.6))); place(ov, SUB, W / 2, 880, pop(t - (TOT - 2.2)))
    for gi, gr in enumerate(groups):
        if gr[0][1] - 0.04 <= t <= gr[-1][2] + 0.12 or (gi + 1 < len(groups) and gr[0][1] - 0.04 <= t < groups[gi + 1][0][1] - 0.04 and t <= gr[-1][2] + 0.5):
            place(ov, caption(gi), W / 2, sh['spec'].get('capy', CAPY) if isinstance(sh, dict) else CAPY, pop(t - gr[0][1] + 0.04, 0.12)); break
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
    enc.stdin.close(); enc.wait(); json.dump(dict(shots=mini), open(os.path.splitext(OUT)[0] + '.mini.json', 'w'), default=str); sys.exit()
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', OUT + '.video.mp4'], stdin=subprocess.PIPE)
camlog = []; fi = 0
if not os.path.exists(COVER):
    cs = shots[COVER_SHOT]; src = Shot(cs); src.frame(int(cs['n'] * 0.9))[0].save('/tmp/hd_cover_frame.png'); del src
    cover.make3(COVER, '/tmp/hd_cover_frame.png', *COVER_TEXT)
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
