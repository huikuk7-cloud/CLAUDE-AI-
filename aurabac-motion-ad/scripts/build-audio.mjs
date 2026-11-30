// Procedural instrumental bed + SFX for the Aurabac ad. Deterministic (seeded).
// 120 BPM, 48 kHz stereo 16-bit WAV -> assets/audio/soundtrack.wav
// v2: voiceover-led. Music and SFX are written as separate files (music.wav, sfx.wav);
// the VO is normalised to vo.wav. Mixed by HyperFrames <audio> volumes in index.html.
// Cue times mirror scenes.json + the scene-local times in build-scenes.mjs.
import { writeFileSync, readFileSync } from "node:fs";
import { spawnSync, execFileSync } from "node:child_process";
const { total: DUR } = JSON.parse(readFileSync(new URL("../scenes.json", import.meta.url)));
const SR = 48000, N = Math.round(DUR * SR), BEAT = 0.5;
const BUS = { music: [new Float32Array(N), new Float32Array(N)], sfx: [new Float32Array(N), new Float32Array(N)] };
let L = BUS.music[0], R = BUS.music[1];
const useBus = (b) => { L = BUS[b][0]; R = BUS[b][1]; };
let seed = 1234567;
const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const mtof = (m) => 440 * Math.pow(2, (m - 69) / 12);
const add = (i, l, r = l) => { if (i >= 0 && i < N) { L[i] += l; R[i] += r; } };

// ---------- instruments ----------
function pluck(t0, midi, dur, amp, pan = 0, bright = 1) {
  const f = mtof(midi), n = Math.round(dur * SR), s0 = Math.round(t0 * SR);
  for (let k = 0; k < n; k++) {
    const t = k / SR, env = Math.exp(-t * 6) * Math.min(1, t * 400);
    const v = (Math.sin(2 * Math.PI * f * t) + 0.35 * bright * Math.sin(4 * Math.PI * f * t) * Math.exp(-t * 10)
      + 0.12 * bright * Math.sin(6 * Math.PI * f * t) * Math.exp(-t * 16)) * env * amp;
    add(s0 + k, v * (1 - pan) , v * (1 + pan));
  }
}
function bass(t0, midi, dur, amp) {
  const f = mtof(midi), n = Math.round(dur * SR), s0 = Math.round(t0 * SR);
  for (let k = 0; k < n; k++) {
    const t = k / SR, env = Math.min(1, t * 80) * Math.min(1, (dur - t) * 30) * Math.exp(-t * 1.2);
    const v = (Math.sin(2 * Math.PI * f * t) + 0.25 * Math.sin(4 * Math.PI * f * t) + 0.08 * Math.sin(6 * Math.PI * f * t)) * env * amp;
    add(s0 + k, v);
  }
}
function pad(t0, midis, dur, amp, dark = false) {
  const n = Math.round(dur * SR), s0 = Math.round(t0 * SR);
  for (let k = 0; k < n; k++) {
    const t = k / SR, env = Math.min(1, t / 0.4) * Math.min(1, (dur - t) / 0.3);
    let v = 0;
    midis.forEach((m, j) => {
      const f = mtof(m);
      v += Math.sin(2 * Math.PI * f * t + j) * 0.6 + Math.sin(2 * Math.PI * f * 1.003 * t) * 0.4;
      if (!dark) v += 0.15 * Math.sin(4 * Math.PI * f * t);
    });
    v *= env * amp / midis.length;
    add(s0 + k, v * 0.9, v * 1.1);
  }
}
function kick(t0, amp) {
  const n = Math.round(0.35 * SR), s0 = Math.round(t0 * SR);
  let ph = 0;
  for (let k = 0; k < n; k++) {
    const t = k / SR, f = 48 + 110 * Math.exp(-t * 30);
    ph += 2 * Math.PI * f / SR;
    add(s0 + k, Math.sin(ph) * Math.exp(-t * 9) * amp);
  }
}
function noiseHit(t0, dur, amp, hp = 0.9, decay = 40, pan = 0) {
  const n = Math.round(dur * SR), s0 = Math.round(t0 * SR);
  let prev = 0, lp = 0;
  for (let k = 0; k < n; k++) {
    const t = k / SR, x = rnd() * 2 - 1;
    const h = x - prev; prev = x;                 // crude high-pass
    lp += (x - lp) * 0.3;                        // body
    const v = (h * hp + lp * (1 - hp)) * Math.exp(-t * decay) * amp;
    add(s0 + k, v * (1 - pan), v * (1 + pan));
  }
}
// SFX
const tick = (t, amp = 0.10, v = 0) => noiseHit(t, 0.04, amp, 0.95, 120 + v * 40, (v - 1) * 0.3);
const pop = (t, amp = 0.35) => { const s0 = Math.round(t * SR); for (let k = 0; k < SR * 0.12; k++) { const tt = k / SR; add(s0 + k, Math.sin(2 * Math.PI * (420 + 900 * Math.exp(-tt * 40)) * tt) * Math.exp(-tt * 30) * amp); } };
function whoosh(t0, dur, amp, rising = true) {
  const n = Math.round(dur * SR), s0 = Math.round(t0 * SR); let lp = 0;
  for (let k = 0; k < n; k++) {
    const p = k / n, x = rnd() * 2 - 1, c = rising ? 0.02 + 0.5 * p * p : 0.5 - 0.48 * p;
    lp += (x - lp) * c;
    const env = rising ? Math.pow(p, 2) : Math.sin(Math.PI * p);
    add(s0 + k, lp * env * amp * (1 - p * 0.3), lp * env * amp * (0.7 + p * 0.3));
  }
}
function impact(t0, amp) { kick(t0, amp); noiseHit(t0, 0.6, amp * 0.5, 0.3, 7); bass(t0, 33, 1.2, amp * 0.6); }
function thud(t0, amp) { kick(t0, amp); bass(t0, 29, 0.9, amp * 0.5); }

// ---------- music by section (times follow the voiceover) ----------
// Am | F | C | G  (problem) ; toxic: low drone ; Aurabac: C | G | Am | F (bright)
const PROB = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]];
const BRIGHT = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]];
const ROOTS_P = [45, 41, 36, 43], ROOTS_B = [36, 43, 45, 41];
const SC = Object.fromEntries(JSON.parse(readFileSync(new URL("../scenes.json", import.meta.url))).scenes.map((x) => [x.id, x.start]));
const TOX = SC.s3 + 4.3, REVEAL = SC.s4, OUTRO = SC.s7 + 3.0;
useBus("music");
for (let bar = 0; bar * 2 < DUR; bar++) {
  const t = bar * 2;
  if (t + 2 <= SC.s3) {               // problem: sparse curious pluck
    const ch = PROB[bar % 4];
    pad(t, ch, 2, 0.05); bass(t, ROOTS_P[bar % 4], 1.9, 0.16);
    [0, 0.75, 1.0, 1.5].forEach((o, j) => pluck(t + o, ch[j % 3] + 12, 0.6, 0.07, j % 2 ? 0.3 : -0.3));
    for (let b = 0; b < 4; b++) noiseHit(t + b * BEAT + 0.25, 0.03, 0.03, 0.97, 150);
    if (t >= 4) for (let b = 0; b < 4; b += 2) kick(t + b * BEAT, 0.28);
  } else if (t + 2 <= TOX) {          // cause: tension pulse
    const ch = PROB[bar % 4];
    pad(t, ch.map((m) => m - 12), 2, 0.07, true);
    for (let b = 0; b < 4; b++) { bass(t + b * BEAT, ROOTS_P[bar % 4], 0.4, 0.15); kick(t + b * BEAT, 0.3); }
  } else if (t < REVEAL - 1) {        // toxic: dark drone + slow heartbeat
    const len = Math.min(2, REVEAL - t);
    pad(t, [33, 40, 44], len, 0.12, true);
    kick(t, 0.34); if (t + 1 < REVEAL - 1) kick(t + 1, 0.3);
  } else if (t < REVEAL) {
    // gap: riser fills it (sfx)
  } else if (t + 2 <= OUTRO + 2) {    // Aurabac: bright groove
    const i = (bar) % 4, ch = BRIGHT[i];
    const tt = REVEAL + Math.round((t - REVEAL) / 2) * 2;
    pad(t, ch, 2, 0.05);
    bass(t, ROOTS_B[i], 0.9, 0.17); bass(t + 1, ROOTS_B[i], 0.9, 0.15);
    for (let b = 0; b < 4; b++) kick(t + b * BEAT, 0.34);
    noiseHit(t + 0.5, 0.15, 0.10, 0.6, 22); noiseHit(t + 1.5, 0.15, 0.10, 0.6, 22);
    for (let e = 0; e < 8; e++) noiseHit(t + e * 0.25, 0.03, e % 2 ? 0.035 : 0.05, 0.97, 160);
    [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75].forEach((o, j) => pluck(t + o, ch[[0, 1, 2, 1][j % 4]] + 12, 0.35, 0.06, j % 2 ? 0.35 : -0.35, 1.3));
  }
}
// outro: resolve on C and let it ring to the end
pad(OUTRO, [48, 55, 60, 64], DUR - OUTRO, 0.07);
pluck(OUTRO, 72, 2.5, 0.1); pluck(OUTRO + 0.5, 76, 2.5, 0.08); pluck(OUTRO + 1.0, 79, 2.5, 0.07);
bass(OUTRO, 36, DUR - OUTRO - 0.1, 0.16); kick(OUTRO, 0.36);

// ---------- SFX on visible actions (global seconds, +1 frame after the picture) ----------
useBus("sfx");
const F1 = 1 / 30;
const ticks = [
  [SC.s1, [0.05, 1.1, 2.45, 2.9]], [SC.s2, [0.1, 1.35, 2.5, 4.25, 6.15]],
  [SC.s3, [0.1, 1.35, 3.05, 4.35, 5.95]], [SC.s4, [0.1, 1.9]], [SC.s5, [0.05, 3.55, 5.2, 8.85]],
  [SC.s6, [0.05, 2.15]], [SC.s7, [0.05, 0.7, 3.05]],
].flatMap(([s0, ls]) => ls.map((x) => s0 + x));
ticks.forEach((t, i) => tick(t + F1, 0.12, i % 3));
whoosh(SC.s2 + 6.15 - 0.05, 0.45, 0.3, false);   // murky tank wipes up
whoosh(SC.s3 + 0.0, 0.45, 0.25, false);          // tank wipe
thud(SC.s3 + 6.35 + F1, 0.6);                    // hazard sign lands
pop(SC.s3 + 6.65 + F1, 0.25);                    // AMONIA tag
whoosh(REVEAL - 1.0, 1.0, 0.45, true);           // the one riser…
impact(REVEAL + F1, 0.55);                       // …into the Aurabac section
pop(SC.s4 + 1.0 + F1, 0.3);                      // bottle
pop(SC.s5 + 2.5 + F1, 0.35);                     // red AURABAC node
whoosh(SC.s5 + 5.4, 1.8, 0.22, false);           // clearing sweep
pop(SC.s6 + 3.9 + F1, 0.3);                      // focus snaps sharp
whoosh(SC.s7 + 3.0 - 0.05, 0.4, 0.28, false);    // CTA cut
pop(SC.s7 + 3.2 + F1, 0.32);                     // bottle

// ---------- write each bus, normalise ----------
function writeWav(path, l, r) {
  let peak = 0; for (let i = 0; i < N; i++) peak = Math.max(peak, Math.abs(l[i]), Math.abs(r[i]));
  const g = peak > 0 ? Math.pow(10, -1.5 / 20) / peak : 1, fade = Math.round(0.02 * SR), tail = Math.round(0.3 * SR);
  const buf = Buffer.alloc(44 + N * 4);
  buf.write("RIFF", 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write("WAVEfmt ", 8);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24);
  buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write("data", 36); buf.writeUInt32LE(N * 4, 40);
  for (let i = 0; i < N; i++) {
    let e = 1; if (i < fade) e = i / fade; if (i > N - tail) e = (N - i) / tail;
    buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, l[i] * g * e)) * 32767), 44 + i * 4);
    buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, r[i] * g * e)) * 32767), 46 + i * 4);
  }
  writeFileSync(path, buf);
}
const P = (f) => new URL("../assets/audio/" + f, import.meta.url).pathname;
function loudnorm(src, dst, I, extra = []) {
  const m = spawnSync("ffmpeg", ["-hide_banner", "-i", src, "-af", `loudnorm=I=${I}:TP=-1.5:LRA=11:print_format=json`, "-f", "null", "-"], { encoding: "utf8" }).stderr;
  const j = JSON.parse(m.slice(m.lastIndexOf("{")));
  execFileSync("ffmpeg", ["-hide_banner", "-y", "-i", src, "-af",
    `loudnorm=I=${I}:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`,
    ...extra, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", dst], { stdio: "ignore" });
}
writeWav(P("music_raw.wav"), ...BUS.music);
writeWav(P("sfx.wav"), ...BUS.sfx);                      // peak-normalised to -1.5 dBFS
loudnorm(P("music_raw.wav"), P("music.wav"), -15);
// VO: original file untouched (vo_source.mp3); padded/trimmed to the film length
loudnorm(P("vo_source.mp3"), P("vo.wav"), -16, ["-t", String(DUR)]);
console.log("music.wav, sfx.wav, vo.wav written; film", DUR, "s");
