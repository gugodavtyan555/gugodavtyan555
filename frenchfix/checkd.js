// node checkd.js <ep> — dialogue layout check: bubble height at end of every segment, cover text bounds
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const ep=path.resolve(process.argv[2]),D={timeline:JSON.parse(fs.readFileSync(ep+'/timeline.json')),scenes:JSON.parse(fs.readFileSync(ep+'/scenes.json'))};
const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1080,height:1920}});await pg.addInitScript(d=>{window.DATA=d},D);
pg.on('pageerror',e=>console.log('PAGEERR',e.message));await pg.goto('file://'+path.resolve(__dirname,'video.html'));await pg.evaluate(()=>document.fonts.load('100px Anton'));
let bad=0;await pg.evaluate(()=>render(0));
const c=await pg.evaluate(()=>['.ta','.tb span','.pill span','.stp'].map(s=>{const r=document.querySelector('#cover '+s).getBoundingClientRect();return[s,Math.round(r.left),Math.round(r.right)]}));
c.forEach(x=>{if(x[1]<0||x[2]>1080){console.log('COVER OVERFLOW',x);bad++}});
for(const s of D.timeline.segments){await pg.evaluate(t=>render(t),s.end-.05);const r=await pg.evaluate(()=>{const e=document.querySelector('#bub').getBoundingClientRect();return Math.round(e.bottom)});if(r>880){console.log('BUBBLE LOW',s.id,r);bad++}
 const gp=await pg.evaluate(()=>{const sp=[...document.querySelectorAll('#bub .w')].map(e=>e.getBoundingClientRect());let m=99;for(let i=1;i<sp.length;i++){if(Math.abs(sp[i].top-sp[i-1].top)<8)m=Math.min(m,sp[i].left-sp[i-1].right)}return m});if(gp<2){console.log('GLUED WORDS ON SCREEN',s.id,gp);bad++}
 const o=await pg.evaluate(()=>{const R=document.querySelector('#card-r'),G=document.querySelector('#card-g');if(R.style.display=='none'||G.style.display=='none')return 0;return Math.max(R.offsetTop+R.offsetHeight-G.offsetTop,G.offsetTop+G.offsetHeight-1910)});if(o>0){console.log('CARDS OVERLAP',s.id,o);bad++}}
console.log(bad?'ISSUES '+bad:'layout ok');await b.close()})();
