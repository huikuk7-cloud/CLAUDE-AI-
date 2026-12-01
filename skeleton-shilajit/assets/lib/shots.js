// Shot list for the shilajit gummies script. Times are film seconds (voice is the clock).
// Each shot starts ~0.22 s before its sentence so the 0.45 s dissolve is centred on the cut.
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = (u) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(u));
const sm = (a, b, t) => ease((t - a) / (b - a));

export const DURATION = 57.3;
const B = [0, 5.16, 10.52, 12.42, 16.06, 21.2, 25.92, 29.74, 35.32, 38.82, 41.82, 45.82, 48.2, 51.2, 55.62];
const T = (i) => (i === 0 ? 0 : B[i] - 0.22);

// health 0 (dull, slumped) -> 1 (bright, upright) across the two weeks
function health(t) {
  const k = [[0, 0], [5.6, 0], [10.4, 0.25], [12.4, 0.38], [21, 0.55], [29.7, 0.72], [33, 1], [99, 1]];
  for (let i = 0; i < k.length - 1; i++) if (t < k[i + 1][0]) return k[i][1] + (k[i + 1][1] - k[i][1]) * ease((t - k[i][0]) / (k[i + 1][0] - k[i][0]));
  return 1;
}
const chewing = (a, b) => (t) => (t > a && t < b ? 0.16 * Math.abs(Math.sin((t - a) * 11)) : 0);

function jogMod(p, t) {
  const ph = t * Math.PI * 2 * 1.7, s = Math.sin(ph);
  p.thL = [0.65 * s, 0.03]; p.thR = [-0.65 * s, 0.03];
  p.knL = 0.25 + 0.8 * Math.max(0, -s); p.knR = 0.25 + 0.8 * Math.max(0, s);
  p.shL = [0.15, -0.55 * s]; p.shR = [0.15, 0.55 * s]; p.elL = [1.35, 0]; p.elR = [1.35, 0];
  p.bob = 0.035 * Math.abs(Math.cos(ph)); p.spine = 0.12;
}


const V = (F, joint, x, y, z) => F.wpos(F.SK.joints[joint], new F.THREE.Vector3(), x, y, z);
const mouthT = (F) => F.mouthPos(new F.THREE.Vector3()).add(new F.THREE.Vector3(-0.015, -0.02, 0.06));
const jarHand = (F, w = 1) => ({ side: "L", target: V(F, "chest", 0.13, 0.2, 0.24), w, pole: new F.THREE.Vector3(0.6, -0.5, -0.6) });

export const shots = [
  // 1 Hook: tired skeleton on the bench, glances at the jar
  { t0: T(0), set: "field", pos: [0, 0, 0],
    poses: [[0, "sit"]], expr: [[0, "tired"], [3.1, "curious"]],
    poseMod: (p, t) => { p.headY = 0.55 * sm(3.0, 3.6, t); p.headX += -0.05 * sm(3.0, 3.6, t); },
    fx: (t, F) => { F.jar.visible = true; F.jar.position.set(0.52, 0.46 + 0.14, 0.02); },
    tx: "dissolve", cam: { follow: "hips", keys: [[0, { d: 4.9, az: 0.28, el: 0.12, off: [0.15, 0.25, 0] }], [T(1) + 0.4, { d: 2.6, az: 0.0, el: 0.05, off: [0.15, 0.36, 0] }]] } },
  // 2 Day 1: eats a gummy, minerals light up the bones
  { t0: T(1), set: "field", pos: [0, 0, 0],
    poses: [[0, "sit"], [5.35, "sitEat"], [6.55, "sit"]], expr: [[0, "curious"], [6.9, "happy"], [7.1, "excited"], [8.6, "happy"]],
    chew: chewing(6.4, 7.7),
    ik: (t, F) => ({ side: "R", target: mouthT(F), w: F.smooth(5.3, 5.85, t) * (1 - F.smooth(6.45, 6.9, t)), pole: new F.THREE.Vector3(-0.8, -0.4, -0.4) }),
    fx: (t, F) => {
      F.jar.visible = true; F.jar.position.set(0.52, 0.6, 0.02);
      const g = F.gummies[0];
      if (t > 5.0 && t < 6.5) { g.visible = true; const hp = F.handPos("R"); if (t < 6.2) g.position.copy(hp); else { const m = F.mouthPos(); g.position.copy(hp.lerp(m, F.ease((t - 6.2) / 0.3))); g.scale.setScalar(0.042 * (1 - 0.7 * F.ease((t - 6.2) / 0.3))); } if (t < 6.2) g.scale.setScalar(0.042); g.rotation.set(0.3, t * 2, 0); }
      F.flow(F.P.mineral, t, 7.35, 10.6, 0.55, 0.5, 1);
    },
    tx: "whip", cam: { follow: "chest", punches: [7.08], keys: [[T(1), { d: 1.95, az: -0.25, el: 0.05, off: [0, 0.18, 0] }], [6.4, { d: 1.2, az: -0.08, el: 0.03, off: [0, 0.26, 0] }], [T(2) + 0.35, { d: 2.9, az: 0.12, el: 0.07, off: [0, 0.0, 0] }]] } },
  // 3 Not easily tired: jogging along the field
  { t0: T(2), set: "field", pos: [0, 0, 1.4], rotY: Math.PI / 2,
    move: (t, root) => { root.position.x = -1.3 + 2.4 * ease((t - T(2)) / (T(3) - T(2) + 0.45)); },
    poses: [[0, "stand"]], poseMod: jogMod, expr: [[0, "happy"]], noSlump: true,
    fx: (t, F) => { F.flow(F.P.mineral, t, T(2), T(3) + 0.5, 0.9, 0.2, 0.6); },
    tx: "zoom", cam: { follow: "hips", keys: [[T(2), { d: 4.3, az: 0.95, el: 0.06, off: [0, 0.1, 0] }], [T(3) + 0.35, { d: 2.8, az: 0.4, el: 0.04, off: [0, 0.15, 0] }]] } },
  // 4 Day 3: office, brain lights up, focused
  { t0: T(3), set: "office", pos: [0, 0, 0],
    poses: [[0, "sitType"]], expr: [[0, "neutral"], [13.25, "focused"], [15.0, "happy"]],
    poseMod: (p, t) => { p.elL[0] += 0.08 * Math.sin(t * 22); p.elR[0] += 0.08 * Math.cos(t * 19); },
    fx: (t, F) => { F.xrayHead(F.smooth(13.2, 14.2, t)); F.sparkle(F.P.dopa, F.headPos(), 0.12, t, 14.4, 16.3, 0.5); },
    tx: "whip", cam: { follow: "chest", punches: [14.18], keys: [[T(3), { d: 3.1, az: -0.5, el: 0.17, off: [0, 0.1, 0] }], [T(4) + 0.4, { d: 1.6, az: -0.15, el: 0.09, off: [0, 0.3, 0] }]] } },
  // 5 Dopamine + oxygen to the brain: dive into the head, then ease back out
  { t0: T(4), set: "office", pos: [0, 0, 0],
    poses: [[0, "sitType"]], expr: [[0, "focused"], [18.2, "excited"], [19.4, "happy"]],
    poseMod: (p, t) => { p.elL[0] += 0.06 * Math.sin(t * 22); p.elR[0] += 0.06 * Math.cos(t * 19); },
    fx: (t, F) => {
      F.xrayHead(1);
      F.sparkle(F.P.dopa, F.headPos(), 0.13, t, 16.3, 18.9, 1);
      const from = F.wpos(F.SK.joints.chest, new F.THREE.Vector3(), 0, 0.12, 0.02); F.stream(F.P.oxygen, from, F.headPos(), t, 18.7, 21.3, 0.9, 0.018, 1);
    },
    tx: "zoom", cam: { follow: "head", followY: 0.11, punches: [18.1], keys: [[T(4), { d: 1.25, az: -0.3, el: 0.05, off: [0, 0, 0] }], [18.4, { d: 0.52, az: -0.05, el: 0.02, off: [0, 0, 0] }], [T(5) + 0.45, { d: 1.45, az: 0.2, el: 0.02, off: [0, -0.1, 0] }]] } },
  // 6 Week 1: park, muscle layer rebuilds piece by piece
  { t0: T(5), set: "park", pos: [0, 0, 0],
    poses: [[0, "stand"], [22.6, "inspect"], [25.0, "stand"]], expr: [[0, "neutral"], [22.6, "curious"], [24.6, "happy"]],
    fx: (t, F) => { F.showMuscles(F.smooth(21.3, 25.2, t), 1, 0.62); },
    tx: "dissolve", cam: { follow: "chest", keys: [[T(5), { d: 3.9, az: 0.5, el: 0.06, off: [0, -0.22, 0] }], [T(6) + 0.4, { d: 1.75, az: 0.1, el: 0.06, off: [0, 0.06, 0] }]] } },
  // 7 Muscle mass + recovery: flex, muscles pump, orbit and pull out
  { t0: T(6), set: "park", pos: [0, 0, 0], noSlump: true,
    poses: [[0, "stand"], [26.0, "flex"]], expr: [[0, "happy"], [26.3, "proud"], [27.4, "excited"]],
    fx: (t, F) => { F.showMuscles(1, 1 + 0.16 * F.smooth(26.4, 27.6, t), 0.68); },
    tx: "zoom", cam: { follow: "chest", punches: [27.12], keys: [[T(6), { d: 1.9, az: -0.95, el: 0.06, off: [0, 0.05, 0] }], [T(7) + 0.4, { d: 3.2, az: 0.9, el: 0.09, off: [0, -0.05, 0] }]] } },
  // 8 Two weeks: gold glow sweeps the skeleton, stamina up
  { t0: T(7), set: "field", pos: [0, 0, 0.6], noSlump: true,
    poses: [[0, "stand"], [32.1, "victory"]], expr: [[0, "happy"], [32.2, "excited"]],
    gold: (t) => 0.95 * sm(30.1, 31.9, t) - 0.35 * sm(33.2, 35, t),
    fx: (t, F) => {
      const u = F.smooth(29.9, 31.9, t); F.ring.position.set(0, 0.05 + 1.85 * u, 0.6); F.ring.material.opacity = Math.sin(Math.PI * u) * 0.9; F.ring.scale.setScalar(1 - 0.35 * u);
      F.flow(F.P.gold, t, 31.6, 35.4, 0.7, 0.4, 0.9);
    },
    tx: "flash", cam: { follow: "hips", punches: [32.22], keys: [[T(7), { d: 2.2, az: -0.35, el: 0.04, off: [0, 0.2, 0] }], [T(8) + 0.4, { d: 4.5, az: 0.3, el: 0.07, off: [0, 0.2, 0] }]] } },
  // 9 Brain fog clears: close on the face, fog lifts
  { t0: T(8), set: "field", pos: [0, 0, 0.6], noSlump: true,
    poses: [[0, "stand"]], expr: [[0, "neutral"], [36.5, "curious"], [37.9, "happy"]],
    poseMod: (p, t) => { p.headZ = 0.06 * Math.sin(t * 1.3); },
    fx: (t, F) => {
      const hp = F.headPos(); const clear = F.smooth(36.4, 38.3, t);
      F.fogMat.opacity = 0.75 * (1 - clear);
      F.fogs.forEach((f, i) => { const a = i / F.fogs.length * 6.283 + t * 0.4; const r = 0.14 + 0.3 * clear; f.position.set(hp.x + Math.cos(a) * r, hp.y + 0.02 + Math.sin(i * 1.7) * 0.07 + 0.15 * clear, hp.z + 0.1 + Math.sin(a) * r * 0.4); });
      F.xrayHead(0.6 * F.smooth(37.4, 38.4, t));
    },
    tx: "dissolve", cam: { follow: "head", followY: 0.11, keys: [[T(8), { d: 1.7, az: 0.3, el: 0.05, off: [0, -0.05, 0] }], [T(9) + 0.45, { d: 0.82, az: 0.05, el: 0.02, off: [0, 0, 0] }]] } },
  // 10 Muscles look defined: proud hands-on-hips, low hero angle
  { t0: T(9), set: "field", pos: [0, 0, 0.6], noSlump: true,
    poses: [[0, "stand"], [38.9, "hips"]], expr: [[0, "happy"], [39.3, "proud"]],
    gold: () => 0.3,
    fx: (t, F) => { F.showMuscles(1, 1.18, 0.5); F.sparkle(F.P.gold, F.wpos(F.SK.joints.chest, new F.THREE.Vector3(), 0, 0.1, 0), 0.45, t, 38.9, 41.8, 0.6); },
    tx: "zoom", cam: { follow: "hips", punches: [41.26], keys: [[T(9), { d: 3.8, az: -0.3, el: -0.13, off: [0, 0.2, 0] }], [T(10) + 0.4, { d: 2.0, az: -0.05, el: -0.08, off: [0, 0.38, 0] }]] } },
  // 11 Product: holds the gummies jar up to camera, winks
  { t0: T(10), set: "field", pos: [0, 0, 0.6], noSlump: true,
    poses: [[0, "stand"], [41.9, "holdJar"]], expr: [[0, "happy"], [42.6, "excited"], [45.0, "wink"]],
    ik: (t, F) => jarHand(F, F.smooth(41.9, 42.4, t)),
    fx: (t, F) => {
      F.box.visible = true; F.box.position.set(0.55, 0.46 + 0.19, -0.02);
      F.jar.visible = true; const hp = F.handPos("L"); F.jar.position.set(hp.x - 0.005, hp.y + 0.07, hp.z + 0.05);
    },
    tx: "flash", cam: { follow: "chest", keys: [[T(10), { d: 2.5, az: 0.2, el: 0.05, off: [0.05, 0.05, 0] }], [T(11) + 0.32, { d: 1.25, az: 0.05, el: 0.03, off: [0.08, 0.22, 0] }]] } },
  // 12 Two a day, chew like candy: two gummies pop out and into the mouth
  { t0: T(11), set: "field", pos: [0, 0, 0.6], noSlump: true,
    poses: [[0, "holdJar"], [46.45, "eat"], [47.4, "holdJar"]], expr: [[0, "excited"], [46.9, "happy"]],
    chew: chewing(46.85, 48.3),
    ik: (t, F) => [jarHand(F), { side: "R", target: mouthT(F), w: F.smooth(46.4, 46.75, t) * (1 - F.smooth(47.2, 47.6, t)), pole: new F.THREE.Vector3(-0.8, -0.4, -0.4) }],
    fx: (t, F) => {
      F.jar.visible = true; const hp = F.handPos("L"); F.jar.position.set(hp.x - 0.005, hp.y + 0.07, hp.z + 0.05);
      const top = new F.THREE.Vector3(hp.x, hp.y + 0.24, hp.z + 0.05);
      [[45.95, -1], [46.25, 1]].forEach(([ts, side], i) => {
        const g = F.gummies[i + 1]; const u = (t - ts) / 0.7; if (u < 0 || u > 1.05) return; g.visible = true;
        const m = F.mouthPos(); const k = F.clamp(u);
        g.position.set(F.lerp(top.x + side * 0.05, m.x, k), F.lerp(top.y, m.y, k) + Math.sin(Math.PI * k) * 0.18, F.lerp(top.z, m.z, k));
        g.scale.setScalar(0.03 * (1 - 0.6 * F.ease((k - 0.8) / 0.2))); g.rotation.set(t * 5, t * 3, 0);
      });
    },
    tx: "whip", cam: { follow: "head", followY: 0.08, punches: [46.42], keys: [[T(11), { d: 0.9, az: 0.12, el: 0.03, off: [0.02, -0.06, 0] }], [T(12) + 0.45, { d: 1.65, az: -0.1, el: 0.03, off: [0, -0.1, 0] }]] } },
  // 13 Tasty, not like earthy resin: disgusted at the resin lump
  { t0: T(12), set: "field", pos: [0, 0, 0.6], noSlump: true,
    poses: [[0, "holdJar"], [49.15, "disgust"]], expr: [[0, "happy"], [49.3, "disgust"]],
    chew: chewing(47.9, 48.9),
    ik: (t, F) => (t < 49.15 ? jarHand(F) : { side: "L", target: V(F, "chest", 0.17, 0.24, 0.22), w: 1, pole: new F.THREE.Vector3(0.7, -0.5, -0.5) }),
    fx: (t, F) => {
      if (t < 49.2) { F.jar.visible = true; const hp = F.handPos("L"); F.jar.position.set(hp.x - 0.005, hp.y + 0.07, hp.z + 0.05); }
      if (t > 49.0) {
        F.resin.visible = true; const hl = F.handPos("L"); F.resin.position.set(hl.x, hl.y + 0.03, hl.z + 0.02); F.resin.rotation.set(0.3, t * 0.6, 0.2);
        F.stinks.forEach((s, i) => { s.visible = true; s.material.opacity = 0.9 * F.smooth(49.3, 49.7, t); const up = ((t * 0.5 + i / 3) % 1); s.position.set(hl.x + (i - 1) * 0.03, hl.y + 0.06 + up * 0.08, hl.z + 0.02); s.scale.setScalar(0.8 + up * 0.4); });
      }
    },
    tx: "dissolve", cam: { follow: "chest", punches: [48.64], keys: [[T(12), { d: 2.1, az: -0.1, el: 0.05, off: [0.05, 0.15, 0] }], [T(13) + 0.32, { d: 1.35, az: -0.22, el: 0.04, off: [0.1, 0.2, 0] }]] } },
  // 14 Payday, sells out fast, unusual price: office, shock punch-in
  { t0: T(13), set: "office", pos: [-0.9, 0, 0.9], noSlump: true,
    poses: [[0, "stand"], [53.35, "shock"], [54.6, "hips"]], expr: [[0, "curious"], [53.45, "shocked"], [54.6, "excited"]],
    poseMod: (p, t) => { if (t < 53.3) { p.headZ = 0.12; p.shR = [0.3, 1.1]; p.elR = [2.3, 0]; } },
    tx: "whip", cam: { follow: "chest", punch: 53.55, keys: [[T(13), { d: 2.7, az: 0.3, el: 0.06, off: [0, 0.05, 0] }], [53.5, { d: 1.85, az: 0.12, el: 0.05, off: [0, 0.15, 0] }], [T(14) + 0.4, { d: 2.0, az: 0.05, el: 0.05, off: [0, 0.1, 0] }]] } },
  // 15 CTA: points down-left at the yellow basket, camera pulls out
  { t0: T(14), set: "field", pos: [0, 0, 0.6], noSlump: true,
    poses: [[0, "stand"], [55.6, "point"]], expr: [[0, "excited"], [56.4, "wink"]],
    gold: () => 0.25,
    fx: (t, F) => { F.box.visible = true; F.box.position.set(0.55, 0.65, -0.02); },
    tx: "zoom", cam: { follow: "chest", punches: [56.3], keys: [[T(14), { d: 1.6, az: 0.25, el: 0.04, off: [-0.1, 0.02, 0] }], [DURATION, { d: 3.3, az: 0.05, el: 0.1, off: [-0.15, -0.15, 0] }]] } },
];

export const spec = { duration: DURATION, dissolve: 0.45, health, shots };
