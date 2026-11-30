/**
 * Part 2 helpers (sch): the arrival in the county town and the three pain panels.
 *
 *   arrive      71.45 - 74.19  the bus station, low and close: the minibus brakes in from the left and
 *                              settles, dust rolls on; the Teen (13) steps down and looks round
 *   (the street, 74.19 - 77.77, is _sch_street.ts)
 *   panelsShot  77.77 - 82.59  three screentone panels on paper (78.64, 80.86, 81.70)
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {CX, CY, Pt, TAU, W, clamp, css, easeOut, hex, keys, lerp, mix, ramp, rnd, shade, smooth} from '../kit/core';
import type {Clock} from '../film/shots';
import {clouds, range, sky, world} from '../kit/world';
import {FACES, blendFace, commuter, hero, idle, over, person, pose} from '../kit/people';
import {bedroll} from '../kit/people/props';
import {panels} from '../kit/fx';
import {C, face, surf} from '../kit/sets/paint';
import {marks, road, wire} from '../kit/sets/build';
import {busStation, townStreet} from '../kit/sets/town';
import {teachingBuilding} from '../kit/sets/school';
import {bus} from '../kit/sets/vehicles';
import {stopGo} from '../kit/sets/motion';
import type {Move} from '../kit/sets/motion';

/** The arrival's morning: the street's low warm sun, beyond the station on the right, so the bus and
 *  the hall throw long cool shade toward us and the town ahead glows. */
export const ARRIVAL: Light = {...LIGHTS.morning, sunX: 0.88, sunAlt: 330, sunA: 0.06, glowA: 0.7, glowR: 1000,
  glow: hex('#FFD3A2'), front: 0.3, warm: 0.12, rimA: 0.8, key: hex('#FFCC90'), fog: hex('#C6D8EA'), fogMax: 0.75};
/** The town ahead, nearer the sun: its haze warms and its fronts take most of the key. */
const TOWN_A: Light = {...ARRIVAL, front: 0.62, fog: mix(hex('#C6D8EA'), hex('#FFE2BC'), 0.45)};
/** In the bus's shade: the key is gone; a cool fill and a faint rim. */
const SHADE_A: Light = {...ARRIVAL, key: mix(ARRIVAL.shade, ARRIVAL.key, 0.3), rimA: 0.1};

const TEEN13 = hero(13);
// the minibus glides in from the left (the village bus left to the right) and stops on the beat
const T_STOP = 72.53;
const V_IN = 1300;
const DEC = 1200;
const BUS_X = 820;
const Y_BUS = 905;
const X_LAND = BUS_X + 325; // where he lands, in front of the door
// the low lens: the horizon at screen Y_H (his chest), ground lines G_PX screen px apart per unit of
// parallax; every layer's ground is set from the lens at rest (Z0, CX0, CY0)
const Z0 = 0.8;
const Y_H = 750;
const G_PX = 112;
const SX_LAND = 860;
const CX0 = X_LAND - (SX_LAND - CX) / Z0;
const CY0 = Y_BUS - (Y_H + G_PX - CY) / Z0;
/** Layer units per metre at parallax p (the bus, m 205, is at 1). */
const MP = 208;
/** Layer y at parallax p that the lens at rest shows at screen y sy. */
const ly = (p: number, sy: number): number => (sy - CY) / Math.pow(Z0, p) + CY + (CY0 - CY) * p;
/** Layer x at parallax p that the lens at rest shows at screen x sx. */
const lx = (p: number, sx: number): number => (sx - CX) / Math.pow(Z0, p) + CX + (CX0 - CX) * p;
/** Layer y of the ground at parallax p. */
const gy = (p: number): number => ly(p, Y_H + G_PX * p);

/** The bus: braking at DEC to a stop at T_STOP; after it the pitch of the braking rocks out on the
 *  springs (a continuous stand-in for the deceleration, so the nose does not snap up). */
function busAt(t: number): Move {
  const m = stopGo(t, {x: BUS_X, tArrive: T_STOP, tLeave: 1e9, v: V_IN, decel: DEC});
  const s = t - T_STOP;
  return s < 0 ? m : {x: m.x, v: 0, a: -DEC * Math.cos(9 * s) * Math.exp(-2.6 * s)};
}

/** The lens pans with the braking bus at a third of its pace and settles just after it; then a slow push in
 *  on him (his landing spot holds still on screen) and, as he looks toward the town, a drift right. */
function lens(t: number): Cam {
  const follow = 0.35 * (busAt(t - 0.15).x - BUS_X);
  const drift = keys(t, [[73.7, 0], [74.19, 70]]);
  const z = keys(t, [[72.6, Z0], [74.19, 0.84]]);
  const ay = 780;
  return Cam.at(X_LAND + follow + drift, ay, z, SX_LAND, (ay - CY0) * Z0 + CY);
}

// ---- arrive: the station, low and close ---------------------------------------------------------
export function arrive(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = ARRIVAL;
  world(F, {hor: Y_H, g: G_PX + CY0 - CY, season: 'summer', wind: 0.2});
  F.cam = lens(t);
  sky(F, {p: 0.03});
  clouds(F, {p: 0.04, kind: 'cumulus', n: 3, y0: 110, y1: 380, size: 1.05, tower: 0.35, seed: 21});
  range(F, 0.06, {height: 60, seed: 8, mist: 0.8});
  // the town beyond the station, in the sun and the haze
  F.light = TOWN_A;
  F.layer(0.2, () => {
    road(F, F.ctx, -3000, 7000, gy(0.2), gy(0.2) + 400, {kind: 'asphalt', m: 41, seed: 2});
    townStreet(F, -2600, 5600, gy(0.2), {m: 41, seed: 31, scooters: 0, lamps: false, pavement: false});
  });
  F.light = ARRIVAL;
  // the station hall across the bays, its sign against the sky; two people wait under its canopy
  F.layer(0.33, () => {
    const m = 66;
    road(F, F.ctx, -3000, 7000, gy(0.33), gy(0.33) + 400, {kind: 'concrete', m, seed: 4});
    const st = busStation(F, lx(0.33, 1380) - 26 * m, gy(0.33), {m});
    hallRim(F, lx(0.33, 1380), gy(0.33) - 8 * m, gy(0.33), st.sign, m);
    waiting(F, t, m);
  });
  F.layer(0.55, () => skyWires(F));
  F.layer(0.6, () => {
    road(F, F.ctx, -3000, 7000, gy(0.6), gy(0.6) + 500, {kind: 'concrete', m: 123, seed: 5});
    hallShade(F);
  });
  F.layer(1, () => {
    road(F, F.ctx, -3000, 7000, Y_BUS, 1500, {kind: 'concrete', m: 130, seed: 7});
    const mv = busAt(t);
    busShade(F, mv.x);
    const door = ramp(t, 72.56, 72.86);
    const b = bus(F, mv.x, Y_BUS, mv, {kind: 'minibus', m: 205, door, settle: t >= T_STOP ? t - T_STOP : undefined,
      luggage: true, passengers: 0.5, seed: 3, dust: 0.55, dir: 1});
    dustCloud(F, t);
    F.light = SHADE_A;
    teenArrives(F, t, b.step, b.door);
    F.light = ARRIVAL;
  });
  F.layer(1.3, () => nearSign(F));
  F.post.vignette = 0.3;
  void s;
}

/** The warm edge of the low sun beyond the hall: along its roofline, down its right end, and along
 *  the top and right of its sign. */
function hallRim(F: Frame, xR: number, yTop: number, yG: number, sign: {x: number; y: number; w: number; h: number},
  m: number): void {
  const c = F.ctx;
  const col = mix(F.light.key, hex('#FFFFFF'), 0.25);
  const w = 0.07 * m;
  c.fillStyle = css(col, 0.55);
  c.fillRect(xR - 26 * m, yTop, 26 * m, w);
  c.fillRect(sign.x - 0.08 * m, sign.y - 0.08 * m, sign.w + 0.16 * m, w);
  c.fillStyle = css(col, 0.7);
  c.fillRect(sign.x + sign.w + 0.08 * m - w, sign.y - 0.08 * m, w, sign.h + 0.16 * m);
  const g = c.createLinearGradient(xR - 0.5 * m, 0, xR, 0);
  g.addColorStop(0, css(col, 0));
  g.addColorStop(1, css(col, 0.6));
  c.fillStyle = g;
  c.fillRect(xR - 0.5 * m, yTop, 0.5 * m, yG - yTop - 4.6 * m);
}

const WAITING = [commuter(4, 17), commuter(9, 17)];
/** Two people waiting under the canopy to the right of the bus, in the hall's shade: one with a bag,
 *  one turning to look at the bus as it comes in. */
function waiting(F: Frame, t: number, m: number): void {
  const yG = gy(0.33);
  for (let i = 0; i < 2; i++) {
    const sp = WAITING[i];
    const x = lx(0.33, i === 0 ? 1205 : 1290);
    const turn = i === 1 ? keys(t, [[71.6, 0.5], [72.3, -0.4]]) : 0;
    const P = over(idle(t, 11 + i * 5, 0.6), i === 0 ? {lS: 0.15, lE: 0.5} : {turn, lS: -0.2, rS: -0.2, lE: 0.9, rE: 0.9});
    person(F, sp, {x, y: yG + 6, h: (sp.h * m) / 210, yaw: i === 0 ? -0.5 : 0.6, pose: P, face: FACES.neutral, t,
      look: [turn * 0.6, 0]});
  }
}

/** The hall's shade on the yard behind the bus: its right end throws the edge down and left. */
function hallShade(F: Frame): void {
  const c = F.ctx;
  const y0 = gy(0.6) - 40;
  const y1 = y0 + 700;
  const x0 = lx(0.6, 1380 - (gy(0.6) - gy(0.33)) * 0);
  c.save();
  c.globalCompositeOperation = 'multiply';
  c.fillStyle = css(mix(ARRIVAL.shade, hex('#FFFFFF'), 0.6));
  for (const k of [-1, 0, 1]) {
    c.beginPath();
    c.moveTo(-4000, y0);
    c.lineTo(x0 - 40, y0);
    c.lineTo(x0 - 40 - 700 / 0.35 + k * 60, y1);
    c.lineTo(-4000, y1);
    c.closePath();
    c.fill();
  }
  c.restore();
}

/** Three wires sagging across the sky from a pole off the top right, over the hall. */
function skyWires(F: Frame): void {
  for (let i = 0; i < 3; i++) {
    const a: Pt = [lx(0.55, 2150), ly(0.55, 96 + i * 30)];
    const b: Pt = [lx(0.55, -420), ly(0.55, 262 + i * 40)];
    wire(F, F.ctx, a, b, 130 + i * 22, {w: 2.1, alpha: 0.6});
  }
}

/** The bus's long cool shade, thrown toward us and left by the sun beyond it: sharp at the wheels,
 *  softer toward us (three nested multiplies whose near corners spread). */
function busShade(F: Frame, xb: number): void {
  const c = F.ctx;
  const nose = xb + 630;
  c.save();
  c.globalCompositeOperation = 'multiply';
  c.fillStyle = css(mix(ARRIVAL.shade, hex('#FFFFFF'), 0.62));
  for (const k of [-1, 0, 1]) {
    c.beginPath();
    c.moveTo(-4000, Y_BUS - 4);
    c.lineTo(nose, Y_BUS - 4);
    c.lineTo(nose - (1280 - Y_BUS) / 0.35 + k * 90, 1280);
    c.lineTo(-4000, 1280);
    c.closePath();
    c.fill();
  }
  c.restore();
}

/** The dust the braking raised, rolling on forward past the wheels and thinning (closed form in t);
 *  where it drifts out past the nose into the sun it lights up warm. */
function dustCloud(F: Frame, t: number): void {
  const u = t - (T_STOP - 0.35);
  if (u <= 0 || u > 3.4) return;
  const c = F.ctx;
  const col = surf(F, C('#D9CCB0'), 0.9);
  const lit = mix(col, F.light.key, 0.45);
  for (let i = 0; i < 14; i++) {
    const axle = i < 6 ? BUS_X - 394 : BUS_X + 381;
    const d = 1 - Math.exp(-u * (0.9 + rnd(i, 61) * 0.6));
    const x = axle + (rnd(i, 62) - 0.3) * 170 + d * (140 + rnd(i, 63) * 260);
    const y = Y_BUS - 18 - d * (40 + rnd(i, 64) * 100) + rnd(i, 65) * 22;
    const r = 46 + d * (80 + rnd(i, 66) * 70);
    const a = 0.2 * ramp(u, 0, 0.3) * Math.exp(-u * 0.95) * (0.6 + rnd(i, 67) * 0.4);
    if (a < 0.004) continue;
    c.fillStyle = css(mix(col, lit, clamp((x - BUS_X - 560) / 220)), a);
    c.beginPath();
    c.ellipse(x, y, r * 1.5, r * 0.72, 0, 0, TAU);
    c.fill();
  }
}

/** The near stop sign at the right edge, in the sun (the pan slides it in); its plate faces us in its
 *  own shade with a warm rim, and its long thin shadow reaches back left across the ground. */
function nearSign(F: Frame): void {
  const c = F.ctx;
  const s = MP * 1.3; // layer units per metre
  const x = lx(1.3, 1835);
  const yG = gy(1.3);
  const yP = yG - 2.55 * s;
  const R = 0.32 * s;
  c.save();
  c.globalCompositeOperation = 'multiply';
  c.fillStyle = css(mix(ARRIVAL.shade, hex('#FFFFFF'), 0.35));
  c.beginPath();
  c.moveTo(x - 0.05 * s, yG);
  c.lineTo(x + 0.05 * s, yG);
  c.lineTo(x - 3.4 * s, yG + 0.5 * s);
  c.lineTo(x - 3.75 * s, yG + 0.5 * s);
  c.closePath();
  c.fill();
  c.restore();
  const pole = surf(F, C('#6A727C'), 0.3);
  c.fillStyle = css(shade(pole, -0.12));
  c.fillRect(x - 0.035 * s, yP, 0.07 * s, yG - yP);
  c.fillStyle = css(mix(pole, F.light.key, 0.45));
  c.fillRect(x + 0.01 * s, yP, 0.025 * s, yG - yP);
  const blue = surf(F, C('#2F6DB0'), 0.25);
  c.fillStyle = css(blue);
  c.beginPath();
  c.arc(x, yP, R, 0, TAU);
  c.fill();
  c.fillStyle = css(surf(F, C('#EEF0EE'), 0.3), 0.85);
  c.beginPath();
  c.arc(x, yP, R * 0.76, 0, TAU);
  c.fill();
  c.fillStyle = css(blue);
  c.fillRect(x - R * 0.44, yP - R * 0.24, R * 0.88, R * 0.15);
  c.fillRect(x - R * 0.44, yP + R * 0.09, R * 0.88, R * 0.15);
  c.strokeStyle = css(mix(F.light.key, hex('#FFFFFF'), 0.2), 0.55);
  c.lineWidth = 0.018 * s;
  c.beginPath();
  c.arc(x, yP, R * 0.98, -0.9, 0.6);
  c.stroke();
}

/** The Teen in the doorway, onto the step (on the beat), down to the ground (on the next), both
 *  thumbs in his straps; then he looks left past the bus and up the town to the right. His bedroll is
 *  strapped across the foot of his backpack, as in the street shot. */
function teenArrives(F: Frame, t: number, step: Pt, door: {x: number; y: number; w: number; h: number}): void {
  if (t < 72.68) return;
  const u = t - 72.76;
  const yLand = 931;
  const xDoor = door.x + door.w * 0.5;
  const u1 = smooth(clamp(u / 0.32));
  const u2 = smooth(clamp((u - 0.54) / 0.34));
  const yStep = step[1] + 4;
  const x = lerp(xDoor - 10, xDoor + 10, u1) + (X_LAND - xDoor - 10) * u2;
  const y = lerp(yStep - 34, yStep, u1) + (yLand - yStep) * u2 * u2 - Math.sin(Math.PI * u2) * 14;
  const reach1 = Math.sin(Math.PI * clamp(u / 0.32));
  const reach2 = Math.sin(Math.PI * clamp((u - 0.54) / 0.34));
  const land = u > 0.88 ? Math.exp(-(u - 0.88) * 6) : 0;
  let P = idle(t, 3, 0.8);
  P = over(P, {lH: 0.5 * (reach1 + reach2), lK: 0.6 * (reach1 + reach2), rK: 0.2 * reach2 + 0.5 * land,
    lean: 0.1 * reach2 + 0.12 * land});
  P = over(P, {lK: P.lK + 0.45 * land, lH: P.lH + 0.25 * land, rH: P.rH + 0.25 * land});
  // eyes on his feet down the steps; then left past the bus, then up the town to the right
  const down = 0.25 * (1 - ramp(t, 73.55, 73.75));
  const turn = keys(t, [[73.66, 0], [73.84, -0.5], [73.94, -0.48], [74.12, 0.35]]);
  const look = keys(t, [[73.95, 0], [74.15, -0.22]]);
  P.turn = turn;
  P.tilt += look + down;
  P = over(P, {lS: 0.3, lE: 1.9, lA: 0.2, rS: 0.3, rE: 1.9, rA: 0.2});
  const yaw = keys(t, [[73.9, 0.12], [74.19, 0.45]]);
  const fc = blendFace(blendFace(FACES.neutral, FACES.surprised, ramp(t, 73.72, 73.86) * 0.4),
    FACES.wonder, ramp(t, 73.98, 74.15) * 0.6);
  const c = F.ctx;
  // in the doorway and on the step he shows only through the open door
  const inside = u < 0.54;
  if (inside) {
    c.save();
    c.beginPath();
    c.rect(door.x, door.y - 200, door.w, door.h + 200);
    c.clip();
  }
  person(F, TEEN13, {x, y, h: TEEN13.h, yaw, pose: P, face: fc, t, look: [turn * 0.8, look * 2 - down],
    behind: (a) => bedroll(F, [a.back[0], a.back[1] + a.R * 1.0], a.R * 0.82, 0)});
  if (inside) c.restore();
}

// ---- the panels -------------------------------------------------------------------------------------
const P1: [number, number, number, number] = [150, 168, 700, 918];
const P2: [number, number, number, number] = [748, 168, 1772, 528];
const P3: [number, number, number, number] = [748, 560, 1772, 918];

export function panelsShot(F: Frame, s: Clock): void {
  F.light = LIGHTS.indoor;
  F.post.vignette = 0.15;
  // the page drifts very slightly, like paper on a desk
  panels(F, [
    {rect: P1, tIn: 78.64, from: 'left', tone: 1, tilt: -0.012, draw: rankingBoard},
    {rect: P2, tIn: 80.86, from: 'fade', tone: 0.85, tilt: 0.008, draw: eyeChart},
    {rect: P3, tIn: 81.7, from: 'bottom', tone: 1, tilt: -0.006, draw: hugeBuilding},
  ], {paper: 1});
  void s;
}

/** Panel 1: the ranking board, a long column of bars; the camera runs down it to his row, near the
 *  bottom, and the Teen's head from behind looks up at it. */
function rankingBoard(G: Frame): void {
  const t = G.t;
  G.light = {...LIGHTS.overcast, front: 0.7};
  const scroll = keys(t, [[78.7, 0], [80.3, 1]], (x) => smooth(x));
  G.cam = Cam.at(960, lerp(260, 820, scroll), 1);
  const c = G.ctx;
  G.layer(1, () => {
    c.fillStyle = css(G.tone(C('#D8D4CC'), 1, 0.6));
    c.fillRect(-1000, -1000, 4000, 4000);
    // the board: a red header, then rows of bars (a name mark and a score bar each)
    const bx = 700;
    const bw = 520;
    c.fillStyle = css(G.tone(C('#F4F1EA'), 1, 0.8));
    c.fillRect(bx, -40, bw, 1220);
    c.fillStyle = css(G.tone(C('#C8352B'), 1, 0.8));
    c.fillRect(bx, -40, bw, 90);
    marks(c, bx + 120, -18, bw - 240, 46, css(G.tone(C('#F7E7B0'), 1, 0.9)), 3, 4);
    const rows = 34;
    const mine = 30;
    for (let i = 0; i < rows; i++) {
      const y = 70 + i * 32;
      const ink = css(G.tone(C('#3A3A44'), 1, 0.6), 0.75);
      c.fillStyle = css(G.tone(C('#2A2A30'), 1, 0.6), 0.6);
      c.fillRect(bx + 24, y + 8, 16 + 10 * (i % 3 === 0 ? 1 : 0), 14);
      marks(c, bx + 64, y + 6, 90 + 30 * rnd(i, 4), 18, ink, i + 10, 2);
      const score = 1 - (i / rows) * 0.75 - 0.06 * rnd(i, 5);
      c.fillStyle = css(G.tone(C('#5A5E6A'), 1, 0.6), 0.8);
      c.fillRect(bx + 230, y + 10, (bw - 260) * score, 10);
      if (i === mine) {
        const on = ramp(t, 80.2, 80.45);
        c.strokeStyle = css(G.tone(C('#C8352B'), 1, 0.9), on);
        c.lineWidth = 5;
        c.beginPath();
        c.ellipse(bx + 120, y + 15, 110 * (0.6 + 0.4 * on), 24, -0.04, 0, TAU * on);
        c.stroke();
      }
    }
  });
  // his head and shoulders from behind at the foot of the panel (screen of the panel picture)
  G.cam = new Cam();
  G.layer(1, () => {
    const P = over(idle(t, 2, 0.6), {tilt: -0.35 - 0.05 * scroll});
    person(G, hero(14), {x: 1010, y: 1500, h: 1050, yaw: Math.PI - 0.25, pose: P, face: FACES.neutral, t});
  });
}

/** Panel 2: the eye chart (rings with gaps, shrinking row by row) and his face: he squints, blinks,
 *  and the first glasses are on. */
function eyeChart(G: Frame): void {
  const t = G.t;
  G.light = {...LIGHTS.indoor, front: 0.8};
  G.cam = new Cam();
  const c = G.ctx;
  G.layer(1, () => {
    c.fillStyle = css(G.tone(C('#E6E2D8'), 1, 0.7));
    c.fillRect(-100, -100, 2200, 1300);
    // the chart on the wall at the left
    c.fillStyle = css(G.tone(C('#F8F6F0'), 1, 0.9));
    c.fillRect(250, 200, 420, 700);
    const ink = css(G.tone(C('#26262C'), 1, 0.6));
    let y = 250;
    for (let r = 0; r < 9; r++) {
      const s = 54 * Math.pow(0.78, r);
      const n = Math.min(7, 1 + r);
      for (let k = 0; k < n; k++) {
        const x = 460 - ((n - 1) * s * 1.7) / 2 + k * s * 1.7;
        const gap = Math.floor(rnd(r * 9 + k, 7) * 4) * (Math.PI / 2);
        c.strokeStyle = ink;
        c.lineWidth = s * 0.22;
        c.beginPath();
        c.arc(x, y + s / 2, s * 0.4, gap + 0.35, gap + TAU - 0.35);
        c.stroke();
      }
      y += s * 1.5 + 6;
    }
    // his face, three-quarter, close: the squint, the blink, the glasses
    const on = t >= 81.32;
    const sq = ramp(t, 81.0, 81.2) * (1 - ramp(t, 81.2, 81.3));
    let fc = blendFace(FACES.neutral, {...FACES.tired, lid: 0.9, browTilt: 0.5}, 0.4 + sq);
    if (t > 81.2 && t < 81.42) fc = {...fc, open: 0};
    if (on) fc = blendFace(FACES.surprised, FACES.wistful, ramp(t, 81.6, 82.3));
    const P = over(idle(t, 5, 0.6), {tilt: -0.05 + 0.06 * sq, turn: -0.15});
    person(G, hero(15, {glasses: on}), {x: 1330, y: 2830, h: 2550, yaw: -0.55, pose: P, face: fc, t, blinks: on && t > 81.9});
  });
}

/** Panel 3: the teaching building from below, a cliff of windows, and the Teen tiny at its foot. */
function hugeBuilding(G: Frame): void {
  const t = G.t;
  G.light = {...LIGHTS.morning, sunX: 0.3, front: 0.5};
  world(G, {hor: 820, g: 60});
  // the panel shows the middle 675 px of its picture (y 202 to 877): the foot of the cliff at 830
  const push = ramp(t, 81.7, 82.6);
  G.cam = Cam.at(1010, 560, lerp(1.0, 1.035, push));
  sky(G, {p: 0.03});
  G.layer(1, () => {
    const c = G.ctx;
    teachingBuilding(G, -700, 830, {m: 78, seed: 2});
    c.fillStyle = css(G.tone(C('#BDB8AE'), 1, 0.7));
    c.fillRect(-1000, 830, 4000, 600);
    const P = over(idle(t, 4, 0.5), {tilt: -0.45});
    c.fillStyle = css(G.light.line, 0.2);
    c.beginPath();
    c.ellipse(1150, 846, 34, 6, 0, 0, TAU);
    c.fill();
    person(G, hero(14), {x: 1150, y: 846, h: 112, yaw: Math.PI - 0.2, pose: P, face: FACES.neutral, t});
  });
  void easeOut;
  void hex;
  void W;
  void pose;
  void mixLight;
}




