/**
 * world/plants: the low growing things, painted and swaying with the shared wind.
 *
 *   F.layer(1.3, () => {
 *     const top = fieldRidge(F, -600, 2600, 900);              // or any y(x), or a number
 *     grass(F, -600, 2600, top, {h: 60, density: 1.2, flowers: 0.4});   // tufts with wildflowers
 *     clover(F, 200, 900, top, {density: 0.6});
 *     reeds(F, 1600, 2200, top, {h: 160, plumes: 1});          // at the water's edge
 *     bush(F, 1200, top(1200), {w: 180, h: 110, seed: 4});
 *     hedge(F, -600, 600, 880, {h: 90, trimmed: 1});
 *   });
 *   F.layer(1, () => meadow(F, (x) => 700 - 0.2 * x, {x0: -400, x1: 2400}));   // a grassy slope
 *
 * Every function draws in the current layer along a ground line top(x) (layer units) from x0 to
 * x1, clipped to the view, so a long bank costs only what is seen. Placement is closed-form in x
 * (cells with a seeded jitter, clumped by a slow noise): nothing is evenly spaced and a pan shows
 * the same plants. Blades lean with wind(F, x), gusts arriving as waves; colours by season (fresh
 * spring, deep summer, straw autumn, dry winter, `frost`), each in three tones (back in shade,
 * middle, front lit) through F.tone, with a rim on the tips when backlit. Sizes are layer units
 * (multiply road sizes by the layer's parallax for things on the ground). meadow() fills the land
 * under its top with a painted grass body (lit at the crest, deeper lower, brush strokes) and
 * scatters tufts and flowers over it, smaller toward the crest as the slope turns away.
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, blob, clamp, css, fbm, hex, lerp, mix, mulberry32, rnd, rsym, shade, smoothPoly} from '../core';
import {Ctx, SeasonV, bySeason, ck, env, memo, ntone, res, seasonW, sv, texFill} from './common';
import {sunPos} from './sky';
import {wind} from './wind';

export type Top = number | ((x: number) => number);
const topF = (t: Top) => (typeof t === 'number' ? () => t : t);

const GRASS: readonly [RGB, RGB, RGB, RGB] = [hex('#8CC45A'), hex('#6AA646'), hex('#B9A65A'), hex('#A59B80')];
const FROST = hex('#E8EDF2');
const FLOWERS = ['#F6F2E6', '#F4D24A', '#BBA8DA', '#F2B6C4', '#92B4E4', '#F6F2E6', '#F4D24A'].map(hex);

export interface PlantOpts {
  h?: number; // height, layer units
  density?: number; // about 1: a natural cover
  season?: SeasonV;
  seed?: number;
  lit?: number; // how lit the front tone is (0..1)
  frost?: number;
  sway?: number; // 1 the shared wind
  col?: RGB; // override the season's colour
}

interface Tones {
  back: RGB;
  mid: RGB;
  front: RGB;
  rim: RGB;
  back01: number; // how backlit (0..1)
}

function tones(F: Frame, o: PlantOpts, base?: RGB): Tones {
  const s = sv(o.season ?? env(F).season);
  let col = base ?? o.col ?? bySeason(s, GRASS);
  col = mix(col, FROST, clamp(o.frost ?? 0) * 0.65);
  const lit = o.lit ?? 0.8;
  const L = F.light;
  return {
    back: ntone(F, shade(col, -0.08, 1.05), F.p, 0.1),
    mid: ntone(F, col, F.p, lit * 0.6),
    front: ntone(F, shade(col, 0.04, 1.06), F.p, lit),
    rim: mix(L.rim, L.sun, 0.25),
    back01: clamp(1 - L.front * 1.5) * (1 - L.night),
  };
}

/** The visible part of [x0, x1] in the current layer, or null. */
function span(F: Frame, x0: number, x1: number, pad = 60): [number, number] | null {
  const [l, , r] = F.view(F.p, pad);
  const a = Math.max(x0, l);
  const b = Math.min(x1, r);
  return b > a ? [a, b] : null;
}

/** One blade from (x, y): height h, base half width w, lean (radians-ish), into a path. */
function blade(P: Path2D, x: number, y: number, h: number, w: number, lean: number, droop = 0): void {
  const tx = x + Math.sin(lean) * h;
  const ty = y - Math.cos(lean) * h * (1 - droop * 0.4);
  const cx = x + Math.sin(lean * 0.45) * h * 0.5;
  const cy = y - h * 0.62;
  P.moveTo(x - w, y);
  P.quadraticCurveTo(cx - w * 0.4, cy, tx, ty);
  P.quadraticCurveTo(cx + w * 0.4, cy, x + w, y);
  P.closePath();
}

/** Grass along top(x): tufts of blades, clumped, leaning with the wind; wildflowers among them
 *  with `flowers` (0..1), seed heads in late summer and autumn with `seeds`. */
export function grass(F: Frame, x0: number, x1: number, top: Top, o: PlantOpts & {flowers?: number; seeds?: number;
  depth?: number} = {}): void {
  const sp = span(F, x0, x1, 80);
  if (!sp) return;
  const c = F.ctx;
  const y = topF(top);
  const T = tones(F, o);
  const h0 = o.h ?? 50;
  const seed = o.seed ?? 0;
  const cell = h0 * 0.2 / (o.density ?? 1);
  const depth = o.depth ?? h0 * 0.16; // tufts spread this far below the line
  const s = sv(o.season ?? env(F).season);
  const dry = seasonW(s, 'autumn') * 0.6 + seasonW(s, 'winter') * 0.8;
  const paths = [new Path2D(), new Path2D(), new Path2D()];
  const tips = new Path2D();
  const sway = o.sway ?? 1;
  const wpx = Math.max(0.9 / F.px(), h0 * 0.04);
  for (let i = Math.floor(sp[0] / cell); i * cell < sp[1]; i++) {
    const id = i * 13 + seed * 7919;
    // clumps: a slow noise thins the grass in patches
    const cl = fbm(i * cell / (h0 * 6), seed + 3, 2);
    if (rnd(id, 1) > 0.55 + cl * 0.8) continue;
    const bx = (i + rnd(id, 2)) * cell;
    const by = y(bx) + rnd(id, 3) * depth;
    const k = rnd(id, 4);
    const tone = by - y(bx) > depth * 0.55 ? 2 : k < 0.35 ? 0 : 1 + (k > 0.7 ? 1 : 0);
    const hh = h0 * (0.35 + 0.85 * Math.pow(rnd(id, 5), 1.5)) * (0.55 + 0.7 * cl);
    const wv = wind(F, bx) * sway;
    const nb = 4 + Math.floor(rnd(id, 6) * 5);
    for (let b = 0; b < nb; b++) {
      const u = nb === 1 ? 0 : b / (nb - 1) - 0.5;
      const bh = hh * (0.6 + 0.5 * rnd(id + b, 7));
      const lean = u * 0.9 + rsym(id + b, 8) * 0.18 + wv * (0.35 + 0.25 * rnd(id + b, 9)) +
        0.05 * Math.sin(F.t * (1.7 + rnd(id, 10)) + id);
      blade(paths[tone], bx + u * hh * 0.12, by, bh, wpx * (0.8 + 0.5 * rnd(id + b, 11)), lean, dry * 0.5);
      if (T.back01 > 0.2 && tone > 0 && b % 2 === 0) {
        const tx = bx + u * hh * 0.12 + Math.sin(lean) * bh;
        const ty = by - Math.cos(lean) * bh;
        blade(tips, lerp(bx, tx, 0.7), lerp(by, ty, 0.7), bh * 0.3, wpx * 0.45, lean, 0);
      }
    }
  }
  c.fillStyle = css(T.back);
  c.fill(paths[0]);
  c.fillStyle = css(mix(T.mid, T.back, 0.2));
  c.fill(paths[1]);
  c.fillStyle = css(T.front);
  c.fill(paths[2]);
  if (T.back01 > 0.2) {
    c.fillStyle = css(T.rim, 0.55 * T.back01);
    c.fill(tips);
  }
  const fl = o.flowers ?? 0;
  if (fl > 0.01) wildflowers(F, sp[0], sp[1], top, {...o, density: fl, h: h0 * 0.9});
  const sd = o.seeds ?? 0;
  if (sd > 0.01) seedHeads(F, sp[0], sp[1], y, h0, sd, seed, T);
}

function seedHeads(F: Frame, a: number, b: number, y: (x: number) => number, h0: number, k: number, seed: number,
  T: Tones): void {
  const c = F.ctx;
  const cell = h0 * 0.9 / k;
  const stems = new Path2D();
  const heads = new Path2D();
  for (let i = Math.floor(a / cell); i * cell < b; i++) {
    const id = i * 17 + seed * 31;
    if (rnd(id, 1) > 0.6) continue;
    const x = (i + rnd(id, 2)) * cell;
    const yy = y(x) + rnd(id, 3) * h0 * 0.1;
    const hh = h0 * (1.1 + 0.6 * rnd(id, 4));
    const lean = wind(F, x) * 0.4 + rsym(id, 5) * 0.15;
    const tx = x + Math.sin(lean) * hh;
    const ty = yy - Math.cos(lean) * hh;
    stems.moveTo(x, yy);
    stems.quadraticCurveTo(x + Math.sin(lean) * hh * 0.3, yy - hh * 0.6, tx, ty);
    heads.moveTo(tx + 3, ty);
    heads.ellipse(tx, ty - hh * 0.06, hh * 0.035, hh * 0.09, lean, 0, TAU);
  }
  c.strokeStyle = css(T.mid);
  c.lineWidth = Math.max(0.8 / F.px(), h0 * 0.012);
  c.stroke(stems);
  c.fillStyle = css(mix(T.front, hex('#E8D8A8'), 0.5));
  c.fill(heads);
}

/** Wildflowers along top(x): small heads on thin stems in a few colours, in loose drifts. */
export function wildflowers(F: Frame, x0: number, x1: number, top: Top, o: PlantOpts & {colors?: RGB[]} = {}): void {
  const sp = span(F, x0, x1, 40);
  if (!sp) return;
  const c = F.ctx;
  const y = topF(top);
  const h0 = o.h ?? 40;
  const seed = o.seed ?? 0;
  const cell = h0 * 0.7 / Math.max(0.05, o.density ?? 0.5);
  const cols = (o.colors ?? FLOWERS).map((q) => ntone(F, q, F.p, o.lit ?? 0.85));
  const stemC = tones(F, o).mid;
  const stems = new Path2D();
  const byCol = cols.map(() => new Path2D());
  const centres = new Path2D();
  const sw = Math.max(0.7 / F.px(), h0 * 0.018);
  for (let i = Math.floor(sp[0] / cell); i * cell < sp[1]; i++) {
    const id = i * 29 + seed * 131;
    // drifts: flowers come in patches of one or two colours
    const drift = fbm(i * cell / (h0 * 8), seed + 11, 2);
    if (rnd(id, 1) > drift * 1.4 - 0.15) continue;
    const ci = Math.floor((fbm(i * cell / (h0 * 5), seed + 13, 2) * 1.6 + rnd(id, 2) * 0.5) * cols.length) % cols.length;
    const x = (i + rnd(id, 3)) * cell;
    const yy = y(x) + rnd(id, 4) * h0 * 0.12;
    const hh = h0 * (0.5 + 0.7 * rnd(id, 5));
    const lean = wind(F, x) * 0.3 + rsym(id, 6) * 0.2 + 0.06 * Math.sin(F.t * 2.1 + id);
    const tx = x + Math.sin(lean) * hh;
    const ty = yy - Math.cos(lean) * hh;
    stems.moveTo(x, yy);
    stems.quadraticCurveTo(x + Math.sin(lean) * hh * 0.4, yy - hh * 0.55, tx, ty);
    const r = h0 * (0.07 + 0.05 * rnd(id, 7));
    const P = byCol[ci];
    const np = 5;
    for (let k = 0; k < np; k++) {
      const a = (k / np) * TAU + rnd(id, 8) * 2 + lean;
      const px = tx + Math.cos(a) * r * 0.62;
      const py = ty + Math.sin(a) * r * 0.5;
      P.moveTo(px + r * 0.5, py);
      P.ellipse(px, py, r * 0.5, r * 0.38, a, 0, TAU);
    }
    centres.moveTo(tx + r * 0.25, ty);
    centres.arc(tx, ty, r * 0.25, 0, TAU);
  }
  c.strokeStyle = css(stemC);
  c.lineWidth = sw;
  c.lineCap = 'round';
  c.stroke(stems);
  byCol.forEach((P, i) => {
    c.fillStyle = css(cols[i]);
    c.fill(P);
  });
  c.fillStyle = css(ntone(F, hex('#E2A93A'), F.p, 0.8));
  c.fill(centres);
}

/** Clover low along top(x): trefoil leaves in mats, small white heads. */
export function clover(F: Frame, x0: number, x1: number, top: Top, o: PlantOpts = {}): void {
  const sp = span(F, x0, x1, 30);
  if (!sp) return;
  const c = F.ctx;
  const y = topF(top);
  const h0 = o.h ?? 16;
  const seed = o.seed ?? 0;
  const T = tones(F, o, o.col ?? mix(bySeason(sv(o.season ?? env(F).season), GRASS), hex('#4F9A4A'), 0.4));
  const cell = h0 * 0.9 / (o.density ?? 1);
  const leaves = [new Path2D(), new Path2D()];
  const heads = new Path2D();
  for (let i = Math.floor(sp[0] / cell); i * cell < sp[1]; i++) {
    const id = i * 41 + seed * 7;
    if (rnd(id, 1) > 0.25 + fbm(i * cell / (h0 * 10), seed + 5, 2)) continue;
    const x = (i + rnd(id, 2)) * cell;
    const yy = y(x) + rnd(id, 3) * h0 * 0.5 - h0 * 0.35;
    const r = h0 * (0.18 + 0.1 * rnd(id, 4));
    const rot = rsym(id, 5) * 0.6 + wind(F, x) * 0.1;
    const P = leaves[rnd(id, 6) < 0.5 ? 0 : 1];
    for (let k = 0; k < 3; k++) {
      const a = rot - Math.PI / 2 + (k - 1) * 2.1;
      const lx = x + Math.cos(a) * r;
      const ly = yy + Math.sin(a) * r * 0.6;
      P.moveTo(lx + r, ly);
      P.ellipse(lx, ly, r, r * 0.72, a, 0, TAU);
    }
    if (rnd(id, 7) < 0.25) {
      const hx = x + rsym(id, 8) * r;
      const hy = yy - h0 * (0.5 + 0.4 * rnd(id, 9));
      heads.moveTo(hx + r * 0.8, hy);
      heads.arc(hx, hy, r * 0.8, 0, TAU);
    }
  }
  c.fillStyle = css(T.back);
  c.fill(leaves[0]);
  c.fillStyle = css(T.front);
  c.fill(leaves[1]);
  c.fillStyle = css(ntone(F, hex('#F4F0E4'), F.p, 0.9));
  c.fill(heads);
}

/** Reeds along top(x): tall thin leaves, a few stems with feathery plumes (`plumes` 0..1) that
 *  swing further than the leaves. */
export function reeds(F: Frame, x0: number, x1: number, top: Top, o: PlantOpts & {plumes?: number} = {}): void {
  const sp = span(F, x0, x1, 80);
  if (!sp) return;
  const c = F.ctx;
  const y = topF(top);
  const h0 = o.h ?? 150;
  const seed = o.seed ?? 0;
  const s = sv(o.season ?? env(F).season);
  const T = tones(F, o, o.col ?? bySeason(s, [hex('#8DB45E'), hex('#6E9E4C'), hex('#B8A060'), hex('#A89878')]));
  const cell = h0 * 0.12 / (o.density ?? 1);
  const paths = [new Path2D(), new Path2D(), new Path2D()];
  const plumes = new Path2D();
  const stems = new Path2D();
  const pk = o.plumes ?? seasonW(s, 'autumn') + 0.4 * seasonW(s, 'summer');
  const wpx = Math.max(0.8 / F.px(), h0 * 0.012);
  for (let i = Math.floor(sp[0] / cell); i * cell < sp[1]; i++) {
    const id = i * 53 + seed * 17;
    if (rnd(id, 1) > 0.3 + fbm(i * cell / (h0 * 1.5), seed + 7, 2) * 0.9) continue;
    const x = (i + rnd(id, 2)) * cell;
    const yy = y(x) + rnd(id, 3) * h0 * 0.06;
    const hh = h0 * (0.55 + 0.6 * rnd(id, 4));
    const wv = wind(F, x) * (o.sway ?? 1);
    const tone = Math.floor(rnd(id, 5) * 3);
    const lean = rsym(id, 6) * 0.12 + wv * 0.22 + 0.04 * Math.sin(F.t * 1.6 + id);
    blade(paths[tone], x, yy, hh, wpx, lean, 0.3);
    // a leaf bending off the stem
    if (rnd(id, 7) < 0.6) blade(paths[(tone + 1) % 3], x, yy - hh * 0.2, hh * 0.55, wpx * 0.9, lean + rsym(id, 8) * 0.9, 0.6);
    if (pk > 0.02 && rnd(id, 9) < 0.3 * pk) {
      const sh = hh * 1.15;
      const pl = lean * 1.6 + 0.08 * Math.sin(F.t * 2.3 + id * 1.3);
      const tx = x + Math.sin(pl) * sh;
      const ty = yy - Math.cos(pl) * sh;
      stems.moveTo(x, yy);
      stems.quadraticCurveTo(x + Math.sin(pl * 0.5) * sh * 0.5, yy - sh * 0.6, tx, ty);
      // the plume: a soft feather hanging downwind from the tip
      const hx = tx + Math.sin(pl + 0.6) * h0 * 0.08;
      const hy = ty + h0 * 0.07;
      plumes.moveTo(hx + h0 * 0.04, hy);
      plumes.ellipse(hx, hy, h0 * 0.04, h0 * 0.13, pl + 0.5, 0, TAU);
    }
  }
  c.fillStyle = css(T.back);
  c.fill(paths[0]);
  c.fillStyle = css(T.mid);
  c.fill(paths[1]);
  c.fillStyle = css(T.front);
  c.fill(paths[2]);
  if (pk > 0.02) {
    c.strokeStyle = css(T.mid);
    c.lineWidth = wpx * 0.8;
    c.stroke(stems);
    const pc = ntone(F, hex('#E6D6B4'), F.p, 0.9);
    c.fillStyle = css(mix(pc, T.rim, T.back01 * 0.5), 0.92);
    c.fill(plumes);
  }
}

// ---- bushes and hedges ---------------------------------------------------------------------------------
export interface BushOpts extends PlantOpts {
  w?: number;
  flowers?: number; // 0..1 small blossoms (spring azalea, summer)
  berries?: number;
  snow?: number;
}

/** A rounded bush standing at (x, y), w by h (layer units): lobes lit on the sun's side, leaf dabs
 *  on its edge, a soft shadow at its foot. Cached per shape and light; sways a little. */
export function bush(F: Frame, x: number, y: number, o: BushOpts = {}): void {
  const c = F.ctx;
  const w = o.w ?? 160;
  const h = o.h ?? 100;
  const seed = o.seed ?? 0;
  const s = sv(o.season ?? env(F).season);
  const base = o.col ?? bySeason(s, [hex('#7DB052'), hex('#4E8A3E'), hex('#8E8A42'), hex('#5E6E4A')]);
  const T = tones(F, {...o, lit: o.lit ?? 0.85}, base);
  const [sx] = sunPos(F);
  const side = F.lcam().toScreen(x, y)[0] < sx ? 1 : -1;
  const fl = Math.round(clamp(o.flowers ?? 0) * 4) / 4;
  const sn = Math.round(clamp(o.snow ?? 0) * 4) / 4;
  const r = res(F);
  const pad = Math.max(w, h) * 0.12;
  const key = 'bush|' + seed + '|' + w.toFixed(0) + 'x' + h.toFixed(0) + side + fl + sn + ck(T.back) + ck(T.mid) + ck(T.front);
  const img = memo(key, w + pad * 2, h + pad * 2, r, (g) => {
    g.translate(pad + w / 2, pad + h);
    paintLobes(g, w, h, seed, T, side, fl, sn, F);
  });
  const L = F.light;
  const sg = c.createRadialGradient(x, y, 0, x, y, w * 0.6);
  sg.addColorStop(0, css(L.line, 0.22 * (1 - L.night * 0.5)));
  sg.addColorStop(1, css(L.line, 0));
  c.save();
  c.translate(x, y);
  c.scale(1, 0.2);
  c.translate(-x, -y);
  c.fillStyle = sg;
  c.beginPath();
  c.arc(x, y, w * 0.6, 0, TAU);
  c.fill();
  c.restore();
  const sway = wind(F, x) * 0.025 * (o.sway ?? 1);
  c.save();
  c.translate(x, y);
  c.transform(1, 0, -sway, 1, 0, 0);
  c.drawImage(img as CanvasImageSource, -w / 2 - pad, -h - pad, w + pad * 2, h + pad * 2);
  c.restore();
}

function paintLobes(g: Ctx, w: number, h: number, seed: number, T: Tones, side: number, fl: number, sn: number,
  F: Frame): void {
  const R = mulberry32(seed * 313 + 9);
  const n = 7 + Math.floor(R() * 5);
  const lobes: Array<[number, number, number, number]> = [];
  for (let i = 0; i < n; i++) {
    const u = (i + 0.5) / n;
    const r = h * (0.28 + 0.16 * R()) * (1 - 0.4 * Math.abs(u - 0.5));
    const x = (u - 0.5) * (w - r * 1.6);
    const yy = -r - (h - 2 * r) * Math.sin(u * Math.PI) * (0.6 + 0.4 * R());
    lobes.push([x, yy, r, R()]);
  }
  lobes.sort((a, b) => a[1] - b[1]);
  const lx = side * 0.6;
  const ly = -0.75;
  for (const [x, y, r, k] of lobes) {
    const id = Math.floor(x * 7 + y * 13) + seed;
    const pts = blob(x, y, r * 1.05, r * 0.9, id % 97, 0.18, 20);
    smoothPoly(g, pts);
    g.fillStyle = css(mix(T.back, T.mid, 0.3 + 0.3 * k));
    g.fill();
    g.save();
    smoothPoly(g, pts);
    g.clip();
    texFill(g, 0.22);
    smoothPoly(g, blob(x + lx * r * 0.32, y + ly * r * 0.32, r * 0.82, r * 0.66, (id + 3) % 97, 0.22, 18));
    g.fillStyle = css(mix(T.mid, T.front, 0.5 + 0.5 * k));
    g.fill();
    if (sn > 0) {
      smoothPoly(g, blob(x, y - r * 0.6, r, r * 0.4, (id + 5) % 97, 0.25, 16));
      g.fillStyle = css(ntone(F, hex('#F4F7FA'), F.p, 0.9), sn);
      g.fill();
    }
    g.restore();
    for (let i = 0; i < 6; i++) {
      const a = -Math.PI / 2 + rsym(id * 5 + i, 3) * 1.9;
      const rr = r * (0.12 + 0.08 * rnd(id * 5 + i, 4));
      g.fillStyle = css(Math.cos(a) * lx + Math.sin(a) * ly > 0 ? T.front : T.mid);
      g.beginPath();
      g.ellipse(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.86, rr, rr * 0.7, a, 0, TAU);
      g.fill();
    }
    if (fl > 0) {
      g.fillStyle = css(ntone(F, hex('#F2A6B8'), F.p, 0.9));
      g.beginPath();
      for (let i = 0; i < Math.round(9 * fl); i++) {
        const a = rnd(id * 3 + i, 5) * TAU;
        const d = Math.sqrt(rnd(id * 3 + i, 6)) * r * 0.85;
        const fx = x + Math.cos(a) * d;
        const fy = y + Math.sin(a) * d * 0.8;
        g.moveTo(fx + r * 0.08, fy);
        g.arc(fx, fy, r * 0.08, 0, TAU);
      }
      g.fill();
    }
  }
}

/** A hedge along y from x0 to x1: a row of merging lobes (trimmed 1: a flat top and straight
 *  face; 0: wild), lit on top and on the sun's side. Live, closed-form in x. */
export function hedge(F: Frame, x0: number, x1: number, y: number, o: BushOpts & {trimmed?: number} = {}): void {
  const sp = span(F, x0, x1, 120);
  if (!sp) return;
  const c = F.ctx;
  const h = o.h ?? 90;
  const seed = o.seed ?? 0;
  const s = sv(o.season ?? env(F).season);
  const T = tones(F, {...o, lit: o.lit ?? 0.85}, o.col ?? bySeason(s, [hex('#6FA84E'), hex('#467E3A'), hex('#6E7A3E'),
    hex('#56664A')]));
  const tr = clamp(o.trimmed ?? 0.5);
  const cell = h * 0.42;
  // the ends round off over about one height (a cut hedge is never a box)
  const endK = (x: number) => Math.sqrt(clamp(Math.min(x - x0, x1 - x) / (h * 0.9)));
  const topY = (x: number) => y - endK(x) * (h * (1 - (1 - tr) * 0.25 * fbm(x / (h * 2), seed + 1, 2)) -
    (1 - tr) * h * 0.1 * (fbm(x / (h * 0.7), seed + 2, 2) - 0.5));
  // the body
  c.beginPath();
  c.moveTo(sp[0], y);
  for (let x = sp[0]; x <= sp[1] + 8; x += 8) c.lineTo(x, topY(x) + h * 0.12);
  c.lineTo(sp[1], y);
  c.closePath();
  const g = c.createLinearGradient(0, y - h, 0, y);
  g.addColorStop(0, css(T.mid));
  g.addColorStop(1, css(shade(T.back, -0.03)));
  c.fillStyle = g;
  c.fill();
  texFill(c, 0.3);
  // lobes along the top and the face, lit caps toward the light
  const lit = new Path2D();
  const mid = new Path2D();
  for (let i = Math.floor(sp[0] / cell) - 1; i * cell < sp[1] + cell; i++) {
    const id = i * 7 + seed * 101;
    if (rnd(id, 6) < 0.3) continue;
    const x = (i + rnd(id, 1)) * cell;
    if (x < x0 + h * 0.15 || x > x1 - h * 0.15) continue;
    const ty = topY(x) + h * 0.06 * rnd(id, 7);
    const r = h * (0.08 + 0.22 * Math.pow(rnd(id, 2), 1.5)) * (1 - tr * 0.3) * (0.4 + 0.6 * endK(x));
    const rx = r * (1 + 0.6 * rnd(id, 8));
    lit.moveTo(x + rx, ty + r * 0.6);
    lit.ellipse(x, ty + r * 0.6, rx, r * (0.6 - tr * 0.2), rsym(id, 9) * 0.3, 0, TAU);
    if (rnd(id, 3) < 0.55) {
      const fy = lerp(ty + r * 1.4, y - r, rnd(id, 4));
      mid.moveTo(x + r * 0.9, fy);
      mid.ellipse(x + rsym(id, 5) * r, fy, r * 0.9, r * 0.7, 0, 0, TAU);
    }
  }
  c.fillStyle = css(mix(T.mid, T.back, 0.25), 0.9);
  c.fill(mid);
  c.fillStyle = css(T.front);
  c.fill(lit);
  if ((o.snow ?? 0) > 0.02) {
    c.beginPath();
    c.moveTo(sp[0], topY(sp[0]) + h * 0.12);
    for (let x = sp[0]; x <= sp[1] + 8; x += 8) c.lineTo(x, topY(x) - 2);
    for (let x = sp[1]; x >= sp[0] - 8; x -= 8) c.lineTo(x, topY(x) + h * (0.1 + 0.06 * fbm(x / 60, seed + 9, 2)));
    c.closePath();
    c.fillStyle = css(ntone(F, hex('#F4F7FA'), F.p, 0.9), o.snow ?? 0);
    c.fill();
  }
}

// ---- the meadow ------------------------------------------------------------------------------------------
export interface MeadowOpts extends PlantOpts {
  x0?: number;
  x1?: number;
  flowers?: number;
  tufts?: number; // how many tufts scattered over the slope (0..1, default 0.6)
}

/** A grassy slope: the land under top(x) from x0 to x1 down past the view's bottom, painted (lit at
 *  the crest, deeper lower, brush strokes of grass), with tufts and flowers scattered over it and a
 *  fringe of grass on its crest. Returns top as a function. */
export function meadow(F: Frame, top: Top, o: MeadowOpts = {}): (x: number) => number {
  const y = topF(top);
  const [l, , r, b] = F.view(F.p, 80);
  const x0 = Math.max(l, o.x0 ?? -1e9);
  const x1 = Math.min(r, o.x1 ?? 1e9);
  if (x1 <= x0) return y;
  const c = F.ctx;
  const T = tones(F, o);
  const seed = o.seed ?? 0;
  const step = Math.max(6, (x1 - x0) / 120);
  const pts: Pt[] = [];
  for (let x = x0; x <= x1 + step; x += step) pts.push([Math.min(x, x1), y(Math.min(x, x1))]);
  let yTop = 1e9;
  for (const q of pts) yTop = Math.min(yTop, q[1]);
  const bottom = Math.max(b, yTop + 200);
  const body = () => {
    c.beginPath();
    c.moveTo(pts[0][0], bottom);
    for (const q of pts) c.lineTo(q[0], q[1]);
    c.lineTo(pts[pts.length - 1][0], bottom);
    c.closePath();
  };
  body();
  const g = c.createLinearGradient(0, yTop, 0, bottom);
  g.addColorStop(0, css(mix(T.front, T.rim, T.back01 * 0.25)));
  g.addColorStop(0.35, css(T.mid));
  g.addColorStop(1, css(mix(T.mid, T.back, 0.6)));
  c.fillStyle = g;
  c.fill();
  c.save();
  body();
  c.clip();
  // brush strokes of grass: a cached tile laid over in two tones
  const tile = strokesTile(F, T, seed);
  c.globalAlpha = 0.55;
  c.fillStyle = c.createPattern(tile as CanvasImageSource, 'repeat') as CanvasPattern;
  const ox = Math.floor(x0 / 256) * 256;
  c.translate(ox, yTop);
  c.fillRect(x0 - ox - 2, -2, x1 - x0 + 4, bottom - yTop + 4);
  c.restore();
  body();
  texFill(c, 0.25);
  // tufts scattered over the slope, smaller toward the crest (the slope turns away there)
  const nt = o.tufts ?? 0.6;
  const h0 = o.h ?? 40;
  if (nt > 0.01) {
    const rows = 7;
    for (let k = rows - 1; k >= 0; k--) {
      const d = (k / (rows - 1)) ** 1.6;
      const off = 18 + d * (bottom - yTop) * 0.85;
      const hk = h0 * (0.45 + 0.9 * d);
      grass(F, x0, x1, (x) => y(x) + off + 20 * fbm(x / 180, seed + k, 2), {...o, h: hk, density: nt * 0.35,
        seed: seed + k * 7, depth: hk * 0.5, flowers: (o.flowers ?? 0) * 0.6});
    }
  }
  grass(F, x0, x1, y, {...o, h: h0 * 0.7, density: 1.3, seed: seed + 99, depth: h0 * 0.12});
  return y;
}

function strokesTile(F: Frame, T: Tones, seed: number): OffscreenCanvas | HTMLCanvasElement {
  const key = 'mead|' + seed + ck(T.back) + ck(T.front) + '@' + res(F);
  return memo(key, 256, 256, 1, (g) => {
    const R = mulberry32(seed * 77 + 3);
    g.lineCap = 'round';
    for (let i = 0; i < 520; i++) {
      const x = R() * 256;
      const y = R() * 256;
      const len = 5 + 12 * R();
      const lean = (R() - 0.4) * 0.6;
      g.strokeStyle = css(R() < 0.5 ? T.back : T.front, 0.25 + 0.35 * R());
      g.lineWidth = 1 + 1.6 * R();
      for (const dx of [0, -256, 256]) {
        for (const dy of [0, -256, 256]) {
          if ((x + dx < -20 || x + dx > 276) || (y + dy < -20 || y + dy > 276)) continue;
          g.beginPath();
          g.moveTo(x + dx, y + dy);
          g.quadraticCurveTo(x + dx + lean * len * 0.5, y + dy - len * 0.6, x + dx + lean * len, y + dy - len);
          g.stroke();
        }
      }
    }
  });
}
