const A=require('./eng_en.js'),O=require('../checkers-en/engine.js');
// hash check
{const b=A.startBoard();let s=-1;for(let k=0;k<200;k++){const ms=A.genMoves(b,s);if(!ms.length)break;const m=ms[Math.random()*ms.length|0];A.make(b,m);s=-s;}}
const k0=A.posKey(A.startBoard(),1);console.log('key ok',k0>0);
function game(newWhite){const b=A.startBoard();let s=-1,hist=[];let n=0;
  for(let ply=0;ply<300;ply++){const newToMove=(s===1)===newWhite;
    const ms=A.genMoves(b,s);if(!ms.length)return newToMove?-1:1;
    let m;
    if(ply<4)m=ms[Math.random()*ms.length|0];
    else if(newToMove){const reps=hist.map(h=>A.posKey(h.b,h.s));reps.push(A.posKey(b,s));m=A.bestMove(Int8Array.from(b),s,300,60,reps).move;}
    else{m=O.bestMove(Array.from(b),s,300,40).move;}
    hist.push({b:Int8Array.from(b),s});A.make(b,m);s=-s;}
  return 0;}
let w=0,l=0,d=0;for(let g=0;g<10;g++){const r=game(g%2===0);r>0?w++:r<0?l++:d++;}
console.log('new engine: W',w,'L',l,'D',d);
