---
name: stickman-close-up
description: "STICKMAN CLOSE UP" — make short vertical (9:16) story-narration animations in a 2.5D cartoon-stickman style - big round-headed stick characters in a low-poly 3D village set, constant slow camera push-ins, frequent extreme facial close-ups, word-by-word bold captions with highlighted keywords, and infographic cutaways (depth meters, cross-sections). Use when the user asks for a "stickman close up" video/animation, a TikTok/Reels-style animated story, or a video "in the stickman skill style".
---

# STICKMAN CLOSE UP

A recipe for 60–100 s vertical story videos (folk tale, mystery, "kisah" / true-story narration) told
by a voice-over, illustrated with cartoon stick characters whose **faces carry the emotion**. The look
was derived from a reference clip; reproduce the *style and technique*, never its characters, names,
watermarks or studio branding. Always invent original characters and stories.

## 1. Format

| Property | Value |
|---|---|
| Aspect | 9:16 vertical, render 1080×1920 (reference was 464×848) |
| Frame rate | 30 fps |
| Length | 60–100 s; ~25–35 shots |
| Average shot | 2–4 s (hard cut every sentence or half-sentence) |
| Audio | One narrator voice-over driving everything + low ambient bed (wind, birds, crickets, drips) + small SFX on beats |
| Ending | 1 s fade/cut to black, then optional end card |

## 2. Visual style

**Hybrid 2.5D:** flat, thick-outlined 2D characters standing inside a soft-shaded, low-poly 3D-ish set
(simple geometry, gentle gradients, long soft shadows, slight depth-of-field blur on background).

### Characters (the core of the style)
- **Head:** very large circle (≈ 40–45 % of body height), flat skin fill, **thick dark outline**
  (stroke ≈ 3–4 % of head diameter, colour `#211423`, never pure black).
- **Hair:** solid near-black cap/bowl shape (`#1d1613`) covering top third of head, straight fringe.
  Elders: bald/white-haired with round glasses; workers may wear a conical straw hat (caping).
- **Body:** rounded-rectangle/bean torso in a solid shirt colour with 3–4 small white button dots and
  a small V-collar line. Same thick outline.
- **Limbs:** thin single strokes (stick arms/legs), small circle hands, short flat oval feet.
- **Face = minimal glyphs**, drawn as strokes on the flat skin. Emotion library:

| Emotion | Eyes | Mouth | Extras |
|---|---|---|---|
| Laughing | `> <` chevrons | wide open D-shape, pink tongue | head bob |
| Happy | `^ ^` arcs | upturned arc | — |
| Neutral | two small vertical ovals | short line | — |
| Smug/annoyed | half-lidded flat lines over dots | small downturned arc | one brow raised |
| Grumpy elder | heavy straight brows | flat line under white moustache | — |
| Nervous | dots | **zig-zag wavy line** `~~~` | sweat drop on head, tremble |
| Dizzy/fainting | **spirals** @ @ | wavy line | slow sway, darkening |
| Shocked/shouting | squinted lines | big open oval (dark red inside) | camera punch-in |
| Dead (object/animal) | `x x` | — | — |

- **Palette** (sampled): skin `#da9d69` (lit) / `#995326` (dark scene), shirt blue `#2e62a4`,
  elder shirt olive-brown `#7a6a3a`, outline `#211423`, hair `#1d1613`.

### Environment
- Rural village: white-plaster houses with **orange-red tiled roofs**, wooden posts, banana/palm
  plants made of flat blocky leaves, a stone well (or other story-central prop), buckets, ladders.
- Sky pale blue `#9ec9ea` with soft white clouds and distant hills.
- Ground warm dirt `#a8774a` with speckle texture. Long diagonal shadows (late-afternoon sun).
- **Lighting moods** change with story tension:
  - Daytime calm → bright, neutral.
  - Evening/foreboding → warm orange/pink grade, vignetting.
  - Danger/inside the pit → dark brown/amber, one warm light source (candle, lantern), heavy vignette.
  - Climax → near-black, cool desaturated blue, then cut to black.

## 3. Camera language (the "close up" part)

1. **Never static.** Every shot has a slow move: push-in (scale 1.00 → 1.08–1.15 over the shot) is
   the default; occasional slow pull-out or lateral drift. Ease in-out.
2. **Shot rhythm cycle:** wide establishing → medium character → **extreme close-up on face**
   (face fills 70–100 % of frame width, often cropped at forehead/chin) → insert/prop → back to medium.
3. **Extreme close-ups** land on emotional words (laugh, fear, realisation, shout). Combine with a
   quick punch-in (scale +10 % in 4–6 frames) on shocks.
4. **Top-down/POV shots** looking into a hole/well/ladder; tracking down with a descending object.
5. **Insert shots** of the key prop (candle in bucket, tool, letter) with soft glow.
6. **Cutaway infographics:** flat cross-section diagram (layered soil strata, rising water/gas level,
   labelled "CO2"), or a running depth/number counter (`2 m … 4 m … 7 m`) in bold yellow that updates
   as the object descends.

## 4. Captions (always on)

- **One word at a time**, synced to the voice-over, centred at ~62–65 % of frame height (lower-middle,
  over the character's chest).
- Font: heavy rounded sans (Poppins ExtraBold / Montserrat Black / Nunito Black), ≈ 6 % of frame width.
- White fill, thin dark outline + soft drop shadow so it reads on any background.
- **Keywords highlighted in yellow** `#f5c518`: character names, key objects, numbers, the twist word.
- Small pop on appear: scale 0.85 → 1.0 in 3 frames. No fade-out — next word replaces it.
- Numbers/labels inside infographics use the same font, yellow, larger, placed at the right edge.

## 5. Story / pacing structure

1. **Hook (0–5 s):** wide establishing of the setting + ominous line.
2. **Introduce characters (5–25 s):** each gets a medium shot then a close-up showing their
   personality emotion (e.g. cocky young one laughing, wise elder grumpy).
3. **Warning / setup (25–40 s):** elder demonstrates or warns; insert of the key prop; young one
   dismisses it (smug face).
4. **Rising danger (40–60 s):** descent / journey, lighting darkens, nervous → dizzy close-ups,
   POV shots, sound thins out.
5. **Explanation cutaway (60–72 s):** infographic explaining the science/reason.
6. **Resolution (72–90 s):** rescue/consequence; elder's lesson in close-up; callback to the prop
   (the measuring device "proves" the point with the counter).
7. **Sting (last 3–5 s):** final shouted line on an extreme close-up → hard cut to black.

## 6. Production recipe (code-based, reproducible)

Build it as an HTML page where every shot is a function of time, then render frames headlessly.

```
project/
  index.html         # 1080x1920 stage, loads scenes.js
  scenes.js          # shot list: [{start, dur, draw(t), camera:{from,to}}]
  captions.json      # [{word, t, highlight}]
  render.js          # Playwright: step time per frame, screenshot to frames/%05d.png
  audio/vo.mp3       # narration (optional: TTS)
```

1. **Characters as SVG/Canvas components** — `drawStickman(ctx, {x, y, scale, shirt, hair, emotion,
   pose})`, so emotions swap by name from the table in §2.
2. **Sets** — parallax layers (sky, hills, houses, midground props, ground) drawn with gradients and
   soft shadows; blur the far layers 2–4 px to fake depth of field.
3. **Camera** — wrap each shot in `ctx.translate/scale` interpolated with easeInOutSine.
4. **Captions** — draw last, from `captions.json`; highlight words in yellow.
5. **Deterministic time** — no `requestAnimationFrame` during render: expose `window.renderAt(t)`
   and call it from Playwright for `t = frame/30`.
6. **Render:**
   ```bash
   node render.js            # writes frames/00000.png ...
   ffmpeg -framerate 30 -i frames/%05d.png -i audio/vo.mp3 -c:v libx264 -pix_fmt yuv420p -crf 18 -shortest out.mp4
   ```
7. **Grade per act** with a full-frame overlay (multiply orange for evening, dark vignette for danger).

## 7. Checklist before delivering

- [ ] 9:16, 30 fps, every shot has camera motion.
- [ ] At least one extreme face close-up every ~10 s, matching the narration's emotion.
- [ ] Word-by-word captions, names/numbers in yellow, readable on every background.
- [ ] Lighting darkens as tension rises; at least one infographic/counter cutaway.
- [ ] Original characters, names, story — no copied watermark, logo or studio name.
- [ ] Ends on a punchy close-up + cut to black.
