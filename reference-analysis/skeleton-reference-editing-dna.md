# Editing DNA — reference `skeleton_shilajit_v2.mp4` (uploaded file)

Source: uploaded file, 720×1280, 30 fps, 44.6 s, H.264 + AAC stereo.
Method: 1 fps contact sheets, full-res stills, frame-difference curve (per-frame mean abs diff at 72×128),
local Whisper transcript, loudness and gap-level measurements.
**Not checked:** exact font file, music track identity, exact easing curves.

Note: despite the filename, the reference narration is about **gym mirrors** (English), not shilajit.
Only its *editing behaviour* is reused. No content, lines, characters or branding are copied.

## Observed timeline

| Time (s) | What happens (observed) | Transition in |
|---|---|---|
| 0.0–3.0 | Translucent "glass-body" skeleton with red headband in front of gym mirror, reflections behind; slow push-in | — |
| 3.0–6.2 | Dark gym, ceiling light panels, symmetrical front framing; lighting dims to a moody silhouette | dissolve ~0.45 s |
| 6.2–10.0 | Flex pose; shoulder muscles shown as translucent pink overlay; mirror duplicates | dissolve ~0.45 s |
| 10.0–10.9 | Ghosted double exposure of body before the next look | dissolve ~0.7 s |
| 10.9–15.6 | Circulatory system glows orange-red inside body (line: "pump"); camera **orbits** from front to side | continuous camera move |
| 15.6–20.5 | Full-length mirror in locker room, wide shot, skeleton small in frame, very slow push | dissolve |
| 20.5–24.2 | Side view of skeleton beside its reflection | dissolve ~0.4 s |
| 24.2–30.3 | Over-shoulder / back view; **brain glows blue** (line: "boosts confidence"); near-static hold | dissolve ~0.4 s |
| 30.3–34.6 | Hands-on-hips, grinning, warm tones, medium shot | dissolve ~0.5 s |
| 34.6–39.9 | Front, plain room; **bones gradually glow gold** (line about "the good news") | quick dissolve |
| 39.9–43.1 | Bright white gym, skeleton **walks toward camera** | dissolve ~0.4 s |
| 43.1–44.6 | Walks through doorway under "EXIT" sign (ending) | dissolve ~0.7 s |

## Editing rules extracted (reusable)

1. **Pacing.** About 11 looks in 44 s (one per sentence, 3–6 s each). A new shot starts on each new sentence. Inside a shot the camera never stops (push, orbit or subject walk). Static holds appear only while a glow or overlay grows.
2. **Transitions.** Soft cross-dissolves of ~0.4–0.7 s, sometimes with a ghosted double exposure. No whip pans, no hard flashes.
3. **Captions.** One word at a time, uppercase, heavy **italic comic-style** display font, thick black outline.
   The fill colour rotates per word (cyan / green / yellow / white). Centred at ~60 % of frame height, over the torso. No pop-in bounce was visible at 1 fps.
4. **Explain by x-ray.** Every claim is visualised *inside the body*: muscles, blood vessels, brain, whole-skeleton glow, each in its own colour (pink, orange-red, blue, gold). One system lights up per idea.
5. **Character.** One recurring hero skeleton with an accessory (headband) and a translucent body shell. Expression is minimal in the reference (fixed grin). Mirrors and reflections double the character for depth.
6. **Arc.** Moody or neutral lighting early, warm and bright for the payoff, then the character walks out toward the camera at the end.
7. **Framing.** Mostly full-body vertical framing with the head near the top third. Medium shots are used for attitude beats.
8. **Audio.** One narrator (≈ -15 LUFS integrated). Pauses between sentences sit at -17 to -25 dB, with energy mostly below 150 Hz, which suggests a low music or ambience bed under the voice. It is quiet in places (-39 dB). The bed's genre and track were not identified.

## What cannot be matched 1:1

The reference looks like photoreal AI-generated 3D. A HyperFrames + Three.js build can give **real 3D**
(geometry, glass/physical material, lighting, camera orbit), but stylised rather than photoreal.

---

# Proposed plan — shilajit gummies script (PROPOSAL, not built)

Framework: **HyperFrames** composition and render. Hero skeleton in **Three.js through the HyperFrames
adapter** (stylised 3D: bone primitives, translucent shell, toon/physical shading, camera moves).
Captions, overlays, counters and backgrounds are HTML/SVG/Canvas layers inside HyperFrames.
FFmpeg is used only for audio processing and inspection.
Status: HyperFrames is not installed or tested in this session. The Three.js adapter must be verified before
committing to true 3D. If it is unavailable, explain the limitation and get approval before falling back to 2.5D.

**Character:** skeleton wearing a **songkok**, with **eyebrows** and expressive eye sockets and jaw
(tired → curious → focused → proud → cheeky). Starts with a dull grey-beige bone tone and slumped posture.
After shilajit the bones warm to ivory/gold, posture straightens and the eyebrows lift.

**Look:** daytime, bright, saturated. Settings for **adult** audiences (see open question):
football field (padang bola), office/workplace, gym/park, mamak stall.

| Script beat | Visual idea (x-ray rule: one system per claim) |
|---|---|
| Hook: what happens after two weeks | Football field, skeleton slumped on bench, eyebrows down; slow push-in |
| Day 1: energy, minerals | Gummy dissolves into glowing mineral particles flowing through the bones; posture lifts |
| Not easily tired | Jogging along the field line, tiny energy bar fills |
| Day 3: focus, memory | Office desk; skull lights up blue; eyebrows sharpen; papers fly into a neat pile |
| Dopamine and oxygen to the brain | Close-up of skull: small sparks plus blue oxygen stream (labelled generically) |
| Week 1: muscle repair | Gym/park; muscle layer (pink) rebuilds piece by piece over the arms |
| Muscle mass, recovery | Flex pose; mirror duplicate, as in the reference |
| Two weeks: stamina, fulvic acid | Gold glow travels through whole skeleton; day counter "HARI 14" |
| Brain fog reduced | Grey fog around skull clears to blue sky |
| Muscles more defined | Hands-on-hips proud pose, wide grin, eyebrows up |
| Product: gummies, 2 a day, tasty | Generic gummy jar (no copied branding); skeleton chews; two gummies pop in |
| Not like earthy resin | Resin lump with stink lines vs gummy; skeleton makes a face |
| Payday, sold out, price | Calendar "GAJI", stock bar dropping |
| Yellow basket | Skeleton points down-left at a yellow bag, then walks toward camera (reference ending rule) |

Transitions: 0.4–0.7 s dissolves, one look per sentence, captions per reference rule 3.
Production gate: render stills of every scene plus a contact sheet and share phone-openable links. No MP4 until the frames are approved.

## Open items before production

1. **Audio mismatch.** The uploaded Sarah MP3 (46.4 s) is an *aquarium filter* ad, not this script. The correct narration is needed.
2. **Audience and claims.** The script opens with "under 20" and makes medical-sounding claims (muscle-cell repair, dopamine, oxygen to brain, muscle mass, brain fog). Supplement ads aimed at minors and unapproved health claims may breach TikTok ad policy and Malaysian advertising rules. Plan above avoids school settings and uses adult characters until the user decides.
