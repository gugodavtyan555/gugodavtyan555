// 3D stage for Shorts (scenes.json "three": true). Bundled with esbuild → stage3d.js, injected by render3d.js after video.html.
// All models are built from primitives here: no downloaded assets.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
const {timeline:TL,scenes:SC}=window.DATA,S={};TL.segments.forEach(s=>S[s.id]=s);
const c01=x=>Math.max(0,Math.min(1,x)),back=p=>{p=c01(p);const c=1.7;return 1+(c+1)*(p-1)**3+c*(p-1)**2},ease=p=>{p=c01(p);return p*p*(3-2*p)};
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const M=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.55,...o});
const mesh=(g,m,x=0,y=0,z=0,p)=>{const o=new T.Mesh(g,typeof m==='object'?m:M(m));o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p&&p.add(o);return o};
const sph=(r,m,x,y,z,p,sx=1,sy=1,sz=1)=>{const o=mesh(new T.SphereGeometry(r,36,26),m,x,y,z,p);o.scale.set(sx,sy,sz);return o};
const cyl=(a,b,h,m,x,y,z,p,n=32)=>mesh(new T.CylinderGeometry(a,b,h,n),m,x,y,z,p);
const cap=(r,l,m,x,y,z,p)=>mesh(new T.CapsuleGeometry(r,l,10,24),m,x,y,z,p);
const box=(w,h,d,m,x,y,z,p,r=.04)=>mesh(new RoundedBoxGeometry(w,h,d,4,r),m,x,y,z,p);
const tube=(pts,r,m,p,seg=40)=>mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(q=>new T.Vector3(...q))),seg,r,12),m,0,0,0,p);
const grp=(x=0,y=0,z=0,p)=>{const g=new T.Group();g.position.set(x,y,z);p&&p.add(g);return g};
const tex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t};

const W=1080,H=1920,R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setPixelRatio(1);R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.15;
R.domElement.id='gl';R.domElement.style.cssText='position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:0';
const sc=new T.Scene(),cam=new T.PerspectiveCamera(32,W/H,.1,200);sc.fog=new T.Fog(0x2b3a78,16,46);

// ---- sky, lights
sc.background=tex(16,512,(g,w,h)=>{const l=g.createLinearGradient(0,0,0,h);l.addColorStop(0,'#141b4d');l.addColorStop(.45,'#3b4aa0');l.addColorStop(.7,'#c77fa8');l.addColorStop(1,'#ffb27a');g.fillStyle=l;g.fillRect(0,0,w,h)});
sc.add(new T.HemisphereLight(0xaec4ff,0x5a3a2a,1.15));
const key=new T.DirectionalLight(0xfff0d8,2.5);key.position.set(3.5,8,7);key.castShadow=true;key.shadow.mapSize.set(2048,2048);Object.assign(key.shadow.camera,{left:-5,right:5,top:7,bottom:-3,near:1,far:25});key.shadow.bias=-.0005;key.shadow.normalBias=.03;sc.add(key);
const rimL=new T.DirectionalLight(0x6fa8ff,1.6);rimL.position.set(-5,5,-5);sc.add(rimL);
const fill=new T.DirectionalLight(0xffe6d0,1.1);fill.position.set(-1.5,2.6,9);sc.add(fill);
const lampL=new T.PointLight(0xffb45a,14,9);lampL.position.set(-2.5,4.2,-1.2);sc.add(lampL);

// ---- set: wet square, café, buildings, tower, lamp
const env=grp(0,0,0,sc);
const cob=tex(512,512,(g)=>{g.fillStyle='#4b4f72';g.fillRect(0,0,512,512);for(let y=0;y<8;y++)for(let x=0;x<8;x++){g.fillStyle=`hsl(${228+rnd()*14},${18+rnd()*8}%,${36+rnd()*12}%)`;g.beginPath();g.roundRect(x*64+(y%2)*32-32+3,y*64+3,58,58,14);g.fill()}});cob.wrapS=cob.wrapT=T.RepeatWrapping;cob.repeat.set(14,14);
const fl=new T.Mesh(new T.PlaneGeometry(60,60),new T.MeshStandardMaterial({map:cob,roughness:.35,metalness:.15}));fl.rotation.x=-Math.PI/2;fl.receiveShadow=true;env.add(fl);
const bcol=['#e8d3b0','#d9b98f','#e6c6b4','#cfc0a8','#e2cfa8'];
for(let i=0;i<9;i++){const x=(i-4)*2.7,z=-13-(i%2)*.8,h=5.2+(i*37%5)*.5;if(i===4)continue;const b=grp(x,0,z,env);box(2.6,h,2,bcol[i%5],0,h/2,0,b,.05);
 const rf=mesh(new T.CylinderGeometry(1.05,1.75,1.1,4),M('#4a5578'),0,h+.5,0,b);rf.rotation.y=Math.PI/4;rf.scale.z=.8;
 for(let f=0;f<4;f++)for(let k=-1;k<2;k++){const on=rnd()<.6;const m=on?new T.MeshStandardMaterial({color:'#ffd98a',emissive:'#ffb84d',emissiveIntensity:1.1}):M('#51608f');box(.42,.72,.08,m,k*.78,1.1+f*1.22,1.02,b,.03);box(.56,.07,.2,'#f6ead2',k*.78,.7+f*1.22,1.05,b,.02)}}
{const g=grp(0,0,-19,env),m=new T.MeshStandardMaterial({color:'#ffcf70',emissive:'#ff9d2e',emissiveIntensity:.3,fog:false});g.scale.setScalar(1.25);
 for(const sx of[-1,1])for(const sz of[-1,1])tube([[sx*1.9,0,sz*1.2],[sx*1.15,2.2,sz*.8],[sx*.6,4.6,sz*.45],[sx*.2,8,sz*.15],[0,11,0]],.13,m,g);
 for(let i=0;i<13;i++){const y=1+i*.72,w=Math.max(.14,1.62*Math.exp(-y*.27));for(const a of[.6,-.6]){const c=cyl(.045,.045,w*2.2,m,0,y+.2,w*.6,g,8);c.rotation.z=Math.PI/2+a*.55}}
 box(3,.26,1.9,m,0,2.35,0,g);box(1.55,.22,1.1,m,0,4.7,0,g);box(.6,.2,.5,m,0,8.1,0,g);cyl(.03,.05,1.4,m,0,11.6,0,g,8);
 const a=mesh(new T.TorusGeometry(1.25,.12,10,30,Math.PI),m,0,.55,1.15,g)}
{const g=grp(-2.55,0,-2.2,env);cyl(.06,.1,4.4,'#1d2440',0,2.2,0,g);cyl(.2,.26,.25,'#1d2440',0,.12,0,g);sph(.27,new T.MeshStandardMaterial({color:'#fff1c9',emissive:'#ffc35c',emissiveIntensity:1.6}),0,4.6,0,g);mesh(new T.ConeGeometry(.3,.25,20),M('#1d2440'),0,4.92,0,g)}
// puddle ripples
const ripG=new T.RingGeometry(.86,1,30),rips=[...Array(16)].map(()=>{const m=new T.Mesh(ripG,new T.MeshBasicMaterial({color:'#cfe2ff',transparent:true,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.set((rnd()-.5)*7,.02,(rnd()-.5)*7);env.add(m);return{m,ph:rnd()}});
// table
{const g=grp(0,0,1.15,env);cyl(.92,.92,.09,M('#f4efe6',{roughness:.25}),0,1.18,0,g,48);const e=mesh(new T.TorusGeometry(.92,.055,12,48),M('#c98a3c',{metalness:.7,roughness:.3}),0,1.18,0,g);e.rotation.x=Math.PI/2;cyl(.06,.06,1.1,'#262c4a',0,.6,0,g);cyl(.42,.5,.08,'#262c4a',0,.05,0,g)}
const cups=[-.62,.62].map((x,i)=>{const g=grp(x,1.225,1.5,env);cyl(.2,.2,.025,'#ffffff',0,.01,0,g);cyl(.13,.09,.17,i?'#ffffff':'#e63946',0,.11,0,g);cyl(.115,.115,.01,'#4a2412',0,.193,0,g);const h=mesh(new T.TorusGeometry(.055,.018,10,20),M(i?'#ffffff':'#e63946'),i?.15:-.15,.11,0,g);return g});

// ---- characters
const stripe=tex(64,512,(g,w,h)=>{g.fillStyle='#fdfdfb';g.fillRect(0,0,w,h);g.fillStyle='#22357f';for(let y=20;y<h;y+=64)g.fillRect(0,y,w,27)});
const skin=()=>new T.MeshStandardMaterial({color:'#f5bd93',roughness:.6});
function person(f){const g=grp(),hair=M(f?'#5b321d':'#2b1a12',{roughness:.75}),sk=skin(),shirt=new T.MeshStandardMaterial({map:stripe,roughness:.8});
 const body=mesh(new T.LatheGeometry([[0,0],[.5,0],[.56,.15],[f?.46:.55,.6],[f?.44:.56,1],[.36,1.28],[.17,1.4],[0,1.42]].map(p=>new T.Vector2(...p)),40),shirt,0,.35,0,g);body.scale.z=.78;
 cyl(.16,.18,.3,sk,0,1.82,0,g);
 const sc1=mesh(new T.TorusGeometry(.235,.09,14,30),M(f?'#22a699':'#e63946',{roughness:.8}),0,1.74,0,g);sc1.rotation.x=Math.PI/2+.1;sc1.scale.y=.9;
 const kn=cap(.075,.28,f?'#22a699':'#e63946',f?-.13:.13,1.53,.36,g);kn.rotation.z=f?-.25:.25;
 const hd=grp(0,1.9,0,g);sph(.62,sk,0,.55,0,hd,.95,1.02,.92);
 for(const s of[-1,1])sph(.12,sk,s*.59,.5,0,hd,.6,1,.8);
 sph(.085,M('#f0a67c'),0,.46,.6,hd,1,.85,.9);
 for(const s of[-1,1])sph(.11,new T.MeshStandardMaterial({color:'#ff8f8f',transparent:true,opacity:.5,roughness:1}),s*.36,.33,.45,hd,1,.65,.4);
 const eyes=[],brows=[];for(const s of[-1,1]){const e=grp(s*.215,.63,.475,hd);const w=sph(.155,M('#ffffff',{roughness:.2}),0,0,0,e,.88,1.08,.62);
  const pu=grp(0,0,.075,e);sph(.083,M(f?'#6b3f1d':'#2f74c0',{roughness:.2}),0,0,0,pu,1,1,.5);sph(.047,M('#0c0c12',{roughness:.1}),0,0,.028,pu,1,1,.5);sph(.021,new T.MeshBasicMaterial({color:'#fff'}),.03,.035,.05,pu);
  const lid=mesh(new T.SphereGeometry(.168,30,16,0,Math.PI*2,0,Math.PI/2),M('#eeb086'),0,0,0,e);lid.scale.set(.9,1.08,.68);
  if(f)for(let i=0;i<3;i++){const l=cap(.011,.075,'#1a0f0a',s*(.075+i*.035),.155-i*.03,.055,e);l.rotation.z=-s*(.35+i*.3)}
  eyes.push({e,w,pu,lid});const b=cap(f?.022:.036,.17,hair,s*.215,.87,.53,hd);b.rotation.z=Math.PI/2-s*.1;brows.push({b,s})}
 const mo=grp(0,.2,.525,hd);const mi=sph(.15,M('#5e0f1c',{roughness:.5}),0,0,0,mo,1,1,.3),to=sph(.085,M('#ea6f7b'),0,-.05,.02,mo,1,.5,.35),te=box(.17,.035,.03,'#ffffff',0,.05,.035,mo,.012);
 const smile=mesh(new T.TorusGeometry(.13,.02,10,24,Math.PI*.8),M(f?'#c9364a':'#8c3b32'),0,.31,.535,hd);smile.rotation.z=Math.PI*1.1;
 if(f){sph(.665,hair,0,.62,-.09,hd,1,1.02,.93);const cut=sph(.5,sk,0,.5,.13,hd,.98,.98,.92);
  for(const s of[-1,1]){tube([[s*.42,.98,.3],[s*.63,.7,.24],[s*.66,.25,.12],[s*.58,-.18,.12]],.15,hair,hd);sph(.05,M('#ffd166',{metalness:.7,roughness:.25}),s*.6,.31,.17,hd)}
  sph(.54,hair,0,.15,-.28,hd,1.12,1.1,.72);tube([[-.45,.95,.33],[-.18,1.06,.46],[.15,1.04,.47],[.46,.9,.33]],.105,hair,hd)}
 else{sph(.645,hair,0,.62,-.1,hd,1,1,.93);for(const s of[-1,1]){box(.09,.34,.2,hair,s*.575,.66,.17,hd,.04);
   tube([[0,.335,.62],[s*.12,.35,.61],[s*.25,.31,.55],[s*.35,.39,.47]],.048,hair,hd)}}
 const br=grp(f?.1:-.08,1.06,-.03,hd);br.rotation.z=f?-.17:.16;const bm=M(f?'#e63946':'#1f2d6e',{roughness:.9});sph(.68,bm,0,.05,0,br,1.02,.31,1);cap(.03,.08,bm,0,.29,0,br);
 const arms=[-1,1].map(s=>{const sh=grp(s*.5,1.45,.02,g),up=cap(.13,.34,shirt,0,-.24,0,sh),el=grp(0,-.48,0,sh);cap(.105,.3,shirt,0,-.2,0,el);const ha=grp(0,-.46,0,el);sph(.135,sk,0,0,0,ha,1,1.05,.8);for(let i=0;i<4;i++)cap(.036,.09,sk,(i-1.5)*.062,-.14,0,ha);const th=cap(.038,.08,sk,-s*.13,-.03,.03,ha);th.rotation.z=-s*.8;return{sh,el,s}});
 hd.traverse(o=>{if(o.isMesh){o.castShadow=false;o.receiveShadow=false}});for(const s of[-1,1]){cyl(.17,.16,.5,'#27345f',s*.24,.3,0,g);const sh=sph(.2,M(f?'#e63946':'#5b321d',{roughness:.4}),s*.25,.1,.1,g,.95,.55,1.4)}
 return{g,hd,eyes,brows,mo,mi,to,te,smile,arms,f,sm:0}}
const P=person(false),L=person(true);P.g.position.set(-1.02,0,.05);L.g.position.set(1.02,0,.05);P.g.rotation.y=.3;L.g.rotation.y=-.3;sc.add(P.g,L.g);
const envAt=(t,l)=>{const s=TL.segments.find(s=>s.lang===l&&t>=s.start&&t<s.end);return s?(s.env[Math.min(s.env.length-1,Math.floor((t-s.start)*30))]||0):0};
// pose: talk 0..1, shock 0..1, armsUp 0..1
function act(p,t,l,o){const e=envAt(t,l)*.5+envAt(t-.033,l)*.3+envAt(t+.033,l)*.2,on=TL.segments.some(s=>s.lang===l&&t>=s.start-.1&&t<s.end),ph=p.f?1.7:.4,k=Math.min(1,e*1.15);
 p.mo.visible=k>.06||o.shock>.3;p.smile.visible=!p.mo.visible;const op=Math.max(k,o.shock*.75);p.mo.scale.set(1-.28*o.shock,.2+.95*op,1);p.mo.position.y=.235-.05*op;p.te.visible=op>.25&&o.shock<.5;
 const bl=o.shock<.2&&((t*.8+ph)%3.1)<.11?1:0;p.eyes.forEach(({e,pu,lid})=>{const sc=1+.32*o.shock;e.scale.setScalar(sc);pu.scale.setScalar(1-.3*o.shock);pu.position.x=.035*o.look;pu.position.y=.045*(o.up||0);lid.rotation.x=bl?.95:-.62-.5*o.shock;lid.visible=true});
 p.brows.forEach(({b,s})=>{b.position.y=.87+.06*k+.13*o.shock;b.rotation.z=Math.PI/2-s*(.1+.2*o.shock)});
 p.hd.rotation.set(-.06*k-.16*(o.up||0)+.025*Math.sin(t*1.7+ph),(p.f?-1:1)*(on?.04:.2)+.05*Math.sin(t*.9+ph),(on?.07:.02)*Math.sin(t*4.2+ph));p.hd.position.z=-.1*o.shock;
 p.g.position.y=.035*Math.sin(t*2.1+ph)+(on?.03*Math.abs(Math.sin(t*6)):0)+.16*o.jump;p.g.scale.set(1,1+.012*Math.sin(t*2.1+ph),1);
 p.arms.forEach(({sh,el,s})=>{const inner=(p.f?-1:1)===s,g=on?1:0,w=Math.sin(t*5.2+s+ph);
  const rx=-.45-(.55+.22*w)*g*(inner?1:.65),rz=s*(.16+.12*g),ex=-1.15-(.5+.25*Math.sin(t*6.1+s))*g,u=Math.max(o.shock,o.arms||0);
  sh.rotation.set(rx*(1-u)+(-.5)*u,0,rz*(1-u)+s*(2.15+.1*Math.sin(t*16))*u);el.rotation.set(ex*(1-u)+(-.35)*u,0,s*.55*u)})}

// ---- animals & props
const eye=(x,y,z,r,p,m='#111')=>{sph(r,M('#fff',{roughness:.2}),x,y,z,p);sph(r*.6,M(m,{roughness:.1}),x*1.03,y,z+r*.55,p)};
function cat(c='#f08a3c',c2='#fff3e0'){const g=grp(),m=M(c,{roughness:.8});sph(.3,m,0,0,-.1,g,.85,.9,1.25);const h=grp(0,.3,.25,g);sph(.26,m,0,0,0,h,1.08,.94,.95);
 for(const s of[-1,1]){const e=mesh(new T.ConeGeometry(.11,.2,4),m,s*.17,.24,0,h);e.rotation.z=-s*.25;const i=mesh(new T.ConeGeometry(.06,.12,4),M('#ff9fae'),s*.165,.23,.045,h);i.rotation.z=-s*.25;eye(s*.105,.04,.2,.068,h,'#1b6b3a');sph(.075,M(c2),s*.05,-.08,.225,h);
  for(const k of[-1,1]){const w=cap(.006,.2,'#ffffff',s*.21,-.07+k*.03,.23,h);w.rotation.z=Math.PI/2+k*.18*s}for(const z of[-.35,.18]){const l=cap(.075,.2,m,s*.17,-.28,z,g);l.rotation.z=s*.5}}
 sph(.03,M('#ff7f92'),0,-.03,.29,h);const mo=sph(.045,M('#7a1022'),0,-.145,.245,h,1,1.2,.5);tube([[0,.05,-.45],[0,.3,-.65],[.1,.55,-.6],[.02,.7,-.5]],.05,m,g);return g}
function dog(c='#b98252',c2='#6e4526'){const g=grp(),m=M(c,{roughness:.8}),d=M(c2,{roughness:.8});sph(.32,m,0,0,-.1,g,.88,.9,1.25);const h=grp(0,.32,.26,g);sph(.27,m,0,0,0,h);sph(.15,M('#f7e6d2'),0,-.08,.21,h,1.1,.8,1.1);sph(.058,M('#17110d',{roughness:.2}),0,-.02,.36,h);
 for(const s of[-1,1]){const e=sph(.13,d,s*.27,.03,0,h,.5,1.35,.75);e.rotation.z=s*.45;eye(s*.105,.09,.21,.062,h);for(const z of[-.35,.18]){const l=cap(.08,.2,m,s*.18,-.28,z,g);l.rotation.z=s*.5}}
 const to=sph(.07,M('#ff7585'),0,-.2,.27,h,.9,1.3,.4);const col=mesh(new T.TorusGeometry(.2,.035,10,24),M('#e63946'),0,.16,.14,g);col.rotation.x=1.1;tube([[0,.08,-.45],[0,.3,-.6],[0,.45,-.55]],.05,m,g);return g}
function frog(){const g=grp(),m=M('#55c43a',{roughness:.35}),b=M('#d9f2a5',{roughness:.45});sph(.4,m,0,0,0,g,1.1,.82,1);sph(.33,b,0,-.08,.13,g,1,.75,.9);
 for(const s of[-1,1]){sph(.15,m,s*.2,.3,.12,g);const e=grp(s*.2,.32,.2,g);sph(.115,M('#fff',{roughness:.15}),0,0,0,e);sph(.06,M('#111',{roughness:.1}),0,0,.075,e);sph(.17,m,s*.38,-.17,-.1,g,.8,.9,1.3);const a=cap(.06,.2,m,s*.28,-.26,.25,g);a.rotation.z=s*.35;sph(.085,m,s*.35,-.37,.33,g,1.4,.35,1.2);sph(.035,M('#ff9a9a'),s*.27,.03,.33,g,1,.7,.5)}
 tube([[-.24,.09,.345],[-.12,.02,.4],[0,0,.41],[.12,.02,.4],[.24,.09,.345]],.017,'#1f5c17',g);const cr=grp(0,.46,0,g);return g}
function umbrella(){const g=grp(),c=['#e63946','#ffffff'];for(let i=0;i<8;i++){mesh(new T.SphereGeometry(1,8,14,i*Math.PI/4,Math.PI/4,0,Math.PI*.42),new T.MeshStandardMaterial({color:c[i%2],roughness:.6,side:T.DoubleSide}),0,0,0,g).scale.y=.72}
 cyl(.025,.025,1.7,'#30364f',0,-.15,0,g);cyl(.02,.03,.18,'#30364f',0,.78,0,g);tube([[0,-1,0],[0,-1.12,.02],[.1,-1.18,.02],[.17,-1.08,.02]],.04,'#9a5a2b',g);return g}
function rope(len){const g=grp(),m=M('#d8a657',{roughness:.95}),m2=M('#b9853a',{roughness:.95});for(let k=0;k<2;k++){const pts=[];for(let i=0;i<=40;i++){const a=i*.95+k*Math.PI;pts.push([Math.cos(a)*.045,-i/40*len,Math.sin(a)*.045])}tube(pts,.052,k?m2:m,g,160)}sph(.12,m2,0,-len,0,g);for(let i=0;i<6;i++){const f=cap(.018,.2,m,Math.cos(i)*.05,-len-.16,Math.sin(i)*.05,g);f.rotation.z=Math.cos(i)*.3}return g}

// rain
const rN=420,rG=new T.InstancedMesh(new T.CylinderGeometry(.009,.009,.42,5),new T.MeshBasicMaterial({color:'#cfe4ff',transparent:true,opacity:.42,depthWrite:false}),rN);rG.frustumCulled=false;sc.add(rG);const rD=[...Array(rN)].map(()=>[(rnd()-.5)*12,rnd()*10,-8+rnd()*12.5,9+rnd()*4]),mx=new T.Matrix4();
// falling cats and dogs
const pal=[['#f08a3c','#fff3e0'],['#6d7488','#ffffff'],['#2e2b33','#ffffff'],['#f2d2a0','#ffffff']],fall=[...Array(13)].map((_,i)=>{const o=i%2?dog(['#b98252','#e9d5b5','#5b4636'][i%3],['#6e4526','#a9743f','#2c1f17'][i%3]):cat(...pal[(i/2|0)%4]);sc.add(o);const lane=i%13;
 const fr=[0,5,9,2,7].indexOf(i);return{o,fr,x:fr>=0?[-.02,-1.8,1.8,.05,0][fr]:-2.8+lane*.46,z:fr>=0?.75:-1.3-(i%4)*.75,v:2.7+rnd()*1,ph:(i*5%13)/13,rx:(rnd()-.5)*5,rz:(rnd()-.5)*4,s:.72+rnd()*.3}});
const ropes=[...Array(11)].map((_,i)=>{const o=rope(7.4);sc.add(o);return{o,x:i%5===0?[-1.7,0,1.7][i/5]:-2.5+i*.5,z:i%5===0?.75:-.9-(i%3)*.7,d:(i*7%11)*.045}});
const umb=umbrella();sc.add(umb);
const fr=frog();sc.add(fr);const kit=cat();sc.add(kit);

// gt = moment of the right phrase
const gtOf=(cid)=>{const s=S[cid],d=(SC.disp||{})[cid].split(/\s+/),i=Math.max(0,d.findIndex(w=>w.includes('{{')));return s.words[Math.min(i,s.words.length-1)][1]};
const G0=gtOf('tz2'),G1=S['1c']?gtOf('1c'):1e9,A1=S['1a']?S['1a'].start:1e9;
const wordT=(id,w)=>{const x=S[id].words.find(q=>q[0].toLowerCase().includes(w));return x?x[1]:S[id].start};
const E=S['1c']?S['1c'].end:S.tz2.end;

function stage(t){
 // rain
 for(let i=0;i<rN;i++){const d=rD[i];let y=9-((9-d[1]+t*d[3])%9.6);mx.makeRotationZ(.08);mx.setPosition(d[0]+(9-y)*.08,y,d[2]);rG.setMatrixAt(i,mx)}rG.instanceMatrix.needsUpdate=true;
 rips.forEach(({m,ph},i)=>{const p=(t*1.3+ph)%1;m.scale.setScalar(.05+p*.4);m.material.opacity=.55*(1-p)});
 const cover=t<.25;
 const tu=S.tz2?wordT('tz2','parapluie'):0;
 // N°1: cats & dogs → ropes
 const cd=t<G0+.15,out=c01((t-G0+.1)/.35);
 fall.forEach(f=>{const mid=f.fr===0||f.fr>2;f.o.visible=t<G0+.3&&!(mid&&!cover&&t>tu-.05);if(cover&&f.fr>=0){const q=[[0,2.05,1.25,1.25],[-1.2,1.35,1.7,.95],[1.25,1.3,1.7,.95],[.02,4.35,0,.95],[0,9,0,.1]][f.fr];f.o.position.set(q[0],q[1],q[2]);f.o.rotation.set(-.15,f.fr===1?.4:f.fr===2?-.4:.1,f.fr===1?.35:f.fr===2?-.3:.12);f.o.scale.setScalar(q[3]);return}const c=9.2,y=8.6-((f.ph*c+(t+1.2)*f.v)%c);f.o.position.set(f.x,y-.4,f.z);f.o.rotation.set(f.rx*.25+Math.sin(t*f.rx+f.ph*6)*.55,Math.sin(t*2+f.ph*9)*.8,Math.sin(t*f.rz+f.ph*5)*.6);f.o.scale.setScalar(f.s*(1-out)*c01((y-.75)/.3)*1.05+.001)});
 ropes.forEach(r=>{const p=(t-G0-r.d)/.45,q=t>A1-.2?c01((t-A1+.2)/.4):0;r.o.visible=p>0&&q<1;r.o.position.set(r.x,8.3+8*(1-back(p))+9*q+.12*Math.sin(t*9+r.x*5),r.z);r.o.rotation.z=.07*Math.sin(t*2.4+r.x*2)});
 // umbrella opens on « parapluie »
 const u=cover?0:back((t-tu)/.35)*(1-c01((t-G0+.05)/.3));umb.visible=u>.01;umb.scale.set(u*.62,Math.max(.01,u)*.72,u*.62);umb.position.set(-.05,2.75,.75);umb.rotation.set(.16,t*.25,.1+.05*Math.sin(t*3));
 // N°2: frog pops out in front of Léa, hops on the table → cat
 if(S['1b']){const tf=wordT('1b','grenouille')-.1,p=(t-tf)/.7,q=c01((t-G1+.05)/.25);fr.visible=p>0&&q<1;
  if(p>0){const k=c01(p),hop=k<1?0:Math.abs(Math.sin((t-tf-.7)*4.6))*.26;fr.position.set(1.02*(1-k)+0*k,2.05*(1-k)+1.6*k+1.05*Math.sin(Math.PI*k)*.8+hop,.75*(1-k)+1.4*k);const sq=k<1?1:1-.16*(1-Math.min(1,hop*9));fr.scale.set((.25+.75*k)*1.12*(2-sq)*(1-q)+.001,(.25+.75*k)*1.12*sq*(1-q)+.001,(.25+.75*k)*1.12*(1-q)+.001);fr.rotation.y=.35*Math.sin(t*2)}
  const c=back((t-G1)/.4);kit.visible=t>G1;kit.position.set(0,1.66+.08*Math.abs(Math.sin(t*5)),1.35);kit.scale.setScalar(Math.max(.001,c*1.3));kit.rotation.set(0,.3*Math.sin(t*2.2)+(1-c)*5,.05*Math.sin(t*4))}else{fr.visible=kit.visible=false}
 // acting
 const win=(a,b)=>c01((t-a)/.12)*(1-c01((t-b)/.25));
 const shP=cover?1:Math.max(S.tz?win(S.tz.end-.15,S.tz2.start+.95):0,S['1b']?win(S['1b'].end-.15,S['1c'].start+.95):0),armL=S.tz?win(S.tz.start+.2,S.tz.end+.2):0,cou=S['1b']?win(S['1b'].start,S['1b'].start+.5):0;
 act(P,t,'fr',{shock:shP,look:1,up:t<G0?.8*shP:0,jump:shP*Math.max(0,Math.sin(t*9))*.6});
 act(L,t,'frf',{shock:cover?.0:0,arms:cover?1:armL*.85,look:-1,up:armL*.6,jump:armL*.35*Math.abs(Math.sin(t*7))});
 // camera
 const cur=TL.segments.filter(s=>t>=s.start-.12).pop()||TL.segments[0],prev=TL.segments[Math.max(0,TL.segments.indexOf(cur)-1)],side=s=>s.lang==='frf'?1:-1,k=ease((t-cur.start+.12)/.5),sx=cover?0:side(prev)*(1-k)+side(cur)*k;
 const punch=Math.max(0,1-Math.abs(t-(t>A1?G1:G0)-.12)/.45),x=sx*.62+.15*Math.sin(t*.5),z=11.6-.55*Math.abs(sx)-.5*punch;
 cam.position.set(x,2.75+.12*Math.sin(t*.6),z);cam.lookAt(sx*.2,cover?3.15:2.62,0);cam.rotation.z+=.012*Math.sin(t*.8);
 R.render(sc,cam);
}
// ---- hook into the 2D template: keep bubbles / cards / N° banners, replace flat avatars and background
const st=document.createElement('style');st.textContent='#dav-m,#dav-f,#cover .cav,#cover .ctr,#cover .pas,#cover .psh{display:none!important}#cover.dc{background:linear-gradient(180deg,rgba(10,14,44,.7) 0%,rgba(10,14,44,.3) 36%,transparent 46%)!important}#bg{display:none}#bub{box-shadow:0 18px 40px rgba(0,0,0,.4)}';document.head.appendChild(st);
const dlg=document.querySelector('#dlg');document.body.insertBefore(R.domElement,document.body.firstChild);dlg.firstChild.style.display='none';
const base=window.render;window.render=t=>{base(t);const cv=t<(SC.coverEnd??.15)+.05;['#bub','#card-r','#card-g','#prog','#awn','#brand','#n1'].forEach(s=>{const e=document.querySelector(s);e.style.visibility=cv?'hidden':'visible'});stage(t)};
