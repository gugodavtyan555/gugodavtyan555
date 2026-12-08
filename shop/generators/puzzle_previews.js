// Cover images (1600x1200) for the puzzle books, built from real rendered pages.
// Usage: node puzzle_previews.js <page_png_dir> <out_dir>
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const [dir = '../dist/pz', outDir = '../site/img'] = process.argv.slice(2);
const img = (f) => (fs.existsSync(path.join(dir, f)) ? 'data:image/png;base64,' + fs.readFileSync(path.join(dir, f)).toString('base64') : '');  // pages of other books may be absent

const PRODUCTS = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'products.json'), 'utf8')).products;
// Background, accent per product family (keyed by id prefix match).
const THEME = [
  [/christmas|holiday-party|xmas/, '#FBEDEA', '#F6D9D3', '#B3262E'], [/thanksgiving/, '#FCEFE3', '#F7DCC2', '#B5541C'],
  [/murder/, '#ECE9F2', '#D9D3E6', '#3B2F5C'], [/new-years/, '#E9EDF7', '#D3DBEF', '#1D2B53'],
  [/valentine/, '#FCEBEF', '#F7D3DC', '#B5345A'], [/football/, '#E8F1E8', '#D2E5D3', '#2E6B34'],
  [/wedding|bridal/, '#F8EDEE', '#EFD9DC', '#9C5B6B'], [/baby/, '#EAF1F5', '#D6E5EE', '#4F7A93'],
  [/birthday/, '#FFF1E2', '#FFDDBA', '#E4572E'], [/escape/, '#EDEAE4', '#DCD5C8', '#6B4F2A'],
  [/word-search|sudoku|maze|puzzle/, '#E8F3EE', '#D3E8DD', '#2F7D5B'], [/armenian/, '#FFF4E0', '#FBE2B5', '#C2571A'],
  [/resume/, '#ECEFF4', '#D8DEE8', '#1F3A5F'], [/mandala|coloring/, '#F3EDF7', '#E3D7EC', '#7A4E8C'],
  [/chore|kindergarten|preschool/, '#FFF7E0', '#FFE9AD', '#D9480F'], [/meal/, '#FBEDE7', '#F5D6CA', '#C4552F'],
  [/habit/, '#E7EFF7', '#D0DFEE', '#3E6A96'], [/ebook/, '#EEF2EE', '#DCE6DD', '#1F4E79'], [/./, '#EEF4F0', '#D9E8DF', '#2F7D5B'],
];
const theme = (id) => THEME.find(([re]) => re.test(id)).slice(1);

const css = (bg1, bg2, acc) => `*{box-sizing:border-box;margin:0}
body{width:1600px;height:1200px;background:linear-gradient(135deg,${bg1} 0%,${bg2} 100%);font-family:Inter,system-ui,sans-serif;color:#1F2A37;overflow:hidden;position:relative}
.blob{position:absolute;border-radius:50%;background:${acc};opacity:.08}
.label{position:absolute;left:84px;top:84px;width:640px}
.brand{display:inline-block;font-size:21px;font-weight:700;color:#fff;background:${acc};letter-spacing:.06em;text-transform:uppercase;padding:9px 18px;border-radius:999px}
h1{font-size:80px;line-height:1.02;margin-top:26px;font-weight:850;letter-spacing:-.025em;color:#17212B}
.sub{font-size:30px;color:#3F4A55;margin-top:24px;line-height:1.35}
.chips{display:flex;flex-wrap:wrap;gap:12px;margin-top:34px}
.chip{background:#fff;border-radius:999px;padding:11px 22px;font-size:22px;font-weight:700;color:${acc};box-shadow:0 6px 16px rgba(0,0,0,.06)}
.price{position:absolute;left:84px;bottom:84px;display:flex;align-items:center;gap:18px}
.price b{background:${acc};color:#fff;font-size:40px;font-weight:850;padding:14px 28px;border-radius:18px;box-shadow:0 14px 30px rgba(0,0,0,.18)}
.price span{font-size:24px;font-weight:700;color:#3F4A55}
.pg{position:absolute;width:540px;background:#fff;box-shadow:0 34px 70px rgba(23,33,43,.28);border-radius:8px}
.front{transform:perspective(1600px) rotateY(-20deg) rotate(-3deg)!important;border-radius:4px 12px 12px 4px;box-shadow:-12px 0 0 -5px rgba(0,0,0,.22) inset,40px 46px 80px rgba(23,33,43,.35)}`;

const page = (title, sub, chips, pages) => (id) => {
  const [bg1, bg2, acc] = theme(id);
  const pr = PRODUCTS.find((x) => x.id === id);
  const price = pr ? (pr.price ? `<b>$${pr.price}</b><span>Instant download</span>` : '<b>FREE</b><span>Instant download</span>') : '';
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css(bg1, bg2, acc)}</style></head><body>
<div class="blob" style="width:900px;height:900px;right:-260px;top:-300px"></div><div class="blob" style="width:520px;height:520px;left:-200px;bottom:-240px"></div>
<div class="label"><div class="brand">Penny &amp; Plan · Printable</div><h1>${title}</h1><div class="sub">${sub}</div>
<div class="chips">${chips.map((c) => `<span class="chip">${c}</span>`).join('')}</div></div>
<div class="price">${price}</div>
${pages.map(([f, style], i) => `<img class="pg${i === pages.length - 1 ? ' front' : ''}" src="${img(f)}" style="${style}">`).join('')}</body></html>`;
};

const items = {
  'word-search-large-print': page('Large Print Word Search', '50 themed puzzles with big, easy-to-read letters.', ['50 puzzles', 'Answers', 'Letter + A4'],
    [['wsa-54.png', 'right:30px;top:330px;transform:rotate(5deg)'], ['ws-03.png', 'right:300px;top:110px;transform:rotate(-3deg)']]),
  'sudoku-puzzle-book': page('Sudoku: 120 Puzzles', 'Easy to expert. Every puzzle has exactly one solution.', ['120 puzzles', '4 levels', 'Answers'],
    [['su2-75.png', 'right:30px;top:330px;transform:rotate(5deg)'], ['su-04.png', 'right:300px;top:110px;transform:rotate(-3deg)']]),
  'mazes-for-kids': page('Mazes for Kids', '60 mazes for ages 5–10, from simple to tricky.', ['60 mazes', 'Ages 5–10', 'Solutions'],
    [['mz2-48.png', 'right:30px;top:330px;transform:rotate(5deg)'], ['mz-04.png', 'right:300px;top:110px;transform:rotate(-3deg)']]),
  'puzzle-bundle': page('The Puzzle Book Bundle', 'Word search, sudoku and mazes in one download. Save $4.', ['3 books', '230 puzzles', 'Letter + A4'],
    [['mz-04.png', 'right:-30px;top:380px;transform:rotate(8deg);width:440px'], ['su-04.png', 'right:170px;top:300px;transform:rotate(1deg);width:440px'], ['ws-03.png', 'right:380px;top:190px;transform:rotate(-6deg);width:440px']]),
  'christmas-party-games': page('Christmas Party Games', '9 printable games for kids, families and friends.', ['Scavenger hunt', 'Bingo', 'Trivia', '64 pages'],
    [['xh-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['xb-12.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['xc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'thanksgiving-party-games': page('Thanksgiving Party Games', '9 printable games for the whole family.', ['Trivia', 'Bingo', 'Table Talk', '67 pages'],
    [['th-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['tb-12.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['tc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'murder-mystery-mistletoe-manor': page('Murder at Mistletoe Manor', 'A Christmas murder mystery party for 6–8 players.', ['8 suspects', '20 clues', 'Host script', '34 pages'],
    [['me-27.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['mb-11.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['mc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'new-years-eve-party-games': page("New Year's Eve Party Games", '9 printable games to count down to 2027.', ['Trivia', 'Bingo', 'Year in Review', '67 pages'],
    [['nr-63.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['nb-12.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['nc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'escape-room-clockwork-lab': page('Escape the Clockwork Lab', 'A printable escape room for kids aged 7–12.', ['6 puzzles', '45 minutes', 'Hint cards', 'Certificate'],
    [['e8-08.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['e5-05.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['e1-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'resume-templates': page('Resume Templates Bundle', '5 one-page designs + cover letters for Word and Google Docs.', ['5 designs', 'Cover letters', 'Word + Docs', 'Letter + A4'],
    [['rs-Executive-1.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['rs-Two-Column-1.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['rs-Modern-1.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'armenian-alphabet-kids': page('Armenian Alphabet for Kids', 'All 39 letters: colour, trace and learn. Հայոց այբուբեն.', ['39 letters', 'Tracing', 'Flashcards', 'Poster'],
    [['hl-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['hp-03.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['hc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'wedding-planner-bundle': page('Wedding Planner + Shower Games', 'Budget, guests, vendors and checklist in one spreadsheet, plus 9 shower games.', ['Excel + Sheets', 'Guest list', 'Checklist', 'Shower games'],
    [['bh-03.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['wd-02.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['bc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'free-puzzle-sampler': page('Free Puzzle Sampler', 'Word search, sudoku and mazes to try at home. Free download.', ['FREE', 'Word search', 'Sudoku', 'Mazes'],
    [['mz-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['su-04.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['fp-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'free-christmas-games': page('Free Christmas Party Games', 'Trivia, word scramble and finish the carol. Free download.', ['FREE', 'Trivia', 'Word scramble', 'Answers'],
    [['fc-06.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['fc-03.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['fc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'free-wedding-checklist': page('Free Wedding Checklist', '33 tasks from 12 months out to the big day. Free download.', ['FREE', '12 months', 'Printable', 'Letter + A4'],
    [['fw-03.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['fw-02.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['fw-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'holiday-party-mega-bundle': page('Holiday Party Mega Bundle', 'Christmas games, a murder mystery, New Year\'s Eve games and a gift budget. Save $15.', ['4 products', 'Christmas', 'Murder mystery', 'New Year'],
    [['nc-01.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['mc-01.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['xc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'valentines-day-party-games': page("Valentine's Day Party Games", '9 printable games for kids, classrooms and families.', ['Scavenger hunt', 'Bingo', 'Trivia', '67 pages'],
    [['vh-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['vb-12.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['vc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'big-game-football-party-games': page('Big Game Football Party Games', '9 printable games for game day: squares, predictions, bingo and more.', ['Squares pool', 'Predictions', 'Bingo', '64 pages'],
    [['gs-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['gb-15.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['gc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'mandala-coloring-pages': page('Mandala Coloring Pages', '40 relaxing designs: easy, detailed and winter snowflakes.', ['40 designs', 'Adults + kids', 'Letter + A4'],
    [['mdc-03.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['mdl-14.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['mdc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'kids-chore-reward-charts': page('Kids Chore & Reward Charts', 'Chore charts, routines, sticker charts and reward coupons for ages 3–12.', ['Ages 3–12', 'Routines', 'Sticker charts', '15 pages'],
    [['kc-12.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['kc-08.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['kc-04.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'meal-planner-grocery-list': page('Meal Planner & Grocery List', 'Plan the week, shop once and waste less.', ['Weekly', 'Monthly', 'Grocery list', 'Recipes'],
    [['ml-03.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['ml-02.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['ml-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'habit-tracker-2027': page('2027 Habit Tracker', '12 monthly trackers, Year in Pixels and a weekly tracker.', ['Dated 2027', 'Year in Pixels', 'Letter + A4'],
    [['ht-02.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['ht-03.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['ht-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'christmas-coloring-pages': page('Christmas Coloring Pages', '15 festive mandalas and 15 big pictures for kids.', ['30 pages', 'Kids + adults', 'Letter + A4'],
    [['cc-17.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['cc-02.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['cc-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'baby-shower-games': page('Baby Shower Games', '9 gender-neutral printable games for a sweet celebration.', ['Guess the Price', 'Bingo', 'Trivia', '67 pages'],
    [['bs-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['bs-12.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['bs-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'kids-birthday-party-games': page('Kids Birthday Party Games', '9 printable games for kids aged 5–12.', ['Treasure hunt', 'Bingo', 'Trivia', '67 pages'],
    [['kb-04.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['kb-12.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['kb-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'preschool-kindergarten-worksheets': page('Preschool & Kindergarten Worksheets', 'Trace letters A–Z and numbers 1–20, count and learn shapes.', ['Ages 3–6', 'Alphabet', 'Numbers', '59 pages'],
    [['kw-33.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['kw-03.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['kw-01.png', 'right:400px;top:170px;transform:rotate(-6deg);width:460px']]),
  'budget-reset-ebook': page('The 30-Day Budget Reset', 'Ebook and workbook: one small money task a day for a month.', ['Ebook', '30 days', 'Worksheets', '43 pages'],
    [['eb-39.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['eb-05.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['eb-01.png', 'right:380px;top:150px;width:470px;transform:perspective(1600px) rotateY(-22deg) rotate(-3deg);border-radius:3px 10px 10px 3px;box-shadow:-14px 0 0 -6px rgba(0,0,0,.25) inset, 40px 40px 70px rgba(31,42,55,.35)']]),
  'debt-free-ebook': page('Debt-Free in 12 Months', 'Ebook and workbook: a step-by-step plan to pay off debt faster.', ['Ebook', 'Snowball / avalanche', 'Check-ins', '27 pages'],
    [['ed-14.png', 'right:-20px;top:380px;transform:rotate(7deg);width:460px'], ['ed-05.png', 'right:190px;top:300px;transform:rotate(1deg);width:460px'], ['ed-01.png', 'right:380px;top:150px;width:470px;transform:perspective(1600px) rotateY(-22deg) rotate(-3deg);border-radius:3px 10px 10px 3px;box-shadow:-14px 0 0 -6px rgba(0,0,0,.25) inset, 40px 40px 70px rgba(31,42,55,.35)']]),
};

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 1200 } });
  const only = (process.argv[4] || '').split(',').filter(Boolean);
  for (const [id, html] of Object.entries(items)) {
    if (only.length && !only.includes(id)) continue;
    await p.setContent(html(id), { waitUntil: 'load' });
    await p.screenshot({ path: path.join(outDir, `${id}.png`) });
    console.log('wrote', id);
  }
  await b.close();
})();
