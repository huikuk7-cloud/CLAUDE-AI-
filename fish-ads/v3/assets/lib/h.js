// Small motion helpers shared by every scene (no randomness, no clocks: pure functions of timeline time)
window.H = (function () {
  const EO = "power3.out";
  return {
    pop(tl, sel, t, d) { tl.fromTo(sel, { scale: 0, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: d || 0.38, ease: "back.out(2.2)", transformOrigin: "50% 50%" }, t); },
    hide(tl, sel, t, d) { tl.to(sel, { scale: 0.6, autoAlpha: 0, duration: d || 0.22, ease: "power2.in", transformOrigin: "50% 50%" }, t); },
    fade(tl, sel, t, d) { tl.to(sel, { autoAlpha: 0, duration: d || 0.2, ease: "power1.in" }, t); },
    slideIn(tl, sel, t, x, y, d) { tl.fromTo(sel, { x: x || 0, y: y || 0, autoAlpha: 0 }, { x: 0, y: 0, autoAlpha: 1, duration: d || 0.45, ease: EO }, t); },
    slideOut(tl, sel, t, x, y, d) { tl.to(sel, { x: x || 0, y: y || 0, autoAlpha: 0, duration: d || 0.35, ease: "power2.in" }, t); },
    // the reference's frame-opening transition: the scene is a window that grows to full frame
    open(tl, sel, t, d, from, to) {
      tl.fromTo(sel, { clipPath: from || "inset(44% 34% 44% 34% round 36px)" }, { clipPath: to || "inset(0% 0% 0% 0% round 0px)", duration: d || 0.5, ease: "power3.out" }, t);
    },
    // fish "talks": squash on every spoken word, alternate tilt
    talk(tl, sel, times) {
      let last = -9, k = 0;
      times.forEach((t) => {
        if (t - last < 0.2) return;
        last = t; k++;
        tl.fromTo(sel, { scaleX: 1, scaleY: 1, rotation: 0 }, { scaleX: 1.05, scaleY: 0.92, rotation: k % 2 ? 2.2 : -2.2, duration: 0.08, yoyo: true, repeat: 1, ease: "power1.inOut", transformOrigin: "50% 90%" }, t);
      });
    },
    // label chip with a hard offset shadow
    label(tl, sel, t, tOut) { H.pop(tl, sel, t, 0.32); if (tOut) H.hide(tl, sel, tOut); },
  };
})();
