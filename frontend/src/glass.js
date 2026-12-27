// Studio optics. Mount once after the persistent shell, refresh after replacing navigation or forms.
window.mountDeskGlass = () => {
  "use strict";
  const el = (selector) => document.querySelector(selector);
  const main = el("main"),
    side = el("aside");
  const solid = matchMedia(
    "(prefers-reduced-transparency: reduce), (prefers-contrast: more), (forced-colors: active)",
  );
  const motionOff = matchMedia("(prefers-reduced-motion: reduce)");
  const wall =
    '<svg viewBox="0 0 1600 960" preserveAspectRatio="none" aria-hidden="true"><defs>' +
    [
      ["a", "#eef7ff", "#bdeaff", "#8ac5ff", "#326aff", "#5366ea"],
      ["b", "#fff", "#b1faff", "#4bbbff", "#4765ef", "#b4a4ff"],
      ["c", "#fff", "#ffd9f1", "#c6afff", "#7263eb", "#719afa"],
      ["d", "#faffff", "#bdfbf7", "#61d3fe", "#479cff", "#7475ef"],
    ]
      .map(
        ([id, ...colors]) =>
          '<linearGradient id="wave' +
          id +
          '" x1="0%" x2="20%" y1="0%" y2="100%">' +
          colors
            .map(
              (v, i) =>
                '<stop offset="' +
                [0, 8, 27, 63, 100][i] +
                '%" stop-color="' +
                v +
                '"/>',
            )
            .join("") +
          "</linearGradient>",
      )
      .join("") +
    '</defs><path d="M855 -150 C1215 3 1010 302 1570 445 Q1810 515 1890 800 L1940 -150Z" fill="url(#wavea)" opacity=".68"/><path d="M1140 -170 C1240 266 1600 125 1770 425 L1780 -180Z" fill="url(#waveb)" opacity=".57"/><path d="M570 1100 C930 845 1450 1000 1710 285 L1900 1190Z" fill="url(#wavec)" opacity=".73"/><path d="M-150 322 C245 560 85 850 730 866 S1500 370 1810 735 L1820 1100H-150Z" fill="url(#waveb)" opacity=".4"/><path d="M-100 498 C335 584 165 1120 1040 901 S1430 589 1750 670 L1810 1100 H-100Z" fill="url(#waved)" opacity=".64"/><path d="M-240 655 Q280 689 680 1200 H-230Z" fill="url(#wavea)" opacity=".82"/></svg>';
  el(".aurora").innerHTML = wall;
  el(".sky").innerHTML = wall.replaceAll("wave", "skywave");
  const svgdefs = el("#ripples").parentNode;
  const ns = "http://www.w3.org/2000/svg";
  const lensCache = new Map();
  function lens(node, id, radius, blur) {
    if (!node) return;
    if (solid.matches) {
      node.style.removeProperty("backdrop-filter");
      return;
    }
    if (!node.offsetWidth || !/Chrome|Chromium/.test(navigator.userAgent))
      return;
    const w = node.offsetWidth,
      h = node.offsetHeight,
      key = [w, h, radius].join("/");
    if (lensCache.get(id) !== key) {
      const map = document.createElement("canvas");
      map.width = w;
      map.height = h;
      const ctx = map.getContext("2d"),
        pixels = ctx.createImageData(w, h),
        p = pixels.data;
      const r = Math.min(radius, h / 2, w / 2),
        band = Math.min(18, r * 0.62);
      for (let y = 0; y < h; y++)
        for (let x = 0; x < w; x++) {
          const X = x + 0.5 - w / 2,
            Y = y + 0.5 - h / 2,
            dx = Math.max(0, Math.abs(X) - w / 2 + r),
            dy = Math.max(0, Math.abs(Y) - h / 2 + r),
            len = Math.sqrt(dx * dx + dy * dy);
          const k = (y * w + x) * 4,
            t = Math.max(0, Math.min(1, (r - len) / band)),
            v = len ? (112 * (1 - t) ** 2) / len : 0;
          p[k] = 128 - Math.sign(X) * dx * v;
          p[k + 1] = 128 - Math.sign(Y) * dy * v;
          p[k + 2] = 128;
          p[k + 3] = 255;
        }
      ctx.putImageData(pixels, 0, 0);
      let filter = el("#" + id);
      if (!filter) {
        filter = document.createElementNS(ns, "filter");
        filter.id = id;
        svgdefs.append(filter);
      }
      for (const [k, v] of Object.entries({
        x: 0,
        y: 0,
        width: "100%",
        height: "100%",
        "color-interpolation-filters": "sRGB",
      }))
        filter.setAttribute(k, v);
      filter.innerHTML =
        '<feGaussianBlur stdDeviation="' +
        blur +
        '" edgeMode="duplicate" result="soft"/><feImage width="' +
        w +
        '" height="' +
        h +
        '" preserveAspectRatio="none" href="' +
        map.toDataURL() +
        '" result="edge"/><feDisplacementMap in="soft" in2="edge" scale="36" xChannelSelector="R" yChannelSelector="G"/>';
      lensCache.set(id, key);
    }
    node.style.backdropFilter = "url(#" + id + ") saturate(1.3)";
  }
  let previousPlace = 0,
    activePanel = null;
  function optics() {
    const nav = side.querySelector("nav");
    if (nav) {
      const place = [...nav.children].findIndex((b) =>
        b.hasAttribute("aria-current"),
      );
      if (!motionOff.matches) {
        nav.style.setProperty("--place", previousPlace);
        void nav.offsetHeight;
      }
      nav.style.setProperty("--place", place);
      previousPlace = place;
    }
    lens(side, "railLens", 34, 20);
    lens(main.querySelector("form"), "askLens", 60, 11);
  }
  const observer = new ResizeObserver(optics);
  observer.observe(side);
  observer.observe(main);
  function reset() {
    activePanel?.style.removeProperty("--lx");
    activePanel?.style.removeProperty("--ly");
    activePanel = null;
  }
  const lifetime = new AbortController();
  const { signal } = lifetime;
  motionOff.addEventListener("change", reset, { signal });
  solid.addEventListener(
    "change",
    () => {
      reset();
      optics();
    },
    { signal },
  );
  document.documentElement.addEventListener("pointerleave", reset, { signal });
  document.addEventListener(
    "pointermove",
    (e) => {
      if (motionOff.matches || solid.matches || e.pointerType === "touch")
        return;
      const panel = e.target.closest("aside,main form,.glass");
      if (activePanel && activePanel !== panel) {
        activePanel.style.removeProperty("--lx");
        activePanel.style.removeProperty("--ly");
      }
      activePanel = panel;
      if (!panel) return;
      const bounds = panel.getBoundingClientRect();
      panel.style.setProperty("--lx", e.clientX - bounds.left + "px");
      panel.style.setProperty("--ly", e.clientY - bounds.top + "px");
    },
    { passive: true, signal },
  );

  return {
    refresh: optics,
    dispose() {
      lifetime.abort();
      observer.disconnect();
      reset();
      for (const id of ["askLens", "railLens"]) el("#" + id)?.remove();
      lensCache.clear();
    },
  };
};
if (!document.getElementById("root"))
  window.refreshDeskGlass = window.mountDeskGlass().refresh;
