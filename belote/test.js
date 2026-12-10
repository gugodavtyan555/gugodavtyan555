const B = require('./belote-ai.js');
function deal() { const d = [...Array(32).keys()].sort(() => Math.random() - .5); return [0,1,2,3].map(i => d.slice(i*8, i*8+8)); }
let a = 0, b = 0, N = +process.argv[2] || 150;
for (let g = 0; g < N; g++) {
  const hands = deal(), t = (Math.random() * 4) | 0, hist = []; let leader = g & 3, sc = [0, 0];
  for (let k = 0; k < 8; k++) {
    const trick = [];
    for (let i = 0; i < 4; i++) {
      const s = (leader + i) & 3, h = hands[s];
      const c = (s & 1) === 0 ? B.chooseCard({ seat: s, hand: h, trump: t, history: hist, trick }, 120) : B.policy(h, trick, t, s);
      h.splice(h.indexOf(c), 1); trick.push({ seat: s, card: c });
    }
    const w = B.trickWinner(trick, t); let p = 0; trick.forEach(x => p += B.pts(x.card, t)); if (k === 7) p += 10;
    sc[w & 1] += p; hist.push(trick); leader = w;
  }
  a += sc[0]; b += sc[1];
}
console.log('AI team avg', (a/N).toFixed(1), 'vs heuristic', (b/N).toFixed(1));
