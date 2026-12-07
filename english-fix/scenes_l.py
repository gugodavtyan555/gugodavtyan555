"""Landscape (1920x1080) scenes for long videos, same flat style as scenes.py. Characters stand on y=1010."""
import random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080
BF = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(BF, s)

def vgrad(d, x0, y0, x1, y1, c0, c1):
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0 - 1); d.line((x0, y, x1, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))

def glow(im, fn, color, blur=16):
    g = Image.new("L", (W, H), 0); fn(ImageDraw.Draw(g), 255)
    m = g.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, v * 2))
    im = Image.composite(Image.new("RGB", (W, H), color), im, m); fn(ImageDraw.Draw(im), (255, 245, 250)); return im

def skyline(d, r, x0, x1, base, hmin, hmax, col, win):
    x = x0
    while x < x1:
        bw = min(r.randint(50, 120), x1 - x); top = base - r.randint(hmin, hmax); d.rectangle((x, top, x + bw, base), fill=col)
        for wy in range(top + 15, base - 10, 28):
            for wx in range(x + 10, x + bw - 12, 22):
                if r.random() < .45: d.rectangle((wx, wy, wx + 10, wy + 14), fill=win)
        x += bw + r.randint(0, 10)

def tiles(d, y0, c1, c2, sz=120):
    for j, y in enumerate(range(y0, H, sz // 2)):
        for i in range(-1, W // sz + 2): d.rectangle((i * sz, y, i * sz + sz, y + sz // 2), fill=c1 if (i + j) % 2 == 0 else c2)

def airport():
    r = random.Random(1); im = Image.new("RGB", (W, H), (226, 234, 242)); d = ImageDraw.Draw(im)
    vgrad(d, 80, 120, 1840, 700, (120, 180, 235), (205, 230, 250))  # big window
    d.rectangle((80, 560, 1840, 700), fill=(150, 160, 170)); [d.rectangle((x, 625, x + 90, 635), fill="white") for x in range(100, 1840, 180)]
    # plane
    px, py = 1100, 470
    d.rounded_rectangle((px, py, px + 520, py + 70), 35, fill="white"); d.polygon([(px + 480, py + 10), (px + 560, py - 90), (px + 590, py - 90), (px + 540, py + 30)], fill=(220, 40, 60))
    d.polygon([(px + 200, py + 40), (px + 330, py + 40), (px + 240, py + 150), (px + 200, py + 150)], fill=(200, 205, 215))
    for wx in range(px + 60, px + 460, 34): d.ellipse((wx, py + 20, wx + 14, py + 34), fill=(60, 90, 130))
    for cx, cy in ((300, 220), (760, 180)):
        for dx, dy, rr in ((0, 0, 45), (50, -15, 55), (105, 0, 42)): d.ellipse((cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr), fill="white")
    for x in range(80, 1841, 440): d.rectangle((x - 10, 110, x + 10, 710), fill=(90, 100, 115))
    d.rectangle((70, 100, 1850, 120), fill=(90, 100, 115)); d.rectangle((70, 700, 1850, 720), fill=(90, 100, 115))
    # departures board
    d.rounded_rectangle((120, 150, 640, 420), 14, fill=(25, 28, 35), outline=(70, 75, 85), width=6)
    d.text((150, 165), "DEPARTURES", font=F(36), fill=(255, 210, 60))
    for i, row in enumerate(["NEW YORK   10:45  ON TIME", "LOS ANGELES 11:20  BOARDING", "MIAMI      12:05  DELAYED", "CHICAGO    12:40  ON TIME"]):
        d.text((150, 222 + i * 46), row, font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 28), fill=(250, 250, 240) if "DELAYED" not in row else (255, 110, 110))
    d.rectangle((0, 720, W, 880), fill=(200, 210, 222))
    tiles(d, 880, (236, 240, 245), (215, 222, 232))
    d.rectangle((0, 875, W, 885), fill=(160, 170, 185))
    # suitcases
    for sx, col in ((1650, (230, 80, 70)), (1760, (60, 120, 200))):
        d.rounded_rectangle((sx, 760, sx + 90, 900), 14, fill=col); d.rectangle((sx + 30, 735, sx + 60, 760), outline=(50, 50, 60), width=6)
    return im

def cafe():
    im = Image.new("RGB", (W, H), (176, 98, 66)); d = ImageDraw.Draw(im)
    for j, y in enumerate(range(0, 880, 44)):
        for x in range(-((j % 2) * 55), W, 110): d.rectangle((x + 3, y + 3, x + 107, y + 41), fill=(190, 108, 74))
    d.rounded_rectangle((120, 140, 640, 520), 16, fill=(32, 36, 34), outline=(120, 80, 50), width=14)
    d.text((170, 165), "MENU", font=F(70), fill=(255, 250, 240))
    for i, t in enumerate(["Latte ........ $4", "Cappuccino ... $4", "Cheesecake ... $5", "Bagel ........ $3"]): d.text((160, 270 + i * 58), t, font=F(36), fill=(240, 220, 160))
    vgrad(d, 1300, 140, 1800, 620, (170, 215, 240), (235, 242, 248))
    skyline(d, random.Random(3), 1300, 1800, 620, 150, 380, (125, 145, 175), (235, 242, 250))
    d.rectangle((1300, 140, 1800, 620), outline=(60, 45, 35), width=16); d.line((1550, 140, 1550, 620), fill=(60, 45, 35), width=10)
    for lx in (420, 960, 1500):
        d.line((lx, 0, lx, 120), fill=(30, 30, 30), width=4); d.chord((lx - 70, 95, lx + 70, 230), 180, 360, fill=(40, 40, 45)); d.ellipse((lx - 20, 145, lx + 20, 185), fill=(255, 230, 150))
    d.rectangle((0, 700, W, 880), fill=(110, 70, 45)); d.rectangle((0, 690, W, 712), fill=(225, 205, 175))
    # espresso machine + cups on counter
    d.rounded_rectangle((760, 560, 1000, 692), 14, fill=(200, 205, 210)); d.rectangle((800, 600, 960, 640), fill=(60, 60, 65))
    for cx in (1060, 1130): d.rounded_rectangle((cx, 640, cx + 50, 692), 8, fill="white")
    d.rectangle((0, 880, W, H), fill=(140, 95, 65)); [d.line((0, y, W, y), fill=(120, 80, 55), width=3) for y in range(880, H, 50)]
    for px in (60, 1860):
        d.rectangle((px - 45, 760, px + 45, 880), fill=(235, 235, 230))
        for a in range(-60, 70, 25): d.ellipse((px + a - 36, 620 - abs(a), px + a + 36, 780 - abs(a)), fill=(60, 140, 80))
    return im

def office():
    im = Image.new("RGB", (W, H), (214, 224, 236)); d = ImageDraw.Draw(im)
    vgrad(d, 1180, 120, 1820, 700, (130, 180, 230), (210, 230, 248))
    skyline(d, random.Random(8), 1180, 1820, 700, 250, 520, (90, 115, 150), (200, 225, 250))
    d.rectangle((1180, 120, 1820, 700), outline=(70, 80, 95), width=16); d.line((1500, 120, 1500, 700), fill=(70, 80, 95), width=10)
    d.rectangle((140, 160, 560, 700), fill=(140, 100, 70))  # bookshelf
    for sy in range(200, 700, 125):
        d.rectangle((150, sy + 100, 550, sy + 112), fill=(110, 75, 50)); x = 165
        for k in range(9):
            bw = 30 + (k * 7) % 18; d.rectangle((x, sy + 20 + (k % 3) * 6, x + bw, sy + 100), fill=[(200, 70, 60), (60, 120, 190), (240, 190, 60), (80, 160, 110)][k % 4]); x += bw + 6
    d.rounded_rectangle((700, 180, 1000, 400), 8, fill="white", outline=(170, 140, 60), width=10); d.text((740, 220), "EMPLOYEE", font=F(34), fill=(60, 60, 80)); d.text((740, 265), "OF THE", font=F(34), fill=(60, 60, 80)); d.text((740, 310), "MONTH ★", font=F(34), fill=(200, 150, 30))
    d.ellipse((1040, 200, 1140, 300), fill="white", outline=(60, 60, 60), width=8); d.line((1090, 250, 1090, 215), fill=(30, 30, 30), width=5); d.line((1090, 250, 1118, 262), fill=(30, 30, 30), width=5)
    d.rectangle((0, 860, W, 880), fill=(150, 160, 175))
    d.rectangle((0, 880, W, H), fill=(170, 130, 95)); [d.line((x, 880, x - 80, H), fill=(150, 112, 80), width=3) for x in range(0, W + 100, 160)]
    d.rectangle((1820, 730, 1900, 880), fill=(230, 230, 230))
    for a in range(-50, 60, 25): d.ellipse((1860 + a - 30, 600 - abs(a), 1860 + a + 30, 750 - abs(a)), fill=(60, 140, 80))
    return im

def restaurant():
    r = random.Random(4); im = Image.new("RGB", (W, H), (110, 25, 45)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.rectangle((x, 0, x + 45, 880), fill=(122, 30, 52))
    vgrad(d, 560, 140, 1360, 660, (20, 25, 70), (70, 50, 110))
    for i in range(50): x = r.randint(570, 1350); y = r.randint(150, 400); d.ellipse((x, y, x + 3, y + 3), fill="white")
    d.ellipse((1180, 180, 1280, 280), fill=(250, 245, 220))
    skyline(d, r, 560, 1360, 660, 120, 340, (25, 22, 50), (255, 214, 110))
    d.rectangle((560, 140, 1360, 660), outline=(60, 20, 30), width=16)
    for side in (0, 1):  # curtains
        x0 = 470 if side == 0 else 1330
        for k in range(4): d.chord((x0 + k * 30 - 40, 100, x0 + k * 30 + 80, 720), 90, 270 if side == 0 else 450, fill=(200, 40, 60) if k % 2 else (175, 30, 50))
    lights = [(x, 60 + 40 * math.sin(x / 120)) for x in range(0, W, 60)]
    d.line([c for p in lights for c in p], fill=(40, 30, 30), width=3)
    im = glow(im, lambda g, c: [g.ellipse((x - 9, y - 4, x + 9, y + 14), fill=c) for x, y in lights], (255, 210, 120), 10); d = ImageDraw.Draw(im)
    for tx in (120, 1600):  # side tables with candles
        d.ellipse((tx, 760, tx + 220, 800), fill="white"); d.rectangle((tx + 100, 790, tx + 120, 880), fill=(60, 40, 40))
        d.rectangle((tx + 100, 710, tx + 116, 770), fill=(250, 240, 220))
    im = glow(im, lambda g, c: [g.ellipse((tx + 100, 685, tx + 116, 712), fill=c) for tx in (120, 1600)], (255, 180, 80), 14); d = ImageDraw.Draw(im)
    d.rectangle((0, 880, W, H), fill=(70, 30, 35)); [d.line((0, y, W, y), fill=(60, 25, 30), width=3) for y in range(880, H, 45)]
    return im

def quiz():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im); vgrad(d, 0, 0, W, H, (40, 10, 90), (120, 30, 140))
    for k, x in enumerate(range(-200, W + 200, 240)):  # spotlight beams
        d.polygon([(x, 0), (x + 120, 0), (x + 380 if k % 2 else x - 260, 880), (x + 160 if k % 2 else x - 480, 880)], fill=(95, 40, 150) if k % 2 else (80, 30, 130))
    d.ellipse((260, 820, 1660, 980), fill=(60, 20, 100)); d.ellipse((340, 840, 1580, 960), fill=(90, 40, 150))
    d.rectangle((0, 900, W, H), fill=(30, 10, 60))
    d = ImageDraw.Draw(im); r = random.Random(2)
    for i in range(40): x = r.randint(0, W); y = r.randint(200, 800); s = r.randint(2, 5); d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 230, 150))
    return im

SCENES = {"airport": airport, "cafe": cafe, "office": office, "restaurant": restaurant, "quiz": quiz}
