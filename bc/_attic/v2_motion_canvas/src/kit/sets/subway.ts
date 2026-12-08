/**
 * sets/subway: the city's underground platform (part 4). Side views in world units, sizes in
 * metres times m (100 at parallax 1). The trains are sets/vehicles subwayTrain; the street
 * entrance and the tunnel walls are in sets/station.
 *
 *   subwayPlatformBack(F, x0, x1, yFloor, o)
 *                                     the far tunnel wall behind the track: tiles, lit adverts
 *                                     with abstract marks, cable runs
 *   subwayPlatformFront(F, x0, x1, yFloor, o)
 *                                     glass screen doors (moving parts: line art) with a lit
 *                                     header, round pillars, the ceiling's light strips, the floor
 *                                     with its tactile strip and reflections -> {doors: gaps}
 *   subwayDoorXs(xFront, cars, m)     the door centres of subwayTrain at that front (align the
 *                                     screen doors with the stopped train)
 *   subwayPlatform3q(F, o)            the same station in three-quarter perspective (sets/persp):
 *                                     looking down the platform to the tunnel mouth, light strips
 *                                     converging, half-height edge doors, pillars, a train running
 *                                     in along the track toward the camera (o.train); people are
 *                                     queued in depth order through o.fill -> {P, doors}
 *   subwayDoorZs(zFront, cars)        the door centres (z) of that train with its front at zFront
 *
 *   F.layer(1, () => {
 *     subwayPlatformBack(F, -400, 2400, 900);
 *     const tr = subwayTrain(F, mv.x, 900, {open});
 *     subwayPlatformFront(F, -400, 2400, 900, {doors: subwayDoorXs(1900, 6), open});
 *   });
 *   F.layer(1, () => subwayPlatform3q(F, {train: {zFront: 40, v: 12}, fill: (add, P) => ...}));
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, lerp, mix, rnd, shade} from '../core';
import {C, COOL, M, Rect, ao, emit, faceW, glowAt, grad, look, rr, surf} from './paint';
import {marks} from './build';
import {Persp, PerspOpts, V3} from './persp';

const lineW = (F: Frame, m: number, k = 1): number => Math.max(0.03 * m * k, (1.2 * k) / F.px());

// ---- the subway platform -----------------------------------------------------------------------------
/** The far wall across the track (see the header). */
export function subwayPlatformBack(F: Frame, x0: number, x1: number, yFloor: number, o: {m?: number; seed?: number} = {}): void {
  const m = o.m ?? M;
  const sd = o.seed ?? 1;
  const c = F.ctx;
  const yT = yFloor - 6.5 * m;
  const yB = yFloor + 1.5 * m;
  const k = look(F);
  const tile = C('#7E8C8C'); // darker than the train's silver so the cars read against it
  const wf = Math.max(0.5, faceW(F, 'front'));
  c.fillStyle = grad(c, 0, yT, 0, yB, [[0, css(surf(F, shade(tile, -0.2), wf * 0.4))], [0.5, css(surf(F, tile, wf * 0.7))], [1, css(surf(F, shade(tile, -0.25), wf * 0.3))]]);
  c.fillRect(x0, yT, x1 - x0, yB - yT);
  // tile courses, a darker band, the cable trays
  c.fillStyle = css(shade(surf(F, tile, wf * 0.6), -0.08), 0.5);
  for (let y = yT; y < yB; y += 0.3 * m) c.fillRect(x0, y, x1 - x0, Math.max(1 / F.px(), 0.012 * m));
  c.fillStyle = css(surf(F, C('#2F9E6A'), wf * 0.7));
  c.fillRect(x0, yFloor - 3.6 * m, x1 - x0, 0.18 * m);
  c.fillStyle = css(surf(F, C('#4A5058'), 0.3));
  c.fillRect(x0, yFloor - 0.4 * m, x1 - x0, 0.12 * m);
  c.fillRect(x0, yFloor - 0.15 * m, x1 - x0, 0.08 * m);
  // lit advert boxes with abstract pictures
  for (let x = x0 + 3 * m + rnd(0, sd) * 4 * m, i = 0; x < x1; x += 9 * m, i++) {
    const r = {x, y: yFloor - 3.0 * m, w: 4.4 * m, h: 2.0 * m};
    c.fillStyle = css(surf(F, C('#3A3E44'), 0.3));
    c.fillRect(r.x - 0.1 * m, r.y - 0.1 * m, r.w + 0.2 * m, r.h + 0.2 * m);
    const a = C(['#F2D27A', '#9FD0E8', '#F2A0A0', '#B8E0B0', '#E8E4F4'][Math.floor(rnd(i, sd + 1) * 5)]);
    const b = C(['#3E6A9A', '#C8352B', '#2E8A5C', '#7A3E8E', '#E39A30'][Math.floor(rnd(i, sd + 2) * 5)]);
    c.fillStyle = grad(c, r.x, r.y, r.x + r.w, r.y + r.h, [[0, css(emit(F, a))], [1, css(emit(F, mix(a, b, 0.4)))]]);
    c.fillRect(r.x, r.y, r.w, r.h);
    c.fillStyle = css(emit(F, b));
    c.beginPath();
    c.arc(r.x + r.w * (0.25 + 0.5 * rnd(i, sd + 3)), r.y + r.h * 0.45, r.h * 0.28, 0, TAU);
    c.fill();
    marks(c, r.x + r.w * 0.1, r.y + r.h * 0.78, r.w * 0.6, r.h * 0.12, css(emit(F, shade(b, -0.1))), i + sd, 3);
    glowAt(c, r.x + r.w / 2, r.y + r.h / 2, r.w * 0.7, emit(F, a), 0.12);
  }
  ao(F, c, {x: x0, y: yT, w: x1 - x0, h: yB - yT}, 'top', 1.5 * m, 0.5);
  void k;
}

/** The door centres of subwayTrain (sets/vehicles) with its front at xFront. */
export function subwayDoorXs(xFront: number, cars = 6, m = M): number[] {
  const out: number[] = [];
  const L = 19 * m;
  for (let q = 0; q < cars; q++) {
    const x0 = xFront - q * (L + 0.7 * m) - L;
    for (const d of [2.4, 7.2, 12.0, 16.8]) out.push(x0 + d * m);
  }
  return out;
}

/** Screen doors, pillars, ceiling and floor in front of the track (see the header). doors: the
 *  centres of the sliding doors; open 0..1 slides them apart (or a function per door). half: the
 *  half-height edge doors of subwayPlatform3q (glass to 1.45 m, no header, the ceiling at 3.5 m). */
export function subwayPlatformFront(F: Frame, x0: number, x1: number, yFloor: number,
  o: {m?: number; doors?: number[]; open?: number | ((i: number) => number); pillars?: number; seed?: number; floor?: number;
    half?: boolean} = {}): {doors: Rect[]} {
  const m = o.m ?? M;
  const c = F.ctx;
  const lw = lineW(F, m, 0.8);
  const frameC = C('#8A9498');
  const fc = surf(F, frameC, 0.7);
  const ink = F.ink(fc);
  const glassC = mix(F.light.upper, C('#DDEFF0'), 0.5);
  const half = o.half ?? false;
  const dh = (half ? PLAT.barrier : 2.15) * m;
  const yTop = yFloor - dh;
  const dw = 1.9 * m;
  const doors = o.doors ?? [];
  const gaps: Rect[] = [];
  const openAt = (i: number) => clamp(typeof o.open === 'function' ? o.open(i) : o.open ?? 0);
  // fixed glass panels between the doors: a light tint, reflections, frames
  c.fillStyle = css(glassC, 0.12);
  c.fillRect(x0, yTop, x1 - x0, dh);
  c.fillStyle = css(mix(glassC, [1, 1, 1], 0.5), 0.12);
  for (let x = x0 + 0.6 * m; x < x1; x += 2.6 * m) {
    c.beginPath();
    c.moveTo(x, yFloor);
    c.lineTo(x + 0.9 * m, yTop);
    c.lineTo(x + 1.2 * m, yTop);
    c.lineTo(x + 0.3 * m, yFloor);
    c.fill();
  }
  const posts = new Path2D();
  for (let x = x0; x < x1; x += 1.3 * m) {
    if (doors.some((d) => Math.abs(x - d) < dw * 0.75)) continue;
    posts.rect(x - 0.04 * m, yTop, 0.08 * m, dh);
  }
  c.fillStyle = css(fc);
  c.fill(posts);
  // the sliding doors: leaves with dark rubber edges and glass, inked (they move)
  doors.forEach((dc, i) => {
    if (dc < x0 - dw || dc > x1 + dw) return;
    const op = openAt(i);
    const leaf = dw / 2;
    const gw = dw * op;
    gaps.push({x: dc - gw / 2, y: yTop, w: gw, h: dh});
    for (const s of [-1, 1]) {
      const lx = s < 0 ? dc - gw / 2 - leaf : dc + gw / 2;
      c.beginPath();
      rr(c, lx, yTop + 0.05 * m, leaf, dh - 0.05 * m, 0.03 * m);
      c.fillStyle = css(glassC, 0.2);
      c.fill();
      c.lineWidth = 0.07 * m;
      c.strokeStyle = css(fc);
      c.stroke();
      c.lineWidth = lw;
      c.strokeStyle = css(ink);
      c.stroke();
      c.fillStyle = css(mix(glassC, [1, 1, 1], 0.6), 0.25);
      c.fillRect(lx + leaf * 0.2, yTop + 0.3 * m, leaf * 0.12, dh * 0.6);
      // a red stripe across the glass at eye height (abstract)
      c.fillStyle = css(surf(F, C('#D8402E'), 0.7), 0.8);
      c.fillRect(lx + 0.05 * m, yTop + dh * 0.45, leaf - 0.1 * m, 0.05 * m);
    }
    // the door's lamp above: green when closed, amber when moving
    const moving = op > 0.02 && op < 0.98;
    if (half) glowAt(c, dc - dw / 2 - 0.08 * m, yTop - 0.06 * m, 0.12 * m, emit(F, moving ? C('#FFB040') : C('#60E090')), 0.8);
    else glowAt(c, dc, yTop - 0.2 * m, 0.25 * m, emit(F, moving ? C('#FFB040') : C('#60E090')), 0.8);
  });
  if (half) {
    // a steel top rail over the fixed glass instead of a header (broken at the doors)
    c.fillStyle = css(surf(F, C('#C8CED2'), 0.85));
    const cuts = doors.filter((d) => d > x0 - dw && d < x1 + dw).sort((a, b) => a - b);
    let from = x0;
    for (const d of [...cuts, x1 + dw]) {
      const to = Math.min(x1, d - dw / 2 - 0.1 * m);
      if (to > from) c.fillRect(from, yTop - 0.05 * m, to - from, 0.07 * m);
      from = d + dw / 2 + 0.1 * m;
    }
  } else {
    // the header: a box over the doors with a lit strip of abstract marks
    c.fillStyle = grad(c, 0, yTop - 0.7 * m, 0, yTop, [[0, css(surf(F, C('#3A4048'), 0.3))], [1, css(surf(F, C('#4A5058'), 0.4))]]);
    c.fillRect(x0, yTop - 0.7 * m, x1 - x0, 0.7 * m);
    c.fillStyle = css(emit(F, C('#2F9E6A')));
    c.fillRect(x0, yTop - 0.1 * m, x1 - x0, 0.06 * m);
    for (const dc of doors) {
      if (dc < x0 || dc > x1) continue;
      c.fillStyle = css(emit(F, C('#101418')));
      c.fillRect(dc - 0.7 * m, yTop - 0.6 * m, 1.4 * m, 0.38 * m);
      marks(c, dc - 0.6 * m, yTop - 0.52 * m, 1.2 * m, 0.22 * m, css(emit(F, C('#FFB040'))), Math.round(dc), 3);
    }
  }
  // the ceiling: panels and light strips receding up
  const cy0 = half ? yFloor - PLAT.ceil * m : yTop - 0.7 * m;
  c.fillStyle = grad(c, 0, cy0 - 6 * m, 0, cy0, [[0, css(surf(F, C('#8A9296'), 0.25))], [1, css(surf(F, C('#B8C0C4'), 0.55))]]);
  c.fillRect(x0, cy0 - 6 * m, x1 - x0, 6 * m);
  for (let i = 0; i < 5; i++) {
    const y = cy0 - (0.5 + i * 1.1 + i * i * 0.12) * m;
    const h = (0.16 - i * 0.022) * m;
    c.fillStyle = css(emit(F, C('#F0FAF6')));
    c.fillRect(x0, y, x1 - x0, h);
    glowAt(c, (x0 + x1) / 2, y, (x1 - x0) * 0.3, emit(F, COOL), 0.06, 0.08);
  }
  // the floor: polished stone reflecting the lights, the yellow tactile strip by the doors
  const fy1 = yFloor + (o.floor ?? 2.2) * m;
  c.fillStyle = grad(c, 0, yFloor, 0, fy1, [[0, css(surf(F, C('#C8C8C2'), 0.75))], [1, css(surf(F, C('#A8A8A2'), 0.5))]]);
  c.fillRect(x0, yFloor, x1 - x0, fy1 - yFloor);
  c.fillStyle = css(emit(F, C('#F0FAF6')), 0.14);
  c.fillRect(x0, yFloor + 0.8 * m, x1 - x0, 0.12 * m);
  c.fillStyle = css(surf(F, C('#E8C23A'), 0.8));
  c.fillRect(x0, yFloor + 0.25 * m, x1 - x0, 0.2 * m);
  c.fillStyle = css(F.light.line, 0.2);
  c.fillRect(x0, yFloor, x1 - x0, 0.05 * m);
  // round tiled pillars in front, their reflections in the floor (pillars: 0 leaves them out, for a
  // camera standing between them and the edge)
  const gap = 9.6 * m;
  for (let x = x0 + gap * 0.5 + rnd(0, o.seed ?? 0) * m; x < x1 && o.pillars !== 0; x += gap) {
    const pw = 0.95 * m;
    const pc = C('#E2E4E0');
    const top = cy0 - 6 * m;
    const bot = yFloor + 1.3 * m;
    c.fillStyle = grad(c, x - pw / 2, 0, x + pw / 2, 0, [[0, css(surf(F, pc, 0.3))], [0.35, css(surf(F, pc, 0.9))], [0.5, css(surf(F, mix(pc, [1, 1, 1], 0.4), 1))],
      [1, css(surf(F, pc, 0.25))]]);
    c.fillRect(x - pw / 2, top, pw, bot - top);
    c.fillStyle = css(surf(F, C('#2F9E6A'), 0.7));
    c.fillRect(x - pw / 2, yFloor - 0.9 * m, pw, 0.12 * m);
    c.fillStyle = css(surf(F, pc, 0.5), 0.25);
    c.fillRect(x - pw / 2, bot, pw, 0.9 * m);
    ao(F, c, {x: x - pw / 2, y: top, w: pw, h: bot - top}, 'bottom', 0.3 * m, 0.25);
  }
  return {doors: gaps};
}

// ---- the platform in three-quarter view ------------------------------------------------------------
/** The platform's geometry in metres: the edge at x = 0 (the track is x < 0), the train's near side
 *  at x = -0.18, the far wall across the track at x = -3.6, the back wall at x = 6.8, the ceiling at
 *  y = 3.5, the track bed at y = -1.05; z runs along the platform away from the camera. */
export const PLAT = {car: -0.18, carFar: -3.0, far: -3.6, wall: 6.8, ceil: 3.5, pit: -1.05, pillarX: 5.2, pillarR: 0.38,
  barrier: 1.45};

const CAR_L = 19;
const CAR_GAP = 0.7;
const CAR_DOORS = [2.4, 7.2, 12.0, 16.8];

export interface Train3q {
  zFront: number; // the front of the first car (it runs toward -z, toward the camera's end)
  v?: number; // its speed, m/s (motion blur on the cars)
  cars?: number;
  open?: number; // its doors 0..1
  lamps?: number; // headlights 0..1
}

export interface Platform3qOpts {
  cam?: Partial<PerspOpts>;
  L?: number; // the platform's length in view (the tunnel mouth), metres
  train?: Train3q | null;
  doors?: number[]; // z of the edge doors' centres (default: those of the train)
  open?: number | ((i: number) => number); // the edge doors 0..1
  seed?: number;
  /** Things on the platform (people, bins): add(p, draw) queues draw at room point p; the queue is
   *  painted far to near together with the pillars. */
  fill?: (add: (p: V3, draw: () => void) => void, P: Persp) => void;
}
export interface Platform3qAnchors {P: Persp; doors: number[]}

/** The door centres (z, increasing) of a three-quarter train with its front at zFront. */
export function subwayDoorZs(zFront: number, cars = 6): number[] {
  const out: number[] = [];
  for (let q = 0; q < cars; q++) {
    const rear = zFront + q * (CAR_L + CAR_GAP) + CAR_L;
    for (let k = CAR_DOORS.length - 1; k >= 0; k--) out.push(rear - CAR_DOORS[k]);
  }
  return out;
}

/** The platform seen down its length (see the header). Draws in the current layer (use 1). */
export function subwayPlatform3q(F: Frame, o: Platform3qOpts = {}): Platform3qAnchors {
  const c = F.ctx;
  const P = new Persp({x: 960, y: 540, f: 820, eye: [3.6, 1.55, 0], yaw: -0.3, pitch: -0.02, ...o.cam});
  const L = o.L ?? 64;
  const sd = o.seed ?? 3;
  const G = PLAT;
  const ez = P.eye[2];
  const zA = ez + 0.25;
  const fogC = F.light.fog;
  const fz = (z: number): number => 0.88 * clamp(1 - Math.exp(-Math.max(0, z - ez) / 40));
  const at = (base: RGB, w: number, z: number): RGB => mix(surf(F, base, w), fogC, fz(z));
  const lit = (col: RGB, z: number): RGB => mix(emit(F, col), fogC, fz(z) * 0.6);
  const S = (base: RGB, w: number, z: number, a = 1): string => css(at(base, w, z), a);
  const px = (p: V3): Pt => P.pt(p);
  // a gradient along the plane through (x, y) as z runs, stops at room z values
  const zg = (x: number, y: number, zs: number[], col: (z: number) => string): CanvasGradient => {
    const A = px([x, y, zs[0]]);
    const B = px([x, y, zs[zs.length - 1]]);
    const dx = B[0] - A[0];
    const dy = B[1] - A[1];
    const d2 = dx * dx + dy * dy || 1;
    const g = c.createLinearGradient(A[0], A[1], B[0], B[1]);
    let last = -1;
    for (const z of zs) {
      const Q = px([x, y, z]);
      const u = clamp(((Q[0] - A[0]) * dx + (Q[1] - A[1]) * dy) / d2);
      if (u <= last) continue;
      g.addColorStop(u, col(z));
      last = u;
    }
    return g;
  };
  const quad = (pts: V3[], style: string | CanvasGradient): void => {
    c.beginPath();
    if (P.quad(c, pts)) {
      c.fillStyle = style;
      c.fill();
    }
  };
  const lw = (z: number, k: number): number => Math.max(1 / F.px(), k * P.s([0, 0, Math.max(z, ez + 0.5)]));
  const zs = [zA, zA + 3, zA + 8, zA + 16, zA + 30, L];
  const train = o.train ?? null;
  const lamps = train ? clamp(train.lamps ?? 1) : 0;

  // ---- behind the edge: the far wall, the track bed, the tunnel mouth -------------------------------
  const FAR = C('#6F7E7D');
  quad([[G.far, G.pit, zA], [G.far, G.ceil, zA], [G.far, G.ceil, L], [G.far, G.pit, L]], zg(G.far, 1, zs, (z) => S(FAR, 0.45, z)));
  // tile courses, the line's green band, a darker dado
  const courses = new Path2D();
  for (let y = 0.15; y < G.ceil; y += 0.3) {
    const a = px([G.far, y, zA + 2]);
    const b = px([G.far, y, L]);
    courses.moveTo(a[0], a[1]);
    courses.lineTo(b[0], b[1]);
  }
  c.strokeStyle = css(shade(at(FAR, 0.4, 12), -0.06), 0.45);
  c.lineWidth = Math.max(0.6 / F.px(), 1);
  c.stroke(courses);
  quad([[G.far, 2.25, zA], [G.far, 2.45, zA], [G.far, 2.45, L], [G.far, 2.25, L]], zg(G.far, 2.3, zs, (z) => S(C('#2F9E6A'), 0.5, z)));
  quad([[G.far, G.pit, zA], [G.far, 0.6, zA], [G.far, 0.6, L], [G.far, G.pit, L]], zg(G.far, 0, zs, (z) => S(C('#4A5456'), 0.3, z, 0.9)));
  // lit adverts across the track, abstract pictures
  for (let i = 0, z = 5 + rnd(0, sd) * 3; z < L - 4; z += 9.6, i++) {
    const a0 = C(['#F2D27A', '#9FD0E8', '#F2A0A0', '#B8E0B0', '#E8E4F4'][Math.floor(rnd(i, sd + 1) * 5)]);
    const b0 = C(['#3E6A9A', '#C8352B', '#2E8A5C', '#7A3E8E', '#E39A30'][Math.floor(rnd(i, sd + 2) * 5)]);
    const zz = z + 4.4;
    quad([[G.far, 0.85, z - 0.08], [G.far, 2.08, z - 0.08], [G.far, 2.08, zz + 0.08], [G.far, 0.85, zz + 0.08]], S(C('#2E3236'), 0.3, z));
    quad([[G.far, 0.92, z], [G.far, 2.0, z], [G.far, 2.0, zz], [G.far, 0.92, zz]], zg(G.far, 1.4, [z, zz], (q) => css(mix(lit(a0, q), lit(mix(a0, b0, 0.35), q), (q - z) / 4.4))));
    const cz = z + 1.2 + 2.0 * rnd(i, sd + 3);
    const cc = px([G.far, 1.5, cz]);
    c.fillStyle = css(lit(b0, cz));
    c.beginPath();
    c.ellipse(cc[0], cc[1], 0.32 * P.s([G.far, 1.5, cz]) * 0.45, 0.32 * P.s([G.far, 1.5, cz]), 0, 0, TAU);
    c.fill();
    const m0 = px([G.far, 1.12, z + 0.5]);
    const m1 = px([G.far, 1.12, z + 3.2]);
    c.strokeStyle = css(lit(shade(b0, -0.1), z + 2));
    c.lineWidth = lw(z + 2, 0.07);
    c.beginPath();
    c.moveTo(m0[0], m0[1]);
    c.lineTo(m1[0], m1[1]);
    c.stroke();
  }
  // the track bed and the rails
  quad([[G.far, G.pit, zA], [0, G.pit, zA], [0, G.pit, L], [G.far, G.pit, L]], zg(-1.5, G.pit, zs, (z) => S(C('#2C2F33'), 0.3, z)));
  for (const rx of [-2.45, -0.95]) {
    for (const dx of [-0.36, 0.36]) {
      const a = px([rx + dx, G.pit + 0.15, zA + 1]);
      const b = px([rx + dx, G.pit + 0.15, L]);
      c.strokeStyle = css(at(C('#B8C0C4'), 0.9, 10), 0.8);
      c.lineWidth = lw(zA + 4, 0.05);
      c.beginPath();
      c.moveTo(a[0], a[1]);
      c.lineTo(b[0], b[1]);
      c.stroke();
    }
  }
  // the end wall with the tunnel's mouth (the headlights glow in it as the train comes)
  quad([[G.far, G.pit, L], [G.wall, G.pit, L], [G.wall, G.ceil, L], [G.far, G.ceil, L]], S(C('#8A9692'), 0.5, L));
  quad([[G.far + 0.15, G.pit, L], [-0.05, G.pit, L], [-0.05, 2.9, L], [G.far + 0.15, 2.9, L]], css(mix(C('#06080A'), fogC, 0.12)));
  if (train && lamps > 0 && train.zFront > L - 2) {
    const q = px([-1.6, 0.6, L]);
    const near = clamp(1 - (train.zFront - L) / 60);
    glowAt(c, q[0], q[1], 2.6 * P.s([-1.6, 0.6, L]) * (0.6 + near), C('#FFF2D0'), 0.9 * lamps * near);
  }

  // ---- the train ---------------------------------------------------------------------------------------
  if (train) drawTrain3q(F, P, train, L, at, lit, quad, lw);

  // ---- the ceiling: dark panels, two lines of light running to the tunnel, cross beams ----------------
  const CEIL = C('#59625F');
  quad([[G.far, G.ceil, zA], [G.wall, G.ceil, zA], [G.wall, G.ceil, L], [G.far, G.ceil, L]], zg(1.6, G.ceil, zs, (z) => S(CEIL, 0.12, z)));
  for (let z = zA + 1.6, i = 0; z < L; z += 4.8, i++) {
    quad([[G.far, G.ceil - 0.02, z], [G.wall, G.ceil - 0.02, z], [G.wall, G.ceil - 0.02, z + 0.35], [G.far, G.ceil - 0.02, z + 0.35]],
      S(shade(CEIL, -0.12), 0.1, z));
  }
  const strip = C('#F2FBF6');
  for (const sx of [0.95, 4.15]) {
    quad([[sx - 0.09, G.ceil - 0.03, zA + 0.4], [sx + 0.09, G.ceil - 0.03, zA + 0.4], [sx + 0.09, G.ceil - 0.03, L], [sx - 0.09, G.ceil - 0.03, L]],
      zg(sx, G.ceil, zs, (z) => css(lit(strip, z))));
    // their soft spill on the ceiling (a wider, faint band)
    c.save();
    c.globalCompositeOperation = 'lighter';
    quad([[sx - 0.6, G.ceil - 0.02, zA + 0.4], [sx + 0.6, G.ceil - 0.02, zA + 0.4], [sx + 0.6, G.ceil - 0.02, L], [sx - 0.6, G.ceil - 0.02, L]],
      zg(sx, G.ceil, zs, (z) => css(lit(COOL, z), 0.1 * (1 - fz(z)))));
    c.restore();
  }
  // hanging signs over the platform (abstract marks), every other bay
  for (let z = zA + 9, i = 0; z < L - 6; z += 19.2, i++) {
    const y0 = G.ceil - 0.55;
    quad([[1.4, y0, z], [3.6, y0, z], [3.6, y0 + 0.32, z], [1.4, y0 + 0.32, z]], S(C('#22282C'), 0.2, z));
    const m0 = px([1.55, y0 + 0.24, z]);
    const m1 = px([3.45, y0 + 0.08, z]);
    marks(c, m0[0], m0[1], m1[0] - m0[0], m1[1] - m0[1], css(lit(C(i % 2 ? '#FFB040' : '#7FE0A8'), z)), i + sd, 3);
  }

  // ---- the back wall: pale tiles, the green band, lit boxes --------------------------------------------
  const WALL = C('#C9D3CC');
  quad([[G.wall, 0, zA], [G.wall, G.ceil, zA], [G.wall, G.ceil, L], [G.wall, 0, L]], zg(G.wall, 1.5, zs, (z) => S(WALL, 0.55, z)));
  quad([[G.wall, 0.95, zA], [G.wall, 1.12, zA], [G.wall, 1.12, L], [G.wall, 0.95, L]], zg(G.wall, 1, zs, (z) => S(C('#2F9E6A'), 0.55, z)));
  quad([[G.wall, 0, zA], [G.wall, 0.95, zA], [G.wall, 0.95, L], [G.wall, 0, L]], zg(G.wall, 0.5, zs, (z) => S(shade(WALL, -0.12), 0.4, z)));
  for (let i = 0, z = 3.5 + rnd(1, sd) * 2; z < L - 3; z += 9.6, i++) {
    const a0 = C(['#E8E4F4', '#F2D27A', '#9FD0E8', '#B8E0B0'][Math.floor(rnd(i, sd + 7) * 4)]);
    quad([[G.wall - 0.02, 1.35, z], [G.wall - 0.02, 2.55, z], [G.wall - 0.02, 2.55, z + 2.6], [G.wall - 0.02, 1.35, z + 2.6]], css(lit(a0, z)));
    const q0 = px([G.wall - 0.03, 2.2, z + 0.4]);
    const q1 = px([G.wall - 0.03, 1.7, z + 2.0]);
    marks(c, Math.min(q0[0], q1[0]), Math.min(q0[1], q1[1]), Math.abs(q1[0] - q0[0]), Math.abs(q1[1] - q0[1]),
      css(lit(shade(a0, -0.35), z)), i * 3 + sd, 2);
  }

  // ---- the floor: polished stone with the lights in it, the tactile strip, the edge ---------------------
  const FLOOR = C('#BFC1BA');
  quad([[0, 0, zA], [G.wall, 0, zA], [G.wall, 0, L], [0, 0, L]], zg(3, 0, zs, (z) => S(FLOOR, 0.8, z)));
  c.save();
  c.globalCompositeOperation = 'lighter';
  for (const sx of [0.95, 4.15]) {
    quad([[sx - 0.5, 0.003, zA + 2], [sx + 0.5, 0.003, zA + 2], [sx + 0.5, 0.003, L], [sx - 0.5, 0.003, L]],
      zg(sx, 0, [zA + 2, zA + 10, L], (z) => css(lit(strip, z), 0.1 + 0.08 * fz(z))));
  }
  c.restore();
  quad([[0.5, 0.004, zA], [0.8, 0.004, zA], [0.8, 0.004, L], [0.5, 0.004, L]], zg(0.65, 0, zs, (z) => S(C('#E2BC3A'), 0.85, z)));
  quad([[0, 0.004, zA], [0.12, 0.004, zA], [0.12, 0.004, L], [0, 0.004, L]], zg(0.06, 0, zs, (z) => S(C('#E6E6E0'), 0.9, z)));
  // the edge's face down to the track bed, seen only from the track side of the edge
  if (P.eye[0] < 0) quad([[0, G.pit, zA], [0, 0, zA], [0, 0, L], [0, G.pit, L]], zg(0, -0.5, zs, (z) => S(C('#5A5E62'), 0.35, z)));

  // ---- the edge doors: glass panels on posts, sliding doors where the train's doors stop -----------------
  const doors = o.doors ?? (train ? subwayDoorZs(train.zFront, train.cars ?? 6) : subwayDoorZs(-14, 6));
  const openAt = (i: number): number => clamp(typeof o.open === 'function' ? o.open(i) : o.open ?? 0);
  const bh = G.barrier;
  const glassC = mix(F.light.upper, C('#DDEFF0'), 0.5);
  quad([[0.02, 0.05, zA], [0.02, bh, zA], [0.02, bh, L], [0.02, 0.05, L]], zg(0, 1, zs, (z) => css(mix(glassC, fogC, fz(z)), 0.16)));
  const steel = C('#9AA4A8');
  const posts = new Path2D();
  const postW = (z: number) => 0.05 * P.s([0, 0, z]);
  for (let z = zA + 0.5; z < L; z += 1.3) {
    if (doors.some((d) => Math.abs(z - d) < 1.0)) continue;
    const a = px([0.02, 0, z]);
    const b = px([0.02, bh, z]);
    const w = postW(z);
    posts.rect(a[0] - w / 2, b[1], w, a[1] - b[1]);
  }
  c.fillStyle = S(steel, 0.7, 12);
  c.fill(posts);
  doors.forEach((dz, i) => {
    if (dz < zA - 1 || dz > L) return;
    const op = openAt(i);
    const half = 0.95;
    for (const s of [-1, 1]) {
      // each leaf slides from the centre out behind the fixed panels
      const z0 = dz + s * half * op;
      const z1 = z0 + s * half;
      const leaf: V3[] = [[0.03, 0.05, z0], [0.03, bh - 0.05, z0], [0.03, bh - 0.05, z1], [0.03, 0.05, z1]];
      quad(leaf, css(mix(glassC, fogC, fz(dz)), 0.22));
      c.beginPath();
      if (P.quad(c, leaf)) {
        c.strokeStyle = css(F.ink(at(steel, 0.7, dz)));
        c.lineWidth = lw(dz, 0.035);
        c.stroke();
      }
    }
    // the door's posts and its lamp on the rail (green shut, amber moving)
    for (const s of [-1, 1]) {
      const a = px([0.02, 0, dz + s * 1.0]);
      const b = px([0.02, bh + 0.08, dz + s * 1.0]);
      const w = postW(dz) * 1.8;
      c.fillStyle = S(shade(steel, -0.1), 0.6, dz);
      c.fillRect(a[0] - w / 2, b[1], w, a[1] - b[1]);
    }
    const moving = op > 0.02 && op < 0.98;
    const lq = px([0.02, bh + 0.12, dz]);
    glowAt(c, lq[0], lq[1], 0.18 * P.s([0, bh, dz]), lit(moving ? C('#FFB040') : C('#60E090'), dz), 0.9);
  });
  // the top rail along the doors
  const r0 = px([0.02, bh, zA + 0.3]);
  const r1 = px([0.02, bh, L]);
  c.strokeStyle = S(C('#C8CED2'), 0.85, 6);
  c.lineWidth = lw(zA + 3, 0.06);
  c.lineCap = 'round';
  c.beginPath();
  c.moveTo(r0[0], r0[1]);
  c.lineTo(r1[0], r1[1]);
  c.stroke();

  // ---- pillars and what stands on the platform, far to near ----------------------------------------------
  const items: Array<{d: number; draw: () => void}> = [];
  const add = (p: V3, draw: () => void) => items.push({d: P.depth(p), draw});
  const PIL = C('#E0E3DE');
  for (let z = zA + 6.5 + rnd(2, sd) * 1.5; z < L - 1; z += 9.6) {
    const zc = z;
    add([G.pillarX, 0, zc], () => {
      const a = px([G.pillarX, 0, zc]);
      const b = px([G.pillarX, G.ceil, zc]);
      const r = G.pillarR * P.s([G.pillarX, 0, zc]);
      const rt = G.pillarR * P.s([G.pillarX, G.ceil, zc]);
      const g = c.createLinearGradient(a[0] - r, 0, a[0] + r, 0);
      g.addColorStop(0, S(PIL, 0.3, zc));
      g.addColorStop(0.32, S(PIL, 0.85, zc));
      g.addColorStop(0.45, css(mix(at(PIL, 1, zc), [1, 1, 1], 0.25)));
      g.addColorStop(1, S(PIL, 0.22, zc));
      c.fillStyle = g;
      c.beginPath();
      c.moveTo(a[0] - r, a[1]);
      c.lineTo(b[0] - rt, b[1]);
      c.lineTo(b[0] + rt, b[1]);
      c.lineTo(a[0] + r, a[1]);
      c.closePath();
      c.fill();
      const band0 = px([G.pillarX, 0.95, zc]);
      const band1 = px([G.pillarX, 1.1, zc]);
      c.fillStyle = S(C('#2F9E6A'), 0.6, zc);
      c.fillRect(band0[0] - r * 0.99, band1[1], r * 1.98, band0[1] - band1[1]);
      // its soft reflection in the polished floor
      const g2 = c.createLinearGradient(0, a[1], 0, a[1] + r * 3);
      g2.addColorStop(0, S(PIL, 0.7, zc, 0.35));
      g2.addColorStop(1, S(PIL, 0.7, zc, 0));
      c.fillStyle = g2;
      c.fillRect(a[0] - r * 0.8, a[1], r * 1.6, r * 3);
    });
  }
  o.fill?.(add, P);
  items.sort((a, b) => b.d - a.d);
  for (const it of items) it.draw();
  return {P, doors};
}

type Quad = (pts: V3[], style: string | CanvasGradient) => void;

/** The train in three-quarter view: its side toward the platform and, while it is still ahead of the
 *  camera, its cab; windows lit from inside; a speed smear while it runs. */
function drawTrain3q(F: Frame, P: Persp, tr: Train3q, L: number, at: (b: RGB, w: number, z: number) => RGB,
  lit: (c: RGB, z: number) => RGB, quad: Quad, lw: (z: number, k: number) => number): void {
  const c = F.ctx;
  const G = PLAT;
  const ez = P.eye[2];
  const cars = tr.cars ?? 6;
  const blur = clamp(Math.abs(tr.v ?? 0) / 14);
  const open = clamp(tr.open ?? 0);
  const silver = C('#C9CED3');
  const stripe = C('#2F9E6A');
  const x = G.car;
  const top = 2.55;
  const bot = -0.75;
  const inside = C('#EAF4EE');
  const zMin = ez + 0.3;
  for (let q = cars - 1; q >= 0; q--) {
    const zf = tr.zFront + q * (CAR_L + CAR_GAP);
    const zr = zf + CAR_L;
    if (zr < zMin || zf > L) continue;
    const a = Math.max(zf, zMin);
    const b = Math.min(zr, L);
    const zm = (a + b) / 2;
    // the side: silver lit from the ceiling, darker low
    const side = (y0: number, y1: number, col: string | CanvasGradient) => quad([[x, y0, a], [x, y1, a], [x, y1, b], [x, y0, b]], col);
    side(bot, top, css(at(silver, 0.62, zm)));
    side(1.9, top, css(mix(at(silver, 0.85, zm), [1, 1, 1], 0.08)));
    side(bot, 0.12, css(at(shade(silver, -0.25), 0.3, zm)));
    side(0.28, 0.5, css(at(stripe, 0.65, zm)));
    // windows and doors (the cars' insides lit), smeared into one band at speed
    const dz = (d: number) => zr - d;
    for (let k = 0; k < 4; k++) {
      const dc = dz(CAR_DOORS[k]);
      const half = 0.7;
      const gapW = half * open;
      const d0 = dc - half;
      const d1 = dc + half;
      if (d1 > zMin && d0 < L) {
        const dd0 = Math.max(d0, zMin);
        const door: V3[] = [[x, 0.02, dd0], [x, 2.3, dd0], [x, 2.3, d1], [x, 0.02, d1]];
        quad(door, css(at(shade(silver, -0.04), 0.55, dc), 1 - 0.6 * blur));
        c.beginPath();
        if (blur < 0.6 && P.quad(c, door)) {
          c.strokeStyle = css(F.ink(at(silver, 0.5, dc), 0.7), 1 - blur);
          c.lineWidth = lw(dc, 0.022);
          c.stroke();
        }
        if (gapW > 0.02) quad([[x, 0.02, Math.max(dc - gapW, zMin)], [x, 2.3, Math.max(dc - gapW, zMin)], [x, 2.3, dc + gapW], [x, 0.02, dc + gapW]],
          css(lit(inside, dc)));
        // the door windows
        for (const s of [-1, 1]) {
          const w0 = s < 0 ? dc - gapW - half * 0.85 : dc + gapW + half * 0.15;
          const w1 = w0 + half * 0.7;
          if (w1 < zMin) continue;
          quad([[x, 1.05, Math.max(w0, zMin)], [x, 2.05, Math.max(w0, zMin)], [x, 2.05, w1], [x, 1.05, w1]], css(mix(lit(inside, dc), at(C('#2A343A'), 0.3, dc), 0.55), 1 - 0.5 * blur));
        }
      }
      if (k < 3) {
        const w0 = dc + half + 0.5;
        const w1 = dz(CAR_DOORS[k + 1]) - half - 0.5;
        if (w1 > zMin && w0 < L) {
          const wz0 = Math.max(w0, zMin);
          const zc = (wz0 + w1) / 2;
          quad([[x, 0.85, wz0], [x, 2.0, wz0], [x, 2.0, w1], [x, 0.85, w1]], css(mix(lit(inside, zc), at(C('#2A343A'), 0.3, zc), 0.42), 1 - 0.55 * blur));
          // the riders inside: heads and shoulders against the lit car (packed at rush hour)
          if (blur < 0.7) {
            const sil = new Path2D();
            const n = 3 + Math.floor(rnd(q * 7 + k, 61) * 3);
            for (let j = 0; j < n; j++) {
              const z = lerp(wz0 + 0.3, w1 - 0.3, (j + 0.5 + 0.6 * (rnd(j + k * 9, q + 62) - 0.5)) / n);
              if (z < wz0 || z > w1) continue;
              const hy = 1.42 + 0.14 * rnd(j + k * 9, q + 63);
              const hp = P.pt([x - 0.6, hy, z]);
              const s = P.s([x - 0.6, hy, z]);
              sil.moveTo(hp[0] + 0.11 * s, hp[1]);
              sil.ellipse(hp[0], hp[1], 0.11 * s * 0.5, 0.12 * s, 0, 0, TAU);
              const sp = P.pt([x - 0.6, 0.85, z]);
              sil.rect(sp[0] - 0.12 * s, hp[1] + 0.12 * s, 0.24 * s, sp[1] - hp[1] - 0.12 * s);
            }
            c.save();
            c.beginPath();
            P.quad(c, [[x, 0.85, wz0], [x, 2.0, wz0], [x, 2.0, w1], [x, 0.85, w1]]);
            c.clip();
            c.fillStyle = css(at(C('#3A4248'), 0.3, zc), 0.75 * (1 - blur));
            c.fill(sil);
            c.restore();
          }
        }
      }
    }
    if (blur > 0.02) {
      side(0.85, 2.0, css(lit(inside, zm), 0.5 * blur));
      // long streaks of the lights sliding on the silver
      const ss = new Path2D();
      for (let s = 0; s < 7; s++) {
        const y = 0.6 + s * 0.3 + 0.1 * rnd(s, q);
        const A = P.pt([x, y, a]);
        const B = P.pt([x, y, b]);
        ss.moveTo(A[0], A[1]);
        ss.lineTo(B[0], B[1]);
      }
      c.strokeStyle = css([1, 1, 1], 0.22 * blur);
      c.lineWidth = lw(zm, 0.03);
      c.stroke(ss);
    }
    // the dark gap to the next car
    if (zr + CAR_GAP > zMin && zr < L) quad([[x, bot, Math.max(zr, zMin)], [x, top - 0.2, Math.max(zr, zMin)], [x, top - 0.2, zr + CAR_GAP], [x, bot, zr + CAR_GAP]], css(at(C('#2A2E32'), 0.2, zr)));
    // the outline of the car's side (it moves: line art)
    c.beginPath();
    if (P.quad(c, [[x, bot, a], [x, top, a], [x, top, b], [x, bot, b]])) {
      c.strokeStyle = css(F.ink(at(silver, 0.6, zm)));
      c.lineWidth = lw(zm, 0.025);
      c.stroke();
    }
    // the cab, while it is ahead of the camera
    if (q === 0 && zf > zMin) {
      const cab: V3[] = [[G.carFar, bot, zf], [G.carFar, top - 0.1, zf], [x, top - 0.1, zf], [x, bot, zf]];
      const zc = zf - 0.01;
      quad(cab, css(at(shade(silver, -0.06), 0.45, zf)));
      // a wide dark windscreen with the lit header above it, the line's colour low
      quad([[G.carFar + 0.18, 0.95, zc], [G.carFar + 0.18, 2.3, zc], [x - 0.18, 2.3, zc], [x - 0.18, 0.95, zc]],
        css(mix(at(C('#161C22'), 0.3, zf), F.light.upper, 0.1)));
      quad([[G.carFar + 0.5, 2.0, zc - 0.01], [G.carFar + 0.5, 2.22, zc - 0.01], [x - 0.5, 2.22, zc - 0.01], [x - 0.5, 2.0, zc - 0.01]],
        css(lit(C('#FFB850'), zf)));
      quad([[G.carFar, 0.28, zc], [G.carFar, 0.5, zc], [x, 0.5, zc], [x, 0.28, zc]], css(at(stripe, 0.6, zf)));
      c.beginPath();
      if (P.quad(c, cab)) {
        c.strokeStyle = css(F.ink(at(silver, 0.5, zf)));
        c.lineWidth = lw(zf, 0.03);
        c.stroke();
      }
      const lamps = clamp(tr.lamps ?? 1);
      if (lamps > 0) {
        for (const hx of [G.carFar + 0.45, x - 0.45]) {
          const h = P.pt([hx, 0.75, zf - 0.02]);
          const s = P.s([hx, 0.75, zf]);
          glowAt(c, h[0], h[1], 0.22 * s, C('#FFFBEA'), lamps);
          glowAt(c, h[0], h[1], 1.6 * s, C('#FFF0C8'), 0.45 * lamps);
        }
        const mid = P.pt([(G.carFar + x) / 2, 0.75, zf]);
        glowAt(c, mid[0], mid[1], 5 * P.s([0, 0, zf]), C('#FFF4DA'), 0.25 * lamps * clamp(1 - (zf - ez) / 70), 0.6);
      }
    }
  }
}

