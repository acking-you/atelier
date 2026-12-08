/**
 * world/rice: the side-view pieces of the field near the camera, in the current layer: a field
 * ridge (田埂) to walk or run on, and a row of rice across the view. They share the paddies'
 * palette (fields.ts), so a ridge in front matches the plain behind it.
 *
 *   F.layer(1, () => { const top = fieldRidge(F, -400, 2400, 760); });  // a ridge; top(x) is its crest
 *   riceRow(F, 1.35, {y: 900, h: 120});                     // foreground rice across the view, swaying
 */
import type {Frame} from '../frame';
import {RGB, TAU, clamp, css, fbm, hex, mix, rnd, rsym, shade} from '../core';
import {SeasonV, bySeason, env, ntone, seasonW, sv, texFill} from './common';
import {BANK, FROST, MUD, RICE_LIT} from './fields';
import {wind} from './wind';

const RICE: readonly [RGB, RGB, RGB, RGB] = [hex('#7B8F55'), hex('#5C9A3C'), hex('#D4A63C'), hex('#9C8B6C')];

export interface RiceOpts {
  y: number; // base line (layer y)
  h?: number; // blade height, layer units
  season?: SeasonV;
  seed?: number;
  density?: number; // clumps per 100 units
  x0?: number;
  x1?: number;
  lit?: number;
}

/** A row of rice across the view at parallax p (side view, foreground or the plot behind a ridge):
 *  clumps of blades that lean with the wind; seedlings in spring, drooping heads in autumn, stiff
 *  stubble in winter. */
export function riceRow(F: Frame, p: number, o: RiceOpts): void {
  F.layer(p, () => {
    const c = F.ctx;
    const s = sv(o.season ?? env(F).season);
    const [l, , r] = F.view(p, 80);
    const x0 = Math.max(l, o.x0 ?? -1e9);
    const x1 = Math.min(r, o.x1 ?? 1e9);
    const spring = seasonW(s, 'spring');
    const autumn = seasonW(s, 'autumn');
    const winter = seasonW(s, 'winter');
    const H0 = (o.h ?? 110) * (1 - 0.62 * spring - 0.8 * winter);
    const cell = 100 / (o.density ?? 9);
    const seed = o.seed ?? 0;
    const lit = o.lit ?? 0.75;
    const cols = [
      ntone(F, shade(bySeason(s, RICE), -0.08), p, 0.2),
      ntone(F, bySeason(s, RICE), p, lit * 0.8),
      ntone(F, bySeason(s, RICE_LIT), p, lit),
    ];
    const paths = [new Path2D(), new Path2D(), new Path2D()];
    const heads = new Path2D();
    const wpx = Math.max(1.2, 2.4 / F.px(p)) * (o.h ?? 110) / 110;
    for (let i = Math.floor(x0 / cell); i * cell < x1; i++) {
      const id = i * 7 + seed * 1013;
      const bx = (i + rnd(id, 1)) * cell;
      const by = o.y + rnd(id, 2) * 6;
      const sway = winter > 0.6 ? 0 : wind(F, bx) * 0.32 + 0.04 * Math.sin(F.t * 1.9 + rnd(id, 3) * TAU);
      const nb = 4 + Math.floor(rnd(id, 4) * 3);
      for (let k = 0; k < nb; k++) {
        const h = H0 * (0.65 + 0.5 * rnd(id, 10 + k));
        const spread = (k / (nb - 1) - 0.5) * 0.9 + rsym(id, 20 + k) * 0.15;
        const lean = spread + sway * (0.8 + 0.4 * rnd(id, 30 + k));
        const tx = bx + Math.sin(lean) * h;
        const ty = by - Math.cos(lean) * h * (1 - 0.25 * autumn);
        const mx = bx + Math.sin(lean * 0.5) * h * 0.45;
        const my = by - h * 0.6;
        const pa = paths[k === nb - 1 ? 2 : k % 2];
        const w = wpx * (1 - 0.3 * winter);
        pa.moveTo(bx - w, by);
        pa.quadraticCurveTo(mx - w * 0.5, my, tx, ty);
        pa.quadraticCurveTo(mx + w * 0.5, my, bx + w, by);
        pa.closePath();
        if (autumn > 0.3 && k % 2 === 0) {
          // a heavy head bowing past the tip
          const hx = tx + Math.sin(lean + 1.1) * h * 0.12;
          const hy = ty + h * 0.08;
          heads.moveTo(hx + w * 2.4, hy);
          heads.ellipse(hx, hy, w * 2.4, h * 0.09, lean + 0.9, 0, TAU);
        }
      }
    }
    for (let k = 0; k < 3; k++) {
      c.fillStyle = css(cols[k]);
      c.fill(paths[k]);
    }
    if (autumn > 0.3) {
      c.fillStyle = css(ntone(F, hex('#E6B54A'), p, lit), clamp((autumn - 0.3) * 2));
      c.fill(heads);
    }
  });
}

export interface RidgeOpts {
  h?: number; // bank height below the top, layer units
  lit?: number; // how lit the grass on top is (0..1, default 0.85)
  season?: SeasonV;
  seed?: number;
  frost?: number;
  path?: number; // 0 all grass ... 1 a worn earth track along the top
}

/** A field ridge seen from the side, in the current layer: a grassy bank whose top runs from x0 to
 *  x1 at layer y (gently uneven). Returns topY(x), the top surface for feet. */
export function fieldRidge(F: Frame, x0: number, x1: number, y: number, o: RidgeOpts = {}): (x: number) => number {
  const c = F.ctx;
  const s = sv(o.season ?? env(F).season);
  const seed = o.seed ?? 0;
  const hh = o.h ?? 70;
  const topY = (x: number) => y + (fbm(x / 520, seed + 1, 3) - 0.5) * 10;
  const [l, , r, b] = F.view(F.p, 60);
  const a = Math.max(x0, l);
  const e = Math.min(x1, r);
  if (e <= a) return topY;
  const frost = o.frost ?? 0;
  const grass = mix(bySeason(s, BANK), FROST, frost * 0.7);
  const step = Math.max(6, (e - a) / 120);
  const top: [number, number][] = [];
  for (let x = a; x <= e + step; x += step) top.push([Math.min(x, e), topY(Math.min(x, e))]);
  // the bank: grass on top, earth below
  c.beginPath();
  top.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.lineTo(e, Math.max(b, y + hh));
  c.lineTo(a, Math.max(b, y + hh));
  c.closePath();
  const g = c.createLinearGradient(0, y - 6, 0, y + hh);
  const lit = o.lit ?? 0.85;
  g.addColorStop(0, css(mix(ntone(F, shade(grass, 0.03, 1.1), F.p, lit), F.light.rim, 0.12 * (1 - F.light.front))));
  g.addColorStop(0.18, css(ntone(F, shade(grass, -0.03, 1.1), F.p, lit * 0.7)));
  g.addColorStop(1, css(ntone(F, mix(MUD, grass, 0.4), F.p, lit * 0.45)));
  c.fillStyle = g;
  c.fill();
  texFill(c, 0.3);
  const pth = o.path ?? 0.6;
  if (pth > 0) {
    c.beginPath();
    top.forEach((q, i) => (i ? c.lineTo(q[0], q[1] + 2) : c.moveTo(q[0], q[1] + 2)));
    for (let i = top.length - 1; i >= 0; i--) c.lineTo(top[i][0], top[i][1] + 9 + 3 * fbm(top[i][0] / 90, seed, 2));
    c.closePath();
    c.fillStyle = css(ntone(F, mix(hex('#B79F7C'), FROST, frost * 0.6), F.p, 0.8), pth * 0.7);
    c.fill();
  }
  // grass blades along the top edge
  const blades = new Path2D();
  for (let i = Math.floor(a / 7); i * 7 < e; i++) {
    if (rnd(i, seed + 40) < 0.35) continue;
    const x = (i + rnd(i, seed + 41)) * 7;
    const yy = topY(x) + 3 + rnd(i, seed + 42) * 5;
    const h = 6 + 16 * Math.pow(rnd(i, seed + 43), 2);
    const lean = wind(F, x) * 0.5 + rsym(i, seed + 44) * 0.25;
    blades.moveTo(x - 1.4, yy);
    blades.quadraticCurveTo(x + lean * h * 0.3, yy - h * 0.6, x + lean * h, yy - h);
    blades.lineTo(x + 1.4, yy);
  }
  c.fillStyle = css(ntone(F, shade(grass, -0.02), F.p, 0.7));
  c.fill(blades);
  return topY;
}
