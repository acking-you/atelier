/**
 * sets/build: the architecture every set is made of. Walls painted in the key light (a gradient
 * lighter at the top where the sky lights them, darker and warmed by the ground's bounce at the
 * foot, weathering: rain streaks, stains under sills, a darker plinth, moss at the base, a crack),
 * facades (a wall, its slab bands and its window grids, all their shadows), recessed doors, steps,
 * railings with their shadows, utility poles and catenary wires, street lamps, ground surfaces and
 * abstract sign marks (strokes, pills and dots: never words or numerals).
 *
 * Every function paints into the context it is given (`c`: F.ctx, or a cache tile inside
 * `cached`), in the world units of the current layer, with sizes in metres times `m` (100 at
 * parallax 1; a far layer passes less). Colours come through `surf` / `face` (sets/paint), so the
 * same plaster is warm cream in the dawn key and lilac in its shadow.
 *
 *   F.layer(1, () => {
 *     const c = F.ctx;
 *     wall(F, c, 100, 300, 900, 600, C('#EFE8DA'), {wear: 0.6, plinth: 50, eave: 60, seed: 3});
 *     const d = doorway(F, c, 400, 900, 110, 220, C('#8A5236'), {kind: 'wood2', canopy: true});
 *     const tops = pole(F, c, 1300, 900, {seed: 2});          // wire points
 *     wire(F, c, tops[1], [2300, 240], 40);
 *     streetLamp(F, c, 1700, 900, {});                        // lights at night
 *     road(F, c, -400, 2400, 900, 1080, {kind: 'asphalt', wet: 0.4});
 *   });
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, blob, clamp, css, lerp, mix, rnd, shade, smoothPoly} from '../core';
import {
  C, Ctx, Face, LAMP, M, Rect, WARM, ao, catenary, emit, face, faceW, glowAt, grad, handRect, look, mulc,
  polyline, rimCol, rimK, rr, rrect, shadow, sideFace, surf, visible,
} from './paint';
import {Grid, WinKind, gridRects, winPal, windows} from './windows';

// ---- walls -----------------------------------------------------------------------------------------
export interface WallOpts {
  face?: Face;
  m?: number;
  seed?: number;
  wear?: number; // 0..1 rain streaks from the top, stains under sills, mottling
  stains?: Rect[]; // windows whose sills drip
  plinth?: number; // height of a darker base course (world units)
  plinthCol?: RGB;
  moss?: number; // 0..1 at the foot
  cracks?: number; // hairline cracks
  eave?: number; // depth of an overhang just above the top (world units): its shadow band
  foot?: boolean; // contact shadow at the foot (default true)
  corners?: number; // occlusion at the left and right edges (inside corners)
  round?: number;
}

/** A painted wall face (see the header). Returns the share of the key it takes. */
export function wall(F: Frame, c: Ctx, x: number, y: number, w: number, h: number, base: RGB,
  o: WallOpts = {}): number {
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const wf = faceW(F, o.face ?? 'front');
  const k = look(F);
  const L = F.light;
  const mid = surf(F, base, wf);
  const top = shade(mix(mid, L.upper, 0.07), 0.03);
  const low = shade(mid, -0.05);
  c.beginPath();
  handRect(c, x, y, w, h, 0.006 * m, sd + 5, o.round ?? 0.03 * m);
  c.fillStyle = grad(c, 0, y, 0, y + h, [[0, css(top)], [0.5, css(mid)], [1, css(low)]]);
  c.fill();
  c.save();
  c.clip();
  // the key falls off across the face: a touch brighter toward the side it comes from
  if (k.direct > 0.3 && wf > 0.05) {
    const sx = k.side > 0 ? x + w : x;
    c.fillStyle = grad(c, sx, 0, k.side > 0 ? x : x + w, 0, [[0, css(mulc(base, k.key), 0.1 * k.direct)],
      [1, css(mulc(base, k.key), 0)]]);
    c.fillRect(x, y, w, h);
  }
  // the sunlit ground throws warm light up the foot of the wall
  const bnc = clamp(k.direct * 1.2 - 0.2) * (1 - F.fogw());
  if (bnc > 0.02) {
    const bh = Math.min(h, 1.6 * m);
    c.fillStyle = grad(c, 0, y + h, 0, y + h - bh, [[0, css(mulc(base, k.bounce), 0.16 * bnc)],
      [1, css(mulc(base, k.bounce), 0)]]);
    c.fillRect(x, y + h - bh, w, bh);
  }
  const wear = o.wear ?? 0;
  const dirt = shade(mix(mid, C('#6E6250'), 0.35), -0.12, 0.8);
  if (wear > 0) {
    // mottling: large soft patches a shade darker or lighter
    const nb = 3 + Math.floor((w / (4 * m)) * 2);
    for (let i = 0; i < nb; i++) {
      const bx = x + w * rnd(i, sd + 20);
      const by = y + h * rnd(i, sd + 21);
      const br = (0.8 + 1.8 * rnd(i, sd + 22)) * m;
      const g = c.createRadialGradient(bx, by, 0, bx, by, br);
      const col = rnd(i, sd + 23) < 0.65 ? dirt : shade(mid, 0.05);
      g.addColorStop(0, css(col, 0.07 * wear));
      g.addColorStop(1, css(col, 0));
      c.fillStyle = g;
      c.fillRect(bx - br, by - br, 2 * br, 2 * br);
    }
    // rain streaks from the top edge
    const ns = Math.round((w / (1.1 * m)) * wear);
    for (let i = 0; i < ns; i++) streak(c, x + w * rnd(i, sd + 24), y, (0.04 + 0.16 * rnd(i, sd + 25)) * m,
      (0.3 + 1.4 * rnd(i, sd + 26)) * m, dirt, 0.1 * wear);
    for (const r of o.stains ?? []) {
      const sy = r.y + r.h + 0.1 * m;
      if (rnd(r.x, sd + 27) < 0.75) streak(c, r.x + r.w * (0.05 + 0.2 * rnd(r.x, sd + 28)), sy, 0.12 * m,
        (0.4 + 0.9 * rnd(r.x, sd + 29)) * m, dirt, 0.13 * wear);
      if (rnd(r.x, sd + 30) < 0.6) streak(c, r.x + r.w * (0.7 + 0.25 * rnd(r.x, sd + 31)), sy, 0.08 * m,
        (0.3 + 0.7 * rnd(r.x, sd + 32)) * m, dirt, 0.1 * wear);
    }
  }
  // a darker base course with a hand-made top edge
  if (o.plinth) {
    const pc = surf(F, o.plinthCol ?? shade(base, -0.13, 0.85), wf);
    const py = y + h - o.plinth;
    c.beginPath();
    c.moveTo(x - m, y + h + m);
    const n = Math.max(2, Math.round(w / (0.5 * m)));
    for (let i = 0; i <= n; i++) c.lineTo(x + (w * i) / n, py + (rnd(i, sd + 33) - 0.5) * 0.025 * m);
    c.lineTo(x + w + m, y + h + m);
    c.closePath();
    c.fillStyle = grad(c, 0, py, 0, y + h, [[0, css(shade(pc, 0.02))], [1, css(shade(pc, -0.04))]]);
    c.fill();
    c.fillStyle = css(shade(pc, 0.07), 0.6);
    c.fillRect(x, py - 0.012 * m, w, 0.03 * m);
  }
  if (o.moss) {
    const nm = Math.round((w / (0.6 * m)) * o.moss);
    const mc = surf(F, C('#5E6B44'), wf * 0.7);
    for (let i = 0; i < nm; i++) {
      const u = rnd(i, sd + 34);
      const mx = x + w * (u < 0.3 ? u * 0.4 : u > 0.7 ? 1 - (1 - u) * 0.4 : u);
      const r0 = (0.08 + 0.3 * rnd(i, sd + 35)) * m;
      const g = c.createRadialGradient(mx, y + h, 0, mx, y + h, r0 * 1.6);
      g.addColorStop(0, css(mc, 0.32 * o.moss));
      g.addColorStop(1, css(mc, 0));
      c.fillStyle = g;
      c.fillRect(mx - r0 * 1.6, y + h - r0 * 1.6, r0 * 3.2, r0 * 1.6);
    }
  }
  for (let i = 0; i < (o.cracks ?? 0); i++) {
    const P: Pt[] = [];
    let cx = x + w * (0.1 + 0.8 * rnd(i, sd + 36));
    let cy = y + h * (0.05 + 0.5 * rnd(i, sd + 37));
    for (let s = 0; s < 6; s++) {
      P.push([cx, cy]);
      cx += (rnd(s + i * 9, sd + 38) - 0.5) * 0.22 * m;
      cy += (0.08 + 0.14 * rnd(s + i * 9, sd + 39)) * m;
    }
    c.beginPath();
    polyline(c, P);
    c.strokeStyle = css(shade(mid, -0.22), 0.4);
    c.lineWidth = 0.012 * m;
    c.lineCap = 'round';
    c.stroke();
  }
  c.restore();
  const R = {x, y, w, h};
  // the key's edge light on the side it comes from (and the top when nothing overhangs it)
  const rk = rimK(F) * (o.face === undefined || o.face === 'front' || o.face === 'sun' ? 1 : 0);
  if (rk > 0.02) {
    const rc = rimCol(F);
    const rw = Math.min(w * 0.08, 0.12 * m);
    const ex = k.side > 0 ? x + w : x;
    c.fillStyle = grad(c, ex, 0, ex - k.side * rw, 0, [[0, css(rc, 0.75 * rk)], [0.35, css(rc, 0.3 * rk)], [1, css(rc, 0)]]);
    c.fillRect(Math.min(ex, ex - k.side * rw), y, rw, h);
    if (!o.eave) {
      c.fillStyle = grad(c, 0, y, 0, y + rw * 0.7, [[0, css(rc, 0.6 * rk)], [1, css(rc, 0)]]);
      c.fillRect(x, y, w, rw * 0.7);
    }
  }
  if (o.eave && o.eave > 0) {
    const e = o.eave;
    shadow(F, c, wf, R, (p) => {
      p.moveTo(x - m, y - m);
      p.lineTo(x + w + m, y - m);
      p.lineTo(x + w + m, y + k.sdy * e);
      p.lineTo(x - m, y + k.sdy * e);
      p.closePath();
    }, e * (0.08 + 0.4 * k.soft));
    ao(F, c, R, 'top', Math.min(h * 0.4, 0.5 * m), 0.3);
  }
  if (o.foot !== false) ao(F, c, R, 'bottom', Math.min(h * 0.3, 0.35 * m), 0.32);
  if (o.corners) {
    ao(F, c, R, 'left', 0.3 * m, 0.18 * o.corners);
    ao(F, c, R, 'right', 0.3 * m, 0.18 * o.corners);
  }
  return wf;
}

function streak(c: Ctx, x: number, y: number, w: number, h: number, col: RGB, a: number): void {
  c.fillStyle = grad(c, 0, y, 0, y + h, [[0, css(col, a)], [0.6, css(col, a * 0.45)], [1, css(col, 0)]]);
  c.beginPath();
  c.moveTo(x - w / 2, y);
  c.lineTo(x + w / 2, y);
  c.quadraticCurveTo(x + w * 0.4, y + h * 0.7, x + w * 0.1, y + h);
  c.lineTo(x - w * 0.15, y + h);
  c.quadraticCurveTo(x - w * 0.45, y + h * 0.6, x - w / 2, y);
  c.fill();
}

// ---- facades -----------------------------------------------------------------------------------------
export interface Band {
  y: number; // top of the band (world units)
  h: number;
  col?: RGB;
  depth?: number; // how far it stands out (its shadow), default h
}

export interface FacadeSpec extends WallOpts {
  x: number; y: number; w: number; h: number;
  base: RGB;
  grids?: Grid[];
  kind?: WinKind; // the window palette (default the first grid's kind)
  bands?: Band[]; // slab edges and string courses along the whole width
}

/** A wall with its bands and windows (one cached picture in most sets). Returns the window rects
 *  of each grid. */
export function facade(F: Frame, c: Ctx, s: FacadeSpec): Rect[][] {
  const m = s.m ?? M;
  const grids = s.grids ?? [];
  const stains = grids.flatMap((g) => gridRects(g));
  const wf = wall(F, c, s.x, s.y, s.w, s.h, s.base, {...s, stains: s.stains ?? stains});
  const k = look(F);
  for (const b of s.bands ?? []) {
    const bc = surf(F, b.col ?? shade(s.base, -0.03), wf);
    c.fillStyle = grad(c, 0, b.y, 0, b.y + b.h, [[0, css(surf(F, b.col ?? s.base, faceW(F, 'top')))],
      [0.25, css(bc)], [1, css(shade(bc, -0.04))]]);
    c.fillRect(s.x, b.y, s.w, b.h);
    const d = b.depth ?? b.h;
    shadow(F, c, wf, {x: s.x, y: b.y + b.h, w: s.w, h: s.y + s.h - b.y - b.h}, (p) =>
      p.rect(s.x - m, b.y + b.h, s.w + 2 * m, k.sdy * d), d * (0.08 + 0.4 * k.soft));
  }
  const P = winPal(F, s.kind ?? grids[0]?.kind ?? 'home', s.face ?? 'front', m);
  const R = {x: s.x, y: s.y, w: s.w, h: s.h};
  return grids.map((g) => windows(F, c, g, P, R));
}

// ---- doors ---------------------------------------------------------------------------------------------
export interface DoorOpts {
  kind?: 'wood' | 'wood2' | 'red2' | 'metal' | 'glass';
  open?: number; // 0 shut ... 1 the leaf swung right in
  lit?: number; // how lit the room behind is at night
  inside?: RGB; // the room behind by day
  frame?: RGB; // the surround
  m?: number;
  seed?: number;
  canopy?: boolean;
  step?: boolean;
  depth?: number;
}

/** A recessed doorway, bottom at yB (see DoorOpts). Returns the opening. */
export function doorway(F: Frame, c: Ctx, x: number, yB: number, w: number, h: number, base: RGB,
  o: DoorOpts = {}): Rect {
  const m = o.m ?? M;
  const k = look(F);
  const kind = o.kind ?? 'wood';
  const y = yB - h;
  const wf = faceW(F, 'front');
  const d = o.depth ?? 0.22 * m;
  const sur = o.frame ?? C('#D8D2C6');
  // the surround
  c.fillStyle = css(surf(F, sur, wf));
  c.beginPath();
  rr(c, x - 0.12 * m, y - 0.12 * m, w + 0.24 * m, h + 0.12 * m, 0.03 * m);
  c.fill();
  c.fillStyle = css(surf(F, sur, faceW(F, 'top')));
  c.fillRect(x - 0.12 * m, y - 0.12 * m, w + 0.24 * m, 0.035 * m);
  // the room behind
  const inside = o.inside ?? C('#3A3236');
  const lit = (o.lit ?? 0) * k.night;
  const inCol = mix(surf(F, inside, 0.1), emit(F, WARM), lit);
  c.fillStyle = grad(c, 0, y, 0, yB, [[0, css(shade(inCol, -0.04))], [1, css(inCol)]]);
  c.fillRect(x, y, w, h);
  const open = clamp(o.open ?? 0);
  const leaves = kind === 'wood2' || kind === 'red2' || kind === 'glass' ? 2 : 1;
  const lw = w / leaves;
  for (let i = 0; i < leaves; i++) {
    // an open leaf swings in: it narrows toward its hinge (the outer edge)
    const hingeL = i === 0;
    const ww = lw * (1 - 0.82 * open);
    const lx = hingeL ? x : x + w - ww;
    leaf(F, c, lx, y, ww, h, base, kind, m, o.seed ?? 0, i, open);
  }
  // the recess: lintel and jamb shadow
  shadow(F, c, wf, {x, y, w, h}, (p) => {
    p.rect(x - m, y - m, w + 2 * m, m + k.sdy * d);
    const jx = k.sdx < 0 ? x + w : x;
    p.moveTo(jx, y);
    p.lineTo(jx + k.sdx * d, y + k.sdy * d);
    p.lineTo(jx + k.sdx * d, yB);
    p.lineTo(jx, yB);
    p.closePath();
  }, d * (0.1 + 0.4 * k.soft));
  ao(F, c, {x, y, w, h}, 'top', 0.25 * m, 0.25);
  if (lit > 0.02) glowAt(c, x + w / 2, yB, w * 1.2, emit(F, WARM), 0.3 * lit, 0.35);
  if (o.canopy) {
    const cw = w + 0.9 * m;
    const cx = x - 0.45 * m;
    const cy = y - 0.42 * m;
    const cd = 0.7 * m;
    shadow(F, c, wf, null, (p) => {
      p.moveTo(cx, cy + 0.14 * m);
      p.lineTo(cx + cw, cy + 0.14 * m);
      p.lineTo(cx + cw + k.sdx * cd, cy + 0.14 * m + k.sdy * cd);
      p.lineTo(cx + k.sdx * cd, cy + 0.14 * m + k.sdy * cd);
      p.closePath();
    }, cd * (0.08 + 0.4 * k.soft));
    c.fillStyle = css(surf(F, sur, wf * 0.9));
    c.beginPath();
    rr(c, cx, cy, cw, 0.15 * m, 0.03 * m);
    c.fill();
    c.fillStyle = css(surf(F, sur, faceW(F, 'top')));
    c.fillRect(cx, cy, cw, 0.04 * m);
  }
  if (o.step !== false) {
    c.fillStyle = css(surf(F, C('#B7B0A4'), wf));
    c.beginPath();
    rr(c, x - 0.2 * m, yB - 0.13 * m, w + 0.4 * m, 0.16 * m, 0.03 * m);
    c.fill();
    c.fillStyle = css(surf(F, C('#C9C2B6'), faceW(F, 'top')));
    c.fillRect(x - 0.18 * m, yB - 0.13 * m, w + 0.36 * m, 0.04 * m);
  }
  return {x, y, w, h};
}

function leaf(F: Frame, c: Ctx, x: number, y: number, w: number, h: number, base: RGB, kind: string, m: number,
  seed: number, i: number, open: number): void {
  const wf = faceW(F, 'front') * (1 - open * 0.6);
  const col = surf(F, base, wf);
  if (kind === 'glass') {
    const P = winPal(F, 'shop', 'front', m);
    c.fillStyle = css(surf(F, C('#9AA2A8'), wf));
    c.fillRect(x, y, w, h);
    c.fillStyle = grad(c, x, y, x + w * 0.4, y + h, [[0, css(P.sky[0])], [0.5, css(P.sky[1])], [1, css(P.deep)]]);
    c.fillRect(x + 0.06 * m, y + 0.06 * m, w - 0.12 * m, h - 0.12 * m);
    c.fillStyle = css(surf(F, C('#C9CED2'), wf));
    c.fillRect(i === 0 ? x + w - 0.1 * m : x + 0.04 * m, y + h * 0.45, 0.06 * m, h * 0.2);
    return;
  }
  c.fillStyle = grad(c, 0, y, 0, y + h, [[0, css(shade(col, 0.02))], [1, css(shade(col, -0.03))]]);
  c.fillRect(x, y, w, h);
  if (w < 0.25 * m) return;
  // two raised panels: lit on their top and key-side edges, shaded on the others
  const lit = css(surf(F, shade(base, 0.08), Math.min(1, wf + 0.3)));
  const dk = css(shade(col, -0.1));
  const k = look(F);
  const panels: Array<[number, number]> = kind === 'metal' ? [[0.08, 0.84]] : [[0.07, 0.36], [0.5, 0.42]];
  for (const [py, ph] of panels) {
    const px = x + w * 0.14;
    const pw = w * 0.72;
    const yy = y + h * py;
    const hh = h * ph;
    const e = 0.025 * m;
    c.fillStyle = dk;
    c.fillRect(px, yy, pw, hh);
    c.fillStyle = css(shade(col, -0.03));
    c.fillRect(px + e, yy + e, pw - 2 * e, hh - 2 * e);
    c.fillStyle = lit;
    c.fillRect(px, yy, pw, e * 0.8);
    c.fillRect(k.side < 0 ? px : px + pw - e * 0.8, yy, e * 0.8, hh);
  }
  if (kind === 'red2') {
    // rows of gilded studs and a ring on each leaf
    c.fillStyle = css(surf(F, C('#E2B65A'), Math.min(1, wf + 0.25)));
    for (let r = 0; r < 5; r++) {
      for (let s = 0; s < 3; s++) {
        c.beginPath();
        c.arc(x + w * (0.28 + s * 0.22), y + h * (0.12 + r * 0.075), 0.022 * m, 0, TAU);
        c.fill();
      }
    }
    const rx = i === 0 ? x + w * 0.84 : x + w * 0.16;
    c.beginPath();
    c.arc(rx, y + h * 0.53, 0.06 * m, 0, TAU);
    c.fill();
    c.strokeStyle = css(surf(F, C('#C99A40'), wf));
    c.lineWidth = 0.018 * m;
    c.beginPath();
    c.arc(rx, y + h * 0.53 + 0.09 * m, 0.06 * m, 0, TAU);
    c.stroke();
  } else {
    c.fillStyle = css(surf(F, C('#C9A65A'), Math.min(1, wf + 0.3)));
    c.beginPath();
    c.arc(i === 0 ? x + w * 0.88 : x + w * 0.12, y + h * 0.52, 0.03 * m, 0, TAU);
    c.fill();
  }
  void rnd(seed, i);
}

// ---- steps and railings ----------------------------------------------------------------------------------
/** A flight of n steps rising from yB, each `rise` high, narrowing by `inset` a step. Returns the
 *  middle of the top tread's front edge. */
export function steps(F: Frame, c: Ctx, x: number, yB: number, w: number, n: number, rise: number, base: RGB,
  o: {inset?: number; m?: number} = {}): Pt {
  const m = o.m ?? M;
  const inset = o.inset ?? 0;
  const wf = faceW(F, 'front');
  const wt = faceW(F, 'top');
  for (let i = 0; i < n; i++) {
    const yy = yB - (i + 1) * rise;
    const xi = x + inset * i;
    const wi = w - 2 * inset * i;
    c.fillStyle = grad(c, 0, yy, 0, yy + rise, [[0, css(surf(F, base, wf * 0.85))], [1, css(surf(F, base, wf))]]);
    c.beginPath();
    rr(c, xi, yy, wi, rise, rise * 0.08);
    c.fill();
    c.fillStyle = css(surf(F, shade(base, 0.04), wt));
    c.fillRect(xi + rise * 0.05, yy, wi - rise * 0.1, Math.max(0.8 / F.px(), rise * 0.16));
    c.fillStyle = css(F.light.line, 0.12);
    c.fillRect(xi, yy + rise * 0.16, wi, rise * 0.12);
  }
  ao(F, c, {x, y: yB - rise * n, w, h: rise * n}, 'bottom', 0.12 * m, 0.25);
  return [x + w / 2, yB - n * rise];
}

export interface RailOpts {
  gap?: number; // post spacing (varied a little)
  bars?: number; // balusters per bay (0: rails only)
  w?: number; // bar width
  seed?: number;
  /** Cast the railing's shadow onto this face (a wall `depth` units behind it). */
  onto?: {r: Rect; depth: number};
  m?: number;
}

/** A metal railing from x0 to x1, top at yTop, h high. Returns the top rail's ends. */
export function railing(F: Frame, c: Ctx, x0: number, x1: number, yTop: number, h: number, base: RGB,
  o: RailOpts = {}): [Pt, Pt] {
  const m = o.m ?? M;
  const bw = o.w ?? Math.max(0.035 * m, 0.8 / F.px());
  const k = look(F);
  const gap = o.gap ?? 1.6 * m;
  const n = Math.max(1, Math.round((x1 - x0) / gap));
  const bars = o.bars ?? 0;
  const shape = (p: Path2D | Ctx, dx: number, dy: number) => {
    p.rect(x0 + dx, yTop + h * 0.5 + dy, x1 - x0, bw * 0.8);
    p.rect(x0 + dx, yTop + h - bw + dy, x1 - x0, bw * 0.8);
    for (let i = 0; i <= n; i++) {
      const px = lerp(x0, x1, i / n) + (i > 0 && i < n ? (rnd(i, (o.seed ?? 0) + 1) - 0.5) * gap * 0.06 : 0);
      p.rect(px - bw * 0.6 + dx, yTop + dy, bw * 1.2, h);
      if (i < n) {
        for (let b = 1; b <= bars; b++) {
          const bx = lerp(px, lerp(x0, x1, (i + 1) / n), b / (bars + 1));
          p.rect(bx - bw * 0.25 + dx, yTop + bw + dy, bw * 0.5, h - bw);
        }
      }
    }
    p.rect(x0 + dx, yTop - bw * 0.3 + dy, x1 - x0, bw * 1.2);
  };
  if (o.onto) {
    const dd = o.onto.depth;
    shadow(F, c, faceW(F, 'front'), o.onto.r, (p) => shape(p, k.sdx * dd, k.sdy * dd), dd * (0.05 + 0.3 * k.soft));
  }
  c.beginPath();
  shape(c, 0, 0);
  c.fillStyle = css(surf(F, base, faceW(F, 'front') * 0.85));
  c.fill();
  c.fillStyle = css(surf(F, shade(base, 0.08), faceW(F, 'top')));
  c.fillRect(x0, yTop - bw * 0.3, x1 - x0, bw * 0.45);
  return [[x0, yTop], [x1, yTop]];
}

// ---- poles, wires, lamps --------------------------------------------------------------------------------------
export interface PoleOpts {m?: number; h?: number; seed?: number; arms?: number; lean?: number; posters?: boolean}

/** A concrete utility pole (tapered, a touch off vertical, notices pasted on it, a cast shadow along
 *  the ground). Returns the points where wires hang: [top, arm ends...]. */
export function pole(F: Frame, c: Ctx, x: number, yG: number, o: PoleOpts = {}): Pt[] {
  const m = o.m ?? M;
  const h = (o.h ?? 8.5) * m;
  const sd = o.seed ?? 0;
  const k = look(F);
  const lean = (o.lean ?? (rnd(sd, 31) - 0.5) * 1.2) * (Math.PI / 180);
  const top: Pt = [x + h * Math.sin(lean), yG - h * Math.cos(lean)];
  const wB = 0.28 * m;
  const wT = 0.16 * m;
  // its shadow on the ground, away from the key
  if (k.direct > 0.3) {
    const len = h * (0.35 + 0.6 * (1 - k.alt));
    c.fillStyle = css(F.light.line, 0.16 * k.direct * (1 - F.fogw()));
    c.beginPath();
    c.moveTo(x - wB * 0.6, yG);
    c.lineTo(x + Math.sign(k.sdx) * len, yG + 0.12 * m);
    c.lineTo(x + Math.sign(k.sdx) * len, yG + 0.18 * m);
    c.lineTo(x + wB * 0.6, yG + 0.08 * m);
    c.fill();
  }
  const base = C('#B9B4A8');
  const lit = surf(F, base, faceW(F, 'sun'));
  const dk = surf(F, base, faceW(F, 'away'));
  const fr = surf(F, base, faceW(F, 'front'));
  c.beginPath();
  c.moveTo(x - wB / 2, yG + 0.05 * m);
  c.lineTo(top[0] - wT / 2, top[1]);
  c.quadraticCurveTo(top[0], top[1] - 0.06 * m, top[0] + wT / 2, top[1]);
  c.lineTo(x + wB / 2, yG + 0.05 * m);
  c.closePath();
  const L = k.side < 0 ? lit : dk;
  const R = k.side < 0 ? dk : lit;
  c.fillStyle = grad(c, x - wB / 2, 0, x + wB / 2, 0, [[0, css(L)], [0.45, css(fr)], [1, css(R)]]);
  c.fill();
  // rings of joints, pasted notices, a blank plate
  c.fillStyle = css(shade(fr, -0.08), 0.5);
  c.fillRect(x - wB * 0.48, yG - 1.0 * m, wB * 0.96, 0.03 * m);
  if (o.posters !== false) {
    const np = Math.floor(rnd(sd, 40) * 4);
    for (let i = 0; i < np; i++) {
      const py = yG - (1.2 + 0.9 * rnd(i, sd + 41)) * m;
      const pw = wB * (0.55 + 0.3 * rnd(i, sd + 42));
      const pc = surf(F, C(rnd(i, sd + 43) < 0.6 ? '#F1EEE4' : '#F2E0A0'), faceW(F, 'front'));
      c.save();
      c.translate(x + (rnd(i, sd + 44) - 0.5) * wB * 0.2, py);
      c.rotate((rnd(i, sd + 45) - 0.5) * 0.12);
      c.fillStyle = css(pc, 0.92);
      c.fillRect(-pw / 2, 0, pw, pw * 1.3);
      marks(c, -pw * 0.38, pw * 0.15, pw * 0.76, pw * 0.25, css(shade(pc, -0.35), 0.6), sd + i, 2);
      c.restore();
    }
  }
  const out: Pt[] = [top];
  const arms = o.arms ?? 1;
  const arm = surf(F, C('#7E7C76'), faceW(F, 'front'));
  const ins = surf(F, C('#EDEBE4'), faceW(F, 'sun'));
  for (let a = 0; a < arms; a++) {
    const ay = top[1] + (0.38 + a * 0.75) * m;
    const ax = top[0] + (ay - top[1]) * Math.tan(-lean);
    const aw = (1.6 - a * 0.3) * m;
    const tilt = (rnd(a, sd + 46) - 0.5) * 0.04;
    c.save();
    c.translate(ax, ay);
    c.rotate(tilt);
    c.fillStyle = css(arm);
    c.beginPath();
    rr(c, -aw / 2, -0.05 * m, aw, 0.1 * m, 0.02 * m);
    c.fill();
    for (const u of [-0.44, -0.15, 0.44]) {
      if (u === -0.15 && rnd(a, sd + 47) < 0.5) continue;
      c.fillStyle = css(ins);
      c.beginPath();
      rr(c, u * aw - 0.04 * m, -0.2 * m, 0.08 * m, 0.15 * m, 0.03 * m);
      c.fill();
    }
    c.restore();
    for (const u of [-0.44, 0.44]) out.push([ax + u * aw, ay - 0.18 * m + u * aw * tilt]);
  }
  if (rnd(sd, 48) < 0.25) {
    // a transformer drum
    const ty = top[1] + 2.0 * m;
    c.fillStyle = grad(c, x - 0.3 * m, 0, x + 0.3 * m, 0, [[0, css(surf(F, C('#8E979A'), faceW(F, k.side < 0 ? 'sun' : 'away')))],
      [1, css(surf(F, C('#8E979A'), faceW(F, k.side < 0 ? 'away' : 'sun')))]]);
    c.beginPath();
    rr(c, top[0] - 0.3 * m + 0.25 * m, ty, 0.5 * m, 0.7 * m, 0.1 * m);
    c.fill();
  }
  return out;
}

/** A hanging wire (a catenary) from a to b dipping `sag` below its chord. */
export function wire(F: Frame, c: Ctx, a: Pt, b: Pt, sag: number, o: {w?: number; alpha?: number} = {}): void {
  c.beginPath();
  polyline(c, catenary(a, b, sag, 24));
  c.lineWidth = o.w ?? Math.max(1.1 / F.px(), 0.018 * M * F.p);
  c.strokeStyle = css(mix(surf(F, C('#2E2E33'), 0.2), F.light.fog, F.fogw() * 0.6), o.alpha ?? 0.85);
  c.lineCap = 'round';
  c.stroke();
}

/** Wires between consecutive poles' attach points (each pole the array from `pole`). */
export function wires(F: Frame, c: Ctx, poles: Pt[][], sagK = 0.045, seed = 0): void {
  for (let i = 0; i + 1 < poles.length; i++) {
    const A = poles[i];
    const B = poles[i + 1];
    const n = Math.min(A.length, B.length);
    for (let j = 1; j < n; j++) {
      const span = Math.hypot(B[j][0] - A[j][0], B[j][1] - A[j][1]);
      wire(F, c, A[j], B[j], span * sagK * (0.8 + 0.4 * rnd(i * 7 + j, seed + 40)));
    }
    // a lower phone line from the tops, sagging more
    const span = Math.abs(B[0][0] - A[0][0]);
    wire(F, c, [A[0][0], A[0][1] + 1.6 * M * F.p * 0.5], [B[0][0], B[0][1] + 1.6 * M * F.p * 0.5], span * sagK * 1.5);
  }
}

export interface LampOpts {m?: number; h?: number; dir?: -1 | 1; on?: number; col?: RGB; kind?: 'arm' | 'post'; cone?: boolean}

/** A street lamp; returns the lamp head. Lights at night (glow, a soft cone, a pool on the ground). */
export function streetLamp(F: Frame, c: Ctx, x: number, yG: number, o: LampOpts = {}): Pt {
  const m = o.m ?? M;
  const h = (o.h ?? 6) * m;
  const d = o.dir ?? 1;
  const k = look(F);
  const base = C('#5D6670');
  const post = (w0: number, w1: number) => {
    c.beginPath();
    c.moveTo(x - w0 / 2, yG);
    c.lineTo(x - w1 / 2, yG - h);
    c.lineTo(x + w1 / 2, yG - h);
    c.lineTo(x + w0 / 2, yG);
    c.closePath();
    c.fillStyle = grad(c, x - w0 / 2, 0, x + w0 / 2, 0, [[0, css(surf(F, base, faceW(F, sideFace(F, -1))))],
      [1, css(surf(F, base, faceW(F, sideFace(F, 1))))]]);
    c.fill();
  };
  post(0.16 * m, 0.1 * m);
  c.fillStyle = css(surf(F, base, faceW(F, 'front')));
  c.beginPath();
  rr(c, x - 0.14 * m, yG - 0.55 * m, 0.28 * m, 0.55 * m, 0.04 * m);
  c.fill();
  let head: Pt;
  if (o.kind === 'post') {
    head = [x, yG - h - 0.25 * m];
    c.fillStyle = css(surf(F, C('#EDEBE6'), faceW(F, 'front')));
    c.beginPath();
    c.arc(head[0], head[1], 0.24 * m, 0, TAU);
    c.fill();
  } else {
    c.beginPath();
    c.moveTo(x, yG - h + 0.05 * m);
    c.quadraticCurveTo(x, yG - h - 0.55 * m, x + d * 1.0 * m, yG - h - 0.5 * m);
    c.lineWidth = 0.09 * m;
    c.strokeStyle = css(surf(F, base, faceW(F, 'front')));
    c.lineCap = 'round';
    c.stroke();
    head = [x + d * 1.15 * m, yG - h - 0.42 * m];
    c.fillStyle = css(surf(F, base, faceW(F, 'top')));
    c.beginPath();
    rr(c, head[0] - 0.36 * m, head[1] - 0.13 * m, 0.72 * m, 0.17 * m, 0.07 * m);
    c.fill();
  }
  const on = clamp((o.on ?? 1) * k.night);
  const col = emit(F, o.col ?? LAMP);
  if (o.kind !== 'post') {
    c.fillStyle = css(mix(surf(F, C('#D8D6CE'), 0.6), mix(col, [1, 1, 1], 0.5), on));
    c.beginPath();
    rr(c, head[0] - 0.28 * m, head[1] + 0.02 * m, 0.56 * m, 0.07 * m, 0.03 * m);
    c.fill();
  }
  if (on > 0.01) {
    if (o.cone !== false && o.kind !== 'post') {
      c.save();
      c.globalCompositeOperation = 'lighter';
      const g = c.createLinearGradient(0, head[1], 0, yG);
      g.addColorStop(0, css(col, 0.16 * on));
      g.addColorStop(1, css(col, 0.02 * on));
      c.fillStyle = g;
      c.beginPath();
      c.moveTo(head[0] - 0.25 * m, head[1] + 0.05 * m);
      c.lineTo(head[0] + 0.25 * m, head[1] + 0.05 * m);
      c.lineTo(head[0] + 1.9 * m, yG);
      c.lineTo(head[0] - 1.9 * m, yG);
      c.closePath();
      c.fill();
      c.restore();
    }
    glowAt(c, head[0], head[1] + 0.06 * m, 0.55 * m, mix(col, [1, 1, 1], 0.4), 0.85 * on);
    glowAt(c, head[0], head[1] + 0.06 * m, 1.9 * m, col, 0.4 * on);
    glowAt(c, head[0], yG + 0.1 * m, 2.8 * m, col, 0.32 * on, 0.2);
  }
  return head;
}

// ---- grounds -------------------------------------------------------------------------------------------------
export interface RoadOpts {
  kind?: 'asphalt' | 'earth' | 'concrete' | 'tiles';
  wet?: number; // 0..1 puddles and a sheen
  seed?: number;
  m?: number;
  lines?: boolean; // lane markings (asphalt)
  kerb?: boolean; // a kerb along the far edge
  base?: RGB;
}

/** A ground surface seen from the side, from its far edge yF to its near edge yN (texture grows
 *  toward the camera): asphalt with patches and lane lines, packed earth with ruts and pebbles,
 *  concrete slabs or paving tiles; puddles reflecting the sky when wet. Drawn live (cheap). */
export function road(F: Frame, c: Ctx, x0: number, x1: number, yF: number, yN: number, o: RoadOpts = {}): void {
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const kind = o.kind ?? 'asphalt';
  const base = o.base ?? C(kind === 'earth' ? '#C8B08A' : kind === 'concrete' ? '#BDB8AE' : kind === 'tiles' ? '#C9BFB0' : '#6E6E72');
  const wt = faceW(F, 'top');
  const k = look(F);
  const L = F.light;
  const far = surf(F, base, wt * 0.85);
  const near = surf(F, shade(base, -0.03), wt);
  c.fillStyle = grad(c, 0, yF, 0, yN, [[0, css(mix(far, L.horizon, 0.12))], [1, css(near)]]);
  c.fillRect(x0, yF, x1 - x0, yN - yF);
  const [vl, , vr] = F.view(F.p, 60);
  const a = Math.max(x0, vl);
  const b = Math.min(x1, vr);
  if (b <= a) return;
  const D = yN - yF;
  const sz = (u: number) => lerp(0.45, 1.25, u);
  // patches and texture: soft blotches, then small marks (pebbles, cracks, tar seams)
  const step = 2.2 * m;
  for (let i = Math.floor(a / step) - 1; i * step < b + step; i++) {
    const u = rnd(i, sd + 1);
    const px = i * step + rnd(i, sd + 2) * step;
    const py = yF + D * u;
    const rx = (0.8 + 1.6 * rnd(i, sd + 3)) * m * sz(u);
    c.fillStyle = css(shade(near, rnd(i, sd + 4) < 0.5 ? -0.035 : 0.03), 0.35);
    c.beginPath();
    c.ellipse(px, py, rx, rx * 0.16 * (D / (3 * m)), 0, 0, TAU);
    c.fill();
  }
  const fine = kind === 'earth' ? 0.32 * m : 0.55 * m;
  for (let i = Math.floor(a / fine); i * fine < b; i++) {
    const u = Math.pow(rnd(i, sd + 5), 0.8);
    const px = i * fine + rnd(i, sd + 6) * fine;
    const py = yF + D * u;
    const s = sz(u) * m;
    const r = rnd(i, sd + 7);
    if (kind === 'earth') {
      c.fillStyle = css(r < 0.5 ? shade(near, -0.08) : shade(near, 0.06), 0.7);
      c.beginPath();
      c.ellipse(px, py, (0.02 + 0.05 * rnd(i, sd + 8)) * s, (0.012 + 0.02 * rnd(i, sd + 9)) * s, 0, 0, TAU);
      c.fill();
    } else if (r < 0.3) {
      c.fillStyle = css(shade(near, -0.07), 0.45);
      c.fillRect(px, py, (0.2 + 0.6 * rnd(i, sd + 10)) * s, Math.max(0.8 / F.px(), 0.012 * s));
    }
  }
  if (kind === 'earth') {
    // two worn wheel ruts, slightly darker and smoother
    for (const v of [0.34, 0.68]) {
      const y = yF + D * v;
      const hh = D * 0.1 * sz(v);
      c.fillStyle = grad(c, 0, y, 0, y + hh, [[0, css(shade(near, -0.05), 0)], [0.5, css(shade(near, -0.05), 0.5)],
        [1, css(shade(near, -0.05), 0)]]);
      c.fillRect(a, y, b - a, hh);
    }
  }
  if (kind === 'concrete' || kind === 'tiles') {
    const pitch = (kind === 'tiles' ? 0.6 : 3.2) * m;
    c.fillStyle = css(shade(near, -0.09), 0.5);
    for (let i = Math.floor(a / pitch); i * pitch < b; i++) {
      const jx = i * pitch + (rnd(i, sd + 11) - 0.5) * pitch * 0.04;
      c.beginPath();
      c.moveTo(jx - pitch * 0.15, yF);
      c.lineTo(jx + pitch * 0.35, yN);
      c.lineTo(jx + pitch * 0.35 + Math.max(1 / F.px(), 0.02 * m), yN);
      c.lineTo(jx - pitch * 0.15 + Math.max(0.6 / F.px(), 0.01 * m), yF);
      c.fill();
    }
    if (kind === 'tiles') for (let r = 1; r < 5; r++) c.fillRect(a, yF + D * Math.pow(r / 5, 1.2), b - a, Math.max(0.6 / F.px(), 0.012 * m));
  }
  if (kind === 'asphalt' && o.lines !== false) {
    const ly = yF + D * 0.5;
    const dash = 3 * m;
    c.fillStyle = css(surf(F, C('#E8E4D8'), wt), 0.8);
    for (let i = Math.floor(a / (2 * dash)); i * 2 * dash < b; i++) c.fillRect(i * 2 * dash, ly, dash, 0.07 * m);
  }
  if (o.kerb) {
    c.fillStyle = css(surf(F, C('#C9C4BA'), faceW(F, 'front')));
    c.fillRect(x0, yF - 0.12 * m, x1 - x0, 0.14 * m);
    c.fillStyle = css(surf(F, C('#D9D4CA'), wt));
    c.fillRect(x0, yF - 0.12 * m, x1 - x0, 0.04 * m);
  }
  const wet = o.wet ?? 0;
  if (wet > 0) {
    const sky = [mix(mix(L.upper, L.zenith, 0.3), near, 0.35), mix(L.horizon, near, 0.45)] as const;
    const n = Math.round(((b - a) / (5 * m)) * wet) + 1;
    for (let i = 0; i < n; i++) {
      const u = 0.15 + 0.8 * rnd(i, sd + 20);
      const px = a + (b - a) * rnd(i, sd + 21);
      const py = yF + D * u;
      const rx = (0.6 + 1.4 * rnd(i, sd + 22)) * m * sz(u);
      const ry = rx * 0.12 * (D / (3 * m) + 0.3);
      // wet earth round the edge, the sky in the middle (darker where it reflects the ground beyond)
      const B = blob(px, py, rx * 1.15, ry * 1.5, i + sd, 0.25, 24);
      smoothPoly(c, B);
      c.fillStyle = css(shade(near, -0.05), 0.4);
      c.fill();
      const B2 = blob(px, py, rx, ry, i + sd + 7, 0.3, 24);
      smoothPoly(c, B2);
      c.fillStyle = grad(c, 0, py - ry, 0, py + ry, [[0, css(sky[1], 0.85)], [1, css(sky[0], 0.9)]]);
      c.fill();
      c.fillStyle = css(mix(L.key, [1, 1, 1], 0.3), 0.12 + 0.1 * k.direct);
      c.fillRect(px - rx * 0.5, py - ry * 0.15, rx * 0.7, Math.max(0.7 / F.px(), ry * 0.12));
    }
    if (k.night > 0.5) {
      c.fillStyle = css(L.horizon, 0.06 * wet);
      c.fillRect(a, yF, b - a, D);
    }
  }
}

// ---- signs ---------------------------------------------------------------------------------------------------
/** Abstract sign marks inside (x, y, w, h): `n` pills of different lengths in one row (two when
 *  the box is tall), sometimes led by a round dot: they read as lettering, never as words or digits. */
export function marks(c: Ctx, x: number, y: number, w: number, h: number, col: string, seed = 0, n?: number): void {
  const rows = h > w * 0.45 ? 2 : 1;
  c.fillStyle = col;
  for (let r = 0; r < rows; r++) {
    const ry = y + (h * (r + 0.5)) / rows;
    const ph = (h / rows) * 0.42;
    const k = n ?? Math.max(2, Math.round(w / (h * 1.2)));
    let px = x;
    const total = w * (r === rows - 1 && rows > 1 ? 0.7 : 1);
    const lens: number[] = [];
    for (let i = 0; i < k; i++) lens.push(0.6 + rnd(i + r * 13, seed) * 1.2);
    const sum = lens.reduce((s, v) => s + v, 0);
    const gap = total * 0.07;
    const unit = (total - gap * (k - 1)) / sum;
    for (let i = 0; i < k; i++) {
      const lw = Math.max(lens[i] * unit, ph * 1.6);
      c.beginPath();
      if (i === 0 && r === 0 && rnd(seed, 3) < 0.35) {
        c.arc(px + ph * 0.6, ry, ph * 0.62, 0, TAU);
        c.fill();
        px += ph * 1.4 + gap;
        continue;
      }
      rr(c, px, ry - ph / 2, Math.min(lw, x + total - px), ph, ph / 2);
      c.fill();
      px += lw + gap;
      if (px > x + total) break;
    }
  }
}

/** A cloth banner (a school's 横幅) hung from two points: red with pale abstract marks; sways a
 *  little with t (a function of t only). */
export function banner(F: Frame, c: Ctx, a: Pt, b: Pt, h: number, o: {col?: RGB; seed?: number; t?: number} = {}): void {
  const t = o.t ?? F.t;
  const sd = o.seed ?? 0;
  const col = surf(F, o.col ?? C('#C8352B'), faceW(F, 'front'));
  const n = 16;
  const top: Pt[] = [];
  const bot: Pt[] = [];
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    const sag = Math.sin(u * Math.PI) * h * 0.18;
    const wv = Math.sin(u * 7 + t * 1.3 + sd) * h * 0.03 * Math.sin(u * Math.PI);
    top.push([lerp(a[0], b[0], u), lerp(a[1], b[1], u) + sag * 0.6 + wv]);
    bot.push([lerp(a[0], b[0], u), lerp(a[1], b[1], u) + h + sag + wv * 1.6]);
  }
  c.beginPath();
  polyline(c, top);
  for (let i = n; i >= 0; i--) c.lineTo(bot[i][0], bot[i][1]);
  c.closePath();
  c.fillStyle = css(col);
  c.fill();
  c.save();
  c.clip();
  c.fillStyle = css(shade(col, -0.08), 0.6);
  for (let i = 1; i < 6; i++) c.fillRect(lerp(a[0], b[0], i / 6 + 0.02 * Math.sin(t + i)), Math.min(a[1], b[1]) - h, h * 0.08, h * 3);
  c.restore();
  const len = Math.abs(b[0] - a[0]);
  marks(c, Math.min(a[0], b[0]) + len * 0.1, (a[1] + b[1]) / 2 + h * 0.25, len * 0.8, h * 0.5,
    css(surf(F, C('#F6E7B8'), faceW(F, 'front'))), sd, Math.max(3, Math.round(len / (h * 1.5))));
}

/** A pot plant on the ground or a step (a set dressing, not the world kit's greenery). */
export function pottedPlant(F: Frame, c: Ctx, x: number, yB: number, s: number, seed = 0): void {
  const k = look(F);
  const pot = C(['#B0603E', '#7E8C96', '#C98A52', '#E6E2D8'][Math.floor(rnd(seed, 1) * 4)]);
  c.fillStyle = grad(c, x - s * 0.3, 0, x + s * 0.3, 0, [[0, css(surf(F, pot, faceW(F, sideFace(F, -1))))],
    [1, css(surf(F, pot, faceW(F, sideFace(F, 1))))]]);
  c.beginPath();
  c.moveTo(x - s * 0.32, yB - s * 0.48);
  c.lineTo(x + s * 0.32, yB - s * 0.48);
  c.lineTo(x + s * 0.24, yB);
  c.lineTo(x - s * 0.24, yB);
  c.fill();
  const green = C(['#5F8F4A', '#4E7E56', '#7A9A48'][Math.floor(rnd(seed, 2) * 3)]);
  for (let i = 0; i < 9; i++) {
    const a = -Math.PI / 2 + (i - 4) * 0.32 + 0.25 * (rnd(seed + i, 3) - 0.5);
    const l = s * (0.5 + 0.5 * rnd(seed + i, 4));
    const lit = Math.cos(a + Math.PI / 2 - k.side * 0.8) > 0.2;
    c.fillStyle = css(surf(F, green, lit ? faceW(F, 'sun') : faceW(F, 'front') * 0.4));
    c.beginPath();
    c.ellipse(x + Math.cos(a) * l * 0.5, yB - s * 0.48 + Math.sin(a) * l * 0.5, l * 0.5, s * 0.11, a, 0, TAU);
    c.fill();
  }
  c.fillStyle = css(F.light.line, 0.18);
  c.beginPath();
  c.ellipse(x, yB, s * 0.4, s * 0.06, 0, 0, TAU);
  c.fill();
}

/** Is this world box on screen in the current layer (live drawing only, never inside a cache)? */
export const onScreen = (F: Frame, x0: number, y0: number, x1: number, y1: number): boolean =>
  visible(F.ctx, x0, y0, x1, y1, 40);

export {face};
