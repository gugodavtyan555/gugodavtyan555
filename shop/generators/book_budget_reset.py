"""Ebook: The 30-Day Budget Reset. One small task a day for a month, plus worksheets.

Usage: python3 book_budget_reset.py <output_dir>
"""
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4, letter

import ebook_render as R

TITLE = "The 30-Day Budget Reset"
SUB = "One small step a day to take control of your money\nWorkbook edition · 30 daily tasks + worksheets"

DAYS = [
    # (title, why, steps, tip)
    ("Pick your why", "A budget is easier to keep when you know what it is for. Saving for a home, sleeping without money worry, "
     "paying off a card, giving your kids a calmer December: write it down in one sentence.",
     ["Write your money 'why' in one sentence.", "Write what will be different in 12 months if this works.",
      "Put the sentence somewhere you will see it every day (phone lock screen, fridge, mirror)."],
     "Keep it personal and concrete. 'Have $1,000 for emergencies so a car repair is not a crisis' works better than 'be good with money'."),
    ("Gather every account", "You can't plan what you can't see. Today is only about collecting, not judging.",
     ["List every bank account, card, loan, savings and investment account.", "Write the current balance next to each one.",
      "Note the login or app for each, so the next 29 days are quick."],
     "Use the Accounts worksheet at the back of this book."),
    ("Find your real take-home pay", "Your budget runs on the money that actually lands in your account, not your salary.",
     ["Look at your last two or three pay deposits.", "If your income changes, use your lowest normal month as your budget number.",
      "Add any regular extra income (child support, side job) only if it is reliable."],
     "Freelancers: pay yourself a fixed 'salary' from your business account each month and budget from that."),
    ("List your fixed bills", "Fixed bills are the costs that are the same (or almost) every month: rent or mortgage, insurance, phone, "
     "internet, loan minimums, childcare, subscriptions.",
     ["List every fixed bill with its amount and due date.", "Add up the total.",
      "Subtract it from your take-home pay. This is what's left for everything else."],
     "If the number left over scares you, that's okay. It is the most useful number in this whole book."),
    ("Download 90 days of transactions", "Your bank statements show what you really spend, which is usually different from what we think we spend.",
     ["Download or open the last three months of statements for every account and card.",
      "Highlight or tag every transaction with a category: groceries, eating out, transport, shopping, kids, health, fun, other.",
      "Don't change anything yet. Just look."],
     "A spreadsheet makes this faster: paste the transactions in and sort by description."),
    ("Total your categories", "Now turn yesterday's tags into monthly averages.",
     ["Add up each category over the three months and divide by three.", "Write the averages in the Spending Audit worksheet.",
      "Circle the three biggest categories after your fixed bills."],
     "Most people are surprised by one category. That surprise is where your extra money will come from."),
    ("Spot the leaks", "Leaks are small, repeated costs you don't really value: unused subscriptions, delivery fees, impulse buys, "
     "bank fees, the third streaming service.",
     ["Go through your transactions and mark every cost you wouldn't miss.", "Add them up per month.",
      "Pick the three easiest to stop and stop them today."],
     "Cancel by doing, not by planning: open the app or call now, while you're motivated."),
    ("Choose your budget style", "There is no single right way to budget. Pick the one that matches how you think.",
     ["<b>50/30/20:</b> 50% needs, 30% wants, 20% savings and extra debt payments. Simple and flexible.",
      "<b>Zero-based:</b> give every dollar a job until income minus plan equals zero. Detailed and powerful.",
      "<b>Pay yourself first:</b> automate savings on payday, then spend the rest freely. Low effort.",
      "Pick one and write it at the top of your plan."],
     "If you've tried budgeting before and quit, start with 'pay yourself first'. It needs the least daily attention."),
    ("Build your first plan", "Today you write the plan for next month.",
     ["Start with take-home pay.", "Subtract fixed bills.", "Set a limit for each everyday category, starting from your real averages.",
      "Put whatever is left into savings or extra debt payment. If you are short, move on to Day 10."],
     "Round up your limits a little. A budget that's slightly generous and kept beats a strict one that breaks in week two."),
    ("Close the gap", "If your plan doesn't balance, you have three levers: spend less, earn more, or change the timeline of a goal.",
     ["Pick one category to cut by 10–20%.", "List two ways to earn a little extra this month (overtime, selling unused items, a side gig).",
      "If a goal is squeezing you, push its date back instead of giving up."],
     "Small, boring cuts in big categories (groceries, eating out) usually beat painful cuts in small ones."),
    ("Start a starter emergency fund", "Without a small cushion, the first surprise bill sends you back to the credit card.",
     ["Open a separate savings account (or a 'bucket' in your bank app) called Emergency Fund.",
      "Choose a first target: $500 or $1,000 is a great start.", "Move any amount in today, even $10."],
     "Keep it separate from your everyday account so you don't see it as spending money."),
    ("Set up sinking funds", "Sinking funds are small monthly savings for costs you know are coming: car repairs, birthdays, holidays, "
     "annual subscriptions, school costs.",
     ["List irregular costs from the last 12 months.", "Divide each by 12.", "Add these monthly amounts to your plan as savings lines."],
     "Example: $600 of Christmas gifts is $50 a month. December stops being a shock."),
    ("Automate the boring parts", "Every decision you don't have to make is one you can't get wrong.",
     ["Schedule automatic transfers to savings on payday.", "Set up autopay for fixed bills (at least the minimums).",
      "Turn on balance alerts for your everyday account."],
     "Automate on payday, not at the end of the month, when nothing is left."),
    ("Make a spending tracker you'll use", "Tracking only works if it's quick. Choose the method you'll still use in three months.",
     ["Pick one: a spreadsheet, your bank app's categories, or a paper tracker on the fridge.",
      "Track every purchase for the next 7 days.", "Set a daily 2-minute reminder."],
     "A shared spreadsheet works well for couples: both of you can add expenses from your phones."),
    ("Week 2 check-in", "Two weeks in. Time for a short, honest review.",
     ["Compare what you've spent so far with your plan.", "Move money between categories if one is overspent.",
      "Write one thing that went well and one thing to change."],
     "Moving money between categories is not failure. It's the budget working."),
    ("Plan your meals", "Food is usually the biggest flexible cost. A simple meal plan cuts it without eating worse.",
     ["Plan five dinners for the week, using what you already have first.", "Write a grocery list from the plan and stick to it.",
      "Plan one 'leftovers' night."],
     "Shop once a week. Every extra trip to the store is an extra chance to spend."),
    ("Try a no-spend day", "A no-spend day shows you how many purchases are habits rather than needs.",
     ["Choose a day this week to spend nothing except fixed bills.", "Notice when you feel the urge to buy something and why.",
      "Write the urges down and look at them tomorrow."],
     "Most urges pass within a day. The ones that don't might be worth planning for."),
    ("Review your subscriptions again", "Subscriptions grow back like weeds. Free trials quietly become monthly charges.",
     ["List every subscription and its monthly cost.", "Ask: did I use this in the last 30 days?",
      "Cancel or pause anything you didn't."],
     "Rotate streaming services: keep one at a time and switch every few months."),
    ("Lower one bill", "A 10-minute phone call can save hundreds a year.",
     ["Pick one bill: phone, internet, insurance or a loan rate.", "Check what new customers are offered.",
      "Call and ask for a better price or a loyalty discount."],
     "Be polite and specific: 'I've been a customer for 4 years and I've seen this offer for new customers. Can you match it?'"),
    ("Sell something", "Most homes have money sitting in cupboards.",
     ["Find three things you don't use (clothes, electronics, baby gear, furniture).", "List them online today.",
      "Put the money straight into your emergency fund or debt."],
     "Price slightly below similar listings to sell quickly."),
    ("Make a debt list", "If you have debt, you need a plan for it, not just minimum payments.",
     ["List each debt with balance, interest rate and minimum payment.",
      "Order them smallest balance first (snowball) or highest rate first (avalanche).", "Choose one extra amount to pay each month."],
     "Avalanche saves the most interest; snowball gives you quick wins. The one you stick with is the right one."),
    ("Talk about money", "Money plans work better when the people you live with are part of them.",
     ["Share your 'why' from Day 1 with your partner or family.", "Agree on one shared goal and one rule (for example: 'we talk before any purchase over $100').",
      "Give kids a small, simple role, like a savings jar."],
     "Keep it short and kind. A 15-minute weekly money date is better than one big argument."),
    ("Week 3 check-in", "Three weeks done. This is usually where motivation dips, so make it easy.",
     ["Update your tracker.", "Look at your savings and debt numbers compared with Day 2.", "Celebrate one win, however small."],
     "Progress you can see keeps you going. Colour in a savings tracker or tick a debt chart."),
    ("Plan for fun", "A budget with no fun in it won't last.",
     ["Give yourself a 'fun money' amount each month, no questions asked.", "Plan one free or low-cost fun thing this week.",
      "Write a list of 10 free things you enjoy."],
     "Fun money also protects the rest of your plan. It's the release valve."),
    ("Set your 3 goals", "Now that the basics work, look further ahead.",
     ["Write three money goals for the next 12 months, each with a number and a date.",
      "Turn each into a monthly amount.", "Add those amounts to next month's plan."],
     "Example: '$3,000 emergency fund by December' becomes $250 a month."),
    ("Prepare for irregular months", "Some months are expensive: holidays, back-to-school, insurance renewals.",
     ["Mark the expensive months for the next year on a calendar.", "Check your sinking funds cover them.",
      "Adjust the monthly amounts if not."],
     "Look at last year's statements for the months that hurt most."),
    ("Protect yourself", "A budget can be wiped out by one big unexpected event.",
     ["Check you have the insurance you need (health, home or renters, car).", "Make sure important documents are in one safe place.",
      "Write down where your accounts are for someone you trust."],
     "This is not exciting, but it's the step that keeps the other 29 safe."),
    ("Build a weekly money routine", "Fifteen minutes a week keeps your budget alive.",
     ["Pick a day and time (Sunday evening works for many people).", "Routine: update tracker, check balances, look at next week's bills.",
      "Put it in your calendar as a repeating event."],
     "Pair it with something you enjoy: coffee, music, a favourite snack."),
    ("Plan next month", "Use everything you learned to write a better plan.",
     ["Start from this month's real numbers, not the plan.", "Adjust categories that were too tight or too loose.",
      "Raise savings or debt payments by any amount you can, even $20."],
     "Every month the plan gets more accurate. By month three it will feel easy."),
    ("Look back and celebrate", "You did it: 30 days of paying attention to your money.",
     ["Compare your Day 2 balances with today.", "Write the three biggest things you learned.",
      "Choose a small, budget-friendly way to celebrate."],
     "Keep this workbook. Repeat the reset every January, or whenever life changes."),
]


def blocks():
    out = [("h1", "Before you start", ""),
           ("p", "Most budgets fail for the same reasons: they are too strict, too complicated, or built on numbers we wish were true. "
                 "This workbook takes a different approach. For 30 days you'll do one small task a day, usually 10 to 20 minutes. "
                 "Each step builds on the last, and by the end you'll have a budget built on your real numbers, a starter emergency fund, "
                 "a plan for your debt, and a weekly routine that keeps it all working."),
           ("h2", "How to use this workbook"),
           ("bullets", ["Do one day at a time. If you miss a day, just continue the next day. There's no need to start over.",
                        "Use the worksheets at the back. Print extra copies if you need them.",
                        "Be honest, not perfect. The goal is to see clearly, not to feel bad.",
                        "If you share money with a partner, try to do the reset together."]),
           ("tip", "<b>Note:</b> this workbook is general education, not personal financial, legal or tax advice. "
                   "For decisions about debt relief, investments or taxes, talk to a qualified professional."),
           ("h2", "Your 30-day checklist"),
           ("check", [f"Day {i}: {d[0]}" for i, d in enumerate(DAYS[:15], 1)]),
           ("check", [f"Day {i}: {d[0]}" for i, d in enumerate(DAYS[15:], 16)])]
    weeks = {1: "Week 1: See where you are", 8: "Week 2: Build the plan", 15: "Week 3: Find more money", 22: "Week 4: Make it last"}
    for i, (title, why, steps, tip) in enumerate(DAYS, 1):
        if i in weeks:
            out += [("h1", weeks[i], ""), ("p", {1: "This week is about collecting information: your accounts, your income, your bills and your real spending. No changes yet.",
                                                8: "This week you turn what you learned into a plan you can actually follow.",
                                                15: "This week is about finding extra money without making life miserable.",
                                                22: "The last stretch: goals, protection and a routine that keeps your budget alive."}[i])]
        out += [("pagebreak",), ("h2", f"Day {i} · {title}"), ("p", why), ("steps", steps), ("tip", tip),
                ("lines", "What I did today", 7), ("lines", "Numbers to remember", 5), ("check", ["Done!"])]
    out += [("h1", "Worksheets", ""), ("p", "Print as many copies as you need.")]
    out += [("h2", "Accounts"), ("table", ["Account", "Type", "Balance", "Interest rate", "Notes"], [[""] * 5 for _ in range(10)], [0.26, 0.16, 0.16, 0.16, 0.26])]
    out += [("h2", "Fixed bills"), ("table", ["Bill", "Amount", "Due date", "Autopay?", "Can it be lower?"], [[""] * 5 for _ in range(12)], [0.3, 0.15, 0.15, 0.15, 0.25])]
    out += [("pagebreak",), ("h2", "Spending audit (3-month averages)"),
            ("table", ["Category", "Month 1", "Month 2", "Month 3", "Average", "New limit"],
             [[c, "", "", "", "", ""] for c in ["Groceries", "Eating out", "Transport", "Shopping", "Kids", "Health", "Personal care",
                                                 "Entertainment", "Subscriptions", "Gifts", "Pets", "Other"]], [0.24, 0.14, 0.14, 0.14, 0.17, 0.17])]
    out += [("h2", "50/30/20 check"),
            ("table", ["", "Target %", "Target $", "My actual $", "My %"],
             [["Needs", "50%", "", "", ""], ["Wants", "30%", "", "", ""], ["Savings & extra debt", "20%", "", "", ""], ["Total", "100%", "", "", ""]],
             [0.28, 0.14, 0.18, 0.2, 0.2])]
    out += [("pagebreak",), ("h2", "Sinking funds"),
            ("table", ["What for", "Yearly cost", "÷ 12 = monthly", "Saved so far"], [[""] * 4 for _ in range(10)], [0.34, 0.2, 0.24, 0.22])]
    out += [("h2", "Debt list"),
            ("table", ["Debt", "Balance", "Rate", "Minimum", "Order"], [[""] * 5 for _ in range(8)], [0.32, 0.18, 0.14, 0.18, 0.18])]
    out += [("pagebreak",), ("h2", "Monthly plan"),
            ("table", ["Line", "Planned", "Actual", "Difference"],
             [[x, "", "", ""] for x in ["Take-home pay", "Fixed bills", "Groceries", "Transport", "Eating out", "Shopping", "Kids",
                                         "Fun money", "Sinking funds", "Emergency fund", "Extra debt payment", "Other", "Left over (should be 0)"]],
             [0.4, 0.2, 0.2, 0.2])]
    out += [("h2", "No-spend challenge"), ("table", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], [[""] * 7 for _ in range(5)], [1 / 7] * 7)]
    out += [("h1", "What's next?", ""),
            ("p", "Repeat the weekly routine from Day 27 and plan each month from your real numbers. Every few months, do a quick version "
                  "of the reset: check subscriptions, call one bill provider, update your goals."),
            ("p", "If you'd like the maths done for you, the Penny & Plan Monthly Budget Planner and Debt Payoff Planner spreadsheets "
                  "follow the same steps as this workbook: budget vs. actual by category, sinking funds, and a month-by-month debt payoff plan. "
                  "Find them at penny-and-plan.pages.dev."),
            ("tip", "Thank you for reading. If this workbook helped, a short review on the product page helps other readers find it.")]
    return out


def art(c, W, H, A, S):
    from reportlab.lib.colors import HexColor, white
    x0, y0, cw = W * 0.2, H * 0.12, W * 0.6
    cell = cw / 6
    c.setFillColor(white)
    c.roundRect(x0 - 18, y0 - 18, cw + 36, cell * 5 + 70, 18, stroke=0, fill=1)
    c.setFillColor(A)
    c.setFont("Bold", 13)
    c.drawString(x0, y0 + cell * 5 + 22, "30 DAYS")
    accents = [HexColor(x) for x in ("#F4A261", "#E9C46A", "#2A9D8F", "#E76F51")]
    for k in range(30):
        r, col = divmod(k, 6)
        x, y = x0 + col * cell, y0 + (4 - r) * cell
        done = k < 18
        c.setFillColor(S if not done else accents[k % 4])
        c.roundRect(x + 4, y + 4, cell - 8, cell - 8, 8, stroke=0, fill=1)
        c.setFillColor(white if done else A)
        c.setFont("Bold", 12)
        c.drawCentredString(x + cell / 2, y + cell / 2 - 4, "✓" if done else str(k + 1))


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        n = R.build(out / f"30-Day-Budget-Reset-{suffix}.pdf", size, TITLE, SUB, blocks(), "#2F7D5B", "#E8F3EE", art=art, kicker="EBOOK + WORKBOOK")
        print(suffix, n, "pages")


if __name__ == "__main__":
    main()
