import torch,time,soundfile as sf,json,sys,os,numpy as np
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4); O='/tmp/w/tts/'
INS="Молодой русский парень лет двадцати пяти, родной русский язык без акцента, московское произношение. Энергичный, уверенный голос игрового блогера, живая подача, средний темп, тёплый тембр."
REF="Привет, это ГТА ГИД! Сегодня разберём одну очень полезную штуку, о которой знают далеко не все игроки. Погнали!"
REFW=os.environ['REFW']; OUTP=os.environ.get('OUTP','')
if False:
    vd=Qwen3TTSModel.from_pretrained('/tmp/w/models/VD',device_map='cpu',dtype=torch.float32)
    torch.manual_seed(7); w,sr=vd.generate_voice_design(text=REF,language='Russian',instruct=INS); sf.write(O+'ref.wav',w[0],sr); del vd
m=Qwen3TTSModel.from_pretrained('/tmp/w/models/Qwen3-TTS-12Hz-0.6B-Base',device_map='cpu',dtype=torch.float32)
p=m.create_voice_clone_prompt(ref_audio=REFW,ref_text=REF)
S=json.load(open(sys.argv[1])); ids=sys.argv[2].split(',') if len(sys.argv)>2 else [s['id'] for s in S]
takes=int(os.environ.get('TAKES','2'))
for s in S:
    if s['id'] not in ids: continue
    for k in range(takes):
        torch.manual_seed(int(os.environ.get('SEED0','100'))+k); t=time.time()
        w,sr=m.generate_voice_clone(text=s['text'],language='Russian',voice_clone_prompt=p)
        sf.write(f"{O}{OUTP}{s['id']}_{k}.wav",w[0],sr); print(s['id'],k,round(time.time()-t),round(len(w[0])/sr,2),flush=True)
