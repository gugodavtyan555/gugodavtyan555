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
MUSIC_VOL = 0.06
F = make.F; NAVY = (30, 45, 110); RED = (215, 35, 55); GRN = (30, 160, 80); YEL = (255, 215, 40)
NUM = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]

def plain(t): return t.replace("[[", "").replace("]]", "")

def build(spec):
    """Flatten spec -> list of segments: dict(kind, ch, who, text, toks, chip, chip_ok, ...)."""
    segs = []
    for ci, ch in enumerate(spec["chapters"]):
        def say(w, t, **kw): segs.append(dict(kind="say", ch=ci, who=w, text=t, **kw))
        if ch.get("intro"): say("T", ch["intro"], banner=True)
        for l in ch.get("lines", []):
            if "ask" in l:
                say("T", l["ask"], card=l["ask"].split("? ", 1)[-1] if "? " in l["ask"] else l["ask"], card_q=True)
                segs.append(dict(kind="count", ch=ci, card=l["ask"].split("? ", 1)[-1]))
                say("T", l["answer"], chip_ok=l["answer"])
            else:
                say(l["w"], l["t"], chip=l.get("chip"), chip_ok=l.get("chip_ok"))
        for qi, (bad, good) in enumerate(ch.get("quiz", [])):
            say("T", f"Number {NUM[qi]}: {bad}", card=bad, card_q=True, qnum=qi + 1)
            segs.append(dict(kind="count", ch=ci, card=bad, qnum=qi + 1))
            say("T", good, chip_ok=good, card=bad, qnum=qi + 1)
        for l in ch.get("outro", []): say(l["w"], l["t"])
    return segs

def chars(segs): return sum(len(plain(s["text"])) for s in segs if s["kind"] == "say")

def prepare(lid, segs):
    for s in segs:
        if s["kind"] == "say":
            mp3, al = make.tts(lid, 0, s["who"], plain(s["text"]))
            d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3])) + GAP
            s.update(mp3=mp3, wt=make.word_times(plain(s["text"]), al), nf=int(d * FPS))
            toks, bad = [], False
            for w in s["text"].split():
                if w.startswith("[["): bad = True
                toks.append({"w": plain(w), "bad": bad, "on": False})
                if w.endswith("]]"): bad = False
            s["toks"] = toks
        else:
            s["nf"] = int(COUNT * FPS)
    # carry chip/prev state + global start frame
    f0, chip, prev, ch = 0, None, None, -1
    for s in segs:
        if s["ch"] != ch: chip, ch = None, s["ch"]
        if s.get("chip"): chip = (s["chip"], False)
        if s.get("chip_ok"): chip = (s["chip_ok"], True)
        if s.get("card_q"): chip = None
        s.update(f0=f0, chipst=chip, prev=prev); f0 += s["nf"]
        if s["kind"] == "say": prev = s["who"]
    return f0

# ---------- drawing ----------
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

def chip(d, text, ok):
    f = F(46); w = d.textlength(text, font=f) + 140; x0 = (W - w) / 2; y0 = 960
    d.rounded_rectangle((x0, y0, x0 + w, y0 + 92), 24, fill="white", outline=GRN if ok else RED, width=6)
    d.text((x0 + 28, y0 + 14), "✓" if ok else "✗", font=F(54), fill=GRN if ok else RED); d.text((x0 + 95, y0 + 18), text, font=f, fill=(30, 30, 50))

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
    t = k / FPS; T0 = (s["f0"] + k) / FPS; im = BGS[s["ch"]].copy(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 24, 30 + d.textlength(spec["chapters"][s["ch"]]["name"], font=F(30)) + 40, 74), 25, fill=(20, 20, 30))
    d.text((50, 32), spec["chapters"][s["ch"]]["name"], font=F(30), fill=YEL)
    d.text((W - 290, 32), "ENGLISH FIX", font=F(38), fill="white", stroke_width=4, stroke_fill=NAVY)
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
        else:
            st.update(head_rot=round(math.sin(T0 * 1.1 + 1) * 2 + (3 * math.sin(T0 * 5) if 0.5 < (T0 % 4) < 1.1 else 0)))
        p = puppet(who, st, sc); im.paste(p, (int(cx - p.width / 2), 1020 - p.height), p)
    d = ImageDraw.Draw(im)
    if talk:
        for tk, (wa, _) in zip(s["toks"], s["wt"]): tk["on"] = wa <= t
        if not s.get("card_q"): bubble(d, s["toks"], 470 if s["who"] == "T" else 1450)
    if s.get("card"): card(d, s["card"], s.get("qnum"))
    if s["chipst"] and not s.get("card_q") and s["kind"] == "say": chip(d, *s["chipst"])
    if s["kind"] == "count": countdown(im, t)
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
    im = scenes_l.SCENES[spec["chapters"][0]["scene"]]().resize((1280, 720), Image.LANCZOS); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (1280, 720), (20, 10, 40, 0)); ImageDraw.Draw(sh).rectangle((0, 0, 1280, 300), fill=(20, 10, 40, 150)); im.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(im); tp, sb = spec["thumb"]["top"], spec["thumb"]["sub"]
    f = F(84)
    while d.textlength(tp, font=f) > 1220: f = F(f.size - 4)
    d.text(((1280 - d.textlength(tp, font=f)) / 2, 40), tp, font=f, fill=YEL, stroke_width=8, stroke_fill=(20, 20, 30))
    fs = F(64); sw = d.textlength(sb, font=fs); d.rounded_rectangle(((1280 - sw) / 2 - 26, 160, (1280 + sw) / 2 + 26, 250), 20, fill=RED); d.text(((1280 - sw) / 2, 170), sb, font=fs, fill="white")
    for who, cx, st in (("T", 320, dict(mouth=1, brow=1, arm=-80, head_rot=-6)), ("L", 960, dict(mouth=.9, brow=1, round=1, arm=-30, arm2=40, head_rot=8))):
        p = puppets.draw(who, st); p = p.resize((int(p.width * .8), int(p.height * .8)), Image.LANCZOS); im.paste(p, (cx - p.width // 2, 720 - p.height + 150), p)
    return im

def ts(sec): return f"{int(sec // 60)}:{int(sec % 60):02d}"

def main(lid):
    spec = json.load(open(f"long/{lid}.json")); segs = build(spec)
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
        else:
            for c in range(3): put(fx, tick, at + c, 0.35)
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
