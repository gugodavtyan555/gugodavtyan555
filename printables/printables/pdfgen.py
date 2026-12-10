"""Generate printable PDF packs with reportlab."""
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

W, H = letter
INK, ACC, LINE = HexColor("#1f2937"), HexColor("#4f46e5"), HexColor("#d1d5db")
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

def _header(c, item, sub):
    c.setFillColor(ACC); c.rect(0, H - 70, W, 70, fill=1, stroke=0)
    c.setFillColor(HexColor("#ffffff")); c.setFont("Helvetica-Bold", 20)
    c.drawString(40, H - 42, f"{item['niche']} {sub}")
    c.setFillColor(INK)

def _lines(c, x, y, w, n, gap=24):
    c.setStrokeColor(LINE)
    for i in range(n):
        c.line(x, y - i * gap, x + w, y - i * gap)

def _weekly(c, item, page):
    _header(c, item, f"Weekly Planner - Week {page + 1}")
    c.setFont("Helvetica", 10); c.drawString(40, H - 90, "Week of: ____________    Top focus: ______________________")
    y = H - 120
    for d in DAYS:
        c.setFont("Helvetica-Bold", 11); c.drawString(40, y, d)
        _lines(c, 80, y - 2, W - 120, 2, 20); y -= 52
    c.setFont("Helvetica-Bold", 11); y -= 6
    for f in item["fields"]:
        c.drawString(40, y, f); _lines(c, 40, y - 16, W - 80, 2, 18); y -= 62

def _habit(c, item, page):
    _header(c, item, "30-Day Habit Tracker")
    x0, y = 40, H - 110
    c.setFont("Helvetica-Bold", 9)
    for d in range(30):
        c.drawString(190 + d * 12 - (3 if d >= 9 else 0), y + 6, str(d + 1))
    for r in range(18):
        yy = y - 16 - r * 24
        c.setStrokeColor(LINE); c.line(x0, yy - 4, 190, yy - 4)
        for d in range(30):
            c.rect(188 + d * 12, yy - 4, 10, 14, fill=0, stroke=1)
    c.setFont("Helvetica", 9); c.drawString(40, 50, "Tip: " + item["fields"][0] + " first - mark every day, never skip twice.")

def _budget(c, item, page):
    _header(c, item, "Monthly Budget Sheet")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(40, H - 100, "Month: __________   Income: __________   Savings goal: __________")
    heads = ["Category", "Planned", "Actual", "Diff"]
    xs = [40, 270, 370, 470]
    y = H - 140
    for x, h in zip(xs, heads): c.drawString(x, y, h)
    cats = item["fields"] + ["Rent / Mortgage", "Utilities", "Food", "Transport", "Insurance",
                             "Subscriptions", "Debt", "Savings", "Fun", "Other"]
    c.setFont("Helvetica", 10)
    for i, cat in enumerate(cats):
        yy = y - 26 - i * 30
        c.drawString(40, yy, cat); _lines(c, 40, yy - 6, W - 80, 1)
    c.setFont("Helvetica-Bold", 11); c.drawString(40, 60, "Total: ____________   Left over: ____________")

def _goal(c, item, page):
    _header(c, item, "90-Day Goal Tracker")
    c.setFont("Helvetica-Bold", 12); c.drawString(40, H - 100, "My 90-day goal: ___________________________________________")
    c.setFont("Helvetica", 10); c.drawString(40, H - 120, "Why it matters: ____________________________________________")
    y = H - 160
    for w in range(13):
        c.setFont("Helvetica-Bold", 10); c.drawString(40, y, f"Week {w + 1}")
        c.setFont("Helvetica", 9); c.drawString(100, y, "Milestone:"); _lines(c, 150, y - 2, 300, 1)
        c.rect(470, y - 4, 12, 12); c.drawString(488, y, "done"); y -= 44

PAGES = {"weekly-planner": (_weekly, 4), "habit-tracker": (_habit, 2),
         "budget-sheet": (_budget, 3), "goal-tracker": (_goal, 2)}

def make_pdf(item, path):
    fn, pages = PAGES[item["template"]]
    c = canvas.Canvas(path, pagesize=letter)
    c.setTitle(item["title"])
    for p in range(pages):
        fn(c, item, p); c.showPage()
    c.save()
    return pages
