#!/usr/bin/env python3
"""Usage: mkshort.py <ep> — builds a dialogue Short (FAST spec: 20–30 s, 3 mistakes; else 65–75 s, 7) dialogue Short from <ep>/spec.json (rules: SHORTS_RULES.md).
spec: {"theme":{..},"react":[..],"cover":{"pill","b"},"hookTxt":"..","teaser":{"item":N,"react":"Pierre's shocked line"},
       "items":[{"a":"Pierre prompt","wrong":"Léa's line","c":"Pierre's punchline + correction","dispb":"[[..]]","dispc":"{{..}}","cw":"card wrong","cr":"card right"}]}"""
import json, sys, re
RISK = {"est", "es", "et"}   # un/une/en after a vowel are a natural liaison; a comma there sounds wrong
def say(t):
    """TTS-only text: a light comma before a short word that follows a vowel-ending word (e.g. « siège est »), so it is not swallowed."""
    ws = t.split(" ")
    for i in range(1, len(ws)):
        prev = ws[i - 1]
        if ws[i].lower() in RISK and re.search(r"[aeiouyéèêëàâîïôûù]$", prev.lower()) and not re.search(r"[,.!?:;…]$", prev): ws[i - 1] += ","
    return " ".join(ws)
ep = sys.argv[1]; S = json.load(open(f"{ep}/spec.json"))
FAST = S.get("fast", False)   # owner 2026-12-28: 20–30 s Shorts, 3 mistakes, tiny pauses, cover only a few ms (TikTok retention)
P = lambda i, t, p: {"id": i, "lang": "fr", "text": t, "pause": p}
L = lambda i, t, p: {"id": i, "lang": "frf", "text": t, "pause": p}
it = S["items"]; ti = S["teaser"]["item"] - 1; tz = it[ti]
# hook = the funniest mistake + Pierre's reaction AND short correction; it is NOT repeated later
segs = [{**L("tz", tz["wrong"], .1 if FAST else .15), "say": say(tz["wrong"])}, P("tz2", tz["c"], .2 if FAST else .3)]
disp = {"tz": tz.get("dispb", tz["wrong"]), "tz2": tz.get("dispc", tz["c"])}
rest = [x for i, x in enumerate(it) if i != ti]
for k, x in enumerate(rest, 1):
    last = k == len(rest)
    mid = k + 1 in (5, 6)   # mistakes N°5 and N°6 (~0:39–0:55): tightest pauses, keep the pace up to the last joke
    if FAST: segs += [P(f"{k}a", x["a"], .05), {**L(f"{k}b", x["wrong"], .1), "say": say(x["wrong"])}, P(f"{k}c", x["c"], .15)]
    else: segs += [P(f"{k}a", x["a"], .1), {**L(f"{k}b", x["wrong"], .15 if mid else .2), "say": say(x["wrong"])}, P(f"{k}c", x["c"], .2 if (last or mid) else .35)]
    if x.get("dispb"): disp[f"{k}b"] = x["dispb"]
    if x.get("dispc"): disp[f"{k}c"] = x["dispc"]
json.dump({"lead": .3, "tail": S.get("tail", .8 if FAST else 1.2), "segments": segs}, open(f"{ep}/script.json", "w"), ensure_ascii=False, indent=1)
json.dump({"mode": "dialogue", "fast": FAST, "one": len(it) == 1, "bighook": S.get("bighook", False), "coverEnd": .06 if FAST else .15, "hookTxt": S["hookTxt"], "teaser": {"wrong": tz["cw"], "right": tz["cr"], "n": 1}, "nOffset": 1,
           "hook": ["", ""], "items": [], "outro": {"q": "", "cta": ""}, "theme": S["theme"], "react": S.get("react"),
           "cover": {"a": "Léa a dit :", **S["cover"], "stamp": "ERREUR"}, "disp": disp,
           "dlg": [{"wrong": x["cw"], "right": x["cr"]} for x in rest]}, open(f"{ep}/scenes.json", "w"), ensure_ascii=False, indent=1)
print("chars", sum(len(g["text"]) for g in segs), "est. s", round(sum(len(g["text"]) for g in segs) / 15.7 + sum(g["pause"] for g in segs) + 1.3))
