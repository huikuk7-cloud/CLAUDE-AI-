# Reference analysis — https://vt.tiktok.com/ZSsHvTTow/

Status: **NOT ANALYSED. The video itself could not be accessed.** No editing DNA has been extracted.
Checked on 2026-12-01 from the Claude Code cloud session.

## What was checked

| Check | Result |
|---|---|
| Short link | Redirects (301) to video ID `7713156825889246465` |
| Video page (public HTML) | Loads (HTTP 200), but `playAddr` and `downloadAddr` are empty |
| Subtitles / transcript | `subtitleInfos: []`. None available |
| Access gate | Page contains login / captcha / verify prompts. Not bypassed, by policy |
| Downloader tools | `yt-dlp` / `gallery-dl` not installed. Not installed at this planning stage |

## Observed evidence (metadata only, NOT visual or audio evidence)

- Page caption (topic only, not to be copied): a supplement-effects video with health hashtags.
- Listed duration: 63 s.

Nothing about pacing, typography, motion, transitions, framing, colour, music or SFX can be stated.
The thumbnail and caption are not used as evidence of editing style.

## User's stated direction (from chat, not yet verified against the video)

- "Use the same video template."
- Replace the skull face ("muka tengkorak") with a somewhat different skeleton design.
- Add smooth zoom-in **and** zoom-out moves.

These will be checked against the real reference once it is supplied.

## Needed to continue

- Upload the reference video file (.mp4/.mov) into this session, **or**
- A direct link to a publicly readable video file (e.g. a Google Drive link set to "Anyone with the link").

## Production framework status (for the later handoff)

- Framework: **HyperFrames** (composition, animation, render). FFmpeg only for inspection, conversion and audio.
- Repo precedent: `aurabac-motion-ad/` declares `hyperframes ^0.10.2` (npm latest seen: 0.10.4) and uses
  `npx hyperframes check --safe-zone tiktok` / `npx hyperframes render`.
- In this session: **not installed and not tested** (no `node_modules`). `/usr/local/bin/hf` is the
  Hugging Face CLI, not HyperFrames.
- Install, verify the CLI and read the official HyperFrames docs at the start of production. Not done during planning.
