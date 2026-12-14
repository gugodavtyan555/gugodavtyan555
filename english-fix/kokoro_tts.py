#!/usr/bin/env python3
"""Kokoro TTS batch helper (runs in the Kokoro venv). stdin: JSON [{"voice","speed","text","out"}].
Writes <out>.wav (24 kHz) and <out>.json = ElevenLabs-style char alignment so make.word_times() works unchanged."""
import sys, json, numpy as np, soundfile as sf
from kokoro import KPipeline
p = KPipeline(lang_code="a")
for job in json.load(sys.stdin):
    audio, toks, off = [], [], 0.0
    for r in p(job["text"], voice=job["voice"], speed=job["speed"]):
        a = r.audio.numpy(); audio.append(a)
        last = off
        for t in (r.tokens or []):
            s = t.start_ts if t.start_ts is not None else last - off
            e = t.end_ts if t.end_ts is not None else s
            toks.append((t.text, off + s, off + e)); last = off + e
        off += len(a) / 24000
    audio = np.concatenate(audio)
    if toks:  # tight speech: cut Kokoro's lead/tail silence (keep 0.04 s / 0.12 s)
        t0 = max(0.0, min(s for _, s, _ in toks) - 0.04); t1 = min(len(audio) / 24000, max(e for _, _, e in toks) + 0.12)
        audio = audio[int(t0 * 24000):int(t1 * 24000)]; toks = [(x, s - t0, e - t0) for x, s, e in toks]; off = len(audio) / 24000
    pk = float(np.max(np.abs(audio))) if len(audio) else 0
    if pk > 0: audio = audio * (0.89 / pk)  # Kokoro is quiet: peak-normalize each line to -1 dB
    sf.write(job["out"] + ".wav", audio, 24000)
    q = []  # per-letter timeline from tokens
    for txt, s, e in toks:
        ls = [c for c in txt.lower() if c.isalnum()]
        for k, c in enumerate(ls): q.append((c, s + (e - s) * k / len(ls), s + (e - s) * (k + 1) / len(ls)))
    chars, st, en, last, qi = [], [], [], 0.0, 0
    for c in job["text"]:
        s = e = last
        if c.isalnum():
            j = qi
            while j < len(q) and q[j][0] != c.lower(): j += 1
            if j < len(q): _, s, e = q[j]; qi = j + 1; last = e
        chars.append(c); st.append(s); en.append(e)
    json.dump({"characters": chars, "character_start_times_seconds": st, "character_end_times_seconds": en}, open(job["out"] + ".json", "w"))
    print("ok", job["out"], round(off, 2), flush=True)
