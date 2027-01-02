// layout check: overflow of text boxes + frames at key moments
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const ep=process.argv[2],D={timeline:JSON.parse(fs.readFileSync(ep+'/timeline.json')),scenes:JSON.parse(fs.readFileSync(ep+'/scenes.json'))};
const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1080,height:1920}});pg.on('pageerror',e=>{console.log('ERR',e.message)});
await pg.addInitScript(d=>{window.DATA=d},D);await pg.goto('file:///workspace/gugodavtyan555/frenchfix/quiz.html');await pg.evaluate(()=>document.fonts.load('100px Anton'));
const G={};D.timeline.segments.forEach(s=>G[s.id]=s);
for(let k=1;k<=D.scenes.qs.length;k++){for(const [nm,t] of [['q',G['e'+k].end+.5],['r',G['r'+k].start+.6]]){await pg.evaluate(t=>render(t),t);
 const bad=await pg.evaluate(()=>[...document.querySelectorAll('#fr,.opt,#lit .l2,#pill')].filter(e=>e.offsetParent!==null).map(e=>{const r=e.getBoundingClientRect();return [e.id||e.className,Math.round(r.left),Math.round(r.right),e.scrollWidth>e.clientWidth+2]}).filter(x=>x[1]<20||x[2]>1060||x[3]));
 console.log(k,nm,JSON.stringify(bad));if(process.argv[3])await pg.screenshot({path:`${process.argv[3]}/k${k}${nm}.jpg`,type:'jpeg',quality:70})}}
await pg.evaluate(t=>render(t),0.05);if(process.argv[3])await pg.screenshot({path:`${process.argv[3]}/hook.jpg`,type:'jpeg',quality:70});
await pg.evaluate(t=>render(t),G.out.start+.5);if(process.argv[3])await pg.screenshot({path:`${process.argv[3]}/out.jpg`,type:'jpeg',quality:70});
await b.close()})();
