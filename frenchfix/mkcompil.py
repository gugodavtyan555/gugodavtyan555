#!/usr/bin/env python3
"""Usage: mkcompil.py <out_ep> — long landscape compilation of earlier dialogue shorts, from <out_ep>/compil.json:
{"scenes":[{"ep":"ep05","title":"🥖 BOULANGERIE","intro":"Scène un : à la boulangerie."}...], "teaser":{"ep":"ep06","id":"5b","react":"..."},
 "intro":"...", "quiz":"...", "outro":"...", "outro_l":"...", "theme":{...}}"""
import json, sys, hashlib, os
out = sys.argv[1]; C = json.load(open(f"{out}/compil.json"))
P = lambda i, t, p=.4: {"id": i, "lang": "fr", "text": t, "pause": p}
L = lambda i, t, p=.4: {"id": i, "lang": "frf", "text": t, "pause": p}
segs, disp, dlg, chips, scenes = [], {}, [], [], []
def ep(e): return {s["id"]: s for s in json.load(open(f"{e}/script.json"))["segments"]}, json.load(open(f"{e}/scenes.json"))
tz = C["teaser"]; T, TS = ep(tz["ep"])
segs += [L("tz", T[tz["id"]]["text"], .2), P("tz2", tz["react"], .3), P("h", C["intro"], .5)]
disp["tz"] = TS["disp"].get(tz["id"], T[tz["id"]]["text"])
k = 0
for si, sc in enumerate(C["scenes"], 1):
    Sg, Sc = ep(sc["ep"]); segs.append(P(f"s{si}", sc["intro"], .4)); scenes.append([si, sc["title"]])
    for j in range(1, 6):
        k += 1
        segs += [P(f"{k}a", Sg[f"{j}a"]["text"], .3), L(f"{k}b", Sg[f"{j}b"]["text"], .35), P(f"{k}q", C["quiz"], 3.3), P(f"{k}c", Sg[f"{j}c"]["text"], 1.0)]
        for x in "bc":
            if f"{j}{x}" in Sc["disp"]: disp[f"{k}{x}"] = Sc["disp"][f"{j}{x}"]
        dlg.append(Sc["dlg"][j - 1]); chips.append(sc["title"])
segs += [P("out", C["outro"], .3), L("outl", C["outro_l"], 0)]
json.dump({"lead": .35, "tail": 3.0, "segments": segs}, open(f"{out}/script.json", "w"), ensure_ascii=False, indent=1)
json.dump({"mode": "dialogue", "land": True, "hook": ["", ""], "items": [], "outro": {"q": "", "cta": "ABONNE-TOI !"}, "theme": C["theme"],
           "react": C.get("react"), "chip0": C.get("chip0"), "scenes": scenes, "teaser": {"wrong": TS["dlg"][int(tz["id"][0]) - 1]["wrong"], "n": None},
           "cover": {"pill": "", "a": "", "b": "", "stamp": ""}, "chips": chips, "disp": disp, "dlg": dlg}, open(f"{out}/scenes.json", "w"), ensure_ascii=False, indent=1)
VO = {"fr": ("nPczCjzI2devNBz1zQrb", "eleven_multilingual_v2"), "frf": ("cgSgspJ2msm6clMCkdW9", "eleven_multilingual_v2")}
new = {(g["lang"], g["text"]) for g in segs if not os.path.exists(f"{out}/audio/" + hashlib.md5(f"{VO[g['lang']][0]}{VO[g['lang']][1]}{g['text']}".encode()).hexdigest()[:10] + ".json")}
print("items", k, "new chars to synthesize", sum(len(t) for _, t in new), "est. length s", round(sum(len(g["text"]) for g in segs) / 15.7 + sum(g["pause"] for g in segs) + 4))
