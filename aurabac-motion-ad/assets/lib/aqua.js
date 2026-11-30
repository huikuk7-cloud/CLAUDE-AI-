/* VGC · Aurabac — shared helpers for every scene.
   Everything drawn here is a pure function of scene-local time t (seconds).
   No Math.random, no clock: seeded PRNG only. */
(function () {
  // ---------- Swiss grid: 1080x1920, 12 columns, 4% margins ----------
  const W = 1080, H = 1920;
  const MX = W * 0.04, MY = H * 0.04;          // 43.2 / 76.8
  const COL = (W - 2 * MX) / 12;               // 82.8
  const ROW = (H - 2 * MY) / 24;               // 73.6 (24 baseline rows)
  const col = (n) => MX + COL * n;
  const row = (n) => MY + ROW * n;

  // ---------- the one snap curve: cubic-bezier(.7,0,.2,1) ----------
  function bezier(x1, y1, x2, y2) {
    const bx = (u) => 3 * (1 - u) * (1 - u) * u * x1 + 3 * (1 - u) * u * u * x2 + u * u * u;
    const by = (u) => 3 * (1 - u) * (1 - u) * u * y1 + 3 * (1 - u) * u * u * y2 + u * u * u;
    return (p) => {
      if (p <= 0) return 0;
      if (p >= 1) return 1;
      let lo = 0, hi = 1, u = p;
      for (let i = 0; i < 28; i++) {
        if (bx(u) < p) lo = u; else hi = u;
        u = (lo + hi) / 2;
      }
      return by(u);
    };
  }
  const SNAP = bezier(0.7, 0, 0.2, 1);
  const LINEAR = "none";

  // ramp helpers for canvas state (pure functions of t)
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  const lin = (t, a, b) => clamp01((t - a) / (b - a));
  const snap = (t, a, b) => SNAP(lin(t, a, b));

  // mulberry32
  function prng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function table(seed, n, fields) {
    const r = prng(seed), out = [];
    for (let i = 0; i < n; i++) { const o = {}; for (const f of fields) o[f] = r(); out.push(o); }
    return out;
  }

  // ---------- GSAP motion vocabulary ----------
  // Clip reveal of a masked line: inner span travels from below its mask.
  function lineIn(tl, el, at, dur = 0.45) {
    tl.fromTo(el, { yPercent: 105 }, { yPercent: 0, duration: dur, ease: SNAP }, at);
  }
  // Wipe: clip-path inset reveal. dir = 'right' (grows left→right), 'left', 'up', 'down'
  function wipe(tl, el, at, dir = "right", dur = 0.5) {
    const from = {
      right: "inset(0% 100% 0% 0%)", left: "inset(0% 0% 0% 100%)",
      up: "inset(100% 0% 0% 0%)", down: "inset(0% 0% 100% 0%)",
    }[dir];
    tl.fromTo(el, { clipPath: from }, { clipPath: "inset(0% 0% 0% 0%)", duration: dur, ease: SNAP }, at);
  }
  // Lines drawn at linear speed (scaleX/scaleY on a hairline div, or SVG stroke)
  function drawX(tl, el, at, dur) {
    tl.fromTo(el, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, duration: dur, ease: LINEAR }, at);
  }
  function drawY(tl, el, at, dur) {
    tl.fromTo(el, { scaleY: 0, transformOrigin: "50% 0%" }, { scaleY: 1, duration: dur, ease: LINEAR }, at);
  }
  function drawPath(tl, el, at, dur) {
    const len = el.getTotalLength();
    el.style.strokeDasharray = len;
    tl.fromTo(el, { strokeDashoffset: len }, { strokeDashoffset: 0, duration: dur, ease: LINEAR }, at);
  }
  // Hard cut inside a scene: instant visibility flip on a child (never on a .clip)
  function cutOn(tl, el, at) { tl.set(el, { visibility: "visible" }, at); tl.set(el, { visibility: "hidden" }, 0); }
  function cutOff(tl, el, at) { tl.set(el, { visibility: "hidden" }, at); }
  // Snap move to grid coordinates
  function snapTo(tl, el, vars, at, dur = 0.5) { tl.to(el, Object.assign({ duration: dur, ease: SNAP }, vars), at); }
  // Canvas driven from the scene timeline (seek-safe): draw(tLocal)
  function canvasClock(tl, duration, draw) {
    const clock = { t: 0 };
    tl.fromTo(clock, { t: 0 }, { t: duration, duration, ease: LINEAR, onUpdate: () => draw(clock.t) }, 0);
    draw(0);
  }

  // ---------- palette ----------
  const C = {
    paper: "#f5f2ea", ink: "#111111", red: "#e63323",
    water: "#2a8fe4", waterDeep: "#1f78c8", surface: "#bfe3ff",
    plantA: "#2fbf71", plantB: "#1e9a58",
    murk: "120,112,66", toxic: "17,17,17",
  };
  const FISH = {
    orange: { body: "#ff8a1e", fin: "#ff6a00", stripe: "#ffffff" },
    yellow: { body: "#ffd23f", fin: "#ffb000", stripe: "#ffffff" },
    pink:   { body: "#ff6fa8", fin: "#ff3d8b", stripe: "#ffffff" },
  };

  // ---------- fish ----------
  function drawFish(ctx, x, y, s, dir, pal, t, ph, mood = 1) {
    ctx.save();
    ctx.translate(x, y + Math.sin(t * 2.2 + ph) * 5 * s);
    ctx.scale(dir * s, s);
    ctx.lineJoin = "round"; ctx.lineCap = "round";
    ctx.strokeStyle = C.ink; ctx.lineWidth = 3.2;
    const wag = Math.sin(t * 9 + ph) * 0.32;
    // tail
    ctx.save(); ctx.translate(-42, 0); ctx.rotate(wag);
    ctx.beginPath(); ctx.moveTo(4, 0);
    ctx.quadraticCurveTo(-18, -34, -40, -32); ctx.quadraticCurveTo(-28, 0, -40, 32);
    ctx.quadraticCurveTo(-18, 34, 4, 0); ctx.closePath();
    ctx.fillStyle = pal.fin; ctx.fill(); ctx.stroke(); ctx.restore();
    // dorsal fin
    ctx.beginPath(); ctx.moveTo(-24, -28); ctx.quadraticCurveTo(-4, -64, 22, -30); ctx.closePath();
    ctx.fillStyle = pal.fin; ctx.fill(); ctx.stroke();
    // belly fin
    ctx.beginPath(); ctx.moveTo(-10, 30); ctx.quadraticCurveTo(2, 50, 14, 30); ctx.closePath();
    ctx.fill(); ctx.stroke();
    // body
    ctx.beginPath(); ctx.ellipse(0, 0, 50, 36, 0, 0, Math.PI * 2);
    ctx.fillStyle = pal.body; ctx.fill();
    // stripes clipped to body
    ctx.save(); ctx.clip();
    ctx.fillStyle = pal.stripe;
    ctx.fillRect(-22, -40, 11, 80); ctx.fillRect(6, -40, 9, 80);
    ctx.strokeStyle = C.ink; ctx.lineWidth = 2;
    for (const sx of [-22, -11, 6, 15]) { ctx.beginPath(); ctx.moveTo(sx, -40); ctx.lineTo(sx, 40); ctx.stroke(); }
    ctx.restore();
    ctx.beginPath(); ctx.ellipse(0, 0, 50, 36, 0, 0, Math.PI * 2);
    ctx.strokeStyle = C.ink; ctx.lineWidth = 3.2; ctx.stroke();
    // pectoral fin (flaps)
    ctx.save(); ctx.translate(2, 10); ctx.rotate(0.5 + Math.sin(t * 7 + ph) * 0.35);
    ctx.beginPath(); ctx.ellipse(-8, 0, 12, 6, 0, 0, Math.PI * 2);
    ctx.fillStyle = pal.fin; ctx.fill(); ctx.stroke(); ctx.restore();
    // cheek
    ctx.beginPath(); ctx.arc(34, 12, 6, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(255,110,150,0.65)"; ctx.fill();
    // eye — big, friendly
    ctx.beginPath(); ctx.arc(28, -9, 14, 0, Math.PI * 2);
    ctx.fillStyle = "#ffffff"; ctx.fill(); ctx.lineWidth = 2.6; ctx.stroke();
    ctx.beginPath(); ctx.arc(31, -8, 7.5, 0, Math.PI * 2); ctx.fillStyle = C.ink; ctx.fill();
    ctx.beginPath(); ctx.arc(33.5, -11, 3, 0, Math.PI * 2); ctx.fillStyle = "#ffffff"; ctx.fill();
    if (mood < 0.5) { // droopy eyelid when the water is bad
      ctx.save(); ctx.beginPath(); ctx.arc(28, -9, 14, 0, Math.PI * 2); ctx.clip();
      ctx.fillStyle = pal.body; ctx.fillRect(10, -26, 36, 16);
      ctx.beginPath(); ctx.moveTo(12, -10); ctx.lineTo(44, -10); ctx.lineWidth = 2.6; ctx.stroke();
      ctx.restore();
    }
    // mouth
    ctx.beginPath(); ctx.lineWidth = 3;
    if (mood >= 0.5) ctx.arc(42, 6, 7, 0.15 * Math.PI, 0.85 * Math.PI);
    else ctx.arc(42, 16, 6, 1.2 * Math.PI, 1.8 * Math.PI);
    ctx.stroke();
    ctx.restore();
  }

  // ---------- aquarium ----------
  const STONES = table(11, 70, ["x", "y", "r", "c"]);
  const PLANTS = table(23, 7, ["x", "h", "p", "c"]);
  const SPECKS = table(37, 220, ["x", "y", "r", "v", "p"]);
  const FALL = table(41, 46, ["x", "v", "p", "k"]);
  const PILE = table(53, 90, ["x", "y", "k", "r"]);
  const BUBBLES = table(67, 14, ["x", "v", "p", "r"]);
  const WISPS = table(79, 16, ["x", "v", "p", "r"]);
  const STONE_COLS = ["#f5f2ea", "#e8c79a", "#c9a57a", "#9bb3c9", "#d9d4c7"];

  function drawWater(ctx, w, h, p, t) {
    const sandTop = h * 0.86;
    // water
    ctx.fillStyle = C.water; ctx.fillRect(0, 0, w, h);
    // flat light shafts
    ctx.fillStyle = "rgba(255,255,255,0.10)";
    for (let i = 0; i < 3; i++) {
      const x0 = w * (0.12 + i * 0.3) + Math.sin(t * 0.5 + i) * 10;
      ctx.beginPath(); ctx.moveTo(x0, 0); ctx.lineTo(x0 + w * 0.09, 0);
      ctx.lineTo(x0 + w * 0.2, sandTop); ctx.lineTo(x0 + w * 0.13, sandTop); ctx.closePath(); ctx.fill();
    }
    // plants
    PLANTS.forEach((pl, i) => {
      const bx = w * (0.04 + pl.x * 0.92), ph = pl.p * 6, hh = h * (0.25 + pl.h * 0.3);
      ctx.fillStyle = pl.c > 0.5 ? C.plantA : C.plantB;
      for (let b = -1; b <= 1; b++) {
        const sway = Math.sin(t * 1.4 + ph + b) * 14;
        ctx.beginPath(); ctx.moveTo(bx + b * 10 - 7, sandTop + 4);
        ctx.quadraticCurveTo(bx + b * 18 + sway, sandTop - hh * 0.55, bx + b * 22 + sway * 1.6, sandTop - hh * (0.8 + 0.15 * b * b));
        ctx.quadraticCurveTo(bx + b * 18 + sway + 9, sandTop - hh * 0.5, bx + b * 10 + 7, sandTop + 4);
        ctx.closePath(); ctx.fill();
      }
    });
    // gravel
    ctx.fillStyle = "#cdb48f"; ctx.fillRect(0, sandTop, w, h - sandTop);
    STONES.forEach((s) => {
      ctx.beginPath();
      ctx.ellipse(s.x * w, sandTop + 8 + s.y * (h - sandTop - 10), 9 + s.r * 14, 6 + s.r * 9, 0, 0, Math.PI * 2);
      ctx.fillStyle = STONE_COLS[Math.floor(s.c * STONE_COLS.length)]; ctx.fill();
    });
    // waste pile (food + droppings) grows with p.waste
    const nPile = Math.floor((p.waste || 0) * PILE.length);
    for (let i = 0; i < nPile; i++) {
      const q = PILE[i];
      const px = w * (0.06 + q.x * 0.88), py = sandTop + 2 + q.y * 22 - (i / PILE.length) * 14;
      ctx.beginPath();
      if (q.k > 0.5) { ctx.arc(px, py, 6 + q.r * 4, 0, Math.PI * 2); ctx.fillStyle = "#b5651d"; }
      else { ctx.ellipse(px, py, 11 + q.r * 6, 5, q.r * 2, 0, Math.PI * 2); ctx.fillStyle = "#5a3b1e"; }
      ctx.fill();
    }
    // falling waste
    if (p.falling > 0) {
      const n = Math.floor(p.falling * FALL.length);
      for (let i = 0; i < n; i++) {
        const f = FALL[i];
        const y = ((t * (0.12 + f.v * 0.1) + f.p) % 1) * sandTop;
        const x = w * (0.08 + f.x * 0.84) + Math.sin(t * 2 + i) * 6;
        ctx.beginPath();
        if (f.k > 0.5) { ctx.arc(x, y, 6, 0, Math.PI * 2); ctx.fillStyle = "#b5651d"; }
        else { ctx.ellipse(x, y, 10, 4.5, 0.6, 0, Math.PI * 2); ctx.fillStyle = "#5a3b1e"; }
        ctx.fill();
      }
    }
  }

  function drawOverlays(ctx, w, h, p, t) {
    // bubbles (clear water only reads them)
    ctx.strokeStyle = "rgba(255,255,255,0.85)"; ctx.lineWidth = 3;
    BUBBLES.forEach((b) => {
      const y = h * 0.86 - ((t * (0.08 + b.v * 0.08) + b.p) % 1) * h * 0.82;
      ctx.beginPath(); ctx.arc(w * (0.1 + b.x * 0.8) + Math.sin(t * 3 + b.p * 9) * 6, y, 5 + b.r * 9, 0, Math.PI * 2); ctx.stroke();
    });
    // murk: brown-green tint + suspended specks
    if (p.murk > 0) {
      ctx.fillStyle = `rgba(${C.murk},${0.62 * p.murk})`; ctx.fillRect(0, 0, w, h);
      const n = Math.floor(p.murk * SPECKS.length);
      ctx.fillStyle = `rgba(214,200,150,${0.75 * p.murk})`;
      for (let i = 0; i < n; i++) {
        const s = SPECKS[i];
        const x = ((s.x + t * 0.01 * (s.v - 0.5)) % 1 + 1) % 1 * w;
        const y = s.y * h * 0.9 + Math.sin(t * 0.8 + s.p * 6) * 8;
        ctx.beginPath(); ctx.arc(x, y, 1.5 + s.r * 3.5, 0, Math.PI * 2); ctx.fill();
      }
    }
    // toxic: water turns black-ish, dark plumes rise from the pile
    if (p.toxic > 0) {
      ctx.fillStyle = `rgba(${C.toxic},${0.55 * p.toxic})`; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = `rgba(17,17,17,${0.55 * p.toxic})`;
      WISPS.forEach((s) => {
        const y = h * 0.86 - ((t * (0.05 + s.v * 0.05) + s.p) % 1) * h * 0.7;
        const x = w * (0.06 + s.x * 0.88) + Math.sin(t + s.p * 9) * 16;
        ctx.beginPath(); ctx.ellipse(x, y, 30 + s.r * 40, 16 + s.r * 20, 0, 0, Math.PI * 2); ctx.fill();
      });
    }
  }

  function drawFishes(ctx, w, h, p, t) {
    if (!p.fish) return;
    if (p.blur > 0) ctx.filter = `blur(${p.blur}px)`;
    p.fish.forEach((f) => {
      const x = (f.x + f.v * t) * w;
      drawFish(ctx, x, f.y * h, f.s, f.v >= 0 ? 1 : -1, FISH[f.c], t, f.ph || 0, p.mood == null ? 1 : p.mood);
    });
    ctx.filter = "none";
  }

  // full tank render. p: {murk, toxic, waste, falling, blur, mood, fish:[{x,y,v,s,c,ph}], clearX}
  function drawTank(ctx, w, h, p, t) {
    ctx.clearRect(0, 0, w, h);
    const pass = (q) => { drawWater(ctx, w, h, q, t); drawFishes(ctx, w, h, q, t); drawOverlays(ctx, w, h, q, t); };
    if (p.clearX == null) pass(p);
    else {
      const cx = p.clearX * w;
      ctx.save(); ctx.beginPath(); ctx.rect(cx, 0, w - cx, h); ctx.clip(); pass(p); ctx.restore();
      ctx.save(); ctx.beginPath(); ctx.rect(0, 0, cx, h); ctx.clip();
      pass(Object.assign({}, p, { murk: 0, toxic: 0, waste: 0, falling: 0, blur: 0, mood: 1 })); ctx.restore();
      if (p.clearX > 0 && p.clearX < 1) { ctx.fillStyle = "#ffffff"; ctx.fillRect(cx - 3, 0, 6, h); }
    }
    // water surface + glass rim
    ctx.fillStyle = C.surface; ctx.fillRect(0, 0, w, 10);
    ctx.strokeStyle = C.ink; ctx.lineWidth = 8; ctx.strokeRect(4, 4, w - 8, h - 8);
  }

  window.VGC = { W, H, MX, MY, COL, ROW, col, row, SNAP, LINEAR, lin, snap, clamp01, prng,
    lineIn, wipe, drawX, drawY, drawPath, cutOn, cutOff, snapTo, canvasClock, drawTank, drawFish, C, FISH };
})();
