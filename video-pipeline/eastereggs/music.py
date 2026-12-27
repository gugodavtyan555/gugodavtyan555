"""Original procedural 'detective' trap beat for the easter-eggs Short (no samples): half-time kick/rim, rolling hats,
FM bell motif, gliding 808, airy pad. usage: music.py OUT.wav SECONDS [BPM]"""
import sys, numpy as np, soundfile as sf
SR=44100; out=sys.argv[1]; dur=float(sys.argv[2]); bpm=float(sys.argv[3]) if len(sys.argv)>3 else 88
rng=np.random.default_rng(61); N=int(dur*SR); L=np.zeros(N); R=np.zeros(N); beat=60/bpm
def add(sig,t,gl=1.0,gr=None):
    i=int(t*SR); j=min(N,i+len(sig))
    if i>=N or i<0: return
    L[i:j]+=sig[:j-i]*gl; R[i:j]+=sig[:j-i]*(gl if gr is None else gr)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def ma(x,k): c=np.cumsum(np.concatenate([[0],x])); y=(c[k:]-c[:-k])/k; return np.pad(y,(k//2,len(x)-len(y)-k//2),mode='edge')
def note(m): return 440*2**((m-69)/12)
def kick():
    n=int(0.5*SR); t=np.arange(n)/SR; f=42+130*np.exp(-t*35); return np.tanh(2.5*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*6))*0.85
def rim():
    n=int(0.12*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); x=x-ma(x,6)
    return (0.5*np.sin(2*np.pi*1750*t)+0.6*x)*env(n,0.0005,0.025)*0.35
def snap():
    n=int(0.25*SR); x=rng.standard_normal(n); x=x-ma(x,4); return x*env(n,0.001,0.06)*0.28
def hat(d=0.012,g=0.09):
    n=int(0.06*SR); x=rng.standard_normal(n); x=x-ma(x,3); return x*env(n,0.0005,d)*g
def bell(f,n):  # FM bell
    t=np.arange(n)/SR; mi=3.2*np.exp(-t*5); return np.sin(2*np.pi*f*t+mi*np.sin(2*np.pi*f*3.5*t))*env(n,0.002,0.45)
def b808(f0,f1,n):
    t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t*18); s=np.sin(2*np.pi*np.cumsum(f)/SR); return np.tanh(1.8*s)*env(n,0.004,0.55)
K,RM,SN=kick(),rim(),snap()
prog=[(50,[62,65,69]),(46,[58,62,65]),(43,[55,58,62]),(45,[57,61,64])]   # Dm Bb Gm A
motif=[(0,74),(3,72),(6,69),(8,74),(11,77),(14,76)]                     # 16th steps, bell notes
bar=4*beat; nb=int(dur/bar)+1
for b in range(nb):
    t0=b*bar; root,ch=prog[b%4]; intro=b==0
    n=int(bar*SR); t=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*note(m)*t*(1+d))+0.3*np.sin(4*np.pi*note(m)*t) for m in ch for d in (-0.003,0.003))
    pad=ma(pad,30)*np.minimum(1,t/0.6)*np.exp(-t/6)*0.035; add(pad,t0,1.0,0.8); add(np.roll(pad,1200),t0,0.8,1.0)
    for q in range(16):
        tq=t0+q*beat/4
        if not intro:
            if q in (0,10): add(K,tq)
            if q==8: add(SN,tq,0.9,1.0); add(RM,tq,1.0,0.9)
            if q in (3,13): add(RM*0.6,tq,0.7,1.0)
            if b%2==1 and q>=12: [add(hat(0.008,0.07),tq+k*beat/16,0.8,1.0) for k in range(2)]   # hat rolls
            else: add(hat(),tq,0.8 if q%2 else 1.0,1.0 if q%2 else 0.8)
        if q in (0,6) or (q==11 and b%2): add(b808(note(root-12)*1.5,note(root-12),int(beat*1.4*SR))*(0.0 if intro else 0.38),tq)
    for st,m in motif:
        if b%4==3 and st>8: continue
        mm=m+(root-50 if b%4 in (1,2) else 0)
        add(bell(note(mm),int(0.9*SR))*0.06,t0+st*beat/4,0.7 if st%2 else 1.0,1.0 if st%2 else 0.7)
        add(bell(note(mm),int(0.9*SR))*0.025,t0+st*beat/4+beat*0.75,1.0,0.5)   # echo
fade=int(1.5*SR); g=np.ones(N); g[-fade:]=np.linspace(1,0,fade); g[:int(0.05*SR)]=np.linspace(0,1,int(0.05*SR))
mix=np.stack([L*g,R*g],1); mix=np.tanh(mix*1.4); mix/=np.abs(mix).max()/0.89
sf.write(out,mix.astype(np.float32),SR); print('beat',beat,'bars',nb)
