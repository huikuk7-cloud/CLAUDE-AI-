import json, subprocess, os, sys
W = json.load(open("words.json"))
EXPR = [(0.0,"shout"),(2.3,"angry"),(6.7,"dizzy"),(7.5,"angry"),(9.1,"tired"),(11.0,"sad"),(18.3,"cry"),
        (20.1,"angry"),(23.0,"happy"),(41.7,"angry"),(44.2,"sad"),(45.8,"happy")]
DUR = 53.92
def boundary(t):
    # midpoint of the silence just before the first word starting at/after t
    if t <= 0: return 0.0
    for i, (w, s, e) in enumerate(W):
        if s >= t - 0.05:
            prev_end = W[i-1][2] if i else 0
            return round((prev_end + s) / 2, 3)
    return DUR
B = [boundary(t) for t, _ in EXPR] + [DUR]
SEG = [(B[i], B[i+1], EXPR[i][1]) for i in range(len(EXPR))]
# semitone offset per emotion, gain dB per emotion
DELTA = {"shout": 1.5, "angry": 1.0, "dizzy": 0.5, "tired": -1.5, "sad": -1.5, "cry": -1.0, "happy": 2.0}
GAIN  = {"shout": 1.5, "angry": 1.0, "dizzy": 0.0, "tired": -1.5, "sad": -1.0, "cry": -0.5, "happy": 0.5}
VARIANTS = {
 1: dict(base=4.0, eq="equalizer=f=3200:t=q:w=1.2:g=3,equalizer=f=180:t=q:w=1:g=-2"),     # neon: bright, crisp
 2: dict(base=6.0, eq="equalizer=f=2600:t=q:w=1:g=3.5,equalizer=f=120:t=q:w=1:g=-3"),     # pop: most chipmunk, present
 3: dict(base=3.0, eq="equalizer=f=220:t=q:w=1:g=3,equalizer=f=5000:t=q:w=1:g=-1.5"),     # scrapbook: warm, cute
 4: dict(base=5.0, eq="equalizer=f=4500:t=q:w=1.5:g=3,equalizer=f=200:t=q:w=1:g=-2"),     # sunshine: airy, bright
 5: dict(base=2.5, eq="equalizer=f=1800:t=q:w=1:g=3,equalizer=f=150:t=q:w=1:g=1"),        # news: punchy, firmer
}
def run(cmd): subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for v, cfg in VARIANTS.items():
    parts = []
    for k, (a, b, e) in enumerate(SEG):
        semi = cfg["base"] + DELTA[e]
        f = 2 ** (semi / 12)
        out = f"seg_{v}_{k}.wav"
        run(["ffmpeg","-y","-i","src.wav","-af",
             f"atrim=start={a}:end={b},asetpts=PTS-STARTPTS,aresample=48000,rubberband=pitch={f:.4f}:tempo=1:formant=shifted:pitchq=quality:transients=crisp,volume={GAIN[e]}dB",
             "-ac","1",out])
        parts.append(out)
    open(f"list_{v}.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",f"list_{v}.txt","-c","copy",f"cat_{v}.wav"])
    run(["ffmpeg","-y","-i",f"cat_{v}.wav","-af",
         f"highpass=f=80,{cfg['eq']},acompressor=threshold=-24dB:ratio=3:attack=5:release=80:makeup=4,loudnorm=I=-14.5:TP=-2:LRA=7,aresample=48000,alimiter=limit=0.8:level=false",
         "-ac","1",f"voice_v{v}.wav"])
    print(v, "ok")
print(SEG)
