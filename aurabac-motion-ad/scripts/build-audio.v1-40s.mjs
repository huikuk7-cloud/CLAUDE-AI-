// Procedural instrumental bed + SFX for the Aurabac ad. Deterministic (seeded).
// 120 BPM, 48 kHz stereo 16-bit WAV -> assets/audio/soundtrack.wav
// Cue times mirror scenes.json + the scene-local times in build-scenes.mjs.
import { writeFileSync, readFileSync } from "node:fs";
const { total: DUR } = JSON.parse(readFileSync(new URL("../scenes.json", import.meta.url)));
const SR = 48000, N = Math.round(DUR * SR), BEAT = 0.5;
const L = new Float32Array(N), R = new Float32Array(N);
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

// ---------- music by section ----------
// Am | F | C | G  (problem) ; toxic: low drone ; Aurabac: C | G | Am | F (bright)
const PROB = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]];
const BRIGHT = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]];
const ROOTS_P = [45, 41, 36, 43], ROOTS_B = [36, 43, 45, 41];

for (let bar = 0; bar < DUR / 2; bar++) {
  const t = bar * 2;
  if (t < 11) { // S1–S2: sparse curious pluck + soft ticks
    const ch = PROB[bar % 4];
    pad(t, ch, 2, 0.05);
    bass(t, ROOTS_P[bar % 4], 1.9, 0.16);
    [0, 0.75, 1.0, 1.5].forEach((o, j) => pluck(t + o, ch[j % 3] + 12, 0.6, 0.07, j % 2 ? 0.3 : -0.3));
    for (let b = 0; b < 4; b++) noiseHit(t + b * BEAT + 0.25, 0.03, 0.03, 0.97, 150);
    if (t >= 4) for (let b = 0; b < 4; b += 2) kick(t + b * BEAT, 0.28);
  } else if (t < 14.5) { // S3a: tension, pulse
    const ch = PROB[bar % 4];
    pad(t, ch.map((m) => m - 12), 2, 0.07, true);
    for (let b = 0; b < 4; b++) { bass(t + b * BEAT, ROOTS_P[bar % 4], 0.4, 0.15); kick(t + b * BEAT, 0.3); }
  } else if (t < 18) { // S3b: toxic — dark drone, muffled heartbeat, no bright notes
    pad(t, [33, 40, 44], 2, 0.12, true);
    for (let b = 0; b < 4; b += 2) kick(t + b * BEAT, 0.34);
  } else { // S4–S7: bright, groove
    const ch = BRIGHT[(bar - 9) % 4];
    const end = t >= 38;
    pad(t, ch, 2, end ? 0.06 : 0.05);
    bass(t, ROOTS_B[(bar - 9) % 4], 0.9, 0.17); bass(t + 1, ROOTS_B[(bar - 9) % 4], 0.9, 0.15);
    if (!end) {
      for (let b = 0; b < 4; b++) kick(t + b * BEAT, 0.34);
      noiseHit(t + 0.5, 0.15, 0.10, 0.6, 22); noiseHit(t + 1.5, 0.15, 0.10, 0.6, 22); // claps on 2 & 4
      for (let e = 0; e < 8; e++) noiseHit(t + e * 0.25, 0.03, e % 2 ? 0.035 : 0.05, 0.97, 160);
      [0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75].forEach((o, j) => pluck(t + o, ch[[0, 1, 2, 1][j % 4]] + 12, 0.35, 0.06, j % 2 ? 0.35 : -0.35, 1.3));
    } else { pluck(t, ch[0] + 12, 1.6, 0.1); pluck(t, ch[2] + 12, 1.6, 0.08); kick(t, 0.36); }
  }
}

// ---------- SFX on visible actions (global seconds) ----------
const S = { s1: 0, s2: 4.5, s3: 11, s4: 18, s5: 22.5, s6: 31, s7: 35.5 };
const ticks = [
  S.s1 + 0.05, S.s1 + 0.6, S.s1 + 0.9,
  S.s2 + 0.0, S.s2 + 0.8, S.s2 + 1.6, S.s2 + 2.4, S.s2 + 4.0, S.s2 + 4.3,
  S.s3 + 0.0, S.s3 + 0.35, S.s3 + 1.0, S.s3 + 3.5, S.s3 + 3.85,
  S.s4 + 1.0, S.s5 + 0.0, S.s5 + 1.2, S.s5 + 4.5, S.s5 + 6.4,
  S.s6 + 0.0, S.s6 + 1.0, S.s7 + 0.0, S.s7 + 0.25, S.s7 + 2.3,
];
ticks.forEach((t, i) => tick(t + 1 / 30, 0.09, i % 3));
whoosh(S.s2 + 4.0 - 0.05, 0.45, 0.22, false);      // tank wipes up
whoosh(S.s3 + 0.0, 0.45, 0.18, false);             // tank wipe right
thud(S.s3 + 4.8 + 1 / 30, 0.55);                   // hazard sign lands
pop(S.s3 + 5.1 + 1 / 30, 0.18);                    // AMONIA tag
whoosh(S.s4 - 1.0, 1.0, 0.35, true);               // the one riser…
impact(S.s4 + 1 / 30, 0.6);                        // …into Aurabac reveal
pop(S.s4 + 1.0 + 1 / 30, 0.22);                    // bottle
pop(S.s5 + 2.2 + 1 / 30, 0.3);                     // red AURABAC node
whoosh(S.s5 + 4.8, 1.8, 0.16, false);              // clearing sweep
pop(S.s6 + 1.9 + 1 / 30, 0.22);                    // focus snaps sharp
whoosh(S.s7 + 2.0 - 0.05, 0.4, 0.2, false);        // CTA cut
pop(S.s7 + 2.2 + 1 / 30, 0.26);                    // bottle

// ---------- master: gentle limiter to -1 dBFS, 20 ms edge fades ----------
let peak = 0; for (let i = 0; i < N; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
const ceil = Math.pow(10, -1.5 / 20), g = Math.min(1.6, ceil / peak);
const fade = Math.round(0.02 * SR), tail = Math.round(0.25 * SR);
const buf = Buffer.alloc(44 + N * 4);
buf.write("RIFF", 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write("WAVEfmt ", 8);
buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24);
buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write("data", 36); buf.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) {
  let e = 1; if (i < fade) e = i / fade; if (i > N - tail) e = (N - i) / tail;
  const sat = (x) => Math.tanh(x * g * 1.1) / Math.tanh(1.1);
  buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, sat(L[i]) * e * ceil / Math.max(ceil, 1e-9))) * 32767 * 0.99), 44 + i * 4);
  buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, sat(R[i]) * e * ceil / Math.max(ceil, 1e-9))) * 32767 * 0.99), 46 + i * 4);
}
writeFileSync(new URL("../assets/audio/soundtrack_raw.wav", import.meta.url), buf);
console.log("peak(raw)", peak.toFixed(3), "gain", g.toFixed(3), "duration", DUR);
// loudness: FFmpeg two-pass loudnorm to about -15 LUFS, true peak -1.5 dBTP
import { execFileSync, spawnSync } from "node:child_process";
const raw = new URL("../assets/audio/soundtrack_raw.wav", import.meta.url).pathname;
const outp = new URL("../assets/audio/soundtrack.wav", import.meta.url).pathname;
const m = spawnSync("ffmpeg", ["-hide_banner", "-i", raw, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], { encoding: "utf8" }).stderr;
const j = JSON.parse(m.slice(m.lastIndexOf("{")));
execFileSync("ffmpeg", ["-hide_banner", "-y", "-i", raw, "-af",
  `loudnorm=I=-15:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`,
  "-ar", "48000", "-c:a", "pcm_s16le", outp], { stdio: "ignore" });
console.log("normalized ->", outp);
