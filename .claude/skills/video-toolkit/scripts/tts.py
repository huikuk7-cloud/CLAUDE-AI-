#!/usr/bin/env python3
"""Free neural voiceover (Microsoft Edge TTS) + word timings.
Usage: tts.py "text" out.mp3 [--voice ms-MY-YasminNeural] [--rate +0%] [--pitch +0Hz]
Malay: ms-MY-YasminNeural (female), ms-MY-OsmanNeural (male). English e.g. en-US-AndrewMultilingualNeural.
List voices: tts.py --list. Also writes out.srt (sentence timings)."""
import argparse, asyncio, os, ssl
import edge_tts, edge_tts.communicate as comm
CA = "/root/.ccr/ca-bundle.crt"  # cloud proxy CA; ignored elsewhere
if os.path.exists(CA):
    ctx = ssl.create_default_context(); ctx.load_verify_locations(CA); comm.SSL_CTX = ctx
p = argparse.ArgumentParser(); p.add_argument("text", nargs="?"); p.add_argument("out", nargs="?", default="vo.mp3")
p.add_argument("--voice", default="ms-MY-YasminNeural"); p.add_argument("--rate", default="+0%")
p.add_argument("--pitch", default="+0Hz"); p.add_argument("--list", action="store_true"); a = p.parse_args()
async def main():
    if a.list:
        import edge_tts.voices as V
        if os.path.exists(CA): V.SSL_CTX = comm.SSL_CTX
        for v in await edge_tts.list_voices(): print(v["ShortName"], v["Gender"])
        return
    c = edge_tts.Communicate(a.text, a.voice, rate=a.rate, pitch=a.pitch, boundary="SentenceBoundary")
    sub = edge_tts.SubMaker()
    with open(a.out, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] in ("WordBoundary", "SentenceBoundary"): sub.feed(ch)
    open(os.path.splitext(a.out)[0] + ".srt", "w").write(sub.get_srt())
    print("Saved", a.out)
asyncio.run(main())
