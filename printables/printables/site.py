"""Static SEO landing pages with Gumroad buy links."""
import html, os, json
from datetime import date

CSS = "body{font-family:system-ui,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;color:#1f2937}a.btn{display:inline-block;background:#4f46e5;color:#fff;padding:14px 26px;border-radius:8px;text-decoration:none;font-weight:700}li{margin:6px 0}.card{border:1px solid #e5e7eb;border-radius:10px;padding:14px;margin:10px 0}"

def buy_url(item, cfg):
    base = cfg.get("gumroad_links", {}).get(item["id"]) or cfg.get("gumroad_store", "")
    return base or "#"

def product_page(item, cfg):
    t, url = html.escape(item["title"]), buy_url(item, cfg)
    pts = "".join(f"<li>{html.escape(f)} section</li>" for f in item["fields"])
    ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": item["title"],
                     "offers": {"@type": "Offer", "price": item["price"], "priceCurrency": "USD",
                                "availability": "https://schema.org/InStock"}})
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><meta name="description" content="Instant-download {t} for {html.escape(item['niche'])}s. Print at home, start today.">
<script type="application/ld+json">{ld}</script><style>{CSS}</style></head><body>
<h1>{t}</h1><p>Stop juggling notes. This ready-to-print pack is built for <b>{html.escape(item['niche'])}s</b>: clean, simple, effective.</p>
<ul><li>Instant PDF download, US Letter, prints on any printer</li>{pts}<li>Unlimited personal prints</li></ul>
<p><b>${item['price']:.2f}</b></p><p><a class="btn" href="{html.escape(url)}">Buy now</a></p>
<p><a href="index.html">All printables</a></p></body></html>"""

def build_site(items, cfg, out):
    os.makedirs(out, exist_ok=True)
    for it in items:
        open(os.path.join(out, f"{it['id']}.html"), "w").write(product_page(it, cfg))
    cards = "".join(f'<div class="card"><a href="{i["id"]}.html"><b>{html.escape(i["title"])}</b></a> - ${i["price"]:.2f}</div>' for i in items)
    open(os.path.join(out, "index.html"), "w").write(
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Printable Planners &amp; Trackers</title><meta name="description" content="Printable planners, habit trackers and budget sheets for every niche."><style>{CSS}</style></head><body><h1>Printable Planners &amp; Trackers</h1>{cards}</body></html>')
    dom = cfg.get("domain", "").rstrip("/")
    urls = ["index.html"] + [f"{i['id']}.html" for i in items]
    open(os.path.join(out, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{dom}/{u}</loc><lastmod>{date.today()}</lastmod></url>" for u in urls) + "</urlset>")
    open(os.path.join(out, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {dom}/sitemap.xml\n")
    return len(items) + 3
