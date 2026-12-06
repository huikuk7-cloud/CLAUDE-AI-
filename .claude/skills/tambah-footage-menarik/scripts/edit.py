#!/usr/bin/env python3
"""B-roll sync edit: footage + spec.json -> final mp4 (studio audio, B-roll cutaways, synth SFX).

Usage: python3 edit.py spec.json
Spec (all times in seconds on the original video's timeline):
{
 "video": "/path/original.mp4",
 "out": "/path/out.mp4",
 "work": "/tmp/work",                     # scratch dir
 "denoise_nr": 12, "noise_floor": -45,    # audio clean-up (afftdn), optional
 "final_gain_db": null,                   # null = auto (-14.5 LUFS, limiter at -2 dBFS)
 "cuts": [ {"clip": "a.mp4", "start": 4.6, "dur": 2.2, "cx": 0.5,
            "ss": 0, "pre": "crop=1280:580:0:72"} ],     # video cutaway
 "photos": [ {"file": "p.jpg", "start": 0, "dur": 2.4} ],# still + slow zoom
 "text": [ {"lines": ["LINE 1","LINE 2"], "start": 0, "end": 2.4, "y": 170} ],
 "sfx": [ {"type": "whoosh|thud|ding", "t": 4.3, "db": -16} ]
}
"""
import json, os, subprocess, sys

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])

def make_sfx(work):
    d = os.path.join(work, "sfx"); os.makedirs(d, exist_ok=True)
    run(["ffmpeg","-y","-v","error","-f","lavfi","-i","anoisesrc=d=0.6:c=pink:r=44100:a=0.8","-af",
         "highpass=f=400,lowpass=f=6000,afade=t=in:d=0.3:curve=qsin,afade=t=out:st=0.3:d=0.3:curve=qsin,volume=0.9",
         f"{d}/whoosh.wav"])
    run(["ffmpeg","-y","-v","error","-f","lavfi","-i","sine=f=65:d=0.5:r=44100","-af",
         "afade=t=out:st=0.02:d=0.48:curve=exp,volume=1.6,lowpass=f=200", f"{d}/thud.wav"])
    run(["ffmpeg","-y","-v","error","-f","lavfi","-i","sine=f=1318:d=1.2:r=44100","-f","lavfi","-i","sine=f=1976:d=1.2:r=44100",
         "-filter_complex","[0][1]amix=inputs=2:weights=1 0.4:normalize=0,afade=t=out:d=1.2:curve=exp,volume=0.8",
         f"{d}/ding.wav"])
    return d

def studio_audio(src, dst, nr, nf):
    af = (f"volume=-6dB,highpass=f=90,afftdn=nr={nr}:nf={nf}:tn=1,"
          "equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=300:t=q:w=1.2:g=-2,"
          "equalizer=f=3200:t=q:w=1:g=3,equalizer=f=7500:t=q:w=2:g=-3,"
          "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=4,"
          "loudnorm=I=-14:TP=-1.5:LRA=7,alimiter=limit=0.89")
    run(["ffmpeg","-y","-v","error","-i",src,"-vn","-ac","1","-af",af,"-ar","44100",dst])

def main(spec_path):
    s = json.load(open(spec_path))
    work = s.get("work", "/tmp/broll_work"); os.makedirs(work, exist_ok=True)
    V = s["video"]
    dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",V]).decode())
    # ---- video
    ins = ["-i", V]; fl = ["[0:v]fps=30,format=yuv420p[b0]"]; last = "b0"; idx = 1
    for p in s.get("photos", []):
        t, d = p["start"], p["dur"]
        ins += ["-loop","1","-t",str(d+1),"-i",p["file"]]
        fl.append(f"[{idx}:v]scale=1440:2160:force_original_aspect_ratio=increase,crop=1440:2160,"
                  f"zoompan=z='1+0.0018*on':x='iw/2-(iw/zoom/2)':y='ih*0.45-(ih/zoom/2)':d={int(d*30)+5}:s=720x1280:fps=30,"
                  f"eq=saturation=1.1:contrast=1.05,trim=duration={d},setpts=PTS-STARTPTS+{t}/TB,"
                  f"fade=t=out:st={t+d-0.15}:d=0.15:alpha=0[p{idx}]")
        fl.append(f"[{last}][p{idx}]overlay=enable='between(t,{t},{t+d})':eof_action=pass[b{idx}]")
        last = f"b{idx}"; idx += 1
    for c in s.get("cuts", []):
        t, d, cx = c["start"], c["dur"], c.get("cx", 0.5)
        pre = c.get("pre", ""); pre = pre + "," if pre else ""
        ins += ["-ss",str(c.get("ss",0)),"-stream_loop","-1","-t",str(d+0.5),"-i",c["clip"]]
        fl.append(f"[{idx}:v]fps=30,{pre}scale=720:1280:force_original_aspect_ratio=increase,"
                  f"crop=720:1280:x='(iw-720)*{cx}',eq=saturation=1.1:contrast=1.05,setpts=PTS-STARTPTS+{t}/TB,"
                  f"fade=t=in:st={t}:d=0.15:alpha=0,fade=t=out:st={t+d-0.15}:d=0.15:alpha=0[c{idx}]")
        fl.append(f"[{last}][c{idx}]overlay=enable='between(t,{t},{t+d})':eof_action=pass[b{idx}]")
        last = f"b{idx}"; idx += 1
    tail = "unsharp=5:5:0.8"
    for k, tx in enumerate(s.get("text", [])):
        for j, line in enumerate(tx["lines"]):
            fn = os.path.join(work, f"t{k}_{j}.txt"); open(fn, "w").write(line)
            tail += (f",drawtext=fontfile={FONT}:textfile={fn}:fontsize=64:fontcolor=white:borderw=6:bordercolor=black:"
                     f"x=(w-text_w)/2:y={tx.get('y',170)+75*j}:enable='between(t,{tx['start']},{tx['end']})'")
    fl.append(f"[{last}]{tail}[v]")
    vid = os.path.join(work, "vid.mp4")
    run(["ffmpeg","-y","-v","error"]+ins+["-filter_complex",";".join(fl),"-map","[v]","-an","-t",str(dur),
         "-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p",vid])
    # ---- audio
    studio = os.path.join(work, "studio.wav")
    studio_audio(V, studio, s.get("denoise_nr",12), s.get("noise_floor",-45))
    sfxdir = make_sfx(work); ev = s.get("sfx", [])
    ains = ["-i", studio]; afl = []; mix = "[0:a]"
    for i, e in enumerate(ev, 1):
        ains += ["-i", f"{sfxdir}/{e['type']}.wav"]
        ms = int(e["t"]*1000)
        afl.append(f"[{i}:a]volume={e.get('db',-16)}dB,adelay={ms}|{ms}[e{i}]"); mix += f"[e{i}]"
    afl.append(f"{mix}amix=inputs={len(ev)+1}:normalize=0:duration=first[a]")
    pre = os.path.join(work, "mix.wav")
    run(["ffmpeg","-y","-v","error"]+ains+["-filter_complex",";".join(afl),"-map","[a]","-ar","44100",pre])
    # auto gain: target -14.5 LUFS integrated, limiter holds peaks at -2 dBFS (override with final_gain_db)
    gain = s.get("final_gain_db")
    if gain is None:
        r = subprocess.run(["ffmpeg","-hide_banner","-i",pre,"-af","loudnorm=print_format=json","-f","null","-"],capture_output=True,text=True)
        j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}")+1])
        li, tp = float(j["input_i"]), float(j["input_tp"])
        gain = max(min(-14.5 - li, 6.0), -12.0)
        print(f"auto gain {gain:.1f} dB (in {li} LUFS, tp {tp})")
    fa = os.path.join(work, "final.wav")
    run(["ffmpeg","-y","-v","error","-i",pre,"-af",f"volume={gain}dB,alimiter=limit=0.79:level=disabled","-ar","44100",fa])
    os.makedirs(os.path.dirname(s["out"]), exist_ok=True)
    run(["ffmpeg","-y","-v","error","-i",vid,"-i",fa,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",s["out"]])
    print("OK", s["out"])

if __name__ == "__main__":
    main(sys.argv[1])
