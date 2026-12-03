---
name: promote-video-ai
description: "PROMOTE VIDEO AI" — make a 9:16 promo/explainer reel (TikTok, Reels, Shorts) that sells an AI tool or skill, in a warm-cream "floating cards + kinetic captions" style built in HyperFrames. One visual idea per sentence, no hard cuts, word-by-word captions with orange keyword chips, UI-as-proof (terminal, code, counters, editor timeline), bright 2D canvas example clips. Use when the user asks for a "promote video AI" / "promote video ai skill" video, a reel promoting Claude or another AI tool, or a video "in the style of the Claude reel".
---

# PROMOTE VIDEO AI

A recipe for 30–60 s vertical promo reels driven by a voiceover the user supplies (or approves).
The look and editing behaviour come from a reference reel the user analysed
(`reference-analysis/ZSsbUW4ak/editing-dna.md`). Reuse the **behaviour only**: never copy its script,
numbers, mascot, logos or thumbnails. The first full build is `claude-reel-ms/` (worked example).

## 0. Workflow (follow in order)

1. **Framework:** HyperFrames. Read its official skill first (`hyperframes`, `hyperframes-cli`,
   `media-use`), verify the CLI with the launcher `--version`, and run commands through that launcher.
   Do not swap in another framework or a browser recorder; ask first if HyperFrames cannot run.
2. **Inputs:** the user's voiceover file + script text. If the script has claims about the user
   (views, followers, sales) that aren't theirs, say so and offer to cut them; cut audio at silences
   with a 20 ms fade and check the join by transcribing it again.
3. **Word timings:** `python3 -I scripts/align.py <vo.wav> <script.txt> assets/transcript.json`
   (faster-whisper `small`, Malay `ms`; aligns the *script text* to Whisper timings, so captions are
   spelled right even when Whisper mishears).
4. **Plan:** one scene per sentence or half-sentence (2–4 s, max ~8 s for a demo hold). Write the plan
   as a table: time, VO line, visual, transition in.
5. **Build:** `init <dir> --resolution portrait --example blank --skip-skills --skip-transcribe`, then
   `index.html` (paper background, scene hosts, captions host, audio) + `compositions/sN.html`
   + `assets/lib/reel.js` (copy from this skill) + `node scripts/build-captions.mjs`.
6. **Check:** `check` until 0 errors; weigh warnings (pale "pre-ink" hook text may stay low-contrast).
7. **Approval:** snapshot one still per scene + contact sheet, publish them as a phone-viewable
   artifact page, and **wait for approval before rendering MP4**.
8. **Audio + render:** normalise VO, place SFX, render `-q delivery`, verify with ffprobe + ebur128,
   send the MP4 with SendUserFile and commit it.

## 1. Format

| Property | Value |
|---|---|
| Canvas | 1080×1920, 30 fps |
| Length | VO length + ~1.3 s held final frame |
| Safe area | words inside x 170–850, y 288–1248 (TikTok rail on the right) |
| Frame 0 | never empty: hook headline already on screen in pale ink (it is the thumbnail) |

## 2. Look

- **Ground:** cream `#f7efe5` with two soft peach radial glows + faint dot grid (34 px). Never changes.
- **Ink** `#1f1a17`, **accent** orange `#f2662b` (deeper `#d94f17` for small orange text on cream),
  dark UI `#1d1b22`, teal `#18b5a4` only for "0 / free" numbers.
- **Cards:** white, radius 34 px, soft warm shadow; content cards ~740 px wide, centred, upper half.
- **Type** (ship the woff2 files in `assets/fonts/` with `@font-face`):
  - Outfit 800–900: headlines (84 px), captions (66 px), UI labels.
  - Fraunces Bold Italic, orange: the one emotional keyword ("animasi", "tanpa had", "semua boleh").
  - Caveat Bold: handwritten notes with arrows ("satu idea ↓", "atau dekat caption bawah ni ↓").
  - JetBrains Mono: chips, terminal, code (`reel: 99`, `</> kod`, `skill.md · sama · setiap kali`).
  - Nothing a viewer must read under 28 px.
- **Example clips** are original 2D canvas drawings in bright colours (`reel.js` → `REEL.MINIS`):
  `koi` (pond, fish, ripples, lotus), `bedtime` (moonlit hill, house, stars, Zzz), `cartoon` (bouncing
  blob friends, sun, meadow), `filmWarm` / `filmRain` (same character, two moods), `space` (rocket).
  Put `<canvas data-mini="koi" width=W height=H>` in a card and call `REEL.minis(tl, rootEl, sceneDur)`.

## 3. Motion (the editing DNA)

1. **One visual idea per sentence**, and inside it something keeps building: typing, count-up,
   cards popping, code streaming. No dead frames, no idle floating loops.
2. **No hard cuts.** Every scene change is a 0.2–0.7 s move with a cause:
   terminal whips in with a `rotationY` tilt · a preview card flies forward and becomes the next card ·
   card shrinks into a fan · fan's centre card grows into the next scene · vertical stack swap
   (old card rises, shrinks to 0.6 and dims behind; new card rises from below) · cards collapse into an
   icon · **zoom through the icon, then zoom out of the editor** (the "this reel was made by AI" turn) ·
   blur swap.
3. **Arrive slow, leave fast:** arrivals `expo.out` / `back.out(1.5–2.5)`; exits `power3.in`, ~40%
   shorter. Use `fromTo` always; `immediateRender:false` on a second tween of the same property.
4. **Kinetic typography:**
   - Hook: headline present on frame 0 in `#e3d3c5`; each word inks to ink colour exactly when spoken,
     with a tiny 1.14 punch; keyword flips in (`rotationX -90 → 0`); the big keyword blurs in from
     scale 1.5 and gets an underline drawn (`scaleX 0 → 1`).
   - Slot-machine word: a column of options rolls (`y`, `power2.inOut`, ~1.1 s) and lands on the payoff.
   - CTA pill: letters drop in one by one (`y 40, rotation 12 → 0`, stagger 0.035), one bounce on the
     key word, then hold still.
5. **Captions** (`build-captions.mjs`): one caption group visible at a time, 1–3 words, max ~17
   characters, break at punctuation or a 150 ms pause; each word pops in at its spoken time (rise 34 px,
   blur 8 → 0, scale 0.6 → 1, `back.out(2.6)`); keywords (edit the `KEY` set) get an orange chip that
   wipes in from the left with white text; group exits with a 0.12 s blur-up and a hard `visibility`
   kill. Placed at `top: 1120px` in a 680 px box centred at x 510.
6. **UI as proof:** show the claim as interface: terminal + typed prompt, code layer wiping over the
   picture, "kredit video digunakan 0" bar, editor with real VO waveform, playhead and tracks
   (teks / animasi / bunyi / suara) that light up as each is named, subscription card (∞ / 0 / komputer kau).

## 4. Sound

- **Voice is the clock.** Normalise the VO two-pass `loudnorm I=-14 TP=-1.5 linear=true`, 48 kHz.
  A mono VO at −14 measures about −11 LUFS once the render makes it stereo: loud for TikTok, peaks
  safe. Say in the delivery note the levels were measured, not heard.
- **SFX** (bundled Pixabay files from `media-use/audio/assets/sfx`, free, no credit needed): whoosh on
  every scene change (alternate `whoosh` / `whoosh-short`, vol ~0.32), pop on chips/numbers landing
  (vol ~0.38), `typing` under the typed prompt, literal pop/whoosh/ping when the VO says "bunyi".
  Start each clip at `event − peakOffset + 1 frame`; put overlapping clips on different lanes.
- **No music bed** by default (the reference had none). Add one only if the user asks, and ask for the
  source (generate locally, Gemini Lyria with their key, Openverse with credit, or their own track).

## 5. Delivery

- `render -o renders/<name>.mp4 -q delivery` (~2.5 min for 45 s on CPU). Verify: 1080×1920, 30 fps,
  audio present, loudness, one full-res crop for sharpness.
- Tell the user how to post without losing quality: download straight to the phone from the Claude
  app; via Telegram only as **File/Document** (sending as Video compresses it); turn on TikTok's
  high-quality upload; upload on WiFi. Offer a ~10 Mbps re-render if they want a thicker source.

## 6. Checklist

- [ ] HyperFrames verified; check passes with 0 errors.
- [ ] Frame 0 shows the hook; every scene has an entrance, a development and a clean exit.
- [ ] No hard cuts; 3–5 kinds of transition, each caused by something on screen.
- [ ] Captions word-by-word, keywords on orange chips, inside the safe area, never over a card.
- [ ] Only the user's own claims; nothing copied from the reference (script, numbers, mascot, logos).
- [ ] Stills + contact sheet approved before the MP4.
- [ ] VO normalised, SFX placed, levels measured; MP4 sent and committed.
