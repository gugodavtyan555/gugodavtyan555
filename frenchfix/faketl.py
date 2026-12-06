#!/usr/bin/env python3
"""Usage: faketl.py <ep> — writes a timeline.json from script.json with estimated timings (no TTS), for free layout tests."""
import json, sys
ep = sys.argv[1]; sp = json.load(open(f"{ep}/script.json")); t = sp.get("lead", .3); out = []
for s in sp["segments"]:
    ws = s["text"].split(); d = max(.6, len(s["text"]) / 15.7); per = d / max(1, len(ws))
    out.append({**s, "env": [0.4] * (int(d * 30) + 1), "start": round(t, 3), "end": round(t + d, 3), "words": [[w, round(t + i * per, 3), round(t + (i + 1) * per, 3)] for i, w in enumerate(ws)]})
    t += d + s["pause"]
json.dump({"total": round(t + sp.get("tail", 1), 3), "segments": out}, open(f"{ep}/timeline.json", "w"), ensure_ascii=False)
print("fake total", round(t, 1))
