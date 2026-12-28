"""«GTA 6 спустя месяц после релиза» — long 16:9 renderer (1920x1080, 30 fps), chaptered, smooth virtual-camera zooms.
Each shot opens on the whole picture, then (where a detail matters) the camera glides into it using the native 4K pixels.
Camera = float centre + float width, every output pixel mapped exactly (PIL resize with a float source box),
smootherstep (C2) easing, log-scale zoom-to-point; every output frame is one real source frame (no blending, no slow-mo).
usage: render.py WORKDIR OUT.mp4 [--sheet] [--part K/N] [--shots i,j]
WORKDIR: tts/<id>.wav + .words.json, dl/*.mp4"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
cover.W, cover.H = 1920, 1080   # text3d() reads the module globals at call time
from plan import PLAN, FX, CHAPTERS, ANCH
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1920, 1080, 30; DL = WD + '/dl/'
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s); BK = lambda s: ImageFont.truetype(FD + 'InterDisplay-Black.otf', s)
INK = (10, 12, 20); YEL = (255, 214, 40); RED = (255, 48, 64); PINK = (255, 62, 150)
SRC = {'A': (DL + 'GTAVI_Trailer_1.mp4', (0, 0, 3840, 2160), 'ТРЕЙЛЕР 1'),
       'T': (DL + 'GTAVI_Trailer_2.mp4', (384, 216, 3456, 1944), 'ТРЕЙЛЕР 2'),
       'L': (DL + 'GTAVI_Launch_Trailer.mp4', (214, 120, 3626, 2040), 'ТРЕЙЛЕР К ВЫХОДУ'),
       'O': (DL + 'GTAVI_Out_Now.mp4', (0, 0, 3840, 2160), 'РОЛИК «OUT NOW»'),
       'X': (DL + 'GTAVI_An_Extended_Look.mp4', (0, 0, 3840, 2160), 'ГЕЙМПЛЕЙ ROCKSTAR')}
S = json.load(open(os.environ.get('SCRIPT', os.path.join(HERE, 'script.json'))))
GAP, CGAP, T0 = 0.22, 1.0, 0.0

# ---------- timeline ----------
segs = []; t = T0; prev_ch = None
for s in S:
    if prev_ch is not None and s['ch'] != prev_ch: t += CGAP
    d = sf.info(f"{WD}/tts/{s['id']}.wav").duration; words = json.load(open(f"{WD}/tts/{s['id']}.wav.words.json"))
    segs.append(dict(id=s['id'], ch=s['ch'], t=t, d=d, words=[(w.strip(), t + a, t + b) for w, a, b in words])); t += d + GAP; prev_ch = s['ch']
TOT = t + 2.2
STXT = {s['id']: s['text'] for s in S}
def word_t(sg, stem, nth=0):
    hits = [w for w in sg['words'] if w[0].lower().strip('.,!?—–«»:;"').startswith(stem)]
    if hits: return hits[min(nth, len(hits) - 1)][1]
    # ASR writes numbers as digits: find the word in the script and map its relative position onto the spoken words
    txt = STXT[sg['id']]; low = txt.lower(); i = low.find(stem)
    if i < 0 or not sg['words']: return None
    ws = sg['words']; lens = np.cumsum([0] + [len(w[0]) + 1 for w in ws]); fr = lens[:-1] / lens[-1]
    return float(np.interp(i / len(txt), fr, [w[1] for w in ws]))
shots = []
for i, sg in enumerate(segs):
    a = T0 if i == 0 else (sg['t'] - (CGAP if sg['ch'] != segs[i - 1]['ch'] else 0) - GAP / 2)
    b = TOT if i == len(segs) - 1 else (segs[i + 1]['t'] - (CGAP if segs[i + 1]['ch'] != sg['ch'] else 0) - GAP / 2)
    pl = PLAN[sg['id']]; cap = np.array([p['b'] - p['a'] - 0.07 for p in pl]); wt = np.minimum(cap, 6.0) * np.array([p.get('w', 1.0) for p in pl])
    D = b - a; d = np.zeros(len(pl)); free = np.ones(len(pl), bool)
    if cap.sum() < D: print('NOT ENOUGH FOOTAGE', sg['id'], round(cap.sum(), 2), '<', round(D, 2))
    for _ in range(len(pl)):   # water-filling: proportional to weight, never longer than the source window
        rest = D - d[~free].sum(); d[free] = rest * wt[free] / wt[free].sum(); over = free & (d > cap)
        if not over.any(): break
        d[over] = cap[over]; free &= ~over
    cuts = [a] + list(a + np.cumsum(d))[:-1] + [b]
    for k, (stem, dt) in ANCH.get(sg['id'], {}).items():
        wt = word_t(sg, stem)
        if wt is not None and cuts[k - 1] + 0.9 < wt + dt < cuts[k + 1] - 0.9: cuts[k] = wt + dt
    for k, sh in enumerate(pl): shots.append(dict(seg=sg['id'], ch=sg['ch'], a=cuts[k], b=cuts[k + 1], spec=sh))
for sh in shots:
    sh['f0'] = int(round(sh['a'] * FPS)); sh['f1'] = int(round(sh['b'] * FPS)); sh['n'] = sh['f1'] - sh['f0']
    sp = sh['spec']; have = int((sp['b'] - sp['a']) * FPS) - 1
    if have < sh['n']: print('SHORT', sh['seg'], sp['src'], sp['a'], 'need', round(sh['n'] / FPS, 2), 'have', round(have / FPS, 2))
NF = shots[-1]['f1']
fx = []   # timed overlays
for sg in segs:
    for e in FX.get(sg['id'], []):
        stem, kind, txt = e[0], e[1], e[2]; dur = e[3] if len(e) > 3 else 2.6
        t0 = sg['t'] + 0.05 if stem is None else word_t(sg, stem)
        if t0 is None: print('FX stem missing', sg['id'], stem); t0 = sg['t']
        fx.append(dict(t=t0 - 0.05, d=dur, kind=kind, txt=txt))
chap = []
for i, sg in enumerate(segs):
    if i and sg['ch'] != segs[i - 1]['ch'] and sg['ch'] in CHAPTERS: chap.append(dict(t=sg['t'] - CGAP + 0.1, ch=sg['ch'], title=CHAPTERS[sg['ch']]))
json.dump(dict(segs=segs, shots=shots, total=NF / FPS, chapters=chap, fx=fx), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1, default=str)
if '--plan' in sys.argv: print('total', round(NF / FPS, 1), 'shots', len(shots)); sys.exit()

# ---------- footage + camera ----------
def ss5(u): u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)
ZRATE = 0.28   # max zoom speed: |d ln(width)| per second of the move -> no snap zooms in short shots
def limit_keys(keys, D, full, sp):
    """short shots: drop the wide hold, and slow every move to at most ZRATE (the view then travels only part of the way)."""
    K = [(k[0], *(full if k[1] is None else k[1:])) for k in keys]; lim = False
    if D < 2.6 and len(K) > 2: K = [K[0], (1.0, *K[-1][1:])]; lim = True
    out = [K[0]]
    for a, b in zip(K, K[1:]):
        A = out[-1]; T = (b[0] - a[0]) * D; r = np.log(b[3] / A[3]); mx = ZRATE * max(T, 1e-3)
        if abs(r) > mx:
            f = mx / abs(r); lim = True
            b = (b[0], A[1] + (b[1] - A[1]) * f, A[2] + (b[2] - A[2]) * f, A[3] * np.exp(np.sign(r) * mx))
        out.append(b)
    return out, lim
class Shot:
    def __init__(s, sh, j0=0):
        sp = sh['spec']; s.sp = sp; s.n = sh['n']; s.path, s.box, s.label = SRC[sp['src']]
        x0, y0, x1, y1 = s.box; s.bw, s.bh = x1 - x0, y1 - y0
        span = s.n / FPS; have = sp['b'] - sp['a']; al = sp.get('align', 'start')
        s.ss = sp['a'] + (0 if al == 'start' or have <= span else (have - span if al == 'end' else (have - span) / 2))
        s.keys = [k if len(k) == 4 else (k[0], None, None, None) for k in sp.get('keys', [(0,), (1, (x0 + x1) / 2, (y0 + y1) / 2, s.bw * 0.9)])]
        s.full = ((x0 + x1) / 2, (y0 + y1) / 2, s.bw)
        s.keys, s.limited = limit_keys(s.keys, s.n / FPS, s.full, sp)
        st = s.ss + j0 / FPS
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{st:.3f}', '-i', s.path, '-t', f'{(s.n - j0) / FPS + 0.5:.3f}', '-an', '-vf', f'crop={s.bw}:{s.bh}:{x0}:{y0},fps=30',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10 ** 8)
        s.last = None; s.fs = s.bw * s.bh * 3
    def read(s):
        b = s.p.stdout.read(s.fs)
        if len(b) == s.fs: s.last = b
        return Image.frombuffer('RGB', (s.bw, s.bh), s.last, 'raw', 'RGB', 0, 1)
    def close(s): s.p.stdout.close(); s.p.kill(); s.p.wait()
    def key_at(s, k):
        if k[1] is None: return s.full
        cx, cy, w = k[1], k[2], k[3]; h = w * H / W; x0, y0, x1, y1 = s.box
        return min(max(cx, x0 + w / 2), x1 - w / 2), min(max(cy, y0 + h / 2), y1 - h / 2), w
    def cam(s, j):
        u = j / max(1, s.n - 1); K = s.keys
        if u <= K[0][0]: return s.key_at(K[0]), (0, 1.0)
        if u >= K[-1][0]: q = len(K) - 2; p = 1.0
        else:
            for q in range(len(K) - 1):
                if K[q][0] <= u <= K[q + 1][0]: break
            p = ss5((u - K[q][0]) / max(1e-6, K[q + 1][0] - K[q][0]))
        A, B = s.key_at(K[q]), s.key_at(K[q + 1])
        lw = np.exp(np.log(A[2]) * (1 - p) + np.log(B[2]) * p)
        f = p if abs(A[2] - B[2]) < 1 else (1 / lw - 1 / A[2]) / (1 / B[2] - 1 / A[2])
        cx, cy = A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f
        h = lw * H / W; x0, y0, x1, y1 = s.box   # never show outside the picture
        cx = min(max(cx, x0 + lw / 2), x1 - lw / 2); cy = min(max(cy, y0 + h / 2), y1 - h / 2)
        return (cx, cy, lw), (q + 1, p)
    def frame(s, j):
        im = s.read(); (cx, cy, w), (q, p) = s.cam(j); h = w * H / W; x0, y0 = s.box[:2]
        bx = (max(0.0, cx - w / 2 - x0), max(0.0, cy - h / 2 - y0), min(float(s.bw), cx + w / 2 - x0), min(float(s.bh), cy + h / 2 - y0))
        out = im.resize((W, H), Image.BICUBIC, box=bx)
        if w < s.bw * 0.8: out = out.filter(SHARP)
        ring = None
        if q in s.sp.get('ring', []) and p < 0.92:
            kx, ky, kw = s.key_at(s.keys[q]); sc = W / w; rw, rh = kw * 0.30, kw * 0.22
            r = ((kx - rw - cx) * sc + W / 2, (ky - rh - cy) * sc + H / 2, (kx + rw - cx) * sc + W / 2, (ky + rh - cy) * sc + H / 2)
            r = (max(14, r[0]), max(14, r[1]), min(W - 14, r[2]), min(H - 14, r[3]))
            if r[2] - r[0] > 40: ring = (r, 1 - p / 0.92, j)
        return out, ring, (cx, cy, w)
SHARP = ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2)

# ---------- graphics ----------
def pop(t, d=0.22):
    if t <= 0: return 0
    if t >= d: return 1.0
    u = t / d - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2
def place(ov, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1.0: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def shadowed(im, r=14, off=10, a=150):
    sh = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0)); sh.paste((0, 0, 0, a), (2 * r, 2 * r + off), im.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(r)); sh.alpha_composite(im, (2 * r, 2 * r)); return sh
def pill(text, size=40, fill=(0, 0, 0, 175), fg=(255, 255, 255), dot=RED, font=None):
    f = (font or BK)(size); tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f)
    pad = 26 + (int(size * 0.6) if dot else 0); im = Image.new('RGBA', (int(tw) + pad + 30, int(size * 1.7)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=int(size * 0.35), fill=fill)
    if dot: r = size * 0.22; d.ellipse((24 - r + r, im.height / 2 - r, 24 + r + r, im.height / 2 + r), fill=dot)
    d.text((pad + 4, im.height / 2), text, font=f, fill=fg, anchor='lm'); return im
def slab(text, size=64, fill=YEL, fg=INK):
    f = BI(size); tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f)
    while tw > W - 260: size -= 4; f = BI(size); tw = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 90, size + 52), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(18, 4), (im.width - 4, 4), (im.width - 18, im.height - 4), (4, im.height - 4)], fill=fill + (245,))
    d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor='mm'); return shadowed(im)
def big3d(text, size, stops, glow=PINK, maxw=W - 200):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cover.text3d(im, H // 2, text, size, stops, glow=glow, maxw=maxw); return im.crop(im.getbbox())
WHITE = [(255, 255, 255), (225, 215, 255), (150, 130, 235)]; GOLD = [(255, 250, 170), (255, 205, 40), (255, 120, 20)]
REDS = [(255, 200, 200), (255, 70, 80), (180, 10, 40)]
def stat(num, label, stops=GOLD):   # big number + caption, lower third
    n = big3d(num, 130, stops, maxw=1300); l = slab(label, 46, fill=(255, 255, 255), fg=INK)
    im = Image.new('RGBA', (max(n.width, l.width), n.height + l.height - 10), (0, 0, 0, 0)); im.alpha_composite(n, ((im.width - n.width) // 2, 0)); im.alpha_composite(l, ((im.width - l.width) // 2, n.height - 10)); return im
def chapter_card(n, title):
    num = big3d(f'{n:02d}', 230, GOLD, maxw=600); tt = big3d(title, 120, WHITE, maxw=1500)
    im = Image.new('RGBA', (max(num.width, tt.width), num.height + tt.height + 10), (0, 0, 0, 0)); im.alpha_composite(num, ((im.width - num.width) // 2, 0)); im.alpha_composite(tt, ((im.width - tt.width) // 2, num.height + 10)); return im
FXIM = {}
def fx_image(e):
    key = (e['kind'], e['txt'])
    if key not in FXIM:
        k, txt = e['kind'], e['txt']
        if k == 'big': FXIM[key] = big3d(txt, 190, GOLD)
        elif k == 'bigw': FXIM[key] = big3d(txt, 170, WHITE)
        elif k == 'bigr': FXIM[key] = big3d(txt, 170, REDS, glow=(255, 30, 30))
        elif k == 'stat': FXIM[key] = stat(*txt.split('|'))
        elif k == 'statr': FXIM[key] = stat(*txt.split('|'), stops=REDS)
        elif k == 'tag': FXIM[key] = slab(txt)
        elif k == 'warn': FXIM[key] = slab(txt, 70, fill=RED, fg=(255, 255, 255))
        elif k == 'src': FXIM[key] = shadowed(pill(txt, 34, dot=YEL))
    return FXIM[key]
FXPOS = {'big': (W / 2, H / 2 - 40), 'bigw': (W / 2, H / 2 - 40), 'bigr': (W / 2, H / 2 - 40), 'stat': (W / 2, 790), 'statr': (W / 2, 790), 'tag': (W / 2, 160), 'warn': (W / 2, 170), 'src': (None, 1000)}
CHIM = {c['ch']: chapter_card(c['ch'], c['title']) for c in chap}
CHPILL = {c: shadowed(pill(f"{c:02d} · {CHAPTERS[c]}", 34, dot=YEL)) for c in CHAPTERS}
LOGO = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); LOGO = LOGO.resize((int(LOGO.width * 260 / LOGO.height), 260))
SUB = slab('ПОДПИШИСЬ НА GTA ГИД', 84, fill=RED, fg=(255, 255, 255))
VIG = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = Image.new('L', (W, 1)); [g.putpixel((x, 0), int(200 * max(0, 1 - abs(x - W / 2) / (W / 2)) ** 0.6)) for x in range(W)]
VIG.putalpha(g.resize((W, H)).point(lambda v: int(v * 0.85)))
SRCPILL = {k: pill(v[2], 26, fill=(0, 0, 0, 120), fg=(235, 235, 235), dot=None) for k, v in SRC.items()}
LAST = segs[-1]
def overlay(t, sh, ring):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if ring:
        (x0, y0, x1, y1), al, j = ring; pul = 1 + 0.03 * np.sin(j * 0.9); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * pul + 10, (y1 - y0) / 2 * pul + 10
        a = int(255 * min(1, al * 1.6))
        for wd, col in ((16, (0, 0, 0, a // 2)), (8, RED + (a,))): d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=26, outline=col, width=wd)
    cc = next((c for c in chap if c['t'] <= t < c['t'] + 2.9), None)
    if cc:
        st = t - cc['t']; al = min(1, st / 0.25, max(0, (2.9 - st) / 0.35)); ov.alpha_composite(VIG.point(lambda v: v) if al >= 1 else Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 0)), VIG, al))
        place(ov, CHIM[cc['ch']], W / 2, H / 2, pop(st, 0.3), al)
    elif sh['ch'] in CHAPTERS:
        st = t - max([c['t'] for c in chap if c['t'] <= t] or [0]) - 2.9; place(ov, CHPILL[sh['ch']], 40 + CHPILL[sh['ch']].width / 2, 64, 1, min(1, max(0, st / 0.4)))
    if not cc: ov.alpha_composite(SRCPILL[sh['spec']['src']], (W - SRCPILL[sh['spec']['src']].width - 34, H - 34 - SRCPILL[sh['spec']['src']].height))
    for e in fx:
        st = t - e['t']
        if 0 <= st < e['d']:
            im = fx_image(e); x, y = FXPOS[e['kind']]; x = 40 + im.width / 2 if x is None else x
            al = min(1, max(0, (e['d'] - st) / 0.3)); place(ov, im, x, y, pop(st), al)
    st = t - (LAST['t'] + LAST['d'] * 0.55)
    if st > 0: place(ov, LOGO, W / 2, 330, pop(st)); place(ov, SUB, W / 2, 620, pop(st - 0.6))
    return ov

def render(sel, outp, fast=False):
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast' if fast else 'medium',
                            '-crf', '14', '-pix_fmt', 'yuv420p', outp], stdin=subprocess.PIPE)
    cam = []
    for k in sel:
        sh = shots[k]; src = Shot(sh)
        for j in range(sh['n']):
            t = (sh['f0'] + j) / FPS; fr, ring, c = src.frame(j); cam.append([k, *c])
            im = fr.convert('RGBA'); im.alpha_composite(overlay(t, sh, ring)); enc.stdin.write(im.convert('RGB').tobytes())
        src.close(); print(k, sh['seg'], sh['spec']['src'], sh['n'], flush=True)
    enc.stdin.close(); enc.wait(); return cam
if SHEET:
    tiles = []
    for k, sh in enumerate(shots):
        for q in (0.03, 0.97):
            j = int(q * (sh['n'] - 1)); src = Shot(sh, j0=j); fr, ring, _ = src.frame(j); src.close()
            im = fr.convert('RGBA'); im.alpha_composite(overlay((sh['f0'] + j) / FPS, sh, ring)); tiles.append((k, im.convert('RGB').resize((384, 216))))
    cols = 8; per = cols * 9
    for si in range(0, len(tiles), per):
        ch = tiles[si:si + per]; rows = (len(ch) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 384, rows * 216)); dd = ImageDraw.Draw(sheet)
        for i, (k, im) in enumerate(ch): sheet.paste(im, ((i % cols) * 384, (i // cols) * 216)); dd.text(((i % cols) * 384 + 6, (i // cols) * 216 + 190), f"{k} {shots[k]['seg']}", fill=(0, 255, 0), font=BK(20))
        sheet.save(os.path.splitext(OUT)[0] + f'_sheet{si // per}.jpg', quality=78)
    sys.exit()
if '--shots' in sys.argv:
    render([int(x) for x in sys.argv[sys.argv.index('--shots') + 1].split(',')], OUT, fast=True); sys.exit()
K_, N_ = (int(x) for x in sys.argv[sys.argv.index('--part') + 1].split('/')) if '--part' in sys.argv else (0, 1)
tot = sum(s['n'] for s in shots); acc = 0; sel = []
for k, sh in enumerate(shots):
    if int(acc * N_ / tot) == K_: sel.append(k)
    acc += sh['n']
SD = os.path.splitext(OUT)[0] + '_shots/'; os.makedirs(SD, exist_ok=True)
for k in sel:
    f = f'{SD}{k:03d}.mp4'
    if os.path.exists(f): continue
    cam = render([k], f + '.tmp.mp4'); os.rename(f + '.tmp.mp4', f); json.dump(cam, open(f'{SD}{k:03d}.cam.json', 'w'))
print('done part', K_)
