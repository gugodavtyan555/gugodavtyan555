"""Reading Journal: a cosy, BookTok-style printable for tracking books, reviews and reading goals.

Usage: python3 reading_journal_pdf.py <output_dir>
"""
import random
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, letter

import aesthetic as A

SPINES = [A.BLUSH, A.SAGE, A.OAT, A.MOCHA, HexColor("#D9C3B0"), HexColor("#C9D6DF"), A.PINK, HexColor("#E7D8CB")]
GENRES = ["Romance", "Fantasy", "Thriller", "Mystery", "Literary", "Sci-Fi", "Non-fiction", "Self-help", "Historical", "Classic", "Memoir", "Poetry"]


def shelf(c, x, y, w, h, n, rng, outline=False):
    """A row of book spines standing on a shelf line."""
    c.setStrokeColor(A.MOCHA)
    c.setLineWidth(2)
    c.line(x, y, x + w, y)
    bw = w / n
    for k in range(n):
        bh = h * rng.uniform(0.7, 1.0)
        bx = x + k * bw + 1.5
        if outline:
            c.setStrokeColor(A.MUTED)
            c.setLineWidth(0.8)
            c.roundRect(bx, y + 1, bw - 3, bh, 2, stroke=1, fill=0)
            c.line(bx + 2, y + bh * 0.8, bx + bw - 5, y + bh * 0.8)
        else:
            c.setFillColor(SPINES[(k * 3 + n) % len(SPINES)])
            c.roundRect(bx, y + 1, bw - 3, bh, 2, stroke=0, fill=1)
            c.setFillColor(A.CREAM)
            c.rect(bx + 2, y + bh * 0.78, bw - 7, 2.5, stroke=0, fill=1)


def art(c, W, H):
    rng = random.Random(5)
    shelf(c, W * 0.18, H * 0.22, W * 0.64, H * 0.14, 14, rng)
    A.bow(c, W * 0.5, H * 0.42, 22)
    for (fx, fy, r) in ((0.24, 0.42, 8), (0.76, 0.44, 6), (0.68, 0.38, 4)):
        A.sparkle(c, W * fx, H * fy, r, A.ROSE)


def stars(b, x, y, n=5, r=7):
    for k in range(n):
        A.sparkle(b.c, x + k * (r * 2.6), y, r, A.LINE)


def review_page(b, k):
    c, W = b.c, b.W
    y = b.page("Book Review", f"Book {k}")
    rows = [("Title", 1), ("Author", 1), ("Started", 0.5), ("Finished", 0.5)]
    for i, (lab, _w) in enumerate(rows):
        b.t(50, y - i * 30, lab, 13, "Script", A.MOCHA)
        b.lines(130, y - i * 30 - 2, W - 180, 1)
    y -= 130
    b.t(50, y, "Rating", 13, "Script", A.MOCHA)
    stars(b, 130, y + 4)
    b.t(W / 2 + 10, y, "Spice / Tears / Laughs", 11, "Sans", A.MUTED)
    y -= 30
    b.t(50, y, "Genre", 13, "Script", A.MOCHA)
    for i, g in enumerate(GENRES[:6]):
        c.setStrokeColor(A.LINE)
        c.circle(140 + i * 70, y + 4, 5, stroke=1, fill=0)
        b.t(150 + i * 70, y, g, 9, "Sans", A.INK)
    y -= 40
    for lab, n in (("What it's about", 3), ("What I loved", 3), ("Favourite quote", 2), ("Who I'd recommend it to", 2)):
        b.t(50, y, lab, 14, "Script", A.MOCHA)
        b.lines(50, y - 24, W - 100, n, 24)
        y -= 24 * n + 34
    b.end()


def build(out, size, suffix):
    b = A.Book(out / f"Reading-Journal-{suffix}.pdf", size, "Reading Journal", "Reading Journal")
    c, W, H = b.c, b.W, b.H
    b.cover("Printable · track, review, remember", ["Reading", "Journal"], "for the books that stay with you", art)
    # goals
    y = b.page("My Reading Goals", "This year I want to read")
    b.box(W / 2 - 120, y, 240, 90, None, A.BLUSH, 22)
    b.t(W / 2, y - 58, "_____  books", 26, "Script", A.INK, "c")
    y -= 130
    for lab in ("Genres I want to try", "Authors on my list", "Reading habits I want to build", "Book-related treats (a bookstore trip, a new shelf...)"):
        b.t(50, y, lab, 15, "Script", A.MOCHA)
        b.lines(50, y - 26, W - 100, 3, 26)
        y -= 26 * 3 + 40
    b.end()
    # 100 books
    y = b.page("100 Books Challenge", "Colour in a spine for every book you finish")
    rng = random.Random(9)
    sh = (y - 60) / 5
    for r in range(5):
        shelf(c, 50, y - (r + 1) * sh + 10, W - 100, sh - 26, 20, rng, outline=True)
    b.end()
    # monthly log
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    for half in (months[:6], months[6:]):
        y = b.page("Reading Log", "Title · author · rating")
        bh = (y - 40) / 6
        for k, m in enumerate(half):
            yy = y - k * bh
            b.box(40, yy, W - 80, bh - 10, m)
            b.lines(60, yy - 46, W - 120, int((bh - 60) / 20) + 1, 20)
        b.end()
    # TBR
    for part in (1, 2):
        y = b.page("To Be Read", f"My TBR list · part {part}")
        for k in range(25):
            yy = y - k * ((y - 50) / 25)
            c.setStrokeColor(A.LINE)
            c.roundRect(50, yy - 3, 10, 10, 2, stroke=1, fill=0)
            b.lines(70, yy - 3, W - 220, 1)
            b.t(W - 140, yy, "recommended by", 7.5, "Sans", A.MUTED)
            b.lines(W - 140, yy - 3, 90, 1)
        b.end()
    for k in range(1, 25):
        review_page(b, k)
    # quotes
    for part in (1, 2):
        y = b.page("Favourite Quotes", "Lines I want to remember")
        bh = (y - 40) / 5
        for k in range(5):
            yy = y - k * bh
            b.box(40, yy, W - 80, bh - 12, None, A.CREAM if k % 2 else HexColor("#FBF6F1"))
            b.t(56, yy - 30, "\u201C", 30, "Script", A.ROSE)
            b.lines(80, yy - 30, W - 140, 2, 22)
            b.t(W - 60, yy - bh + 30, "— book, page", 9, "Sans", A.MUTED, "r")
        b.end()
    # series tracker
    y = b.page("Series Tracker", "Never lose your place in a series")
    bh = (y - 40) / 6
    for k in range(6):
        yy = y - k * bh
        b.box(40, yy, W - 80, bh - 10)
        b.t(56, yy - 22, "Series", 12, "Script", A.MOCHA)
        b.lines(110, yy - 24, W / 2 - 100, 1)
        for j in range(8):
            c.setStrokeColor(A.LINE)
            c.roundRect(56 + j * ((W - 140) / 8), yy - bh + 22, (W - 140) / 8 - 8, 22, 4, stroke=1, fill=0)
            b.t(56 + j * ((W - 140) / 8) + 6, yy - bh + 29, f"#{j + 1}", 8, "Sans", A.MUTED)
    b.end()
    # book club & wrap up
    y = b.page("Book Club Notes", "For your next meeting")
    for lab, n in (("Book", 1), ("Questions to discuss", 5), ("What others said", 5), ("Next pick", 1)):
        b.t(50, y, lab, 15, "Script", A.MOCHA)
        b.lines(50, y - 26, W - 100, n, 26)
        y -= 26 * n + 40
    b.end()
    y = b.page("Year in Books", "My reading wrap-up")
    for lab, n in (("Books read", 1), ("Favourite book", 1), ("Biggest surprise", 1), ("Most tears", 1), ("Best character", 1),
                   ("Best quote of the year", 2), ("Books I want to reread", 2), ("Next year I want to read more", 2)):
        b.t(50, y, lab, 14, "Script", A.MOCHA)
        lx = max(210, 60 + A.pdfmetrics.stringWidth(lab, "Script", 14))
        b.lines(lx, y - 2, W - 50 - lx, 1)
        if n > 1:
            b.lines(50, y - 26, W - 100, n - 1, 26)
        y -= 26 * n + 18
    b.end()
    b.save()
    return b.n + 1


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print(suffix, build(out, size, suffix), "pages")


if __name__ == "__main__":
    main()
