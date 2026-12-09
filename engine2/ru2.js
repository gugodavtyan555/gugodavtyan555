// Ռուսական շաշկի (թռչող դամա, տղամարդը հետ է կտրում)
function canCap(b,t,side,capd){
  for(let d=0;d<4;d++){let q=t;while((q=N[q*4+d])>=0&&b[q]===0);
    if(q<0||b[q]*side>=0||capd.includes(q))continue;const n=N[q*4+d];if(n>=0&&b[n]===0)return true;}
  return false;}
function capsFrom(b,from,side,out){
  const v=b[from];b[from]=0;const capd=[],path=[from];
  (function dfs(pos,king){let any=false;
    for(let d=0;d<4;d++){
      if(!king){const q=N[pos*4+d];if(q<0||b[q]*side>=0)continue;const t=J[pos*4+d];
        if(t>=0&&b[t]===0&&!capd.includes(q)){any=true;capd.push(q);path.push(t);dfs(t,side===1?(t>>3)===7:(t>>3)===0);capd.pop();path.pop();}}
      else{let q=pos;while((q=N[q*4+d])>=0&&b[q]===0);
        if(q<0||b[q]*side>=0||capd.includes(q))continue;
        const lands=[];let t=N[q*4+d];while(t>=0&&b[t]===0){lands.push(t);t=N[t*4+d];}
        if(!lands.length)continue;any=true;capd.push(q);
        const cont=lands.filter(x=>canCap(b,x,side,capd));
        for(const x of(cont.length?cont:lands)){path.push(x);dfs(x,true);path.pop();}
        capd.pop();}}
    if(!any&&capd.length)out.push({path:path.slice(),caps:capd.slice()});
  })(from,Math.abs(v)===2);
  b[from]=v;}
function genMoves(b,side){
  const caps=[];for(let i=0;i<64;i++)if(b[i]*side>0)capsFrom(b,i,side,caps);
  if(caps.length)return caps;
  const q=[];
  for(let i=0;i<64;i++){const v=b[i];if(v*side<=0)continue;
    if(Math.abs(v)===1){for(let d=side===1?0:2;d<(side===1?2:4);d++){const t=N[i*4+d];if(t>=0&&b[t]===0)q.push({path:[i,t],caps:[]});}}
    else for(let d=0;d<4;d++){let t=i;while((t=N[t*4+d])>=0&&b[t]===0)q.push({path:[i,t],caps:[]});}}
  return q;}
function make(b,m){const f=m.path[0],t=m.path[m.path.length-1],v=b[f];const u={v,capv:m.caps.map(x=>b[x]),h1:H1,h2:H2};
  H1^=Z1[f*5+v+2];H2^=Z2[f*5+v+2];b[f]=0;
  m.caps.forEach((x,i)=>{H1^=Z1[x*5+u.capv[i]+2];H2^=Z2[x*5+u.capv[i]+2];b[x]=0;});
  let nv=v;if(Math.abs(v)===1&&m.path.some(p=>v===1?(p>>3)===7:(p>>3)===0))nv=v*2;
  b[t]=nv;H1^=Z1[t*5+nv+2];H2^=Z2[t*5+nv+2];return u;}
function unmake(b,m,u){const f=m.path[0],t=m.path[m.path.length-1];b[t]=0;b[f]=u.v;m.caps.forEach((x,i)=>b[x]=u.capv[i]);H1=u.h1;H2=u.h2;}
const ADV=[0,2,5,9,14,20,28,0];
function evalB(b,side){let s=0,nw=0,nb=0;
  for(let i=0;i<64;i++){const v=b[i];if(!v)continue;const w=v>0,j=w?i:63-i,r=j>>3,c=j&7,a=Math.abs(v);let val;
    if(a===1){val=100+ADV[r];if(r===0)val+=(c===2||c===4)?10:4;if(r>=2&&r<=5&&c>=2&&c<=5)val+=4;if(c===0||c===7)val-=3;
      // պաշտպանվածություն՝ ընկեր քար ետևում
      const bk=w?-1:1,q1=N[i*4+(w?2:0)],q2=N[i*4+(w?3:1)];
      if(q1>=0&&b[q1]*v>0)val+=3;if(q2>=0&&b[q2]*v>0)val+=3;w?nw++:nb++;}
    else{val=330;if(r===c||r+c===7)val+=(r===c?14:4);val+=4-Math.abs(c-3.5)-Math.abs(r-3.5);w?nw++:nb++;}
    s+=w?val:-val;}
  // առավելության դեպքում՝ փոխանակումների խրախուսում
  const tot=nw+nb;if(s>60)s+=(24-tot)*1.5;else if(s<-60)s-=(24-tot)*1.5;
  return s*side;}
if(typeof module!=='undefined')module.exports={startBoard,genMoves,make,unmake,bestMove,posKey};
