---
name: style-cut-muka-sendiri
description: "STYLE CUT MUKA SNDIRI": a 9:16 tutorial/promo reel in HyperFrames where the user's own face photo, cut out as a white-outlined sticker (optionally wearing sunglasses), presents at the bottom of the frame while dark UI mock-ups (windows, cursor clicks, typing, prompt cards, editor timeline) show each step. It has small top captions with blue "selected text" keyword boxes, a 1–5 step tracker, a paper-background reset mid-video, and an ending that zooms into the link in the user's bio screenshot. Use when the user asks for "style cut muka sendiri", a step-by-step tutorial reel with their own face sticker, or a video like the Claude 5-langkah reel.
---

# STYLE CUT MUKA SNDIRI

A step-by-step tutorial reel presented by a sticker of the user's face. Built in HyperFrames.

- **Worked example:** `tokito-claude-editor/` (rendered as `renders/claude_editor_5langkah_9x16_v2.mp4`).
- **Reference analysis:** `reference-analysis/ZSsbqFbNj/editing-dna.md`.
- Take only the editing behaviour from any reference. Never copy someone else's face, lines, offer or branding.

## What to ask the user for

- **Voiceover file.** Use it exactly as given. Don't rewrite it.
- **One face photo** on a plain background. A passport-style photo works best.
  - Ask if they want sunglasses (default for this style: yes, since v2).
  - Extra poses are optional, because hands and props are drawn in SVG.
- **Bio screenshot** with the link, for the ending.
- **Anything to cut**, such as claims or numbers that aren't theirs.

## Workflow

1. **HyperFrames.**
   - Read the official `hyperframes`, `hyperframes-cli` and `media-use` skills.
   - Run commands through the launcher (`node <skills>/hyperframes/scripts/plugin-cli.mjs`).
   - Copy the worked example folder as the starting point.
2. **Voiceover.**
   - Process it:
     ```
     highpass=f=70, acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=4dB, alimiter=limit=0.8
     ```
   - Then run a two-pass `loudnorm I=-14 TP=-1.5 linear=true` at 48 kHz.
   - Result after the render is about −11 LUFS stereo, peak around −1 to −2 dB, which is loud enough for TikTok.
   - Regenerate `assets/lib/env.js`: RMS per 1/30 s, normalised to the 95th percentile. It drives the head bob.
   - If the user asks for a different voice gender, the quick option is `asetrate`/`atempo` plus `rubberband` pitch.
     - Keep the timing unchanged and tell them it may sound processed.
     - The user disliked the male-shifted version and went back to the original voice.
3. **Word timings.**
   - Run faster-whisper `small` (`ms`) and save the result as `scripts/whisper_words.json`.
   - Run `scripts/fix_transcript.py` to fix brand words Whisper mishears: cloud→Claude, prom→prompt, "Kali 5"→Kelima, and so on.
   - Run `node scripts/build-captions.mjs`.
4. **Sticker.**
   - Run `python3 -I scripts/cut_sticker.py photo out/`. It keys out the blue background and builds `head.png` (ellipse plus rounded neck cut) and `bust.png`, both with a 16 px white outline.
   - For sunglasses, run `scripts/add_shades.py` on the photo first (draws wayfarer lenses at the eye positions), then cut.
   - Check the preview and adjust the ellipse and neck values to the photo.
5. **Build scenes.**
   - Write one composition per sentence group, timed from the word timings.
   - These three compositions run across the whole video:
     - `host.html`: the sticker, its props and its position.
     - `tracker.html`: the 1–5 step row.
     - `captions.html`.
6. **Check and render.**
   - Run `check` and fix every error. Small-text warnings on UI texture can carry `data-layout-ignore`.
   - Snapshot about 20 frames and look at them.
   - Show the frames before rendering, unless the user says to render straight away.
   - Then run `render -q delivery`, check with ffprobe and ebur128, send the MP4 and commit it (force-add, since `renders/` is gitignored).

## Look

| Item | Value |
|---|---|
| Background | Navy `#070b1c` with a soft blue radial glow and feTurbulence grain. Warm orange glow behind the tool intro. Paper `#f4f1ec` for the creative step, using a circular clip-path wipe out of the presenter and back. |
| Captions | Top at y 300, Outfit 600 54 px, white (dark on paper). A line builds word by word (max 5 words or 24 chars). Keywords get a blue box `rgba(53,92,255,.85)` with 4 white corner handles. Accent words are Fraunces italic `#f6a982`. |
| Step tracker | y 420, 62 px circles. The current step is a blue pill with its label (MUAT TURUN, FOLDER…). Done steps turn into green ticks. |
| UI kit | Dark windows `#171a26`, radius 26, traffic-light dots. Paper prompt cards with a mono "PROMPT n · …" header. Yellow folders. Cursor with a click ring. Ctrl+V key cap. Blue selection box. |
| Presenter | `head.png` 250 px wide, bottom left or right (x 110 or 720, y 1150). It hops sides between sections with a squash-and-stretch and bobs with the voice. |
| Props (SVG) | Fist with a blue foam mic (default), clipboard checklist, big hand holding a phone, thumbs up, finger pointing up. |
| Type | Outfit, Fraunces Bold Italic, Caveat (handwritten notes), JetBrains Mono (UI). |

## Motion rules

- **One visual beat every 1–3 s.** Every instruction is shown as the interface being used: click, type, drag the file into the folder, paste the prompt.
- **Entrances:** slide up with a slight `rotationX` tilt, pop with blur and a spring, side whip with `rotationY`.
- **Exits:** fast lift with blur (0.25 s). No hard cuts.
- **Proof as UI:** checkmarks filling, tool tiles installing, waveform delay gaps collapsing, subtitle pills popping in, a music track drawing in, the playhead running to "✓ exports/final.mp4".
- **Ending:**
  - Prompt papers fan up with a thumbs up.
  - The bio screenshot rises in a phone frame, the camera pushes in on the link (scale 1.12 × 1.28), and a blue selection box, a tap ripple and a "klik link di bio" chip appear.
  - The camera pulls back, a hand-drawn arrow points down with "atau caption bawah ni", and the presenter points up.
- **SFX:** `scripts/sfx.py` handles placement, aligning each sound's peak to its event plus 1 frame.
  - whoosh on moves, pop on items landing, click-soft on cursor clicks, typing under typed text
  - sparkle on reveals, chime when a step is finished, impact on the hook stamp
  - No music unless asked.

## Gotchas

- **Initial hidden state goes in CSS** (`opacity: 0`), not `tl.set(..., 0)`. Otherwise the first frame of each scene flashes.
- **Prop `show()` tweens need `immediateRender: false`.** Otherwise a later fromTo hides the mic from frame 0.
- **Typing text uses `UI.type(..., placeholder)`** so seeking backwards shows the placeholder, not an empty label.
- **Text swaps use two stacked spans with `tl.set` opacity**, not `tl.call`.
- **The talking bob moves the `img` inside `#h-head`.** Position moves go on `#h-wrap`, and squash goes on `#h-head`, so the three never fight.
- **The root timeline duration is `tl.set({}, {}, END)`**, and every scene needs `data-start` and `data-duration`.
