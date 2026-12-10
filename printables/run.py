"""Pipeline: build PDFs -> landing pages -> deploy -> sales report.
Usage: python run.py [--deploy] [--limit N]   Config: config.json"""
import argparse, json, os, sys
from printables.catalog import catalog
from printables.pdfgen import make_pdf
from printables.site import build_site
from printables import deploy

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--deploy", action="store_true"); ap.add_argument("--limit", type=int)
    a = ap.parse_args(argv)
    cfg = json.load(open("config.json")) if os.path.exists("config.json") else {}
    items = catalog(int(cfg.get("price_cents", 500)))[: a.limit]
    os.makedirs("out/products", exist_ok=True)
    for it in items:
        make_pdf(it, f"out/products/{it['id']}.pdf")
    n = build_site(items, cfg, "out/site")
    print(f"PDFs: {len(items)}, site files: {n}")
    if a.deploy:
        sid = os.environ.get("NETLIFY_SITE_ID") or cfg.get("netlify_site_id")
        if not sid: sys.exit("netlify_site_id missing")
        print("Deployed:", deploy.netlify_deploy("out/site", sid, os.environ.get("NETLIFY_TOKEN")))
        try: print("Gumroad sales/revenue: %d / $%.2f" % deploy.gumroad_sales(os.environ.get("GUMROAD_TOKEN")))
        except Exception as e: print("Gumroad report skipped:", e)

if __name__ == "__main__":
    main()
