"""Pick the best voice take per segment: broadcast chain (vchain.sh) on every take, ASR each, keep the take whose
transcript is closest to the script (letters only), copy it to WORKDIR/tts/<id>.wav (+ .words.json).
usage: pick.py SCRIPT.json RAWDIR WORKDIR id1,id2,..."""
import sys, os, json, glob, subprocess, difflib, re, shutil, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
S = {s['id']: s['text'] for s in json.load(open(sys.argv[1]))}; RAW, WD = sys.argv[2], sys.argv[3]; ids = sys.argv[4].split(',')
VCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vchain.sh')
m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
def norm(t): return re.sub(r'[^а-яё]', '', t.lower().replace('ё', 'е'))
def load(f):
    w, sr = sf.read(f, dtype='float32'); w = w.mean(1) if w.ndim > 1 else w
    return np.interp(np.linspace(0, len(w) - 1, int(len(w) * 16000 / sr)), np.arange(len(w)), w).astype(np.float32)
for i in ids:
    best = None
    for f in sorted(glob.glob(f'{RAW}/{i}_*.wav')):
        o = f'/tmp/pick_{os.path.basename(f)}'; subprocess.run(['sh', VCH, f, o], check=True)
        seg, _ = m.transcribe(load(o), language='ru', word_timestamps=True); seg = list(seg)
        txt = ' '.join(s.text.strip() for s in seg); r = difflib.SequenceMatcher(None, norm(txt), norm(S[i])).ratio()
        print(i, os.path.basename(f), round(r, 3), '|', txt, flush=True)
        if best is None or r > best[0]: best = (r, o, [[w.word, w.start, w.end] for s in seg for w in s.words])
    shutil.copy(best[1], f'{WD}/tts/{i}.wav'); json.dump(best[2], open(f'{WD}/tts/{i}.wav.words.json', 'w'), ensure_ascii=False)
    print('PICK', i, os.path.basename(best[1]), round(best[0], 3), flush=True)
