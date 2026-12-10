import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from printables.catalog import catalog
from printables.pdfgen import make_pdf
from printables.site import build_site

def test_pipeline():
    items = catalog()
    assert len(items) == 32 and len({i["id"] for i in items}) == 32
    d = tempfile.mkdtemp()
    for it in items[:4]:
        p = f"{d}/{it['id']}.pdf"; make_pdf(it, p)
        assert open(p, "rb").read(4) == b"%PDF"
    assert build_site(items, {"domain": "https://x"}, d + "/s") == 35
    assert "Buy now" in open(f"{d}/s/{items[0]['id']}.html").read()
