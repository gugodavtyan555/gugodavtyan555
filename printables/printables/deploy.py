"""Netlify zip deploy + Gumroad sales report (auth injected by env/proxy)."""
import io, os, zipfile, requests

def zip_dir(path):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(path):
            for f in fs:
                p = os.path.join(r, f); z.write(p, os.path.relpath(p, path))
    return b.getvalue()

def netlify_deploy(site_dir, site_id, token=None):
    h = {"Content-Type": "application/zip"}
    if token: h["Authorization"] = f"Bearer {token}"
    r = requests.post(f"https://api.netlify.com/api/v1/sites/{site_id}/deploys", data=zip_dir(site_dir), headers=h, timeout=120)
    r.raise_for_status()
    return r.json().get("ssl_url") or r.json().get("url")

def gumroad_sales(token=None):
    p = {"access_token": token} if token else {}
    r = requests.get("https://api.gumroad.com/v2/sales", params=p, timeout=30)
    r.raise_for_status()
    s = r.json().get("sales", [])
    return len(s), sum(x.get("price", 0) for x in s) / 100
