# Editing DNA: reference https://vt.tiktok.com/ZSsbqFbNj/

What was examined: the actual MP4 (58.1 s, 1080×1920, 30 fps, AAC stereo 44.1 kHz), downloaded with yt-dlp.

How it was examined:
- A 1 fps contact sheet of the full video (`contact-sheet-1fps.png`).
- Two 10 fps strips of transitions: 0–6 s and 31–35 s (`transitions-*.png`).
- Six full frames (`key-frames.png`).
- A Whisper transcript, used for timing only.
- Integrated loudness measured with ebur128: −14.1 LUFS.

Not examined:
- Every transition at 10 fps. Only the two strips above were sampled.
- Whether there is any music or SFX layer under the voice. This was not separated or listened to, so it is unverified.

Only editing behaviour is recorded here. The creator's face, lines, offer and branding are not to be reused.

## Observed structure

| Time | What happens | Reusable rule |
|---|---|---|
| 0–2.3 | Calendar card ticks day by day ("post every day"). An editor timeline slides up under it, and a red stamp slams over it ("too lazy to edit"). | Hook = goal on screen, then the pain stamped over it, all inside 2.5 s. |
| 2.4–5.8 | Background turns to a warm orange glow. An app icon blurs into focus on the tool's name. Step dots 1–5 deal in, then zoom up into the next scene. | Name the tool with its icon. Promise a numbered method. The numbers become the navigation. |
| 6–32 | Steps 1–3 run as UI mock-ups on dark navy: download page, app tabs, file explorer, chat window, prompt card, tool tiles. A step tracker sits under the caption: green ticks for done steps, a blue pill for the current step with its label, grey for the rest. | Every instruction is shown as the interface you would actually click. A persistent tracker tells the viewer where they are. |
| 32.7–41 | Circular wipe to a light paper background for "teach the style". The presenter holds a clipboard checklist, with colour swatches and an "Aa" card around it. Phone thumbnails drop in, and a highlighted line reads "inspiration, not a copy". | Switch the world (dark to light) for the creative step, so the middle of the video gets a visual reset. |
| 41–50 | Back to dark. Footage goes into a folder, a prompt card appears, then an editor timeline: waveform gaps are cut, subtitle chips pop in, a music track is added. | Show the result as an editor timeline that edits itself. |
| 50–53 | A large cartoon hand holds a phone, next to a chat reply. | Feedback loop shown as a phone in hand plus a chat bubble. |
| 53–58 | Prompt 1/2/3 papers fan out, a "free" stamp lands, and a comment CTA is shown with the presenter giving a thumbs up. The video loops back to the calendar card. | The CTA is a physical object (the papers). The ending matches the first frame so the video loops. |

## Style rules

1. **Presenter as a sticker, not a talking head.**
   - A cut-out head with a thick white outline and drop shadow.
   - Always in the lower third, left or right, and it hops sides between sections.
   - The props change with the content: mic (default), clipboard, phone, thumbs up, megaphone.
   - The head bobs while speaking.
2. **Captions at the top, small and calm.**
   - White sans text around y 15%. A line builds word by word and is replaced when it fills.
   - Keywords get a blue "text selection" box with corner handles.
   - Some words are set in serif italic in a pale peach colour.
3. **UI mock-ups carry the story.**
   - Dark rounded windows with traffic-light dots, a cursor that moves and clicks, typing, selection frames, Ctrl+V paste.
4. **Step tracker.**
   - A persistent 1–5 row. The current step expands into a blue labelled pill; done steps turn into green ticks.
5. **Transitions.**
   - Blur in and out, cards sliding up with a slight tilt, zoom into an icon or folder.
   - One circular wipe to the paper background.
   - No hard cuts in the sampled strips.
6. **Backgrounds.**
   - Deep navy with a soft blue glow (default).
   - A warm orange radial glow for the tool intro.
   - Light paper for the creative step.
7. **Pacing.**
   - A new visual beat every 1–3 s, with one scene per sentence of the voiceover.

## Applied in

`tokito-claude-editor/`, the user's own version:
- The user's photo is used as the sticker.
- Their bio screenshot is the CTA, with a zoom into the link.
- Their voiceover is used, changed to a male voice.
