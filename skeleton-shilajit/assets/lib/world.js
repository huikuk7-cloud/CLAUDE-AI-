// Skeleton Shilajit: Three.js world driven by HyperFrames time (pure function of t).
import * as THREE from "./three.module.js";
import { RoomEnvironment } from "./jsm/environments/RoomEnvironment.js";
import { EffectComposer } from "./jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "./jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "./jsm/postprocessing/UnrealBloomPass.js";
import { BokehPass } from "./jsm/postprocessing/BokehPass.js";
import { OutputPass } from "./jsm/postprocessing/OutputPass.js";

// ---------------------------------------------------------------- utils
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const ease = (u) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(u)); // power2.inOut-like
const easeOut = (u) => 1 - Math.pow(1 - clamp(u), 3);
const smooth = (a, b, t) => ease((t - a) / (b - a));
const hash = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const springPop = (u) => { u = clamp(u); return 1 - Math.exp(-6 * u) * Math.cos(9 * u); };

function canvasTex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
const radialTex = canvasTex(128, 128, (g, w) => {
  const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
  gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.35, "rgba(255,255,255,0.55)"); gr.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = gr; g.fillRect(0, 0, w, w);
});

const noiseTex = canvasTex(256, 256, (g, w, h) => { const im = g.createImageData(w, h); for (let i = 0; i < w * h; i++) { const v = 128 + (hash(i * 0.37) - 0.5) * 90 + Math.sin(i * 0.013) * 20; im.data[i * 4] = im.data[i * 4 + 1] = im.data[i * 4 + 2] = v; im.data[i * 4 + 3] = 255; } g.putImageData(im, 0, 0); });
noiseTex.colorSpace = THREE.NoColorSpace; noiseTex.wrapS = noiseTex.wrapT = THREE.RepeatWrapping;

export function buildWorld(canvas, shotsSpec) {
  const W = 1080, H = 1920;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.92;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xdff1ff, 26, 80);
  const camera = new THREE.PerspectiveCamera(34, W / H, 0.05, 200);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.28;

  // ---------------------------------------------------------- lights
  const hemi = new THREE.HemisphereLight(0xe6f4ff, 0x7aa860, 0.7); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff0d8, 2.7); sun.position.set(-3, 6, 5); scene.add(sun); scene.add(sun.target);
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
  Object.assign(sun.shadow.camera, { left: -2.4, right: 2.4, top: 2.4, bottom: -2.4, near: 0.5, far: 20 }); sun.shadow.camera.updateProjectionMatrix();
  const rim = new THREE.DirectionalLight(0xcfe8ff, 1.4); rim.position.set(3, 3, -4); scene.add(rim);
  const fill = new THREE.DirectionalLight(0xffffff, 0.5); fill.position.set(2, 1.5, 4); scene.add(fill);

  // ---------------------------------------------------------- sky
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(0x3d9cf5) }, mid: { value: new THREE.Color(0x9fd3ff) }, bot: { value: new THREE.Color(0xeaf7ff) } },
    vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ",
    fragmentShader: "uniform vec3 top; uniform vec3 mid; uniform vec3 bot; varying vec3 vP; void main(){ float h=vP.y; vec3 c = h>0.12? mix(mid,top,smoothstep(0.12,0.7,h)) : mix(bot,mid,smoothstep(-0.05,0.12,h)); gl_FragColor=vec4(c,1.0);} ",
  });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(120, 32, 16), skyMat); scene.add(sky);
  // soft clouds
  const cloudMat = new THREE.SpriteMaterial({ map: radialTex, color: 0xffffff, transparent: true, opacity: 0.85, depthWrite: false, fog: false });
  const clouds = new THREE.Group(); scene.add(clouds);
  for (let i = 0; i < 9; i++) {
    const cl = new THREE.Group();
    for (let k = 0; k < 5; k++) { const s = new THREE.Sprite(cloudMat); s.scale.set(9 + hash(i * 9 + k) * 6, 4 + hash(i * 3 + k) * 2, 1); s.position.set(k * 4 - 8, hash(i + k * 7) * 1.5, 0); cl.add(s); }
    cl.position.set(-50 + i * 13, 20 + hash(i) * 10, -70 - hash(i + 4) * 10); clouds.add(cl);
  }

  // ---------------------------------------------------------- materials
  const M = {
    bone: new THREE.MeshPhysicalMaterial({ color: 0xb8ad98, roughness: 0.42, metalness: 0.0, emissive: 0x000000, clearcoat: 0.15, clearcoatRoughness: 0.6, bumpMap: noiseTex, bumpScale: 0.8 }),
    skull: new THREE.MeshPhysicalMaterial({ color: 0xb8ad98, roughness: 0.4, transparent: true, opacity: 1, clearcoat: 0.35, clearcoatRoughness: 0.45, bumpMap: noiseTex, bumpScale: 0.6 }),
    dark: new THREE.MeshBasicMaterial({ color: 0x1b1411 }),
    eye: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.15, clearcoat: 1 }),
    pupil: new THREE.MeshBasicMaterial({ color: 0x111111 }),
    brow: new THREE.MeshStandardMaterial({ color: 0x2a1a12, roughness: 0.8 }),
    teeth: new THREE.MeshStandardMaterial({ color: 0xfaf6ea, roughness: 0.3 }),
    songkok: new THREE.MeshPhysicalMaterial({ color: 0x121214, roughness: 0.88, sheen: 1, sheenColor: new THREE.Color(0x5a5a6a), sheenRoughness: 0.35 }),
    muscle: new THREE.MeshStandardMaterial({ color: 0xe0606a, roughness: 0.45, transparent: true, opacity: 0.6, emissive: 0x5a0a10, depthWrite: false }),
    brain: new THREE.MeshStandardMaterial({ color: 0x8fd2ff, emissive: 0x2a8cff, emissiveIntensity: 1.5, roughness: 0.3, transparent: true, opacity: 0.0 }),
    shadow: new THREE.MeshBasicMaterial({ map: radialTex, color: 0x000000, transparent: true, opacity: 0.2, depthWrite: false }),
  };
  const shellMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.FrontSide,
    uniforms: { tint: { value: new THREE.Color(0xd8f1ff) }, op: { value: 1.0 } },
    vertexShader: "varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }",
    fragmentShader: "uniform vec3 tint; uniform float op; varying vec3 vN; varying vec3 vV; void main(){ float f = pow(1.0-abs(dot(normalize(vN),normalize(vV))),2.2); float a = (0.025 + 0.4*f)*op; vec3 c = mix(tint, vec3(1.0), f*0.6); gl_FragColor = vec4(c, a); }",
  });

  // ---------------------------------------------------------- skeleton rig
  const SK = { joints: {}, muscles: [], shells: [] };
  const J = (name, parent, x, y, z) => { const o = new THREE.Group(); o.position.set(x, y, z); parent.add(o); SK.joints[name] = o; return o; };
  const capsule = (r, len, mat, parent, y = -len / 2) => { const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 6, 12), mat); m.position.y = y; parent.add(m); return m; };
  const sphere = (r, mat, parent, x = 0, y = 0, z = 0, sx = 1, sy = 1, sz = 1) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), mat); m.position.set(x, y, z); m.scale.set(sx, sy, sz); parent.add(m); return m; };
  const shell = (geo, parent, x, y, z, sx = 1, sy = 1, sz = 1) => { const m = new THREE.Mesh(geo, shellMat); m.position.set(x, y, z); m.scale.set(sx, sy, sz); m.renderOrder = 10; parent.add(m); SK.shells.push(m); return m; };
  const muscle = (parent, x, y, z, sx, sy, sz, order) => { const m = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 14), M.muscle); m.position.set(x, y, z); m.userData = { base: new THREE.Vector3(sx, sy, sz), order }; m.renderOrder = 5; parent.add(m); SK.muscles.push(m); return m; };

  const boneGeoCache = {};
  const longBone = (len, r, parent, x = 0, z = 0) => {
    const key = len + ":" + r;
    if (!boneGeoCache[key]) {
      const pts = []; const N = 18;
      for (let i = 0; i <= N; i++) { const u = i / N; const end = Math.min(u, 1 - u); const bulge = 1 + 0.9 * Math.exp(-Math.pow(end / 0.07, 2)) + 0.25 * Math.exp(-Math.pow(end / 0.2, 2)); pts.push(new THREE.Vector2(Math.max(0.0005, r * bulge * (i === 0 || i === N ? 0.25 : 1)), -u * len)); }
      boneGeoCache[key] = new THREE.LatheGeometry(pts, 14);
    }
    const m = new THREE.Mesh(boneGeoCache[key], M.bone); m.position.set(x, 0, z); parent.add(m); return m;
  };
  const root = new THREE.Group(); scene.add(root); SK.root = root;
  const hips = J("hips", root, 0, 0.95, 0);
  // pelvis
  for (const s of [-1, 1]) { const wing = new THREE.Mesh(new THREE.SphereGeometry(0.08, 22, 14, 0, Math.PI), M.bone); wing.scale.set(1, 1.05, 0.42); wing.rotation.set(0, s * 0.9 + (s > 0 ? Math.PI : 0), 0); wing.position.set(s * 0.09, 0.05, -0.01); wing.material.side = THREE.DoubleSide; hips.add(wing); }
  const sac = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.12, 12), M.bone); sac.rotation.x = Math.PI; sac.position.set(0, 0.0, -0.045); hips.add(sac);
  const pub = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.018, 8, 24, Math.PI), M.bone); pub.rotation.set(Math.PI / 2 + 0.35, 0, Math.PI); pub.position.set(0, -0.04, 0.0); hips.add(pub);
  for (const s of [-1, 1]) sphere(0.03, M.bone, hips, s * 0.1, -0.02, 0.0, 1, 1, 1);
  // spine
  const spine = J("spine", hips, 0, 0.06, -0.02);
  for (let i = 0; i < 6; i++) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.026, 0.035, 12), M.bone); v.position.y = 0.025 + i * 0.045; spine.add(v); const sp = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.022, 0.03), M.bone); sp.position.set(0, 0.022 + i * 0.045, -0.03); spine.add(sp); const tp = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.01, 0.012), M.bone); tp.position.set(0, 0.025 + i * 0.045, -0.012); spine.add(tp); }
  const chest = J("chest", spine, 0, 0.28, 0);
  for (let i = 0; i < 6; i++) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.022, 0.03, 10), M.bone); v.position.set(0, 0.02 + i * 0.04, -0.01); chest.add(v); }
  // ribs: curved tubes from spine round to the sternum
  for (let i = 0; i < 7; i++) {
    const r = 0.135 - Math.abs(i - 2.2) * 0.011, y0 = 0.25 - i * 0.032;
    for (const sd of [-1, 1]) {
      const c = new THREE.CatmullRomCurve3([new THREE.Vector3(sd * 0.018, y0, -0.025), new THREE.Vector3(sd * r * 0.8, y0 - 0.006, -0.03), new THREE.Vector3(sd * r, y0 - 0.025, 0.04), new THREE.Vector3(sd * r * 0.78, y0 - 0.055, 0.11), new THREE.Vector3(sd * 0.03, y0 - 0.075 - i * 0.004, 0.137)]);
      const rib = new THREE.Mesh(new THREE.TubeGeometry(c, 36, 0.0092, 6), M.bone); rib.scale.set(1, 1, 1); chest.add(rib);
    }
  }
  const sternum = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.17, 0.018), M.bone); sternum.position.set(0, 0.15, 0.135); sternum.rotation.x = -0.15; chest.add(sternum);
  // clavicles
  for (const s of [-1, 1]) { const c = capsule(0.012, 0.15, M.bone, chest, 0); c.rotation.z = s * (Math.PI / 2 - 0.15); c.position.set(s * 0.085, 0.27, 0.09); }
  // torso shell + muscles on torso
  shell(new THREE.SphereGeometry(1, 28, 20), chest, 0, 0.13, 0.02, 0.185, 0.27, 0.14);
  shell(new THREE.SphereGeometry(1, 24, 16), spine, 0, 0.1, 0.0, 0.145, 0.17, 0.11);
  muscle(chest, -0.065, 0.2, 0.115, 0.07, 0.055, 0.03, 4); muscle(chest, 0.065, 0.2, 0.115, 0.07, 0.055, 0.03, 4); // pecs
  for (let r = 0; r < 3; r++) for (const s of [-1, 1]) muscle(spine, s * 0.032, 0.2 - r * 0.06, 0.105, 0.028, 0.026, 0.016, 6 + r);
  // neck + head
  const neck = J("neck", chest, 0, 0.3, -0.01);
  for (let i = 0; i < 3; i++) { const v = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.02, 0.025, 10), M.bone); v.position.y = 0.018 + i * 0.03; neck.add(v); }
  shell(new THREE.CylinderGeometry(0.05, 0.06, 0.12, 20, 1, true), neck, 0, 0.05, 0);
  const head = J("head", neck, 0, 0.1, 0.0);
  // skull
  const skull = new THREE.Group(); skull.position.set(0, 0.11, 0.0); head.add(skull); SK.skull = skull;
  const cranium = sphere(0.118, M.skull, skull, 0, 0.02, -0.005, 1, 1.05, 1.1);
  const face = sphere(0.09, M.skull, skull, 0, -0.045, 0.045, 1.0, 0.95, 0.9);
  
  // eye sockets (dark), eyeballs and pupils
  SK.eyes = [];
  for (const s of [-1, 1]) {
    const sock = sphere(0.034, M.dark, skull, s * 0.043, 0.0, 0.098, 1.05, 1.0, 0.5);
    const eyeG = new THREE.Group(); eyeG.position.set(s * 0.043, 0.0, 0.1); skull.add(eyeG);
    const ball = sphere(0.026, M.eye, eyeG, 0, 0, 0);
    const pupil = new THREE.Mesh(new THREE.CircleGeometry(0.011, 20), M.pupil); pupil.position.z = 0.0262; ball.add(pupil);
    const shine = new THREE.Mesh(new THREE.CircleGeometry(0.0035, 10), new THREE.MeshBasicMaterial({ color: 0xffffff })); shine.position.set(0.005, 0.005, 0.0266); ball.add(shine);
    SK.eyes.push({ g: eyeG, ball, pupil, s });
  }
  // brows
  SK.brows = [];
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.0085, 0.045, 4, 8), M.brow); b.rotation.z = Math.PI / 2; const bg = new THREE.Group(); bg.position.set(s * 0.045, 0.045, 0.112); bg.add(b); skull.add(bg); SK.brows.push({ g: bg, s }); }
  // nose cavity
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.014, 0.03, 3), M.dark); nose.rotation.z = Math.PI; nose.position.set(0, -0.045, 0.125); skull.add(nose);
  // upper teeth (fixed) + jaw with lower teeth (curve controls smile)
  SK.upperTeeth = []; SK.lowerTeeth = [];
  for (let i = 0; i < 8; i++) { const x = (i - 3.5) * 0.0118; const t = new THREE.Mesh(new THREE.CapsuleGeometry(0.0052, 0.007, 3, 8), M.teeth); t.scale.set(1, 1, 0.8); t.position.set(x, -0.08, 0.116 - x * x * 3.5); skull.add(t); SK.upperTeeth.push(t); }
  const jaw = new THREE.Group(); jaw.position.set(0, -0.07, 0.0); skull.add(jaw); SK.jaw = jaw;
  const jawBone = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.016, 8, 20, Math.PI), M.skull); jawBone.rotation.x = Math.PI / 2; jawBone.rotation.z = Math.PI; jawBone.position.set(0, -0.035, 0.035); jaw.add(jawBone);
  const chin = sphere(0.03, M.skull, jaw, 0, -0.04, 0.095, 1.3, 0.8, 0.8);
  for (let i = 0; i < 8; i++) { const x = (i - 3.5) * 0.0118; const t = new THREE.Mesh(new THREE.CapsuleGeometry(0.005, 0.006, 3, 8), M.teeth); t.scale.set(1, 1, 0.8); t.position.set(x, -0.024, 0.11 - x * x * 3.5); jaw.add(t); SK.lowerTeeth.push({ m: t, x }); }
  // songkok
  const songkok = new THREE.Group(); songkok.position.set(0, 0.112, -0.012); songkok.rotation.x = -0.14; skull.add(songkok);
  const sk1 = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.104, 0.062, 40), M.songkok); sk1.scale.set(1.0, 1, 0.92); songkok.add(sk1);
  const skTop = new THREE.Mesh(new THREE.CylinderGeometry(0.097, 0.1, 0.005, 40), new THREE.MeshStandardMaterial({ color: 0x24242a, roughness: 0.7 })); skTop.position.y = 0.032; skTop.scale.set(1, 1, 0.92); songkok.add(skTop);
  const skBand = new THREE.Mesh(new THREE.CylinderGeometry(0.1045, 0.1055, 0.006, 40, 1, true), new THREE.MeshStandardMaterial({ color: 0x8a6a2a, roughness: 0.4, metalness: 0.6 })); skBand.position.y = -0.026; skBand.scale.set(1, 1, 0.92); songkok.add(skBand);
  // brain (inside skull, visible when skull fades)
  const brain = new THREE.Group(); brain.position.set(0, 0.035, -0.005); skull.add(brain); SK.brain = brain;
  for (let i = 0; i < 26; i++) { const a = hash(i) * 6.283, b = (hash(i * 3) - 0.3) * 1.4; const m = sphere(0.032, M.brain, brain, Math.cos(a) * Math.cos(b) * 0.055, Math.sin(b) * 0.04, Math.sin(a) * Math.cos(b) * 0.065); m.renderOrder = 4; }

  // arms
  SK.arm = {};
  for (const [side, s] of [["L", 1], ["R", -1]]) {
    const sh = J("shoulder" + side, chest, s * 0.17, 0.25, 0.0);
    sphere(0.03, M.bone, sh, 0, 0, 0);
    longBone(0.29, 0.0155, sh);
    shell(new THREE.CapsuleGeometry(0.052, 0.24, 6, 16), sh, 0, -0.14, 0);
    muscle(sh, 0, -0.02, 0.0, 0.055, 0.05, 0.05, 1); // deltoid
    muscle(sh, 0, -0.13, 0.025, 0.035, 0.085, 0.035, 2); // biceps
    const el = J("elbow" + side, sh, 0, -0.29, 0);
    sphere(0.024, M.bone, el, 0, 0, 0);
    longBone(0.26, 0.0095, el, 0.012, 0); longBone(0.26, 0.0085, el, -0.012, 0.004);
    shell(new THREE.CapsuleGeometry(0.042, 0.22, 6, 16), el, 0, -0.13, 0);
    muscle(el, 0, -0.07, 0.01, 0.03, 0.07, 0.03, 3);
    const hand = J("hand" + side, el, 0, -0.27, 0);
    sphere(0.028, M.bone, hand, 0, -0.02, 0, 1, 1.1, 0.5);
    for (let f = 0; f < 4; f++) { const fg = new THREE.Group(); fg.position.set((f - 1.5) * 0.013, -0.045, 0.0); fg.rotation.x = -0.25; hand.add(fg); capsule(0.0062, 0.026, M.bone, fg); const f2 = new THREE.Group(); f2.position.y = -0.034; f2.rotation.x = -0.35; fg.add(f2); capsule(0.0055, 0.02, M.bone, f2); }
    const th = capsule(0.007, 0.04, M.bone, hand, 0); th.position.set(-s * 0.03, -0.035, 0.012); th.rotation.z = s * 0.6;
    SK.arm[side] = { sh, el, hand };
  }
  // legs
  for (const [side, s] of [["L", 1], ["R", -1]]) {
    const th = J("thigh" + side, hips, s * 0.1, -0.02, 0);
    sphere(0.032, M.bone, th, 0, 0, 0);
    longBone(0.45, 0.018, th);
    shell(new THREE.CapsuleGeometry(0.06, 0.34, 6, 16), th, 0, -0.24, 0);
    muscle(th, 0, -0.18, 0.03, 0.05, 0.13, 0.045, 7);
    const kn = J("knee" + side, th, 0, -0.45, 0);
    sphere(0.028, M.bone, kn, 0, 0, 0.005);
    longBone(0.44, 0.0155, kn); longBone(0.42, 0.0065, kn, s * 0.022, -0.004);
    shell(new THREE.CapsuleGeometry(0.052, 0.36, 6, 16), kn, 0, -0.21, 0);
    muscle(kn, 0, -0.12, -0.03, 0.04, 0.09, 0.04, 8);
    const ft = J("foot" + side, kn, 0, -0.44, 0);
    const fbone = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.03, 0.17, 2, 1, 4), M.bone); fbone.position.set(0, -0.02, 0.05); ft.add(fbone);
  }
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), M.shadow); blob.rotation.x = -Math.PI / 2; blob.position.y = 0.004; blob.scale.set(0.9, 0.55, 1); scene.add(blob);

  // ---------------------------------------------------------- particles (minerals / oxygen / dopamine / gold)
  function makePoints(n, color, size) {
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    const m = new THREE.PointsMaterial({ map: radialTex, color, size, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, sizeAttenuation: true });
    const p = new THREE.Points(g, m); p.renderOrder = 20; p.frustumCulled = false; scene.add(p); return p;
  }
  const P = { mineral: makePoints(240, 0xffb733, 0.055), oxygen: makePoints(140, 0x4fd2ff, 0.05), dopa: makePoints(80, 0xfff27a, 0.05), gold: makePoints(180, 0xffd36b, 0.05) };

  // ---------------------------------------------------------- props
  const props = new THREE.Group(); scene.add(props);
  const texLoader = new THREE.TextureLoader(); const loads = [];
  function photoPlane(url, w, h) {
    const t = texLoader.load(url); loads.push(new Promise((res, rej) => { const im = new Image(); im.onload = res; im.onerror = rej; im.src = url; })); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, toneMapped: false, depthWrite: true, alphaTest: 0.05 }));
    m.renderOrder = 15; props.add(m); return m;
  }
  const jar = photoPlane("assets/img/product_jar.png", 0.13, 0.13 * 870 / 464);
  const box = photoPlane("assets/img/product_box.png", 0.3, 0.3 * 831 / 671);
  const gummyMat = new THREE.MeshPhysicalMaterial({ color: 0xe8843f, roughness: 0.28, transparent: true, opacity: 0.92, emissive: 0x6a2a05, emissiveIntensity: 0.35, clearcoat: 1 });
  function gummyBear() {
    const g = new THREE.Group();
    sphere(0.5, gummyMat, g, 0, 0, 0, 0.9, 1.05, 0.7); sphere(0.38, gummyMat, g, 0, 0.72, 0, 1, 0.9, 0.8);
    for (const s of [-1, 1]) { sphere(0.14, gummyMat, g, s * 0.26, 1.0, 0); sphere(0.17, gummyMat, g, s * 0.42, 0.18, 0.05); sphere(0.2, gummyMat, g, s * 0.27, -0.45, 0.05); }
    g.scale.setScalar(0.028); props.add(g); return g;
  }
  const gummies = [gummyBear(), gummyBear(), gummyBear()];
  // resin lump + stink lines
  const resinGeo = new THREE.IcosahedronGeometry(0.045, 2); { const p = resinGeo.attributes.position; for (let i = 0; i < p.count; i++) { const k = 1 + (hash(i * 3.1) - 0.5) * 0.45; p.setXYZ(i, p.getX(i) * k, p.getY(i) * k * 0.85, p.getZ(i) * k); } resinGeo.computeVertexNormals(); }
  const resin = new THREE.Mesh(resinGeo, new THREE.MeshStandardMaterial({ color: 0x2b1a0e, roughness: 0.35, metalness: 0.15 })); props.add(resin);
  const stinkMat = new THREE.MeshBasicMaterial({ color: 0x7dbb3a, transparent: true, opacity: 0, depthWrite: false });
  const stinks = [];
  for (let i = 0; i < 3; i++) { const pts = []; for (let k = 0; k <= 20; k++) pts.push(new THREE.Vector3(Math.sin(k * 0.6 + i) * 0.015, k * 0.009, 0)); const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.0035, 6), stinkMat); props.add(tube); stinks.push(tube); }
  // energy ring for gold sweep
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.012, 8, 48), new THREE.MeshBasicMaterial({ color: 0xffd36b, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })); ring.rotation.x = Math.PI / 2; scene.add(ring);
  // fog puffs (brain fog)
  const fogMat = new THREE.SpriteMaterial({ map: radialTex, color: 0x9aa3ad, transparent: true, opacity: 0, depthWrite: false });
  const fogs = []; for (let i = 0; i < 14; i++) { const s = new THREE.Sprite(fogMat); s.scale.setScalar(0.17 + hash(i) * 0.08); scene.add(s); fogs.push(s); }

  // ---------------------------------------------------------- sets
  const sets = {};
  // FIELD
  {
    const g = new THREE.Group(); scene.add(g); sets.field = g;
    const grass = canvasTex(1024, 1024, (c, w, h) => { for (let i = 0; i < 16; i++) { c.fillStyle = i % 2 ? "#4fb04a" : "#5cbf55"; c.fillRect(0, i * h / 16, w, h / 16); } for (let i = 0; i < 9000; i++) { c.fillStyle = `rgba(20,80,20,${0.05 + hash(i) * 0.08})`; c.fillRect(hash(i * 2) * w, hash(i * 3) * h, 2, 3); } });
    grass.wrapS = grass.wrapT = THREE.RepeatWrapping; grass.repeat.set(3, 3);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshStandardMaterial({ map: grass, roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; g.add(ground);
    const lineMat = new THREE.MeshBasicMaterial({ color: 0xf6fff6 });
    const addLine = (x, z, w, d) => { const l = new THREE.Mesh(new THREE.PlaneGeometry(w, d), lineMat); l.rotation.x = -Math.PI / 2; l.position.set(x, 0.006, z); g.add(l); };
    addLine(0, -4, 40, 0.08); const circ = new THREE.Mesh(new THREE.RingGeometry(3.0, 3.08, 64), lineMat); circ.rotation.x = -Math.PI / 2; circ.position.set(0, 0.006, -4); g.add(circ);
    addLine(-6, -16, 0.08, 6); addLine(6, -16, 0.08, 6); addLine(0, -13, 12, 0.08);
    // goal
    const post = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3 });
    for (const x of [-3.6, 3.6]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 2.44, 12), post); p.position.set(x, 1.22, -19); g.add(p); }
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 7.3, 12), post); bar.rotation.z = Math.PI / 2; bar.position.set(0, 2.44, -19); g.add(bar);
    const net = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 2.4, 36, 12), new THREE.MeshBasicMaterial({ color: 0xffffff, wireframe: true, transparent: true, opacity: 0.35 })); net.position.set(0, 1.2, -20.2); g.add(net);
    // trees + hills
    const leaf = new THREE.MeshStandardMaterial({ color: 0x2f8f3a, roughness: 0.9 }); const leaf2 = new THREE.MeshStandardMaterial({ color: 0x3fa64a, roughness: 0.9 }); const trunk = new THREE.MeshStandardMaterial({ color: 0x7a5534 });
    for (let i = 0; i < 26; i++) { const x = -40 + i * 3.2 + hash(i) * 1.5, z = -30 - hash(i + 9) * 6; const t = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.28, 2.5, 8), trunk); t.position.set(x, 1.25, z); g.add(t); for (let k = 0; k < 3; k++) { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(1.4 + hash(i * 5 + k) * 0.8, 1), (i + k) % 2 ? leaf : leaf2); c.position.set(x + (k - 1) * 0.9, 3.3 + hash(i + k) * 0.9 + (k === 1 ? 0.7 : 0), z + hash(k + i) * 0.6); g.add(c); } }
    for (let i = 0; i < 4; i++) { const h = new THREE.Mesh(new THREE.SphereGeometry(18, 24, 12), new THREE.MeshStandardMaterial({ color: 0x79b874, roughness: 1 })); h.scale.set(1.6, 0.35, 1); h.position.set(-45 + i * 30, -2, -55); g.add(h); }
    // bench
    const wood = new THREE.MeshStandardMaterial({ color: 0xc98b4e, roughness: 0.7 }); const metal = new THREE.MeshStandardMaterial({ color: 0x3e6fb0, roughness: 0.4, metalness: 0.4 });
    const bench = new THREE.Group(); g.add(bench); sets.bench = bench;
    for (let k = 0; k < 3; k++) { const pl = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.035, 0.11), wood); pl.position.set(0, 0.46, -0.13 + k * 0.125); bench.add(pl); }
    for (let k = 0; k < 2; k++) { const pl = new THREE.Mesh(new THREE.BoxGeometry(1.8, 0.1, 0.03), wood); pl.position.set(0, 0.68 + k * 0.13, -0.22); pl.rotation.x = -0.15; bench.add(pl); }
    for (const x of [-0.8, 0.8]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.46, 0.4), metal); l.position.set(x, 0.23, -0.05); bench.add(l); }
    const ball = new THREE.Mesh(new THREE.SphereGeometry(0.11, 24, 16), new THREE.MeshStandardMaterial({ map: canvasTex(256, 128, (c, w, h) => { c.fillStyle = "#fff"; c.fillRect(0, 0, w, h); c.fillStyle = "#222"; for (let i = 0; i < 10; i++) { c.beginPath(); const x = (i % 5) * w / 5 + (i > 4 ? w / 10 : 0), y = i > 4 ? h * 0.72 : h * 0.3; for (let k = 0; k < 5; k++) { const a = k / 5 * Math.PI * 2; c.lineTo(x + Math.cos(a) * 14, y + Math.sin(a) * 14); } c.fill(); } }), roughness: 0.5 }));
    ball.position.set(1.15, 0.11, 0.45); g.add(ball); sets.ball = ball;
  }
  // OFFICE
  {
    const g = new THREE.Group(); scene.add(g); sets.office = g;
    const floorT = canvasTex(512, 512, (c, w, h) => { for (let i = 0; i < 8; i++) { c.fillStyle = i % 2 ? "#d9b48a" : "#cfa77c"; c.fillRect(0, i * h / 8, w, h / 8); } c.strokeStyle = "rgba(90,60,30,0.25)"; for (let i = 0; i < 8; i++) { c.beginPath(); c.moveTo(0, i * h / 8); c.lineTo(w, i * h / 8); c.stroke(); } });
    floorT.wrapS = floorT.wrapT = THREE.RepeatWrapping; floorT.repeat.set(4, 6);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.MeshStandardMaterial({ map: floorT, roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; g.add(fl);
    const wallM = new THREE.MeshStandardMaterial({ color: 0xf5efe4, roughness: 0.9 });
    const back = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), wallM); back.position.set(0, 2.5, -2.4); g.add(back);
    const side = new THREE.Mesh(new THREE.PlaneGeometry(12, 5), new THREE.MeshStandardMaterial({ color: 0xbfe0d6, roughness: 0.9 })); side.position.set(-2.8, 2.5, 0); side.rotation.y = Math.PI / 2; g.add(side);
    const winT = canvasTex(512, 384, (c, w, h) => { const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5fb2ff"); gr.addColorStop(0.7, "#cfeaff"); gr.addColorStop(1, "#e9f6ff"); c.fillStyle = gr; c.fillRect(0, 0, w, h); for (let i = 0; i < 9; i++) { c.fillStyle = `rgba(${150 + i * 8},${190 + i * 4},230,0.9)`; const bw = 30 + hash(i) * 40, bh = 90 + hash(i + 3) * 160; c.fillRect(i * 58, h - bh, bw, bh); } c.fillStyle = "#57a957"; c.fillRect(0, h - 30, w, 30); });
    const win = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 1.7), new THREE.MeshBasicMaterial({ map: winT, toneMapped: false })); win.position.set(0.6, 1.85, -2.39); g.add(win);
    const frameM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4 });
    for (const [x, y, w, h] of [[0.6, 2.72, 2.7, 0.06], [0.6, 0.98, 2.7, 0.06], [-0.72, 1.85, 0.06, 1.8], [1.92, 1.85, 0.06, 1.8], [0.6, 1.85, 0.05, 1.7]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.05), frameM); f.position.set(x, y, -2.37); g.add(f); }
    const deskM = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35 }); const legM = new THREE.MeshStandardMaterial({ color: 0x4a4f58, roughness: 0.4, metalness: 0.5 });
    const desk = new THREE.Mesh(new THREE.BoxGeometry(1.7, 0.05, 0.8), deskM); desk.position.set(0, 0.74, 0.55); g.add(desk);
    for (const x of [-0.8, 0.8]) for (const z of [0.2, 0.9]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.74, 0.04), legM); l.position.set(x, 0.37, z); g.add(l); }
    const mon = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.29, 0.025), legM); mon.position.set(0.62, 1.0, 0.42); mon.rotation.y = -1.05; g.add(mon);
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.58, 0.34), new THREE.MeshBasicMaterial({ map: canvasTex(256, 150, (c, w, h) => { c.fillStyle = "#eaf6ff"; c.fillRect(0, 0, w, h); c.fillStyle = "#2f8cff"; for (let i = 0; i < 6; i++) c.fillRect(20 + i * 36, h - 20 - (i + 1) * 15, 22, (i + 1) * 15); c.fillStyle = "#9fb3c8"; c.fillRect(20, 14, 120, 10); }), toneMapped: false }));
    scr.scale.setScalar(0.75); scr.position.set(0.62 - Math.sin(1.05) * 0.014, 1.0, 0.42 + Math.cos(1.05) * 0.014); scr.rotation.y = -1.05; g.add(scr);
    const kb = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.02, 0.13), new THREE.MeshStandardMaterial({ color: 0xdfe3ea })); kb.position.set(0.0, 0.775, 0.62); g.add(kb);
    const mug = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.035, 0.1, 20), new THREE.MeshStandardMaterial({ color: 0xff8a3d })); mug.position.set(-0.55, 0.815, 0.62); g.add(mug);
    const papers = new THREE.Group(); g.add(papers); sets.papers = papers;
    for (let i = 0; i < 6; i++) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.006, 0.29), new THREE.MeshStandardMaterial({ color: 0xffffff })); p.position.set(-0.4, 0.77 + i * 0.007, 0.4); p.userData.i = i; papers.add(p); }
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.32, 20), new THREE.MeshStandardMaterial({ color: 0xf2c14e })); pot.position.set(-1.6, 0.16, -1.6); g.add(pot);
    for (let i = 0; i < 9; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(0.14, 12, 8), new THREE.MeshStandardMaterial({ color: 0x2f9a48 })); lf.scale.set(0.5, 1.6, 0.25); lf.position.set(-1.6 + Math.cos(i) * 0.12, 0.55 + hash(i) * 0.25, -1.6 + Math.sin(i) * 0.12); lf.rotation.set(Math.cos(i) * 0.5, i, Math.sin(i) * 0.5); g.add(lf); }
    const chair = new THREE.Group(); g.add(chair); sets.chair = chair;
    const cm = new THREE.MeshStandardMaterial({ color: 0x2e7bd6, roughness: 0.5 });
    const seat = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.07, 0.48), cm); seat.position.set(0, 0.47, -0.02); chair.add(seat);
    const cb = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.6, 0.06), cm); cb.position.set(0, 0.85, -0.27); chair.add(cb);
    const cp = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.42, 10), legM); cp.position.set(0, 0.22, -0.02); chair.add(cp);
  }
  // PARK (outdoor exercise corner)
  {
    const g = new THREE.Group(); scene.add(g); sets.park = g;
    const grass = canvasTex(512, 512, (c, w, h) => { c.fillStyle = "#6cc35f"; c.fillRect(0, 0, w, h); for (let i = 0; i < 7000; i++) { c.fillStyle = `rgba(30,100,30,${0.05 + hash(i * 7) * 0.1})`; c.fillRect(hash(i * 2.3) * w, hash(i * 3.7) * h, 2, 3); } });
    grass.wrapS = grass.wrapT = THREE.RepeatWrapping; grass.repeat.set(10, 10);
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), new THREE.MeshStandardMaterial({ map: grass, roughness: 1 })); ground.rotation.x = -Math.PI / 2; g.add(ground);
    const mat = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.4), new THREE.MeshStandardMaterial({ color: 0x2f8de0, roughness: 0.9 })); mat.rotation.x = -Math.PI / 2; mat.position.set(0, 0.005, 0); g.add(mat);
    const track = new THREE.Mesh(new THREE.RingGeometry(9, 11, 80, 1, Math.PI * 0.1, Math.PI * 0.8), new THREE.MeshStandardMaterial({ color: 0xd8664a, roughness: 0.9 })); track.rotation.x = -Math.PI / 2; track.position.set(0, 0.004, 4); g.add(track);
    const yel = new THREE.MeshStandardMaterial({ color: 0xffc533, roughness: 0.4, metalness: 0.2 }); const steel = new THREE.MeshStandardMaterial({ color: 0xd9dde3, roughness: 0.25, metalness: 0.8 });
    for (const x of [-0.9, 0.9]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 2.4, 12), yel); p.position.set(x, 1.2, -1.2); g.add(p); }
    const pb = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.9, 12), steel); pb.rotation.z = Math.PI / 2; pb.position.set(0, 2.3, -1.2); g.add(pb);
    for (const z of [-2.2, -1.7]) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 1.6, 10), steel); b.rotation.x = Math.PI / 2; b.position.set(2.2, 1.0, z + 0.45); b.rotation.set(0, 0, Math.PI / 2); b.position.set(2.0, 1.0, z); g.add(b); }
    for (const x of [1.25, 2.75]) for (const z of [-2.2, -1.7]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 1.0, 10), yel); p.position.set(x, 0.5, z); g.add(p); }
    const leaf = new THREE.MeshStandardMaterial({ color: 0x2f8f3a, roughness: 0.9 }); const trunk = new THREE.MeshStandardMaterial({ color: 0x7a5534 });
    for (let i = 0; i < 18; i++) { const x = -25 + i * 3 + hash(i) * 2, z = -12 - hash(i + 2) * 8; const t = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.25, 2.4, 8), trunk); t.position.set(x, 1.2, z); g.add(t); const c = new THREE.Mesh(new THREE.SphereGeometry(1.5 + hash(i * 3) * 0.8, 14, 10), leaf); c.position.set(x, 3.2, z); g.add(c); }
  }

  // ---------------------------------------------------------- pose system
  const POSES = {
    stand: { hipY: 0, spine: 0.0, chest: 0, neck: 0, headX: 0, headY: 0, headZ: 0, shL: [0.12, 0.05], shR: [0.12, 0.05], elL: [0.15, 0], elR: [0.15, 0], thL: [0, 0.02], thR: [0, 0.02], knL: 0, knR: 0 },
    sit: { hipY: -0.48, spine: 0.05, chest: 0, neck: 0, headX: 0, headY: 0, headZ: 0, shL: [0.18, 0.15], shR: [0.18, 0.15], elL: [0.9, 0], elR: [0.9, 0], thL: [1.5, 0.08], thR: [1.5, 0.08], knL: 1.5, knR: 1.5 },
    sitEat: { hipY: -0.48, spine: 0.05, chest: 0, neck: -0.05, headX: -0.05, headY: 0, headZ: 0, shL: [0.18, 0.15], shR: [-0.45, 1.05], elL: [0.9, 0], elR: [2.35, 0], thL: [1.5, 0.08], thR: [1.5, 0.08], knL: 1.5, knR: 1.5 },
    sitType: { hipY: -0.48, spine: 0.12, chest: 0, neck: 0, headX: 0.05, headY: 0, headZ: 0, shL: [0.12, 0.75], shR: [0.12, 0.75], elL: [0.75, 0], elR: [0.75, 0], thL: [1.5, 0.08], thR: [1.5, 0.08], knL: 1.5, knR: 1.5 },
    flex: { hipY: -0.02, spine: -0.03, chest: 0, neck: 0, headX: -0.05, headY: 0, headZ: 0, shL: [1.45, 0.0], shR: [1.45, 0.0], elL: [0, 1.9], elR: [0, 1.9], thL: [0, 0.12], thR: [0, 0.12], knL: 0.08, knR: 0.08 },
    hips: { hipY: 0, spine: -0.05, chest: 0, neck: 0, headX: -0.08, headY: 0, headZ: 0.05, shL: [0.75, -0.15], shR: [0.75, -0.15], elL: [0, -1.9], elR: [0, -1.9], thL: [0, 0.1], thR: [0, 0.1], knL: 0, knR: 0 },
    holdJar: { hipY: 0, spine: 0, chest: 0, neck: 0, headX: 0, headY: 0.12, headZ: -0.06, shL: [0.32, 0.95], shR: [0.12, 0.05], elL: [1.75, 0], elR: [0.15, 0], thL: [0, 0.03], thR: [0, 0.03], knL: 0, knR: 0 },
    eat: { hipY: 0, spine: 0, chest: 0, neck: -0.05, headX: -0.05, headY: 0.05, headZ: 0, shL: [0.32, 0.95], shR: [-0.45, 1.05], elL: [1.75, 0], elR: [2.35, 0], thL: [0, 0.03], thR: [0, 0.03], knL: 0, knR: 0 },
    disgust: { hipY: 0, spine: -0.08, chest: 0, neck: -0.1, headX: -0.12, headY: -0.4, headZ: 0.1, shL: [0.42, 0.9], shR: [0.12, 0.05], elL: [1.25, 0], elR: [0.15, 0], thL: [0, 0.03], thR: [0, 0.03], knL: 0, knR: 0 },
    shock: { hipY: -0.03, spine: -0.05, chest: 0, neck: -0.05, headX: -0.08, headY: 0, headZ: 0, shL: [0.35, 0.85], shR: [0.35, 0.85], elL: [2.4, 0], elR: [2.4, 0], thL: [0, 0.12], thR: [0, 0.12], knL: 0.1, knR: 0.1 },
    victory: { hipY: 0, spine: -0.06, chest: 0, neck: 0, headX: -0.15, headY: 0, headZ: 0, shL: [2.55, 0.1], shR: [2.55, 0.1], elL: [0.35, 0], elR: [0.35, 0], thL: [0, 0.14], thR: [0, 0.14], knL: 0, knR: 0 },
    inspect: { hipY: 0, spine: 0, chest: 0, neck: 0.05, headX: 0.12, headY: 0.45, headZ: 0, shL: [0.55, 0.75], shR: [0.12, 0.05], elL: [1.5, 0], elR: [0.15, 0], thL: [0, 0.03], thR: [0, 0.03], knL: 0, knR: 0 },
    point: { hipY: 0, spine: 0.02, chest: 0, neck: 0.05, headX: 0.12, headY: -0.25, headZ: 0, shL: [0.12, 0.05], shR: [0.7, 0.55], elL: [0.15, 0], elR: [0.05, 0], thL: [0, 0.03], thR: [0, 0.03], knL: 0, knR: 0 },
  };
  function blendPose(a, b, u) {
    const o = {};
    for (const k in a) { const va = a[k], vb = b[k]; o[k] = Array.isArray(va) ? [lerp(va[0], vb[0], u), lerp(va[1], vb[1], u)] : lerp(va, vb, u); }
    return o;
  }
  // keyed states [[t, poseName], ...] eased between with 0.4 s takes
  function poseAt(keys, t, take = 0.4) {
    let cur = POSES[keys[0][1]];
    for (let i = 1; i < keys.length; i++) {
      const [tk, name] = keys[i];
      if (t >= tk) cur = blendPose(cur, POSES[name], ease((t - tk) / take));
    }
    return { ...cur, shL: [...cur.shL], shR: [...cur.shR], elL: [...cur.elL], elR: [...cur.elR], thL: [...cur.thL], thR: [...cur.thR] };
  }
  function applyPose(p, slump) {
    const j = SK.joints;
    hips.position.y = 0.95 + p.hipY + (p.bob || 0);
    j.spine.rotation.set(p.spine + slump * 0.22, 0, p.twist || 0);
    j.chest.rotation.set(p.chest + slump * 0.12, 0, 0);
    j.neck.rotation.set(p.neck + slump * 0.15, 0, 0);
    j.head.rotation.set(p.headX + slump * 0.18, p.headY, p.headZ);
    // arms: [abduction, forward]
    j.shoulderL.rotation.set(-p.shL[1] - slump * 0.1, 0, p.shL[0]);
    j.shoulderR.rotation.set(-p.shR[1] - slump * 0.1, 0, -p.shR[0]);
    j.elbowL.rotation.set(-p.elL[0], 0, p.elL[1]);
    j.elbowR.rotation.set(-p.elR[0], 0, -p.elR[1]);
    j.thighL.rotation.set(-p.thL[0], 0, p.thL[1]);
    j.thighR.rotation.set(-p.thR[0], 0, -p.thR[1]);
    j.kneeL.rotation.set(p.knL, 0, 0); j.kneeR.rotation.set(p.knR, 0, 0);
    j.footL.rotation.set(p.thL[0] > 1 ? 0 : -p.knL * 0.3, 0, 0); j.footR.rotation.set(p.thR[0] > 1 ? 0 : -p.knR * 0.3, 0, 0);
  }


  // ---------------------------------------------------------- 2-bone arm IK (hand reaches a world target)
  const DOWN = new THREE.Vector3(0, -1, 0);
  function ikArm(side, target, w = 1, poleLocal = new THREE.Vector3(0, -0.3, -1)) {
    if (w <= 0) return;
    const { sh, el } = SK.arm[side]; const chest = SK.joints.chest;
    chest.updateWorldMatrix(true, false);
    const S = sh.position.clone(); const Tl = chest.worldToLocal(target.clone());
    const a = 0.29, b = 0.33; const v = Tl.clone().sub(S); let d = v.length(); d = Math.min(Math.max(d, 0.08), a + b - 0.005); const dir = v.normalize();
    const alpha = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
    const pole = poleLocal.clone().normalize(); const perp = pole.sub(dir.clone().multiplyScalar(pole.dot(dir))).normalize();
    const E = S.clone().add(dir.clone().multiplyScalar(Math.cos(alpha) * a)).add(perp.multiplyScalar(Math.sin(alpha) * a));
    const T2 = S.clone().add(dir.clone().multiplyScalar(d));
    const qS = new THREE.Quaternion().setFromUnitVectors(DOWN, E.clone().sub(S).normalize());
    const fore = T2.clone().sub(E).normalize().applyQuaternion(qS.clone().invert());
    const qE = new THREE.Quaternion().setFromUnitVectors(DOWN, fore);
    sh.quaternion.slerp(qS, w); el.quaternion.slerp(qE, w);
    sh.updateWorldMatrix(false, true);
  }

  // ---------------------------------------------------------- expressions
  const EXPR = {
    tired: { browRaise: -0.25, browTilt: -0.35, eyeOpen: 0.55, pupil: 0.85, lookY: -0.25, jaw: 0.0, curve: -0.6 },
    neutral: { browRaise: 0, browTilt: 0, eyeOpen: 0.9, pupil: 1, lookY: 0, jaw: 0, curve: 0 },
    curious: { browRaise: 0.5, browTilt: 0.0, eyeOpen: 1.1, pupil: 1.05, lookY: 0, jaw: 0.04, curve: 0.25, browAsym: 0.45 },
    focused: { browRaise: -0.15, browTilt: 0.35, eyeOpen: 0.85, pupil: 0.9, lookY: -0.05, jaw: 0, curve: 0.15 },
    happy: { browRaise: 0.5, browTilt: -0.1, eyeOpen: 0.95, pupil: 1.1, lookY: 0, jaw: 0.12, curve: 1.0 },
    proud: { browRaise: 0.35, browTilt: 0.15, eyeOpen: 0.75, pupil: 1.0, lookY: 0, jaw: 0.06, curve: 1.0, browAsym: 0.35 },
    excited: { browRaise: 0.85, browTilt: -0.15, eyeOpen: 1.25, pupil: 1.25, lookY: 0, jaw: 0.3, curve: 1.0 },
    disgust: { browRaise: -0.2, browTilt: 0.45, eyeOpen: 0.5, pupil: 0.9, lookY: 0, jaw: 0.08, curve: -0.9, browAsym: 0.2 },
    shocked: { browRaise: 1.0, browTilt: -0.2, eyeOpen: 1.35, pupil: 0.6, lookY: 0, jaw: 0.55, curve: 0 },
    wink: { browRaise: 0.4, browTilt: 0.1, eyeOpen: 0.95, pupil: 1.05, lookY: 0, jaw: 0.08, curve: 1.0, winkR: 1 },
  };
  function exprAt(keys, t, take = 0.3) {
    let cur = { ...EXPR.neutral, browAsym: 0, winkR: 0, ...EXPR[keys[0][1]] };
    for (let i = 1; i < keys.length; i++) {
      const [tk, name] = keys[i]; if (t < tk) break;
      const nx = { ...EXPR.neutral, browAsym: 0, winkR: 0, ...EXPR[name] }; const u = ease((t - tk) / take);
      for (const k in nx) cur[k] = lerp(cur[k] ?? 0, nx[k], u);
    }
    return cur;
  }
  function blinkAt(t) { // seeded blinks every ~2.8 s
    const period = 2.8, k = Math.floor(t / period), tb = k * period + 0.6 + hash(k) * 1.6; const d = Math.abs(t - tb);
    return d < 0.07 ? 0.1 : d < 0.12 ? 0.5 : 1;
  }
  function applyExpr(e, t, chew = 0) {
    const blink = blinkAt(t);
    for (const { g, s } of SK.brows) {
      const asym = (e.browAsym || 0) * (s > 0 ? 1 : -0.3);
      g.position.y = 0.045 + (e.browRaise + asym) * 0.018;
      g.rotation.z = s * (-e.browTilt * 0.5);
    }
    for (const ey of SK.eyes) {
      const open = ey.s < 0 && e.winkR > 0.5 ? 0.08 : e.eyeOpen * blink;
      ey.ball.scale.set(1, Math.max(0.06, open), 1);
      ey.pupil.scale.setScalar(e.pupil);
      ey.ball.rotation.set(-e.lookY * 0.5, (e.lookX || 0) * 0.5, 0);
    }
    SK.jaw.rotation.x = e.jaw * 0.55 + chew;
    for (const { m, x } of SK.lowerTeeth) m.position.y = -0.024 + e.curve * 22 * x * x;
    for (const t2 of SK.upperTeeth) { const x = t2.position.x; t2.position.y = -0.08 + e.curve * 18 * x * x; }
  }

  // ---------------------------------------------------------- helpers for systems
  const tmpV = new THREE.Vector3();
  const wpos = (obj, out = new THREE.Vector3(), lx = 0, ly = 0, lz = 0) => { obj.updateWorldMatrix(true, false); return out.set(lx, ly, lz).applyMatrix4(obj.matrixWorld); };
  function pathPoint(pts, u) { const n = pts.length - 1; const f = clamp(u) * n; const i = Math.min(n - 1, Math.floor(f)); return tmpV.copy(pts[i]).lerp(pts[i + 1], f - i); }

  function setVisibleSet(name) { for (const k of ["field", "office", "park"]) sets[k].visible = k === name; sets.bench.visible = name === "field"; sky.visible = name !== "office"; clouds.visible = name !== "office"; scene.fog.near = name === "office" ? 40 : 26; }

  // ---------------------------------------------------------- per-frame state application
  function applyShot(shot, t) {
    const lt = t - shot.t0;
    setVisibleSet(shot.set);
    // health / posture progression (global, from story time)
    const h = shotsSpec.health(t);
    M.bone.color.setRGB(lerp(0.6, 0.98, h), lerp(0.56, 0.94, h), lerp(0.5, 0.84, h));
    M.skull.color.copy(M.bone.color);
    const goldK = shot.gold ? shot.gold(t) : 0;
    M.bone.emissive.setRGB(0.95 * goldK, 0.62 * goldK, 0.12 * goldK);
    M.skull.emissive.copy(M.bone.emissive);
    // skeleton placement
    root.position.set(shot.pos ? shot.pos[0] : 0, 0, shot.pos ? shot.pos[2] : 0);
    root.rotation.y = shot.rotY ? (typeof shot.rotY === "function" ? shot.rotY(t) : shot.rotY) : 0;
    if (shot.move) shot.move(t, root);
    const pose = poseAt(shot.poses, t);
    if (shot.poseMod) shot.poseMod(pose, t);
    applyPose(pose, (1 - h) * (shot.noSlump ? 0 : 1));
    const ex = exprAt(shot.expr, t);
    applyExpr(ex, t, shot.chew ? shot.chew(t) : 0);
    if (shot.ik) { scene.updateMatrixWorld(true); for (const r of [].concat(shot.ik(t, FX) || [])) if (r) ikArm(r.side, r.target, r.w ?? 1, r.pole); }
    // idle breath (acting)
    SK.joints.chest.scale.setScalar(1 + Math.sin(t * 2.2) * 0.008);
    // props reset
    for (const g of gummies) g.visible = false; jar.visible = false; box.visible = false; resin.visible = false; for (const s of stinks) s.visible = false;
    M.skull.opacity = 1; M.skull.transparent = false; M.skull.depthWrite = true; M.brain.opacity = 0;
    for (const m of SK.muscles) m.visible = false;
    for (const k in P) P[k].material.opacity = 0;
    ring.material.opacity = 0; fogMat.opacity = 0;
    shellMat.uniforms.op.value = 1;
    if (sets.chair) sets.chair.visible = shot.set === "office";
    // systems
    scene.updateMatrixWorld(true);
    if (shot.fx) shot.fx(t, FX);
    blob.position.set(root.position.x, 0.004, root.position.z);
    blob.visible = shot.set !== "office" || true;
    // camera: keyed [[time,{d,az,el,off|tgt}]], optional follow joint
    const c = shot.cam; const keys = c.keys;
    let ka = keys[0], kb = keys[keys.length - 1], u = 1;
    for (let k = 0; k < keys.length - 1; k++) { if (t >= keys[k][0] && t < keys[k + 1][0]) { ka = keys[k]; kb = keys[k + 1]; u = (c.ease === "out" ? easeOut : ease)((t - ka[0]) / (kb[0] - ka[0])); break; } }
    if (t < keys[0][0]) { ka = kb = keys[0]; u = 0; }
    const A = ka[1], B = kb[1];
    const L3 = (a, b) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
    let tgt;
    if (c.follow) { const base = wpos(SK.joints[c.follow], new THREE.Vector3(), 0, c.followY || 0, 0); const o = L3(A.off || [0, 0, 0], B.off || [0, 0, 0]); tgt = base.add(new THREE.Vector3(o[0], o[1], o[2])); }
    else { const o = L3(A.tgt, B.tgt); tgt = new THREE.Vector3(o[0], o[1], o[2]); }
    let dist = lerp(A.d, B.d, u); const az = lerp(A.az, B.az, u), el = lerp(A.el, B.el, u);
    if (c.punch && t > c.punch) dist *= 1 - 0.12 * easeOut((t - c.punch) / 0.18);
    for (const pt of c.punches || []) { if (t > pt) { const pu = t - pt; const pulse = pu < 0.12 ? easeOut(pu / 0.12) : Math.max(0, 1 - ease((pu - 0.12) / 0.65)); dist *= 1 - 0.13 * pulse; } }
    camera.position.set(tgt.x + dist * Math.cos(el) * Math.sin(az), tgt.y + dist * Math.sin(el), tgt.z + dist * Math.cos(el) * Math.cos(az));
    const sh = 0.011 * dist * (c.shake ?? 1);
    camera.position.x += sh * (Math.sin(t * 0.9) + 0.5 * Math.sin(t * 2.3 + 1.0));
    camera.position.y += sh * 0.7 * (Math.sin(t * 1.1 + 2.0) + 0.4 * Math.sin(t * 2.9));
    camera.lookAt(tgt);
    camera.rotateZ(0.007 * Math.sin(t * 0.7) * (c.shake ?? 1));
    camera.updateMatrixWorld();
    focusDist = camera.position.distanceTo(tgt);
    sun.position.set(root.position.x - 3, 6, root.position.z + 5); sun.target.position.copy(root.position); sun.target.position.y = 0.9; sun.target.updateMatrixWorld();
    // billboards
    for (const b of [jar, box]) b.quaternion.copy(camera.quaternion);
    for (const f of fogs) f.material = fogMat;
  }

  // effects API available to shots
  const FX = {
    THREE, SK, M, P, props, gummies, jar, box, resin, stinks, ring, fogs, fogMat, shellMat, sets, wpos, pathPoint, hash, clamp, lerp, ease, easeOut, smooth, springPop,
    showMuscles(build, size = 1, op = 0.6) {
      M.muscle.opacity = op;
      const n = 9;
      for (const m of SK.muscles) { const k = clamp((build * (n + 1)) - m.userData.order); m.visible = k > 0.001; const s = springPop(k) * size; m.scale.set(m.userData.base.x * s, m.userData.base.y * s, m.userData.base.z * s); }
    },
    handPos(side, out = new THREE.Vector3()) { return wpos(SK.arm[side].hand, out, 0, -0.06, 0.03); },
    mouthPos(out = new THREE.Vector3()) { return wpos(SK.skull, out, 0, -0.08, 0.13); },
    headPos(out = new THREE.Vector3()) { return wpos(SK.skull, out, 0, 0.02, 0); },
    bodyPaths() {
      const j = SK.joints; const p = (o, y = 0) => wpos(o, new THREE.Vector3(), 0, y, 0);
      const mouth = this.mouthPos(new THREE.Vector3());
      return [
        [mouth, p(j.neck), p(j.chest, 0.15), p(j.spine, 0.05), p(j.hips)],
        [p(j.chest, 0.22), p(j.shoulderL), p(j.elbowL), p(j.handL)],
        [p(j.chest, 0.22), p(j.shoulderR), p(j.elbowR), p(j.handR)],
        [p(j.hips), p(j.thighL), p(j.kneeL), p(j.footL)],
        [p(j.hips), p(j.thighR), p(j.kneeR), p(j.footR)],
      ];
    },
    flow(points, t, t0, t1, speed = 0.6, fadeIn = 0.4, op = 1) {
      const env = clamp((t - t0) / fadeIn) * clamp((t1 - t) / 0.3);
      points.material.opacity = env * op; if (env <= 0) return;
      const paths = this.bodyPaths(); const arr = points.geometry.attributes.position.array; const n = arr.length / 3;
      for (let i = 0; i < n; i++) {
        const path = paths[i % paths.length]; const ph = hash(i * 1.37);
        let u = (ph + (t - t0) * speed * (0.8 + hash(i) * 0.4)) % 1;
        const v = pathPoint(path, u);
        arr[i * 3] = v.x + (hash(i * 5) - 0.5) * 0.03; arr[i * 3 + 1] = v.y + (hash(i * 7) - 0.5) * 0.03; arr[i * 3 + 2] = v.z + (hash(i * 9) - 0.5) * 0.03;
      }
      points.geometry.attributes.position.needsUpdate = true;
    },
    stream(points, from, to, t, t0, t1, speed = 0.8, spread = 0.02, op = 1) {
      const env = clamp((t - t0) / 0.35) * clamp((t1 - t) / 0.3); points.material.opacity = env * op; if (env <= 0) return;
      const arr = points.geometry.attributes.position.array; const n = arr.length / 3;
      for (let i = 0; i < n; i++) { const u = (hash(i * 2.1) + (t - t0) * speed * (0.7 + hash(i) * 0.6)) % 1; const x = lerp(from.x, to.x, u), y = lerp(from.y, to.y, u), z = lerp(from.z, to.z, u); const sw = Math.sin(u * 12 + i) * spread; arr[i * 3] = x + sw; arr[i * 3 + 1] = y; arr[i * 3 + 2] = z + Math.cos(u * 9 + i) * spread; }
      points.geometry.attributes.position.needsUpdate = true;
    },
    sparkle(points, center, radius, t, t0, t1, op = 1) {
      const env = clamp((t - t0) / 0.3) * clamp((t1 - t) / 0.3); points.material.opacity = env * op; if (env <= 0) return;
      const arr = points.geometry.attributes.position.array; const n = arr.length / 3;
      for (let i = 0; i < n; i++) { const a = hash(i) * 6.283 + t * (0.5 + hash(i * 3)), b = (hash(i * 2) - 0.5) * 3.0; const r = radius * (0.7 + 0.5 * Math.abs(Math.sin(t * 3 + i))); arr[i * 3] = center.x + Math.cos(a) * Math.cos(b) * r; arr[i * 3 + 1] = center.y + Math.sin(b) * r * 0.8; arr[i * 3 + 2] = center.z + Math.sin(a) * Math.cos(b) * r; }
      points.geometry.attributes.position.needsUpdate = true;
    },
    xrayHead(k) { // fade skull to reveal brain
      if (k <= 0) return; M.skull.transparent = true; M.skull.opacity = lerp(1, 0.35, k); M.skull.depthWrite = k < 0.5; M.brain.opacity = k; M.brain.emissiveIntensity = 1.2 + 0.4 * Math.sin(k * 10);
    },
  };

  // ---------------------------------------------------------- shadows
  root.traverse((o) => { if (o.isMesh && (o.material === M.bone || o.material === M.skull || o.material === M.songkok)) o.castShadow = true; });
  for (const k of ["field", "office", "park"]) sets[k].traverse((o) => { if (o.isMesh) { o.receiveShadow = true; if (!(o.geometry.type === "PlaneGeometry")) o.castShadow = true; } });

  // ---------------------------------------------------------- post: depth of field + bloom
  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
  composer.addPass(new RenderPass(scene, camera));
  const bokeh = new BokehPass(scene, camera, { focus: 2.0, aperture: 0.004, maxblur: 0.006 });
  composer.addPass(bokeh);
  const bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.16, 0.3, 1.15);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  composer.renderToScreen = false;
  const copyMat = new THREE.ShaderMaterial({ uniforms: { src: { value: null } }, depthTest: false, depthWrite: false, toneMapped: false,
    vertexShader: "varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0);} ",
    fragmentShader: "uniform sampler2D src; varying vec2 vUv; void main(){ gl_FragColor = texture2D(src, vUv); }" });
  const copyScene = new THREE.Scene(); copyScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), copyMat));
  let focusDist = 2.0;
  function renderPost(target) {
    bokeh.uniforms.focus.value = focusDist; bokeh.uniforms.aperture.value = 0.0022 / Math.max(0.6, focusDist); bokeh.uniforms.maxblur.value = 0.005;
    composer.render();
    copyMat.uniforms.src.value = composer.readBuffer.texture;
    renderer.setRenderTarget(target); renderer.render(copyScene, quadCam);
  }

  // ---------------------------------------------------------- render with dissolves
  const rtA = new THREE.WebGLRenderTarget(W, H);
  const rtB = new THREE.WebGLRenderTarget(W, H);
  const quadScene = new THREE.Scene(); const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const mixMat = new THREE.ShaderMaterial({ uniforms: { a: { value: rtA.texture }, b: { value: rtB.texture }, k: { value: 0 }, mode: { value: 0 } }, depthTest: false, depthWrite: false, toneMapped: false,
    vertexShader: "varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.0,1.0);} ",
    fragmentShader: `uniform sampler2D a; uniform sampler2D b; uniform float k; uniform int mode; varying vec2 vUv;
      void main(){
        vec4 col;
        if (mode == 1) { // zoom-blur through
          vec2 c = vec2(0.5, 0.48); float s = sin(3.14159 * k) * 0.07; vec4 ca = vec4(0.0), cb = vec4(0.0);
          float za = 1.0 + 0.45 * k, zb = 1.3 - 0.3 * k;
          for (int i = 0; i < 10; i++) { float f = 1.0 - s * float(i) / 10.0; ca += texture2D(a, c + (vUv - c) / za * f); cb += texture2D(b, c + (vUv - c) / zb * f); }
          col = mix(ca / 10.0, cb / 10.0, smoothstep(0.3, 0.7, k));
        } else if (mode == 2) { // whip pan
          float s = sin(3.14159 * k) * 0.09; vec4 ca = vec4(0.0), cb = vec4(0.0);
          for (int i = 0; i < 12; i++) { float o = (float(i) / 11.0 - 0.5) * s; ca += texture2D(a, vUv + vec2(k * 0.7 + o, 0.0)); cb += texture2D(b, vUv - vec2((1.0 - k) * 0.7 - o, 0.0)); }
          col = mix(ca / 12.0, cb / 12.0, smoothstep(0.42, 0.58, k));
        } else if (mode == 3) { // white flash
          col = mix(texture2D(a, vUv), texture2D(b, vUv), smoothstep(0.4, 0.6, k)) + vec4(vec3(0.9), 0.0) * pow(sin(3.14159 * k), 2.0);
        } else { col = mix(texture2D(a, vUv), texture2D(b, vUv), k); }
        gl_FragColor = col;
      }` });
  quadScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mixMat));

  const shots = shotsSpec.shots;
  shots.forEach((s, i) => { s.t1 = i < shots.length - 1 ? shots[i + 1].t0 : shotsSpec.duration; });
  const XF = shotsSpec.dissolve || 0.45;
  const TX = { dissolve: [0, 0.45], zoom: [1, 0.4], whip: [2, 0.32], flash: [3, 0.4] };

  function render(t) {
    let i = shots.findIndex((s) => t >= s.t0 && t < s.t1); if (i < 0) i = t < shots[0].t0 ? 0 : shots.length - 1;
    const cur = shots[i];
    const [mode, xf] = TX[cur.tx || "dissolve"]; const inX = i > 0 && t < cur.t0 + xf && !cur.cut;
    if (!inX) { applyShot(cur, t); renderPost(null); return; }
    const prev = shots[i - 1];
    applyShot(prev, t); renderPost(rtA);
    applyShot(cur, t); renderPost(rtB);
    mixMat.uniforms.k.value = ease((t - cur.t0) / xf); mixMat.uniforms.mode.value = mode;
    renderer.setRenderTarget(null); renderer.render(quadScene, quadCam);
  }
  const ready = Promise.all(loads).then(() => new Promise((r) => { const check = () => (jar.material.map.image && box.material.map.image && jar.material.map.image.complete && box.material.map.image.complete) ? r() : setTimeout(check, 20); check(); }));
  return { render, renderer, ready };
}
