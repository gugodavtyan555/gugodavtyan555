import sys,librosa,numpy as np
for f in sys.argv[1:]:
    y,sr=librosa.load(f,sr=16000); f0,v,_=librosa.pyin(y,fmin=60,fmax=400,sr=sr,frame_length=1024)
    f0=f0[v]; print(f, 'median F0 %.0f Hz'%np.median(f0), 'p10 %.0f p90 %.0f'%(np.percentile(f0,10),np.percentile(f0,90)), 'dur %.1f'%(len(y)/sr), flush=True)
