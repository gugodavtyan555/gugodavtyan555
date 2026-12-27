"""«Пасхалки в трейлерах GTA 6» Short renderer (1080x1920, 30 fps) — 'detective' style.
Each easter egg is shown in official Rockstar footage: the shot opens wide (whole 16:9 frame, sharp, blurred fill),
a ring marks where the egg hides, then the camera zooms into it from the native 4K pixels (no upscaled proxies),
slowed down with frame blending. Real-world photos only where the egg points to something real.
usage: render.py WORKDIR OUT.mp4 [--sheet]
WORKDIR: tts/<id>.wav(+.words.json), dl/GTAVI_Trailer_{1,2}.mp4, dl/real/*"""
import sys, os, json, subprocess, numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'doc'))
import cover
WD, OUT = sys.argv[1], sys.argv[2]; SHEET = '--sheet' in sys.argv
W, H, FPS = 1080, 1920, 30; DL = WD + '/dl/'
FD = '/usr/share/fonts/opentype/inter/'; BI = lambda s: ImageFont.truetype(FD + 'InterDisplay-BlackItalic.otf', s); BK = lambda s: ImageFont.truetype(FD + 'InterDisplay-Black.otf', s)
INK = (10, 12, 20); YEL = (255, 214, 40); RED = (255, 48, 64); TEAL = (40, 230, 210)
SRC = {'A': (DL + 'GTAVI_Trailer_1.mp4', (0, 0, 3840, 2160), 'ТРЕЙЛЕР 1'), 'T': (DL + 'GTAVI_Trailer_2.mp4', (0, 216, 3840, 1728), 'ТРЕЙЛЕР 2')}
BANNER = [(13.8, 3350, 12), (14.0, 3322, 88), (14.2, 3302, 170), (14.4, 3284, 246), (14.6, 3266, 304), (14.8, 3248, 344), (15.0, 3226, 372),
          (15.2, 3204, 392), (15.4, 3182, 384), (15.6, 3160, 424), (15.8, 3138, 428), (16.0, 3114, 448), (16.2, 3086, 452), (16.4, 3048, 470)]   # flag centre, tracked by colour
BANNER = [(t, x + 270, y + 20) for t, x, y in BANNER]   # centre of plane + banner text
# template-tracked (track.py) points: billboard centre, 'no cash in underwear' sign, Tom Petty face on the moving shop door
BILL = [(60.47, 650, 514), (60.57, 606, 498), (60.67, 610, 500), (60.77, 680, 500), (60.87, 824, 510), (60.97, 986, 520), (61.07, 1144, 538), (61.17, 1366, 546)]
SIGN = [(76.9, 3200, 730), (77.0, 3240, 760), (77.1, 3284, 796), (77.2, 3328, 840), (77.3, 3360, 882), (77.4, 3390, 944), (77.5, 3434, 1048), (77.6, 3480, 1140), (77.7, 3534, 1232), (77.8, 3596, 1340), (77.9, 3664, 1470)]
PETTY = [(t, x - 20, y + 120) for t, x, y in [(76.8, 2926, 260), (76.9, 3000, 318), (77.0, 3040, 330), (77.1, 3080, 348), (77.2, 3120, 368), (77.3, 3148, 392), (77.4, 3174, 434),
         (77.5, 3212, 514), (77.6, 3254, 586), (77.7, 3302, 660), (77.8, 3356, 750), (77.9, 3416, 858), (78.0, 3476, 966), (78.1, 3526, 1038), (78.2, 3568, 1076)]]
# shots: ('z', src, a, b, target, w_target, z0, z1) — zoom from wide into target (cx,cy) or tracked list, target width in 4K px; z0..z1 = part of shot where the zoom happens
#        ('v', src, a, b, cx, cy, z)  — plain 9:16 crop (cx,cy relative to content box), z = zoom (1 = full height)
#        ('w', src, a, b)             — whole 16:9 frame, sharp, on blurred fill
#        ('i', file, cx, cy, z, credit) — real-world photo, Ken Burns push-in, credit line
PLAN = {
 'hook': [('v', 'T', 11.47, 13.0, 0.5, 0.5, 1.0)],
 's01': [('v', 'T', 18.84, 20.45, 0.47, 0.5, 1.0), ('w', 'T', 20.5, 23.25), ('v', 'T', 23.3, 26.4, 0.5, 0.5, 1.0), ('w', 'T', 6.0, 7.9)],
 's02': [('z', 'A', 13.9, 16.4, BANNER, 720, 0.12, 0.5), ('i', 'real/banner_plane.jpg', 0.5, 0.5, 1.0, 'Фото: Tony Webster, CC BY 2.0'), ('w', 'A', 11.0, 13.3), ('w', 'A', 21.5, 23.2)],
 's03': [('w', 'A', 60.47, 61.25), ('z', 'A', 60.47, 61.05, BILL, 950, 0.08, 0.45), ('v', 'A', 61.3, 62.53, 0.45, 0.5, 1.0)],
 's04': [('v', 'A', 68.5, 70.4, 0.45, 0.5, 1.0), ('z', 'A', 76.9, 77.85, SIGN, 560, 0.08, 0.5), ('z', 'A', 77.3, 78.2, PETTY, 720, 0.0, 0.4),
         ('i', 'real/petty1.jpg', 0.5, 0.38, 1.0, 'Фото: Takahiro Kyono, CC BY 2.0'), ('v', 'A', 6.5, 8.3, 0.5, 0.5, 1.0)],
 's05': [('w', 'T', 118.84, 119.62), ('z', 'T', 118.84, 119.62, (2480, 1480), 970, 0.05, 0.45), ('rv', 'real/manatee.webm', 2.0, 5.0, 'Видео: SURFit, CC BY 2.0')],
 's06': [('z', 'T', 34.9, 38.33, (2130, 1020), 1350, 0.25, 0.6)],
 's07': [('z', 'T', 129.4, 131.7, (2170, 820), 1300, 0.15, 0.6), ('z', 'T', 131.7, 134.38, (2200, 760), 1150, 0.0, 0.3)],
 's08': [('w', 'T', 151.6, 152.5), ('v', 'A', 21.5, 23.3, 0.5, 0.5, 1.0)],
}
S = json.load(open(os.path.join(HERE, 'script.json')))
ANCH = {'s01': {1: 'но', 2: 'подкол', 3: 'когда'}, 's02': {1: 'это', 2: 'такие', 3: 'майами-бич'}, 's03': {1: 'таблет', 2: 'стёб'}, 's04': {1: 'табличк', 2: 'наклейк', 3: 'том', 4: 'его'},
        's05': {1: 'это', 2: 'только'}, 's07': {1: 'фанат'}, 's08': {1: 'пиши'}}
NUM = {'s01': ('90', '90+ ВИДЕО')}
HOOK = (11.55, 12.95)   # T2: Jason «Well, just fixing some leaks.» (original trailer audio)
T0 = 0.4; GAP = 0.14
real_ok = lambda p: not (isinstance(p, tuple) and p[0] in ('i', 'rv') and not os.path.exists(DL + p[1]))
ORIG = {k: [i for i, p in enumerate(v) if real_ok(p)] for k, v in PLAN.items()}   # anchors refer to the full plan's shot numbers
for k in PLAN: PLAN[k] = [p for p in PLAN[k] if real_ok(p)]
segs = [dict(id='hook', t=T0, d=HOOK[1] - HOOK[0], words=[], disp=[], kw=None)]; t = T0 + HOOK[1] - HOOK[0] + 0.1
for s in S:
    d = sf.info(f"{WD}/tts/{s['id']}.wav").duration; words = json.load(open(f"{WD}/tts/{s['id']}.wav.words.json"))
    jt = ''; pos = []
    for w, a, b in words: w = w.strip(); st = len(jt) + (1 if jt else 0); jt += (' ' if jt else '') + w; pos += [(st, a), (len(jt), b)]
    xs = np.array([p[0] / len(jt) for p in pos]); ys = np.array([p[1] for p in pos]); disp = s['disp']; dw = []; i = 0
    for tok in disp.split(' '):
        st = disp.index(tok, i); i = st + len(tok)
        dw.append((tok, t + float(np.interp(st / len(disp), xs, ys)), t + float(np.interp(i / len(disp), xs, ys))))
    ww = [(w.strip(), t + a, t + b) for w, a, b in words]
    kw = next((w[1] for w in ww if any(w[0].lower().startswith(k) for k in NUM.get(s['id'], ('~',))[:1])), None)
    segs.append(dict(id=s['id'], cap=s['cap'], t=t, d=d, words=ww, disp=dw, kw=kw)); t += d + GAP
TOT = t + 0.9
def wlen(sp): return {'z': lambda: sp[3] - sp[2], 'v': lambda: sp[3] - sp[2], 'w': lambda: sp[3] - sp[2], 'rv': lambda: sp[3] - sp[2]}.get(sp[0], lambda: 1.8)()
shots = []
for i, sg in enumerate(segs):
    a = 0 if i == 0 else sg['t'] - GAP / 2; b = TOT if i == len(segs) - 1 else segs[i + 1]['t'] - GAP / 2
    pl = PLAN[sg['id']]; L = [max(wlen(p), 1.2) for p in pl]; acc = a; cuts = [a]
    for k in range(len(pl) - 1): acc += (b - a) * L[k] / sum(L); cuts.append(acc)
    cuts.append(b)
    for k0, stem in ANCH.get(sg['id'], {}).items():   # cut exactly where the line names what the next shot shows
        if k0 not in ORIG[sg['id']]: continue
        k = ORIG[sg['id']].index(k0)
        if k == 0: continue
        wt = next((w[1] for w in sg['words'] if w[0].lower().strip('.,!?—–«»: ').startswith(stem)), None)
        if wt is not None and cuts[k - 1] + 0.5 < wt - 0.1 < cuts[k + 1] - 0.5: cuts[k] = wt - 0.1
    for k, sh in enumerate(pl): shots.append(dict(seg=sg['id'], a=cuts[k], b=cuts[k + 1], spec=sh))
for k in range(1, len(shots)): shots[k]['a'] = shots[k - 1]['b']
for sh in shots:
    sp = sh['spec']; sh['speed'] = round(min(1.0, wlen(sp) / (sh['b'] - sh['a'])), 2) if sp[0] != 'i' else None
json.dump(dict(segs=segs, shots=shots, total=TOT, hook=list(HOOK)), open(os.path.splitext(OUT)[0] + '.timeline.json', 'w'), ensure_ascii=False, indent=1)

SHARP = ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2)
def decode(path, a, b, vf, w, h):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', path, '-t', f'{b - a:.3f}', '-vf', vf + ',fps=30', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fs = w * h * 3; return [raw[i:i + fs] for i in range(0, len(raw) - fs + 1, fs)]
class Clip:
    """frame-blended playback of window a..b over `dur` (slow motion if shorter); if longer, centre part is used."""
    def setup(s, a, b, dur):
        if b - a > dur: m = (a + b) / 2; a, b = m - dur / 2, m + dur / 2
        s.a, s.b = a, b; s.n = int(round(dur * FPS)); s.i = 0; s.boom = (b - a) / dur < 0.4; return a, b
    def upos(s):   # source position 0..1; very slow shots play forward then back (boomerang) instead of ghosty 0.2x slow motion
        u = s.i / max(1, s.n - 1)
        if not s.boom: return u
        return u * 2 if u < 0.5 else 2 - u * 2
    def pick(s, frames, size):
        u = s.upos(); fi = u * (len(frames) - 1); i0 = min(len(frames) - 1, int(fi)); w = fi - i0
        im = Image.frombuffer('RGB', size, frames[i0])
        if w > 0.08 and i0 + 1 < len(frames): im = Image.blend(im, Image.frombuffer('RGB', size, frames[i0 + 1]), w)
        return im, u, s.a + u * (s.b - s.a)
def blurfill(im):
    bg = im.resize((int(im.width * H / im.height), H), Image.BILINEAR); x = (bg.width - W) // 2; bg = bg.crop((x, 0, x + W, H))
    bg = bg.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
    return ImageEnhance.Brightness(bg).enhance(0.45)
class Plain(Clip):
    def __init__(s, src, a, b, cx, cy, z, dur):
        a, b = s.setup(a, b, dur); path, (x0, y0, bw, bh), _ = SRC[src]; ch = bh / z; cw = ch * 9 / 16
        x = min(max(x0 + cx * bw - cw / 2, x0), x0 + bw - cw); y = min(max(y0 + cy * bh - ch / 2, y0), y0 + bh - ch)
        s.sz = (1188, 2112); s.fr = decode(path, a, b, f"crop={int(cw)}:{int(ch)}:{int(x)}:{int(y)},scale=1188:2112:flags=lanczos", *s.sz)
    def frame(s):
        im, u, _ = s.pick(s.fr, s.sz); s.i += 1; z = 1.0 + 0.06 * u; cw, ch = s.sz[0] / z, s.sz[1] / z; x0, y0 = (s.sz[0] - cw) / 2, (s.sz[1] - ch) / 2
        return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch)).filter(SHARP), None
class Wide(Clip):
    def __init__(s, src, a, b, dur):
        a, b = s.setup(a, b, dur); path, (x0, y0, bw, bh), _ = SRC[src]; s.sz = (1920, int(1920 * bh / bw) // 2 * 2)
        s.fr = decode(path, a, b, f"crop={bw}:{bh}:{x0}:{y0},scale={s.sz[0]}:{s.sz[1]}:flags=lanczos", *s.sz)
    def frame(s):
        im, u, _ = s.pick(s.fr, s.sz); s.i += 1; z = 1.0 + 0.05 * u
        fg = im.resize((int(W * z), int(W * z * im.height / im.width)), Image.LANCZOS).filter(SHARP); out = blurfill(im)
        out.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2 - 40)); return out, None
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
class Zoom(Clip):
    def __init__(s, src, a, b, tgt, tw, z0, z1, dur):
        a, b = s.setup(a, b, dur); s.path, s.box, _ = SRC[src]; s.tgt, s.tw, s.z0, s.z1 = tgt, tw, z0, z1
        x0, y0, bw, bh = s.box; s.full = (x0, y0, x0 + bw, y0 + bh)
        s.psz = (1920, int(1920 * bh / bw) // 2 * 2)
        s.pfr = decode(s.path, a, b, f"crop={bw}:{bh}:{x0}:{y0},scale={s.psz[0]}:{s.psz[1]}:flags=lanczos", *s.psz)
        # native 4K region = union of every view narrower than 2x the output width
        rs = [s.view(k / 40, a + (b - a) * k / 40) for k in range(41)]; rs = [r for r in rs if r[2] - r[0] < 2 * W * 1.6] or rs[-1:]
        rx0 = max(0, int(min(r[0] for r in rs)) - 8); ry0 = max(0, int(min(r[1] for r in rs)) - 8)
        rx1 = min(3840, int(max(r[2] for r in rs)) + 8); ry1 = min(2160, int(max(r[3] for r in rs)) + 8)
        rw, rh = (rx1 - rx0) // 2 * 2, (ry1 - ry0) // 2 * 2; s.reg = (rx0, ry0, rw, rh)
        s.rfr = decode(s.path, a, b, f"crop={rw}:{rh}:{rx0}:{ry0}", rw, rh)
    def centre(s, ts):
        if isinstance(s.tgt, list):
            T = [p[0] for p in s.tgt]; return float(np.interp(ts, T, [p[1] for p in s.tgt])), float(np.interp(ts, T, [p[2] for p in s.tgt]))
        return s.tgt
    def target(s, ts):
        cx, cy = s.centre(ts); w = s.tw; h = w * 16 / 9; x0, y0, x1, y1 = s.full
        h = min(h, y1 - y0); x = min(max(cx - w / 2, x0), x1 - w); y = min(max(cy - h / 2, y0), y1 - h); return (x, y, x + w, y + h)
    def view(s, u, ts):
        p = ease((u - s.z0) / max(1e-3, s.z1 - s.z0)); T = s.target(ts); F = s.full
        lw = np.exp(np.log(F[2] - F[0]) * (1 - p) + np.log(T[2] - T[0]) * p); fw = (lw - (T[2] - T[0])) / max(1e-6, (F[2] - F[0]) - (T[2] - T[0]))
        return tuple(F[k] * fw + T[k] * (1 - fw) for k in range(4))
    def frame(s):
        u = s.i / max(1, s.n - 1)
        prox, _, ts = s.pick(s.pfr, s.psz); reg, _, _ = s.pick(s.rfr, (s.reg[2], s.reg[3])); s.i += 1
        v = s.view(u, ts); vw, vh = v[2] - v[0], v[3] - v[1]; sc = min(W / vw, H / vh); ow, oh = int(vw * sc), int(vh * sc)
        rx0, ry0, rw, rh = s.reg
        if v[0] >= rx0 and v[1] >= ry0 and v[2] <= rx0 + rw and v[3] <= ry0 + rh:
            fg = reg.resize((ow, oh), Image.LANCZOS, box=(v[0] - rx0, v[1] - ry0, v[2] - rx0, v[3] - ry0))
        else:
            k = s.psz[0] / (s.full[2] - s.full[0]); fx, fy = s.full[0], s.full[1]
            fg = prox.resize((ow, oh), Image.LANCZOS, box=((v[0] - fx) * k, (v[1] - fy) * k, (v[2] - fx) * k, (v[3] - fy) * k))
        out = blurfill(prox) if (ow < W - 2 or oh < H - 2) else Image.new('RGB', (W, H)); ox, oy = (W - ow) // 2, (H - oh) // 2; out.paste(fg.filter(SHARP), (ox, oy))
        T = s.target(ts); ring = None; p = ease((u - s.z0) / max(1e-3, s.z1 - s.z0))
        if p < 0.85:   # mark the hiding place while the camera travels to it
            rb = (ox + (T[0] - v[0]) * sc, oy + (T[1] - v[1]) * sc, ox + (T[2] - v[0]) * sc, oy + (T[3] - v[1]) * sc)
            rb = (max(6, rb[0]), max(oy + 6, rb[1]), min(W - 6, rb[2]), min(oy + oh - 6, rb[3])); ring = (rb, (1 - p / 0.85), u)
        return out, ring
class Photo:
    def __init__(s, path, cx, cy, z, credit, dur):
        im = Image.open(DL + path).convert('RGB'); s.im = ImageEnhance.Contrast(im).enhance(1.05); s.cx, s.cy, s.z = cx, cy, z; s.n = max(1, int(round(dur * FPS))); s.i = 0; s.credit = credit
        s.port = s.im.height > s.im.width * 1.2
    def frame(s):
        u = s.i / max(1, s.n - 1); s.i += 1; e = ease(u) * 0.6 + u * 0.4; iw, ih = s.im.size
        if s.port:
            z = s.z * (1.0 + 0.12 * e); ch = ih / z; cw = ch * 9 / 16
            if cw > iw: cw = iw; ch = cw * 16 / 9
            x = min(max(s.cx * iw - cw / 2, 0), iw - cw); y = min(max(s.cy * ih - ch / 2, 0), ih - ch)
            return s.im.resize((W, H), Image.LANCZOS, box=(x, y, x + cw, y + ch)).filter(SHARP), None
        z = 1.0 + 0.1 * e; cw = iw / z; ch = ih / z; x = (iw - cw) * (0.3 + 0.4 * u); y = (ih - ch) / 2
        fg = s.im.resize((W, int(W * ih / iw)), Image.LANCZOS, box=(x, y, x + cw, y + ch)).filter(SHARP); out = blurfill(s.im); out.paste(fg, (0, (H - fg.height) // 2 - 40)); return out, None
class RealVid(Clip):
    def __init__(s, path, a, b, credit, dur):
        a, b = s.setup(a, b, dur); s.credit = credit; pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', DL + path], capture_output=True, text=True).stdout.split(',')
        w0, h0 = int(pr[0]), int(pr[1]); s.sz = (w0 // 2 * 2, h0 // 2 * 2); s.fr = decode(DL + path, a, b, f"scale={s.sz[0]}:{s.sz[1]}", *s.sz)
    def frame(s):
        im, u, _ = s.pick(s.fr, s.sz); s.i += 1; z = 1.0 + 0.05 * u
        fg = im.resize((int(W * z), int(W * z * im.height / im.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.0, 70, 2)); out = blurfill(im)
        out.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2 - 40)); return out, None

def pop(t, d=0.22):
    if t <= 0: return 0
    if t >= d: return 1.0
    u = t / d - 1; return 1 + 2.7 * u ** 3 + 1.7 * u ** 2
def slam(t):
    if t <= 0: return 0
    if t >= 0.3: return 1.0
    if t < 0.18: u = t / 0.18; return 2.2 - 1.25 * (1 - (1 - u) ** 2)
    return 0.95 + 0.05 * (t - 0.18) / 0.12
def place(ov, im, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0.02: return
    if scale != 1.0: im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if alpha < 1.0: im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * alpha)))
    ov.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def glass(size):   # magnifier icon
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = size * 0.3; c = size * 0.38
    d.line((c + r * 0.7, c + r * 0.7, size * 0.9, size * 0.9), fill=INK, width=int(size * 0.2)); d.line((c + r * 0.7, c + r * 0.7, size * 0.88, size * 0.88), fill=YEL, width=int(size * 0.12))
    d.ellipse((c - r, c - r, c + r, c + r), outline=INK, width=int(size * 0.16)); d.ellipse((c - r, c - r, c + r, c + r), outline=YEL, width=int(size * 0.09)); return im
def tag(text, size=78, icon=True, fill=YEL, fg=INK):
    f = BI(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    while tw > W - 260: size -= 4; f = BI(size); tw = d.textlength(text, font=f)
    ic = int(size * 1.15) if icon else 0; im = Image.new('RGBA', (int(tw) + 80 + ic, size + 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(18, 4), (im.width - 4, 4), (im.width - 18, im.height - 4), (4, im.height - 4)], fill=fill + (245,))   # slanted label
    if icon: im.alpha_composite(glass(ic), (26, (im.height - ic) // 2))
    d.text((40 + ic + tw / 2, im.height / 2 + 2), text, font=f, fill=fg, anchor='mm')
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (30, 42), im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im, (30, 30)); return sh
def chip(text, size=40):
    f = BK(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f)
    im = Image.new('RGBA', (int(tw) + 70, size + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=12, fill=(0, 0, 0, 170)); d.ellipse((18, im.height / 2 - 8, 34, im.height / 2 + 8), fill=RED)
    d.text((46, im.height / 2), text, font=f, fill=(255, 255, 255), anchor='lm'); return im
def credit(text):
    f = BK(30); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(text, font=f); im = Image.new('RGBA', (int(tw) + 30, 48), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((15, 24), text, font=f, fill=(255, 255, 255, 230), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0)); return im
def big3d(text, size, stops, glow):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cover.text3d(im, H // 2, text, size, stops, glow=glow); return im.crop(im.getbbox())
GOLD = [(255, 250, 170), (255, 205, 40), (255, 120, 20)]; WHITE = [(255, 255, 255), (225, 215, 255), (150, 130, 235)]
CAP = {sg['id']: tag(sg['cap']) for sg in segs if sg['id'] != 'hook'}
NUMI = {k: big3d(v[1], 190, GOLD, (255, 150, 30)) for k, v in NUM.items()}
REAL = tag('В РЕАЛЬНОСТИ', 64, icon=False, fill=TEAL)
HOOK_T = [big3d('«ЧИНЮ ПРОТЕЧКИ»', 150, WHITE, (255, 62, 150)), credit('Just fixing some leaks')]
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
COVER = os.path.splitext(OUT)[0] + '_cover.jpg'
CAPY = 1590
def fmt(ts): return f"{int(ts // 60)}:{int(ts % 60):02d}"
def overlay(t, sg, sh, ring, st_src):
    ov = SHADE.copy(); d = ImageDraw.Draw(ov)
    if ring:   # pulsing marker around the hiding place
        (x0, y0, x1, y1), al, u = ring; pul = 1 + 0.04 * np.sin(u * 30); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; hw, hh = (x1 - x0) / 2 * pul + 10, (y1 - y0) / 2 * pul + 10
        a = int(255 * min(1, al * 1.6))
        for wd, col in ((16, (0, 0, 0, a // 2)), (8, RED + (a,))): d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=26, outline=col, width=wd)
    if sg:
        st = t - sg['t']; sid = sg['id']
        if sid == 'hook':
            place(ov, HOOK_T[0], W / 2, 1180, pop(st)); place(ov, HOOK_T[1], W / 2, 1300, pop(st - 0.3))
        else:
            place(ov, CAP[sid], W / 2, 300, pop(st))
            if sid in NUMI and sg['kw'] is not None:
                u = t - sg['kw'] + 0.06; place(ov, NUMI[sid], W / 2, 820, 0.8 * slam(u), 1.0 if u < 2.2 else max(0, 1 - (u - 2.2) / 0.2))
            if sid == 's08':
                place(ov, LOGO, W / 2, 820, pop(st - 0.15)); place(ov, SUB, W / 2, 1120, pop(st - 1.0))
    if sh:
        sp = sh['spec']
        if sp[0] in ('z', 'v', 'w') and st_src is not None and sh['seg'] != 's08': place(ov, chip(f"{SRC[sp[1]][2]} · {fmt(st_src)}"), W / 2, 420 if sg and sg['id'] != 'hook' else 300)
        if sp[0] in ('i', 'rv'): place(ov, REAL, W / 2, 440, pop(t - sh['a'])); place(ov, credit(sp[-1]), W / 2, 1460)
    for gi, gr in enumerate(groups):
        if gr[0][1] - 0.05 <= t <= gr[-1][2] + 0.2:
            wi = max([j for j, w in enumerate(gr) if w[1] - 0.05 <= t] or [0]); place(ov, caption(gi, wi), W / 2, CAPY); break
    return ov
def seg_at(t):
    cur = None
    for sg in segs:
        if t >= sg['t'] - 0.08: cur = sg
    return cur
def make_src(sh):
    sp = sh['spec']; d = sh['b'] - sh['a']
    return {'z': Zoom, 'v': Plain, 'w': Wide, 'i': Photo, 'rv': RealVid}[sp[0]](*sp[1:], d)
def src_time(sh, src):
    if not hasattr(src, 'a') or sh['spec'][0] in ('rv',): return None
    src.i -= 1; u = src.upos(); src.i += 1; return src.a + u * (src.b - src.a)

if not os.path.exists(COVER):
    z = Zoom('A', 76.9, 77.0, (3120, 660), 1150, 0.0, 0.01, 0.1); z.i = 2; fr, _ = z.frame(); fp = '/tmp/ee_cover_frame.png'; fr.save(fp)
    cover.make3(COVER, fp, 'ПАСХАЛКИ', 'GTA 6', 'ТЫ НЕ ЗАМЕТИЛ')
if SHEET:   # mid + zoomed-end frame of every shot, with overlays, to check at phone size
    tiles = []
    for sh in shots:
        for q in (0.3, 0.92):
            tt = sh['a'] + (sh['b'] - sh['a']) * q; src = make_src(sh); src.i = int((tt - sh['a']) * FPS); fr, ring = src.frame()
            im = fr.convert('RGBA'); im.alpha_composite(overlay(tt, seg_at(tt), sh, ring, src_time(sh, src))); tiles.append(im.convert('RGB').resize((270, 480)))
    cols = 8; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 270, rows * 480))
    for i, im in enumerate(tiles): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
    sheet.save(os.path.splitext(OUT)[0] + '_sheet.jpg', quality=82); print('sheet', len(tiles), [(sh['seg'], sh['spec'][0], sh['speed'], round(sh['b'] - sh['a'], 2)) for sh in shots]); sys.exit()

enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', OUT + '.video.mp4'], stdin=subprocess.PIPE)
coverim = Image.open(COVER).convert('RGB'); fi = 0
for k, sh in enumerate(shots):
    src = make_src(sh); n = int(round(sh['b'] * FPS)) - int(round(sh['a'] * FPS))
    for j in range(n):
        t = fi / FPS; fr, ring = src.frame()
        if t < T0: out = coverim
        else:
            im = fr.convert('RGBA')
            if j < 3 and k > 0: im = Image.blend(im, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.2 * (1 - j / 3))
            im.alpha_composite(overlay(t, seg_at(t), sh, ring, src_time(sh, src))); out = im.convert('RGB')
        enc.stdin.write(out.tobytes()); fi += 1
    print(k, sh['seg'], sh['spec'][0], flush=True)
enc.stdin.close(); enc.wait(); print('frames', fi, 'dur', fi / FPS)
