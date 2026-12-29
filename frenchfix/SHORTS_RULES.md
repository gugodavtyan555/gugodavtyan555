# French Fix — Shorts rules (from the owner, 2026-12-06)

## CURRENT FORMAT from 2026-12-29 (owner: "make a 1-minute viral video") — 1-MIN SKETCH for French natives (example ep52)
- ~60–65 s, 8–9 literal-translation jokes in ONE funny situation, told as a sketch (« Quand ta copine anglaise fête le Nouvel An chez tes parents 😂 »).
- spec: "fast": true, "bighook": true (big 2–3-line hook text from 0.1 s), cover ~0.15 s, N° transitions + progress bars kept.
- Pierre's setup lines ≤ 3 words; Pierre = shocked JOKE first, then a very short correction {{…}} (≤ ~75 chars total). No lesson tone.
- Caption: humour hashtags, « Tu as déjà entendu pire ? 👇 ».
- The 7-s one-joke test (ep51b) was rejected as too short.

## (old) TEST FORMAT "one joke" from 2026-12-29 (owner chose option A)
TikTok data (ep50): viewers are mostly NATIVE French speakers (France 34 %, Belgium, Algeria, Switzerland, Morocco…), likes peak at 0:01 (the joke), they leave when the lesson starts (avg 4.8 s of 21 s).
→ Humour for French natives: ONE mistake per video, ~7–12 s, loops. hookTxt like « Quand ta copine anglaise parle français 😂 » (big, 2 lines, video.html SC.one), no N°1 badge / progress bar, spec "tail": .35 so it loops.
Pierre = shocked joke + very short correction. Caption: humour hashtags (#humour #anglais #traductionlitterale #pourtoi), question « Tu as déjà entendu pire ? 👇 ». Example: ep51b.

## NEW FORMAT from 2026-12-28 (owner approved) — replaces the 65–75 s / 7 mistakes rule below
TikTok data (ep49): 98 % For You, but 61 % left by 0:04, avg watch 7.2 s of 66 s, 1.33 % watched to the end → TikTok stopped at ~130 views.
- spec "fast": true → 20–30 s, exactly 3 mistakes (hook N°1 + N°2 + N°3).
- Cover stays at the very start but only ~0.15 s (coverEnd .06 + 0.08 s fade).
- "Tu dirais ça ? 🤔" (hookTxt) on screen from 0.1 s; Léa's mistake starts at 0.3 s, ≤ 2 s, no lead-in words.
- Pierre's setup lines ("a") are ≤ 3 words (« Et ton dos ? »); punchline + correction ≤ ~70 characters.
- No static frames (video.html, SC.fast): the speaker pops forward (scale + bob), the other is dimmed, a new push-in on every line, a shake right after each of Léa's mistakes.
- Pauses 0.05–0.15 s. Budget ≈ 280–400 characters.
- Rules below about 7 mistakes / 65–75 s / N°5–N°6 apply only to the old (non-fast) format.

1. Length 65–75 s with 7 mistakes (always over 1 minute — owner's update 2026-12-07). Fast, tight speech, no extra pauses.
2. Hook in the first 2–3 s (0:00–0:05): the funniest mistake + shocked reaction + its short correction right away. It is mistake N°1 and is NEVER repeated later in the video; then go straight to the next new mistake.
2a. During the hook a small «N°1» badge (top-right, not covering the scene) marks it as mistake N°1, so numbering always runs N°1…N°7 like the 7 progress bars.
2b. Numbered transitions (N°2, N°3…) last at most 0.5 s, overlapping speech (no dead pause).
2c. Mid-video pace (mistakes N°5 and N°6, ~0:39–0:55): no slowing down. Pauses between lines and between the mistake and its correction ≤ 0.2–0.3 s (mkshort.py uses 0.15 / 0.2 s there), and keep Pierre's punchline + correction short (≈ 80 characters max) in these two.
3. Format: stories of Léa in real life (airport, doctor, taxi, date, shop…) misusing words: false friends / wrong translations.
3a. Audio start: the first 0.25 s of the mix is silent (mix.py), voice starts at 0.3 s.
3a2. Short words: in Léa's key lines a light comma is added for TTS only (not on screen) before est/es/et when the previous word ends in a vowel (un/une keep their natural liaison) (« Ce siège, est gratuit »). If a word still sounds swallowed, add a comma/… there in the spec and regenerate that one line.
3b. Audio: every clip is checked automatically (tts.py `bad()`): a letter held > 0.33 s or a clip far longer than its text = garbled take → regenerated with context (previous/next text) and other seeds; 12 ms fade-in on every clip. Listen to short lines (2–3 words) — they garble most often.
3c. Progress bars on top = exactly one per mistake (7 incl. the hook); each lights up at the start of its mistake (current = yellow).
3d. Cover: ONE big main prop on the counter (not several small icons), centred, outlined + shadow. Cover text = intrigue/contrast, never the same words as the title (e.g. title « Elle a demandé sa balance… » → cover « SE PESER / À LA BANQUE ?! »). Set spec cover.a / cover.b; theme.items = [one emoji].
4. No long outro, no "abonne-toi" text/voice. End on the last funny moment or a quick recap.
Budget: ~950–1 050 characters for 7 exchanges (Pierre = one punchline + the correction). ~880 chars ≈ 62 s.
Before rendering also run `python3 textcheck.py <ep>` (glued words, spaces, spelling) and `node checktr.js <ep>` (every N°2…N°7 visible).
Voices are local (see LOCAL_TTS.md). Pipeline: write <ep>/spec.json → `python3 mkshort.py <ep>` (prints estimated seconds; target 65–75) → `/opt/cbvenv/bin/python tts.py <ep>` → mix.py → checkd.js → render.js.

## Music
NO background music (owner request 2026-12-23). Run `python3 mix.py <ep>` without a music file; only voice + SFX.

## Look
Always the usual 2D style. A 3D trial was rejected by the owner (2026-12-23): do not make 3D videos.

## Voice clean-up — MANDATORY for every video (owner, 2026-12-24: "never allow such sounds again")
Chatterbox sometimes leaves noise / breath / babble after Léa's last word, or garbles short lines.
After tts.py and BEFORE mix/render, always run:
  /opt/asrvenv/bin/python checkvoice.py <ep> --fix   → cuts noise after/before the words, deletes garbled clips
  /opt/cbvenv/bin/python tts.py <ep>                 → regenerates deleted clips, rebuilds timeline + voice.wav
  /opt/asrvenv/bin/python checkvoice.py <ep>         → must end with "flagged 0" (repeat the 3 steps with SEEDOFF=<n> if not)
Setup (new container): python3 -m venv /opt/asrvenv && /opt/asrvenv/bin/pip install faster-whisper
