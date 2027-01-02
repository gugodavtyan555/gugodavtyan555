"""Packs ../site into one Cloudflare worker script (worker/worker.js).

The whole shop is ~1.4 MB, well under the free size limit, so it is served
straight from memory with no separate asset upload. The request handling
(stats, /go/ buy redirects) lives in worker_template.js.
"""
import base64
import json
import re
import mimetypes
from pathlib import Path

from build_site import PRODUCTS, PROMO

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SITE = ROOT / "site"
OUT = ROOT / "worker" / "worker.js"

TEXT = {".html", ".xml", ".txt", ".css", ".js", ".json", ".svg"}


def checkout_url(p):
    if PROMO and p["price"]:
        return f'{p["checkout"]}/{PROMO["code"]}'
    return p["checkout"]


def main():
    files = {}
    for f in sorted(SITE.rglob("*")):
        if not f.is_file():
            continue
        rel = "/" + f.relative_to(SITE).as_posix()
        ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        if f.suffix in TEXT:
            files[rel] = {"t": ctype + "; charset=utf-8", "s": f.read_text()}
        else:
            files[rel] = {"t": ctype, "b": base64.b64encode(f.read_bytes()).decode()}
    go = {p["id"]: checkout_url(p) for p in PRODUCTS if p.get("checkout")}
    js = (HERE / "worker_template.js").read_text()
    pins = [{k: x.get(k, "") for k in ("title", "description", "link", "image_url", "keywords")}
            for x in json.loads((ROOT / "pins" / "pins.json").read_text())]
    # One RSS feed per Pinterest board. Pins already created on Pinterest are left out: queue positions 0-54 and
    # 123-147 were published by the Make scenario; 148 went into the first feed (/pins.xml); 55-122 (Make idle,
    # Nov 23 - Dec 9) and 149+ (Make stopped Dec 15) were never created.
    raw = json.loads((ROOT / "pins" / "pins.json").read_text())
    # Each item is [queue position, release day]; day 0 = 2026-12-17 (RSS_START_DATE in the worker), one per day per
    # board. Pins added later (positions 232+, Dec 26 refill) start no earlier than REFILL_DAY so they are not all
    # released at once on boards whose feed had already run out.
    REFILL_DAY = 9  # 2026-12-26
    feeds = {}
    for i, x in enumerate(raw):
        if 55 <= i <= 122 or i >= 149:
            slug = re.sub(r"[^a-z0-9]+", "-", x["board"].lower()).strip("-")
            items = feeds.setdefault(slug, {"board": x["board"], "items": []})["items"]
            day = items[-1][1] + 1 if items else 0
            if i >= 232:
                day = max(day, REFILL_DAY)
            if i >= 350:  # Dec 27 trend boards start that day
                day = max(day, 10)
            if i >= 374:  # Jan 2 refill: from that day, one per day after the board's last item
                day = max(day, 16)
            items.append([i, day])
    feeds["_all"] = {"board": "", "items": [[148, 0]]}  # /pins.xml: frozen at the one pin it already released
    js = js.replace("/*FILES*/", json.dumps(files), 1).replace("/*GO*/", json.dumps(go), 1).replace("/*PINS*/", json.dumps(pins), 1)
    js = js.replace("/*FEEDS*/", json.dumps(feeds), 1)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(js)
    print(f"packed {len(files)} files into {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
