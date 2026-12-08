"""Builds the Kids Birthday Party Games bundle by reusing xmas_pdf.py with a bright confetti theme.

Usage: python3 birthday_pdf.py <output_dir>
"""
import sys
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, letter

import birthday_content as C
import xmas_pdf as P
from newyear_pdf import star

P.RED = HexColor("#E4572E")    # tomato
P.GREEN = HexColor("#2E86AB")  # bright blue
P.GOLD = HexColor("#F3A712")
P.CREAM = HexColor("#FFFBF2")
P.FLAKE = HexColor("#F6E3C8")
P.X = C
P.T.update({
    "name": "Birthday",
    "file": "Kids-Birthday-Party-Games",
    "cover_top": "Birthday",
    "cover_fleck": "#F08A5D",
    "cover_sub": "9 printable party games for kids aged 5–12",
    "tips": ["Print only the pages you need. Card pages have dashed lines: cut along them with scissors.",
             "Card stock or thicker paper makes the cards easier to hold and reuse.",
             "Answer keys are at the end of each game.",
             "Mix active games (Scavenger Hunt, Charades) with quiet ones (Bingo, Word Scramble).",
             "Personal use only: print as many copies as you like for your own parties."],
    "prize_spot": "with the presents",
    "games": ["Treasure Hunt", "Trivia", "Bingo (30 cards)", "Who Am I?", "Charades", "Would You Rather",
              "Word Scramble", "Birthday Interview", "Left-Right Game"],
    "inside": [("Treasure Hunt", "12 rhyming clues that lead around the house to a prize"),
               ("Birthday Trivia", "40 kid-friendly questions with answers"),
               ("Birthday Bingo", "30 different bingo cards and a caller's sheet"),
               ("Who Am I?", "40 guessing cards"), ("Charades", "40 acting cards"),
               ("Would You Rather", "40 silly questions"),
               ("Word Scramble", "25 party words to unscramble, with answers"),
               ("Birthday Interview", "40 question cards for the birthday kid"),
               ("Left-Right Game", "an original birthday party story")],
    "tie_break": "'How many sprinkles are on the cake?'",
    "whoami_hint": "'Can I be eaten?' or 'Am I an animal?'",
    "lr_title": "Left-Right Prize Game",
    "lr_story_title": "The Birthday Party: Left-Right Story",
    "lr_rules": ["Everyone sits in a circle. Give a few kids a small wrapped prize.",
                 "One person reads the story out loud, slowly.",
                 "Every time you hear LEFT, pass the prize to the person on your left. Every time you hear RIGHT, pass it to the right.",
                 "When the story ends, whoever is holding a prize gets to keep it!"],
    "hunt": P.scavenger,
    "extra": lambda b: P.simple_cards(b, "Birthday Interview", C.INTERVIEW, [
        "Cut out the cards and put them in a party hat or a bowl.",
        "Guests take turns drawing a card and asking the birthday kid the question.",
        "Write down the answers and keep them: they make a sweet birthday time capsule!",
    ], "BIRTHDAY INTERVIEW", cols=2, rows=5, size=12),
})
P.Book.flake = star


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    for size, suffix in ((letter, "US-Letter"), (A4, "A4")):
        print("built", suffix, P.build(out, size, suffix) + 1, "pages")


if __name__ == "__main__":
    main()
