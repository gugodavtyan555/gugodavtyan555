"""Cheat-codes Short renderer (1080x1920, 30 fps). usage: render.py WORKDIR OUT.mp4 [--sheet]
WORKDIR holds: tts/<id>.wav + <id>.wav.words.json (chosen takes), dl/ (official Rockstar media), music.wav.
Plan = PLAN below (segment -> shots). Writes timeline.json next to OUT."""
import sys, os, json, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30; DL = WD + '/dl/'; SH = DL + 'shots/'
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s); BK = lambda s: ImageFont.truetype(FD + 'InterDisplay-Black.otf', s)
NAVY = (20, 8, 48); PINK = (255, 62, 150); YEL = (255, 214, 40)
SRC = {'O': (DL + 'GTAVI_Out_Now.mp4', [0, 5.2, 6.77, 9.03, 10.1, 11.2, 12.67, 14.13, 15.37, 17.57, 18.57, 19.6, 28.63, 29.1]),
       'L': (DL + 'GTAVI_Launch_Trailer.mp4', [0, 2.67, 5.03, 6.97, 9.97, 11.9, 14.2, 15.17, 18.97, 21.17, 26.37, 27.83, 29.4, 32.8, 33.63, 35.07, 36.47, 38.0, 39.0, 40.43, 42.33, 45.07, 47.0, 48.9, 52.97, 54.2, 55.17, 57.07, 58.5, 59.9, 63.17, 64.03, 67.07, 68.53, 69.93, 70.87, 72.07, 72.77, 73.8, 88.67])}
J = lambda p: ('i', p)
P = {'jl': SH + 'People/Jason and Lucia/', 'ja': SH + 'People/Jason Duval/', 'lu': SH + 'People/Lucia Caminos/', 'ra': SH + 'People/Raul Bautista/', 'pl': SH + 'Places/'}
# shots: ('v', src, anchor_s, cx) video around anchor (kept inside its scene) | ('i', path, cx) still (Ken Burns)
PLAN = {
 's01': [('v', 'L', 62.6, .5), ('v', 'O', 18.4, .5), ('v', 'L', 50.6, .45)],
 's02': [('v', 'L', 26.9, .45), ('v', 'L', 41.2, .45), ('i', P['jl'] + 'Jason_and_Lucia_01.jpg', .5)],
 's03': [('v', 'L', 56.0, .5), ('v', 'O', 7.9, .5), ('i', P['pl'] + 'Mount Kalaga National Park/Mount_Kalaga_National_Park_02.jpg', .5), ('v', 'L', 14.7, .5)],
 's04': [('i', P['ja'] + 'Jason_Duval_15.jpg', .45)],
 's05': [('v', 'L', 48.0, .62), ('i', P['lu'] + 'Lucia_Caminos_14.jpg', .5)],
 's06': [('v', 'L', 54.6, .5), ('i', P['ja'] + 'Jason_Duval_16.jpg', .5)],
 's07': [('g', 'menu', P['pl'] + 'Grassrivers/Grassrivers_02.jpg')],
 's08': [('v', 'L', 12.8, .55), ('i', P['ra'] + 'Raul_Bautista_01.jpg', .5)],
 's09': [('v', 'L', 8.4, .55), ('v', 'L', 42.6, .5), ('i', P['ja'] + 'Jason_Duval_05.jpg', .5)],
 's10': [('v', 'L', 31.0, .5), ('i', P['lu'] + 'Lucia_Caminos_13.jpg', .5), ('v', 'L', 65.2, .5)],
 's11': [('v', 'L', 20.0, .5), ('i', P['pl'] + 'Vice City/Vice_City_10.jpg', .5)],
}
S = json.load(open(os.path.join(HERE, 'script.json')))
BPM = 100; HB = 60 / BPM / 2; T0 = 0.4; GAP = 0.22
import soundfile as sf
segs = []; t = T0
for s in S:
    d = sf.info(f"{WD}/tts/{s['id']}.wav").duration; words = json.load(open(f"{WD}/tts/{s['id']}.wav.words.json"))
    # captions show the script's own spelling; timing comes from the transcript via relative character position
    jt = ''; pos = []
    for w, a, b in words: w = w.strip(); st = len(jt) + (1 if jt else 0); jt += (' ' if jt else '') + w; pos += [(st, a), (len(jt), b)]
    xs = np.array([p_[0] / len(jt) for p_ in pos]); ys = np.array([p_[1] for p_ in pos]); disp = s['disp']; dw = []; i = 0
    for tok in disp.split():
        st = disp.index(tok, i); i = st + len(tok)
        dw.append((tok, t + float(np.interp(st / len(disp), xs, ys)), t + float(np.interp(i / len(disp), xs, ys))))
    segs.append(dict(id=s['id'], cap=s['cap'], t=t, d=d, words=[(w.strip(), t + a, t + b) for w, a, b in words], disp=dw)); t += d + GAP
TOT = t + 0.6
# --- shots: split each segment span, snap cuts to half-beat grid
shots = []
for i, sg in enumerate(segs):
    a = 0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    pl = PLAN[sg['id']]; n = len(pl); cuts = [a] + [round((a + (b - a) * k / n) / HB) * HB for k in range(1, n)] + [b]
    for k, sh in enumerate(pl): shots.append(dict(seg=sg['id'], a=cuts[k], b=cuts[k + 1], spec=sh))
for k in range(1, len(shots)): shots[k]['a'] = shots[k - 1]['b']
json.dump(dict(segs=segs, shots=[dict(s, spec=list(s['spec'])) for s in shots], total=TOT), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1)

# ---------- frame sources
def vwindow(src, anc, dur):
    cuts = SRC[src][1]; lo = max(c for c in cuts if c <= anc) + 0.12; hi = min(c for c in cuts if c > anc) - 0.12
    s0 = anc - dur / 2; s0 = min(max(s0, lo), hi - dur)
    if s0 < lo: s0 = lo; dur = hi - lo  # scene shorter than shot -> slow down
    return s0, dur
class Video:
    def __init__(s, src, anc, cx, dur):
        s0, sd = vwindow(src, anc, dur); s.n = int(round(dur * FPS)); speed = sd / dur
        vw, vh = 1188, 2112; cw = 2160 * 9 / 16; x = int(min(max(cx * 3840 - cw / 2, 0), 3840 - cw))
        vf = f'crop={int(cw)}:2160:{x}:0,scale={vw}:{vh}:flags=bicubic,setpts=PTS/{speed:.4f},fps={FPS}'
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{s0:.3f}', '-i', SRC[src][0], '-t', f'{sd + 0.3:.3f}', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        s.vw, s.vh = vw, vh; s.last = None; s.i = 0
    def frame(s):
        buf = s.p.stdout.read(s.vw * s.vh * 3)
        if len(buf) == s.vw * s.vh * 3: s.last = Image.frombuffer('RGB', (s.vw, s.vh), buf)
        z = 1.0 + 0.09 * s.i / max(1, s.n); s.i += 1; cw, ch = s.vw / z, s.vh / z
        x0, y0 = (s.vw - cw) / 2, (s.vh - ch) / 2
        return s.last.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    def close(s): s.p.stdout.close(); s.p.kill(); s.p.wait()
class Still:
    def __init__(s, path, cx, dur, dirn):
        im = Image.open(path).convert('RGB'); sc = 1.18 * max(W / im.width, H / im.height); im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        s.im = ImageEnhance.Color(im).enhance(1.15); s.n = int(round(dur * FPS)); s.i = 0; s.cx = cx; s.d = dirn
    def frame(s):
        u = min(1.0, s.i / max(1, s.n - 1)); s.i += 1; u = u * u * (3 - 2 * u) * 0.6 + u * 0.4
        z = 1.0 + 0.16 * (u if s.d else 1 - u); iw, ih = s.im.size
        ch = min(ih, iw * H / W) / z; cw = ch * W / H; cxp = s.cx * iw + (u - 0.5) * 0.05 * iw * (1 if s.d else -1)
        x0 = min(max(cxp - cw / 2, 0), iw - cw); y0 = (ih - ch) / 2
        return s.im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    def close(s): pass

# ---------- graphics
def pill(text, size=86, fill=NAVY, fg=YEL, border=PINK):
    f = BI(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    while tw > W - 150: size -= 4; f = BI(size); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 90, size + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, im.width - 6, im.height - 6), radius=28, fill=fill + (235,), outline=border, width=7)
    d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 160), (30, 42), im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (30, 30)); return sh
def place(ov, im, cx, cy, scale=1.0):
    if scale <= 0.02: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pop(t):  # easeOutBack 0 -> 1 over 0.22 s
    if t <= 0: return 0
    if t >= 0.22: return 1.0
    u = t / 0.22 - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2
def big3d(text, size, stops, glow):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cover.text3d(im, H // 2, text, size, stops, glow=glow); return im.crop(im.getbbox())
CAP = {sg['id']: pill(sg['cap']) for sg in segs}
N61 = big3d('61', 420, [(255, 250, 170), (255, 205, 40), (255, 120, 20)], (255, 150, 30))
def chip(t, col): return pill(t, 96, fill=col, fg=(255, 255, 255), border=(255, 255, 255))
CH_PS, CH_XB = chip('PS5:  L1 + R1', (40, 70, 200)), chip('XBOX:  LB + RB', (20, 140, 60))
def dpad():
    im = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 350, 350), fill=NAVY + (215,), outline=(255, 255, 255), width=8)
    for ang, hot in ((0, 1), (90, 0), (180, 0), (270, 0)):
        a = math.radians(ang - 90); cx, cy = 180 + 105 * math.cos(a), 180 + 105 * math.sin(a)
        r = 52; pts = [(cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos(a + 2.4), cy + r * math.sin(a + 2.4)), (cx + r * math.cos(a - 2.4), cy + r * math.sin(a - 2.4))]
        d.polygon(pts, fill=YEL if hot else (120, 110, 160), outline=(0, 0, 0))
    return im
DPAD = dpad()
def warn():
    im = Image.new('RGBA', (960, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, 954, 414), radius=36, fill=(150, 10, 25, 235), outline=(255, 255, 255), width=8)
    d.text((480, 105), 'ПОКА ЧИТ АКТИВЕН:', font=BK(64), fill=(255, 255, 255), anchor='mm')
    d.text((480, 215), 'НЕТ СОХРАНЕНИЙ', font=BI(80), fill=YEL, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((480, 320), 'НЕТ ТРОФЕЕВ И АЧИВОК', font=BI(72), fill=YEL, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    return im
WARN = warn()
def menu_bg(path):
    im = Image.open(path).convert('RGB'); sc = max(W / im.width, H / im.height); im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
    x = (im.width - W) // 2; im = im.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(10)); im = ImageEnhance.Brightness(im).enhance(0.55).convert('RGBA')
    d = ImageDraw.Draw(im); d.rounded_rectangle((90, 560, 990, 1420), radius=40, fill=NAVY + (230,), outline=PINK, width=8)
    d.text((540, 640), 'ПРОГРЕСС  ›  ЧИТЫ', font=BI(68), fill=(255, 255, 255), anchor='mm')
    rows = [('Бронежилет', '100 тренировок'), ('Розыск +', 'уйти от 3★ ×50'), ('Взрывное оружие', '100 гранат'), ('…ещё 58 читов', '')]
    for k, (a, b) in enumerate(rows):
        y = 760 + k * 155; d.rounded_rectangle((140, y, 940, y + 130), radius=24, fill=(45, 25, 95, 255))
        d.text((175, y + 42), a, font=BK(50), fill=(255, 255, 255), anchor='lm'); d.text((175, y + 98), b, font=BK(36), fill=(200, 190, 240), anchor='lm')
        lx, ly = 870, y + 65; d.rounded_rectangle((lx - 26, ly - 8, lx + 26, ly + 34), radius=6, fill=YEL); d.arc((lx - 18, ly - 40, lx + 18, ly + 4), 180, 360, fill=YEL, width=9)
    d.text((540, 1385), 'схема меню', font=BK(30), fill=(170, 160, 210), anchor='mm')
    return im.convert('RGB')
class Graphic:
    def __init__(s, kind, path, dur): s.bg = menu_bg(path); s.n = int(round(dur * FPS)); s.i = 0
    def frame(s):
        z = 1 + 0.04 * s.i / max(1, s.n); s.i += 1; cw, ch = W / z, H / z
        return s.bg.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    def close(s): pass
# captions: group words (<=3 words, <=20 chars)
groups = []
for sg in segs:
    cur = []; ws_ = []
    for w in sg['disp']:
        ws_.append(w)
    for w in ws_:
        if cur and (len(cur) >= 3 or len(' '.join(x[0] for x in cur + [w])) > 20): groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
FC = BI(84); capcache = {}
def caption(gi, wi):
    k = (gi, wi)
    if k in capcache: return capcache[k]
    g = groups[gi]; txt = [w[0].upper() for w in g]; d = ImageDraw.Draw(Image.new('L', (1, 1))); sp = d.textlength(' ', font=FC)
    ws = [d.textlength(x, font=FC) for x in txt]; tw = sum(ws) + sp * (len(ws) - 1); sz = 84
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); f = FC
    if tw > W - 80: sz = int(84 * (W - 80) / tw); f = BI(sz); ws = [dd.textlength(x, font=f) for x in txt]; sp = dd.textlength(' ', font=f); tw = sum(ws) + sp * (len(ws) - 1)
    x = (W - tw) / 2
    for j, (s_, w_) in enumerate(zip(txt, ws)):
        dd.text((x, 85), s_, font=f, fill=YEL if j == wi else (255, 255, 255), anchor='lm', stroke_width=9, stroke_fill=(0, 0, 0)); x += w_ + sp
    capcache[k] = im; return im
COVER = os.path.splitext(OUT)[0] + '_cover.jpg'

def overlay(t, sg, frame):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); st = t - sg['t'] if sg else -1
    if sg:
        place(ov, CAP[sg['id']], W / 2, 330, pop(st))
        sid = sg['id']; wf = lambda *keys: next((w[1] for w in sg['words'] if any(k in w[0].lower() for k in keys)), sg['t'] + sg['d'] / 2)
        if sid == 's03' and t > wf('шест', '61') - 0.05: place(ov, N61, W / 2, 1060, 0.62 * pop(t - wf('шест', '61') + 0.05))
        if sid == 's08': place(ov, DPAD, 820, 1240, 0.75 * pop(st - 0.1))
        if sid == 's09':
            place(ov, CH_PS, W / 2, 1000, pop(st))
            if t > wf('xbox', 'иксб') - 0.05: place(ov, CH_XB, W / 2, 1170, pop(t - wf('xbox', 'иксб') + 0.05))
        if sid == 's10': place(ov, WARN, W / 2, 1080, pop(st - 0.1))
        if sid == 's11':
            lg = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); lg = lg.resize((int(lg.width * 260 / lg.height), 260))
            place(ov, lg, W / 2, 1000, pop(st - 0.2))
    # caption group
    for gi, g in enumerate(groups):
        if g[0][1] - 0.05 <= t <= g[-1][2] + 0.25:
            wi = max([j for j, w in enumerate(g) if w[1] - 0.05 <= t] or [0]); place(ov, caption(gi, wi), W / 2, 1530); break
    return ov

def seg_at(t):
    cur = None
    for sg in segs:
        if t >= sg['t'] - 0.08: cur = sg
    return cur
def make_src(sh, k):
    sp = sh['spec']; dur = sh['b'] - sh['a']
    if sp[0] == 'v': return Video(sp[1], sp[2], sp[3], dur)
    if sp[0] == 'i': return Still(sp[1], sp[2], dur, k % 2)
    return Graphic(sp[1], sp[2], dur)

if SHEET:  # one contact sheet: mid-frame of every shot with overlays, 6 per row at 270x480
    tiles = []
    for k, sh in enumerate(shots):
        src = make_src(sh, k); n = int((sh['b'] - sh['a']) * FPS); m = n // 2
        for _ in range(m): fr = src.frame()
        fr = src.frame(); src.close(); t = sh['a'] + (m + 0.5) / FPS; sg = seg_at(t)
        im = fr.convert('RGBA'); im.alpha_composite(overlay(t, sg, fr)); tiles.append(im.convert('RGB').resize((270, 480)))
    cols = 6; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 270, rows * 480))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(os.path.splitext(OUT)[0] + '_sheet.jpg', quality=78); print('sheet', len(tiles)); sys.exit()

enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT + '.video.mp4'], stdin=subprocess.PIPE)
coverim = Image.open(COVER).convert('RGB') if os.path.exists(COVER) else None
fi = 0; motion = []
for k, sh in enumerate(shots):
    src = make_src(sh, k); n = int(round(sh['b'] * FPS)) - int(round(sh['a'] * FPS)); prev = None
    for j in range(n):
        t = fi / FPS; fr = src.frame()
        a = np.asarray(fr.resize((54, 96)), dtype=np.float32)
        if prev is not None: motion.append((k, float(np.abs(a - prev).mean())))
        prev = a
        if t < T0 and coverim is not None: out = coverim
        else:
            im = fr.convert('RGBA')
            if j < 3 and k > 0:  # soft flash on cut
                im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.28 * (1 - j / 3))
            im.alpha_composite(overlay(t, seg_at(t), fr)); out = im.convert('RGB')
        enc.stdin.write(out.tobytes()); fi += 1
    src.close()
enc.stdin.close(); enc.wait()
# frozen-shot check: mean motion per shot
ms = {}
for k, m in motion: ms.setdefault(k, []).append(m)
json.dump({str(k): [round(float(np.median(v)), 2), round(float(np.min(v)), 2)] for k, v in ms.items()}, open(os.path.splitext(OUT)[0] + '.motion.json', 'w'))
print('frames', fi, 'dur', fi / FPS)
