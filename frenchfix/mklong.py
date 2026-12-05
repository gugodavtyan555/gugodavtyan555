#!/usr/bin/env python3
"""Usage: mklong.py <episode_dir> — builds script.json + scenes.json for a long landscape dialogue from <ep>/spec.json"""
import json, sys
ep = sys.argv[1]; S = json.load(open(f"{ep}/spec.json"))
P = lambda i, t, p=.3: {"id": i, "lang": "fr", "text": t, "pause": p}
L = lambda i, t, p=.3: {"id": i, "lang": "frf", "text": t, "pause": p}
REP = "Répète après moi :"
segs = []
if S.get("teaser"):  # cold open: the most striking mistake first, then a short intro
    tz = S["items"][S["teaser"]["item"] - 1]
    segs += [L("tz", tz["wrong"], .3), P("tz2", S["teaser"]["react"], .4)]
segs.append(P("h", S["intro"], .4))
if S.get("intro_l"): segs.append(L("hl", S["intro_l"], .5))
disp, dlg, chips = {}, [], []
for k, it in enumerate(S["items"], 1):
    c = it["c"]; plain = c.replace("{{", "").replace("}}", "")
    segs += [P(f"{k}a", it["a"], .25), L(f"{k}b", it["wrong"], .35)]
    if S.get("quiz"): segs.append(P(f"{k}q", S["quiz"], 3.3))
    segs += [P(f"{k}c", plain + " " + REP, .4),
             L(f"{k}e", it["right"], 3.2), L(f"{k}f", it["right"], 3.2), L(f"{k}g", it["right"], 3.2)]
    if it.get("ex"):
        segs += [P(f"{k}x", "Maintenant, une phrase complète !", .3), L(f"{k}h", it["ex"], 1.4)]; disp[f"{k}h"] = "{{" + it["ex"] + "}}"
    disp[f"{k}b"] = "[[" + it["wrong"] + "]]"; disp[f"{k}c"] = c + " " + REP
    for x in "efg": disp[f"{k}{x}"] = "{{" + it["right"] + "}}"
    dlg.append({"wrong": it["wrong"].rstrip(".!?"), "right": it["right"].rstrip(".!")}); chips.append(it["chip"])
segs.append(P("rc", S.get("recap_intro", "Récapitulons ! Je te donne la situation, et toi, tu dis la phrase correcte. Prêt ? C'est parti !"), .4))
for k, it in enumerate(S["items"], 1):
    segs += [P(f"q{k}", it["recap"], .25), L(f"q{k}r", it["right"], 3.4)]; disp[f"q{k}r"] = "{{" + it["right"] + "}}"
segs += [P("out", S["outro"], .3), L("outl", S["outro_l"], 0)]
json.dump({"lead": .6, "tail": 3.0, "segments": segs}, open(f"{ep}/script.json", "w"), ensure_ascii=False, indent=1)
json.dump({"mode": "dialogue", "land": True, "hook": ["", ""], "items": [], "outro": {"q": "", "cta": "ABONNE-TOI !"},
           "theme": S["theme"], "cards": S.get("cards"), "react": S.get("react"), "chip0": S.get("chip0"), "teaser": ({"wrong": S["items"][S["teaser"]["item"]-1]["wrong"].rstrip(".!?"), "n": S["teaser"]["item"]} if S.get("teaser") else None), "cover": {"pill": "", "a": "", "b": "", "stamp": ""}, "chips": chips, "disp": disp, "dlg": dlg},
          open(f"{ep}/scenes.json", "w"), ensure_ascii=False, indent=1)
u = {(g["lang"], g["text"]): len(g["text"]) for g in segs}
print("unique chars", sum(u.values()), "est. length s", round(sum(len(g["text"]) for g in segs) / 15.7 + sum(g["pause"] for g in segs) + 4))
