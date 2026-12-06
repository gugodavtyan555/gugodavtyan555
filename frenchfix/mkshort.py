#!/usr/bin/env python3
"""Usage: mkshort.py <ep> — builds a 45–55 s dialogue Short from <ep>/spec.json (rules: SHORTS_RULES.md).
spec: {"theme":{..},"react":[..],"cover":{"pill","b"},"hookTxt":"..","teaser":{"item":N,"react":"Pierre's shocked line"},
       "items":[{"a":"Pierre prompt","wrong":"Léa's line","c":"Pierre's punchline + correction","dispb":"[[..]]","dispc":"{{..}}","cw":"card wrong","cr":"card right"}]}"""
import json, sys
ep = sys.argv[1]; S = json.load(open(f"{ep}/spec.json"))
P = lambda i, t, p: {"id": i, "lang": "fr", "text": t, "pause": p}
L = lambda i, t, p: {"id": i, "lang": "frf", "text": t, "pause": p}
it = S["items"]; tz = it[S["teaser"]["item"] - 1]
segs = [L("tz", tz["wrong"], .15), P("tz2", S["teaser"]["react"], .35)]  # hook: mistake + shocked reaction in the first 2-3 s
disp = {"tz": tz.get("dispb", tz["wrong"])}
for k, x in enumerate(it, 1):
    last = k == len(it)
    segs += [P(f"{k}a", x["a"], .15), L(f"{k}b", x["wrong"], .25), P(f"{k}c", x["c"], .2 if last else .45)]
    if x.get("dispb"): disp[f"{k}b"] = x["dispb"]
    if x.get("dispc"): disp[f"{k}c"] = x["dispc"]
json.dump({"lead": .3, "tail": 1.0, "segments": segs}, open(f"{ep}/script.json", "w"), ensure_ascii=False, indent=1)
json.dump({"mode": "dialogue", "coverEnd": .15, "hookTxt": S["hookTxt"], "teaser": {"wrong": tz["cw"], "n": S["teaser"]["item"]},
           "hook": ["", ""], "items": [], "outro": {"q": "", "cta": ""}, "theme": S["theme"], "react": S.get("react"),
           "cover": {**S["cover"], "a": "Léa a dit :", "stamp": "ERREUR"}, "disp": disp,
           "dlg": [{"wrong": x["cw"], "right": x["cr"]} for x in it]}, open(f"{ep}/scenes.json", "w"), ensure_ascii=False, indent=1)
print("chars", sum(len(g["text"]) for g in segs), "est. s", round(sum(len(g["text"]) for g in segs) / 15.7 + sum(g["pause"] for g in segs) + 1.3))
