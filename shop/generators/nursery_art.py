"""Nursery Wall Art: 6 pastel prints for a baby or kids' room, in the same 5 ratios as the boho set.

Reuses wallart.py (ratios, export to 300 dpi JPG). Usage: python3 nursery_art.py <out_dir> [--preview]
"""
import math

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

import wallart as WA

pdfmetrics.registerFont(TTFont("Serif", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))

CREAM = HexColor("#F7F1EA")
BLUSH = HexColor("#EFC6C0")
SAGE = HexColor("#B8C9B0")
SKY = HexColor("#BFD7E6")
BUTTER = HexColor("#F3DFA2")
SAND = HexColor("#E6D3BE")
COCOA = HexColor("#A07E6A")
INK = HexColor("#5B5552")
WHITE = HexColor("#FFFFFF")


def caption(c, w, h, text):
    size = w * 0.055
    c.setFont("Serif", size)
    c.setFillColor(INK)
    c.drawCentredString(w / 2, h * 0.1, text)


def star(c, x, y, r, color):
    p = c.beginPath()
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        (p.moveTo if k == 0 else p.lineTo)(x + rr * math.cos(a), y + rr * math.sin(a))
    p.close()
    c.setFillColor(color)
    c.drawPath(p, stroke=0, fill=1)


def cloud(c, x, y, s, color=WHITE):
    c.setFillColor(color)
    for dx, dy, r in ((0, 0, 0.32), (0.32, 0.12, 0.38), (0.68, 0, 0.3), (0.34, -0.12, 0.3)):
        c.circle(x + dx * s, y + dy * s, r * s, stroke=0, fill=1)


def moon_stars(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    cx, cy, r = w / 2, h * 0.56, s * 0.3
    c.setFillColor(BUTTER)
    c.circle(cx, cy, r, stroke=0, fill=1)
    c.setFillColor(CREAM)
    c.circle(cx + r * 0.45, cy + r * 0.25, r * 0.85, stroke=0, fill=1)
    for (fx, fy, fr) in ((0.22, 0.78, 0.035), (0.75, 0.82, 0.025), (0.86, 0.4, 0.04), (0.2, 0.4, 0.022),
                         (0.62, 0.32, 0.03), (0.35, 0.88, 0.018), (0.88, 0.68, 0.02)):
        star(c, w * fx, h * fy, s * fr * 1.4, BLUSH if fr > 0.025 else SAGE)
    caption(c, w, h, "dream big, little one")


def balloon(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    cloud(c, w * 0.12, h * 0.72, s * 0.22, SKY)
    cloud(c, w * 0.66, h * 0.36, s * 0.26, SKY)
    cx, cy, r = w / 2, h * 0.6, s * 0.24
    c.saveState()
    p = c.beginPath()
    p.circle(cx, cy, r)
    c.clipPath(p, stroke=0, fill=0)
    cols = [BLUSH, CREAM, SAGE, CREAM, BUTTER, CREAM, BLUSH]
    sw = 2 * r / len(cols)
    for i, col in enumerate(cols):
        c.setFillColor(col)
        c.rect(cx - r + i * sw, cy - r, sw + 1, 2 * r, stroke=0, fill=1)
    c.restoreState()
    c.setStrokeColor(INK)
    c.setLineWidth(s * 0.006)
    c.circle(cx, cy, r, stroke=1, fill=0)
    by = cy - r * 1.55
    c.line(cx - r * 0.55, cy - r * 0.82, cx - r * 0.22, by + r * 0.25)
    c.line(cx + r * 0.55, cy - r * 0.82, cx + r * 0.22, by + r * 0.25)
    c.setFillColor(COCOA)
    c.roundRect(cx - r * 0.25, by, r * 0.5, r * 0.28, r * 0.05, stroke=0, fill=1)
    caption(c, w, h, "the sky is the limit")


def rainbow_cloud(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    cx, cy = w / 2, h * 0.42
    c.setLineCap(0)
    for i, col in enumerate([BLUSH, BUTTER, SAGE, SKY]):
        r = s * (0.42 - i * 0.075)
        c.setStrokeColor(col)
        c.setLineWidth(s * 0.07)
        p = c.beginPath()
        p.arc(cx - r, cy - r, cx + r, cy + r, 0, 180)
        c.drawPath(p, stroke=1, fill=0)
    cloud(c, cx - s * 0.5, cy - s * 0.02, s * 0.28)
    cloud(c, cx + s * 0.26, cy - s * 0.02, s * 0.28)
    caption(c, w, h, "you are my sunshine")


def bear(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    cx, cy, r = w / 2, h * 0.54, s * 0.26
    c.setFillColor(COCOA)
    for sx in (-1, 1):
        c.circle(cx + sx * r * 0.78, cy + r * 0.78, r * 0.32, stroke=0, fill=1)
    c.setFillColor(BLUSH)
    for sx in (-1, 1):
        c.circle(cx + sx * r * 0.78, cy + r * 0.78, r * 0.17, stroke=0, fill=1)
    c.setFillColor(COCOA)
    c.circle(cx, cy, r, stroke=0, fill=1)
    c.setFillColor(SAND)
    c.ellipse(cx - r * 0.42, cy - r * 0.55, cx + r * 0.42, cy - r * 0.02, stroke=0, fill=1)
    c.setFillColor(INK)
    for sx in (-1, 1):
        c.circle(cx + sx * r * 0.38, cy + r * 0.22, r * 0.07, stroke=0, fill=1)
    c.ellipse(cx - r * 0.12, cy - r * 0.2, cx + r * 0.12, cy - r * 0.04, stroke=0, fill=1)
    c.setFillColor(BLUSH)
    for sx in (-1, 1):
        c.circle(cx + sx * r * 0.62, cy - r * 0.08, r * 0.1, stroke=0, fill=1)
    caption(c, w, h, "hello, little bear")


def whale(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    cx, cy = w / 2, h * 0.52
    L = s * 0.62
    c.setFillColor(SKY)
    p = c.beginPath()
    p.moveTo(cx - L * 0.5, cy)
    p.curveTo(cx - L * 0.5, cy + L * 0.38, cx + L * 0.2, cy + L * 0.38, cx + L * 0.32, cy + L * 0.05)
    p.lineTo(cx + L * 0.52, cy + L * 0.22)
    p.lineTo(cx + L * 0.48, cy - L * 0.02)
    p.lineTo(cx + L * 0.56, cy - L * 0.2)
    p.lineTo(cx + L * 0.32, cy - L * 0.08)
    p.curveTo(cx + L * 0.1, cy - L * 0.22, cx - L * 0.5, cy - L * 0.2, cx - L * 0.5, cy)
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(CREAM)
    c.ellipse(cx - L * 0.42, cy - L * 0.16, cx + L * 0.05, cy - L * 0.02, stroke=0, fill=1)
    c.setFillColor(INK)
    c.circle(cx - L * 0.28, cy + L * 0.06, L * 0.022, stroke=0, fill=1)
    c.setFillColor(BLUSH)
    c.circle(cx - L * 0.2, cy - L * 0.02, L * 0.03, stroke=0, fill=1)
    c.setStrokeColor(SKY)
    c.setLineWidth(s * 0.012)
    c.setLineCap(1)
    sx, sy = cx - L * 0.12, cy + L * 0.3
    for dx in (-0.08, 0, 0.08):
        c.line(sx, sy, sx + dx * L, sy + L * 0.14)
    c.setStrokeColor(SAGE)
    for k in range(2):
        y = cy - L * 0.34 - k * L * 0.08
        p = c.beginPath()
        x = x0
        p.moveTo(x, y)
        while x < x0 + s:
            p.curveTo(x + s * 0.04, y + s * 0.025, x + s * 0.08, y + s * 0.025, x + s * 0.12, y)
            x += s * 0.12
        c.drawPath(p, stroke=1, fill=0)
    caption(c, w, h, "make waves")


def mountains(c, w, h):
    WA.bg(c, w, h, CREAM)
    x0, y0, s = WA.frame(w, h)
    base = h * 0.26
    c.setFillColor(BUTTER)
    c.circle(w * 0.66, h * 0.68, s * 0.12, stroke=0, fill=1)
    for (lx, top, rx, col) in ((0.05, 0.62, 0.6, SAGE), (0.38, 0.72, 0.95, SKY), (0.2, 0.5, 0.75, BLUSH)):
        c.setFillColor(col)
        p = c.beginPath()
        p.moveTo(w * lx, base)
        p.lineTo((w * lx + w * rx) / 2, h * top)
        p.lineTo(w * rx, base)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
    c.setFillColor(SAND)
    c.rect(w * 0.05, base - s * 0.03, w * 0.9, s * 0.03, stroke=0, fill=1)
    caption(c, w, h, "adventure awaits")


DESIGNS = [("01-Moon-and-Stars", moon_stars), ("02-Hot-Air-Balloon", balloon), ("03-Rainbow-and-Clouds", rainbow_cloud),
           ("04-Little-Bear", bear), ("05-Little-Whale", whale), ("06-Adventure-Mountains", mountains)]

if __name__ == "__main__":
    WA.DESIGNS = DESIGNS
    WA.main()
