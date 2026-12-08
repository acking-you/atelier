/**
 * sets/village: the village of part 1. White-walled two-storey houses with grey tile roofs (or a
 * flat roof with a solar water heater), the courtyard gate with red doors, red door strips (plain
 * bands, never characters) and red lanterns, the village entrance's stone seat, utility poles with
 * sagging wires along the road, a bus stop sign without words, firecracker paper on the ground.
 *
 * Units: metres times `m` (world units per metre of the layer, 100 at parallax 1). x is a house's
 * left edge (a gate's or a sign's centre), yG the ground line. The static part of a house is one
 * cached picture per light; its end wall (shown on the side the camera sees it from, widening as
 * it moves away from the frame's centre), lanterns and anything seen through a window are live.
 *
 *   F.layer(0.55, () => villageHouse(F, 300, 760, {m: 55, seed: 2}));
 *   F.layer(1, () => {
 *     const h = villageHouse(F, 100, 860, {seed: 3, newYear: 1, lit: (i, j) => (j === 1 ? 1 : 0),
 *       inside: (r, i, j) => family(F, r)});            // h.door, h.windows[j][i], h.balcony
 *     const g = courtyardGate(F, 1450, 860, {newYear: 1});    // g.door, g.lanterns, g.step
 *     roadPoles(F, -600, 2600, 1000, {seed: 2});
 *     busStop(F, 1800, 1000); stoneSeat(F, 1200, 1000);
 *   });
 *
 * `newYear` 0..1 dresses doors and lights the lanterns (they glow at night, sway with t).
 */
import type {Frame} from '../frame';
import {CX, Pt, RGB, TAU, blob, clamp, css, lerp, mix, rnd, shade, smoothPoly} from '../core';
import {
  C, Ctx, M, Rect, ao, cached, catenary, emit, face, faceW, glowAt, grad, hkey, lkey, look, polyline, rimCol, rimK,
  rr, rrect, shadow, sideFace, surf,
} from './paint';
import {doorway, facade, marks, pole, railing, road, wall, wires} from './build';
import {Grid, drawFrameBars, gridBloom, gridRect, winPal} from './windows';

const WHITE = C('#F2EDE2');
const TILE = C('#6C727C');
const TILE_D = C('#4A4F57');
const PLINTH = C('#A9A398');
const RED = C('#C83A2C');

// ---- roofs ---------------------------------------------------------------------------------------------
/** A grey tile roof's front slope over the eave span x0..x1 (eave line yE, rising `rise`): ribs of
 *  cover tiles that wave a little, round tile ends along the eave, a ridge with upturned ends. */
export function tileRoof(F: Frame, c: Ctx, x0: number, x1: number, yE: number, rise: number, m: number,
  seed = 0): void {
  const k = look(F);
  const w = x1 - x0;
  const wt = faceW(F, 'top');
  // a slope faces the sky: it takes more of the sky's light than a wall does
  const lit = mix(surf(F, TILE, wt), F.light.upper, 0.16 * (1 - F.fogw()));
  const dk = mix(surf(F, TILE_D, wt * 0.5), F.light.upper, 0.08);
  const yR = yE - rise;
  const edge = (u: number) => yE + Math.sin(u * Math.PI) * 0.05 * m - (u < 0.06 ? (0.06 - u) * 2.2 * m : 0) -
    (u > 0.94 ? (u - 0.94) * 2.2 * m : 0);
  // the slope
  c.beginPath();
  c.moveTo(x0, edge(0));
  for (let i = 1; i <= 20; i++) c.lineTo(x0 + (w * i) / 20, edge(i / 20));
  c.lineTo(x1 - 0.18 * m, yR);
  c.lineTo(x0 + 0.18 * m, yR);
  c.closePath();
  c.fillStyle = grad(c, 0, yR, 0, yE, [[0, css(shade(lit, 0.05))], [0.7, css(lit)], [1, css(shade(lit, -0.04))]]);
  c.fill();
  c.save();
  c.clip();
  // ribs: a channel (dark) and a cover row (lit on the key's side) per pitch, gently bowed
  const pitch = 0.22 * m;
  const n = Math.max(4, Math.round(w / pitch));
  const pw = w / n;
  const detail = pw * Math.abs(c.getTransform().a) > 2.5;
  for (let i = 0; i < n; i++) {
    const xb = x0 + (i + 0.5) * pw + (rnd(i, seed) - 0.5) * pw * 0.18;
    const xt = lerp(xb, x0 + w / 2, 0.035) + (rnd(i, seed + 1) - 0.5) * pw * 0.1;
    const bow = (rnd(i, seed + 2) - 0.5) * pw * 0.35;
    const cw = pw * 0.42;
    c.beginPath();
    c.moveTo(xt - cw / 2, yR);
    c.quadraticCurveTo((xt + xb) / 2 + bow - cw / 2, (yR + yE) / 2, xb - cw / 2, yE + 0.1 * m);
    c.lineTo(xb + cw / 2, yE + 0.1 * m);
    c.quadraticCurveTo((xt + xb) / 2 + bow + cw / 2, (yR + yE) / 2, xt + cw / 2, yR);
    c.closePath();
    c.fillStyle = css(dk, 0.55);
    c.fill();
    if (!detail) continue;
    const hx = k.side > 0 ? cw * 0.22 : -cw * 0.22;
    c.beginPath();
    c.moveTo(xt + hx - cw * 0.12, yR);
    c.quadraticCurveTo((xt + xb) / 2 + bow + hx - cw * 0.12, (yR + yE) / 2, xb + hx - cw * 0.12, yE);
    c.lineTo(xb + hx + cw * 0.12, yE);
    c.quadraticCurveTo((xt + xb) / 2 + bow + hx + cw * 0.12, (yR + yE) / 2, xt + hx + cw * 0.12, yR);
    c.closePath();
    c.fillStyle = css(surf(F, shade(TILE, 0.12), wt), 0.5);
    c.fill();
  }
  // courses (the tile overlaps) as faint wavy lines, a few odd tiles, lichen
  c.strokeStyle = css(shade(lit, -0.1), 0.3);
  c.lineWidth = 0.018 * m;
  for (let r = 1; r < 5; r++) {
    const yy = lerp(yR, yE, r / 5);
    c.beginPath();
    for (let i = 0; i <= 12; i++) {
      const xx = x0 + (w * i) / 12;
      const yw = yy + Math.sin(i * 1.7 + r * 2.1 + seed) * 0.02 * m;
      if (i) c.lineTo(xx, yw);
      else c.moveTo(xx, yw);
    }
    c.stroke();
  }
  for (let i = 0; i < Math.round(w / (2.5 * m)) + 2; i++) {
    const tx = x0 + w * rnd(i, seed + 3);
    const ty = lerp(yR, yE, 0.15 + 0.7 * rnd(i, seed + 4));
    c.fillStyle = css(rnd(i, seed + 5) < 0.5 ? shade(lit, -0.09) : shade(lit, 0.07), 0.7);
    c.beginPath();
    rr(c, tx, ty, pw * 0.9, rise * 0.13, pw * 0.2);
    c.fill();
  }
  const lich = surf(F, C('#8A9270'), wt);
  for (let i = 0; i < 3; i++) {
    const lx = x0 + w * rnd(i, seed + 6);
    const g = c.createRadialGradient(lx, yE - rise * 0.25, 0, lx, yE - rise * 0.25, 0.9 * m);
    g.addColorStop(0, css(lich, 0.25));
    g.addColorStop(1, css(lich, 0));
    c.fillStyle = g;
    c.fillRect(lx - m, yE - rise * 0.6, 2 * m, rise * 0.7);
  }
  c.restore();
  // tile ends along the eave: round discs over little drip lips
  if (detail) {
    const endC = surf(F, TILE_D, faceW(F, 'front'));
    const endL = surf(F, TILE, faceW(F, 'top'));
    for (let i = 0; i < n; i++) {
      const xb = x0 + (i + 0.5) * pw + (rnd(i, seed) - 0.5) * pw * 0.18;
      const yb = edge((xb - x0) / w);
      c.fillStyle = css(endC);
      c.beginPath();
      c.moveTo(xb + pw * 0.5, yb);
      c.lineTo(xb, yb + 0.12 * m);
      c.lineTo(xb - pw * 0.04, yb);
      c.fill();
      c.beginPath();
      c.arc(xb - pw * 0.25, yb + 0.02 * m, pw * 0.24, 0, TAU);
      c.fill();
      c.fillStyle = css(endL, 0.8);
      c.beginPath();
      c.arc(xb - pw * 0.25, yb - 0.005 * m, pw * 0.16, Math.PI, TAU);
      c.fill();
    }
  }
  // the ridge, its ends curling up
  const rh = 0.24 * m;
  c.beginPath();
  c.moveTo(x0 - 0.05 * m, yR - rh * 1.6);
  c.quadraticCurveTo(x0 + 0.25 * m, yR - rh * 0.1, x0 + 0.75 * m, yR - rh * 0.15);
  c.lineTo(x1 - 0.75 * m, yR - rh * 0.15);
  c.quadraticCurveTo(x1 - 0.25 * m, yR - rh * 0.1, x1 + 0.05 * m, yR - rh * 1.6);
  c.lineTo(x1 - 0.1 * m, yR - rh * 1.75);
  c.quadraticCurveTo(x1 - 0.4 * m, yR - rh * 1.05, x1 - 0.8 * m, yR - rh * 1.1);
  c.lineTo(x0 + 0.8 * m, yR - rh * 1.1);
  c.quadraticCurveTo(x0 + 0.4 * m, yR - rh * 1.05, x0 + 0.1 * m, yR - rh * 1.75);
  c.closePath();
  c.fillStyle = grad(c, 0, yR - rh * 1.2, 0, yR, [[0, css(surf(F, shade(TILE, 0.1), wt))],
    [1, css(surf(F, TILE_D, wt * 0.7))]]);
  c.fill();
  const rk = rimK(F);
  if (rk > 0.02) {
    // the low sun catches the ridge and the top of the slope
    const rc = rimCol(F);
    c.strokeStyle = css(rc, 0.7 * rk);
    c.lineWidth = 0.05 * m;
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(x0 + 0.1 * m, yR - rh * 1.75);
    c.quadraticCurveTo(x0 + 0.4 * m, yR - rh * 1.05, x0 + 0.8 * m, yR - rh * 1.1);
    c.lineTo(x1 - 0.8 * m, yR - rh * 1.1);
    c.quadraticCurveTo(x1 - 0.4 * m, yR - rh * 1.05, x1 - 0.1 * m, yR - rh * 1.75);
    c.stroke();
    c.fillStyle = grad(c, 0, yR, 0, yR + rise * 0.35, [[0, css(rc, 0.3 * rk)], [1, css(rc, 0)]]);
    c.fillRect(x0 + 0.2 * m, yR, w - 0.4 * m, rise * 0.35);
  }
  // the soffit: a dark lip under the eave
  c.fillStyle = css(shade(look(F).amb, -0.35), 0.45);
  c.fillRect(x0 + 0.3 * m, yE + 0.08 * m, w - 0.6 * m, 0.07 * m);
}

/** A solar water heater on a flat roof (a tank over a fan of glass tubes): yB the roof line. */
function solarHeater(F: Frame, c: Ctx, x: number, yB: number, m: number, seed: number): void {
  const w = (1.8 + 0.6 * rnd(seed, 1)) * m;
  const tube = surf(F, C('#3E4C5E'), faceW(F, 'top'));
  const tubeL = mix(tube, F.light.upper, 0.35);
  const n = Math.round(w / (0.1 * m));
  for (let i = 0; i < n; i++) {
    const tx = x + (i + 0.5) * (w / n);
    c.fillStyle = grad(c, 0, yB - 1.05 * m, 0, yB - 0.1 * m, [[0, css(tubeL)], [1, css(tube)]]);
    c.fillRect(tx - 0.035 * m, yB - 1.0 * m, 0.07 * m, 0.92 * m);
  }
  c.fillStyle = css(surf(F, C('#D9DCDF'), faceW(F, 'front')));
  c.beginPath();
  rr(c, x - 0.1 * m, yB - 1.3 * m, w + 0.2 * m, 0.34 * m, 0.17 * m);
  c.fill();
  c.fillStyle = css(surf(F, C('#E9ECEE'), faceW(F, 'top')));
  c.fillRect(x, yB - 1.3 * m, w, 0.08 * m);
  c.strokeStyle = css(surf(F, C('#8A9096'), 0.4));
  c.lineWidth = 0.04 * m;
  c.beginPath();
  c.moveTo(x + 0.1 * m, yB);
  c.lineTo(x + 0.25 * m, yB - 1.0 * m);
  c.moveTo(x + w - 0.1 * m, yB);
  c.lineTo(x + w - 0.25 * m, yB - 1.0 * m);
  c.stroke();
}

// ---- festival dressing --------------------------------------------------------------------------------
/** Door strips on a doorway: two side bands, a lintel band and a diamond on each leaf, all plain red
 *  with gold dots (never characters). `open` (0..1) swings the leaves in: each diamond narrows
 *  toward its leaf's hinge and is gone when the door stands open. */
export function doorStrips(F: Frame, c: Ctx, d: Rect, m: number, k = 1, open = 0): void {
  if (k <= 0.01) return;
  const wf = faceW(F, 'front');
  const red = surf(F, RED, Math.min(1, wf + 0.1));
  const gold = css(surf(F, C('#EAC35C'), Math.min(1, wf + 0.2)), k * 0.85);
  const sw = 0.24 * m;
  const band = (x: number, y: number, w: number, h: number, rot: number) => {
    c.save();
    c.translate(x + w / 2, y);
    c.rotate(rot);
    c.fillStyle = css(red, k);
    c.beginPath();
    rr(c, -w / 2, 0, w, h, 0.01 * m);
    c.fill();
    c.fillStyle = css(shade(red, -0.08), 0.5 * k);
    c.fillRect(-w / 2, h * 0.92, w, h * 0.08);
    c.restore();
  };
  band(d.x - sw - 0.1 * m, d.y + 0.08 * m, sw, d.h * 0.86, 0.006);
  band(d.x + d.w + 0.1 * m, d.y + 0.08 * m, sw, d.h * 0.86, -0.008);
  band(d.x + 0.05 * m, d.y - 0.45 * m, d.w - 0.1 * m, 0.3 * m, 0.003);
  c.fillStyle = gold;
  for (let i = 0; i < 6; i++) {
    for (const sx of [d.x - sw / 2 - 0.1 * m, d.x + d.w + 0.1 * m + sw / 2]) {
      c.beginPath();
      c.arc(sx, d.y + 0.3 * m + i * d.h * 0.13, 0.024 * m, 0, TAU);
      c.fill();
    }
  }
  const sq = Math.cos(clamp(open) * Math.PI / 2);
  if (sq < 0.05) return;
  for (const [lx0, hinge] of [[d.x + d.w * 0.27, d.x], [d.x + d.w * 0.73, d.x + d.w]]) {
    const lx = hinge + (lx0 - hinge) * sq;
    c.save();
    c.translate(lx, d.y + d.h * 0.34);
    c.scale(sq, 1);
    c.rotate(Math.PI / 4 + (rnd(lx0, 3) - 0.5) * 0.05);
    c.fillStyle = css(red, k);
    c.fillRect(-0.13 * m, -0.13 * m, 0.26 * m, 0.26 * m);
    c.strokeStyle = gold;
    c.lineWidth = 0.018 * m;
    c.strokeRect(-0.095 * m, -0.095 * m, 0.19 * m, 0.19 * m);
    c.restore();
  }
}

/** A red lantern on a cord from (x, y): a moving prop (coloured line art, one cel tone), sways with
 *  t, glows at night and lights the wall and ground around it. Returns its centre. */
export function lantern(F: Frame, x: number, y: number, m: number, lit: number, seed = 0): Pt {
  const c = F.ctx;
  const a = Math.sin(F.t * 1.1 + seed * 1.7) * 0.05 + Math.sin(F.t * 0.43 + seed) * 0.03;
  const cord = 0.32 * m;
  const cx = x + Math.sin(a) * cord;
  const cy = y + Math.cos(a) * cord;
  const k = look(F);
  const on = k.night * clamp(lit);
  const lw = Math.max(0.022 * m, 1.1 / F.px());
  c.strokeStyle = css(surf(F, C('#3A2A22'), 0.3));
  c.lineWidth = lw * 0.7;
  c.beginPath();
  c.moveTo(x, y);
  c.lineTo(cx, cy);
  c.stroke();
  const rx = 0.27 * m;
  const ry = 0.23 * m;
  const ly = cy + ry + 0.04 * m;
  if (on > 0.01) {
    // red light on the wall behind and a warm pool on the ground below
    glowAt(c, cx, ly, 3.4 * m, emit(F, C('#FF6A3C')), 0.3 * on);
    glowAt(c, cx, ly + 0.4 * m, 1.6 * m, emit(F, C('#FF7448')), 0.28 * on);
    glowAt(c, cx, y + 3.3 * m, 2.8 * m, emit(F, C('#FF8A58')), 0.3 * on, 0.3);
  }
  const red = mix(face(F, RED, 'front'), emit(F, C('#FF6040')), on * 0.9);
  const ink = F.ink(red, on > 0.5 ? 0.4 : 0.55);
  c.save();
  c.translate(cx, ly);
  c.rotate(a);
  const gold = mix(face(F, C('#D9A93C'), 'front'), emit(F, C('#FFC060')), on * 0.6);
  c.fillStyle = css(gold);
  c.beginPath();
  rr(c, -rx * 0.42, -ry - 0.07 * m, rx * 0.84, 0.08 * m, 0.02 * m);
  rr(c, -rx * 0.42, ry - 0.01 * m, rx * 0.84, 0.08 * m, 0.02 * m);
  c.fill();
  c.beginPath();
  c.ellipse(0, 0, rx, ry, 0, 0, TAU);
  c.fillStyle = css(red);
  c.fill();
  // one cel tone on the side away from the key (by day), a hot core at night
  c.save();
  c.clip();
  if (on < 0.5) {
    c.fillStyle = css(shade(red, -0.14), 0.55 * (1 - on * 2));
    c.beginPath();
    c.ellipse(-k.side * rx * 0.55, ry * 0.1, rx * 0.7, ry * 1.1, 0, 0, TAU);
    c.fill();
  } else {
    glowAt(c, 0, 0, rx * 1.1, emit(F, C('#FFD080')), 0.6 * on);
  }
  c.strokeStyle = css(shade(red, -0.1), 0.55);
  c.lineWidth = lw * 0.5;
  for (const u of [-0.5, 0, 0.5]) {
    c.beginPath();
    c.ellipse(0, 0, Math.max(0.001, rx * Math.abs(u)), ry, 0, -Math.PI / 2, Math.PI / 2, u < 0);
    c.stroke();
  }
  c.restore();
  c.beginPath();
  c.ellipse(0, 0, rx, ry, 0, 0, TAU);
  c.strokeStyle = css(ink);
  c.lineWidth = lw;
  c.stroke();
  c.fillStyle = css(gold);
  c.beginPath();
  c.moveTo(-0.035 * m, ry + 0.06 * m);
  c.lineTo(0.035 * m, ry + 0.06 * m);
  c.lineTo(0.05 * m, ry + 0.38 * m);
  c.lineTo(-0.05 * m, ry + 0.38 * m);
  c.fill();
  c.restore();
  if (on > 0.01) glowAt(c, cx, ly, 0.75 * m, emit(F, C('#FF5A30')), 0.55 * on);
  return [cx, ly];
}

/** Red paper from burst firecrackers scattered on the ground between x0 and x1 (the morning after). */
export function firecrackerPaper(F: Frame, c: Ctx, x0: number, x1: number, yG: number, depth: number,
  o: {m?: number; seed?: number; density?: number} = {}): void {
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const n = Math.round(((x1 - x0) / m) * 9 * (o.density ?? 1));
  const red = surf(F, RED, faceW(F, 'top'));
  for (let i = 0; i < n; i++) {
    const u = rnd(i, sd);
    const cluster = Math.floor(rnd(i, sd + 1) * 5);
    const cx = x0 + (x1 - x0) * (0.1 + 0.8 * rnd(cluster, sd + 2));
    const px = lerp(x0 + (x1 - x0) * u, cx + (rnd(i, sd + 3) - 0.5) * 2 * m, 0.65);
    const py = yG + depth * Math.pow(rnd(i, sd + 4), 1.4);
    const s = (0.03 + 0.05 * rnd(i, sd + 5)) * m * (0.6 + 0.8 * (py - yG) / depth);
    c.fillStyle = css(shade(red, (rnd(i, sd + 6) - 0.5) * 0.16), 0.9);
    c.save();
    c.translate(px, py);
    c.rotate(rnd(i, sd + 7) * TAU);
    c.fillRect(-s, -s * 0.35, s * 2, s * 0.7);
    c.restore();
  }
}

// ---- the house -------------------------------------------------------------------------------------------
export interface HouseOpts {
  m?: number; seed?: number; floors?: 1 | 2 | 3; bays?: number;
  roof?: 'tile' | 'flat';
  newYear?: number;
  /** Night lighting of window (bay i, floor j from the top), or the lit fraction. */
  lit?: number | ((i: number, j: number) => number);
  /** Paint someone seen through a window (its rect, clipped): the family at the table. */
  inside?: (r: Rect, i: number, j: number) => void;
  door?: number; // the main door open 0..1
  doorLit?: number;
  balcony?: boolean;
  base?: RGB;
  wear?: number;
  depth?: number; // metres from front to back (the end wall's width at the frame's edge)
}

export interface HouseAnchors {
  rect: Rect; door: Rect; foot: Pt; windows: Rect[][]; balcony: [Pt, Pt] | null; lanterns: Pt[]; roofY: number;
}

/** The numbers a house is drawn with: its bays and sizes, the door's place and the window grid. */
function houseGeom(x: number, yG: number, o: HouseOpts) {
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const floors = o.floors ?? 2;
  const bays = o.bays ?? 3 + Math.floor(rnd(sd, 1) * 2);
  const bw = (3.0 + 0.4 * rnd(sd, 2)) * m;
  const fh = 3.15 * m;
  const H = floors * fh + 0.45 * m;
  const y = yG - H;
  const doorBay = Math.floor((bays - 1) / 2);
  const balc = floors >= 2 && (o.balcony ?? true);
  const grid: Grid = {
    x: x + bw * 0.25, y: y + 0.45 * m + 0.95 * m, cols: bays, rows: floors, w: bw * 0.5, h: 1.55 * m, gx: bw, gy: fh,
    kind: 'home', seed: sd, jitter: 0.3, frac: {lit: typeof o.lit === 'number' ? o.lit : 0.6},
    skip: (i, j) => (j === floors - 1 && i === doorBay) || (balc && j === floors - 2 && i === doorBay),
    state: typeof o.lit === 'function' ? (i, j, s) => {
      s.lit = (o.lit as (i: number, j: number) => number)(i, j);
    } : undefined,
  };
  const d = {x: x + doorBay * bw + bw * 0.2, w: bw * 0.6, h: 2.45 * m};
  return {m, sd, floors, bays, bw, W: bays * bw, fh, H, y, doorBay, balc, grid, d};
}

/** Where a house's door and windows fall, without drawing it (to frame a shot on one window). */
export function houseLayout(x: number, yG: number, o: HouseOpts = {}): {rect: Rect; door: Rect;
  window: (i: number, j: number) => Rect} {
  const g = houseGeom(x, yG, o);
  return {rect: {x, y: g.y, w: g.W, h: g.H}, door: {x: g.d.x, y: yG - 0.12 * g.m - g.d.h, w: g.d.w, h: g.d.h},
    window: (i, j) => gridRect(g.grid, i, j)};
}

/** A white village house in front elevation (see the header). */
export function villageHouse(F: Frame, x: number, yG: number, o: HouseOpts = {}): HouseAnchors {
  const c = F.ctx;
  const {m, sd, floors, bays, bw, W, fh, H, y, doorBay, balc, grid, d} = houseGeom(x, yG, o);
  const ny = o.newYear ?? 0;
  const roof = o.roof ?? (rnd(sd, 6) < 0.6 ? 'tile' : 'flat');
  const base = o.base ?? mix(WHITE, C(['#F2EDE2', '#EDE6D8', '#F0EFEA', '#E9E2D2'][Math.floor(rnd(sd, 7) * 4)]), 1);
  const k = look(F);
  const litKey = typeof o.lit === 'function'
    ? Array.from({length: bays * floors}, (_, n) => (o.lit as (i: number, j: number) => number)(n % bays, Math.floor(n / bays)).toFixed(2)).join('')
    : String(o.lit ?? '');
  const roofRise = 1.35 * m;
  const top = roof === 'tile' ? y - roofRise - 0.5 * m : y - 1.5 * m;
  const key = hkey('vh', sd, bays, floors, roof, balc, ny, litKey, o.door ?? 0, o.doorLit ?? 0, o.wear ?? 1, m,
    css(base), lkey(F));
  cached(F, key, x - 0.6 * m, top, W + 1.2 * m, yG - top + 0.05 * m, (cc) => {
    const rects = facade(F, cc, {
      x, y, w: W, h: H, base, m, seed: sd, wear: o.wear ?? 1, plinth: 0.5 * m, plinthCol: PLINTH, moss: 0.6,
      cracks: 1 + Math.floor(rnd(sd, 8) * 2), eave: roof === 'tile' ? 0.55 * m : 0.2 * m, corners: 1,
      bands: floors > 1 ? Array.from({length: floors - 1}, (_, f) => ({y: yG - (f + 1) * fh - 0.08 * m, h: 0.2 * m,
        depth: 0.1 * m})) : [], grids: [grid],
    });
    void rects;
    if (balc) {
      const bx = x + doorBay * bw + 0.1 * m;
      const bww = bw - 0.2 * m;
      const fy = yG - (floors - 1) * fh - 0.1 * m;
      // the balcony door behind the rail
      const dr = doorway(F, cc, bx + bww * 0.22, fy, bww * 0.56, 2.3 * m, C('#C9D2D6'), {kind: 'glass', m, step: false,
        frame: base});
      void dr;
      // the slab, its shadow on the wall below, the rail and its shadow on the door and wall
      const wf = faceW(F, 'front');
      shadow(F, cc, wf, null, (p) => p.rect(bx - 0.1 * m, fy + 0.18 * m, bww + 0.2 * m, k.sdy * 1.1 * m), 0.12 * m);
      cc.fillStyle = css(face(F, shade(base, -0.02), 'front'));
      cc.beginPath();
      rr(cc, bx - 0.2 * m, fy - 0.02 * m, bww + 0.4 * m, 0.22 * m, 0.03 * m);
      cc.fill();
      cc.fillStyle = css(face(F, base, 'top'));
      cc.fillRect(bx - 0.2 * m, fy - 0.02 * m, bww + 0.4 * m, 0.05 * m);
      railing(F, cc, bx - 0.15 * m, bx + bww + 0.15 * m, fy - 1.05 * m, 1.05 * m, C('#8E949A'), {bars: 7, gap: bww / 2,
        m, onto: {r: {x: bx - 0.2 * m, y: fy - 2.6 * m, w: bww + 0.4 * m, h: 2.6 * m}, depth: 0.9 * m}});
    }
    const dd = doorway(F, cc, d.x, yG - 0.12 * m, d.w, d.h, C(['#8A5236', '#A8382C', '#6E5A48'][sd % 3]),
      {kind: rnd(sd, 9) < 0.5 ? 'wood2' : 'red2', m, canopy: rnd(sd, 10) < 0.7, open: o.door ?? 0, lit: o.doorLit ?? 0.6});
    doorStrips(F, cc, dd, m, ny, o.door ?? 0);
    if (roof === 'tile') tileRoof(F, cc, x - 0.5 * m, x + W + 0.5 * m, y + 0.12 * m, roofRise, m, sd);
    else {
      const pc = shade(base, -0.02);
      cc.fillStyle = css(face(F, pc, 'front'));
      cc.beginPath();
      rr(cc, x - 0.12 * m, y - 0.5 * m, W + 0.24 * m, 0.62 * m, 0.04 * m);
      cc.fill();
      cc.fillStyle = css(face(F, pc, 'top'));
      cc.fillRect(x - 0.12 * m, y - 0.5 * m, W + 0.24 * m, 0.07 * m);
      shadow(F, cc, faceW(F, 'front'), {x, y: y + 0.12 * m, w: W, h: H}, (p) => p.rect(x - m, y, W + 2 * m,
        0.12 * m + k.sdy * 0.12 * m), 0.04 * m);
      if (rnd(sd, 11) < 0.8) solarHeater(F, cc, x + W * (0.55 + 0.2 * rnd(sd, 12)), y - 0.5 * m, m, sd);
    }
  });
  // the end wall on the side the camera sees, as wide as the house is far from the frame's centre
  const sx = F.lcam().toScreen(x + W / 2, yG)[0];
  const u = clamp((sx - CX) / CX, -1, 1);
  const depth = (o.depth ?? 8) * m * 0.5 * Math.abs(u);
  if (depth > 0.5 / F.px()) endWall(F, c, u < 0 ? x + W : x, yG, H, depth, u < 0 ? 1 : -1, base, roof, roofRise, m, sd);
  gridBloom(F, grid, winPal(F, 'home', 'front', m), 0.8);
  // live: who is in the windows, the lanterns
  const wins: Rect[][] = [];
  const P = winPal(F, 'home', 'front', m);
  for (let j = 0; j < floors; j++) {
    const row: Rect[] = [];
    for (let i = 0; i < bays; i++) {
      const r = gridRect(grid, i, j);
      row.push(r);
      if (o.inside && !grid.skip!(i, j)) {
        c.save();
        c.beginPath();
        c.rect(r.x, r.y, r.w, r.h);
        c.clip();
        o.inside(r, i, j);
        drawFrameBars(c, r, 'home', P, sd * 977 + i * 131 + j * 71);
        c.restore();
      }
    }
    wins.push(row);
  }
  const door = {x: d.x, y: yG - 0.12 * m - d.h, w: d.w, h: d.h};
  const lanterns: Pt[] = [];
  if (ny > 0.01) for (const lx of [door.x - 0.55 * m, door.x + door.w + 0.55 * m]) {
    lanterns.push(lantern(F, lx, door.y - 0.75 * m, m, ny, sd * 7 + lx));
  }
  const fy = yG - (floors - 1) * fh - 0.1 * m;
  return {rect: {x, y, w: W, h: H}, door, foot: [door.x + door.w / 2, yG - 0.12 * m], windows: wins,
    balcony: balc ? [[x + doorBay * bw + 0.1 * m, fy], [x + doorBay * bw + bw - 0.1 * m, fy]] : null, lanterns,
    roofY: y};
}

/** The end wall of a house seen at an angle: a wall strip of width `depth` on side s (+1 right of
 *  xEdge, -1 left), with the roof's verge over it (live: its width follows the camera). */
function endWall(F: Frame, c: Ctx, xEdge: number, yG: number, H: number, depth: number, s: 1 | -1, base: RGB,
  roof: 'tile' | 'flat', rise: number, m: number, seed: number): void {
  const f = sideFace(F, s);
  const y = yG - H;
  const X = (u: number) => xEdge + s * depth * u;
  // the far corner sits a little lower at the top and higher at the foot (it is further away)
  const sq = depth * 0.06;
  const Y = (u: number, yy: number) => yy + (yy < yG - H / 2 ? 1 : -1) * sq * u;
  const yE = y + 0.12 * m;
  const ridge = yE - rise * 0.92;
  const mid = face(F, base, f);
  c.beginPath();
  c.moveTo(X(0), yG);
  c.lineTo(X(0), y);
  if (roof === 'tile') c.lineTo(X(0.5), Y(0.5, ridge));
  c.lineTo(X(1), Y(1, y));
  c.lineTo(X(1), Y(1, yG));
  c.closePath();
  c.fillStyle = grad(c, 0, ridge, 0, yG, [[0, css(shade(mix(mid, F.light.upper, 0.06), 0.03))], [0.5, css(mid)],
    [1, css(shade(mid, -0.06))]]);
  c.fill();
  c.save();
  c.clip();
  const x0 = Math.min(X(0), X(1));
  c.fillStyle = css(face(F, PLINTH, f));
  c.beginPath();
  c.moveTo(X(0), yG - 0.5 * m);
  c.lineTo(X(1), Y(1, yG) - 0.5 * m);
  c.lineTo(X(1), yG + m);
  c.lineTo(X(0), yG + m);
  c.fill();
  ao(F, c, {x: x0, y: ridge, w: depth, h: yG - ridge}, s > 0 ? 'left' : 'right', Math.min(depth * 0.5, 0.35 * m), 0.3);
  ao(F, c, {x: x0, y: ridge, w: depth, h: yG - ridge}, 'bottom', 0.3 * m, 0.3);
  ao(F, c, {x: x0, y: ridge, w: depth, h: yG - ridge}, 'top', 0.6 * m, 0.25);
  if (rnd(seed, 13) < 0.6 && depth > 1.2 * m) {
    // a small high window, squeezed by the angle
    const u0 = 0.38;
    const u1 = 0.58;
    const wy = y + 1.0 * m;
    c.fillStyle = css(surf(F, C('#3A4252'), 0.12));
    c.beginPath();
    c.moveTo(X(u0), Y(u0, wy));
    c.lineTo(X(u1), Y(u1, wy));
    c.lineTo(X(u1), Y(u1, wy) + 1.0 * m);
    c.lineTo(X(u0), Y(u0, wy) + 1.0 * m);
    c.fill();
  }
  c.restore();
  if (roof === 'tile') {
    // the verge: the roof's tiled edge running up to the ridge and down to the back eave
    const vt = 0.3 * m;
    const P: Pt[] = [[X(0) - s * 0.5 * m, yE - 0.06 * m], [X(0.5), Y(0.5, ridge) - vt * 1.3], [X(1) + s * 0.35 * m, Y(1, yE)],
      [X(1) + s * 0.35 * m, Y(1, yE) + vt], [X(0.5), Y(0.5, ridge) - vt * 0.1], [X(0) - s * 0.5 * m, yE + vt * 0.9]];
    c.beginPath();
    c.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]);
    c.closePath();
    c.fillStyle = css(surf(F, TILE_D, faceW(F, 'top') * 0.7));
    c.fill();
    c.fillStyle = css(surf(F, TILE, faceW(F, 'top')), 0.7);
    c.beginPath();
    c.moveTo(P[0][0], P[0][1]);
    c.lineTo(P[1][0], P[1][1]);
    c.lineTo(P[2][0], P[2][1]);
    c.lineTo(P[2][0], P[2][1] + vt * 0.3);
    c.lineTo(P[1][0], P[1][1] + vt * 0.35);
    c.lineTo(P[0][0], P[0][1] + vt * 0.3);
    c.closePath();
    c.fill();
    // its shadow on the gable
    shadow(F, c, faceW(F, f), null, (p) => {
      p.moveTo(P[5][0], P[5][1]);
      p.lineTo(P[4][0], P[4][1]);
      p.lineTo(P[3][0], P[3][1]);
      p.lineTo(P[3][0], P[3][1] + 0.35 * m);
      p.lineTo(P[4][0], P[4][1] + 0.35 * m);
      p.lineTo(P[5][0], P[5][1] + 0.35 * m);
      p.closePath();
    }, 0.08 * m);
  }
}

/** The coping on top of a courtyard wall: a low ridge of tiles with round tile ends, x0..x1 at yTop. */
export function coping(F: Frame, c: Ctx, x0: number, x1: number, yTop: number, m: number, seed = 0): void {
  const wt = faceW(F, 'top');
  const h = 0.26 * m;
  const lit = surf(F, TILE, wt);
  c.fillStyle = css(surf(F, TILE_D, wt * 0.6));
  c.beginPath();
  c.moveTo(x0 - 0.12 * m, yTop + 0.02 * m);
  c.lineTo(x0 - 0.02 * m, yTop - h);
  c.lineTo(x1 + 0.02 * m, yTop - h);
  c.lineTo(x1 + 0.12 * m, yTop + 0.02 * m);
  c.closePath();
  c.fill();
  c.fillStyle = grad(c, 0, yTop - h, 0, yTop, [[0, css(shade(lit, 0.05))], [1, css(lit)]]);
  c.fillRect(x0 - 0.02 * m, yTop - h, x1 - x0 + 0.04 * m, h * 0.55);
  const n = Math.max(3, Math.round((x1 - x0) / (0.2 * m)));
  const endC = surf(F, TILE_D, faceW(F, 'front'));
  for (let i = 0; i < n; i++) {
    const ex = x0 + ((i + 0.5) * (x1 - x0)) / n + (rnd(i, seed) - 0.5) * 0.03 * m;
    c.fillStyle = css(endC);
    c.beginPath();
    c.arc(ex, yTop - 0.02 * m, 0.065 * m, 0, TAU);
    c.fill();
  }
  c.fillStyle = css(surf(F, TILE, wt), 0.8);
  c.fillRect(x0 - 0.05 * m, yTop - h - 0.06 * m, x1 - x0 + 0.1 * m, 0.08 * m);
  shadow(F, c, faceW(F, 'front'), null, (p) => p.rect(x0, yTop + 0.02 * m, x1 - x0, look(F).sdy * 0.2 * m), 0.04 * m);
}

// ---- the courtyard gate ------------------------------------------------------------------------------------
export interface GateAnchors {door: Rect; lanterns: Pt[]; step: Pt; wall: Rect}

/** A courtyard wall (plaster flaking to brick in places, a tiled coping) with its gate: two piers,
 *  a little tiled roof, red double doors with studs. x the gate's centre; `wallL` metres of wall
 *  each side. */
export function courtyardGate(F: Frame, x: number, yG: number,
  o: {m?: number; open?: number; newYear?: number; wallL?: number; seed?: number; lit?: number} = {}): GateAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const ny = o.newYear ?? 0;
  const wl = (o.wallL ?? 4) * m;
  const wh = 2.4 * m;
  const sd = o.seed ?? 0;
  const x0 = x - 1.25 * m - wl;
  const key = hkey('gate', sd, wl, ny, o.open ?? 0, o.lit ?? 0.5, m, lkey(F));
  cached(F, key, x0 - 0.3 * m, yG - 4.6 * m, 2 * wl + 3.1 * m, 4.65 * m, (cc) => {
    for (const s of [-1, 1]) {
      const wx = s < 0 ? x0 : x + 1.25 * m;
      wall(F, cc, wx, yG - wh, wl, wh, C('#EDE7DB'), {m, seed: sd + s, wear: 1.2, plinth: 0.45 * m, plinthCol: PLINTH,
        moss: 1, cracks: 1, eave: 0.25 * m});
      // plaster fallen away: a patch of brick courses
      const px = wx + wl * (0.2 + 0.5 * rnd(s, sd + 1));
      const py = yG - wh * (0.45 + 0.3 * rnd(s, sd + 2));
      if (rnd(s, sd + 3) < 0.7) {
        const B = blob(px, py, (0.35 + 0.3 * rnd(s, sd + 4)) * m, (0.22 + 0.12 * rnd(s, sd + 5)) * m, sd + s, 0.35, 28, 0.15);
        const brick = mix(face(F, C('#A98670'), 'front'), face(F, C('#EDE7DB'), 'front'), 0.35);
        cc.save();
        smoothPoly(cc, B);
        cc.fillStyle = css(shade(face(F, C('#EDE7DB'), 'front'), 0.05));
        cc.lineWidth = 0.05 * m;
        cc.strokeStyle = css(shade(face(F, C('#EDE7DB'), 'front'), 0.06));
        cc.stroke();
        cc.clip();
        cc.fillStyle = css(brick);
        cc.fillRect(px - m, py - m, 2 * m, 2 * m);
        cc.fillStyle = css(shade(brick, 0.1), 0.6);
        for (let r = 0; r < 9; r++) {
          const ry = py - 0.5 * m + r * 0.11 * m;
          cc.fillRect(px - m, ry, 2 * m, 0.018 * m);
          for (let b = 0; b < 9; b++) cc.fillRect(px - m + b * 0.24 * m + (r % 2) * 0.12 * m, ry, 0.018 * m, 0.11 * m);
        }
        ao(F, cc, {x: px - m, y: py - m, w: 2 * m, h: 2 * m}, 'top', 1.0 * m, 0.25);
        cc.restore();
      }
      // the coping: a row of tiles along the top
      coping(F, cc, wx, wx + wl, yG - wh + 0.02 * m, m, sd + s * 5);
    }
    for (const s of [-1, 1]) {
      const px = s < 0 ? x - 1.25 * m : x + 0.9 * m;
      wall(F, cc, px, yG - 3.15 * m, 0.35 * m, 3.15 * m, C('#E6DFD0'), {m, seed: sd + 9 + s, wear: 0.8, plinth: 0.5 * m,
        plinthCol: PLINTH, eave: 0.3 * m, face: 'front'});
    }
    tileRoof(F, cc, x - 1.95 * m, x + 1.95 * m, yG - 3.1 * m, 0.85 * m, m * 0.85, sd + 9);
    const dd = doorway(F, cc, x - 0.9 * m, yG - 0.12 * m, 1.8 * m, 2.55 * m, C('#A8302A'), {kind: 'red2', m,
      open: o.open ?? 0, lit: o.lit ?? 0.5, inside: C('#5A5048'), frame: C('#6E4A3A'), step: true});
    doorStrips(F, cc, dd, m, ny, o.open ?? 0);
  });
  const door = {x: x - 0.9 * m, y: yG - 0.12 * m - 2.55 * m, w: 1.8 * m, h: 2.55 * m};
  const lanterns: Pt[] = [];
  if (ny > 0.01) for (const s of [-1, 1]) lanterns.push(lantern(F, x + s * 1.05 * m, yG - 3.05 * m, m * 1.1, ny, sd + s * 7));
  return {door, lanterns, step: [x, yG - 0.12 * m], wall: {x: x0, y: yG - wh, w: 2 * wl + 2.5 * m, h: wh}};
}

// ---- along the road -------------------------------------------------------------------------------------------
/** Utility poles along a road from x0 to x1 (spacing about `gap` metres, varied) with catenary
 *  wires; only those near the view are drawn. Returns each pole's wire points. */
export function roadPoles(F: Frame, x0: number, x1: number, yG: number,
  o: {m?: number; seed?: number; gap?: number; h?: number} = {}): Pt[][] {
  const c = F.ctx;
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const gap = (o.gap ?? 30) * m;
  const [vl, , vr] = F.view(F.p, 100);
  const out: Pt[][] = [];
  const i0 = Math.max(0, Math.floor((vl - x0) / gap) - 1);
  const i1 = Math.ceil((vr - x0) / gap) + 1;
  for (let i = i0; i <= i1; i++) {
    const px = x0 + i * gap + (rnd(i, sd) - 0.5) * gap * 0.3;
    if (px > x1) break;
    out.push(pole(F, c, px, yG + (rnd(i, sd + 1) - 0.5) * 0.1 * m, {m, seed: sd * 31 + i, h: (o.h ?? 8.5) + rnd(i, sd + 2) * 0.9,
      arms: rnd(i, sd + 3) < 0.3 ? 2 : 1}));
  }
  wires(F, c, out, 0.04, sd);
  return out;
}

/** A bus stop sign (blue rim, white disc, a bus pictogram, a blank timetable plate), a little rusty
 *  and leaning. Returns the sign's centre and the foot. */
export function busStop(F: Frame, x: number, yG: number, o: {m?: number; seed?: number} = {}): {sign: Pt; foot: Pt} {
  const c = F.ctx;
  const m = o.m ?? M;
  const k = look(F);
  const lean = 0.035;
  const top: Pt = [x + 2.7 * m * lean, yG - 2.7 * m];
  const post = surf(F, C('#868C92'), faceW(F, 'front'));
  c.strokeStyle = css(post);
  c.lineWidth = 0.07 * m;
  c.lineCap = 'round';
  c.beginPath();
  c.moveTo(x, yG);
  c.lineTo(top[0], top[1]);
  c.stroke();
  c.strokeStyle = css(surf(F, C('#B0B6BA'), faceW(F, 'sun')), 0.7);
  c.lineWidth = 0.02 * m;
  c.beginPath();
  c.moveTo(x + k.side * 0.02 * m, yG);
  c.lineTo(top[0] + k.side * 0.02 * m, top[1]);
  c.stroke();
  const r = 0.36 * m;
  const sc: Pt = [top[0], top[1] - r * 0.7];
  const wf = faceW(F, 'front');
  c.beginPath();
  c.arc(sc[0], sc[1], r, 0, TAU);
  c.fillStyle = css(surf(F, C('#2F6DB0'), wf));
  c.fill();
  c.beginPath();
  c.arc(sc[0], sc[1], r * 0.8, 0, TAU);
  c.fillStyle = grad(c, 0, sc[1] - r, 0, sc[1] + r, [[0, css(surf(F, C('#F6F4EE'), wf + 0.1))],
    [1, css(surf(F, C('#E2DED4'), wf))]]);
  c.fill();
  c.fillStyle = css(surf(F, C('#2F6DB0'), wf));
  c.beginPath();
  rr(c, sc[0] - r * 0.46, sc[1] - r * 0.3, r * 0.92, r * 0.44, r * 0.12);
  c.fill();
  c.fillStyle = css(surf(F, C('#F6F4EE'), wf));
  c.fillRect(sc[0] - r * 0.36, sc[1] - r * 0.22, r * 0.3, r * 0.16);
  c.fillRect(sc[0] + r * 0.02, sc[1] - r * 0.22, r * 0.3, r * 0.16);
  c.fillStyle = css(surf(F, C('#2F6DB0'), wf));
  for (const u of [-0.26, 0.26]) {
    c.beginPath();
    c.arc(sc[0] + u * r, sc[1] + r * 0.2, r * 0.1, 0, TAU);
    c.fill();
  }
  // the timetable plate: rows of pale pills
  const pl = {x: top[0] - 0.22 * m, y: top[1] + 0.25 * m, w: 0.44 * m, h: 0.55 * m};
  c.fillStyle = css(surf(F, C('#EDEAE2'), wf));
  c.beginPath();
  rr(c, pl.x, pl.y, pl.w, pl.h, 0.03 * m);
  c.fill();
  for (let i = 0; i < 4; i++) {
    marks(c, pl.x + 0.05 * m, pl.y + 0.06 * m + i * 0.12 * m, pl.w - 0.1 * m, 0.07 * m,
      css(surf(F, C('#8E9AA6'), wf), 0.8), (o.seed ?? 0) + i, 3);
  }
  c.fillStyle = css(surf(F, C('#9A6A44'), wf), 0.35);
  c.fillRect(sc[0] + r * 0.45, sc[1] + r * 0.1, r * 0.07, r * 0.55);
  shadowOnGround(F, c, x, yG, 2.9 * m, 0.1 * m);
  return {sign: sc, foot: [x, yG]};
}

/** A thin cast shadow of something tall standing at (x, yG), along the ground away from the key. */
export function shadowOnGround(F: Frame, c: Ctx, x: number, yG: number, h: number, w: number): void {
  const k = look(F);
  if (k.direct < 0.3) return;
  const len = h * (0.35 + 0.65 * (1 - k.alt));
  const dir = Math.sign(k.sdx) || 1;
  c.fillStyle = css(F.light.line, 0.15 * k.direct * (1 - F.fogw()));
  c.beginPath();
  c.moveTo(x - w / 2, yG);
  c.lineTo(x + dir * len, yG + w * 0.9);
  c.lineTo(x + dir * len, yG + w * 1.3);
  c.lineTo(x + w / 2, yG + w * 0.4);
  c.fill();
}

/** A long stone seat (a worn slab on two blocks); returns the seat line (sit people on it). */
export function stoneSeat(F: Frame, x: number, yG: number, o: {m?: number; len?: number; seed?: number} = {}): {seat: [Pt, Pt]} {
  const c = F.ctx;
  const m = o.m ?? M;
  const L = (o.len ?? 2.3) * m;
  const sd = o.seed ?? 0;
  const stone = C('#A9A498');
  const k = look(F);
  c.fillStyle = css(F.light.line, 0.22);
  c.beginPath();
  c.ellipse(x + k.sdx * 0.25 * m, yG + 0.02 * m, L * 0.56, 0.1 * m, 0, 0, TAU);
  c.fill();
  for (const u of [-0.34, 0.33]) {
    const bx = x + u * L - 0.22 * m;
    c.fillStyle = grad(c, bx, 0, bx + 0.44 * m, 0, [[0, css(face(F, stone, sideFace(F, -1)))], [0.3, css(face(F, stone, 'front'))],
      [1, css(face(F, stone, sideFace(F, 1)))]]);
    c.beginPath();
    rr(c, bx, yG - 0.44 * m, 0.44 * m, 0.46 * m, 0.04 * m);
    c.fill();
  }
  const sy = yG - 0.62 * m;
  c.beginPath();
  c.moveTo(x - L / 2, sy + 0.17 * m);
  c.quadraticCurveTo(x - L / 2 - 0.02 * m, sy + 0.02 * m, x - L / 2 + 0.08 * m, sy);
  c.lineTo(x + L / 2 - 0.06 * m, sy - 0.01 * m);
  c.quadraticCurveTo(x + L / 2 + 0.02 * m, sy + 0.03 * m, x + L / 2, sy + 0.18 * m);
  c.closePath();
  c.fillStyle = css(face(F, stone, 'front'));
  c.fill();
  c.fillStyle = grad(c, 0, sy - 0.02 * m, 0, sy + 0.06 * m, [[0, css(face(F, shade(stone, 0.06), 'top'))],
    [1, css(face(F, stone, 'front'))]]);
  c.fillRect(x - L / 2 + 0.06 * m, sy - 0.01 * m, L - 0.12 * m, 0.06 * m);
  // worn hollows, moss in a corner
  c.fillStyle = css(shade(face(F, stone, 'front'), -0.05), 0.5);
  c.beginPath();
  c.ellipse(x - L * 0.18, sy + 0.08 * m, L * 0.12, 0.03 * m, 0, 0, TAU);
  c.fill();
  c.fillStyle = css(surf(F, C('#6E7E4E'), faceW(F, 'front') * 0.7), 0.45);
  c.beginPath();
  c.ellipse(x + L * (0.3 + 0.1 * rnd(sd, 1)), yG - 0.05 * m, 0.25 * m, 0.08 * m, 0, 0, TAU);
  c.fill();
  return {seat: [[x - L / 2, sy], [x + L / 2, sy]]};
}

/** The village road (packed earth, ruts, pebbles, a puddle when wet) between yF and yN. */
export function villageRoad(F: Frame, x0: number, x1: number, yF: number, yN: number,
  o: {seed?: number; wet?: number; m?: number} = {}): void {
  road(F, F.ctx, x0, x1, yF, yN, {kind: 'earth', seed: o.seed, wet: o.wet ?? 0.3, m: o.m});
}

// ---- the near poles -----------------------------------------------------------------------------
export interface NearPoleOpts {
  m?: number; // units per metre in this layer
  h?: number; // height, metres (default 9)
  seed?: number;
  /** 0..1 toward the light's haze (a pole near the lens, out of focus: about 0.12). */
  haze?: number;
  /** Edge softness in screen px (a pole out of focus); 0 crisp. */
  soft?: number;
  /** A notice pasted on it (blank, weathered) and a cable down its shadow side. */
  notice?: boolean;
  downWire?: boolean;
}

/** A concrete utility pole near the camera (the kit's pole() sinks toward the line colour in front of
 *  the people and reads as a flat slab there). Tapered (0.26 m at the foot, 0.16 m at the top), shaded
 *  round as a cylinder by the key (the lit side, the core shadow, the reflected light on the far
 *  edge), with rain streaks, a seam, a stain at the foot; its colours as at parallax 1, then the haze,
 *  so it never becomes the darkest shape in frame. Returns the point on its axis at a height (m). */
export function nearPole(F: Frame, x: number, yG: number, o: NearPoleOpts = {}): (hM: number) => Pt {
  const c = F.ctx;
  const m = o.m ?? M;
  const H = (o.h ?? 9) * m;
  const sd = o.seed ?? 0;
  const lean = (rnd(sd, 31) - 0.5) * 0.008;
  const wB = 0.26 * m;
  const wT = 0.16 * m;
  const at = (hM: number): Pt => [x + Math.sin(lean) * hM * m, yG - hM * m];
  const wAt = (hM: number) => lerp(wB, wT, clamp((hM * m) / H));
  // only what the frame shows of it
  const [, vt, , vb] = F.view(F.p, 40);
  const h0 = clamp((yG - vb) / m, 0, H / m);
  const h1 = clamp((yG - vt) / m, 0, H / m);
  if (h1 <= h0) return at;
  const k = look(F);
  const L = F.light;
  const hz = o.haze ?? 0;
  const base = mix(C('#B6B0A4'), C('#A9A293'), rnd(sd, 32));
  const tone = (lit: number, b: RGB = base): RGB => mix(F.tone(b, 1, lit), L.fog, hz);
  // the cylinder: the light from the key's side and the front; ambient, a bounce on the far edge
  const fr = clamp(k.front);
  const lx = k.side * Math.sqrt(1 - fr * fr) * 0.9;
  const lz = Math.max(0.15, fr);
  const ln = Math.hypot(lx, lz);
  const stops: Array<[number, string]> = [];
  for (const u of [-1, -0.85, -0.6, -0.3, 0, 0.3, 0.6, 0.85, 1]) {
    const n = Math.sqrt(1 - u * u);
    const dif = clamp((u * lx + n * lz) / ln);
    const lit = 0.22 + 0.78 * dif * (0.4 + 0.6 * k.direct);
    // the core shadow a little deeper than the tone's floor (a round thing, not a flat strip), still
    // well above the people's darks
    let col = shade(tone(lit), -0.06 * (1 - dif) * k.direct);
    const far = clamp((-u * k.side - 0.55) / 0.45);
    if (far > 0) col = mix(col, mix(L.fog, k.bounce, 0.5), 0.2 * far);
    stops.push([(u + 1) / 2, css(col)]);
  }
  const [ax, ay] = at(h0);
  const [bx, by] = at(h1);
  const w0 = wAt(h0);
  const w1 = wAt(h1);
  const wm = (w0 + w1) / 2;
  const xm = (ax + bx) / 2;
  const soft = o.soft ?? 0;
  c.save();
  if (soft > 0) c.filter = `blur(${soft.toFixed(1)}px)`;
  c.beginPath();
  c.moveTo(ax - w0 / 2, ay + 2);
  c.lineTo(bx - w1 / 2, by);
  c.lineTo(bx + w1 / 2, by);
  c.lineTo(ax + w0 / 2, ay + 2);
  c.closePath();
  c.fillStyle = grad(c, xm - wm / 2, 0, xm + wm / 2, 0, stops);
  c.fill();
  c.clip();
  // weathering: rain streaks from the seams down, darker on the shadow side; one seam; the foot
  const ink = tone(0.05, shade(base, -0.3));
  for (let i = 0; i < 7; i++) {
    const u = rnd(i, sd + 33) * 2 - 1;
    const top = h0 + (h1 - h0) * rnd(i, sd + 34);
    const len = (0.6 + 2.2 * rnd(i, sd + 35)) * m;
    const [sx, sy] = at(top);
    const sw = (0.01 + 0.025 * rnd(i, sd + 36)) * m;
    const g = c.createLinearGradient(0, sy, 0, sy + len);
    const a = 0.06 + 0.1 * rnd(i, sd + 37);
    g.addColorStop(0, css(ink, a));
    g.addColorStop(1, css(ink, 0));
    c.fillStyle = g;
    c.fillRect(sx + u * wAt(top) * 0.4 - sw / 2, sy, sw, len);
  }
  for (const hs of [1.0 + rnd(sd, 38) * 0.4, 4.2 + rnd(sd, 39) * 0.6]) {
    if (hs < h0 || hs > h1) continue;
    const [sx, sy] = at(hs);
    c.fillStyle = css(ink, 0.22);
    c.fillRect(sx - wAt(hs), sy, wAt(hs) * 2, 0.025 * m);
    c.fillStyle = css(tone(1), 0.25);
    c.fillRect(sx - wAt(hs), sy + 0.025 * m, wAt(hs) * 2, 0.012 * m);
  }
  if (h0 < 0.5) {
    const [fx, fy] = at(0);
    const g = c.createLinearGradient(0, fy, 0, fy - 0.5 * m);
    g.addColorStop(0, css(tone(0.1, C('#6E6A55')), 0.6));
    g.addColorStop(1, css(tone(0.1, C('#6E6A55')), 0));
    c.fillStyle = g;
    c.fillRect(fx - wB, fy - 0.5 * m, wB * 2, 0.5 * m + 2);
  }
  // a notice pasted round it, blank and weathered (shaded with the cylinder: lighter on the lit side)
  if (o.notice !== false) {
    const hn = 1.55 + rnd(sd, 40) * 0.35;
    if (hn + 0.4 > h0 && hn < h1) {
      const [nx, ny] = at(hn + 0.4);
      const nw = wAt(hn) * 0.78;
      const nh = 0.36 * m;
      const paper = mix(C('#EFEADB'), C('#E9DDB8'), rnd(sd, 41));
      const pg = c.createLinearGradient(nx - nw / 2, 0, nx + nw / 2, 0);
      pg.addColorStop(k.side < 0 ? 0 : 1, css(tone(0.95, paper)));
      pg.addColorStop(k.side < 0 ? 1 : 0, css(tone(0.35, paper)));
      c.fillStyle = pg;
      c.beginPath();
      c.moveTo(nx - nw / 2, ny);
      c.lineTo(nx + nw / 2, ny + 0.01 * m);
      c.lineTo(nx + nw / 2 - 0.02 * m, ny + nh * 0.8);
      c.lineTo(nx + nw * 0.2, ny + nh);
      c.lineTo(nx - nw * 0.3, ny + nh * 0.86);
      c.lineTo(nx - nw / 2, ny + nh * 0.95);
      c.closePath();
      c.fill();
      marks(c, nx - nw * 0.34, ny + nh * 0.16, nw * 0.68, nh * 0.42, css(tone(0.3, shade(paper, -0.4)), 0.35), sd, 3);
    }
  }
  c.restore();
  // a cable down its shadow side, clamped every metre or so (outside the clip: it stands off the pole)
  if (o.downWire) {
    const s = -k.side;
    const pts: Pt[] = [];
    for (let hM = h0; hM <= h1 + 0.01; hM += (h1 - h0) / 12) {
      const [px, py] = at(hM);
      pts.push([px + s * (wAt(hM) / 2 + 0.012 * m), py]);
    }
    c.save();
    if (soft > 0) c.filter = `blur(${soft.toFixed(1)}px)`;
    c.beginPath();
    polyline(c, pts);
    c.strokeStyle = css(tone(0.15, C('#4A4A4E')));
    c.lineWidth = 0.018 * m;
    c.stroke();
    c.fillStyle = css(tone(0.4, C('#8D8F92')));
    for (let hM = Math.ceil(h0 / 0.9) * 0.9; hM < h1; hM += 0.9) {
      const [px, py] = at(hM);
      c.fillRect(px + s * (wAt(hM) / 2) - 0.03 * m, py - 0.02 * m, 0.06 * m, 0.04 * m);
    }
    c.restore();
  }
  return at;
}

/** A low cable (telephone, broadband) between consecutive attach points, sagging by sagK of each
 *  span: dark grey, thin, in the light's haze like the poles it hangs from. */
export function poleCable(F: Frame, pts: ReadonlyArray<Pt>, m: number, o: {sagK?: number; haze?: number} = {}): void {
  const c = F.ctx;
  const L = F.light;
  c.save();
  c.strokeStyle = css(mix(mix(C('#3A3A40'), L.line, 0.3), L.fog, 0.22 + (o.haze ?? 0)));
  c.lineWidth = Math.max(1.2 / F.px(), 0.022 * m);
  c.lineCap = 'round';
  for (let i = 0; i + 1 < pts.length; i++) {
    const span = Math.abs(pts[i + 1][0] - pts[i][0]);
    c.beginPath();
    polyline(c, catenary(pts[i], pts[i + 1], span * (o.sagK ?? 0.035), 28));
    c.stroke();
  }
  c.restore();
}

export {RED as VILLAGE_RED};
