/**
 * sets/interiors_campus: the university's rooms (part 3), in perspective (sets/room).
 *
 *   library(F, o)     long tables with green-shaded lamps, shelves on both walls, a tall window
 *                     grid onto the night; lamps(i) 0..1 lights lamp i (default: a seeded few)
 *   uniDorm(F, o)     the university dorm for four: loft beds over desks on both side walls, a
 *                     window at the end, a mirror by the door; o.items(R) queues what stands on the
 *                     floor between the desks (a low table, a hotpot, people) for the far-to-near pass
 *
 * Same conventions as sets/interiors: o.cam (a PerspOpts), o.who (a person at a seat, called inside
 * the far-to-near pass), o.light, o.out; returns the seats and the window corners.
 *
 *   F.light = ROOM_LIGHTS.lamp;
 *   const a = library(F, {lamps: (i) => (i === 5 ? 1 : 0), who: (s, i) => i === 10 && student(F, s)});
 */
import type {Frame} from '../frame';
import {Pt, clamp, rnd} from '../core';
import {C, WARM, emit, glowAt} from './paint';
import {Persp, PerspOpts, V3} from './persp';
import {Room} from './room';
import {RoomAnchors, RoomOpts, Seat, outside} from './interiors';

const persp = (d: PerspOpts, o?: Partial<PerspOpts>) => new Persp({...d, ...o});
const seatAt = (R: Room, p: V3, row: number, col: number): Seat => ({p, at: R.pt(p), s: R.s(p), row, col});

// ---- the university dorm --------------------------------------------------------------------------------------
export interface UniDormAnchors extends RoomAnchors {
  /** The floor between the desks (a low table's centre on the floor). */
  mid: Seat;
  /** The mirror's corners on the right wall by the door (world points), its centre in room metres. */
  mirror: Pt[];
  mirrorAt: V3;
  /** The desk lamps' heads (world points). */
  lamps: Pt[];
}

const DORM_CLOTH = ['#7E9CC8', '#C88E7A', '#9AB88A', '#D8C27A'].map(C);

/** One loft bed over a desk against a side wall from z to z + 2 (posts, the bed deck at 1.75 m, a
 *  mattress and a blanket, a ladder at the window end; under it a desk with a shelf, books and a
 *  lamp). part 'back' is the wall side and the desk, 'front' the aisle posts, rail and ladder. */
function loft(R: Room, side: 'left' | 'right', z: number, seed: number, part: 'back' | 'front', lampOn: number): void {
  const x0 = side === 'left' ? 0.02 : R.r.w - 0.97;
  const x1 = x0 + 0.95;
  const frame = C('#C8CCD0');
  const aisleX = side === 'left' ? x1 - 0.05 : x0;
  const wallX = side === 'left' ? x0 : x1 - 0.05;
  const nIn: V3 = [side === 'left' ? 1 : -1, 0, 0];
  if (part === 'front') {
    for (const pz of [z, z + 1.95]) R.box([aisleX, 0, pz], [aisleX + 0.05, 2.25, pz + 0.05], frame);
    R.box([aisleX, 2.15, z + 0.5], [aisleX + 0.04, 2.19, z + 1.95], frame);
    R.box([aisleX, 1.7, z], [aisleX + 0.05, 1.8, z + 2.0], frame);
    const lz = z + 1.6;
    R.box([aisleX - 0.01, 0, lz], [aisleX + 0.04, 1.75, lz + 0.04], frame);
    R.lines([0.35, 0.75, 1.15, 1.55].map((y): [V3, V3] => [[aisleX + 0.02, y, lz], [aisleX + 0.02, y, z + 1.95]]),
      R.S(frame, nIn, [aisleX, 1, lz]), Math.max(1, 0.03 * R.s([aisleX, 1, lz])));
    // a towel or a shirt hung on the rail
    if (rnd(seed, 4) < 0.75) {
      const hz = z + 0.6 + 0.4 * rnd(seed, 5);
      const sx = side === 'left' ? aisleX + 0.05 : aisleX - 0.01;
      R.poly([[sx, 2.17, hz], [sx, 2.17, hz + 0.35], [sx, 1.62, hz + 0.33], [sx, 1.6, hz + 0.02]],
        R.S(DORM_CLOTH[Math.floor(rnd(seed, 6) * 4)], nIn, [sx, 1.9, hz]));
    }
    return;
  }
  for (const pz of [z, z + 1.95]) R.box([wallX, 0, pz], [wallX + 0.05, 2.25, pz + 0.05], frame);
  // the bed deck, mattress, blanket, pillow
  R.box([x0 + 0.02, 1.72, z + 0.02], [x1 - 0.02, 1.78, z + 1.98], C('#9AA2AA'));
  R.box([x0 + 0.05, 1.78, z + 0.04], [x1 - 0.05, 1.88, z + 1.96], C('#ECE8DE'));
  const fold = 0.5 + 0.5 * rnd(seed, 1);
  R.box([x0 + 0.06, 1.88, z + 0.05 + fold], [x1 - 0.06, 1.98 + 0.05 * rnd(seed, 2), z + 1.95], DORM_CLOTH[Math.floor(rnd(seed, 3) * 4)]);
  R.box([x0 + 0.15, 1.88, z + 0.08], [x1 - 0.15, 1.97, z + 0.42], C('#F4F0E8'));
  // the desk: a top, a shelf on the wall above it with books, a lamp
  const dx0 = side === 'left' ? x0 : x0 + 0.3;
  const dx1 = side === 'left' ? x1 - 0.3 : x1;
  R.box([dx0, 0.72, z + 0.1], [dx1, 0.77, z + 1.6], C('#B8946A'), C('#D2AE80'));
  R.box([side === 'left' ? dx0 : dx1 - 0.05, 0, z + 0.1], [side === 'left' ? dx0 + 0.05 : dx1, 0.72, z + 1.6], C('#A88660'));
  const shX0 = side === 'left' ? x0 + 0.02 : x1 - 0.3;
  R.box([shX0, 1.25, z + 0.15], [shX0 + 0.28, 1.28, z + 1.55], C('#B8946A'));
  let bz = z + 0.2;
  for (let i = 0; bz < z + 1.0; i++) {
    const t = 0.03 + 0.04 * rnd(i, seed + 7);
    const h = 0.18 + 0.12 * rnd(i, seed + 8);
    R.box([shX0 + 0.04, 1.28, bz], [shX0 + 0.24, 1.28 + h, bz + t],
      C(['#A84A3A', '#3E5E8E', '#D8C08A', '#4E7A5A', '#E8E0CC'][Math.floor(rnd(i, seed + 9) * 5)]));
    bz += t + 0.006;
  }
  // a closed laptop or a stack of paper, a mug
  const mx = side === 'left' ? dx0 + 0.25 : dx1 - 0.35;
  R.box([mx, 0.77, z + 0.5], [mx + 0.1, 0.79, z + 0.85], C(['#C8CCD2', '#E8E4DA'][Math.floor(rnd(seed, 10) * 2)]));
  R.box([mx + 0.02, 0.77, z + 1.1], [mx + 0.08, 0.86, z + 1.16], C(['#E8E0D0', '#C83A30', '#3E6A8A'][Math.floor(rnd(seed, 11) * 3)]));
  // the lamp: a stem and a shade near the window end
  const lx = side === 'left' ? dx0 + 0.15 : dx1 - 0.15;
  R.box([lx - 0.02, 0.77, z + 1.4], [lx + 0.02, 1.05, z + 1.44], C('#5A5E66'));
  R.box([lx - 0.08, 1.02, z + 1.32], [lx + 0.08, 1.08, z + 1.5], lampOn > 0.05 ? C('#F4E2B0') : C('#3A3E46'));
  // a chair pushed in, its back to the aisle
  const cx = side === 'left' ? x1 - 0.12 : x0 + 0.12;
  R.box([cx - 0.2, 0.42, z + 0.6], [cx + 0.2, 0.46, z + 1.0], C('#5A6E86'));
}

/** The university dorm at night (see the header). o.light 0..1 the ceiling tube; lamps(i) the four
 *  desk lamps (left far, left near, right far, right near); o.who is called for the four desk
 *  chairs (i 0..3, the same order) between the desk and the aisle-side posts; o.items(R) queues
 *  things on the floor with R.add (room metres). */
export function uniDorm(F: Frame, o: RoomOpts & {lamps?: (i: number) => number; items?: (R: Room) => void} = {}):
  UniDormAnchors {
  const P = persp({x: 960, y: 560, f: 760, eye: [2.1, 1.55, 0.35], pitch: -0.05}, o.cam);
  const tube = o.light ?? 0;
  const R = new Room(F, P, {w: 4.2, h: 3.0, d: 6.4, key: [0.1, 0.6, 1], lamp: 0.45 + 0.5 * tube, fall: 0.2});
  R.shell({floor: C('#C2B4A0'), wall: C('#F0EBE0'), ceil: C('#F2F0EA'), dado: {h: 0.12, col: C('#9A8E80')}, tiles: 0.6});
  const win = R.window('back', 1.05, 3.15, 0.95, 2.55, {bars: [0.5], rails: [0.3],
    outside: (bb) => outside(F, F.ctx, bb, o.out ?? 'city', 5), curtain: {col: C('#8EA8C0'), l: 0.16, r: 0.12},
    sun: [0.1, 0.5, 1], sunCol: C('#B8C8F0'), sunA: 0.12});
  // posters and a small mirror by the door on the right wall
  R.poster('left', 4.7, 2.5, 0.42, 0.56, (o.seed ?? 4) + 1);
  R.poster('right', 5.0, 2.45, 0.5, 0.36, (o.seed ?? 4) + 2);
  const mirrorAt: V3 = [R.r.w - 0.01, 1.55, 1.05];
  const mq: V3[] = [[R.r.w - 0.01, 1.2, 0.8], [R.r.w - 0.01, 1.2, 1.3], [R.r.w - 0.01, 1.9, 1.3], [R.r.w - 0.01, 1.9, 0.8]];
  R.poly(mq.map((p): V3 => [p[0] + 0.005, p[1] + (p[1] > 1.5 ? 0.04 : -0.04), p[2] + (p[2] > 1 ? 0.04 : -0.04)]),
    R.S(C('#8A6E52'), [-1, 0, 0], mirrorAt));
  R.poly(mq, R.S(C('#C8D4DC'), [-1, 0, 0], mirrorAt));
  const lampOf = (i: number): number => clamp(o.lamps ? o.lamps(i) : 0);
  const seats: Seat[] = [];
  const lampPts: Pt[] = [];
  let k = 0;
  for (const side of ['left', 'right'] as const) {
    for (const z of [4.1, 1.9]) {
      const i = k++;
      const sd = (o.seed ?? 4) * 7 + i * 13;
      const sx = side === 'left' ? 1.05 : R.r.w - 1.05;
      const seat = seatAt(R, [sx, 0.45, z + 0.85], 0, i);
      seats.push(seat);
      const lx = side === 'left' ? 0.17 : R.r.w - 0.17;
      const lp = R.pt([lx, 1.02, z + 1.41]);
      lampPts.push(lp);
      R.add([side === 'left' ? 0.5 : R.r.w - 0.5, 1, z + 1], () => {
        loft(R, side, z, sd, 'back', lampOf(i));
        // the lamp's light, inside the pass so whoever sits nearer covers it
        const on = lampOf(i);
        if (on > 0.02) {
          glowAt(F.ctx, lp[0], lp[1] + 0.25 * seat.s, 0.9 * seat.s, emit(F, WARM), 0.5 * on, 0.55);
          glowAt(F.ctx, lp[0], lp[1], 0.22 * seat.s, emit(F, C('#FFF2D0')), 0.7 * on, 0.5);
        }
        if (o.who) o.who(seat, i);
        loft(R, side, z, sd, 'front', lampOf(i));
      });
    }
  }
  const mid = seatAt(R, [R.r.w / 2, 0, 3.4], 0, 0);
  if (o.items) o.items(R);
  R.tube(R.r.w / 2, 3.2, 1.2, tube, 'x');
  R.flush();
  return {room: R, seats, windows: [win], mid, mirror: mq.map((p) => R.pt(p)), mirrorAt, lamps: lampPts};
}

// ---- the library ----------------------------------------------------------------------------------------------
function shelves(R: Room, side: 'left' | 'right', z0: number, z1: number, seed: number): void {
  const x0 = side === 'left' ? 0 : R.r.w - 0.4;
  const x1 = x0 + 0.4;
  const face = side === 'left' ? x1 : x0;
  const n: V3 = [side === 'left' ? 1 : -1, 0, 0];
  R.box([x0, 0, z0], [x1, 2.4, z1], C('#8A6A4A'));
  const mid: V3 = [face, 1.2, (z0 + z1) / 2];
  R.poly([[face, 0.08, z0 + 0.05], [face, 0.08, z1 - 0.05], [face, 2.32, z1 - 0.05], [face, 2.32, z0 + 0.05]], R.S(C('#3E3028'), n, mid));
  for (let b = 0; b < 5; b++) {
    const y = 0.1 + b * 0.45;
    let z = z0 + 0.06;
    let i = 0;
    while (z < z1 - 0.08) {
      const t = 0.03 + 0.05 * rnd(i + b * 100, seed);
      const h = 0.25 + 0.14 * rnd(i + b * 100, seed + 1);
      const gap = rnd(i + b * 100, seed + 2) < 0.06 ? 0.15 : 0;
      const col = C(['#A84A3A', '#3E5E8E', '#D8C08A', '#4E7A5A', '#E8E0CC', '#7A4A6A', '#C88A4A'][Math.floor(rnd(i + b * 100, seed + 3) * 7)]);
      R.poly([[face, y, z], [face, y, z + t], [face, y + h, z + t], [face, y + h, z]], R.S(col, n, [face, y, z]));
      z += t + gap + 0.004;
      i++;
    }
    R.poly([[face + n[0] * 0.01, y - 0.03, z0], [face + n[0] * 0.01, y - 0.03, z1], [face + n[0] * 0.01, y, z1], [face + n[0] * 0.01, y, z0]],
      R.S(C('#9A7A56'), [0, 1, 0], mid));
  }
}

/** The library at night (see the header); lamps(i) 0..1 lights lamp i (default: a seeded few);
 *  clock the wall clock's time of day in seconds (default 22:40 running with F.t). */
/** pool scales the reading lamps' warm pools (1 the default; more for a dark hall lit by its lamps). */
export function library(F: Frame, o: RoomOpts & {lamps?: (i: number) => number; clock?: number; pool?: number} = {}): RoomAnchors {
  const P = persp({x: 960, y: 560, f: 760, eye: [4.5, 1.5, 0.3], pitch: -0.06}, o.cam);
  const R = new Room(F, P, {w: 9, h: 4.2, d: 13, key: [0, 1, 0.2], lamp: 0.35 + 0.4 * (o.light ?? 0.3), fall: 0.35});
  R.shell({floor: C('#8E6E52'), wall: C('#E8DCC8'), ceil: C('#D8CEBE'), dado: {h: 0.9, col: C('#8A6A4A')}});
  const wins: Pt[][] = [];
  for (let i = 0; i < 3; i++) {
    const u = 1.6 + i * 2.6;
    wins.push(R.window('back', u, u + 2.0, 0.9, 3.7, {bars: [0.33, 0.67], rails: [0.2, 0.45, 0.7],
      outside: (bb) => outside(F, F.ctx, bb, o.out ?? 'night', i), frame: C('#6E5A44')}));
  }
  R.clock('back', 0.9, 3.2, 0.22, o.clock ?? 22 * 3600 + 40 * 60 + F.t);
  for (const side of ['left', 'right'] as const) for (const z of [1, 4.2, 7.4, 10.6]) R.add([side === 'left' ? 0.2 : 8.8, 1.2, z + 1.4],
    () => shelves(R, side, z, z + 2.9, z * 10 + (side === 'left' ? 1 : 2)));
  const seats: Seat[] = [];
  const lamps: Array<[V3, number]> = [];
  for (const tx of [2.6, 6.4]) {
    for (let r = 0; r < 4; r++) {
      const z = 2 + r * 2.6;
      R.add([tx, 0.5, z + 1], () => {
        R.box([tx - 0.6, 0.72, z], [tx + 0.6, 0.77, z + 2.2], C('#6E4A32'), C('#8A5E3E'));
        for (const lx of [tx - 0.55, tx + 0.5]) for (const lz of [z + 0.05, z + 2.1]) R.box([lx, 0, lz], [lx + 0.06, 0.72, lz + 0.06], C('#5A3E2A'));
      });
      for (let k = 0; k < 2; k++) {
        const lz = z + 0.55 + k * 1.1;
        const i = lamps.length;
        const on = o.lamps ? clamp(o.lamps(i)) : rnd(i, 3) < 0.4 ? 1 : 0;
        lamps.push([[tx, 1.05, lz], on]);
        R.add([tx, 0.9, lz], () => {
          R.box([tx - 0.02, 0.77, lz - 0.02], [tx + 0.02, 1.0, lz + 0.02], C('#B89A5A'));
          R.box([tx - 0.12, 0.98, lz - 0.28], [tx + 0.12, 1.08, lz + 0.28], C('#2E6A4C'), C('#3E7E5C'));
        });
        for (const s of [-1, 1]) {
          const p: V3 = [tx + s * 0.85, 0.45, lz];
          const seat = seatAt(R, p, r, s);
          const si = seats.length;
          seats.push(seat);
          R.add(p, () => {
            R.box([tx + s * 0.95 - 0.2, 0, lz - 0.2], [tx + s * 0.95 + 0.2, 0.45, lz + 0.2], C('#6E4A32'), C('#8A5E3E'));
            R.box(s < 0 ? [tx - 1.17, 0.45, lz - 0.2] : [tx + 1.13, 0.45, lz - 0.2], s < 0 ? [tx - 1.13, 0.95, lz + 0.2] : [tx + 1.17, 0.95, lz + 0.2], C('#6E4A32'));
            if (o.who) o.who(seat, si);
          });
        }
      }
    }
  }
  R.flush();
  const c = F.ctx;
  for (const [p, on] of lamps) {
    if (on < 0.02) continue;
    const s = R.s(p);
    const q = R.pt([p[0], 0.78, p[2]]);
    const pool = o.pool ?? 1;
    glowAt(c, q[0], q[1], 0.9 * s * Math.sqrt(pool), emit(F, WARM), Math.min(0.9, 0.45 * on * pool), 0.45);
    const h = R.pt([p[0], 0.97, p[2]]);
    glowAt(c, h[0], h[1], 0.3 * s, emit(F, C('#FFF2D0')), Math.min(0.9, 0.6 * on * Math.sqrt(pool)), 0.4);
  }
  return {room: R, seats, windows: wins};
}
