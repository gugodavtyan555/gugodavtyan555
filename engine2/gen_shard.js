const E=require('./eng_ru.js'),fs=require('fs');
const [,,inp,out]=process.argv;const items=JSON.parse(fs.readFileSync(inp));
const res=items.map(it=>{const b=Int8Array.from(it.b);const r=E.bestMove(b,it.side,2500,60,[]);return{key:E.posKey(b,it.side),path:r.move.path,depth:r.depth};});
fs.writeFileSync(out,JSON.stringify(res));
