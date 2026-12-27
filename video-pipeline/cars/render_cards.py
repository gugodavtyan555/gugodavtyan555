"""«Самые быстрые машины в GTA 6: топ-5» Short renderer (1080x1920, 30 fps).
Cars are NOT shown (none of the top-5 is identifiable in official Rockstar media): each car gets a stat card
(name, real-world prototype, speed bar) over official screenshots of the place where it is found.
usage: render.py WORKDIR OUT.mp4 [--sheet]   WORKDIR: tts/<id>.wav(+.words.json), dl/shz/**/<Name>.jpg (official screenshots zip)"""
import sys, os, json, glob, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s); BK = lambda s: ImageFont.truetype(FD + 'InterDisplay-Black.otf', s)
NAVY = (20, 8, 48); PINK = (255, 62, 150); YEL = (255, 214, 40)
SHOT = {os.path.basename(p)[:-4]: p for p in glob.glob(WD + '/dl/shz/**/*.jpg', recursive=True)}
# shot = (screenshot, motion, cx)  motion: in / out / pl / pr ; cx = horizontal focus 0..1 inside the 16:9 still
PLAN = {
 's01': [('Vice_City_27', 'in', 0.55), ('Vice_City_01', 'pr', 0.45), ('Grassrivers_05', 'out', 0.5)],
 's02': [('Vice_City_26', 'in', 0.5), ('Vice_City_02', 'pl', 0.6)],
 's03': [('Leonida_Keys_01', 'in', 0.55), ('Vice_City_15', 'pl', 0.5)],
 's04': [('Mount_Kalaga_National_Park_03', 'in', 0.5), ('Mount_Kalaga_National_Park_05', 'pl', 0.45)],
 's05': [('Vice_City_11', 'out', 0.45), ('Vice_City_08', 'pr', 0.5)],
 's06': [('Vice_City_03', 'in', 0.5), ('Vice_City_10', 'pl', 0.35)],
 's07': [('Ambrosia_04', 'in', 0.55)],
}
S = json.load(open(os.path.join(HERE, 'script_cards.json')))
KW = {'s01': ('девят', '9'), 's02': ('восем', '8'), 's03': ('восем', '8'), 's04': ('восем', '8'), 's05': ('восем', '8'), 's06': ('девят', '9')}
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
    cap = s['cap'] + ('  ' + s['name'] if s.get('name') else '')
    segs.append(dict(id=s['id'], cap=cap, num=s.get('num'), proto=s.get('proto'), t=t, d=d, words=ww, disp=dw, kw=kw)); t += d + GAP
TOT = t + 0.7
shots = []
for i, sg in enumerate(segs):
    a = 0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    pl = PLAN[sg['id']]; n = len(pl); cuts = [a] + [round((a + (b - a) * (k + 1) / n) / HB) * HB for k in range(n - 1)] + [b]
    if sg['id'] == 's01': cuts = [a, a + 2.0 * HB * 4, a + 2.0 * HB * 8, b] if b - a > 6 else cuts   # fast cuts in the hook
    for k, sh in enumerate(pl): shots.append(dict(seg=sg['id'], a=cuts[k], b=cuts[k + 1], spec=sh))
for k in range(1, len(shots)): shots[k]['a'] = shots[k - 1]['b']
json.dump(dict(segs=segs, shots=shots, total=TOT), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1)

_cache = {}
def still(name):
    if name not in _cache:
        im = Image.open(SHOT[name]); im.draft('RGB', (3840, 2160)); im = im.convert('RGB').resize((3413, 1920), Image.LANCZOS)
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.05); _cache[name] = im
    return _cache[name]
class Still:
    """Ken Burns on an official 16:9 screenshot: vertical 9:16 window, smooth eased zoom or pan (never frozen)."""
    def __init__(s, name, mo, cx, dur): s.im = still(name); s.mo, s.cx = mo, cx; s.n = max(1, int(round(dur * FPS))); s.i = 0
    def frame(s):
        u = s.i / max(1, s.n - 1); s.i += 1; e = u * u * (3 - 2 * u) * 0.6 + u * 0.4
        iw, ih = s.im.size; z = {'in': 1.0 + 0.16 * e, 'out': 1.17 - 0.15 * e}.get(s.mo, 1.12)
        ch = ih / z; cw = ch * 9 / 16; x = s.cx * iw - cw / 2
        if s.mo in ('pl', 'pr'): x += (1 if s.mo == 'pr' else -1) * (e - 0.5) * cw * 0.45
        x = min(max(x, 0), iw - cw); y = (ih - ch) / 2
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
CW, CH_ = 940, 380
def card_base(label, value):
    im = Image.new('RGBA', (CW + 60, CH_ + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 42, CW + 30, CH_ + 42), radius=34, fill=(0, 0, 0, 150)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d.rounded_rectangle((30, 30, CW + 30, CH_ + 30), radius=34, fill=NAVY + (222,), outline=PINK, width=6)
    d.text((80, 78), label, font=BK(40), fill=PINK, anchor='lm')
    f = BI(84); tw = d.textlength(value, font=f)
    while tw > CW - 100: f = BI(f.size - 4); tw = d.textlength(value, font=f)
    d.text((78, 160), value, font=f, fill=(255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((80, 262), 'СКОРОСТЬ', font=BK(40), fill=PINK, anchor='lm')
    return im
BARX0, BARX1, BARY = 80, CW - 20, 330
def card(sg, fill):
    im = CARD[sg['id']].copy(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((BARX0, BARY - 22, BARX1, BARY + 22), radius=22, fill=(255, 255, 255, 40))
    v = float(sg['num']) / 10 * fill
    if v > 0.02:
        x1 = BARX0 + (BARX1 - BARX0) * v; g = Image.new('RGBA', (int(x1 - BARX0) + 1, 44)); gd = ImageDraw.Draw(g)
        for x in range(g.width): c = tuple(int(YEL[k] + (PINK[k] - YEL[k]) * x / max(1, BARX1 - BARX0)) for k in range(3)); gd.line((x, 0, x, 43), fill=c + (255,))
        m = Image.new('L', g.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, g.width - 1, 43), radius=22, fill=255); im.paste(g, (BARX0, BARY - 22), m)
    d.text((BARX1, 262), f"{sg['num']} / 10", font=BI(50), fill=YEL, anchor='rm', stroke_width=3, stroke_fill=(0, 0, 0))
    return im
CARD = {}
for sg in segs:
    if sg['proto']: CARD[sg['id']] = card_base('ПРОТОТИП', sg['proto'])
    elif sg['id'] == 's01': CARD['s01'] = card_base('АБСОЛЮТНЫЙ РЕКОРД', 'Самая быстрая в GTA 6')
CAP = {sg['id']: pill(sg['cap']) for sg in segs}
NUM = {sg['id']: big3d(sg['num'], 330, GOLD, (255, 150, 30)) for sg in segs if sg['num']}
RNK = {k: big3d(v, 520, WHITE, PINK) for k, v in RANK.items()}
LOGO = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); LOGO = LOGO.resize((int(LOGO.width * 260 / LOGO.height), 260))
SUB = pill('ПОДПИШИСЬ  ▶', 96, fill=(230, 30, 40), fg=(255, 255, 255), border=(255, 255, 255))
# readability: darken the lower half a little (card + captions), keep top bright
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = Image.new('L', (1, H)); [g.putpixel((0, y), int(70 * max(0, 1 - y / 450) + 120 * max(0, (y - 900) / 1020) ** 0.9)) for y in range(H)]; SHADE.putalpha(g.resize((W, H)))
groups = []
for sg in segs:
    cur = []
    for w in sg['disp']:
        if cur and (len(cur) >= 3 or len(' '.join(x[0] for x in cur + [w])) > 20): groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
FC = BI(80); capcache = {}
def caption(gi, wi):
    if (gi, wi) in capcache: return capcache[(gi, wi)]
    g = groups[gi]; txt = [w[0].upper() for w in g]; d = ImageDraw.Draw(Image.new('L', (1, 1))); f = FC; sp = d.textlength(' ', font=f)
    ws = [d.textlength(x, font=f) for x in txt]; tw = sum(ws) + sp * (len(ws) - 1)
    if tw > W - 80: f = BI(int(80 * (W - 80) / tw)); ws = [d.textlength(x, font=f) for x in txt]; sp = d.textlength(' ', font=f); tw = sum(ws) + sp * (len(ws) - 1)
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = (W - tw) / 2
    for j, (s_, w_) in enumerate(zip(txt, ws)):
        hot = j == wi or any(c.isdigit() for c in s_)
        dd.text((x, 85), s_, font=f, fill=YEL if hot else (255, 255, 255), anchor='lm', stroke_width=9, stroke_fill=(0, 0, 0)); x += w_ + sp
    capcache[(gi, wi)] = im; return im
COVER = os.path.splitext(OUT)[0] + '_cover.jpg'
NUMY, CARDY = 700, 1150
def overlay(t, sg):
    ov = SHADE.copy()
    if sg:
        st = t - sg['t']; sid = sg['id']
        place(ov, CAP[sid], W / 2, 330, pop(st))
        kw = sg['kw']
        if sid in RNK: place(ov, RNK[sid], W / 2, NUMY, 0.62 * slam(st + 0.05), fade(st, min(1.0, (kw - sg['t'] - 0.3) if kw else 1.0), 0.18))
        if sid in NUM and kw is not None:
            u = t - kw + 0.06; place(ov, NUM[sid], W / 2, NUMY + 10, (0.82 if sid == 's01' else 0.7) * slam(u), 1.0)
        if sid in CARD:
            c0 = 0.15 if sid == 's01' else 0.55; u = st - c0
            if u > 0:
                fill = 0.0 if kw is None else min(1.0, max(0.0, (t - kw + 0.1) / 0.7)) ** 0.6
                if sid == 's01': fill = min(1.0, max(0.0, u / 0.9)) ** 0.6
                place(ov, card(sg, fill), W / 2, CARDY + 80 * (1 - pop(u, 0.3)), 1.0, min(1.0, u / 0.2))
        if sid == 's07':
            place(ov, LOGO, W / 2, 900, pop(st - 0.15)); place(ov, SUB, W / 2, 1200, pop(st - 1.0))
    for gi, g in enumerate(groups):
        if g[0][1] - 0.05 <= t <= g[-1][2] + 0.2:
            wi = max([j for j, w in enumerate(g) if w[1] - 0.05 <= t] or [0]); place(ov, caption(gi, wi), W / 2, 1565); break
    return ov
def seg_at(t):
    cur = None
    for sg in segs:
        if t >= sg['t'] - 0.08: cur = sg
    return cur
def make_src(sh): n, mo, cx = sh['spec']; return Still(n, mo, cx, sh['b'] - sh['a'])
def streaks(k, j):  # light speed streaks for the first frames after a cut
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = np.random.default_rng(k * 7 + j)
    for _ in range(14):
        y = int(r.uniform(200, 1700)); x = int(r.uniform(-200, W)); L = int(r.uniform(250, 700)); d.line((x, y, x + L, y - L // 6), fill=(255, 255, 255, int(r.uniform(40, 110))), width=int(r.uniform(2, 6)))
    return im.filter(ImageFilter.GaussianBlur(2))

if not os.path.exists(COVER):
    fr = Still('Vice_City_27', 'in', 0.55, 1.0).frame(); fp = '/tmp/cover_frame.png'; fr.save(fp)
    cover.make3(COVER, fp, 'САМЫЕ', 'БЫСТРЫЕ ТАЧКИ', 'GTA 6 • ТОП-5')
if SHEET:
    tiles = []
    for sg in segs:
        for tt in ([sg['t'] + 0.3, sg['kw'] + 0.5] if sg['kw'] else [sg['t'] + 1.0]):
            sh = next(s for s in shots if s['a'] <= tt < s['b']); src = make_src(sh); src.i = int((tt - sh['a']) * FPS); fr = src.frame()
            im = fr.convert('RGBA'); im.alpha_composite(overlay(tt, seg_at(tt))); tiles.append(im.convert('RGB').resize((270, 480)))
    cols = 6; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 270, rows * 480))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(os.path.splitext(OUT)[0] + '_sheet.jpg', quality=80); print('sheet', len(tiles)); sys.exit()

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
            if j < 4 and k > 0: im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.25 * (1 - j / 4)); im.alpha_composite(streaks(k, j))
            im.alpha_composite(overlay(t, seg_at(t))); out = im.convert('RGB')
        enc.stdin.write(out.tobytes()); fi += 1
enc.stdin.close(); enc.wait()
ms = {}
for k, m in motion: ms.setdefault(k, []).append(m)
json.dump({str(k): [round(float(np.median(v)), 3), round(float(np.min(v)), 3)] for k, v in ms.items()}, open(os.path.splitext(OUT)[0] + '.motion.json', 'w'))
print('frames', fi, 'dur', fi / FPS)
