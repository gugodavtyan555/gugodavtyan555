"""«GTA 6 против настоящего Майами» Short renderer (1080x1920, 30 fps) — split-screen format:
top pane = GTA 6 (Rockstar official media only), bottom pane = real Florida (US-government public-domain video, DVIDS),
full-screen shots for the twist. Camera/shot code = smile/render.py Shot (shot_core.py, pane-sized output).
usage: render.py WORKDIR OUT.mp4 [--sheet] [--from SEC --to SEC]
WORKDIR: tts/<id>.wav(+.words.json), dl/{A,T,L,X}.mp4, dl/shz/..., dl/real/<dvids id>.mp4"""
import sys, os, json, subprocess, math, numpy as np, soundfile as sf
ZCAP = 0.5
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30; SW, SH = 1920, 1080; DL = WD + '/dl/'
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s); BK = lambda s: ImageFont.truetype(FD + 'InterDisplay-Black.otf', s)
INK = (10, 12, 20); YEL = (255, 214, 40); RED = (255, 48, 64); TEAL = (40, 230, 210); PINK = (255, 60, 170); GREEN = (60, 230, 120); RED_ = (235, 40, 55); W_ = (255, 255, 255)
SRC = {'A': (DL + 'A.mp4', (0, 0, 3840, 2160), ''), 'T': (DL + 'T.mp4', (0, 216, 3840, 1944), ''), 'L': (DL + 'L.mp4', (214, 120, 3626, 2040), ''),
       'X': (DL + 'X.mp4', (0, 0, 3840, 2160), '')}
for _k in ('877300', '913911', '870601', '551583'): SRC[_k] = (DL + f'real/{_k}.mp4', (0, 0, 3840, 2160), '')
def IMG(rel): return ('I', DL + rel)
WIDE = None
exec(open(os.path.join(HERE, 'shot_core.py')).read())   # decode, ss5, Shot (pane-sized)
SHARP = ImageFilter.UnsharpMask(radius=1.4, percent=45, threshold=2)
def blurfill(small, w=W, h=H):
    bg = small.resize((int(small.width * h / small.height), h), Image.BILINEAR); x = max(0, (bg.width - w) // 2); bg = bg.crop((x, 0, x + w, h))
    bg = bg.resize((max(1, w // 8), max(1, h // 8))).filter(ImageFilter.GaussianBlur(6)).resize((w, h), Image.BILINEAR)
    return Image.eval(bg, lambda v: int(v * 0.45))

# panes
PW, PH = 1080, 680; TOPY, BOTY = 240, 950; SEAM = (TOPY + PH + BOTY) // 2   # 940
exec(open(os.path.join(HERE, 'plan.py')).read())   # PLAN, ANCH, COVER_TEXT
S = json.load(open(os.path.join(HERE, 'script.json')))
T0 = 0.4; GAP = 0.10
segs = []; t = T0
for s in S:
    d = sf.info(f"{WD}/tts/{s['id']}.wav").duration; words = json.load(open(f"{WD}/tts/{s['id']}.wav.words.json"))
    jt = ''; pos = []
    for w, a, b in words: w = w.strip(); st = len(jt) + (1 if jt else 0); jt += (' ' if jt else '') + w; pos += [(st, a), (len(jt), b)]
    xs = np.array([p[0] / len(jt) for p in pos]); ys = np.array([p[1] for p in pos]); disp = s['disp'].replace('*', ''); dw = []; i = 0
    hot = [False] * len(s['disp'].split(' ')); inkey = False
    for qi, tok in enumerate(s['disp'].split(' ')):
        st_ = tok.startswith('*') or tok.startswith('«*'); hot[qi] = inkey or st_
        if st_: inkey = True
        if tok.rstrip('.,!?:;—»').endswith('*'): inkey = False
    for tok in disp.split(' '):
        st = disp.index(tok, i); i = st + len(tok)
        dw.append((tok, t + float(np.interp(st / len(disp), xs, ys)), t + float(np.interp(i / len(disp), xs, ys)), hot[len(dw)]))
    ww = [(w.strip(), t + a, t + b) for w, a, b in words]
    segs.append(dict(id=s['id'], t=t, d=d, words=ww, disp=dw)); t += d + GAP
TOT = t + 1.6

def wtime(sid, stem, default=None):
    sg = next(x for x in segs if x['id'] == sid)
    return next((w[1] for w in sg['words'] if w[0].lower().strip('.,!?—–«»: ').startswith(stem)), sg['t'] if default is None else default)

# shots per pane: (pane, seg, a, b, spec)
shots = []
for i, sg in enumerate(segs):
    a = T0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    for pane, pl in PLAN[sg['id']].items():
        L = [p['b'] - p['a'] if not p.get('still') else p['b'] for p in pl]; acc = a; cuts = [a]
        for k in range(len(pl) - 1): acc += (b - a) * L[k] / sum(L); cuts.append(acc)
        cuts.append(b)
        for k, (stem, dt) in ANCH.get((sg['id'], pane), {}).items():
            wt = wtime(sg['id'], stem, -99)
            if cuts[k - 1] + 0.8 < wt + dt < cuts[k + 1] - 0.8: cuts[k] = wt + dt
        for k, sp in enumerate(pl): shots.append(dict(pane=pane, seg=sg['id'], a=cuts[k], b=cuts[k + 1], spec=sp))
for sh in shots:
    sh['f0'] = int(round(sh['a'] * FPS)); sh['f1'] = int(round(sh['b'] * FPS)); sh['n'] = sh['f1'] - sh['f0']
    sp = sh['spec']; need = sh['n']; have = int((sp['b'] - sp['a']) * FPS) - 1
    sh['k'] = 1 if (have >= need or sp.get('still')) else (need - 1) / (have - 1.02)
for sh in shots:   # decode only the centred part of a long window (4K frames are 25 MB each)
    sp = sh['spec']
    if sh['k'] == 1 and not sp.get('still') and (sp['b'] - sp['a']) * FPS > sh['n'] + 4:
        m = (sp['a'] + sp['b']) / 2; half = (sh['n'] + 3) / FPS / 2; sh['spec'] = {**sp, 'a': m - half, 'b': m + half}
bad = [(sh['seg'], sh['pane'], sh['n'], round(sh['k'], 2)) for sh in shots if sh['k'] > 5]; assert not bad, bad
json.dump(dict(segs=segs, shots=shots, total=TOT), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1, default=str)
PSIZE = {'top': (PW, PH), 'bot': (PW, PH), 'full': (W, H)}

# overlays
def pop(t, d=0.22):
    if t <= 0: return 0
    if t >= d: return 1.0
    u = t / d - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2
def place(ov, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1.0: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def tag(text, size=60, fill=YEL, fg=INK):
    f = BI(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    while tw > W - 260: size -= 4; f = BI(size); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 76, size + 46), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, im.width - 4, im.height - 4), radius=(size + 40) // 2, fill=fill + (245,), outline=(0, 0, 0, 255), width=5)
    d.text((im.width / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor='mm')
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (30, 40), im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (30, 30)); return sh
def label(text, fill, fg=W_, size=40):
    f = BK(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 44, size + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=14, fill=fill + (235,), outline=(0, 0, 0, 255), width=3)
    d.text((im.width / 2, im.height / 2 + 1), text, font=f, fill=fg, anchor='mm'); return im
def chip(text, size=30):
    f = BK(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 34, size + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=10, fill=(0, 0, 0, 170)); d.text((17, im.height / 2), text, font=f, fill=(255, 255, 255), anchor='lm'); return im
LAB_G = label('GTA 6', PINK); LAB_R = label('РЕАЛЬНОСТЬ', (20, 150, 140)); LAB_Q = label('?', (70, 70, 80))
LOGO = Image.open(os.path.join(HERE, '..', 'assets', 'logo.png')).convert('RGBA'); LOGO = LOGO.resize((int(LOGO.width * 220 / LOGO.height), 220))
SUB = tag('ПОДПИШИСЬ', 84, RED_, W_)
PILLS = {k: tag(*v) for k, v in PILL.items()}
PLACES = {k: (chip(a) if a else None, chip(b) if b else None) for k, (a, b) in PLACE.items()}
REVEAL = segs[1]['t']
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
    g = groups[gi]; txt = [w[0].upper() for w in g]; d = ImageDraw.Draw(Image.new('L', (1, 1))); sz = 88; f = BI(sz); sp = d.textlength(' ', font=f)
    ws = [d.textlength(x, font=f) for x in txt]; tw = sum(ws) + sp * (len(ws) - 1)
    if tw > W - 90: sz = int(88 * (W - 90) / tw); f = BI(sz); ws = [d.textlength(x, font=f) for x in txt]; sp = d.textlength(' ', font=f); tw = sum(ws) + sp * (len(ws) - 1)
    im = Image.new('RGBA', (W, 190), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); x = (W - tw) / 2
    for j, (s_, w_) in enumerate(zip(txt, ws)):
        dd.text((x, 95), s_, font=f, fill=GCOL.get(gi, YEL) if g[j][3] else (255, 255, 255), anchor='lm', stroke_width=10, stroke_fill=(0, 0, 0)); x += w_ + sp
    capcache[gi] = im; return im
def seg_at(t):
    cur = segs[0]
    for sg in segs:
        if t >= sg['t'] - 0.08: cur = sg
    return cur
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = Image.new('L', (1, H)); [g.putpixel((0, y), int(110 * max(0, 1 - y / 560) + 120 * max(0, (y - 1300) / 620) ** 1.3)) for y in range(H)]; SHADE.putalpha(g.resize((W, H)))
def overlay(t, sg, full):
    ov = SHADE.copy() if full else Image.new('RGBA', (W, H), (0, 0, 0, 0))
    st = t - sg['t']; sid = sg['id']
    if sid in PILLS: place(ov, PILLS[sid], W / 2, 140 if not full else 330, pop(st))
    if not full:
        rv = t >= REVEAL - 0.05
        lg, lr = (LAB_G, LAB_R) if rv else (LAB_Q, LAB_Q); sc = pop(t - REVEAL + 0.05) if rv else 1.0
        place(ov, lg, 30 + lg.width / 2, TOPY + 26 + lg.height / 2, sc); place(ov, lr, 30 + lr.width / 2, BOTY + 26 + lr.height / 2, sc)
        if rv and sid in PLACES:
            a, b = PLACES[sid]
            if a: place(ov, a, W - 30 - a.width / 2, TOPY + PH - 26 - a.height / 2, pop(st - 0.2))
            if b: place(ov, b, W - 30 - b.width / 2, BOTY + PH - 26 - b.height / 2, pop(st - 0.2))
    if t > TOT - 2.6: place(ov, LOGO, W / 2, 640, pop(t - (TOT - 2.6))); place(ov, SUB, W / 2, 880, pop(t - (TOT - 2.2)))
    capy = SEAM if not full else 1200
    for gi, gr in enumerate(groups):
        if gr[0][1] - 0.04 <= t <= gr[-1][2] + 0.12 or (gi + 1 < len(groups) and gr[0][1] - 0.04 <= t < groups[gi + 1][0][1] - 0.04 and t <= gr[-1][2] + 0.5):
            place(ov, caption(gi), W / 2, capy, pop(t - gr[0][1] + 0.04, 0.12)); break
    return ov

def shot_at(pane, f):
    return next((k for k, sh in enumerate(shots) if sh['pane'] == pane and sh['f0'] <= f < sh['f1']), None)
live = {}
def pane_frame(k, f):
    sh = shots[k]
    if k not in live:
        for q in [q for q in live if shots[q]['pane'] == sh['pane']]: del live[q]
        live[k] = Shot(sh, *PSIZE[sh['pane']])
    fr, ring, _, _ = live[k].frame(f - sh['f0']); return (fr, ring) if sh['pane'] == 'full' else fr
BG = Image.new('RGB', (W, H), INK)
def compose(f):
    t = f / FPS; sg = seg_at(t); kf = shot_at('full', f)
    if kf is not None:
        fr, ring = pane_frame(kf, f); im = fr.convert('RGBA'); first = f - shots[kf]['f0']
        if ring:
            (x0, y0, x1, y1), al, u = ring; d = ImageDraw.Draw(im); pul = 1 + 0.035 * np.sin(u * 28); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * pul + 10, (y1 - y0) / 2 * pul + 10
            for wd, col in ((16, (0, 0, 0, 128)), (8, RED + (255,))): d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=26, outline=col, width=wd)
    else:
        kt, kb = shot_at('top', f), shot_at('bot', f); top = pane_frame(kt, f); bot = pane_frame(kb, f)
        im = blurfill(top.resize((PW // 4, PH // 4)), W, H // 2 + 40).crop((0, 0, W, H // 2)); im2 = blurfill(bot.resize((PW // 4, PH // 4)), W, H // 2)
        canvas = Image.new('RGB', (W, H)); canvas.paste(im, (0, 0)); canvas.paste(im2, (0, H // 2)); canvas.paste(top, (0, TOPY)); canvas.paste(bot, (0, BOTY))
        d = ImageDraw.Draw(canvas); d.rectangle((0, TOPY + PH, W, BOTY), fill=(0, 0, 0)); d.line((0, TOPY - 2, W, TOPY - 2), fill=PINK, width=4); d.line((0, BOTY + PH + 1, W, BOTY + PH + 1), fill=(20, 150, 140), width=4)
        im = canvas.convert('RGBA'); first = min(f - shots[kt]['f0'], f - shots[kb]['f0'])
    if first < 3 and f > shots[0]['f0'] + 3: im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.14 * (1 - first / 3))
    im.alpha_composite(overlay(t, sg, kf is not None)); return im.convert('RGB')

COVER = os.path.splitext(OUT)[0] + '_cover.jpg'
NF = int(round(TOT * FPS))
if SHEET:
    fs = sorted(set(int((sh['f0'] * 0.35 + sh['f1'] * 0.65)) for sh in shots))
    tiles = [compose(f).resize((270, 480)) for f in fs]
    cols = 9; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 270, rows * 480))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(os.path.splitext(OUT)[0] + '_sheet.jpg', quality=82); print('sheet', len(fs), 'frames', NF); sys.exit()
F0 = int(float(sys.argv[sys.argv.index('--from') + 1]) * FPS) if '--from' in sys.argv else 0
F1 = min(NF, int(float(sys.argv[sys.argv.index('--to') + 1]) * FPS)) if '--to' in sys.argv else NF
vout = OUT + (f'.part{F0}.mp4' if '--from' in sys.argv else '.video.mp4')
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', vout], stdin=subprocess.PIPE)
if not os.path.exists(COVER):
    compose(int(COVER_T * FPS)).save('/tmp/miami_cover_frame.png'); live.clear(); cover.make3(COVER, '/tmp/miami_cover_frame.png', *COVER_TEXT)
coverim = Image.open(COVER).convert('RGB').resize((W, H))
for f in range(F0, F1):
    fr = coverim if f < shots[0]['f0'] else compose(f)
    enc.stdin.write(fr.tobytes())
    if f % 150 == 0: print('frame', f, flush=True)
enc.stdin.close(); enc.wait(); print('done', F0, F1)
