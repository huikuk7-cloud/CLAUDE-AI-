// Builds compositions/captions.html from assets/transcript.json (script text aligned to VO timings).
// Kinetic captions: words pop in one by one (rise + blur + spring), keywords sit on an orange chip.
import fs from "node:fs";
const words = JSON.parse(fs.readFileSync("assets/transcript.json", "utf8"));
const KEY = new Set(["skill","claude","animasi","tanpa","had","idea","kod","bazir","gaya","budak-budak","kartun","koi","bergerak","filem","pendek","sama","perkataan","bunyi","langganan","belajar","link","profil","caption"]);
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9-]/g, "");
// group: break on punctuation, a pause >= 0.15 s, or 3 words
const groups = []; let cur = [];
words.forEach((w, i) => {
  cur.push(w);
  const nx = words[i + 1];
  const punct = /[.,?!]$/.test(w.text);
  const pause = nx ? nx.start - w.end >= 0.15 : true;
  const chars = cur.map((x) => x.text).join(" ").length + (nx ? nx.text.length + 1 : 0);
  if (punct || cur.length >= 3 || chars > 17 || !nx || (pause && cur.length >= 2)) { groups.push(cur); cur = []; }
});
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
let html = "", js = "";
groups.forEach((g, gi) => {
  const start = Math.max(0.12, g[0].start - 0.05);
  const next = groups[gi + 1];
  const end = next ? Math.max(start + 0.3, next[0].start - 0.06) : g[g.length - 1].end + 1.3;
  html += `    <div id="cg${gi}" class="cg">` + g.map((w, k) => {
    const clean = w.text.replace(/[.,?!]+$/, "");
    const key = KEY.has(norm(clean));
    return `<span id="cw${gi}_${k}" class="cw${key ? " key" : ""}"><span class="cb"></span><span class="ct">${esc(clean)}</span></span>`;
  }).join(" ") + `</div>\n`;
  js += `      tl.set("#cg${gi}", { opacity: 1, visibility: "visible" }, ${start.toFixed(3)});\n`;
  g.forEach((w, k) => {
    const t = Math.max(start, w.start - 0.04).toFixed(3);
    js += `      pop("#cw${gi}_${k}", ${t});\n`;
  });
  js += `      tl.to("#cg${gi}", { opacity: 0, y: -18, filter: "blur(6px)", duration: 0.12, ease: "power2.in" }, ${(end - 0.12).toFixed(3)});\n`;
  js += `      tl.set("#cg${gi}", { opacity: 0, visibility: "hidden" }, ${end.toFixed(3)});\n`;
});
const out = `<template>
  <style>
    #root { position: absolute; inset: 0; }
    .cg { position: absolute; left: 170px; width: 680px; top: 1120px; text-align: center; opacity: 0; visibility: hidden; font: 800 66px/1.1 "Outfit"; letter-spacing: -0.02em; color: var(--color-ink); }
    .cw { position: relative; display: inline-block; padding: 4px 10px; }
    .cw .ct { position: relative; }
    .cw .cb { position: absolute; inset: 2px 0; border-radius: 16px; background: var(--color-accent); opacity: 0; }
    .cw.key .ct { color: #fff; }
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-caption-zone>
${html}  </div>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });
      function pop(sel, t) {
        tl.fromTo(sel, { opacity: 0, y: 34, scale: 0.6, filter: "blur(8px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.26, ease: "back.out(2.6)" }, t);
        const el = document.querySelector(sel);
        if (el.classList.contains("key")) tl.fromTo(sel + " .cb", { opacity: 1, scaleX: 0 }, { opacity: 1, scaleX: 1, duration: 0.2, ease: "power3.out", transformOrigin: "0% 50%" }, t + 0.02);
      }
${js}      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
`;
fs.writeFileSync("compositions/captions.html", out);
console.log(groups.length, "groups");
