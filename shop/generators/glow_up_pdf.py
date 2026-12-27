"""2027 Glow-Up Challenge: a 30-day self-care checklist, trackers and reflection pages in the aesthetic style.

Usage: python3 glow_up_pdf.py <output_dir>
"""
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, letter

import aesthetic as A

DAYS = [
    "Drink 8 glasses of water", "Make your bed and open the curtains", "Take a 20-minute walk", "Declutter one drawer",
    "No phone for the first hour", "Cook a colourful meal", "Write 3 things you're grateful for", "Stretch for 10 minutes",
    "Do a full skincare routine", "Read 10 pages of a book", "Go to bed 30 minutes earlier", "Unfollow accounts that drain you",
    "Plan next week's outfits", "Try a new healthy recipe", "Call someone you love", "Do something creative",
    "Spend nothing for a day", "Tidy your workspace", "Journal about your dream life", "Move your body for 30 minutes",
    "Take yourself on a solo date", "Drink a smoothie or green juice", "Write a letter to future you", "Organize your photos",
    "Learn something new for 20 minutes", "Have a digital detox evening", "Deep clean one room", "Plan a fun weekend",
    "Do a mini pamper night", "Celebrate how far you've come",
]
SELF_CARE = {
    "5 minutes": ["Deep breaths", "Drink water", "Stretch", "Step outside", "Hand cream", "Favourite song"],
    "15 minutes": ["Short walk", "Face mask", "Journal", "Tea break", "Tidy one spot", "Call a friend"],
    "1 hour": ["Bubble bath", "Yoga class", "Cook something new", "Read a book", "Nap", "Paint or draw"],
    "Half a day": ["Nature walk", "Museum visit", "Spa day at home", "Movie marathon", "Brunch date", "Digital detox"],
}


def art(c, W, H):
    for k in range(5):
        x = W * (0.2 + k * 0.15)
        c.setFillColor([A.BLUSH, A.SAGE, A.OAT, A.PINK, HexColor("#D9C3B0")][k])
        c.roundRect(x - 26, H * 0.2, 52, 52, 14, stroke=0, fill=1)
        A.sparkle(c, x, H * 0.2 + 26, 10, A.CREAM)
    A.bow(c, W / 2, H * 0.4, 24)
    for (fx, fy, r) in ((0.25, 0.44, 7), (0.75, 0.42, 9)):
        A.sparkle(c, W * fx, H * fy, r, A.ROSE)


def build(out, size, suffix):
    b = A.Book(out / f"Glow-Up-Challenge-2027-{suffix}.pdf", size, "2027 Glow-Up Challenge", "2027 Glow-Up Challenge")
    c, W, H = b.c, b.W, b.H
    b.cover("30-day self-care challenge", ["Glow Up", "Challenge"], "your softest, strongest year starts now", art)
    y = b.page("Before we begin", "Your starting point")
    for lab, n in (("How I feel right now", 3), ("What I want to feel in 30 days", 3), ("Habits I want to keep", 3), ("Habits I want to let go", 3)):
        b.t(50, y, lab, 16, "Script", A.MOCHA)
        b.lines(50, y - 26, W - 100, n, 26)
        y -= 26 * n + 42
    b.end()
    y = b.page("The 30-Day Challenge", "One small task a day · tick it when done")
    cw, ch = (W - 80) / 2, (y - 40) / 15
    for k, d in enumerate(DAYS):
        col, row = k // 15, k % 15
        x0, y0 = 40 + col * cw, y - row * ch
        c.setFillColor(A.BLUSH if k % 2 else A.OAT)
        c.roundRect(x0 + 4, y0 - ch + 4, cw - 8, ch - 6, 9, stroke=0, fill=1)
        b.t(x0 + 16, y0 - ch / 2 - 3, f"Day {k + 1}", 11, "Script", A.MOCHA)
        b.t(x0 + 66, y0 - ch / 2 - 3, d, A.fit(d, "Sans", 9, cw - 110), "Sans", A.INK)
        c.setStrokeColor(A.MOCHA)
        c.roundRect(x0 + cw - 28, y0 - ch / 2 - 6, 12, 12, 3, stroke=1, fill=0)
    b.end()
    # daily tracker
    y = b.page("Daily Glow Tracker", "Colour a circle for every day you do it")
    habits = ["Water", "Sleep 8h", "Move", "Skincare", "Read", "Gratitude", "No junk food", "Screen limit"]
    cw = (W - 160) / 30
    for d in range(30):
        b.t(140 + d * cw + cw / 2, y, str(d + 1), 6.5, "Sans", A.MUTED, "c")
    for k, h in enumerate(habits):
        yy = y - 30 - k * 46
        b.t(50, yy, h, 13, "Script", A.INK)
        for d in range(30):
            c.setStrokeColor(A.ROSE if k % 2 else A.SAGE)
            c.circle(140 + d * cw + cw / 2, yy + 4, min(cw * 0.38, 6), stroke=1, fill=0)
    b.end()
    # water & sleep
    y = b.page("Water & Sleep", "Two habits that change everything")
    b.t(50, y, "Water (glasses)", 16, "Script", A.MOCHA)
    for d in range(30):
        col, row = d % 15, d // 15
        x, yy = 60 + col * ((W - 120) / 15), y - 40 - row * 70
        b.t(x + 10, yy + 26, str(d + 1), 7, "Sans", A.MUTED, "c")
        for g in range(4):
            c.setStrokeColor(A.SAGE)
            c.roundRect(x + 2 + (g % 2) * 9, yy - (g // 2) * 14, 7, 12, 2, stroke=1, fill=0)
    y -= 200
    b.t(50, y, "Sleep (hours)", 16, "Script", A.MOCHA)
    gw = (W - 120) / 30
    for d in range(30):
        b.t(60 + d * gw + gw / 2, y - 22, str(d + 1), 6.5, "Sans", A.MUTED, "c")
        for hrs in range(10):
            c.setStrokeColor(A.LINE)
            c.rect(60 + d * gw + 1, y - 40 - hrs * 16, gw - 2, 14, stroke=1, fill=0)
    for hrs in range(10):
        b.t(52, y - 36 - hrs * 16, str(10 - hrs), 6.5, "Sans", A.MUTED, "r")
    b.end()
    # skincare
    y = b.page("Skincare Routine", "Morning and night")
    for k, lab in enumerate(("Morning", "Night")):
        x0 = 40 + k * (W - 80) / 2
        b.box(x0 + 4, y, (W - 80) / 2 - 8, 300, lab, A.OAT if k else A.BLUSH)
        for j, step in enumerate(("Cleanser", "Toner", "Serum", "Eye cream", "Moisturiser", "SPF" if k == 0 else "Treatment")):
            yy = y - 60 - j * 38
            b.t(x0 + 22, yy, step, 11, "Sans", A.INK)
            b.lines(x0 + 100, yy - 2, (W - 80) / 2 - 130, 1)
    y -= 340
    b.t(50, y, "Products to try", 16, "Script", A.MOCHA)
    b.lines(50, y - 26, W - 100, 5, 26)
    b.end()
    # self-care menu
    y = b.page("Self-Care Menu", "Pick something from the menu when you need it")
    bh = (y - 40) / 4
    for k, (time, items) in enumerate(SELF_CARE.items()):
        yy = y - k * bh
        b.box(40, yy, W - 80, bh - 12, time, [A.BLUSH, A.CREAM, A.SAGE, A.OAT][k])
        for j, it in enumerate(items):
            hx = 60 + (j % 3) * ((W - 120) / 3)
            A.heart(c, hx + 4, yy - 48 - (j // 3) * 26, 5, A.ROSE)
            b.t(hx + 16, yy - 52 - (j // 3) * 26, it, 11, "Sans", A.INK)
    b.end()
    # goals by area
    y = b.page("Glow-Up Goals", "Mind · body · money · style · home · relationships")
    areas = ["Mind", "Body", "Money", "Style", "Home", "Relationships"]
    cw, ch = (W - 80) / 2, (y - 40) / 3
    for k, a in enumerate(areas):
        x0, y0 = 40 + (k % 2) * cw, y - (k // 2) * ch
        b.box(x0 + 4, y0, cw - 8, ch - 12, a)
        b.lines(x0 + 18, y0 - 46, cw - 36, int((ch - 70) / 24), 24)
    b.end()
    # weekly reflection x4
    for wk in range(1, 5):
        y = b.page(f"Week {wk} Reflection", "Be honest and kind")
        for lab, n in (("My wins this week", 3), ("What felt hard", 3), ("How I took care of myself", 3), ("Intention for next week", 2)):
            b.t(50, y, lab, 16, "Script", A.MOCHA)
            b.lines(50, y - 26, W - 100, n, 26)
            y -= 26 * n + 42
        b.t(50, y, "Mood this week", 14, "Script", A.MOCHA)
        for i in range(5):
            A.heart(c, 190 + i * 36, y + 5, 9, A.LINE, fill=False)
        b.end()
    # affirmations + after
    y = b.page("Glow-Up Affirmations", "Read one every morning")
    aff = ["I am becoming the woman I dreamed of.", "My body deserves rest and care.", "I glow from the inside out.",
           "I choose habits that love me back.", "I am proud of every small step.", "Soft and strong can live together.",
           "I make space for joy.", "I am my own safe place.", "I keep my promises to myself.", "This is my glow-up era."]
    for k, a in enumerate(aff):
        yy = y - k * ((y - 50) / 10)
        A.sparkle(c, 60, yy + 5, 6, A.ROSE if k % 2 else A.SAGE)
        b.t(80, yy, a, 17, "Script", A.INK)
    b.end()
    y = b.page("30 Days Later", "Look how far you've come")
    for lab, n in (("What changed", 3), ("Habits I'm keeping", 3), ("How I feel now", 3), ("My next challenge", 2)):
        b.t(50, y, lab, 16, "Script", A.MOCHA)
        b.lines(50, y - 26, W - 100, n, 26)
        y -= 26 * n + 42
    A.bow(c, W / 2, 110, 22)
    b.end()
    b.save()
    return b.n + 1


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print(suffix, build(out, size, suffix), "pages")


if __name__ == "__main__":
    main()
