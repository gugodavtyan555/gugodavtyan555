const E=require('./eng_ru.js'),fs=require('fs'),cp=require('child_process');
const book={};
async function run(items,tag){const K=4,sh=Array.from({length:K},()=>[]);items.forEach((x,i)=>sh[i%K].push(x));
  await Promise.all(sh.map((s,i)=>new Promise(res=>{const f=`/tmp/sh_${tag}_${i}`;fs.writeFileSync(f+'.in',JSON.stringify(s));
    cp.execFile('node',['gen_shard.js',f+'.in',f+'.out'],()=>res());})));
  const out=new Array(items.length);for(let s=0;s<K;s++){const r=JSON.parse(fs.readFileSync(`/tmp/sh_${tag}_${s}.out`));r.forEach((x,j)=>out[j*K+s]=x);}return out;}
async function side(me,nMoves){
  let level=[];const b0=E.startBoard();
  if(me===1)level=[{b:Array.from(b0),side:1}];
  else for(const m of E.genMoves(b0,1)){const b=Int8Array.from(b0);E.make(b,m);level.push({b:Array.from(b),side:-1});}
  for(let n=0;n<nMoves;n++){
    const seen=new Set();level=level.filter(x=>{const k=E.posKey(Int8Array.from(x.b),x.side);if(seen.has(k)||book[k])return false;seen.add(k);return true;});
    console.log('me',me,'move',n,'positions',level.length);
    const res=await run(level,me+'_'+n);const next=[];
    res.forEach((r,i)=>{book[r.key]=r.path;
      const b=Int8Array.from(level[i].b);const m=E.genMoves(b,me).find(m=>m.path.join()===r.path.join());E.make(b,m);
      for(const o of E.genMoves(b,-me)){const c=Int8Array.from(b);E.make(c,o);next.push({b:Array.from(c),side:me});}});
    level=next;}
}
(async()=>{await side(1,4);await side(-1,3);fs.writeFileSync('book.json',JSON.stringify(book));console.log('done',Object.keys(book).length);})();
