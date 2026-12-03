# Whisper word timings -> assets/transcript.json with the words spelled as spoken (brand/loan words fixed).
import json, re
w = json.load(open("scripts/whisper_words.json"))
fix = {"cloud": "Claude", "Cloud": "Claude", "prom": "prompt", "computer.": "komputer.", "code.": "Code."}
out = []
i = 0
while i < len(w):
    t, s, e = w[i]["w"], w[i]["s"], w[i]["e"]
    if t == "Kali" and w[i+1]["w"] == "5,":
        out.append({"text": "Kelima,", "start": s, "end": w[i+1]["e"]}); i += 2; continue
    if t == "satu" and w[i+1]["w"] == "-satu.":
        out.append({"text": "satu-satu.", "start": s, "end": w[i+1]["e"]}); i += 2; continue
    if t == "3" and w[i+1]["w"] == "-5":
        out.append({"text": "3–5", "start": s, "end": w[i+1]["e"]}); i += 2; continue
    if t == "bagi" and w[i+1]["w"] == "tau":
        out.append({"text": "bagitau", "start": s, "end": w[i+1]["e"]}); i += 2; continue
    core = re.sub(r"[.,?!]+$", "", t); tail = t[len(core):]
    out.append({"text": fix.get(t, fix.get(core, core) + tail) if t not in fix else fix[t], "start": s, "end": e})
    i += 1
json.dump(out, open("assets/transcript.json", "w"), ensure_ascii=False, indent=0)
print(" ".join(x["text"] for x in out))
