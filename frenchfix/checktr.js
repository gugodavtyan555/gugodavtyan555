// node checktr.js <ep> — counts how many frames each numbered transition (N°2…N°7) is visible (vertical Shorts)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const ep=path.resolve(process.argv[2]),D={timeline:JSON.parse(fs.readFileSync(ep+'/timeline.json')),scenes:JSON.parse(fs.readFileSync(ep+'/scenes.json'))};
const b=await chromium.launch(),pg=await b.newPage({viewport:{width:1080,height:1920}});await pg.addInitScript(d=>{window.DATA=d},D);await pg.goto('file://'+path.resolve(__dirname,'video.html'));
const seen={};for(let f=0;f<D.timeline.total*30;f++){const r=await pg.evaluate(t=>{render(t);const e=document.querySelector('#trn');return e&&e.style.display!=='none'?e.textContent:''},f/30);if(r)seen[r]=(seen[r]||0)+1}
console.log(JSON.stringify(seen));await b.close()})();
