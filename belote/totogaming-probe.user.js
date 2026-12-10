// ==UserScript==
// @name         Belote demo probe
// @match        https://sg-game-hallv1-client.skillgames-p2p.bet/*
// @run-at       document-idle
// @grant        none
// ==/UserScript==
(function(){
  if(!/isDemoGame=true/.test(location.search)) return; // demo only
  const b=document.createElement('button');b.textContent='📋 DOM';
  b.style.cssText='position:fixed;top:4px;right:4px;z-index:2147483647;padding:8px';
  b.onclick=()=>{
    const cv=[...document.querySelectorAll('canvas')].map(c=>c.width+'x'+c.height);
    const cls={};document.querySelectorAll('[class]').forEach(e=>String(e.className).split(/\s+/).forEach(c=>c&&(cls[c]=(cls[c]||0)+1)));
    const out='canvas:'+JSON.stringify(cv)+'\niframes:'+document.querySelectorAll('iframe').length+
      '\nclasses:'+Object.entries(cls).sort((a,b)=>b[1]-a[1]).slice(0,80).map(x=>x.join('=')).join(' ')+
      '\nBODY:\n'+document.body.outerHTML.slice(0,12000);
    const t=document.createElement('textarea');t.value=out;t.style.cssText='position:fixed;inset:40px 4px 4px 4px;z-index:2147483647;width:calc(100% - 8px)';
    document.body.appendChild(t);t.select();try{document.execCommand('copy')}catch(e){}
  };
  document.body.appendChild(b);
})();
