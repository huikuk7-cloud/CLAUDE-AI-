// Builds compositions/captions.html from assets/transcript.json.
// Top-of-frame line captions: words fade up one by one and stay until the line ends;
// keywords get a blue "text selection" box with corner handles; accent words are serif italic.
import fs from "node:fs";
const words = JSON.parse(fs.readFileSync("assets/transcript.json", "utf8"));
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9–-]/g, "");
const KEY = new Set(["claude", "editor", "langkah", "code", "browser", "folder", "ai", "raw", "footage", "references", "exports", "local", "tools", "prompt", "gaya", "3–5", "link", "edit", "subtitle", "music", "hook", "bio", "caption", "delay"]);
const ACCENT = new Set(["posting", "malas", "pertama", "kedua", "ketiga", "keempat", "kelima", "desktop", "komputer", "mentah", "contoh", "tadi", "semuanya", "suka", "belajar", "kurang", "lanjut", "bawah", "satu-satu"]);
// light-background window (step 4): captions turn dark
const LIGHT = [37.75, 46.6];

const groups = []; let cur = [];
words.forEach((w, i) => {
  cur.push(w);
  const nx = words[i + 1];
  const punct = /[.,?!]$/.test(w.text);
  const chars = cur.map((x) => x.text).join(" ").length + (nx ? nx.text.length + 1 : 0);
  const pause = nx ? nx.start - w.end >= 0.22 : true;
  if (punct || cur.length >= 5 || chars > 24 || !nx || (pause && cur.length >= 2)) { groups.push(cur); cur = []; }
});
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
let html = "", js = "";
groups.forEach((g, gi) => {
  const start = Math.max(0, g[0].start - 0.06);
  const next = groups[gi + 1];
  const end = next ? Math.max(start + 0.3, next[0].start - 0.05) : 69.2;
  html += `    <div id="cg${gi}" class="cg">` + g.map((w, k) => {
    const clean = w.text.replace(/[,?!]+$/, "").replace(/\.$/, "");
    const n = norm(clean);
    const cls = KEY.has(n) ? " key" : ACCENT.has(n) ? " acc" : "";
    const handles = KEY.has(n) ? `<i class="hd a"></i><i class="hd b"></i><i class="hd c"></i><i class="hd d"></i>` : "";
    return `<span id="cw${gi}_${k}" class="cw${cls}"><span class="cb"></span>${handles}<span class="ct">${esc(clean)}</span></span>`;
  }).join(" ") + `</div>\n`;
  js += `      tl.set("#cg${gi}", { opacity: 1, visibility: "visible" }, ${start.toFixed(3)});\n`;
  g.forEach((w, k) => js += `      word("#cw${gi}_${k}", ${Math.max(start, w.start - 0.03).toFixed(3)});\n`);
  if (next) {
    js += `      tl.to("#cg${gi}", { opacity: 0, filter: "blur(8px)", y: -10, duration: 0.12, ease: "power2.in" }, ${(end - 0.12).toFixed(3)});\n`;
    js += `      tl.set("#cg${gi}", { opacity: 0, visibility: "hidden" }, ${end.toFixed(3)});\n`;
  }
});
const out = `<template>
  <style>
    #cap-root { position: absolute; inset: 0; color: #fff; }
    .cg { position: absolute; left: 140px; width: 800px; top: 300px; text-align: center; opacity: 0; visibility: hidden; font: 600 54px/1.15 "Outfit"; letter-spacing: -0.01em; }
    .cw { position: relative; display: inline-block; padding: 2px 6px; }
    .cw .ct { position: relative; }
    .cw.acc .ct { font-family: "Fraunces"; font-style: italic; font-weight: 700; color: #f6a982; }
    .cw .cb { position: absolute; inset: 0 0; background: rgba(53, 92, 255, 0.85); border: 2px solid #9db3ff; opacity: 0; }
    .cw .hd { position: absolute; width: 10px; height: 10px; background: #fff; border: 2px solid #355cff; opacity: 0; }
    .hd.a { left: -6px; top: -6px; } .hd.b { right: -6px; top: -6px; } .hd.c { left: -6px; bottom: -6px; } .hd.d { right: -6px; bottom: -6px; }
    .cw.key .ct { color: #fff; }
  </style>
  <div id="cap-root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-caption-zone>
${html}  </div>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });
      function word(sel, t) {
        tl.fromTo(sel, { opacity: 0, y: 14, filter: "blur(6px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.2, ease: "power2.out" }, t);
        const el = document.querySelector(sel);
        if (el.classList.contains("key")) {
          tl.fromTo(sel + " .cb", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.16, ease: "back.out(2)" }, t + 0.06);
          tl.fromTo(sel + " .hd", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.14, stagger: 0.02, ease: "back.out(3)" }, t + 0.1);
        }
      }
${js}      tl.set("#cap-root", { color: "#1f1a17" }, ${LIGHT[0]});
      tl.set("#cap-root", { color: "#ffffff" }, ${LIGHT[1]});
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
`;
fs.writeFileSync("compositions/captions.html", out);
console.log(groups.length, "groups");
