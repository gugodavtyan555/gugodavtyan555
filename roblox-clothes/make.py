"""Roblox classic clothing generator: python3 make.py -> out/*.png (585x559) + preview.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
S=4; OUT='out'; os.makedirs(OUT,exist_ok=True)
FONT=next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'] if os.path.exists(p)),None)
def rgb(h,a=255): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))+(a,)
def mix(a,b,t): a,b=rgb(a),rgb(b); return '#%02x%02x%02x'%tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
class Strip:
    """Unwrapped cloth. Torso: R0-64 F64-192 L192-256 B256-384. Limb: F0-64 O64-128 B128-192 I192-256."""
    def __init__(s,w,seed): s.w=w; s.im=Image.new('RGBA',(w*S,128*S)); s.d=ImageDraw.Draw(s.im); s.seed=seed
    def layer(s,f):
        l=Image.new('RGBA',s.im.size); f(ImageDraw.Draw(l)); s.im.alpha_composite(l); s.d=ImageDraw.Draw(s.im)
    def rect(s,x0,y0,x1,y1,c,a=255): s.layer(lambda d:d.rectangle([x0*S,y0*S,x1*S-1,y1*S-1],fill=rgb(c,a)))
    def rr(s,x0,y0,x1,y1,r,c,o=None): s.layer(lambda d:d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],r*S,fill=rgb(c),outline=rgb(o) if o else None,width=S))
    def poly(s,p,c,a=255): s.layer(lambda d:d.polygon([(x*S,y*S) for x,y in p],fill=rgb(c,a)))
    def line(s,p,c,w=1,a=255): s.layer(lambda d:d.line([(x*S,y*S) for x,y in p],fill=rgb(c,a),width=int(w*S),joint='curve'))
    def dot(s,x,y,r,c,a=255): s.layer(lambda d:d.ellipse([(x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S],fill=rgb(c,a)))
    def stitch(s,p,c,a=170):
        (x0,y0),(x1,y1)=p; n=max(1,int(math.hypot(x1-x0,y1-y0)/3))
        for i in range(n):
            t,u=i/n,(i+.55)/n; s.line([(x0+(x1-x0)*t,y0+(y1-y0)*t),(x0+(x1-x0)*u,y0+(y1-y0)*u)],c,.6,a)
    def seam(s,p,a=110): s.line(p,'#000000',1,a); s.line([(x+1,y+.6) for x,y in p],'#ffffff',.5,40)
    def glow(s,f,r=5):
        l=Image.new('RGBA',s.im.size); f(ImageDraw.Draw(l)); s.im.alpha_composite(l.filter(ImageFilter.GaussianBlur(r*S))); s.im.alpha_composite(l); s.d=ImageDraw.Draw(s.im)
    def grad(s,y0,y1,a,b):
        A,B=np.array(rgb(a)),np.array(rgb(b)); t=np.linspace(0,1,(y1-y0)*S)[:,None,None]
        s.im.paste(Image.fromarray(np.broadcast_to(A+(B-A)*t,((y1-y0)*S,s.w*S,4)).astype('uint8')),(0,y0*S)); s.d=ImageDraw.Draw(s.im)
    def text(s,t,cx,cy,size,c,o=None):
        f=ImageFont.truetype(FONT,int(size*S)) if FONT else ImageFont.load_default(int(size*S))
        s.layer(lambda d:d.text((cx*S,cy*S),t,font=f,fill=rgb(c),anchor='mm',stroke_width=int(1.4*S) if o else 0,stroke_fill=rgb(o) if o else None))
    def ribs(s,y0,y1,c):
        s.rect(0,y0,s.w,y1,c)
        for x in range(0,s.w,3): s.rect(x,y0,x+1,y1,'#000000',55)
        s.rect(0,y0-1,s.w,y0,'#000000',80)
    def shade(s,edges,k=1.0):
        """wrap-continuous folds + fabric grain + soft volume per face"""
        r=np.random.RandomState(s.seed); H,W=s.im.size[1],s.w*S
        y,x=np.mgrid[0:H,0:W]; u=x/W*2*math.pi; v=y/H; f=np.zeros((H,W))
        for _ in range(12):
            n=r.randint(2,9); f+=np.sin(n*u+r.uniform(-9,9)*v+r.uniform(0,6.3)+1.3*np.sin(r.randint(1,4)*u+v*r.uniform(3,9)))/12
        f=np.sign(f)*np.abs(f)**.8
        m=1+.42*k*f
        for a,b in edges:
            t=(x/S-a)/(b-a); q=(t>=0)&(t<1); m[q]*=(1.07-.30*np.abs(2*t[q]-1)**3)
        m*=1.05-.17*v
        m+=np.repeat(np.repeat(r.normal(0,.022,(H//2,W//2)),2,0),2,1)
        a=np.asarray(s.im).astype(float); a[...,:3]=np.clip(a[...,:3]*m[...,None],0,255); s.im=Image.fromarray(a.astype('uint8')); s.d=ImageDraw.Draw(s.im)
TE=[(0,64),(64,192),(192,256),(256,384)]; LE=[(0,64),(64,128),(128,192),(192,256)]
def torso(seed): return Strip(384,seed)
def limb(seed): return Strip(256,seed)
def build(name,t,l,sole=None):
    im=Image.new('RGBA',(585*S,559*S)); put=lambda i,x,y:im.paste(i,(x*S,y*S))
    c=lambda i,a,b:i.crop((a*S,0,b*S,128*S))
    def cap(i,a,b,row,w,h):
        r=i.crop((a*S,row*S,b*S,row*S+1)); return r.resize((w*S,h*S))
    for (a,b),x in zip(TE,(165,231,361,427)): put(c(t.im,a,b),x,74)
    put(cap(t.im,64,192,1,128,64),231,8); put(cap(t.im,64,192,126,128,64),231,204)
    m=l.im.transpose(Image.FLIP_LEFT_RIGHT)
    for k in range(4): put(c(l.im,k*64,k*64+64),308+66*k,355); put(c(m,k*64,k*64+64),19+66*k,355)
    for x in (217,308):
        put(cap(l.im,0,64,1,64,64),x,289)
        if sole: put(Image.new('RGBA',(64*S,64*S),rgb(sole)),x,485)
    im=im.resize((585,559),Image.LANCZOS); im.save(f'{OUT}/{name}.png'); return im
def star(cx,cy,R,r,n=5,rot=-90):
    return [(cx+(R if i%2==0 else r)*math.cos(math.radians(rot+i*180/n)),cy+(R if i%2==0 else r)*math.sin(math.radians(rot+i*180/n))) for i in range(2*n)]
def heart(cx,cy,k): return [(cx+k*16*math.sin(t)**3/16,cy-k*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/16) for t in np.linspace(0,2*math.pi,60)]
def P(p): return [(x*S,y*S) for x,y in p]
def hood(t,c,inner):
    t.poly([(96,0),(160,0),(150,16),(128,25),(106,16)],mix(c,'#000000',.25)); t.poly([(103,0),(153,0),(144,11),(128,18),(112,11)],inner)
    t.poly([(284,0),(356,0),(352,24),(338,38),(320,42),(302,38),(288,24)],mix(c,'#000000',.18)); t.poly([(288,0),(352,0),(348,22),(335,34),(320,38),(305,34),(292,22)],c); t.seam([(320,0),(320,38)])
def strings(t,c):
    for x in (117,139): t.line([(x,19),(x-1,34),(x+1,50)],c,1.8); t.rect(x-.6,49,x+2.4,54,'#c9ccd6')
def pocket(t,c):
    p=[(98,84),(158,84),(170,110),(170,117),(86,117),(86,110)]; t.poly(p,mix(c,'#ffffff',.05)); t.seam(p+[p[0]]); t.stitch([(100,87),(156,87)],'#ffffff',90)
def sleeve_end(l,c,y=104): l.ribs(y,y+9,c)
def shoes(l,c,sole,acc):
    l.rect(0,108,256,128,c); l.rect(0,122,256,128,sole); l.rect(0,107,256,109,'#000000',120)
    l.poly([(8,122),(12,113),(52,113),(56,122)],mix(c,'#ffffff',.2))
    for y in (110,112.5): l.line([(20,y),(44,y)],acc,1)
    l.poly([(76,121),(112,111),(118,111),(88,121)],acc)
def pants_top(t,c,belt=None):
    t.rect(0,70,384,128,c); t.rect(0,70,384,79,belt or mix(c,'#000000',.2)); t.stitch([(0,80),(384,80)],'#ffffff',80)
    for x in (30,80,176,226,290,350): t.rect(x,69,x+4,81,mix(c,'#000000',.35))
    t.seam([(128,79),(128,128)]); t.seam([(320,79),(320,128)])
    for a in (68,156): t.seam([(a,92),(a+32,84)] if a>100 else [(a,84),(a+32,92)])
    for a in (268,338): t.rr(a,90,a+34,122,3,mix(c,'#ffffff',.05),mix(c,'#000000',.4))
def cargo(l,c):
    l.rr(74,38,118,78,3,mix(c,'#ffffff',.07),mix(c,'#000000',.45)); l.rr(72,36,120,50,2,mix(c,'#ffffff',.12),mix(c,'#000000',.45)); l.dot(96,46,1.8,'#9aa0ad'); l.seam([(96,50),(96,78)]); l.seam([(0,60),(64,64)])
def fin(t,l,k=1): t.shade(TE,k); l.shade(LE,k)
R=random.Random(7); sets=[]
def one(name,sh,pa): sets.append((name,build(name+'_shirt',*sh),build(name+'_pants',*pa)))

# 1 Midnight star hoodie
c='#1d1a2b'; t=torso(1); t.grad(0,128,'#1a1826','#35245c'); l=limb(2); l.grad(0,128,'#1a1826','#35245c'); l.rect(0,113,256,128,c); 
hood(t,'#262138','#0f0d18'); pocket(t,'#33265a'); strings(t,'#cbb6ff')
t.glow(lambda d:d.polygon(P(star(128,62,19,8)),fill=rgb('#a97bff'))); t.poly(star(128,62,13,5.5),'#e9dcff')
t.glow(lambda d:d.polygon(P(star(320,76,29,12)),fill=rgb('#a97bff'))); t.poly(star(320,76,22,9),'#1d1a2b'); t.poly(star(320,76,14,6),'#e9dcff')
for _ in range(34): x,y=R.uniform(0,384),R.uniform(4,112); t.poly(star(x,y,R.uniform(1.5,3.2),.7,4),'#d9c8ff',210)
for _ in range(20): x,y=R.uniform(4,250),R.uniform(4,98); l.poly(star(x,y,R.uniform(1.5,3.2),.7,4),'#d9c8ff',210)
l.glow(lambda d:d.polygon(P(star(96,34,12,5)),fill=rgb('#a97bff')))
t.ribs(118,128,'#2a2142'); sleeve_end(l,'#2a2142'); fin(t,l)
l.im.paste((0,0,0,0),(0,113*S,256*S,128*S)); sh=(t,l)
c='#24212f'; t=torso(3); pants_top(t,c); l=limb(4); l.rect(0,0,256,128,c); cargo(l,c); l.poly(star(32,30,8,3.3),'#a97bff'); shoes(l,'#15131d','#e9dcff','#a97bff'); fin(t,l); one('01_midnight_star',sh,(t,l,'#e9dcff'))

# 2 Y2K heart zip hoodie
c='#f7a8cb'; t=torso(5); t.rect(0,0,384,128,c); l=limb(6); l.rect(0,0,256,113,c); hood(t,c,'#fff3f8')
for s in (t,l):
    for x in range(8,s.w,32):
        for y in range(10,(112 if s is t else 100),26): s.poly(heart(x+(16 if (y//26)%2 else 0),y,3.2),'#ffffff',120)
pocket(t,c); t.rect(125,17,131,118,'#d9dce6')
for y in range(18,118,3): t.rect(126,y,130,y+1.2,'#8b90a0')
t.rr(125.5,24,130.5,34,2,'#eef0f6','#8b90a0'); strings(t,'#ffffff')
t.poly(heart(320,76,29),'#ffffff'); t.poly(heart(320,76,24),'#8fd0f5'); t.poly(heart(320,76,13),'#ffffff'); t.poly(heart(158,48,9),'#ffffff'); t.poly(heart(158,48,6.5),'#8fd0f5')
for a in (70,80): l.rect(0,a,256,a+5,'#ffffff')
t.ribs(118,128,'#ffffff'); sleeve_end(l,'#ffffff'); fin(t,l,.6); sh=(t,l)
c='#8fb6dc'; t=torso(7); pants_top(t,c,'#f7a8cb'); t.poly(heart(128,75,5),'#ffffff'); l=limb(8); l.rect(0,0,256,128,c)
for x in (32,160):
    for i in range(14): l.rect(x-21+i*1.5,10,x+21-i*1.5,92,'#ffffff',9)
l.seam([(96,0),(96,108)]); l.stitch([(98.5,0),(98.5,108)],'#fff0b8'); l.poly(heart(32,52,9),'#f7a8cb'); l.stitch([(24,40),(40,40)],'#ffffff'); shoes(l,'#ffffff','#f7a8cb','#f7a8cb'); fin(t,l,.7); one('02_y2k_heart',sh,(t,l,'#f7a8cb'))

# 3 Varsity jacket
c='#17503c'; cr='#efe4cb'; t=torso(9); t.rect(0,0,384,128,c); l=limb(10); l.rect(0,0,256,113,cr)
t.poly([(100,0),(156,0),(128,48)],'#f8f8f5'); t.line([(100,0),(128,48),(156,0)],cr,6); t.line([(100,0),(128,48),(156,0)],'#c9973a',1.5)
t.seam([(128,48),(128,118)])
for y in (58,74,90,106): t.dot(132,y,2.8,'#8a6a2a'); t.dot(131.6,y-.5,2,'#f0cf83')
for a,b in ((78,100),(156,178)): t.line([(a,104) if a<100 else (a,88),(b,88) if a<100 else (b,104)],cr,3.5)
t.text('R',164,54,25,cr,'#c9973a'); t.text('ROYAL',320,38,25,cr,'#c9973a'); t.poly(star(320,72,18,7.5),'#c9973a'); t.poly(star(320,72,14,5.8),cr); t.text('27',320,102,18,cr,'#c9973a')
t.rect(268,0,372,4,cr); l.text('27',96,34,22,c,'#c9973a'); l.seam([(0,3),(256,3)])
for s,y in ((t,117),(l,102)):
    s.ribs(y,y+11,c); s.rect(0,y+3,s.w,y+5,cr); s.rect(0,y+7,s.w,y+9,cr)
fin(t,l,.8); sh=(t,l)
c='#c7ad83'; t=torso(11); pants_top(t,c,'#4a3222'); t.rr(121,70,135,79,1,'#d8b04c','#7a5c1c'); l=limb(12); l.rect(0,0,256,128,c); l.seam([(96,0),(96,108)]); l.stitch([(98.5,0),(98.5,108)],'#fff3d8'); l.seam([(32,0),(32,106)],60); shoes(l,'#f7f5ef','#d9cfb8','#17503c'); fin(t,l,.8); one('03_royal_varsity',sh,(t,l,'#d9cfb8'))

# 4 Sakura haori
c='#22263f'; t=torso(13); t.grad(0,128,'#1d2138','#4a3560'); l=limb(14); l.grad(0,128,'#1d2138','#4a3560')
def flower(s,x,y,r,rot=0,a=255):
    for i in range(5):
        an=math.radians(rot+i*72); q=[(x+r*k*math.cos(an+w),y+r*k*math.sin(an+w)) for k,w in ((.1,0),(.62,-.5),(1,-.27),(.86,0),(1,.27),(.62,.5))]; s.poly(q,'#ffc4d8',a); s.line([(x,y),(x+r*.55*math.cos(an),y+r*.55*math.sin(an))],'#e8729b',.7,a)
    s.dot(x,y,r*.16,'#fff0a8',a)
t.poly([(100,0),(156,0),(140,128),(116,128)],'#f3eee6'); t.line([(142,0),(116,52)],'#cfc6ba',2); t.line([(114,0),(128,28)],'#cfc6ba',2)
t.rect(108,84,148,100,'#b8324f'); t.rect(108,91,148,93,'#f0cf83')
for a,b in ((100,114),(156,142)): t.line([(a,0),(b,128)],'#f3a6c0',7); t.line([(a,0),(b,128)],'#b8324f',1.2)
t.line([(384,30),(350,42),(322,38),(290,62)],'#120f1c',3.4); t.line([(350,42),(334,62),(318,70)],'#120f1c',2.2); t.line([(322,38),(306,26)],'#120f1c',2)
for x,y,r in ((352,40,13),(330,58,15),(302,56,12),(306,26,11),(326,34,9),(78,30,11),(88,102,13),(174,96,14),(180,40,9),(20,60,10),(230,80,11)): flower(t,x,y,r,x*7)
for x,y,r in ((96,40,15),(76,80,11),(20,88,12),(44,30,9),(150,70,12),(180,30,9),(118,92,9)): flower(l,x,y,r,x*5)
for s in (t,l):
    for _ in range(26): 
        x,y=R.uniform(4,s.w-4),R.uniform(4,110)
        if s is t and 98<x<158: continue
        s.poly([(x,y),(x+2.4,y-1.5),(x+4,y+.8),(x+1.6,y+1.8)],'#ffc4d8',190)
l.rect(0,108,256,113,'#f3a6c0'); l.im.paste((0,0,0,0),(0,113*S,256*S,128*S)); t.rect(0,124,384,128,'#f3a6c0'); fin(t,l,.7); sh=(t,l)
c='#1b1c2b'; t=torso(15); pants_top(t,c,'#b8324f'); l=limb(16); l.rect(0,0,256,128,c)
for x in range(0,256,16): l.poly([(x,0),(x+6,0),(x+8,106),(x,106)],'#000000',90); l.rect(x,0,x+.8,106,'#ffffff',35)
flower(l,96,86,14,10); flower(l,80,66,9,40); flower(l,24,92,11,0); shoes(l,'#2a1c22','#c79b63','#b8324f'); fin(t,l,.6); one('04_sakura_haori',sh,(t,l,'#c79b63'))

# 5 Neon techwear
c='#17191d'; n='#19f0e0'; t=torso(17); t.rect(0,0,384,128,c); l=limb(18); l.rect(0,0,256,113,c)
t.poly([(64,0),(192,0),(192,30),(150,44),(106,44),(64,30)],'#262a31'); t.poly([(256,0),(384,0),(384,34),(320,54),(256,34)],'#262a31'); t.rect(104,0,152,11,'#0d0e11')
t.seam([(64,30),(106,44),(150,44),(192,30)]); t.rect(126,11,130,128,'#0a0b0d')
def neon(s,p,w=1.6): s.glow(lambda d:d.line(P(p),fill=rgb(n),width=int(w*S),joint='curve'),3)
neon(t,[(132,11),(132,60),(144,72),(144,118)]); neon(t,[(64,34),(100,46)]); neon(t,[(156,46),(192,34)])
for a in (72,154): t.rr(a,62,a+30,96,3,'#2b3038','#0a0b0d'); t.rr(a-1,60,a+31,72,2,'#363c46','#0a0b0d'); t.rect(a+12,68,a+18,75,'#8f96a3')
t.line([(84,0),(84,60)],'#3a404b',7); t.line([(172,0),(172,60)],'#3a404b',7)
for x in (84,172): t.rr(x-5,24,x+5,33,1,'#6d7480','#0a0b0d')
t.line([(262,0),(378,118)],'#3a404b',8); t.rr(311,51,331,66,2,'#6d7480','#0a0b0d')
neon(t,[(270,60),(270,100),(284,112),(320,112)]); t.text('NX-05',350,40,10,n); t.text('SYSTEM//ON',302,102,6,'#cfd5df')
t.rect(0,64,64,68,'#3a404b'); t.rect(192,64,256,68,'#3a404b')
l.rr(74,16,118,52,3,'#2b3038','#0a0b0d'); neon(l,[(80,58),(80,84),(92,94),(92,103)]); l.rect(82,24,110,34,n); l.text('05',96,43,9,'#cfd5df'); l.rect(0,66,256,72,'#3a404b'); l.rr(18,63,36,75,2,'#6d7480','#0a0b0d'); l.seam([(0,54),(64,58)])
t.ribs(120,128,'#262a31'); sleeve_end(l,'#262a31'); fin(t,l,.8); sh=(t,l)
c='#1a1c21'; t=torso(19); pants_top(t,c,'#3a404b'); t.rr(118,69,138,80,2,'#6d7480','#0a0b0d'); l=limb(20); l.rect(0,0,256,128,c); cargo(l,'#262a31'); l.rect(0,24,256,29,'#3a404b'); l.rr(24,21,40,32,2,'#6d7480','#0a0b0d'); l.rr(12,52,52,82,5,'#2b3038','#0a0b0d'); neon(l,[(16,88),(48,88)]); neon(l,[(124,0),(124,106)]); shoes(l,'#23262c','#19f0e0',n); fin(t,l,.8); one('05_neon_tech',sh,(t,l,n))

# checks + preview
pv=Image.new('RGB',(5*300,2*440),'#e6e8ee')
def fig(s,p,back):
    im=Image.new('RGBA',(256,320)); d=ImageDraw.Draw(im); sk=(226,178,140,255)
    d.rounded_rectangle([98,0,158,62],16,fill=sk); d.rectangle([0,64,255,191],fill=sk); d.rectangle([64,192,191,319],fill=sk)
    T=(427,74) if back else (231,74); r,l_=((85,355),(440,355)) if back else ((217,355),(308,355))
    for src,o in ((p,192),(s,64)):
        a,b=(l_,r) if back else (r,l_)
        if src is p: q=((a,64),(b,128))
        else: q=((a,0),(b,192))
        for (x,y),dx in q: im.alpha_composite(src.crop((x,y,x+64,y+128)),(dx,o))
        im.alpha_composite(src.crop((T[0],T[1],T[0]+128,T[1]+128)),(64,64))
    return im
for i,(nm,s,p) in enumerate(sets):
    assert s.size==p.size==(585,559)
    for b in (0,1): f=fig(s,p,b); pv.paste(f,(i*300+22,60+b*430-20*b),f)
pv.save('preview.png'); print(sorted(os.listdir(OUT)))
