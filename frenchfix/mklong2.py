#!/usr/bin/env python3
"""Usage: mklong2.py <ep> — long landscape video in chapters (rules: LONG_RULES.md).
spec: {"teaser":{"chapter":1,"item":2,"react":".."}, "ask":"Et toi, comment tu dirais ça ?",
 "chapters":[{"title":"☕ AU CAFÉ","hook":"intrigue line","theme":{..},"items":[{"a","wrong","c","right","cw","cr"}]}],
 "test":{"title":"🎯 À TOI DE JOUER","hook":"..","theme":{..},"items":[{"prompt":"situation (in French)","ref":[chapter,item]}]},
 "outro":"one short line", "theme":{base}, "react":[..]}"""
import json, sys
ep = sys.argv[1]; S = json.load(open(f"{ep}/spec.json"))
P = lambda i, t, p: {"id": i, "lang": "fr", "text": t, "pause": p}
L = lambda i, t, p: {"id": i, "lang": "frf", "text": t, "pause": p}
segs, disp, dlg, chips, scenes, chapters = [], {}, [], [], [], []
tz = S["chapters"][S["teaser"]["chapter"] - 1]["items"][S["teaser"]["item"] - 1]
segs += [L("tz", tz["wrong"], .15), P("tz2", S["teaser"]["react"], .3)]
disp["tz"] = "[[" + tz["wrong"] + "]]"
k = 0
for ci, ch in enumerate(S["chapters"], 1):
    segs.append(P(f"s{ci}", ch["hook"], .3)); scenes.append([ci, ch["title"]]); chapters.append({"s": f"s{ci}", "theme": ch.get("theme", {})})
    for it in ch["items"]:
        k += 1; c = it["c"]; plain = c.replace("{{", "").replace("}}", "")
        quiz = (ch["items"].index(it) % 2 == 1)   # viewer question + countdown on ~half the mistakes only (2nd, 4th, 6th of each scene)
        segs += [P(f"{k}a", it["a"], .2), L(f"{k}b", it["wrong"], .2)]
        if quiz: segs.append(P(f"{k}q", S["ask"], 1.4))
        segs += [P(f"{k}c", plain, .25), L(f"{k}e", it["right"], 1.1)]
        disp[f"{k}b"] = "[[" + it["wrong"] + "]]"; disp[f"{k}c"] = c; disp[f"{k}e"] = "{{" + it["right"] + "}}"
        dlg.append({"wrong": it["cw"], "right": it["cr"]}); chips.append(ch["title"])
T = S["test"]; n = len(S["chapters"]) + 1
segs.append(P("rc", T["hook"], .3)); scenes.append([n, T["title"]]); chapters.append({"s": "rc", "theme": T.get("theme", {})})
rmap = []
for i, t in enumerate(T["items"], 1):
    ref = S["chapters"][t["ref"][0] - 1]["items"][t["ref"][1] - 1]
    segs += [P(f"q{i}", t["prompt"], 1.5), L(f"q{i}r", ref["right"], .5)]; disp[f"q{i}r"] = "{{" + ref["right"] + "}}"
    rmap.append({"wrong": "", "right": ref["cr"]})
segs.append(P("out", S["outro"], 0))
json.dump({"lead": .3, "tail": 1.5, "segments": segs}, open(f"{ep}/script.json", "w"), ensure_ascii=False, indent=1)
json.dump({"mode": "dialogue", "land": True, "hook": ["", ""], "items": [], "outro": {"q": "", "cta": S.get("cta", "ABONNE-TOI !")},
           "theme": S["theme"], "react": S.get("react"), "chip0": S["chapters"][0]["title"], "rcChip": T["title"], "scenes": scenes,
           "chapters": chapters, "cdq": True, "teaser": {"wrong": tz["cw"], "n": None}, "recapMap": rmap,
           "cover": {"pill": "", "a": "", "b": "", "stamp": ""}, "chips": chips, "disp": disp, "dlg": dlg},
          open(f"{ep}/scenes.json", "w"), ensure_ascii=False, indent=1)
u = {(g["lang"], g["text"]): len(g["text"]) for g in segs}
print("items", k, "test", len(T["items"]), "unique chars", sum(u.values()), "est. s", round(sum(len(g["text"]) for g in segs) / 15.7 + sum(g["pause"] for g in segs) + 2))
