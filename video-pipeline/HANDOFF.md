# HANDOFF — GTA ГИД video pipeline (read this first in a new chat)

**User** writes Armenian → reply in Armenian, 1–3 short sentences; when done: file + «Պատրաստ է». No long explanations unless asked.
**Channel:** «GTA ГИД» (@gta_gid, YouTube + TikTok), Russian-language videos about GTA 6 (release 19 Nov 2026). I produce finished videos: script (RU), ElevenLabs voice, edit, music/SFX, cover, upload metadata.

## Workflow (agreed)
1. User names a topic → I describe the plan (what I will make, structure, assets, music) in Armenian → user approves («հաստատում եմ») → only then build. Always do this first.
2. Deliver with `SendUserFile` `display:"attach"` from `/workspace/gugodavtyan555/dl/out/`, compressed ≤ ~55 MB (bigger files get no download button). Also send the cover as a separate image.
3. Every delivery includes: title, long description (with chapters if long), tags, hashtags, pinned comment. For AI-generated clips: on-screen note + description note + tell user to enable YouTube «Altered content».
4. Save scripts to `video-pipeline/<name>/`, commit + push to branch `claude/youthful-goodall-pk1qmc` (`git push origin HEAD:claude/youthful-goodall-pk1qmc`). No PRs unless asked. Never commit `dl/` (gitignored) or large media.

## Standing rules (from the user)
- **ALWAYS add music to every video** (user complained when missing). **From 28 Dec 2026: ONE standard channel track for every NEW Short — «Dark Phonk» by Tweenslop Maker (CC0, 7.4 s loop, looped for the whole video) — user's pick 29 Dec; see `music_std/README.md`. Don't synthesize new music per video (user found it weak).** Older note: Ask for the Pixabay mp3 BEFORE final render; `five/build.py OUT.mp4 music.mp3` does ducked mix. Never deliver a video without music unless the user says so.
- **Cover = channel style**: `doc/cover.py make3(out, frame_1080x1920, 'LINE1', 'LINE2', 'GTA 6 • CHIP')` (GTA VI logo on top from `assets/logo.png`, 3D 2-line text, pink chip). Use it as the first 0.4 s frame AND send as separate image. Never invent another style.
- Save limits: don't view images unless needed (verify programmatically, ONE contact sheet), read each file once, reuse code, no code in chat, re-render only changed parts, no web search unless needed. Quality matters more than saving — use tools when needed.
- Videos > 1 min (user later allowed 2–3 min for narrated ones). No repeated footage between videos where possible (fresh official footage is nearly exhausted → say so honestly in one sentence).
- Shorts start with a bright 3D-text cover frame (first 0.4 s), content in safe area y≈250–1670 (of 1920). Text must not cover the main picture; no frozen clips; no wrong/mismatched scenes («այլևս սխալներ չանես»).
- Only official Rockstar media, open-licence stock (Pixabay, Wikimedia CC) and user-provided clips; never leaked footage / copyrighted music. Don't claim "Rockstar confirmed" without an official source; verify facts by search and say "по данным…" when unsure.
- Never print keys. ElevenLabs/Netlify keys are proxy-injected (header `xi-api-key: dummy`, `Authorization: Bearer dummy`). `PIXABAY_KEY` env var. User's Telegram bot token leaked in a screenshot — never repeat it.
- User wants "most professional, unrepeatable" results: beat-synced cuts, speed ramps, 3D number slams, captions, sound design. Transition SFX must be soft (synth noise whooshes were rejected → use ElevenLabs `/v1/sound-generation` samples, low gain).
- New workflow idea (user): I give real images + prompts → user generates clips in Veo 3/Flow → sends clips → I edit. Use ONLY open-licence photos (Wikimedia CC/PD) as Veo inputs, not Rockstar screenshots (derivative-art risk). Veo clips arrive 720×1280, 24 fps, ~7.9 s, with audio (strip it with `-an`).

## Voice / music
- Voice: ElevenLabs **Callum** `N2lVS1w4EtoT3dr4eOWO`, model `eleven_v3`, `language_code ru`, `voice_settings {stability:0.0, speed 1.05–1.08}`, tags `[excited]`/`[dramatic]`; endpoint `/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128`. Write names phonetically («ГТА шесть», «Рокстар»). ~9k characters left this month at last check (`/v1/user/subscription`).
- Music: user downloads from Pixabay Music and uploads the mp3 (Pixabay is behind Cloudflare, no API; don't circumvent). Used so far: «Brazilian Phonk» (MondaMusic, 98 bpm), «The Mountain» (synthwave, 90 bpm), «Kulakovka» (dark synthwave, 100 bpm). Beat grid via numpy onset search (bpm + phase), see `top5/` and `doc/`.

## Tools in repo (video-pipeline/)
- `doc/` — narrated documentary engine (vertical 9:16): `script.json` (segments), TTS → `tts/<id>.mp3/json`, `doc.py` (scenes by cue words, photo Ken Burns / `fit` mode / official footage / AI clips, counters, plates, 3D numbers, captions), `audio_doc.py` (music crossfade, ducking, SFX), cover via `cover.py` (`cover.make3(out, frame_png, line1, line2, chip)`). Run `python3 doc.py plan`, `K=1.0 python3 doc.py seg <id>` per segment (parallel ≤3), concat with ffmpeg, 2-pass encode to ≈2.25 Mbps for 55 MB.
- `top5/` — beat-synced hype Short (render.py/audio.py/tl.py). `edit1/` — beat edit renderer. `story1/`, `map/`, `short*/`, `long/` — earlier engines (see README.md).
- `footage/footage.py` + `catalog.json` — scene catalog of official sources, `used` / `pick` to avoid repeats. `assets/` — Wikimedia/Pixabay fetchers + `CREDITS.md`.
- `ideas-log.md` — daily idea log (daily scheduled task «GTA ГИД - идеи» 07:30 Asia/Yerevan; needs the repo added as a source in the routine).

## Environment facts / gotchas
- New chat = fresh container: `dl/` (trailers, images, outputs) and scratchpad are GONE. Re-create: official videos from rockstargames.com/VI/media/videos (allowed hosts: www.rockstargames.com, media-rockstargames-com.akamaized.net); sources used: Trailer 1 (A), Trailer 2 (T, crop 3072:1728:384:216), Launch Trailer (L, crop 3412:1920:214:120), «An Extended Look» (X, 14 GB gameplay, 1608 s; download with `curl -C -` retry loop, HTTP/2 errors). Official screenshots in `dl/img/` (Hero_FG cut-outs, Lucia_Caminos_*, Jason_Duval_*, Jason_and_Lucia_*, Leonida_Keys_*, Vice_City_*). Wikimedia photos via `assets/fetch_commons.py`. Allowed hosts also: commons/upload.wikimedia.org, pixabay.com, cdn.pixabay.com, elevenlabs.io, www.youtube.com, i.ytimg.com; en.wikipedia.org is NOT reachable (use WebSearch).
- 16 GB RAM shared: decode 4K one process at a time per ffmpeg (≤3 render processes), avoid `np.convolve` with big kernels (use cumsum moving average).
- Render speed: 1440×2560 ≈ 0.6–0.8 s/frame; 1080×1920 with `-preset veryfast -crf 12` intermediates ≈ 3× faster. Long videos: render per segment, concat.
- X footage map (s): 13–350 raid; 380–470 apartment; 472–548 convertible drive; 560–700 rooftop dinner; 700–735 store robbery; 750–940 chase; 950–1010 garage; 1020–1156 free roam (airboat 1030, diving 1036, gym 1039, binoculars 1047, kayak 1049, nightclub 1051–1061, race 1062–1067, livestream 1104, range 1111, motocross 1115, parachute 1127–1138); 1156–1320 party; 1320–1550 heist; 1552–1600 ending. Used ranges are computed by `footage.py used`.

## Published / delivered so far
Pilot, 12-min «GTA 6: всё, что нужно знать ПЕРЕД РЕЛИЗОМ», map guide long video, many Shorts (countdown, details, split-screen Miami, story «13 лет ожидания» part 1), hype edit «ОСТАЛОСЬ 2 ДНЯ», Top-5 «5 вещей в первые 10 минут», documentary «Вайс-Сити: город, которого нет на карте» (2:55, Veo clips + synthwave).

## Verified facts (reuse, with sources)
Vice City (2002) set in 1986, inspired by Miami Vice/Scarface; 17.5 M copies (Take-Two 2008 figure); Mariel boatlift Apr–Oct 1980 ≈125,000 arrivals; GTA 6 leak Sept 2022 (~90 videos, Rockstar confirmed 19 Sept); Trailer 1 Dec 2023 — 90,421,491 views in 24 h (Guinness); delays: fall 2025 → 26 May 2026 (announced 2 May 2025) → 19 Nov 2026 (announced 6 Nov 2025); protagonists Lucia & Jason, state Leonida. Unverified (flag if used): "$5 million" damage figure, 212 GB size, exact release hour.

## Open items
Story series «13 лет ожидания» parts 2–3 not made; daily routine needs repo source; PR #2 still open (base `claude/earn-one-dram-per-second-1narbb`); optional Netlify link for full-quality map guide; user may want a 2K version of the Vice City story (was 1080p for the 55 MB limit).

## Update (26 Nov 2026)
- Done: Short «5 вещей в GTA 6» (`five/`), long 16:9 «История GTA: от 1997 до GTA 6» 10:07 (`history/`: script.json, tts.py, fetch*.py Pixabay b-roll, build2.py, thumb.py, chapters.txt, credits*.md). Shot index list `history/nlist.txt`.
- ElevenLabs: NEW free account (key via request_credential, proxy-injected); v3 TTS ≈0.58 credit/char; **music generation also eats credits** (≈13/s) — avoid. Free tier ≠ commercial use. Generated music in `dl/music/{retro,epic}.mp3` (gone in new container; regenerate via `/v1/music`, `force_instrumental`).
- Netlify account is out of credits (deploys blocked) → full-quality big files cannot be hosted; deliver ≤55 MB (720p ≈0.6 Mbps for 10 min) via SendUserFile.
- Trailer assets: A=Trailer1 (card «ROCKSTAR GAMES PRESENTS»+black frames at ~14–18.3 s → use ≥18.4), L=Launch (black at 66.75–67 s).

## Update (27 Dec 2026) — cheats Short, new voice/music rules
- User: never ElevenLabs for narration; no more music uploads → voice = Qwen3-TTS (Apache 2.0): 1.7B VoiceDesign makes ref.wav ("молодой русский парень…"), 0.6B Base clones it per segment on CPU (~4x realtime); 2 takes each, check with faster-whisper small (`cheats/tts.py`, `cheats/asr.py`), trim with silenceremove start_silence (else first consonant is cut), atempo 1.07.
- Music = own procedural synth `cheats/music.py OUT SECONDS 100` (no samples); mix/duck/soft SFX `cheats/audio.py`.
- `cheats/render.py` = compact Short renderer (captions in script spelling timed from ASR, top pills, 3D number, phone/D-pad/button graphics). Scene cuts must be detected at full fps (threshold 0.18) — 10 fps proxies miss cuts.
- Official "Out Now" video (29 s) is new footage; Launch Trailer partly reused.
- 27 Dec later: user said the VoiceDesign voice sounded like a child (F0 ≈330 Hz). New voice = Qwen3-TTS 0.6B Base cloning Piper ru_RU «denis» (CC0) reference `tts2.py` (REFW=p_denis.wav): adult, F0 ≈120–140 Hz, fast blogger pace, no atempo. Check pitch with `f0.py` (median should be < 150 Hz).
- 27 Dec evening: user wanted a clean broadcast blogger voice. Final voice = Qwen3-TTS 0.6B Base cloning VoiceDesign ref `rb_13` (refs2.py, instruct 2 "Взрослый мужчина 30–35 лет, низкий бархатный баритон… студийный микрофон", seed 3; F0 ≈130–170 Hz), then `vchain.sh` (afftdn, HP 80 Hz, +4 dB @3.8 kHz, de-ess, gate, compressor, limiter); final mix loudnorm I=-14 TP=-1.5. Piper «denis» clone was too muffled (rolloff 700 Hz). Check brightness/noise with `qual.py`.

## Update (27 Dec 2026, later) — money Short
- `money/`: «Как быстро заработать в GTA 6: 5 способов» (1:06, countdown #5→#1, hook = $25 000 3D slam at 0.4 s). Footage only X/A/T (no Out Now/Launch reuse). Renderer adds speed ramps, frame-blended slow-mo, per-shot length capped by scene length (≤1/0.72 slow-down), rank + money 3D slams, nbsp inside "$10 000" captions. Voice = same rb_13 clone (ref.py regenerates it, seed 3), vchain + atempo 1.06. Music = music.py with Em-C-G-D, new kick pattern. Final: 2-pass 5 Mbps (42 MB), loudnorm -14.
- Facts cross-checked: The Game Haus 18.11.2026 + PC Gamer money guide (derby $3.8–6.3k, robbing criminals $1–15k, cars $1–20k Moses ch.2 / Randy ch.3, Pilot Pete $10–20k, back-door store robbery ch.3 snap gun).
- Install note: download.pytorch.org is blocked → venv + `pip install torch` from PyPI; system pip can't build `sox`.

## Update (27 Dec 2026, evening) — cars Short
- `cars/`: «Самые быстрые машины в GTA 6: топ-5» (~1:05). Ranking = in-game speed stat /10, best variant: Thrax 9.2, Emerus 8.9, RSX 8.7, Vitello 8.6, Furia 8.5 (PC Gamer, GameLeap, gta6info, HotCars, Insider Gaming). None of these cars is named/identifiable in official Rockstar media (checked T1/T2/Launch/X; fan-wiki timestamps were wrong) → user chose stat cards (name, real prototype, speed bar) over official screenshots of where each car is found. Officially named vehicles (screenshot alt texts): '95 Grotti Cheetah, '55 Vapid Stanier, '67 Dominator Buggy, Vapid Ganado, Dinka Enduro.
- Renderer `cars/render.py` = Ken Burns on official screenshots (GTAVI_Screenshots.zip → WORKDIR/dl/shz), rank/number 3D slams, stat card, streak flashes. Voice same rb_13 clone (ref.py → tts.py, 2 takes, vchain + atempo 1.06, ASR pick). Music `cars/music.py` Am-F-C-G 105 bpm four-on-floor.
- HF rate-limits snapshot downloads (429 on xet) → set HF_HUB_DISABLE_XET=1 and retry.
- 27 Dec later: user rejected the cards version («хочу видео машин»). Rebuilt as «5 самых крутых тачек из трейлеров GTA 6» (1:00): lowriders (A 27.46–28.95, L 18.99–21.15), red Übermacht Sentinel cabrio (X 514–538), night race L 64.05–64.85 + lime hypercar & police (L 47.01–48.88, panned crop), Grotti Cheetah (A 32.6–34.1 + Ultimate Edition screenshots), Zorrusso girl scene (A 24.88–26.88); hook = T1 90 M views in 24 h. `cars/render.py` now: explicit video windows, moving crops, cuts anchored to the word that names the next shot (ANCH), never fast-forward; old cards renderer kept as `render_cards.py` + `script_cards.json`.
- Names: only '95 Grotti Cheetah is Rockstar-named; Zorrusso/Cheetah Classic from autos.yahoo T1 car-spotting, Sentinel "по данным фанатов"; green hypercar left unnamed.

## Update (27 Dec 2026, night) — easter eggs Short
- `eastereggs/`: «Пасхалки в трейлерах GTA 6, которые ты не заметил» (1:07). Hook = Jason's own T2 line «Well, just fixing some leaks» (T2 11.55–12.95, original audio) → 2022 leak; eggs: Nine1Nine banner (T1 13.9–16.4, colour-tracked), Angstipan billboard (T1 60.47–61.25), shop door «no cash stored in underwear» + Petty Forever (T1 76.9–78.2), Manatees jersey (T2 118.84–119.62), Phil's Ammu-Nation on TV (T2 129.4–134.38). VCI Airport sign (T2 34.9–38.33) cut for length.
- New 'detective' renderer `eastereggs/render.py`: shot opens on the whole 16:9 frame (sharp, blurred fill), red ring marks the egg, zoom into native 4K pixels (region decode), unsharp mask, trailer timestamp chip, boomerang instead of <0.4x slow-mo. `track.py` = template tracking of moving targets (door, billboard). Music `eastereggs/music.py` Dm-Bb-Gm-A half-time trap 88 bpm with FM bells.
- Wikimedia upload/API answered 429 all evening → no real-world clips used (renderer skips missing dl/real/* files; Tom Petty photos CC BY 2.0 by Takahiro Kyono, banner plane CC BY 2.0 Tony Webster, manatee webm CC BY 2.0 SURFit are ready in PLAN if downloadable later).

## Update (28 Dec 2026) — details Short + SMOOTH zoom renderer
- `details/`: «Детали GTA 6, от которых у игроков отвисла челюсть» (1:00). Hook = «Это не кино…» + zoom into «CAPTURED ON PS5» on the Trailer 2 end card (T2 162.3+). Details: sweat (T2 11.5 roof, 23.3 back, 18.86 chest), reflections (T1 18.39 glass towers, T2 27.36 car window → sunglasses), sand (T1 10.95 aerial, T2 38.4 beach gym, T1 21.75 walkers + dog), sunburn (T1 37.46 pool, T1 53.99 old man with hose), dust (T2 13.7 Brian+truck hood, T2 9.83 tyre tracks), mud (T1 19.19 swamp, T1 55.02 mud club, drops on the lens). Outro T2 34.63 / 140.06, T1 27.46 / 31.06.
- User said the eastereggs zooms shook. New `details/render.py` camera: float centre+scale, each output pixel mapped exactly (PIL resize with float box rebuilt from the integer output rect), smootherstep (C2) log-zoom-to-point between keys, no frame blending; short windows slowed with optical-flow in-between frames (DIS at 1920x1080, single nearest-frame warp at 4K, fractional speed); tracked keys lock onto the detail per output frame (phase correlation of a 320 px patch, LK fallback, sigma 0.7; old man sigma 6); key coords measured at `tref`; clamp only the base position. Trailer handheld shots (T2 chest/back, T1 old man/mud) have uneven frame-level motion — that is what a zoom amplifies.
- Checks: `check.py` (camera path), `check2.py` (shake of the detail at screen centre after landing, savgol residual). `--sheet` contact sheet, `--shots 4,5` renders a subset for quick tests (splice back with ffmpeg trim/concat).
- Voice rb_13 clone (seed 200 takes for s00/s05–s07), vchain, no atempo; music `details/music.py` tropical house Fmaj7-Am7-Dm7-Bbmaj7 102 bpm; final 5.2 Mbps, loudnorm -14. Full render ≈ 30 min on 4 CPUs.

## Update (28 Dec 2026) — first LONG 16:9 video «GTA 6 спустя месяц»
- `month1/`: 9:56, 1920x1080, 9 chapters (cards + top-left chapter pill), 191 shots from all 5 official videos, no repeated window (plan.py; overlap check in the commit). Facts with sources in month1/upload_texts.md.
- `render.py` (16:9): streaming 4K decode per shot (no RAM blow-up), float camera + PIL box resize, C2 easing, zoom speed capped (ZRATE 0.28 ln/s, short shots drop the wide hold) — the cap removed the fast "snap" zooms that short trailer shots produced; `check.py` checks camera speed/accel. Per-shot cache `<out>_shots/NNN.mp4` (crash-safe, re-render one shot by deleting it), `--part K/N` (3 in parallel ≈ 45 min), `--plan` prints footage shortages (water-filling allocation never exceeds a source window).
- FX words: ASR writes numbers as digits → word_t falls back to the word's position in the script text.
- Voice: same rb_13 clone; 1 take for all, ASR check, retakes (seed 200/300) for mispronounced lines, `pick.py` picks the take closest to the script (check names manually: it once preferred a worse «ГТА пять»).
- CPU: Qwen3-TTS on 4 CPUs is ~4.5x realtime ONLY when nothing else runs; any parallel ffmpeg made it ~60x slower (torch spin-wait). Run TTS alone, THREADS env in tts.py.
- Music `month1/music.py TIMELINE OUT`: one 100 bpm groove, mood per chapter, riser+impact into each chapter card. Mix `audio.py` (duck 0.11/0.38), final `final.sh` (concat, loudnorm -14, 2-pass 5 Mbps).
- Cover `thumb.py` (Launch Trailer 63.6 s, Lucia at sunset, «МЕСЯЦ СПУСТЯ»). Scene contact sheets `sheets.py`.

## Update (28 Dec 2026) — Raul story Short (viral "HANS_sebastian" style)
- User sent 4 viral TikToks (HANS_sebastian, own GTA 6 gameplay): hook = warning/«что будет, если», 2nd-person fast story, twist ending, cuts every ~2 s, word-by-word captions with yellow/pink key words, small game-UI overlays. We can only use Rockstar official media.
- `raoul/`: «Кто на самом деле предал Рауля в GTA 6» (1:05). Facts: beebom 27.11.2026, games.gg 1.12.2026, allthings.how Sunset walkthrough, rockstargames.com/VI/raul (Valentina sold Raul to Capt. Méndez; dies on his houseboat in ch.4 «Sunset»; can't be saved).
- Raul in official media: Extended Look X 894–915 (van, glasses), X 999–1004 (van with Jason+Lucia), screenshots Raul_Bautista_01..04. Shot plan in `raoul/plan.py` (exec'd by render.py), stills via IMG(n).
- `raoul/render.py` = details camera + still images + auto-lift of dark shots (gamma 0.7/0.82) + viral captions (2 words, key words *marked* in script disp, alternating yellow/pink) + pills/trust meter/wanted stars. Keep 4K source windows ≤ ~6 s (OOM-killed at 9 s on 15 GB RAM). OpenCV 5 lacks CascadeClassifier → venv uses opencv-python-headless<5.
- Music `raoul/music.py OUT SEC 140 TWIST` dark trap Am-F-Dm-E with riser+impact at the twist word. Voice rb_13 clone as before.
- Scene contact sheets of A/T/L/X with timestamps: /tmp/scr/sheets.py approach (catalog.json scenes → mid frame).

## Update (28 Dec 2026, evening) — Niko Bellic rumor Short
- `niko/`: «Нико Беллик вернётся в GTA 6? Он уже там» (1:05). Rumor (5 new chapters in Jan + Niko team-up) = Just a Nerd X post 22.11 (admitted Reddit speculation) + GTAVI Insider 01.12 + STARGAMES_blog 05.12 merge; Rockstar/Take-Two announced nothing (aroundprague 12.12, gagadget 24.12). Truth: Niko cameo in ch.5 «Top of the World, Ma», mission «Taking Liberties», 2 non-playable cutscenes, Giorgio's penthouse/missing cargo, Michael Hollick credited «The Hitman» (PC Gamer/Beebom 20.11), Rob Nelson to Kotaku 25.11: «He's still in play».
- No GTA IV official art reachable: media.rockstargames.com (newswire og images) and graph.rockstargames.com are blocked; plan.py swaps in dl/iv/1.jpg, 2.jpg automatically if present. Newswire og images: …/uploads/4a9b0eb44a375e7779f13c4ea01d206ed07b4c49.jpg (GTA IV Xbox BC), …/167c41006f2356ed140f67748a1c190bb59dcd62.jpg.
- render.py = raoul renderer + O source, IMG(any still, cover-fit), 'ДОСТОВЕРНОСТЬ' rumor meter, check/mic icons, ZCAP 0.5 ln/s zoom-speed cap (short shots no longer snap), nbsp in «GTA 6» captions. Voice rb_13 clone, atempo 1.07. Music Bm-G-Em-F# 132 bpm, impact at «правда».
- Download URLs: media-rockstargames-com.akamaized.net/VI/downloads/videos/GTAVI_Trailer_1/GTAVI_Trailer_1.mp4 (same pattern Trailer_2, Launch_Trailer, Out_Now, An_Extended_Look), screenshots/GTAVI_Screenshots.zip. Scene sheets: /tmp/scr/sheet.py approach (catalog scenes, 4 s sub-samples).

## Update (28 Dec 2026) — standard channel music
- User: our synthesized music is weak; use ONE strong track in all Shorts, always the same, with zero YouTube/TikTok claim risk (no famous songs). Chosen: «Enby» — Loyalty Freak Music (CC0 1.0, archive.org LoyaltyFreakMusic-INSTRUMENTALRBBEATSTOSINGORRAPON), dark trap/R&B, G minor ~92 BPM. Mix: `music_std/mix.py` (start 11.82 s, music 11 LU under speech / 5 LU in pauses, fades), `finalize.sh` (2-pass loudnorm -14, video copied). All 7 delivered Shorts remixed; old ones kept as *_oldmusic.mp4 until user confirms.
- 29 Dec: user rejected «Enby»; famous GTA themes declined (Content ID). He then wanted to listen and pick himself: 5 CC0 previews in gta-gid/music-candidates/ (pending pick). Delivered Shorts keep their original music (user: don't touch them); Enby remixes reverted.
- 29 Dec 03:11 Yerevan: after rejecting R&B/West Coast candidates, user picked phonk preview #2 «Dark Phonk» (Tweenslop Maker, CC0) as the standard for all new Shorts.

## Update (29 Dec 2026) — «5 вещей, которые никогда нельзя делать в GTA 6» (HANS-style countdown)
- `never5/`: 1:16, countdown #5→#1 with 3D rank slams + boom, warning pills, wanted-stars meter in #1. Facts: cash lost when Wasted/Busted (GTABase, GamingBolt 27.11), Marked Bills dye + fences refuse, Dye-Pack Jammer ch.3 «Credit Check» (GamesRadar 21.11), red tracker pings police after ~5 s slow (GameSpot 18.11), cloud CCTV can't be wiped (eXputer 24.11), police keep face/outfit/vehicle descriptors (GamingBolt, gta-top).
- Renderer = niko/render.py + RANK slams + stars(); plan.py windows checked against catalog scene cuts (don't cross a cut: A 64.57, T 51.87, L 73.8). Audio: voice_stem.py → music_std/mix.py (Dark Phonk loop) → sfx.py booms → finalize.sh → 2-pass 4.3 Mbps (43 MB).
- Voice rb_13 clone (TAKES=1 seed 100; s03/s06 retake seed 200 via OUTP=r2_). Rockstar "An Extended Look" (14.1 GB) downloads in ~2 min now.

## Update (29 Dec 2026) — «Тёмный секрет Джейсона» (Raul-style story Short)
- `jason/`: 1:09. Secret = optional Swamp Meditation memory (Buckskin Swamp dock): unit member "pissed hot" (failed drug test), another in ER, new battalion commander will "throw the book" at Jason; game never states the charge → drugs framed as fan version. Facts: rockstargames.com/VI/jason bio, Launch Trailer 0:03–0:10 Jason's own line (ASR), gtaboom 24.12, thetab 18.12, techtimes 19.12, games.gg.
- Trailer original audio not used (licensed songs under dialogue). Launch Trailer L 40.5–42.3 = Jason in «U.S. ARMY» shirt; L 30.5–32.7 Jason in tactical vest; L 29.5–30.45 Jason close-up under EXIT light; catalog scene L 29.4–32.8 actually holds 3 cuts (29.45, 30.5, 32.75), A 19.17–21.73 has a cut at 20.75.
- Renderer = never5/render.py without ranks/stars; stills via IMG('shz/People/...'). Audio: voice_stem → music_std/mix.py Dark Phonk → sfx.py booms (s00/s04/s06/s09) → 2-pass 4.6 Mbps → finalize.sh. Full render ≈ 40 min on 4 CPUs.

## Update (30 Dec 2026) — «Кто предаст первым: Джейсон или Лючия?» (Raul-style story Short)
- `jasonlucia/`: 1:13. Twist: they never betray each other — Mattia (ch.1 «Tourist Trap») and Captain Méndez (finale «Take Deal» → swamp) do; on the bridge («Swim for It», Hot Together) Jason lets go of Lucia's hand and surrenders; «Two Years Later» she pays for his release. Sources in upload_texts.md (games.gg, beebom, gtabase, theloadout, mobstersdaily).
- Line→shot list in upload_texts.md. New finds: L 74.0–76.4 Jason & Lucia jump holding hands into a pool (hands part ~75.3), X 596.8–600.5 «HOLD HANDS» prompt, X 1529.5–1536.8 both crawling on floor, T 106.8–110.5 police raid + badge cop with Jason, T 61.2–63.05 Lucia walks out of prison, T 66.25–68.6 they meet, X 618–622 PUBLIC LOCKER RENTALS sign, Grassrivers_08 alligator (head at 1700,1500).
- Renderer = lucia/render.py + 4-level relationship meter (s02). Audio: voice_stem → music_std/mix.py Dark Phonk → sfx.py booms s00/s08/s09 → 2-pass 4.6 Mbps → finalize.sh (−14 LUFS). Official GTAVI_Videos.zip URL: …/VI/downloads/videos/GTAVI_Videos.zip.

## Update (30 Dec 2026) — «Почему Буби Айк никому не доверяет» (Raul-style story Short)
- `boobie/`: 1:15. Twist: trusts nobody (street past, «ты мне должен», cash bag stolen in «Boobie Time») — except Dre'Quan / Only Raw Records (official rockstargames.com/VI/boobie text). Sources + line→shot list in upload_texts.md.
- Boobie has NO moving official footage except the 1 s Boobie_Ike_Video_Clip (GTAVI_Videos.zip, 2160x2160 → scaled/cropped to dl/V.mp4); used his 4 screenshots once each. Jack of Hearts club = X 1051.03–1061.80 (one take). Other cuts: O 12.67/14.13 (studio), T 33.20/34.60 (cash register), A 48.60/49.90 (CCTV — it's a POLICE officer, not a thief). Jason_Duval_18 = smashed red car windshield.
- Renderer = jasonlucia/render.py with «ДОВЕРИЕ БУБИ» meter (drops 4→0 on «никому», jumps to 4 on «Дре'Куан»). Audio: voice_stem → music_std/mix.py Dark Phonk → sfx.py booms s00/s08/s09 → 2-pass 4.6 Mbps → finalize.sh (−14 LUFS). s06 re-cut spliced via --shots 20,21.

## Update (30 Dec 2026) — «Rockstar спрятала это в трейлере» (eastereggs detective format)
- `hidden/`: 1:10. 4 fresh eggs: Fleeca sticker on the fridge (X 437.8–441.2, track, also X 382.7 Lombank fridge close-up), Hurricane Roxy sign in the Rusty Anchor bar (T 90.40–91.95; Leonida_Keys_03 = bar exterior), Prairie ad on TV (X 462–478.67: elk+rabbits 467.57–470.70, sandwich 470.70–478.67, end card «ONLY 30,000 CALORIES» frame X 478.55 as still), RDR2 landscape = the ad's forest X 464.50–467.57 (Notebookcheck 28.08.2026, Reddit u/Kn1ghtV1sta, Extended Look 7:47). Binoculars X 1046.90–1048.93 (background shows «TENEBRAE LUX» — unused egg).
- Renderer = boobie/render.py + egg()/stilegg() keys (whole frame → ring → zoom → hold), per-shot `capy` caption height. Fixed shot spliced via --shots 10. Audio: final.sh (voice_stem → Dark Phonk mix → booms s00/s04 → 2-pass 4.6 Mbps → finalize −14 LUFS).
- Not found in footage (no timestamps in sources): Lovefist T-shirt, San4San «Righteous Slaughter: Hood Ops» shirt, Gruppe Sechs truck. Tesseract OCR on 4K frames is far too slow here (minutes per frame) — don't.
