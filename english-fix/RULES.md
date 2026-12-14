# English Fix — production rules (owner, 2026-12-07)
Keep English Fix's own mascots (bald boy = corrects, girl = makes mistakes), scenes and style. Only structure/rhythm follow French Fix rules.
All on-screen/voice/hashtag content in English.

## Shorts (1080x1920) — `python3 make.py <id>`
- 65–75 s, exactly 7 mistakes; tight speech (GAP 0.12 s, voice speed 1.05). Script ≈ 950–1 050 chars. `EST=1 python3 make.py <id>` estimates before spending TTS.
- Hook 0:00–0:05: funniest mistake + shocked reaction + short correction; big yellow one-line `hook` banner at bottom. It is N°1 and never repeated.
- `num` 2…7: numbered badge ≤0.5 s, over the speech.
- Each mistake: short question → wrong sentence (`[[...]]`, `chip`) → one witty reaction + correct form (`chip_ok`).
- Theme: real-life stories (airport, doctor, taxi, date, shop, bank, interview…) with false friends / literal translations. Linguistically correct, no invented facts.
- No subscribe/goodbye; end on the last funny moment. Cover flashes 0.12 s. NO background music (owner 2026-12-10) — only voice + short sfx.
- After each video: TikTok one-line caption, YouTube title (≤100), YouTube description → `posts/<id>.md`; send video, cover, text.

### Layout/timing rules (owner, 2026-12-07)
- Frame 00:00 = cover, exactly 1 frame, full-bleed 1080x1920 (no blurred bars). `cover.hook` = 2-3 words (not the title), placed below the background sign. Red/green boxes end ≥300 px above the bottom. `cover.emo` per character must match the situation (embarrassed, shocked, happy, confused, proud).
- Micro push-in (1.0→1.06/1.08) on the speaker at every new line; UI (bubble, boxes, banners) is not zoomed.
- Red/green boxes say exactly what is spoken (e.g. "Maybe", not "Maybe tomorrow"); boxes clear when a new numbered mistake starts.
- End: 2.0 s yellow question card (`outro`, default "Which word surprised you most? Comment below!").

## Long videos (1920x1080, 8–10 min) — not built yet
- 0:00 funny mistake, lesson by 0:10; 3–4 chapters (different places) + final viewer test; chapter banners + intrigue line.
- No dead air: one repeat, 1–1.5 s pause with countdown/moving text; change every ~40 s; "And you, how would you say it?" 3-2-1.
- Concrete titles; chapters from 0:00, tags, 1280x720 thumbnail. Budget ≈ 5 500–6 000 voice chars.

### Long video + thumbnail standards (owner, 2026-12-08) — implemented in make_long.py
- 0:00–0:15 straight into the funniest literal mistake; 3–4 real-life chapters; each chapter ends with a 3 s mini-test (`ask`), final 10-question test covering all chapters.
- Never >4 identical mistake/correction cycles in a row: after 4 an automatic 1 s reaction beat (sticker + sound + zoom punch). Middle of the video (≈3:20–4:40): tighter pauses + sound accents.
- Wrong word = red wavy underline; bottom panels show red (struck) + green side by side.
- Every correction line has `icon` (emoji) + `lit` (literal meaning) → "LITERALLY:" card next to the heroes.
- Camera push-in 105% (normal) / 112% (mistakes, jokes); listener reacts: shocked / embarrassed / confused.
- Thumbnail 1280x720 split 50/50: left green = correct + calm hero + right object; right red = absurd literal meaning (head on the object) + shocked face. Max 2–3 big words (`thumb.words`), never the title; huge `good`/`bad` labels.

## Workflow
- BEFORE any TTS: estimate chars + duration vs ElevenLabs balance. If the balance can't cover the full required length (shorts 65–75 s, long 8–10 min), STOP and tell the owner how many chars are needed so they can switch account — never shorten the video to fit. (make_long.py enforces this; FORCE=1 overrides.)
- Pick topics myself; log them in `ideas-log.md` (no repeats). Check ElevenLabs characters before each video. Don't re-render finished videos unless asked. Commit + push everything.

- NO background music in any short or long video (owner 2026-12-10). Sound effects (N° ding, countdown ticks, beats) stay.
- Shorts: 0.25 s silent scene after the 1-frame cover, before the first word (LEAD in make.py).

## Long videos — extra mandatory rules (owner, 2026-12-11)
1. Background = chapter place, 100%. HOTEL → `hotel`, STORE/SHOP → `store`, BANK → `bank`, DINNER PARTY/HOME → `home`, AIRPORT → `airport`, CAFÉ → `cafe`, OFFICE/INTERVIEW → `office`, RESTAURANT/FIRST DATE → `restaurant`, TEST → `quiz`. `scenes_l.check_scenes()` runs before TTS and stops the render on a mismatch or an unknown place (then draw a new scene in scenes_l.py and add it to SCENE_KEYS).
2. First 30 s never static: every line gets a punch-in (1.08 on speech, 1.12 on mistakes/corrections/beats) with a faster 0.3 s ease. Put the first 2–3 funny mistakes in the first 30 s.
3. Rhythm break: never more than 4 mistake–correction pairs in a row inside a chapter. After every 4, an automatic beat (PLOT TWIST!/WAIT FOR IT... banner + zoom + whoosh/ding + hero reaction).

## Voices: Kokoro (owner, 2026-12-14) — ElevenLabs is no longer used
- TTS = Kokoro (free, open-source, runs locally): Ben/T = `am_michael`, girl/L = `af_heart` — same pair every video. No API key, no character budget checks.
- Setup once per container: `bash setup_kokoro.sh` (venv /root/kvenv). Model downloads from huggingface.co (+ us.aws.cdn.hf.co) — allowed in the environment.
- `kokoro_tts.py` (batch, called by make.py/make_long.py) trims lead/tail silence, peak-normalizes, writes ElevenLabs-style char alignment for lip-sync/word highlighting. Cache: work/k_<md5>.
- Shorts estimate: `c/15.2 + 0.12·lines + 2.3` s → ~950–1000 chars of dialogue for 66–74 s.
