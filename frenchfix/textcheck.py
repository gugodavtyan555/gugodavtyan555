#!/usr/bin/env python3
"""Usage: textcheck.py <ep> — checks every on-screen French text of an episode before rendering:
glued words (e.g. «premierrendez-vous»), missing/double spaces, and unknown words (warnings: intentional mistakes like «cashier» are expected).
Exit 1 on glued words or spacing errors."""
import json, re, sys
from spellchecker import SpellChecker
ep = sys.argv[1]; sc = json.load(open(f"{ep}/scenes.json")); sp = json.load(open(f"{ep}/script.json"))
fr = SpellChecker(language="fr", distance=1)
texts = []
def add(where, t):
    if isinstance(t, str) and t.strip(): texts.append((where, re.sub(r"\[\[|\]\]|\{\{|\}\}", "", t)))
for k, v in (sc.get("disp") or {}).items(): add(f"bulle {k}", v)
for s in sp["segments"]: add(f"bulle {s['id']}", s["text"])
for i, d in enumerate(sc.get("dlg") or []): add(f"carte ❌ {i+1}", d.get("wrong")); add(f"carte ✅ {i+1}", d.get("right"))
for i, c in enumerate(sc.get("chips") or []): add(f"pastille {i+1}", c)
for s in sc.get("scenes") or []: add("titre de scène", s[1])
for k in ("hookTxt", "chip0", "rcChip"): add(k, sc.get(k))
for k, v in (sc.get("cover") or {}).items(): add(f"couverture {k}", v)
if sc.get("teaser"): add("teaser", sc["teaser"].get("wrong"))
errs, warns = [], []
known = lambda w: w in fr or w.lower() in fr
for where, t in texts:
    if "  " in t: errs.append(f"{where}: double espace → «{t}»")
    if re.search(r"[a-zà-ÿ][,;][A-Za-zÀ-ÿ]", t) or re.search(r"[a-zà-ÿ][.!?](?=[A-ZÀ-Ý][a-zà-ÿ])", t): errs.append(f"{where}: espace manquant après la ponctuation → «{t}»")
    for w in re.findall(r"[A-Za-zÀ-ÿœŒ]+", t):
        if len(w) < 3 or w.isupper() and len(w) < 5 or known(w.lower()): continue
        lw = w.lower(); split = next((lw[:i] + " " + lw[i:] for i in range(2, len(lw) - 1) if known(lw[:i]) and known(lw[i:]) and len(lw[:i]) > 2 and len(lw[i:]) > 2), None)
        (errs if split and len(lw) >= 9 else warns).append(f"{where}: «{w}»" + (f" → collé ? «{split}»" if split else " (inconnu)"))
print("\n".join("❌ " + e for e in errs) or "texts: no glued words / spacing errors")
if warns: print("⚠️ unknown words (check: intentional mistakes are OK):", ", ".join(sorted(set(w.split("«")[1].split("»")[0] for w in warns))))
sys.exit(1 if errs else 0)
