const E=require('./engine.js');const b=E.startBoard();
function perft(b,s,d){if(!d)return 1;let n=0;for(const m of E.genMoves(b,s)){const u=E.make(b,m);n+=perft(b,-s,d-1);E.unmake(b,m,u);}return n;}
for(let d=1;d<=6;d++)console.log(d,perft(b,-1,d));
const r=E.bestMove(b,-1,1500);console.log(r.depth,r.score,r.nodes);
