---
name: tambah-footage-menarik
description: "TAMBAH FOOTAGE MENARIK" - the user sends raw 9:16 talking/product footage (supplement, product review, UGC) and Claude returns an upgraded edit - transcript read from the audio, studio-cleaned voice, stock B-roll cutaways synced to each spoken line, synthesized whoosh/thud/ding SFX, no subtitles by default. Use whenever the user just sends footage and asks to improve, upgrade or "buat format video macam ni", or says "guna cara yang sama".
---

# TAMBAH FOOTAGE MENARIK

The user films a vertical product/talking clip (usually a hand holding a bottle, VO on top). Claude turns it into a
tighter promo: **original footage stays the base**, B-roll cutaways illustrate what is being said, audio is cleaned
to studio quality, small SFX mark every cut. The user only sends footage; do all steps yourself and deliver one mp4.

Output: 720x1280 (match the source), 30 fps, same duration, saved to `out/<name>_final.mp4`, then send with SendUserFile.

## Workflow

1. **Probe + transcribe.** `ffprobe` the file, extract audio (`ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 a.wav`), transcribe with
   faster-whisper (`video-toolkit/scripts/transcribe.py` or `WhisperModel("small", compute_type="int8")`, `vad_filter=True`, `language ms`).
   Whisper mishears Malay product words (e.g. "multivitamin" -> "mati vitamin"). Tell the user which words are guesses.
2. **Look at the footage.** `ffmpeg -vf fps=1/3,scale=240:-1` -> contact sheet. Note on-screen text/stickers baked into the source
   and the seconds where they appear; never cover them with a cutaway (or re-draw them, see step 5).
3. **Measure audio.** `loudnorm=print_format=summary,astats`. Typical raw phone VO: -9 LUFS, true peak > 0 (clipping), noise floor -37..-45 dB.
4. **Plan the B-roll** (one cutaway per spoken idea, 2-4 s each, keep >= 40% of the time on the user's own footage):

   | Spoken idea | B-roll to look for |
   |---|---|
   | pain / problem ("penat", "tak boleh tidur") | person or object that shows it (clock at night, tired man, bed in the dark) |
   | boss / work stress | office scene |
   | named ingredient (zinc, magnesium, vit D) | food or nature that carries it (grilled steak = zinc, sun rays = vitamin D) |
   | price comparison | the thing compared (coffee pouring) |
   | invest / save | coins |
   | happy result (wife happy) | couple hands/back view |
   | hook line | a still or clip that matches the first words |

5. **Fetch the clips** with `scripts/pixabay_get.sh video "<query>" 3 <dir>` (needs `PIXABAY_API_KEY`). Rules learned the hard way:
   - Pixabay CDN returns **403 without a browser User-Agent + Referer** (the script sets both) and **429 if you pull many files at once**.
     Read tags first, download only 2-3 per query, 3 s apart. Never fire 30 downloads; the IP gets blocked for a while.
   - Check every candidate on a contact sheet before using it. Reject: wrong mood, AI-generated look, baked-in black bars
     (use `ffmpeg -vf cropdetect` and pass `"pre": "crop=W:H:X:Y"`), sexy clothing, alcohol (audience is Muslim), watermarks.
   - If no clip exists (e.g. a hand squeezing a bottle so water spurts), use a **photo** (`pixabay_get.sh photo`) and let `edit.py` zoom it slowly.
     If nothing fits, say so and ask the user to film 3 s; do not force a bad clip.
6. **Write a spec.json** (format in the docstring of `scripts/edit.py`) and run `python3 scripts/edit.py spec.json`.
   It does: cutaways with 0.15 s fades, photo zoom, optional re-drawn hook text, studio audio chain, SFX mix, auto loudness, mux.
7. **Check** 4-6 frames (contact sheet) and the loudness line. Fix crops (face cut off -> set `cx`, 0 = left, 1 = right), then deliver.

## House rules (from the user)

- **No subtitles / word-by-word captions** unless the user asks. They find white captions cluttered. Keep only text that is already in the source
  (re-draw it if a cutaway covers it, same style: white bold, black outline, centred).
- Use **faceless B-roll by default** (hands, objects, back views, silhouettes). Faces only where the user agrees (boss scolding, sleepless hook).
- Copyright worry: TikTok upload. Use Pixabay (commercial OK, no credit). Synthesize SFX locally, no music. Say honestly that no stock clip is guaranteed claim-free.
- Never leave a timing gap: first cutaway must not hide the hook text; last 2 s stay on the product.
- Whoosh -16 dB on each cut (start ~0.3 s before the cut), thud -11 dB on an angry/impact beat, ding -17 dB on the CTA ("grab sekarang").
- Be upfront about limits: weak visual for a scene, mishearings, health-claim ad policy on TikTok, innuendo hooks.

## Audio chain (inside edit.py)

`volume -6dB, highpass 90, afftdn (nr 12, nf -45), EQ +2.5dB@140, -2dB@300, +3dB@3.2k, -3dB@7.5k, compressor 3:1, loudnorm -14, limiter`
-> mix SFX -> auto gain to -14.5 LUFS, limiter at -2 dBFS. Measured result on a phone VO: noise floor -45 -> -56 dB, no clipping.
Loud outdoor noise: raise `denoise_nr` to 16-20. If silences sound "pumping", lower it to 8.

## Files

- `scripts/edit.py` - spec.json -> final mp4 (all video + audio steps).
- `scripts/pixabay_get.sh` - search + polite download of Pixabay video/photo.
- Needs `ffmpeg`, `python3`; transcription uses faster-whisper from `video-toolkit`.

## Worked example (Pentavite, 30 s)

Hook 0-2.4 photo of a hand squeezing a water bottle (+ re-drawn hook text) -> 4.6 couple hands ("isteri korang") -> 14.0 grilled steak (zinc)
-> 16.2 sun rays (vitamin D) -> 18.5 coffee (price) -> 22.1 coins (invest) -> 24.2 runner (health) -> 26.2 couple from above (happy wife).
Rest: the user's bottle footage. Result -14.5 LUFS, noise floor -56 dB.
