// node checkl.js <ep> — landscape dialogue layout check: bubble bottom for every 3rd word of every segment
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const ep=path.resolve(process.argv[2]),D={timeline:JSON.parse(fs.readFileSync(ep+'/timeline.json')),scenes:JSON.parse(fs.readFileSync(ep+'/scenes.json'))};
const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1920,height:1080}});await pg.addInitScript(d=>{window.DATA=d},D);
let err=0;pg.on('pageerror',e=>{console.log('ERR',e.message);err++});await pg.goto('file://'+path.resolve(__dirname,'video.html'));await pg.evaluate(()=>document.fonts.load('100px Anton'));
let bad=0,maxb=0;for(const s of D.timeline.segments)for(let i=0;i<s.words.length;i+=3){await pg.evaluate(t=>render(t),s.words[i][1]+.02);const r=await pg.evaluate(()=>{const e=document.querySelector('#bub').getBoundingClientRect(),c=[...document.querySelectorAll('.dcard,#chip')].map(x=>x.getBoundingClientRect()).filter(x=>x.width);return[Math.round(e.bottom),Math.max(0,...c.map(x=>x.right))]});maxb=Math.max(maxb,r[0]);if(r[0]>540||r[1]>1310){bad++;console.log('LAYOUT',s.id,i,r)}}
console.log('max bubble bottom',maxb,bad||err?'ISSUES '+(bad+err):'layout ok');await b.close()})();
