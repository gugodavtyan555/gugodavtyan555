# French Fix — long YouTube video rules (from the owner, 2026-12-06)
Keep 8–10 min, but:
1. No intro in the first 15 s: start at 0:00 with a funny/awkward situation where Léa says something wrong; be in the lesson by 0:10.
2. 3–4 chapters = mini-stories in different real places (e.g. café, job interview, date) + a final interactive test chapter for the viewer. Each chapter opens with a small intrigue line so people want the next part.
3. No dead air: no triple "répète après moi". One repeat, 1–1.5 s pause max, always with an active visual cue (countdown / moving text).
4. Change scene or rhythm every ~40 s: new place/colours per chapter, emotions, short questions to the viewer ("Et toi, comment tu dirais ça ?").
4b. The viewer question + countdown is used on only ~half of the mistakes (2nd, 4th, 6th of each scene); the others go straight to the funny reaction + correction, so the rhythm varies. The final test chapter keeps its countdowns.
4c. Before rendering, run `python3 textcheck.py <ep>` (glued words like «premierrendez-vous», missing/double spaces, unknown words) and fix every ❌.
5. Titles: concrete situation or word contrast (e.g. "Ces erreurs en français vont te mettre mal à l'aise"), never generic.
Pipeline: <ep>/spec.json → `python3 mklong2.py <ep>` → tts.py → mix.py → checkl.js → render_long.js. Budget ≈ 5 500–6 000 voice characters.

## Music
NO background music (owner request 2026-12-23). Run `python3 mix.py <ep>` without a music file; only voice + SFX.

## Voice clean-up — MANDATORY for every video (owner, 2026-12-24: "never allow such sounds again")
Chatterbox sometimes leaves noise / breath / babble after Léa's last word, or garbles short lines.
After tts.py and BEFORE mix/render, always run:
  /opt/asrvenv/bin/python checkvoice.py <ep> --fix   → cuts noise after/before the words, deletes garbled clips
  /opt/cbvenv/bin/python tts.py <ep>                 → regenerates deleted clips, rebuilds timeline + voice.wav
  /opt/asrvenv/bin/python checkvoice.py <ep>         → must end with "flagged 0" (repeat the 3 steps with SEEDOFF=<n> if not)
Setup (new container): python3 -m venv /opt/asrvenv && /opt/asrvenv/bin/pip install faster-whisper
