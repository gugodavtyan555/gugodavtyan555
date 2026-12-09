const A=require('./eng_ru2.js'),O=require('./eng_ru.js');
const ms=+process.argv[2]||100,games=+process.argv[3]||10,sd=+process.argv[4]||1;
let s=sd*7919;const rn=()=>{s=(s*1103515245+12345)&0x7fffffff;return s/0x7fffffff;};
function game(aWhite){const b=A.startBoard();let side=1,hist=[];
  for(let ply=0;ply<240;ply++){const aMove=(side===1)===aWhite;
    const mv=A.genMoves(b,side);if(!mv.length)return aMove?-1:1;
    let m;if(ply<6)m=mv[rn()*mv.length|0];
    else if(aMove){const reps=hist.map(h=>A.posKey(h.b,h.s));reps.push(A.posKey(b,side));m=A.bestMove(b,side,ms,60,reps).move;}
    else{m=O.bestMove(Int8Array.from(b),side,ms,60,hist.map(h=>O.posKey(h.b,h.s)).concat([O.posKey(b,side)])).move;}
    hist.push({b:Int8Array.from(b),s:side});
    // apply move on A's board (same rules)
    A.make(b,m);side=-side;
    if(hist.length>120&&0)break;}
  return 0;}
let w=0,l=0,d=0;for(let g=0;g<games;g++){const r=game(g%2===0);r>0?w++:r<0?l++:d++;}
console.log(JSON.stringify({w,l,d}));
