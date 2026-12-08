"""Two printable planners: Meal Planner & Grocery List, and the 2027 Habit Tracker.

Usage: python3 printables_pdf.py <output_dir>
"""
import calendar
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
pdfmetrics.registerFont(TTFont("Serif", F + "DejaVuSerif-Bold.ttf"))

INK = HexColor("#2F3A36")
MUTED = HexColor("#7D8682")
LINE = HexColor("#D6DDD9")
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


class Book:
    def __init__(self, path, size, title, accent, soft):
        self.W, self.H = size
        self.c = canvas.Canvas(str(path), pagesize=size)
        self.c.setTitle(title)
        self.c.setAuthor("Penny & Plan")
        self.title, self.A, self.S = title, HexColor(accent), HexColor(soft)
        self.n = 0

    def head(self, t, sub=None):
        c, W, H = self.c, self.W, self.H
        c.setFillColor(self.S)
        c.rect(0, H - 92, W, 92, stroke=0, fill=1)
        c.setFillColor(self.A)
        c.rect(0, H - 96, W, 4, stroke=0, fill=1)
        size = 26
        while pdfmetrics.stringWidth(t, "Serif", size) > W - 100:
            size -= 1
        c.setFillColor(INK)
        c.setFont("Serif", size)
        c.drawString(44, H - 52, t)
        if sub:
            c.setFont("Body", 10.5)
            c.setFillColor(MUTED)
            c.drawString(44, H - 74, sub)
        return H - 120

    def end(self):
        self.n += 1
        self.c.setFont("Body", 7.5)
        self.c.setFillColor(MUTED)
        self.c.drawCentredString(self.W / 2, 20, f"{self.n} · {self.title} · penny-and-plan.pages.dev")
        self.c.showPage()

    def lines(self, x, y, w, n, step=22):
        self.c.setStrokeColor(LINE)
        self.c.setLineWidth(0.8)
        for i in range(n):
            self.c.line(x, y - i * step, x + w, y - i * step)

    def box(self, x, y, w, h, label=None, fill=False):
        c = self.c
        c.setStrokeColor(LINE)
        c.setLineWidth(1)
        if fill:
            c.setFillColor(self.S)
        c.roundRect(x, y - h, w, h, 8, stroke=1, fill=1 if fill else 0)
        if label:
            c.setFillColor(self.A)
            c.setFont("Bold", 10.5)
            c.drawString(x + 10, y - 17, label)

    def cover(self, big, sub, chips):
        c, W, H = self.c, self.W, self.H
        c.setFillColor(self.S)
        c.rect(0, 0, W, H, stroke=0, fill=1)
        c.setFillColor(self.A)
        c.circle(W * 0.85, H * 0.88, 120, stroke=0, fill=1)
        c.circle(W * 0.1, H * 0.12, 80, stroke=0, fill=1)
        c.setFillColor(white)
        c.roundRect(50, H * 0.34, W - 100, H * 0.36, 24, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Serif", 40)
        for i, ln in enumerate(big):
            c.drawCentredString(W / 2, H * 0.6 - i * 48, ln)
        c.setFont("Body", 14)
        c.setFillColor(MUTED)
        c.drawCentredString(W / 2, H * 0.6 - len(big) * 48 - 6, sub)
        c.setFont("Bold", 12)
        c.setFillColor(self.A)
        c.drawCentredString(W / 2, H * 0.6 - len(big) * 48 - 34, "  ·  ".join(chips))
        c.setFillColor(INK)
        c.drawCentredString(W / 2, 40, "Penny & Plan")
        c.showPage()


# ---------------- Meal planner
def meal_planner(out, size, suffix):
    b = Book(out / f"Meal-Planner-Grocery-List-{suffix}.pdf", size, "Meal Planner & Grocery List", "#E07A5F", "#FBEDE7")
    c, W, H = b.c, b.W, b.H
    b.cover(["Meal Planner", "& Grocery List"], "Plan the week, shop once, waste less", ["Weekly", "Monthly", "Grocery list", "Recipes"])
    # weekly plan
    y = b.head("Weekly Meal Plan", "Week of: ____________________")
    meals = ["Breakfast", "Lunch", "Dinner", "Snacks"]
    gx, colw = 44 + 76, (W - 88 - 76 - 150) / 4
    c.setFont("Bold", 10)
    for i, m in enumerate(meals):
        c.setFillColor(b.A)
        c.roundRect(gx + i * colw + 2, y - 20, colw - 4, 20, 6, stroke=0, fill=1)
        c.setFillColor(white)
        c.drawCentredString(gx + i * colw + colw / 2, y - 14, m)
    rh = (y - 60 - 40) / 7
    for d, day in enumerate(DAYS):
        yy = y - 26 - d * rh
        c.setFillColor(b.S)
        c.roundRect(44, yy - rh + 4, 70, rh - 6, 6, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Bold", 10)
        c.drawCentredString(79, yy - rh / 2 - 2, day[:3].upper())
        for i in range(4):
            b.box(gx + i * colw + 2, yy - 2, colw - 4, rh - 6)
    sx = W - 44 - 140
    b.box(sx, y, 140, y - 60, "Grocery list", True)
    b.lines(sx + 10, y - 40, 120, int((y - 80) / 20), 20)
    b.end()
    # grocery list
    y = b.head("Grocery List", "Tick items as they go in the cart")
    cats = ["Produce", "Meat & Fish", "Dairy & Eggs", "Bakery", "Pantry", "Frozen", "Drinks", "Household"]
    cw, ch = (W - 88 - 12) / 2, (y - 50) / 4
    for k, cat in enumerate(cats):
        x = 44 + (k % 2) * (cw + 12)
        yy = y - (k // 2) * ch
        b.box(x, yy, cw, ch - 10, cat, True)
        c.setStrokeColor(LINE)
        n = int((ch - 46) / 18)
        for i in range(n):
            ly = yy - 36 - i * 18
            c.rect(x + 12, ly - 2, 9, 9, stroke=1, fill=0)
            c.line(x + 28, ly - 3, x + cw - 12, ly - 3)
    b.end()
    # monthly plan
    y = b.head("Monthly Meal Plan", "Month: ____________________")
    cw, rh = (W - 88) / 7, (y - 50) / 5
    for d in range(7):
        c.setFillColor(b.A)
        c.roundRect(44 + d * cw + 2, y - 18, cw - 4, 18, 5, stroke=0, fill=1)
        c.setFillColor(white)
        c.setFont("Bold", 9)
        c.drawCentredString(44 + d * cw + cw / 2, y - 13, DAYS[d][:3].upper())
    for r in range(5):
        for d in range(7):
            b.box(44 + d * cw + 2, y - 22 - r * rh, cw - 4, rh - 4)
    b.end()
    # recipe cards
    y = b.head("Recipe Cards", "Two per page: cut along the middle")
    for k in range(2):
        top = y - k * (y - 40) / 2
        hh = (y - 40) / 2 - 14
        b.box(44, top, W - 88, hh)
        c.setFont("Bold", 12)
        c.setFillColor(b.A)
        c.drawString(58, top - 24, "Recipe:")
        c.setFont("Body", 10)
        c.setFillColor(MUTED)
        c.drawString(58, top - 44, "Serves: ______     Prep: ______     Cook: ______")
        c.setFillColor(b.A)
        c.setFont("Bold", 10.5)
        c.drawString(58, top - 68, "Ingredients")
        c.drawString(W / 2 - 20, top - 68, "Method")
        b.lines(58, top - 86, W / 2 - 100, int((hh - 96) / 20), 20)
        b.lines(W / 2 - 20, top - 86, W / 2 - 40, int((hh - 96) / 20), 20)
    b.end()
    # pantry inventory
    y = b.head("Pantry, Fridge & Freezer", "Know what you have before you shop")
    cw = (W - 88 - 24) / 3
    for k, t in enumerate(["Pantry", "Fridge", "Freezer"]):
        x = 44 + k * (cw + 12)
        b.box(x, y, cw, y - 50, t, True)
        b.lines(x + 10, y - 40, cw - 20, int((y - 100) / 20), 20)
    b.end()
    # meal ideas + budget
    y = b.head("Family Favourites & Grocery Budget", "Go-to meals for busy nights, and what you spend")
    hw = (W - 88 - 12) / 2
    for k, t in enumerate(["Quick dinners (under 30 min)", "Family favourites"]):
        x = 44 + k * (hw + 12)
        b.box(x, y, hw, (y - 60) / 2, t, True)
        b.lines(x + 10, y - 40, hw - 20, int(((y - 60) / 2 - 50) / 20), 20)
    by = y - (y - 60) / 2 - 14
    b.box(44, by, W - 88, by - 50, "Grocery budget tracker", True)
    cols = ["Week", "Budget", "Spent", "Difference", "Notes"]
    cwid = [(W - 108) * f for f in (0.14, 0.16, 0.16, 0.18, 0.36)]
    x = 54
    c.setFont("Bold", 10)
    c.setFillColor(INK)
    for t, w in zip(cols, cwid):
        c.drawString(x, by - 40, t)
        x += w
    b.lines(54, by - 62, W - 108, int((by - 120) / 22), 22)
    b.end()
    c.save()
    return b.n + 1


# ---------------- Habit tracker
def habit_tracker(out, size, suffix):
    b = Book(out / f"Habit-Tracker-2027-{suffix}.pdf", size, "2027 Habit Tracker", "#4F7CAC", "#E7EFF7")
    c, W, H = b.c, b.W, b.H
    b.cover(["2027", "Habit Tracker"], "Small daily habits, big results", ["12 monthly trackers", "Year in pixels", "Weekly"])
    # year in pixels
    y = b.head("2027 Year in Pixels", "Colour one square a day: how did today feel?")
    cell = min((W - 88 - 30) / 12, (y - 110) / 31)
    x0 = 44 + 30
    c.setFont("Bold", 8)
    for m in range(12):
        c.setFillColor(b.A)
        c.drawCentredString(x0 + m * cell + cell / 2, y - 10, calendar.month_abbr[m + 1][0])
    for d in range(31):
        c.setFillColor(MUTED)
        c.setFont("Body", 7.5)
        c.drawRightString(x0 - 6, y - 26 - d * cell + cell / 2 - 6, str(d + 1))
        for m in range(12):
            if d < calendar.monthrange(2027, m + 1)[1]:
                c.setStrokeColor(LINE)
                c.rect(x0 + m * cell + 1, y - 18 - (d + 1) * cell + 1, cell - 2, cell - 2, stroke=1, fill=0)
    ky = y - 24 - 31 * cell - 18
    for i, (col, lab) in enumerate((("#F6BD60", "Great"), ("#84A59D", "Good"), ("#A3C4F3", "Okay"), ("#F28482", "Hard"), ("#B8B8D1", "Tired"))):
        c.setFillColor(HexColor(col))
        c.rect(44 + i * 100, ky, 14, 14, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("Body", 10)
        c.drawString(64 + i * 100, ky + 3, lab)
    b.end()
    # monthly trackers
    for m in range(1, 13):
        days = calendar.monthrange(2027, m)[1]
        y = b.head(f"{calendar.month_name[m]} 2027", "Write a habit on each line, then colour a square every day you do it")
        hw = 120
        cell = (W - 88 - hw - 34) / days
        x0 = 44 + hw
        c.setFont("Bold", 6.5 if cell < 14 else 7.5)
        for d in range(days):
            wd = calendar.weekday(2027, m, d + 1)
            c.setFillColor(b.A if wd >= 5 else MUTED)
            c.drawCentredString(x0 + d * cell + cell / 2, y - 6, "MTWTFSS"[wd])
            c.drawCentredString(x0 + d * cell + cell / 2, y - 16, str(d + 1))
        c.drawCentredString(W - 44 - 17, y - 16, "Total")
        rows = 14
        rh = min(cell + 8, (y - 200) / rows)
        for r in range(rows):
            yy = y - 24 - r * rh
            c.setFillColor(b.S)
            c.roundRect(44, yy - rh + 3, hw - 6, rh - 4, 5, stroke=0, fill=1)
            c.setStrokeColor(LINE)
            for d in range(days):
                c.rect(x0 + d * cell + 1, yy - rh + 3, cell - 2, rh - 4, stroke=1, fill=0)
            c.rect(W - 44 - 30, yy - rh + 3, 26, rh - 4, stroke=1, fill=0)
        ny = y - 24 - rows * rh - 16
        hw2 = (W - 88 - 12) / 2
        for k, t in enumerate(["Goals this month", "Notes & wins"]):
            b.box(44 + k * (hw2 + 12), ny, hw2, ny - 44, t, True)
            b.lines(54 + k * (hw2 + 12), ny - 38, hw2 - 20, max(1, int((ny - 90) / 20)), 20)
        b.end()
    # weekly
    y = b.head("Weekly Habit Tracker", "Week of: ____________________  (print one for every week)")
    cw = (W - 88 - 180) / 7
    c.setFont("Bold", 10)
    for d in range(7):
        c.setFillColor(b.A)
        c.roundRect(44 + 180 + d * cw + 2, y - 20, cw - 4, 20, 6, stroke=0, fill=1)
        c.setFillColor(white)
        c.drawCentredString(44 + 180 + d * cw + cw / 2, y - 14, DAYS[d][:3])
    for r in range(12):
        yy = y - 28 - r * 40
        c.setFillColor(b.S)
        c.roundRect(44, yy - 34, 172, 32, 6, stroke=0, fill=1)
        for d in range(7):
            c.setStrokeColor(LINE)
            c.circle(44 + 180 + d * cw + cw / 2, yy - 18, 11, stroke=1, fill=0)
    b.end()
    # ideas
    y = b.head("Habit Ideas", "Pick 3 to 5 to start. Add more when they feel easy.")
    ideas = {"Health": ["Drink 8 glasses of water", "Walk 8,000 steps", "Stretch for 10 minutes", "In bed by 10:30", "Eat a vegetable with every meal"],
             "Mind": ["Read 10 pages", "Journal for 5 minutes", "No phone the first hour", "Meditate", "Learn something new"],
             "Money": ["Log every expense", "No-spend day", "Pack lunch", "Check the budget weekly", "Save $5"],
             "Home": ["Make the bed", "10-minute tidy", "Dishes done before bed", "Plan tomorrow", "Laundry day"]}
    cw = (W - 88 - 12) / 2
    for k, (cat, items) in enumerate(ideas.items()):
        x = 44 + (k % 2) * (cw + 12)
        yy = y - (k // 2) * 200
        b.box(x, yy, cw, 186, cat, True)
        c.setFont("Body", 11)
        c.setFillColor(INK)
        for i, it in enumerate(items):
            c.drawString(x + 14, yy - 44 - i * 27, "○  " + it)
    b.end()
    c.save()
    return b.n + 1


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print(suffix, "meal", meal_planner(out, size, suffix), "habit", habit_tracker(out, size, suffix))


if __name__ == "__main__":
    main()
