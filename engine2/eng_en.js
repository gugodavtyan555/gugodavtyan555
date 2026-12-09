// Ընդհանուր որոնման միջուկ (alpha-beta/PVS, TT, history, կրկնության հայտնաբերում)
const DIRS=[[1,1],[1,-1],[-1,1],[-1,-1]];
const N=new Int8Array(256).fill(-1),J=new Int8Array(256).fill(-1);
for(let i=0;i<64;i++){const r=i>>3,c=i&7;DIRS.forEach(([dr,dc],d)=>{
  if(r+dr>=0&&r+dr<8&&c+dc>=0&&c+dc<8)N[i*4+d]=(r+dr)*8+c+dc;
  if(r+2*dr>=0&&r+2*dr<8&&c+2*dc>=0&&c+2*dc<8)J[i*4+d]=(r+2*dr)*8+c+2*dc;});}
function startBoard(){const b=new Int8Array(64);for(let r=0;r<8;r++)for(let c=0;c<8;c++){if((r+c)%2)continue;if(r<3)b[r*8+c]=1;else if(r>4)b[r*8+c]=-1;}return b;}
let seed=2463534242;const rnd=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed|0;};
const Z1=new Int32Array(320),Z2=new Int32Array(320);for(let i=0;i<320;i++){Z1[i]=rnd();Z2[i]=rnd();}
const S1=rnd(),S2=rnd();let H1=0,H2=0;
function fullHash(b){H1=0;H2=0;for(let i=0;i<64;i++){const v=b[i];if(v){H1^=Z1[i*5+v+2];H2^=Z2[i*5+v+2];}}}
const keyOf=side=>(((H1^(side>0?S1:0))>>>11)*4294967296)+((H2^(side>0?S2:0))>>>0);
function posKey(b,side){const a=H1,c=H2;fullHash(b);const k=keyOf(side);H1=a;H2=c;return k;}
const sig=m=>m.path[0]*4096+m.path[m.path.length-1]*64+m.caps.length;
let TT=new Map(),HIST=new Int32Array(4096),nodes=0,abort=false,deadline=0,RS=[];
function search(b,side,depth,alpha,beta,ply){
  if((++nodes&2047)===0&&Date.now()>deadline)abort=true;
  if(abort)return 0;
  const moves=genMoves(b,side);
  if(!moves.length)return-10000+ply;
  const forced=moves[0].caps.length>0;
  if(depth<=0&&(!forced||depth<-10))return evalB(b,side);
  const key=keyOf(side);
  for(let j=RS.length-1;j>=0;j--)if(RS[j]===key)return 0;
  const e=TT.get(key);let bs0=-1;
  if(e){bs0=e.best;if(e.depth>=depth&&depth>0){if(e.flag===0)return e.val;if(e.flag===1&&e.val>=beta)return e.val;if(e.flag===2&&e.val<=alpha)return e.val;}}
  for(const m of moves)m.s=sig(m)===bs0?1e9:m.caps.length*1000+HIST[m.path[0]*64+m.path[m.path.length-1]];
  moves.sort((x,y)=>y.s-x.s);
  RS.push(key);
  let best=-Infinity,bs=-1,first=true;const a0=alpha;
  for(const m of moves){const u=make(b,m);let sc;
    if(first)sc=-search(b,-side,depth-1,-beta,-alpha,ply+1);
    else{sc=-search(b,-side,depth-1,-alpha-1,-alpha,ply+1);if(sc>alpha&&sc<beta&&!abort)sc=-search(b,-side,depth-1,-beta,-alpha,ply+1);}
    unmake(b,m,u);first=false;
    if(abort){RS.pop();return 0;}
    if(sc>best){best=sc;bs=sig(m);}if(sc>alpha)alpha=sc;
    if(alpha>=beta){if(!m.caps.length)HIST[m.path[0]*64+m.path[m.path.length-1]]+=depth*depth;break;}}
  RS.pop();
  TT.set(key,{depth,val:best,flag:best<=a0?2:best>=beta?1:0,best:bs});
  return best;}
function bestMove(b0,side,ms,maxD,reps){
  const b=Int8Array.from(b0);if(TT.size>3e6)TT=new Map();HIST.fill(0);nodes=0;abort=false;deadline=Date.now()+ms;
  const base=(reps||[]).slice();fullHash(b);
  const moves=genMoves(b,side);if(!moves.length)return null;
  if(moves.length===1)return{move:moves[0],score:0,depth:0,forced:true,nodes:0};
  let best=moves[0],bestScore=0,done=0;
  for(let d=1;d<=(maxD||60);d++){let alpha=-Infinity,cb=null,cs=-Infinity;RS=base.slice();let first=true;
    for(const m of moves){const u=make(b,m);let sc;
      if(first)sc=-search(b,-side,d-1,-Infinity,Infinity,1);
      else{sc=-search(b,-side,d-1,-alpha-1,-alpha,1);if(sc>alpha&&!abort)sc=-search(b,-side,d-1,-Infinity,-alpha,1);}
      unmake(b,m,u);first=false;
      if(abort)break;if(sc>cs){cs=sc;cb=m;}if(sc>alpha)alpha=sc;}
    if(abort){if(cb){best=cb;bestScore=cs;}break;}best=cb;bestScore=cs;done=d;
    moves.splice(moves.indexOf(cb),1);moves.unshift(cb);
    if(Math.abs(bestScore)>9000||Date.now()-(deadline-ms)>ms*0.85)break;}
  return{move:best,score:bestScore,depth:done,nodes};}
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
