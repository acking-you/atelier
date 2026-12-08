/**
 * The pen of the people kit: how one shape of a figure is inked and cel-shaded in the frame's light.
 *
 * Every shape is drawn the same way: an outline in the fill's ink (`F.ink`: the fill darkened toward
 * the light's line colour), the shadow tone over the whole shape, the lit tone over the shape moved
 * toward the light (so one hard-edged shadow crescent stays on the side away from it), and when the
 * scene is backlit a thin rim crescent on the light's side. Limbs are round-capped strokes shaded
 * the same way with nested strokes (a smaller stroke shifted by half the shrink stays inside).
 *
 * A Pen belongs to one figure: it knows the light it is lit by (the scene's, or for the child self
 * the scene's mixed with his own summer afternoon, `selfLight`), the direction of that light on
 * screen, the outline width and the tone cache (tones are cached per light object and colour, so a
 * crowd under one light pays for its colours once).
 *
 * A shape made of overlapping parts (the hair: a cap and its locks; a hand) takes its rim from
 * outerRim instead: only on the outer silhouette of the parts' union, faded round the curve, never
 * on the parts' inner edges. Rims and every alpha the pen sets multiply the caller's globalAlpha, so
 * a figure faded by its caller stays faded.
 */
import type {Frame} from '../frame';
import {LIGHTS, Light, mixLight} from '../light';
import {Pt, RGB, clamp, css, glow, lerp, mix} from '../core';

export type Ctx = CanvasRenderingContext2D;

/** The tones of one material: lit, shadow, line, rim. */
export interface Tones {
  lit: RGB;
  shd: RGB;
  ink: RGB;
  litS: string;
  shdS: string;
  inkS: string;
}

/** The boy's own summer afternoon (the child self carries it everywhere). */
export const SUMMER: Light = {...LIGHTS.afternoon, front: 0.45, rimA: 1, rim: [1, 0.84, 0.5]};

/** Tone caches keyed by value (the numbers themselves, at full precision), so a light mixed afresh
 *  every frame or a colour array rebuilt per call still hits; a cached value is a pure function of
 *  its key, so clearing a full cache changes nothing but speed. */
const cache = new Map<string, Tones>();
const mixed = new WeakMap<Light, Map<number, Light>>();
const lightKeys = new WeakMap<Light, string>();
const CACHE_MAX = 20000;

/** A string of the light fields the tones depend on. */
export function lightKey(L: Light): string {
  let k = lightKeys.get(L);
  if (k === undefined) {
    k = [L.key, L.shade, L.fog, L.line].map((c) => c.join(',')).join(';') + ';' + L.front + ',' + L.night + ',' +
      L.fogK + ',' + L.fogMax;
    lightKeys.set(L, k);
  }
  return k;
}

/** Look up or make a cached value (shared by the people kit's tone helpers). */
export function cached<T>(map: Map<string, T>, key: string, make: () => T): T {
  let v = map.get(key);
  if (v === undefined) {
    if (map.size >= CACHE_MAX) map.clear();
    v = make();
    map.set(key, v);
  }
  return v;
}

function mulc(a: RGB, b: RGB): RGB {
  return [a[0] * b[0], a[1] * b[1], a[2] * b[2]];
}

/** The scene light mixed with the summer light by s (cached, so the cache below keeps working). */
export function selfLit(L: Light, s: number): Light {
  if (s <= 0.001) return L;
  const q = Math.round(clamp(s) * 20);
  let m = mixed.get(L);
  if (!m) mixed.set(L, (m = new Map()));
  let out = m.get(q);
  if (!out) m.set(q, (out = mixLight(L, SUMMER, q / 20)));
  return out;
}

/** The child self's summer glow round a figure of height h (centre cx, cy), s 0..1. */
export function halo(c: Ctx, cx: number, cy: number, h: number, s: number): void {
  glow(c, cx, cy, h * 0.95, [1, 0.78, 0.42], 0.22 * s, 'lighter', 2.2, 1.15);
  glow(c, cx, cy, h * 0.55, [1, 0.88, 0.62], 0.16 * s, 'lighter', 1.6, 1.2);
}

/** The fog weight of parallax p in light L (the formula of Frame.fogw). */
function fogw(L: Light, p: number): number {
  if (p >= 1) return 0;
  const d = 1 / Math.max(p, 1e-3) - 1;
  return clamp(L.fogMax * (1 - Math.exp(-L.fogK * 0.26 * d)));
}

/** Frame.tone for light L. */
export function toneIn(L: Light, base: RGB, p: number, lit: number): RGB {
  let c = mix(mulc(base, L.shade), mulc(base, L.key), clamp(lit) * (0.35 + 0.65 * L.front) + (1 - L.front) * 0.2);
  c = mix(c, L.fog, fogw(L, p));
  if (p > 1) c = mix(c, L.line, clamp((p - 1) * 1.2));
  return c;
}

export class Pen {
  readonly c: Ctx;
  readonly L: Light;
  /** Unit vector toward the light on screen (turnLight turns it for a rolled head's frame). */
  lx: number;
  ly: number;
  /** The shadow's share: the lit shape moves by sk times the shape's half size. */
  readonly sk: number;
  /** Rim strength 0..1 and its colour. */
  readonly rimA: number;
  readonly rimS: string;
  readonly rimC: RGB;
  /** Outline half width in world units. */
  lw: number;
  /** The light's cache key. */
  readonly lk: string;
  /** The minimum line in world units (about 0.7 screen px). */
  readonly px1: number;
  readonly p: number;
  /** 1 draws far limbs a little darker (depth); 0 flat. */
  far = 0;
  /** Small figures: outline and flat lit fill only (no shadow clip, no rim). */
  cheap = false;

  constructor(readonly F: Frame, u: number, o: {selfLight?: number; light?: Pt; p?: number} = {}) {
    this.c = F.ctx;
    const s = clamp(o.selfLight ?? 0);
    this.L = selfLit(F.light, s);
    this.p = o.p ?? F.p;
    const L = this.L;
    this.lk = lightKey(L);
    let lx: number;
    let ly: number;
    if (o.light) [lx, ly] = o.light;
    else {
      lx = clamp((L.sunX - 0.5) * 3, -1, 1);
      if (Math.abs(lx) < 0.35) lx = lx < 0 ? -0.35 : 0.35;
      ly = L.night > 0.6 ? -0.8 : -0.45 - 0.4 * clamp(L.sunAlt / 400);
    }
    const n = Math.hypot(lx, ly) || 1;
    this.lx = lx / n;
    this.ly = ly / n;
    this.sk = lerp(0.42, 0.2, clamp(L.front));
    this.rimA = Math.max(clamp((0.55 - L.front) * 2.6) * L.rimA, s);
    this.rimC = s > 0 ? mix(L.rim, [1, 0.8, 0.42], s) : L.rim;
    this.rimS = css(this.rimC, 0.95);
    this.px1 = 0.7 / F.px(this.p);
    this.lw = Math.max(u * 0.034, this.px1);
  }

  /** Turn the light's direction by a (radians) for shapes drawn in a frame rotated by -a (a head
   *  drawn rolled by -a keeps its light where the scene's is); returns what turns it back. */
  turnLight(a: number): () => void {
    const {lx, ly} = this;
    if (a !== 0) {
      const ca = Math.cos(a);
      const sa = Math.sin(a);
      this.lx = lx * ca - ly * sa;
      this.ly = lx * sa + ly * ca;
    }
    return () => {
      this.lx = lx;
      this.ly = ly;
    };
  }

  /** The tones of a base colour (k < 1 turns it a little away from the light: the far limbs). */
  tones(base: RGB, k = 1): Tones {
    const key = this.lk + '|' + base[0] + ',' + base[1] + ',' + base[2] + '|' + k + '|' + this.p;
    return cached(cache, key, () => {
      const day = clamp(1 - this.L.night * 0.75) * (this.p >= 1 ? 1 : clamp(this.p * 1.2));
      const lit0 = toneIn(this.L, base, this.p, 0.95 * k);
      const lit = mix(lit0, mix(base, mulc(base, this.L.key), 0.5), 0.35 * day * k);
      const shd = mix(mix(toneIn(this.L, base, this.p, 0.4 * k), mulc(lit, [0.84, 0.82, 0.95]), 0.45), lit, 0.1);
      const ink = mix(mix(lit, shd, 0.5), this.L.line, 0.58);
      return {lit, shd, ink, litS: css(lit), shdS: css(shd), inkS: css(ink)};
    });
  }

  /** A closed shape built by `build(c, dx, dy)` (the shape moved by dx, dy), r its half size. */
  shape(build: (c: Ctx, dx: number, dy: number) => void, T: Tones, r: number, lwk = 1, rimK = 1): void {
    const c = this.c;
    c.beginPath();
    build(c, 0, 0);
    if (lwk > 0) {
      c.lineWidth = 2 * this.lw * lwk;
      c.strokeStyle = T.inkS;
      c.lineJoin = 'round';
      c.stroke();
    }
    if (this.cheap) {
      c.fillStyle = T.litS;
      c.fill();
      return;
    }
    c.fillStyle = T.shdS;
    c.fill();
    c.save();
    c.clip();
    const s = r * this.sk;
    c.beginPath();
    build(c, this.lx * s, this.ly * s);
    c.fillStyle = T.litS;
    c.fill();
    const ra = this.rimA * rimK;
    if (ra > 0.02) {
      const rw = Math.max(this.lw * 1.3, r * 0.07);
      c.beginPath();
      build(c, 0, 0);
      build(c, -this.lx * rw, -this.ly * rw);
      c.globalAlpha *= ra;
      c.fillStyle = this.rimS;
      c.fill('evenodd');
    }
    c.restore();
  }

  /** The rim of a shape made of overlapping parts (hair: a cap, locks and tufts; a hand), drawn
   *  right after shape(build, T, r, lwk, 0): only on the outer silhouette, the band of the parts'
   *  union that faces the light, never along a part's inner edge; nowhere over the shapes `skin`
   *  (the face and the neck: the fringe's locks over the forehead get none), nor in a notch that a
   *  tuft or a lock nearer the light shades; strongest where the contour faces the light and gone
   *  about 75 degrees round the curve from it (o and R: the shape's centre and radius). The rim
   *  colour goes over the whole band, then the shape's own tones go back wherever the shape moved
   *  away from the light (by the rim's width, and by a notch's depth) still covers it. */
  outerRim(build: (c: Ctx, dx: number, dy: number) => void, T: Tones, r: number, o: Pt, R: number,
    skin: ReadonlyArray<(c: Ctx) => void> = []): void {
    const ra = this.rimA;
    if (this.cheap || ra <= 0.02) return;
    const c = this.c;
    const ga = c.globalAlpha;
    const x0 = o[0] - 4 * R;
    const y0 = o[1] - 4 * R;
    // thin: a little under the visible outline's width
    const rw = Math.max(this.lw * 0.85, r * 0.05, this.px1 * 1.5);
    c.save();
    c.beginPath();
    build(c, 0, 0);
    c.clip();
    for (const s of skin) {
      c.beginPath();
      c.rect(x0, y0, 8 * R, 8 * R);
      s(c);
      c.clip('evenodd');
    }
    const g = c.createLinearGradient(o[0], o[1], o[0] + this.lx * R, o[1] + this.ly * R);
    g.addColorStop(0.25, css(this.rimC, 0));
    g.addColorStop(0.65, css(this.rimC, 0.6));
    g.addColorStop(1, css(this.rimC, 0.95));
    c.globalAlpha = ga * ra;
    c.fillStyle = g;
    c.fillRect(x0, y0, 8 * R, 8 * R);
    c.globalAlpha = ga;
    const sh = r * this.sk;
    for (const d of [rw, Math.max(rw * 2, R * 0.18)]) {
      c.save();
      c.beginPath();
      build(c, -this.lx * d, -this.ly * d);
      c.clip();
      c.fillStyle = T.shdS;
      c.fillRect(x0, y0, 8 * R, 8 * R);
      c.beginPath();
      build(c, this.lx * sh, this.ly * sh);
      c.fillStyle = T.litS;
      c.fill();
      c.restore();
    }
    c.restore();
  }

  /** A flat shape with an outline and no shading (small things, eyes of the dog). */
  flat(build: (c: Ctx) => void, fill: string, ink: string | null, lwk = 1): void {
    const c = this.c;
    c.beginPath();
    build(c);
    if (ink && lwk > 0) {
      c.lineWidth = 2 * this.lw * lwk;
      c.strokeStyle = ink;
      c.lineJoin = 'round';
      c.stroke();
    }
    c.fillStyle = fill;
    c.fill();
  }

  /** A round-capped tube along P of width w, inked and cel-shaded. */
  tube(P: ReadonlyArray<Pt>, w: number, T: Tones, lwk = 1, rimK = 1): void {
    const c = this.c;
    const path = (ox: number, oy: number) => {
      c.beginPath();
      c.moveTo(P[0][0] + ox, P[0][1] + oy);
      for (let i = 1; i < P.length; i++) c.lineTo(P[i][0] + ox, P[i][1] + oy);
      if (P.length === 1) c.lineTo(P[0][0] + ox + 0.01, P[0][1] + oy);
    };
    c.lineCap = 'round';
    c.lineJoin = 'round';
    path(0, 0);
    if (lwk > 0) {
      c.lineWidth = w + 2 * this.lw * lwk;
      c.strokeStyle = T.inkS;
      c.stroke();
    }
    if (this.cheap) {
      c.lineWidth = w;
      c.strokeStyle = T.litS;
      c.stroke();
      return;
    }
    const ra = this.rimA * rimK;
    let rw = 0;
    if (ra > 0.02) {
      rw = Math.min(w * 0.3, Math.max(this.lw * 1.3, w * 0.12));
      c.lineWidth = w;
      c.strokeStyle = this.rimS;
      const ga = c.globalAlpha;
      c.globalAlpha = ga * ra;
      c.stroke();
      c.globalAlpha = ga;
    }
    const ax = -this.lx * rw * 0.5;
    const ay = -this.ly * rw * 0.5;
    if (rw > 0) {
      path(ax, ay);
      c.lineWidth = w - rw;
      c.strokeStyle = T.shdS;
      c.stroke();
    } else {
      c.lineWidth = w;
      c.strokeStyle = T.shdS;
      c.stroke();
    }
    const s = (w - rw) * this.sk * 0.5;
    path(ax + this.lx * s * 0.5, ay + this.ly * s * 0.5);
    c.lineWidth = Math.max(0, w - rw - s);
    c.strokeStyle = T.litS;
    c.stroke();
  }

  /** A plain round-capped line. */
  line(P: ReadonlyArray<Pt>, w: number, style: string): void {
    const c = this.c;
    c.beginPath();
    c.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]);
    c.lineCap = 'round';
    c.lineJoin = 'round';
    c.lineWidth = w;
    c.strokeStyle = style;
    c.stroke();
  }

  /** A tapered pen stroke through P (quadratic through midpoints), w the widest. */
  stroke(P: ReadonlyArray<Pt>, w: number, style: string, a = 0.3, b = 0.3, min = 0.2): void {
    const c = this.c;
    const Q = P.length > 2 ? resample(P) : P;
    const n = Q.length;
    if (n < 2) return;
    const left: Pt[] = [];
    const right: Pt[] = [];
    let total = 0;
    const acc: number[] = [0];
    for (let i = 1; i < n; i++) acc.push((total += Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1])));
    total = total || 1;
    for (let i = 0; i < n; i++) {
      const p0 = Q[Math.max(0, i - 1)];
      const p1 = Q[Math.min(n - 1, i + 1)];
      let dx = p1[0] - p0[0];
      let dy = p1[1] - p0[1];
      const d = Math.hypot(dx, dy) || 1;
      dx /= d;
      dy /= d;
      const u = acc[i] / total;
      const k = min + (1 - min) * Math.min(sm(u / a), sm((1 - u) / b));
      const hw = (w * k) / 2;
      left.push([Q[i][0] - dy * hw, Q[i][1] + dx * hw]);
      right.push([Q[i][0] + dy * hw, Q[i][1] - dx * hw]);
    }
    c.beginPath();
    c.moveTo(left[0][0], left[0][1]);
    for (let i = 1; i < n; i++) c.lineTo(left[i][0], left[i][1]);
    for (let i = n - 1; i >= 0; i--) c.lineTo(right[i][0], right[i][1]);
    c.closePath();
    c.fillStyle = style;
    c.fill();
  }
}

const sm = (x: number): number => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));

/** Quadratic-through-midpoints resampling of a short polyline (soft pen strokes). */
function resample(P: ReadonlyArray<Pt>, per = 6): Pt[] {
  const out: Pt[] = [P[0]];
  for (let i = 1; i < P.length - 1; i++) {
    const a: Pt = i === 1 ? P[0] : [(P[i - 1][0] + P[i][0]) / 2, (P[i - 1][1] + P[i][1]) / 2];
    const b = P[i];
    const e: Pt = i === P.length - 2 ? P[i + 1] : [(P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2];
    for (let j = 1; j <= per; j++) {
      const u = j / per;
      const v = 1 - u;
      out.push([v * v * a[0] + 2 * v * u * b[0] + u * u * e[0], v * v * a[1] + 2 * v * u * b[1] + u * u * e[1]]);
    }
  }
  if (P.length === 2) out.push(P[1]);
  return out;
}

/** A tapered limb outline through 2 or 3 points (shoulder, elbow, wrist): half width r0 at the start
 *  to r1 at the end, a soft swell in the middle, round ends, and a curved centreline through the
 *  joint (so a limb is never a ruled stick). Moved by dx, dy. With `joint` (a person's arms and legs)
 *  the two segments stay straight bones instead, so a shin or a forearm never bends like rubber
 *  however far the knee or the elbow folds: one clean bend, round on its outside, a crease inside. */
export function limbOutline(c: Ctx, P: ReadonlyArray<Pt>, r0: number, r1: number, dx = 0, dy = 0, bulge = 0.1,
  joint = false): void {
  if (joint && P.length >= 3) {
    jointOutline(c, P[0], P[1], P[2], r0, r1, dx, dy, bulge);
    return;
  }
  const n = 9;
  const Q: Pt[] = [];
  if (P.length >= 3) {
    const [a, b, e] = P;
    const kx = 2 * b[0] - (a[0] + e[0]) / 2;
    const ky = 2 * b[1] - (a[1] + e[1]) / 2;
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1);
      const v = 1 - u;
      Q.push([v * v * a[0] + 2 * u * v * kx + u * u * e[0], v * v * a[1] + 2 * u * v * ky + u * u * e[1]]);
    }
  } else {
    const a = P[0];
    const e = P[P.length - 1];
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1);
      Q.push([a[0] + (e[0] - a[0]) * u, a[1] + (e[1] - a[1]) * u]);
    }
  }
  const L: Pt[] = [];
  const Rt: Pt[] = [];
  let t0x = 1;
  let t0y = 0;
  let t1x = 1;
  let t1y = 0;
  for (let i = 0; i < n; i++) {
    const p = Q[Math.max(0, i - 1)];
    const q = Q[Math.min(n - 1, i + 1)];
    let tx = q[0] - p[0];
    let ty = q[1] - p[1];
    const d = Math.hypot(tx, ty);
    if (d < 1e-6) {
      tx = 0;
      ty = 1;
    } else {
      tx /= d;
      ty /= d;
    }
    if (i === 0) [t0x, t0y] = [tx, ty];
    if (i === n - 1) [t1x, t1y] = [tx, ty];
    const u = i / (n - 1);
    const r = (r0 + (r1 - r0) * u) * (1 + bulge * Math.sin(Math.PI * u));
    L.push([Q[i][0] - ty * r + dx, Q[i][1] + tx * r + dy]);
    Rt.push([Q[i][0] + ty * r + dx, Q[i][1] - tx * r + dy]);
  }
  c.moveTo(L[0][0], L[0][1]);
  for (let i = 1; i < n; i++) c.lineTo(L[i][0], L[i][1]);
  const aE = Math.atan2(t1x, -t1y);
  c.arc(Q[n - 1][0] + dx, Q[n - 1][1] + dy, r1, aE, aE - Math.PI, true);
  for (let i = n - 2; i >= 0; i--) c.lineTo(Rt[i][0], Rt[i][1]);
  const aS = Math.atan2(-t0x, t0y);
  c.arc(Q[0][0] + dx, Q[0][1] + dy, r0, aS, aS - Math.PI, true);
  c.closePath();
}

/** Two straight tapered bones a-b and b-e (half width r0 at a, r1 at e) joined at b: the outer side
 *  of the bend runs round b, the inner sides meet in a crease; each bone swells a little in its
 *  middle (bulge). */
function jointOutline(c: Ctx, a: Pt, b: Pt, e: Pt, r0: number, r1: number, dx: number, dy: number, bulge: number):
  void {
  const l1 = Math.max(1e-6, Math.hypot(b[0] - a[0], b[1] - a[1]));
  const l2 = Math.max(1e-6, Math.hypot(e[0] - b[0], e[1] - b[1]));
  const d1: Pt = [(b[0] - a[0]) / l1, (b[1] - a[1]) / l1];
  const d2: Pt = [(e[0] - b[0]) / l2, (e[1] - b[1]) / l2];
  const rk = lerp(r0, r1, l1 / (l1 + l2));
  const bend = Math.atan2(d1[0] * d2[1] - d1[1] * d2[0], d1[0] * d2[0] + d1[1] * d2[1]);
  // inside the bend the edges meet q before and after b; sg = 1 is the side of the normal (-dy, dx)
  const q = rk * Math.tan(Math.min(Math.abs(bend), 2.6) / 2);
  const inner = bend > 0 ? 1 : -1;
  const K = 4;
  const side = (sg: number): Pt[] => {
    const out: Pt[] = [];
    const crease = sg === inner && Math.abs(bend) > 0.03;
    const u1 = crease ? 1 - Math.min(q, l1 * 0.8) / l1 : 1;
    const u2 = crease ? Math.min(q, l2 * 0.8) / l2 : 0;
    for (let i = 0; i <= K; i++) {
      const u = (u1 * i) / K;
      const r = lerp(r0, rk, u) * (1 + bulge * Math.sin(Math.PI * u));
      out.push([a[0] + d1[0] * l1 * u - sg * d1[1] * r + dx, a[1] + d1[1] * l1 * u + sg * d1[0] * r + dy]);
    }
    if (!crease) {
      const a0 = Math.atan2(sg * d1[0], -sg * d1[1]);
      const m = Math.ceil(Math.abs(bend) / 0.3);
      for (let j = 1; j < m; j++) {
        const ang = a0 + (bend * j) / m;
        out.push([b[0] + Math.cos(ang) * rk + dx, b[1] + Math.sin(ang) * rk + dy]);
      }
    }
    for (let i = 0; i <= K; i++) {
      const u = u2 + ((1 - u2) * i) / K;
      const r = lerp(rk, r1, u) * (1 + bulge * Math.sin(Math.PI * u));
      out.push([b[0] + d2[0] * l2 * u - sg * d2[1] * r + dx, b[1] + d2[1] * l2 * u + sg * d2[0] * r + dy]);
    }
    return out;
  };
  const L = side(1);
  const Rt = side(-1);
  c.moveTo(L[0][0], L[0][1]);
  for (let i = 1; i < L.length; i++) c.lineTo(L[i][0], L[i][1]);
  const aE = Math.atan2(d2[0], -d2[1]);
  c.arc(e[0] + dx, e[1] + dy, r1, aE, aE - Math.PI, true);
  for (let i = Rt.length - 2; i >= 0; i--) c.lineTo(Rt[i][0], Rt[i][1]);
  const aS = Math.atan2(-d1[0], d1[1]);
  c.arc(a[0] + dx, a[1] + dy, r0, aS, aS - Math.PI, true);
  c.closePath();
}

/** An ellipse path (moved by dx, dy). */
export function ell(c: Ctx, x: number, y: number, rx: number, ry: number, rot = 0): void {
  c.moveTo(x + rx * Math.cos(rot), y + rx * Math.sin(rot));
  c.ellipse(x, y, Math.max(0.01, rx), Math.max(0.01, ry), rot, 0, Math.PI * 2);
}

/** A smooth closed path through points (quadratic through midpoints), moved by dx, dy. */
export function loop(c: Ctx, P: ReadonlyArray<Pt>, dx = 0, dy = 0): void {
  const n = P.length;
  c.moveTo((P[n - 1][0] + P[0][0]) / 2 + dx, (P[n - 1][1] + P[0][1]) / 2 + dy);
  for (let i = 0; i < n; i++) {
    const a = P[i];
    const b = P[(i + 1) % n];
    c.quadraticCurveTo(a[0] + dx, a[1] + dy, (a[0] + b[0]) / 2 + dx, (a[1] + b[1]) / 2 + dy);
  }
  c.closePath();
}
