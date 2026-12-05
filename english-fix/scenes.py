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
