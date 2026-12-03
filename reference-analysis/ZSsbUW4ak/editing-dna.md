# Editing DNA — reference https://vt.tiktok.com/ZSsbUW4ak/

Checked 2026-12-03 from the Claude Code cloud session. Public post, downloaded with yt-dlp (no login).

Source: 720×1280, 30 fps, 49.6 s, HEVC + AAC stereo 44.1 kHz. Integrated loudness −14.2 LUFS.
Post caption credits the original creator (guipaulinooo); the topic is "Claude skill makes animated reels in code".

## Method (what was actually examined)

- 1 fps contact sheet (`contact-sheet-1fps.png`), 10 fps strips around every big change (`transitions-10fps.png`), three full-frame stills (`typography-detail.png`).
- Frame-difference curve at 72×128 grey, per frame.
- Local Whisper (small, English) transcript with word timings (`transcript-words.json`).
- Audio RMS and spectral centroid in the gaps between sentences.

**Not verified:** exact fonts, exact easing curves, what each SFX is (only inferred from level and brightness in the gaps, not identified by listening), music track identity.

## Observed timeline

| Time (s) | Narration (Whisper) | What happens on screen | Change in |
|---|---|---|---|
| 0.0–4.0 | Hook question | Small label "● DID YOU KNOW" → headline builds word by word, keyword in orange italic serif. Below: `.skill` file → connector line → app icon → `reels: 0` counter climbs (63 by ~3 s) while a fan of thumbnail cards springs out | Builds in place |
| 4.0–5.5 | "Let me show you how it works" | Whole hook layout fades/lifts out; a dark terminal window slides in from the right with slight 3D tilt, settles flat | ~0.3 s slide + fade |
| 6.1–10.0 | Idea → writes reel in code | Prompt types into the terminal character by character; small handwritten note "one idea ↓" with arrow; code lines stream in; a phone-preview card ("Fresh coffee") pops in at the side | Builds in place |
| 10.1–12.2 | "Not a video AI, code." | Terminal blurs out; koi-pond card scales/fades in. Tag "video AI" appears struck through, then card flips to a code view with `</> code` tag | ~0.3 s blur-scale |
| 12.7–14.6 | No credits to burn | `</> code` tag + koi card; a "video credits used" bar slides in under it, counter stays 0, small flame icon on "burn" | Slide up |
| 15.1–19.0 | Any style / bedtime / kids | Fan of 5 style cards; then stacked pairs of cards (lighthouse night, jellyfish) swap with a vertical slide; caption keyword in orange chip | ~0.3 s slide/swap |
| 19.9–22.2 | Koi pond really moves | Large koi card; water ripples and fish swim (the clip itself animates) | Scale-in |
| 22.6–24.7 | Short film real story | Card swap: illustrated character scene, a second card (same character, darker mood) stacks below | Fast swap ~0.1 s |
| 25.2–26.8 | Same skill every time | Both cards collapse into the app icon; small chip "same .skill · every time" | Collapse to centre |
| 27.4–30.0 | "This reel… Claude made it" | Icon frame zooms OUT into a full editor screenshot (timeline + preview) — biggest visual change in the video (frame diff peak at 27.7 s); "made by Claude" pill | ~0.4 s zoom-out reveal |
| 30.4–33.3 | Every word / animation / SFX | Editor stays; playhead moves; floating word chips ("Every", "word") then thumbnail cards then `♪ pop`, `♪ whoosh`, `♪ ding` labels pop over the timeline, one per spoken item; small chip "render local · 0 video credits" | Pops in place |
| 33.8–40.0 | Two weeks / 60 / views / followers | Editor fades; big number pill counts up `0 reels` → `60 reels` → `1,028,711 views` → `11,237 followers`, italic serif unit, sub-label "in 2 weeks"; 2×4 grid of post thumbnails with view counts under it | Fade, then counter rolls |
| 40.4–42.1 | Just a subscription | Card: logo + "subscription" tag; rows `reels ∞`, `video credits 0`, `renders on your computer` | Scale/fade-in card |
| 42.6–47.5 | Comment CTA | White card "Comment" + orange pill "UNLIMITED" typing in; handwritten-style line below; row of small mascot sprites marches in at bottom | Pop + type-on |
| 47.5–49.6 | (silence) | Holds on CTA | — |

## Editing rules (reusable)

1. **Pacing — one visual idea per sentence, ~2–4 s each.** 21 sentences in 47.5 s of speech. A new layout starts on each sentence; inside a sentence elements keep building (typing, counters, cards popping). No dead frames.
2. **No hard cuts.** Frame difference never spikes for a single frame. Every change is a short animated move (0.1–0.4 s): slide, blur-scale, stack swap, collapse to icon, or zoom-out reveal. The one big zoom-out (27.7 s) marks the turn "this reel was made by it".
3. **Captions — word by word, sitting low-centre (~66 % height).** Black heavy sans for normal words; **keywords sit on an orange rounded chip with white text** (works, one idea, video AI, code, burn, style, kids, koi pond, short film, real story, Claude…). Words appear as spoken; the line accumulates 1–4 words then clears.
4. **Headline typography mix.** Bold geometric sans for the statement + **orange italic serif for the emotional keyword** (unlimited, animated, reels, views, followers). Small spaced-caps kicker above ("● DID YOU KNOW"). Mono font for UI chips (`reels: 0`, `same .skill · every time`).
5. **One floating card on a soft background.** Constant warm cream/peach gradient with a faint dot grid; content lives on rounded white or dark cards with soft drop shadows, centred in the upper half. Background never changes — continuity comes from it.
6. **Show proof as UI.** Ideas are visualised as interface objects: terminal typing, code view, counters, progress bar, timeline, stats grid, pricing card. Numbers always animate (count-up) instead of appearing.
7. **Tiny mascot as a recurring signature.** A small pixel-style orange mascot sits at a card corner in almost every shot, and a row of them closes the video.
8. **Handwritten annotations** ("one idea ↓", CTA sub-line) add a human touch over the clean UI.
9. **Audio.** One narrator, loud and close (speech ≈ −17 dBFS RMS, −14 LUFS overall). Gaps between sentences range from −20 to −51 dB and some are near-silent, so **there is no steady music bed** (or it is very low). Short bright bursts (centroid ~4–5.6 kHz) in several gaps line up with transitions → likely whoosh/pop SFX on moves (inferred, not identified). The video itself labels `pop / whoosh / ding`.
10. **Attention control.** Exactly one focal card per moment; the caption chip repeats the key word; counters and typing give the eye something moving while the narrator talks; CTA ends on a large high-contrast orange pill.

## For later HyperFrames production (proposal, not observed)

- 2D is the fit: HTML/CSS cards, SVG icons, GSAP timelines for slide/blur-scale/stack/collapse moves, count-up numbers, typing effects; word-level captions driven by the VO transcript.
- Optional light 3D: only the terminal entrance tilt; it can stay a CSS perspective move (not true 3D).
- Inner "example clips" (koi pond, lighthouse, jellyfish, character scenes) are separate animations played inside cards: they must be our own new pieces.
- Do not copy: the script, numbers, mascot design, logo usage, or post thumbnails. Reuse only the behaviour above.
