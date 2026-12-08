/**
 * The kit's ground floor: frame constants, numbers, easing, hashing, noise, OKLab colour and
 * path helpers. Everything here is pure: the same arguments give the same result, so a frame is a
 * function of the recording's time only. No Math.random anywhere in the film: randomness is
 * rnd(index, salt).
 */

export const W = 1920;
export const H = 1080;
export const CX = 960;
export const CY = 540;
export const FPS = 30;
/** The picture is letterboxed to 2.35:1; the lyric line sits in the lower bar. */
export const ASPECT = 2.35;
export const LB = (H - W / ASPECT) / 2; // 131.5 px
export const LB_TOP = LB;
export const LB_BOT = H - LB;

// ---------------------------------------------------------------------------------------------
// numbers
// ---------------------------------------------------------------------------------------------
export const clamp = (x: number, a = 0, b = 1): number => (x < a ? a : x > b ? b : x);
export const lerp = (a: number, b: number, w: number): number => a + (b - a) * w;
export const invLerp = (a: number, b: number, x: number): number => (b === a ? 0 : (x - a) / (b - a));
export const remap = (x: number, a: number, b: number, c: number, d: number): number =>
  c + (d - c) * clamp(invLerp(a, b, x));
/** 0 before a, 1 after b, linear between. */
export const seg = (t: number, a: number, b: number): number =>
  b <= a ? (t >= b ? 1 : 0) : clamp((t - a) / (b - a));
export const smooth = (x: number): number => {
  x = clamp(x);
  return x * x * (3 - 2 * x);
};
export const smoother = (x: number): number => {
  x = clamp(x);
  return x * x * x * (x * (x * 6 - 15) + 10);
};
/** Smooth 0..1 as t goes from a to b. */
export const ramp = (t: number, a: number, b: number): number => smooth(seg(t, a, b));
/** Up from a to b, hold, down from c to d (smooth both ways). */
export const window4 = (t: number, a: number, b: number, c: number, d: number): number =>
  Math.min(ramp(t, a, b), 1 - ramp(t, c, d));
export const easeIn = (x: number, p = 2): number => Math.pow(clamp(x), p);
export const easeOut = (x: number, p = 2): number => 1 - Math.pow(1 - clamp(x), p);
export const easeInOut = (x: number, p = 3): number => {
  x = clamp(x);
  return x < 0.5 ? Math.pow(2 * x, p) / 2 : 1 - Math.pow(2 - 2 * x, p) / 2;
};
/** Overshoots a little and settles (a landing, a pop of surprise). */
export const easeOutBack = (x: number, s = 1.70158): number => {
  x = clamp(x) - 1;
  return 1 + x * x * ((s + 1) * x + s);
};
export const TAU = Math.PI * 2;
export const deg = (d: number): number => (d * Math.PI) / 180;
/** Fractional part, always in [0, 1). */
export const fract = (x: number): number => x - Math.floor(x);
/** A smooth step through keyframes [(t, v), ...]: eased between each pair, held outside. */
export function keys(t: number, k: ReadonlyArray<readonly [number, number]>, ease: (x: number) => number = smooth): number {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) {
    if (t < k[i][0]) {
      const [t0, v0] = k[i - 1];
      const [t1, v1] = k[i];
      return lerp(v0, v1, ease((t - t0) / (t1 - t0)));
    }
  }
  return k[k.length - 1][1];
}

// ---------------------------------------------------------------------------------------------
// hashing and noise (all randomness of the film comes from here)
// ---------------------------------------------------------------------------------------------
export function hash32(x: number): number {
  x |= 0;
  x ^= x >>> 16;
  x = Math.imul(x, 0x7feb352d);
  x ^= x >>> 15;
  x = Math.imul(x, 0x846ca68b);
  x ^= x >>> 16;
  return x >>> 0;
}

/** A hash of an integer index and a salt, in [0, 1). */
export function rnd(i: number, salt = 0): number {
  return hash32(hash32(Math.floor(i)) ^ Math.imul((salt | 0) + 1, 0x9e3779b9)) / 4294967296;
}

/** The same in [-1, 1). */
export const rsym = (i: number, salt = 0): number => rnd(i, salt) * 2 - 1;

/** 1-D value noise in 0..1, C1 continuous. */
export function vn(x: number, seed = 0): number {
  const i = Math.floor(x);
  const f = x - i;
  const u = f * f * (3 - 2 * f);
  return lerp(rnd(i, seed), rnd(i + 1, seed), u);
}

/** 1-D fractal noise in about 0..1 (a ridge line, a wobble, a gust). */
export function fbm(x: number, seed = 0, octaves = 4, lac = 2.03, gain = 0.5): number {
  let s = 0;
  let a = 0.5;
  let norm = 0;
  let f = 1;
  for (let o = 0; o < octaves; o++) {
    s += a * vn(x * f + 17.31 * o, seed + 101 * o);
    norm += a;
    a *= gain;
    f *= lac;
  }
  return s / norm;
}

/** 2-D value noise in 0..1. */
export function vn2(x: number, y: number, seed = 0): number {
  const ix = Math.floor(x);
  const iy = Math.floor(y);
  const fx = x - ix;
  const fy = y - iy;
  const ux = fx * fx * (3 - 2 * fx);
  const uy = fy * fy * (3 - 2 * fy);
  const h = (a: number, b: number) => rnd(a * 73856093 ^ b * 19349663, seed);
  return lerp(lerp(h(ix, iy), h(ix + 1, iy), ux), lerp(h(ix, iy + 1), h(ix + 1, iy + 1), ux), uy);
}

/** A sequence generator for one-off layouts made at load time (never per frame). */
export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ---------------------------------------------------------------------------------------------
// colour: (r, g, b) in sRGB 0..1; every blend goes through OKLab so gradients keep their chroma
// ---------------------------------------------------------------------------------------------
export type RGB = readonly [number, number, number];

export function hex(h: string): RGB {
  const s = h.replace('#', '');
  const n = parseInt(s.length === 3 ? s.split('').map((c) => c + c).join('') : s, 16);
  return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
}

const toLin = (c: number): number => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
const toSrgb = (c: number): number =>
  c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(Math.max(0, c), 1 / 2.4) - 0.055;

export function toOklab(c: RGB): [number, number, number] {
  const r = toLin(c[0]);
  const g = toLin(c[1]);
  const b = toLin(c[2]);
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  return [
    0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s,
    1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s,
    0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s,
  ];
}

export function fromOklab(L: number, a: number, b: number): RGB {
  const l = Math.pow(L + 0.3963377774 * a + 0.2158037573 * b, 3);
  const m = Math.pow(L - 0.1055613458 * a - 0.0638541728 * b, 3);
  const s = Math.pow(L - 0.0894841775 * a - 1.291485548 * b, 3);
  return [
    clamp(toSrgb(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s)),
    clamp(toSrgb(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s)),
    clamp(toSrgb(-0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s)),
  ];
}

/** OKLab interpolation a -> b by w in 0..1. */
export function mix(a: RGB, b: RGB, w: number): RGB {
  w = clamp(w);
  if (w <= 0) return a;
  if (w >= 1) return b;
  const A = toOklab(a);
  const B = toOklab(b);
  return fromOklab(lerp(A[0], B[0], w), lerp(A[1], B[1], w), lerp(A[2], B[2], w));
}

/** Shift OKLab lightness by dl and scale chroma (atmospheric perspective, shadow tones). */
export function shade(c: RGB, dl = 0, chroma = 1): RGB {
  const [L, a, b] = toOklab(c);
  return fromOklab(clamp(L + dl, 0, 1), a * chroma, b * chroma);
}

/** Rotate the OKLab hue by `turn` (in turns) - a cooler or warmer version of the same colour. */
export function hue(c: RGB, turn: number): RGB {
  const [L, a, b] = toOklab(c);
  const cs = Math.cos(turn * TAU);
  const sn = Math.sin(turn * TAU);
  return fromOklab(L, a * cs - b * sn, a * sn + b * cs);
}

export const mul = (a: RGB, b: RGB): RGB => [a[0] * b[0], a[1] * b[1], a[2] * b[2]];
export const luma = (c: RGB): number => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];

/** The colour as a canvas style string. */
export function css(c: RGB, a = 1): string {
  const r = Math.round(clamp(c[0]) * 255);
  const g = Math.round(clamp(c[1]) * 255);
  const b = Math.round(clamp(c[2]) * 255);
  return a >= 1 ? `rgb(${r},${g},${b})` : `rgba(${r},${g},${b},${clamp(a).toFixed(4)})`;
}

// ---------------------------------------------------------------------------------------------
// points and paths
// ---------------------------------------------------------------------------------------------
export type Pt = readonly [number, number];

export function poly(ctx: CanvasRenderingContext2D, P: ReadonlyArray<Pt>, close = true): void {
  ctx.beginPath();
  if (!P.length) return;
  ctx.moveTo(P[0][0], P[0][1]);
  for (let i = 1; i < P.length; i++) ctx.lineTo(P[i][0], P[i][1]);
  if (close) ctx.closePath();
}

/** A path through the points with quadratic curves between their midpoints (soft corners). */
export function smoothPoly(ctx: CanvasRenderingContext2D, P: ReadonlyArray<Pt>, close = true): void {
  ctx.beginPath();
  const n = P.length;
  if (n < 3) {
    poly(ctx, P, close);
    return;
  }
  if (close) {
    ctx.moveTo((P[n - 1][0] + P[0][0]) / 2, (P[n - 1][1] + P[0][1]) / 2);
    for (let i = 0; i < n; i++) {
      const a = P[i];
      const b = P[(i + 1) % n];
      ctx.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
    }
    ctx.closePath();
  } else {
    ctx.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < n - 1; i++) {
      const a = P[i];
      const b = P[i + 1];
      ctx.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
    }
    ctx.lineTo(P[n - 1][0], P[n - 1][1]);
  }
}

/** Catmull-Rom curve through control points, about n points. */
export function spline(C: ReadonlyArray<Pt>, n = 48): Pt[] {
  if (C.length < 3) {
    const out: Pt[] = [];
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1);
      out.push([lerp(C[0][0], C[C.length - 1][0], u), lerp(C[0][1], C[C.length - 1][1], u)]);
    }
    return out;
  }
  const P: Pt[] = [
    [2 * C[0][0] - C[1][0], 2 * C[0][1] - C[1][1]],
    ...C,
    [2 * C[C.length - 1][0] - C[C.length - 2][0], 2 * C[C.length - 1][1] - C[C.length - 2][1]],
  ];
  const segs = C.length - 1;
  const per = Math.max(2, Math.floor(n / segs));
  const out: Pt[] = [];
  for (let i = 0; i < segs; i++) {
    const [p0, p1, p2, p3] = [P[i], P[i + 1], P[i + 2], P[i + 3]];
    for (let j = 0; j < per; j++) {
      if (j === 0 && i > 0) continue;
      const u = j / (per - 1);
      const u2 = u * u;
      const u3 = u2 * u;
      const f = (k: 0 | 1) =>
        0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u2 +
          (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u3);
      out.push([f(0), f(1)]);
    }
  }
  return out;
}

/** A soft irregular closed shape (a canopy, a cloud lobe, a bush): n points. */
export function blob(cx: number, cy: number, rx: number, ry: number, seed = 0, rough = 0.12, n = 36,
  rot = 0): Pt[] {
  const out: Pt[] = [];
  const cr = Math.cos(rot);
  const sr = Math.sin(rot);
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU;
    const r = 1 + rough * (fbm(a * 1.6 + seed * 3.1, seed, 3) * 2 - 1);
    const x = Math.cos(a) * rx * r;
    const y = Math.sin(a) * ry * r;
    out.push([cx + x * cr - y * sr, cy + x * sr + y * cr]);
  }
  return out;
}

/** A variable-width ribbon along a polyline: width w(u) for u in 0..1 along the arc. Fills a closed
 *  outline (an inked line that tapers: the comic look's basic mark). */
export function ribbon(ctx: CanvasRenderingContext2D, P: ReadonlyArray<Pt>, w: (u: number) => number): void {
  const n = P.length;
  ctx.beginPath();
  if (n < 2) return;
  const L: number[] = [0];
  for (let i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  const total = L[n - 1] || 1;
  const left: Pt[] = [];
  const right: Pt[] = [];
  for (let i = 0; i < n; i++) {
    const a = P[Math.max(0, i - 1)];
    const b = P[Math.min(n - 1, i + 1)];
    let dx = b[0] - a[0];
    let dy = b[1] - a[1];
    const d = Math.hypot(dx, dy) || 1;
    dx /= d;
    dy /= d;
    const hw = w(L[i] / total) / 2;
    left.push([P[i][0] - dy * hw, P[i][1] + dx * hw]);
    right.push([P[i][0] + dy * hw, P[i][1] - dx * hw]);
  }
  ctx.moveTo(left[0][0], left[0][1]);
  for (let i = 1; i < n; i++) ctx.lineTo(left[i][0], left[i][1]);
  for (let i = n - 1; i >= 0; i--) ctx.lineTo(right[i][0], right[i][1]);
  ctx.closePath();
}

/** The pressure of a pen stroke: thin at both ends, full in the middle. */
export const taper = (w: number, a = 0.18, b = 0.25, min = 0.15) => (u: number): number =>
  w * (min + (1 - min) * Math.min(smooth(u / a), smooth((1 - u) / b)));

// ---------------------------------------------------------------------------------------------
// paints
// ---------------------------------------------------------------------------------------------
/** A vertical gradient from y0 to y1 through colours (resampled in OKLab, so it never greys out). */
export function vgrad(ctx: CanvasRenderingContext2D, y0: number, y1: number, cols: ReadonlyArray<RGB>,
  pos?: ReadonlyArray<number>, a = 1, x = 0): CanvasGradient {
  return lgrad(ctx, x, y0, x, y1, cols, pos, a);
}

export function lgrad(ctx: CanvasRenderingContext2D, x0: number, y0: number, x1: number, y1: number,
  cols: ReadonlyArray<RGB>, pos?: ReadonlyArray<number>, a = 1): CanvasGradient {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  addStops(g, cols, pos, a);
  return g;
}

export function addStops(g: CanvasGradient, cols: ReadonlyArray<RGB>, pos?: ReadonlyArray<number>, a = 1,
  n = 12): void {
  const p = pos ?? cols.map((_, i) => i / Math.max(1, cols.length - 1));
  if (cols.length === 1) {
    g.addColorStop(0, css(cols[0], a));
    g.addColorStop(1, css(cols[0], a));
    return;
  }
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1);
    let k = 0;
    while (k < p.length - 2 && u > p[k + 1]) k++;
    const w = clamp(invLerp(p[k], p[k + 1], u));
    g.addColorStop(u, css(mix(cols[k], cols[k + 1], w), a));
  }
}

/** Soft radial light: alpha a at the centre falling as (1 - r / R) ** power. */
export function glow(ctx: CanvasRenderingContext2D, x: number, y: number, R: number, c: RGB, a = 1,
  mode: GlobalCompositeOperation = 'lighter', power = 2, sy = 1): void {
  if (a <= 0.003 || R <= 0.5) return;
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, R);
  for (let i = 0; i <= 8; i++) {
    const u = i / 8;
    g.addColorStop(u, css(c, a * Math.pow(1 - u, power)));
  }
  ctx.save();
  ctx.globalCompositeOperation = mode;
  ctx.translate(x, y);
  ctx.scale(1, sy);
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(0, 0, R, 0, TAU);
  ctx.fill();
  ctx.restore();
}

export function fillPath(ctx: CanvasRenderingContext2D, style: string | CanvasGradient | CanvasPattern): void {
  ctx.fillStyle = style;
  ctx.fill();
}

export function strokePath(ctx: CanvasRenderingContext2D, style: string | CanvasGradient, w: number): void {
  ctx.strokeStyle = style;
  ctx.lineWidth = w;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.stroke();
}

/** An offscreen canvas (OffscreenCanvas when the page has it). */
export function canvas(w: number, h: number): OffscreenCanvas | HTMLCanvasElement {
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(Math.max(1, w), Math.max(1, h));
  const c = document.createElement('canvas');
  c.width = Math.max(1, w);
  c.height = Math.max(1, h);
  return c;
}

export type Ctx2D = CanvasRenderingContext2D;
export function ctx2d(c: OffscreenCanvas | HTMLCanvasElement): CanvasRenderingContext2D {
  return c.getContext('2d') as unknown as CanvasRenderingContext2D;
}
