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

def _floor(d, c1=(150, 110, 80), c2=(130, 95, 70)):
    d.rectangle((0, 880, W, H), fill=c1); [d.line((x, 880, x - 80, H), fill=c2, width=3) for x in range(0, W + 100, 160)]

def _plant(d, px):
    d.rectangle((px - 45, 760, px + 45, 880), fill=(235, 235, 230))
    for a in range(-60, 70, 25): d.ellipse((px + a - 36, 620 - abs(a), px + a + 36, 780 - abs(a)), fill=(60, 140, 80))

def hotel():  # hotel lobby / reception desk
    im = Image.new("RGB", (W, H), (120, 40, 50)); d = ImageDraw.Draw(im)
    for x in range(0, W, 90): d.rectangle((x, 0, x + 44, 880), fill=(132, 46, 56))
    d.rounded_rectangle((640, 90, 1280, 210), 20, fill=(40, 30, 30), outline=(230, 190, 90), width=8)
    d.text((960 - d.textlength("HOTEL ★★★★", font=F(72)) / 2, 108), "HOTEL ★★★★", font=F(72), fill=(240, 200, 100))
    d.rounded_rectangle((700, 260, 1220, 560), 10, fill=(90, 60, 40), outline=(230, 190, 90), width=6)  # key board
    for r in range(3):
        for c in range(6):
            x, y = 740 + c * 80, 290 + r * 90; d.text((x, y), f"{(r + 1) * 100 + c + 1}", font=F(24), fill=(240, 220, 170)); d.ellipse((x + 15, y + 36, x + 35, y + 56), outline=(230, 190, 90), width=4)
    d.text((960 - d.textlength("RECEPTION", font=F(46)) / 2, 600), "RECEPTION", font=F(46), fill=(240, 200, 100))
    d.rectangle((0, 700, W, 880), fill=(70, 45, 35)); d.rectangle((0, 690, W, 714), fill=(230, 190, 90))
    d.ellipse((900, 650, 980, 700), fill=(230, 190, 90)); d.rectangle((935, 638, 945, 652), fill=(230, 190, 90))  # desk bell
    for lx in (300, 1620):
        d.line((lx, 0, lx, 140), fill=(230, 190, 90), width=4); d.polygon([(lx - 70, 230), (lx + 70, 230), (lx + 40, 140), (lx - 40, 140)], fill=(250, 230, 170))
    _floor(d, (200, 190, 175), (180, 170, 155)); _plant(d, 60); _plant(d, 1860)
    return im

def store():  # clothing store: racks, hangers, fitting room, SALE
    im = Image.new("RGB", (W, H), (245, 232, 220)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((760, 60, 1160, 170), 16, fill=(220, 50, 70)); d.text((960 - d.textlength("SALE 50%", font=F(70)) / 2, 75), "SALE 50%", font=F(70), fill="white")
    cols = [(60, 120, 200), (240, 190, 60), (220, 80, 90), (80, 170, 120), (150, 90, 180), (250, 140, 60)]
    for rx in (120, 1240):  # clothing racks
        d.rectangle((rx, 300, rx + 560, 312), fill=(120, 120, 130)); d.rectangle((rx, 300, rx + 12, 860), fill=(120, 120, 130)); d.rectangle((rx + 548, 300, rx + 560, 860), fill=(120, 120, 130))
        for i in range(8):
            x = rx + 40 + i * 64; c = cols[(i + rx) % 6]; d.line((x + 22, 312, x + 22, 330), fill=(90, 90, 90), width=3)
            d.polygon([(x, 340), (x + 44, 340), (x + 52, 360), (x + 46, 520 + (i % 3) * 40), (x - 2, 520 + (i % 3) * 40), (x - 8, 360)], fill=c)
            d.polygon([(x + 12, 330), (x + 32, 330), (x + 44, 340), (x, 340)], fill=(90, 90, 90))
    d.rectangle((800, 240, 1120, 860), fill=(150, 60, 80)); [d.line((x, 250, x, 860), fill=(125, 45, 65), width=5) for x in range(815, 1120, 30)]
    d.rectangle((790, 225, 1130, 245), fill=(120, 120, 130)); d.rounded_rectangle((850, 180, 1070, 225), 10, fill=(40, 40, 50)); d.text((960 - d.textlength("FITTING ROOM", font=F(26)) / 2, 188), "FITTING ROOM", font=F(26), fill="white")
    d.rectangle((0, 860, W, 880), fill=(200, 185, 170)); _floor(d, (225, 215, 205), (205, 195, 185))
    return im

def bank():  # bank: teller windows, BANK sign, vault, ATM
    im = Image.new("RGB", (W, H), (222, 228, 236)); d = ImageDraw.Draw(im)
    for x in range(100, W, 300): d.rectangle((x, 0, x + 70, 880), fill=(205, 212, 222))  # columns
    d.rounded_rectangle((700, 60, 1220, 170), 16, fill=(25, 60, 110)); d.text((960 - d.textlength("CITY BANK $", font=F(70)) / 2, 75), "CITY BANK $", font=F(70), fill=(240, 210, 110))
    for i, x in enumerate((560, 860, 1160)):  # teller windows
        d.rectangle((x, 260, x + 240, 600), fill=(180, 210, 230), outline=(25, 60, 110), width=10)
        d.text((x + 120 - d.textlength(f"TELLER {i + 1}", font=F(28)) / 2, 215), f"TELLER {i + 1}", font=F(28), fill=(25, 60, 110))
    d.ellipse((130, 300, 430, 600), fill=(150, 155, 165), outline=(90, 95, 105), width=14); d.ellipse((240, 410, 320, 490), outline=(90, 95, 105), width=10)  # vault
    d.rounded_rectangle((1560, 330, 1760, 700), 14, fill=(60, 70, 90)); d.rectangle((1590, 370, 1730, 470), fill=(120, 200, 240)); d.text((1612, 500), "ATM", font=F(48), fill="white")
    d.rectangle((0, 640, W, 880), fill=(120, 90, 70)); d.rectangle((0, 630, W, 652), fill=(235, 225, 210))
    _floor(d, (200, 200, 205), (180, 180, 188))
    return im

def home():  # friend's house: dining room, family photos, lamp, dinner table
    im = Image.new("RGB", (W, H), (240, 220, 190)); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line((x, 0, x, 880), fill=(232, 210, 178), width=20)
    for i, (x, y) in enumerate(((180, 200), (420, 160), (1360, 180), (1600, 220))):
        d.rectangle((x, y, x + 180, y + 140), fill=(150, 100, 60)); d.rectangle((x + 14, y + 14, x + 166, y + 126), fill=[(170, 210, 240), (250, 220, 170), (200, 230, 200), (240, 200, 210)][i])
        d.ellipse((x + 60, y + 40, x + 120, y + 100), fill=(250, 210, 170))
    d.rectangle((760, 140, 1160, 520), fill=(120, 170, 220), outline=(255, 255, 255), width=16); d.line((960, 140, 960, 520), fill="white", width=10)
    d.ellipse((860, 190, 940, 270), fill=(255, 245, 200))  # moon in window
    d.line((960, 0, 960, 90), fill=(60, 50, 40), width=4); d.chord((880, 70, 1040, 200), 180, 360, fill=(250, 200, 90))
    d.rectangle((0, 860, W, 880), fill=(190, 150, 110))
    d.rectangle((0, 880, W, H), fill=(160, 110, 75)); [d.line((0, y, W, y), fill=(140, 95, 65), width=3) for y in range(880, H, 50)]
    d.rounded_rectangle((640, 690, 1280, 760), 12, fill=(250, 250, 245)); d.rectangle((680, 760, 700, 880), fill=(120, 80, 55)); d.rectangle((1220, 760, 1240, 880), fill=(120, 80, 55))
    for px in (760, 960, 1160): d.ellipse((px - 55, 655, px + 55, 705), fill="white", outline=(200, 200, 200), width=4)
    d.rectangle((945, 590, 975, 680), fill=(240, 240, 230)); d.polygon([(960, 560), (948, 592), (972, 592)], fill=(255, 180, 60))  # candle
    _plant(d, 60); _plant(d, 1860)
    return im

def beach():  # sunny beach: sky, sea, sand, umbrella, lifeguard tower
    im = Image.new("RGB", (W, H), (120, 200, 245)); d = ImageDraw.Draw(im)
    vgrad(d, 0, 0, W, 560, (90, 180, 240), (190, 230, 250))
    d.ellipse((1500, 70, 1700, 270), fill=(255, 225, 90))
    for cx, cy in ((300, 150), (800, 110), (1200, 190)):
        for dx, r in ((0, 50), (55, 65), (120, 48)): d.ellipse((cx + dx - r, cy - r * .7, cx + dx + r, cy + r * .7), fill="white")
    vgrad(d, 0, 520, W, 760, (30, 140, 200), (60, 180, 215))
    for y in range(560, 760, 45):
        for x in range(-40, W, 160): d.arc((x, y, x + 120, y + 30), 200, 340, fill=(220, 245, 255), width=4)
    d.rectangle((0, 760, W, H), fill=(240, 215, 160)); [d.ellipse((x, y, x + 6, y + 4), fill=(220, 190, 130)) for x, y in [(random.Random(i).randint(0, W), random.Random(i * 7).randint(770, H)) for i in range(160)]]
    d.line((1650, 330, 1650, 880), fill=(110, 80, 60), width=10)  # beach umbrella
    d.pieslice((1450, 250, 1850, 520), 180, 360, fill=(230, 70, 80))
    for a in range(0, 5): d.pieslice((1450, 250, 1850, 520), 180 + a * 36, 198 + a * 36, fill="white")
    d.rectangle((120, 420, 330, 470), fill=(230, 70, 60)); d.text((150, 428), "LIFEGUARD", font=F(26), fill="white")  # tower
    for x in (130, 310): d.line((x, 470, x - 20 + (x > 200) * 40, 880), fill=(250, 250, 250), width=12)
    d.line((140, 640, 300, 640), fill=(250, 250, 250), width=10)
    d.ellipse((1560, 880, 1600, 905), fill=(250, 180, 80)); d.polygon([(1520, 900), (1640, 900), (1580, 830)], fill=(240, 200, 120))  # sandcastle
    return im

def clinic():  # doctor's office: eye chart, cross sign, bed, cabinet
    im = Image.new("RGB", (W, H), (225, 240, 238)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 120), fill=(200, 228, 225))
    d.rounded_rectangle((760, 60, 1160, 170), 16, fill="white", outline=(40, 150, 140), width=6)
    d.rectangle((790, 95, 850, 135), fill=(220, 50, 60)); d.rectangle((805, 80, 835, 150), fill=(220, 50, 60))
    d.text((870, 85), "CLINIC", font=F(60), fill=(40, 150, 140))
    d.rectangle((180, 220, 460, 640), fill="white", outline=(150, 150, 150), width=6)  # eye chart
    for i, (t, sz) in enumerate((("E", 110), ("F P", 70), ("T O Z", 50), ("L P E D", 36), ("P E C F D", 26))):
        f = F(sz); d.text((320 - d.textlength(t, font=f) / 2, 240 + sum((110, 70, 50, 36, 26)[:i]) * 1.15), t, font=f, fill=(20, 20, 20))
    d.rectangle((1380, 220, 1760, 700), fill=(245, 248, 250), outline=(160, 170, 175), width=8)  # cabinet
    d.line((1570, 220, 1570, 700), fill=(160, 170, 175), width=6)
    for y in (330, 450, 570):
        for x in (1420, 1610):
            for k in range(3): d.rounded_rectangle((x + k * 45, y, x + k * 45 + 32, y + 70), 6, fill=[(240, 120, 90), (90, 160, 220), (250, 210, 90)][k])
    d.rounded_rectangle((640, 640, 1240, 720), 20, fill=(130, 200, 195)); d.rectangle((640, 610, 760, 650), fill="white")  # exam bed
    for x in (680, 1200): d.rectangle((x, 720, x + 20, 880), fill=(150, 160, 165))
    d.rectangle((0, 860, W, 880), fill=(180, 200, 198))
    d.rectangle((0, 880, W, H), fill=(205, 215, 215)); [d.line((x, 880, x, H), fill=(190, 200, 200), width=3) for x in range(0, W, 120)]
    _plant(d, 60); _plant(d, 1860)
    return im

def cinema():  # movie theater lobby: NOW SHOWING posters, marquee lights, popcorn stand
    im = Image.new("RGB", (W, H), (40, 20, 45)); d = ImageDraw.Draw(im)
    for x in range(0, W, 120): d.rectangle((x, 0, x + 60, 880), fill=(48, 25, 55))
    d.rounded_rectangle((620, 40, 1300, 170), 18, fill=(150, 20, 40), outline=(250, 210, 90), width=8)
    d.text((960 - d.textlength("CINEMA", font=F(80)) / 2, 58), "CINEMA", font=F(80), fill=(255, 235, 150))
    for i in range(18): x = 640 + i * 37; d.ellipse((x, 172, x + 14, 186), fill=(255, 220, 120))
    d.text((960 - d.textlength("NOW SHOWING", font=F(34)) / 2, 205), "NOW SHOWING", font=F(34), fill=(250, 210, 90))
    posters = [((70, 40, 120), "SPACE\nWAR"), ((20, 90, 60), "JUNGLE\nKING"), ((130, 20, 20), "NIGHT\nFEAR"), ((200, 120, 30), "LOVE\nIN ROME")]
    for i, (c, t) in enumerate(posters):
        x = (130, 420, 1240, 1530)[i]; d.rectangle((x, 280, x + 230, 600), fill=c, outline=(250, 210, 90), width=8)
        d.multiline_text((x + 115, 440), t, font=F(36), fill="white", anchor="mm", align="center")
    d.rectangle((760, 300, 1160, 640), fill=(225, 70, 60)); [d.rectangle((x, 300, x + 40, 640), fill=(240, 240, 235)) for x in range(760, 1160, 80)]
    d.rectangle((740, 280, 1180, 320), fill=(250, 210, 90)); d.text((960 - d.textlength("POPCORN", font=F(34)) / 2, 283), "POPCORN", font=F(34), fill=(150, 20, 40))
    for k in range(14): d.ellipse((800 + (k * 53) % 320, 330 + (k * 37) % 60, 840 + (k * 53) % 320, 370 + (k * 37) % 60), fill=(255, 245, 200))
    d.rectangle((0, 860, W, 880), fill=(120, 20, 35))
    d.rectangle((0, 880, W, H), fill=(150, 25, 45)); [d.line((x, 880, x - 80, H), fill=(130, 20, 38), width=3) for x in range(0, W + 100, 160)]
    return im

SCENES = {"airport": airport, "cafe": cafe, "office": office, "restaurant": restaurant, "quiz": quiz,
          "hotel": hotel, "store": store, "bank": bank, "home": home, "beach": beach, "clinic": clinic, "cinema": cinema}

# owner rule: background must match the chapter's place 100%. Keyword in chapter name -> allowed scenes.
SCENE_KEYS = [(("HOTEL",), ("hotel",)), (("STORE", "SHOP", "MALL", "BOUTIQUE"), ("store",)), (("BANK",), ("bank",)),
              (("AIRPORT", "FLIGHT", "PLANE"), ("airport",)), (("CAFÉ", "CAFE", "COFFEE"), ("cafe",)),
              (("OFFICE", "INTERVIEW", "MEETING", "WORK"), ("office",)), (("RESTAURANT", "FIRST DATE"), ("restaurant",)),
              (("DINNER PARTY", "HOUSE", "HOME", "APARTMENT", "FAMILY"), ("home",)), (("BEACH", "SEA"), ("beach",)), (("CINEMA", "MOVIE", "THEATER"), ("cinema",)), (("DOCTOR", "CLINIC", "HOSPITAL"), ("clinic",)), (("TEST", "QUIZ"), ("quiz",))]

def check_scenes(chapters):
    bad = []
    for c in chapters:
        n = c["name"].upper(); hit = [ok for keys, ok in SCENE_KEYS if any(k in n for k in keys)]
        if not hit: bad.append(f"{c['name']}: no scene known for this place — draw one in scenes_l.py and add it to SCENE_KEYS")
        elif c["scene"] not in hit[0]: bad.append(f"{c['name']}: scene '{c['scene']}' does not match, use {hit[0]}")
    return bad
