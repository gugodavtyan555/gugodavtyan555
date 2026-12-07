#!/usr/bin/env python3
"""Usage: mkshort.py <ep> — builds a 45–55 s dialogue Short from <ep>/spec.json (rules: SHORTS_RULES.md).
spec: {"theme":{..},"react":[..],"cover":{"pill","b"},"hookTxt":"..","teaser":{"item":N,"react":"Pierre's shocked line"},
       "items":[{"a":"Pierre prompt","wrong":"Léa's line","c":"Pierre's punchline + correction","dispb":"[[..]]","dispc":"{{..}}","cw":"card wrong","cr":"card right"}]}"""
import json, sys
ep = sys.argv[1]; S = json.load(open(f"{ep}/spec.json"))
P = lambda i, t, p: {"id": i, "lang": "fr", "text": t, "pause": p}
L = lambda i, t, p: {"id": i, "lang": "frf", "text": t, "pause": p}
it = S["items"]; ti = S["teaser"]["item"] - 1; tz = it[ti]
# hook = the funniest mistake + Pierre's reaction AND short correction; it is NOT repeated later
segs = [L("tz", tz["wrong"], .15), P("tz2", tz["c"], .3)]
disp = {"tz": tz.get("dispb", tz["wrong"]), "tz2": tz.get("dispc", tz["c"])}
rest = [x for i, x in enumerate(it) if i != ti]
for k, x in enumerate(rest, 1):
    last = k == len(rest)
    segs += [P(f"{k}a", x["a"], .1), L(f"{k}b", x["wrong"], .2), P(f"{k}c", x["c"], .2 if last else .35)]
    if x.get("dispb"): disp[f"{k}b"] = x["dispb"]
    if x.get("dispc"): disp[f"{k}c"] = x["dispc"]
json.dump({"lead": .3, "tail": 1.2, "segments": segs}, open(f"{ep}/script.json", "w"), ensure_ascii=False, indent=1)
json.dump({"mode": "dialogue", "coverEnd": .15, "hookTxt": S["hookTxt"], "teaser": {"wrong": tz["cw"], "right": tz["cr"], "n": 1}, "nOffset": 1,
           "hook": ["", ""], "items": [], "outro": {"q": "", "cta": ""}, "theme": S["theme"], "react": S.get("react"),
           "cover": {"a": "Léa a dit :", **S["cover"], "stamp": "ERREUR"}, "disp": disp,
           "dlg": [{"wrong": x["cw"], "right": x["cr"]} for x in rest]}, open(f"{ep}/scenes.json", "w"), ensure_ascii=False, indent=1)
print("chars", sum(len(g["text"]) for g in segs), "est. s", round(sum(len(g["text"]) for g in segs) / 15.7 + sum(g["pause"] for g in segs) + 1.3))
