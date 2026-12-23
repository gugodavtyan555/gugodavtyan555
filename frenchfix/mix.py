#!/usr/bin/env python3
"""Usage: mix.py <episode_dir> [music.mp3] — voice + synthesized sfx (+ looped music only if given; owner: NO music by default) → mix.wav"""
import sys, json, subprocess, wave, numpy as np
ep = sys.argv[1]; music = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "none" else None
T = json.load(open(f"{ep}/timeline.json")); sr = 44100; n = int(T["total"] * sr); x = np.zeros(n)
def add(t0, s):
    i = int(t0 * sr); s = s[:max(0, n - i)]; x[i:i + len(s)] += s
def thud():
    t = np.arange(int(.45 * sr)) / sr
    return .9 * np.sin(2 * np.pi * (110 * np.exp(-t * 9) + 45) * t) * np.exp(-t * 9) + .25 * np.sign(np.sin(2 * np.pi * 150 * t)) * np.exp(-t * 14)
def ding():
    t = np.arange(int(.9 * sr)) / sr
    return .35 * (np.sin(2 * np.pi * 1318.5 * t) + .6 * np.sin(2 * np.pi * 1975.5 * t) + .3 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 6)
def whoosh():
    t = np.arange(int(.4 * sr)) / sr; z = np.random.default_rng(1).standard_normal(len(t))
    k = 60; z = np.convolve(z, np.ones(k) / k, "same") * 6
    return .35 * z * np.sin(np.pi * t / .4) ** 2
S = {s["id"]: s for s in T["segments"]}
# SFX are placed exactly where the template shows the matching visual (video.html):
#   whoosh = numbered/chapter banner, ding = green ✅ card, thud = reaction
try: SC = json.load(open(f"{ep}/scenes.json"))
except Exception: SC = {}
land = bool(SC.get("land")); lead = .35 if land else .25
K = len(SC.get("dlg") or []) or sum(1 for k in S if k.endswith("a") and k[:-1].isdigit())
banners = []
if SC.get("scenes"):
    for si, _ in SC["scenes"]:
        g = S.get(f"s{si}") or (S.get("rc") if SC.get("chapters") and si == len(SC["scenes"]) else None)
        if g: banners.append(g["start"] - lead)
else:
    banners = [S[f"{k}a"]["start"] - lead for k in range(1, K + 1) if f"{k}a" in S]
    if "rc" in S: banners.append(S["rc"]["start"] - lead)
def green(sid):
    g = S.get(sid); d = (SC.get("disp") or {}).get(sid)
    if not g or not d: return None
    toks = d.split()
    if len(toks) != len(g["words"]): return None
    i = next((i for i, t in enumerate(toks) if "{{" in t), None)
    return None if i is None else g["words"][i][1] - .15
greens = [x for x in [green(f"{k}c") for k in range(1, K + 1)] + [green("tz2")] if x is not None]
greens += [S[k]["start"] - .1 for k in S if k.startswith("q") and k.endswith("r")]
for b in banners: add(max(0, b - .05), whoosh())
for gt in greens: add(max(0, gt), ding())
for sid, s in S.items():
    if (sid.endswith("c") and sid[:-1].isdigit()) or sid == "tz2": add(s["start"] - .02, thud())
print(f"sfx: {len(banners)} whoosh on banners, {len(greens)} ding on ✅ cards")
w = wave.open(f"{ep}/sfx.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767 * .6).astype("<i2").tobytes()); w.close()
tot = T["total"]
V = "[0]acompressor=threshold=0.1:ratio=3:attack=5:release=80,loudnorm=I=-10:TP=-1:LRA=6,aresample=44100[v];"
if music:
    ins = ["-i", f"{ep}/voice.wav", "-stream_loop", "-1", "-i", music, "-i", f"{ep}/sfx.wav"]
    fc = V + f"[1]volume=0.055,afade=t=in:d=0.4,afade=t=out:st={tot-1.5}:d=1.5[m];[2]volume=0.8[s];[v][m][s]amix=inputs=3:normalize=0:duration=first,"
else:
    ins = ["-i", f"{ep}/voice.wav", "-i", f"{ep}/sfx.wav"]
    fc = V + "[1]volume=0.8[s];[v][s]amix=inputs=2:normalize=0:duration=first,"
fc += "alimiter=limit=0.95,volume=enable='lt(t,0.25)':volume=0[o]"
subprocess.check_call(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[o]", "-t", str(tot), f"{ep}/mix.wav"])
print("mix ok")
