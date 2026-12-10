"""Product catalog: niches x templates -> unique sellable PDF packs."""
import re

NICHES = {
    "freelancer": ("Freelancer", ["Clients pipeline", "Invoices due", "Deep-work blocks"]),
    "student": ("Student", ["Assignments", "Exam countdown", "Study blocks"]),
    "fitness": ("Fitness", ["Workout", "Meals", "Water & sleep"]),
    "small-business": ("Small Business", ["Sales goals", "Expenses", "Marketing task"]),
    "mom": ("Busy Mom", ["Family schedule", "Meal plan", "Chores"]),
    "creator": ("Content Creator", ["Video ideas", "Publish schedule", "Analytics notes"]),
    "real-estate": ("Real Estate Agent", ["Leads", "Showings", "Follow-ups"]),
    "reseller": ("Online Reseller", ["Inventory", "Listings", "Shipping"]),
}
TEMPLATES = {
    "weekly-planner": ("Weekly Planner", 7),
    "habit-tracker": ("30-Day Habit Tracker", 30),
    "budget-sheet": ("Monthly Budget Sheet", 12),
    "goal-tracker": ("90-Day Goal Tracker", 13),
}

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def catalog(price_cents=500):
    items = []
    for nk, (nname, fields) in NICHES.items():
        for tk, (tname, rows) in TEMPLATES.items():
            items.append(dict(id=f"{nk}-{tk}", niche=nname, fields=fields, template=tk,
                              title=f"{nname} {tname} (Printable PDF)", rows=rows,
                              price=price_cents / 100))
    return items
