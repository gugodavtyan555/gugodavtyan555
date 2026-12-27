"""«5 самых крутых тачек из трейлеров GTA 6» Short renderer (1080x1920, 30 fps).
Every car line shows that exact car moving in official Rockstar footage (exact windows below, checked by eye);
the white '95 Grotti Cheetah also uses its official Ultimate Edition screenshots.
usage: render.py WORKDIR OUT.mp4 [--sheet]
WORKDIR: tts/<id>.wav(+.words.json), dl/GTAVI_*.mp4, dl/ue2/ULTIMATE_EDITION_GROTTI_CHEETAH_0N.jpg"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30; DL = WD + '/dl/'
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s)
NAVY = (20, 8, 48); PINK = (255, 62, 150); YEL = (255, 214, 40)
# source: file, content box (x0, y0, w, h) inside 3840x2160
SRC = {'A': (DL + 'GTAVI_Trailer_1.mp4', (0, 0, 3840, 2160)), 'T': (DL + 'GTAVI_Trailer_2.mp4', (0, 216, 3840, 1728)),
       'L': (DL + 'GTAVI_Launch_Trailer.mp4', (214, 120, 3412, 1920)), 'X': (DL + 'GTAVI_An_Extended_Look.mp4', (0, 0, 3840, 2160))}
UE = DL + 'ue2/ULTIMATE_EDITION_GROTTI_CHEETAH_%s.jpg'
# ('v', src, a, b, cx, cy, z): video window a..b (sec), crop centre (cx, cy) in the content box, zoom z (1 = full height)
# ('i', file, motion, cx, cy, z): official still with eased push-in / pan
PLAN = {
 's01': [('v', 'A', 2.72, 4.95, 0.45, 0.55, 1.0), ('v', 'A', 30.02, 32.55, 0.5, 0.5, 1.0)],
 's02': [('v', 'L', 18.99, 20.1, 0.22, 0.55, 1.0), ('v', 'A', 27.46, 28.95, (0.76, 0.55), 0.6, 1.2), ('v', 'L', 20.1, 21.15, 0.6, 0.55, 1.0)],
 's03': [('v', 'X', 514.0, 517.5, 0.5, 0.62, 1.3), ('v', 'X', 518.0, 521.0, 0.5, 0.55, 1.0), ('v', 'X', 521.0, 524.5, 0.5, 0.62, 1.3), ('v', 'X', 526.0, 529.5, 0.5, 0.55, 1.0), ('v', 'X', 530.5, 534.0, 0.5, 0.62, 1.3), ('v', 'X', 535.0, 538.5, 0.5, 0.55, 1.0)],
 's04': [('v', 'L', 64.05, 64.85, 0.45, 0.55, 1.0), ('v', 'L', 47.01, 47.78, (0.86, 0.86, 0.22), 0.55, 1.0), ('v', 'L', 47.8, 48.88, (0.3, 0.68), 0.58, 1.0)],
 's05': [('i', UE % '01', 'in', 0.36, 0.68, 1.35), ('v', 'A', 32.6, 34.1, 0.5, 0.75, 1.55), ('i', UE % '02', 'pr', 0.6, 0.55, 1.2), ('i', UE % '04', 'in', 0.42, 0.5, 1.1)],
 's06': [('v', 'A', 24.88, 25.9, 0.42, 0.5, 1.0), ('v', 'A', 25.9, 26.88, 0.36, 0.42, 1.45)],
 's07': [('v', 'T', 152.6, 156.0, 0.45, 0.6, 1.0)],
}
S = json.load(open(os.path.join(HERE, 'script.json')))
KW = {'s01': ('девяност', '90')}
ANCH = {'s02': {1: 'тачк', 2: 'банд'}, 's04': {1: 'зелен', 2: 'за'}, 's05': {1: 'она', 2: 'бел', 3: 'красн'}}
RANK = {'s02': '#5', 's03': '#4', 's04': '#3', 's05': '#2', 's06': '#1'}
BPM = 105; HB = 60 / BPM / 2; T0 = 0.4; GAP = 0.16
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
    kw = next((w[1] for w in ww if any(w[0].lower().startswith(k) for k in KW.get(s['id'], ()))), None)
    segs.append(dict(id=s['id'], cap=s['cap'], num=s.get('num'), t=t, d=d, words=ww, disp=dw, kw=kw)); t += d + GAP
TOT = t + 1.0
def wlen(sp): return (sp[3] - sp[2]) if sp[0] == 'v' else 1.6   # stills count as 1.6 s of footage
shots = []
for i, sg in enumerate(segs):
    a = 0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    pl = PLAN[sg['id']]; L = [wlen(p) for p in pl]; acc = a; cuts = [a]
    for k in range(len(pl) - 1): acc += (b - a) * L[k] / sum(L); cuts.append(round(acc / HB) * HB)
    cuts.append(b)
    for k, stem in ANCH.get(sg['id'], {}).items():   # cut exactly where the line names what the next shot shows
        wt = next((w[1] for w in sg['words'] if w[0].lower().strip('.,!?—– ').startswith(stem)), None)
        if wt is not None: cuts[k] = wt - 0.12
    for k, sh in enumerate(pl): shots.append(dict(seg=sg['id'], a=cuts[k], b=cuts[k + 1], spec=sh))
for k in range(1, len(shots)): shots[k]['a'] = shots[k - 1]['b']
for sh in shots:
    sp = sh['spec']; sh['speed'] = round(min(1.0, wlen(sp) / (sh['b'] - sh['a'])), 2) if sp[0] == 'v' else None
json.dump(dict(segs=segs, shots=shots, total=TOT), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1)

def crop_box(box, cx, cy, z, ar=9 / 16):
    x0, y0, w, h = box; ch = h / z; cw = ch * ar
    x = min(max(x0 + cx * w - cw / 2, x0), x0 + w - cw); y = min(max(y0 + cy * h - ch / 2, y0), y0 + h - ch); return x, y, cw, ch
class Video:
    """decodes window a..b of an official video (9:16 crop), plays it stretched to the shot length (frame-blended slow motion) with a gentle push-in."""
    def __init__(s, src, a, b, cx, cy, z, dur):
        if b - a > dur: m = (a + b) / 2; a, b = m - dur / 2, m + dur / 2
        path, box = SRC[src]; vw, vh = 1188, 2112; cs = cx if isinstance(cx, (tuple, list)) else (cx, cx)
        xs = [crop_box(box, c, cy, z)[0] for c in cs]; _, y, cw, ch = crop_box(box, cs[0], cy, z); T = b - a; n = len(xs) - 1
        xe = '+'.join(f"if(between(t,{T*k/n:.4f},{T*(k+1)/n:.4f}),{xs[k]:.1f}+({xs[k+1]-xs[k]:.1f})*(t-{T*k/n:.4f})/{T/n:.4f},0)" for k in range(n))
        vf = f"crop={int(cw)}:{int(ch)}:'min(max({xe},0),{3840-cw:.0f})':{int(y)},scale={vw}:{vh}:flags=bicubic,fps={FPS}"
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', path, '-t', f'{b - a:.3f}', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        fs = vw * vh * 3; s.fr = [raw[i:i + fs] for i in range(0, len(raw) - fs + 1, fs)]
        s.n = int(round(dur * FPS)); s.i = 0; s.vw, s.vh = vw, vh
    def frame(s):
        u = s.i / max(1, s.n - 1); s.i += 1
        fi = u * (len(s.fr) - 1); i0 = min(len(s.fr) - 1, int(fi)); w = fi - i0
        im = Image.frombuffer('RGB', (s.vw, s.vh), s.fr[i0])
        if w > 0.08 and i0 + 1 < len(s.fr): im = Image.blend(im, Image.frombuffer('RGB', (s.vw, s.vh), s.fr[i0 + 1]), w)
        z = 1.0 + 0.07 * u; cw, ch = s.vw / z, s.vh / z; x0, y0 = (s.vw - cw) / 2, (s.vh - ch) / 2
        return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
class Still:
    def __init__(s, path, mo, cx, cy, z, dur):
        im = Image.open(path); im = im.convert('RGB'); s.im = ImageEnhance.Contrast(im).enhance(1.04); s.mo, s.cx, s.cy, s.z = mo, cx, cy, z
        s.n = max(1, int(round(dur * FPS))); s.i = 0
    def frame(s):
        u = s.i / max(1, s.n - 1); s.i += 1; e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
        iw, ih = s.im.size; z = s.z * ({'in': 1.0 + 0.14 * e}.get(s.mo, 1.08)); cx = s.cx + ((e - 0.5) * 0.06 if s.mo == 'pr' else 0)
        x, y, cw, ch = crop_box((0, 0, iw, ih), cx, s.cy, z)
        return s.im.resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))

def pill(text, size=82, fill=NAVY, fg=YEL, border=PINK):
    f = BI(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    while tw > W - 150: size -= 4; f = BI(size); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 90, size + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 6, im.height - 6), radius=28, fill=fill + (235,), outline=border, width=7)
    d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 160), (30, 42), im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (30, 30)); return sh
def place(ov, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1.0: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pop(t, d=0.22):
    if t <= 0: return 0
    if t >= d: return 1.0
    u = t / d - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2
def slam(t):
    if t <= 0: return 0
    if t >= 0.3: return 1.0
    if t < 0.18: u = t / 0.18; return 2.2 - 1.25 * (1 - (1 - u) ** 2)
    return 0.95 + 0.05 * (t - 0.18) / 0.12
def fade(t, hold, d=0.25): return 1.0 if t < hold else max(0.0, 1 - (t - hold) / d)
def big3d(text, size, stops, glow):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cover.text3d(im, H // 2, text, size, stops, glow=glow); return im.crop(im.getbbox())
GOLD = [(255, 250, 170), (255, 205, 40), (255, 120, 20)]; WHITE = [(255, 255, 255), (225, 215, 255), (150, 130, 235)]
CAP = {sg['id']: pill(sg['cap']) for sg in segs}
NUM = {sg['id']: big3d(sg['num'], 300, GOLD, (255, 150, 30)) for sg in segs if sg['num']}
RNK = {k: big3d(v, 520, WHITE, PINK) for k, v in RANK.items()}
LOGO = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); LOGO = LOGO.resize((int(LOGO.width * 260 / LOGO.height), 260))
SUB = pill('ПОДПИШИСЬ  ▶', 96, fill=(230, 30, 40), fg=(255, 255, 255), border=(255, 255, 255))
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = Image.new('L', (1, H)); [g.putpixel((0, y), int(80 * max(0, 1 - y / 480) + 150 * max(0, (y - 1450) / 470) ** 1.2)) for y in range(H)]; SHADE.putalpha(g.resize((W, H)))
groups = []
for sg in segs:
    cur = []
    for w in sg['disp']:
        if cur and (len(cur) >= 3 or len(' '.join(x[0] for x in cur + [w])) > 20): groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
FC = BI(76); capcache = {}
def caption(gi, wi):
    if (gi, wi) in capcache: return capcache[(gi, wi)]
    g = groups[gi]; txt = [w[0].upper() for w in g]; d = ImageDraw.Draw(Image.new('L', (1, 1))); f = FC; sp = d.textlength(' ', font=f)
    ws = [d.textlength(x, font=f) for x in txt]; tw = sum(ws) + sp * (len(ws) - 1)
    if tw > W - 80: f = BI(int(76 * (W - 80) / tw)); ws = [d.textlength(x, font=f) for x in txt]; sp = d.textlength(' ', font=f); tw = sum(ws) + sp * (len(ws) - 1)
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = (W - tw) / 2
    for j, (s_, w_) in enumerate(zip(txt, ws)):
        hot = j == wi or any(c.isdigit() for c in s_)
        dd.text((x, 85), s_, font=f, fill=YEL if hot else (255, 255, 255), anchor='lm', stroke_width=9, stroke_fill=(0, 0, 0)); x += w_ + sp
    capcache[(gi, wi)] = im; return im
COVER = os.path.splitext(OUT)[0] + '_cover.jpg'
CAPY, RANKY = 1600, 560
def overlay(t, sg):
    ov = SHADE.copy()
    if sg:
        st = t - sg['t']; sid = sg['id']
        place(ov, CAP[sid], W / 2, 330, pop(st))
        if sid in RNK: place(ov, RNK[sid], W / 2, RANKY, 0.5 * slam(st + 0.05), fade(st, 0.9, 0.2))   # quick rank slam, gone before the car is the focus
        if sid in NUM and sg['kw'] is not None:
            u = t - sg['kw'] + 0.06; place(ov, NUM[sid], W / 2, 760, 0.75 * slam(u), fade(u, 1.6, 0.2))
        if sid == 's07':
            place(ov, LOGO, W / 2, 880, pop(st - 0.15)); place(ov, SUB, W / 2, 1180, pop(st - 1.0))
    for gi, g in enumerate(groups):
        if g[0][1] - 0.05 <= t <= g[-1][2] + 0.2:
            wi = max([j for j, w in enumerate(g) if w[1] - 0.05 <= t] or [0]); place(ov, caption(gi, wi), W / 2, CAPY); break
    return ov
def seg_at(t):
    cur = None
    for sg in segs:
        if t >= sg['t'] - 0.08: cur = sg
    return cur
def make_src(sh):
    sp = sh['spec']; d = sh['b'] - sh['a']
    return Video(*sp[1:], d) if sp[0] == 'v' else Still(*sp[1:], d)

if not os.path.exists(COVER):
    fr = Video('A', 26.3, 26.5, 0.4, 0.45, 1.0, 0.2).frame(); fp = '/tmp/cover_frame.png'; fr.save(fp)
    cover.make3(COVER, fp, 'ТОП-5 ТАЧЕК', 'ИЗ ТРЕЙЛЕРОВ', 'GTA 6 • ТОП-5')
if SHEET:   # one mid frame of every shot, with overlays, to check car/text placement at phone size
    tiles = []
    for sh in shots:
        tt = (sh['a'] + sh['b']) / 2; src = make_src(sh); src.i = int((tt - sh['a']) * FPS); fr = src.frame()
        im = fr.convert('RGBA'); im.alpha_composite(overlay(tt, seg_at(tt))); tiles.append(im.convert('RGB').resize((216, 384)))
    cols = 8; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 216, rows * 384))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 216, (i // cols) * 384))
    sheet.save(os.path.splitext(OUT)[0] + '_sheet.jpg', quality=80); print('sheet', len(tiles), [sh['speed'] for sh in shots]); sys.exit()

enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT + '.video.mp4'], stdin=subprocess.PIPE)
coverim = Image.open(COVER).convert('RGB')
fi = 0; motion = []
for k, sh in enumerate(shots):
    src = make_src(sh); n = int(round(sh['b'] * FPS)) - int(round(sh['a'] * FPS)); prev = None
    for j in range(n):
        t = fi / FPS; fr = src.frame(); a = np.asarray(fr.resize((54, 96)), dtype=np.float32)
        if prev is not None: motion.append((k, float(np.abs(a - prev).mean())))
        prev = a
        if t < T0: out = coverim
        else:
            im = fr.convert('RGBA')
            if j < 3 and k > 0: im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.22 * (1 - j / 3))
            im.alpha_composite(overlay(t, seg_at(t))); out = im.convert('RGB')
        enc.stdin.write(out.tobytes()); fi += 1
    src.fr = None if hasattr(src, 'fr') else None
enc.stdin.close(); enc.wait()
ms = {}
for k, m in motion: ms.setdefault(k, []).append(m)
json.dump({str(k): [round(float(np.median(v)), 3), round(float(np.min(v)), 3), shots[k]['speed']] for k, v in ms.items()}, open(os.path.splitext(OUT)[0] + '.motion.json', 'w'))
print('frames', fi, 'dur', fi / FPS)
