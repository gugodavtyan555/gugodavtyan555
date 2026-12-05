#!/usr/bin/env python3
"""English Fix video maker (French Fix style: 2 cartoon characters, speech bubble, red-X chip).
Usage: python3 make.py <lesson_id> -> out/<id>.mp4 (1080x1920). Line markup: [[wrong words]] get red underline."""
import puppets, random, numpy as np
import json, sys, os, re, base64, math, subprocess, requests
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, GAP = 1080, 1920, 25, 0.3
VOICES = {"T": "pNInz6obpgDQGcFmaJgB", "L": "EXAVITQu4vr4xnSDxMaL"}  # Adam / Sarah (free premade)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(B, s)
RED, NAVY, SKIN = (214, 40, 57), (30, 40, 110), (240, 200, 160)

def tts(lid, i, who, text):
    import hashlib
    p = "work/" + hashlib.md5(f"{VOICES[who]}|{text}".encode()).hexdigest()[:12]
    if not os.path.exists(p + ".json"):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICES[who]}/with-timestamps",
            json={"text": text, "model_id": "eleven_multilingual_v2"}, timeout=120)
        r.raise_for_status(); d = r.json()
        open(p + ".mp3", "wb").write(base64.b64decode(d["audio_base64"])); json.dump(d["alignment"], open(p + ".json", "w"))
    return p + ".mp3", json.load(open(p + ".json"))

def word_times(plain, al):
    out, cur, st, pe = [], "", 0, 0
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c == " ":
            if cur: out.append((st, pe)); cur = ""
            continue
        if not cur: st = s
        cur += c; pe = e
    if cur: out.append((st, pe))
    return out

def bg():
    """American diner at dusk: flag bunting, window with NYC skyline, neon sign, checkered floor."""
    from PIL import ImageFilter
    r = random.Random(7); im = Image.new("RGB", (W, H), (150, 212, 200)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1180, W, 1500), fill=(196, 34, 52)); d.rectangle((0, 1170, W, 1190), fill=(225, 228, 232))  # red wainscot + chrome trim
    for y in range(330, 1130):  # window: dusk sky
        k = (y - 330) / 800; d.line((70, y, W - 70, y), fill=(int(40 + 215 * k), int(40 + 90 * k), int(110 - 20 * k)))
    for i in range(40): x = r.randint(80, W - 80); y = r.randint(340, 600); d.ellipse((x, y, x + 3, y + 3), fill="white")
    x = 70
    while x < W - 70:  # skyline
        bw, bh = min(r.randint(60, 140), W - 70 - x), r.randint(250, 650); top = 1130 - bh
        d.rectangle((x, top, x + bw, 1130), fill=(35, 30, 60))
        if r.random() < .2: d.polygon([(x + bw/2 - 6, top - 90), (x + bw/2 + 6, top - 90), (x + bw/2, top - 150)], fill=(35, 30, 60)); d.rectangle((x + bw/2 - 15, top - 90, x + bw/2 + 15, top), fill=(35, 30, 60))
        for wy in range(top + 20, 1110, 34):
            for wx in range(x + 12, x + bw - 14, 26):
                if r.random() < .45: d.rectangle((wx, wy, wx + 12, wy + 16), fill=(255, 214, 110))
        x += bw + r.randint(0, 12)
    d.rectangle((90, 1100, 250, 1130), fill=(250, 200, 30)); d.rectangle((120, 1080, 215, 1102), fill=(250, 200, 30))  # yellow cab
    for wx in (120, 215): d.ellipse((wx - 16, 1115, wx + 16, 1145), fill=(20, 20, 20))
    d.rectangle((70, 320, W - 70, 1140), outline=(225, 228, 232), width=18); d.line((W/2, 320, W/2, 1140), fill=(225, 228, 232), width=12)
    sz = 90  # checkered floor
    for j, y in enumerate(range(1500, H, sz // 2 + 15)):
        for i in range(-1, W // sz + 2):
            if (i + j) % 2 == 0: d.rectangle((i * sz, y, i * sz + sz, y + sz // 2 + 15), fill=(25, 25, 30))
            else: d.rectangle((i * sz, y, i * sz + sz, y + sz // 2 + 15), fill=(240, 240, 235))
    d.rectangle((0, 1490, W, 1505), fill=(225, 228, 232))
    # flag bunting
    d.rectangle((0, 140, W, 175), fill=(30, 45, 110))
    for i in range(10): d.text((20 + i * 108, 140), "★", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30), fill="white")
    for i in range(6):
        x0 = i * 180
        for k, c in enumerate([(196, 34, 52), "white", (196, 34, 52), "white", (196, 34, 52)]):
            o = k * 16; d.chord((x0 - 10 + o, 60 + o, x0 + 190 - o, 300 - o), 0, 180, fill=c)
    # neon "OPEN" sign glow
    g = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.rounded_rectangle((W - 350, 345, W - 110, 455), 30, outline=(255, 60, 160), width=10)
    gd.text((W - 320, 358), "OPEN", font=F(72), fill=(255, 90, 180))
    im = Image.composite(Image.new("RGB", (W, H), (255, 140, 210)), im, g.filter(ImageFilter.GaussianBlur(14)).convert("L").point(lambda v: min(255, v * 2)))
    ImageDraw.Draw(im).text((W - 320, 358), "OPEN", font=F(72), fill=(255, 235, 245))
    return im
BG = bg()
def envelope(mp3, n):
    pcm = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"]), np.int16) / 32768
    hop = 16000 // FPS; e = np.array([np.sqrt(np.mean(pcm[i*hop:(i+1)*hop]**2)) if i*hop < len(pcm) else 0 for i in range(n)])
    e = np.clip((e - 0.01) / 0.12, 0, 1)
    return np.convolve(e, [0.25, 0.5, 0.25], 'same')

def blinks(seed, T):
    r = random.Random(seed); t, out = 0.5, []
    while t < T: t += r.uniform(2.2, 4.5); out.append(t)
    return out



def face(d, cx, cy, s, who, mouth, blink, tilt=0):
    # shirt stripes
    d.rectangle((cx-1.5*s, cy+1.0*s, cx+1.5*s, cy+2.2*s), fill="white")
    for k in range(4): d.rectangle((cx-1.5*s, cy+1.15*s+k*0.3*s, cx+1.5*s, cy+1.3*s+k*0.3*s), fill=NAVY)
    d.polygon([(cx-.25*s, cy+1.0*s), (cx+.25*s, cy+1.0*s), (cx+.4*s, cy+1.6*s), (cx-.4*s, cy+1.6*s)], fill=RED)
    if who == "L":  # hair + red hat
        d.ellipse((cx-1.25*s, cy-1.0*s, cx+1.25*s, cy+1.3*s), fill=(150, 90, 50))
    d.ellipse((cx-1.0*s, cy-1.0*s, cx+1.0*s, cy+1.0*s), fill=SKIN)
    if who == "T":
        d.pieslice((cx-1.1*s, cy-1.35*s, cx+1.1*s, cy+0.1*s), 180, 360, fill=NAVY); d.ellipse((cx-.1*s, cy-1.5*s, cx+.1*s, cy-1.3*s), fill=NAVY)
    else:
        d.pieslice((cx-1.1*s, cy-1.3*s, cx+1.1*s, cy+0.05*s), 180, 360, fill=(220, 40, 50))
    for ex in (-.4, .4):
        if blink: d.line((cx+ex*s-.18*s, cy-.15*s, cx+ex*s+.18*s, cy-.15*s), fill="black", width=5)
        else:
            d.ellipse((cx+ex*s-.22*s, cy-.38*s, cx+ex*s+.22*s, cy+.06*s), fill="white", outline="black", width=3)
            d.ellipse((cx+ex*s-.09*s, cy-.25*s, cx+ex*s+.09*s, cy-.07*s), fill="black")
    if who == "T":
        d.ellipse((cx-.55*s, cy+.2*s, cx+.55*s, cy+.45*s), fill=(40, 25, 20))
    my = cy + .55*s
    if mouth > .5: d.ellipse((cx-.22*s, my-.12*s, cx+.22*s, my+.18*s*mouth+.1*s), fill=(120, 20, 30))
    else: d.line((cx-.2*s, my, cx+.2*s, my), fill=(150, 30, 40), width=6)

def bubble(d, im, lines_tokens, tail_x, y_bottom):
    f = F(52); maxw = W - 260; rows, row, x = [], [], 0
    for tok in lines_tokens:
        ww = d.textlength(tok["w"] + " ", font=f)
        if x + ww > maxw and row: rows.append(row); row, x = [], 0
        row.append(tok); x += ww
    rows.append(row)
    h = len(rows) * 74 + 50; top = y_bottom - h
    d.rounded_rectangle((90, top, W-90, y_bottom), 40, fill="white")
    d.polygon([(tail_x-30, y_bottom-2), (tail_x+30, y_bottom-2), (tail_x-10, y_bottom+50)], fill="white")
    y = top + 25
    for row in rows:
        tw = sum(d.textlength(t["w"] + " ", font=f) for t in row); x = (W - tw) / 2
        for t in row:
            col = (20, 20, 30) if t["on"] else (190, 190, 195)
            d.text((x, y), t["w"], font=f, fill=col)
            w = d.textlength(t["w"], font=f)
            if t["bad"]:
                for k in range(int(w // 12)): d.line((x+k*12, y+66+(k%2)*5, x+k*12+12, y+66+((k+1)%2)*5), fill=RED, width=3)
                if t["on"]: d.text((x, y), t["w"], font=f, fill=RED)
            x += d.textlength(t["w"] + " ", font=f)
        y += 74

def chip(d, text, ok=False):
    f = F(46); w = d.textlength(text, font=f) + 150; x0 = (W - w) / 2
    d.rounded_rectangle((x0, 1560, x0+w, 1660), 25, fill="white", outline=RED if not ok else (30, 160, 80), width=5)
    d.text((x0+30, 1580), "✓" if ok else "✗", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54), fill=(30, 160, 80) if ok else RED)
    d.text((x0+100, 1583), text, font=f, fill=(30, 30, 50))

def sticker(im, text):
    f = F(52); t = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(t); w = d.textlength(text, font=f) + 80
    d.rectangle(((W-w)/2, 30, (W+w)/2, 130), fill=(255, 215, 40)); d.text(((W-w)/2+40, 48), text, font=f, fill=(20, 20, 20))
    im.paste(t.rotate(-3, resample=Image.BICUBIC), (0, 1380), t.rotate(-3, resample=Image.BICUBIC))

def main(lid):
    L = next(l for l in json.load(open("lessons.json")) if l["id"] == lid)
    os.makedirs("work", exist_ok=True); os.makedirs("out", exist_ok=True)
    segs = []
    for i, ln in enumerate(L["lines"]):
        plain = ln["t"].replace("[[", "").replace("]]", ""); mp3, al = tts(lid, i, ln["w"], plain)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3])) + GAP
        toks, bad = [], False
        for w in ln["t"].split():
            if w.startswith("[["): bad = True
            toks.append({"w": w.replace("[[", "").replace("]]", ""), "bad": bad, "on": False})
            if w.endswith("]]"): bad = False
        wt = word_times(plain, al); segs.append((ln, toks, wt, mp3, dur))
    n = len(segs)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        *sum([["-i", s[3]] for s in segs], []), "-filter_complex",
        "".join(f"[{k+1}:a]apad=pad_dur={GAP}[a{k}];" for k in range(n)) + "".join(f"[a{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", f"out/{lid}.mp4"], stdin=subprocess.PIPE)
    chip_state = None; t0 = 0; BL = {w: blinks(w, 999) for w in "TL"}; prev = None
    for si, (ln, toks, wt, mp3, dur) in enumerate(segs):
        if "chip" in ln: chip_state = (ln["chip"], False)
        if "chip_ok" in ln: chip_state = (ln["chip_ok"], True)
        nf = int(dur * FPS); env = envelope(mp3, nf)
        for k in range(nf):
            t = k / FPS; T0 = t0 + t; a = env[k]; im = BG.copy(); d = ImageDraw.Draw(im)
            d.text((W/2 - d.textlength("ENGLISH FIX", font=F(30))/2, 100), "ENGLISH FIX", font=F(30), fill="white", stroke_width=3, stroke_fill=(30, 45, 110))
            for j in range(n):  # story progress bar
                d.rounded_rectangle((40+j*(W-80)/n, 50, 40+(j+1)*(W-80)/n-8, 58), 4, fill="white" if j <= si else (120, 70, 80))
            for tk, (wa, _) in zip(toks, wt): tk["on"] = wa <= t
            speaking = any(x <= t <= y for x, y in wt); ph = math.sin(t * 22) * .5 + .5
            for who, cx in (("T", 290), ("L", 790)):
                act = ln["w"] == who; was = prev == who
                g = min(1, t / 0.3); sc = (0.62 if act else 0.5) if prev is None else (0.5 + 0.12 * (g if act else 1 - g) if act != was else (0.62 if act else 0.5))
                st = dict(blink=any(0 <= T0 - b < 0.12 for b in BL[who]), breathe=math.sin(T0 * 2 + (who == "L")) * 4,
                          look=(0.8 if who == "T" else -0.8) if not act else 0.3 * math.sin(T0 * 0.7))
                if act:
                    st.update(mouth=a, head_rot=math.sin(T0 * 6) * 4 * a + math.sin(T0 * 1.3) * 2, head_dy=-8 * a,
                              brow=a * 0.8, arm=-35 * a - 25 * max(0, math.sin(T0 * 3.1)) * a, arm2=10 * math.sin(T0 * 2.3) * a,
                              round=0.5 + 0.5 * math.sin(T0 * 11))
                else:
                    st.update(head_rot=math.sin(T0 * 1.1 + 1) * 2 + (3 * math.sin(T0 * 5) if 0.5 < (T0 % 4) < 1.1 else 0))
                p = puppets.draw(who, st); p = p.resize((int(p.width * sc * 2), int(p.height * sc * 2)), Image.LANCZOS)
                im.paste(p, (int(cx - p.width / 2), int(1500 - p.height)), p)
            bubble(d, im, toks, 300 if ln["w"] == "T" else 780, 780)
            if chip_state: chip(d, *chip_state)
            if ln.get("sticker"): sticker(im, ln["sticker"])
            ff.stdin.write(im.tobytes())
        t0 += dur; prev = ln["w"]
    ff.stdin.close(); ff.wait(); print(f"out/{lid}.mp4")
main(sys.argv[1])
