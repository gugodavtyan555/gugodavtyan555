# GTA ГИД — standard background track for all NEW Shorts (from 2026-12-29)
- Track: "Hooptie With The Windows Down" — HoliznaCC0 (album "City Slacker"), 3:39, West Coast cruising hip-hop, D major, ~78 BPM.
- Licence: CC0 1.0 (Holizna releases all music as public domain). No credit needed; free for monetized YouTube/TikTok.
- Source: https://archive.org/details/holizna-cc-0-hooptie-with-the-windows-down.mp-3
- Use: music from 15.07 s (beat after intro), length = video, fade-in 0.2 s, fade-out 1.8 s; music 11 LU under speech / 5 LU in pauses; final loudnorm I=-14 TP=-1.5. Scripts: repo video-pipeline/music_std/ (mix.py, finalize.sh).
- Already delivered Shorts keep their original music (user's choice, 2026-12-29). Rejected: "Enby" (Loyalty Freak Music) — user said not good.
- Track file is NOT in git: /mnt/project-files/gta-gid/music/channel_track_hooptie.mp3 (re-download from archive.org if missing).
- New Short: render voice wav → `python3 mix.py VOICE.wav channel_track_hooptie.mp3 15.07 DUR mix.wav` → `finalize.sh mix.wav video.mp4 out.mp4`. Sparse SFX may go on top.
- run_all.sh (remix of delivered Shorts via Demucs vocals) is kept as a tool only; the user does NOT want old Shorts remixed.
