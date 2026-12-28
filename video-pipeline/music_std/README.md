# GTA ГИД — standard background track for all NEW Shorts (user's pick, 2026-12-29)
- Track: "Dark Phonk" (122 BPM, 7.4 s loop) — Tweenslop Maker, "Royalty-Free Funk and Phonk Beat Pack".
- Licence: CC0 1.0 (creator's public-domain dedication). No credit needed; OK for monetized YouTube/TikTok.
- Source: https://archive.org/details/tweenslop-maker-funk-phonk-beat-pack-wav (file dark-phonk-122.wav)
- File (not in git): /mnt/project-files/gta-gid/music/channel_track_dark_phonk.wav — re-download from the source if missing.
- Mix: loop the file for the whole video (`mix.py VOICE.wav channel_track_dark_phonk.wav -1 DUR mix.wav`), fade-in 0.2 s, fade-out 1.8 s, music 11 LU under speech / 5 LU in pauses (EBU R128), then `finalize.sh mix.wav video.mp4 out.mp4` (2-pass loudnorm I=-14 TP=-1.5, video copied). Sparse SFX may go on top.
- Delivered Shorts (cheats, money, cars, eastereggs, details, raoul, niko) keep their original music — user's choice; don't remix them (run_all.sh kept only as a tool).
- Rejected by user: Loyalty Freak «Enby»; Holizna «Hooptie»; Loyalty Freak R&B beats; other phonk previews. Famous songs/GTA themes: never (Content ID).
