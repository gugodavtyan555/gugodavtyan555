# Local voices (since ep28) — no ElevenLabs, no API key, no quota
- Léa (`frf`): Kokoro `ff_siwis`, `KPipeline(lang_code='f')`, speed 0.82
- Pierre (`fr`): Piper `fr_FR-tom-medium`, length_scale 1.1 (model files in /opt/piper)
- Run TTS with the venv: `/opt/ttsvenv/bin/python tts.py <ep>`; other scripts with python3.
- Word timings are estimated (by word length over the voiced span), RMS envelope drives lip-sync.

Setup in a fresh container (Python 3.12, huggingface.co reachable):
```
python3.12 -m venv /opt/ttsvenv && /opt/ttsvenv/bin/pip install kokoro soundfile piper-tts numpy
mkdir -p /opt/piper && cd /opt/piper && for e in onnx onnx.json; do curl -sSfL -o fr_FR-tom-medium.$e https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/tom/medium/fr_FR-tom-medium.$e; done
pip install pyspellchecker   # for textcheck.py
```
mix: `python3 mix.py <ep> <ep>/music.mp3`
