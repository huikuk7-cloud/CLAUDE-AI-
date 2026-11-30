// Generates compositions/*.html and index.html from one place so every
// position snaps to the 12-column / 24-row grid. The generated HTML is the
// editable HyperFrames source; re-run `node scripts/build-scenes.mjs` after
// changing copy or timing here.
import { writeFileSync } from "node:fs";

const W = 1080, H = 1920, MX = W * 0.04, MY = H * 0.04;
const COL = (W - 2 * MX) / 12, ROW = (H - 2 * MY) / 24;
const col = (n) => +(MX + COL * n).toFixed(1);
const row = (n) => +(MY + ROW * n).toFixed(1);
const RED = "#e63323", INK = "#111111";

// ---------- scene table (seconds, cut on voiceover sentence starts; see assets/audio/transcript.json) ----------
export const SCENES = [
  { id: "s1", start: 0.0, dur: 3.85 },
  { id: "s2", start: 3.85, dur: 8.65 },
  { id: "s3", start: 12.5, dur: 8.05 },
  { id: "s4", start: 20.55, dur: 5.2 },
  { id: "s5", start: 25.75, dur: 9.75 },
  { id: "s6", start: 35.5, dur: 5.2 },
  { id: "s7", start: 40.7, dur: 6.3 },
];
const TOTAL = 47; // voiceover is 46.3 s; scene cuts sit on its sentence starts

// ---------- markup helpers ----------
const line = (id, text, c, r, size, weight = 400, color = INK, extra = "") =>
  `<div class="ln" style="left:${col(c)}px;top:${row(r)}px;font-size:${size}px;font-weight:${weight};color:${color};${extra}"><span id="${id}">${text}</span></div>`;
const box = (id, c0, r0, c1, r1, inner = "", cls = "", extra = "") =>
  `<div id="${id}" class="${cls}" style="position:absolute;left:${col(c0)}px;top:${row(r0)}px;width:${(col(c1) - col(c0)).toFixed(1)}px;height:${(row(r1) - row(r0)).toFixed(1)}px;${extra}">${inner}</div>`;
const canvas = (id, c0, r0, c1, r1) => {
  const w = Math.round(col(c1) - col(c0)), h = Math.round(row(r1) - row(r0));
  return `<canvas id="${id}" width="${w}" height="${h}" style="position:absolute;left:${col(c0)}px;top:${row(r0)}px;width:${w}px;height:${h}px"></canvas>`;
};
const hair = (id, c0, r, c1, thick = 4, color = INK) =>
  `<div id="${id}" class="hair" style="left:${col(c0)}px;top:${row(r)}px;width:${(col(c1) - col(c0)).toFixed(1)}px;height:${thick}px;background:${color}"></div>`;

const BOTTLE = (id, label = RED) => `<svg id="${id}" viewBox="0 0 300 520" width="100%" height="100%" preserveAspectRatio="xMidYMax meet">
  <rect x="104" y="6" width="92" height="62" rx="10" fill="#2a8fe4" stroke="${INK}" stroke-width="7"/>
  <rect x="118" y="66" width="64" height="40" fill="#f5f2ea" stroke="${INK}" stroke-width="7"/>
  <rect x="34" y="104" width="232" height="408" rx="46" fill="#ffffff" stroke="${INK}" stroke-width="7"/>
  <g id="${id}-label"><rect x="37.5" y="214" width="225" height="176" fill="${label}"/>
  <text x="150" y="300" text-anchor="middle" font-family="Inter" font-weight="700" font-size="40" fill="#ffffff" letter-spacing="-0.5">AURABAC</text>
  <text x="150" y="344" text-anchor="middle" font-family="Inter" font-weight="400" font-size="28" fill="#ffffff" letter-spacing="1">PENJERNIH AIR</text></g>
  <line x1="37.5" y1="214" x2="262.5" y2="214" stroke="${INK}" stroke-width="5"/>
  <line x1="37.5" y1="390" x2="262.5" y2="390" stroke="${INK}" stroke-width="5"/>
</svg>`;

const ICONS = {
  bucket: `<path d="M14 34 L24 92 L76 92 L86 34 Z"/><path d="M14 34 Q50 -8 86 34"/><path d="M30 52 L70 52"/>`,
  sponge: `<rect x="12" y="38" width="76" height="48" rx="10"/><circle cx="32" cy="58" r="5"/><circle cx="56" cy="66" r="6"/><circle cx="70" cy="52" r="4"/><circle cx="40" cy="20" r="7"/><circle cx="62" cy="14" r="5"/>`,
  eye: `<path d="M6 52 Q50 8 94 52 Q50 96 6 52 Z"/><circle cx="50" cy="52" r="15"/>`,
};
const icon = (id, kind, c, r) =>
  `<svg id="${id}" class="icon" viewBox="0 0 100 100" style="left:${col(c)}px;top:${row(r)}px;width:${COL.toFixed(1)}px;height:${COL.toFixed(1)}px" fill="none" stroke="${INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round">${ICONS[kind]}</svg>`;

const HAZARD = (id) => `<svg id="${id}" viewBox="0 0 300 300" width="100%" height="100%">
  <path d="M150 18 L284 266 L16 266 Z" fill="${RED}" stroke="${INK}" stroke-width="10" stroke-linejoin="round"/>
  <circle cx="150" cy="150" r="50" fill="#ffffff" stroke="${INK}" stroke-width="6"/>
  <rect x="122" y="176" width="56" height="40" rx="8" fill="#ffffff" stroke="${INK}" stroke-width="6"/>
  <circle cx="131" cy="146" r="14" fill="${INK}"/><circle cx="169" cy="146" r="14" fill="${INK}"/>
  <path d="M150 162 L142 176 L158 176 Z" fill="${INK}"/>
  <path d="M136 190 L136 214 M150 190 L150 214 M164 190 L164 214" stroke="${INK}" stroke-width="5"/>
</svg>`;

// meter: JERNIH ——■—— KERUH  (row r)
const meter = (p, r, markerColor) => `
  <div class="ln lab" style="left:${col(1)}px;top:${row(r)}px"><span id="${p}-mj">JERNIH</span></div>
  <div class="ln lab" style="left:${col(9) - 150}px;top:${row(r)}px;width:150px;text-align:right"><span id="${p}-mk">KERUH</span></div>
  ${hair(`${p}-mline`, 1, r + 0.62, 9, 4)}
  <div id="${p}-mark" style="position:absolute;left:${col(1)}px;top:${row(r + 0.62) - 12}px;width:28px;height:28px;background:${markerColor}"></div>`;

function scene(s, body, script) {
  return `<template id="${s.id}-template">
  <style>
    #root { position: absolute; inset: 0; }
  </style>
  <div id="root" data-composition-id="${s.id}" data-width="${W}" data-height="${H}" data-duration="${s.dur}">
${body}
  </div>
  <script>
    (function () {
      const V = window.VGC, tl = gsap.timeline({ paused: true });
      const $ = (id) => document.getElementById(id);
${script}
      window.__timelines["${s.id}"] = tl;
    })();
  </script>
</template>
`;
}
const S = Object.fromEntries(SCENES.map((s) => [s.id, s]));
const out = {};

// ===== S1 — HOOK =====================================================
out.s1 = scene(S.s1, `
    ${line("s1-l1", "Baru beberapa hari", 1, 3, 56)}
    ${line("s1-l2", "cuci akuarium,", 1, 3.85, 56)}
    ${line("s1-l3", "air dah", 1, 4.8, 104, 700)}
    ${line("s1-l4", "keruh balik?", 1, 6.1, 104, 700, RED)}
    ${meter("s1", 8, INK)}
    ${canvas("s1-tank", 0, 9, 12, 17)}`, `
      V.lineIn(tl, "#s1-l1", 0.05); V.lineIn(tl, "#s1-l2", 1.1);
      V.lineIn(tl, "#s1-l3", 2.45); V.lineIn(tl, "#s1-l4", 2.9);
      V.lineIn(tl, "#s1-mj", 1.2, 0.35); V.lineIn(tl, "#s1-mk", 1.2, 0.35);
      V.drawX(tl, "#s1-mline", 1.2, 0.5);
      V.wipe(tl, "#s1-mark", 1.6, "right", 0.2);
      tl.fromTo("#s1-mark", { x: 0 }, { x: ${(col(9) - col(1) - 28).toFixed(1)} * 0.9, duration: 2.0, ease: V.LINEAR }, 1.6);
      const cv = $("s1-tank"), ctx = cv.getContext("2d");
      const fish = [
        { x: 0.16, y: 0.42, v: 0.035, s: 1.3, c: "orange", ph: 0 },
        { x: 0.66, y: 0.64, v: -0.03, s: 1.05, c: "yellow", ph: 2 },
        { x: 0.40, y: 0.22, v: 0.02, s: 0.8, c: "pink", ph: 4 },
      ];
      V.canvasClock(tl, ${S.s1.dur}, (t) => {
        const m = V.lin(t, 1.6, 3.6) * 0.9;
        V.drawTank(ctx, cv.width, cv.height, { murk: m, blur: m * 7, waste: m * 0.3, mood: m > 0.55 ? 0 : 1, fish }, t);
      });`);

// ===== S2 — PENAT / masalah =========================================
out.s2 = scene(S.s2, `
    <div id="s2-a">
      ${line("s2-l1", "Penat tau.", 1, 3, 150, 700, RED)}
      ${hair("s2-h1", 1, 6, 10, 3)}
      ${icon("s2-i1", "bucket", 1, 6.35)}
      ${line("s2-l2", "Dah angkut air,", 2.5, 6.45, 56)}
      ${hair("s2-h2", 1, 8, 10, 3)}
      ${icon("s2-i2", "sponge", 1, 8.35)}
      ${line("s2-l3", "sental sana sini,", 2.5, 8.45, 56)}
      ${hair("s2-h3", 1, 10, 10, 3)}
      ${icon("s2-i3", "eye", 1, 10.35)}
      ${line("s2-l4", "tengok-tengok", 2.5, 10.45, 56)}
      ${line("s2-l5", "kusam semula.", 2.5, 11.35, 56, 700)}
      ${hair("s2-h4", 1, 12.6, 10, 3)}
    </div>
    <div id="s2-b">
      ${line("s2-l6", "Ikan cantik pun", 1, 3, 96, 700)}
      ${line("s2-l7", "tak jelas", 1, 4.4, 96, 700, RED)}
      ${line("s2-l8", "nampak.", 1, 5.8, 96, 700)}
      ${canvas("s2-tank", 0, 8, 12, 17)}
    </div>`, `
      V.lineIn(tl, "#s2-l1", 0.1, 0.4);
      [["#s2-h1","#s2-i1","#s2-l2",1.35],["#s2-h2","#s2-i2","#s2-l3",2.5],["#s2-h3","#s2-i3","#s2-l4",4.25]].forEach(([h,i,l,at]) => {
        V.drawX(tl, h, at, 0.35);
        tl.fromTo(i, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.4, ease: V.SNAP }, at + 0.05);
        V.lineIn(tl, l, at + 0.1);
      });
      V.lineIn(tl, "#s2-l5", 5.35); V.drawX(tl, "#s2-h4", 5.5, 0.35);
      V.cutOff(tl, "#s2-a", 6.15); V.cutOn(tl, "#s2-b", 6.15);
      V.lineIn(tl, "#s2-l6", 6.15); V.lineIn(tl, "#s2-l7", 7.25); V.lineIn(tl, "#s2-l8", 7.9);
      V.wipe(tl, "#s2-tank", 6.15, "up", 0.5);
      const cv = $("s2-tank"), ctx = cv.getContext("2d");
      const fish = [
        { x: 0.30, y: 0.40, v: 0.03, s: 1.8, c: "orange", ph: 1 },
        { x: 0.62, y: 0.66, v: -0.025, s: 1.2, c: "yellow", ph: 3 },
      ];
      V.canvasClock(tl, ${S.s2.dur}, (t) => {
        V.drawTank(ctx, cv.width, cv.height, { murk: 0.92, blur: 10, waste: 0.4, mood: 0, fish }, t);
      });`);

// ===== S3 — PUNCA → TOKSIK =========================================
out.s3 = scene(S.s3, `
    <div id="s3-a">
      ${line("s3-l1", "Antara puncanya,", 1, 3, 56)}
      ${line("s3-l2", "sisa makanan", 1, 4.1, 92, 700)}
      ${line("s3-l3", "dan tahi ikan", 1, 5.4, 92, 700)}
      ${line("s3-l4", "yang terkumpul.", 1, 6.7, 92, 700, RED)}
    </div>
    <div id="s3-b">
      ${line("s3-l5", "Kalau dibiarkan bertimbun,", 1, 3, 56)}
      ${line("s3-l6", "kualiti air", 1, 4.1, 92, 700)}
      ${line("s3-l7", "boleh terjejas.", 1, 5.4, 92, 700)}
    </div>
    ${canvas("s3-tank", 0, 8.4, 12, 17)}
    <div id="s3-haz" style="position:absolute;left:${col(6)}px;top:${row(9.2)}px;width:${(col(9) - col(6)).toFixed(1)}px;height:${(col(9) - col(6)).toFixed(1)}px">${HAZARD("s3-hazsvg")}</div>
    <div id="s3-tag" style="position:absolute;left:${col(6)}px;top:${row(12.7)}px;width:${(col(9) - col(6)).toFixed(1)}px;height:58px;background:#f5f2ea;border:4px solid ${INK}"></div>
    <div class="ln" style="left:${col(6) + 14}px;top:${row(12.7) + 8}px;font-size:30px;font-weight:700"><span id="s3-tagtxt">AMONIA · NH₃</span></div>`, `
      V.lineIn(tl, "#s3-l1", 0.1); V.lineIn(tl, "#s3-l2", 1.35); V.lineIn(tl, "#s3-l3", 2.2); V.lineIn(tl, "#s3-l4", 3.05);
      V.wipe(tl, "#s3-tank", 0.0, "right", 0.5);
      V.cutOff(tl, "#s3-a", 4.3); V.cutOn(tl, "#s3-b", 4.3);
      V.lineIn(tl, "#s3-l5", 4.35); V.lineIn(tl, "#s3-l6", 5.95); V.lineIn(tl, "#s3-l7", 6.85);
      V.cutOn(tl, "#s3-haz", 6.35); V.wipe(tl, "#s3-haz", 6.35, "up", 0.4);
      V.cutOn(tl, "#s3-tag", 6.65); V.wipe(tl, "#s3-tag", 6.65, "right", 0.35);
      V.cutOn(tl, "#s3-tagtxt", 6.75); V.lineIn(tl, "#s3-tagtxt", 6.75, 0.35);
      const cv = $("s3-tank"), ctx = cv.getContext("2d");
      const fish = [
        { x: 0.22, y: 0.42, v: 0.025, s: 1.35, c: "orange", ph: 0.5 },
        { x: 0.48, y: 0.66, v: -0.02, s: 1.0, c: "pink", ph: 2.5 },
      ];
      V.canvasClock(tl, ${S.s3.dur}, (t) => {
        const waste = V.lin(t, 0.2, 4.0);
        const tox = V.lin(t, 4.6, 6.2);
        V.drawTank(ctx, cv.width, cv.height, {
          murk: 0.25 + 0.35 * waste, falling: t < 4.3 ? 1 : 0.4, waste, toxic: tox,
          blur: 2 + 3 * tox, mood: waste > 0.6 ? 0 : 1, fish }, t);
      });`);

// ===== S4 — KENALKAN AURABAC =======================================
out.s4 = scene(S.s4, `
    ${line("s4-l1", "Kenalkan", 1, 3, 56)}
    ${line("s4-l2", "AURABAC", 1, 3.9, 150, 700, INK, "letter-spacing:-0.04em")}
    ${line("s4-l3", "penjernih air untuk jaga", 1, 6, 52)}
    ${line("s4-l4", "kualiti air akuarium.", 1, 6.85, 52)}
    ${box("s4-bottle", 1, 8.4, 5, 16, BOTTLE("s4-bsvg", RED))}
    ${canvas("s4-tile", 6, 10, 9, 15)}
    ${hair("s4-base", 1, 16, 9, 4)}`, `
      V.lineIn(tl, "#s4-l1", 0.1, 0.35);
      V.wipe(tl, "#s4-l2", 0.9, "right", 0.5); tl.set("#s4-l2", { yPercent: 0 }, 0);
      V.lineIn(tl, "#s4-l3", 1.9); V.lineIn(tl, "#s4-l4", 3.7);
      V.drawX(tl, "#s4-base", 0.6, 0.6);
      V.wipe(tl, "#s4-bottle", 1.0, "up", 0.55);
      V.wipe(tl, "#s4-tile", 2.0, "right", 0.5);
      const cv = $("s4-tile"), ctx = cv.getContext("2d");
      const fish = [{ x: 0.25, y: 0.45, v: 0.06, s: 0.85, c: "yellow", ph: 1 }];
      V.canvasClock(tl, ${S.s4.dur}, (t) => V.drawTank(ctx, cv.width, cv.height, { fish }, t));`);

// ===== S5 — URAI → JERNIH ==========================================
out.s5 = scene(S.s5, `
    <div id="s5-a">
      ${line("s5-l1", "Aurabac uraikan", 1, 3, 92, 700)}
      ${line("s5-l2", "sisa makanan dan tahi ikan", 1, 4.4, 52)}
      ${line("s5-l3", "kepada bahan yang", 1, 5.3, 52)}
      ${line("s5-l4", "tak berbahaya.", 1, 6.2, 92, 700)}
      ${canvas("s5-diag", 1, 9, 9, 16)}
    </div>
    <div id="s5-b">
      ${line("s5-l5", "Air akuarium jadi", 1, 3, 56)}
      ${line("s5-l6", "lebih jernih,", 1, 3.9, 92, 700)}
      ${line("s5-l7", "dan jernihnya pun", 1, 5.2, 56)}
      ${line("s5-l8", "tahan lama.", 1, 6.1, 92, 700)}
      ${meter("s5", 7.6, RED)}
      ${canvas("s5-tank", 0, 8.6, 12, 17)}
    </div>`, `
      V.lineIn(tl, "#s5-l1", 0.05); V.lineIn(tl, "#s5-l2", 1.05); V.lineIn(tl, "#s5-l3", 2.7); V.lineIn(tl, "#s5-l4", 3.55);
      V.wipe(tl, "#s5-diag", 0.9, "right", 0.5);
      V.cutOff(tl, "#s5-a", 5.15); V.cutOn(tl, "#s5-b", 5.15);
      V.lineIn(tl, "#s5-l5", 5.2); V.lineIn(tl, "#s5-l6", 6.5);
      V.lineIn(tl, "#s5-l7", 7.7); V.lineIn(tl, "#s5-l8", 8.85);
      const span = ${(col(9) - col(1) - 28).toFixed(1)};
      tl.set("#s5-mark", { x: span }, 0);
      tl.fromTo("#s5-mark", { x: span }, { x: 0, duration: 1.8, ease: V.LINEAR }, 5.4);
      // diagram
      const dv = $("s5-diag"), d = dv.getContext("2d");
      const R = V.prng(5), bits = Array.from({ length: 22 }, () => ({ a: R() * 6.28, r: R(), k: R() }));
      const dots = Array.from({ length: 70 }, () => ({ x: R(), y: R(), s: R() }));
      function diag(t) {
        const w = dv.width, h = dv.height, cy = h * 0.5;
        d.clearRect(0, 0, w, h);
        d.fillStyle = "#f5f2ea"; d.fillRect(0, 0, w, h);
        // right tile (harmless): blue water square
        const rx = w * 0.64, rs = w * 0.36;
        d.fillStyle = V.C.water; d.fillRect(rx, cy - rs / 2, rs, rs);
        d.strokeStyle = V.C.ink; d.lineWidth = 6; d.strokeRect(rx + 3, cy - rs / 2 + 3, rs - 6, rs - 6);
        // left: clump of waste
        const lx = w * 0.16, k = 1 - V.lin(t, 3.0, 4.0);
        bits.forEach((b, i) => {
          const rr = 18 + b.r * 70 * (0.6 + 0.4 * k);
          const x = lx + Math.cos(b.a) * rr * 0.9, y = cy + Math.sin(b.a) * rr * 0.9;
          d.globalAlpha = k > 0 ? 1 : 0;
          d.beginPath();
          if (b.k > 0.5) { d.arc(x, y, 12 * Math.max(k, 0.01), 0, 6.28); d.fillStyle = "#b5651d"; }
          else { d.ellipse(x, y, 20 * Math.max(k, 0.01), 9 * Math.max(k, 0.01), b.a, 0, 6.28); d.fillStyle = "#5a3b1e"; }
          d.fill();
        });
        d.globalAlpha = 1;
        // arrow drawn at linear speed
        const a0 = w * 0.33, a1 = w * 0.60, ap = V.lin(t, 1.9, 2.5);
        d.strokeStyle = V.C.ink; d.lineWidth = 6; d.lineCap = "butt";
        d.beginPath(); d.moveTo(a0, cy); d.lineTo(a0 + (a1 - a0) * ap, cy); d.stroke();
        if (ap >= 1) { d.beginPath(); d.moveTo(a1 - 22, cy - 18); d.lineTo(a1, cy); d.lineTo(a1 - 22, cy + 18); d.stroke(); }
        // red node: the agent (single signal element)
        const np = V.snap(t, 2.5, 2.9);
        if (np > 0) {
          const nw = 176, nh = 64, nx = (a0 + a1) / 2 - nw / 2;
          d.save(); d.beginPath(); d.rect(nx, cy - nh / 2 - 60, nw * np, nh); d.clip();
          d.fillStyle = V.C.red; d.fillRect(nx, cy - nh / 2 - 60, nw, nh);
          d.fillStyle = "#ffffff"; d.font = "700 30px Inter"; d.textBaseline = "middle";
          d.fillText("AURABAC", nx + 12, cy - 60 + 1); d.restore();
        }
        // fragments travel into the tile and become tiny harmless dots
        const fp = V.lin(t, 3.0, 4.3);
        dots.forEach((p, i) => {
          const dly = p.s * 0.4, q = V.clamp01((fp - dly) / 0.6);
          if (q <= 0) return;
          const tx = rx + 14 + p.x * (rs - 28), ty = cy - rs / 2 + 14 + p.y * (rs - 28);
          const x = lx + (tx - lx) * q, y = cy + (ty - cy) * q;
          d.beginPath(); d.arc(x, y, 3 + (1 - q) * 5, 0, 6.28);
          d.fillStyle = q < 1 ? "#8a6a45" : "rgba(255,255,255,0.9)"; d.fill();
        });
      }
      const cv = $("s5-tank"), ctx = cv.getContext("2d");
      const fish = [
        { x: 0.14, y: 0.40, v: 0.03, s: 1.35, c: "orange", ph: 0 },
        { x: 0.58, y: 0.64, v: -0.028, s: 1.1, c: "yellow", ph: 2 },
        { x: 0.36, y: 0.22, v: 0.022, s: 0.85, c: "pink", ph: 4 },
      ];
      V.canvasClock(tl, ${S.s5.dur}, (t) => {
        diag(t);
        const cx = V.lin(t, 5.4, 7.2);
        V.drawTank(ctx, cv.width, cv.height, { murk: 0.85, toxic: 0.4, waste: 0.8, blur: 6, mood: 0, clearX: cx, fish }, t);
      });`);

// ===== S6 — SESUAI / LEBIH JELAS ===================================
out.s6 = scene(S.s6, `
    ${line("s6-l1", "Sesuai untuk korang", 1, 3, 52)}
    ${line("s6-l2", "yang bela ikan", 1, 3.85, 52)}
    ${line("s6-l3", "dan nak tengok ikan", 1, 4.9, 72, 700)}
    ${line("s6-l4", "kesayangan dengan", 1, 5.95, 72, 700)}
    ${line("s6-l5", "lebih jelas.", 1, 7.0, 72, 700, RED)}
    ${canvas("s6-tank", 1, 8.6, 9, 16.6)}`, `
      V.lineIn(tl, "#s6-l1", 0.05); V.lineIn(tl, "#s6-l2", 1.25);
      V.lineIn(tl, "#s6-l3", 2.15); V.lineIn(tl, "#s6-l4", 3.2); V.lineIn(tl, "#s6-l5", 4.25);
      V.wipe(tl, "#s6-tank", 0.3, "down", 0.5);
      const cv = $("s6-tank"), ctx = cv.getContext("2d");
      const fish = [
        { x: 0.40, y: 0.48, v: 0.025, s: 2.7, c: "orange", ph: 0.3 },
        { x: 0.82, y: 0.22, v: -0.03, s: 0.9, c: "pink", ph: 2 },
        { x: 0.14, y: 0.74, v: 0.03, s: 0.8, c: "yellow", ph: 4 },
      ];
      V.canvasClock(tl, ${S.s6.dur}, (t) => {
        const f = V.snap(t, 3.9, 4.4);
        V.drawTank(ctx, cv.width, cv.height, { blur: 10 * (1 - f), murk: 0.25 * (1 - f), fish }, t);
      });`);

// ===== S7 — CTA =====================================================
out.s7 = scene(S.s7, `
    <div id="s7-a">
      ${line("s7-l1", "Jangan biar", 1, 3, 104, 700)}
      ${line("s7-l2", "air keruh", 1, 4.6, 104, 700, RED)}
      ${line("s7-l3", "jadi", 1, 6.2, 104, 700)}
      ${line("s7-l4", "pemandangan", 1, 7.8, 104, 700)}
      ${line("s7-l5", "biasa.", 1, 9.4, 104, 700)}
    </div>
    <div id="s7-b">
      ${line("s7-l6", "Cuba Aurabac", 1, 3, 116, 700)}
      ${line("s7-l7", "untuk akuarium korang.", 1, 4.75, 56)}
      ${hair("s7-h1", 1, 6, 9, 4)}
      ${box("s7-bottle", 1, 7, 5, 16, BOTTLE("s7-bsvg", RED))}
      ${canvas("s7-tile", 5.5, 9.5, 9, 16)}
    </div>`, `
      V.lineIn(tl, "#s7-l1", 0.05, 0.35); V.lineIn(tl, "#s7-l2", 0.7, 0.35); V.lineIn(tl, "#s7-l3", 1.25, 0.35);
      V.lineIn(tl, "#s7-l4", 1.55, 0.35); V.lineIn(tl, "#s7-l5", 2.45, 0.35);
      V.cutOff(tl, "#s7-a", 3.0); V.cutOn(tl, "#s7-b", 3.0);
      V.lineIn(tl, "#s7-l6", 3.05, 0.4); V.lineIn(tl, "#s7-l7", 3.8, 0.35);
      V.drawX(tl, "#s7-h1", 3.1, 0.5);
      V.wipe(tl, "#s7-bottle", 3.2, "up", 0.5);
      V.wipe(tl, "#s7-tile", 3.5, "right", 0.45);
      const cv = $("s7-tile"), ctx = cv.getContext("2d");
      const fish = [
        { x: 0.22, y: 0.35, v: 0.05, s: 0.95, c: "orange", ph: 0 },
        { x: 0.75, y: 0.62, v: -0.04, s: 0.8, c: "pink", ph: 3 },
      ];
      V.canvasClock(tl, ${S.s7.dur}, (t) => V.drawTank(ctx, cv.width, cv.height, { fish }, t));`);

for (const [id, html] of Object.entries(out)) writeFileSync(new URL(`../compositions/${id}.html`, import.meta.url), html);

// ===== ROOT =========================================================
const gridLines = Array.from({ length: 13 }, (_, i) =>
  `<line x1="${col(i)}" y1="0" x2="${col(i)}" y2="${H}"/>`).join("") +
  `<line x1="0" y1="${MY}" x2="${W}" y2="${MY}"/><line x1="0" y1="${H - MY}" x2="${W}" y2="${H - MY}"/>`;

const hosts = SCENES.map((s) => `      <div id="${s.id}" class="scene" data-composition-id="${s.id}" data-composition-src="compositions/${s.id}.html"
        data-start="${s.start}" data-duration="${s.dur}" data-track-index="1" data-track-kind="graphics"
        data-width="${W}" data-height="${H}"></div>`).join("\n");

const index = `<!doctype html>
<html lang="ms">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <title>Aurabac — Motion Ad 9:16</title>
    <script src="assets/lib/gsap.min.js"></script>
    <script src="assets/lib/aqua.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #f5f2ea; }
      #main { position: relative; width: ${W}px; height: ${H}px; font-family: "Inter", sans-serif; color: #111; }
      #paper { position: absolute; inset: 0; background: #f5f2ea; z-index: 0; }
      #grid { position: absolute; inset: 0; z-index: 1; }
      .scene { position: absolute; inset: 0; z-index: 2; }
      /* type: one grotesk (Inter), two weights (400 / 700) */
      .ln { position: absolute; overflow: hidden; line-height: 1.04; padding-bottom: 0.08em; letter-spacing: -0.025em; white-space: nowrap; }
      .ln > span { display: block; }
      .lab { font-size: 28px; font-weight: 700; letter-spacing: 0.04em; }
      .hair { position: absolute; }
      .icon { position: absolute; }
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="${TOTAL}" data-width="${W}" data-height="${H}" data-fps="30">
      <div id="paper" class="clip" data-start="0" data-duration="${TOTAL}" data-track-index="0"></div>
      <svg id="grid" class="clip" data-start="0" data-duration="${TOTAL}" data-track-index="0" data-layout-ignore
        viewBox="0 0 ${W} ${H}" fill="none" stroke="rgba(17,17,17,0.12)" stroke-width="1.5">${gridLines}</svg>
${hosts}
      <audio id="vo" class="clip" src="assets/audio/vo.wav" data-start="0" data-duration="46.36" data-track-index="2" data-volume="1"></audio>
      <audio id="music" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="${TOTAL}" data-track-index="3" data-volume="0.2" data-fade-out="0.6"></audio>
      <audio id="sfx" class="clip" src="assets/audio/sfx.wav" data-start="0" data-duration="${TOTAL}" data-track-index="4" data-volume="0.5"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
      tl.set({}, {}, ${TOTAL});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
`;
writeFileSync(new URL("../index.html", import.meta.url), index);
writeFileSync(new URL("../scenes.json", import.meta.url), JSON.stringify({ total: TOTAL, scenes: SCENES }, null, 2));
console.log("built", Object.keys(out).length, "scenes");
