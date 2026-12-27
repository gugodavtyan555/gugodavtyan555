"""«Как быстро заработать в GTA 6» Short renderer (1080x1920, 30 fps), adapted from cheats/render.py.
usage: render.py WORKDIR OUT.mp4 [--sheet]   WORKDIR: tts/<id>.wav(+.words.json), dl/GTAVI_*.mp4. Writes OUT.timeline.json, OUT.motion.json."""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30; DL = WD + '/dl/'
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s)
NAVY = (20, 8, 48); PINK = (255, 62, 150); YEL = (255, 214, 40)
CAT = json.load(open(os.path.join(HERE, '..', 'footage', 'catalog.json')))
# source: file, content box (y0, h) inside 3840x2160 (Trailer 2 is letterboxed)
SRC = {'X': (DL + 'GTAVI_An_Extended_Look.mp4', 0, 2160), 'A': (DL + 'GTAVI_Trailer_1.mp4', 0, 2160), 'T': (DL + 'GTAVI_Trailer_2.mp4', 216, 1728)}
def scene(src, t): return next(s for s in CAT[src]['scenes'] if s['a'] <= t < s['b'])
# shot = (src, anchor inside the scene, cx or None=catalog, ramp)  ramp: speed ramp fast->slow
PLAN = {
 's01': [('A', 69.5, None, 1), ('T', 118.3, None, 1), ('X', 730.3, None, 1), ('A', 61.5, None, 0), ('A', 66.1, None, 0)],
 's02': [('X', 1063.2, None, 0), ('X', 1066.0, None, 1), ('X', 1068.7, None, 0), ('T', 126.2, None, 1)],
 's03': [('A', 48.0, None, 0), ('X', 740.0, None, 1), ('X', 816.5, None, 0), ('X', 1087.6, None, 0), ('X', 742.5, None, 1)],
 's04': [('X', 963.0, None, 0), ('X', 877.8, None, 1), ('X', 946.5, None, 0), ('X', 510.0, None, 0), ('T', 10.6, None, 1)],
 's05': [('X', 1133.0, None, 1), ('T', 138.6, None, 0), ('A', 36.5, None, 0), ('X', 995.5, None, 0), ('A', 31.3, None, 1)],
 's06': [('X', 703.7, None, 0), ('X', 709.0, None, 0), ('X', 715.0, None, 1), ('X', 1081.6, None, 0), ('X', 719.8, None, 1), ('X', 726.4, None, 0)],
 's07': [('A', 33.3, None, 0), ('A', 28.2, None, 1), ('A', 26.1, None, 0)],
}
S = json.load(open(os.path.join(HERE, 'script.json')))
KW = {'s01': ('25', 'двадцат'), 's02': ('6300', '6 300', 'шест'), 's03': ('15', 'пятнадцат'), 's04': ('20', 'двадцат'), 's05': ('10', 'десят'), 's06': ('25', 'двадцат')}
RANK = {'s02': '#5', 's03': '#4', 's04': '#3', 's05': '#2', 's06': '#1'}
BPM = 100; HB = 60 / BPM / 2; T0 = 0.4; GAP = 0.16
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
    kw = next((w[1] for w in ww if any(k in w[0].lower() for k in KW.get(s['id'], ()))), None)
    segs.append(dict(id=s['id'], cap=s['cap'], num=s.get('num'), t=t, d=d, words=ww, disp=dw, kw=kw)); t += d + GAP
TOT = t + 0.7
shots = []
for i, sg in enumerate(segs):
    a = 0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    pl = PLAN[sg['id']]; n = len(pl)
    cap = [(scene(p[0], p[1])['b'] - scene(p[0], p[1])['a'] - 0.24) / 0.72 for p in pl]; ds = [None] * n; left = b - a
    while True:  # equal shares, but no shot longer than its scene allows (max 1/0.72 slow-down)
        free = [k for k in range(n) if ds[k] is None]; sh_ = left / len(free); over = [k for k in free if cap[k] < sh_]
        if not over:
            for k in free: ds[k] = sh_
            break
        for k in over: ds[k] = cap[k]; left -= cap[k]
        if len(over) == len(free): print('WARN seg too long for shots', sg['id']); break
    acc = a; cuts = [a]
    for k in range(n - 1): acc += ds[k]; cuts.append(round(acc / HB) * HB)
    cuts.append(b)
    for k, sh in enumerate(pl): shots.append(dict(seg=sg['id'], a=cuts[k], b=cuts[k + 1], spec=sh))
for k in range(1, len(shots)): shots[k]['a'] = shots[k - 1]['b']
json.dump(dict(segs=segs, shots=shots, total=TOT), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1)

class Video:
    """decodes the shot window inside one catalog scene, then samples it with an optional speed ramp (fast in, slow out)."""
    def __init__(s, src, anc, cx, ramp, dur):
        sc = scene(src, anc); lo, hi = sc['a'] + 0.12, sc['b'] - 0.12; cx = sc['cx'] if cx is None else cx
        need = dur * (1.0 if not ramp else 1.0)
        sd = min(need, hi - lo); s0 = min(max(anc - sd / 2, lo), hi - sd)
        path, y0, ch = SRC[src]; cw = ch * 9 / 16; x = int(min(max(cx * 3840 - cw / 2, 0), 3840 - cw))
        vw, vh = 1188, 2112
        vf = f'crop={int(cw)}:{ch}:{x}:{y0},scale={vw}:{vh}:flags=bicubic,fps={FPS}'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{s0:.3f}', '-i', path, '-t', f'{sd + 0.1:.3f}', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        fs = vw * vh * 3; s.fr = [raw[i:i + fs] for i in range(0, len(raw) - fs + 1, fs)][:max(1, int(sd * FPS))]
        s.n = int(round(dur * FPS)); s.i = 0; s.vw, s.vh = vw, vh; s.ramp = ramp; s.slow = sd < dur * 0.98
    def frame(s):
        u = s.i / max(1, s.n - 1); s.i += 1
        p = (0.65 * u + 0.35 * (1 - (1 - u) ** 2)) if s.ramp else u           # ramp: 1.35x -> 0.65x
        fi = p * (len(s.fr) - 1); i0 = min(len(s.fr) - 1, int(fi)); w = fi - i0
        im = Image.frombuffer('RGB', (s.vw, s.vh), s.fr[i0])
        if w > 0.08 and i0 + 1 < len(s.fr): im = Image.blend(im, Image.frombuffer('RGB', (s.vw, s.vh), s.fr[i0 + 1]), w)  # smooth slow-mo
        z = 1.0 + 0.08 * u + (0.05 * (1 - u) ** 3 if s.ramp else 0); cw, ch = s.vw / z, s.vh / z
        x0, y0 = (s.vw - cw) / 2, (s.vh - ch) / 2
        return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    def close(s): s.fr = None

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
def slam(t):  # 2.2x -> 1x in 0.18 s with tiny overshoot
    if t <= 0: return 0
    if t >= 0.3: return 1.0
    if t < 0.18: u = t / 0.18; return 2.2 - 1.25 * (1 - (1 - u) ** 2)
    return 0.95 + 0.05 * (t - 0.18) / 0.12
def fade(t, hold, d=0.25): return 1.0 if t < hold else max(0.0, 1 - (t - hold) / d)
def big3d(text, size, stops, glow):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cover.text3d(im, H // 2, text, size, stops, glow=glow); return im.crop(im.getbbox())
GOLD = [(255, 250, 170), (255, 205, 40), (255, 120, 20)]; WHITE = [(255, 255, 255), (225, 215, 255), (150, 130, 235)]
CAP = {sg['id']: pill(sg['cap']) for sg in segs}
NUM = {sg['id']: big3d(sg['num'], 330, GOLD, (255, 150, 30)) for sg in segs if sg['num']}
RNK = {k: big3d(v, 520, WHITE, PINK) for k, v in RANK.items()}
LOGO = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); LOGO = LOGO.resize((int(LOGO.width * 260 / LOGO.height), 260))
SUB = pill('ПОДПИШИСЬ  ▶', 96, fill=(230, 30, 40), fg=(255, 255, 255), border=(255, 255, 255))
groups = []
for sg in segs:
    cur = []
    for w in sg['disp']:
        if cur and (len(cur) >= 3 or len(' '.join(x[0] for x in cur + [w])) > 20): groups.append(cur); cur = []
        cur.append(w)
    if cur: groups.append(cur)
FC = BI(84); capcache = {}
def caption(gi, wi):
    if (gi, wi) in capcache: return capcache[(gi, wi)]
    g = groups[gi]; txt = [w[0].upper() for w in g]; d = ImageDraw.Draw(Image.new('L', (1, 1))); f = FC; sp = d.textlength(' ', font=f)
    ws = [d.textlength(x, font=f) for x in txt]; tw = sum(ws) + sp * (len(ws) - 1)
    if tw > W - 80: f = BI(int(84 * (W - 80) / tw)); ws = [d.textlength(x, font=f) for x in txt]; sp = d.textlength(' ', font=f); tw = sum(ws) + sp * (len(ws) - 1)
    im = Image.new('RGBA', (W, 170), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = (W - tw) / 2
    for j, (s_, w_) in enumerate(zip(txt, ws)):
        hot = j == wi or any(c.isdigit() or c == '$' for c in s_)
        dd.text((x, 85), s_, font=f, fill=YEL if hot else (255, 255, 255), anchor='lm', stroke_width=9, stroke_fill=(0, 0, 0)); x += w_ + sp
    capcache[(gi, wi)] = im; return im
COVER = os.path.splitext(OUT)[0] + '_cover.jpg'
NUMY = 1180
def overlay(t, sg):
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if sg:
        st = t - sg['t']; sid = sg['id']
        place(ov, CAP[sid], W / 2, 330, pop(st))
        rk_end = (sg['kw'] - sg['t'] - 0.12) if sg['kw'] else 1.2
        if sid in RNK: place(ov, RNK[sid], W / 2, NUMY - 40, 0.62 * slam(st + 0.05), fade(st, min(1.0, rk_end - 0.18), 0.18))
        if sid in NUM and sg['kw'] is not None:
            u = t - sg['kw'] + 0.06; place(ov, NUM[sid], W / 2, NUMY, (0.78 if sid == 's01' else 0.64) * slam(u), fade(u, 2.2 if sid == 's01' else 1.7))
        if sid == 's07':
            place(ov, LOGO, W / 2, 980, pop(st - 0.15)); place(ov, SUB, W / 2, 1250, pop(st - 1.0))
    for gi, g in enumerate(groups):
        if g[0][1] - 0.05 <= t <= g[-1][2] + 0.2:
            wi = max([j for j, w in enumerate(g) if w[1] - 0.05 <= t] or [0]); place(ov, caption(gi, wi), W / 2, 1560); break
    return ov
def seg_at(t):
    cur = None
    for sg in segs:
        if t >= sg['t'] - 0.08: cur = sg
    return cur
def make_src(sh): sp = sh['spec']; return Video(sp[0], sp[1], sp[2], sp[3], sh['b'] - sh['a'])

if SHEET:
    tiles = []
    for k, sh in enumerate(shots):
        src = make_src(sh); n = int((sh['b'] - sh['a']) * FPS); m = n // 2; src.i = m; fr = src.frame(); src.close()
        tt = sh['a'] + (m + 0.5) / FPS; im = fr.convert('RGBA'); im.alpha_composite(overlay(tt, seg_at(tt))); tiles.append(im.convert('RGB').resize((216, 384)))
    cols = 8; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 216, rows * 384))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 216, (i // cols) * 384))
    sheet.save(os.path.splitext(OUT)[0] + '_sheet.jpg', quality=80); print('sheet', len(tiles)); sys.exit()

enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT + '.video.mp4'], stdin=subprocess.PIPE)
coverim = Image.open(COVER).convert('RGB') if os.path.exists(COVER) else None
fi = 0; motion = []; slow = []
for k, sh in enumerate(shots):
    src = make_src(sh); slow.append(src.slow); n = int(round(sh['b'] * FPS)) - int(round(sh['a'] * FPS)); prev = None
    for j in range(n):
        t = fi / FPS; fr = src.frame(); a = np.asarray(fr.resize((54, 96)), dtype=np.float32)
        if prev is not None: motion.append((k, float(np.abs(a - prev).mean())))
        prev = a
        if t < T0 and coverim is not None: out = coverim
        else:
            im = fr.convert('RGBA')
            if j < 3 and k > 0: im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.22 * (1 - j / 3))
            im.alpha_composite(overlay(t, seg_at(t))); out = im.convert('RGB')
        enc.stdin.write(out.tobytes()); fi += 1
    src.close()
enc.stdin.close(); enc.wait()
ms = {}
for k, m in motion: ms.setdefault(k, []).append(m)
json.dump({str(k): [round(float(np.median(v)), 2), round(float(np.min(v)), 2), slow[k]] for k, v in ms.items()}, open(os.path.splitext(OUT)[0] + '.motion.json', 'w'))
print('frames', fi, 'dur', fi / FPS)
