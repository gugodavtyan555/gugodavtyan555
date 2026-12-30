import torch,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(4)
vd=Qwen3TTSModel.from_pretrained('/tmp/w/models/VD',device_map='cpu',dtype=torch.float32)
REF="Привет, это ГТА ГИД! Сегодня разберём одну очень полезную штуку, о которой знают далеко не все игроки. Погнали!"
ins="Взрослый мужчина 30–35 лет, низкий бархатный баритон, родной русский. Профессиональный диктор и игровой блогер, студийный микрофон, чистый чёткий звук, быстрая уверенная речь, идеальная дикция."
torch.manual_seed(3); w,sr=vd.generate_voice_design(text=REF,language='Russian',instruct=ins); sf.write('/tmp/w/tts/rb_13.wav',w[0],sr); print('ref done',len(w[0])/sr)
