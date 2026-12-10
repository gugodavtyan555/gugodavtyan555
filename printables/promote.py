"""Pull live Gumroad products -> pin queue lines (url + name) + Netlify showcase site.
Usage: python promote.py [--deploy]   (Gumroad/Netlify auth injected via env/proxy)"""
import html, os, sys, requests
from printables import deploy

def products(token=None):
    r = requests.get("https://api.gumroad.com/v2/products", params={"access_token": token} if token else {}, timeout=30)
    r.raise_for_status()
    return [p for p in r.json()["products"] if p.get("published")]

def build(ps, out="out/shop"):
    os.makedirs(out, exist_ok=True)
    cards = "".join(f'<div style="border:1px solid #e5e7eb;border-radius:10px;padding:14px;margin:10px 0"><b>{html.escape(p["name"])}</b> - ${p["price"]/100:.2f}<br><a href="{p["short_url"]}">Buy &amp; download</a></div>' for p in ps)
    open(f"{out}/index.html", "w").write(f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PennyPlan Shop - Printables</title><body style="font-family:system-ui;max-width:720px;margin:40px auto;padding:0 16px"><h1>PennyPlan Shop</h1>{cards}</body>')
    open("out/pin_queue.txt", "w").write("\n".join(f'{p["short_url"]} {p["name"]}' for p in ps) + "\n")

if __name__ == "__main__":
    ps = products(os.environ.get("GUMROAD_TOKEN")); os.makedirs("out", exist_ok=True); build(ps)
    print(len(ps), "products -> out/pin_queue.txt, out/shop/")
    if "--deploy" in sys.argv:
        print(deploy.netlify_deploy("out/shop", os.environ["NETLIFY_SITE_ID"], os.environ.get("NETLIFY_TOKEN")))
