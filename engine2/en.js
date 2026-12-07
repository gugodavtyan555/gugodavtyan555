// Անգլիական շաշկի
function capsFrom(b,from,side,out){
  const v=b[from];b[from]=0;const capd=[],path=[from];
  (function dfs(pos,king){let any=false;const d0=king?0:(side===1?0:2),d1=king?4:d0+2;
    for(let d=d0;d<d1;d++){const q=N[pos*4+d];if(q<0||b[q]*side>=0)continue;const t=J[pos*4+d];
      if(t>=0&&b[t]===0&&!capd.includes(q)){any=true;capd.push(q);path.push(t);
        const promo=!king&&(side===1?(t>>3)===7:(t>>3)===0);
        if(promo)out.push({path:path.slice(),caps:capd.slice()});else dfs(t,king);
        capd.pop();path.pop();}}
    if(!any&&capd.length)out.push({path:path.slice(),caps:capd.slice()});
  })(from,Math.abs(v)===2);
  b[from]=v;}
function genMoves(b,side){
  const caps=[];for(let i=0;i<64;i++)if(b[i]*side>0)capsFrom(b,i,side,caps);
  if(caps.length)return caps;
  const q=[];
  for(let i=0;i<64;i++){const v=b[i];if(v*side<=0)continue;const k=Math.abs(v)===2,d0=k?0:(side===1?0:2),d1=k?4:d0+2;
    for(let d=d0;d<d1;d++){const t=N[i*4+d];if(t>=0&&b[t]===0)q.push({path:[i,t],caps:[]});}}
  return q;}
function make(b,m){const f=m.path[0],t=m.path[m.path.length-1],v=b[f];const u={v,capv:m.caps.map(x=>b[x]),h1:H1,h2:H2};
  H1^=Z1[f*5+v+2];H2^=Z2[f*5+v+2];b[f]=0;
  m.caps.forEach((x,i)=>{H1^=Z1[x*5+u.capv[i]+2];H2^=Z2[x*5+u.capv[i]+2];b[x]=0;});
  let nv=v;if(Math.abs(v)===1&&((v===1&&(t>>3)===7)||(v===-1&&(t>>3)===0)))nv=v*2;
  b[t]=nv;H1^=Z1[t*5+nv+2];H2^=Z2[t*5+nv+2];return u;}
function unmake(b,m,u){const f=m.path[0],t=m.path[m.path.length-1];b[t]=0;b[f]=u.v;m.caps.forEach((x,i)=>b[x]=u.capv[i]);H1=u.h1;H2=u.h2;}
const ADV=[0,1,3,6,10,15,22,0];
function evalB(b,side){let s=0,nw=0,nb=0,kw=0,kb=0;
  for(let i=0;i<64;i++){const v=b[i];if(!v)continue;const w=v>0,j=w?i:63-i,r=j>>3,c=j&7,a=Math.abs(v);let val;
    if(a===1){val=100+ADV[r];if(r===0)val+=(c===2||c===6)?12:5;if(r>=2&&r<=5&&c>=2&&c<=5)val+=3;if(c===0||c===7)val-=3;w?nw++:nb++;}
    else{val=168+6-Math.abs(c-3.5)*1.2-Math.abs(r-3.5)*1.2;w?kw++:kb++;}
    s+=w?val:-val;}
  // վերջնախաղ՝ առավելություն ունեցողը մոտենում է թշնամուն
  const tw=nw+kw,tb=nb+kb;
  if(tw+tb<=10&&(kw||kb)){const adv=(kw*168+nw*100)-(kb*168+nb*100);
    if(adv>=60||adv<=-60){let dist=0,cnt=0;for(let i=0;i<64;i++)if(b[i]*adv>0&&Math.abs(b[i])===2)for(let j=0;j<64;j++)if(b[j]*adv<0){dist+=Math.abs((i>>3)-(j>>3))+Math.abs((i&7)-(j&7));cnt++;}
      if(cnt)s+=(adv>0?1:-1)*(14-Math.min(14,dist/cnt))*2;}}
  return s*side;}
if(typeof module!=='undefined')module.exports={startBoard,genMoves,make,unmake,bestMove,posKey};
