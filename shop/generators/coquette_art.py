"""Coquette Wall Art: 6 pink bow / cherry / heart prints, in the same 5 ratios as the boho set (reuses wallart.py).

Usage: python3 coquette_art.py <out_dir> [--preview]
"""
import math

from reportlab.lib.colors import HexColor, white

import aesthetic as A
import wallart as WA

CREAM = HexColor("#FBF3EE")
PINK = HexColor("#F4C7D2")
ROSE = HexColor("#E48AA2")
DEEP = HexColor("#C25C78")
RED = HexColor("#B8323F")
LEAF = HexColor("#7E9C73")
INK = HexColor("#5A3E44")


def caption(c, w, h, text, y=0.12, size=0.06):
    s = A.fit(text, "Script", w * size, w * 0.8)
    c.setFont("Script", s)
    c.setFillColor(INK)
    c.drawCentredString(w / 2, h * y, text)


def cherry(c, x, y, r):
    c.setFillColor(RED)
    c.circle(x, y, r, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFillAlpha(0.45)
    c.ellipse(x - r * 0.55, y + r * 0.1, x - r * 0.15, y + r * 0.55, stroke=0, fill=1)
    c.setFillAlpha(1)


def big_bow(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    A.bow(c, w / 2, h * 0.56, s * 0.3, ROSE)
    for (fx, fy, r) in ((0.22, 0.78, 0.025), (0.8, 0.72, 0.02), (0.75, 0.3, 0.018), (0.25, 0.32, 0.015)):
        A.sparkle(c, w * fx, h * fy, s * r * 1.6, DEEP)
    caption(c, w, h, "pretty little things")


def cherries(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    cx, cy = w / 2, h * 0.5
    r = s * 0.11
    c.setStrokeColor(LEAF)
    c.setLineWidth(s * 0.012)
    c.setLineCap(1)
    top = (cx + s * 0.02, cy + s * 0.32)
    for dx in (-0.14, 0.12):
        p = c.beginPath()
        p.moveTo(cx + s * dx, cy)
        p.curveTo(cx + s * dx * 0.6, cy + s * 0.15, top[0] - s * 0.02, top[1] - s * 0.12, *top)
        c.drawPath(p, stroke=1, fill=0)
    c.setFillColor(LEAF)
    p = c.beginPath()
    p.moveTo(*top)
    p.curveTo(top[0] + s * 0.06, top[1] + s * 0.08, top[0] + s * 0.18, top[1] + s * 0.04, top[0] + s * 0.2, top[1] - s * 0.02)
    p.curveTo(top[0] + s * 0.12, top[1] - s * 0.06, top[0] + s * 0.04, top[1] - s * 0.04, *top)
    c.drawPath(p, stroke=0, fill=1)
    cherry(c, cx - s * 0.14, cy - r * 0.6, r)
    cherry(c, cx + s * 0.12, cy - r * 0.9, r)
    A.bow(c, top[0] - s * 0.03, top[1] - s * 0.02, s * 0.08, ROSE)
    caption(c, w, h, "cherry on top")


def heart_pearls(c, w, h):
    WA.bg(c, w, h, PINK)
    x0, y0, s = WA.frame(w, h)
    A.heart(c, w / 2, h * 0.53, s * 0.32, white)
    A.heart(c, w / 2, h * 0.53, s * 0.27, ROSE)
    n = 26
    for k in range(n):
        t = k / n * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        c.setFillColor(white)
        c.circle(w / 2 + x * s * 0.024, h * 0.56 + y * s * 0.024, s * 0.016, stroke=0, fill=1)
    A.bow(c, w / 2, h * 0.53 + s * 0.24, s * 0.09, DEEP)
    caption(c, w, h, "you are so loved")


def gingham(c, w, h):
    WA.bg(c, w, h, white)
    step = w / 12
    c.setFillColor(PINK)
    c.setFillAlpha(0.55)
    for i in range(14):
        c.rect(i * step * 2 - step, 0, step, h, stroke=0, fill=1)
    for j in range(int(h / step) + 2):
        c.rect(0, j * step * 2 - step, w, step, stroke=0, fill=1)
    c.setFillAlpha(1)
    c.setFillColor(CREAM)
    c.circle(w / 2, h * 0.47, min(w, h) * 0.33, stroke=0, fill=1)
    A.bow(c, w / 2, h * 0.57, min(w, h) * 0.15, ROSE)
    c.setFillColor(INK)
    s = A.fit("soft girl era", "Script", w * 0.05, w * 0.5)
    c.setFont("Script", s)
    c.drawCentredString(w / 2, h * 0.31, "soft girl era")


def bow_trio(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    for k, col in enumerate((PINK, ROSE, RED)):
        A.bow(c, w / 2, h * (0.73 - k * 0.2), s * 0.14, col)
    caption(c, w, h, "tied with love", 0.1)


def bonjour(c, w, h):
    WA.bg(c, w, h, PINK)
    x0, y0, s = WA.frame(w, h)
    c.setFillColor(CREAM)
    c.roundRect(x0 + s * 0.05, h * 0.28, s * 0.9, h * 0.44, s * 0.06, stroke=0, fill=1)
    size = A.fit("bonjour", "Script", w * 0.18, s * 0.8)
    c.setFont("Script", size)
    c.setFillColor(DEEP)
    c.drawCentredString(w / 2, h * 0.47, "bonjour")
    c.setFont("Serif", w * 0.028)
    c.setFillColor(INK)
    c.drawCentredString(w / 2, h * 0.39, "M A  B E L L E")
    A.bow(c, w / 2, h * 0.68, s * 0.07, ROSE)
    for (fx, fy) in ((0.2, 0.82), (0.8, 0.84), (0.18, 0.18), (0.82, 0.2)):
        A.heart(c, w * fx, h * fy, s * 0.03, white)


DESIGNS = [("01-Pink-Bow", big_bow), ("02-Cherry-On-Top", cherries), ("03-Heart-and-Pearls", heart_pearls),
           ("04-Gingham-Bow", gingham), ("05-Bow-Trio", bow_trio), ("06-Bonjour", bonjour)]

if __name__ == "__main__":
    WA.DESIGNS = DESIGNS
    WA.main()
