---
name: stickman-simple
description: "STICKMAN SIMPLE" - 9:16 explainer in HyperFrames with two hand-drawn sketch stickmen on white paper (one "Kawan" speaks the whole voiceover, the other only listens and reacts), doodle icons drawn on as the words are said, one scene per sentence, word-by-word bold captions with yellow keywords, product footage only at the very end. Use when the user asks for "stickman simple", a two-stickman whiteboard/paper skit, or a sketch explainer from a voiceover script.
---

# STICKMAN SIMPLE

Reference project: `vgc-mobile-vault/hf/` (branch `claude/epic-wright-c01hw2`). `scripts/build_example.py` is the full
generator it used: copy it, change the scene bodies (`S[...]`), names and timings. Run it from the project folder.

## Projek contoh
- `vgc-mobile-vault/hf/` (Acap & Kawan, 8 babak) dan `vgc-mobile-vault/hf2/` (kortisol + magnesium, 23 babak, 52.7 s).
  `scripts/build_example_kortisol.py` ialah versi terbaru: 23 babak, pembantu `duo/pointR/shrug/face/capsule/appear/xmark/tick/gauge/
  lolly/candy`, kapsyen dibahagi 3 fail, kapsyen klip produk naik ke atas (`.cg.top`) supaya tak tutup label botol.
- Bila skrip ada ayat berulang ("kortisol tinggi"), tunjuk bahagian tubuh yang berbeza setiap kali (perut, mata, kurang tidur, mulut mengidam).
- Jangan tanya soalan berulang: user dah beri skrip, suara dan footage, terus bina, semak, render dan hantar mp4 (draf contact sheet hanya jika diminta).
- Sebut ejaan ikut skrip user (glisinat, enam puluh) bukan ejaan Whisper.

- `vgc-mobile-vault/hf3/` (paha, rambut, perut, lengan berlemak + NHF, 25 babak, 62 s): `scripts/build_example_hf3.py`. Hook "macam ni" = 4 babak
  close-up berlemak dengan kamera zoom masuk (`ZOOM[sid]=(skala,x,y)`), kemudian bahagian tubuh/ikon ikut ayat. Lukis paha dengan badan, seluar
  pendek dan betis (paha sahaja nampak seperti punggung). Klip produk bermula bila jenama disebut, 11 s, kapsyen di atas; beberapa babak stickman
  selepasnya sebelum CTA (beg kuning).

- `vgc-mobile-vault/hf4/` (lima kesan magnesium, 16 babak + klip produk, 35.4 s): `scripts/build_example_hf4_transitions.py`. Tambah **transition**
  setiap babak (`TR[sid]` = iris, wipeL/R/Up/Down, slide, slideUp, punch, diag; babak sebelum dipanjangkan +0.3 s supaya nampak di bawah)
  dan **zoom in / zoom out** (`ZOOM[sid]=(skala mula, skala akhir, x, y)`, selang-seli). Babak berwatak: pusat zoom di lantai (y 1000) supaya
  kaki tak masuk kapsyen. Nombor kesan 1-5 dalam bulatan kuning, anak panah isyarat bergerak sepanjang saraf.

## Look
- 1080x1920, 30 fps, paper `#fbfbf8` with slight grain, ink `#23211f`, 8 px round lines.
- Wobble: SVG `feTurbulence` + `feDisplacementMap`, `seed` changed 12x/second with `tl.set` (line "boil"). Icons draw on with
  `pathLength=1` + `stroke-dashoffset`.
- Two stickmen: Kawan (blue shirt, cap) speaks and points; the listener (peach shirt, tuft hair; name from the user, e.g. Acap/Zul)
  only reacts (face presets normal/worry/shock/smirk, slump, sweat). Rig = hip at origin, limb groups rotate with `svgOrigin:"0 0"`.
- One scene per sentence, slow push-in 1 -> 1.07 per scene, no hard SFX-less cuts. Props per line (calendar, moon/clock,
  alarm/sun, laptop, belly + salad plate, gauge, eye + sweets, shrug).
- Product footage appears ONLY in the last scene (`data-media-start` = the part of the clip that shows the product).

## Captions (word by word)
- Words from faster-whisper medium (`language ms`, `word_timestamps`), groups of <=4 words, break at commas/gaps >= 0.3 s.
- Archivo Black 78 px, white fill, 14 px dark stroke, keywords yellow (user can name them), box left 150 / width 740 / top 1040,
  inside TikTok safe zone. Fix spellings by hand (whisper mishears Malay names) and keep the user's script words.
- Each group is `.clip` with an INNER div; tween opacity/visibility on the inner div only (tweening visibility on a `.clip` fails lint).
- Keep art above y~1000 or move it, otherwise captions cover the characters.

## Audio
- Use ONLY the supplied voiceover unchanged. Normalise to about -14 LUFS, true peak <= -1 dBTP (two-pass `loudnorm`, limiter).
- SFX below the voice (`scripts/mix_sfx.sh`): whoosh on each scene cut, ding for alarm/clock, thud for belly. Synthesise with
  ffmpeg lavfi (pink-noise whoosh, 65 Hz thud, 1318/1976 Hz ding). Measure the mix after rendering.
- If the user wants a brand/word cut from the voice: cut the span inside a silence gap, `acrossfade` 30 ms, then shift
  `words.json`, `VO_DUR` and the product clip `data-duration` by the cut length, rebuild, re-render. Keep the full files.
- The renderer can raise the loudness: after render, remux the verified mix with `ffmpeg -i video -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac`.

## Workflow (do all steps, in this order)
1. Phase 1 only if a reference video is given: analyse it (observed vs unverified), save to a file, do not copy its branding.
2. Transcribe the VO, map sentences to scenes, write scenes in the generator, `python3 build.py`.
3. `plugin-cli.mjs check --json` until no errors (HyperFrames only; say so honestly if it cannot run).
4. `snapshot --at ...` for every scene, READ the frames (rig pivots, overlaps, needle/prop positions, caption legibility).
5. Publish a contact sheet as an artifact link that opens on a phone and WAIT for approval before rendering.
6. After approval: mix audio, `render -f 30 -q looks`, remux audio, verify (1080x1920, duration, LUFS, peak), send the mp4.
7. Say clearly where the VO differs from the script (names, extra sections, brand) instead of silently changing words.

## Known pitfalls
- Moving a node with both `x/y` and a non-zero `svgOrigin` double-translates (needle vanished): use `svgOrigin:"0 0"` with x/y.
- Product brand in the voice can differ from the bottle: ask, then cut or rename consistently in captions AND audio.
- Do not commit rendered mp4 into git unless the user asks; commit the project folder only.
