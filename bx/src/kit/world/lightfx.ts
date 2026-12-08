/**
 * world/lightfx: light in the air and on the lens, in screen pixels, laid over the picture.
 *
 *   godRays(F, {a: 0.5});                          // rays fanning from the sun (sunPos) or {x, y}
 *   sunFlare(F, {a: 0.8});                         // halo, streak and ghosts along the lens axis
 *   lightLeak(F, {side: 'left', a: 0.5});          // warm film leaks drifting in from an edge
 *   const k = goldBloom(F, 1180, 640, {t0: 309, t1: 311.5});   // the ending: light takes the figure
 *   flash(F, 203.08);                              // the lens goes white for a moment
 *   cloudShadows(F, {y0: 500, y1: 1080, a: 0.25}); // shadows of clouds sliding over the land
 *
 * All draw with 'screen' (light adds, never darkens) except the shadows (multiply) and the last
 * stage of the bloom, which covers what is under it in gold-white so a small figure is truly
 * swallowed by the light. Strengths scale with F.light (a sunless night gets no rays). Each moving
 * part is a function of F.t only.
 */
import type {Frame} from '../frame';
import {H, RGB, TAU, W, clamp, css, glow, lerp, mix, rnd, smooth, vn} from '../core';
import {env} from './common';
import {sunPos} from './sky';

export interface RayOpts {
  x?: number;
  y?: number;
  a?: number;
  n?: number;
  len?: number; // how far the rays reach, px
  spread?: number; // fan angle, radians
  dir?: number; // the fan's direction, radians (default: from the source toward the frame centre)
  col?: RGB;
  seed?: number;
}

/** Soft rays fanning from a light, slowly shimmering. */
export function godRays(F: Frame, o: RayOpts = {}): void {
  const [sx, sy] = o.x !== undefined && o.y !== undefined ? [o.x, o.y] : sunPos(F);
  const L = F.light;
  const a = (o.a ?? 0.5) * clamp(L.sunA + L.glowA * 0.4) * (1 - L.night);
  if (a < 0.01) return;
  const col = o.col ?? mix(L.glow, L.sun, 0.4);
  const n = o.n ?? 11;
  const len = o.len ?? 1500;
  const spread = o.spread ?? 1.4;
  const dir = o.dir ?? Math.atan2(H * 0.62 - sy, W / 2 - sx);
  const seed = o.seed ?? 0;
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalCompositeOperation = 'screen';
    for (let i = 0; i < n; i++) {
      const ang = dir + (i / Math.max(1, n - 1) - 0.5) * spread + (rnd(i, seed + 1) - 0.5) * 0.12;
      const w = 0.025 + 0.06 * rnd(i, seed + 2);
      const sh = 0.55 + 0.45 * vn(F.t * 0.25 + i * 3.1, seed + 3);
      const al = a * sh * (0.25 + 0.75 * rnd(i, seed + 4));
      const g = c.createRadialGradient(sx, sy, 0, sx, sy, len);
      g.addColorStop(0, css(col, al * 0.55));
      g.addColorStop(0.35, css(col, al * 0.25));
      g.addColorStop(1, css(col, 0));
      c.fillStyle = g;
      c.beginPath();
      c.moveTo(sx, sy);
      c.arc(sx, sy, len, ang - w, ang + w);
      c.closePath();
      c.fill();
    }
    c.restore();
  });
}

/** A sun flare: a soft halo, a horizontal streak and ghost discs along the line through the centre. */
export function sunFlare(F: Frame, o: {x?: number; y?: number; a?: number} = {}): void {
  const [sx, sy] = o.x !== undefined && o.y !== undefined ? [o.x, o.y] : sunPos(F);
  const L = F.light;
  const a = (o.a ?? 0.7) * clamp(L.sunA) * (1 - L.night);
  if (a < 0.01) return;
  F.screen(() => {
    const c = F.ctx;
    glow(c, sx, sy, 260, L.sun, 0.35 * a, 'screen', 2);
    glow(c, sx, sy, 60, [1, 1, 1], 0.5 * a, 'screen', 1.5);
    // the streak
    c.save();
    c.globalCompositeOperation = 'screen';
    const g = c.createLinearGradient(sx - 900, 0, sx + 900, 0);
    g.addColorStop(0, css(L.glow, 0));
    g.addColorStop(0.5, css(mix(L.sun, L.glow, 0.3), 0.3 * a));
    g.addColorStop(1, css(L.glow, 0));
    c.fillStyle = g;
    c.fillRect(sx - 900, sy - 2.5, 1800, 5);
    c.restore();
    // ghosts on the axis through the centre of the frame
    const ghosts: Array<[number, number, RGB, number]> = [
      [0.55, 46, mix(L.glow, [0.6, 0.9, 1], 0.5), 0.12],
      [0.85, 20, mix(L.sun, [0.7, 1, 0.8], 0.5), 0.16],
      [1.3, 90, mix(L.glow, [1, 0.6, 0.8], 0.5), 0.07],
      [1.65, 34, mix(L.sun, [0.6, 0.8, 1], 0.5), 0.12],
    ];
    for (const [k, r, col, al] of ghosts) {
      const gx = lerp(sx, W - sx, k * 0.6);
      const gy = lerp(sy, H - sy, k * 0.6);
      glow(c, gx, gy, r, col, al * a * 2, 'screen', 0.6);
    }
  });
}

/** Warm light leaking in from an edge of the frame, drifting slowly. */
export function lightLeak(F: Frame, o: {side?: 'left' | 'right' | 'top'; a?: number; col?: RGB; col2?: RGB; seed?: number}
  = {}): void {
  const a = o.a ?? 0.45;
  if (a < 0.01) return;
  const col = o.col ?? [1, 0.55, 0.25];
  const col2 = o.col2 ?? [1, 0.82, 0.45];
  const seed = o.seed ?? 0;
  F.screen(() => {
    const c = F.ctx;
    for (let i = 0; i < 3; i++) {
      const drift = vn(F.t * 0.15 + i * 4, seed + i);
      const along = lerp(0.15, 0.85, vn(F.t * 0.08 + i * 7, seed + 9 + i));
      let x: number;
      let y: number;
      if (o.side === 'right') [x, y] = [W + 60 - drift * 160, along * H];
      else if (o.side === 'top') [x, y] = [along * W, -60 + drift * 160];
      else [x, y] = [-60 + drift * 160, along * H];
      glow(c, x, y, 500 + 300 * rnd(i, seed + 3), i % 2 ? col2 : col, a * (0.45 + 0.3 * drift), 'screen', 1.6);
    }
  });
}

/** The ending's gold bloom at screen (x, y): from t0 a glow swells, rays turn, and by t1 a disc of
 *  gold-white covers a region of radius `r` (a small figure is gone into the light); it eases back
 *  to a soft glow over `hold` seconds. Returns the bloom's strength 0..1. */
export function goldBloom(F: Frame, x: number, y: number, o: {t0: number; t1: number; r?: number; hold?: number;
  col?: RGB} = {t0: 0, t1: 1}): number {
  const u = smooth(clamp((F.t - o.t0) / Math.max(0.01, o.t1 - o.t0)));
  const back = o.hold !== undefined ? 1 - smooth(clamp((F.t - o.t1) / o.hold)) * 0.6 : 1;
  const k = u * back;
  if (k <= 0.001) return 0;
  const col = o.col ?? mix(F.light.sun, [1, 0.86, 0.5], 0.5);
  const R = o.r ?? 140;
  F.screen(() => {
    const c = F.ctx;
    glow(c, x, y, lerp(200, 1400, k), col, 0.7 * k, 'screen', 1.6);
    glow(c, x, y, lerp(60, 520, k), mix(col, [1, 1, 1], 0.4), 0.8 * k, 'screen', 1.4);
    godRays(F, {x, y, a: 0.6 * k, n: 14, spread: TAU, len: lerp(400, 1800, k), dir: F.t * 0.05, col});
    // the core covers: gold-white over the figure, soft at its edge
    const r = R * (0.25 + 0.75 * k);
    const g = c.createRadialGradient(x, y, 0, x, y, r * 1.6);
    g.addColorStop(0, css(mix(col, [1, 1, 1], 0.6), Math.min(1, k * 1.25)));
    g.addColorStop(0.55, css(mix(col, [1, 1, 1], 0.4), Math.min(1, k * 1.1)));
    g.addColorStop(1, css(col, 0));
    c.fillStyle = g;
    c.beginPath();
    c.arc(x, y, r * 1.6, 0, TAU);
    c.fill();
  });
  return k;
}

/** A lens-white flash at time t: up in a frame or two, down over `dur`. Returns its amount. */
export function flash(F: Frame, t: number, o: {dur?: number; a?: number; col?: RGB} = {}): number {
  const age = F.t - t;
  const dur = o.dur ?? 0.5;
  if (age < -0.05 || age > dur) return 0;
  const k = (age < 0 ? 1 + age / 0.05 : Math.pow(1 - age / dur, 2)) * (o.a ?? 1);
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalCompositeOperation = 'screen';
    c.fillStyle = css(o.col ?? [1, 0.98, 0.94], clamp(k));
    c.fillRect(0, 0, W, H);
    c.restore();
  });
  return k;
}

/** Shadows of unseen clouds sliding over the land in the wind (multiplied, soft); screen rows y0..y1. */
export function cloudShadows(F: Frame, o: {y0: number; y1: number; a?: number; scale?: number; seed?: number}): void {
  const E = env(F);
  const L = F.light;
  const a = (o.a ?? 0.35) * clamp(L.sunA) * (1 - L.night);
  if (a < 0.01) return;
  const sc = o.scale ?? 1;
  const seed = o.seed ?? 0;
  const col = mix(L.shade, [1, 1, 1], 0.2);
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.beginPath();
    c.rect(0, o.y0, W, o.y1 - o.y0);
    c.clip();
    c.globalCompositeOperation = 'multiply';
    const cell = 700 * sc;
    const off = F.t * E.wind * E.windDir * 60 * sc;
    for (let i = Math.floor(-off / cell) - 2; i * cell + off < W + cell * 2; i++) {
      if (rnd(i, seed + 1) < 0.35) continue;
      const x = (i + rnd(i, seed + 2)) * cell + off;
      const y = lerp(o.y0, o.y1, rnd(i, seed + 3));
      const rx = cell * (0.45 + 0.4 * rnd(i, seed + 4));
      const ry = rx * (0.22 + 0.1 * rnd(i, seed + 5));
      const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, css(col, a));
      g.addColorStop(0.6, css(col, a * 0.7));
      g.addColorStop(1, css(col, 0));
      c.save();
      c.translate(x, y);
      c.scale(rx, ry);
      c.fillStyle = g;
      c.beginPath();
      c.arc(0, 0, 1, 0, TAU);
      c.fill();
      c.restore();
    }
    c.restore();
  });
}
