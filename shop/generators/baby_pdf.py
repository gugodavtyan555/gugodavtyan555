"""Builds the Baby Shower Games bundle by reusing xmas_pdf.py with a sage-and-blue theme.

Usage: python3 baby_pdf.py <output_dir>
"""
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, letter

import baby_content as C
import xmas_pdf as P
from bridal_pdf import heart

P.RED = HexColor("#5B7F95")    # dusty blue
P.GREEN = HexColor("#7E9C73")  # sage
P.GOLD = HexColor("#D9B26F")
P.CREAM = HexColor("#F7F8F4")
P.FLAKE = HexColor("#E3EAE1")
P.X = C


def guess_price(b):
    P.rules(b, "Guess the Price", [
        "Give every guest this sheet and a pen.",
        "Guests write their best guess for the price of each baby item.",
        "The host reads the real prices from the answer page (or from the receipts if you bought the items).",
        "The guest who is closest on the most items wins. Tie? The closest total wins.",
    ])
    b.page("Guess the Price", "Write your best guess for each baby item")
    y = b.H - 140
    b.t(55, y, "Name: ______________________", 12, "Bold")
    y -= 34
    for i, (item, _p) in enumerate(C.PRICES, 1):
        b.t(55, y, f"{i}.", 12, "Bold", P.RED)
        b.t(80, y, item, 12)
        b.t(b.W - 55, y, "$ ________", 12, "Bold", P.GREEN, "r")
        y -= 38
    b.end()
    b.page("Guess the Price: Answers", "Approximate US prices. Swap in your own receipts for exact answers!")
    y = b.H - 150
    for i, (item, p) in enumerate(C.PRICES, 1):
        b.t(60, y, f"{i}.  {item}", 12)
        b.t(b.W - 60, y, p, 12, "Bold", P.GREEN, "r")
        y -= 30
    b.end()


P.T.update({
    "name": "Baby Shower",
    "file": "Baby-Shower-Games",
    "cover_top": "Baby Shower",
    "cover_fleck": "#7F9DB0",
    "cover_sub": "9 printable games for a sweet celebration",
    "tips": ["Print only the pages you need. Card pages have dashed lines: cut along them with scissors.",
             "Card stock or thicker paper makes the cards easier to hold.",
             "Answer keys are at the end of each game.",
             "Give the Wishes for Baby cards to the parents as a keepsake after the party.",
             "Personal use only: print as many copies as you like for your own shower."],
    "games": ["Guess the Price", "Baby Trivia", "Gift Bingo (30)", "Who Am I?", "Charades", "Would You Rather",
              "Word Scramble", "Wishes for Baby", "Left-Right Game"],
    "inside": [("Guess the Price", "12 baby items with an answer sheet"),
               ("Baby Trivia", "40 questions on babies, animals and nursery rhymes, with answers"),
               ("Gift Bingo", "30 different cards to play while gifts are opened"),
               ("Who Am I?", "40 guessing cards"), ("Charades", "40 acting cards"),
               ("Would You Rather", "40 fun parenting questions"),
               ("Word Scramble", "25 baby words to unscramble, with answers"),
               ("Wishes for Baby", "40 advice and wish cards: a keepsake for the parents"),
               ("Left-Right Game", "an original baby shower story")],
    "tie_break": "'What time will the baby be born?'",
    "whoami_hint": "'Can a baby use me?' or 'Am I a person?'",
    "lr_title": "Left-Right Gift Game",
    "lr_story_title": "The Baby Shower: Left-Right Story",
    "lr_rules": ["Everyone sits in a circle. Give a few guests a small wrapped gift.",
                 "One person reads the story out loud, slowly.",
                 "Every time you hear LEFT, pass the gift to the person on your left. Every time you hear RIGHT, pass it to the right.",
                 "When the story ends, whoever is holding a gift gets to keep it!"],
    "hunt": guess_price,
    "extra": lambda b: P.simple_cards(b, "Wishes for Baby", C.WISHES, [
        "Cut out the cards and put a few on each table with pens.",
        "Each guest finishes one or more sentences with a wish for the baby or advice for the parents.",
        "Collect the cards in a box or a book for the family to keep.",
    ], "WISHES FOR BABY", cols=2, rows=5, size=12),
})
P.Book.flake = heart


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print("built", suffix, P.build(out, size, suffix) + 1, "pages")


if __name__ == "__main__":
    main()
