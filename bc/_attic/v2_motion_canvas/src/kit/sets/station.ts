/**
 * sets/station: where the trains stop. Side views in world units, sizes in metres times m (100 at
 * parallax 1).
 *
 *   countyStation(F, x, yG, o)        the small county-town station house: one storey, tiled, a
 *                                     red sign of abstract marks, a clock-less gable, its canopy
 *   countyPlatform(F, x0, x1, yEdge, yNear, o)
 *                                     the platform seen from on it: concrete slabs, the yellow
 *                                     safety line, the far edge the train stands behind, canopy
 *                                     columns and roof, benches, lamp posts. Draw the train first
 *                                     (greenTrain at yRail = yEdge + 1.1 m): the platform covers
 *                                     its wheels. -> {edge, stand(x), columns}
 *   tunnelWall(F, x0, x1, yTop, yBot, o)
 *                                     ribbed concrete, cable trays, lamps every 12 m that smear
 *                                     into streaks at speed -> lamp points
 *   tunnelPortal(F, x, yRail, o)      a stone arch in a green hillside (the train dives in)
 *   subwayEntrance(F, x, yG, o)       steps going down under a glass canopy, a balustrade along
 *                                     the slope, a lit pillar sign -> {top, bottom, stepAt(u), rail}
 *
 *   The subway platform itself is sets/subway.
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, lerp, mix, rnd, shade} from '../core';
import {
  C, Ctx, M, Rect, WARM, ao, cached, emit, face, faceW, glowAt, grad, hkey, lkey, look, rr, shadow, sideFace, surf,
} from './paint';
import {marks, railing, road, streetLamp, wall} from './build';
import {Grid, windows, winPal} from './windows';

// ---- the county station ---------------------------------------------------------------------------
/** The county-town station house (x its left edge). Returns its door and sign. */
export function countyStation(F: Frame, x: number, yG: number, o: {m?: number; seed?: number} = {}): {rect: Rect; door: Rect; sign: Rect} {
  const m = o.m ?? M;
  const sd = o.seed ?? 4;
  const W = 22 * m;
  const H = 5.2 * m;
  const sign = {x: x + W * 0.3, y: yG - H - 1.4 * m, w: W * 0.4, h: 1.1 * m};
  const door = {x: x + W * 0.42, y: yG - 3.0 * m, w: W * 0.16, h: 3.0 * m};
  cached(F, hkey('cst', sd, m, lkey(F)), x - 2 * m, sign.y - 0.3 * m, W + 4 * m, yG - sign.y + 0.4 * m, (c) => {
    const k = look(F);
    const g1: Grid = {x: x + 1.2 * m, y: yG - 3.6 * m, cols: 3, rows: 1, w: 1.6 * m, h: 2.0 * m, gx: 2.3 * m, gy: 0, kind: 'old', seed: sd};
    const g2: Grid = {...g1, x: x + W - 1.2 * m - 2.3 * m * 2 - 1.6 * m, seed: sd + 1};
    wall(F, c, x, yG - H, W, H, C('#EDE4CE'), {m, seed: sd, wear: 1, plinth: 0.8 * m, plinthCol: C('#9A9284'), eave: 1.1 * m, cracks: 2, moss: 0.4});
    const P = winPal(F, 'old', 'front', m);
    windows(F, c, g1, P, {x, y: yG - H, w: W, h: H});
    windows(F, c, g2, P, {x, y: yG - H, w: W, h: H});
    // the door: double glazed leaves in green frames
    c.fillStyle = css(surf(F, C('#2E3A40'), 0.15));
    c.fillRect(door.x, door.y, door.w, door.h);
    ao(F, c, door, 'top', 0.6 * m, 0.4);
    c.fillStyle = css(face(F, C('#5E7D6A'), 'front'));
    for (const fx of [door.x, door.x + door.w / 2 - 0.05 * m, door.x + door.w - 0.1 * m]) c.fillRect(fx, door.y, 0.1 * m, door.h);
    // the eave: a deep concrete canopy along the front
    c.fillStyle = grad(c, 0, yG - H - 0.4 * m, 0, yG - H + 0.3 * m, [[0, css(face(F, C('#D8D2C4'), 'top'))], [0.3, css(face(F, C('#D8D2C4'), 'front'))],
      [1, css(face(F, C('#C8C2B4'), 'under'))]]);
    c.fillRect(x - 1.5 * m, yG - H - 0.4 * m, W + 3 * m, 0.7 * m);
    // the sign on the roof: a red board on legs with pale marks
    c.fillStyle = css(surf(F, C('#7E848A'), 0.5));
    for (const lx of [0.15, 0.5, 0.85]) c.fillRect(sign.x + sign.w * lx - 0.05 * m, sign.y + sign.h, 0.1 * m, 0.35 * m);
    c.fillStyle = css(face(F, C('#C8352B'), 'front'));
    c.beginPath();
    rr(c, sign.x, sign.y, sign.w, sign.h, 0.06 * m);
    c.fill();
    marks(c, sign.x + sign.w * 0.08, sign.y + sign.h * 0.2, sign.w * 0.84, sign.h * 0.6, css(face(F, C('#FFF0D0'), 'front')), sd, 5);
    void k;
  });
  const k = look(F);
  if (k.night > 0.02) glowAt(F.ctx, sign.x + sign.w / 2, sign.y + sign.h / 2, sign.w * 0.6, emit(F, C('#FF6A50')), 0.3 * k.night, 0.45);
  return {rect: {x, y: yG - H, w: W, h: H}, door, sign};
}

/** The platform seen from on it (see the header). */
export function countyPlatform(F: Frame, x0: number, x1: number, yEdge: number, yNear: number,
  o: {m?: number; seed?: number; canopy?: boolean; benches?: number[]; lamps?: number[]} = {}): {edge: number; stand: (x: number) => Pt; columns: number[]} {
  const c = F.ctx;
  const m = o.m ?? M;
  const sd = o.seed ?? 2;
  const k = look(F);
  const top = faceW(F, 'top');
  const conc = C('#C9C3B6');
  // the edge's face (the platform wall seen across the track would be hidden: we are on it)
  c.fillStyle = grad(c, 0, yEdge, 0, yNear, [[0, css(mix(surf(F, conc, top), F.light.horizon, 0.12))], [1, css(surf(F, conc, top * 0.9))]]);
  c.fillRect(x0, yEdge, x1 - x0, yNear - yEdge);
  // slab joints growing toward the camera, stains, patches
  const d = yNear - yEdge;
  c.fillStyle = css(shade(surf(F, conc, top), -0.12), 0.35);
  for (let i = 0; i < 6; i++) {
    const y = yEdge + d * Math.pow((i + 1) / 7, 1.6);
    c.fillRect(x0, y, x1 - x0, Math.max(1 / F.px(), 0.015 * m));
  }
  const step = 3 * m;
  for (let x = x0 + rnd(0, sd) * step; x < x1; x += step) {
    c.beginPath();
    c.moveTo(x, yEdge + 0.12 * m);
    c.lineTo(x + (x - (x0 + x1) / 2) * 0.25, yNear);
    c.strokeStyle = css(shade(surf(F, conc, top), -0.12), 0.25);
    c.lineWidth = Math.max(1 / F.px(), 0.015 * m);
    c.stroke();
  }
  for (let i = 0; i < 18; i++) {
    const sx = lerp(x0, x1, rnd(i, sd + 3));
    const sy = yEdge + d * (0.2 + 0.7 * rnd(i, sd + 4));
    const r = (0.3 + 0.9 * rnd(i, sd + 5)) * m;
    c.fillStyle = css(shade(surf(F, conc, top), rnd(i, sd + 6) < 0.6 ? -0.06 : 0.04), 0.3);
    c.beginPath();
    c.ellipse(sx, sy, r, r * 0.12 * (1 + (sy - yEdge) / d), 0, 0, TAU);
    c.fill();
  }
  // the coping stone along the edge and the yellow line with its tactile bumps
  c.fillStyle = css(surf(F, C('#E6E2D8'), top));
  c.fillRect(x0, yEdge, x1 - x0, 0.14 * m);
  c.fillStyle = css(F.light.line, 0.25);
  c.fillRect(x0, yEdge - 0.02 * m, x1 - x0, 0.03 * m);
  c.fillStyle = css(surf(F, C('#E8C23A'), top));
  c.fillRect(x0, yEdge + 0.32 * m, x1 - x0, 0.1 * m);
  c.fillStyle = css(shade(surf(F, C('#E8C23A'), top), -0.12), 0.6);
  for (let x = x0; x < x1; x += 0.3 * m) c.fillRect(x, yEdge + 0.35 * m, 0.1 * m, 0.04 * m);
  const columns: number[] = [];
  // benches, lamp posts, canopy columns and roof (the roof at the frame's top, columns standing on the platform)
  for (const bx of o.benches ?? []) bench(F, c, bx, yEdge + d * 0.45, m * (1 + 0.45 * 0.6));
  for (const lx of o.lamps ?? []) streetLamp(F, c, lx, yEdge + d * 0.3, {m, h: 4.5, kind: 'post'});
  if (o.canopy !== false) {
    const ys = yEdge + d * 0.55;
    const cm = m * 1.25;
    // well above the carriage roofs (they stand about 5.1 m over the platform edge): never hides them
    const roofY = yEdge - 7.3 * m;
    for (let x = x0 + 4 * m; x < x1; x += 8 * cm) {
      columns.push(x);
      c.fillStyle = grad(c, x - 0.15 * cm, 0, x + 0.15 * cm, 0, [[0, css(face(F, C('#5E7D6A'), sideFace(F, -1)))], [1, css(face(F, C('#5E7D6A'), sideFace(F, 1)))]]);
      c.fillRect(x - 0.15 * cm, roofY, 0.3 * cm, ys - roofY);
      c.fillStyle = css(F.light.line, 0.18);
      c.beginPath();
      c.ellipse(x + k.sdx * 0.4 * cm, ys, 0.45 * cm, 0.06 * cm, 0, 0, TAU);
      c.fill();
      // a bracket under the roof
      c.beginPath();
      c.moveTo(x - 1.2 * cm, roofY + 0.25 * cm);
      c.lineTo(x, roofY + 0.7 * cm);
      c.lineTo(x + 1.2 * cm, roofY + 0.25 * cm);
      c.strokeStyle = css(face(F, C('#5E7D6A'), 'under'));
      c.lineWidth = 0.12 * cm;
      c.stroke();
    }
    c.fillStyle = grad(c, 0, roofY - 1.6 * cm, 0, roofY + 0.3 * cm, [[0, css(face(F, C('#B8B2A4'), 'under'))], [0.85, css(face(F, C('#D8D2C4'), 'under'))],
      [0.86, css(face(F, C('#5E7D6A'), 'front'))], [1, css(face(F, C('#4E6D5A'), 'front'))]]);
    c.fillRect(x0, roofY - 1.6 * cm, x1 - x0, 1.9 * cm);
    // the roof's underside seen from the platform: purlins in shade
    c.fillStyle = css(face(F, C('#8A8478'), 'under'), 0.6);
    for (let x = x0; x < x1; x += 2.2 * cm) c.fillRect(x, roofY + 0.05 * cm, 0.08 * cm, 0.25 * cm);
    // the roof's shadow over the platform's near part
    shadow(F, c, top, {x: x0, y: yEdge + d * 0.5, w: x1 - x0, h: d * 0.5}, (p) => p.rect(x0, yEdge + d * 0.62, x1 - x0, d), 0.6 * m, 0.6);
    if (k.night > 0.02) for (const x of columns) glowAt(c, x + 4 * cm, roofY + 0.4 * cm, 2 * cm, emit(F, WARM), 0.35 * k.night, 0.5);
  }
  return {edge: yEdge, stand: (x) => [x, yEdge + d * 0.4], columns};
}

function bench(F: Frame, c: Ctx, x: number, yB: number, m: number): void {
  const wood = C('#A8784E');
  const k = look(F);
  c.fillStyle = css(F.light.line, 0.2);
  c.beginPath();
  c.ellipse(x + k.sdx * 0.3 * m, yB, 1.2 * m, 0.08 * m, 0, 0, TAU);
  c.fill();
  c.fillStyle = css(face(F, C('#4E5458'), 'front'));
  for (const lx of [-0.8, 0.75]) c.fillRect(x + lx * m, yB - 0.45 * m, 0.06 * m, 0.45 * m);
  for (let i = 0; i < 3; i++) {
    c.fillStyle = css(face(F, wood, i === 0 ? 'top' : 'front'));
    c.fillRect(x - m, yB - 0.48 * m - i * 0.0 * m + (i === 0 ? 0 : -0.25 * m - i * 0.14 * m), 2 * m, 0.1 * m);
  }
}

// ---- the tunnel ----------------------------------------------------------------------------------------
/** A tunnel wall seen from a passing train (see the header). speed (world units/s) smears the
 *  lamps over a 1/30 s exposure; lampGap in metres. Returns the lamps' points. */
export function tunnelWall(F: Frame, x0: number, x1: number, yTop: number, yBot: number,
  o: {m?: number; speed?: number; lampGap?: number; seed?: number; lamp?: RGB} = {}): Pt[] {
  const m = o.m ?? M;
  const c = F.ctx;
  const sd = o.seed ?? 0;
  const [vl, , vr] = F.view(F.p, 100);
  const a = Math.max(x0, vl);
  const b = Math.min(x1, vr);
  const conc = C('#5A5E60');
  c.fillStyle = grad(c, 0, yTop, 0, yBot, [[0, css(surf(F, shade(conc, -0.25), 0.1))], [0.45, css(surf(F, conc, 0.25))], [1, css(surf(F, shade(conc, -0.3), 0.05))]]);
  c.fillRect(a, yTop, b - a, yBot - yTop);
  const blur = Math.abs(o.speed ?? 0) / 30;
  // ribs of the lining every 1.5 m, darker joints
  for (let x = Math.floor(a / (1.5 * m)) * 1.5 * m; x < b; x += 1.5 * m) {
    c.fillStyle = css(F.light.line, blur > 0.5 * m ? 0.05 : 0.2);
    c.fillRect(x, yTop, Math.max(0.04 * m, blur * 0.3), yBot - yTop);
  }
  // cable trays at two heights
  for (const y of [yTop + (yBot - yTop) * 0.3, yTop + (yBot - yTop) * 0.36]) {
    c.fillStyle = css(surf(F, C('#2A2C30'), 0.2));
    c.fillRect(a, y, b - a, 0.07 * m);
  }
  const gap = (o.lampGap ?? 12) * m;
  const pts: Pt[] = [];
  const ly = yTop + (yBot - yTop) * 0.5;
  const col = emit(F, o.lamp ?? C('#FFD9A0'));
  for (let x = Math.floor(a / gap) * gap; x < b + gap; x += gap) {
    pts.push([x, ly]);
    const w = 0.5 * m + blur;
    c.fillStyle = css(col);
    c.beginPath();
    rr(c, x - w / 2, ly - 0.09 * m, w, 0.18 * m, 0.09 * m);
    c.fill();
    glowAt(c, x, ly, 1.6 * m + blur * 0.5, col, 0.4, 0.6);
    glowAt(c, x, ly, 4 * m + blur, col, 0.12, 0.8);
    void sd;
  }
  return pts;
}

/** A tunnel mouth in a green hillside: a stone arch, dark inside (x its centre, yRail the rails'
 *  level). Returns the opening. */
export function tunnelPortal(F: Frame, x: number, yRail: number, o: {m?: number; seed?: number} = {}): Rect {
  const m = o.m ?? M;
  const c = F.ctx;
  const w = 6.2 * m;
  const h = 6.0 * m;
  const k = look(F);
  // the hill
  c.fillStyle = grad(c, 0, yRail - 16 * m, 0, yRail, [[0, css(surf(F, C('#6E9A56'), faceW(F, 'top')))], [1, css(surf(F, C('#4E7A46'), faceW(F, 'front')))]]);
  c.beginPath();
  c.moveTo(x - 30 * m, yRail + m);
  c.bezierCurveTo(x - 18 * m, yRail - 6 * m, x - 10 * m, yRail - 15 * m, x + 2 * m, yRail - 15 * m);
  c.bezierCurveTo(x + 14 * m, yRail - 15 * m, x + 22 * m, yRail - 8 * m, x + 34 * m, yRail + m);
  c.fill();
  // the stone face
  const sw = 9 * m;
  c.fillStyle = css(face(F, C('#A8A294'), 'front'));
  c.fillRect(x - sw / 2, yRail - h - 2 * m, sw, h + 2 * m);
  c.fillStyle = css(face(F, C('#B8B2A4'), 'top'));
  c.fillRect(x - sw / 2 - 0.3 * m, yRail - h - 2.3 * m, sw + 0.6 * m, 0.4 * m);
  // stone courses
  c.fillStyle = css(shade(face(F, C('#A8A294'), 'front'), -0.1), 0.5);
  for (let y = yRail - h - 1.8 * m; y < yRail; y += 0.6 * m) c.fillRect(x - sw / 2, y, sw, 0.03 * m);
  // the opening
  c.beginPath();
  c.moveTo(x - w / 2, yRail);
  c.lineTo(x - w / 2, yRail - h + w / 2);
  c.arc(x, yRail - h + w / 2, w / 2, Math.PI, 0);
  c.lineTo(x + w / 2, yRail);
  c.closePath();
  c.fillStyle = grad(c, 0, yRail - h, 0, yRail, [[0, css(C('#0A0C10'))], [1, css(C('#14181C'))]]);
  c.fill();
  // the voussoirs
  c.strokeStyle = css(face(F, C('#C8C2B4'), 'front'));
  c.lineWidth = 0.45 * m;
  c.beginPath();
  c.arc(x, yRail - h + w / 2, w / 2 + 0.22 * m, Math.PI, 0);
  c.stroke();
  ao(F, c, {x: x - w / 2, y: yRail - h, w, h}, 'top', 1.2 * m, 0.4);
  void k;
  return {x: x - w / 2, y: yRail - h, w, h};
}

// ---- the subway entrance ---------------------------------------------------------------------------------
export interface EntranceAnchors {top: Pt; bottom: Pt; stepAt: (u: number) => Pt; rail: [Pt, Pt]; sign: Pt}

/** Steps going down to the right under a glass canopy (see the header): x the top step's edge,
 *  yG the street. n steps of 0.16 m by 0.3 m. o.between draws someone on the steps: after the
 *  treads, before the near glass balustrade and the canopy. */
export function subwayEntrance(F: Frame, x: number, yG: number, o: {m?: number; n?: number; seed?: number;
  /** An opaque stone wall along the stairwell, this many metres above the street (default: the low
   *  glass balustrade): whoever goes down sinks behind it. */
  parapet?: number;
  between?: (a: {top: Pt; bottom: Pt; stepAt: (u: number) => Pt}) => void} = {}): EntranceAnchors {
  const m = o.m ?? M;
  const c = F.ctx;
  const n = o.n ?? 16;
  const run = 0.3 * m;
  const rise = 0.16 * m;
  const L = n * run;
  const k = look(F);
  const top: Pt = [x, yG];
  const bottom: Pt = [x + L, yG + n * rise];
  const stepAt = (u: number): Pt => {
    const i = Math.floor(clamp(u) * n);
    return [x + (i + 0.5) * run, yG + i * rise];
  };
  // the stair well: the far side wall, the treads descending into warm light
  c.fillStyle = grad(c, x, 0, x + L, 0, [[0, css(surf(F, C('#B8B4AC'), 0.5))], [1, css(mix(surf(F, C('#3A3A3E'), 0.1), emit(F, WARM), 0.3))]]);
  c.fillRect(x - 0.2 * m, yG - 0.1 * m, L + 3 * m, n * rise + 2.6 * m);
  for (let i = 0; i < n; i++) {
    const sx = x + i * run;
    const sy = yG + i * rise;
    const u = i / n;
    c.fillStyle = css(mix(surf(F, C('#C8C4BA'), faceW(F, 'top')), emit(F, WARM), u * 0.25));
    c.fillRect(sx, sy, run + 0.02 * m, 0.06 * m);
    c.fillStyle = css(mix(surf(F, C('#A8A49A'), faceW(F, 'front') * 0.6), mix(C('#3A3632'), emit(F, WARM), 0.3), u * 0.8));
    c.fillRect(sx, sy + 0.06 * m, run + 0.02 * m, rise);
    c.fillStyle = css(surf(F, C('#E8C23A'), 0.6), 0.7 * (1 - u * 0.6));
    c.fillRect(sx, sy, 0.05 * m, 0.04 * m);
  }
  glowAt(c, x + L + 1.2 * m, yG + n * rise - 0.8 * m, 2.5 * m, emit(F, WARM), 0.35);
  // the street slab cut by the stair
  c.fillStyle = css(surf(F, C('#8A8A88'), faceW(F, 'front')));
  c.fillRect(x - 4 * m, yG, 4 * m, 0.3 * m);
  if (o.between) o.between({top, bottom, stepAt});
  const rail: [Pt, Pt] = [[x - 0.3 * m, yG - 1.0 * m], [x + L + 0.3 * m, yG + n * rise - 0.95 * m]];
  if (o.parapet) {
    // the near wall: granite slabs under a pale coping, warm light rising out of the well behind it
    const yT = yG - o.parapet * m;
    const x1 = x + L + 0.6 * m;
    const yB = yG + n * rise + 2.6 * m;
    const stone = C('#D6CBBA');
    const fw = faceW(F, 'front') * 0.6 + 0.4;
    c.fillStyle = grad(c, 0, yT, 0, yG + 0.6 * m, [[0, css(mix(surf(F, stone, fw), F.light.key, 0.12))],
      [1, css(surf(F, stone, fw * 0.75))]]);
    const xw = x - 0.3 * m; // the wall wraps a little round the top step
    c.fillRect(xw, yT, x1 - xw, yB - yT);
    c.fillStyle = css(surf(F, C('#8E877C'), fw * 0.6), 0.5);
    for (let jx = x + 1.3 * m; jx < x1 - 0.3 * m; jx += 1.3 * m + rnd(o.seed ?? 1, Math.round(jx)) * 0.4 * m) {
      c.fillRect(jx, yT + 0.1 * m, 0.025 * m, yB - yT);
    }
    c.fillStyle = css(surf(F, C('#DDD6CA'), faceW(F, 'top')));
    c.fillRect(xw - 0.06 * m, yT - 0.09 * m, x1 - xw + 0.12 * m, 0.11 * m);
    glowAt(c, x + L * 0.65, yT - 0.1 * m, 2.4 * m, emit(F, WARM), 0.16, 0.45);
  } else {
  // the near balustrade: a low glass panel on posts with a steel handrail along the slope
  c.fillStyle = css(mix(F.light.upper, C('#DDEFF0'), 0.5), 0.18);
  c.beginPath();
  c.moveTo(x - 0.3 * m, yG - 0.95 * m);
  c.lineTo(x + L + 0.3 * m, yG + n * rise - 0.9 * m);
  c.lineTo(x + L + 0.3 * m, yG + n * rise + 0.2 * m);
  c.lineTo(x - 0.3 * m, yG + 0.2 * m);
  c.fill();
  const steel = surf(F, C('#C8CED2'), faceW(F, 'front') * 0.9 + 0.1);
  c.strokeStyle = css(steel);
  c.lineWidth = 0.07 * m;
  c.lineCap = 'round';
  c.beginPath();
  c.moveTo(rail[0][0], rail[0][1]);
  c.lineTo(rail[1][0], rail[1][1]);
  for (let i = 0; i <= 4; i++) {
    const px = lerp(rail[0][0], rail[1][0], i / 4);
    const py = lerp(rail[0][1], rail[1][1], i / 4);
    c.moveTo(px, py);
    c.lineTo(px, py + 1.1 * m);
  }
  c.stroke();
  }
  // the canopy: a curved glass roof on a steel frame over the top half
  const cx0 = x - 1.0 * m;
  const cx1 = x + L * 0.7;
  const cyT = yG - 3.2 * m;
  c.strokeStyle = css(surf(F, C('#5A626A'), 0.5));
  c.lineWidth = 0.12 * m;
  c.beginPath();
  c.moveTo(cx0, yG);
  c.lineTo(cx0, cyT + 0.3 * m);
  c.moveTo(cx1, yG + L * 0.7 * (rise / run) - 1.0 * m);
  c.lineTo(cx1, cyT + 0.6 * m);
  c.stroke();
  c.beginPath();
  c.moveTo(cx0 - 0.4 * m, cyT + 0.35 * m);
  c.quadraticCurveTo((cx0 + cx1) / 2, cyT - 0.6 * m, cx1 + 0.6 * m, cyT + 0.7 * m);
  c.lineTo(cx1 + 0.6 * m, cyT + 0.9 * m);
  c.quadraticCurveTo((cx0 + cx1) / 2, cyT - 0.35 * m, cx0 - 0.4 * m, cyT + 0.55 * m);
  c.closePath();
  c.fillStyle = css(mix(F.light.upper, C('#E8F2F4'), 0.4), 0.7);
  c.fill();
  // the sign pillar: a tall slab with a round mark that lights at night
  const px = x - 2.2 * m;
  c.fillStyle = grad(c, px - 0.3 * m, 0, px + 0.3 * m, 0, [[0, css(face(F, C('#545C68'), sideFace(F, -1)))], [1, css(face(F, C('#545C68'), sideFace(F, 1)))]]);
  c.fillRect(px - 0.3 * m, yG - 3.6 * m, 0.6 * m, 3.6 * m);
  // a low sun behind it catches its edge on the sun's side
  const rimA = F.light.rimA * (1 - k.night) * clamp((F.light.sunAlt + 50) / 150) * clamp((400 - F.light.sunAlt) / 150);
  if (rimA > 0.02) {
    c.fillStyle = css(F.light.rim, 0.55 * rimA);
    c.fillRect(F.light.sunX < 0.5 ? px - 0.3 * m : px + 0.24 * m, yG - 3.6 * m, 0.06 * m, 3.6 * m);
  }
  const sign: Pt = [px, yG - 3.1 * m];
  c.fillStyle = css(mix(surf(F, C('#2F9E6A'), 0.8), emit(F, C('#60E0A0')), k.night));
  c.beginPath();
  c.arc(sign[0], sign[1], 0.24 * m, 0, TAU);
  c.fill();
  // the transit mark: a ring crossed by a bar (a plus sign read as a pharmacy)
  const white = css(mix(surf(F, C('#F4F2EC'), 0.8), emit(F, C('#FFFFFF')), k.night));
  c.strokeStyle = white;
  c.lineWidth = 0.05 * m;
  c.beginPath();
  c.arc(sign[0], sign[1], 0.14 * m, 0, TAU);
  c.stroke();
  c.fillStyle = white;
  c.fillRect(sign[0] - 0.2 * m, sign[1] - 0.03 * m, 0.4 * m, 0.06 * m);
  if (k.night > 0.02) glowAt(c, sign[0], sign[1], 1.2 * m, emit(F, C('#60E0A0')), 0.4 * k.night);
  return {top, bottom, stepAt, rail, sign};
}

export {railing, road};
