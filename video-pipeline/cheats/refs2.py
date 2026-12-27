import torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
vd=Qwen3TTSModel.from_pretrained('/tmp/w/models/VD',device_map='cpu',dtype=torch.float32)
REF="Привет, это ГТА ГИД! Сегодня разберём одну очень полезную штуку, о которой знают далеко не все игроки. Погнали!"
INS=["Adult Russian man, 30 years old, low baritone, native Russian. Professional YouTube blogger recorded on a studio condenser microphone: clean, crisp, clear diction, fast energetic delivery, broadcast radio quality, no room echo.",
"Взрослый мужчина 30–35 лет, низкий бархатный баритон, родной русский. Профессиональный диктор и игровой блогер, студийный микрофон, чистый чёткий звук, быстрая уверенная речь, идеальная дикция."]
for i,ins in enumerate(INS):
    for seed in (3,4,5):
        torch.manual_seed(seed); w,sr=vd.generate_voice_design(text=REF,language='Russian',instruct=ins); sf.write(f'/tmp/w/tts/rb_{i}{seed}.wav',w[0],sr); print('ref',i,seed,flush=True)
