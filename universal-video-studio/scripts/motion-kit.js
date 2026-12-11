/**
 * Universal Video Studio v2.1 — Lightweight Zero-Dependency Motion & 3D Cinema Primitives
 *
 * Pure browser ES module (~320 lines, zero npm dependencies, O(1) deterministic math).
 * Designed for Chrome CDP frame-by-frame rendering (`window.renderFrame(t)`) and low-memory hosts:
 *   - Supports 3-layer Depth Sandwich cinema (`cv-back` -> `dom-mid` -> `cv-front`)
 *   - Deterministic seeded PRNG, 3D orbital rings, anamorphic lens flare, and silky transition veils
 *   - Encourages DOM node reuse (update attributes/transforms rather than wiping SVG trees per frame)
 */

export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const invLerp = (a, b, v) => clamp((v - a) / Math.max(1e-6, b - a));

export const ease = {
  inCubic: (x) => { const t = clamp(x); return t * t * t; },
  inQuart: (x) => { const t = clamp(x); return t * t * t * t; },
  inExpo: (x) => (clamp(x) <= 0 ? 0 : Math.pow(2, 10 * (clamp(x) - 1))),
  outCubic: (x) => 1 - Math.pow(1 - clamp(x), 3),
  outQuint: (x) => 1 - Math.pow(1 - clamp(x), 5),
  outExpo: (x) => (clamp(x) >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(x))),
  inOutCubic: (x) => {
    const t = clamp(x);
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  },
  inOutQuart: (x) => {
    const t = clamp(x);
    return t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2;
  },
  /** Smooth 0..1..0 gentle breathing wave */
  breath: (t, period = 4.0, phase = 0) =>
    0.5 - 0.5 * Math.cos(((t / period) * Math.PI * 2) + phase),
};

/**
 * Deterministic Mulberry32 PRNG — guarantees zero flicker across random-access frame renders.
 */
export function createSeededRng(seed = 20261211) {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/**
 * Analytic closed-form damped spring (0 -> 1 as t >= 0).
 * 100% deterministic for arbitrary random-access frame seeking `t`.
 * Default presets:
 *   - crisp:   { stiffness: 260, damping: 24, mass: 1 }  (~3% subtle overshoot)
 *   - soft:    { stiffness: 160, damping: 22, mass: 1 }  (silky, nearly critically damped)
 *   - snappy:  { stiffness: 360, damping: 26, mass: 1 }  (tactile badge/stamp lock)
 */
export function spring(t, { stiffness = 240, damping = 24, mass = 1 } = {}) {
  if (t <= 0) return 0;
  const w0 = Math.sqrt(stiffness / mass);
  const zeta = damping / (2 * Math.sqrt(stiffness * mass));
  if (zeta < 1) {
    const wd = w0 * Math.sqrt(1 - zeta * zeta);
    const env = Math.exp(-zeta * w0 * t);
    return 1 - env * (Math.cos(wd * t) + (zeta * w0 / wd) * Math.sin(wd * t));
  }
  if (Math.abs(zeta - 1) < 1e-4) {
    return 1 - Math.exp(-w0 * t) * (1 + w0 * t);
  }
  const s = Math.sqrt(zeta * zeta - 1);
  const r1 = -w0 * (zeta - s);
  const r2 = -w0 * (zeta + s);
  const c1 = r2 / (r2 - r1);
  const c2 = -r1 / (r2 - r1);
  return 1 - (c1 * Math.exp(r1 * t) + c2 * Math.exp(r2 * t));
}

export const SPRING_PRESETS = {
  crisp: { stiffness: 260, damping: 24, mass: 1 },
  soft: { stiffness: 155, damping: 23, mass: 1 },
  snappy: { stiffness: 380, damping: 25, mass: 1 },
  liquid: { stiffness: 120, damping: 16, mass: 1 },
};

/**
 * Create lightweight asymmetric ambient aura layers using pure CSS radial gradients.
 * Much faster & lower memory than full-screen SVG feGaussianBlur on software Chrome.
 *
 * @param {HTMLElement} container - positioned host element
 * @param {Array<{color:string, x:number, y:number, rx:number, ry:number, opacity?:number, driftX?:number, driftY?:number, period?:number, phase?:number}>} specs
 */
export function createAuraField(container, specs) {
  const nodes = specs.map((s) => {
    const div = document.createElement("div");
    div.style.position = "absolute";
    div.style.left = "0";
    div.style.top = "0";
    div.style.width = `${s.rx * 2}px`;
    div.style.height = `${s.ry * 2}px`;
    div.style.borderRadius = "50%";
    div.style.pointerEvents = "none";
    div.style.background = `radial-gradient(ellipse at center, ${s.color} 0%, transparent 70%)`;
    div.style.opacity = String(s.opacity ?? 0.35);
    div.style.willChange = "transform, opacity";
    container.appendChild(div);
    return { el: div, spec: s };
  });

  return {
    update(t, masterOpacity = 1, scaleBoost = 1) {
      for (const { el, spec } of nodes) {
        const period = spec.period ?? 7.5;
        const ph = spec.phase ?? 0;
        const dx = Math.sin((t / period) * Math.PI * 2 + ph) * (spec.driftX ?? 24);
        const dy = Math.cos((t / period) * Math.PI * 2 + ph * 1.3) * (spec.driftY ?? 16);
        const sc = scaleBoost * (1 + 0.04 * Math.sin((t / (period * 0.8)) * Math.PI * 2 + ph));
        const tx = spec.x - spec.rx + dx;
        const ty = spec.y - spec.ry + dy;
        el.style.transform = `translate3d(${tx.toFixed(2)}px, ${ty.toFixed(2)}px, 0) scale(${sc.toFixed(4)})`;
        el.style.opacity = String(clamp((spec.opacity ?? 0.35) * masterOpacity));
      }
    },
    destroy() {
      for (const { el } of nodes) el.remove();
    },
  };
}

/**
 * Draw a cached radial halftone dot matrix or ultra-thin architectural 3x2 grid onto a Canvas once.
 * Zero per-frame allocation, low bitrate cost (no high-frequency random noise).
 */
export function renderBackdropTexture(canvas, {
  width = 1920,
  height = 818,
  mode = "halftone", // "halftone" | "grid3x2"
  color = "rgba(225, 29, 72, 0.22)",
  spacing = 18,
  maxRadius = 2.6,
  cx = 960,
  cy = 409,
  innerHole = 180,
  outerRadius = 920,
} = {}) {
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, width, height);

  if (mode === "grid3x2") {
    ctx.strokeStyle = color;
    ctx.lineWidth = 1;
    const cols = 3;
    const rows = 2;
    for (let c = 1; c < cols; c++) {
      const x = Math.round((width / cols) * c) + 0.5;
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, height);
      ctx.stroke();
    }
    for (let r = 1; r < rows; r++) {
      const y = Math.round((height / rows) * r) + 0.5;
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(width, y);
      ctx.stroke();
    }
    return;
  }

  // Radial halftone dot matrix (inspired by fine optical print / energy fields)
  ctx.fillStyle = color;
  for (let y = spacing / 2; y < height; y += spacing) {
    const rowShift = (Math.floor(y / spacing) % 2) * (spacing * 0.5);
    for (let x = spacing / 2 + rowShift; x < width; x += spacing) {
      const d = Math.hypot(x - cx, y - cy);
      if (d < innerHole || d > outerRadius) continue;
      // Smooth bell curve density: fades both near center hero and far outer edges
      const mid = (innerHole + outerRadius) * 0.48;
      const band = 1 - Math.abs(d - mid) / ((outerRadius - innerHole) * 0.55);
      const r = maxRadius * clamp(band, 0, 1);
      if (r < 0.35) continue;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }
}

/**
 * Compute perimeter & stroke-dasharray/dashoffset for a directional light arc
 * sweeping cleanly around a rounded capsule/pill (`rx = h / 2`).
 */
export function capsuleLightSweep(w, h, progress, arcFraction = 0.28) {
  const r = Math.min(w, h) / 2;
  const straight = Math.max(0, w - 2 * r) * 2 + Math.max(0, h - 2 * r) * 2;
  const perim = straight + 2 * Math.PI * r;
  const arcLen = perim * clamp(arcFraction, 0.05, 0.85);
  const dashArray = `${arcLen.toFixed(2)} ${(perim - arcLen).toFixed(2)}`;
  const dashOffset = (-progress * perim).toFixed(2);
  return { perim, arcLen, dashArray, dashOffset };
}

/**
 * Deterministic organic multi-lobed breathing contour (SVG path string).
 * Smooth closed Catmull-Rom / cubic-approximated contour around (cx, cy).
 */
export function morphBlobPath(cx, cy, radius, lobes = 10, amp = 0.08, phase = 0, samples = 96) {
  const pts = [];
  for (let i = 0; i < samples; i++) {
    const theta = (i / samples) * Math.PI * 2;
    const wave =
      Math.sin(theta * lobes + phase) * amp +
      Math.cos(theta * (lobes - 2) - phase * 0.7) * (amp * 0.35);
    const r = radius * (1 + wave);
    pts.push([cx + Math.cos(theta) * r, cy + Math.sin(theta) * r]);
  }
  let d = `M ${pts[0][0].toFixed(2)} ${pts[0][1].toFixed(2)}`;
  for (let i = 1; i < pts.length; i++) {
    d += ` L ${pts[i][0].toFixed(2)} ${pts[i][1].toFixed(2)}`;
  }
  return d + " Z";
}

/**
 * Helper for creating SVG elements cleanly once at init time (supports DOM reuse).
 */
export const SVG_NS = "http://www.w3.org/2000/svg";
export function svgEl(tag, attrs = {}, parent = null) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v !== undefined && v !== null) node.setAttribute(k, String(v));
  }
  if (parent) parent.appendChild(node);
  return node;
}

/**
 * Compute staggered progress for item `idx` inside a tight kinetic burst.
 */
export function stagger(localT, idx, start = 0, step = 0.14) {
  return Math.max(0, localT - (start + idx * step));
}

/**
 * Draw back or front half of a true 3D projected orbital ring for Depth Sandwich cinema.
 * Call with `frontPass: false` on back canvas (behind DOM typography) and `frontPass: true`
 * on front canvas (slicing in front of hero typography). Keep clear of final CTA text!
 */
export function draw3DRing(ctx, {
  cx = 960, cy = 440, radius = 360,
  rotX = 1.1, rotY = 0, rotZ = 0,
  color = "#A672FB", lineWidth = 3.2,
  frontPass = false, cometAngle = null, fov = 1100, segments = 96,
} = {}) {
  const cxR = Math.cos(rotX), sxR = Math.sin(rotX);
  const cyR = Math.cos(rotY), syR = Math.sin(rotY);
  const czR = Math.cos(rotZ), szR = Math.sin(rotZ);
  const proj = (a) => {
    const x = Math.cos(a) * radius, y = Math.sin(a) * radius;
    const y1 = y * cxR, z1 = y * sxR;
    const x2 = x * cyR + z1 * syR, z2 = -x * syR + z1 * cyR;
    const x3 = x2 * czR - y1 * szR, y3 = x2 * szR + y1 * czR;
    const sc = fov / (fov + z2);
    return { sx: cx + x3 * sc, sy: cy + y3 * sc, z: z2, sc };
  };
  ctx.save();
  ctx.globalCompositeOperation = "lighter";
  ctx.lineCap = "round";
  let drawing = false;
  for (let i = 0; i <= segments; i++) {
    const pt = proj((i / segments) * Math.PI * 2);
    const keep = frontPass ? (pt.z <= 0) : (pt.z > 0);
    if (keep) {
      if (!drawing) { ctx.beginPath(); ctx.moveTo(pt.sx, pt.sy); drawing = true; }
      else ctx.lineTo(pt.sx, pt.sy);
    } else if (drawing) {
      ctx.strokeStyle = color;
      ctx.lineWidth = frontPass ? lineWidth * 1.2 : lineWidth * 0.8;
      ctx.globalAlpha = frontPass ? 0.85 : 0.32;
      ctx.stroke();
      drawing = false;
    }
  }
  if (drawing) {
    ctx.strokeStyle = color;
    ctx.lineWidth = frontPass ? lineWidth * 1.2 : lineWidth * 0.8;
    ctx.globalAlpha = frontPass ? 0.85 : 0.32;
    ctx.stroke();
  }
  if (cometAngle !== null) {
    const cp = proj(cometAngle);
    if ((cp.z <= 0) === frontPass) {
      const r = 24 * cp.sc;
      const g = ctx.createRadialGradient(cp.sx, cp.sy, 1, cp.sx, cp.sy, r);
      g.addColorStop(0, "rgba(255,255,255,1)");
      g.addColorStop(0.35, color);
      g.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = g;
      ctx.globalAlpha = frontPass ? 1.0 : 0.45;
      ctx.beginPath();
      ctx.arc(cp.sx, cp.sy, r, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();
}

/**
 * Draw a subtle horizontal anamorphic optical streak behind a hero light source.
 */
export function drawAnamorphicFlare(ctx, { cx = 960, cy = 420, width = 540, color = "rgba(166,114,251,0.45)", intensity = 0.7 } = {}) {
  if (intensity <= 0.01) return;
  ctx.save();
  ctx.globalCompositeOperation = "lighter";
  ctx.globalAlpha = clamp(intensity);
  const g = ctx.createLinearGradient(cx - width, cy, cx + width, cy);
  g.addColorStop(0, "rgba(0,0,0,0)");
  g.addColorStop(0.35, color);
  g.addColorStop(0.5, "rgba(255,255,255,0.92)");
  g.addColorStop(0.65, color);
  g.addColorStop(1, "rgba(0,0,0,0)");
  ctx.fillStyle = g;
  ctx.fillRect(cx - width, cy - 2.2, width * 2, 4.4);
  ctx.restore();
}

/**
 * Draw subtle cinema dark vignette or smooth optical transition veil.
 */
export function drawCinemaVignette(ctx, width = 1920, height = 1080, strength = 0.5) {
  const vg = ctx.createRadialGradient(width / 2, height * 0.44, Math.min(width, height) * 0.42, width / 2, height / 2, Math.max(width, height) * 0.62);
  vg.addColorStop(0, "rgba(0,0,0,0)");
  vg.addColorStop(1, `rgba(2,3,8,${clamp(strength).toFixed(3)})`);
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, width, height);
}

export function drawTransitionVeil(ctx, width = 1920, height = 1080, alpha = 0, rgb = [255, 255, 255]) {
  if (alpha <= 0.005) return;
  ctx.save();
  ctx.fillStyle = `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${clamp(alpha).toFixed(3)})`;
  ctx.fillRect(0, 0, width, height);
  ctx.restore();
}
