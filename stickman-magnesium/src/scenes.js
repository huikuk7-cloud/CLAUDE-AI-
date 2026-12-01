// STICKMAN CLOSE UP — "Penat tapi tak boleh tidur" (Magnesium Glycinate)
const W = 1080, H = 1920, FPS = 30; let DURATION = 77.0;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const OL = '#211423', HAIR = '#1d1613', SKIN = '#da9d69', SHIRT = '#2e62a4', YEL = '#f5c518';
let CAPS = [];

// ---------- utils ----------
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const ease = u => 0.5 - 0.5 * Math.cos(Math.PI * clamp(u));
const easeOut = u => 1 - Math.pow(1 - clamp(u), 3);
function rng(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
const SPECK = (() => { const r = rng(7); return Array.from({ length: 260 }, () => [r() * W, r(), r() * 6 + 2, r()]); })();
const STARS = (() => { const r = rng(3); return Array.from({ length: 40 }, () => [r(), r(), r() * 3 + 1, r() * 6]); })();

function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function circ(x, y, r) { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); }
function fillStroke(fill, lw, stroke = OL) { if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (lw) { ctx.lineWidth = lw; ctx.strokeStyle = stroke; ctx.stroke(); } }
function line(pts, lw, col = OL) { ctx.beginPath(); ctx.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]); ctx.lineWidth = lw; ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); }
function text(str, x, y, size, col = '#fff', align = 'center', stroke = true) {
  ctx.font = `800 ${size}px Poppins`; ctx.textAlign = align; ctx.textBaseline = 'middle';
  if (stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = size * 0.16; ctx.strokeStyle = OL; ctx.strokeText(str, x, y); }
  ctx.fillStyle = col; ctx.fillText(str, x, y);
}
function glow(x, y, r, col) { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); }
function vignette(a) { const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.75); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
function tint(col) { ctx.fillStyle = col; ctx.fillRect(-W, -H, W * 3, H * 3); }

// ---------- character ----------
function drawHead(x, y, r, emo = 'neutral', o = {}) {
  ctx.save(); ctx.translate(x, y); if (o.rot) ctx.rotate(o.rot);
  const lw = r * 0.075, skin = o.skin || SKIN;
  if (o.hair === 'hijab') { circ(0, r * 0.05, r * 1.16); fillStroke(o.hijab || '#d9708f', lw); }
  circ(0, 0, r); fillStroke(skin, 0);
  ctx.save(); circ(0, 0, r); ctx.clip();
  if (!o.hair || o.hair === 'bowl') {
    ctx.beginPath(); ctx.moveTo(-r * 1.1, -r * 0.18);
    for (let i = 0; i <= 6; i++) ctx.lineTo(-r * 1.1 + i * r * 0.367, -r * 0.18 + (i % 2 ? r * 0.06 : 0));
    ctx.lineTo(r * 1.1, -r * 1.2); ctx.lineTo(-r * 1.1, -r * 1.2); ctx.closePath(); ctx.fillStyle = o.hairCol || HAIR; ctx.fill();
  }
  if (o.hair === 'bald') { ctx.fillStyle = '#e8e2d6'; ctx.fillRect(-r * 1.1, -r * 1.1, r * 2.2, r * 0.5); }
  if (o.hair === 'hijab') { /* face opening only */ }
  ctx.restore();
  circ(0, 0, r); fillStroke(null, lw);
  if (o.hair === 'hijab') { // hijab band over forehead
    ctx.save(); circ(0, r * 0.05, r * 1.16); ctx.clip(); ctx.beginPath(); ctx.ellipse(0, -r * 0.75, r * 1.3, r * 0.42, 0, 0, Math.PI * 2); fillStroke(o.hijab || '#d9708f', lw); ctx.restore();
  }
  const ex = r * 0.34, ey = r * 0.08, my = r * 0.45, sw = r * 0.07;
  const eyeDot = (dx) => { ctx.beginPath(); ctx.ellipse(dx, ey, r * 0.07, r * 0.11, 0, 0, Math.PI * 2); ctx.fillStyle = OL; ctx.fill(); };
  const arc = (cx, cy, rad, a0, a1) => { ctx.beginPath(); ctx.arc(cx, cy, rad, a0, a1); ctx.lineWidth = sw; ctx.strokeStyle = OL; ctx.lineCap = 'round'; ctx.stroke(); };
  const wavy = (cy, w, amp, n) => { ctx.beginPath(); for (let i = 0; i <= n * 4; i++) { const px = -w / 2 + w * i / (n * 4); const py = cy + Math.sin(i / 4 * Math.PI * 2) * amp; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.lineWidth = sw; ctx.strokeStyle = OL; ctx.stroke(); };
  const brows = (tiltIn) => { line([-ex - r * 0.16, ey - r * 0.22 - tiltIn, -ex + r * 0.14, ey - r * 0.22 + tiltIn], sw); line([ex + r * 0.16, ey - r * 0.22 - tiltIn, ex - r * 0.14, ey - r * 0.22 + tiltIn], sw); };
  const spiral = (cx) => { ctx.beginPath(); const sp = o.t ? o.t * 6 : 0; for (let a = 0; a < Math.PI * 6; a += 0.2) { const rad = r * 0.012 * a; const px = cx + Math.cos(a + sp) * rad, py = ey + Math.sin(a + sp) * rad; a ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.lineWidth = sw * 0.8; ctx.strokeStyle = OL; ctx.stroke(); };
  switch (emo) {
    case 'happy': arc(-ex, ey + r * 0.06, r * 0.12, Math.PI * 1.1, Math.PI * 1.9); arc(ex, ey + r * 0.06, r * 0.12, Math.PI * 1.1, Math.PI * 1.9); arc(0, my - r * 0.2, r * 0.25, Math.PI * 0.2, Math.PI * 0.8); break;
    case 'laugh': line([-ex - r * 0.12, ey - r * 0.1, -ex + r * 0.08, ey, -ex - r * 0.12, ey + r * 0.1], sw); line([ex + r * 0.12, ey - r * 0.1, ex - r * 0.08, ey, ex + r * 0.12, ey + r * 0.1], sw);
      ctx.beginPath(); ctx.moveTo(-r * 0.28, my - r * 0.08); ctx.quadraticCurveTo(0, my + r * 0.38, r * 0.28, my - r * 0.08); ctx.closePath(); fillStroke('#7a1f2b', sw * 0.8); ctx.beginPath(); ctx.ellipse(0, my + r * 0.1, r * 0.12, r * 0.06, 0, 0, Math.PI * 2); ctx.fillStyle = '#e8798a'; ctx.fill(); break;
    case 'sleep': arc(-ex, ey - r * 0.02, r * 0.12, Math.PI * 0.15, Math.PI * 0.85); arc(ex, ey - r * 0.02, r * 0.12, Math.PI * 0.15, Math.PI * 0.85); arc(0, my - r * 0.12, r * 0.14, Math.PI * 0.25, Math.PI * 0.75); break;
    case 'wide': for (const dx of [-ex, ex]) { ctx.beginPath(); ctx.ellipse(dx, ey, r * 0.17, r * 0.2, 0, 0, Math.PI * 2); fillStroke('#fff', sw * 0.7); circ(dx + (o.look || 0) * r * 0.05, ey, r * 0.06); ctx.fillStyle = OL; ctx.fill(); } line([-r * 0.12, my, r * 0.12, my], sw); break;
    case 'tired': for (const dx of [-ex, ex]) { eyeDot(dx); line([dx - r * 0.15, ey - r * 0.03, dx + r * 0.15, ey - r * 0.03], sw); } wavy(my, r * 0.32, r * 0.03, 2); break;
    case 'smug': for (const dx of [-ex, ex]) { eyeDot(dx); line([dx - r * 0.16, ey - r * 0.05, dx + r * 0.16, ey - r * 0.05], sw); } arc(0, my + r * 0.12, r * 0.14, Math.PI * 1.2, Math.PI * 1.8); line([ex - r * 0.15, ey - r * 0.28, ex + r * 0.15, ey - r * 0.34], sw); break;
    case 'nervous': eyeDot(-ex); eyeDot(ex); wavy(my, r * 0.42, r * 0.045, 3); break;
    case 'dizzy': spiral(-ex); spiral(ex); wavy(my, r * 0.42, r * 0.045, 3); break;
    case 'shock': line([-ex - r * 0.14, ey, -ex + r * 0.12, ey], sw); line([ex - r * 0.12, ey, ex + r * 0.14, ey], sw); ctx.beginPath(); ctx.ellipse(0, my + r * 0.05, r * 0.15, r * 0.2, 0, 0, Math.PI * 2); fillStroke('#6b1520', sw * 0.8); break;
    case 'sad': eyeDot(-ex); eyeDot(ex); brows(-r * 0.06); arc(0, my + r * 0.16, r * 0.17, Math.PI * 1.2, Math.PI * 1.8); break;
    case 'angry': eyeDot(-ex); eyeDot(ex); brows(r * 0.08); rr(-r * 0.22, my - r * 0.06, r * 0.44, r * 0.14, r * 0.04); fillStroke('#fff', sw * 0.7); line([-r * 0.07, my - r * 0.06, -r * 0.07, my + r * 0.08], sw * 0.5); line([r * 0.07, my - r * 0.06, r * 0.07, my + r * 0.08], sw * 0.5); break;
    default: eyeDot(-ex); eyeDot(ex); line([-r * 0.12, my, r * 0.12, my], sw);
  }
  if (o.bags) { arc(-ex, ey + r * 0.12, r * 0.13, Math.PI * 0.2, Math.PI * 0.8); arc(ex, ey + r * 0.12, r * 0.13, Math.PI * 0.2, Math.PI * 0.8); }
  if (o.glasses) { for (const dx of [-ex, ex]) { ctx.beginPath(); ctx.ellipse(dx, ey, r * 0.19, r * 0.14, 0, 0, Math.PI * 2); fillStroke('rgba(255,255,255,0.25)', sw * 0.7); } line([-ex + r * 0.19, ey, ex - r * 0.19, ey], sw * 0.6); }
  if (o.mustache) { ctx.beginPath(); ctx.ellipse(-r * 0.12, my - r * 0.12, r * 0.14, r * 0.05, -0.2, 0, Math.PI * 2); ctx.ellipse(r * 0.12, my - r * 0.12, r * 0.14, r * 0.05, 0.2, 0, Math.PI * 2); ctx.fillStyle = '#eee'; ctx.fill(); }
  if (o.sweat) { ctx.beginPath(); const sx = r * 0.62, sy = -r * 0.35; ctx.moveTo(sx, sy - r * 0.16); ctx.quadraticCurveTo(sx + r * 0.1, sy + r * 0.02, sx, sy + r * 0.06); ctx.quadraticCurveTo(sx - r * 0.1, sy + r * 0.02, sx, sy - r * 0.16); fillStroke('#bfe6ff', sw * 0.5); }
  if (o.blush) { for (const dx of [-ex - r * 0.05, ex + r * 0.05]) { ctx.beginPath(); ctx.ellipse(dx, my - r * 0.12, r * 0.1, r * 0.05, 0, 0, Math.PI * 2); ctx.fillStyle = 'rgba(230,90,90,0.35)'; ctx.fill(); } }
  ctx.restore();
}

function closeHead(x, y, r, emo, o = {}) {
  const lw = r * 0.075, sh = o.shirt || SHIRT;
  rr(x - r * 1.2, y + r * 0.7, r * 2.4, r * 2.4, [r * 0.7, r * 0.7, 0, 0]); fillStroke(sh, lw);
  line([x - r * 0.25, y + r * 0.85, x, y + r * 1.25, x + r * 0.25, y + r * 0.85], lw * 0.7);
  for (let i = 0; i < 2; i++) { circ(x, y + r * (1.5 + i * 0.4), r * 0.05); ctx.fillStyle = '#f2efe6'; ctx.fill(); }
  drawHead(x, y, r, emo, o);
}
// hx,hy = head centre; r = head radius; armL/armR = angle (rad, 0 = down, + = outward)
function drawMan(hx, hy, r, emo, o = {}) {
  const lw = r * 0.075, tw = r * 1.3, th = r * 1.7, ty = hy + r * 0.8;
  const shirt = o.shirt || SHIRT, legLen = r * 1.6;
  if (!o.noLegs) {
    for (const s of [-1, 1]) {
      const fx = hx + s * r * 0.3 + (o.walk ? Math.sin(o.walk + (s > 0 ? Math.PI : 0)) * r * 0.25 : 0);
      line([hx + s * r * 0.3, ty + th - r * 0.1, fx, ty + th + legLen], r * 0.09, '#2a3a5c');
      ctx.beginPath(); ctx.ellipse(fx + s * r * 0.08, ty + th + legLen, r * 0.2, r * 0.07, 0, 0, Math.PI * 2); ctx.fillStyle = '#f0d6b0'; ctx.fill();
    }
  }
  // arms
  const arm = (s, ang, bend) => {
    const sx = hx + s * tw * 0.42, sy = ty + r * 0.35, L = r * 1.25;
    const ex = sx + s * Math.sin(ang) * L * 0.55, ey = sy + Math.cos(ang) * L * 0.55;
    const ang2 = ang + (bend || 0);
    const hxp = ex + s * Math.sin(ang2) * L * 0.5, hyp = ey + Math.cos(ang2) * L * 0.5;
    line([sx, sy, ex, ey, hxp, hyp], r * 0.09, shirt); circ(hxp, hyp, r * 0.11); fillStroke(o.skin || SKIN, lw * 0.6);
    return [hxp, hyp];
  };
  const hl = arm(-1, o.armL ?? 0.25, o.bendL), hr = arm(1, o.armR ?? 0.25, o.bendR);
  rr(hx - tw / 2, ty, tw, th, [r * 0.55, r * 0.55, r * 0.25, r * 0.25]); fillStroke(shirt, lw);
  if (o.hair === 'hijab') { ctx.beginPath(); ctx.moveTo(hx - r * 0.9, ty + r * 0.1); ctx.quadraticCurveTo(hx, ty + r * 1.3, hx + r * 0.9, ty + r * 0.1); ctx.closePath(); fillStroke(o.hijab || '#d9708f', lw); }
  else { line([hx - r * 0.18, ty + r * 0.15, hx, ty + r * 0.4, hx + r * 0.18, ty + r * 0.15], lw * 0.7); }
  for (let i = 0; i < 3; i++) { circ(hx, ty + r * (0.65 + i * 0.32), r * 0.045); ctx.fillStyle = '#f2efe6'; ctx.fill(); }
  drawHead(hx, hy, r, emo, o);
  return { hl, hr };
}

// ---------- props ----------
function drawGear(x, y, r, teeth, rot, col) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.beginPath();
  for (let i = 0; i < teeth * 2; i++) { const a = i / (teeth * 2) * Math.PI * 2; const rad = i % 2 ? r : r * 1.22; const a2 = a + Math.PI / teeth; ctx.lineTo(Math.cos(a) * rad, Math.sin(a) * rad); ctx.lineTo(Math.cos(a2) * rad, Math.sin(a2) * rad); }
  ctx.closePath(); fillStroke(col, r * 0.08); circ(0, 0, r * 0.35); fillStroke('#2b2b3a', r * 0.06); ctx.restore();
}
function drawClock(x, y, r, hours, ring = 0) {
  ctx.save(); ctx.translate(x, y); if (ring) ctx.rotate(Math.sin(ring * 60) * 0.08);
  if (ring) { for (const s of [-1, 1]) { circ(s * r * 0.6, -r * 0.95, r * 0.3); fillStroke('#c8452f', r * 0.06); } }
  circ(0, 0, r * 1.08); fillStroke(ring ? '#c8452f' : '#6b4a2b', r * 0.06); circ(0, 0, r * 0.92); fillStroke('#fbf6ea', r * 0.04);
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; line([Math.sin(a) * r * 0.75, -Math.cos(a) * r * 0.75, Math.sin(a) * r * 0.85, -Math.cos(a) * r * 0.85], r * 0.05); }
  const ha = hours / 12 * Math.PI * 2, ma = (hours % 1) * Math.PI * 2;
  line([0, 0, Math.sin(ha) * r * 0.45, -Math.cos(ha) * r * 0.45], r * 0.09); line([0, 0, Math.sin(ma) * r * 0.7, -Math.cos(ma) * r * 0.7], r * 0.06);
  circ(0, 0, r * 0.07); ctx.fillStyle = OL; ctx.fill();
  if (ring) for (let k = 0; k < 3; k++) for (const s of [-1, 1]) { ctx.beginPath(); ctx.arc(0, 0, r * (1.35 + k * 0.22), s > 0 ? -0.5 : Math.PI - 0.5, s > 0 ? 0.5 : Math.PI + 0.5); ctx.lineWidth = r * 0.05; ctx.strokeStyle = '#fff'; ctx.stroke(); }
  ctx.restore();
}
function cloud(x, y, s, col = '#6b7280') { ctx.beginPath(); for (const [dx, dy, rad] of [[-1, 0, .7], [0, -.4, .9], [1, 0, .7], [0, .2, .8]]) { ctx.moveTo(x + dx * s + rad * s, y + dy * s); ctx.arc(x + dx * s, y + dy * s, rad * s, 0, Math.PI * 2); } fillStroke(col, 0); }
function rainCloud(x, y, s, t) { ctx.save(); for (let i = 0; i < 9; i++) { const px = x - s * 1.2 + i * s * 0.3, py = y + s * 0.6 + ((t * 600 + i * 97) % (s * 2.4)); line([px, py, px - 6, py + s * 0.25], s * 0.06, '#9cc7ff'); } cloud(x, y, s, '#5b6475'); ctx.restore(); }
function zzz(x, y, t, s = 1) { for (let i = 0; i < 3; i++) { const p = (t * 0.6 + i / 3) % 1; ctx.globalAlpha = Math.sin(p * Math.PI); text('Z', x + p * 120 * s + i * 10, y - p * 220 * s, (50 + i * 18) * s, '#fff'); } ctx.globalAlpha = 1; }
function bottle(x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  rr(-70, -40, 140, 210, 28); fillStroke('#f4f1ea', 7); rr(-55, -95, 110, 60, 14); fillStroke('#e8b93c', 7);
  rr(-70, 10, 140, 110, 6); fillStroke('#2c6e8f', 0);
  ctx.font = '800 25px Poppins'; ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('MAGNESIUM', 0, 45); ctx.font = '800 22px Poppins'; ctx.fillStyle = '#f5c518'; ctx.fillText('GLYCINATE', 0, 80);
  rr(-70, -40, 140, 210, 28); fillStroke(null, 7); ctx.fillStyle = 'rgba(255,255,255,0.35)'; rr(-52, -25, 16, 160, 8); ctx.fill();
  ctx.restore();
}
function yellowBag(x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.beginPath(); ctx.arc(0, -70, 50, Math.PI, 0); ctx.lineWidth = 16; ctx.strokeStyle = OL; ctx.stroke(); ctx.lineWidth = 9; ctx.strokeStyle = '#f5c518'; ctx.stroke();
  rr(-95, -75, 190, 165, 26); fillStroke('#f5c518', 9); circ(-45, -30, 9); fillStroke(OL, 0); circ(45, -30, 9); fillStroke(OL, 0);
  ctx.restore();
}

// ---------- backgrounds ----------
function house(x, y, w, h, lit) {
  const rh = h * 0.6;
  rr(x, y, w, h, 4); fillStroke('#ece4d4', 5); ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(x + w * 0.7, y, w * 0.3, h);
  rr(x + w * 0.42, y + h * 0.35, w * 0.17, h * 0.65, 3); fillStroke('#6b4a2b', 4);
  for (const wx of [0.12, 0.72]) { rr(x + w * wx, y + h * 0.3, w * 0.16, h * 0.3, 3); fillStroke(lit ? '#ffd46b' : '#2b2f3a', 4); }
  ctx.beginPath(); ctx.moveTo(x - w * 0.08, y + 4); ctx.lineTo(x + w * 0.2, y - rh); ctx.lineTo(x + w * 0.8, y - rh); ctx.lineTo(x + w * 1.08, y + 4); ctx.closePath(); fillStroke('#d9572b', 5);
  ctx.save(); ctx.clip(); ctx.strokeStyle = '#a8401c'; ctx.lineWidth = 3;
  for (let ry = y - rh + 22; ry < y + 10; ry += 24) for (let rx = x - w * 0.1; rx < x + w * 1.1; rx += 26) { ctx.beginPath(); ctx.arc(rx + ((ry / 24) % 2) * 13, ry, 12, 0, Math.PI); ctx.stroke(); }
  ctx.restore();
}
function banana(x, y, s, sway) {
  line([x, y, x + 8 * s, y - 260 * s], 26 * s, '#6f8f3a');
  for (let i = 0; i < 5; i++) { const a = -1.2 + i * 0.6 + Math.sin(sway + i) * 0.05; ctx.save(); ctx.translate(x + 8 * s, y - 250 * s); ctx.rotate(a); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(60 * s, -160 * s); ctx.lineTo(10 * s, -170 * s); ctx.closePath(); fillStroke(i % 2 ? '#3f7d2a' : '#2f6a1f', 3 * s); ctx.restore(); }
}
function village(mood, t) {
  const night = mood === 'night', dusk = mood === 'dusk';
  const sky = ctx.createLinearGradient(0, 0, 0, 1100);
  if (night) { sky.addColorStop(0, '#0b1230'); sky.addColorStop(1, '#27325e'); }
  else if (dusk) { sky.addColorStop(0, '#6e6aa8'); sky.addColorStop(0.6, '#f0a070'); sky.addColorStop(1, '#f6c98a'); }
  else { sky.addColorStop(0, '#7fb6e6'); sky.addColorStop(1, '#d6ecf7'); }
  ctx.fillStyle = sky; ctx.fillRect(-200, -200, W + 400, 1400);
  if (night) { for (const [sx, sy, sr, ph] of STARS) { ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 2 + ph); circ(sx * W, sy * 650, sr); ctx.fillStyle = '#fff'; ctx.fill(); } ctx.globalAlpha = 1; glow(820, 260, 200, 'rgba(255,240,200,0.35)'); circ(820, 260, 70); fillStroke('#f6e9bf', 0); }
  else { cloud(250 + t * 8, 260, 70, 'rgba(255,255,255,0.9)'); cloud(800 + t * 5, 180, 55, 'rgba(255,255,255,0.85)'); }
  ctx.save(); ctx.filter = 'blur(3px)';
  ctx.beginPath(); ctx.ellipse(250, 1050, 650, 300, 0, 0, Math.PI * 2); ctx.fillStyle = night ? '#1e3a3a' : dusk ? '#7a8a55' : '#86b56a'; ctx.fill();
  ctx.beginPath(); ctx.ellipse(950, 1080, 600, 250, 0, 0, Math.PI * 2); ctx.fillStyle = night ? '#173030' : dusk ? '#6a7a4a' : '#73a35a'; ctx.fill();
  ctx.restore();
  const gr = ctx.createLinearGradient(0, 1050, 0, 1920); gr.addColorStop(0, night ? '#3a3140' : '#b78653'); gr.addColorStop(1, night ? '#241e2a' : '#8f6238');
  ctx.fillStyle = gr; ctx.fillRect(-200, 1050, W + 400, 1100);
  for (const [sx, sy, sr, a] of SPECK) { circ(sx, 1080 + sy * 840, sr); ctx.fillStyle = `rgba(60,35,15,${0.15 + a * 0.2})`; ctx.fill(); }
  ctx.save(); ctx.filter = 'blur(2px)'; house(60, 800, 380, 260, night); house(640, 840, 330, 220, night); banana(520, 1080, 1.1, t); banana(1010, 1100, 0.9, t + 2); ctx.restore();
  if (!night) { ctx.fillStyle = 'rgba(40,20,10,0.18)'; ctx.beginPath(); ctx.moveTo(60, 1060); ctx.lineTo(440, 1060); ctx.lineTo(700, 1300); ctx.lineTo(320, 1300); ctx.fill(); }
  if (dusk) tint('rgba(255,110,50,0.15)');
  if (night) { glow(140, 950, 120, 'rgba(255,210,110,0.35)'); glow(380, 950, 120, 'rgba(255,210,110,0.35)'); glow(700, 970, 110, 'rgba(255,210,110,0.3)'); glow(920, 970, 110, 'rgba(255,210,110,0.3)'); }
}
function bedroom(mood, t, o = {}) {
  const morning = mood === 'morning', warm = mood === 'warm';
  const wall = ctx.createLinearGradient(0, 0, 0, 1350);
  if (morning) { wall.addColorStop(0, '#8a96a8'); wall.addColorStop(1, '#a9b2bf'); }
  else if (warm) { wall.addColorStop(0, '#5a3b4a'); wall.addColorStop(1, '#7a4f45'); }
  else { wall.addColorStop(0, '#1b2444'); wall.addColorStop(1, '#2a3560'); }
  ctx.fillStyle = wall; ctx.fillRect(-200, -200, W + 400, 1560);
  // window
  rr(600, 260, 380, 440, 8); const sky = ctx.createLinearGradient(0, 260, 0, 700);
  if (morning) { sky.addColorStop(0, '#c9d8ea'); sky.addColorStop(1, '#f4d6ad'); } else { sky.addColorStop(0, '#0a1130'); sky.addColorStop(1, '#1e2a58'); }
  ctx.fillStyle = sky; ctx.fill();
  ctx.save(); rr(600, 260, 380, 440, 8); ctx.clip();
  if (!morning) { for (const [sx, sy, sr, ph] of STARS.slice(0, 15)) { ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 2 + ph); circ(600 + sx * 380, 260 + sy * 440, sr); ctx.fillStyle = '#fff'; ctx.fill(); } ctx.globalAlpha = 1; circ(860, 370, 50); fillStroke('#f6e9bf', 0); }
  else { glow(800, 700, 300, 'rgba(255,220,160,0.7)'); }
  ctx.restore();
  rr(600, 260, 380, 440, 8); fillStroke(null, 16, '#5a3b26'); line([790, 260, 790, 700], 12, '#5a3b26'); line([600, 480, 980, 480], 12, '#5a3b26');
  // light beam
  if (morning) { ctx.fillStyle = 'rgba(255,230,180,0.18)'; ctx.beginPath(); ctx.moveTo(600, 700); ctx.lineTo(980, 700); ctx.lineTo(700, 1500); ctx.lineTo(200, 1500); ctx.fill(); }
  else if (!warm) { ctx.fillStyle = 'rgba(150,180,255,0.07)'; ctx.beginPath(); ctx.moveTo(600, 700); ctx.lineTo(980, 700); ctx.lineTo(700, 1500); ctx.lineTo(200, 1500); ctx.fill(); }
  if (o.clock !== false) drawClock(300, 450, 100, o.hours ?? 1.5);
  // floor
  const fl = ctx.createLinearGradient(0, 1350, 0, 1920); fl.addColorStop(0, '#5a3d2a'); fl.addColorStop(1, '#3a2619'); ctx.fillStyle = fl; ctx.fillRect(-200, 1350, W + 400, 800);
  for (let i = 0; i < 7; i++) line([-200, 1400 + i * 80, W + 200, 1400 + i * 80], 3, 'rgba(0,0,0,0.25)');
  // bedside table + lamp
  rr(830, 1120, 200, 330, 10); fillStroke('#7a5236', 8); line([850, 1260, 1010, 1260], 6);
  if (o.bottle) bottle(930, 1010, 0.55);
  else { rr(900, 1040, 60, 80, 6); fillStroke('#c9a26a', 6); ctx.beginPath(); ctx.moveTo(870, 1040); ctx.lineTo(990, 1040); ctx.lineTo(960, 960); ctx.lineTo(900, 960); ctx.closePath(); fillStroke(o.lamp ? '#ffe3a0' : '#cdbb95', 6); }
  // bed
  rr(40, 980, 70, 470, 10); fillStroke('#6b4528', 8);
  rr(60, 1150, 760, 300, 18); fillStroke('#7d5232', 8);
  rr(70, 1120, 740, 90, 30); fillStroke('#e9e4dc', 7);
}
function bedHead(x, y, r, emo, o = {}) {
  ctx.beginPath(); ctx.ellipse(250, 1110, 170, 70, 0, 0, Math.PI * 2); fillStroke('#f6f2ea', 7);
  drawHead(x, y, r, emo, o);
  // blanket
  ctx.beginPath(); ctx.moveTo(330, 1080 + (o.breath || 0)); ctx.quadraticCurveTo(560, 1030 + (o.breath || 0), 820, 1100); ctx.lineTo(820, 1300); ctx.lineTo(300, 1300); ctx.closePath(); fillStroke(o.blanket || '#4f7fb8', 8);
  line([360, 1150, 800, 1170], 5, 'rgba(0,0,0,0.25)');
}
function office(t) {
  const wall = ctx.createLinearGradient(0, 0, 0, 1300); wall.addColorStop(0, '#d9cdb8'); wall.addColorStop(1, '#c4b49a'); ctx.fillStyle = wall; ctx.fillRect(-200, -200, W + 400, 1600);
  ctx.save(); rr(120, 250, 520, 460, 10); ctx.clip(); ctx.translate(120, 250); ctx.scale(0.5, 0.5); ctx.translate(0, -500); ctx.filter = 'blur(4px)'; village('day', t); ctx.restore();
  rr(120, 250, 520, 460, 10); fillStroke(null, 16, '#7a5236'); line([380, 250, 380, 710], 10, '#7a5236');
  rr(720, 330, 220, 160, 6); fillStroke('#f2efe6', 6); for (let i = 0; i < 4; i++) line([745, 365 + i * 30, 900 - i * 20, 365 + i * 30], 6, '#c9c2b2');
}
function desk(t, papers = 3) {
  rr(-40, 1260, W + 80, 90, 10); fillStroke('#8a5a36', 8); ctx.fillStyle = '#5e3c22'; ctx.fillRect(-40, 1350, W + 80, 600);
  // laptop
  ctx.beginPath(); ctx.moveTo(380, 1265); ctx.lineTo(700, 1265); ctx.lineTo(670, 1060); ctx.lineTo(410, 1060); ctx.closePath(); fillStroke('#9aa3ad', 7);
  glow(540, 1160, 150, 'rgba(160,210,255,0.25)');
  for (let i = 0; i < papers; i++) { rr(780 + (i % 2) * 6, 1240 - i * 22, 200, 22, 3); fillStroke('#f7f4ec', 5); }
}
function info(title, t) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0f1f38'); g.addColorStop(1, '#1b3156'); ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400);
  ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 2; for (let x = 0; x < W; x += 90) line([x, -200, x, H + 200], 2, 'rgba(255,255,255,0.05)'); for (let y = 0; y < H; y += 90) line([-200, y, W + 200, y], 2, 'rgba(255,255,255,0.05)');
  if (title) text(title, W / 2, 330, 78, YEL);
}

// ---------- shots ----------
// cam: [s0, x0, y0, s1, x1, y1]; punch: quick +10% at start
const SHOTS = [
  { t: 0.0, cam: [1.05, 540, 1050, 1.18, 540, 1000], grade: 'dusk', draw(lt, u) { village('dusk', lt); drawMan(540 + u * 60, 820, 115, 'tired', { walk: lt * 5, armL: 0.1, armR: 0.1, bags: true, sweat: true }); } },
  { t: 2.62, cam: [1.0, 540, 1050, 1.08, 480, 1080], grade: 'night', draw(lt, u) { bedroom('night', lt, { hours: 11.5 }); bedHead(250, 1040, 105, 'tired', { bags: true }); } },
  { t: 3.98, cam: [1.0, 540, 900, 1.1, 540, 920], grade: 'night', draw(lt, u) { ctx.save(); ctx.filter = 'blur(10px)'; bedroom('night', lt); ctx.restore(); closeHead(540, 920, 430, 'wide', { look: Math.sin(lt * 6) }); drawGear(400, 300, 110, 9, lt * 3, '#c0c6d0'); drawGear(600, 210, 80, 7, -lt * 4, '#e3a23c'); drawGear(740, 340, 95, 8, lt * 3.5, '#9aa3ad'); } },
  { t: 6.2, cam: [1.0, 540, 1000, 1.1, 560, 1020], grade: 'day', draw(lt, u) { office(lt); drawMan(540 + Math.sin(lt * 30) * 3, 860, 120, 'nervous', { noLegs: true, armL: 1.2, bendL: 0.6 + Math.sin(lt * 25) * 0.2, armR: 1.2, bendR: 0.6 + Math.cos(lt * 25) * 0.2, sweat: true }); desk(lt, 4); } },
  { t: 8.34, cam: [1.12, 600, 1100, 1.0, 560, 1050], grade: 'day', draw(lt, u) { office(lt); drawMan(420, 880, 120, 'sad', { noLegs: true, armL: 1.0, armR: 1.0 }); desk(lt, 3 + Math.floor(u * 14)); } },
  { t: 10.38, cam: [1.0, 540, 1000, 1.12, 540, 980], grade: 'day', draw(lt, u) {
      ctx.save(); ctx.filter = 'blur(10px)'; office(lt); ctx.restore(); closeHead(540, 920, 400, 'nervous', { sweat: true });
      const icons = ['?', 'RM', '!', '?', '⏰'.length > 1 ? '!!' : '!'];
      icons.forEach((ic, i) => { const a = lt * 1.5 + i * Math.PI * 2 / icons.length; const px = 540 + Math.cos(a) * 380, py = 380 + Math.sin(a) * 120; circ(px, py, 70); fillStroke('#fff', 8); text(ic, px, py + 4, ic.length > 1 ? 52 : 70, '#c8452f', 'center', false); }); } },
  { t: 12.12, cam: [1.0, 540, 1050, 1.08, 520, 1060], grade: 'night', draw(lt, u) { bedroom('night', lt, { hours: 11 + u * 0.2, lamp: u < 0.6 }); bedHead(250, 1040, 105, 'happy', { breath: Math.sin(lt * 3) * 4 }); if (u >= 0.6) tint('rgba(0,0,20,0.25)'); } },
  { t: 14.04, cam: [1.0, 540, 900, 1.12, 540, 900], grade: 'night', draw(lt, u) { info(null, lt); const h = 11 + ease(u) * 2.5; drawClock(540, 880, 300, h); const hh = Math.floor(h) % 12 || 12, mm = Math.floor((h % 1) * 60); text(`${hh}:${String(mm).padStart(2, '0')} ${h >= 12 ? 'AM' : 'PM'}`, 1000, 1500, 110, YEL, 'right'); } },
  { t: 16.22, cam: [1.0, 540, 1000, 1.1, 540, 1000], punch: true, grade: 'night', draw(lt, u) { ctx.save(); ctx.filter = 'blur(10px)'; bedroom('night', lt); ctx.restore(); closeHead(540, 820, 460, lt < 0.25 ? 'sleep' : 'wide', { bags: true, sweat: lt > 0.25 }); } },
  { t: 18.04, cam: [1.0, 540, 1000, 1.08, 540, 980], grade: 'info', draw(lt, u) {
      info('BADAN BERAT', lt); drawMan(540, 700, 150, 'tired', { armL: 0.12, armR: 0.12, bags: true, shirt: '#3b4a66' });
      const p = 0.5 + 0.5 * Math.sin(lt * 8);
      for (const [x, y] of [[420, 960], [660, 960], [540, 880]]) glow(x, y, 120 + p * 30, `rgba(255,60,50,${0.35 + p * 0.3})`);
      for (const x of [380, 700]) { line([x, 780, x, 900, x - 25, 870, x, 900, x + 25, 870], 12, '#ff6a5a'); }
      if (u > 0.45) text('OTOT TEGANG', W / 2, 1640, 78, YEL); } },
  { t: 20.72, cam: [1.0, 540, 1000, 1.06, 560, 1010], grade: 'night', draw(lt, u) { bedroom('night', lt, { hours: 2.2 }); bedHead(250, 1040, 105, 'sad', { bags: true }); } },
  { t: 23.34, cam: [1.0, 540, 1000, 1.14, 540, 1000], grade: 'dark', draw(lt, u) { ctx.save(); ctx.filter = 'blur(12px)'; bedroom('night', lt); ctx.restore(); closeHead(540, 950, 430, 'sad', { bags: true }); rainCloud(540, 300, 130, lt); } },
  { t: 25.68, cam: [1.0, 540, 1050, 1.08, 520, 1060], grade: 'morning', draw(lt, u) { bedroom('morning', lt, { hours: 7 }); bedHead(250, 1040, 105, 'sleep', { bags: true }); } },
  { t: 27.54, cam: [1.0, 540, 950, 1.1, 540, 950], punch: true, grade: 'morning', draw(lt, u) { ctx.save(); ctx.filter = 'blur(10px)'; bedroom('morning', lt); ctx.restore(); drawClock(540, 950, 260, 7, lt + 0.01); } },
  { t: 28.56, cam: [1.0, 540, 1000, 1.12, 540, 1000], grade: 'morning', draw(lt, u) { ctx.save(); ctx.filter = 'blur(10px)'; bedroom('morning', lt); ctx.restore(); closeHead(540 + Math.sin(lt * 2) * 30, 850, 440, 'dizzy', { bags: true, t: lt, rot: Math.sin(lt * 2) * 0.06 }); } },
  { t: 30.78, cam: [1.0, 540, 950, 1.1, 540, 950], grade: 'info', draw(lt, u) {
      info(null, lt); const d = 1 + Math.min(6, Math.floor(u * 7.5));
      rr(260, 560, 560, 620, 30); fillStroke('#fbf6ea', 12); rr(260, 560, 560, 160, [30, 30, 0, 0]); fillStroke('#c8452f', 12);
      for (const x of [380, 700]) { rr(x - 15, 520, 30, 90, 14); fillStroke('#888', 8); }
      const flip = (u * 7.5) % 1; text(String(d), 540, 950 - (flip < 0.15 ? (0.15 - flip) * 300 : 0), 280, OL, 'center', false);
      text(`HARI ${d}`, 1000, 1500, 110, YEL, 'right'); } },
  { t: 32.7, cam: [1.0, 540, 1000, 1.12, 540, 1000], punch: true, grade: 'angry', draw(lt, u) { ctx.save(); ctx.filter = 'blur(10px)'; office(lt); ctx.restore(); tint('rgba(200,40,30,0.25)'); closeHead(540 + Math.sin(lt * 40) * 6, 870, 440, 'angry', { skin: '#e0805a' }); for (let i = 0; i < 2; i++) { const p = (lt * 1.2 + i * 0.5) % 1; ctx.globalAlpha = 1 - p; cloud(250 + i * 580, 420 - p * 200, 60 + p * 30, '#fff'); } ctx.globalAlpha = 1; } },
  { t: 33.78, cam: [1.1, 540, 1000, 1.0, 540, 1000], grade: 'down', draw(lt, u) { ctx.save(); ctx.filter = 'blur(10px) grayscale(0.6)'; office(lt); ctx.restore(); closeHead(540, 920 + u * 40, 430, 'sad', { bags: true }); rainCloud(540, 300, 120, lt); } },
  { t: 34.88, cam: [1.0, 540, 1050, 1.08, 540, 1100], grade: 'day', draw(lt, u) {
      office(lt); drawMan(540, 860, 120, 'dizzy', { noLegs: true, t: lt, rot: Math.sin(lt * 2) * 0.15, armL: 0.3, armR: 0.3 }); desk(lt, 3);
      const lvl = 1920 - ease(u) * 520; ctx.beginPath(); ctx.moveTo(-200, H + 200); for (let x = -200; x <= W + 200; x += 20) ctx.lineTo(x, lvl + Math.sin(x / 70 + lt * 4) * 22); ctx.lineTo(W + 200, H + 200); ctx.closePath(); fillStroke('rgba(60,140,210,0.85)', 8, '#bfe6ff'); } },
  { t: 36.48, cam: [1.0, 540, 1000, 1.1, 540, 980], grade: 'day', draw(lt, u) { village('day', lt); const r = drawMan(540, 760, 130, 'smug', { armL: 2.4, bendL: -1.6, armR: 2.4, bendR: -1.6, bags: true }); } },
  { t: 39.56, cam: [1.0, 540, 950, 1.08, 540, 950], grade: 'info', draw(lt, u) {
      info('ISYARAT BADAN', lt); const lvl = lerp(0.35, 0.05, ease(u)), blink = Math.sin(lt * 12) > 0;
      rr(330, 560, 420, 760, 40); fillStroke('#203252', 18, '#e9eef5'); rr(470, 500, 140, 60, 14); fillStroke('#e9eef5', 0);
      const bh = 700 * lvl; rr(360, 1290 - bh, 360, bh, 20); fillStroke(lvl < 0.15 && blink ? '#ff3b30' : '#ff8a3b', 0);
      text(`${Math.round(lvl * 100)}%`, 1000, 1500, 120, YEL, 'right');
      if (u > 0.5 && blink) { ctx.beginPath(); ctx.moveTo(540, 760); ctx.lineTo(640, 940); ctx.lineTo(440, 940); ctx.closePath(); fillStroke('#f5c518', 10); text('!', 540, 880, 110, OL, 'center', false); } } },
  { t: 42.68, cam: [1.1, 540, 900, 1.0, 540, 950], grade: 'night', draw(lt, u) { village('night', lt); for (const [x, y] of [[150, 935], [365, 935], [690, 950]]) drawHead(x, y, 30, 'tired'); } },
  { t: 45.94, cam: [1.0, 540, 1000, 1.08, 560, 1000], grade: 'day', draw(lt, u) {
      village('day', lt);
      const ppl = [[210, '#3f8f5a', {}], [430, SHIRT, {}], [650, '#9b3b3b', { hair: 'hijab', hijab: '#d9708f' }], [870, '#7a6a3a', { hair: 'bald', glasses: true, mustache: true }]];
      ppl.forEach(([x, sh, o], i) => drawMan(x, 860 + Math.abs(Math.sin(lt * 4 + i)) * -12, 85, i % 2 ? 'laugh' : 'happy', { shirt: sh, ...o, armR: i === 1 ? 2.6 : 0.3, bendR: i === 1 ? -0.4 : 0 })); } },
  { t: 49.76, cam: [1.0, 540, 1000, 1.12, 540, 1000], grade: 'dark', draw(lt, u) { ctx.save(); ctx.filter = 'blur(12px)'; bedroom('night', lt); ctx.restore(); closeHead(540, 890, 420, 'nervous', { hair: 'bald', glasses: true, mustache: true, sweat: true, rot: Math.sin(lt * 3) * 0.08 }); } },
  { t: 52.42, cam: [1.5, 920, 1000, 1.75, 930, 990], grade: 'warm', draw(lt, u) { bedroom('night', lt, { bottle: true }); glow(930, 1020, 260 + Math.sin(lt * 3) * 20, 'rgba(255,215,120,0.45)'); bottle(930, 1010, 0.55); bedHead(250, 1040, 105, 'tired', { bags: true }); } },
  { t: 56.06, cam: [1.0, 540, 1000, 1.08, 540, 980], grade: 'day', draw(lt, u) {
      village('day', lt); drawMan(360, 800, 120, 'neutral', { rot: Math.sin(lt * 8) * 0.12 });
      ctx.save(); ctx.translate(800, 760); ctx.rotate(-0.5); rr(-110, -45, 220, 90, 45); fillStroke('#fff', 9); ctx.beginPath(); ctx.roundRect(0, -45, 110, 90, [0, 45, 45, 0]); fillStroke('#e05a5a', 9); ctx.restore();
      if (u > 0.3) { line([680, 640, 920, 880], 22, '#ff3b30'); line([920, 640, 680, 880], 22, '#ff3b30'); } } },
  { t: 58.26, cam: [1.0, 540, 950, 1.06, 540, 950], grade: 'info', draw(lt, u) {
      info('SISTEM SARAF', lt); const k = ease(u * 1.3);
      ctx.beginPath(); for (let x = 80; x <= 1000; x += 6) { const j = Math.sin(x * 0.09 + lt * 10) * 90 * (1 - k) + Math.sin(x * 0.02 + lt * 3) * 60 * k + (Math.sin(x * 0.37) * 40 * (1 - k)); x === 80 ? ctx.moveTo(x, 640 + j) : ctx.lineTo(x, 640 + j); }
      ctx.lineWidth = 14; ctx.strokeStyle = `rgb(${lerp(255, 70, k)},${lerp(70, 210, k)},${lerp(60, 200, k)})`; ctx.stroke();
      text('OTOT', W / 2, 960, 78, YEL);
      const mc = `rgb(${lerp(230, 90, k)},${lerp(80, 190, k)},${lerp(70, 120, k)})`; const sq = (1 - k) * Math.sin(lt * 30) * 8;
      ctx.beginPath(); ctx.ellipse(540, 1240, 300 + sq, 120 - sq, 0, 0, Math.PI * 2); fillStroke(mc, 12);
      for (let i = 0; i < 5; i++) line([340 + i * 100, 1180, 360 + i * 100, 1300], 6, 'rgba(0,0,0,0.25)');
      if (k < 0.6) for (let i = 0; i < 4; i++) line([300 + i * 160, 1080, 320 + i * 160, 1050, 300 + i * 160, 1020], 8, '#ff6a5a'); } },
  { t: 61.82, cam: [1.0, 540, 950, 1.08, 540, 950], grade: 'info', draw(lt, u) {
      info('TURUN GEAR', lt); const g = 5 - ease(u * 1.15) * 4;
      ctx.beginPath(); ctx.arc(540, 1080, 380, Math.PI, 0); ctx.lineWidth = 50; const gr = ctx.createLinearGradient(160, 0, 920, 0); gr.addColorStop(0, '#4fc3a1'); gr.addColorStop(1, '#ff5a4a'); ctx.strokeStyle = gr; ctx.stroke();
      for (let n = 1; n <= 5; n++) { const a = Math.PI + (n - 1) / 4 * Math.PI; text(String(n), 540 + Math.cos(a) * 290, 1080 + Math.sin(a) * 290, 70, '#fff'); }
      const a = Math.PI + (g - 1) / 4 * Math.PI; line([540, 1080, 540 + Math.cos(a) * 330, 1080 + Math.sin(a) * 330], 22, '#fff'); circ(540, 1080, 40); fillStroke('#fff', 10);
      text(`GEAR ${Math.round(g)}`, 1000, 1500, 110, YEL, 'right'); } },
  { t: 65.16, cam: [1.0, 540, 1000, 1.12, 540, 1000], grade: 'dark', draw(lt, u) { ctx.save(); ctx.filter = 'blur(12px)'; bedroom('night', lt); ctx.restore(); closeHead(540, 890, 430, 'nervous', { bags: true, sweat: true, rot: Math.sin(lt * 2.5) * 0.07 }); for (let i = 0; i < 3; i++) { ctx.beginPath(); for (let a = 0; a < 12; a += 0.3) { const px = 300 + i * 240 + Math.cos(a * 2 + lt * 4) * a * 6, py = 300 + Math.sin(a * 3 + lt * 3) * a * 5; a ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.lineWidth = 8; ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.stroke(); } } },
  { t: 69.18, cam: [1.0, 540, 1000, 1.1, 560, 980], grade: 'warm', draw(lt, u) { bedroom('warm', lt, { clock: false, lamp: true }); glow(930, 1000, 300, 'rgba(255,200,120,0.3)'); const r = drawMan(480, 780, 125, 'happy', { armR: 2.2, bendR: -1.2, blush: true }); bottle(r.hr[0] + 20, r.hr[1] - 90, 0.5); } },
  { t: 71.64, cam: [1.0, 540, 1000, 1.06, 520, 1020], grade: 'day', draw(lt, u) {
      village('day', lt); drawMan(780, 820, 115, 'laugh', { armL: 2.0, bendL: 0.3 });
      const b = Math.abs(Math.sin(lt * 5)) * 40; glow(300, 1480 - b, 260, 'rgba(255,220,80,0.5)'); yellowBag(300, 1500 - b, 1.3);
      line([520, 1200, 380, 1340], 22, '#fff'); line([380, 1270, 380, 1340, 450, 1340], 22, '#fff'); } },
  { t: 74.08, cam: [1.0, 540, 1000, 1.22, 300, 1050], grade: 'warm', draw(lt, u) { bedroom('warm', lt, { lamp: true, hours: 11 }); glow(930, 1000, 320, 'rgba(255,200,120,0.35)'); bedHead(250, 1040, 105, 'sleep', { breath: Math.sin(lt * 2) * 6, blush: true }); zzz(330, 940, lt, 0.8); } },
];
SHOTS.forEach((s, i) => s.end = i < SHOTS.length - 1 ? SHOTS[i + 1].t : DURATION);


// ---------- v3 urgency CTA ----------
const CONF = (() => { const r = rng(11); return Array.from({ length: 70 }, () => [r() * W, r(), r() * 0.6 + 0.4, ['#f5c518', '#e0455a', '#4fc3a1', '#5aa0ff', '#fff'][Math.floor(r() * 5)], r() * 6]); })();
function starBurst(x, y, r, n, rot, col) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i / (n * 2) * Math.PI * 2, rad = i % 2 ? r * 0.78 : r; ctx.lineTo(Math.cos(a) * rad, Math.sin(a) * rad); } ctx.closePath(); fillStroke(col, r * 0.06); ctx.restore(); }
function priceTag(x, y, s, label, col, crossed, k) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.12); ctx.scale(s, s);
  ctx.beginPath(); ctx.moveTo(-170, -70); ctx.lineTo(130, -70); ctx.lineTo(190, 0); ctx.lineTo(130, 70); ctx.lineTo(-170, 70); ctx.closePath(); fillStroke(col, 9);
  circ(130, 0, 14); fillStroke('#fff', 6); text(label, -20, 4, 52, '#fff');
  if (crossed) line([-160, 40, -160 + 320 * clamp(k), 40 - 80 * clamp(k)], 16, '#ff3b30');
  ctx.restore();
}
function hourglass(x, y, s, k, t) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 3) * 0.05); ctx.scale(s, s);
  rr(-130, -230, 260, 34, 10); fillStroke('#8a5a36', 8); rr(-130, 196, 260, 34, 10); fillStroke('#8a5a36', 8);
  const top = 1 - k;
  ctx.beginPath(); ctx.moveTo(-100, -196); ctx.lineTo(100, -196); ctx.lineTo(12, 0); ctx.lineTo(100, 196); ctx.lineTo(-100, 196); ctx.lineTo(-12, 0); ctx.closePath(); fillStroke('rgba(220,240,255,0.35)', 0);
  ctx.save(); ctx.clip();
  const ty = lerp(-150, -10, 1 - top); ctx.fillStyle = '#f5c518'; ctx.beginPath(); ctx.moveTo(-100, ty); ctx.lineTo(100, ty); ctx.lineTo(0, 0); ctx.closePath(); ctx.fill();
  const by = lerp(196, 60, k); ctx.beginPath(); ctx.moveTo(-100, 196); ctx.lineTo(100, 196); ctx.lineTo(0, by - 30); ctx.closePath(); ctx.fill();
  line([0, 0, 0, 196], 6, '#f5c518'); ctx.restore();
  ctx.beginPath(); ctx.moveTo(-100, -196); ctx.lineTo(100, -196); ctx.lineTo(12, 0); ctx.lineTo(100, 196); ctx.lineTo(-100, 196); ctx.lineTo(-12, 0); ctx.closePath(); fillStroke(null, 9);
  ctx.restore();
}
const CTA_SHOTS = [
  { cam: [1.0, 540, 1000, 1.1, 540, 980], punch: true, grade: 'day', draw(lt, u) {
      village('day', lt);
      for (const [cx, cy, sp, col, ph] of CONF) { const py = ((cy * H + lt * 520 * sp) % (H + 200)) - 100; ctx.save(); ctx.translate(cx + Math.sin(lt * 3 + ph) * 30, py); ctx.rotate(lt * 4 + ph); ctx.fillStyle = col; ctx.fillRect(-12, -6, 24, 12); ctx.restore(); }
      const pop = easeOut(lt / 0.25); starBurst(540, 470, 230 * pop, 14, lt * 0.8, '#e0455a'); ctx.save(); ctx.translate(540, 470); ctx.scale(pop * (1 + 0.05 * Math.sin(lt * 14)), pop); text('PROMO', 0, 6, 110, YEL); ctx.restore();
      drawMan(330, 900 - Math.abs(Math.sin(lt * 7)) * 50, 115, 'laugh', { armL: 2.8, bendL: 0.2, armR: 2.8, bendR: -0.2 });
      priceTag(790, 900, 0.85, 'HARGA', '#7a7f8a', true, (lt - 0.4) / 0.4);
      if (lt > 0.7) priceTag(800, 1080, 0.95 * easeOut((lt - 0.7) / 0.2), 'PROMO', '#e0455a', false, 0); } },
  { cam: [1.0, 540, 1000, 1.12, 540, 1000], grade: 'alert', draw(lt, u) {
      ctx.save(); ctx.filter = 'blur(10px)'; village('dusk', lt); ctx.restore();
      closeHead(470, 930, 400, 'nervous', { sweat: true, rot: Math.sin(lt * 9) * 0.03 });
      hourglass(890, 470, 0.75, u, lt);
      if (lt > 0.4) text('SAMPAI BILA?', 540, 200, 84, YEL); } },
  { cam: [1.0, 540, 950, 1.12, 560, 900], punch: true, grade: 'alert', draw(lt, u) {
      info('HARGA NAIK?', lt);
      for (let i = 0; i <= 5; i++) line([140, 1450 - i * 160, 960, 1450 - i * 160], 3, 'rgba(255,255,255,0.12)');
      line([140, 1450, 960, 1450], 8, '#e9eef5'); line([140, 1450, 140, 560], 8, '#e9eef5');
      const pts = [[140, 1300], [300, 1330], [430, 1310], [560, 1250], [700, 1050], [830, 820], [940, 600]], k = easeOut(u * 1.4) * (pts.length - 1);
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); let hx = pts[0][0], hy = pts[0][1];
      for (let i = 1; i < pts.length; i++) { const f = clamp(k - (i - 1)); if (f <= 0) break; hx = lerp(pts[i - 1][0], pts[i][0], f); hy = lerp(pts[i - 1][1], pts[i][1], f); ctx.lineTo(hx, hy); }
      ctx.lineWidth = 20; ctx.strokeStyle = '#ff3b30'; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.stroke();
      ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.9); ctx.beginPath(); ctx.moveTo(0, -45); ctx.lineTo(38, 20); ctx.lineTo(-38, 20); ctx.closePath(); fillStroke('#ff3b30', 0); ctx.restore();
      drawHead(250, 1560, 115, 'shock', {}); } },
  { cam: [1.0, 540, 1000, 1.08, 540, 1020], punch: true, grade: 'day', draw(lt, u) {
      const g = ctx.createRadialGradient(540, 1000, 50, 540, 1000, 1200); g.addColorStop(0, '#fff3c2'); g.addColorStop(1, '#f2a93b'); ctx.fillStyle = g; ctx.fillRect(-200, -200, W + 400, H + 400);
      ctx.save(); ctx.translate(540, 1000); ctx.rotate(lt * 0.4); for (let i = 0; i < 16; i++) { ctx.rotate(Math.PI / 8); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-90, -1400); ctx.lineTo(90, -1400); ctx.closePath(); ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fill(); } ctx.restore();
      text('TEKAN SEKARANG!', 540, 300, 92, YEL);
      const tap = (lt * 2.2) % 1, press = tap < 0.25 ? Math.sin(tap / 0.25 * Math.PI) : 0;
      if (tap < 0.5) for (let k = 0; k < 2; k++) { const rr2 = 180 + (tap * 2) * 260 + k * 60; circ(540, 900, rr2); ctx.lineWidth = 12; ctx.strokeStyle = `rgba(255,255,255,${0.7 * (1 - tap * 2)})`; ctx.stroke(); }
      glow(540, 900, 420, 'rgba(255,230,120,0.6)'); yellowBag(540, 930, 2.6 * (1 - press * 0.06));
      const fy = 760 + press * 60; line([1100, fy - 300, 650, fy + 40], 50, OL); line([1100, fy - 300, 650, fy + 40], 36, SKIN); circ(650, fy + 40, 34); fillStroke(SKIN, 7);
      const b = Math.sin(lt * 8) * 15; line([380 + b, 1350 + b, 230 + b, 1500 + b], 26, '#fff'); line([230 + b, 1410 + b, 230 + b, 1500 + b, 320 + b, 1500 + b], 26, '#fff'); } },
];

const GRADES = {
  day: () => vignette(0.25), dusk: () => vignette(0.4), night: () => { tint('rgba(20,30,80,0.18)'); vignette(0.55); },
  dark: () => { tint('rgba(10,10,30,0.35)'); vignette(0.75); }, morning: () => { tint('rgba(120,140,170,0.12)'); vignette(0.35); },
  alert: () => { tint('rgba(200,30,30,0.12)'); vignette(0.55); }, warm: () => { tint('rgba(255,150,60,0.12)'); vignette(0.45); }, info: () => vignette(0.35), angry: () => vignette(0.5), down: () => { tint('rgba(40,50,70,0.3)'); vignette(0.6); },
};

function drawCaption(t) {
  let idx = -1; for (let i = 0; i < CAPS.length; i++) if (CAPS[i].t <= t) idx = i; else break;
  if (idx < 0) return; const c = CAPS[idx]; const next = CAPS[idx + 1];
  if (t > c.e + 0.5 && (!next || next.t > t)) return;
  const age = t - c.t, s = lerp(0.85, 1, easeOut(age / 0.1));
  ctx.save(); ctx.translate(W / 2, H * 0.635); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 6;
  let size = 96; ctx.font = `800 ${size}px Poppins`; const mw = ctx.measureText(c.w).width; if (mw > 900) size = size * 900 / mw;
  text(c.w, 0, 0, size, c.h ? YEL : '#fff'); ctx.restore();
}

function renderAt(t) {
  const shot = SHOTS.find(s => t >= s.t && t < s.end) || SHOTS[SHOTS.length - 1];
  const lt = t - shot.t, u = clamp(lt / (shot.end - shot.t));
  const [s0, x0, y0, s1, x1, y1] = shot.cam; const e = ease(u);
  let sc = lerp(s0, s1, e); if (shot.punch) sc *= 1 + 0.1 * easeOut(lt / 0.15);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = 'none'; ctx.globalAlpha = 1; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(sc, sc); ctx.translate(-lerp(x0, x1, e), -lerp(y0, y1, e));
  shot.draw(lt, u); ctx.restore();
  (GRADES[shot.grade] || GRADES.day)();
  drawCaption(t);
  if (t > DURATION - 0.6) { ctx.fillStyle = `rgba(0,0,0,${clamp((t - (DURATION - 0.6)) / 0.5)})`; ctx.fillRect(0, 0, W, H); }
}

window.ready = (async () => {
  const f = new FontFace('Poppins', 'url(Poppins-ExtraBold.ttf)', { weight: '800' }); await f.load(); document.fonts.add(f);
  CAPS = await (await fetch('captions.json')).json();
  // v2: cut repeated lines + 1.2x speed
  const SEGS = await (await fetch('segments.json')).json(), SP = 1.2;
  const inCut = t => !SEGS.some(([a, b]) => t >= a - 0.01 && t < b);
  const mapT = t => { let off = 0; for (const [a, b] of SEGS) { if (t < b) return (off + Math.max(0, t - a)) / SP; off += b - a; } return off / SP; };
  CAPS = CAPS.filter(c => !inCut(c.t)).map(c => ({ ...c, t: mapT(c.t), e: mapT(c.e) }));
  DURATION = mapT(77.0); window.DURATION = DURATION;
  SHOTS.forEach(sh => sh.t = mapT(sh.t));
  for (let i = SHOTS.length - 1; i >= 0; i--) { const end = i < SHOTS.length - 1 ? SHOTS[i + 1].t : DURATION; if (end - SHOTS[i].t < 0.3) SHOTS.splice(i, 1); }
  SHOTS.forEach((sh, i) => sh.end = i < SHOTS.length - 1 ? SHOTS[i + 1].t : DURATION);
  // v3: urgency CTA replaces old ending
  const CT = await (await fetch('cta.json')).json();
  CAPS = CAPS.filter(c => c.t < CT.cut).concat(CT.words);
  for (let i = SHOTS.length - 1; i >= 0; i--) if (SHOTS[i].t >= CT.cut - 0.05) SHOTS.splice(i, 1);
  CTA_SHOTS.forEach((sh, i) => { sh.t = CT.shots[i]; SHOTS.push(sh); });
  DURATION = CT.dur; window.DURATION = DURATION;
  SHOTS.forEach((sh, i) => sh.end = i < SHOTS.length - 1 ? SHOTS[i + 1].t : DURATION);
  window.SHOTS_MID = SHOTS.map(sh => sh.t + (sh.end - sh.t) * 0.7);
  renderAt(0); return true;
})();
window.renderAt = renderAt; window.DURATION = DURATION;

window.frameJPEG = (t) => { renderAt(t); return cv.toDataURL('image/jpeg', 0.9); };
