# French Fix — Shorts rules (from the owner, 2026-12-06)
1. Length 61–65 s (always over 1 minute, for TikTok Creator Rewards — owner's update 2026-12-06). Fast, tight speech, no extra pauses.
2. Hook in the first 2–3 s: Léa's wrong French line + the other person's shocked reaction immediately. No intro/explanation.
3. Format: stories of Léa in real life (airport, doctor, taxi, date, shop…) misusing words: false friends / wrong translations.
4. No long outro, no "abonne-toi" text/voice. End on the last funny moment or a quick recap.
Budget: ~880–900 characters of dialogue total (5 short exchanges; Pierre = one punchline + the correction). 884 chars (6 exchanges) ≈ 65 s with current pauses.
Pipeline: write <ep>/spec.json → `python3 mkshort.py <ep>` (prints estimated seconds; target 61–65) → tts.py → mix.py → checkd.js → render.js.
