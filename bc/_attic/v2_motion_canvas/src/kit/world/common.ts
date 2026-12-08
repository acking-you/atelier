/**
 * world/common: what every piece of the nature kit shares.
 *
 * THE GROUND PLANE. Parallax layers pan at different rates but do not shrink with distance, so the
 * kit keeps one ground plane that ties depth to parallax: a ground point at parallax p lies on the
 * layer line y = hor + g * p (layer units; at the rest camera that is also its screen y), and a
 * ground position X (world units of the road plane, p = 1) sits at layer x = CX + (X - CX) * p.
 * Things on the ground therefore converge to the vanishing point and pan correctly at every depth:
 *
 *   world(F, {hor: 520, g: 380, season: 'summer', wind: 0.5});  // once per frame, before drawing
 *   groundY(F, 0.3)            // layer y of the ground at parallax 0.3 (the foot of far hills)
 *   gpt(F, X, p)               // screen point of ground position X at depth p
 *   gdepth(F, sy)              // depth p of the ground seen at screen y (null above the horizon)
 *
 * hor is the horizon's screen height at the rest camera, g the drop from the horizon to the road
 * (p = 1). Pieces that span many depths at once (paddies, paths, ground bands, water) project each
 * vertex at its own parallax and draw in screen pixels; everything else draws inside F.layer(p).
 * Sizes: a thing of size s on the road plane is s * p at parallax p, if it stands on the ground.
 *
 * SEASONS are numbers 0 spring, 1 summer, 2 autumn, 3 winter; fractions blend to the next season
 * (2.5 is half autumn, half winter; 3.5 back toward spring). Names work wherever a number does.
 *
 * CACHES. memo(key, w, h, res, paint) keeps an offscreen picture of a static shape; the key must
 * hold everything paint() reads (shape parameters, quantised colours qcol(), the resolution), so a
 * cache is a pure function of its key. res(F, p) is the device resolution a layer needs, rounded up
 * to half octaves so a slow push-in re-renders a shape rarely.
 */
import type {Frame} from '../frame';
import {CX, RGB, canvas, clamp, ctx2d, mix, vn2} from '../core';

export type Ctx = CanvasRenderingContext2D;
export type Surface = OffscreenCanvas | HTMLCanvasElement;

// ---- seasons ----------------------------------------------------------------------------------
export type Season = 'spring' | 'summer' | 'autumn' | 'winter';
export type SeasonV = Season | number;
const SI: Record<Season, number> = {spring: 0, summer: 1, autumn: 2, winter: 3};

/** A season as a number in [0, 4). */
export const sv = (s: SeasonV): number => {
  const v = typeof s === 'string' ? SI[s] : s;
  return ((v % 4) + 4) % 4;
};

/** A colour per season [spring, summer, autumn, winter], blended between neighbours. */
export function bySeason(s: SeasonV, c: readonly [RGB, RGB, RGB, RGB]): RGB {
  const v = sv(s);
  const i = Math.floor(v);
  return mix(c[i], c[(i + 1) % 4], v - i);
}

/** A number per season, blended the same way. */
export function bySeasonN(s: SeasonV, n: readonly [number, number, number, number]): number {
  const v = sv(s);
  const i = Math.floor(v);
  return n[i] + (n[(i + 1) % 4] - n[i]) * (v - i);
}

/** How much of season `which` is in s: 1 on it, 0 one season away. */
export function seasonW(s: SeasonV, which: Season): number {
  const d = Math.abs(sv(s) - SI[which]);
  return clamp(1 - Math.min(d, 4 - d));
}

// ---- the world of a frame -----------------------------------------------------------------------
export interface Env {
  hor: number; // horizon screen y at the rest camera
  g: number; // drop from the horizon to the road plane (p = 1)
  season: number;
  wind: number; // 0 still ... 1 a strong wind
  windDir: 1 | -1; // +1 blows to the right
  gust: number; // 0 steady ... 1 gusty
  windSpeed: number; // how fast gusts travel, layer units per second
}

export interface EnvOpts extends Partial<Omit<Env, 'season'>> {
  season?: SeasonV;
}

const DEF: Env = {hor: 540, g: 360, season: 1, wind: 0.35, windDir: 1, gust: 0.5, windSpeed: 240};
const envs = new WeakMap<Frame, Env>();

/** Set this frame's world (merged over what was set before). Returns it. */
export function world(F: Frame, o: EnvOpts = {}): Env {
  const prev = envs.get(F) ?? DEF;
  const e: Env = {...prev, ...o, season: o.season !== undefined ? sv(o.season) : prev.season} as Env;
  envs.set(F, e);
  return e;
}

export const env = (F: Frame): Env => envs.get(F) ?? DEF;

/** Copy one frame's world onto another (a reflection or a sub-frame). */
export function shareEnv(from: Frame, to: Frame): void {
  envs.set(to, env(from));
}

/** Layer y of the ground at parallax p. */
export const groundY = (F: Frame, p: number): number => env(F).hor + env(F).g * p;

/** The pinhole behind the ground plane: a ground point at parallax p lies FOCAL / p road units
 *  from the camera (so road units across and in depth have the same size). */
export const FOCAL = 2000;
export const depthZ = (p: number): number => FOCAL / p;
export const depthP = (z: number): number => FOCAL / z;

/** Screen px per road unit across, at ground depth p (the size of a thing standing there). */
export const gscale = (F: Frame, p: number): number => F.px(p) * p;

/** Screen px a depth of d road units covers on the ground at depth p (foreshortened). */
export const gthick = (F: Frame, p: number, d: number): number => (gscale(F, p) * env(F).g * d * p) / FOCAL;

/** Layer x at parallax p of ground position X. */
export const gX = (X: number, p: number): number => CX + (X - CX) * p;

/** Screen point of ground position X at depth p. */
export function gpt(F: Frame, X: number, p: number): [number, number] {
  return F.lcam(p).toScreen(gX(X, p), groundY(F, p));
}

/** Screen y of the ground at depth p (the camera not rolled). */
export const gsy = (F: Frame, p: number): number => F.lcam(p).toScreen(CX, groundY(F, p))[1];

/** Ground position X under screen x at depth p. */
export function gXat(F: Frame, sx: number, p: number): number {
  const [lx] = F.lcam(p).toWorld(sx, gsy(F, p));
  return CX + (lx - CX) / p;
}

/** The depth of the ground at screen y, or null when y is at or above the horizon. */
export function gdepth(F: Frame, sy: number, pmax = 6): number | null {
  let lo = 1e-4;
  let hi = pmax;
  if (sy <= gsy(F, lo)) return null;
  if (sy >= gsy(F, hi)) return hi;
  for (let i = 0; i < 40; i++) {
    const m = (lo + hi) / 2;
    if (gsy(F, m) < sy) lo = m;
    else hi = m;
  }
  return (lo + hi) / 2;
}

/** F.tone at any depth, kinder up close: in front of the subject's plane (p > 1) a colour darkens a
 *  little toward the line colour instead of sinking into it (painted foregrounds keep their hue). */
export function ntone(F: Frame, col: RGB, p: number, lit: number): RGB {
  if (p <= 1) return F.tone(col, p, lit);
  const k = clamp((p - 1) * 0.5, 0, 0.3);
  return mix(F.tone(col, 1, lit * (1 - k)), F.light.line, k * 0.45);
}

// ---- caches -------------------------------------------------------------------------------------
const store = new Map<string, {s: Surface; px: number}>();
let total = 0;
const MAX_PX = 180e6;

/** Device pixels per layer unit for parallax p, rounded up to a half octave (0.25 ... 4). */
export function res(F: Frame, p = F.p, extra = 1): number {
  const s = Math.abs(F.base.a) * F.px(p) * extra;
  return clamp(Math.pow(2, Math.ceil(Math.log2(Math.max(s, 1e-3)) * 2) / 2), 0.25, 4);
}

/** An offscreen picture w x h layer units at `res` device px per unit; paint draws in units. */
export function memo(key: string, w: number, h: number, r: number, paint: (c: Ctx) => void): Surface {
  const k = `${key}|${w.toFixed(1)}x${h.toFixed(1)}@${r}`;
  const hit = store.get(k);
  if (hit) {
    store.delete(k);
    store.set(k, hit);
    return hit.s;
  }
  const s = canvas(Math.ceil(w * r), Math.ceil(h * r));
  const c = ctx2d(s);
  c.scale(r, r);
  paint(c);
  const px = s.width * s.height;
  store.set(k, {s, px});
  total += px;
  for (const [kk, v] of store) {
    if (total <= MAX_PX || kk === k) break;
    store.delete(kk);
    total -= v.px;
  }
  return s;
}

/** A colour quantised to 6 bits per channel (cache keys must use what paint() uses). */
export const qcol = (c: RGB): RGB => [Math.round(clamp(c[0]) * 63) / 63, Math.round(clamp(c[1]) * 63) / 63,
  Math.round(clamp(c[2]) * 63) / 63];
export const ck = (c: RGB): string => qcol(c).map((v) => Math.round(v * 63).toString(36)).join('');

// ---- paint texture --------------------------------------------------------------------------------
let tex: CanvasPattern | null = null;

/** A soft mottled paper-and-brush tile (grey around mid), made once. */
export function texture(c: Ctx): CanvasPattern {
  if (tex) return tex;
  const n = 384;
  const s = canvas(n, n);
  const g = ctx2d(s);
  const img = g.createImageData(n, n);
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      // tileable: the noise sampled on a torus of period n
      const f = (sx: number, sy: number, per: number, seed: number) => {
        const u = (x / n) * per;
        const v = (y / n) * per;
        const a = vn2(u, v, seed);
        const b = vn2(u - per, v, seed);
        const cc = vn2(u, v - per, seed);
        const d = vn2(u - per, v - per, seed);
        const wx = x / n;
        const wy = y / n;
        void sx;
        void sy;
        return (a * (1 - wx) + b * wx) * (1 - wy) + (cc * (1 - wx) + d * wx) * wy;
      };
      const m = 0.5 * f(x, y, 6, 3) + 0.3 * f(x, y, 17, 7) + 0.2 * f(x, y, 53, 11);
      const streak = f(x, y, 40, 19) * 0.5 + 0.5 * f(x, y, 5, 23);
      const v = 128 + (m - 0.5) * 70 + (streak - 0.5) * 26;
      const i = (y * n + x) * 4;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
      img.data[i + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
  tex = c.createPattern(s as CanvasImageSource, 'repeat') as CanvasPattern;
  return tex;
}

/** Lay the paint texture over the current path (soft light, so colours keep their hue). */
export function texFill(c: Ctx, alpha = 0.35): void {
  if (alpha <= 0) return;
  c.save();
  c.globalAlpha = alpha;
  c.globalCompositeOperation = 'soft-light';
  c.fillStyle = texture(c);
  c.fill();
  c.restore();
}

// ---- spare surfaces -------------------------------------------------------------------------------
const spares = new Map<string, Surface>();

/** A full-size spare surface kept per purpose (a reflection, a mask), reused frame after frame. */
export function canvasFor(purpose: string, w: number, h: number): Surface {
  const k = purpose + '|' + w + 'x' + h;
  let s = spares.get(k);
  if (!s) {
    s = canvas(w, h);
    spares.set(k, s);
  }
  return s;
}
