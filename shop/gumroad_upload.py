"""Creates the shop's products on Gumroad and writes the checkout links
back into products.json.

Needs a Gumroad access token on api.gumroad.com (the Claude Code cloud
proxy injects it; elsewhere set GUMROAD_TOKEN). Products that already
have a checkout link are skipped, so it is safe to run again.

Usage: python3 gumroad_upload.py [dist/upload]
"""
import json
import os
import subprocess
import sys
from pathlib import Path

API = "https://api.gumroad.com/v2"
ROOT = Path(__file__).resolve().parent
UPLOAD = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / "upload"
ZIPS = {
    "budget-planner": "Monthly-Budget-Planner.zip",
    "debt-payoff-planner": "Debt-Payoff-Planner.zip",
    "small-business-tracker": "Small-Business-Income-Expense-Tracker.zip",
    "savings-goals-tracker": "Savings-Goals-Tracker.zip",
    "2027-planner": "2027-Planner.zip",
    "money-bundle": "Complete-Money-Bundle.zip",
    "holiday-budget-planner": "Holiday-Gift-Budget-Planner.zip",
    "free-budget-template": "Free-One-Page-Budget.zip",
    "word-search-large-print": "Large-Print-Word-Search.zip",
    "sudoku-puzzle-book": "Sudoku-Puzzle-Book.zip",
    "mazes-for-kids": "Mazes-for-Kids.zip",
    "puzzle-bundle": "Puzzle-Book-Bundle.zip",
    "christmas-party-games": "Christmas-Party-Games.zip",
    "thanksgiving-party-games": "Thanksgiving-Party-Games.zip",
    "murder-mystery-mistletoe-manor": "Murder-Mystery-Mistletoe-Manor.zip",
    "new-years-eve-party-games": "New-Years-Eve-Party-Games.zip",
    "escape-room-clockwork-lab": "Escape-Room-Clockwork-Lab.zip",
    "resume-templates": "Resume-Templates-Bundle.zip",
    "boho-wall-art": "Boho-Wall-Art-Set.zip",
    "armenian-alphabet-kids": "Armenian-Alphabet-for-Kids.zip",
    "wedding-planner-bundle": "Wedding-Planner-and-Shower-Games.zip",
    "holiday-party-mega-bundle": "Holiday-Party-Mega-Bundle.zip",
    "big-game-football-party-games": "Big-Game-Football-Party-Games.zip",
    "kids-chore-reward-charts": "Kids-Chore-Reward-Charts.zip",
    "nursery-wall-art": "Nursery-Wall-Art-Set.zip",
    "preschool-kindergarten-worksheets": "Preschool-Kindergarten-Worksheets.zip",
    "debt-free-ebook": "Debt-Free-in-12-Months.zip",
    "coquette-wall-art": "Coquette-Wall-Art-Set.zip",
    "glow-up-challenge-2027": "Glow-Up-Challenge-2027.zip",
    "reading-journal": "Reading-Journal.zip",
    "vision-board-kit-2027": "Vision-Board-Kit-2027.zip",
    "budget-reset-ebook": "30-Day-Budget-Reset.zip",
    "kids-birthday-party-games": "Kids-Birthday-Party-Games.zip",
    "baby-shower-games": "Baby-Shower-Games.zip",
    "christmas-coloring-pages": "Christmas-Coloring-Pages.zip",
    "habit-tracker-2027": "Habit-Tracker-2027.zip",
    "meal-planner-grocery-list": "Meal-Planner-Grocery-List.zip",
    "mandala-coloring-pages": "Mandala-Coloring-Pages.zip",
    "valentines-day-party-games": "Valentines-Day-Party-Games.zip",
    "free-wedding-checklist": "Free-Wedding-Checklist.zip",
    "free-christmas-games": "Free-Christmas-Party-Games.zip",
    "free-puzzle-sampler": "Free-Puzzle-Sampler.zip",
}
PERMALINKS = {
    "budget-planner": "budget-planner",
    "debt-payoff-planner": "debt-payoff-planner",
    "small-business-tracker": "business-tracker",
    "savings-goals-tracker": "savings-tracker",
    "2027-planner": "planner-2027",
    "money-bundle": "money-bundle",
    "holiday-budget-planner": "holiday-budget",
    "free-budget-template": "free-budget",
    "word-search-large-print": "word-search",
    "sudoku-puzzle-book": "sudoku",
    "mazes-for-kids": "mazes",
    "puzzle-bundle": "puzzle-bundle",
    "christmas-party-games": "christmas-games",
    "thanksgiving-party-games": "thanksgiving-games",
    "murder-mystery-mistletoe-manor": "murder-mystery",
    "new-years-eve-party-games": "new-years-eve-games",
    "escape-room-clockwork-lab": "escape-room",
    "resume-templates": "resume-templates",
    "boho-wall-art": "boho-wall-art",
    "armenian-alphabet-kids": "armenian-alphabet",
    "wedding-planner-bundle": "wedding-planner",
    "holiday-party-mega-bundle": "holiday-mega-bundle",
    "big-game-football-party-games": "football-party-games",
    "kids-chore-reward-charts": "chore-charts",
    "nursery-wall-art": "nursery-wall-art",
    "preschool-kindergarten-worksheets": "kindergarten-worksheets",
    "debt-free-ebook": "debt-free-workbook",
    "coquette-wall-art": "coquette-wall-art",
    "glow-up-challenge-2027": "glow-up-challenge",
    "reading-journal": "reading-journal",
    "vision-board-kit-2027": "vision-board-2027",
    "budget-reset-ebook": "budget-reset",
    "kids-birthday-party-games": "birthday-games",
    "baby-shower-games": "baby-shower-games",
    "christmas-coloring-pages": "christmas-coloring",
    "habit-tracker-2027": "habit-tracker-2027",
    "meal-planner-grocery-list": "meal-planner",
    "mandala-coloring-pages": "mandala-coloring",
    "valentines-day-party-games": "valentines-games",
    "free-wedding-checklist": "free-wedding-checklist",
    "free-christmas-games": "free-christmas-games",
    "free-puzzle-sampler": "free-puzzles",
}


def curl(method, url, data=None, binary=None, headers_out=False):
    cmd = ["curl", "-sS", "-m", "300", "-X", method, url]
    token = os.environ.get("GUMROAD_TOKEN")
    if token and url.startswith(API):
        cmd += ["-H", f"Authorization: Bearer {token}"]
    if data is not None:
        cmd += ["-H", "Content-Type: application/json", "--data-binary", json.dumps(data)]
    if binary is not None:
        cmd += ["--data-binary", f"@{binary}"]
    if headers_out:
        cmd += ["-D", "-", "-o", "/dev/null"]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    if headers_out:
        return out
    d = json.loads(out)
    if not d.get("success"):
        raise RuntimeError(f"{method} {url}: {d.get('message') or out[:300]}")
    return d


def upload_file(path):
    size = path.stat().st_size
    pre = curl("POST", f"{API}/files/presign", {"filename": path.name, "file_size": size})
    part_size = 100 * 1024 * 1024
    parts = []
    with open(path, "rb") as fh:
        for p in pre["parts"]:
            chunk = UPLOAD / f".part{p['part_number']}"
            chunk.write_bytes(fh.read(part_size))
            headers = curl("PUT", p["presigned_url"], binary=chunk, headers_out=True)
            chunk.unlink()
            etag = next(h.split(":", 1)[1].strip() for h in headers.splitlines() if h.lower().startswith("etag:"))
            parts.append({"part_number": p["part_number"], "etag": etag})
    done = curl("POST", f"{API}/files/complete", {"upload_id": pre["upload_id"], "key": pre["key"], "parts": parts})
    return done["file_url"]


def description_html(p):
    items = "".join(f"<li>{f}</li>" for f in p["features"])
    return (f"<p>{p['short']}</p><p><strong>What you get:</strong></p><ul>{items}</ul>"
            f"<p>Format: {p['format']}. Instant digital download, nothing is shipped."
            + (" Sample data is included so you can see how it works." if "Excel" in p["format"] else "") + "</p>"
            "<p>Personal use license. Please do not resell or share the files.</p>")


def main():
    data_path = ROOT / "products.json"
    data = json.loads(data_path.read_text())
    site = data["site_url"].rstrip("/")
    for p in data["products"]:
        if p.get("checkout"):
            print(f"skip {p['id']} (already on Gumroad)")
            continue
        zpath = UPLOAD / ZIPS[p["id"]]
        print(f"{p['id']}: uploading {zpath.name} ...")
        file_url = upload_file(zpath)
        created = curl("POST", f"{API}/products", {
            "name": p["name"],
            "price": int(round(p["price"] * 100)),
            "price_currency_type": "usd",
            "description": description_html(p),
            "custom_permalink": PERMALINKS[p["id"]],
            "custom_summary": p["short"],
            "files": [{"url": file_url, "display_name": zpath.stem.replace("-", " ")}],
            "draft": True,
            **({"customizable_price": True} if not p["price"] else {}),
        })["product"]
        pid = created["id"]
        curl("POST", f"{API}/products/{pid}/covers", {"url": f"{site}/img/{p['id']}.png"})
        curl("POST", f"{API}/products/{pid}/thumbnail", {"url": f"{site}/img/sq/{p['id']}.jpg"})
        pub = curl("PUT", f"{API}/products/{pid}/enable")["product"]
        p["checkout"] = pub.get("short_url") or created.get("short_url")
        p["gumroad_id"] = pid
        data_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print(f"  published: {p['checkout']}")


if __name__ == "__main__":
    main()
