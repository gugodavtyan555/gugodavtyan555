# Local voices (since ep28) — no ElevenLabs, no API key, no quota
Engine: Chatterbox Multilingual (Resemble AI, MIT), voice-cloned from short reference clips in `voices/`:
- Pierre (`fr`): `voices/pierre_ref_928.wav` — owner-chosen option 5 (2026-12-14): CML-TTS French speaker 928, enhanced clip from kyutai/tts-voices (CC-BY 4.0)
- Léa (`frf`): `voices/fr_f1.flac` — French female prompt from the Chatterbox demo
- exaggeration 0.6, cfg_weight 0.5; takes with odd speaking rate are retried (3 seeds).
- Run TTS: `VOICES_DIR=voices /opt/cbvenv/bin/python tts.py <ep>` (CPU: ~6–8 min per Short; cached per line).
- Word timings are estimated (by word length over the voiced span); RMS envelope drives lip-sync.
- Fallback engines still in tts.py: kokoro (ff_siwis) / piper (fr_FR-tom-medium) — owner said they sound bad.

Setup in a fresh container (Python 3.12, huggingface.co reachable):
```
python3.12 -m venv /opt/cbvenv && /opt/cbvenv/bin/pip install chatterbox-tts "setuptools<81"
pip install pyspellchecker   # for textcheck.py
```
mix: `python3 mix.py <ep> <ep>/music.mp3`

## Voice clean-up — MANDATORY for every video (owner, 2026-12-24: "never allow such sounds again")
Chatterbox sometimes leaves noise / breath / babble after Léa's last word, or garbles short lines.
After tts.py and BEFORE mix/render, always run:
  /opt/asrvenv/bin/python checkvoice.py <ep> --fix   → cuts noise after/before the words, deletes garbled clips
  /opt/cbvenv/bin/python tts.py <ep>                 → regenerates deleted clips, rebuilds timeline + voice.wav
  /opt/asrvenv/bin/python checkvoice.py <ep>         → must end with "flagged 0" (repeat the 3 steps with SEEDOFF=<n> if not)
Setup (new container): python3 -m venv /opt/asrvenv && /opt/asrvenv/bin/pip install faster-whisper
