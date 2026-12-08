"""Preschool & Kindergarten Worksheets: alphabet tracing A-Z, numbers 1-20, counting and shapes.

Letters to trace are drawn as dashed outlines; every page has handwriting rows.
Usage: python3 kinder_pdf.py <output_dir>
"""
import math
import random
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4, letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Body", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Bold", F + "DejaVuSans-Bold.ttf"))

INK = HexColor("#2B3440")
MUTED = HexColor("#8A93A0")
TRACE = HexColor("#B9C2CE")
COLORS = [HexColor(x) for x in ("#FF6B6B", "#FFA94D", "#FCC419", "#51CF66", "#339AF0", "#845EF7", "#F06595")]
WORDS = {"A": "Apple", "B": "Ball", "C": "Cat", "D": "Dog", "E": "Egg", "F": "Fish", "G": "Goat", "H": "Hat",
         "I": "Igloo", "J": "Jam", "K": "Kite", "L": "Lion", "M": "Moon", "N": "Nest", "O": "Owl", "P": "Pig",
         "Q": "Queen", "R": "Rain", "S": "Sun", "T": "Tree", "U": "Umbrella", "V": "Van", "W": "Whale", "X": "Fox",
         "Y": "Yo-yo", "Z": "Zebra"}
NUM_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
             "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


class Book:
    def __init__(self, path, size):
        self.W, self.H = size
        self.c = canvas.Canvas(str(path), pagesize=size)
        self.c.setTitle("Preschool & Kindergarten Worksheets")
        self.c.setAuthor("Penny & Plan")
        self.n = 0

    def t(self, x, y, s, size, font="Body", color=INK, anchor="l"):
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        {"l": self.c.drawString, "c": self.c.drawCentredString, "r": self.c.drawRightString}[anchor](x, y, s)

    def dashed(self, x, y, text, size, color=TRACE, anchor="c", width=2.0):
        c = self.c
        c.saveState()
        c.setDash(5, 4)
        c.setStrokeColor(color)
        c.setLineWidth(width)
        tobj = c.beginText()
        tobj.setTextRenderMode(1)
        tobj.setFont("Bold", size)
        w = pdfmetrics.stringWidth(text, "Bold", size)
        tobj.setTextOrigin(x - (w / 2 if anchor == "c" else 0), y)
        tobj.textOut(text)
        c.drawText(tobj)
        c.restoreState()

    def header(self, title, k):
        c, W, H = self.c, self.W, self.H
        c.setFillColor(COLORS[k % 7])
        c.roundRect(30, H - 78, W - 60, 50, 14, stroke=0, fill=1)
        self.t(W / 2, H - 60, title, 22, "Bold", white, "c")
        self.t(44, H - 100, "Name: ____________________", 11, color=MUTED)
        self.t(W - 44, H - 100, "Date: __________", 11, color=MUTED, anchor="r")

    def row(self, x, y, w, h, sample):
        """Handwriting row: top line, dashed midline, baseline; first sample solid, the rest to trace."""
        c = self.c
        c.setStrokeColor(HexColor("#9AA5B5"))
        c.setLineWidth(0.8)
        c.line(x, y, x + w, y)
        c.line(x, y - h, x + w, y - h)
        c.setDash(3, 3)
        c.setStrokeColor(HexColor("#C9D1DB"))
        c.line(x, y - h * 0.47, x + w, y - h * 0.47)
        c.setDash()
        fs = h * 0.98
        sw = pdfmetrics.stringWidth(sample, "Body", fs) + fs * 0.7
        reps = max(1, int(w // sw))
        gap = w / reps
        for i in range(reps):
            if i == 0:
                self.t(x + gap * (i + .5), y - h + 2, sample, fs, "Body", INK, "c")
            else:
                self.t(x + gap * (i + .5), y - h + 2, sample, fs, "Body", TRACE, "c")

    def end(self):
        self.n += 1
        self.t(self.W / 2, 18, f"{self.n} · Preschool & Kindergarten Worksheets · penny-and-plan.pages.dev", 7.5, color=MUTED, anchor="c")
        self.c.showPage()


def objects(c, kind, cx, cy, r, color):
    c.setFillColor(color)
    c.setStrokeColor(INK)
    c.setLineWidth(1.4)
    if kind == 0:
        c.circle(cx, cy, r, stroke=1, fill=1)
    elif kind == 1:
        c.rect(cx - r, cy - r, 2 * r, 2 * r, stroke=1, fill=1)
    elif kind == 2:
        p = c.beginPath()
        p.moveTo(cx, cy + r)
        p.lineTo(cx - r, cy - r * 0.8)
        p.lineTo(cx + r, cy - r * 0.8)
        p.close()
        c.drawPath(p, stroke=1, fill=1)
    else:
        p = c.beginPath()
        for k in range(10):
            a = math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.45
            (p.moveTo if k == 0 else p.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
        p.close()
        c.drawPath(p, stroke=1, fill=1)


def build(out, size, suffix):
    path = out / f"Preschool-Kindergarten-Worksheets-{suffix}.pdf"
    b = Book(path, size)
    c, W, H = b.c, b.W, b.H
    # cover
    c.setFillColor(HexColor("#FFF8E7"))
    c.rect(0, 0, W, H, stroke=0, fill=1)
    for i, ch in enumerate("ABC123"):
        b.t(70 + i * (W - 140) / 5, H * 0.8, ch, 54, "Bold", COLORS[i], "c")
    c.setFillColor(white)
    c.roundRect(50, H * 0.36, W - 100, H * 0.32, 24, stroke=0, fill=1)
    b.t(W / 2, H * 0.6, "Preschool &", 38, "Bold", INK, "c")
    b.t(W / 2, H * 0.6 - 46, "Kindergarten Worksheets", 30, "Bold", INK, "c")
    b.t(W / 2, H * 0.6 - 84, "Alphabet · numbers 1–20 · counting · shapes", 14, color=MUTED, anchor="c")
    b.t(W / 2, H * 0.6 - 106, "Ages 3–6 · 59 pages", 14, color=MUTED, anchor="c")
    b.t(W / 2, 40, "Penny & Plan", 12, "Bold", INK, "c")
    c.showPage()
    # parents
    b.header("For grown-ups", 4)
    tips = ["Do one or two pages a day. Short, happy practice works better than long sessions.",
            "Trace the dashed letter first with a finger, then with a crayon or pencil.",
            "Start at the top of each letter and say the letter's sound out loud.",
            "Slip pages into a plastic sleeve and use a dry-erase marker to practise again and again.",
            "Celebrate every finished page with a sticker or a high five!",
            "Personal and classroom use: print as many copies as you need."]
    y = H - 150
    for i, tp in enumerate(tips):
        objects(c, 3, 60, y + 4, 7, COLORS[i % 7])
        words, line = tp.split(), ""
        for w in words:
            if pdfmetrics.stringWidth((line + " " + w).strip(), "Body", 13) > W - 140:
                b.t(80, y, line, 13)
                y -= 18
                line = w
            else:
                line = (line + " " + w).strip()
        b.t(80, y, line, 13)
        y -= 36
    b.end()
    # alphabet: one page per letter
    for i, L in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        b.header(f"Letter {L} {L.lower()}", i)
        b.dashed(W * 0.3, H - 300, L, 170, COLORS[i % 7], width=2.6)
        b.dashed(W * 0.7, H - 300, L.lower(), 170, COLORS[i % 7], width=2.6)
        word = WORDS[L]
        b.t(W / 2, H - 345, f"{L} is for {word}", 20, "Bold", INK, "c")
        y = H - 380
        for s in (L, L, L.lower(), L.lower(), L + L.lower(), word):
            b.row(44, y, W - 88, 44, s)
            y -= 62
        b.end()
    # numbers 1-20
    rng = random.Random(4)
    for n in range(1, 21):
        b.header(f"Number {n}", n)
        b.dashed(W * 0.28, H - 280, str(n), 150, COLORS[n % 7], width=2.6)
        b.t(W * 0.28, H - 320, NUM_WORDS[n], 22, "Bold", INK, "c")
        kind = n % 4
        cols = 5
        r = 13
        for k in range(n):
            col, rw = k % cols, k // cols
            objects(c, kind, W * 0.55 + col * 34, H - 150 - rw * 34, r, COLORS[(n + k) % 7])
        b.t(W * 0.55 + 70, H - 330, f"Count: {n}", 14, "Bold", MUTED, "c")
        y = H - 370
        for s in (str(n), str(n), str(n), NUM_WORDS[n], NUM_WORDS[n]):
            b.row(44, y, W - 88, 44, s)
            y -= 66
        b.end()
    # counting practice
    for pg in range(6):
        b.header("Count and write", pg)
        y = H - 140
        for q in range(5):
            n = rng.randint(1, 10)
            kind = rng.randint(0, 3)
            for k in range(n):
                objects(c, kind, 70 + k * 36, y - 30, 13, COLORS[(q + k) % 7])
            c.setStrokeColor(INK)
            c.setLineWidth(1.5)
            c.roundRect(W - 120, y - 58, 70, 56, 10, stroke=1, fill=0)
            y -= 120
        b.end()
    # shapes
    shapes = [("Circle", 0), ("Square", 1), ("Triangle", 2), ("Star", 3)]
    for i, (name, kind) in enumerate(shapes):
        b.header(f"Shapes: {name}", i + 2)
        c.saveState()
        c.setDash(6, 5)
        for k in range(6):
            col, rw = k % 3, k // 3
            cx, cy = 110 + col * ((W - 220) / 2), H - 210 - rw * 160
            c.setLineWidth(2.4)
            c.setStrokeColor(COLORS[(i + k) % 7])
            c.setFillColor(white)
            if kind == 0:
                c.circle(cx, cy, 55, stroke=1, fill=0)
            elif kind == 1:
                c.rect(cx - 55, cy - 55, 110, 110, stroke=1, fill=0)
            else:
                p = c.beginPath()
                if kind == 2:
                    p.moveTo(cx, cy + 60)
                    p.lineTo(cx - 62, cy - 50)
                    p.lineTo(cx + 62, cy - 50)
                else:
                    for j in range(10):
                        a = math.pi / 2 + j * math.pi / 5
                        rr = 62 if j % 2 == 0 else 26
                        (p.moveTo if j == 0 else p.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
                p.close()
                c.drawPath(p, stroke=1, fill=0)
        c.restoreState()
        b.t(W / 2, H - 520, "Trace each shape, then colour it in!", 16, "Bold", INK, "c")
        b.row(44, H - 545, W - 88, 44, name.lower())
        b.end()
    # certificate
    c.setFillColor(HexColor("#FFF8E7"))
    c.rect(0, 0, W, H, stroke=0, fill=1)
    for k in range(14):
        objects(c, 3, 40 + (k * 83) % (W - 60), 40 + (k * 137) % (H - 60), 10, COLORS[k % 7])
    c.setFillColor(white)
    c.roundRect(60, H * 0.3, W - 120, H * 0.4, 24, stroke=0, fill=1)
    b.t(W / 2, H * 0.62, "Great Job!", 44, "Bold", COLORS[0], "c")
    b.t(W / 2, H * 0.55, "This certificate is awarded to", 16, color=MUTED, anchor="c")
    b.t(W / 2, H * 0.47, "______________________", 22, "Bold", INK, "c")
    b.t(W / 2, H * 0.4, "for finishing the alphabet, numbers and shapes!", 14, color=MUTED, anchor="c")
    b.end()
    c.save()
    return path, b.n + 1


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print(*build(out, size, suffix))


if __name__ == "__main__":
    main()
