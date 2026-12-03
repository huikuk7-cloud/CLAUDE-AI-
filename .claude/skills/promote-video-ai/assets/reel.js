/* Claude reel (BM) — shared motion helpers + 2D canvas "example clips".
   Everything is a pure function of timeline time. Seeded PRNG only, no clock. */
(function () {
  const R = (window.REEL = {});

  // ---------- seeded random ----------
  R.rng = function (seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  // ---------- palette ----------
  R.C = {
    ground: "#f7efe5", ink: "#1f1a17", accent: "#f2662b", accentDeep: "#d94f17",
    card: "#ffffff", dark: "#1d1b22", mute: "#8a7f76", teal: "#18b5a4", sun: "#ffc93c",
  };

  // ---------- motion vocabulary ----------
  // per-word kinetic entrance: rise + blur + spring scale
  R.wordsIn = function (tl, sel, at, stagger, opts) {
    const o = Object.assign({ y: 46, blur: 10, dur: 0.42, ease: "back.out(2.2)" }, opts || {});
    tl.fromTo(sel, { opacity: 0, y: o.y, scale: 0.7, filter: `blur(${o.blur}px)` },
      { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: o.dur, ease: o.ease, stagger: stagger }, at);
  };
  // whole element arrives (long tail)
  R.popIn = function (tl, sel, at, opts) {
    const o = Object.assign({ from: 0.6, dur: 0.5, ease: "back.out(1.8)", y: 0, blur: 8 }, opts || {});
    tl.fromTo(sel, { opacity: 0, scale: o.from, y: o.y, filter: `blur(${o.blur}px)` },
      { opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: o.dur, ease: o.ease }, at);
  };
  R.slideIn = function (tl, sel, at, opts) {
    const o = Object.assign({ x: 0, y: 0, dur: 0.55, ease: "expo.out", blur: 12, rot: 0 }, opts || {});
    tl.fromTo(sel, { opacity: 0, x: o.x, y: o.y, rotation: o.rot, filter: `blur(${o.blur}px)` },
      { opacity: 1, x: 0, y: 0, rotation: 0, filter: "blur(0px)", duration: o.dur, ease: o.ease }, at);
  };
  R.blurOut = function (tl, sel, at, opts) {
    const o = Object.assign({ dur: 0.22, scale: 0.94, y: 0, x: 0 }, opts || {});
    tl.to(sel, { opacity: 0, scale: o.scale, x: o.x, y: o.y, filter: "blur(10px)", duration: o.dur, ease: "power3.in" }, at);
  };
  // underline / strike draw on an element's scaleX
  R.drawX = function (tl, sel, at, dur) {
    tl.fromTo(sel, { scaleX: 0 }, { scaleX: 1, duration: dur || 0.35, ease: "power3.out", transformOrigin: "0% 50%" }, at);
  };
  // count-up into textContent
  R.countUp = function (tl, el, from, to, at, dur, fmt) {
    const p = { v: from }, f = fmt || ((v) => Math.round(v).toString());
    el.textContent = f(from);
    tl.fromTo(p, { v: from }, { v: to, duration: dur, ease: "power2.out", onUpdate: () => (el.textContent = f(p.v)) }, at);
  };
  // typing into textContent (keeps a caret span outside)
  R.typeOn = function (tl, el, text, at, cps) {
    const p = { n: 0 };
    el.textContent = "";
    tl.fromTo(p, { n: 0 }, { n: text.length, duration: text.length / (cps || 22), ease: "none",
      onUpdate: () => (el.textContent = text.slice(0, Math.round(p.n))) }, at);
  };
  // drive a canvas from scene time
  R.canvasClock = function (tl, dur, draw) {
    const p = { t: 0 };
    draw(0);
    tl.fromTo(p, { t: 0 }, { t: dur, duration: dur, ease: "none", onUpdate: () => draw(p.t) }, 0);
  };

  // ---------- canvas helpers ----------
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
  function circ(ctx, x, y, r) { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); }
  const TAU = Math.PI * 2;

  // ===== MINI 1: koi pond (top-down, bright) =====
  R.koi = function (ctx, W, H, t) {
    const g = ctx.createRadialGradient(W * 0.5, H * 0.45, 10, W * 0.5, H * 0.5, W * 0.8);
    g.addColorStop(0, "#43d3f0"); g.addColorStop(0.6, "#1aa6dc"); g.addColorStop(1, "#0a6fb8");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // caustic light network
    ctx.save(); ctx.globalAlpha = 0.22; ctx.strokeStyle = "#e9fdff"; ctx.lineWidth = W * 0.006;
    for (let i = 0; i < 9; i++) for (let j = 0; j < 7; j++) {
      const cx = (i + 0.5 + 0.18 * Math.sin(t * 0.9 + j * 1.7 + i)) * W / 8;
      const cy = (j + 0.5 + 0.18 * Math.cos(t * 0.8 + i * 1.3)) * H / 6;
      ctx.beginPath();
      for (let k = 0; k <= 6; k++) {
        const a = k / 6 * TAU + 0.3 * Math.sin(t + i + j);
        const rad = W * (0.07 + 0.012 * Math.sin(t * 1.4 + k + i * j));
        const px = cx + Math.cos(a) * rad, py = cy + Math.sin(a) * rad;
        k ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
      }
      ctx.stroke();
    }
    ctx.restore();
    // ripples
    for (let k = 0; k < 3; k++) {
      const ph = ((t * 0.45 + k / 3) % 1);
      ctx.strokeStyle = `rgba(255,255,255,${0.55 * (1 - ph)})`; ctx.lineWidth = W * 0.005;
      circ(ctx, W * 0.66, H * 0.42, W * (0.05 + ph * 0.32)); ctx.stroke();
    }
    // lily pads
    const pads = [[0.18, 0.22, 0.12], [0.85, 0.78, 0.14], [0.12, 0.8, 0.09], [0.9, 0.18, 0.08]];
    pads.forEach(([x, y, r], i) => {
      const bob = Math.sin(t * 1.2 + i) * W * 0.004;
      ctx.save(); ctx.translate(W * x, H * y + bob); ctx.rotate(i * 1.3 + Math.sin(t * 0.5 + i) * 0.05);
      ctx.fillStyle = "rgba(0,40,70,0.18)"; ctx.beginPath(); ctx.ellipse(W * 0.01, W * 0.015, W * r, W * r * 0.95, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = i % 2 ? "#3fbf5a" : "#58d16b";
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, W * r, 0.25, TAU - 0.05); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = "rgba(255,255,255,0.25)"; ctx.lineWidth = W * 0.003;
      for (let v = 0; v < 6; v++) { ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(v + 0.6) * W * r * 0.85, Math.sin(v + 0.6) * W * r * 0.85); ctx.stroke(); }
      ctx.restore();
    });
    // lotus
    ctx.save(); ctx.translate(W * 0.66, H * 0.42);
    for (let layer = 0; layer < 2; layer++) for (let p = 0; p < 8; p++) {
      ctx.save(); ctx.rotate(p / 8 * TAU + layer * 0.39 + Math.sin(t * 0.6) * 0.03);
      ctx.fillStyle = layer ? "#ffd0e4" : "#ff8fbf";
      ctx.beginPath(); ctx.ellipse(0, -W * (layer ? 0.045 : 0.06), W * 0.025, W * (layer ? 0.045 : 0.06), 0, 0, TAU); ctx.fill();
      ctx.restore();
    }
    ctx.fillStyle = "#ffd23f"; circ(ctx, 0, 0, W * 0.022); ctx.fill(); ctx.restore();
    // koi
    const fish = [
      { r: 0.3, sp: 0.55, ph: 0, c: ["#ff7a1a", "#ffffff"], s: 1 },
      { r: 0.22, sp: -0.7, ph: 2, c: ["#ffffff", "#ff4d2e"], s: 0.85 },
      { r: 0.36, sp: 0.42, ph: 4, c: ["#ffb12e", "#ff7a1a"], s: 0.9 },
    ];
    fish.forEach((f, i) => {
      const a = f.ph + t * f.sp;
      const x = W * 0.5 + Math.cos(a) * W * f.r, y = H * 0.5 + Math.sin(a) * H * f.r * 0.8;
      const dir = a + (f.sp > 0 ? Math.PI / 2 : -Math.PI / 2);
      const L = W * 0.16 * f.s;
      ctx.save(); ctx.translate(x, y); ctx.rotate(dir);
      ctx.fillStyle = "rgba(0,40,80,0.2)"; ctx.beginPath(); ctx.ellipse(W * 0.012, W * 0.02, L * 0.2, L * 0.5, 0, 0, TAU); ctx.fill();
      const wag = Math.sin(t * 9 + i * 2) * 0.35;
      ctx.save(); ctx.translate(0, L * 0.45); ctx.rotate(wag);
      ctx.fillStyle = f.c[0]; ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(-L * 0.25, L * 0.35, -L * 0.18, L * 0.42); ctx.lineTo(0, L * 0.22); ctx.lineTo(L * 0.18, L * 0.42); ctx.quadraticCurveTo(L * 0.25, L * 0.35, 0, 0); ctx.fill();
      ctx.restore();
      ctx.fillStyle = f.c[0]; ctx.beginPath(); ctx.ellipse(0, 0, L * 0.17, L * 0.5, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = f.c[1];
      ctx.beginPath(); ctx.ellipse(-L * 0.04, -L * 0.12, L * 0.09, L * 0.16, 0.3, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.ellipse(L * 0.05, L * 0.18, L * 0.08, L * 0.12, -0.3, 0, TAU); ctx.fill();
      ctx.fillStyle = "#1a1a2e"; circ(ctx, -L * 0.07, -L * 0.4, L * 0.025); ctx.fill(); circ(ctx, L * 0.07, -L * 0.4, L * 0.025); ctx.fill();
      ctx.restore();
    });
  };

  // ===== MINI 2: bedtime story (moonlit hill, cosy house, stars) =====
  R.bedtime = function (ctx, W, H, t) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#2b2a8c"); g.addColorStop(0.6, "#5a4fcf"); g.addColorStop(1, "#ff9ec7");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    const r = R.rng(11);
    for (let i = 0; i < 60; i++) {
      const x = r() * W, y = r() * H * 0.6, s = r() * 2.2 + 0.8, ph = r() * 6;
      ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 2.4 + ph);
      ctx.fillStyle = "#fff8d6"; circ(ctx, x, y, s * W / 500); ctx.fill();
    }
    ctx.globalAlpha = 1;
    // moon with glow
    const mx = W * 0.75, my = H * 0.22 + Math.sin(t * 0.6) * H * 0.01;
    const mg = ctx.createRadialGradient(mx, my, 0, mx, my, W * 0.25);
    mg.addColorStop(0, "rgba(255,240,180,0.55)"); mg.addColorStop(1, "rgba(255,240,180,0)");
    ctx.fillStyle = mg; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "#fff3c4"; circ(ctx, mx, my, W * 0.09); ctx.fill();
    ctx.fillStyle = "#5048c4"; circ(ctx, mx + W * 0.04, my - W * 0.025, W * 0.08); ctx.fill();
    // hills
    ctx.fillStyle = "#3d2f9e"; ctx.beginPath(); ctx.moveTo(0, H * 0.72); ctx.quadraticCurveTo(W * 0.3, H * 0.55, W * 0.62, H * 0.7); ctx.quadraticCurveTo(W * 0.85, H * 0.78, W, H * 0.68); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
    ctx.fillStyle = "#2a1f7a"; ctx.beginPath(); ctx.moveTo(0, H * 0.86); ctx.quadraticCurveTo(W * 0.5, H * 0.74, W, H * 0.88); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
    // house
    const hx = W * 0.3, hy = H * 0.58;
    ctx.fillStyle = "#ffe1b8"; rr(ctx, hx - W * 0.09, hy, W * 0.18, H * 0.16, W * 0.01); ctx.fill();
    ctx.fillStyle = "#ff6b6b"; ctx.beginPath(); ctx.moveTo(hx - W * 0.12, hy + 2); ctx.lineTo(hx, hy - H * 0.1); ctx.lineTo(hx + W * 0.12, hy + 2); ctx.fill();
    const lit = 0.75 + 0.25 * Math.sin(t * 3.1);
    ctx.fillStyle = `rgba(255,214,90,${lit})`; rr(ctx, hx - W * 0.055, hy + H * 0.035, W * 0.045, H * 0.045, 4); ctx.fill();
    rr(ctx, hx + W * 0.012, hy + H * 0.035, W * 0.045, H * 0.045, 4); ctx.fill();
    ctx.fillStyle = "#7a4b2a"; rr(ctx, hx - W * 0.02, hy + H * 0.1, W * 0.04, H * 0.06, 3); ctx.fill();
    // floating "Zzz"
    ctx.font = `800 ${W * 0.05}px Outfit`; ctx.fillStyle = "#fff8d6";
    for (let k = 0; k < 3; k++) {
      const ph = (t * 0.5 + k / 3) % 1;
      ctx.globalAlpha = Math.sin(ph * Math.PI);
      ctx.fillText("z", hx + W * 0.07 + ph * W * 0.12, hy - H * 0.04 - ph * H * 0.18);
    }
    ctx.globalAlpha = 1;
    // shooting star
    const sp = (t * 0.35) % 1;
    if (sp < 0.3) {
      const u = sp / 0.3, sx = W * (0.1 + u * 0.5), sy = H * (0.08 + u * 0.15);
      const gr = ctx.createLinearGradient(sx - W * 0.12, sy - H * 0.04, sx, sy);
      gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(1, "rgba(255,255,255,0.95)");
      ctx.strokeStyle = gr; ctx.lineWidth = W * 0.006; ctx.beginPath(); ctx.moveTo(sx - W * 0.12, sy - H * 0.04); ctx.lineTo(sx, sy); ctx.stroke();
    }
  };

  // ===== MINI 3: cartoon (bouncy blob friends in a sunny meadow) =====
  R.cartoon = function (ctx, W, H, t) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#7fd6ff"); g.addColorStop(1, "#c9f1ff");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // sun with rotating rays
    ctx.save(); ctx.translate(W * 0.82, H * 0.2); ctx.rotate(t * 0.6);
    ctx.fillStyle = "#ffd23f";
    for (let i = 0; i < 12; i++) { ctx.rotate(TAU / 12); ctx.beginPath(); ctx.moveTo(W * 0.08, -W * 0.015); ctx.lineTo(W * 0.13, 0); ctx.lineTo(W * 0.08, W * 0.015); ctx.fill(); }
    circ(ctx, 0, 0, W * 0.07); ctx.fill(); ctx.restore();
    // clouds drifting
    [[0.2, 0.18, 1], [0.55, 0.12, 0.7]].forEach(([x, y, s], i) => {
      const cx = ((x + t * 0.03 * (i + 1)) % 1.3) * W - W * 0.1, cy = H * y;
      ctx.fillStyle = "#ffffff";
      [[0, 0, 0.06], [0.06, 0.01, 0.05], [-0.06, 0.015, 0.045], [0.02, -0.03, 0.05]].forEach(([dx, dy, r]) => { circ(ctx, cx + dx * W * s, cy + dy * W * s, r * W * s); ctx.fill(); });
    });
    // meadow
    ctx.fillStyle = "#6fdc5c"; ctx.beginPath(); ctx.moveTo(0, H * 0.66); ctx.quadraticCurveTo(W * 0.5, H * 0.58, W, H * 0.68); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
    ctx.fillStyle = "#4cc94a"; ctx.beginPath(); ctx.moveTo(0, H * 0.82); ctx.quadraticCurveTo(W * 0.4, H * 0.76, W, H * 0.84); ctx.lineTo(W, H); ctx.lineTo(0, H); ctx.fill();
    // flowers
    const fr = R.rng(5);
    for (let i = 0; i < 14; i++) {
      const x = fr() * W, y = H * (0.72 + fr() * 0.22), c = ["#ff6fae", "#fff36b", "#ffffff"][i % 3];
      const sw = Math.sin(t * 2 + i) * 0.15;
      ctx.save(); ctx.translate(x, y); ctx.rotate(sw);
      ctx.fillStyle = c; for (let p = 0; p < 5; p++) { circ(ctx, Math.cos(p / 5 * TAU) * W * 0.012, Math.sin(p / 5 * TAU) * W * 0.012, W * 0.01); ctx.fill(); }
      ctx.fillStyle = "#ff9f1a"; circ(ctx, 0, 0, W * 0.008); ctx.fill(); ctx.restore();
    }
    // blob friends bouncing (squash & stretch)
    const friends = [{ x: 0.3, c: "#ff6b8a", ph: 0, s: 1 }, { x: 0.62, c: "#8a6bff", ph: 1.2, s: 0.8 }];
    friends.forEach((f) => {
      const b = Math.abs(Math.sin(t * 3.2 + f.ph));
      const ground = H * 0.74, hop = b * H * 0.16 * f.s;
      const sq = 1 + (1 - b) * 0.25 * (b < 0.25 ? 1 : 0);
      const x = W * f.x, y = ground - hop, r = W * 0.1 * f.s;
      ctx.fillStyle = "rgba(0,80,0,0.2)"; ctx.beginPath(); ctx.ellipse(x, ground + r * 0.9, r * (1 - b * 0.4), r * 0.18, 0, 0, TAU); ctx.fill();
      ctx.save(); ctx.translate(x, y); ctx.scale(sq, 1 / sq);
      ctx.fillStyle = f.c; ctx.beginPath(); ctx.ellipse(0, 0, r, r * 0.92, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = "rgba(255,255,255,0.35)"; ctx.beginPath(); ctx.ellipse(-r * 0.35, -r * 0.4, r * 0.25, r * 0.15, -0.5, 0, TAU); ctx.fill();
      ctx.fillStyle = "#fff"; circ(ctx, -r * 0.3, -r * 0.1, r * 0.22); ctx.fill(); circ(ctx, r * 0.3, -r * 0.1, r * 0.22); ctx.fill();
      ctx.fillStyle = "#1f1a17"; circ(ctx, -r * 0.26, -r * 0.06, r * 0.11); ctx.fill(); circ(ctx, r * 0.34, -r * 0.06, r * 0.11); ctx.fill();
      ctx.strokeStyle = "#1f1a17"; ctx.lineWidth = r * 0.08; ctx.lineCap = "round";
      ctx.beginPath(); ctx.arc(0, r * 0.2, r * 0.25, 0.2, Math.PI - 0.2); ctx.stroke();
      ctx.fillStyle = "#ff9fb0"; circ(ctx, -r * 0.55, r * 0.15, r * 0.1); ctx.fill(); circ(ctx, r * 0.55, r * 0.15, r * 0.1); ctx.fill();
      ctx.restore();
    });
  };

  // ===== MINI 4/5: short film — same character, two moods =====
  function filmChar(ctx, W, H, x, y, s, t, mood) {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    const breathe = Math.sin(t * 2) * 2;
    // body (hoodie)
    ctx.fillStyle = mood ? "#3a5bd9" : "#ff8a3d";
    ctx.beginPath(); ctx.moveTo(-70, 150); ctx.quadraticCurveTo(-75, 20 + breathe, 0, 15 + breathe); ctx.quadraticCurveTo(75, 20 + breathe, 70, 150); ctx.fill();
    // head
    ctx.fillStyle = "#f2b48a"; circ(ctx, 0, -35 + breathe, 48); ctx.fill();
    ctx.fillStyle = "#2b1d18"; ctx.beginPath(); ctx.arc(0, -45 + breathe, 50, Math.PI, TAU); ctx.fill();
    // eyes (blink)
    const blink = (t % 3.2) < 0.12 ? 0.15 : 1;
    ctx.fillStyle = "#2b1d18";
    ctx.beginPath(); ctx.ellipse(-17, -30 + breathe, 5, 7 * blink, 0, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.ellipse(17, -30 + breathe, 5, 7 * blink, 0, 0, TAU); ctx.fill();
    ctx.strokeStyle = "#2b1d18"; ctx.lineWidth = 4; ctx.lineCap = "round";
    ctx.beginPath(); mood ? ctx.arc(0, -2 + breathe, 10, Math.PI + 0.4, TAU - 0.4) : ctx.arc(0, -16 + breathe, 12, 0.3, Math.PI - 0.3); ctx.stroke();
    ctx.restore();
  }
  R.filmWarm = function (ctx, W, H, t) {
    const g = ctx.createLinearGradient(0, 0, W, H);
    g.addColorStop(0, "#ffd9a0"); g.addColorStop(1, "#ff9a62");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // window with sun beams
    ctx.fillStyle = "#fff4d6"; rr(ctx, W * 0.06, H * 0.1, W * 0.3, H * 0.5, 10); ctx.fill();
    ctx.strokeStyle = "#e07b3c"; ctx.lineWidth = W * 0.012; ctx.beginPath(); ctx.moveTo(W * 0.21, H * 0.1); ctx.lineTo(W * 0.21, H * 0.6); ctx.moveTo(W * 0.06, H * 0.35); ctx.lineTo(W * 0.36, H * 0.35); ctx.stroke();
    ctx.save(); ctx.globalAlpha = 0.25 + 0.08 * Math.sin(t * 1.5); ctx.fillStyle = "#fffbe8";
    ctx.beginPath(); ctx.moveTo(W * 0.36, H * 0.1); ctx.lineTo(W * 0.85, H * 0.75); ctx.lineTo(W * 0.6, H * 0.95); ctx.lineTo(W * 0.36, H * 0.6); ctx.fill(); ctx.restore();
    // dust motes
    const r = R.rng(21);
    for (let i = 0; i < 18; i++) { const x = W * (0.4 + r() * 0.4), y = H * ((r() + t * 0.05 * (0.5 + r())) % 1); ctx.fillStyle = "rgba(255,255,255,0.7)"; circ(ctx, x, y, W * 0.004); ctx.fill(); }
    filmChar(ctx, W, H, W * 0.6, H * 0.62, W / 620, t, 0);
    // desk + glowing gift box
    ctx.fillStyle = "#8a4b2c"; ctx.fillRect(0, H * 0.82, W, H * 0.18);
    const bx = W * 0.6, by = H * 0.76, glow = 0.6 + 0.4 * Math.sin(t * 4);
    const bg = ctx.createRadialGradient(bx, by, 0, bx, by, W * 0.2); bg.addColorStop(0, `rgba(255,236,150,${glow})`); bg.addColorStop(1, "rgba(255,236,150,0)");
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    ctx.fillStyle = "#ffcf5a"; rr(ctx, bx - W * 0.07, by - H * 0.02, W * 0.14, H * 0.08, 6); ctx.fill();
    ctx.fillStyle = "#ff5d73"; ctx.fillRect(bx - W * 0.01, by - H * 0.02, W * 0.02, H * 0.08);
  };
  R.filmRain = function (ctx, W, H, t) {
    const g = ctx.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, "#2d3a8c"); g.addColorStop(1, "#1a7fb8");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    // city silhouettes with lit windows
    const r = R.rng(9);
    for (let i = 0; i < 8; i++) {
      const bw = W * (0.08 + r() * 0.08), bh = H * (0.25 + r() * 0.35), x = i * W / 7 - W * 0.04;
      ctx.fillStyle = "#24306e"; ctx.fillRect(x, H * 0.75 - bh, bw, bh);
      for (let k = 0; k < 6; k++) { if (r() > 0.5) { ctx.fillStyle = "#ffd36b"; ctx.fillRect(x + bw * 0.2, H * 0.75 - bh + k * bh / 6 + 6, bw * 0.2, bh / 14); } }
    }
    ctx.fillStyle = "#1b2556"; ctx.fillRect(0, H * 0.75, W, H * 0.25);
    filmChar(ctx, W, H, W * 0.5, H * 0.66, W / 620, t, 1);
    // umbrella
    ctx.fillStyle = "#ff5d73"; ctx.beginPath(); ctx.arc(W * 0.5, H * 0.42, W * 0.2, Math.PI, TAU); ctx.fill();
    ctx.strokeStyle = "#e8e8f0"; ctx.lineWidth = W * 0.008; ctx.beginPath(); ctx.moveTo(W * 0.5, H * 0.42); ctx.lineTo(W * 0.5, H * 0.62); ctx.stroke();
    // rain streaks
    ctx.strokeStyle = "rgba(200,230,255,0.6)"; ctx.lineWidth = W * 0.004;
    const rr2 = R.rng(3);
    for (let i = 0; i < 70; i++) {
      const x = rr2() * W * 1.2, sp = 0.8 + rr2() * 0.6, y = ((rr2() + t * sp) % 1) * H * 1.1 - H * 0.05;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - W * 0.02, y + H * 0.05); ctx.stroke();
    }
    // puddle ripples
    for (let k = 0; k < 3; k++) { const ph = (t * 0.8 + k / 3) % 1; ctx.strokeStyle = `rgba(200,230,255,${0.6 * (1 - ph)})`; ctx.beginPath(); ctx.ellipse(W * (0.2 + k * 0.3), H * 0.9, W * 0.06 * ph + 4, H * 0.012 * ph + 2, 0, 0, TAU); ctx.stroke(); }
  };

  // ===== MINI 6: rocket in space (for the style fan) =====
  R.space = function (ctx, W, H, t) {
    const g = ctx.createRadialGradient(W * 0.3, H * 0.3, 0, W * 0.5, H * 0.5, W);
    g.addColorStop(0, "#ff5fa2"); g.addColorStop(0.45, "#7a3cff"); g.addColorStop(1, "#1a1360");
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    const r = R.rng(31);
    for (let i = 0; i < 50; i++) { const x = (r() * W - t * 40 * (0.3 + r())) % W; ctx.fillStyle = "#fff"; ctx.globalAlpha = 0.4 + r() * 0.6; circ(ctx, (x + W) % W, r() * H, W * 0.004); ctx.fill(); }
    ctx.globalAlpha = 1;
    ctx.fillStyle = "#ffcf5a"; circ(ctx, W * 0.78, H * 0.75, W * 0.16); ctx.fill();
    ctx.strokeStyle = "#ff8a3d"; ctx.lineWidth = W * 0.02; ctx.beginPath(); ctx.ellipse(W * 0.78, H * 0.75, W * 0.26, W * 0.06, -0.3, 0, TAU); ctx.stroke();
    ctx.save(); ctx.translate(W * 0.38, H * 0.45 + Math.sin(t * 2) * H * 0.03); ctx.rotate(0.6);
    ctx.fillStyle = "#ff8a3d"; ctx.beginPath(); ctx.moveTo(-W * 0.04, H * 0.12); ctx.lineTo(0, H * 0.2 + Math.sin(t * 20) * H * 0.02); ctx.lineTo(W * 0.04, H * 0.12); ctx.fill();
    ctx.fillStyle = "#f4f4ff"; ctx.beginPath(); ctx.ellipse(0, 0, W * 0.06, H * 0.14, 0, 0, TAU); ctx.fill();
    ctx.fillStyle = "#4fd1ff"; circ(ctx, 0, -H * 0.03, W * 0.025); ctx.fill();
    ctx.restore();
  };

  R.MINIS = { koi: R.koi, bedtime: R.bedtime, cartoon: R.cartoon, filmWarm: R.filmWarm, filmRain: R.filmRain, space: R.space };

  // draw every <canvas data-mini="name"> inside root at time t
  R.minis = function (tl, root, dur, speed) {
    const list = Array.from(root.querySelectorAll("canvas[data-mini]")).map((cv) => ({ cv, ctx: cv.getContext("2d"), fn: R.MINIS[cv.dataset.mini], off: +(cv.dataset.off || 0) }));
    R.canvasClock(tl, dur, (t) => list.forEach((m) => m.fn(m.ctx, m.cv.width, m.cv.height, (t + m.off) * (speed || 1))));
  };
})();
