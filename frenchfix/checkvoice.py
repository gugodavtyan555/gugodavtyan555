#!/usr/bin/env python3
"""Usage: /opt/asrvenv/bin/python checkvoice.py <ep> [--fix]
Listens to every cached voice clip with speech recognition (faster-whisper small, CPU):
  TEXT  = the clip says something else than its text (garbled)      → --fix deletes it, so tts.py regenerates it
  TAIL  = noise / breath / babble after the last word (Chatterbox)  → --fix cuts the clip 0.15 s after the last word
  HEAD  = noise before the first word                               → --fix cuts it
Then run tts.py again (it regenerates deleted clips and rebuilds timeline.json + voice.wav), and this check once more.
Setup: python3 -m venv /opt/asrvenv && /opt/asrvenv/bin/pip install faster-whisper"""
import json, sys, os, re, difflib, unicodedata, subprocess, hashlib, numpy as np
from faster_whisper import WhisperModel
from num2words import num2words
ep, FIX = sys.argv[1], "--fix" in sys.argv
VO = {"fr": ("cb", "pierre_ref_928.wav"), "frf": ("cb", "fr_f1.flac"), "en": ("cb", "pierre_ref_928.wav"), "enf": ("cb", "fr_f1.flac")}   # same as tts.py
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
norm = lambda s, L="fr": _norm(re.sub(r"\d+", lambda m: num2words(int(m.group()), lang=L), s))
_norm = lambda s: re.sub(r"[^a-z0-9]", "", "".join(c for c in unicodedata.normalize("NFD", s.lower().replace("œ", "oe")) if unicodedata.category(c) != "Mn"))
pcm = lambda f, sr: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True).stdout, "<i2").astype(np.float32) / 32768
seen, bad, fixed, dele = set(), 0, 0, 0
for s in json.load(open(f"{ep}/script.json"))["segments"]:
    text = s.get("say", s["text"]); eng, v = VO[s["lang"]]; h = hashlib.md5(f"{eng}{v}{text}".encode()).hexdigest()[:10]
    mp3, js = f"{ep}/audio/{h}.mp3", f"{ep}/audio/{h}.json"
    if h in seen or not os.path.exists(mp3): continue
    seen.add(h); x = pcm(mp3, 16000); pad = np.zeros(4800, np.float32)
    segs, _ = m.transcribe(np.concatenate([pad, x, pad]), language=s["lang"][:2], word_timestamps=True, beam_size=5, condition_on_previous_text=False, vad_filter=False)
    ws = [w for g in segs for w in g.words]; heard = "".join(w.word for w in ws).strip()
    r = difflib.SequenceMatcher(None, norm(s["text"], s["lang"][:2]), norm(heard, s["lang"][:2]), autojunk=False).ratio(); d = len(x) / 16000
    a0 = ws[0].start - .3 if ws else 0; a1 = ws[-1].end - .3 if ws else d; head, tail = a0, d - a1
    f = [n for n, c in (("TEXT", r < .8), ("HEAD", head > .45), ("TAIL", tail > .4)) if c]
    if not f: continue
    bad += 1; print(",".join(f), s["id"], f"match {r:.2f} dur {d:.2f} head {head:.2f} tail {tail:.2f} |", s["text"], "| HEARD:", heard, flush=True)
    if not FIX: continue
    if "TEXT" in f: os.remove(mp3); os.remove(js); dele += 1; continue
    b0 = max(0, a0 - .12) if "HEAD" in f else 0; b1 = min(d, a1 + .15) if "TAIL" in f else d
    tmp = mp3[:-4] + ".t.mp3"
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", mp3, "-af", f"atrim={b0:.3f}:{b1:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={max(0, b1 - b0 - .06):.3f}:d=0.06", "-ar", "44100", "-b:a", "128k", tmp]); os.replace(tmp, mp3)
    al = json.load(open(js)); k = (b1 - b0) / d   # word timings were spread over the whole old clip → rescale to the cut one
    for key in ("character_start_times_seconds", "character_end_times_seconds"): al[key] = [round(t * k, 4) for t in al[key]]
    json.dump(al, open(js, "w")); fixed += 1
print("clips", len(seen), "flagged", bad, "trimmed", fixed, "deleted for regeneration", dele)
