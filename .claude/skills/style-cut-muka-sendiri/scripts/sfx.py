# Writes the SFX <audio> clips into index.html (between <!--SFX--> markers). Times are the on-screen events;
# each clip starts so its loudest moment lands on the event (+1 frame).
import re
PEAK = {"pop": (0.119, 0.72), "whoosh": (0.162, 0.57), "whoosh-short": (0.162, 0.57), "typing": (0.0, 1.5), "click-soft": (0.072, 0.37),
        "sparkle": (0.025, 1.8), "chime": (0.416, 2.5), "impact-bass-1": (0.073, 2.12), "ping": (0.323, 1.32)}
VOL = {"pop": 0.32, "whoosh": 0.3, "whoosh-short": 0.3, "typing": 0.35, "click-soft": 0.55, "sparkle": 0.3, "chime": 0.28, "impact-bass-1": 0.4, "ping": 0.35}
EV = [(0.92, "pop"), (1.58, "impact-bass-1"), (2.45, "whoosh"), (4.57, "sparkle"), (6.6, "pop"), (7.8, "whoosh"),
      (8.25, "whoosh-short"), (10.1, "click-soft"), (10.65, "ping"), (11.0, "whoosh-short"), (12.04, "click-soft"), (12.6, "whoosh-short"), (13.3, "impact-bass-1"), (15.18, "pop"),
      (16.0, "whoosh-short"), (17.2, "pop"), (18.05, "typing"), (19.5, "click-soft"), (19.67, "click-soft"), (19.8, "whoosh"), (20.35, "pop"),
      (21.62, "typing"), (22.8, "pop"), (24.65, "pop"), (26.15, "pop"), (26.85, "whoosh-short"),
      (27.1, "whoosh"), (28.35, "click-soft"), (29.1, "click-soft"), (29.46, "click-soft"), (29.95, "click-soft"), (30.66, "click-soft"), (31.0, "whoosh-short"),
      (32.1, "pop"), (33.4, "whoosh-short"), (34.4, "whoosh"), (34.95, "click-soft"), (35.05, "pop"), (36.05, "pop"), (36.45, "pop"), (36.85, "pop"), (37.1, "chime"),
      (37.65, "whoosh"), (38.1, "pop"), (38.8, "sparkle"), (39.6, "whoosh-short"), (40.35, "pop"), (40.75, "pop"), (42.3, "pop"), (44.35, "whoosh-short"), (45.83, "sparkle"), (46.35, "whoosh"),
      (47.2, "whoosh-short"), (48.4, "whoosh-short"), (49.85, "pop"), (51.2, "click-soft"), (51.3, "pop"), (52.22, "whoosh"), (53.6, "click-soft"), (53.72, "click-soft"), (53.84, "click-soft"),
      (54.2, "pop"), (55.15, "whoosh-short"), (56.55, "chime"), (57.0, "whoosh"), (58.6, "whoosh-short"), (59.0, "typing"), (60.25, "sparkle"), (60.35, "pop"), (60.7, "whoosh-short"),
      (61.8, "whoosh"), (62.65, "pop"), (64.27, "whoosh-short"), (64.6, "whoosh"), (65.05, "whoosh-short"), (65.78, "click-soft"), (65.8, "pop"), (66.1, "whoosh-short"), (66.85, "pop")]
lines = []
lane = 6
for i, (t, n) in enumerate(EV):
    pk, dur = PEAK[n]
    if n == "typing": dur = 1.1
    st = max(0, t - pk + 0.033)
    lane = 6 + (i % 3)
    lines.append(f'      <audio id="sfx{i}" class="clip" src="assets/audio/sfx/{n}.mp3" data-start="{st:.3f}" data-duration="{dur}" data-track-index="{lane}" data-volume="{VOL[n]}"></audio>')
s = open("index.html").read()
s = re.sub(r"<!--SFX-->.*?<!--/SFX-->|<!--SFX-->", "<!--SFX-->\n" + "\n".join(lines) + "\n      <!--/SFX-->", s, flags=re.S)
open("index.html", "w").write(s)
print(len(lines), "sfx")
