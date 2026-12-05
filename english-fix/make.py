#!/usr/bin/env python3
"""English Fix video maker (French Fix style: 2 cartoon characters, speech bubble, red-X chip).
Usage: python3 make.py <lesson_id> -> out/<id>.mp4 (1080x1920). Line markup: [[wrong words]] get red underline."""
import json, sys, os, re, base64, math, subprocess, requests
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, GAP = 1080, 1920, 20, 0.3
VOICES = {"T": "pNInz6obpgDQGcFmaJgB", "L": "EXAVITQu4vr4xnSDxMaL"}  # Adam / Sarah (free premade)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(B, s)
RED, NAVY, SKIN = (214, 40, 57), (30, 40, 110), (240, 200, 160)

def tts(lid, i, who, text):
    p = f"work/{lid}_{i}"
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
    im = Image.new("RGB", (W, H), (60, 5, 15)); d = ImageDraw.Draw(im)
    for r in range(900, 0, -30):  # spotlight
        k = r / 900; d.ellipse((W/2-r, 700-r, W/2+r, 700+r), fill=(int(150-100*k), int(15-10*k), int(30-15*k)))
    for i in range(9):  # awning
        x = i * 135; d.rectangle((x, 150, x+135, 300), fill=(220, 30, 50) if i % 2 == 0 else "white")
        d.pieslice((x, 230, x+135, 370), 0, 180, fill=(220, 30, 50) if i % 2 == 0 else "white")
    return im
BG = bg()
SPR = {w: Image.open(f"brand/{n}.png").convert("RGBA") for w, n in (("T", "boy"), ("L", "girl"))}

def sprite(im, who, cx, base, h, speaking, t):
    sp = SPR[who]; k = h / sp.height
    if speaking: k *= 1 + 0.04 * math.sin(t * 18)  # squash-stretch while talking
    w2, h2 = int(sp.width * k * (1 - (0.03 * math.sin(t * 18) if speaking else 0))), int(sp.height * k)
    r = sp.resize((w2, h2), Image.LANCZOS); y = base - h2 - (abs(math.sin(t * 9)) * 18 if speaking else 0)
    im.paste(r, (int(cx - w2 / 2), int(y)), r)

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
    chip_state = None
    for si, (ln, toks, wt, mp3, dur) in enumerate(segs):
        if "chip" in ln: chip_state = (ln["chip"], False)
        if "chip_ok" in ln: chip_state = (ln["chip_ok"], True)
        for k in range(int(dur * FPS)):
            t = k / FPS; im = BG.copy(); d = ImageDraw.Draw(im)
            d.text((W/2 - d.textlength("ENGLISH FIX", font=F(30))/2, 100), "ENGLISH FIX", font=F(30), fill="white")
            for j in range(n):  # story progress bar
                d.rounded_rectangle((40+j*(W-80)/n, 50, 40+(j+1)*(W-80)/n-8, 58), 4, fill="white" if j <= si else (120, 70, 80))
            for tk, (a, b) in zip(toks, wt): tk["on"] = a <= t
            speaking = any(a <= t <= b for a, b in wt); ph = math.sin(t * 22) * .5 + .5
            for who, cx in (("T", 300), ("L", 780)):
                act = ln["w"] == who
                sprite(im, who, cx, 1420, 560 if act else 420, speaking and act, t)
            bubble(d, im, toks, 300 if ln["w"] == "T" else 780, 780)
            if chip_state: chip(d, *chip_state)
            if ln.get("sticker"): sticker(im, ln["sticker"])
            ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait(); print(f"out/{lid}.mp4")
main(sys.argv[1])
