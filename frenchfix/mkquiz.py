#!/usr/bin/env python3
"""Usage: mkquiz.py <ep> — builds the 1-min QUIZ Short (English-speaking learners, owner 2027-01-02) from <ep>/spec.json.
Per question: f{k} Pierre reads the French phrase (fr) → e{k} Pierre asks in English (en) + COUNT s countdown → [l{k} Léa guesses wrong (enf)] → r{k} answer (en)."""
import json, sys
ep = sys.argv[1]; S = json.load(open(f"{ep}/spec.json")); COUNT = S.get("count", 2.6)
seg = lambda i, lang, t, p: {"id": i, "lang": lang, "text": t, "pause": p}
segs = [seg("in", "en", S["intro"], .2)]
for k, q in enumerate(S["qs"], 1):
    segs += [seg(f"f{k}", "fr", q["fr"], .15), seg(f"e{k}", "en", q["en"], COUNT)]
    if q.get("lea"): segs.append(seg(f"l{k}", "enf", q["lea"], .1))
    segs.append(seg(f"r{k}", "en", q["ans"], .45))
segs.append(seg("out", "en", S["outro"], 0))
json.dump({"lead": .15, "tail": 1.2, "segments": segs}, open(f"{ep}/script.json", "w"), ensure_ascii=False, indent=1)
json.dump({"mode": "quiz", "count": COUNT, "hook": S["hook"], "qs": S["qs"]}, open(f"{ep}/scenes.json", "w"), ensure_ascii=False, indent=1)
print("chars", sum(len(g["text"]) for g in segs), "est. s", round(sum(len(g["text"]) / (15 if g["lang"].startswith("en") else 14) + g["pause"] for g in segs) + 1.4, 1))
