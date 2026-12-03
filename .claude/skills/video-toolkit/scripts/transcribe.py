#!/usr/bin/env python3
"""Word-level transcription with faster-whisper (free, local, CPU).
Usage: transcribe.py audio_or_video [out.json] [--model small] [--lang ms]
Writes JSON: [{"word": "...", "start": s, "end": s}, ...] for word-by-word captions."""
import argparse, json
from faster_whisper import WhisperModel
p = argparse.ArgumentParser()
p.add_argument("audio"); p.add_argument("out", nargs="?", default="words.json")
p.add_argument("--model", default="small"); p.add_argument("--lang", default=None)
a = p.parse_args()
model = WhisperModel(a.model, device="cpu", compute_type="int8")
segs, info = model.transcribe(a.audio, language=a.lang, word_timestamps=True, vad_filter=True)
words = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
         for s in segs for w in (s.words or [])]
json.dump(words, open(a.out, "w"), ensure_ascii=False, indent=1)
print(f"{len(words)} words, language={info.language} -> {a.out}")
