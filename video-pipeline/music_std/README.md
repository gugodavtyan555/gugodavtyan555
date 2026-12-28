# GTA ГИД — standard background track (from 2026-12-28)
- Track: "Enby" — Loyalty Freak Music, album "INSTRUMENTAL R&B BEATS TO SING OR RAP ON" (track 12), 3:09, G minor, ~92 BPM, dark trap/R&B beat.
- Licence: CC0 1.0 (public domain dedication by the artist, loyaltyfreakmusic.com). No credit needed; free for monetized YouTube/TikTok.
- Source: https://archive.org/details/LoyaltyFreakMusic-INSTRUMENTALRBBEATSTOSINGORRAPON (file Loyalty_Freak_Music_-_12_-_Enby.mp3)
- Use: music from 11.82 s (full beat), length = video, fade-in 0.2 s, fade-out 1.8 s; duck 0.16 under speech / 0.42 in pauses (music RMS = voice RMS before duck); final loudnorm I=-14 TP=-1.5. Script: repo video-pipeline/music_std/mix.py.
- Track file is NOT in git: it lives in the project folder /mnt/project-files/gta-gid/music/channel_track_enby.mp3 (re-download from the archive.org URL above if missing).
- New Shorts: render voice to a wav (as before), then `python3 mix.py VOICE.wav channel_track_enby.mp3 11.82 DUR mix.wav` and `finalize.sh mix.wav video_noaudio.mp4 out.mp4`. SFX (impacts/whooshes) may be added on top of mix.wav, sparingly.
- Old Shorts (cheats, money, cars, eastereggs, details, raoul, niko) were remixed 2026-12-28: voice pulled from the delivered mp4 with Demucs htdemucs_ft vocals model (04573f0d, MIT; weights HF dokodesuka/htdemucs_ft), bleed ≈ -50 dB; video stream copied bit-identical; old files kept as *_short_oldmusic.mp4. Old SFX were dropped with the old music.
