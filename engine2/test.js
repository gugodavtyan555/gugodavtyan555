for(const g of ['en','ru']){const E=require('./eng_'+g+'.js');const b=E.startBoard();
function perft(b,s,d){if(!d)return 1;let n=0;for(const m of E.genMoves(b,s)){const u=E.make(b,m);n+=perft(b,-s,d-1);E.unmake(b,m,u);}return n;}
console.log(g,[1,2,3,4,5,6].map(d=>perft(b,g==='en'?-1:1,d)).join(' '));
const t=Date.now();const r=E.bestMove(b,g==='en'?-1:1,2000,60,[]);console.log(r.depth,r.score,r.nodes,Date.now()-t);}
