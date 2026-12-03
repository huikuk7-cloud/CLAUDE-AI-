---
name: video-toolkit
description: Free helper tools for top-quality video work - stock video/photos (Pexels, Pixabay), voiceover (Edge TTS, Malay voices), word-level captions (faster-whisper), background removal (rembg), 4x upscaling (Real-ESRGAN), CC0 HDRIs/textures/models (Poly Haven), 3D models (Sketchfab), SFX (Freesound). Use automatically, without being asked, whenever a video, animation or render job needs voiceover, captions/timings, cut-outs, sharper assets, 3D assets, lighting or sound effects - alongside HyperFrames, Remotion and Blender.
---

# Video toolkit

Free tools wired into this Claude account. Pick them yourself when a job needs them; the user asked not to be asked.
Scripts live in `.claude/skills/video-toolkit/scripts/`. Run them with `python3 <script> --help`.

| Need | Script | Notes |
|---|---|---|
| Voiceover | `tts.py "text" vo.mp3 --voice ms-MY-YasminNeural` | Malay: `ms-MY-YasminNeural` (F), `ms-MY-OsmanNeural` (M). `--rate +10%` to speed up. `--list` for all voices. Writes `.srt` too. |
| Word-by-word captions | `transcribe.py vo.mp3 words.json --lang ms` | faster-whisper on CPU; `--model small` default, `medium` for more accuracy (slower). Output feeds the caption builders in the style skills. |
| Cut-out / sticker | `rmbg.py in.jpg out.png` | `--model birefnet-portrait` for faces/people, `isnet-general-use` for products. |
| Sharper / bigger image | `upscale.py in.png out.png` | Real-ESRGAN 4x. `--model anime` for cartoon art. CPU: fine for stills, slow for whole videos. |
| HDRI / texture / CC0 model | `polyhaven.py search hdris sunset` then `polyhaven.py get <id> --res 2k` | No key. CC0, safe for ads. Use HDRIs for Blender lighting. |
| Ready-made 3D model | `sketchfab.py search "keyword" --commercial` then `sketchfab.py get <uid>` | Token injected by proxy. Check licence: ads → CC Attribution/CC0, credit the author; avoid NonCommercial. Import GLB in Blender (`bpy.ops.import_scene.gltf`). |
| Sound effects | Freesound API `https://freesound.org/apiv2/search/text/?query=whoosh&fields=id,name,license,previews` | Token injected by proxy (if the user saved one). Prefer CC0/CC-BY; credit CC-BY. Use `previews.preview-hq-mp3`. |
| Stock video / photos (free, commercial OK) | `stock.py pexels-video "ocean" --get 2` / `pixabay-video`, `pexels-photo`, `pixabay-photo` | Default portrait (9:16). Pexels key: `PEXELS_API_KEY` or proxy-injected for api.pexels.com. Pixabay key: `PIXABAY_API_KEY` env var. If neither is set, say the user hasn't added it yet. As of 2026-12-03 Pexels has paused new API keys, so prefer Pixabay. |
| Lottie animations | built into HyperFrames | see the `hyperframes` skill, `references/runtimes.md`. |

## Which main tool
- **HyperFrames**: HTML/GSAP motion ads, reels, kinetic captions, UI mock-ups.
- **Remotion**: React, template or data-driven video, batch renders (`remotion-studio/`).
- **Blender** (`import bpy`, Cycles): only when the job really needs 3D. Render to PNG/MP4, then edit in HyperFrames or Remotion.
- The user's style skills (stickman-close-up, promote-video-ai, style-cut-muka-sendiri) decide the look.

## Not available
- Google image models (Nano Banana) via Gemini API are connected but need billing on the user's Google project (free-tier limit is 0).
- Local Stable Diffusion/FLUX: no GPU here, too slow.

## Install (if a fresh container lacks them)
`pip install bpy faster-whisper edge-tts "rembg[cpu]" spandrel "av<16"` and `pip install torch --index-url https://download.pytorch.org/whl/cpu`.
In the cloud container, edge-tts needs the proxy CA; `tts.py` loads it automatically.
