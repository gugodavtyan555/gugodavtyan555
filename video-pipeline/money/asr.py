import sys,soundfile as sf,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('/tmp/w/models/faster-whisper-small',device='cpu',compute_type='int8')
def load(f):
    w,sr=sf.read(f,dtype='float32')
    if w.ndim>1: w=w.mean(1)
    n=int(len(w)*16000/sr); return np.interp(np.linspace(0,len(w)-1,n),np.arange(len(w)),w).astype(np.float32)
for f in sys.argv[1:]:
    seg,_=m.transcribe(load(f),language='ru',word_timestamps=True)
    seg=list(seg); print(f,'|',' '.join(s.text.strip() for s in seg),flush=True)
    json.dump([[w.word,w.start,w.end] for s in seg for w in s.words],open(f+'.words.json','w'),ensure_ascii=False)
