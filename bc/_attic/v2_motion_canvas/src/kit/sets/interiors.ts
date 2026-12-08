/**
 * sets/interiors: the school's rooms, in perspective (sets/room on sets/persp).
 *
 *   classroom(F, o)   evening self-study: rows of paired desks with test books stacked like city
 *                     blocks, fluorescent tubes, blackboard, windows with the night (or the day)
 *   dorm(F, o)        eight bunks (four double bunks), lockers, a window with the moon throwing
 *                     its patch on the floor, a phone's glow on a top bunk
 *   examHall(F, o)    single desks spaced apart with papers, a wall clock (its hands are o.clock
 *                     seconds), two ceiling fans turning with t, June light through the windows
 *
 * The university's rooms are in sets/interiors_campus (the library), the city's in
 * sets/interiors_city; both build on the Seat, Who, RoomAnchors and outside() exported here.
 *
 * Every room takes a camera (o.cam: a PerspOpts, defaults per room), o.who (a person at a seat:
 * called inside the far-to-near pass so desks in front cover them), o.light (the room's lamps 0..1)
 * and returns its anchors: seats (room point, world point, world units per metre), the window
 * corners. Set F.light to one of ROOM_LIGHTS (or a mix) before calling: the tubes want a white
 * key, the dorm the moon's.
 *
 *   F.light = ROOM_LIGHTS.tubes;
 *   const a = classroom(F, {who: (s, i) => i === 9 && teen(F, s.at, s.s)});
 *   a.seats[9].at  // where the Teen sits; a.windows[0] the window glass (world points)
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, css, hex, mix, rnd, shade} from '../core';
import {LIGHTS, Light} from '../light';
import {C, Ctx, SCREEN, WARM, emit, glowAt} from './paint';
import {Persp, PerspOpts, V3} from './persp';
import {Room, Wall} from './room';

export interface Seat {p: V3; at: Pt; s: number; row: number; col: number}
export type Who = (s: Seat, i: number) => void;
export interface RoomAnchors {room: Room; seats: Seat[]; windows: Pt[][]}

/** Lights for rooms: tubes (cool white), lamp-lit night study, moonlit dorm, June glare. */
export const ROOM_LIGHTS = {
  tubes: {...LIGHTS.indoor, key: hex('#F4FAF8'), shade: hex('#8C96A6'), upper: hex('#C9D2D8'), line: hex('#26303A'),
    fog: hex('#DDE2E2'), front: 0.75} as Light,
  moon: {...LIGHTS.night, key: hex('#9FB4E8'), shade: hex('#26305A'), front: 0.5, night: 1} as Light,
  june: {...LIGHTS.indoor, key: hex('#FFFBEE'), shade: hex('#A9A6A8'), upper: hex('#E8E6E0'), fog: hex('#F2EEE6'),
    front: 0.8, warm: 0.05} as Light,
  lamp: {...LIGHTS.lamp, key: hex('#FFD9A0'), shade: hex('#2A2C44'), front: 0.55} as Light,
  office: {...LIGHTS.night, key: hex('#D8E6F4'), shade: hex('#1E2640'), front: 0.6, night: 1} as Light,
  dusk: {...LIGHTS.dusk, key: hex('#F6C29A'), shade: hex('#4E4870'), front: 0.55} as Light,
};

const WOOD = C('#D8B888');
const METAL = C('#7E98A6');
const BOOKS = ['#E9E4D6', '#C8D6E0', '#E8C9A0', '#B9CBB0', '#E6B4A8', '#F2E2A0', '#D2C8DE', '#F4F1EA'].map(C);

// ---- the world outside a window ----------------------------------------------------------------------
export type Outside = 'night' | 'moon' | 'day' | 'dusk' | 'city' | ((bb: [number, number, number, number]) => void);

/** Paint what a window shows (clipped by the caller): a sky, far roofs and lit windows, a moon. */
export function outside(F: Frame, c: Ctx, bb: [number, number, number, number], kind: Outside, seed = 0): void {
  if (typeof kind === 'function') return kind(bb);
  const [x0, y0, x1, y1] = bb;
  const w = x1 - x0;
  const h = y1 - y0;
  const night = kind === 'night' || kind === 'moon' || kind === 'city';
  const top = C(night ? '#0B1230' : kind === 'dusk' ? '#3A3A6E' : '#6FA6DC');
  const low = C(night ? '#2A3A66' : kind === 'dusk' ? '#F0A07A' : '#DCEAF2');
  const g = c.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, css(top));
  g.addColorStop(1, css(low));
  c.fillStyle = g;
  c.fillRect(x0, y0, w, h);
  if (kind === 'moon' || kind === 'night') {
    const mx = x0 + w * (0.3 + 0.4 * rnd(seed, 1));
    const my = y0 + h * 0.25;
    glowAt(c, mx, my, Math.min(w, h) * 0.5, C('#9FB4E8'), 0.5);
    c.fillStyle = css(C('#F4F2E6'));
    c.beginPath();
    c.arc(mx, my, Math.min(w, h) * 0.06, 0, TAU);
    c.fill();
  }
  // far rooftops and buildings, a few lit windows
  const n = 7;
  for (let i = 0; i < n; i++) {
    const bx = x0 + (w * i) / n + w * 0.02 * rnd(i, seed + 2);
    const bh = h * (0.12 + 0.3 * rnd(i, seed + 3)) * (kind === 'city' ? 2 : 1);
    const bw = (w / n) * (0.8 + 0.4 * rnd(i, seed + 4));
    c.fillStyle = css(mix(low, C(night ? '#0E1428' : '#7A8698'), night ? 0.8 : 0.45));
    c.fillRect(bx, y1 - bh, bw, bh);
    if (night || kind === 'dusk') {
      for (let k = 0; k < 6; k++) {
        if (rnd(i * 9 + k, seed + 5) < 0.45) continue;
        const lx = bx + bw * (0.15 + 0.7 * rnd(i * 9 + k, seed + 6));
        const ly = y1 - bh * (0.15 + 0.75 * rnd(i * 9 + k, seed + 7));
        c.fillStyle = css(emit(F, rnd(k, i) < 0.6 ? WARM : C('#DDE8F4')), 0.8);
        c.fillRect(lx, ly, Math.max(1, w * 0.012), Math.max(1, h * 0.012));
      }
    }
  }
  if (kind === 'day') {
    c.fillStyle = css(C('#7FA86A'));
    for (let i = 0; i < 5; i++) {
      c.beginPath();
      c.arc(x0 + w * (i / 4), y1, h * (0.18 + 0.1 * rnd(i, seed + 8)), 0, TAU);
      c.fill();
    }
  }
}

// ---- furniture --------------------------------------------------------------------------------------------
/** A school desk at (x, z) of width w: a pale top, a shelf under it, blue metal legs, and a stack
 *  of test books standing along the far edge (up to n books, their heights varied); paper 0..1
 *  lays an exam paper with abstract lines on it. */
export function schoolDesk(R: Room, x: number, z: number, w: number, books: number, seed: number, paper = 0): void {
  const t = 0.74;
  const dz = 0.45;
  for (const lx of [x + 0.03, x + w - 0.07]) for (const lz of [z + 0.03, z + dz - 0.07]) R.box([lx, 0, lz], [lx + 0.04, t, lz + 0.04], METAL);
  R.box([x + 0.02, t - 0.2, z + 0.04], [x + w - 0.02, t - 0.04, z + dz], shade(WOOD, -0.12));
  R.box([x, t - 0.03, z], [x + w, t, z + dz], shade(WOOD, -0.08), WOOD);
  let bx = x + 0.02;
  let i = 0;
  while (bx < x + w - 0.05 && i < books) {
    const bw = 0.05 + 0.12 * rnd(i, seed);
    const flat = rnd(i, seed + 1) < 0.4;
    const bh = flat ? 0.05 + 0.2 * rnd(i, seed + 2) : 0.18 + 0.12 * rnd(i, seed + 2);
    const col = BOOKS[Math.floor(rnd(i, seed + 3) * BOOKS.length)];
    const bz = z + dz - 0.24;
    R.box([bx, t, bz], [Math.min(bx + bw, x + w - 0.02), t + bh, bz + (flat ? 0.22 : 0.2)], col, flat ? C('#F2EEE2') : undefined);
    bx += bw + 0.005;
    i++;
  }
  if (paper > 0) {
    R.poly([[x + w * 0.25, t + 0.002, z + 0.06], [x + w * 0.75, t + 0.002, z + 0.06], [x + w * 0.78, t + 0.002, z + 0.24],
      [x + w * 0.22, t + 0.002, z + 0.24]], R.S(C('#FBFAF4'), [0, 1, 0], [x, t, z]));
    const S: Array<[V3, V3]> = [];
    for (let k = 0; k < 6; k++) {
      const zz = z + 0.08 + k * 0.026;
      S.push([[x + w * 0.3, t + 0.003, zz], [x + w * (0.45 + 0.28 * rnd(k, seed + 9)), t + 0.003, zz]]);
    }
    R.lines(S, R.S(C('#8A8A94'), [0, 1, 0], [x, t, z], 0.8 * paper), Math.max(0.6, 0.004 * R.s([x, t, z])));
  }
}

function chairSeat(R: Room, x: number, z: number): void {
  for (const lx of [x, x + 0.36]) for (const lz of [z, z + 0.34]) R.box([lx, 0, lz], [lx + 0.03, 0.44, lz + 0.03], METAL);
  R.box([x - 0.01, 0.42, z - 0.01], [x + 0.4, 0.45, z + 0.38], shade(WOOD, -0.1), WOOD);
}
function chairBack(R: Room, x: number, z: number): void {
  R.box([x, 0.45, z - 0.02], [x + 0.03, 0.85, z + 0.01], METAL);
  R.box([x + 0.36, 0.45, z - 0.02], [x + 0.39, 0.85, z + 0.01], METAL);
  R.box([x - 0.01, 0.62, z - 0.03], [x + 0.4, 0.84, z], shade(WOOD, -0.1));
}

function seatAt(R: Room, p: V3, row: number, col: number): Seat {
  return {p, at: R.pt(p), s: R.s(p), row, col};
}

/** Rows of desks with chairs and sitters, queued far to near. */
function deskRows(R: Room, o: {z0: number; cols: number[]; rows: number; dz: number; w: number;
  books: number; paper?: number; seed: number; who?: Who; skip?: (r: number, c: number) => boolean}): Seat[] {
  const seats: Seat[] = [];
  for (let r = 0; r < o.rows; r++) {
    o.cols.forEach((cx, ci) => {
      if (o.skip?.(r, ci)) return;
      const z = o.z0 + r * o.dz;
      const sd = o.seed + r * 31 + ci * 7;
      const s = seatAt(R, [cx + o.w / 2, 0.45, z - 0.3], r, ci);
      const idx = seats.length;
      seats.push(s);
      R.add([cx + o.w / 2, 0.4, z + 0.2], () => schoolDesk(R, cx, z, o.w, o.books, sd, o.paper ?? 0));
      R.add([cx + o.w / 2, 0.4, z - 0.12], () => chairSeat(R, cx + o.w / 2 - 0.2, z - 0.5));
      if (o.who) R.add([cx + o.w / 2, 0.4, z - 0.3], () => o.who!(s, idx));
      // the chair's back rest stands behind the sitter (at the chair's far edge from the desk)
      R.add([cx + o.w / 2, 0.4, z - 0.55], () => chairBack(R, cx + o.w / 2 - 0.2, z - 0.49));
    });
  }
  return seats;
}

export interface RoomOpts {cam?: Partial<PerspOpts>; who?: Who; light?: number; out?: Outside; seed?: number}
const persp = (d: PerspOpts, o?: Partial<PerspOpts>) => new Persp({...d, ...o});

// ---- the classroom -------------------------------------------------------------------------------------------
/** Evening self-study (see the header). */
export function classroom(F: Frame, o: RoomOpts = {}): RoomAnchors {
  const P = persp({x: 960, y: 560, f: 760, eye: [4.6, 1.55, 0.6], pitch: -0.12}, o.cam);
  const on = o.light ?? 1;
  const R = new Room(F, P, {w: 8, h: 3.3, d: 9.5, key: [0.1, 1, 0.1], lamp: 0.6 + 0.4 * on, fall: 0.25});
  R.shell({floor: C('#B8B2A6'), wall: C('#F1EDE2'), ceil: C('#F4F2EC'), dado: {h: 1.15, col: C('#9DC3B4')}, tiles: 0.6});
  const wins: Pt[][] = [];
  for (const z of [2.2, 5.0, 7.8]) {
    wins.push(R.window('left', z - 1.1, z + 1.1, 1.0, 2.6, {bars: [0.25, 0.5, 0.75], rails: [0.22],
      outside: (bb) => outside(F, F.ctx, bb, o.out ?? 'night', z * 10), curtain: {col: C('#7FA8C8'), l: 0.12, r: 0.06}}));
  }
  R.window('right', 3.0, 4.6, 2.2, 3.0, {bars: [0.5], sill: false, outside: (bb) => outside(F, F.ctx, bb, 'night', 9)});
  R.blackboard('back', 1.6, 6.4, 1.0, 2.25, 0.8, o.seed ?? 3);
  R.poster('back', 0.8, 1.9, 0.6, 0.8, 4);
  R.poster('back', 7.1, 2.0, 0.7, 0.5, 5);
  R.clock('back', 4.0, 2.75, 0.17, 7 * 3600 + 42 * 60 + F.t);
  for (let i = 0; i < 4; i++) R.poster('right', 6.6 - i * 0.75, 1.75, 0.6, 0.5, 11 + i, C('#F4F0E4'));
  R.box([1.2, 0, 8.4], [6.8, 0.18, 9.5], C('#C4B8A0'), C('#D2C6AE'));
  R.add([4, 0.5, 8.7], () => R.box([3.3, 0.18, 8.5], [4.7, 1.05, 9.0], C('#B89868'), C('#D8B888')));
  for (const x of [2.0, 4.0, 6.0]) for (const z of [2.5, 5.0, 7.5]) R.tube(x, z, 1.25, on);
  const seats = deskRows(R, {z0: 1.4, cols: [0.7, 1.4, 3.2, 3.9, 5.7, 6.4], rows: 6, dz: 1.08, w: 0.62, books: 14,
    seed: o.seed ?? 1, who: o.who});
  R.flush();
  return {room: R, seats, windows: wins};
}

// ---- the dorm -----------------------------------------------------------------------------------------------
export interface DormAnchors extends RoomAnchors {bunks: Array<{lower: Seat; upper: Seat}>; phone: Pt}

/** One double bunk against a side wall at z..z+2: posts, two mattresses with blankets and pillows,
 *  a ladder, a curtain on some, clothes on a post, a bag under the bed. Drawn in two passes so a
 *  sitter goes between them: part 'back' (the wall-side posts, the beds, the bag) and part 'front'
 *  (the aisle-side posts, guard rails, ladder, curtain and clothes). */
function bunk(R: Room, side: 'left' | 'right', z: number, seed: number, part: 'back' | 'front'): void {
  const x0 = side === 'left' ? 0.02 : R.r.w - 0.92;
  const x1 = x0 + 0.9;
  const frame = C('#5E7E9A');
  const wallX = side === 'left' ? x0 : x1 - 0.05;
  const aisleX = side === 'left' ? x1 - 0.05 : x0;
  if (part === 'front') {
    for (const pz of [z, z + 1.95]) R.box([aisleX, 0, pz], [aisleX + 0.05, 1.95, pz + 0.05], frame);
    // the guard rails: a frame of thin tubes (a top and a bottom bar, three uprights), not a plank
    for (const y of [0.35, 1.45]) {
      R.box([aisleX, y + 0.31, z + 0.6], [aisleX + 0.035, y + 0.35, z + 1.95], frame);
      R.box([aisleX, y + 0.1, z + 0.6], [aisleX + 0.035, y + 0.13, z + 1.95], frame);
      for (const uz of [0.6, 1.25, 1.9]) R.box([aisleX, y + 0.1, z + uz], [aisleX + 0.035, y + 0.35, z + uz + 0.03], frame);
    }
    if (rnd(seed, 4) < 0.5) {
      const cx = side === 'left' ? x1 : x0;
      R.poly([[cx, 1.35, z + 0.9], [cx, 1.35, z + 1.95], [cx, 0.3, z + 1.95], [cx, 0.3, z + 0.9]],
        R.S(C(['#7FA8C8', '#C8A87A', '#9AB88A'][Math.floor(rnd(seed, 5) * 3)]), [side === 'left' ? 1 : -1, 0, 0], [cx, 1, z + 1]));
    }
    const lx = side === 'left' ? x1 - 0.02 : x0 - 0.02;
    R.box([lx, 0, z + 0.05], [lx + 0.04, 1.9, z + 0.09], frame);
    R.box([lx, 0, z + 0.4], [lx + 0.04, 1.9, z + 0.44], frame);
    R.lines([0.4, 0.8, 1.2].map((y): [V3, V3] => [[lx + 0.02, y, z + 0.07], [lx + 0.02, y, z + 0.42]]), R.S(frame, [0, 0, -1], [lx, 1, z]),
      Math.max(1, 0.03 * R.s([lx, 1, z])));
    if (rnd(seed, 6) < 0.7) R.box([side === 'left' ? x1 - 0.02 : x0 - 0.06, 1.2, z + 1.9], [side === 'left' ? x1 + 0.06 : x0 + 0.02, 1.85, z + 2.02],
      C(['#3E5E8E', '#E8E0D0', '#8E5E4E'][Math.floor(rnd(seed, 7) * 3)]));
    return;
  }
  for (const pz of [z, z + 1.95]) R.box([wallX, 0, pz], [wallX + 0.05, 1.95, pz + 0.05], frame);
  const blanket = BOOKS[Math.floor(rnd(seed, 1) * BOOKS.length)];
  const blanket2 = C(['#7E9CC8', '#C88E7A', '#9AB88A', '#D8C27A', '#A890C0'][Math.floor(rnd(seed, 2) * 5)]);
  for (const [y, bl] of [[0.35, blanket2], [1.45, blanket]] as const) {
    R.box([x0 + 0.02, y - 0.05, z + 0.02], [x1 - 0.02, y, z + 1.98], frame);
    R.box([x0 + 0.04, y, z + 0.04], [x1 - 0.04, y + 0.1, z + 1.96], C('#E8E4DA'));
    const fold = 0.4 + 0.5 * rnd(y * 10, seed + 3);
    R.box([x0 + 0.05, y + 0.1, z + 0.05 + fold], [x1 - 0.05, y + 0.2 + 0.06 * rnd(y, seed), z + 1.95], bl);
    R.box([x0 + 0.12, y + 0.1, z + 0.08], [x1 - 0.12, y + 0.19, z + 0.4], C('#F2EEE6'));
  }
  R.box([x0 + 0.2, 0, z + 0.8], [x0 + 0.7, 0.28, z + 1.3], C(['#2E3E5E', '#7E2E2E', '#3E4E3E'][Math.floor(rnd(seed, 8) * 3)]));
}

/** The dorm at night: eight bunks by moonlight (see the header). phone 0..1: the glow on the
 *  Teen's bunk (the upper bunk on the left wall, nearest). lamp 0..1: the ceiling tube. who is
 *  called for each bunk's lower then upper berth (i = bunk * 2 + berth) between the bunk's beds and
 *  its aisle-side rails and ladder, so a sitter sits behind them. */
export function dorm(F: Frame, o: RoomOpts & {phone?: number; lamp?: number} = {}): DormAnchors {
  const P = persp({x: 960, y: 560, f: 700, eye: [2.0, 1.6, 0.3], pitch: -0.04}, o.cam);
  const lamp = o.lamp ?? 0;
  const R = new Room(F, P, {w: 4.0, h: 3.1, d: 7.0, key: [0.0, 0.45, 1], lamp: 0.5 + 0.5 * lamp, fall: 0.15});
  R.shell({floor: C('#B4AEA4'), wall: C('#EEEAE0'), ceil: C('#F2F0EA'), dado: {h: 1.0, col: C('#C8D4D8')}, tiles: 0.6});
  const win = R.window('back', 1.0, 3.0, 1.0, 2.5, {bars: [0.5], rails: [0.25], outside: (bb) => outside(F, F.ctx, bb, o.out ?? 'moon', 3),
    curtain: {col: C('#C8B88E'), l: 0.18, r: 0.05}, sun: [-0.15, 0.55, 1], sunCol: C('#9FB4E8'), sunA: 0.22});
  R.add([2, 0.5, 6.6], () => {
    R.box([0.9, 0, 6.4], [3.1, 0.75, 7.0], C('#B89868'), C('#C8A878'));
    R.box([1.2, 0.75, 6.6], [1.32, 0.88, 6.72], C('#E8E4DA'));
    R.box([2.5, 0.75, 6.5], [2.85, 0.85, 6.85], C('#C83A30'));
  });
  const bunks: Array<{lower: Seat; upper: Seat}> = [];
  let k = 0;
  for (const side of ['left', 'right'] as const) {
    for (const z of [3.9, 1.4]) {
      const x = side === 'left' ? 0.45 : R.r.w - 0.45;
      const b = {lower: seatAt(R, [x, 0.45, z + 1.0], 0, k), upper: seatAt(R, [x, 1.55, z + 1.0], 1, k)};
      bunks.push(b);
      const sd = (o.seed ?? 2) + k * 13;
      const i = k++;
      R.add([x, 1, z + 1], () => {
        bunk(R, side, z, sd, 'back');
        if (o.who) {
          o.who(b.lower, i * 2);
          o.who(b.upper, i * 2 + 1);
        }
        bunk(R, side, z, sd, 'front');
      });
    }
  }
  R.add([3.8, 1, 0.8], () => R.box([3.5, 0, 0.6], [4.0, 1.9, 1.3], C('#9AB0BE')));
  R.tube(2.0, 3.5, 1.2, lamp, 'x');
  R.flush();
  const phone = bunks[1].upper.at;
  const ph = o.phone ?? 0;
  if (ph > 0.01) glowAt(F.ctx, phone[0], phone[1] - 0.25 * bunks[1].upper.s, 0.8 * bunks[1].upper.s, emit(F, SCREEN), 0.5 * ph);
  return {room: R, seats: bunks.flatMap((b) => [b.lower, b.upper]), windows: [win], bunks, phone};
}

// ---- the exam hall --------------------------------------------------------------------------------------------
export interface ExamAnchors extends RoomAnchors {clock: {c: Pt; r: number}}

/** The exam hall in June (see the header); o.clock is the time on the wall clock in seconds of a
 *  12-hour face (tick it on the beats), o.fan the fans' angle (default turning with t), o.glare
 *  0..1 how white the window light is. */
export function examHall(F: Frame, o: RoomOpts & {clock?: number; fan?: number; glare?: number} = {}): ExamAnchors {
  const P = persp({x: 960, y: 560, f: 760, eye: [4.2, 1.6, 0.4], pitch: -0.1}, o.cam);
  const R = new Room(F, P, {w: 8, h: 3.4, d: 10, key: [-0.6, 0.7, 0.3], lamp: 1, fall: 0.2});
  R.shell({floor: C('#C8C2B4'), wall: C('#F3F0E6'), ceil: C('#F6F4EE'), dado: {h: 1.15, col: C('#B6CEC0')}, tiles: 0.6});
  const glare = o.glare ?? 0.5;
  const wins: Pt[][] = [];
  for (const z of [2.4, 5.3, 8.2]) {
    wins.push(R.window('left', z - 1.2, z + 1.2, 1.0, 2.7, {bars: [0.25, 0.5, 0.75], rails: [0.22],
      outside: (bb) => outside(F, F.ctx, bb, o.out ?? 'day', z), sun: [-0.8, 0.9, 0.25], sunCol: C('#FFE2B2'), sunA: 0.4 + 0.35 * glare,
      curtain: {col: C('#7FA8C8'), l: 0.08, r: 0.08}}));
  }
  R.blackboard('back', 1.8, 6.2, 1.0, 2.2, 0.35, 9);
  const clock = R.clock('back', 4.0, 2.72, 0.2, o.clock ?? 9 * 3600 + F.t);
  const ang = o.fan ?? F.t * 6;
  R.fan(2.8, 4.5, 0.65, ang, 6);
  R.fan(5.4, 6.8, 0.65, ang + 1, 6);
  const seats = deskRows(R, {z0: 1.6, cols: [1.0, 2.6, 4.2, 5.8], rows: 6, dz: 1.25, w: 0.6, books: 0, paper: 1,
    seed: o.seed ?? 5, who: o.who});
  R.flush();
  return {room: R, seats, windows: wins, clock};
}

export type {Wall, RGB};
