"""Christmas Coloring Pages: 15 festive mandalas plus 15 big, simple Christmas pictures for kids.

Reuses the ring engine from mandala_pdf.py with Christmas motifs (trees, stars, ornaments, holly).
Usage: python3 xmas_coloring_pdf.py <output_dir>
"""
import math
import random
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.pagesizes import A4, letter
from reportlab.pdfgen import canvas

import mandala_pdf as M

LW = 3.0


def star_path(c, x, y, r, inner=0.45, pts=5):
    p = c.beginPath()
    for k in range(pts * 2):
        a = math.pi / 2 + k * math.pi / pts
        rr = r if k % 2 == 0 else r * inner
        (p.moveTo if k == 0 else p.lineTo)(x + rr * math.cos(a), y + rr * math.sin(a))
    p.close()
    return p


def xmotif(c, kind, r0, r1, n):
    w = r0 * math.sin(math.pi / n)
    h = r1 - r0
    if kind == "tree":
        for k in range(3):
            y0 = r0 + h * k * 0.25
            ww = w * (1 - k * 0.25)
            p = c.beginPath()
            p.moveTo(-ww, y0)
            p.lineTo(0, y0 + h * 0.45)
            p.lineTo(ww, y0)
            p.close()
            c.drawPath(p, stroke=1, fill=0)
    elif kind == "star":
        c.drawPath(star_path(c, 0, r0 + h / 2, min(w, h / 2) * 0.95), stroke=1, fill=0)
    elif kind == "ornament":
        rr = min(w, h * 0.4) * 0.9
        c.circle(0, r0 + rr, rr, stroke=1, fill=0)
        c.rect(-rr * 0.25, r0 + 2 * rr, rr * 0.5, rr * 0.3, stroke=1, fill=0)
        c.line(-rr, r0 + rr, rr, r0 + rr)
    elif kind == "holly":
        for s in (-1, 1):
            p = c.beginPath()
            p.moveTo(0, r0 + h * 0.2)
            p.curveTo(s * w * 0.9, r0 + h * 0.3, s * w * 0.9, r0 + h * 0.8, 0, r1)
            c.drawPath(p, stroke=1, fill=0)
        c.circle(0, r0 + h * 0.15, h * 0.1, stroke=1, fill=0)
    else:
        M.motif(c, kind, r0, r1, n, False)


def xmandala(c, cx, cy, R, seed):
    rng = random.Random(seed)
    n0 = rng.choice([6, 8])
    rings = rng.choice([4, 5, 6])
    radii = [R * 0.14]
    for _k in range(rings):
        radii.append(radii[-1] + (R - R * 0.14) / rings)
    c.saveState()
    c.translate(cx, cy)
    c.setLineJoin(1)
    c.setLineWidth(1.8)
    c.setStrokeColor(black)
    kinds = ["tree", "star", "ornament", "holly", "petal", "scallop", "spike"]
    prev = None
    for i in range(len(radii) - 1, 0, -1):
        r0, r1 = radii[i - 1], radii[i]
        n = n0 * (1 if r0 < R * 0.4 else 2)
        kind = rng.choice([k for k in kinds if k != prev])
        prev = kind
        for _k in range(n):
            xmotif(c, kind, r0 + 2, r1 - 2, n)
            c.rotate(360 / n)
        c.circle(0, 0, r0, stroke=1, fill=0)
    c.drawPath(star_path(c, 0, 0, radii[0] * 0.8), stroke=1, fill=0)
    c.restoreState()


# ---------------- simple pictures (big shapes for kids)
def tree(c, W, H):
    cx, base = W / 2, H * 0.2
    for k, (wid, y0) in enumerate(((0.4, 0.28), (0.32, 0.42), (0.24, 0.55))):
        p = c.beginPath()
        p.moveTo(cx - W * wid, H * y0)
        p.lineTo(cx, H * (y0 + 0.2))
        p.lineTo(cx + W * wid, H * y0)
        p.close()
        c.drawPath(p, stroke=1, fill=0)
    c.rect(cx - W * 0.05, base, W * 0.1, H * 0.08, stroke=1, fill=0)
    c.drawPath(star_path(c, cx, H * 0.77, W * 0.06), stroke=1, fill=0)
    for (fx, fy) in ((0.42, 0.33), (0.6, 0.36), (0.5, 0.47), (0.38, 0.49), (0.62, 0.5), (0.47, 0.6), (0.55, 0.62)):
        c.circle(W * fx, H * fy, W * 0.025, stroke=1, fill=0)


def snowman(c, W, H):
    cx = W / 2
    for r, y in ((0.2, 0.3), (0.15, 0.53), (0.11, 0.7)):
        c.circle(cx, H * y, W * r, stroke=1, fill=0)
    c.rect(cx - W * 0.09, H * 0.78, W * 0.18, H * 0.02, stroke=1, fill=0)
    c.rect(cx - W * 0.06, H * 0.8, W * 0.12, H * 0.07, stroke=1, fill=0)
    for dx in (-0.04, 0.04):
        c.circle(cx + W * dx, H * 0.72, W * 0.012, stroke=1, fill=1)
    p = c.beginPath()
    p.moveTo(cx, H * 0.7)
    p.lineTo(cx + W * 0.1, H * 0.69)
    p.lineTo(cx, H * 0.68)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    for y in (0.5, 0.56, 0.62):
        c.circle(cx, H * y, W * 0.015, stroke=1, fill=0)
    c.line(cx - W * 0.14, H * 0.55, cx - W * 0.3, H * 0.65)
    c.line(cx + W * 0.14, H * 0.55, cx + W * 0.3, H * 0.65)


def stocking(c, W, H):
    p = c.beginPath()
    x0, x1 = W * 0.36, W * 0.6
    p.moveTo(x0, H * 0.72)
    p.lineTo(x0, H * 0.35)
    p.curveTo(x0, H * 0.22, W * 0.5, H * 0.2, W * 0.66, H * 0.24)
    p.curveTo(W * 0.74, H * 0.27, W * 0.72, H * 0.38, x1, H * 0.4)
    p.lineTo(x1, H * 0.72)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.roundRect(x0 - W * 0.03, H * 0.72, x1 - x0 + W * 0.06, H * 0.08, 12, stroke=1, fill=0)
    c.drawPath(star_path(c, W * 0.48, H * 0.52, W * 0.06), stroke=1, fill=0)


def gift(c, W, H):
    x, y, w, h = W * 0.25, H * 0.22, W * 0.5, H * 0.36
    c.rect(x, y, w, h, stroke=1, fill=0)
    c.rect(x - W * 0.03, y + h, w + W * 0.06, H * 0.08, stroke=1, fill=0)
    c.rect(W / 2 - W * 0.04, y, W * 0.08, h + H * 0.08, stroke=1, fill=0)
    for s in (-1, 1):
        p = c.beginPath()
        p.moveTo(W / 2, y + h + H * 0.08)
        p.curveTo(W / 2 + s * W * 0.2, y + h + H * 0.22, W / 2 + s * W * 0.05, y + h + H * 0.2, W / 2, y + h + H * 0.08)
        c.drawPath(p, stroke=1, fill=0)


def candy_cane(c, W, H):
    c.saveState()
    c.setLineWidth(W * 0.09)
    c.setLineCap(1)
    p = c.beginPath()
    p.moveTo(W * 0.55, H * 0.18)
    p.lineTo(W * 0.55, H * 0.62)
    p.arc(W * 0.35, H * 0.52, W * 0.55, H * 0.72, 0, 180)
    c.drawPath(p, stroke=1, fill=0)
    c.setStrokeColor(white)
    c.setLineWidth(W * 0.09 - 2 * LW)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()
    for k in range(6):
        y = H * (0.22 + k * 0.07)
        c.line(W * 0.505, y, W * 0.595, y + H * 0.03)


def bell(c, W, H):
    p = c.beginPath()
    p.moveTo(W * 0.3, H * 0.3)
    p.curveTo(W * 0.36, H * 0.38, W * 0.34, H * 0.68, W * 0.5, H * 0.7)
    p.curveTo(W * 0.66, H * 0.68, W * 0.64, H * 0.38, W * 0.7, H * 0.3)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.circle(W * 0.5, H * 0.27, W * 0.04, stroke=1, fill=0)
    c.circle(W * 0.5, H * 0.73, W * 0.03, stroke=1, fill=0)
    for s in (-1, 1):
        p = c.beginPath()
        p.moveTo(W * 0.5, H * 0.75)
        p.curveTo(W * (0.5 + s * 0.15), H * 0.85, W * (0.5 + s * 0.2), H * 0.76, W * 0.5, H * 0.75)
        c.drawPath(p, stroke=1, fill=0)


def gingerbread(c, W, H):
    cx = W / 2
    c.circle(cx, H * 0.68, W * 0.11, stroke=1, fill=0)
    p = c.beginPath()
    p.roundRect(cx - W * 0.13, H * 0.3, W * 0.26, H * 0.3, 30)
    c.drawPath(p, stroke=1, fill=0)
    for s in (-1, 1):
        c.roundRect(cx + s * W * 0.13 - (W * 0.14 if s < 0 else 0), H * 0.52, W * 0.14, H * 0.06, 14, stroke=1, fill=0)
        c.roundRect(cx + s * W * 0.06 - W * 0.05, H * 0.17, W * 0.1, H * 0.15, 14, stroke=1, fill=0)
    for y in (0.5, 0.43, 0.36):
        c.circle(cx, H * y, W * 0.015, stroke=1, fill=0)
    for dx in (-0.04, 0.04):
        c.circle(cx + W * dx, H * 0.7, W * 0.012, stroke=1, fill=1)
    p = c.beginPath()
    p.arc(cx - W * 0.05, H * 0.62, cx + W * 0.05, H * 0.68, 200, 140)
    c.drawPath(p, stroke=1, fill=0)


def ornament(c, W, H):
    c.circle(W / 2, H * 0.45, W * 0.27, stroke=1, fill=0)
    c.rect(W / 2 - W * 0.06, H * 0.45 + W * 0.26, W * 0.12, H * 0.05, stroke=1, fill=0)
    p = c.beginPath()
    p.arc(W / 2 - W * 0.03, H * 0.45 + W * 0.26 + H * 0.05, W / 2 + W * 0.03, H * 0.45 + W * 0.26 + H * 0.09, 0, 180)
    c.drawPath(p, stroke=1, fill=0)
    for dy in (-0.1, 0, 0.1):
        y = H * 0.45 + W * dy * 1.6
        half = math.sqrt(max(0, (W * 0.27) ** 2 - (y - H * 0.45) ** 2))
        c.line(W / 2 - half, y, W / 2 + half, y)
    for k in range(5):
        c.drawPath(star_path(c, W * (0.32 + k * 0.09), H * 0.45 + W * 0.08, W * 0.025), stroke=1, fill=0)


def big_star(c, W, H):
    c.drawPath(star_path(c, W / 2, H * 0.47, W * 0.34), stroke=1, fill=0)
    c.drawPath(star_path(c, W / 2, H * 0.47, W * 0.18), stroke=1, fill=0)
    for (fx, fy) in ((0.15, 0.8), (0.85, 0.78), (0.2, 0.2), (0.8, 0.22)):
        c.drawPath(star_path(c, W * fx, H * fy, W * 0.05), stroke=1, fill=0)


def wreath(c, W, H):
    cx, cy = W / 2, H * 0.48
    c.circle(cx, cy, W * 0.3, stroke=1, fill=0)
    c.circle(cx, cy, W * 0.16, stroke=1, fill=0)
    for k in range(12):
        a = k * math.pi / 6
        x, y = cx + W * 0.23 * math.cos(a), cy + W * 0.23 * math.sin(a)
        c.circle(x, y, W * 0.035, stroke=1, fill=0)
    gift_bow = c.beginPath()
    for s in (-1, 1):
        gift_bow.moveTo(cx, cy - W * 0.3)
        gift_bow.curveTo(cx + s * W * 0.14, cy - W * 0.22, cx + s * W * 0.14, cy - W * 0.4, cx, cy - W * 0.3)
    c.drawPath(gift_bow, stroke=1, fill=0)


def mitten(c, W, H):
    p = c.beginPath()
    p.moveTo(W * 0.35, H * 0.25)
    p.lineTo(W * 0.35, H * 0.6)
    p.curveTo(W * 0.35, H * 0.8, W * 0.65, H * 0.8, W * 0.65, H * 0.6)
    p.lineTo(W * 0.65, H * 0.25)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    p = c.beginPath()
    p.moveTo(W * 0.35, H * 0.45)
    p.curveTo(W * 0.22, H * 0.48, W * 0.22, H * 0.6, W * 0.35, H * 0.58)
    c.drawPath(p, stroke=1, fill=0)
    c.rect(W * 0.33, H * 0.18, W * 0.34, H * 0.07, stroke=1, fill=0)
    for k in range(3):
        c.drawPath(star_path(c, W * (0.43 + k * 0.07), H * 0.45, W * 0.025, pts=6), stroke=1, fill=0)


def house(c, W, H):
    c.rect(W * 0.25, H * 0.2, W * 0.5, H * 0.32, stroke=1, fill=0)
    p = c.beginPath()
    p.moveTo(W * 0.2, H * 0.52)
    p.lineTo(W * 0.5, H * 0.75)
    p.lineTo(W * 0.8, H * 0.52)
    p.close()
    c.drawPath(p, stroke=1, fill=0)
    c.rect(W * 0.45, H * 0.2, W * 0.1, H * 0.16, stroke=1, fill=0)
    for x in (0.3, 0.6):
        c.rect(W * x, H * 0.38, W * 0.1, H * 0.08, stroke=1, fill=0)
    c.rect(W * 0.62, H * 0.62, W * 0.06, H * 0.1, stroke=1, fill=0)
    for k in range(10):
        c.circle(W * (0.1 + (k * 0.087) % 0.8), H * (0.82 + (k % 3) * 0.04), W * 0.012, stroke=1, fill=0)


def reindeer(c, W, H):
    cx, cy = W / 2, H * 0.45
    c.ellipse(cx - W * 0.16, cy - W * 0.22, cx + W * 0.16, cy + W * 0.18, stroke=1, fill=0)
    c.circle(cx, cy - W * 0.18, W * 0.05, stroke=1, fill=0)
    for s in (-1, 1):
        c.circle(cx + s * W * 0.06, cy + W * 0.02, W * 0.015, stroke=1, fill=1)
        c.ellipse(cx + s * W * 0.2 - W * 0.06, cy + W * 0.1, cx + s * W * 0.2 + W * 0.06, cy + W * 0.16, stroke=1, fill=0)
        p = c.beginPath()
        p.moveTo(cx + s * W * 0.08, cy + W * 0.17)
        p.lineTo(cx + s * W * 0.15, cy + W * 0.38)
        p.moveTo(cx + s * W * 0.12, cy + W * 0.28)
        p.lineTo(cx + s * W * 0.24, cy + W * 0.32)
        p.moveTo(cx + s * W * 0.14, cy + W * 0.35)
        p.lineTo(cx + s * W * 0.08, cy + W * 0.44)
        c.drawPath(p, stroke=1, fill=0)


def snowflake(c, W, H):
    cx, cy, r = W / 2, H * 0.47, W * 0.33
    for k in range(6):
        a = k * math.pi / 3
        ex, ey = cx + r * math.cos(a), cy + r * math.sin(a)
        c.line(cx, cy, ex, ey)
        for f in (0.45, 0.72):
            bx, by = cx + r * f * math.cos(a), cy + r * f * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.pi / 4
                c.line(bx, by, bx + r * 0.22 * math.cos(b), by + r * 0.22 * math.sin(b))
    c.circle(cx, cy, r * 0.15, stroke=1, fill=0)


def candle(c, W, H):
    for k, x in enumerate((0.3, 0.5, 0.7)):
        h = H * (0.3 if k != 1 else 0.38)
        c.rect(W * x - W * 0.05, H * 0.2, W * 0.1, h, stroke=1, fill=0)
        p = c.beginPath()
        p.moveTo(W * x, H * 0.2 + h + H * 0.1)
        p.curveTo(W * x - W * 0.04, H * 0.2 + h + H * 0.05, W * x - W * 0.02, H * 0.2 + h, W * x, H * 0.2 + h)
        p.curveTo(W * x + W * 0.02, H * 0.2 + h, W * x + W * 0.04, H * 0.2 + h + H * 0.05, W * x, H * 0.2 + h + H * 0.1)
        c.drawPath(p, stroke=1, fill=0)
    for k in range(5):
        c.ellipse(W * (0.15 + k * 0.15), H * 0.16, W * (0.27 + k * 0.15), H * 0.21, stroke=1, fill=0)


PICTURES = [("Christmas Tree", tree), ("Snowman", snowman), ("Christmas Stocking", stocking), ("Present", gift),
            ("Candy Cane", candy_cane), ("Jingle Bell", bell), ("Gingerbread Friend", gingerbread),
            ("Ornament", ornament), ("Christmas Star", big_star), ("Wreath", wreath), ("Cosy Mitten", mitten),
            ("Snowy House", house), ("Reindeer", reindeer), ("Snowflake", snowflake), ("Christmas Candles", candle)]


def build(out, size, suffix):
    W, H = size
    path = out / f"Christmas-Coloring-Pages-{suffix}.pdf"
    c = canvas.Canvas(str(path), pagesize=size)
    c.setTitle("Christmas Coloring Pages")
    c.setAuthor("Penny & Plan")
    # cover: a coloured festive mandala
    c.setFillColor(HexColor("#F5EDE3"))
    c.rect(0, 0, W, H, stroke=0, fill=1)
    M.mandala(c, W / 2, H * 0.4, W * 0.36, 131, ("Winter", 1, 6, 1.6), colored=True)
    c.setFillColor(HexColor("#A63A3A"))
    c.setFont("Serif", 40)
    c.drawCentredString(W / 2, H - 120, "Christmas")
    c.drawCentredString(W / 2, H - 168, "Coloring Pages")
    c.setFont("Body", 14)
    c.setFillColor(M.MUTED)
    c.drawCentredString(W / 2, H - 200, "15 festive mandalas + 15 big pictures for kids")
    c.setFont("Bold", 11)
    c.drawCentredString(W / 2, 40, "Penny & Plan")
    c.showPage()
    num = 0
    for k in range(15):
        num += 1
        xmandala(c, W / 2, H / 2 + 10, min(W, H) / 2 - 50, 500 + k)
        c.setFont("Body", 8)
        c.setFillColor(M.MUTED)
        c.drawCentredString(W / 2, 24, f"{num} · Christmas Mandala · penny-and-plan.pages.dev")
        c.showPage()
    for name, fn in PICTURES:
        num += 1
        c.setLineWidth(LW)
        c.setLineJoin(1)
        c.setStrokeColor(black)
        c.setFillColor(black)
        c.saveState()
        c.translate(W * 0.05, H * 0.05)
        c.scale(0.9, 0.9)
        fn(c, W, H)
        c.restoreState()
        c.setFont("Bold", 22)
        c.setFillColor(HexColor("#A63A3A"))
        c.drawCentredString(W / 2, H - 60, name)
        c.setFont("Body", 8)
        c.setFillColor(M.MUTED)
        c.drawCentredString(W / 2, 24, f"{num} · Christmas Coloring Pages · penny-and-plan.pages.dev")
        c.showPage()
    c.save()
    return path, num + 1


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print(*build(out, size, suffix))


if __name__ == "__main__":
    main()
