/**
 * sets/interiors_city: the rooms of the city part, in perspective (sets/room).
 *
 *   office(F, o)       an open-plan floor at night: rows of desks with monitors (each screen a
 *                      cool glow on its sitter and desk), panel lights over some rows, a glass
 *                      wall at the back onto the city; returns the window panes (world corners) so
 *                      a reflection or the street far below can be painted into them
 *   rentedRoom(F, o)   a small rented room: a bed under the window, a desk, a wardrobe, a plant
 *                      on the sill, a hanging bulb, the city at dusk outside
 *   subwayCar(F, o)    inside a subway car, looking down its length: bench seats on both sides,
 *                      grab poles and straps, doors with dark glass (the tunnel), a light strip
 *
 *   F.light = ROOM_LIGHTS.office;
 *   const a = office(F, {screens: (i) => (i === 7 ? 1 : 0.8)});
 *   a.windows[2]            // world corners of the third pane of the glass wall
 *   a.seats[7].at           // the Man's chair
 */
import type {Frame} from '../frame';
import {Pt, TAU, clamp, css, mix, rnd, shade} from '../core';
import {C, SCREEN, WARM, emit, glowAt} from './paint';
import {Persp, PerspOpts, V3} from './persp';
import {Room} from './room';
import {RoomAnchors, Outside, Seat, Who, outside} from './interiors';

export interface CityRoomOpts {cam?: Partial<PerspOpts>; who?: Who; light?: number; out?: Outside; seed?: number}
const persp = (d: PerspOpts, o?: Partial<PerspOpts>) => new Persp({...d, ...o});
const seatAt = (R: Room, p: V3, row: number, col: number): Seat => ({p, at: R.pt(p), s: R.s(p), row, col});

// ---- the office --------------------------------------------------------------------------------------
/** One office desk with a monitor facing +z (away from the camera) or -z; on 0..1 lights it. */
function officeDesk(R: Room, x: number, z: number, face: 1 | -1, on: number, seed: number): void {
  const top = 0.74;
  const deskC = C('#D8D6D0');
  R.box([x - 0.7, top - 0.03, z - 0.35], [x + 0.7, top, z + 0.35], shade(deskC, -0.1), deskC);
  for (const lx of [x - 0.68, x + 0.64]) R.box([lx, 0, z - 0.33], [lx + 0.04, top - 0.03, z + 0.33], C('#8A8C90'));
  // the low partition between facing desks
  const pz = z + face * 0.35;
  R.box([x - 0.7, top, pz - 0.02], [x + 0.7, top + 0.35, pz + 0.02], C('#7E8A96'));
  // the monitor: its back toward the camera when it faces away
  const mz = z + face * 0.18;
  R.box([x - 0.03, top, mz - 0.03], [x + 0.03, top + 0.18, mz + 0.03], C('#3A3C42'));
  R.box([x - 0.3, top + 0.16, mz - 0.02], [x + 0.3, top + 0.5, mz + 0.02], C('#2A2C32'));
  if (face < 0 && on > 0.02) {
    const sz = mz + 0.021 * (face < 0 ? -1 : 1);
    R.poly([[x - 0.28, top + 0.18, sz], [x + 0.28, top + 0.18, sz], [x + 0.28, top + 0.48, sz], [x - 0.28, top + 0.48, sz]],
      css(mix(C('#202838'), emit(R.F, SCREEN), on)));
    // abstract content: bars of a document or a sheet
    const S: Array<[V3, V3]> = [];
    for (let k = 0; k < 5; k++) {
      const y = top + 0.43 - k * 0.05;
      S.push([[x - 0.24, y, sz - 0.001], [x - 0.24 + 0.44 * (0.4 + 0.6 * rnd(k, seed)), y, sz - 0.001]]);
    }
    R.lines(S, css(C('#F2F6FA'), 0.5 * on), Math.max(0.7, 0.012 * R.s([x, top, z])));
  }
  // a keyboard, a cup, papers, sometimes a small plant
  R.box([x - 0.22, top, z - face * 0.05 - 0.07], [x + 0.22, top + 0.02, z - face * 0.05 + 0.07], C('#3A3C42'));
  if (rnd(seed, 2) < 0.6) R.box([x + 0.4, top, z - 0.1], [x + 0.47, top + 0.1, z - 0.03], C(['#E8E4DA', '#C83A30', '#3E6A9A'][Math.floor(rnd(seed, 3) * 3)]));
  if (rnd(seed, 4) < 0.5) R.box([x - 0.6, top, z - 0.2], [x - 0.35, top + 0.04 + 0.08 * rnd(seed, 5), z + 0.05], C('#F2F0EA'));
  if (rnd(seed, 6) < 0.25) {
    R.box([x + 0.5, top, z + 0.05], [x + 0.6, top + 0.1, z + 0.15], C('#C8A27A'));
    R.box([x + 0.47, top + 0.1, z + 0.03], [x + 0.63, top + 0.24, z + 0.17], C('#5E8F4A'));
  }
}

function officeChair(R: Room, x: number, z: number): void {
  R.box([x - 0.02, 0.05, z - 0.02], [x + 0.02, 0.45, z + 0.02], C('#3A3C42'));
  R.box([x - 0.25, 0.43, z - 0.25], [x + 0.25, 0.5, z + 0.25], C('#2E3036'));
  R.box([x - 0.24, 0.5, z + 0.2], [x + 0.24, 1.05, z + 0.26], C('#2E3036'));
  for (let i = 0; i < 5; i++) {
    const a = (i / 5) * TAU;
    R.box([x + Math.cos(a) * 0.25 - 0.02, 0, z + Math.sin(a) * 0.25 - 0.02], [x + Math.cos(a) * 0.25 + 0.02, 0.06, z + Math.sin(a) * 0.25 + 0.02], C('#3A3C42'));
  }
}

export interface OfficeAnchors extends RoomAnchors {screens: Pt[]}

/** The office at night (see the header). screens(i) 0..1 lights monitor i (default: most); panels
 *  0..1 the ceiling lights (default 0.25: only some rows still on at midnight). */
export function office(F: Frame, o: CityRoomOpts & {screens?: (i: number) => number; panels?: number} = {}): OfficeAnchors {
  const P = persp({x: 960, y: 560, f: 760, eye: [5.2, 1.6, 0.2], pitch: -0.06}, o.cam);
  const panels = o.panels ?? 0.25;
  const R = new Room(F, P, {w: 11, h: 3.0, d: 14, key: [0.1, 1, 0.1], lamp: 0.25 + 0.6 * panels, fall: 0.35});
  R.shell({floor: C('#6E7480'), wall: C('#D8DADC'), ceil: C('#C8CACC'), tiles: 0.6});
  // the glass wall at the back: tall panes, thin mullions, the city
  const wins: Pt[][] = [];
  const n = 6;
  for (let i = 0; i < n; i++) {
    const u0 = 0.15 + i * (10.7 / n);
    wins.push(R.window('back', u0, u0 + 10.7 / n - 0.1, 0.1, 2.85, {bars: [], rails: [], sill: false, depth: 0.05, frame: C('#3E444C'),
      outside: (bb) => outside(F, F.ctx, bb, o.out ?? 'city', i * 7), glass: 0.15}));
  }
  // ceiling panels in a grid (some rows on)
  for (let r = 0; r < 4; r++) for (let q = 0; q < 3; q++) {
    const x = 2 + q * 3.5;
    const z = 2 + r * 3.2;
    const on = clamp(panels * 4 - r * 0.8) > 0.3 || (r === 3 && q === 1) ? 1 : 0;
    const e = emit(F, C('#EEF4F8'));
    R.poly([[x - 0.6, 2.99, z - 0.6], [x + 0.6, 2.99, z - 0.6], [x + 0.6, 2.99, z + 0.6], [x - 0.6, 2.99, z + 0.6]],
      css(on ? e : shade(C('#B8BCC0'), -0.1)));
    if (on) {
      const q2 = R.pt([x, 2.99, z]);
      glowAt(F.ctx, q2[0], q2[1], 1.4 * R.s([x, 3, z]), e, 0.2);
    }
  }
  const seats: Seat[] = [];
  const screens: Pt[] = [];
  const rows = 5;
  const cols = [1.4, 3.0, 4.6, 6.8, 8.4, 10.0];
  let si = 0;
  for (let r = 0; r < rows; r++) {
    for (const [ci, x] of cols.entries()) {
      for (const face of [-1, 1] as const) {
        const z = 2.0 + r * 2.4 + (face > 0 ? 0 : 0.72);
        const i = si++;
        const on = o.screens ? clamp(o.screens(i)) : rnd(i, (o.seed ?? 0) + 11) < 0.7 ? 0.85 + 0.15 * rnd(i, 12) : 0;
        const seatP: V3 = [x, 0.45, z - face * 0.75];
        const seat = seatAt(R, seatP, r, ci * 2 + (face > 0 ? 0 : 1));
        seats.push(seat);
        if (face < 0) screens.push(R.pt([x, 1.07, z - 0.2]));
        R.add([x, 0.5, z], () => officeDesk(R, x, z, face, on, i * 13 + (o.seed ?? 0)));
        R.add(seatP, () => {
          if (face > 0) officeChair(R, x, seatP[2]);
          if (o.who) o.who(seat, i);
          if (face < 0) officeChair(R, x, seatP[2]);
          if (face < 0 && on > 0.02) {
            const q = R.pt([x, 1.0, z - 0.35]);
            glowAt(F.ctx, q[0], q[1], 0.9 * R.s([x, 1, z]), emit(F, SCREEN), 0.22 * on, 0.8);
          }
        });
      }
    }
  }
  R.flush();
  return {room: R, seats, windows: wins, screens};
}

// ---- the rented room ----------------------------------------------------------------------------------------
export interface RentedAnchors extends RoomAnchors {bed: V3; sill: Pt; desk: V3}

/** The small rented room at dusk (see the header). bulb 0..1 the hanging bulb; o.out the view. */
export function rentedRoom(F: Frame, o: CityRoomOpts & {bulb?: number} = {}): RentedAnchors {
  const P = persp({x: 960, y: 560, f: 680, eye: [1.7, 1.5, 0.2], pitch: -0.08}, o.cam);
  const bulb = o.bulb ?? 0.3;
  const R = new Room(F, P, {w: 3.4, h: 2.7, d: 4.2, key: [0.2, 0.4, 1], lamp: 0.55 + 0.45 * bulb, fall: 0.1});
  R.shell({floor: C('#A88A6A'), wall: C('#E4DCCC'), ceil: C('#ECE6DA'), skirt: C('#8A7A68')});
  // wear: a patch of damp in a corner, a calendar, a mirror
  R.poly(R.wallQuad('back', 0.0, 0.6, 2.0, 2.7, 0.002), R.S(C('#C8BCA4'), [0, 0, -1], [0.3, 2.3, 4.2], 0.6));
  R.poster('right', 2.6, 1.6, 0.4, 0.55, 21, C('#F4F0E4'));
  const win = R.window('back', 1.0, 2.5, 1.1, 2.3, {bars: [0.5], rails: [0.3], outside: (bb) => outside(F, F.ctx, bb, o.out ?? 'dusk', 5),
    curtain: {col: C('#D8C8A0'), l: 0.12, r: 0.22}, sun: [0.1, 0.35, 1], sunCol: C('#F6B88A'), sunA: 0.18, frame: C('#E8E6E0')});
  const sillP = R.pt([1.75, 1.12, 4.1]);
  // a pot plant on the sill
  R.add([1.15, 1.2, 4.1], () => {
    R.box([1.08, 1.1, 4.0], [1.22, 1.24, 4.14], C('#B0603E'));
    for (let i = 0; i < 6; i++) {
      const a = -Math.PI / 2 + (i - 2.5) * 0.4;
      R.box([1.15 + Math.cos(a) * 0.05 - 0.03, 1.24, 4.05], [1.15 + Math.cos(a) * 0.12 + 0.03, 1.24 + 0.12 + 0.06 * rnd(i, 4), 4.09], C('#5E8F4A'));
    }
  });
  // the bed along the left wall, under the window's corner
  const bed: V3 = [0.5, 0.5, 2.6];
  R.add([0.5, 0.4, 2.8], () => {
    R.box([0.02, 0, 1.6], [1.0, 0.35, 4.15], C('#8A6A4A'));
    R.box([0.04, 0.35, 1.62], [0.98, 0.5, 4.13], C('#EDE8DC'));
    R.box([0.05, 0.5, 1.62], [0.97, 0.6, 3.4], C('#7E9CC8'));
    R.box([0.15, 0.5, 3.6], [0.85, 0.62, 4.05], C('#F2EEE6'));
    R.box([0.02, 0.35, 4.1], [1.0, 1.0, 4.17], C('#8A6A4A'));
  });
  // a desk with a laptop on the right wall, a wardrobe in the near right corner
  const desk: V3 = [2.9, 0.75, 2.8];
  R.add([2.9, 0.5, 2.8], () => {
    R.box([2.6, 0.72, 2.2], [3.38, 0.76, 3.4], C('#C8A878'), C('#D8B888'));
    for (const z of [2.25, 3.32]) R.box([2.62, 0, z], [2.66, 0.72, z + 0.04], C('#8A8C90'));
    R.box([2.75, 0.76, 2.55], [3.15, 0.78, 2.95], C('#4A4C52'));
    R.box([3.12, 0.76, 2.55], [3.14, 1.02, 2.95], C('#3A3C42'));
  });
  R.add([2.9, 1, 0.9], () => R.box([2.65, 0, 0.4], [3.4, 2.1, 1.4], C('#B89878'), C('#C8A888')));
  // the bulb on its cord
  const bp: V3 = [1.8, 2.25, 2.4];
  R.lines([[[1.8, 2.7, 2.4], bp]], R.S(C('#3A3C42'), [0, 0, -1], bp), Math.max(1, 0.01 * R.s(bp)));
  const q = R.pt(bp);
  F.ctx.fillStyle = css(mix(C('#C8C4B8'), emit(F, WARM), bulb));
  F.ctx.beginPath();
  F.ctx.arc(q[0], q[1], 0.05 * R.s(bp), 0, TAU);
  F.ctx.fill();
  R.flush();
  if (bulb > 0.02) {
    glowAt(F.ctx, q[0], q[1], 0.5 * R.s(bp), emit(F, WARM), 0.6 * bulb);
    glowAt(F.ctx, q[0], q[1], 2.2 * R.s(bp), emit(F, WARM), 0.15 * bulb);
  }
  return {room: R, seats: [seatAt(R, [0.6, 0.55, 2.4], 0, 0), seatAt(R, [2.4, 0.45, 2.8], 0, 1)], windows: [win], bed, sill: sillP, desk};
}

// ---- the subway car --------------------------------------------------------------------------------------------
export interface CarInsideAnchors extends RoomAnchors {doors: Pt[][]; standing: Seat[]}

/** Inside a subway car looking down its length (see the header). sway: the car's lateral rock
 *  (metres, from the caller's clock); tunnel 0..1 how dark the glass is; lamps: the distance the car
 *  has travelled (tunnel lamps sweep across the windows every 12 m). */
export function subwayCar(F: Frame, o: CityRoomOpts & {sway?: number; tunnel?: number; dist?: number} = {}): CarInsideAnchors {
  const sway = o.sway ?? 0.02 * Math.sin(F.t * 1.7);
  const P = persp({x: 960, y: 540, f: 640, eye: [1.45 + sway, 1.6, 0.2], pitch: -0.05, yaw: sway * 0.2}, o.cam);
  const R = new Room(F, P, {w: 2.9, h: 2.3, d: 19, key: [0, 1, 0], lamp: 1, fall: 0.25});
  R.shell({floor: C('#7A7E84'), wall: C('#D8DCDE'), ceil: C('#E6E8EA'), back: C('#C8CCD0')});
  const tunnel = o.tunnel ?? 1;
  const dist = o.dist ?? F.t * 15;
  const darkGlass = (bb: [number, number, number, number], u: number) => {
    const c = F.ctx;
    c.fillStyle = css(mix(C('#7A98B0'), C('#0C1018'), tunnel));
    c.fillRect(bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]);
    if (tunnel > 0.3) {
      // a tunnel lamp sweeping past this window
      const ph = ((dist + u * 1.0) / 12) % 1;
      const lx = bb[0] + (bb[2] - bb[0]) * (1 - ph);
      glowAt(c, lx, (bb[1] + bb[3]) / 2, (bb[3] - bb[1]) * 0.6, C('#FFE2A8'), 0.45 * tunnel);
    }
  };
  const wins: Pt[][] = [];
  const doors: Pt[][] = [];
  for (const side of ['left', 'right'] as const) {
    for (let i = 0; i < 4; i++) {
      const z = 1.2 + i * 4.5;
      doors.push(R.window(side, z, z + 1.3, 0.0, 1.95, {bars: [0.5], sill: false, depth: 0.04, frame: C('#B8BCC0'),
        outside: (bb) => darkGlass(bb, z), glass: 0.1}));
      if (i < 3) wins.push(R.window(side, z + 1.7, z + 4.1, 0.95, 1.75, {bars: [0.5], sill: false, depth: 0.04, frame: C('#B8BCC0'),
        outside: (bb) => darkGlass(bb, z + 2), glass: 0.15}));
    }
  }
  // the light strips along the ceiling
  for (const x of [0.75, 2.15]) {
    R.poly([[x - 0.1, 2.28, 0.3], [x + 0.1, 2.28, 0.3], [x + 0.1, 2.28, 19], [x - 0.1, 2.28, 19]], css(emit(F, C('#F4FAF8'))));
  }
  // ad frames above the windows, abstract
  for (const side of ['left', 'right'] as const) for (let i = 0; i < 6; i++) R.poster(side, 2.9 + i * 3, 2.0, 1.0, 0.3, i * 5 + (side === 'left' ? 1 : 2));
  const seats: Seat[] = [];
  const standing: Seat[] = [];
  for (const side of ['left', 'right'] as const) {
    const x0 = side === 'left' ? 0 : 2.45;
    for (let i = 0; i < 3; i++) {
      const z0 = 2.9 + i * 4.5;
      R.add([x0 + 0.2, 0.4, z0 + 1.2], () => {
        R.box([x0, 0, z0], [x0 + 0.45, 0.45, z0 + 2.4], C('#8AA0B4'));
        R.box(side === 'left' ? [0, 0.45, z0] : [2.85, 0.45, z0], side === 'left' ? [0.05, 0.9, z0 + 2.4] : [2.9, 0.9, z0 + 2.4], C('#8AA0B4'));
      });
      for (let k = 0; k < 4; k++) {
        const p: V3 = [side === 'left' ? 0.25 : 2.65, 0.45, z0 + 0.3 + k * 0.6];
        const s = seatAt(R, p, i, k);
        const si = seats.length;
        seats.push(s);
        if (o.who) R.add(p, () => o.who!(s, si));
      }
    }
  }
  // poles and straps
  for (let i = 0; i < 7; i++) {
    const z = 1.85 + i * 2.6;
    for (const x of [0.6, 2.3]) {
      R.add([x, 1.1, z], () => R.box([x - 0.02, 0, z - 0.02], [x + 0.02, 2.3, z + 0.02], C('#D8DCE0')));
    }
    standing.push(seatAt(R, [1.45, 0, z + 0.3], i, 0));
  }
  for (const x of [0.6, 2.3]) {
    R.box([x - 0.015, 2.0, 0.5], [x + 0.015, 2.03, 19], C('#D8DCE0'));
    for (let k = 0; k < 24; k++) {
      const z = 1 + k * 0.75;
      const swing = 0.03 * Math.sin(F.t * 1.7 + k * 0.4);
      R.add([x, 1.9, z], () => {
        R.lines([[[x, 2.0, z], [x + swing, 1.82, z]]], R.S(C('#E8E4DA'), [0, 0, -1], [x, 1.9, z]), Math.max(1, 0.02 * R.s([x, 1.9, z])));
        R.box([x + swing - 0.05, 1.74, z - 0.01], [x + swing + 0.05, 1.82, z + 0.01], C('#F2F0EA'));
      });
    }
  }
  R.flush();
  return {room: R, seats, windows: wins, doors, standing};
}

export type {Seat};
