// Ռուսական շաշկի շարժիչ. b[64], r*8+c, r=0 ներքևում (a1 մութ), 1/2 սպիտակ, -1/-2 սև
const DIRS=[[1,1],[1,-1],[-1,1],[-1,-1]];
const inb=(r,c)=>r>=0&&r<8&&c>=0&&c<8;
function startBoard(){const b=new Array(64).fill(0);for(let r=0;r<8;r++)for(let c=0;c<8;c++){if((r+c)%2)continue;if(r<3)b[r*8+c]=1;else if(r>4)b[r*8+c]=-1;}return b;}
function canCap(b,t,side,capd){
  for(const[dr,dc]of DIRS){let r=(t>>3)+dr,c=(t&7)+dc;
    while(inb(r,c)&&b[r*8+c]===0){r+=dr;c+=dc;}
    if(!inb(r,c))continue;const q=r*8+c;
    if(b[q]*side>=0||capd.includes(q))continue;
    const r2=r+dr,c2=c+dc;if(inb(r2,c2)&&b[r2*8+c2]===0)return true;}
  return false;}
function capsFrom(b,from,side,out){
  const v=b[from];b[from]=0;const capd=[],path=[from];
  (function dfs(pos,king){let any=false;
    for(const[dr,dc]of DIRS){let r=(pos>>3)+dr,c=(pos&7)+dc;
      if(!king){
        if(!inb(r,c))continue;const q=r*8+c;
        if(b[q]*side<0&&!capd.includes(q)){const r2=r+dr,c2=c+dc;
          if(inb(r2,c2)&&b[r2*8+c2]===0){any=true;const t=r2*8+c2;capd.push(q);path.push(t);
            dfs(t,side===1?r2===7:r2===0);capd.pop();path.pop();}}
      }else{
        while(inb(r,c)&&b[r*8+c]===0){r+=dr;c+=dc;}
        if(!inb(r,c))continue;const q=r*8+c;
        if(b[q]*side>=0||capd.includes(q))continue;
        let r2=r+dr,c2=c+dc;const lands=[];
        while(inb(r2,c2)&&b[r2*8+c2]===0){lands.push(r2*8+c2);r2+=dr;c2+=dc;}
        if(!lands.length)continue;any=true;capd.push(q);
        const cont=lands.filter(t=>canCap(b,t,side,capd));
        for(const t of(cont.length?cont:lands)){path.push(t);dfs(t,true);path.pop();}
        capd.pop();}
    }
    if(!any&&capd.length)out.push({path:path.slice(),caps:capd.slice()});
  })(from,Math.abs(v)===2);
  b[from]=v;}
function genMoves(b,side){
  const caps=[];for(let i=0;i<64;i++)if(b[i]*side>0)capsFrom(b,i,side,caps);
  if(caps.length)return caps;
  const q=[];
  for(let i=0;i<64;i++){const v=b[i];if(v*side<=0)continue;
    for(const[dr,dc]of DIRS){
      if(Math.abs(v)===1){if(dr!==side)continue;const r=(i>>3)+dr,c=(i&7)+dc;
        if(inb(r,c)&&b[r*8+c]===0)q.push({path:[i,r*8+c],caps:[]});}
      else{let r=(i>>3)+dr,c=(i&7)+dc;while(inb(r,c)&&b[r*8+c]===0){q.push({path:[i,r*8+c],caps:[]});r+=dr;c+=dc;}}
    }}
  return q;}
function make(b,m){const f=m.path[0],t=m.path[m.path.length-1],v=b[f];const capv=m.caps.map(x=>b[x]);
  b[f]=0;for(const x of m.caps)b[x]=0;let nv=v;
  if(Math.abs(v)===1&&m.path.some(p=>v===1?(p>>3)===7:(p>>3)===0))nv=v*2;
  b[t]=nv;return{v,capv};}
function unmake(b,m,u){const f=m.path[0],t=m.path[m.path.length-1];b[t]=0;b[f]=u.v;m.caps.forEach((x,i)=>b[x]=u.capv[i]);}
function evalB(b,side){let s=0;
  for(let i=0;i<64;i++){const v=b[i];if(!v)continue;const r=i>>3,c=i&7,a=Math.abs(v);let val;
    if(a===1){const adv=v>0?r:7-r;val=100+adv*5;if(adv===0)val+=8;if(c>=2&&c<=5&&adv>=2&&adv<=5)val+=3;if(c===0||c===7)val-=2;}
    else{val=330;if(r===c)val+=12;val+=4-Math.abs(c-3.5)-Math.abs(r-3.5);}
    s+=v>0?val:-val;}
  return s*side;}
let seed=123456789;const rnd=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed|0;};
const Z1=new Int32Array(320),Z2=new Int32Array(320);for(let i=0;i<320;i++){Z1[i]=rnd();Z2[i]=rnd();}
function hashOf(b,side){let h1=side>0?0x5bd1e995:0,h2=side>0?0x1b873593:0;
  for(let i=0;i<64;i++){const v=b[i];if(v){const k=i*5+v+2;h1^=Z1[k];h2^=Z2[k];}}
  return(h1>>>11)*4294967296+(h2>>>0);}
const sig=m=>m.path[0]*4096+m.path[m.path.length-1]*64+m.caps.length;
let TT=new Map(),nodes=0,abort=false,deadline=0;
function search(b,side,depth,alpha,beta,ply){
  if((++nodes&4095)===0&&Date.now()>deadline)abort=true;
  if(abort)return 0;
  const moves=genMoves(b,side);
  if(!moves.length)return-10000+ply;
  const forced=moves[0].caps.length>0;
  if(depth<=0&&(!forced||depth<-8))return evalB(b,side);
  const key=hashOf(b,side),e=TT.get(key);let bs0=-1;
  if(e){bs0=e.best;if(e.depth>=depth&&depth>0){if(e.flag===0)return e.val;if(e.flag===1&&e.val>=beta)return e.val;if(e.flag===2&&e.val<=alpha)return e.val;}}
  moves.sort((x,y)=>(sig(y)===bs0)-(sig(x)===bs0)||y.caps.length-x.caps.length);
  let best=-Infinity,bs=-1;const a0=alpha;
  for(const m of moves){const u=make(b,m);const sc=-search(b,-side,depth-1,-beta,-alpha,ply+1);unmake(b,m,u);
    if(abort)return 0;if(sc>best){best=sc;bs=sig(m);}if(sc>alpha)alpha=sc;if(alpha>=beta)break;}
  TT.set(key,{depth,val:best,flag:best<=a0?2:best>=beta?1:0,best:bs});
  return best;}
function bestMove(b0,side,ms,maxD){
  const b=b0.slice();if(TT.size>2e6)TT=new Map();nodes=0;abort=false;deadline=Date.now()+ms;
  const moves=genMoves(b,side);if(!moves.length)return null;
  if(moves.length===1)return{move:moves[0],score:0,depth:0,forced:true,nodes:0};
  let best=moves[0],bestScore=0,done=0;
  for(let d=1;d<=(maxD||40);d++){let alpha=-Infinity,cb=null,cs=-Infinity;
    for(const m of moves){const u=make(b,m);const sc=-search(b,-side,d-1,-Infinity,-alpha,1);unmake(b,m,u);
      if(abort)break;if(sc>cs){cs=sc;cb=m;}if(sc>alpha)alpha=sc;}
    if(abort)break;best=cb;bestScore=cs;done=d;
    moves.splice(moves.indexOf(cb),1);moves.unshift(cb);
    if(Math.abs(bestScore)>9000)break;}
  return{move:best,score:bestScore,depth:done,nodes};}
if(typeof module!=='undefined')module.exports={startBoard,genMoves,make,unmake,bestMove};
