"""2027 Vision Board Kit: board templates, goal pages and 180+ printable word, affirmation and quote cutouts.

Usage: python3 vision_board_pdf.py <output_dir>
"""
import random
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4, letter

import aesthetic as A

AREAS = ["Health", "Love", "Career", "Money", "Travel", "Home", "Growth", "Joy"]
WORDS = [
    "DREAM", "BELIEVE", "GROW", "GLOW", "ABUNDANCE", "HEALTHY", "STRONG", "CALM", "BRAVE", "FOCUS", "TRAVEL", "ADVENTURE",
    "HOME", "FAMILY", "LOVE", "FRIENDS", "JOY", "PEACE", "BALANCE", "GRATITUDE", "SUCCESS", "WEALTH", "SAVE", "INVEST",
    "DEBT FREE", "PROMOTION", "NEW JOB", "CREATE", "LEARN", "READ MORE", "MOVE", "RUN", "YOGA", "SLEEP", "HYDRATE",
    "NOURISH", "SELF CARE", "SOFT LIFE", "CONFIDENT", "MAGNETIC", "LUCKY", "BLESSED", "HAPPY", "FREEDOM", "BOLD",
    "KIND", "PATIENT", "PRESENT", "SLOW DOWN", "BREATHE", "BLOOM", "SHINE", "RISE", "THRIVE", "HEAL", "LAUGH", "EXPLORE",
    "PARIS", "BEACH", "MOUNTAINS", "ROAD TRIP", "PASSPORT", "NEW CITY", "DREAM HOME", "GARDEN", "COZY", "ORGANIZED",
    "MINIMAL", "STYLE", "GLOW UP", "SKINCARE", "FITNESS", "STRENGTH", "ENERGY", "MINDSET", "DISCIPLINE", "CONSISTENT",
    "GOALS", "PLAN", "DO IT", "YES", "NOW", "2027", "MY YEAR", "MAIN CHARACTER", "LEVEL UP", "BIG DREAMS", "ONE DAY = DAY ONE",
    "CELEBRATE", "ROMANCE", "SOULMATE", "WEDDING", "BABY", "PETS", "CREATIVE", "ARTIST", "WRITER", "BUSINESS", "CEO",
    "SIDE HUSTLE", "FINANCIAL FREEDOM", "SAVINGS", "EMERGENCY FUND", "NO SPEND", "INTENTIONAL", "AUTHENTIC", "WORTHY",
    "ENOUGH", "GRACE", "HOPE", "FAITH", "COURAGE", "WISDOM", "MAGIC", "SUNSHINE", "VIBES", "ALIGNED", "FLOW", "PROSPER", "UNSTOPPABLE",
]
AFFIRMATIONS = [
    "I am worthy of the life I'm creating.", "Good things are coming to me.", "I choose progress over perfection.",
    "I am calm, focused and in control.", "Money flows to me easily.", "I take care of my body and mind.",
    "I trust the timing of my life.", "I am proud of how far I've come.", "My dreams are worth the work.",
    "I attract kind and loving people.", "I am becoming the best version of me.", "Every day I grow a little stronger.",
    "I deserve rest and joy.", "I keep promises to myself.", "I am open to new opportunities.",
    "I spend with intention and save with purpose.", "My home is calm and full of love.", "I believe in myself.",
    "I let go of what I can't control.", "I am grateful for today.", "Small steps every day add up.",
    "I am allowed to take up space.", "I radiate confidence and kindness.", "This is my year.",
    "I am learning, growing and glowing.", "My body is strong and capable.", "I choose peace over worry.",
    "I am the author of my story.", "I welcome abundance in every form.", "I am exactly where I need to be.",
    "I create the life I love.", "My future is bright.", "I am brave enough to start.", "I honour my boundaries.",
    "I am surrounded by good energy.", "I make time for what matters.", "I am a magnet for good news.",
    "My work makes a difference.", "I am kind to myself.", "I finish what I start.",
]
QUOTES = [
    "Dream it. Plan it. Do it.", "Slow progress is still progress.", "Bloom where you are planted.",
    "Your only limit is you.", "Make it happen.", "Choose joy.", "Less scrolling, more living.",
    "Collect moments, not things.", "Be the energy you want to attract.", "Start where you are.",
    "Do it for future you.", "Grow through what you go through.", "Rest is productive too.",
    "Little by little, a little becomes a lot.", "Good vibes only.", "Stay curious.",
    "Create a life you don't need a vacation from.", "Small habits, big changes.", "Be proud of your progress.",
    "Your year, your rules.", "Say yes to new adventures.", "Hustle with heart.", "Breathe in, let go.",
    "It's a beautiful day to begin.",
]
TILE_COLORS = [A.BLUSH, A.SAGE, A.OAT, A.PINK, HexColor("#D9C3B0"), HexColor("#C9D6DF"), A.MOCHA, A.INK]
FONTS = ["Script", "SansBold", "Serif", "ScriptBold"]


def art(c, W, H):
    rng = random.Random(3)
    words = ["DREAM", "GLOW", "2027", "TRAVEL", "JOY", "SAVE", "BLOOM", "BRAVE", "HOME"]
    y0 = H * 0.2
    for k, w in enumerate(words):
        col, row = k % 3, k // 3
        x = W * 0.17 + col * W * 0.23
        y = y0 + row * H * 0.085
        bg = TILE_COLORS[(k * 3) % len(TILE_COLORS)]
        c.saveState()
        c.translate(x + W * 0.1, y + 18)
        c.rotate(rng.uniform(-6, 6))
        c.setFillColor(bg)
        c.roundRect(-W * 0.1, -20, W * 0.2, 40, 8, stroke=0, fill=1)
        dark = bg in (A.MOCHA, A.INK)
        f = FONTS[k % 4]
        c.setFillColor(white if dark else A.INK)
        size = A.fit(w if f.startswith("Sans") else w.title(), f, 20, W * 0.18)
        c.setFont(f, size)
        c.drawCentredString(0, -size * 0.35, w if f.startswith("Sans") else w.title())
        c.restoreState()
    A.bow(c, W * 0.5, H * 0.47, 26)


def tiles(b, title, items, cols, rows, kind):
    per = cols * rows
    for k0 in range(0, len(items), per):
        y = b.page(title, "Cut out and glue onto your board")
        c, W = b.c, b.W
        cw, ch = (W - 80) / cols, (y - 50) / rows
        for j, txt in enumerate(items[k0:k0 + per]):
            x0, y0 = 40 + (j % cols) * cw, y - (j // cols) * ch
            k = k0 + j
            bg = TILE_COLORS[k % len(TILE_COLORS)] if kind != "aff" else [A.CREAM, A.BLUSH, A.SAGE, A.OAT][k % 4]
            c.setFillColor(bg)
            c.roundRect(x0 + 5, y0 - ch + 5, cw - 10, ch - 10, 10, stroke=0, fill=1)
            c.setDash(3, 3)
            c.setStrokeColor(A.LINE)
            c.roundRect(x0 + 2, y0 - ch + 2, cw - 4, ch - 4, 12, stroke=1, fill=0)
            c.setDash()
            dark = bg in (A.MOCHA, A.INK)
            col = white if dark else A.INK
            if kind == "word":
                f = FONTS[k % 4]
                s = txt if f.startswith("Sans") else txt.title()
                size = A.fit(s, f, 26, cw - 28)
                b.t(x0 + cw / 2, y0 - ch / 2 - size * 0.3, s, size, f, col, "c")
            else:
                f = "Script" if kind == "aff" else ["Script", "SansBold", "Serif"][k % 3]
                lines = A.wrap(txt, f, 15, cw - 36)
                y1 = y0 - ch / 2 + (len(lines) - 1) * 9 - 5
                for li, ln in enumerate(lines):
                    b.t(x0 + cw / 2, y1 - li * 18, ln, 15, f, col, "c")
                if kind == "aff":
                    A.sparkle(c, x0 + cw - 22, y0 - 20, 5, A.ROSE)
        b.end()


def build(out, size, suffix):
    b = A.Book(out / f"Vision-Board-Kit-2027-{suffix}.pdf", size, "2027 Vision Board Kit", "2027 Vision Board Kit")
    c, W, H = b.c, b.W, b.H
    b.cover("Printable kit · 180+ cutouts", ["2027", "Vision Board"], "Dream it, see it, live it", art)
    y = b.page("How to use this kit", "A cosy afternoon project")
    steps = ["Print the pages you love. Card stock makes the cutouts sturdier.",
             "Start with the 'Word of the Year' and goal pages: get clear on what you want.",
             "Pick a board template, or use a cork board, poster board or notebook.",
             "Cut out words, affirmations and quotes that match your goals.",
             "Add your own photos, magazine pictures and memories.",
             "Hang it where you'll see it every day and look at it with your morning coffee.",
             "Revisit your board each month with the intentions page."]
    for i, s in enumerate(steps, 1):
        b.t(70, y, f"{i}", 22, "Script", A.ROSE)
        for li, ln in enumerate(A.wrap(s, "Serif", 13, W - 170)):
            b.t(100, y - li * 17, ln, 13, "Serif", A.INK)
        y -= 52
    b.end()
    # word of the year
    y = b.page("My Word of the Year", "One word to guide 2027")
    b.box(W / 2 - 170, y - 10, 340, 120, None, A.BLUSH, 24)
    A.bow(c, W / 2, y - 6, 22)
    for k, q in enumerate(["Why this word?", "How will I live it every day?", "How will I feel at the end of 2027?"]):
        yy = y - 170 - k * 150
        b.t(60, yy, q, 17, "Script", A.MOCHA)
        b.lines(60, yy - 26, W - 120, 4, 26)
    b.end()
    # board templates
    layouts = [[(0, 0, 2, 1), (2, 0, 1, 2), (0, 1, 1, 1), (1, 1, 1, 1), (0, 2, 1, 1), (1, 2, 2, 1), (0, 3, 3, 1)],
               [(0, 0, 1, 1), (1, 0, 1, 1), (2, 0, 1, 1), (0, 1, 3, 1), (0, 2, 1, 2), (1, 2, 2, 1), (1, 3, 1, 1), (2, 3, 1, 1)],
               [(0, 0, 3, 1), (0, 1, 1, 1), (1, 1, 1, 1), (2, 1, 1, 1), (0, 2, 2, 2), (2, 2, 1, 1), (2, 3, 1, 1)]]
    for li, lay in enumerate(layouts):
        y = b.page(f"Vision Board Template {li + 1}", "Fill each space with pictures, words and dreams")
        gw, gh = (W - 80) / 3, (y - 40) / 4
        for k, (cx, cy, sw, sh) in enumerate(lay):
            x0, y0 = 40 + cx * gw, y - cy * gh
            c.setFillColor([A.OAT, A.BLUSH, A.SAGE, HexColor("#E7D8CB")][k % 4])
            c.roundRect(x0 + 5, y0 - sh * gh + 5, sw * gw - 10, sh * gh - 10, 14, stroke=0, fill=1)
            b.t(x0 + 18, y0 - 26, AREAS[k % len(AREAS)], 15, "Script", A.INK)
        b.end()
    # goals by area
    for half in (AREAS[:4], AREAS[4:]):
        y = b.page("My 2027 Goals", "One area at a time")
        bh = (y - 40) / 4
        for k, a in enumerate(half):
            yy = y - k * bh
            b.box(40, yy, W - 80, bh - 12, a, A.CREAM if k % 2 else HexColor("#FBF6F1"))
            for j, lab in enumerate(["My goal", "Why it matters", "First small step"]):
                b.t(60, yy - 48 - j * 26, lab, 9, "SansBold", A.MUTED)
                b.lines(160, yy - 50 - j * 26, W - 220, 1)
        b.end()
    tiles(b, "Word Cutouts", WORDS, 4, 5, "word")
    tiles(b, "Affirmation Cards", AFFIRMATIONS, 2, 5, "aff")
    tiles(b, "Quote Cutouts", QUOTES, 3, 4, "quote")
    # monthly intentions
    y = b.page("Monthly Intentions", "Look at your board on the first of every month")
    months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
    cw, ch = (W - 80) / 3, (y - 40) / 4
    for k, m in enumerate(months):
        x0, y0 = 40 + (k % 3) * cw, y - (k // 3) * ch
        b.box(x0 + 4, y0, cw - 8, ch - 10, m)
        b.lines(x0 + 16, y0 - 44, cw - 32, 3, 22)
    b.end()
    # bucket list
    y = b.page("2027 Bucket List", "50 things to do, see and try")
    for k in range(50):
        col, row = k // 25, k % 25
        x = 50 + col * (W - 100) / 2
        yy = y - row * ((y - 50) / 25)
        b.t(x, yy, f"{k + 1}.", 10, "Script", A.ROSE)
        b.lines(x + 22, yy - 2, (W - 100) / 2 - 40, 1)
    b.end()
    b.save()
    return b.n + 1


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print(suffix, build(out, size, suffix), "pages")
    print("cutouts", len(WORDS) + len(AFFIRMATIONS) + len(QUOTES))


if __name__ == "__main__":
    main()
