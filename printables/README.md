# Printables Factory
32 PDF-ներ (8 niche × 4 template) + SEO landing pages + Netlify deploy + Gumroad վաճառքի հաշվետվություն։
1. `pip install -r requirements.txt && python run.py` → `out/products/*.pdf`, `out/site/`
2. PDF-ները վերբեռնիր Gumroad-ում (մեկ անգամ), հղումները գրիր `config.json`-ի `gumroad_links`-ում (տես `config.example.json`)
3. `python run.py --deploy` (կամ GitHub Action՝ ամեն երկուշաբթի) — secrets՝ `NETLIFY_TOKEN`, `NETLIFY_SITE_ID`, `GUMROAD_TOKEN`
Եկամուտը կախված է տրաֆիկից (SEO/Pinterest/Etsy) — երաշխիք չկա։
