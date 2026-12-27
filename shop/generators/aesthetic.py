"""Shared 'aesthetic' style for the trend printables: beige and blush palette, elegant italic serif, bows and sparkles."""
import math

from reportlab.lib.colors import HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FF = "/usr/share/fonts/truetype/freefont/"
pdfmetrics.registerFont(TTFont("Script", FF + "FreeSerifItalic.ttf"))
pdfmetrics.registerFont(TTFont("ScriptBold", FF + "FreeSerifBoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Serif", FF + "FreeSerif.ttf"))
pdfmetrics.registerFont(TTFont("Sans", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("SansBold", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"))

CREAM = HexColor("#F7F1EA")
OAT = HexColor("#EDE3D6")
BLUSH = HexColor("#E9C9C3")
ROSE = HexColor("#D49A9A")
SAGE = HexColor("#B9C4AE")
MOCHA = HexColor("#8C6E5D")
INK = HexColor("#3D3431")
MUTED = HexColor("#9A8B80")
LINE = HexColor("#DCCFC2")
PINK = HexColor("#F2C6D0")
BOWPINK = HexColor("#E79AAE")
CHERRY = HexColor("#B8323F")


def fit(text, font, size, width):
    while size > 6 and pdfmetrics.stringWidth(text, font, size) > width:
        size -= 0.5
    return size


def wrap(text, font, size, width):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width:
            line = t
        else:
            out.append(line)
            line = w
    out.append(line)
    return out


def sparkle(c, x, y, r, color=MOCHA):
    p = c.beginPath()
    p.moveTo(x, y + r)
    p.curveTo(x + r * 0.12, y + r * 0.12, x + r * 0.12, y + r * 0.12, x + r, y)
    p.curveTo(x + r * 0.12, y - r * 0.12, x + r * 0.12, y - r * 0.12, x, y - r)
    p.curveTo(x - r * 0.12, y - r * 0.12, x - r * 0.12, y - r * 0.12, x - r, y)
    p.curveTo(x - r * 0.12, y + r * 0.12, x - r * 0.12, y + r * 0.12, x, y + r)
    p.close()
    c.setFillColor(color)
    c.drawPath(p, stroke=0, fill=1)


def bow(c, x, y, s, color=BOWPINK, outline=None):
    """A ribbon bow centred at (x, y), about 2*s wide."""
    c.saveState()
    c.setFillColor(color)
    c.setStrokeColor(outline or color)
    c.setLineWidth(max(0.8, s * 0.04))
    c.setLineJoin(1)
    for sx in (-1, 1):
        p = c.beginPath()
        p.moveTo(x, y)
        p.curveTo(x + sx * s * 0.6, y + s * 0.9, x + sx * s * 1.15, y + s * 0.55, x + sx * s, y)
        p.curveTo(x + sx * s * 1.15, y - s * 0.5, x + sx * s * 0.55, y - s * 0.45, x, y)
        p.close()
        c.drawPath(p, stroke=1 if outline else 0, fill=1)
        t = c.beginPath()
        t.moveTo(x - sx * s * 0.05, y - s * 0.05)
        t.curveTo(x + sx * s * 0.25, y - s * 0.6, x + sx * s * 0.2, y - s * 0.9, x + sx * s * 0.45, y - s * 1.35)
        t.lineTo(x + sx * s * 0.62, y - s * 1.2)
        t.curveTo(x + sx * s * 0.4, y - s * 0.85, x + sx * s * 0.42, y - s * 0.5, x + sx * s * 0.12, y - s * 0.05)
        t.close()
        c.drawPath(t, stroke=1 if outline else 0, fill=1)
    c.circle(x, y, s * 0.18, stroke=1 if outline else 0, fill=1)
    c.restoreState()


def heart(c, x, y, r, color=ROSE, fill=True, lw=1.4):
    c.saveState()
    c.setFillColor(color)
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    p = c.beginPath()
    p.moveTo(x, y - r * 0.9)
    p.curveTo(x - r * 1.25, y - r * 0.05, x - r * 0.7, y + r * 1.0, x, y + r * 0.38)
    p.curveTo(x + r * 0.7, y + r * 1.0, x + r * 1.25, y - r * 0.05, x, y - r * 0.9)
    p.close()
    c.drawPath(p, stroke=1, fill=1 if fill else 0)
    c.restoreState()


class Book:
    def __init__(self, path, size, title, footer):
        self.W, self.H = size
        self.c = canvas.Canvas(str(path), pagesize=size)
        self.c.setTitle(title)
        self.c.setAuthor("Penny & Plan")
        self.footer = footer
        self.n = 0

    def t(self, x, y, s, size, font="Sans", color=INK, anchor="l"):
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        {"l": self.c.drawString, "c": self.c.drawCentredString, "r": self.c.drawRightString}[anchor](x, y, s)

    def page(self, title=None, sub=None, bg=CREAM, deco=True):
        c, W, H = self.c, self.W, self.H
        c.setFillColor(bg)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        if deco:
            sparkle(c, W - 52, H - 46, 9, ROSE)
            sparkle(c, W - 74, H - 66, 5, MOCHA)
            sparkle(c, 44, 60, 6, SAGE)
        if title:
            self.t(W / 2, H - 78, title, fit(title, "Script", 34, W - 140), "Script", INK, "c")
            if sub:
                self.t(W / 2, H - 100, sub.upper(), 8.5, "Sans", MUTED, "c")
            c.setStrokeColor(LINE)
            c.setLineWidth(0.8)
            c.line(W / 2 - 40, H - 110, W / 2 + 40, H - 110)
        return H - 135

    def end(self):
        self.n += 1
        self.t(self.W / 2, 22, f"{self.footer}  ·  penny-and-plan.pages.dev", 7, "Sans", MUTED, "c")
        self.c.showPage()

    def lines(self, x, y, w, n, step=24, color=LINE):
        self.c.setStrokeColor(color)
        self.c.setLineWidth(0.7)
        for i in range(n):
            self.c.line(x, y - i * step, x + w, y - i * step)

    def box(self, x, y, w, h, label=None, fill=None, r=12):
        c = self.c
        c.setStrokeColor(LINE)
        c.setLineWidth(0.9)
        if fill is not None:
            c.setFillColor(fill)
        c.roundRect(x, y - h, w, h, r, stroke=1, fill=1 if fill is not None else 0)
        if label:
            self.t(x + 14, y - 22, label, 13, "Script", MOCHA)

    def cover(self, kicker, big, sub, art):
        c, W, H = self.c, self.W, self.H
        c.setFillColor(OAT)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(CREAM)
        c.roundRect(36, 36, W - 72, H - 72, 26, stroke=0, fill=1)
        self.t(W / 2, H - 120, kicker.upper(), 10, "Sans", MUTED, "c")
        y = H - 190
        for ln in big:
            size = fit(ln, "Script", 58, W - 140)
            self.t(W / 2, y, ln, size, "Script", INK, "c")
            y -= size * 1.05
        self.t(W / 2, y - 6, sub, 12, "Serif", MOCHA, "c")
        art(c, W, H)
        self.t(W / 2, 64, "Penny & Plan", 13, "Script", MOCHA, "c")
        c.showPage()

    def save(self):
        self.c.save()
