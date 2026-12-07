#!/usr/bin/env python3
"""Usage: tts.py <episode_dir>  — reads script.json, writes audio/*.mp3 (cached), timeline.json, voice.wav"""
import sys, json, os, base64, subprocess, urllib.request, hashlib
ep = sys.argv[1]
S = json.load(open(f"{ep}/script.json"))
VO = {"en": ("JBFqnCBsd6RMkjVDRZzb", "eleven_multilingual_v2", None),
      "fr": ("nPczCjzI2devNBz1zQrb", "eleven_multilingual_v2", None),
      "frf": ("cgSgspJ2msm6clMCkdW9", "eleven_multilingual_v2", None)}
def bad(al, text):
    """Garbled/stretched start check: a letter held > 0.33 s, or clip far longer than the text needs."""
    st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
    if not st: return True
    long_char = any(e - s > .33 and c.isalpha() for c, s, e in zip(al["characters"], st, en))
    return long_char or en[-1] > len(text) * .085 + .9
def tts(text, lang, prev="", nxt=""):
    vid, model, lc = VO[lang]
    h = hashlib.md5(f"{vid}{model}{text}".encode()).hexdigest()[:10]
    mp3, js = f"{ep}/audio/{h}.mp3", f"{ep}/audio/{h}.json"
    if os.path.exists(js) and bad(json.load(open(js)), text): os.remove(js)   # regenerate a cached bad take
    if not os.path.exists(js):
        best = None
        for attempt in range(3):
            body = {"text": text, "model_id": model, "seed": 11 + attempt * 97,
                    "voice_settings": {"stability": .35 + .15 * attempt, "similarity_boost": 0.85, "style": 0.55 - .15 * attempt, "use_speaker_boost": True}}
            if prev: body["previous_text"] = prev
            if nxt: body["next_text"] = nxt
            if lc: body["language_code"] = lc
            r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",
                data=json.dumps(body).encode(), headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
            d = json.load(urllib.request.urlopen(r)); best = d
            if not bad(d["alignment"], text): break
            print("  retry (garbled/stretched take):", text[:40])
        open(mp3, "wb").write(base64.b64decode(best["audio_base64"]))
        json.dump(best["alignment"], open(js, "w"))
    return mp3, json.load(open(js))
def words(al):
    out, cur, st = [], "", None
    for c, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: out.append([cur, st, pe]); cur = ""
        else:
            if not cur: st = s
            cur += c; pe = e
    if cur: out.append([cur, st, pe])
    return out
t, tl, inputs, filt = S.get("lead", 0.3), [], [], []
SG = S["segments"]
for i, seg in enumerate(SG):
    mp3, al = tts(seg["text"], seg["lang"], SG[i - 1]["text"] if i else "", SG[i + 1]["text"] if i + 1 < len(SG) else "")
    dur = float(subprocess.check_output(["ffprobe", "-v", "0", "-show_entries", "format=duration", "-of", "csv=p=0", mp3]))
    import numpy as np
    pcm = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", "8000", "-"]), dtype="<i2").astype(float)
    n30 = int(dur * 30) + 1; fr = [float(np.sqrt(np.mean(pcm[int(k / 30 * 8000):int((k + 1) / 30 * 8000)] ** 2))) if int(k / 30 * 8000) < len(pcm) else 0.0 for k in range(n30)]
    ref = max(float(np.percentile(fr, 92)), 1.0); env = [round(min(1.0, v / ref), 2) for v in fr]
    tl.append({**seg, "env": env, "start": round(t, 3), "end": round(t + dur, 3),
               "words": [[w, round(t + a, 3), round(t + b, 3)] for w, a, b in words(al)]})
    inputs += ["-i", mp3]; filt.append(f"[{i}]afade=t=in:d=0.012,adelay={int(t*1000)}:all=1[a{i}]")
    t += dur + seg.get("pause", 0.25)
total = round(t + S.get("tail", 1.0), 3)
n = len(tl)
fc = ";".join(filt) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total}[o]"
subprocess.check_call(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[o]", "-ar", "44100", "-ac", "2", f"{ep}/voice.wav"])
json.dump({"total": total, "segments": tl}, open(f"{ep}/timeline.json", "w"), ensure_ascii=False, indent=1)
print("total", total)
