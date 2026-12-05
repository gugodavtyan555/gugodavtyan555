#!/usr/bin/env python3
"""English Fix video maker. Usage: python3 make.py <lesson_id>  -> out/<id>.mp4 (1080x1920)
Optional: brand/character.png (cartoon teacher, transparent PNG) shown on every scene."""
import json, sys, os, base64, subprocess, requests
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 20
VOICE = os.environ.get("VOICE", "pNInz6obpgDQGcFmaJgB")
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f = lambda s: ImageFont.truetype(B, s)
BG, INK, RED, GRN, YEL = (120, 205, 240), (20, 30, 60), (230, 60, 70), (40, 180, 90), (255, 220, 60)

def tts(lid, i, text):
    p = f"work/{lid}_{i}"
    if not os.path.exists(p + ".json"):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps",
            json={"text": text, "model_id": "eleven_multilingual_v2"}, timeout=120)
        r.raise_for_status(); d = r.json()
        open(p + ".mp3", "wb").write(base64.b64decode(d["audio_base64"]))
        json.dump(d["alignment"], open(p + ".json", "w"))
    return p + ".mp3", json.load(open(p + ".json"))

def words(text, al):
    out, cur, st = [], "", None
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c == " ":
            if cur: out.append((cur, st, pe)); cur = ""
            continue
        if not cur: st = s
        cur += c; pe = e
    if cur: out.append((cur, st, pe))
    return out

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def center(d, y, text, font, fill):
    d.text(((W - d.textlength(text, font=font)) / 2, y), text, font=font, fill=fill)

def frame(L, si, t, wl, char):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    center(d, 120, "ENGLISH FIX", f(64), INK)
    center(d, 230, L["hook"], f(80), RED)
    # cards: wrong always, right from segment 2
    d.rounded_rectangle((90, 420, W - 90, 700), 50, fill="white")
    center(d, 440, "✗" if False else "WRONG", f(48), RED); center(d, 540, L["wrong"], f(100), INK)
    if si >= 2:
        d.rounded_rectangle((90, 760, W - 90, 1040), 50, fill="white")
        center(d, 780, "RIGHT", f(48), GRN); center(d, 880, L["right"], f(100), INK)
    else:
        d.line((130, 650, W - 130, 650), fill=RED, width=0)
    if char: im.paste(char, (W // 2 - char.width // 2, 1060), char)
    # karaoke captions
    cf = f(70); y = 1500; line = ""
    toks = [(w, a <= t) for w, a, _ in wl]
    cur = []; rows = [[]]; x = 0
    for w, hot in toks:
        ww = d.textlength(w + " ", font=cf)
        if x + ww > W - 160: rows.append([]); x = 0
        rows[-1].append((w, hot)); x += ww
    for row in rows[-4:]:
        tw = sum(d.textlength(w + " ", font=cf) for w, _ in row); x = (W - tw) / 2
        for w, hot in row:
            d.text((x, y), w, font=cf, fill=YEL if hot else "white", stroke_width=6, stroke_fill=INK)
            x += d.textlength(w + " ", font=cf)
        y += 100
    return im

def main(lid):
    L = next(l for l in json.load(open("lessons.json")) if l["id"] == lid)
    os.makedirs("work", exist_ok=True); os.makedirs("out", exist_ok=True)
    char = None
    if os.path.exists("brand/character.png"):
        char = Image.open("brand/character.png").convert("RGBA"); char.thumbnail((420, 420))
    segs = [(i, t) + tts(lid, i, t) for i, t in enumerate(L["segments"])]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(FPS), "-i", "-", *sum([["-i", s[2]] for s in segs], []),
        "-filter_complex", "".join(f"[{k+1}:a]apad=pad_dur=0.35[a{k}];" for k in range(len(segs))) +
        "".join(f"[a{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", f"out/{lid}.mp4"],
        stdin=subprocess.PIPE)
    for i, text, mp3, al in segs:
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3])) + 0.35
        wl = words(text, al)
        for n in range(int(dur * FPS)):
            ff.stdin.write(frame(L, i, n / FPS, wl, char).tobytes())
    ff.stdin.close(); ff.wait(); print("out/%s.mp4" % lid)

main(sys.argv[1])
