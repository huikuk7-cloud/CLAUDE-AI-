// Builds compositions/captions.html: one word at a time, reference style.
// Timing source: audio/vo_words.json (local Whisper on the delivered narration).
// Spelling follows the approved script where Whisper misheard a word.
import fs from "node:fs";

const raw = JSON.parse(fs.readFileSync(new URL("../audio/vo_words.json", import.meta.url)));
const words = raw.map(([w, s, e]) => ({ w: w.trim(), s, e }));

const out = [];
const push = (w, s, e) => out.push({ w, s, e });
for (let i = 0; i < words.length; i++) {
  const { w, s, e } = words[i];
  const bare = w.replace(/[.,!]/g, "");
  const low = bare.toLowerCase();
  if (low === "helo") continue; // trailing artefact, trimmed from the audio
  if (bare.startsWith("-") && out.length) { out[out.length - 1].w += bare; out[out.length - 1].e = e; continue; }
  if (low === "keotak") { const m = (s + e) / 2; push("ke", s, m); push("otak", m, e); continue; }
  if (low === "sebahaga") { const m = (s + e) / 2; push("sebab", s, m); push("harga", m, e); continue; }
  if (low === "resi" && words[i + 1] && words[i + 1].w.toLowerCase() === "ni") { push("resin", s, words[i + 1].e); i++; continue; }
  const map = { tebentuk: "terbentuk", gamis: "gummies", kurang: "korang", "2": "dua", ari: "hari", bag: "beg", acid: "asid", fulvic: "fulvik" };
  push(map[low] ?? bare, s, e);
}

const COLORS = ["#35E0FF", "#7CFF5B", "#FFE53B", "#FFFFFF"];
const items = out.map((o, i) => {
  const start = Math.max(0.12, o.s);
  const next = out[i + 1] ? out[i + 1].s : o.e + 0.5;
  const end = Math.max(start + 0.11, Math.min(next, Math.max(o.e + 0.35, start + 0.18), 57.25));
  const text = o.w.toUpperCase();
  const size = Math.round(Math.min(132, 880 / (0.5 * Math.max(4, text.length))));
  return { id: `cw${i}`, text, start: +start.toFixed(3), end: +end.toFixed(3), color: COLORS[i % 4], size };
});

const spans = items.map((c) => `    <div id="${c.id}" class="cw clip" data-start="${c.start}" data-duration="${(c.end - c.start).toFixed(3)}" data-track-index="2"><span style="font-size:${c.size}px;color:${c.color}">${c.text}</span></div>`).join("\n");
const tweens = items.map((c) => `      tl.fromTo("#${c.id} span", { scale: 0.82, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.09, ease: "back.out(2.2)" }, ${c.start});\n      tl.set("#${c.id} span", { opacity: 0 }, ${c.end});`).join("\n");

const html = `<template>
  <style>
    @font-face { font-family: "Bangers"; src: url("assets/fonts/Bangers-Regular.ttf"); }
    #root { position: absolute; inset: 0; pointer-events: none; }
    .cw { position: absolute; left: 0; top: 1040px; width: 1080px; height: 170px; text-align: center; overflow: visible; }
    .cw span { display: inline-block; font-family: "Bangers"; letter-spacing: 2px; line-height: 170px;
      -webkit-text-stroke: 14px #000; paint-order: stroke fill; text-shadow: 0 8px 0 rgba(0,0,0,0.55); transform-origin: 50% 60%; }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-duration="57.3">
${spans}
  </div>
  <script>
    (function () {
      var tl = gsap.timeline({ paused: true });
${tweens}
      tl.set({}, {}, 57.3);
      window.__timelines = window.__timelines || {};
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
`;
fs.writeFileSync(new URL("../compositions/captions.html", import.meta.url), html);
console.log(items.length, "caption words;", items.slice(0, 6).map((c) => c.text).join(" "), "…", items.slice(-6).map((c) => c.text).join(" "));
