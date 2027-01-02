#!/usr/bin/env python3
"""Usage: mixquiz.py <ep> — quiz Short: voice + sfx (whoosh = new question, tick = countdown seconds, ding = ✅ answer, buzz = Léa's ❌). NO music."""
import sys, json, subprocess, wave, numpy as np
ep = sys.argv[1]; T = json.load(open(f"{ep}/timeline.json")); SC = json.load(open(f"{ep}/scenes.json"))
sr = 44100; n = int(T["total"] * sr); x = np.zeros(n); G = {s["id"]: s for s in T["segments"]}
def add(t0, s):
    i = max(0, int(t0 * sr)); s = s[:max(0, n - i)]; x[i:i + len(s)] += s
tt = lambda d: np.arange(int(d * sr)) / sr
def ding(): t = tt(.9); return .35 * (np.sin(2*np.pi*1318.5*t) + .6*np.sin(2*np.pi*1975.5*t) + .3*np.sin(2*np.pi*2637*t)) * np.exp(-t*6)
def tick(): t = tt(.08); return .5 * np.sin(2*np.pi*1900*t) * np.exp(-t*60)
def buzz(): t = tt(.35); return .22 * np.sign(np.sin(2*np.pi*140*t)) * np.exp(-t*4)
def whoosh():
    t = tt(.4); z = np.convolve(np.random.default_rng(1).standard_normal(len(t)), np.ones(60)/60, "same") * 6
    return .35 * z * np.sin(np.pi*t/.4)**2
for k, q in enumerate(SC["qs"], 1):
    if k > 1: add(G[f"f{k}"]["start"] - .4, whoosh())
    e = G[f"e{k}"]
    for j in range(3): add(e["end"] + j * SC["count"] / 3, tick())
    add(G[f"r{k}"]["start"], ding())
    if q.get("lea"): add(G[f"r{k}"]["start"] + .05, buzz())
add(G["out"]["start"] - .3, whoosh())
w = wave.open(f"{ep}/sfx.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767 * .6).astype("<i2").tobytes()); w.close()
fc = "[0]acompressor=threshold=0.1:ratio=3:attack=5:release=80,loudnorm=I=-10:TP=-1:LRA=6,aresample=44100[v];[1]volume=0.8[s];[v][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[o]"
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", f"{ep}/voice.wav", "-i", f"{ep}/sfx.wav", "-filter_complex", fc, "-map", "[o]", "-t", str(T["total"]), f"{ep}/mix.wav"])
print("mix ok")
