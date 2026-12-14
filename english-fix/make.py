#!/usr/bin/env python3
"""English Fix video maker (French Fix style: 2 cartoon characters, speech bubble, red-X chip).
Usage: python3 make.py <lesson_id> -> out/<id>.mp4 (1080x1920). Line markup: [[wrong words]] get red underline."""
import puppets, random, numpy as np
import json, sys, os, re, base64, math, subprocess
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 25
GAP = float(os.environ.get("GAP", "0.12"))  # tight speech, no dead pauses
SPEED = float(os.environ.get("SPEED", "1.05"))
MIN_SEC, MAX_SEC = 65, 75
SFX_VOL = float(os.environ.get("SFX_VOL", "0.35"))  # N° transition sound
MUSIC_VOL = 0.0  # owner 2026-12-10: NO background music in any video (sfx stay)
VOICES = {"T": "am_michael", "L": "af_heart"}  # Kokoro (free, local) — owner 2026-12-14: no more ElevenLabs
KPY = os.environ.get("KOKORO_PY", "/root/kvenv/bin/python")
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(B, s)
RED, NAVY, SKIN = (214, 40, 57), (30, 40, 110), (240, 200, 160)

def _key(who, text):
    import hashlib
    return "work/k_" + hashlib.md5(f"{VOICES[who]}|{SPEED}|{text}".encode()).hexdigest()[:12]

def prefetch(items):
    """Synthesize all uncached (who, text) lines in ONE Kokoro run (model loads once)."""
    jobs, seen = [], set()
    for who, text in items:
        k = _key(who, text)
        if k not in seen and not os.path.exists(k + ".json"):
            seen.add(k); jobs.append({"voice": VOICES[who], "speed": SPEED, "text": text, "out": k})
    if jobs:
        os.makedirs("work", exist_ok=True)
        env = dict(os.environ, VIRTUAL_ENV=os.path.dirname(os.path.dirname(KPY)), PATH=os.path.dirname(KPY) + ":" + os.environ["PATH"])
        subprocess.run([KPY, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kokoro_tts.py")], input=json.dumps(jobs).encode(), env=env, check=True, stderr=subprocess.DEVNULL)

def tts(lid, i, who, text):
    k = _key(who, text)
    if not os.path.exists(k + ".json"): prefetch([(who, text)])
    return k + ".wav", json.load(open(k + ".json"))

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

import scenes
BG = None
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

def hook_banner(im, text):
    d = ImageDraw.Draw(im); size = 96
    while d.textlength(text, font=F(size)) > W - 100: size -= 4
    f = F(size); w = d.textlength(text, font=f); y = 1700
    d.rectangle((0, y - 20, W, y + size + 30), fill=(20, 20, 30))
    d.text(((W - w) / 2, y), text, font=f, fill=(255, 215, 40), stroke_width=6, stroke_fill=(20, 20, 30))

def num_badge(im, n, t):
    """Numbered transition, max 0.5s, over the speech (pop-in scale)."""
    k = min(1, t / 0.12) * (1.15 - 0.15 * min(1, t / 0.25)); s = int(300 * k)
    if s < 10: return
    b = Image.new("RGBA", (320, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.ellipse((10, 10, 310, 310), fill=(255, 215, 40), outline=(20, 20, 30), width=12)
    txt = f"N°{n}"; f = F(110); d.text((160 - d.textlength(txt, font=f) / 2, 95), txt, font=f, fill=(20, 20, 30))
    b = b.resize((s, s), Image.LANCZOS).rotate(-8, resample=Image.BICUBIC); im.paste(b, (W // 2 - s // 2, 900 - s // 2), b)

COVER_SEC = 1 / 25  # exactly 1 frame at 00:00 (pickable as YouTube thumbnail)
LEAD = 0.25  # owner: 0.25 s silent scene before the first word
OUTRO_SEC = 2.0     # question card for comments

EMO = {  # facial expression presets (must match the situation)
    "embarrassed": dict(blush=1.0, eyes="shy", mouth_shape="wavy", head_rot=8, arm=10, arm2=10),
    "shocked": dict(eyes="wide", mouth_shape="o", brow=1.0, arm=-80, head_rot=-5),
    "happy": dict(mouth=0.9, brow=0.5, arm=-40),
    "confused": dict(mouth_shape="wavy", brow=0.6, head_rot=-10, arm2=30),
    "proud": dict(mouth=0.7, eyes="shy", brow=0.4, arm=-60)}

def cover(L):
    """Full-bleed 9:16 thumbnail = frame 00:00. Short 2-3 word hook under the background sign,
    emotion-matched mascots, red/green boxes kept >=300px above the bottom (Shorts UI)."""
    from PIL import ImageFilter
    c = L.get("cover", {}); first_bad = next((x["chip"] for x in L["lines"] if "chip" in x), "")
    first_ok = next((x["chip_ok"] for x in L["lines"] if "chip_ok" in x), "")
    hook = c.get("hook", "FALSE FRIEND!"); bad, good = c.get("bad", first_bad), c.get("good", first_ok)
    emo = c.get("emo", {"T": "shocked", "L": "embarrassed"})
    im = BG.copy()
    shade = Image.new("L", (W, H), 0); ImageDraw.Draw(shade).rectangle((0, 400, W, 640), fill=150)
    im = Image.composite(Image.new("RGB", (W, H), (20, 10, 40)), im, shade.filter(ImageFilter.GaussianBlur(40)))
    d = ImageDraw.Draw(im)
    def fit(text, size, maxw):
        while d.textlength(text, font=F(size)) > maxw and size > 40: size -= 4
        return F(size)
    ft = fit(hook, 160, W - 80); tw = d.textlength(hook, font=ft)
    t = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
    td.text(((W - tw) / 2 + 8, 40), hook, font=ft, fill=(120, 20, 40))
    td.text(((W - tw) / 2, 30), hook, font=ft, fill=(255, 215, 40), stroke_width=10, stroke_fill=(30, 20, 60))
    t = t.rotate(3, resample=Image.BICUBIC); im.paste(t, (0, 400), t)   # below the HOLLYWOOD sign (y<=340)
    for who, cx in (("T", 270), ("L", 810)):
        p = puppets.draw(who, dict(EMO[emo[who]])); p = p.resize((int(p.width * 1.1), int(p.height * 1.1)), Image.LANCZOS)
        im.paste(p, (int(cx - p.width / 2), 1330 - p.height), p)
    d = ImageDraw.Draw(im)
    for i, (txt, ok) in enumerate(((bad, False), (good, True))):
        if not txt: continue
        f = fit(txt, 64, W - 300); w = d.textlength(txt, font=f) + 170; x0 = (W - w) / 2; y0 = 1340 + i * 140   # bottom 1600 = 320px margin
        d.rounded_rectangle((x0, y0, x0 + w, y0 + 120), 30, fill="white", outline=(30, 160, 80) if ok else (215, 35, 55), width=8)
        d.text((x0 + 35, y0 + 22), "✓" if ok else "✗", font=F(70), fill=(30, 160, 80) if ok else (215, 35, 55))
        d.text((x0 + 130, y0 + (120 - f.size) / 2 - 4), txt, font=f, fill=(30, 30, 50))
        if not ok: d.line((x0 + 125, y0 + 62, x0 + w - 30, y0 + 62), fill=(215, 35, 55), width=7)
    return im

def zoom(im, z, cx, cy):
    """Micro push-in on the speaker (1.0 -> 1.06/1.08)."""
    if z <= 1.001: return im
    w, h = W / z, H / z; x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def outro_card(im, text):
    d = ImageDraw.Draw(im); f = F(76); rows, cur = [], ""
    for wd in text.split():
        tt = (cur + " " + wd).strip()
        if d.textlength(tt, font=f) <= W - 220: cur = tt
        else: rows.append(cur); cur = wd
    rows.append(cur); h = len(rows) * 96 + 80; y0 = 700 - h / 2
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 44, fill=(255, 215, 40), outline=(20, 20, 30), width=10)
    for i, r in enumerate(rows): d.text(((W - d.textlength(r, font=f)) / 2, y0 + 40 + i * 96), r, font=f, fill=(20, 20, 30))

def main(lid):
    if os.environ.get("EST"):
        L = next(l for l in json.load(open("lessons.json")) if l["id"] == lid); c = sum(len(x["t"].replace("[[", "").replace("]]", "")) for x in L["lines"])
        print(f"{c} chars ≈ {c / 15.2 + 0.12 * len(L["lines"]) + 2.3:.0f}s (Kokoro; target 66-74)"); return
    L = next(l for l in json.load(open("lessons.json")) if l["id"] == lid)
    os.makedirs("work", exist_ok=True); os.makedirs("out", exist_ok=True)
    segs = []
    prefetch([(ln["w"], ln["t"].replace("[[", "").replace("]]", "")) for ln in L["lines"]])
    for i, ln in enumerate(L["lines"]):
        plain = ln["t"].replace("[[", "").replace("]]", ""); mp3, al = tts(lid, i, ln["w"], plain)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3])) + GAP
        toks, bad = [], False
        for w in ln["t"].split():
            if w.startswith("[["): bad = True
            toks.append({"w": w.replace("[[", "").replace("]]", ""), "bad": bad, "on": False})
            if w.endswith("]]"): bad = False
        wt = word_times(plain, al); segs.append((ln, toks, wt, mp3, dur))
    n = len(segs); total = sum(s[4] for s in segs)
    print(f"duration ≈ {total + COVER_SEC + LEAD + OUTRO_SEC:.1f}s")
    if not MIN_SEC <= total + COVER_SEC + LEAD + OUTRO_SEC <= MAX_SEC: sys.exit(f"Out of range {MIN_SEC}-{MAX_SEC}s — edit '{lid}' in lessons.json")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", f"work/{lid}_v.mp4"], stdin=subprocess.PIPE)
    global BG; BG = scenes.SCENES[L.get("scene", os.environ.get("SCENE", "hollywood_deluxe"))]()
    chip_state = None; hook_state = None; t0 = 0; BL = {w: blinks(w, 999) for w in "TL"}; prev = None
    cv = cover(L); cv.save(f"out/{lid}_cover.png")
    for k in range(int(COVER_SEC * FPS)): ff.stdin.write(cv.tobytes())
    for si, (ln, toks, wt, mp3, dur) in enumerate(segs):
        if "chip" in ln: chip_state = (ln["chip"], False)
        if "chip_ok" in ln: chip_state = (ln["chip_ok"], True)
        if "hook" in ln: hook_state = ln["hook"]
        if "num" in ln: hook_state = None; chip_state = None
        nf = int(dur * FPS); env = envelope(mp3, nf)
        for k in range(-int(LEAD * FPS) if si == 0 else 0, nf):
            sil = k < 0; k = max(k, 0); t = k / FPS; T0 = t0 + t; a = 0 if sil else env[k]; im = BG.copy(); d = ImageDraw.Draw(im)
            for tk, (wa, _) in zip(toks, wt): tk["on"] = wa <= t and not sil
            speaking = not sil and any(x <= t <= y for x, y in wt); ph = math.sin(t * 22) * .5 + .5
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
            pz = min(1, t / 1.0); z = 1 + (0.06 if si % 2 == 0 else 0.08) * (1 - (1 - pz) ** 3)
            im = zoom(im, z, 290 if ln["w"] == "T" else 790, 1000); d = ImageDraw.Draw(im)
            bubble(d, im, toks, 300 if ln["w"] == "T" else 780, 780)
            if chip_state: chip(d, *chip_state)
            if ln.get("sticker"): sticker(im, ln["sticker"])
            if hook_state: hook_banner(im, hook_state)
            if "num" in ln and t < 0.5: num_badge(im, ln["num"], t)
            d.text((W/2 - d.textlength("ENGLISH FIX", font=F(30))/2, 68), "ENGLISH FIX", font=F(30), fill="white", stroke_width=3, stroke_fill=(30, 45, 110))
            for j in range(n):  # story progress bar
                d.rounded_rectangle((40+j*(W-80)/n, 50, 40+(j+1)*(W-80)/n-8, 58), 4, fill="white" if j <= si else (120, 70, 80))
            ff.stdin.write(im.tobytes())
        t0 += dur; prev = ln["w"]
    last = im.copy(); outro_card(last, L.get("outro", "Which word surprised you most? Comment below!"))
    for k in range(int(OUTRO_SEC * FPS)): ff.stdin.write(last.tobytes())
    ff.stdin.close(); ff.wait()
    # mux: each segment's audio padded/trimmed to exactly its frame count, so lips stay in sync
    flt = f"anullsrc=r=44100:cl=mono,atrim=0:{COVER_SEC + int(LEAD * FPS) / FPS}[sil];anullsrc=r=44100:cl=mono,atrim=0:{OUTRO_SEC}[sil2];" + "".join(f"[{k+1}:a]aresample=44100,apad,atrim=0:{int(s[4] * FPS) / FPS}[a{k}];" for k, s in enumerate(segs))
    import music
    total_v = COVER_SEC + int(LEAD * FPS) / FPS + OUTRO_SEC + sum(int(s[4] * FPS) / FPS for s in segs)
    mus = music.music(f"work/{lid}_music.wav", total_v)
    nt, acc = [], int(COVER_SEC * FPS) / FPS + int(LEAD * FPS) / FPS
    for s in segs:
        if "num" in s[0]: nt.append(acc)
        acc += int(s[4] * FPS) / FPS
    sfx = music.num_sfx(f"work/{lid}_sfx.wav", total_v, nt)
    # voice track, then music ducked under the voice (sidechain) at a low level
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", f"work/{lid}_v.mp4", *sum([["-i", s[3]] for s in segs], []), "-i", mus, "-i", sfx,
        "-filter_complex", flt + "[sil]" + "".join(f"[a{k}]" for k in range(n)) + f"[sil2]concat=n={n + 2}:v=0:a=1,aformat=channel_layouts=stereo,asplit[v1][v2];"
        f"[{n + 1}:a]volume={MUSIC_VOL}[m];[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
        f"[{n + 2}:a]volume={SFX_VOL},aformat=channel_layouts=stereo[fx];[v1][md][fx]amix=inputs=3:duration=first:normalize=0[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", f"out/{lid}.mp4"])
    print(f"out/{lid}.mp4")
if __name__ == "__main__": main(sys.argv[1])
