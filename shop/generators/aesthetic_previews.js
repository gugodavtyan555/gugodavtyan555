// Cover images (1600x1200) in the soft 'aesthetic' style for the trend printables.
// Usage: node aesthetic_previews.js <page_png_dir> <out_dir> [ids]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [dir = '../dist/pz', outDir = '../site/img'] = process.argv.slice(2);
const only = (process.argv[4] || '').split(',').filter(Boolean);
const PRODUCTS = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'products.json'), 'utf8')).products;
const img = (f) => 'data:image/' + (f.endsWith('.jpg') ? 'jpeg' : 'png') + ';base64,' + fs.readFileSync(path.join(dir, f)).toString('base64');
const bowSvg = (color, w) => `<svg width="${w}" viewBox="0 0 100 80" xmlns="http://www.w3.org/2000/svg"><g fill="${color}">
<path d="M50 30 C30 0 2 10 8 30 C12 46 36 42 50 30Z"/><path d="M50 30 C70 0 98 10 92 30 C88 46 64 42 50 30Z"/>
<path d="M48 32 C40 50 36 62 26 78 L34 80 C44 64 48 50 52 34Z"/><path d="M52 32 C60 50 64 62 74 78 L66 80 C56 64 52 50 48 34Z"/>
<circle cx="50" cy="31" r="7"/></g></svg>`;

const css = (bg1, bg2, acc) => `*{box-sizing:border-box;margin:0}
body{width:1600px;height:1200px;background:linear-gradient(160deg,${bg1},${bg2});font-family:'Liberation Sans',Inter,sans-serif;color:#3D3431;overflow:hidden;position:relative}
.label{position:absolute;left:96px;top:120px;width:600px}
.kick{font-size:20px;letter-spacing:.32em;text-transform:uppercase;color:#9A8B80}
h1{font-family:'FreeSerif',serif;font-style:italic;font-weight:400;font-size:112px;line-height:.98;margin-top:28px;color:#3D3431}
.sub{font-family:'FreeSerif',serif;font-size:32px;color:#8C6E5D;margin-top:30px;line-height:1.35}
.chips{display:flex;flex-wrap:wrap;gap:12px;margin-top:38px}.chip{border:1.5px solid ${acc};border-radius:999px;padding:10px 22px;font-size:21px;color:${acc};letter-spacing:.04em;background:rgba(255,255,255,.45)}
.price{position:absolute;left:96px;bottom:96px;display:flex;align-items:center;gap:18px}
.price b{font-family:'FreeSerif',serif;font-style:italic;font-weight:400;background:${acc};color:#fff;font-size:44px;padding:10px 30px;border-radius:999px}
.price span{font-size:21px;letter-spacing:.2em;text-transform:uppercase;color:#8C6E5D}
.pg{position:absolute;width:520px;border-radius:10px;box-shadow:0 30px 70px rgba(61,52,49,.22)}
.front{transform:perspective(1600px) rotateY(-18deg) rotate(-3deg);box-shadow:-12px 0 0 -5px rgba(0,0,0,.12) inset,40px 46px 90px rgba(61,52,49,.3)}
.bow{position:absolute}
.frame{position:absolute;background:#fff;padding:18px;border:14px solid #E8D9C9;box-shadow:0 24px 50px rgba(61,52,49,.25)}
.frame img{width:100%;display:block}`;

const priceTag = (id) => {
  const p = PRODUCTS.find((x) => x.id === id);
  return p ? `<b>$${p.price}</b><span>instant download</span>` : '';
};
const page = (id, t, sub, chips, inner, [bg1, bg2, acc]) => `<!doctype html><html><head><meta charset="utf-8"><style>${css(bg1, bg2, acc)}</style></head><body>
<div class="label"><div class="kick">Penny &amp; Plan · printable</div><h1>${t}</h1><div class="sub">${sub}</div>
<div class="chips">${chips.map((c) => `<span class="chip">${c}</span>`).join('')}</div></div><div class="price">${priceTag(id)}</div>${inner}</body></html>`;
const stack = (a, b, c) => `<img class="pg" src="${img(a)}" style="right:-20px;top:390px;transform:rotate(7deg)">
<img class="pg" src="${img(b)}" style="right:190px;top:300px;transform:rotate(1deg)">
<img class="pg front" src="${img(c)}" style="right:400px;top:150px">`;
const bowAt = (color, w) => `<div class="bow" style="right:250px;top:70px;transform:rotate(-8deg)">${bowSvg(color, w)}</div>`;

const items = {
  'vision-board-kit-2027': () => page('vision-board-kit-2027', '2027<br>Vision Board', 'Board templates, goal pages and 180+ printable cutouts.',
    ['184 cutouts', 'Affirmations', 'Goal pages'], stack('av-17.png', 'av-10.png', 'av-01.png') + bowAt('#E79AAE', 150), ['#F7F1EA', '#EBDDD0', '#B98A7E']),
  'reading-journal': () => page('reading-journal', 'Reading<br>Journal', 'Track, review and remember every book you read.',
    ['100 books', 'Book reviews', 'TBR list'], stack('ar-08.png', 'ar-03.png', 'ar-01.png') + bowAt('#D49A9A', 140), ['#F5EFE8', '#E3D6C8', '#8C6E5D']),
  'glow-up-challenge-2027': () => page('glow-up-challenge-2027', 'Glow Up<br>Challenge', '30 days of small self-care steps for your softest year.',
    ['30 days', 'Trackers', 'Self-care menu'], stack('ag-07.png', 'ag-03.png', 'ag-01.png') + bowAt('#E79AAE', 150), ['#FAF0EE', '#F0D9D6', '#C27A86']),
  'coquette-wall-art': () => page('coquette-wall-art', 'Coquette<br>Wall Art', 'Six pink bow, cherry and heart prints. Print and frame.',
    ['6 prints', '5 sizes', 'Up to 24x36'],
    `<div class="frame" style="right:430px;top:120px;width:300px"><img src="${img('cq-01-Pink-Bow.jpg')}"></div>
     <div class="frame" style="right:110px;top:70px;width:290px"><img src="${img('cq-02-Cherry-On-Top.jpg')}"></div>
     <div class="frame" style="right:450px;top:620px;width:240px"><img src="${img('cq-06-Bonjour.jpg')}"></div>
     <div class="frame" style="right:150px;top:580px;width:250px"><img src="${img('cq-03-Heart-and-Pearls.jpg')}"></div>`,
    ['#FBEFF1', '#F3D3DA', '#C25C78']),
};

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 1200 } });
  for (const [id, html] of Object.entries(items)) {
    if (only.length && !only.includes(id)) continue;
    await p.setContent(html(), { waitUntil: 'load' });
    await p.screenshot({ path: path.join(outDir, `${id}.png`) });
    console.log('wrote', id);
  }
  await b.close();
})();
