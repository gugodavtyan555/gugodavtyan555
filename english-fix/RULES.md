# English Fix — production rules (owner, 2026-12-07)
Keep English Fix's own mascots (bald boy = corrects, girl = makes mistakes), scenes and style. Only structure/rhythm follow French Fix rules.
All on-screen/voice/hashtag content in English.

## Shorts (1080x1920) — `python3 make.py <id>`
- 65–75 s, exactly 7 mistakes; tight speech (GAP 0.12 s, voice speed 1.05). Script ≈ 950–1 050 chars. `EST=1 python3 make.py <id>` estimates before spending TTS.
- Hook 0:00–0:05: funniest mistake + shocked reaction + short correction; big yellow one-line `hook` banner at bottom. It is N°1 and never repeated.
- `num` 2…7: numbered badge ≤0.5 s, over the speech.
- Each mistake: short question → wrong sentence (`[[...]]`, `chip`) → one witty reaction + correct form (`chip_ok`).
- Theme: real-life stories (airport, doctor, taxi, date, shop, bank, interview…) with false friends / literal translations. Linguistically correct, no invented facts.
- No subscribe/goodbye; end on the last funny moment. Cover flashes 0.12 s. Music synthesized, very low (MUSIC_VOL 0.07).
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

## Workflow
- BEFORE any TTS: estimate chars + duration vs ElevenLabs balance. If the balance can't cover the full required length (shorts 65–75 s, long 8–10 min), STOP and tell the owner how many chars are needed so they can switch account — never shorten the video to fit. (make_long.py enforces this; FORCE=1 overrides.)
- Pick topics myself; log them in `ideas-log.md` (no repeats). Check ElevenLabs characters before each video. Don't re-render finished videos unless asked. Commit + push everything.
