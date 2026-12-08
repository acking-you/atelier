/**
 * sets/paint: how a set takes the shot's light, the paint primitives every set shares, and the
 * facade cache.
 *
 * The light model. A surface is lit by the key (the sun, the moon, a ceiling of tubes) and by the
 * sky's fill. `surf(F, base, w)` is the colour of a material whose face takes the share w (0..1)
 * of the key: w = 0 is the fill alone (F.light.shade lifted toward the sky: blue-violet by day,
 * deep blue at night), w = 1 the full key (F.light.key: warm cream at dawn, white at noon). Then
 * the haze of the layer's parallax, as in F.tone (far layers pull toward F.light.fog, the
 * foreground sinks toward the line colour). It is F.tone's model with the key's full range: F.tone
 * scales the lit share by `front`, which leaves every face of a backlit shot in the same mid-tone.
 * `faceW(F, face)` gives w for each kind of face:
 *   'front'  faces the camera: lit as far as the key is in front (F.light.front)
 *   'sun'    a side face turned to the key (the warm, bright side)
 *   'away'   a side face turned away (fill only: the blue-violet side)
 *   'top'    faces up (roof slopes, sills, treads): lit by the sun's height
 *   'under'  faces down (soffits, eaves' undersides): fill only
 * `sideFace(F, s)` names the side face on side s (-1 left, +1 right) of a building.
 *
 * Cast shadows. `shadow(F, c, w, clip, path, blur)` multiplies a region of a face lit by w into its
 * fill-only self, so the shadow of an eave is the same lilac on cream plaster, on glass and on a
 * red door. Shadows fall along `look(F).sdx, sdy`: the offset of the shadow of an edge standing 1
 * world unit out of a wall (away from the key, down by the sun's height). `ao(F, c, r, side, size)`
 * darkens corners, the foot of walls and the underside of eaves (light that the sky cannot reach).
 *
 * Night. `look(F).night` (0..1) turns windows, lamps and lanterns on; their light is additive
 * (`glowAt`, a cached sprite) and spills onto walls and the ground.
 *
 * The cache. `cached(F, key, x, y, w, h, draw)` paints a static picture (a facade) once into
 * offscreen tiles at the device resolution of the live transform (rounded up to half-octave steps,
 * so a zoom re-renders it sharper only when it must) and blits the tiles in view. `draw(c)` paints
 * in the same world units as the call; everything it paints must lie inside (x, y, w, h). The key
 * must name every input of the picture: use `lkey(F)` for the light and haze of the layer.
 *
 *   const k = look(F);                                 // per light, memoised
 *   c.fillStyle = css(face(F, CREAM, 'front'));        // a wall in the key
 *   shadow(F, c, faceW(F, 'front'), wallRect, (p) => p.rect(x, y, w, 0.5 * m * k.sdy), 0.05 * m);
 *   const P = catenary([0, 300], [900, 320], 40);      // a wire's points
 */
import type {Frame} from '../frame';
import type {Light} from '../light';
import {Pt, RGB, canvas, clamp, css, ctx2d, hex, hue, lerp, mix, rnd, shade, smooth} from '../core';

export type Ctx = CanvasRenderingContext2D;
export type Surface = OffscreenCanvas | HTMLCanvasElement;
export interface Rect {x: number; y: number; w: number; h: number}
/** World units per metre at parallax 1 (the people kit's scale: a 1.75 m man is 175 units). */
export const M = 100;
export const C = hex;
export const WHITE: RGB = [1, 1, 1];
export const rect = (x: number, y: number, w: number, h: number): Rect => ({x, y, w, h});
export const mulc = (a: RGB, b: RGB): RGB => [a[0] * b[0], a[1] * b[1], a[2] * b[2]];

// ---- the light on a surface ---------------------------------------------------------------------
export interface Look {
  side: 1 | -1; // the key comes from the right (+1) or the left (-1) of frame
  direct: number; // how hard the key is: sun 1, overcast or afterglow 0.3, moon 0.42
  alt: number; // 0 sun on the horizon ... 1 high
  front: number; // F.light.front
  night: number; // 0 day ... 1 night (windows, lamps, lanterns, headlights)
  sdx: number; // cast shadow per unit of depth: x (away from the key)
  sdy: number; // ... y (down)
  soft: number; // shadow edge blur per unit of depth (soft when the sky is the light)
  amb: RGB; // the sky fill (what a face in shadow gets)
  key: RGB;
  bounce: RGB; // warm light thrown up by a sunlit ground
  id: string; // a hash of the light (cache keys)
}

const LOOKS = new WeakMap<Light, Look>();

export function look(F: Frame): Look {
  const L = F.light;
  const hit = LOOKS.get(L);
  if (hit) return hit;
  const night = smooth((L.night - 0.12) / 0.6);
  const sunUp = L.sunA > 0.05 && L.sunAlt > -5;
  const direct = lerp(sunUp ? 1 : 0.3, 0.42, clamp(L.night));
  const alt = clamp(L.sunAlt / 420);
  const side: 1 | -1 = L.sunX >= 0.5 ? 1 : -1;
  const lat = 0.3 + 0.75 * (1 - alt);
  const k: Look = {
    side, direct, alt, front: L.front, night, sdx: -side * lat, sdy: 0.32 + 1.15 * alt,
    soft: sunUp ? 0.1 : 0.45, amb: hue(shade(mix(L.shade, L.upper, 0.4), 0.1 - 0.04 * night, 1.12), 0.035 * (1 - night)),
    key: L.key,
    bounce: mix(L.key, hex('#E8C49A'), 0.5), id: lightId(L),
  };
  LOOKS.set(L, k);
  return k;
}

function lightId(L: Light): string {
  let a = 0x811c9dc5;
  let b = 0x2545f491;
  const push = (v: number) => {
    const q = Math.round(v * 8192) | 0;
    a = Math.imul(a ^ q, 0x01000193);
    b = Math.imul(b ^ (q + 0x9e3779b9), 0x85ebca6b) ^ (b >>> 13);
  };
  const rec = L as unknown as Record<string, number | RGB>;
  for (const k of Object.keys(rec).sort()) {
    const v = rec[k];
    if (Array.isArray(v)) v.forEach(push);
    else push(v as number);
  }
  return (a >>> 0).toString(36) + (b >>> 0).toString(36);
}

/** The light and haze of a layer, for cache keys. */
export const lkey = (F: Frame, p = F.p): string =>
  `${look(F).id}:${F.fogw(p).toFixed(4)}${p > 1 ? ':' + p.toFixed(3) : ''}`;

export type Face = 'front' | 'sun' | 'away' | 'top' | 'under';

export function faceW(F: Frame, f: Face): number {
  const k = look(F);
  // a backlit front is in the fill alone (cool), a front-lit one takes the key: painters choose, they
  // do not average a warm key with a cool fill into grey
  if (f === 'front') return k.direct * smooth((k.front - 0.28) / 0.47);
  if (f === 'sun') return k.direct * clamp(0.72 + 0.28 * (1 - k.alt));
  if (f === 'top') return k.direct * clamp(0.5 + 0.5 * k.alt);
  return 0;
}

export const sideFace = (F: Frame, s: number): Face => (s === look(F).side ? 'sun' : 'away');

/** How strongly the key's edge light (rim) shows: strong when backlit, none when front-lit. */
export function rimK(F: Frame): number {
  const k = look(F);
  return F.light.rimA * clamp(k.direct) * clamp(1.25 - k.front * 1.7);
}
export const rimCol = (F: Frame): RGB => emit(F, mix(F.light.rim, [1, 1, 1], 0.2));

/** A material lit by the share w of the key, in the haze of parallax p (see the header). */
export function surf(F: Frame, base: RGB, w: number, p = F.p): RGB {
  const k = look(F);
  let c = mix(mulc(base, k.amb), mulc(base, k.key), clamp(w));
  const f = F.fogw(p);
  if (f > 0) c = mix(c, F.light.fog, f);
  if (p > 1) c = mix(c, F.light.line, clamp((p - 1) * 1.2));
  return c;
}
export const surfS = (F: Frame, base: RGB, w: number, a = 1): string => css(surf(F, base, w), a);
export const face = (F: Frame, base: RGB, f: Face): RGB => surf(F, base, faceW(F, f));
export const faceS = (F: Frame, base: RGB, f: Face, a = 1): string => css(face(F, base, f), a);

/** An emissive colour (a lit window, a lamp, a lantern): only the haze of far layers touches it. */
export const emit = (F: Frame, c: RGB, p = F.p): RGB => mix(c, F.light.fog, F.fogw(p) * 0.45);

export const WARM = hex('#FFCF86');
export const COOL = hex('#E6F3FF');
export const SCREEN = hex('#A8D4FF');
export const LAMP = hex('#FFD9A0');

// ---- shadows and occlusion ----------------------------------------------------------------------
const REF: RGB = hex('#EEE9DF');

/** The multiply colour that turns a face lit by w into the same face in shadow (strength 0..1). */
export function shadowMul(F: Frame, w: number, strength = 1, p = F.p): RGB {
  const lit = surf(F, REF, w, p);
  const dark = surf(F, REF, 0, p);
  const r = (d: number, l: number) => lerp(1, clamp(d / Math.max(l, 1e-3)), strength);
  const q: RGB = [r(dark[0], lit[0]), r(dark[1], lit[1]), r(dark[2], lit[2])];
  // a shadow reads darker first and bluer second
  const g = Math.min(q[0], q[1], q[2]) * 0.4 + ((q[0] + q[1] + q[2]) / 3) * 0.6;
  return [lerp(q[0], g, 0.4), lerp(q[1], g, 0.4), lerp(q[2], g, 0.4)];
}

/** Device pixels per world unit of a context's live transform. */
export function devScale(c: Ctx): number {
  const m = c.getTransform();
  return Math.hypot(m.a, m.b);
}

/** Cast shadow: `build` adds the shadow's shape to a Path2D; it is multiplied into the face lit by
 *  w, clipped to `clip` (the face), its edge blurred by `blur` world units. */
export function shadow(F: Frame, c: Ctx, w: number, clip: Rect | null, build: (p: Path2D) => void,
  blur = 0, strength = 1): void {
  const k = look(F);
  const s = strength * clamp(k.direct * 1.4);
  if (w <= 0.02 || s <= 0.02) return;
  const path = new Path2D();
  build(path);
  c.save();
  if (clip) {
    c.beginPath();
    c.rect(clip.x, clip.y, clip.w, clip.h);
    c.clip();
  }
  c.globalCompositeOperation = 'multiply';
  const px = blur * devScale(c);
  if (px > 0.7) c.filter = `blur(${Math.min(px, 40).toFixed(2)}px)`;
  c.fillStyle = css(shadowMul(F, w, s));
  c.fill(path);
  c.restore();
}

/** Ambient occlusion along one edge of a face: darkest at the edge, gone `size` inside. */
export function ao(F: Frame, c: Ctx, r: Rect, side: 'top' | 'bottom' | 'left' | 'right', size: number,
  k = 0.3): void {
  if (size <= 0 || k <= 0) return;
  const col = shade(look(F).amb, -0.3, 1.1);
  let g: CanvasGradient;
  if (side === 'top') g = c.createLinearGradient(0, r.y, 0, r.y + size);
  else if (side === 'bottom') g = c.createLinearGradient(0, r.y + r.h, 0, r.y + r.h - size);
  else if (side === 'left') g = c.createLinearGradient(r.x, 0, r.x + size, 0);
  else g = c.createLinearGradient(r.x + r.w, 0, r.x + r.w - size, 0);
  g.addColorStop(0, css(col, k));
  g.addColorStop(0.45, css(col, k * 0.35));
  g.addColorStop(1, css(col, 0));
  c.save();
  c.beginPath();
  c.rect(r.x, r.y, r.w, r.h);
  c.clip();
  c.globalCompositeOperation = 'multiply';
  c.fillStyle = g;
  c.fillRect(r.x, r.y, r.w, r.h);
  c.restore();
}

// ---- paint primitives ---------------------------------------------------------------------------
export function grad(c: Ctx, x0: number, y0: number, x1: number, y1: number,
  stops: ReadonlyArray<readonly [number, string]>): CanvasGradient {
  const g = c.createLinearGradient(x0, y0, x1, y1);
  for (const [u, s] of stops) g.addColorStop(clamp(u), s);
  return g;
}

/** Vertical gradient of three colours. */
export const vg3 = (c: Ctx, y0: number, y1: number, a: RGB, b: RGB, d: RGB, mid = 0.5): CanvasGradient =>
  grad(c, 0, y0, 0, y1, [[0, css(a)], [mid, css(b)], [1, css(d)]]);

/** A rounded rectangle as a subpath of c (a context or a Path2D); no beginPath. */
export function rr(c: Ctx | Path2D, x: number, y: number, w: number, h: number, r: number): void {
  r = Math.max(0, Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2));
  if (r <= 0) {
    c.rect(x, y, w, h);
    return;
  }
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
}

export function rrect(c: Ctx, x: number, y: number, w: number, h: number, r: number): void {
  c.beginPath();
  rr(c, x, y, w, h, r);
}

/** A rectangle whose corners are set by hand (each moved up to `wob`), soft-cornered: a subpath. */
export function handRect(c: Ctx | Path2D, x: number, y: number, w: number, h: number, wob: number,
  seed: number, r = 0): void {
  const j = (i: number) => (rnd(i, seed) - 0.5) * 2 * wob;
  const P: Pt[] = [[x + j(1), y + j(2)], [x + w + j(3), y + j(4)], [x + w + j(5), y + h + j(6)], [x + j(7), y + h + j(8)]];
  if (r <= 0) {
    c.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < 4; i++) c.lineTo(P[i][0], P[i][1]);
    c.closePath();
    return;
  }
  const m0: Pt = [(P[3][0] + P[0][0]) / 2, (P[3][1] + P[0][1]) / 2];
  c.moveTo(m0[0], m0[1]);
  for (let i = 0; i < 4; i++) {
    const a = P[i];
    const b = P[(i + 1) % 4];
    c.arcTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, r);
  }
  c.closePath();
}

/** Points of a hanging wire (a true catenary) from a to b that dips `sag` below its chord. */
export function catenary(a: Pt, b: Pt, sag: number, n = 20): Pt[] {
  let P = a;
  let Q = b;
  if (Q[0] < P[0]) [P, Q] = [Q, P];
  const D = Q[0] - P[0];
  if (D < 1e-6 || sag <= 1e-6) return [P, Q];
  const h = D / 2;
  let lo = h / 60;
  let hi = h * 1e5;
  for (let i = 0; i < 60; i++) {
    const m = Math.sqrt(lo * hi);
    if (m * (Math.cosh(h / m) - 1) > sag) lo = m;
    else hi = m;
  }
  const A = Math.sqrt(lo * hi);
  const uP = -P[1];
  const uQ = -Q[1];
  const mid = Math.asinh((uQ - uP) / (2 * A * Math.sinh(D / (2 * A))));
  const v = (P[0] + Q[0]) / 2 - A * mid;
  const K = uP - A * Math.cosh((P[0] - v) / A);
  const out: Pt[] = [];
  for (let i = 0; i <= n; i++) {
    const x = lerp(P[0], Q[0], i / n);
    out.push([x, -(A * Math.cosh((x - v) / A) + K)]);
  }
  out[0] = P;
  out[n] = Q;
  return out;
}

export function polyline(c: Ctx | Path2D, P: ReadonlyArray<Pt>): void {
  if (!P.length) return;
  c.moveTo(P[0][0], P[0][1]);
  for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]);
}

/** Stroke a polyline with round caps. */
export function stroke(c: Ctx, P: ReadonlyArray<Pt>, style: string, w: number): void {
  c.beginPath();
  polyline(c, P);
  c.strokeStyle = style;
  c.lineWidth = w;
  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.stroke();
}

// ---- light sources ------------------------------------------------------------------------------
const SPR = new Map<string, Surface>();

/** A soft additive light of radius r (a sprite per colour; cheap for hundreds a frame). sy
 *  squashes it (a pool on the ground). */
export function glowAt(c: Ctx, x: number, y: number, r: number, col: RGB, a = 1, sy = 1,
  mode: GlobalCompositeOperation = 'lighter'): void {
  if (a < 0.004 || r < 0.2) return;
  const key = css(col);
  let s = SPR.get(key);
  if (!s) {
    s = canvas(96, 96);
    const g = ctx2d(s);
    const rg = g.createRadialGradient(48, 48, 0, 48, 48, 48);
    for (let i = 0; i <= 12; i++) rg.addColorStop(i / 12, css(col, Math.pow(1 - i / 12, 2.4)));
    g.fillStyle = rg;
    g.fillRect(0, 0, 96, 96);
    if (SPR.size > 400) SPR.clear();
    SPR.set(key, s);
  }
  const op = c.globalCompositeOperation;
  const ga = c.globalAlpha;
  c.globalCompositeOperation = mode;
  c.globalAlpha = ga * clamp(a);
  c.drawImage(s as CanvasImageSource, x - r, y - r * sy, 2 * r, 2 * r * sy);
  c.globalCompositeOperation = op;
  c.globalAlpha = ga;
}

// ---- view and cache ------------------------------------------------------------------------------
/** The world rectangle [l, t, r, b] that the context's live transform shows, grown by margin px. */
export function viewOf(c: Ctx, margin = 0): [number, number, number, number] {
  const m = c.getTransform().inverse();
  const W = c.canvas.width;
  const H = c.canvas.height;
  let l = Infinity;
  let t = Infinity;
  let r = -Infinity;
  let b = -Infinity;
  for (const [x, y] of [[-margin, -margin], [W + margin, -margin], [-margin, H + margin], [W + margin, H + margin]]) {
    const px = m.a * x + m.c * y + m.e;
    const py = m.b * x + m.d * y + m.f;
    l = Math.min(l, px);
    t = Math.min(t, py);
    r = Math.max(r, px);
    b = Math.max(b, py);
  }
  return [l, t, r, b];
}

export function visible(c: Ctx, x0: number, y0: number, x1: number, y1: number, margin = 8): boolean {
  const [l, t, r, b] = viewOf(c, margin);
  return x1 >= l && x0 <= r && y1 >= t && y0 <= b;
}

interface Entry {cv: Surface; px: number}
const CACHE = new Map<string, Entry>();
let cachePx = 0;
const BUDGET = 44e6;
const TILE = 2048;
const MARGIN = 2;

/** Paint a static picture through the cache (see the header). */
export function cached(F: Frame, key: string, x: number, y: number, w: number, h: number,
  draw: (c: Ctx) => void): void {
  const c = F.ctx;
  const [l, t, r, b] = viewOf(c, 4);
  if (x + w < l || x > r || y + h < t || y > b) return;
  const need = devScale(c);
  const sc = Math.min(64, Math.pow(2, Math.ceil(Math.log2(Math.max(need, 1 / 64)) * 2) / 2));
  const tw = TILE / sc;
  const nx = Math.max(1, Math.ceil(w / tw));
  const ny = Math.max(1, Math.ceil(h / tw));
  const i0 = clamp(Math.floor((l - x) / tw), 0, nx - 1);
  const i1 = clamp(Math.floor((r - x) / tw), 0, nx - 1);
  const j0 = clamp(Math.floor((t - y) / tw), 0, ny - 1);
  const j1 = clamp(Math.floor((b - y) / tw), 0, ny - 1);
  const mg = MARGIN / sc;
  for (let j = j0; j <= j1; j++) {
    for (let i = i0; i <= i1; i++) {
      const tx = x + i * tw;
      const ty = y + j * tw;
      const ww = Math.min(tw, x + w - tx);
      const hh = Math.min(tw, y + h - ty);
      if (ww <= 0 || hh <= 0) continue;
      const k = `${key}#${sc.toFixed(5)}#${i},${j}`;
      let e = CACHE.get(k);
      if (e) {
        CACHE.delete(k);
        CACHE.set(k, e);
      } else {
        const cw = Math.ceil(ww * sc) + 2 * MARGIN;
        const ch = Math.ceil(hh * sc) + 2 * MARGIN;
        const cv = canvas(cw, ch);
        const g = ctx2d(cv);
        g.setTransform(sc, 0, 0, sc, -tx * sc + MARGIN, -ty * sc + MARGIN);
        g.beginPath();
        g.rect(tx - mg, ty - mg, ww + 2 * mg, hh + 2 * mg);
        g.clip();
        draw(g);
        e = {cv, px: cw * ch};
        CACHE.set(k, e);
        cachePx += e.px;
        for (const [kk, ee] of CACHE) {
          if (cachePx <= BUDGET || kk === k) break;
          CACHE.delete(kk);
          cachePx -= ee.px;
          ee.cv.width = 0;
        }
      }
      // tiles overlap their right and lower neighbours by a device pixel (no hairline seams)
      const ox = i < nx - 1 ? 1 : 0;
      const oy = j < ny - 1 ? 1 : 0;
      c.drawImage(e.cv as CanvasImageSource, MARGIN, MARGIN, ww * sc + ox, hh * sc + oy, tx, ty, ww + ox / sc,
        hh + oy / sc);
    }
  }
}

/** A short stable hash of any parameters (cache keys). */
export function hkey(...parts: ReadonlyArray<string | number | boolean | undefined>): string {
  let a = 0x811c9dc5;
  const s = parts.map((p) => (typeof p === 'number' ? p.toFixed(4) : String(p))).join('|');
  for (let i = 0; i < s.length; i++) a = Math.imul(a ^ s.charCodeAt(i), 0x01000193);
  return (a >>> 0).toString(36) + s.length.toString(36);
}
