// Belote AI (32 cards, 4 players, teams 0&2 vs 1&3). Works in Safari (Userscripts/Tampermonkey) and Node.
// card = suit*8 + rank ; suit 0..3 ; rank 0..7 = 7,8,9,10,J,Q,K,A
(function (root) {
  const TP = [0, 0, 14, 10, 20, 3, 4, 11];      // trump points
  const NP = [0, 0, 0, 10, 2, 3, 4, 11];        // non-trump points
  const TO = [0, 1, 6, 4, 7, 2, 3, 5];          // trump power
  const NO = [0, 1, 2, 6, 3, 4, 5, 7];          // plain power
  const suit = c => c >> 3, rank = c => c & 7;
  const pts = (c, t) => (suit(c) === t ? TP : NP)[rank(c)];
  const pow = (c, t) => (suit(c) === t ? 100 + TO[rank(c)] : NO[rank(c)]);

  function trickWinner(trick, t) { // trick: [{seat,card}]
    const L = suit(trick[0].card); let b = trick[0];
    for (const p of trick) {
      const s = suit(p.card), bs = suit(b.card);
      if (s === t && bs !== t) b = p;
      else if (s === bs && pow(p.card, t) > pow(b.card, t)) b = p;
    }
    return b.seat;
  }
  function legal(hand, trick, t, seat) {
    if (!trick.length) return hand.slice();
    const L = suit(trick[0].card), w = trickWinner(trick, t);
    const best = trick.filter(p => suit(p.card) === t).reduce((m, p) => Math.max(m, pow(p.card, t)), -1);
    const follow = hand.filter(c => suit(c) === L);
    if (follow.length) {
      if (L === t) { const up = follow.filter(c => pow(c, t) > best); return up.length ? up : follow; }
      return follow;
    }
    if (((w + 2) & 3) === seat) return hand.slice();           // partner is winning
    const tr = hand.filter(c => suit(c) === t);
    if (tr.length) { const up = tr.filter(c => pow(c, t) > best); return up.length ? up : tr; }
    return hand.slice();
  }
  // heuristic policy used for playouts
  function policy(hand, trick, t, seat) {
    const L = legal(hand, trick, t, seat);
    if (L.length === 1) return L[0];
    const val = c => pts(c, t), low = (a, b) => pow(a, t) - pow(b, t);
    if (!trick.length) { // lead: top trump if holding J/9, else highest plain, else low
      const tr = L.filter(c => suit(c) === t).sort((a, b) => pow(b, t) - pow(a, t));
      if (tr.length && (rank(tr[0]) === 4)) return tr[0];
      const aces = L.filter(c => suit(c) !== t && rank(c) === 7);
      if (aces.length) return aces[0];
      return L.slice().sort(low)[0];
    }
    const w = trickWinner(trick, t), partner = ((w + 2) & 3) === seat;
    if (partner) return L.slice().sort((a, b) => val(b) - val(a) || low(a, b))[0]; // feed points
    const wins = L.filter(c => trickWinner(trick.concat([{ seat, card: c }]), t) === seat).sort(low);
    if (wins.length) return wins[0];
    return L.slice().sort((a, b) => val(a) - val(b) || low(a, b))[0]; // dump cheapest
  }
  function playout(hands, trick, turn, t, tricksPlayed) {
    hands = hands.map(h => h.slice()); trick = trick.slice(); const sc = [0, 0];
    while (true) {
      while (trick.length < 4) {
        const c = policy(hands[turn], trick, t, turn);
        hands[turn].splice(hands[turn].indexOf(c), 1); trick.push({ seat: turn, card: c }); turn = (turn + 1) & 3;
      }
      const w = trickWinner(trick, t); let s = 0; for (const p of trick) s += pts(p.card, t);
      tricksPlayed++; if (tricksPlayed === 8) s += 10;
      sc[w & 1] += s; trick = []; turn = w;
      if (tricksPlayed === 8) return sc;
    }
  }
  function infer(history, t) { // void[seat][suit]
    const v = [0, 1, 2, 3].map(() => [false, false, false, false]);
    for (const tr of history) {
      const L = suit(tr[0].card);
      for (let i = 1; i < tr.length; i++) {
        const p = tr[i], w = trickWinner(tr.slice(0, i), t);
        if (suit(p.card) !== L) { v[p.seat][L] = true;
          if (((w + 2) & 3) !== p.seat && suit(p.card) !== t) v[p.seat][t] = true; }
      }
    }
    return v;
  }
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = (Math.random() * (i + 1)) | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };

  // state: {seat, hand:[cards], trump, history:[[{seat,card}x4]...], trick:[{seat,card}...]}
  function chooseCard(st, samples) {
    const t = st.trump, me = st.seat, L = legal(st.hand, st.trick, t, me);
    if (L.length === 1) return L[0];
    samples = samples || 300;
    const seen = new Set(st.hand);
    st.history.forEach(tr => tr.forEach(p => seen.add(p.card))); st.trick.forEach(p => seen.add(p.card));
    const unk = []; for (let c = 0; c < 32; c++) if (!seen.has(c)) unk.push(c);
    const played = st.history.length;
    const need = [0, 1, 2, 3].map(s => s === me ? 0 : 8 - played - (st.trick.some(p => p.seat === s) ? 1 : 0));
    const void_ = infer(st.history.concat(st.trick.length ? [st.trick] : []), t);
    const tot = L.map(() => 0); let n = 0;
    for (let k = 0; k < samples; k++) {
      let hands = null;
      for (let tries = 0; tries < 30 && !hands; tries++) {
        const cards = shuffle(unk.slice()), h = [[], [], [], []], cap = need.slice(); let ok = true;
        for (const c of cards) {
          const el = [0, 1, 2, 3].filter(s => s !== me && cap[s] > 0 && !void_[s][suit(c)]);
          if (!el.length) { ok = false; break; }
          const s = el[(Math.random() * el.length) | 0]; h[s].push(c); cap[s]--;
        }
        if (ok) hands = h;
      }
      if (!hands) continue;
      hands[me] = st.hand.slice(); n++;
      L.forEach((c, i) => {
        const hh = hands.map(h => h.slice()); hh[me].splice(hh[me].indexOf(c), 1);
        const tr = st.trick.concat([{ seat: me, card: c }]); let turn = (me + 1) & 3, tp = played;
        let r;
        if (tr.length === 4) { // I complete the trick
          const w = trickWinner(tr, t); let s = 0; tr.forEach(p => s += pts(p.card, t)); tp++;
          if (tp === 8) s += 10; const sc = [0, 0]; sc[w & 1] += s;
          if (tp < 8) { const q = playout(hh, [], w, t, tp); sc[0] += q[0]; sc[1] += q[1]; }
          r = sc;
        } else r = playout(hh, tr, turn, t, tp);
        tot[i] += (r[me & 1] - r[(me + 1) & 1]);
      });
    }
    if (!n) return policy(st.hand, st.trick, t, me);
    let bi = 0; tot.forEach((v, i) => { if (v > tot[bi]) bi = i; }); return L[bi];
  }
  // bidding: returns trump suit to take, or -1 to pass. hand = 5-8 cards
  function chooseBid(hand, minScore) {
    let best = -1, bs = -1;
    for (let t = 0; t < 4; t++) {
      let s = 0, nt = 0; for (const c of hand) { if (suit(c) === t) { s += TP[rank(c)] * 1.3; nt++; } else s += NP[rank(c)] * 0.5; }
      s += nt * 4; if (hand.includes(t * 8 + 4) && hand.includes(t * 8 + 2)) s += 15;
      if (s > bs) { bs = s; best = t; }
    }
    return bs >= (minScore || 62) ? best : -1;
  }
  const api = { chooseCard, chooseBid, legal, trickWinner, policy, pts, suit, rank };
  if (typeof module !== 'undefined') module.exports = api; else root.BeloteAI = api;
})(typeof window !== 'undefined' ? window : globalThis);
