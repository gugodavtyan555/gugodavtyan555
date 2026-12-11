#!/usr/bin/env python3
"""English Fix long video (1920x1080, 8-10 min) from long/<id>.json.
Usage: python3 make_long.py <id>   [EST=1 to only estimate]
Outputs: out/<id>_long.mp4, out/<id>_thumb.png (1280x720), posts/<id>_long.md (title, description+chapters, tags)."""
import os, sys, json, math, random, subprocess, hashlib
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import make, puppets, scenes_l, music
W, H, FPS = 1920, 1080, 25
make.SPEED = float(os.environ.get("SPEED", "0.97")); GAP = 0.15
COUNT = 3.0      # 3-2-1 countdown (visual cue, ticks)
MUSIC_VOL = 0.0  # owner 2026-12-10: NO background music in any video (sfx stay)
F = make.F; NAVY = (30, 45, 110); RED = (215, 35, 55); GRN = (30, 160, 80); YEL = (255, 215, 40)
NUM = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]

def plain(t): return t.replace("[[", "").replace("]]", "")

BEATS = [("WAIT FOR IT...", "😳"), ("IT GETS WORSE!", "🙈"), ("PLOT TWIST!", "😂"), ("OH NO...", "🤦")]

def build(spec):
    """Flatten spec -> list of segments. After 4 mistake/correction pairs in a row a 1 s
    'beat' (reaction sticker + sound + zoom punch) breaks the rhythm."""
    segs = []; nb = 0
    for ci, ch in enumerate(spec["chapters"]):
        run = 0
        def say(w, t, **kw): segs.append(dict(kind="say", ch=ci, who=w, text=t, **kw))
        if ch.get("intro"): say("T", ch["intro"], banner=True)
        for l in ch.get("lines", []):
            if "ask" in l:
                say("T", l["ask"], card=l["ask"].split("? ", 1)[-1] if "? " in l["ask"] else l["ask"], card_q=True)
                segs.append(dict(kind="count", ch=ci, card=l["ask"].split("? ", 1)[-1]))
                say("T", l["answer"], chip_ok=l["answer"]); run = 0
            else:
                if l.get("chip") and run >= 4:
                    segs.append(dict(kind="beat", ch=ci, beat=BEATS[nb % len(BEATS)])); nb += 1; run = 0
                say(l["w"], l["t"], chip=l.get("chip"), chip_ok=l.get("chip_ok"), icon=l.get("icon"), lit=l.get("lit"))
                if l.get("chip_ok"): run += 1
        for qi, (bad, good) in enumerate(ch.get("quiz", [])):
            say("T", f"Number {NUM[qi]}: {bad}", card=bad, card_q=True, qnum=qi + 1)
            segs.append(dict(kind="count", ch=ci, card=bad, qnum=qi + 1))
            say("T", good, chip_ok=good, card=bad, qnum=qi + 1)
        for l in ch.get("outro", []): say(l["w"], l["t"])
    return segs

def chars(segs): return sum(len(plain(s["text"])) for s in segs if s["kind"] == "say")

MID = (200, 280)   # tighter pauses + pops in the middle of the video (≈3:20-4:40)
BEAT = 1.0

def prepare(lid, segs):
    for s in segs:
        if s["kind"] == "say":
            mp3, al = make.tts(lid, 0, s["who"], plain(s["text"]))
            s.update(mp3=mp3, wt=make.word_times(plain(s["text"]), al),
                     adur=float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3])))
            toks, bad = [], False
            for w in s["text"].split():
                if w.startswith("[["): bad = True
                toks.append({"w": plain(w), "bad": bad, "on": False})
                if w.endswith("]]"): bad = False
            s["toks"] = toks
    # frames (pauses tighter in the middle), carried state, global start frame
    f0, prev, ch, bad, good = 0, None, -1, None, None
    for s in segs:
        if s["ch"] != ch: bad = good = None; ch = s["ch"]
        if s.get("chip"): bad, good = s["chip"], None
        if s.get("chip_ok"): good = s["chip_ok"]
        if s.get("card_q") or s["kind"] == "beat": bad = good = None
        s["mid"] = MID[0] <= f0 / FPS <= MID[1]
        if s["kind"] == "say": s["nf"] = int((s["adur"] + (0.03 if s["mid"] else GAP)) * FPS)
        else: s["nf"] = int((COUNT if s["kind"] == "count" else BEAT) * FPS)
        s.update(f0=f0, chipst=(bad, good) if (bad or good) else None, prev=prev); f0 += s["nf"]
        if s["kind"] == "say": prev = s["who"]
    return f0

_pc = {}
def puppet(who, st, sc):
    key = (who, round(sc, 2)) + tuple((k, round(v * 5) / 5 if isinstance(v, float) else v) for k, v in sorted(st.items()))
    if key not in _pc:
        if len(_pc) > 3000: _pc.clear()
        p = puppets.draw(who, st); _pc[key] = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS)
    return _pc[key]

def bubble(d, toks, tail_x):
    f = F(50); maxw = 1500; rows, row, x = [], [], 0
    for tok in toks:
        ww = d.textlength(tok["w"] + " ", font=f)
        if x + ww > maxw and row: rows.append(row); row, x = [], 0
        row.append(tok); x += ww
    rows.append(row); h = len(rows) * 70 + 44; bot = 420; top = bot - h
    d.rounded_rectangle((180, top, W - 180, bot), 40, fill="white")
    d.polygon([(tail_x - 30, bot - 2), (tail_x + 30, bot - 2), (tail_x - 8, bot + 50)], fill="white")
    y = top + 22
    for row in rows:
        tw = sum(d.textlength(t["w"] + " ", font=f) for t in row); x = (W - tw) / 2
        for t in row:
            w = d.textlength(t["w"], font=f)
            d.text((x, y), t["w"], font=f, fill=(RED if t["bad"] else (20, 20, 30)) if t["on"] else (190, 190, 195))
            if t["bad"]:
                for k in range(int(w // 12)): d.line((x + k * 12, y + 62 + (k % 2) * 5, x + k * 12 + 12, y + 62 + ((k + 1) % 2) * 5), fill=RED, width=3)
            x += d.textlength(t["w"] + " ", font=f)
        y += 70

def chip(d, pair, ok=None):
    """Bottom summary panels: red (wrong, struck) and green (right), high contrast."""
    bad, good = pair; items = [(x, o) for x, o in ((bad, False), (good, True)) if x]
    f = F(46)
    while sum(d.textlength(x, font=f) + 150 for x, _ in items) + 40 > W - 120: f = F(f.size - 2)
    widths = [d.textlength(x, font=f) + 150 for x, _ in items]; x0 = (W - sum(widths) - 40 * (len(items) - 1)) / 2; y0 = 955
    for (txt, o), w in zip(items, widths):
        col = GRN if o else RED
        d.rounded_rectangle((x0, y0, x0 + w, y0 + 96), 24, fill=col)
        d.rounded_rectangle((x0 + 6, y0 + 6, x0 + w - 6, y0 + 90), 20, fill="white")
        d.text((x0 + 26, y0 + 14), "✓" if o else "✗", font=F(56), fill=col); d.text((x0 + 100, y0 + 48 - f.size / 2 - 4), txt, font=f, fill=(25, 25, 40))
        if not o: d.line((x0 + 96, y0 + 50, x0 + w - 24, y0 + 50), fill=RED, width=6)
        x0 += w + 40

_EF = None
def emoji(ch, size):
    global _EF
    if _EF is None: _EF = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=_EF, embedded_color=True)
    im = im.crop(im.getbbox()); k = size / max(im.size); return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)

def icon_card(im, icon, lit, t):
    """Literal meaning of the false friend, illustrated next to the heroes (pop-in)."""
    k = min(1, t / 0.25); s = 0.6 + 0.4 * (1 - (1 - k) ** 3)
    c = Image.new("RGBA", (420, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((10, 10, 410, 370), 40, fill="white", outline=RED, width=8)
    d.text((40, 24), "LITERALLY:", font=F(30), fill=RED); e = emoji(icon, 170); c.paste(e, (210 - e.width // 2, 70), e)
    f = F(40)
    while d.textlength(lit, font=f) > 370: f = F(f.size - 2)
    d.text((210 - d.textlength(lit, font=f) / 2, 300), lit, font=f, fill=(25, 25, 40))
    c = c.resize((int(420 * s), int(380 * s)), Image.LANCZOS).rotate(-4, resample=Image.BICUBIC, expand=True)
    im.paste(c, (960 - c.width // 2, 640 - c.height // 2), c)

def beat_sticker(im, beat, t):
    txt, em = beat; k = min(1, t / 0.15); s = 0.5 + 0.6 * k - 0.1 * min(1, max(0, t - 0.15) / 0.2)
    c = Image.new("RGBA", (1000, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((10, 40, 990, 230), 40, fill=YEL, outline=(20, 20, 30), width=10)
    f = F(96); w = d.textlength(txt, font=f); e = emoji(em, 150)
    d.text(((1000 - w - 170) / 2, 80), txt, font=f, fill=(20, 20, 30)); c.paste(e, (int((1000 - w - 170) / 2 + w + 20), 60), e)
    c = c.resize((int(1000 * s), int(260 * s)), Image.LANCZOS).rotate(5, resample=Image.BICUBIC, expand=True)
    im.paste(c, (960 - c.width // 2, 560 - c.height // 2), c)

def zoom(im, z, cx, cy):
    if z <= 1.001: return im
    w, h = W / z, H / z; x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def card(d, text, qnum=None):
    f = F(64)
    while d.textlength(text, font=f) > 1300: f = F(f.size - 4)
    w = d.textlength(text, font=f) + 160; x0 = (W - w) / 2; y0 = 120
    d.rounded_rectangle((x0, y0, x0 + w, y0 + 170), 30, fill="white", outline=RED, width=8)
    d.text((x0 + 40, y0 + 40), "✗", font=F(80), fill=RED); d.text((x0 + 125, y0 + 85 - f.size / 2 - 4), text, font=f, fill=(30, 30, 50))
    lab = f"QUESTION {qnum}/10" if qnum else "HOW WOULD YOU SAY IT?"; lf = F(40); lw = d.textlength(lab, font=lf)
    d.rounded_rectangle(((W - lw) / 2 - 24, y0 - 40, (W + lw) / 2 + 24, y0 + 18), 18, fill=YEL); d.text(((W - lw) / 2, y0 - 34), lab, font=lf, fill=(20, 20, 30))

def countdown(im, t):
    n = 3 - int(t); k = t - int(t); s = int(260 * (1.25 - 0.25 * min(1, k / 0.2)))
    b = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.ellipse((8, 8, 292, 292), fill=YEL, outline=(20, 20, 30), width=12)
    d.arc((30, 30, 270, 270), -90, -90 + 360 * (1 - k), fill=RED, width=16)
    tx = str(max(1, n)); f = F(150); d.text((150 - d.textlength(tx, font=f) / 2, 62), tx, font=f, fill=(20, 20, 30))
    b = b.resize((s, s), Image.LANCZOS); im.paste(b, (W // 2 - s // 2, 600 - s // 2), b)

def banner(im, spec, ci, t):
    """Big chapter transition ribbon sliding in."""
    ch = spec["chapters"][ci]; k = min(1, t / 0.35); x = int(-W + W * (1 - (1 - k) ** 3))
    r = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(r)
    d.polygon([(0, 30), (W, 0), (W, 250), (0, 280)], fill=(255, 215, 40, 245))
    lab = f"CHAPTER {ci + 1}" if ch.get("scene") != "quiz" else "FINAL TEST"; d.text((W / 2 - d.textlength(lab, font=F(48)) / 2, 40), lab, font=F(48), fill=RED)
    nm = ch["name"]; d.text((W / 2 - d.textlength(nm, font=F(120)) / 2, 100), nm, font=F(120), fill=(20, 20, 30))
    im.paste(r, (x, 560), r)

def frame(spec, BGS, s, k):
    t = k / FPS; T0 = (s["f0"] + k) / FPS; im = BGS[s["ch"]].copy()
    talk = s["kind"] == "say"; a = s["env"][k] if talk else 0
    for who, cx in (("T", 470), ("L", 1450)):
        act = talk and s["who"] == who; was = s["prev"] == who
        g = min(1, t / 0.3); big, small = 0.82, 0.7
        sc = (big if act else small) if (s["prev"] is None or act == was) else (small + (big - small) * (g if act else 1 - g))
        st = dict(blink=(int(T0 * 10) % (37 if who == "T" else 43)) == 0, breathe=round(math.sin(T0 * 2 + (who == "L")) * 4),
                  look=(0.8 if who == "T" else -0.8) if not act else 0.0)
        if act:
            st.update(mouth=float(a), head_rot=round(math.sin(T0 * 6) * 4 * a + math.sin(T0 * 1.3) * 2), head_dy=round(-8 * a),
                      brow=float(a * 0.8), arm=round(-35 * a - 25 * max(0, math.sin(T0 * 3.1)) * a), arm2=round(10 * math.sin(T0 * 2.3) * a),
                      round=round(0.5 + 0.5 * math.sin(T0 * 11)))
            if who == "L" and s.get("chip") and t > 0.3: st["blush"] = 0.6            # says the mistake, a bit unsure
        else:
            st.update(head_rot=round(math.sin(T0 * 1.1 + 1) * 2 + (3 * math.sin(T0 * 5) if 0.5 < (T0 % 4) < 1.1 else 0)))
            emo = None   # listener reacts to the situation
            if talk and who == "T" and s.get("chip"): emo = "shocked"
            if talk and who == "L" and s.get("chip_ok") and not s.get("qnum"): emo = "embarrassed"
            if s["kind"] == "count" and who == "L": emo = "confused"
            if s["kind"] == "beat": emo = "happy" if who == "T" else "embarrassed"
            if emo: st.update({kk: vv for kk, vv in make.EMO[emo].items() if kk not in ("arm", "arm2")})
        p = puppet(who, st, sc); im.paste(p, (int(cx - p.width / 2), 1020 - p.height), p)
    # camera: push-in on the speaker, stronger on funny/mistake moments
    zt = 1.12 if (s.get("chip") or s.get("chip_ok")) else 1.10 if s["kind"] == "beat" else 1.05 if talk else 1.0
    early = T0 < 30   # owner: first 30 s never static — punch-in 105-112% on every line, faster ease
    if early: zt = 1.12 if (s.get("chip") or s.get("chip_ok") or s["kind"] == "beat") else 1.08 if talk else 1.05
    pz = min(1, t / (0.3 if early else 0.5)); z = 1 + (zt - 1) * (1 - (1 - pz) ** 3)
    im = zoom(im, z, 470 if (talk and s["who"] == "T") else 1450 if talk else 960, 640); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 24, 30 + d.textlength(spec["chapters"][s["ch"]]["name"], font=F(30)) + 40, 74), 25, fill=(20, 20, 30))
    d.text((50, 32), spec["chapters"][s["ch"]]["name"], font=F(30), fill=YEL)
    d.text((W - 290, 32), "ENGLISH FIX", font=F(38), fill="white", stroke_width=4, stroke_fill=NAVY)
    if talk:
        for tk, (wa, _) in zip(s["toks"], s["wt"]): tk["on"] = wa <= t
        if not s.get("card_q"): bubble(d, s["toks"], 470 if s["who"] == "T" else 1450)
    if s.get("card"): card(d, s["card"], s.get("qnum"))
    if s["chipst"] and not s.get("card_q") and talk: chip(d, s["chipst"])
    if talk and s.get("icon"): icon_card(im, s["icon"], s.get("lit", ""), t)
    if s["kind"] == "count": countdown(im, t)
    if s["kind"] == "beat": beat_sticker(im, s["beat"], t)
    if s.get("banner"): banner(im, spec, s["ch"], t)
    return im

def render_part(args):
    lid, part, idx = args
    spec = json.load(open(f"long/{lid}.json")); segs = build(spec); prepare(lid, segs)
    BGS = [scenes_l.SCENES[c["scene"]]() for c in spec["chapters"]]
    out = f"work/{lid}_part{part}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in idx:
        s = segs[i]; s["env"] = make.envelope(s["mp3"], s["nf"]) if s["kind"] == "say" else None
        for k in range(s["nf"]): ff.stdin.write(frame(spec, BGS, s, k).tobytes())
    ff.stdin.close(); ff.wait(); return out

def thumb(spec):
    """1280x720 split contrast: left = right/expected (green, calm), right = wrong/literal (red, shocked).
    Max 2-3 big words, never the title."""
    th = spec["thumb"]; Wt, Ht = 1280, 720
    bg = scenes_l.SCENES[spec["chapters"][0]["scene"]]().resize((Wt, Ht), Image.LANCZOS)
    im = Image.new("RGB", (Wt, Ht))
    for x0, col in ((0, (40, 170, 90)), (640, (215, 35, 55))):
        half = bg.crop((x0, 0, x0 + 640, Ht)); im.paste(Image.blend(half, Image.new("RGB", half.size, col), 0.55), (x0, 0))
    def put(p, cx, base, sc):
        p = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS); im.paste(p, (int(cx - p.width / 2), int(base - p.height)), p)
    # left: calm/confident + the right object
    put(puppets.draw(th.get("good_who", "T"), dict(make.EMO["proud"])), 230, 830, 0.95)
    e = emoji(th["good_icon"], 190); im.paste(e, (400, 330), e)
    # right: the absurd literal meaning (head on the object = "became a suitcase")
    big = emoji(th["bad_icon"], 330); im.paste(big, (960 - big.width // 2, 360), big)
    head = puppets.draw(th.get("bad_who", "L"), dict(make.EMO["shocked"])).crop((40, 0, 460, 500)).resize((300, 357), Image.LANCZOS)
    im.paste(head, (960 - 150, 110), head)
    d = ImageDraw.Draw(im); d.rectangle((632, 0, 648, Ht), fill="white")
    for x0, txt, col, mark in ((0, th["good"], (40, 170, 90), "✓"), (640, th["bad"], (215, 35, 55), "✗")):
        f = F(84)
        while d.textlength(mark + " " + txt, font=f) > 560: f = F(f.size - 4)
        w = d.textlength(mark + " " + txt, font=f); d.rounded_rectangle((x0 + 320 - w / 2 - 24, 590, x0 + 320 + w / 2 + 24, 600 + f.size + 30), 24, fill="white")
        d.text((x0 + 320 - w / 2, 600), mark + " " + txt, font=f, fill=col)
    f = F(104); w = d.textlength(th["words"], font=f)
    d.text(((Wt - w) / 2, 12), th["words"], font=f, fill=YEL, stroke_width=10, stroke_fill=(20, 20, 30))
    return im

def ts(sec): return f"{int(sec // 60)}:{int(sec % 60):02d}"

def main(lid):
    spec = json.load(open(f"long/{lid}.json"))
    bad = scenes_l.check_scenes(spec["chapters"])  # owner: background must match each chapter's place 100%
    if bad: sys.exit("Scene mismatch:\n" + "\n".join(bad))
    segs = build(spec)
    c = chars(segs); n = sum(1 for s in segs if s["kind"] == "say"); cnt = sum(1 for s in segs if s["kind"] == "count")
    est = 0.91 * (c / (15.6 * make.SPEED) + n * 0.45 + cnt * COUNT)  # 0.91 = calibrated on trip v1 (est 7:15 vs real 6:36)
    left = None
    try:
        import requests; d = requests.get("https://api.elevenlabs.io/v1/user/subscription", timeout=15).json(); left = d["character_limit"] - d["character_count"]
    except Exception: pass
    print(f"{c} chars, est {ts(est)}, ElevenLabs left: {left}")
    if os.environ.get("EST"): return
    if est < 8 * 60 and not os.environ.get("FORCE"): sys.exit("Estimated < 8:00 — extend the script first (tell the owner how many chars are needed).")
    if left is not None and left < c * 1.05 and not os.environ.get("FORCE"): sys.exit(f"Not enough ElevenLabs characters: need ~{int(c * 1.05)}, left {left}. Tell the owner BEFORE rendering.")
    os.makedirs("work", exist_ok=True); os.makedirs("out", exist_ok=True); os.makedirs("posts", exist_ok=True)
    total_f = prepare(lid, segs); total = total_f / FPS; print(f"duration ≈ {ts(total)} ({total:.0f}s), {chars(segs)} chars")
    # split into 4 balanced parts
    parts, cur, acc, target = [], [], 0, total_f / 4
    for i, s in enumerate(segs):
        cur.append(i); acc += s["nf"]
        if acc >= target * (len(parts) + 1) and len(parts) < 3: parts.append(cur); cur = []
    parts.append(cur)
    with Pool(4) as pool: files = pool.map(render_part, [(lid, p, idx) for p, idx in enumerate(parts)])
    open(f"work/{lid}_parts.txt", "w").write("".join(f"file '{os.path.basename(f)}'\n" for f in files))
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"work/{lid}_parts.txt", "-c", "copy", f"work/{lid}_lv.mp4"])
    # audio: voice clips placed at their start frames; music + sfx
    sr = 44100; voice = np.zeros(int(total * sr) + sr, np.float32); fx = np.zeros_like(voice)
    tk = np.arange(int(0.06 * sr)) / sr; tick = np.sin(2 * np.pi * 1800 * tk) * np.exp(-tk * 60)
    tw = np.arange(int(0.35 * sr)) / sr; whoosh = np.convolve(np.random.default_rng(1).standard_normal(len(tw)), np.ones(10) / 10, "same") * np.sin(np.pi * tw / tw[-1]) ** 2
    td = np.arange(int(0.5 * sr)) / sr; ding = (np.sin(2 * np.pi * 1318.5 * td) + .6 * np.sin(2 * np.pi * 1975.5 * td)) * np.exp(-td * 8)
    def put(buf, sig, at, g):
        i = int(at * sr); j = min(len(buf), i + len(sig)); buf[i:j] += g * sig[:j - i]
    for s in segs:
        at = s["f0"] / FPS
        if s["kind"] == "say":
            pcm = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", s["mp3"], "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"]), np.int16) / 32768
            put(voice, pcm[:int(s["nf"] / FPS * sr)], at, 1.0)
            if s.get("banner"): put(fx, whoosh, at, 0.25)
            if s.get("chip_ok") and s.get("qnum"): put(fx, ding, at, 0.2)
        elif s["kind"] == "count":
            for c in range(3): put(fx, tick, at + c, 0.35)
        if s["kind"] == "beat": put(fx, whoosh, at, 0.3); put(fx, ding, at + 0.1, 0.25)
        if s.get("mid") and s.get("chip"): put(fx, tick, at, 0.25)   # mid-video pace accents
    mus = music.music(f"work/{lid}_lmusic.wav", total)
    import wave
    with wave.open(f"work/{lid}_lvoice.wav", "wb") as w:
        mix = np.clip(voice + fx, -1, 1); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", f"work/{lid}_lv.mp4", "-i", f"work/{lid}_lvoice.wav", "-i", mus, "-filter_complex",
        f"[1:a]aformat=channel_layouts=stereo,asplit[v1][v2];[2:a]volume={MUSIC_VOL}[m];[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[v1][md]amix=inputs=2:duration=first:normalize=0[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"out/{lid}_long.mp4"])
    thumb(spec).save(f"out/{lid}_thumb.png")
    chs, seen = [], set()
    for s in segs:
        if s["ch"] not in seen: seen.add(s["ch"]); chs.append(f"{ts(0 if not chs else s['f0'] / FPS)} {spec['chapters'][s['ch']]['name'].title()}")
    open(f"work/{lid}_chapters.txt", "w").write("\n".join(chs) + "\n")
    print(f"out/{lid}_long.mp4", ts(total)); print("\n".join(chs))

if __name__ == "__main__": main(sys.argv[1])
