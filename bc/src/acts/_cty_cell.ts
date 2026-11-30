/**
 * The Man's tower up close (236.416 to 243.14, 256.42 to 259.05): helpers of _cty_tower. Its facade
 * (34 floors of 13 glass bays) and, behind each lit window the camera is near, the storey seen
 * through the glass: one open-plan room behind all the windows of a storey, drawn in depth (each
 * plane D metres behind the glass is scaled about the camera's axis by C / (C + D), so the room's
 * perspective changes as the camera pulls back): the back rows of desks with their sitters, the
 * ceiling's grid and light panels, the back wall; by the glass a worker side on at a desk along the
 * window. The curtain wall's caps stand out from the glass (wallDepth). People in the back rows and
 * the small things fade out as a window shrinks; the tower's own painted windows take over below.
 */
import type {Frame} from '../kit/frame';
import {Pt, RGB, TAU, clamp, css, hex, lerp, mix, rnd} from '../kit/core';
import {FACES, Pose, blend, blendFace, bodyOf, commuter, gaitAt, idle, over, person, typing, typingAt} from '../kit/people';
import {ROOM_LIGHTS} from '../kit/sets/interiors';
import {Rect, emit, glowAt} from '../kit/sets/paint';
import {MAN_DESK, win} from './_cty_common';

const M = 100;
// the Man's tower: 34 floors of 13 glass bays; his window is column 6, floor 9 from the top
export const HERO = {seed: 2, floors: 34, cols: 13, bay: 2.6, floorH: 3.6, i: 6, j: 9};
export const HERO_H = (HERO.floors * HERO.floorH + 1.5) * M;
export const winRect = (i: number, j: number): Rect => ({
  x: 0.6 * M + i * HERO.bay * M + 0.06 * M,
  y: -HERO_H + 1.5 * M + j * HERO.floorH * M + 0.35 * M,
  w: HERO.bay * M - 0.12 * M,
  h: HERO.floorH * M - 0.9 * M,
});

/** The office seen through the glass at night (the room's own light: cool tubes). */
export const OFFICE_IN = {...ROOM_LIGHTS.office, key: hex('#E2EEF8'), shade: hex('#3A4664'), front: 0.65, sunX: 0.3};

/** The Man's times in the stands shot. */
export const ST = {see: 256.42, lean: 257.0, up: 257.53, turn: 258.08, run: 258.5};

/** The camera as an office cell needs it: the axis point on the facade and the distance (m). */
export interface View {ax: number; ay: number; C: number}

// the floor behind the glass, on the facade's grid (world units; m behind the glass for depths)
const BAY_W = HERO.bay * M;
const PITCH = 1.55 * M; // seats along the back rows
const ROWS_D = [5.8, 3.3]; // the back rows' partitions, far first
const BACK_D = 8; // the back wall
const PART_H = 1.06 * M; // the partitions' top above the floor
const PROUD = -0.14; // the curtain wall's caps stand this far out from the glass (m)

/** What the parts of one window's room share: its projection, its storey and its light. */
interface Cell {
  F: Frame; c: CanvasRenderingContext2D; floorY: number; ceilY: number; deskY: number; v: View; t: number;
  kD: (D: number) => number; q: (x: number, y: number, D: number) => Pt; at: (D: number, fn: () => void) => void;
  quad: (P: Pt[], fill: string | CanvasGradient) => void;
  plane: (x0: number, x1: number, y: number, D0: number, D1: number, fill: string | CanvasGradient) => void;
  /** The world x range a plane D metres in shows through this window. */
  span: (D: number) => [number, number];
  tone: (k: number, a?: number) => string; room: RGB; deep: RGB; storey: number; detail: number;
}

/** One lit office window from outside, close: the open-plan floor behind the glass in its own cool
 *  light, drawn in depth (each plane D metres behind the glass is scaled about the camera's axis by
 *  C / (C + D), so the room's perspective changes as the camera pulls back). The storey is one room
 *  behind all its windows: the back rows, the ceiling's lights and the back wall stand on the
 *  facade's grid, so neighbouring windows look into the same rows. By the glass a worker sits side on
 *  at a desk along the window, typing on the beat; the Man's desk has the takeaway gone cold. People
 *  in the back rows and the small things fade out as the window shrinks (the tower's own painted
 *  windows take over below). */
export function officeCell(F: Frame, r: Rect, seed: number, t: number, man: boolean, alpha: number, v: View, ci = -1, cj = -1): void {
  const c = F.ctx;
  const L = F.light;
  const m = M;
  const floorY = r.y + r.h + 0.35 * m; // the sill is 0.35 m above the floor
  const ceilY = floorY - 2.95 * m;
  const deskY = floorY - 0.74 * m;
  const kD = (D: number) => v.C / (v.C + D);
  const q = (x: number, y: number, D: number): Pt => [v.ax + (x - v.ax) * kD(D), v.ay + (y - v.ay) * kD(D)];
  const at = (D: number, fn: () => void) => {
    c.save();
    c.translate(v.ax, v.ay);
    c.scale(kD(D), kD(D));
    c.translate(-v.ax, -v.ay);
    fn();
    c.restore();
  };
  const quad = (P: Pt[], fill: string | CanvasGradient) => {
    c.fillStyle = fill;
    c.beginPath();
    c.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]);
    c.closePath();
    c.fill();
  };
  const plane = (x0: number, x1: number, y: number, D0: number, D1: number, fill: string | CanvasGradient) =>
    quad([q(x0, y, D0), q(x1, y, D0), q(x1, y, D1), q(x0, y, D1)], fill);
  const span = (D: number): [number, number] =>
    [v.ax + (r.x - v.ax) / kD(D) - 0.6 * m, v.ax + (r.x + r.w - v.ax) / kD(D) + 0.6 * m];
  const flip = man ? 1 : rnd(seed, 1) < 0.55 ? 1 : -1; // which way the worker faces along the window
  c.save();
  c.beginPath();
  c.rect(r.x, r.y, r.w, r.h);
  c.clip();
  c.globalAlpha = alpha;
  F.light = OFFICE_IN;
  const room = emit(F, hex('#DCEAF2'));
  const deep = hex('#1C2436');
  const tone = (k: number, a = 1) => css(mix(room, deep, k), a);
  const K: Cell = {F, c, floorY, ceilY, deskY, v, t, kD, q, at, quad, plane, span, tone, room, deep, storey: cj * 7 + 40,
    detail: clamp((r.h * F.px() - 300) / 160)};
  cellShell(K);
  ROWS_D.forEach((D, ri) => {
    backRow(K, D, ri);
    c.fillStyle = css(mix(room, deep, 0.35), ri === 0 ? 0.16 : 0.1);
    c.fillRect(r.x, r.y, r.w, r.h);
  });
  // the inner sill along the bottom of the glass, now and then a plant or files on it
  plane(r.x - 0.1 * m, r.x + r.w + 0.1 * m, floorY - 0.35 * m, 0, 0.24, tone(0.38));
  if (rnd(seed, 20) < 0.4) {
    const px = r.x + r.w * (0.1 + 0.8 * rnd(seed, 21));
    at(0.12, () => (rnd(seed, 22) < 0.6 ? pottedPlant(K, px, floorY - 0.35 * m, seed) : files(K, px, floorY - 0.35 * m, seed)));
  }
  // the worker's desk runs along the window: its top (seen from a little above), its front edge
  const sx = r.x + r.w * (man ? 0.34 : 0.3 + 0.4 * rnd(seed, 9)) + (flip < 0 ? 0.3 * m : 0);
  const ends = [sx + flip * 0.28 * m, sx + flip * 2.4 * m];
  const xa = Math.min(ends[0], ends[1]);
  const xb = Math.max(ends[0], ends[1]);
  const desk = mix(hex('#D4D2CC'), deep, 0.3);
  plane(xa, xb, deskY, 0.45, 1.35, css(emit(F, desk)));
  at(0.45, () => {
    c.fillStyle = css(mix(desk, deep, 0.55));
    c.fillRect(xa, deskY, xb - xa, 0.05 * m);
    c.fillStyle = css(mix(desk, deep, 0.75));
    c.fillRect(xa, deskY + 0.05 * m, xb - xa, 0.69 * m);
  });
  deskThings(K, sx, flip, seed, man);
  // the monitor side on, on its stand: its screen faces the worker, so only a sliver of light shows
  const mx = sx + flip * 0.86 * m;
  const scr = emit(F, hex('#BFE0FF'));
  at(0.9, () => {
    c.fillStyle = css(hex('#20242E'));
    c.fillRect(mx - 0.03 * m, deskY - 0.16 * m, 0.06 * m, 0.16 * m);
    c.fillRect(mx - 0.14 * m, deskY - 0.02 * m, 0.28 * m, 0.02 * m);
  });
  quad([q(mx, deskY - 0.13 * m, 0.62), q(mx, deskY - 0.13 * m, 1.18), q(mx, deskY - 0.5 * m, 1.18), q(mx, deskY - 0.5 * m, 0.62)],
    css(hex('#1A1E28')));
  at(0.9, () => {
    const w = 0.035 * m;
    c.fillStyle = css(scr, 0.9);
    c.fillRect(flip > 0 ? mx - 0.03 * m - w : mx + 0.03 * m, deskY - 0.48 * m, w, 0.33 * m);
  });
  const gp = q(mx - flip * 0.25 * m, deskY - 0.3 * m, 0.9);
  glowAt(c, gp[0], gp[1], 0.9 * m * kD(0.9), scr, 0.35 * alpha);
  // the chair behind the worker, then the worker typing (the Man stops, sits back and looks out)
  const empty = !man && rnd(seed, 10) < 0.12;
  const spec = man ? MAN_DESK : commuter(300 + seed, 3);
  const seatY = floorY - 0.47 * m;
  // the Man running off along the aisle behind the desks, through his window and the next
  const heroSx = winRect(HERO.i, HERO.j).x + winRect(HERO.i, HERO.j).w * 0.34;
  if (cj === HERO.j && (ci === HERO.i || ci === HERO.i - 1) && t >= ST.turn) {
    at(lerp(0.95, 1.6, win(t, ST.turn, ST.run + 0.25)), () => runner(F, heroSx, floorY, t));
  }
  const roll = man ? -0.38 * m * win(t, ST.up + 0.05, ST.up + 0.5) : 0;
  at(1.05, () => {
    chairSide(K, sx + roll, flip, hex('#2E3440'));
    if (empty) {
      // a jacket left over the chair's back
      const bx = sx - flip * 0.3 * m + roll;
      c.fillStyle = css(mix(hex('#3A4458'), deep, 0.3));
      c.beginPath();
      c.roundRect(bx - 0.12 * m, seatY - 0.6 * m, 0.24 * m, 0.48 * m, 0.08 * m);
      c.fill();
    }
  });
  if (!empty && !(man && t >= ST.turn)) {
    at(0.95, () => {
      const back = man ? win(t, 237.55, 238.2) : 0;
      const lookOut = man ? win(t, 237.9, 238.8) : 0;
      // the hands on the keyboard (drawn first, in the worker's plane)
      const h = (spec.h / 210) * m;
      const yaw = flip * (Math.PI / 2 - 0.42);
      const key: Pt = [sx + flip * 0.4 * m, deskY - 0.03 * m];
      c.fillStyle = css(hex('#2C303A'));
      c.fillRect(key[0] - 0.13 * m, deskY - 0.025 * m, 0.26 * m, 0.025 * m);
      let pose = typingAt(bodyOf(spec.heads, h, spec.build ?? 1, spec.headScale ?? 1), t, sx, seatY, yaw, key, seed);
      if (back > 0) {
        pose = over(pose, {lean: lerp(0.26, -0.04, back), tilt: lerp(0.16, 0.02, back), lS: lerp(0.95, 0.5, back),
          rS: lerp(0.95, 0.45, back), lE: lerp(0.9, 1.3, back), rE: lerp(0.9, 1.2, back), turn: -0.75 * lookOut * flip}, 1);
      }
      let face = man ? blendFace({...FACES.tired, lid: 0.8, open: 0.55}, FACES.wistful, lookOut) : FACES.tired;
      let y = seatY;
      let yw = yaw;
      if (man && t >= ST.see) {
        // he has seen the Boy: still, looking down; leans in, stands, the chair rolls back
        const lean = win(t, ST.lean, ST.up);
        const up = win(t, ST.up, ST.turn);
        pose = over(pose, {tilt: 0.3 - 0.2 * lean, turn: -0.7 * (1 - up), lean: lerp(-0.04, 0.32, lean)}, 1);
        const stand: Pose = over(idle(t, 3, 0.3), {lean: lerp(0.3, 0.05, up), tilt: 0.12, turn: -0.4}, 1);
        pose = blend(pose, stand, up);
        y = lerp(seatY, floorY, up);
        yw = lerp(yaw, 0.35, up);
        face = blendFace({...FACES.surprised, mouth: 0.15}, {...FACES.determined, open: 1}, lean);
      }
      const a = person(F, spec, {x: sx, y, h, yaw: yw, pose, t, face,
        look: [0.15 * flip * (1 - lookOut), 0.3 * (1 - lookOut)]});
      glowAt(c, a.head[0] + flip * a.R * 0.6, a.head[1] + a.R * 0.3, a.R * 2.2, scr, 0.32 * alpha);
    });
  }
  // a cup, and on the Man's desk the takeaway gone cold (an open box, chopsticks)
  at(0.8, () => {
    const cx = sx + flip * (man ? 1.45 : 1.3 + 0.6 * rnd(seed, 11)) * m;
    if (man) {
      const bw = 0.26 * m;
      c.fillStyle = css(mix(hex('#F2F0EA'), deep, 0.25));
      c.beginPath();
      c.moveTo(cx - bw / 2, deskY);
      c.lineTo(cx - bw * 0.6, deskY - 0.13 * m);
      c.lineTo(cx + bw * 0.6, deskY - 0.13 * m);
      c.lineTo(cx + bw / 2, deskY);
      c.fill();
      c.fillStyle = css(mix(hex('#C8352B'), deep, 0.35));
      c.fillRect(cx - bw * 0.3, deskY - 0.085 * m, bw * 0.6, 0.025 * m);
      c.strokeStyle = css(mix(hex('#D8B888'), deep, 0.25));
      c.lineWidth = Math.max(1 / F.px(), 0.012 * m);
      c.beginPath();
      c.moveTo(cx - bw * 0.7, deskY - 0.16 * m);
      c.lineTo(cx + bw * 0.75, deskY - 0.12 * m);
      c.moveTo(cx - bw * 0.62, deskY - 0.19 * m);
      c.lineTo(cx + bw * 0.8, deskY - 0.14 * m);
      c.stroke();
    } else if (rnd(seed, 12) < 0.6) {
      mug(K, cx, deskY, mix(hex(rnd(seed, 13) < 0.5 ? '#E8E4DA' : '#C84A3A'), deep, 0.3), flip);
    }
  });
  F.light = L;
  cellGlass(K, r, L.upper);
  c.restore();
}

/** The storey's shell through one window: the back wall and what stands against it, the ceiling's
 *  grid and its light panels (far back some are off), the carpet and the aisle. */
function cellShell(K: Cell): void {
  const {F, c, floorY, ceilY, at, plane, q, tone, span, storey, detail} = K;
  const m = M;
  const [wl, wr] = span(BACK_D);
  at(BACK_D, () => {
    c.fillStyle = tone(0.56);
    c.fillRect(wl, ceilY, wr - wl, floorY - ceilY);
    c.fillStyle = tone(0.64);
    c.fillRect(wl, floorY - 0.95 * m, wr - wl, 0.95 * m);
    c.fillStyle = tone(0.78);
    c.fillRect(wl, floorY - 0.1 * m, wr - wl, 0.1 * m);
    for (let b = Math.floor(wl / BAY_W); b <= Math.ceil(wr / BAY_W); b++) wallThing(K, b * BAY_W, rnd(b, storey));
  });
  const [l0, r0] = span(0);
  const [l1, r1] = span(BACK_D);
  const X0 = Math.min(l0, l1);
  const X1 = Math.max(r0, r1);
  const cg = c.createLinearGradient(0, q(0, ceilY, 0)[1], 0, q(0, ceilY, BACK_D)[1]);
  cg.addColorStop(0, tone(0.14));
  cg.addColorStop(1, tone(0.5));
  plane(X0, X1, ceilY, 0, BACK_D, cg);
  if (detail > 0.01) {
    // the suspended ceiling's 60 cm grid
    c.fillStyle = tone(0.62, 0.3 * detail);
    c.beginPath();
    const strip = (P: Pt[]) => {
      c.moveTo(P[0][0], P[0][1]);
      for (let i = 1; i < 4; i++) c.lineTo(P[i][0], P[i][1]);
      c.closePath();
    };
    const y = ceilY + 0.3;
    for (let x = Math.ceil(X0 / 60) * 60; x < X1; x += 60) strip([q(x - 0.8, y, 0), q(x + 0.8, y, 0), q(x + 0.8, y, BACK_D), q(x - 0.8, y, BACK_D)]);
    for (let D = 0.6; D < BACK_D; D += 0.6) strip([q(X0, y, D - 0.008), q(X1, y, D - 0.008), q(X1, y, D + 0.008), q(X0, y, D + 0.008)]);
    c.fill();
  }
  // the light panels, one per bay in each of three rows, 1.2 by 0.6 m
  for (const D of [1.5, 3.9, 6.3]) {
    for (let b = Math.floor((X0 - 0.6 * m) / BAY_W) - 1; b <= Math.ceil((X1 - 0.6 * m) / BAY_W); b++) {
      const xc = 0.6 * m + (b + 0.5) * BAY_W;
      const on = D < 5 || rnd(b, storey + 3) < 0.5;
      plane(xc - 0.6 * m, xc + 0.6 * m, ceilY + 1, D - 0.3, D + 0.3, on ? css(mix(K.room, [1, 1, 1], 0.82)) : tone(0.42));
      if (on) {
        const p = q(xc, ceilY + 0.3 * m, D);
        glowAt(c, p[0], p[1], 1.4 * m * K.kD(D), K.room, 0.2, 0.5);
      }
    }
  }
  const fg = c.createLinearGradient(0, q(0, floorY, BACK_D)[1], 0, q(0, floorY, 0)[1]);
  fg.addColorStop(0, tone(0.72));
  fg.addColorStop(1, tone(0.86));
  plane(X0, X1, floorY, 0, BACK_D, fg);
  plane(X0, X1, floorY - 0.5, 1.55, 2.15, tone(0.7, 0.6));
  void F;
}

/** Something against the back wall in the bay at x: a door under an exit sign, a whiteboard of
 *  marks, tall cabinets, the printer and the water cooler, a clock at ten to twelve over a notice
 *  board; or bare wall. */
function wallThing(K: Cell, x: number, kind: number): void {
  const {F, c, floorY, tone, deep} = K;
  const m = M;
  const ink = (col: string, k: number, a = 1) => css(mix(emit(F, hex(col)), deep, k), a);
  if (kind < 0.16) {
    c.fillStyle = tone(0.74);
    c.fillRect(x + 0.7 * m, floorY - 2.15 * m, 1.0 * m, 2.15 * m);
    c.fillStyle = tone(0.66);
    c.fillRect(x + 0.78 * m, floorY - 2.08 * m, 0.84 * m, 2.08 * m);
    c.fillStyle = tone(0.35);
    c.fillRect(x + 1.05 * m, floorY - 1.8 * m, 0.3 * m, 0.5 * m);
    c.fillStyle = tone(0.86);
    c.fillRect(x + 1.48 * m, floorY - 1.05 * m, 0.09 * m, 0.03 * m);
    c.fillStyle = css(emit(F, hex('#5ADC8A')));
    c.fillRect(x + 1.0 * m, floorY - 2.45 * m, 0.4 * m, 0.15 * m);
  } else if (kind < 0.42) {
    const wx = x + (0.3 + 0.5 * rnd(x, 2)) * m;
    c.fillStyle = tone(0.75);
    c.fillRect(wx - 0.03 * m, floorY - 2.03 * m, 1.66 * m, 0.96 * m);
    c.fillStyle = tone(0.3);
    c.fillRect(wx, floorY - 2.0 * m, 1.6 * m, 0.9 * m);
    c.fillStyle = ink('#3A5AA8', 0.3, 0.7);
    for (let k = 0; k < 5; k++) c.fillRect(wx + 0.12 * m, floorY - (1.85 - 0.15 * k) * m, (0.4 + 0.9 * rnd(k, x + 3)) * m, 0.03 * m);
    c.fillStyle = ink('#C8403A', 0.3, 0.7);
    c.fillRect(wx + 1.05 * m, floorY - 1.4 * m, 0.35 * m, 0.03 * m);
  } else if (kind < 0.58) {
    for (let k = 0; k < 3; k++) {
      const cx = x + (0.25 + 0.75 * k) * m;
      c.fillStyle = tone(0.7 - 0.03 * k);
      c.fillRect(cx, floorY - 1.9 * m, 0.72 * m, 1.9 * m);
      c.fillStyle = tone(0.84);
      c.fillRect(cx + 0.355 * m, floorY - 1.85 * m, 0.012 * m, 1.8 * m);
      c.fillRect(cx + 0.3 * m, floorY - 1.0 * m, 0.03 * m, 0.12 * m);
    }
  } else if (kind < 0.7) {
    c.fillStyle = tone(0.42);
    c.fillRect(x + 0.4 * m, floorY - 1.0 * m, 0.75 * m, 1.0 * m);
    c.fillStyle = tone(0.26);
    c.fillRect(x + 0.45 * m, floorY - 1.12 * m, 0.65 * m, 0.12 * m);
    c.fillStyle = css(emit(F, hex('#7FE0A0')));
    c.fillRect(x + 1.0 * m, floorY - 0.95 * m, 0.05 * m, 0.03 * m);
    c.fillStyle = tone(0.46);
    c.fillRect(x + 1.7 * m, floorY - 1.0 * m, 0.34 * m, 1.0 * m);
    c.fillStyle = ink('#9CCBEA', 0.2, 0.85);
    c.beginPath();
    c.roundRect(x + 1.72 * m, floorY - 1.42 * m, 0.3 * m, 0.42 * m, 0.08 * m);
    c.fill();
  } else if (kind < 0.8) {
    const cx = x + 1.3 * m;
    const cy = floorY - 2.4 * m;
    c.fillStyle = tone(0.12);
    c.beginPath();
    c.arc(cx, cy, 0.16 * m, 0, TAU);
    c.fill();
    c.strokeStyle = tone(0.9);
    c.lineCap = 'round';
    c.lineWidth = 0.022 * m;
    c.beginPath();
    c.moveTo(cx, cy);
    c.lineTo(cx - 0.007 * m, cy - 0.085 * m);
    c.moveTo(cx, cy);
    c.lineTo(cx - 0.11 * m, cy - 0.064 * m);
    c.stroke();
    c.fillStyle = ink('#B89870', 0.4);
    c.fillRect(x + 0.5 * m, floorY - 1.95 * m, 1.6 * m, 0.8 * m);
    for (let k = 0; k < 6; k++) {
      c.fillStyle = k % 3 === 0 ? ink('#F2D65C', 0.3) : tone(0.15);
      c.fillRect(x + (0.6 + 1.3 * rnd(k, x + 4)) * m, floorY - (1.88 - 0.55 * rnd(k, x + 5)) * m, 0.2 * m, 0.24 * m);
    }
  }
}

/** One double row of desks across the floor, its partition D metres in: on the far side people face
 *  the window over the partition (the backs of their monitors before them); on the near side people
 *  sit with their backs to us, their screens lit beyond them, their chairs' backs nearest. */
function backRow(K: Cell, Dr: number, ri: number): void {
  const {F, c, floorY, deskY, q, quad, plane, tone, span, storey, detail} = K;
  const m = M;
  const topY = floorY - PART_H;
  const [xl, xr] = span(Dr + 1.2);
  const seats = (side: 1 | -1) => {
    const out: Array<{x: number; id: number; here: boolean}> = [];
    for (let b = Math.floor(xl / PITCH) - 1; b <= Math.ceil(xr / PITCH); b++) {
      const id = b * 4 + ri * 2 + (side > 0 ? 1 : 0);
      const x = (b + 0.5) * PITCH + 0.2 * m * (rnd(id, storey + 5) - 0.5) + (side > 0 ? 0.3 * m : 0);
      out.push({x, id, here: rnd(id, storey + 6) < 0.62});
    }
    return out;
  };
  const far = seats(1);
  const near = seats(-1);
  for (const s of far) if (s.here) sitter(K, s.x, Dr + 0.95, 0, s.id);
  plane(xl, xr, deskY, Dr, Dr + 0.8, tone(0.5));
  for (const s of far) monitor(K, s.x + 0.14 * m, Dr + 0.3, 'back', false);
  quad([q(xl, deskY, Dr), q(xr, deskY, Dr), q(xr, topY, Dr), q(xl, topY, Dr)], tone(0.6 - 0.04 * ri));
  plane(xl, xr, topY, Dr - 0.025, Dr + 0.025, tone(0.36));
  plane(xl, xr, deskY, Dr - 0.8, Dr, tone(0.44));
  for (const s of near) {
    const lit = s.here && rnd(s.id, storey + 7) < 0.94;
    if (detail > 0.01) plane(s.x - 0.22 * m, s.x + 0.22 * m, deskY - 1, Dr - 0.62, Dr - 0.47, tone(0.86, detail));
    monitor(K, s.x + 0.1 * m, Dr - 0.3, 'front', lit);
  }
  quad([q(xl, deskY, Dr - 0.8), q(xr, deskY, Dr - 0.8), q(xr, deskY + 0.04 * m, Dr - 0.8), q(xl, deskY + 0.04 * m, Dr - 0.8)], tone(0.62));
  quad([q(xl, deskY + 0.04 * m, Dr - 0.72), q(xr, deskY + 0.04 * m, Dr - 0.72), q(xr, floorY, Dr - 0.72), q(xl, floorY, Dr - 0.72)],
    tone(0.8));
  for (const s of near) {
    if (s.here) sitter(K, s.x, Dr - 0.95, Math.PI, s.id);
    chairFromBehind(K, s.x, Dr - 1.2, s.here);
  }
  void F;
  void c;
}

/** A monitor D metres in on the desks of a back row: from the front its bezel and its lit page
 *  (dark when nobody is there), from behind the back of its case. */
function monitor(K: Cell, x: number, D: number, side: 'front' | 'back', lit: boolean): void {
  const {F, c, deskY, q, quad, tone, kD, detail} = K;
  const m = M;
  const w = 0.27 * m;
  const y0 = deskY - 0.08 * m;
  const y1 = deskY - 0.4 * m;
  const box = (hw: number, a: number, b: number, d: number): Pt[] => [q(x - hw, a, d), q(x + hw, a, d), q(x + hw, b, d), q(x - hw, b, d)];
  quad(box(0.025 * m, deskY, y0, D + (side === 'front' ? 0.06 : -0.06)), tone(0.86));
  quad(box(w, y0, y1, D), tone(side === 'front' ? 0.9 : 0.84));
  if (side === 'back') {
    quad(box(w * 0.62, y0 - 0.05 * m, y1 + 0.06 * m, D - 0.04), tone(0.8));
    return;
  }
  const scr = emit(F, hex('#BFE0FF'));
  const i = 0.015 * m;
  quad([q(x - w + i, y0 - i, D), q(x + w - i, y0 - i, D), q(x + w - i, y1 + i, D), q(x - w + i, y1 + i, D)],
    lit ? css(mix(scr, hex('#E8F4FF'), 0.25)) : tone(0.94));
  if (!lit) return;
  if (detail > 0.01) {
    c.fillStyle = css(hex('#7898B8'), 0.55 * detail);
    for (let l = 0; l < 4; l++) {
      const y = y1 + (0.06 + 0.055 * l) * m;
      const ww = (0.12 + 0.24 * rnd(l, Math.round(x))) * m;
      quad([q(x - w + 0.05 * m, y, D), q(x - w + 0.05 * m + ww, y, D), q(x - w + 0.05 * m + ww, y + 0.014 * m, D),
        q(x - w + 0.05 * m, y + 0.014 * m, D)], css(hex('#7898B8'), 0.55 * detail));
    }
  }
  const g = q(x, (y0 + y1) / 2, D - 0.2);
  glowAt(c, g[0], g[1], 0.75 * m * kD(D), scr, 0.3);
}

/** A worker in a back row, seated at x, Ds metres in, typing; facing the window (face 0: the
 *  screen's light on the face) or away from it (face PI). Fades with the window's detail. */
function sitter(K: Cell, x: number, Ds: number, face: number, id: number): void {
  const {F, c, floorY, at, t, v, detail} = K;
  if (detail < 0.01) return;
  const m = M;
  const spec = commuter(700 + Math.abs(id % 997), 3);
  const h = (spec.h / 210) * m;
  const yaw = face + Math.atan2(x - v.ax, (v.C + Ds) * m);
  const ga = c.globalAlpha;
  c.globalAlpha = ga * detail;
  at(Ds, () => {
    const a = person(F, spec, {x, y: floorY - 0.47 * m, h, yaw, pose: typing(t, id), t, face: FACES.tired, blinks: false,
      look: [0, 0.3]});
    if (face === 0) glowAt(c, a.head[0], a.head[1] + a.R * 0.3, a.R * 2.4, emit(F, hex('#BFE0FF')), 0.3);
  });
  c.globalAlpha = ga;
}

/** An office chair seen from behind, D metres in: the padded back on its spine over the seat, the
 *  gas column, the five-star base on casters. */
function chairFromBehind(K: Cell, x: number, D: number, taken: boolean): void {
  const {c, floorY, at, tone} = K;
  const m = M;
  const seatY = floorY - 0.47 * m;
  at(D, () => {
    c.fillStyle = tone(0.8);
    c.strokeStyle = tone(0.8);
    c.lineCap = 'round';
    c.lineWidth = 0.035 * m;
    c.beginPath();
    for (const dx of [-0.3, -0.18, 0.18, 0.3]) {
      c.moveTo(x, floorY - 0.1 * m);
      c.lineTo(x + dx * m, floorY - (Math.abs(dx) > 0.25 ? 0.05 : 0.03) * m);
    }
    c.stroke();
    for (const dx of [-0.3, -0.18, 0.18, 0.3]) {
      c.beginPath();
      c.arc(x + dx * m, floorY - 0.025 * m, 0.028 * m, 0, TAU);
      c.fill();
    }
    c.fillRect(x - 0.022 * m, seatY + 0.05 * m, 0.044 * m, 0.33 * m);
    if (!taken) {
      c.fillStyle = tone(0.7);
      c.beginPath();
      c.roundRect(x - 0.25 * m, seatY - 0.02 * m, 0.5 * m, 0.08 * m, 0.035 * m);
      c.fill();
    }
    c.fillStyle = tone(0.78);
    c.fillRect(x - 0.03 * m, seatY - 0.14 * m, 0.06 * m, 0.18 * m);
    c.fillStyle = tone(0.72);
    c.beginPath();
    c.roundRect(x - 0.23 * m, seatY - 0.5 * m, 0.46 * m, 0.38 * m, 0.1 * m);
    c.fill();
    c.fillStyle = tone(0.66);
    c.beginPath();
    c.roundRect(x - 0.19 * m, seatY - 0.46 * m, 0.38 * m, 0.3 * m, 0.08 * m);
    c.fill();
  });
}

/** The worker's office chair side on (in the plane it is drawn in), its back toward -flip: the
 *  cushion, the curved back on its spine, the gas column, the five-star base on casters. */
function chairSide(K: Cell, sx: number, flip: number, col: RGB): void {
  const {F, c, floorY} = K;
  const m = M;
  const seatY = floorY - 0.47 * m;
  const body = css(F.tone(col, 1, 0.45));
  const dark = css(mix(F.tone(col, 1, 0.45), hex('#0C0F18'), 0.35));
  const hubY = floorY - 0.1 * m;
  c.strokeStyle = dark;
  c.fillStyle = dark;
  c.lineCap = 'round';
  c.lineWidth = 0.035 * m;
  c.beginPath();
  for (const d of [-0.3, 0.3, -0.1, 0.13]) {
    c.moveTo(sx, hubY);
    c.lineTo(sx + d * m, floorY - (Math.abs(d) > 0.2 ? 0.05 : 0.035) * m);
  }
  c.stroke();
  for (const d of [-0.3, 0.3, -0.1, 0.13]) {
    c.beginPath();
    c.arc(sx + d * m, floorY - 0.026 * m, 0.026 * m, 0, TAU);
    c.fill();
  }
  c.fillStyle = body;
  c.fillRect(sx - 0.022 * m, seatY + 0.06 * m, 0.044 * m, hubY - seatY - 0.06 * m);
  c.beginPath();
  c.roundRect(sx - 0.25 * m, seatY - 0.01 * m, 0.5 * m, 0.08 * m, 0.035 * m);
  c.fill();
  // the spine from under the seat up the back of it, the padded back on it
  const bx = sx - flip * 0.28 * m;
  c.strokeStyle = dark;
  c.lineWidth = 0.04 * m;
  c.beginPath();
  c.moveTo(sx - flip * 0.1 * m, seatY + 0.05 * m);
  c.quadraticCurveTo(bx, seatY + 0.05 * m, bx, seatY - 0.14 * m);
  c.stroke();
  c.fillStyle = body;
  c.beginPath();
  c.moveTo(bx - flip * 0.04 * m, seatY - 0.12 * m);
  c.quadraticCurveTo(bx - flip * 0.075 * m, seatY - 0.4 * m, bx - flip * 0.025 * m, seatY - 0.66 * m);
  c.quadraticCurveTo(bx + flip * 0.02 * m, seatY - 0.7 * m, bx + flip * 0.045 * m, seatY - 0.64 * m);
  c.quadraticCurveTo(bx + flip * 0.0 * m, seatY - 0.4 * m, bx + flip * 0.035 * m, seatY - 0.12 * m);
  c.closePath();
  c.fill();
}

/** The worker's things along the desk past the monitor: papers, now and then binders, a plant. */
function deskThings(K: Cell, sx: number, flip: number, seed: number, man: boolean): void {
  const {F, c, deskY, q, quad, at, tone, deep} = K;
  const m = M;
  const n = man ? 3 : Math.floor(rnd(seed, 30) * 3.4);
  for (let j = 0; j < n; j++) {
    const cx = sx + flip * (1.15 + 0.85 * rnd(j, seed + 31)) * m;
    const d = 0.62 + 0.5 * rnd(j, seed + 32);
    const a = (rnd(j, seed + 33) - 0.5) * 0.8;
    const P: Pt[] = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, w]) =>
      q(cx + (u * 21 * Math.cos(a) - w * 29.7 * Math.sin(a)) / 2, deskY - 0.5, d + (u * 21 * Math.sin(a) + w * 29.7 * Math.cos(a)) / 200));
    quad(P, tone(0.08 + 0.12 * rnd(j, seed + 34)));
  }
  const far = sx + flip * 2.2 * m;
  if (rnd(seed, 35) < 0.35) {
    at(1.1, () => {
      for (let k = 0; k < 3; k++) {
        const col = ['#3E5A8C', '#8C3E46', '#C49A3C', '#3E7A6A'][Math.floor(rnd(k, seed + 36) * 4)];
        c.fillStyle = css(mix(emit(F, hex(col)), deep, 0.45));
        c.fillRect(far - flip * k * 0.07 * m - 0.03 * m, deskY - (0.27 + 0.04 * rnd(k, seed + 37)) * m, 0.06 * m, (0.27 + 0.04 * rnd(k, seed + 37)) * m);
      }
    });
  } else if (rnd(seed, 38) < 0.4) {
    at(1.0, () => pottedPlant(K, far, deskY, seed));
  }
}

/** A small plant in a pot standing on y at x (in the plane it is drawn in). */
function pottedPlant(K: Cell, x: number, y: number, seed: number): void {
  const {F, c, deep} = K;
  const m = M;
  c.fillStyle = css(mix(emit(F, hex('#C9B8A0')), deep, 0.4));
  c.beginPath();
  c.moveTo(x - 0.06 * m, y);
  c.lineTo(x + 0.06 * m, y);
  c.lineTo(x + 0.075 * m, y - 0.12 * m);
  c.lineTo(x - 0.075 * m, y - 0.12 * m);
  c.closePath();
  c.fill();
  const n = 6 + Math.floor(rnd(seed, 40) * 3);
  for (let j = 0; j < n; j++) {
    const a = -Math.PI / 2 + (j / (n - 1) - 0.5) * 2.3 + 0.2 * (rnd(j, seed + 41) - 0.5);
    const Lf = (0.14 + 0.1 * rnd(j, seed + 42)) * m;
    c.fillStyle = css(mix(emit(F, hex('#4E7C58')), deep, 0.25 + 0.25 * rnd(j, seed + 43)));
    c.beginPath();
    c.ellipse(x + Math.cos(a) * Lf * 0.5, y - 0.12 * m + Math.sin(a) * Lf * 0.5, Lf * 0.5, Lf * 0.16, a, 0, TAU);
    c.fill();
  }
}

/** A few files and a box standing on y at x (the inner sill). */
function files(K: Cell, x: number, y: number, seed: number): void {
  const {F, c, deep, tone} = K;
  const m = M;
  for (let k = 0; k < 4; k++) {
    const col = ['#E0DCD0', '#3E5A8C', '#C49A3C', '#5C6A78'][Math.floor(rnd(k, seed + 44) * 4)];
    const hh = (0.22 + 0.05 * rnd(k, seed + 45)) * m;
    c.fillStyle = css(mix(emit(F, hex(col)), deep, 0.4));
    c.fillRect(x + k * 0.05 * m, y - hh, 0.045 * m, hh);
  }
  c.fillStyle = tone(0.5);
  c.fillRect(x + 0.24 * m, y - 0.12 * m, 0.3 * m, 0.12 * m);
}

/** A mug with its handle, standing on y at x, the handle toward -flip. */
function mug(K: Cell, x: number, y: number, col: RGB, flip: number): void {
  const {c} = K;
  const m = M;
  const w = 0.085 * m;
  c.fillStyle = css(col);
  c.beginPath();
  c.roundRect(x - w / 2, y - 0.1 * m, w, 0.1 * m, 0.012 * m);
  c.fill();
  c.strokeStyle = css(col);
  c.lineWidth = 0.014 * m;
  c.beginPath();
  c.arc(x - flip * w * 0.55, y - 0.05 * m, 0.026 * m, Math.PI / 2, -Math.PI / 2, flip > 0);
  c.stroke();
}

/** The glass of one window: the night behind the camera faint in it (the lit windows of the towers
 *  across the street, on the facade's grid so neighbouring panes agree) and a soft sheen. */
function cellGlass(K: Cell, r: Rect, upper: RGB): void {
  const {c, storey} = K;
  const m = M;
  c.globalCompositeOperation = 'screen';
  c.fillStyle = css(upper, 0.16);
  c.beginPath();
  c.moveTo(r.x + r.w * 0.62, r.y);
  c.lineTo(r.x + r.w * 0.86, r.y);
  c.lineTo(r.x + r.w * 0.4, r.y + r.h);
  c.lineTo(r.x + r.w * 0.16, r.y + r.h);
  c.fill();
  const g = 0.45 * m;
  for (let gx = Math.floor(r.x / g); gx <= Math.ceil((r.x + r.w) / g); gx++) {
    for (let gy = 0; gy < 6; gy++) {
      const id = gx * 13 + gy * 7 + storey * 101;
      if (rnd(id, 90) > 0.22) continue;
      const x = gx * g + g * rnd(id, 91);
      const y = r.y + r.h * ((gy + rnd(id, 92)) / 6);
      glowAt(c, x, y, (0.04 + 0.04 * rnd(id, 93)) * m, rnd(id, 94) < 0.6 ? hex('#FFD9A0') : hex('#BFD8F0'), 0.22);
    }
  }
  c.globalCompositeOperation = 'source-over';
}

/** Close to the glass the curtain wall has depth: each mullion, and the head and the sill of each
 *  window, is a cap standing out from the glass; of each we see its face and the side that faces the
 *  lens, lit a little by the room it borders. Drawn over the rooms, for the bays in view. */
export function wallDepth(F: Frame, v: View): void {
  const c = F.ctx;
  const m = M;
  const kD = (D: number) => v.C / (v.C + D);
  const q = (x: number, y: number, D: number): Pt => [v.ax + (x - v.ax) * kD(D), v.ay + (y - v.ay) * kD(D)];
  const quad = (P: Pt[], fill: string) => {
    c.fillStyle = fill;
    c.beginPath();
    c.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]);
    c.closePath();
    c.fill();
  };
  const [vl, vt, vr, vb] = F.view(1, 20);
  const yTop = -HERO_H + 1.5 * m;
  const yBot = yTop + HERO.floors * HERO.floorH * m;
  const y0 = Math.max(yTop, vt - m);
  const y1 = Math.min(yBot, vb + m);
  if (y1 <= y0) return;
  const xL = 0.6 * m;
  const xR = 0.6 * m + HERO.cols * BAY_W;
  const capC = F.tone(hex('#3C4662'), 1, 0.55);
  const cap = css(capC);
  const side = css(mix(capC, emit(F, hex('#DCEAF2')), 0.22));
  const under = css(mix(capC, hex('#0C1020'), 0.3));
  const edge = css(mix(capC, [1, 1, 1], 0.18));
  const P = PROUD;
  // the heads and the sills: a 7 cm cap along the top and the bottom of each storey's windows
  const j0 = Math.max(0, Math.floor((y0 - yTop) / (HERO.floorH * m)));
  const j1 = Math.min(HERO.floors - 1, Math.ceil((y1 - yTop) / (HERO.floorH * m)));
  const xa = Math.max(xL, vl - m);
  const xb = Math.min(xR, vr + m);
  for (let j = j0; j <= j1; j++) {
    const r = winRect(0, j);
    for (const yc of [r.y, r.y + r.h]) {
      const a = yc - 0.035 * m;
      const b = yc + 0.035 * m;
      if (b < v.ay) quad([q(xa, b, 0), q(xb, b, 0), q(xb, b, P), q(xa, b, P)], under);
      else if (a > v.ay) quad([q(xa, a, 0), q(xb, a, 0), q(xb, a, P), q(xa, a, P)], side);
      quad([q(xa, a, P), q(xb, a, P), q(xb, b, P), q(xa, b, P)], cap);
    }
  }
  // the mullions over them, full height
  const i0 = Math.max(0, Math.floor((vl - xL) / BAY_W) - 1);
  const i1 = Math.min(HERO.cols, Math.ceil((vr - xL) / BAY_W) + 1);
  for (let i = i0; i <= i1; i++) {
    const xc = xL + i * BAY_W;
    const hw = 0.05 * m;
    const xf = xc - hw > v.ax ? xc - hw : xc + hw < v.ax ? xc + hw : null;
    if (xf !== null) quad([q(xf, y0, 0), q(xf, y0, P), q(xf, y1, P), q(xf, y1, 0)], side);
    quad([q(xc - hw, y0, P), q(xc + hw, y0, P), q(xc + hw, y1, P), q(xc - hw, y1, P)], cap);
    const xe = xc < v.ax ? xc + hw : xc - hw;
    const e = 0.008 * m;
    quad([q(xe - e, y0, P), q(xe + e, y0, P), q(xe + e, y1, P), q(xe - e, y1, P)], edge);
  }
}

/** The Man turning from his desk and running off to the left along the aisle (in the plane he
 *  is drawn in by the caller): a step back, then a run that leaves the window and crosses the next. */
function runner(F: Frame, x0: number, floorY: number, t: number): void {
  const h = (MAN_DESK.h / 210) * M;
  const g = gaitAt(t, {t0: ST.run, x0, h, heads: MAN_DESK.heads, dir: -1, onBeat: true,
    keys: [[ST.run, 0], [ST.run + 0.12, 60], [ST.run + 0.5, 520]]});
  const turn = win(t, ST.turn, ST.run + 0.15);
  person(F, MAN_DESK, {x: g.x, y: floorY, h, yaw: lerp(0.35, -Math.PI / 2 - 0.35, turn), pose: over(g.pose, {lean: g.pose.lean + 0.1 * turn}, 1),
    t, sway: g.sway, face: {...FACES.determined, open: 1}});
}
