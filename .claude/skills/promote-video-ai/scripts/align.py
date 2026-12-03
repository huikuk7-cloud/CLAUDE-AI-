"""Align the approved script text to Whisper word timings of the voiceover.
Usage: python3 -I scripts/align.py assets/audio/vo_cut.wav scripts/script.txt assets/transcript.json"""
import sys, json, re, wave, difflib, subprocess, numpy as np
wav, script, out = sys.argv[1:4]
raw = subprocess.run(["ffmpeg","-v","error","-i",wav,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32)/32768
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(a, word_timestamps=True, language="ms")
hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words if w.word.strip()]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
sw = open(script).read().split()
H = [norm(w[0]) for w in hw]; S = [norm(w) for w in sw]
sm = difflib.SequenceMatcher(None, S, H, autojunk=False)
times = [None]*len(sw)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2-i1): times[i1+k] = hw[j1+k][1:]
    elif tag == "replace" and j2 > j1:
        st, en = hw[j1][1], hw[j2-1][2]; n = i2-i1
        for k in range(n): times[i1+k] = (st+(en-st)*k/n, st+(en-st)*(k+1)/n)
# fill gaps by interpolation between known neighbours
for i in range(len(sw)):
    if times[i] is None:
        p = next((times[j][1] for j in range(i-1,-1,-1) if times[j]), 0.0)
        n = next((times[j][0] for j in range(i+1,len(sw)) if times[j]), p+0.3)
        times[i] = (p, max(p+0.05, n))
res = [{"id": f"w{i}", "text": w, "start": round(t[0],3), "end": round(t[1],3)} for i,(w,t) in enumerate(zip(sw,times))]
json.dump(res, open(out,"w"), ensure_ascii=False, indent=0)
print(len(res), "words;", sum(1 for t in sm.get_opcodes() if t[0]!="equal"), "non-equal blocks")
for r in res: print(f'{r["start"]:6.2f} {r["text"]}', end=" |")
