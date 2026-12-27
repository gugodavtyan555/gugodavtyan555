"""Original procedural driving synthwave (cars Short) instrumental (no samples). usage: music.py OUT.wav SECONDS [BPM]"""
import sys, numpy as np, soundfile as sf
SR=44100; out=sys.argv[1]; dur=float(sys.argv[2]); bpm=float(sys.argv[3]) if len(sys.argv)>3 else 100
rng=np.random.default_rng(23); N=int(dur*SR); L=np.zeros(N); R=np.zeros(N); beat=60/bpm
def add(sig,t,gl=1.0,gr=None):
    i=int(t*SR); j=min(N,i+len(sig))
    if i>=N: return
    L[i:j]+=sig[:j-i]*gl; R[i:j]+=sig[:j-i]*(gl if gr is None else gr)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def lp(x,a): # one-pole low-pass via cumulative filter (a: 0..1)
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def kick():
    n=int(0.45*SR); t=np.arange(n)/SR; f=45+110*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh(2.2*np.sin(ph)*np.exp(-t*7))*0.9
def clap():
    n=int(0.3*SR); x=rng.standard_normal(n); x=x-lp(x,0.15)
    e=np.zeros(n)
    for o in (0,0.011,0.022): e+=np.roll(env(n,0.001,0.012),int(o*SR))
    return x*(e+env(n,0.002,0.09))*0.35
def hat(open_=False):
    n=int((0.18 if open_ else 0.05)*SR); x=rng.standard_normal(n); x=x-lp(x,0.6); return x*env(n,0.0005,0.06 if open_ else 0.015)*0.12
def saw(f,n,det=0.0):
    t=np.arange(n)/SR; s=0
    for d in (-det,0,det): s=s+2*((t*f*(1+d))%1)-1
    return s/3
def note(m): return 440*2**((m-69)/12)
K,C,H,HO=kick(),clap(),hat(),hat(True)
prog=[(57,[57,60,64]),(53,[53,57,60]),(48,[52,55,60]),(55,[55,59,62])]   # Am F C G
bar=4*beat; nb=int(dur/bar)+1; intro=0
for b in range(nb):
    t0=b*bar; root,ch=prog[b%4]; full=b>=intro
    # pad (detuned saw, slow attack, low-passed)
    n=int(bar*SR); pad=sum(saw(note(m),n,0.004) for m in ch); pad=lp(pad,0.05)*env(n,0.35,3.5)*0.10
    add(pad,t0,1.0,0.85); add(np.roll(pad,800)*0.9,t0,0.85,1.0)
    for q in range(16):
        t=t0+q*beat/4
        if full and q in (0,4,8,12,14): add(K,t)                     # driving four-on-floor + push
        if full and q in (4,12): add(C,t,0.9,1.0)
        if full: add(HO if q%4==2 else H,t,0.7 if q%2 else 1.0,1.0 if q%2 else 0.7)
        if q%2==0:                                                   # sub bass 8ths
            m=root-24+(12 if q in (6,14) else 0); nn=int(beat/2*SR); s=np.sin(2*np.pi*note(m)*np.arange(nn)/SR)
            add(np.tanh(1.6*s)*env(nn,0.004,0.18)*(0.32 if full else 0.15),t)
        # arp (square-ish pluck)
        m=ch[(q*2)%3]+12+(12 if q%4==3 else 0); nn=int(beat/4*SR); s=np.sign(np.sin(2*np.pi*note(m)*np.arange(nn)/SR))
        add(lp(s,0.25)*env(nn,0.002,0.07)*0.05,t,0.6 if q%2 else 1.0,1.0 if q%2 else 0.6)
fade=int(1.5*SR); g=np.ones(N); g[-fade:]=np.linspace(1,0,fade); g[:int(0.05*SR)]=np.linspace(0,1,int(0.05*SR))
mix=np.stack([L*g,R*g],1); mix=np.tanh(mix*1.3); mix/=np.abs(mix).max()/0.89
sf.write(out,mix.astype(np.float32),SR); print('beats', beat, 'bars', nb)
