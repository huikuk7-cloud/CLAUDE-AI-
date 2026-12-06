#!/usr/bin/env bash
# usage: mix_sfx.sh vo.wav out.wav   (edit the adelay times: ms = scene cut time - 0.1 s)
# needs sfx/whoosh.wav thud.wav ding.wav (synthesised with ffmpeg lavfi, see SKILL.md)
set -e; S=${SFX_DIR:-sfx}
ffmpeg -y -v error -i "$1" -i $S/whoosh.wav -i $S/thud.wav -i $S/ding.wav -filter_complex "
[1:a]volume=0.35,asplit=2[w1][w2];[w1]adelay=3000|3000[a1];[w2]adelay=5750|5750[a2];
[2:a]volume=0.5[t];[t]adelay=12000|12000[b1];
[3:a]volume=0.4[d];[d]adelay=6000|6000[c1];
[0:a]aformat=sample_rates=48000:channel_layouts=mono[v];
[v][a1][a2][b1][c1]amix=inputs=5:normalize=0:duration=first,alimiter=limit=0.85:level=disabled[m]" -map "[m]" -ar 48000 "$2"
ffmpeg -hide_banner -nostats -i "$2" -af loudnorm=I=-14:print_format=summary -f null - 2>&1 | grep -E "Input (Integrated|True)"
