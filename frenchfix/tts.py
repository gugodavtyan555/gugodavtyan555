#!/usr/bin/env python3
"""Usage: tts.py <episode_dir>  — reads script.json, writes audio/*.mp3 (cached), timeline.json, voice.wav"""
import sys, json, os, base64, subprocess, urllib.request, hashlib
ep = sys.argv[1]
S = json.load(open(f"{ep}/script.json"))
# Free local voices: Chatterbox Multilingual (MIT), cloned from free reference clips (see LOCAL_TTS.md).
# Run with /opt/cbvenv/bin/python. Old engines (kokoro/piper) kept as fallbacks.
import numpy as np, wave, re
PIPER = os.environ.get("PIPER_DIR", "/opt/piper")
VOICES = os.environ.get("VOICES_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "voices"))
VO = {"fr": ("cb", "pierre_ref_928.wav"), "frf": ("cb", "fr_f1.flac"), "en": ("cb", "pierre_ref_928.wav"), "enf": ("cb", "fr_f1.flac")}   # en/enf = same voices speaking English (French accent) for the quiz format
_M = {}
def synth(text, lang):
    eng, v = VO[lang]
    if eng == "cb":
        if "cb" not in _M:
            import torch; from chatterbox.mtl_tts import ChatterboxMultilingualTTS
            _M["cb"] = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        import torch; sr = _M["cb"].sr; best = None
        for att in range(5):   # reject cut-off / rambling takes by speaking rate
            torch.manual_seed(7 + att * 31 + int(os.environ.get("SEEDOFF", 0)))
            a = _M["cb"].generate(text, language_id="en" if lang.startswith("en") else "fr", audio_prompt_path=f"{VOICES}/{v}", exaggeration=.6, cfg_weight=.5).squeeze().numpy()
            nz = np.where(np.abs(a) > .02 * np.max(np.abs(a)))[0]; a = a[max(0, nz[0] - 720):nz[-1] + 720]   # trim before judging the rate
            du = len(a) / sr; rate = len(text) / du; ok = (.6 < du < 1.9) if len(text) < 16 else (9 < rate < 20.5); err = 0 if ok else abs(rate - 14)
            if best is None or err < best[0]: best = (err, a)
            if not err: break
            print("  retry rate", round(rate, 1), "|", text[:50])
        a = best[1]
    elif eng == "kokoro":
        if "k" not in _M:
            from kokoro import KPipeline; _M["k"] = KPipeline(lang_code="f")
        a = np.concatenate([r.audio.numpy() for r in _M["k"](text, voice=v, speed=0.82)]); sr = 24000
    else:
        if "p" not in _M:
            from piper import PiperVoice; _M["p"] = PiperVoice.load(f"{PIPER}/{v}.onnx")
        from piper import SynthesisConfig; ch = list(_M["p"].synthesize(text, syn_config=SynthesisConfig(length_scale=1.1))); sr = ch[0].sample_rate
        a = np.concatenate([c.audio_float_array for c in ch])
    thr = .02 * np.max(np.abs(a)); nz = np.where(np.abs(a) > thr)[0]   # trim silent edges, keep 30 ms margin
    m = int(.03 * sr); a = a[max(0, nz[0] - m):nz[-1] + m]
    return a.astype(np.float32), sr
def align(text, a, sr):
    """Estimate per-character timings: words spread over the voiced span by length, punctuation adds a small gap."""
    dur = len(a) / sr; ws = text.split(); wt = [len(w) + (3 if w[-1] in ",.!?:;…" else 0) for w in ws]
    tot = sum(wt) or 1; chars, st, en = [], [], []; t = .03; span = dur - .06
    for i, (w, k) in enumerate(zip(ws, wt)):
        d = span * k / tot; sp = d * len(w) / k
        for j, c in enumerate(w): chars.append(c); st.append(t + sp * j / len(w)); en.append(t + sp * (j + 1) / len(w))
        t += d
        if i + 1 < len(ws): chars.append(" "); st.append(t); en.append(t)
    return {"characters": chars, "character_start_times_seconds": st, "character_end_times_seconds": en}
def tts(text, lang, prev="", nxt=""):
    eng, v = VO[lang]
    h = hashlib.md5(f"{eng}{v}{text}".encode()).hexdigest()[:10]
    mp3, js = f"{ep}/audio/{h}.mp3", f"{ep}/audio/{h}.json"
    if not os.path.exists(js):
        os.makedirs(f"{ep}/audio", exist_ok=True)
        a, sr = synth(text, lang); tmp = f"{ep}/audio/{h}.wav"
        with wave.open(tmp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", "highpass=f=70,afftdn=nr=10:nf=-45", "-ar", "44100", "-b:a", "128k", mp3]); os.remove(tmp)
        json.dump(align(text, a, sr), open(js, "w"))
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
    mp3, al = tts(seg.get("say", seg["text"]), seg["lang"], SG[i - 1]["text"] if i else "", SG[i + 1]["text"] if i + 1 < len(SG) else "")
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
