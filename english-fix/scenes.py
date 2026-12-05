"""American-style backgrounds (1080x1920). Characters stand on y=1500."""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
BF = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F = lambda s: ImageFont.truetype(BF, s)

def glow(im, draw_fn, color, blur=14):
    g = Image.new("L", (W, H), 0); draw_fn(ImageDraw.Draw(g), 255)
    m = g.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, v * 2))
    im = Image.composite(Image.new("RGB", (W, H), color), im, m); draw_fn(ImageDraw.Draw(im), (255, 240, 248)); return im

def skyline(d, r, x0, x1, base, hmin, hmax, col, win=(255, 214, 110)):
    x = x0
    while x < x1:
        bw = min(r.randint(60, 140), x1 - x); bh = r.randint(hmin, hmax); top = base - bh
        d.rectangle((x, top, x + bw, base), fill=col)
        for wy in range(top + 20, base - 20, 34):
            for wx in range(x + 12, x + bw - 14, 26):
                if r.random() < .45: d.rectangle((wx, wy, wx + 12, wy + 16), fill=win)
        x += bw + r.randint(0, 12)

def checker(d, y0, c1=(25, 25, 30), c2=(240, 240, 235), sz=90):
    for j, y in enumerate(range(y0, H, sz // 2 + 15)):
        for i in range(-1, W // sz + 2):
            d.rectangle((i * sz, y, i * sz + sz, y + sz // 2 + 15), fill=c1 if (i + j) % 2 == 0 else c2)

def bunting(d):
    d.rectangle((0, 140, W, 175), fill=(30, 45, 110))
    for i in range(10): d.text((20 + i * 108, 140), "★", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30), fill="white")
    for i in range(6):
        for k, c in enumerate([(196, 34, 52), "white", (196, 34, 52), "white", (196, 34, 52)]):
            o = k * 16; d.chord((i * 180 - 10 + o, 60 + o, i * 180 + 190 - o, 300 - o), 0, 180, fill=c)

def diner():
    r = random.Random(7); im = Image.new("RGB", (W, H), (150, 212, 200)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1180, W, 1500), fill=(196, 34, 52)); d.rectangle((0, 1170, W, 1190), fill=(225, 228, 232))
    for y in range(330, 1130):
        k = (y - 330) / 800; d.line((70, y, W - 70, y), fill=(int(40 + 215 * k), int(40 + 90 * k), int(110 - 20 * k)))
    for i in range(40): x = r.randint(80, W - 80); y = r.randint(340, 600); d.ellipse((x, y, x + 3, y + 3), fill="white")
    skyline(d, r, 70, W - 70, 1130, 250, 650, (35, 30, 60))
    d.rectangle((90, 1100, 250, 1130), fill=(250, 200, 30)); d.rectangle((120, 1080, 215, 1102), fill=(250, 200, 30))
    for wx in (120, 215): d.ellipse((wx - 16, 1115, wx + 16, 1145), fill=(20, 20, 20))
    d.rectangle((70, 320, W - 70, 1140), outline=(225, 228, 232), width=18); d.line((W / 2, 320, W / 2, 1140), fill=(225, 228, 232), width=12)
    checker(d, 1500); d.rectangle((0, 1490, W, 1505), fill=(225, 228, 232)); bunting(d)
    return glow(im, lambda g, c: (g.rounded_rectangle((W - 350, 345, W - 110, 455), 30, outline=c, width=10), g.text((W - 320, 358), "OPEN", font=F(72), fill=c)), (255, 90, 180))

def times_square():
    r = random.Random(3); im = Image.new("RGB", (W, H), (14, 12, 36)); d = ImageDraw.Draw(im)
    skyline(d, r, 0, W, 1500, 700, 1300, (28, 24, 58), (120, 140, 200))
    boards = [((40, 320, 420, 620), (230, 30, 60)), ((660, 260, 1050, 560), (30, 140, 230)), ((60, 700, 380, 960), (250, 190, 20)),
              ((700, 680, 1040, 980), (130, 40, 200)), ((300, 1040, 780, 1240), (20, 190, 140))]
    for (x0, y0, x1, y1), c in boards: d.rectangle((x0, y0, x1, y1), fill=c); d.rectangle((x0, y0, x1, y1), outline=(255, 255, 255), width=4)
    for (x0, y0, x1, y1), t in zip([b[0] for b in boards], ["NEW YORK", "BROADWAY", "TAXI", "SALE 50%", "I ♥ NY"]):
        f = F(54); d.text(((x0 + x1 - d.textlength(t, font=f)) / 2, (y0 + y1) / 2 - 30), t, font=f, fill="white")
    d.rectangle((0, 1500, W, H), fill=(55, 55, 62))
    for x in range(0, W, 160): d.rectangle((x, 1640, x + 90, 1660), fill=(240, 240, 240))
    d.rectangle((0, 1480, W, 1505), fill=(150, 150, 158))
    for cx in (140, 900):  # yellow cabs in back
        d.rounded_rectangle((cx - 110, 1420, cx + 110, 1490), 18, fill=(250, 200, 30)); d.rectangle((cx - 60, 1385, cx + 60, 1425), fill=(250, 200, 30))
        d.text((cx - 30, 1430), "TAXI", font=F(26), fill=(20, 20, 20))
    return glow(im, lambda g, c: g.rectangle((300, 1040, 780, 1240), outline=c, width=8), (40, 255, 190), 20)

def classroom():
    im = Image.new("RGB", (W, H), (250, 236, 200)); d = ImageDraw.Draw(im)
    d.rectangle((0, 1300, W, 1500), fill=(190, 140, 90))  # wood wainscot
    for x in range(0, W, 120): d.line((x, 1300, x, 1500), fill=(160, 115, 70), width=4)
    d.rectangle((0, 1500, W, H), fill=(205, 160, 110))
    for y in range(1500, H, 70): d.line((0, y, W, y), fill=(180, 135, 90), width=3)
    d.rectangle((110, 330, W - 110, 900), fill=(40, 85, 65)); d.rectangle((110, 330, W - 110, 900), outline=(140, 95, 50), width=20)
    d.text((170, 380), "ABC  •  Grammar 101", font=F(54), fill=(235, 240, 235))
    d.line((170, 460, 760, 460), fill=(235, 240, 235), width=4)
    for i in range(3): d.line((170, 540 + i * 80, 500 + i * 120, 540 + i * 80), fill=(200, 215, 205), width=6)
    d.rectangle((110, 900, W - 110, 925), fill=(140, 95, 50))
    # US flag on pole
    fx, fy = 820, 980
    d.line((fx, fy, fx, 1300), fill=(160, 160, 160), width=8)
    for i in range(7): d.rectangle((fx, fy + i * 26, fx + 200, fy + i * 26 + 13), fill=(196, 34, 52)); d.rectangle((fx, fy + i * 26 + 13, fx + 200, fy + i * 26 + 26), fill="white")
    d.rectangle((fx, fy, fx + 85, fy + 91), fill=(30, 45, 110))
    for i in range(12): d.text((fx + 6 + (i % 4) * 20, fy + 4 + (i // 4) * 28), "★", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16), fill="white")
    d.ellipse((150, 970, 330, 1150), fill="white", outline=(60, 60, 60), width=10)  # clock
    d.line((240, 1060, 240, 1000), fill=(30, 30, 30), width=8); d.line((240, 1060, 285, 1075), fill=(30, 30, 30), width=8)
    d.rectangle((40, 1340, 180, 1500), fill=(240, 180, 40))  # yellow lockers hint
    return im

def suburb():
    r = random.Random(5); im = Image.new("RGB", (W, H), (135, 200, 245)); d = ImageDraw.Draw(im)
    for y in range(0, 1200): k = y / 1200; d.line((0, y, W, y), fill=(int(110 + 90 * k), int(180 + 50 * k), 245))
    d.ellipse((780, 220, 960, 400), fill=(255, 225, 90))
    for cx, cy in ((200, 330), (520, 260)):
        for dx, dy, rr in ((0, 0, 60), (60, -20, 70), (120, 0, 55)): d.ellipse((cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr), fill="white")
    for hx, col in ((-60, (230, 120, 110)), (370, (120, 170, 220)), (780, (250, 220, 140))):
        d.rectangle((hx, 980, hx + 360, 1300), fill=col); d.polygon([(hx - 30, 990), (hx + 180, 800), (hx + 390, 990)], fill=(90, 60, 60))
        d.rectangle((hx + 140, 1150, hx + 220, 1300), fill=(120, 70, 50))
        for wx in (hx + 40, hx + 260): d.rectangle((wx, 1040, wx + 70, 1110), fill=(220, 240, 255), outline="white", width=6)
    d.line((560, 960, 560, 1300), fill=(200, 200, 200), width=6)
    for i in range(5): d.rectangle((560, 960 + i * 16, 680, 968 + i * 16), fill=(196, 34, 52))
    d.rectangle((560, 960, 610, 1000), fill=(30, 45, 110))
    d.rectangle((0, 1300, W, 1500), fill=(110, 190, 90))
    for x in range(0, W, 50):  # white picket fence
        d.polygon([(x + 8, 1330), (x + 24, 1300), (x + 40, 1330), (x + 40, 1470), (x + 8, 1470)], fill="white")
    d.rectangle((0, 1360, W, 1380), fill="white"); d.rectangle((0, 1430, W, 1450), fill="white")
    d.rectangle((0, 1500, W, H), fill=(200, 200, 205))
    for x in range(0, W, 180): d.line((x, 1500, x - 60, H), fill=(170, 170, 175), width=4)
    return im

SCENES = {"diner": diner, "times_square": times_square, "classroom": classroom, "suburb": suburb}

def vgrad(d, x0, y0, x1, y1, c0, c1):
    for y in range(y0, y1):
        k = (y - y0) / max(1, y1 - y0 - 1); d.line((x0, y, x1, y), fill=tuple(int(a + (b - a) * k) for a, b in zip(c0, c1)))

def diner_counter():
    """50s diner interior: chrome counter + red stools, pie case, jukebox, neon EAT."""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    vgrad(d, 0, 0, W, 1250, (255, 214, 220), (250, 170, 185))
    for y in range(240, 1250, 60):  # pastel wall tiles
        for x in range((y // 60 % 2) * 30, W, 60): d.rectangle((x, y, x + 56, y + 56), outline=(255, 235, 238), width=3)
    d.rounded_rectangle((90, 240, 990, 330), 20, fill=(30, 160, 170)); d.text((W / 2 - 250, 250), "AMERICAN DINER", font=F(64), fill=(255, 250, 230))
    # menu boards
    for x in (90, 560):
        d.rounded_rectangle((x, 380, x + 430, 640), 16, fill=(35, 35, 40), outline=(200, 200, 205), width=8)
        for i, t in enumerate((["BURGER  $5", "FRIES   $2", "SHAKE   $3"] if x == 90 else ["PANCAKES $4", "COFFEE  $1", "APPLE PIE $3"])):
            d.text((x + 30, 410 + i * 70), t, font=F(42), fill=(255, 230, 140))
    # jukebox
    jx = 820; d.rounded_rectangle((jx, 820, jx + 200, 1250), 90, fill=(200, 60, 40)); d.rounded_rectangle((jx + 25, 860, jx + 175, 1010), 70, fill=(255, 200, 80))
    for i in range(5): d.line((jx + 40, 1040 + i * 30, jx + 160, 1040 + i * 30), fill=(255, 230, 170), width=8)
    # pie case on counter
    d.rectangle((90, 1050, 360, 1180), fill=(220, 240, 250), outline=(200, 200, 205), width=6)
    for cx in (150, 300): d.chord((cx - 45, 1110, cx + 45, 1190), 180, 360, fill=(220, 140, 60))
    # counter
    d.rectangle((0, 1180, W, 1240), fill=(235, 238, 242)); d.rectangle((0, 1240, W, 1380), fill=(30, 160, 170))
    for x in range(0, W, 40): d.line((x, 1240, x, 1380), fill=(25, 140, 150), width=3)
    d.rectangle((0, 1380, W, 1400), fill=(200, 205, 210))
    for sx in (130, 540, 950):  # stools
        d.rectangle((sx - 10, 1400, sx + 10, 1500), fill=(190, 195, 200)); d.ellipse((sx - 70, 1370, sx + 70, 1420), fill=(220, 40, 55))
    checker(d, 1500, (220, 40, 55), (245, 245, 240)); d.rectangle((0, 1495, W, 1505), fill=(200, 205, 210))
    return glow(im, lambda g, c: (g.rounded_rectangle((410, 680, 670, 800), 24, outline=c, width=10), g.text((455, 692), "EAT", font=F(90), fill=c)), (255, 60, 90))

def hollywood():
    """LA sunset: palms, hills with HOLLYWOOD sign, boulevard."""
    r = random.Random(11); im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    vgrad(d, 0, 0, W, 600, (255, 120, 90), (255, 210, 120)); d.ellipse((620, 250, 860, 490), fill=(255, 240, 180))
    vgrad(d, 0, 0, W, 300, (110, 70, 160), (255, 120, 90))
    d.polygon([(0, 560), (200, 430), (420, 500), (650, 400), (880, 470), (W, 420), (W, 1200), (0, 1200)], fill=(160, 90, 110))
    f = F(66); x = 190
    for ch in "HOLLYWOOD": d.text((x, 450 - (x - 190) * 0.05), ch, font=f, fill="white"); x += 76
    d.polygon([(0, 700), (300, 620), (600, 680), (W, 600), (W, 1260), (0, 1260)], fill=(120, 60, 90))
    for px, ph in ((90, 640), (980, 700), (760, 520)):  # palms
        top = 1300 - ph; d.line((px, 1300, px + 20, top), fill=(70, 40, 60), width=18)
        for a in range(0, 360, 45):
            import math
            ex, ey = px + 20 + math.cos(math.radians(a)) * 150, top + math.sin(math.radians(a)) * 70 + 40
            d.line((px + 20, top, (px + 20 + ex) / 2, top - 30 if math.sin(math.radians(a)) < 0 else top + 10), fill=(50, 90, 70), width=20)
            d.line(((px + 20 + ex) / 2, top - 30 if math.sin(math.radians(a)) < 0 else top + 10, ex, ey), fill=(50, 90, 70), width=16)
    d.rectangle((0, 1260, W, 1500), fill=(235, 200, 160))  # sidewalk
    for x in range(0, W, 135): d.line((x, 1260, x, 1500), fill=(215, 175, 135), width=4)
    for x in range(40, W, 270):  # walk of fame stars
        d.rectangle((x, 1330, x + 150, 1440), fill=(70, 60, 70)); d.text((x + 38, 1335), "★", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 80), fill=(250, 180, 190))
    d.rectangle((0, 1500, W, H), fill=(60, 60, 70)); d.rectangle((0, 1495, W, 1510), fill=(200, 190, 180))
    for x in range(0, W, 200): d.rectangle((x, 1700, x + 110, 1716), fill=(250, 210, 60))
    return im

def brooklyn():
    """NYC brownstones: stoop, fire escapes, street lamp, yellow cab."""
    r = random.Random(4); im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    vgrad(d, 0, 0, W, 400, (150, 200, 240), (220, 235, 245))
    for bx, col in ((-40, (150, 80, 60)), (360, (175, 100, 70)), (760, (140, 75, 65))):
        d.rectangle((bx, 120, bx + 400, 1500), fill=col); d.rectangle((bx, 110, bx + 400, 150), fill=(90, 50, 40))
        for ry in (220, 480, 740, 1000):
            for wx in (bx + 50, bx + 170, bx + 290):
                d.rectangle((wx, ry, wx + 80, ry + 150), fill=(60, 80, 100)); d.rectangle((wx - 8, ry - 14, wx + 88, ry), fill=(230, 220, 200))
                d.rectangle((wx + 6, ry + 6, wx + 74, ry + 70), fill=(250, 220, 140) if r.random() < .4 else (90, 115, 140))
        for ry in (380, 640, 900):  # fire escape
            d.rectangle((bx + 30, ry, bx + 370, ry + 10), fill=(30, 30, 35))
            for x in range(bx + 30, bx + 370, 24): d.line((x, ry - 60, x, ry), fill=(30, 30, 35), width=3)
            d.line((bx + 30, ry - 60, bx + 370, ry - 60), fill=(30, 30, 35), width=5)
    for s in range(6):  # stoop
        d.rectangle((420 - s * 18, 1260 + s * 40, 660 + s * 18, 1300 + s * 40), fill=(120, 100, 90), outline=(95, 80, 70), width=3)
    d.rectangle((470, 1130, 610, 1260), fill=(60, 35, 30))
    d.line((980, 900, 980, 1500), fill=(35, 40, 45), width=14); d.ellipse((945, 870, 1015, 940), fill=(255, 230, 150))
    d.rectangle((0, 1500, W, 1580), fill=(190, 190, 195)); d.rectangle((0, 1580, W, H), fill=(60, 60, 68))
    d.rounded_rectangle((640, 1640, 1080, 1780), 30, fill=(250, 200, 30)); d.rectangle((740, 1580, 960, 1650), fill=(250, 200, 30))
    for wx in (720, 1000): d.ellipse((wx - 45, 1740, wx + 45, 1830), fill=(25, 25, 25))
    d.text((800, 1665), "TAXI", font=F(44), fill=(20, 20, 20))
    return im

def coffee_shop():
    """Cozy American coffee shop: brick wall, chalk menu, window to street, plants, pendant lamps."""
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 1500), fill=(170, 85, 60))
    for j, y in enumerate(range(0, 1500, 50)):
        for x in range(-((j % 2) * 60), W, 120): d.rectangle((x + 3, y + 3, x + 117, y + 47), fill=(185, 95, 68))
    d.rounded_rectangle((80, 300, 600, 600), 20, fill=(30, 35, 32), outline=(120, 80, 50), width=16)
    d.text((140, 330), "COFFEE", font=F(80), fill=(255, 250, 240))
    for i, t in enumerate(["Latte ...... $4", "Donut ...... $2"]): d.text((130, 440 + i * 70), t, font=F(44), fill=(240, 220, 160))
    d.rectangle((660, 300, 1000, 1000), fill=(170, 215, 240)); vgrad(d, 660, 300, 1000, 1000, (170, 215, 240), (230, 240, 245))
    skyline(d, random.Random(9), 660, 1000, 1000, 200, 500, (120, 140, 170), (230, 240, 250))
    d.rectangle((660, 300, 1000, 1000), outline=(60, 45, 35), width=18); d.line((830, 300, 830, 1000), fill=(60, 45, 35), width=10)
    for lx in (240, 540, 840):  # pendant lamps
        d.line((lx, 0, lx, 170), fill=(30, 30, 30), width=4); d.chord((lx - 60, 140, lx + 60, 260), 180, 360, fill=(40, 40, 45)); d.ellipse((lx - 18, 182, lx + 18, 218), fill=(255, 230, 150))
    for px in (90, 990):  # plants
        d.rectangle((px - 50, 1300, px + 50, 1500), fill=(230, 230, 225))
        for a in range(-60, 70, 25): d.ellipse((px + a - 40, 1150 - abs(a), px + a + 40, 1320 - abs(a)), fill=(60, 140, 80))
    d.rectangle((0, 1150, W, 1170), fill=(110, 70, 45))
    d.rectangle((0, 1500, W, H), fill=(140, 95, 65))
    for y in range(1500, H, 60): d.line((0, y, W, y), fill=(120, 80, 55), width=3)
    return im

SCENES.update({"diner_counter": diner_counter, "hollywood": hollywood, "brooklyn": brooklyn, "coffee_shop": coffee_shop})

def hollywood_deluxe():
    """Richer LA sunset: glowing sky, layered hills, HOLLYWOOD sign on poles, curved palms,
    distant skyline, pink clouds, birds, vintage lamps, Walk of Fame stars, red convertible. Drawn 2x then downscaled."""
    import math
    S = 2; r = random.Random(21)
    im = Image.new("RGB", (W * S, H * S)); d = ImageDraw.Draw(im)
    def Q(*v): return [x * S for x in v]
    def grad(y0, y1, stops):
        for y in range(y0 * S, y1 * S):
            k = (y / S - y0) / (y1 - y0); i = min(int(k * (len(stops) - 1)), len(stops) - 2); f = k * (len(stops) - 1) - i
            d.line((0, y, W * S, y), fill=tuple(int(a + (b - a) * f) for a, b in zip(stops[i], stops[i + 1])))
    grad(0, 760, [(58, 40, 120), (150, 60, 140), (240, 95, 110), (255, 150, 90), (255, 205, 120)])
    # sun with halo
    sx, sy = 700, 330
    halo = Image.new("L", im.size, 0); hd = ImageDraw.Draw(halo); hd.ellipse(Q(sx - 330, sy - 330, sx + 330, sy + 330), fill=170)
    im = Image.composite(Image.new("RGB", im.size, (255, 225, 150)), im, halo.filter(ImageFilter.GaussianBlur(120 * S))); d = ImageDraw.Draw(im)
    d.ellipse(Q(sx - 130, sy - 130, sx + 130, sy + 130), fill=(255, 238, 185))
    # pink clouds
    for cx, cy, sc in ((150, 150, .7), (860, 120, .6), (480, 190, .45)):
        for dx, dy, rr in ((0, 0, 70), (70, -25, 80), (150, 0, 65), (75, 20, 70)):
            d.ellipse(Q(cx + (dx - rr) * sc, cy + (dy - rr * .55) * sc, cx + (dx + rr) * sc, cy + (dy + rr * .55) * sc), fill=(255, 170, 170))
        d.ellipse(Q(cx - 20 * sc, cy + 5 * sc, cx + 220 * sc, cy + 45 * sc), fill=(235, 130, 150))
    # birds
    for bx, by in ((330, 210), (370, 230), (300, 240), (900, 200), (940, 215)):
        d.arc(Q(bx - 16, by - 8, bx, by + 8), 200, 340, fill=(80, 40, 80), width=3 * S); d.arc(Q(bx, by - 8, bx + 16, by + 8), 200, 340, fill=(80, 40, 80), width=3 * S)
    # far hills (hazy) with HOLLYWOOD sign
    d.polygon(Q(0, 360, 160, 290, 330, 320, 520, 230, 720, 290, 900, 250, W, 290, W, 900, 0, 900), fill=(190, 110, 140))
    f = ImageFont.truetype(BF, 64 * S); x = 170
    for i, ch in enumerate("HOLLYWOOD"):
        y = 262 - 18 * math.sin(i / 8 * math.pi)
        d.line(Q(x + 22, y + 60, x + 22, y + 92), fill=(110, 60, 90), width=3 * S)
        d.text(Q(x + 4, y + 4), ch, font=f, fill=(120, 60, 90)); d.text(Q(x, y), ch, font=f, fill=(255, 250, 245)); x += 80
    d.polygon(Q(0, 520, 220, 450, 470, 500, 700, 430, 900, 480, W, 440, W, 1000, 0, 1000), fill=(150, 75, 115))
    # distant LA skyline
    x = 560
    for bw, bh in ((40, 120), (55, 190), (35, 150), (60, 240), (45, 170), (50, 130), (30, 90)):
        d.rectangle(Q(x, 860 - bh, x + bw, 860), fill=(120, 60, 100))
        for wy in range(860 - bh + 12, 850, 22):
            if r.random() < .5: d.rectangle(Q(x + 10, wy, x + 16, wy + 8), fill=(255, 210, 140))
        x += bw + 6
    d.polygon(Q(0, 880, 300, 820, 640, 870, W, 800, W, 1300, 0, 1300), fill=(105, 50, 90))
    # curved palms
    def palm(bx, base, h, lean, sc=1.0):
        pts = [(bx + lean * (t / 40) ** 2, base - h * t / 40) for t in range(41)]
        for i, (px, py) in enumerate(pts):
            w = (26 - i * .3) * sc; d.ellipse(Q(px - w, py - 14, px + w, py + 14), fill=(95, 55, 60) if i % 3 == 0 else (120, 75, 72))
        tx, ty = pts[-1]
        for a in range(0, 360, 36):
            ang = math.radians(a); L = 190 * sc; pl = []
            for t in range(11):
                u = t / 10; pl.append((tx + math.cos(ang) * L * u, ty + math.sin(ang) * L * u * .45 + 90 * sc * u * u - 25 * sc * u))
            d.line([c * S for p in pl for c in p], fill=(40, 95, 70), width=int(9 * sc * S), joint="curve")
            for t in range(2, 10):
                px, py = pl[t]; nx, ny = pl[t + 1]; dx, dy = nx - px, ny - py; n = math.hypot(dx, dy) or 1
                ll = 42 * sc * (1 - t / 12)
                for sgn in (1, -1): d.line(Q(px, py, px - dy / n * ll * sgn + dx / n * 15, py + dx / n * ll * sgn + 18 * sc), fill=(55, 125, 85), width=int(6 * sc * S))
        d.ellipse(Q(tx - 22 * sc, ty - 8, tx + 22 * sc, ty + 30 * sc), fill=(70, 45, 40))
    palm(990, 1300, 880, 80, .8); palm(110, 1300, 820, -100, .8)
    # sidewalk with Walk of Fame
    d.rectangle(Q(0, 1250, W, 1500), fill=(225, 190, 165))
    for x in range(-60, W + 60, 180):
        d.rectangle(Q(x + 8, 1300, x + 172, 1460), fill=(60, 45, 60), outline=(200, 160, 90), width=4 * S)
        cx, cy = x + 90, 1380; pts = []
        for k in range(10):
            rr = 52 if k % 2 == 0 else 22; a = math.radians(-90 + k * 36); pts += [cx + rr * math.cos(a), cy + rr * math.sin(a)]
        d.polygon(Q(*pts), fill=(250, 165, 185), outline=(220, 180, 90))
    d.rectangle(Q(0, 1240, W, 1262), fill=(240, 215, 195))
    # vintage lamps
    for lx in (200, 880):
        d.rectangle(Q(lx - 7, 980, lx + 7, 1300), fill=(40, 40, 50)); d.rectangle(Q(lx - 20, 1280, lx + 20, 1300), fill=(40, 40, 50))
        d.ellipse(Q(lx - 30, 930, lx + 30, 990), fill=(255, 235, 170), outline=(40, 40, 50), width=4 * S)
    lamp = Image.new("L", im.size, 0); ld = ImageDraw.Draw(lamp)
    for lx in (200, 880): ld.ellipse(Q(lx - 80, 880, lx + 80, 1040), fill=140)
    im = Image.composite(Image.new("RGB", im.size, (255, 225, 160)), im, lamp.filter(ImageFilter.GaussianBlur(30 * S))); d = ImageDraw.Draw(im)
    # road + red convertible
    d.rectangle(Q(0, 1500, W, H), fill=(58, 55, 70)); d.rectangle(Q(0, 1492, W, 1512), fill=(240, 215, 195))
    for x in range(0, W, 220): d.rounded_rectangle(Q(x, 1840, x + 120, 1856), 6 * S, fill=(250, 215, 80))
    cx = 560
    d.rounded_rectangle(Q(cx, 1730, cx + 520, 1820), 40 * S, fill=(215, 35, 50)); d.polygon(Q(cx + 120, 1735, cx + 200, 1680, cx + 330, 1680, cx + 380, 1735), fill=(215, 35, 50))
    d.polygon(Q(cx + 300, 1690, cx + 330, 1640, cx + 345, 1640, cx + 330, 1690), fill=(190, 225, 245))
    d.ellipse(Q(cx + 500, 1745, cx + 530, 1775), fill=(255, 220, 120))
    d.rectangle(Q(cx + 10, 1760, cx + 510, 1772), fill=(240, 240, 245))
    for wx in (cx + 110, cx + 410): d.ellipse(Q(wx - 50, 1780, wx + 50, 1880), fill=(25, 25, 30)); d.ellipse(Q(wx - 30, 1800, wx + 30, 1860), fill=(240, 240, 240)); d.ellipse(Q(wx - 16, 1814, wx + 16, 1846), fill=(170, 170, 180))
    im = im.resize((W, H), Image.LANCZOS)
    # warm vignette
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
    return Image.composite(im, Image.new("RGB", (W, H), (60, 20, 50)), v.filter(ImageFilter.GaussianBlur(160)).point(lambda p: 150 + p * 105 // 255))

SCENES["hollywood_deluxe"] = hollywood_deluxe
