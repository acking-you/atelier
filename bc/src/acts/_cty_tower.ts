/**
 * The bridge's towers (236.416 to 247.50): helpers of a4_city.
 *
 *   towerShot  236.416  from the Man at his office window (overtime, the cold takeaway beside the
 *                       keyboard) the camera pulls back through the glass until his tower is a grid of
 *                       lit windows, each with a figure at a desk, tower after tower the same. A dolly,
 *                       not a zoom: each row of towers stands at its own distance and shrinks by it.
 *   overtime(G)         the same picture at the shot's first frame, for the panel that grows into it
 *   gridShot   243.14   LRC 51: one wall of identical windows; in screentone they become rows of
 *                       identical little figures, then windows again on the hit (246.97)
 */
import {Cam, Frame} from '../kit/frame';
import {LB_BOT, LB_TOP, Pt, TAU, W, canvas, clamp, css, ctx2d, hex, lerp, mix, rnd, smoother} from '../kit/core';
import {FACES, Pose, Spec, blend, blendFace, bodyOf, commuter, gaitAt, idle, over, person, typingAt} from '../kit/people';
import {ROOM_LIGHTS} from '../kit/sets/interiors';
import {C, Rect, emit, glowAt} from '../kit/sets/paint';
import {skyline, tower} from '../kit/sets/city';
import {sky, world} from '../kit/world';
import {screentone} from '../kit/fx';
import type {Clock} from '../film/shots';
import {CITY_NIGHT, MAN_DESK, win} from './_cty_common';

const LENS = 1500; // px per metre at 1 m
const M = 100;
// the Man's tower: 34 floors of 13 glass bays; his window is column 6, floor 9 from the top
const HERO = {seed: 2, floors: 34, cols: 13, bay: 2.6, floorH: 3.6, i: 6, j: 9};
const HERO_H = (HERO.floors * HERO.floorH + 1.5) * M;
const winRect = (i: number, j: number): Rect => ({
  x: 0.6 * M + i * HERO.bay * M + 0.06 * M,
  y: -HERO_H + 1.5 * M + j * HERO.floorH * M + 0.35 * M,
  w: HERO.bay * M - 0.12 * M,
  h: HERO.floorH * M - 0.9 * M,
});
const HW = winRect(HERO.i, HERO.j);
const HX = HW.x + HW.w / 2;
const HY = HW.y + HW.h / 2;

/** The office seen through the glass at night (the room's own light: cool tubes). */
const OFFICE_IN = {...ROOM_LIGHTS.office, key: hex('#E2EEF8'), shade: hex('#3A4664'), front: 0.65, sunX: 0.3};

// the camera: distance from the hero facade (m) and the axis point, through the shot
const T0 = 236.416;
const T_PULL0 = 237.2;
const T_PULL1 = 242.85;
const C0 = 5.0;
const C1 = 150;
function camAt(t: number): {C: number; x: number; y: number} {
  const u = smoother(clamp((t - T_PULL0) / (T_PULL1 - T_PULL0)));
  const C = Math.exp(lerp(Math.log(C0), Math.log(C1), u));
  // the axis drifts up a little as it pulls away, so the crowns come into the frame at the end
  return {C, x: HX + 40 * u, y: lerp(HY, -9050, smoother(clamp((t - T_PULL0 - 1.2) / (T_PULL1 - T_PULL0 - 1.2))))};
}

interface Row {D: number; seed: number; x0: number; x1: number; floors: number; lit: number}
// rows of towers behind the Man's: distance behind its facade (m), seeds, how high and how lit
const ROWS: Row[] = [
  {D: 330, seed: 31, x0: -60000, x1: 60000, floors: 40, lit: 0.62},
  {D: 170, seed: 32, x0: -36000, x1: 40000, floors: 36, lit: 0.7},
  {D: 75, seed: 33, x0: -22000, x1: 26000, floors: 30, lit: 0.78},
];

export function towerShot(F: Frame, s: Clock): void {
  drawTowers(F, F.t, camAt(F.t));
  void s;
}

/** The panel's picture: the shot's first frame (the camera held on his window), live people. */
export function overtime(G: Frame): void {
  drawTowers(G, G.t, camAt(T0));
}

/** 256.42 to 259.05: back at his window from outside, a little closer, pushing in: he has seen the
 *  Boy; he stands up (the chair rolls back), turns and runs off along the aisle; his neighbours go
 *  on typing on the beat. The drop (259.05) cuts to the overpass. */
export function standsShot(F: Frame, s: Clock): void {
  const u = smoother(clamp((F.t - ST.see) / (259.05 - ST.see)));
  drawTowers(F, F.t, {C: lerp(5.2, 4.5, u), x: HX - lerp(40, 110, u), y: HY - 10});
  void s;
}

/** The Man's times in the stands shot. */
const ST = {see: 256.42, lean: 257.0, up: 257.53, turn: 258.08, run: 258.5};

function drawTowers(F: Frame, t: number, cam: {C: number; x: number; y: number}): void {
  F.light = CITY_NIGHT;
  F.post.vignette = 0.5;
  F.post.grain = 0.04;
  world(F, {hor: 560});
  F.cam = new Cam();
  sky(F, {stars: 0.15});
  const zoomAt = (D: number) => LENS / (cam.C + D) / M;
  for (const r of ROWS) {
    F.cam = Cam.at(cam.x, cam.y, zoomAt(r.D));
    F.layer(1, () => skyline(F, r.x0, r.x1, 0, {m: M, seed: r.seed, floors: r.floors, lit: r.lit, gap: 9, warm: 0.12, dim: 0.12, fig: 0.85,
      kind: 'glass'}));
  }
  F.cam = Cam.at(cam.x, cam.y, zoomAt(0));
  F.layer(1, () => {
    skyline(F, -16000, -1100, 0, {m: M, seed: 41, floors: 32, lit: 0.8, gap: 11, warm: 0.05, dim: 0.06, fig: 0.95, kind: 'glass'});
    skyline(F, 4700, 20000, 0, {m: M, seed: 42, floors: 32, lit: 0.8, gap: 11, warm: 0.05, dim: 0.06, fig: 0.95, kind: 'glass'});
    const near = (i: number, j: number) => Math.abs(i - HERO.i) + Math.abs(j - HERO.j) <= 1;
    const lit = (i: number, j: number) => (near(i, j) || rnd(i * 977 + j * 131, 77) < 0.9 ? 1 : 0);
    tower(F, 0, 0, {m: M, seed: HERO.seed, floors: HERO.floors, cols: HERO.cols, bay: HERO.bay, floorH: HERO.floorH, kind: 'glass',
      lit, warm: 0, dim: 0.03, blinds: 0.08, fig: (i, j) => (i === HERO.i && j === HERO.j ? 0 : 1), crown: true});
    // close to the glass the windows are rooms: painted interiors with someone at each desk, his
    // with the takeaway going cold; they hand over to the tower's own windows as they shrink
    const px = F.px();
    const hPx = HW.h * px;
    if (hPx > 20) {
      const [vl, vt, vr, vb] = F.view(1, 10);
      for (let j = 0; j < HERO.floors; j++) for (let i = 0; i < HERO.cols; i++) {
        const r = winRect(i, j);
        if (r.x > vr || r.x + r.w < vl || r.y > vb || r.y + r.h < vt) continue;
        const man = i === HERO.i && j === HERO.j;
        if (!man && lit(i, j) < 0.5) continue;
        const a = man ? clamp((hPx - 20) / 30) : clamp((hPx - 140) / 110);
        if (a <= 0.01) continue;
        officeCell(F, r, i * 37 + j * 11, t, man, a, {ax: cam.x, ay: cam.y, C: cam.C}, i, j);
      }
    }
  });
}

/** The camera as an office cell needs it: the axis point on the facade and the distance (m). */
interface View {ax: number; ay: number; C: number}

/** One lit office window from outside, close: the open-plan floor behind the glass in its own cool
 *  light, drawn in depth (each plane at D metres behind the glass is scaled about the camera's axis
 *  by C / (C + D), so the room's perspective changes as the camera pulls back). A worker sits side on
 *  at a desk that runs along the window, typing on the beat, the monitor's glow on the face; rows of
 *  desks and tubes go back into the room. The Man's desk has the takeaway gone cold. */
function officeCell(F: Frame, r: Rect, seed: number, t: number, man: boolean, alpha: number, v: View, ci = -1, cj = -1): void {
  const c = F.ctx;
  const L = F.light;
  const m = M;
  const floorY = r.y + r.h + 0.35 * m; // the sill is 0.35 m above the floor
  const ceilY = floorY - 2.95 * m;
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
  const quad = (a: Pt, b: Pt, cc: Pt, d: Pt, fill: string | CanvasGradient) => {
    c.fillStyle = fill;
    c.beginPath();
    c.moveTo(a[0], a[1]);
    c.lineTo(b[0], b[1]);
    c.lineTo(cc[0], cc[1]);
    c.lineTo(d[0], d[1]);
    c.closePath();
    c.fill();
  };
  /** A horizontal plane at height y between depths D0 and D1. */
  const plane = (x0: number, x1: number, y: number, D0: number, D1: number, fill: string | CanvasGradient) =>
    quad(q(x0, y, D0), q(x1, y, D0), q(x1, y, D1), q(x0, y, D1), fill);
  const flip = man ? 1 : rnd(seed, 1) < 0.55 ? 1 : -1; // which way the worker faces along the window
  const X0 = r.x - 4 * m;
  const X1 = r.x + r.w + 4 * m;
  const DB = 8; // the back wall
  c.save();
  c.beginPath();
  c.rect(r.x, r.y, r.w, r.h);
  c.clip();
  c.globalAlpha = alpha;
  F.light = OFFICE_IN;
  const room = emit(F, hex('#DCEAF2'));
  const deep = hex('#1C2436');
  const tone = (k: number, a = 1) => css(mix(room, deep, k), a);
  // the back wall (a door, a whiteboard of marks), the ceiling bright near the tubes, the carpet
  at(DB, () => {
    c.fillStyle = tone(0.58);
    c.fillRect(X0, ceilY, X1 - X0, floorY - ceilY);
    c.fillStyle = tone(0.7);
    c.fillRect(X0, floorY - 1.0 * m, X1 - X0, 1.0 * m);
    c.fillStyle = tone(0.75);
    c.fillRect(r.x + r.w * rnd(seed, 2), floorY - 2.1 * m, 0.9 * m, 2.1 * m);
    const wx = r.x + r.w * (0.2 + 0.6 * rnd(seed, 3));
    c.fillStyle = tone(0.3);
    c.fillRect(wx, floorY - 2.0 * m, 1.6 * m, 0.9 * m);
    c.fillStyle = tone(0.7, 0.5);
    for (let k = 0; k < 4; k++) c.fillRect(wx + 0.15 * m, floorY - (1.85 - 0.18 * k) * m, (0.5 + 0.8 * rnd(k, seed + 4)) * m, 0.04 * m);
  });
  const cg = c.createLinearGradient(0, q(0, ceilY, 0)[1], 0, q(0, ceilY, DB)[1]);
  cg.addColorStop(0, tone(0.12));
  cg.addColorStop(1, tone(0.5));
  plane(X0, X1, ceilY, 0, DB, cg);
  const fg = c.createLinearGradient(0, q(0, floorY, DB)[1], 0, q(0, floorY, 0)[1]);
  fg.addColorStop(0, tone(0.72));
  fg.addColorStop(1, tone(0.86));
  plane(X0, X1, floorY, 0, DB, fg);
  // the tubes: three rows going back, each with its pool of light
  for (const [ri, D] of [[0, 1.4], [1, 3.6], [2, 5.8]] as const) {
    for (let k = -1; k <= 1; k++) {
      const xt = r.x + r.w * (0.5 + 0.1 * (rnd(seed + ri, 5) - 0.5)) + k * 3.2 * m;
      plane(xt - 0.65 * m, xt + 0.65 * m, ceilY + 0.02 * m, D - 0.09, D + 0.09, css(mix(room, [1, 1, 1], 0.8)));
      const p = q(xt, ceilY + 0.3 * m, D);
      glowAt(c, p[0], p[1], 1.3 * m * kD(D), room, 0.22 * alpha, 0.5);
    }
  }
  // rows of desks further back: partitions, the glow of screens, a few heads still there
  const sc = emit(F, hex('#A6D2F6'));
  for (const [ri, D] of [[0, 5.4], [1, 3.4]] as const) {
    at(D, () => {
      const top = floorY - 1.12 * m;
      c.fillStyle = tone(0.62 - 0.08 * ri);
      c.fillRect(X0, top, X1 - X0, 0.36 * m);
      c.fillStyle = tone(0.8 - 0.06 * ri);
      c.fillRect(X0, top + 0.36 * m, X1 - X0, 0.76 * m);
      for (let k = 0; k < 7; k++) {
        const x = r.x + (k - 2) * 1.5 * m + 0.8 * m * rnd(k + ri * 9, seed + 6);
        if (rnd(k + ri * 9, seed + 7) < 0.35) continue;
        c.fillStyle = css(sc, 0.8);
        c.fillRect(x, top - 0.36 * m, 0.5 * m, 0.32 * m);
        glowAt(c, x + 0.25 * m, top - 0.2 * m, 0.7 * m, sc, 0.18 * alpha);
        if (rnd(k + ri * 9, seed + 8) < 0.5) {
          c.fillStyle = tone(0.88);
          c.beginPath();
          c.ellipse(x + 0.65 * m, top - 0.12 * m, 0.11 * m, 0.13 * m, 0, 0, TAU);
          c.fill();
          c.fillRect(x + 0.45 * m, top, 0.4 * m, 0.2 * m);
        }
      }
    });
  }
  // the worker's desk runs along the window: its top (seen from a little above), its front edge
  const sx = r.x + r.w * (man ? 0.34 : 0.3 + 0.4 * rnd(seed, 9)) + (flip < 0 ? 0.3 * m : 0);
  const deskY = floorY - 0.74 * m;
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
  // the monitor side on, on its stand: its screen faces the worker, so only a sliver of light shows
  const mx = sx + flip * 0.86 * m;
  const scr = emit(F, hex('#BFE0FF'));
  at(0.9, () => {
    c.fillStyle = css(hex('#20242E'));
    c.fillRect(mx - 0.03 * m, deskY - 0.16 * m, 0.06 * m, 0.16 * m);
    c.fillRect(mx - 0.14 * m, deskY - 0.02 * m, 0.28 * m, 0.02 * m);
  });
  quad(q(mx, deskY - 0.13 * m, 0.62), q(mx, deskY - 0.13 * m, 1.18), q(mx, deskY - 0.5 * m, 1.18), q(mx, deskY - 0.5 * m, 0.62),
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
    const bx = sx - flip * 0.3 * m + roll;
    c.fillStyle = css(hex('#262A34'));
    c.beginPath();
    c.roundRect(bx - 0.07 * m, seatY - 0.62 * m, 0.14 * m, 0.6 * m, 0.05 * m);
    c.fill();
    c.fillRect(sx + roll - 0.28 * m, seatY, 0.56 * m, 0.07 * m);
    c.fillRect(sx + roll - 0.025 * m, seatY + 0.07 * m, 0.05 * m, 0.34 * m);
    c.fillRect(sx + roll - 0.3 * m, floorY - 0.06 * m, 0.6 * m, 0.04 * m);
    if (empty) {
      // a jacket left over the chair's back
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
      c.fillStyle = css(mix(hex(rnd(seed, 13) < 0.5 ? '#E8E4DA' : '#C84A3A'), deep, 0.3));
      c.fillRect(cx, deskY - 0.11 * m, 0.08 * m, 0.11 * m);
    }
  });
  F.light = L;
  // the glass: the city's lights faint in it, a soft sheen
  c.globalCompositeOperation = 'screen';
  c.fillStyle = css(L.upper, 0.18);
  c.beginPath();
  c.moveTo(r.x + r.w * 0.62, r.y);
  c.lineTo(r.x + r.w * 0.86, r.y);
  c.lineTo(r.x + r.w * 0.4, r.y + r.h);
  c.lineTo(r.x + r.w * 0.16, r.y + r.h);
  c.fill();
  for (let k = 0; k < 6; k++) {
    glowAt(c, r.x + r.w * rnd(k, seed + 5), r.y + r.h * rnd(k, seed + 6), 0.06 * m, hex('#FFD9A0'), 0.25);
  }
  c.restore();
}

// ---- the grid: windows into identical figures --------------------------------------------------------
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

const BAY = 2.6 * M;
const FLOOR = 3.6 * M;
const G_T0 = 243.14;
const G_TONE: [number, number] = [243.62, 244.2]; // the colour drains, the screentone comes in
const G_SAME = 244.198; // the ripple starts: window by window the worker becomes the same figure
const G_BARE = 245.301; // the facade falls away: rows of identical figures at one long desk
const G_BACK = 246.967; // windows again, in colour
const QUARTER = 0.5556 / 4;

/** When the worker in window (i, j) becomes the same figure: a ripple out from the centre on the
 *  quarter beats. */
const sameAt = (i: number, j: number): number =>
  G_SAME + Math.round((0.85 * clamp(Math.hypot(i, j * 1.5) / 7)) / QUARTER) * QUARTER;

/** A worker side on at a desk in the bay cell whose top-left is (x, y) (world units): the chair
 *  behind, the desk running forward to the next cell's chair (cells side by side make one long
 *  row), the monitor side on with a sliver of its light, typing on the beat. Flat, no depth. */
function deskWorker(G: Frame, x: number, y: number, spec: Spec, t: number, seed: number): void {
  const c = G.ctx;
  const m = M;
  const floorY = y + 3.4 * m;
  const deskY = floorY - 0.74 * m;
  const seatY = floorY - 0.47 * m;
  const sx = x + 0.75 * m;
  const deep = hex('#1C2436');
  const desk = mix(hex('#D4D2CC'), deep, 0.3);
  const scr = emit(G, hex('#BFE0FF'));
  c.fillStyle = css(hex('#262A34'));
  c.beginPath();
  c.roundRect(sx - 0.37 * m, seatY - 0.62 * m, 0.14 * m, 0.6 * m, 0.05 * m);
  c.fill();
  c.fillRect(sx - 0.28 * m, seatY, 0.56 * m, 0.07 * m);
  c.fillRect(sx - 0.025 * m, seatY + 0.07 * m, 0.05 * m, 0.34 * m);
  c.fillRect(sx - 0.3 * m, floorY - 0.06 * m, 0.6 * m, 0.04 * m);
  const d0 = sx + 0.25 * m;
  const d1 = x + BAY + 0.3 * m;
  c.fillStyle = css(emit(G, desk));
  c.fillRect(d0, deskY, d1 - d0, 0.05 * m);
  c.fillStyle = css(mix(desk, deep, 0.6));
  c.fillRect(d0 + 0.05 * m, deskY + 0.05 * m, 0.05 * m, 0.69 * m);
  c.fillRect(d1 - 0.1 * m, deskY + 0.05 * m, 0.05 * m, 0.69 * m);
  const mx = sx + 0.86 * m;
  c.fillStyle = css(hex('#1A1E28'));
  c.fillRect(mx - 0.03 * m, deskY - 0.16 * m, 0.06 * m, 0.16 * m);
  c.fillRect(mx - 0.14 * m, deskY - 0.02 * m, 0.28 * m, 0.02 * m);
  c.fillRect(mx - 0.035 * m, deskY - 0.52 * m, 0.07 * m, 0.38 * m);
  c.fillStyle = css(scr, 0.9);
  c.fillRect(mx - 0.065 * m, deskY - 0.5 * m, 0.03 * m, 0.34 * m);
  glowAt(c, mx - 0.25 * m, deskY - 0.3 * m, 0.8 * m, scr, 0.3);
  const h = (spec.h / 210) * m;
  const yaw = Math.PI / 2 - 0.42;
  const key: Pt = [sx + 0.4 * m, deskY - 0.03 * m];
  c.fillStyle = css(hex('#2C303A'));
  c.fillRect(key[0] - 0.13 * m, deskY - 0.025 * m, 0.26 * m, 0.025 * m);
  const pose = typingAt(bodyOf(spec.heads, h, spec.build ?? 1, spec.headScale ?? 1), t, sx, seatY, yaw, key, seed);
  const a = person(G, spec, {x: sx, y: seatY, h, yaw, pose, t, face: FACES.tired, look: [0.15, 0.3], blinks: false});
  glowAt(c, a.head[0] + a.R * 0.6, a.head[1] + a.R * 0.3, a.R * 2.2, scr, 0.3);
}

// sprites of one cell's worker, re-rendered each frame at the size they are shown, then stamped
const SPRITES: Array<OffscreenCanvas | HTMLCanvasElement> = [];
const SPR_Y0 = 1.55 * M; // the part of the bay cell a sprite covers (from its top)
const SPR_H = 1.95 * M;

function workerSprite(F: Frame, k: number, spec: Spec, seed: number, zoom: number): {img: OffscreenCanvas | HTMLCanvasElement; w: number; h: number} {
  const dev = Math.abs(F.base.a) || 1;
  const w = (BAY + 0.6 * M) * zoom;
  const h = SPR_H * zoom;
  const dw = Math.ceil(w * dev);
  const dh = Math.ceil(h * dev);
  let img = SPRITES[k];
  if (!img || img.width < dw || img.height < dh) {
    img = canvas(Math.max(dw, img?.width ?? 0), Math.max(dh, img?.height ?? 0));
    SPRITES[k] = img;
  }
  const g = ctx2d(img);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, img.width, img.height);
  g.setTransform(dev, 0, 0, dev, 0, 0);
  const G = new Frame(g, F.t, F.frameIndex);
  G.light = OFFICE_IN;
  // the cell's top-left at world (0, -SPR_Y0) lands on the sprite's top-left
  G.cam = Cam.at(0, SPR_Y0, zoom, 0, 0);
  G.layer(1, () => deskWorker(G, 0, 0, spec, F.t, seed));
  return {img, w: dw, h: dh};
}

export function gridShot(F: Frame, s: Clock): void {
  const t = F.t;
  const c = F.ctx;
  F.light = CITY_NIGHT;
  F.post.vignette = 0.45;
  F.post.grain = 0.04;
  const back = t >= G_BACK;
  const tone = back ? 0 : win(t, G_TONE[0], G_TONE[1]);
  const bare = !back && t >= G_BARE ? 1 : 0; // a snap on the onset (declared in a4_city's CUTS)
  F.post.sat = 1 - tone;
  // the camera: a slow push on the windows, then a pull back as the rows multiply; held after
  const z0 = 1.05;
  const zoom = t < G_BARE ? z0 * lerp(1, 1.07, smoother(clamp((t - G_T0) / (G_BARE - G_T0)))) :
    z0 * 1.07 * Math.exp(Math.log(0.5 / 1.07) * smoother(clamp((t - G_BARE) / (G_BACK - G_BARE - 0.1))));
  const drift = back ? (t - G_BACK) * 60 : 0;
  F.cam = Cam.at(BAY * 0.5 + drift, FLOOR * 0.62, zoom).shake(t, 1.5, 4);
  world(F, {hor: 560});
  sky(F, {stars: 0});
  const [vl, vt, vr, vb] = F.view(1, 20);
  const i0 = Math.floor(vl / BAY) - 1;
  const i1 = Math.ceil(vr / BAY);
  const j0 = Math.floor(vt / FLOOR) - 1;
  const j1 = Math.ceil(vb / FLOOR);
  // the sprites: six different workers, and the one they all become
  const POOL = 6;
  const pool = Array.from({length: POOL}, (_, k) => (t < G_SAME + 1.2 || back ? workerSprite(F, k, commuter(300 + k * 7, 3), k * 13, zoom) : null));
  const same = !back && t >= G_SAME ? workerSprite(F, POOL, MAN_DESK, 5, zoom) : null;
  const facade = F.tone(hex('#2A3350'), 1, 0.4);
  const paper = mix(hex('#E8E4DA'), hex('#C8C6C2'), 0.2);
  F.layer(1, () => {
    // the night facade (or, bare, the paper the rows sit on)
    c.fillStyle = css(mix(facade, paper, bare));
    c.fillRect(vl, vt, vr - vl, vb - vt);
    const room = emit(F, hex('#DCEAF2'));
    const deep = hex('#1C2436');
    const wg = c.createLinearGradient(0, 0, 0, 2.7 * M);
    wg.addColorStop(0, css(mix(room, deep, 0.08)));
    wg.addColorStop(0.3, css(mix(room, deep, 0.35)));
    wg.addColorStop(1, css(mix(room, deep, 0.62)));
    for (let j = j0; j <= j1; j++) {
      for (let i = i0; i <= i1; i++) {
        const x = i * BAY;
        const y = j * FLOOR;
        const sw = sameAt(i, j);
        const isSame = same !== null && t >= sw;
        const dark = !isSame && rnd(i * 977 + j * 131, 78) < 0.07;
        // the room behind the glass (gone when the facade falls away)
        if (bare < 1) {
          c.save();
          c.globalAlpha = 1 - bare;
          c.translate(x + 0.06 * M, y + 0.35 * M);
          if (dark) {
            c.fillStyle = css(mix(facade, deep, 0.4));
            c.fillRect(0, 0, 2.48 * M, 2.7 * M);
          } else {
            c.fillStyle = wg;
            c.fillRect(0, 0, 2.48 * M, 2.7 * M);
            c.fillStyle = css(mix(room, [1, 1, 1], 0.8));
            c.fillRect(0.3 * M, 0.12 * M, 1.9 * M, 0.04 * M);
            c.fillStyle = css(mix(room, deep, 0.66));
            c.fillRect(0, 1.62 * M, 2.48 * M, 0.3 * M);
            const scr = emit(F, hex('#A6D2F6'));
            c.fillStyle = css(scr, 0.8);
            for (let k = 0; k < 2; k++) c.fillRect((0.2 + 1.2 * k + 0.5 * rnd(i + k, j + 31)) * M, 1.38 * M, 0.42 * M, 0.24 * M);
          }
          c.restore();
        }
        if (dark) continue;
        // the worker: one of the pool (some mirrored), or the same figure as everyone else
        const spr = isSame ? same : pool[Math.floor(rnd(i * 31 + j * 7, 79) * POOL)];
        if (!spr) continue;
        const flip = !isSame && rnd(i * 13 + j * 17, 80) < 0.45;
        const sx = x - 0.3 * M;
        const sy = y + SPR_Y0;
        c.save();
        if (bare < 0.99) {
          // inside its window (the bare rows are not clipped: their desks run on into each other)
          c.beginPath();
          c.rect(x + 0.06 * M - (bare > 0 ? BAY : 0) * bare, y + 0.35 * M, 2.48 * M + 2 * BAY * bare, 2.7 * M + FLOOR * bare);
          c.clip();
        }
        if (flip) {
          c.translate(x + BAY / 2, 0);
          c.scale(-1, 1);
          c.translate(-(x + BAY / 2), 0);
        }
        c.drawImage(spr.img as CanvasImageSource, 0, 0, spr.w, spr.h, sx, sy, BAY + 0.6 * M, SPR_H);
        c.restore();
        if (bare > 0) {
          // the bare rows: the floor line each row sits on
          c.fillStyle = css(F.ink(paper, 0.7), bare);
          c.fillRect(x - 1, y + 3.4 * M, BAY + 2, Math.max(1.2 / F.px(), 0.03 * M));
        }
      }
    }
    // the facade over the rooms: spandrels between the floors, mullions between the bays, a sheen
    if (bare < 1) {
      c.save();
      c.globalAlpha = 1 - bare;
      c.fillStyle = css(facade);
      for (let j = j0; j <= j1; j++) c.fillRect(vl, j * FLOOR + 3.05 * M, vr - vl, 0.9 * M);
      for (let i = i0; i <= i1; i++) c.fillRect(i * BAY - 0.06 * M, vt, 0.12 * M, vb - vt);
      c.fillStyle = css(mix(facade, [1, 1, 1], 0.12));
      for (let j = j0; j <= j1; j++) c.fillRect(vl, j * FLOOR + 3.05 * M, vr - vl, 0.04 * M);
      c.globalCompositeOperation = 'screen';
      c.fillStyle = css(F.light.upper, 0.12);
      for (let k = -2; k < 6; k++) {
        const x = vl + (vr - vl) * (k / 4 + 0.13 * rnd(k, 81));
        c.beginPath();
        c.moveTo(x, vt);
        c.lineTo(x + 3 * M, vt);
        c.lineTo(x - 2 * M, vb);
        c.lineTo(x - 5 * M, vb);
        c.fill();
      }
      c.restore();
    }
  });
  // the screentone moment
  if (tone > 0) screentone(F, [0, LB_TOP, W, LB_BOT], 0.32 * tone, 6);
  void s;
}
