// Shared motion helpers for every scene. Deterministic: no random, no rAF.
(function () {
  const U = {};
  // entrance: rise + blur + spring
  U.pop = (tl, sel, at, o = {}) =>
    tl.fromTo(sel, { opacity: 0, y: o.y ?? 40, scale: o.s ?? 0.7, filter: "blur(10px)", rotation: o.r ?? 0 },
      { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", rotation: o.r2 ?? 0, duration: o.d ?? 0.42, ease: o.ease ?? "back.out(1.9)", stagger: o.st ?? 0 }, at);
  U.slideUp = (tl, sel, at, o = {}) =>
    tl.fromTo(sel, { opacity: 0, y: o.y ?? 260, rotationX: o.rx ?? 0 },
      { opacity: 1, y: 0, rotationX: 0, duration: o.d ?? 0.55, ease: "expo.out", stagger: o.st ?? 0 }, at);
  U.slideX = (tl, sel, at, from, o = {}) =>
    tl.fromTo(sel, { opacity: 0, x: from }, { opacity: 1, x: 0, duration: o.d ?? 0.5, ease: o.ease ?? "expo.out", stagger: o.st ?? 0 }, at);
  // exit: fast lift + blur
  U.out = (tl, sel, at, o = {}) =>
    tl.to(sel, { opacity: 0, y: o.y ?? -60, scale: o.s ?? 0.92, filter: "blur(12px)", duration: o.d ?? 0.26, ease: "power3.in", stagger: o.st ?? 0, immediateRender: false }, at);
  U.click = (tl, sel, at) => {
    tl.to(sel, { scale: 0.88, duration: 0.08, ease: "power2.out", immediateRender: false }, at);
    tl.to(sel, { scale: 1, duration: 0.22, ease: "back.out(3)", immediateRender: false }, at + 0.08);
  };
  // typing text into an element
  U.type = (tl, el, text, at, cps = 20, ph = "") => {
    const p = { n: 0 };
    el.textContent = ph;
    tl.to(p, { n: text.length, duration: text.length / cps, ease: "none", onUpdate: () => { el.textContent = p.n < 0.5 ? ph : text.slice(0, Math.round(p.n)); } }, at);
  };
  // cursor path: [{x, y, t, click}] in scene-local time
  U.cursor = (tl, sel, pts) => {
    tl.set(sel, { x: pts[0].x, y: pts[0].y }, 0);
    pts.forEach((p, i) => {
      if (i && (p.x !== pts[i - 1].x || p.y !== pts[i - 1].y)) tl.to(sel, { x: p.x, y: p.y, duration: p.d ?? 0.45, ease: "power3.inOut", immediateRender: false }, p.t - (p.d ?? 0.45));
      if (p.click) U.click(tl, sel + " svg", p.t), tl.fromTo(sel + " .cur-ring", { opacity: 0.9, scale: 0.3 }, { opacity: 0, scale: 1.6, duration: 0.4, ease: "power2.out", immediateRender: false }, p.t);
    });
  };
  // selection box (keyword frame with handles) grows around an element
  U.select = (tl, sel, at) => {
    tl.fromTo(sel, { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.18, ease: "back.out(2.5)" }, at);
  };
  // continuous clock driving per-frame drawing
  U.clock = (tl, dur, fn) => { const p = { t: 0 }; tl.to(p, { t: dur, duration: dur, ease: "none", onUpdate: () => fn(p.t) }, 0); };
  window.UI = U;
})();
