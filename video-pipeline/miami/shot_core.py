def decode(path, ss, dur, vf, w, h):
    vf = vf if vf != 'null' else 'scale=3840:2160:flags=lanczos'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', path, '-t', f'{dur:.3f}', '-vf', vf + ',fps=30', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fs = w * h * 3; mv = memoryview(raw); return [mv[i:i + fs] for i in range(0, len(raw) - fs + 1, fs)]   # views, no copies (4K frames are 25 MB)
def ss5(u): u = min(1.0, max(0.0, u)); return u * u * u * (u * (u * 6 - 15) + 10)   # smootherstep, C2

class Shot:
    def __init__(s, sh, PW, PH):
        s.W, s.H = PW, PH; W, H = PW, PH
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
        W, H = s.W, s.H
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
        W, H = s.W, s.H
        """where the hidden detail really is (key point + measured motion, never clamped like the camera)."""
        k = s.keys[idx]; cx, cy, w = k[1], k[2], k[3]
        if s.sp.get('mark'): cx, cy = s.sp['mark']
        if idx in s.tr: tr = s.tr[idx][min(j, len(s.tr[idx]) - 1)]; cx += float(tr[0]); cy += float(tr[1])
        return cx, cy, w
    def cam(s, j):
        W, H = s.W, s.H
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
        W, H = s.W, s.H
        j = s.i if j is None else j; s.i = j + 1; fi = s.pos(j)
        im = s.image(fi); (cx, cy, w), (q, p) = s.cam(j); sc = W / w
        x0, y0, x1, y1 = s.box
        X0 = max(0, int(np.ceil((x0 - cx) * sc + W / 2))); X1 = min(W, int(np.floor((x1 - cx) * sc + W / 2)))
        Y0 = max(0, int(np.ceil((y0 - cy) * sc + H / 2))); Y1 = min(H, int(np.floor((y1 - cy) * sc + H / 2)))
        bx = (cx + (X0 - W / 2) / sc, cy + (Y0 - H / 2) / sc, cx + (X1 - W / 2) / sc, cy + (Y1 - H / 2) / sc)
        fg = im.resize((X1 - X0, Y1 - Y0), Image.LANCZOS, box=bx).filter(SHARP)
        if s.lut: fg = fg.point(s.lut)
        if X0 > 0 or Y0 > 0 or X1 < W or Y1 < H: out = Image.new('RGB', (W, H)) if s.sp.get('black') else blurfill(im.crop(s.box).reduce(8), W, H)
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
