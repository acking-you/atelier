/**
 * The bridge's second half (247.50 to 259.05): helpers of a4_city.
 *
 *   office  247.50  LRC 52: the open-plan floor at midnight in one-point perspective, rows of desks
 *                   running away to the far glass wall, everyone typing in time with the beat (heads
 *                   dip on the beat together); half the tubes already off. The Man in the right
 *                   foreground, his face in his monitor's glow. A slow push in on him.
 *   glass   251.94  LRC 53: the dark window beside his desk: his reflection in it, and through it,
 *                   far below on the empty wet street, under one lamp, the Boy in his own warm light
 *                   looking up. The camera pushes through the reflection and down toward the Boy.
 *   stands  256.42  his window from outside: he looks down, stands up (the chair rolls back), turns
 *                   and runs out of the frame to the left; the empty desk, the screen still lit.
 *                   The band stops on 259.05 (the cut into the overpass).
 *
 * Depth without a perspective rig: each plane D metres behind the reference plane is scaled about
 * the camera's axis by C / (C + D) (a pinhole camera C metres in front); figures are placed at the
 * scaled point with the scaled height, so the people kit sizes their lines and detail truly.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light} from '../kit/light';
import {Pt, RGB, TAU, clamp, css, hex, lerp, mix, rnd, smoother} from '../kit/core';
import {FACES, Spec, blendFace, bodyOf, commuter, idle, lookUp, over, person, typingAt} from '../kit/people';
import {WARM, emit, glowAt} from '../kit/sets/paint';
import {Persp, V3} from '../kit/sets/persp';
import type {Clock} from '../film/shots';
import {BOY_HAT, BOY_M, MAN_DESK, WET_NIGHT, win} from './_cty_common';

const M = 100;

/** The office at midnight: cool tubes, deep blue shadows. */
const OFFICE: Light = {...LIGHTS.night, key: hex('#DCE8F2'), shade: hex('#28324E'), front: 0.62, rim: hex('#BFE0FF'), rimA: 0.35,
  sat: 0.9};

/** A pinhole camera C metres in front of the reference plane, its axis at world (ax, ay). */
class Depth {
  constructor(readonly ax: number, readonly ay: number, readonly C: number) {}
  k(D: number): number {
    return this.C / (this.C + D);
  }
  q(x: number, y: number, D: number): Pt {
    const k = this.k(D);
    return [this.ax + (x - this.ax) * k, this.ay + (y - this.ay) * k];
  }
  /** The screen yaw of a figure at (x, D) facing +x (dir 1) or -x (dir -1). */
  yaw(x: number, D: number, dir: 1 | -1): number {
    return dir * (Math.PI / 2) + Math.atan2(x - this.ax, (this.C + D) * M);
  }
}

function quad(c: CanvasRenderingContext2D, P: Pt[], fill: string | CanvasGradient): void {
  c.fillStyle = fill;
  c.beginPath();
  c.moveTo(P[0][0], P[0][1]);
  for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]);
  c.closePath();
  c.fill();
}

// ---- the office ------------------------------------------------------------------------------------------
const O_T0 = 247.5;
const FLOOR_Y = 0;
const CEIL_Y = -295;
const DESK_Y = -74;
const SEAT_Y = -47; // the chairs' cushions: the sitters' seat line
const ROWS_X = [-760, -330, 330, 760]; // the double desks' partition lines
const DESK_W = 80; // each desk's depth out from its partition line (cm)
const SIT_X = 102; // a sitter's hip out from the partition line (cm)
const UNIT = 1.55; // metres of desk per seat along a row
const N_UNITS = 12;
const FAR = 21; // the far glass wall
const MAN_SEAT = {row: 2, side: 1 as const, k: 0}; // right row, outer side, nearest unit
const KEY_X = 67; // the keyboard's middle, out from the partition line (cm): 35 cm in front of the hip
const TUBES_X = [-540, 0, 540]; // the rows of light panels, in the ceiling's 60 cm grid (lines at 30 + 60 i)

type Tone = (k: number, a?: number) => string;
interface Seat {x: number; D: number; dir: 1 | -1; side: 1 | -1; xr: number; i: number}

function seats(): Seat[] {
  const out: Seat[] = [];
  let i = 0;
  ROWS_X.forEach((xr, r) => {
    for (let k = 0; k < N_UNITS; k++) {
      for (const side of [-1, 1] as const) {
        const D = 0.15 + k * UNIT + (side > 0 ? 0.45 : 0.2) + 0.2 * rnd(i, 3);
        out.push({x: xr + side * SIT_X, D, dir: side > 0 ? -1 : 1, side, xr, i: r * 100 + k * 2 + (side > 0 ? 1 : 0)});
        i++;
      }
    }
  });
  return out;
}
const SEATS = seats();
const SEAT_AT = new Map(SEATS.map((s) => [s.i, s]));
const seatOf = (r: number, u: number, side: 1 | -1) => SEAT_AT.get(r * 100 + u * 2 + (side > 0 ? 1 : 0)) as Seat;
const isMan = (s: Seat) => s.i === MAN_SEAT.row * 100 + MAN_SEAT.k * 2 + 1;
/** The seat across the desk from the Man: empty, its owner gone home. */
const isOpposite = (s: Seat) => s.i === MAN_SEAT.row * 100 + MAN_SEAT.k * 2;
/** Gone home: about one seat in five, and the one across from him (their screens are dark). */
const gone = (s: Seat) => !isMan(s) && (isOpposite(s) || rnd(s.i, 34) < 0.22);

/** What people keep at a desk, muted for the night floor. */
const BINDERS = ['#3E5A8C', '#8C3E46', '#C49A3C', '#5C6A78', '#3E7A6A', '#E0DCD0'].map(hex);
const MUGS = ['#ECEAE4', '#B8534A', '#E2B84A', '#4A6E9E', '#ECEAE4'].map(hex);
const NOTES = ['#F2D65C', '#F2A0A8', '#A8DCA0', '#9CC8EE'].map(hex);
const LEAF = hex('#4E7C58');

export function officeShot(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = OFFICE;
  F.post.vignette = 0.55;
  F.post.grain = 0.04;
  const man = SEATS.find(isMan) as Seat;
  const push = smoother(clamp((t - O_T0) / (251.94 - O_T0)));
  const C = lerp(2.7, 2.15, push);
  const ax = man.x - lerp(150, 125, push);
  const ay = -150 + 8 * push;
  const Dp = new Depth(ax, ay, C);
  F.cam = Cam.at(ax, ay, 1150 / C / M).shake(t, 1.2, 9);
  F.layer(1, () => officeRoom(F, Dp, t));
  void s;
}

/** The whole floor, far to near. */
function officeRoom(F: Frame, Dp: Depth, t: number): void {
  const c = F.ctx;
  const room = emit(F, hex('#D6E4EE'));
  const deep = hex('#151C2E');
  const tone: Tone = (k, a = 1) => css(mix(room, deep, k), a);
  const q = (x: number, y: number, D: number) => Dp.q(x, y, D);
  const [, vt, , vb] = F.view(1, 40);
  const X0 = -1100;
  const X1 = 1100;
  // the far wall of glass: the city at night through it, mullions
  const fl = q(X0, CEIL_Y, FAR);
  const fr = q(X1, FLOOR_Y, FAR);
  c.fillStyle = css(hex('#0E1428'));
  c.fillRect(fl[0], fl[1], fr[0] - fl[0], fr[1] - fl[1]);
  c.save();
  c.beginPath();
  c.rect(fl[0], fl[1], fr[0] - fl[0], fr[1] - fl[1]);
  c.clip();
  const k = Dp.k(FAR);
  for (let i = 0; i < 40; i++) {
    const x = fl[0] + (fr[0] - fl[0]) * rnd(i, 21);
    const w = (30 + 60 * rnd(i, 22)) * k * 4;
    const top = fl[1] + (fr[1] - fl[1]) * (0.15 + 0.5 * rnd(i, 23));
    c.fillStyle = css(mix(hex('#1E2848'), hex('#2C3660'), rnd(i, 24)));
    c.fillRect(x, top, w, fr[1] - top);
    c.fillStyle = css(emit(F, rnd(i, 25) < 0.3 ? hex('#FFD9A0') : hex('#BFD8F0')), 0.6);
    for (let j = 0; j < 8; j++) if (rnd(i * 9 + j, 26) < 0.4) c.fillRect(x + w * rnd(j, i + 27), top + (fr[1] - top) * rnd(j, i + 28), 2, 2);
  }
  c.restore();
  c.fillStyle = css(hex('#2A3048'));
  for (let x = X0; x <= X1; x += 240) {
    const a = q(x, CEIL_Y, FAR);
    c.fillRect(a[0] - 2, fl[1], 4, fr[1] - fl[1]);
  }
  // the ceiling, the carpet and the side walls, receding
  const cg = c.createLinearGradient(0, vt, 0, q(0, CEIL_Y, FAR)[1]);
  cg.addColorStop(0, tone(0.2));
  cg.addColorStop(1, tone(0.62));
  quad(c, [q(X0, CEIL_Y, 0), q(X1, CEIL_Y, 0), q(X1, CEIL_Y, FAR), q(X0, CEIL_Y, FAR)], cg);
  ceiling(F, Dp, tone);
  const fg = c.createLinearGradient(0, q(0, FLOOR_Y, FAR)[1], 0, vb);
  fg.addColorStop(0, tone(0.8));
  fg.addColorStop(1, tone(0.88));
  quad(c, [q(X0, FLOOR_Y, 0), q(X1, FLOOR_Y, 0), q(X1, FLOOR_Y, FAR), q(X0, FLOOR_Y, FAR)], fg);
  // the left wall plain (a door, a board of notices); the right wall glass onto the night
  const lw = c.createLinearGradient(q(X0, 0, 0)[0], 0, q(X0, 0, FAR)[0], 0);
  lw.addColorStop(0, tone(0.5));
  lw.addColorStop(1, tone(0.66));
  quad(c, [q(X0, CEIL_Y, 0), q(X0, CEIL_Y, FAR), q(X0, FLOOR_Y, FAR), q(X0, FLOOR_Y, 0)], lw);
  quad(c, [q(X0, -210, 6), q(X0, -210, 7.1), q(X0, FLOOR_Y, 7.1), q(X0, FLOOR_Y, 6)], tone(0.72));
  quad(c, [q(X0, -190, 10), q(X0, -190, 12.5), q(X0, -120, 12.5), q(X0, -120, 10)], tone(0.35));
  quad(c, [q(X1, CEIL_Y, 0), q(X1, CEIL_Y, FAR), q(X1, FLOOR_Y, FAR), q(X1, FLOOR_Y, 0)], css(hex('#0E1428')));
  for (let z = 0; z < FAR; z += 1.5) {
    // far lights through each pane, the tubes' reflections, the mullion
    for (let j = 0; j < 3; j++) {
      const p = q(X1, -250 + 200 * rnd(Math.floor(z * 3) + j, 41), z + 1.5 * rnd(j, Math.floor(z * 7) + 42));
      glowAt(c, p[0], p[1], 14 * Dp.k(z), emit(F, rnd(j, Math.floor(z) + 43) < 0.4 ? hex('#FFD9A0') : hex('#BFD8F0')), 0.7);
    }
    quad(c, [q(X1, CEIL_Y + 10, z + 0.6), q(X1, CEIL_Y + 10, z + 0.9), q(X1, CEIL_Y + 60, z + 0.9), q(X1, CEIL_Y + 60, z + 0.6)], tone(0.3, 0.18));
    quad(c, [q(X1, CEIL_Y, z - 0.04), q(X1, CEIL_Y, z + 0.04), q(X1, FLOOR_Y, z + 0.04), q(X1, FLOOR_Y, z - 0.04)], css(hex('#2A3048')));
  }
  // the carpet's aisle runner and the light pools under the panels still on
  quad(c, [q(-150, FLOOR_Y, 0), q(150, FLOOR_Y, 0), q(150, FLOOR_Y, FAR), q(-150, FLOOR_Y, FAR)], tone(0.84));
  const on = (r: number, z: number) => z < 9 || (r === 2 && z < 14) || rnd(r * 17 + Math.floor(z), 31) < 0.15;
  TUBES_X.forEach((x, r) => {
    for (let z = 1.2; z < FAR - 1; z += 2.4) {
      const lit = on(r, z);
      quad(c, [q(x - 30, CEIL_Y + 1, z), q(x + 30, CEIL_Y + 1, z), q(x + 30, CEIL_Y + 1, z + 1.2), q(x - 30, CEIL_Y + 1, z + 1.2)],
        lit ? css(mix(room, [1, 1, 1], 0.85)) : tone(0.5));
      // the panel's frame and its louvre across the middle
      const fr2 = [q(x - 30, CEIL_Y + 1, z), q(x + 30, CEIL_Y + 1, z), q(x + 30, CEIL_Y + 1, z + 0.03), q(x - 30, CEIL_Y + 1, z + 0.03)];
      quad(c, fr2, tone(lit ? 0.3 : 0.6, 0.5));
      quad(c, [q(x - 1.5, CEIL_Y + 1, z), q(x + 1.5, CEIL_Y + 1, z), q(x + 1.5, CEIL_Y + 1, z + 1.2), q(x - 1.5, CEIL_Y + 1, z + 1.2)],
        tone(lit ? 0.25 : 0.6, 0.45));
      if (lit) {
        const p = q(x, CEIL_Y + 40, z + 0.6);
        glowAt(c, p[0], p[1], 220 * Dp.k(z), room, 0.16, 0.5);
        const g = q(x, FLOOR_Y, z + 0.6);
        glowAt(c, g[0], g[1], 300 * Dp.k(z), room, 0.08, 0.3);
      }
    }
  });
  // the rows, far to near; the people in them
  const items: Array<{D: number; draw: () => void}> = [];
  ROWS_X.forEach((_, r) => {
    for (let u = 0; u < N_UNITS; u++) items.push({D: 0.05 + (u + 1) * UNIT, draw: () => deskUnit(F, Dp, r, u, tone)});
  });
  for (const s of SEATS) items.push({D: s.D + 0.3, draw: () => worker(F, Dp, s, t, room, tone)});
  items.sort((a, b) => b.D - a.D);
  for (const it of items) it.draw();
}

/** The suspended ceiling: its 60 cm grid (thinning with distance) and an air diffuser here and there. */
function ceiling(F: Frame, Dp: Depth, tone: Tone): void {
  const c = F.ctx;
  const q = (x: number, y: number, D: number) => Dp.q(x, y, D);
  const y = CEIL_Y + 0.5;
  c.fillStyle = tone(0.7, 0.3);
  c.beginPath();
  const strip = (P: Pt[]) => {
    c.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < 4; i++) c.lineTo(P[i][0], P[i][1]);
    c.closePath();
  };
  for (let x = -1050; x < 1100; x += 60) strip([q(x - 0.9, y, 0), q(x + 0.9, y, 0), q(x + 0.9, y, FAR), q(x - 0.9, y, FAR)]);
  for (let z = 0.6; z < FAR; z += 0.6) strip([q(-1100, y, z - 0.009), q(1100, y, z - 0.009), q(1100, y, z + 0.009), q(-1100, y, z + 0.009)]);
  c.fill();
  for (const x of [-300, 300]) {
    for (let z = 0.6 + (x > 0 ? 2.4 : 0); z < FAR - 2; z += 4.8) {
      const sq = (h: number, d: number) => [q(x - h, y, z + 0.3 - d), q(x + h, y, z + 0.3 - d), q(x + h, y, z + 0.3 + d),
        q(x - h, y, z + 0.3 + d)];
      quad(c, sq(28, 0.28), tone(0.36, 0.8));
      quad(c, sq(19, 0.19), tone(0.5, 0.8));
      quad(c, sq(10, 0.1), tone(0.42, 0.8));
    }
  }
}

/** One stretch of a double desk (two facing desks and the partition between them) from D to D +
 *  UNIT, with what stands on it: the side away from the camera before the partition, the near side
 *  after it. */
function deskUnit(F: Frame, Dp: Depth, r: number, u: number, tone: Tone): void {
  const c = F.ctx;
  const xr = ROWS_X[r];
  const D = 0.05 + u * UNIT;
  const q = (x: number, y: number, d: number) => Dp.q(x, y, d);
  const D1 = D + UNIT - 0.06;
  const W = DESK_W;
  // the desk top, its edges, the legs
  quad(c, [q(xr - W, DESK_Y, D), q(xr + W, DESK_Y, D), q(xr + W, DESK_Y, D1), q(xr - W, DESK_Y, D1)], tone(0.42));
  for (const s of [-1, 1]) {
    const xe = xr + s * W;
    if ((Dp.ax - xe) * s > 0) quad(c, [q(xe, DESK_Y, D), q(xe, DESK_Y, D1), q(xe, DESK_Y + 5, D1), q(xe, DESK_Y + 5, D)], tone(0.6));
  }
  quad(c, [q(xr - W, DESK_Y, D), q(xr + W, DESK_Y, D), q(xr + W, DESK_Y + 5, D), q(xr - W, DESK_Y + 5, D)], tone(0.62));
  quad(c, [q(xr - 78, DESK_Y + 5, D + 0.05), q(xr - 72, DESK_Y + 5, D + 0.05), q(xr - 72, FLOOR_Y, D + 0.05), q(xr - 78, FLOOR_Y, D + 0.05)], tone(0.75));
  quad(c, [q(xr + 72, DESK_Y + 5, D + 0.05), q(xr + 78, DESK_Y + 5, D + 0.05), q(xr + 78, FLOOR_Y, D + 0.05), q(xr + 72, FLOOR_Y, D + 0.05)], tone(0.75));
  const near: 1 | -1 = Dp.ax > xr ? 1 : -1;
  place(F, Dp, seatOf(r, u, near === 1 ? -1 : 1), D, D1, tone);
  // the partition (its top rail, its end), then what the near sitter has pinned to it
  quad(c, [q(xr, DESK_Y, D), q(xr, DESK_Y, D1), q(xr, DESK_Y - 40, D1), q(xr, DESK_Y - 40, D)], tone(0.66));
  quad(c, [q(xr - 3, DESK_Y - 40, D), q(xr + 3, DESK_Y - 40, D), q(xr + 3, DESK_Y - 40, D1), q(xr - 3, DESK_Y - 40, D1)], tone(0.56));
  quad(c, [q(xr - 3, DESK_Y - 40, D), q(xr + 3, DESK_Y - 40, D), q(xr + 3, DESK_Y, D), q(xr - 3, DESK_Y, D)], tone(0.74));
  pinned(F, Dp, seatOf(r, u, near), D, D1);
  place(F, Dp, seatOf(r, u, near), D, D1, tone);
}

/** Notes, a printout, a photo pinned to the partition's face on seat s's side. */
function pinned(F: Frame, Dp: Depth, s: Seat, D0: number, D1: number): void {
  if (rnd(s.i, 60) < 0.3) return;
  const c = F.ctx;
  const x = s.xr + s.side * 0.8;
  const n = 1 + Math.floor(rnd(s.i, 61) * 3);
  for (let j = 0; j < n; j++) {
    const kind = rnd(j, s.i + 64);
    const [w, h] = kind < 0.6 ? [7.5, 7.5] : kind < 0.85 ? [21, 29.7] : [15, 10];
    const col = kind < 0.6 ? NOTES[Math.floor(rnd(j, s.i + 65) * NOTES.length)] : kind < 0.85 ? hex('#E4E8EA') : hex('#B8A890');
    const dc = D0 + 0.15 + (D1 - D0 - 0.3) * rnd(j, s.i + 62);
    const yc = DESK_Y - 6 - h / 2 - (34 - h) * 0.6 * rnd(j, s.i + 63);
    const P = [Dp.q(x, yc - h / 2, dc - w / 200), Dp.q(x, yc - h / 2, dc + w / 200), Dp.q(x, yc + h / 2, dc + w / 200),
      Dp.q(x, yc + h / 2, dc - w / 200)];
    quad(c, P, css(mix(emit(F, col), hex('#151C2E'), 0.35)));
  }
}

/** One side of a double desk, seat s's: the monitor on its stand (lit while its owner is still here),
 *  keyboard and mouse at the seat, and the owner's things (papers, a mug, binders against the
 *  partition, now and then a plant or a lamp). Flat things first, then the upright ones far to near. */
function place(F: Frame, Dp: Depth, s: Seat, D0: number, D1: number, tone: Tone): void {
  const c = F.ctx;
  const q = (x: number, y: number, d: number) => Dp.q(x, y, d);
  const X = (d: number) => s.xr + s.side * d; // d cm out from the partition, toward the sitter
  const R = (salt: number) => rnd(s.i, salt);
  const here = !gone(s);
  const lo = D0 + 0.05;
  const hi = D1 - 0.05;
  const inDesk = (d: number) => clamp(d, lo, hi);
  const sd = s.D;
  const dm = inDesk(sd + 0.2); // the monitor's centre along the row
  const top = DESK_Y - 0.5;
  const deep = hex('#151C2E');
  const ink = (col: RGB, k: number, a = 1) => css(mix(emit(F, col), deep, k), a);
  // a flat w x d cm rectangle on the desk, centred (cx, cd), turned by a
  const flat = (cx: number, cd: number, w: number, d: number, a: number, y = top): Pt[] => {
    const ca = Math.cos(a);
    const sa = Math.sin(a);
    return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) =>
      q(cx + (u * w * ca - v * d * sa) / 2, y, cd + (u * w * sa + v * d * ca) / 200));
  };
  // papers: a sheet or a small stack, beyond the keyboard
  const nPap = Math.floor(R(50) * 3.4);
  for (let j = 0; j < nPap; j++) {
    const a = (rnd(j, s.i + 51) - 0.5) * 0.7 + (rnd(j, s.i + 52) < 0.5 ? Math.PI / 2 : 0);
    const cd = inDesk(sd + 0.55 + 0.6 * rnd(j, s.i + 53));
    const cx = X(28 + 20 * rnd(j, s.i + 54));
    quad(c, flat(cx, cd, 21, 29.7, a), tone(0.12 + 0.1 * rnd(j, s.i + 55)));
  }
  // the keyboard (a low box) and the mouse by the right hand
  const kd0 = sd - 0.22;
  const kd1 = sd + 0.22;
  const k0 = KEY_X - 7.5;
  const k1 = KEY_X + 7.5;
  const kb = (x: number) => [q(X(x), top, kd0), q(X(x), top - 2.5, kd0), q(X(x), top - 2.5, kd1), q(X(x), top, kd1)];
  quad(c, [q(X(k0), top, kd0), q(X(k1), top, kd0), q(X(k1), top - 2.5, kd0), q(X(k0), top - 2.5, kd0)], tone(0.9));
  if ((Dp.ax - X(k1)) * s.side > 0) quad(c, kb(k1), tone(0.86));
  quad(c, [q(X(k0), top - 2.5, kd0), q(X(k1), top - 2.5, kd0), q(X(k1), top - 2.5, kd1), q(X(k0), top - 2.5, kd1)], tone(0.78));
  if (sd < 2.6) {
    c.fillStyle = tone(0.88, 0.8);
    c.beginPath();
    for (let l = 0; l < 4; l++) {
      const x = k0 + 2 + l * 3.4;
      const P = [q(X(x), top - 2.6, kd0 + 0.02), q(X(x + 0.8), top - 2.6, kd0 + 0.02), q(X(x + 0.8), top - 2.6, kd1 - 0.02),
        q(X(x), top - 2.6, kd1 - 0.02)];
      c.moveTo(P[0][0], P[0][1]);
      for (let i = 1; i < 4; i++) c.lineTo(P[i][0], P[i][1]);
      c.closePath();
    }
    c.fill();
  }
  quad(c, flat(X(KEY_X - 2), inDesk(sd + s.side * 0.31), 6, 10, 0.15 * (R(56) - 0.5), top - 2), tone(0.82));
  // the upright things, far to near
  const up: Array<{d: number; draw: () => void}> = [];
  up.push({d: dm, draw: () => monitor(F, Dp, s, dm, here, tone)});
  if (R(53) < 0.55) {
    const md = inDesk(sd - s.side * 0.34);
    const col = MUGS[Math.floor(R(57) * MUGS.length)];
    up.push({d: md, draw: () => {
      const b = q(X(47), DESK_Y, md);
      const tp = q(X(47), DESK_Y - 10, md);
      const w = 8.5 * Dp.k(md);
      c.fillStyle = ink(col, 0.42);
      c.beginPath();
      c.roundRect(b[0] - w / 2, tp[1], w, b[1] - tp[1], w * 0.12);
      c.fill();
      c.strokeStyle = ink(col, 0.42);
      c.lineWidth = w * 0.16;
      c.beginPath();
      c.arc(b[0] + s.side * w * 0.55, (b[1] + tp[1]) / 2, w * 0.26, -Math.PI / 2, Math.PI / 2, s.side < 0);
      c.stroke();
      c.fillStyle = ink(hex('#3A2A22'), 0.3);
      c.beginPath();
      c.ellipse(tp[0], tp[1], w * 0.42, w * 0.11, 0, 0, TAU);
      c.fill();
    }});
  }
  if (R(54) < 0.45) {
    const n = 2 + Math.floor(R(55) * 4);
    const list: Array<[number, number, number, RGB]> = [];
    let d = inDesk(dm + 0.36);
    for (let j = 0; j < n; j++) {
      const wj = 0.035 + 0.04 * rnd(j, s.i + 58);
      if (d + wj > hi) break;
      list.push([d, wj, 25 + 7 * rnd(j, s.i + 59), BINDERS[Math.floor(rnd(j, s.i + 66) * BINDERS.length)]]);
      d += wj + 0.004;
    }
    up.push({d: list.length ? (list[0][0] + d) / 2 : dm, draw: () => {
      for (const [d0, wj, hj, col] of list.slice().reverse()) {
        const yt = DESK_Y - hj;
        // its end toward the camera, its spine (when the camera is on the sitter's side), its top
        quad(c, [q(X(2), DESK_Y, d0), q(X(30), DESK_Y, d0), q(X(30), yt, d0), q(X(2), yt, d0)], ink(col, 0.62));
        if ((Dp.ax - X(30)) * s.side > 0) {
          quad(c, [q(X(30), DESK_Y, d0), q(X(30), DESK_Y, d0 + wj), q(X(30), yt, d0 + wj), q(X(30), yt, d0)], ink(col, 0.4));
          const lb = [q(X(30.2), yt + 5, d0 + wj * 0.25), q(X(30.2), yt + 5, d0 + wj * 0.75), q(X(30.2), yt + 11, d0 + wj * 0.75),
            q(X(30.2), yt + 11, d0 + wj * 0.25)];
          quad(c, lb, tone(0.3));
        }
        quad(c, [q(X(2), yt, d0), q(X(30), yt, d0), q(X(30), yt, d0 + wj), q(X(2), yt, d0 + wj)], ink(col, 0.5));
      }
    }});
  }
  if (R(67) < 0.2) {
    const pd = inDesk(hi - 0.08);
    up.push({d: pd, draw: () => plant(F, Dp, X(14), pd, s.i)});
  }
  if (here && R(68) < 0.12) {
    const ld = inDesk(lo + 0.14);
    up.push({d: ld, draw: () => deskLamp(F, Dp, s, ld, tone)});
  }
  up.sort((a, b) => b.d - a.d);
  for (const it of up) it.draw();
}

/** A monitor on a neck and a foot, its screen toward its sitter: from the front its bezel and the lit
 *  page (dark once its owner has gone), from behind its back. */
function monitor(F: Frame, Dp: Depth, s: Seat, dm: number, lit: boolean, tone: Tone): void {
  const c = F.ctx;
  const q = (x: number, y: number, d: number) => Dp.q(x, y, d);
  const X = (d: number) => s.xr + s.side * d;
  const scr = emit(F, hex('#BFE0FF'));
  const xm = 26;
  const seen = (Dp.ax - X(xm)) * s.side > 0;
  const panel = (x: number, inset: number) => [q(X(x), DESK_Y - 12 - inset, dm - 0.28 + inset / 100),
    q(X(x), DESK_Y - 12 - inset, dm + 0.28 - inset / 100), q(X(x), DESK_Y - 46 + inset, dm + 0.28 - inset / 100),
    q(X(x), DESK_Y - 46 + inset, dm - 0.28 + inset / 100)];
  const neck = () => {
    quad(c, [q(X(19), DESK_Y, dm - 0.035), q(X(19), DESK_Y, dm + 0.035), q(X(19), DESK_Y - 24, dm + 0.035),
      q(X(19), DESK_Y - 24, dm - 0.035)], tone(0.84));
  };
  const foot = [q(X(10), DESK_Y - 0.5, dm - 0.1), q(X(28), DESK_Y - 0.5, dm - 0.1), q(X(28), DESK_Y - 0.5, dm + 0.1),
    q(X(10), DESK_Y - 0.5, dm + 0.1)];
  quad(c, foot, tone(0.8));
  // the body's near end and its top (the camera is always nearer than the row and above the screens)
  const yb = DESK_Y - 12;
  const yt = DESK_Y - 46;
  const d0 = dm - 0.28;
  const ends = () => {
    quad(c, [q(X(xm - 3), yb, d0), q(X(xm), yb, d0), q(X(xm), yt, d0), q(X(xm - 3), yt, d0)], tone(0.92));
    quad(c, [q(X(xm - 3), yt, d0), q(X(xm), yt, d0), q(X(xm), yt, dm + 0.28), q(X(xm - 3), yt, dm + 0.28)], tone(0.78));
  };
  if (!seen) {
    quad(c, panel(xm - 3, 0), tone(0.86));
    quad(c, panel(xm - 5.5, 5), tone(0.82));
    neck();
    ends();
  } else {
    neck();
    quad(c, panel(xm - 3, 0), tone(0.9));
    ends();
    quad(c, panel(xm, 0), tone(0.84));
    quad(c, panel(xm + 0.3, 1.4), lit ? css(mix(scr, hex('#E8F4FF'), 0.3)) : tone(0.94));
    if (lit) {
      c.strokeStyle = css(hex('#7898B8'), 0.6);
      c.lineWidth = Math.max(0.6 / F.px(), 1.2 * Dp.k(dm));
      c.beginPath();
      for (let l = 0; l < 4; l++) {
        const y = DESK_Y - 40 + l * 7;
        const a = q(X(xm + 0.4), y, dm - 0.22);
        const b = q(X(xm + 0.4), y, dm - 0.22 + 0.44 * (0.4 + 0.6 * rnd(l, s.i + 33)));
        c.moveTo(a[0], a[1]);
        c.lineTo(b[0], b[1]);
      }
      c.stroke();
    }
    if (rnd(s.i, 69) < 0.3) {
      // a note stuck to the bezel's corner
      const col = NOTES[Math.floor(rnd(s.i, 70) * NOTES.length)];
      quad(c, [q(X(xm + 0.6), DESK_Y - 47, dm + 0.21), q(X(xm + 0.6), DESK_Y - 47, dm + 0.3), q(X(xm + 0.6), DESK_Y - 38, dm + 0.3),
        q(X(xm + 0.6), DESK_Y - 38, dm + 0.21)], css(mix(emit(F, col), hex('#151C2E'), 0.3)));
    }
  }
  if (lit) {
    const g = q(X(xm + 30), DESK_Y - 30, dm);
    glowAt(c, g[0], g[1], 90 * Dp.k(dm), scr, 0.22, 0.8);
  }
}

/** A small plant in a pot at (x, d): a few leaves fanned up from the soil. */
function plant(F: Frame, Dp: Depth, x: number, d: number, seed: number): void {
  const c = F.ctx;
  const k = Dp.k(d);
  const b = Dp.q(x, DESK_Y, d);
  const tp = Dp.q(x, DESK_Y - 10, d);
  const w = 11 * k;
  const deep = hex('#151C2E');
  c.fillStyle = css(mix(emit(F, hex('#C9B8A0')), deep, 0.45));
  c.beginPath();
  c.moveTo(b[0] - w * 0.4, b[1]);
  c.lineTo(b[0] + w * 0.4, b[1]);
  c.lineTo(tp[0] + w * 0.5, tp[1]);
  c.lineTo(tp[0] - w * 0.5, tp[1]);
  c.closePath();
  c.fill();
  const n = 5 + Math.floor(rnd(seed, 71) * 3);
  for (let j = 0; j < n; j++) {
    const a = -Math.PI / 2 + (j / (n - 1) - 0.5) * 2.2 + 0.2 * (rnd(j, seed + 72) - 0.5);
    const L = (12 + 9 * rnd(j, seed + 73)) * k;
    c.fillStyle = css(mix(emit(F, LEAF), deep, 0.3 + 0.25 * rnd(j, seed + 74)));
    c.beginPath();
    c.ellipse(tp[0] + Math.cos(a) * L * 0.5, tp[1] + Math.sin(a) * L * 0.5, L * 0.5, L * 0.16, a, 0, TAU);
    c.fill();
  }
}

/** A desk lamp by the partition, its round shade over the papers: the one warm light at a few desks. */
function deskLamp(F: Frame, Dp: Depth, s: Seat, d: number, tone: Tone): void {
  const c = F.ctx;
  const X = (v: number) => s.xr + s.side * v;
  const k = Dp.k(d);
  const base = Dp.q(X(12), DESK_Y - 1, d);
  const neck = Dp.q(X(14), DESK_Y - 27, d);
  const head = Dp.q(X(24), DESK_Y - 31, d);
  const warm = emit(F, WARM);
  const pool = Dp.q(X(34), DESK_Y, d);
  glowAt(c, pool[0], pool[1], 38 * k, warm, 0.5, 0.32);
  c.fillStyle = tone(0.8);
  c.beginPath();
  c.ellipse(base[0], base[1], 7 * k, 2 * k, 0, 0, TAU);
  c.fill();
  c.strokeStyle = tone(0.8);
  c.lineCap = 'round';
  c.lineWidth = 1.6 * k;
  c.beginPath();
  c.moveTo(base[0], base[1]);
  c.quadraticCurveTo(neck[0], neck[1], head[0], head[1]);
  c.stroke();
  // the shade: a dome, its lit rim and the bulb's glow under it
  const w = 9 * k;
  c.fillStyle = tone(0.7);
  c.beginPath();
  c.ellipse(head[0], head[1] + 2 * k, w, 7 * k, 0, Math.PI, TAU);
  c.closePath();
  c.fill();
  c.fillStyle = css(mix(warm, [1, 1, 1], 0.55));
  c.beginPath();
  c.ellipse(head[0], head[1] + 2 * k, w, 1.6 * k, 0, 0, TAU);
  c.fill();
  glowAt(c, head[0], head[1] + 4 * k, 18 * k, warm, 0.7);
}

/** An office chair at seat s: the cushion, the gas column and the five legs on casters (under the
 *  sitter), and the back on its spine (behind the sitter, or over him when we see him from behind:
 *  call with part 'back' after drawing him then). A chair left empty stands pushed back and turned. */
function chair(F: Frame, Dp: Depth, s: Seat, here: boolean, tone: Tone, part: 'seat' | 'back'): void {
  const c = F.ctx;
  const R = (salt: number) => rnd(s.i, salt);
  const back = here ? 0 : 10 + 26 * R(75);
  const phi = here ? 0.08 * (R(76) - 0.5) : (R(77) < 0.5 ? -1 : 1) * (0.25 + 0.55 * R(78));
  const cx = s.x - s.dir * back;
  const ca = Math.cos(phi);
  const sa = Math.sin(phi);
  // chair space: u forward (toward the desk unturned), v along the row, in cm; y the world's
  const wx = (u: number, v: number) => cx + s.dir * u * ca - v * sa;
  const wd = (u: number, v: number) => s.D + (s.dir * u * sa + v * ca) / 100;
  const P = (u: number, y: number, v: number): Pt => Dp.q(wx(u, v), y, wd(u, v));
  const k = Dp.k(s.D);
  const fillP = (pts: Pt[], style: string) => {
    c.fillStyle = style;
    c.beginPath();
    c.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]);
    c.closePath();
    c.fill();
  };
  if (part === 'back') {
    // the panel's two faces, the far one first: the gap between them is its thickness
    const panel = (u: number): Pt[] => {
      const r0 = 9;
      const yb = SEAT_Y - 9;
      const yt = SEAT_Y - 60;
      const pts: Pt[] = [P(u, yb, 19)];
      for (let m = 0; m <= 4; m++) {
        const a = (m / 4) * (Math.PI / 2);
        pts.push(P(u, yt + r0 - r0 * Math.sin(a), 21 - r0 + r0 * Math.cos(a)));
      }
      for (let m = 0; m <= 4; m++) {
        const a = (m / 4) * (Math.PI / 2);
        pts.push(P(u, yt + r0 - r0 * Math.cos(a), -21 + r0 - r0 * Math.sin(a)));
      }
      pts.push(P(u, yb, -19));
      return pts;
    };
    // the padding: a softer panel inset in the frame, a little fuller at the small of the back
    const pad = (): Pt[] => {
      const pts: Pt[] = [];
      for (let m = 0; m <= 16; m++) {
        const a = (m / 16) * TAU;
        const v = 15.5 * Math.cos(a);
        const y = SEAT_Y - 36 + 22 * Math.sin(a) * (Math.sin(a) > 0 ? 0.92 : 1);
        pts.push(P(-20.6, y, v * (1 + 0.06 * Math.sin(a))));
      }
      return pts;
    };
    const sp = [P(-12, SEAT_Y + 4, 0), P(-23, SEAT_Y - 14, 0)];
    c.strokeStyle = tone(0.86);
    c.lineCap = 'round';
    c.lineWidth = 4 * k;
    c.beginPath();
    c.moveTo(sp[0][0], sp[0][1]);
    c.lineTo(sp[1][0], sp[1][1]);
    c.stroke();
    if (frontSeen(Dp, s, here)) {
      fillP(panel(-25), tone(0.82));
      fillP(panel(-21), tone(0.72));
      fillP(pad(), tone(0.77));
    } else {
      fillP(panel(-21), tone(0.74));
      fillP(panel(-25), tone(0.8));
    }
    return;
  }
  // the base: five legs from the column's foot, a caster under each
  const hub = P(6, -9, 0);
  const a0 = R(79) * TAU;
  c.strokeStyle = tone(0.88);
  c.lineCap = 'round';
  c.lineWidth = 3.2 * k;
  c.beginPath();
  const ends: Pt[] = [];
  for (let j = 0; j < 5; j++) {
    const a = a0 + (j * TAU) / 5;
    const e = P(6 + 29 * Math.cos(a), -5, 29 * Math.sin(a));
    ends.push(P(6 + 29 * Math.cos(a), -2.5, 29 * Math.sin(a)));
    c.moveTo(hub[0], hub[1]);
    c.lineTo(e[0], e[1]);
  }
  c.stroke();
  c.fillStyle = tone(0.93);
  for (const e of ends) {
    c.beginPath();
    c.ellipse(e[0], e[1], 2.8 * k, 2.2 * k, 0, 0, TAU);
    c.fill();
  }
  // the gas column
  const ct = P(6, SEAT_Y + 8, 0);
  c.strokeStyle = tone(0.84);
  c.lineWidth = 4.5 * k;
  c.beginPath();
  c.moveTo(hub[0], hub[1]);
  c.lineTo(ct[0], ct[1]);
  c.stroke();
  // the cushion: the sides that face the camera, then its top (the sitter covers most of it)
  const u0 = -17;
  const u1 = 31;
  const camX = Dp.ax;
  const camD = -Dp.C;
  const toward = (u: number, v: number, nu: number, nv: number) =>
    (s.dir * nu * ca - nv * sa) * (camX - wx(u, v)) + (s.dir * nu * sa + nv * ca) * (camD - wd(u, v)) * 100 > 0;
  if (toward(7, -23, 0, -1)) fillP([P(u0, SEAT_Y + 7, -23), P(u1, SEAT_Y + 7, -23), P(u1, SEAT_Y, -23), P(u0, SEAT_Y, -23)], tone(0.86));
  if (toward(7, 23, 0, 1)) fillP([P(u0, SEAT_Y + 7, 23), P(u1, SEAT_Y + 7, 23), P(u1, SEAT_Y, 23), P(u0, SEAT_Y, 23)], tone(0.86));
  if (toward(u1, 0, 1, 0)) fillP([P(u1, SEAT_Y + 7, -23), P(u1, SEAT_Y + 7, 23), P(u1, SEAT_Y, 23), P(u1, SEAT_Y, -23)], tone(0.8));
  if (toward(u0, 0, -1, 0)) fillP([P(u0, SEAT_Y + 7, -23), P(u0, SEAT_Y + 7, 23), P(u0, SEAT_Y, 23), P(u0, SEAT_Y, -23)], tone(0.8));
  fillP([P(u0, SEAT_Y, -23), P(u1, SEAT_Y, -23), P(u1, SEAT_Y, 23), P(u0, SEAT_Y, 23)], tone(0.7));
}

/** Whether the camera sees the front (the sitter's side) of seat s's chair back. */
function frontSeen(Dp: Depth, s: Seat, here: boolean): boolean {
  const back = here ? 0 : 10 + 26 * rnd(s.i, 75);
  const phi = here ? 0.08 * (rnd(s.i, 76) - 0.5) : (rnd(s.i, 77) < 0.5 ? -1 : 1) * (0.25 + 0.55 * rnd(s.i, 78));
  const xb = s.x - s.dir * (back + 21 * Math.cos(phi));
  const db = s.D - (s.dir * 21 * Math.sin(phi)) / 100;
  return s.dir * Math.cos(phi) * (Dp.ax - xb) + s.dir * Math.sin(phi) * (-Dp.C - db) * 100 > 0;
}

/** A worker at seat s, typing on the beat (every head dips on the beat together), on a chair. */
function worker(F: Frame, Dp: Depth, s: Seat, t: number, room: RGB, tone: Tone): void {
  const c = F.ctx;
  const man = isMan(s);
  const here = !gone(s);
  const behind = frontSeen(Dp, s, here);
  chair(F, Dp, s, here, tone, 'seat');
  if (behind || !here) chair(F, Dp, s, here, tone, 'back');
  if (!here) return;
  const spec: Spec = man ? MAN_DESK : commuter(400 + s.i, 5);
  const k = Dp.k(s.D);
  const h = (spec.h / 210) * M * k;
  const seat = Dp.q(s.x, SEAT_Y, s.D);
  const yaw = Dp.yaw(s.x, s.D, s.dir);
  const key = Dp.q(s.x + s.dir * (SIT_X - KEY_X), DESK_Y - 3, s.D);
  const beat = Math.exp(-((((t - 0.305) / 0.5556) % 1) + 1) % 1 * 7);
  let pose = typingAt(bodyOf(spec.heads, h, spec.build ?? 1, spec.headScale ?? 1), t, seat[0], seat[1], yaw, key, s.i);
  pose = over(pose, {tilt: pose.tilt + 0.06 * beat}, 1);
  const face = man ? blendFace({...FACES.tired, lid: 0.72}, FACES.wistful, 0.3) : FACES.tired;
  const a = person(F, spec, {x: seat[0], y: seat[1], h, yaw, pose, t, face, look: [s.dir * 0.3, 0.25]});
  if (!behind) chair(F, Dp, s, here, tone, 'back');
  const scr = emit(F, hex('#BFE0FF'));
  glowAt(c, a.head[0] + s.dir * a.R * 0.5, a.head[1] + a.R * 0.4, a.R * (man ? 3.2 : 2.4), scr, man ? 0.4 : 0.25);
}

// ---- the glass ---------------------------------------------------------------------------------------------
const GL_T0 = 251.94;
const GL_PUSH: [number, number] = [252.55, 255.7];
const LAMP: V3 = [0.5, 6.3, -0.1]; // the one lit lamp's head, over the Boy (its post behind him)

/** The Boy's place on the far pavement, and the camera on its way down to him: from the Man's
 *  floor (about 40 m up, across the street) to his eye level a few metres away. */
function streetCam(t: number): Persp {
  const u = smoother(clamp((t - GL_PUSH[0]) / (GL_PUSH[1] - GL_PUSH[0])));
  const d = Math.exp(lerp(Math.log(46), Math.log(4.6), u));
  const el = lerp(0.98, 0.2, smoother(clamp((t - GL_PUSH[0] - 0.4) / (GL_PUSH[1] - GL_PUSH[0] - 0.4))));
  const az = lerp(-0.12, 0.08, u);
  const eye: V3 = [d * Math.cos(el) * Math.sin(az), d * Math.sin(el) + lerp(0, 0.9, u), -d * Math.cos(el) * Math.cos(az)];
  // the line of sight: above and beyond the Boy at first (he sits low in the frame), onto him at the end
  const aim: V3 = [lerp(-1.6, 0, u), lerp(0, 0.75, u), lerp(1.2, 0, u)];
  const dx = aim[0] - eye[0];
  const dy = aim[1] - eye[1];
  const dz = aim[2] - eye[2];
  return new Persp({x: 960, y: 540, f: 1250, eye, yaw: Math.atan2(dx, dz), pitch: Math.atan2(dy, Math.hypot(dx, dz))});
}

export function glassShot(F: Frame, s: Clock): void {
  const t = F.t;
  const c = F.ctx;
  F.light = WET_NIGHT;
  F.cam = new Cam();
  F.post.vignette = 0.6;
  F.post.grain = 0.05;
  const P = streetCam(t);
  F.screen(() => street(F, P, t));
  // the glass: his reflection and the office behind him, gone as the camera passes through
  const zr = 1 + 2.6 * smoother(clamp((t - GL_PUSH[0]) / 1.4));
  const ra = 0.42 * (1 - smoother(clamp((t - GL_PUSH[0] - 0.15) / 1.0)));
  if (ra > 0.01) {
    F.sub((G) => {
      G.cam = new Cam(960, 540, zr);
      G.light = OFFICE;
      G.layer(1, () => reflection(G, t));
    }, t, {alpha: ra, mode: 'screen'});
    // the window's frame: a mullion and the sill, sliding out past the lens
    F.layer(1, () => {
      F.cam = new Cam(960, 540, zr);
      c.fillStyle = css(mix(hex('#2A3046'), hex('#7A8AA8'), 0.25));
      c.fillRect(1590, -400, 46, 1900);
      c.fillRect(-400, 930, 2800, 400);
      c.fillStyle = css(hex('#9AAAC8'), 0.5);
      c.fillRect(1590, -400, 4, 1900);
      c.fillRect(-400, 930, 2800, 4);
    });
    F.cam = new Cam();
  }
  void s;
}

/** The empty street from above, wet after rain: the road with a crossing, the far kerb and pavement,
 *  a building's dark lobby, one lamp lit; the Boy under it in his own light, looking up. */
function street(F: Frame, P: Persp, t: number): void {
  const c = F.ctx;
  const L = F.light;
  const fill = (pts: V3[], style: string | CanvasGradient) => P.fill(c, pts, style);
  const asphalt = F.tone(hex('#2E3448'), 1, 0.25);
  const stone = F.tone(hex('#6A6E7E'), 1, 0.35);
  const lampC = emit(F, WARM);
  c.fillStyle = css(mix(asphalt, L.fog, 0.3));
  c.fillRect(0, 0, 1920, 1080);
  // the road (z -11 .. -1.2), lane marks, the crossing
  fill([[-80, 0, -11], [80, 0, -11], [80, 0, -1.2], [-80, 0, -1.2]], css(asphalt));
  for (let x = -80; x < 80; x += 6) fill([[x, 0, -6.15], [x + 3, 0, -6.15], [x + 3, 0, -6.0], [x, 0, -6.0]], css(mix(asphalt, hex('#E8E4D8'), 0.45)));
  for (let k = 0; k < 8; k++) {
    const x = -7.6 + k * 0.9;
    fill([[x, 0, -10.6], [x + 0.45, 0, -10.6], [x + 0.45, 0, -1.6], [x, 0, -1.6]], css(mix(asphalt, hex('#E8E4D8'), 0.55)));
  }
  // puddles holding the lamp and the sky
  for (let i = 0; i < 9; i++) {
    const x = -14 + 30 * rnd(i, 61);
    const z = -10 + 8 * rnd(i, 62);
    const r = 0.6 + 1.6 * rnd(i, 63);
    const pts: V3[] = [];
    for (let k = 0; k < 14; k++) {
      const a = (k / 14) * TAU;
      pts.push([x + r * Math.cos(a) * (1 + 0.25 * rnd(k, i + 64)), 0, z + r * 0.45 * Math.sin(a)]);
    }
    fill(pts, css(mix(L.upper, L.horizon, 0.5), 0.55));
  }
  // the kerb, the far pavement in tiles, the building's lobby wall rising from its back edge
  fill([[-80, 0, -1.2], [80, 0, -1.2], [80, 0.15, -1.2], [-80, 0.15, -1.2]], css(mix(stone, [1, 1, 1], 0.2)));
  fill([[-80, 0.15, -1.2], [80, 0.15, -1.2], [80, 0.15, 3.2], [-80, 0.15, 3.2]], css(stone));
  c.strokeStyle = css(mix(stone, asphalt, 0.5), 0.5);
  c.lineWidth = 1;
  c.beginPath();
  for (let x = -40; x <= 40; x += 1.2) {
    const a = P.pt([x, 0.15, -1.2]);
    const b = P.pt([x, 0.15, 3.2]);
    c.moveTo(a[0], a[1]);
    c.lineTo(b[0], b[1]);
  }
  for (let z = -1.2; z <= 3.2; z += 1.1) {
    const a = P.pt([-40, 0.15, z]);
    const b = P.pt([40, 0.15, z]);
    c.moveTo(a[0], a[1]);
    c.lineTo(b[0], b[1]);
  }
  c.stroke();
  const wall = F.tone(hex('#283048'), 1, 0.3);
  fill([[-80, 0.15, 3.2], [80, 0.15, 3.2], [80, 30, 3.2], [-80, 30, 3.2]], css(wall));
  for (let k = -12; k < 12; k++) {
    const x = k * 3.4;
    const lit = rnd(k, 65) < 0.14;
    fill([[x + 0.2, 0.5, 3.19], [x + 3.2, 0.5, 3.19], [x + 3.2, 3.6, 3.19], [x + 0.2, 3.6, 3.19]],
      css(mix(wall, lit ? emit(F, hex('#C8D8EC')) : hex('#101626'), lit ? 0.22 : 0.6)));
  }
  // the other lamps along the street: out
  for (const x of [-26, 29]) lampPost(F, P, x, false);
  // the one lamp: its pool on the pavement and the road, its long reflection in the wet
  const pool = P.pt([LAMP[0] - 0.4, 0.15, 0]);
  const ps = P.s([LAMP[0] - 0.4, 0.15, 0]);
  const sy = Math.abs(P.pt([0, 0, 1])[1] - P.pt([0, 0, -1])[1]) / Math.max(1, Math.abs(P.pt([1, 0, 0])[0] - P.pt([-1, 0, 0])[0]));
  glowAt(c, pool[0], pool[1], 4.2 * ps, lampC, 0.42, sy);
  glowAt(c, pool[0], pool[1], 1.8 * ps, lampC, 0.35, sy);
  const rf = P.pt([LAMP[0], 0, -4.5]);
  glowAt(c, rf[0], rf[1], 1.4 * P.s([LAMP[0], 0, -4.5]), lampC, 0.22, sy * 3);
  lampPost(F, P, LAMP[0], true);
  // the Boy, looking up at the Man's window: his shadow away from the lamp, his own light round him
  const feet = P.pt([0, 0.15, 0]);
  const bs = P.s([0, 0.7, 0]);
  const sh = P.pt([-0.9, 0.15, 0.5]);
  c.fillStyle = css(hex('#0A0E1A'), 0.4);
  c.beginPath();
  c.ellipse((feet[0] + sh[0]) / 2, (feet[1] + sh[1]) / 2, 0.75 * bs, 0.2 * bs * Math.max(0.3, sy), 0.2, 0, TAU);
  c.fill();
  const view = clamp(-P.view([0, 0, 0])[1] / Math.max(1, P.view([0, 0, 0])[2]));
  const squash = lerp(1, 0.7, clamp(view * 1.1));
  const smile = win(t, 254.9, 255.6);
  glowAt(c, feet[0], feet[1] - 0.55 * bs * squash, 1.5 * bs, emit(F, hex('#FFD9A0')), 0.32);
  c.save();
  c.translate(feet[0], feet[1]);
  c.scale(1, squash);
  c.translate(-feet[0], -feet[1]);
  person(F, BOY_HAT, {x: feet[0], y: feet[1], h: BOY_M * bs, yaw: 0.12, t, selfLight: 1,
    pose: over(idle(t, 8, 0.6), lookUp(lerp(1, 0.55, smoothT(t))), 1),
    face: blendFace({...FACES.wistful, open: 1.05, browTilt: 0.2}, {...FACES.smile, open: 1}, smile), look: [0, -0.6]});
  c.restore();
}

const smoothT = (t: number) => smoother(clamp((t - GL_PUSH[0]) / (GL_PUSH[1] - GL_PUSH[0])));

/** A street lamp at x on the far kerb: the post, the arm over the road, the head (lit or out). */
function lampPost(F: Frame, P: Persp, x: number, on: boolean): void {
  const c = F.ctx;
  const base = P.pt([x + 0.6, 0.15, 1.4]);
  const top = P.pt([x + 0.6, 6.0, 1.4]);
  const head = P.pt([x, LAMP[1], LAMP[2]]);
  const s = P.s([x, 3, 1.4]);
  const steel = F.tone(hex('#4A5266'), 1, 0.4);
  c.strokeStyle = css(steel);
  c.lineCap = 'round';
  c.lineWidth = Math.max(1.5, 0.12 * s);
  c.beginPath();
  c.moveTo(base[0], base[1]);
  c.lineTo(top[0], top[1]);
  c.quadraticCurveTo(top[0], top[1] - 0.3 * s, head[0], head[1]);
  c.stroke();
  c.fillStyle = css(on ? mix(emit(F, WARM), [1, 1, 1], 0.5) : mix(steel, hex('#20283A'), 0.3));
  c.beginPath();
  c.ellipse(head[0], head[1], 0.36 * s, 0.13 * s, 0, 0, TAU);
  c.fill();
  if (on) {
    glowAt(c, head[0], head[1], 1.6 * s, emit(F, WARM), 0.6);
    glowAt(c, head[0], head[1], 5 * s, emit(F, WARM), 0.12);
  }
}

/** What the dark glass holds: the office's tubes behind him, his monitor's glow, and him, head and
 *  shoulders, looking down through his own face at the street. Drawn as light (screen). */
function reflection(G: Frame, t: number): void {
  const c = G.ctx;
  const room = emit(G, hex('#D6E4EE'));
  // the rows of tubes going back into the room behind him
  for (let k = 0; k < 7; k++) {
    const y = 190 + 30 * k * (1 - k / 14);
    const w = 300 * Math.pow(0.78, k);
    const x = 1180 - 120 * k;
    c.fillStyle = css(room, 0.75 - 0.07 * k);
    c.beginPath();
    c.moveTo(x - w, y);
    c.lineTo(x + w * 0.4, y);
    c.lineTo(x + w * 0.42, y + 10 * Math.pow(0.8, k));
    c.lineTo(x - w * 1.02, y + 10 * Math.pow(0.8, k));
    c.fill();
  }
  glowAt(c, 520, 860, 420, emit(G, hex('#9FD0FF')), 0.55, 0.6);
  const look = smoothT(t);
  person(G, MAN_DESK, {x: 560, y: 1760, h: 1640, yaw: 0.32, t,
    pose: over(idle(t, 6, 0.5), {tilt: 0.22, turn: -0.12}, 1), face: blendFace({...FACES.tired, lid: 0.55}, FACES.wistful, 0.6),
    look: [0.35 - 0.2 * look, 0.55]});
}

void GL_T0;
