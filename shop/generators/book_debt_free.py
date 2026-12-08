"""Ebook: Debt-Free in 12 Months: A Step-by-Step Workbook.

The worked example uses the same numbers as the site's snowball vs. avalanche guide (Debt Payoff Planner sample data).
Usage: python3 book_debt_free.py <output_dir>
"""
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4, letter

import ebook_render as R

TITLE = "Debt-Free in 12 Months"
SUB = "A step-by-step workbook to pay off credit cards and loans faster\nPlan · method · monthly check-ins · trackers"


def blocks():
    b = [("h1", "Welcome", ""),
         ("p", "If you're reading this, debt is probably taking up more space in your head than you'd like. Maybe it's one credit card that "
               "never seems to shrink, or a mix of cards, a car loan and a medical bill. This workbook gives you a clear, step-by-step plan "
               "for the next 12 months: know your numbers, choose a payoff method, find extra money, and check in every month."),
         ("p", "Twelve months is a goal, not a promise. Depending on your income and how much you owe, you may be debt-free in a year, or you "
               "may make a huge dent and finish soon after. Either way, a year from now you will owe much less, pay less interest, and feel in control."),
         ("tip", "<b>Important:</b> this workbook is general education, not personal financial, legal or tax advice. If you are behind on payments, "
                 "facing collections, or thinking about bankruptcy or debt settlement, talk to a non-profit credit counsellor or a qualified professional."),
         ("h2", "How this workbook works"),
         ("steps", ["Chapters 1–8 walk you through the plan. Read one chapter a day or one a week.",
                    "Fill in the worksheets as you go. Print extra copies if you need them.",
                    "Use the 12 monthly check-in pages to track progress and adjust.",
                    "Colour in the trackers at the back every time you pay off another chunk."]),

         ("h1", "Know exactly what you owe"),
         ("p", "The first step is the one most people avoid: writing every debt down in one place. It can feel uncomfortable, but it's also a "
               "relief. A list is something you can work with. A vague cloud of worry isn't."),
         ("h2", "What to collect"),
         ("bullets", ["The current balance of every credit card, loan, buy-now-pay-later plan, overdraft and medical bill.",
                      "The interest rate (APR) of each one. It's on your statement or in your app.",
                      "The minimum monthly payment and the due date.",
                      "Any promotional rates and the date they end."]),
         ("h2", "Your debt list"),
         ("table", ["Debt", "Balance", "APR", "Minimum", "Due date"], [[""] * 5 for _ in range(8)], [0.32, 0.17, 0.13, 0.17, 0.21]),
         ("h2", "Three numbers to know"),
         ("bullets", ["<b>Total debt:</b> add up all the balances.",
                      "<b>Total minimums:</b> add up all the minimum payments. This is what you must pay each month.",
                      "<b>Interest per month:</b> for each debt, balance × APR ÷ 12. Add them up. This is what debt costs you every month."]),
         ("tip", "Example: a $4,200 card at 22.9% APR costs about $4,200 × 0.229 ÷ 12 = $80 a month in interest. Seeing that number is often the moment people decide to act."),

         ("h1", "Find your extra payment"),
         ("p", "Minimum payments keep you in debt for years, because most of each payment goes to interest. The single most powerful thing you "
               "can do is pay a fixed <b>extra</b> amount every month on top of the minimums. Even $100 extra makes a big difference."),
         ("h2", "Where extra money comes from"),
         ("bullets", ["<b>Your spending:</b> go through three months of statements and list costs you wouldn't miss. Subscriptions, delivery fees and impulse buys add up fast.",
                      "<b>Your bills:</b> call your phone, internet and insurance providers and ask for a better rate.",
                      "<b>Your stuff:</b> sell things you don't use. Put every dollar straight on your debt.",
                      "<b>Your income:</b> overtime, a raise, a side job or seasonal work, even for a few months.",
                      "<b>Windfalls:</b> tax refunds, bonuses and gifts. Decide in advance that at least half goes to debt."]),
         ("h2", "My extra payment"),
         ("table", ["Source", "Amount per month"], [["Cuts from spending", ""], ["Lower bills", ""], ["Extra income", ""], ["Other", ""], ["<b>Total extra payment</b>", ""]], [0.6, 0.4]),
         ("tip", "Pick a number you can keep paying every month, not your best month. You can always add more."),

         ("h1", "Choose your payoff method"),
         ("p", "Both popular methods work the same way: pay the minimum on every debt, then put your whole extra payment on one target debt. "
               "When that debt is gone, its minimum payment 'rolls over' to the next target, so your payments grow like a snowball."),
         ("bullets", ["<b>Debt snowball:</b> target the smallest balance first. You get quick wins that keep you motivated.",
                      "<b>Debt avalanche:</b> target the highest interest rate first. You pay the least interest overall."]),
         ("h2", "A worked example"),
         ("p", "Five debts, with $250 extra each month on top of the minimums:"),
         ("table", ["Debt", "Balance", "APR", "Minimum"],
          [["Credit card A", "$4,200", "22.9%", "$110"], ["Credit card B", "$1,350", "18.5%", "$40"], ["Car loan", "$9,800", "6.9%", "$245"],
           ["Student loan", "$15,400", "5.0%", "$170"], ["Medical bill", "$620", "0%", "$50"]], [0.34, 0.22, 0.2, 0.24]),
         ("table", ["", "Minimums only", "Snowball + $250", "Avalanche + $250"],
          [["Months to debt-free", "63", "41", "41"], ["Total interest", "$7,008", "$3,905", "$3,766"], ["First debt gone", "Month 13", "Month 3", "Month 13"]],
          [0.31, 0.23, 0.23, 0.23]),
         ("p", "The extra $250 a month saves almost two years and over $3,000 in interest. The avalanche saves a little more interest; the "
               "snowball clears the medical bill in month 3, which many people find hugely motivating."),
         ("h2", "Which one should you choose?"),
         ("bullets", ["Choose <b>avalanche</b> if your rates are very different and the high-rate debt is large.",
                      "Choose <b>snowball</b> if you have several small balances or you've struggled to stay motivated before.",
                      "If two debts have similar rates, start with the smaller one. You get the early win at almost no cost."]),
         ("h2", "My payoff order"),
         ("table", ["Order", "Debt", "Balance", "Target date"], [[str(i), "", "", ""] for i in range(1, 9)], [0.14, 0.4, 0.22, 0.24]),

         ("h1", "Build a small safety net first"),
         ("p", "It sounds backwards to save while you have debt. But without a small cushion, the first car repair or vet bill goes straight "
               "back on a credit card and undoes months of work."),
         ("steps", ["Open a separate savings account and call it 'Emergency'.",
                    "Save a starter fund of $500 to $1,000 before you start paying extra on debt (or alongside it, if your rates are very high).",
                    "Only use it for real emergencies: urgent, necessary and unexpected.",
                    "If you use it, refill it before going back to extra debt payments."]),
         ("tip", "Once you're debt-free, grow this fund to three to six months of essential expenses."),
         ("h2", "Stop adding new debt"),
         ("bullets", ["Remove saved cards from online shops and apps.", "Use a debit card or cash for everyday spending.",
                      "Plan big yearly costs (holidays, birthdays, car insurance) with monthly sinking funds.",
                      "Wait 48 hours before any non-essential purchase over $50."]),

         ("h1", "Lower your interest"),
         ("p", "Every percentage point of interest you remove means more of your payment goes to the balance. Here are common options to "
               "look into. Each has pros and cons, so read the terms carefully."),
         ("bullets", ["<b>Ask for a lower rate.</b> Call your card issuer, mention your payment history and ask. It costs nothing to try.",
                      "<b>Balance transfer card.</b> Some cards offer a low or 0% intro rate on transferred balances. Watch for transfer fees, "
                      "the date the promo ends, and don't use the old card again.",
                      "<b>Consolidation loan.</b> A fixed-rate personal loan can replace several high-rate cards. It only helps if the rate is "
                      "lower and you stop using the cards.",
                      "<b>Non-profit credit counselling.</b> A debt management plan may lower rates and combine payments."]),
         ("tip", "Be careful with companies that promise to 'erase' debt or ask for large upfront fees. When in doubt, ask a non-profit credit counsellor."),

         ("h1", "Automate and track"),
         ("p", "The plan works when it runs without you having to remember it."),
         ("steps", ["Set autopay for every minimum payment, a few days before the due date.",
                    "Schedule your extra payment on payday, to your current target debt.",
                    "Write the date and new balance of each debt once a month.",
                    "Colour in the trackers at the back of this book as balances fall."]),
         ("tip", "A debt payoff spreadsheet does the maths for you: it shows your debt-free date, the total interest and the month each debt disappears, and updates when you change the extra amount."),

         ("h1", "Stay motivated"),
         ("p", "Paying off debt is a long game. Motivation goes up and down, so build in things that keep you going."),
         ("bullets", ["Celebrate every debt you pay off with a small, budget-friendly treat.",
                      "Tell one person about your goal and update them monthly.",
                      "Keep a 'why' note somewhere you'll see it: what you'll do with the money you used to send to lenders.",
                      "Give yourself a small 'fun money' amount each month so the plan feels livable.",
                      "Look at how far you've come, not just how far there is to go."]),
         ("h2", "My reasons"),
         ("lines", "Why I want to be debt-free", 5),
         ("lines", "What I'll do with the money when the debt is gone", 5),

         ("h1", "When things go wrong"),
         ("p", "Life happens: a job change, an illness, a big unexpected bill. Here's how to handle setbacks without giving up."),
         ("bullets", ["<b>Pause, don't quit.</b> Drop back to minimum payments for a month or two and keep the plan in place.",
                      "<b>Use your emergency fund</b> for the emergency, then rebuild it.",
                      "<b>Call your lenders early</b> if you can't pay the minimum. Many offer hardship programmes.",
                      "<b>Re-plan.</b> Update your debt list and timeline. A later date is still progress.",
                      "<b>Get help.</b> A non-profit credit counsellor can review your situation for free or at low cost."]),

         ("h1", "Monthly check-ins", "")]
    for m in range(1, 13):
        b += [("pagebreak",), ("h2", f"Month {m} check-in"),
              ("table", ["Debt", "Start balance", "Paid this month", "End balance"], [[""] * 4 for _ in range(6)], [0.34, 0.22, 0.22, 0.22]),
              ("table", ["", "This month"], [["Total paid to debt", ""], ["Total interest charged", ""], ["Total debt left", ""],
                                              ["Emergency fund balance", ""]], [0.6, 0.4]),
              ("lines", "What went well", 3), ("lines", "What I'll change next month", 3)]
    b += [("h1", "Trackers", ""),
          ("p", "Write a debt name above each tracker and colour in one box for every 10% you pay off."),
          ("table", ["Debt", "10%", "20%", "30%", "40%", "50%", "60%", "70%", "80%", "90%", "100%"],
           [[""] * 11 for _ in range(8)], [0.2] + [0.08] * 10),
          ("h2", "Total debt countdown"),
          ("p", "Write your starting total in the first box, then a new total every month."),
          ("table", ["Start", "M1", "M2", "M3", "M4", "M5", "M6"], [[""] * 7], [1 / 7] * 7),
          ("table", ["M7", "M8", "M9", "M10", "M11", "M12", "Debt-free!"], [[""] * 7], [1 / 7] * 7),
          ("h1", "After the last payment", ""),
          ("p", "Congratulations, you did it! Here's how to make sure you never go back:"),
          ("steps", ["Keep paying the same total amount, but now to yourself: grow your emergency fund to 3–6 months of expenses.",
                     "Start or increase retirement savings.", "Save for the next car or big purchase in cash with a sinking fund.",
                     "Keep the budget habits that got you here."]),
          ("p", "If you'd like the calculations done for you, the Penny & Plan Debt Payoff Planner spreadsheet compares snowball and avalanche "
                "with your own numbers, shows the month each debt is paid off, and updates instantly. Find it at penny-and-plan.pages.dev."),
          ("tip", "Thank you for reading. If this workbook helped, a short review on the product page helps others find it.")]
    return b


def art(c, W, H, A, S):
    from reportlab.lib.colors import HexColor, white
    x0, y0, cw, ch = W * 0.16, H * 0.12, W * 0.68, H * 0.3
    c.setFillColor(white)
    c.roundRect(x0 - 20, y0 - 30, cw + 40, ch + 70, 18, stroke=0, fill=1)
    n = 12
    bw = cw / n
    for k in range(n):
        h = ch * 0.92 * (1 - k / n) ** 1.3 + 4
        c.setFillColor(HexColor("#F4A261") if k < n - 1 else HexColor("#2A9D8F"))
        c.roundRect(x0 + k * bw + 4, y0, bw - 8, h, 4, stroke=0, fill=1)
        c.setFillColor(A)
        c.setFont("Body", 7.5)
        c.drawCentredString(x0 + k * bw + bw / 2, y0 - 14, f"M{k + 1}")
    c.setFillColor(HexColor("#2A9D8F"))
    c.roundRect(x0 + cw - 92, y0 + ch * 0.6, 92, 40, 12, stroke=0, fill=1)
    c.setFillColor(white)
    c.setFont("Bold", 18)
    c.drawCentredString(x0 + cw - 46, y0 + ch * 0.6 + 13, "$0 debt")
    c.setFillColor(A)
    c.setFont("Bold", 12)
    c.drawString(x0, y0 + ch + 18, "YOUR DEBT, MONTH BY MONTH")


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        n = R.build(out / f"Debt-Free-in-12-Months-{suffix}.pdf", size, TITLE, SUB, blocks(), "#1F4E79", "#E6EEF6", art=art, kicker="EBOOK + WORKBOOK")
        print(suffix, n, "pages")


if __name__ == "__main__":
    main()
