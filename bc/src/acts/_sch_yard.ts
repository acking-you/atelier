/**
 * Part 2 helpers (sch): outdoors.
 *
 *   exerciseShot  89.80 - 96.12   morning exercises: from a high medium shot of the Teen (16) the camera
 *                                 pulls back and up until he is one of hundreds doing the moves on the beat
 *   shadowShot    96.12 - 100.36  sunset: the teaching building looms over the court; its shadow creeps
 *                                 toward the two friends and takes the Teen; the Pal pulls him up into the
 *                                 light
 *   bikes         100.36 - 106.32 the race along the river road into the orange light: the Pal leads on
 *                                 the far lane, the Teen stands on the pedals on the bar (103.08) and
 *                                 passes him (about 104.2)
 *   lookBack      106.32 - 107.53 he brakes and looks back over his shoulder into the lens; focus lines
 *   windowShot    118.64 - 120.86 the corridor of the top floor: the Teen (18) and the Pal throw their
 *                                 papers into the sky, laughing; panes fly open all along; the camera
 *                                 tilts up after the sheets and lands on the sky as it cuts
 *   flock         120.86 - 127.527 the building wide: the papers flood the blue sky like a flock of birds,
 *                                 the camera rises with them; a sheet flies into the lens; white by 127.48
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, lightPath, mixLight} from '../kit/light';
import {CX, H, LB_BOT, LB_TOP, Pt, RGB, TAU, W, clamp, css, easeOut, hex, keys, lerp, mix, ramp, rnd, rsym, shade, smooth,
  smoother} from '../kit/core';
import type {Clock} from '../film/shots';
import {BEAT0, BEAT_S} from '../kit/timeline';
import {clouds, godRays, grass, groundY, hills, range, reeds, sky, tree, water, world} from '../kit/world';
import {papers as flockOf} from '../kit/world/weather';
import {FACES, Face, Pose, blendFace, bodyOf, exercise, hero, holdOut, idle, over, pal, person, ride, sitGround, solve,
  student, take, throwUp} from '../kit/people';
import type {Body} from '../kit/people';
import type {Spec} from '../kit/people';
import {papers as heldPapers} from '../kit/people/props';
import {focusLines} from '../kit/fx';
import {C, emit, faceW, glowAt, surf} from '../kit/sets/paint';
import {road} from '../kit/sets/build';
import {hoop, teachingBuilding} from '../kit/sets/school';
import {townStreet} from '../kit/sets/town';
import {bicycle} from '../kit/sets/vehicles';
import {Persp, V3} from '../kit/sets/persp';

const TEEN16 = hero(16);
const PAL16 = pal(16);
const TEEN18 = hero(18, {costume: 'school', backpack: false});
const PAL18: Spec = {...pal(18), outfit: {...hero(18, {costume: 'school'}).outfit, back: null}};
/** People are drawn 210 world units a metre at parallax 1 (cast.ts HEIGHT_AT); sets take m per metre. */
const PX_M = 210;
const BIKE_M = 158; // bicycles a little smaller than real, to fit the figures' short legs

// ---- morning exercises ---------------------------------------------------------------------------------
const MORNING: Light = {...LIGHTS.morning, sunX: 0.9, sunAlt: 220, front: 0.55, fogMax: 0.55};

interface Member {x: number; z: number; i: number; teen: boolean}
const SX = 1.55; // metres between columns
const SZ = 1.8; // metres between rows
const BLOCK = 4 * SX + 1.4; // a class is four columns; an aisle between classes
/** The formation (a pure constant): thirteen classes of four columns and twenty rows; the Teen in
 *  the middle class, second column, eighth row (at the origin). */
const FORMATION: Member[] = (() => {
  const out: Member[] = [];
  let i = 0;
  for (let b = -6; b <= 6; b++) {
    for (let col = 0; col < 4; col++) {
      for (let row = 0; row < 20; row++) {
        const teen = b === 0 && col === 1 && row === 7;
        const k = i++;
        if (!teen && rnd(k, 3) < 0.035) continue; // a few absent
        out.push({x: teen ? 0 : b * BLOCK + (col - 1) * SX + rsym(k, 1) * 0.1,
          z: teen ? 0 : (row - 7) * SZ + rsym(k, 2) * 0.1, i: k, teen});
      }
    }
  }
  return out;
})();

/** The crane: from 3.4 m above and in front of him to 31 m away, the distance growing evenly in
 *  scale (log), the camera tipping down as it rises; he stays at the frame's centre. */
function exerciseCam(t: number): Persp {
  const u = smoother(clamp((t - 90.65) / 5.3));
  const d = 5.5 * Math.pow(31 / 5.5, u);
  const f = 2500 * Math.pow(1000 / 2500, u);
  const el = lerp(0.6, 0.88, u);
  const tgt: V3 = [0, lerp(0.95, 0.5, u), 0];
  const eye: V3 = [0.25 * (1 - u), tgt[1] + d * Math.sin(el), tgt[2] - d * Math.cos(el)];
  return new Persp({x: 960, y: 560, f, eye, yaw: 0, pitch: -el});
}

function groundQuad(F: Frame, P3: Persp, x0: number, x1: number, z0: number, z1: number, style: string): void {
  P3.fill(F.ctx, [[x0, 0, z0], [x1, 0, z0], [x1, 0, z1], [x0, 0, z1]], style);
}

export function exerciseShot(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = MORNING;
  F.cam = new Cam();
  const P3 = exerciseCam(t);
  const L = F.light;
  F.layer(1, () => {
    const c = F.ctx;
    // the field: mown stripes, the far straight of the red track, all slightly hazed with distance
    const grassC = surf(F, C('#6FA557'), 0.75);
    const haze = (z: number) => clamp((z + 10) / 70) * 0.35;
    for (let k = -8; k < 18; k++) {
      const z0 = k * 4;
      const col = mix(k % 2 ? grassC : shade(grassC, 0.035), L.fog, haze(z0));
      groundQuad(F, P3, -160, 160, z0, z0 + 4, css(col));
    }
    const red = surf(F, C('#B9533E'), 0.75);
    groundQuad(F, P3, -160, 160, 25, 32.5, css(mix(red, L.fog, haze(28))));
    for (let l = 0; l <= 6; l++) {
      const z = 25 + l * 1.25;
      groundQuad(F, P3, -160, 160, z, z + 0.06, css(mix(surf(F, C('#F4F0E6'), 0.8), L.fog, haze(z)), 0.8));
    }
    groundQuad(F, P3, -160, 160, 32.5, 120, css(mix(grassC, L.fog, 0.4)));
    // everyone: shadows first (the low sun from the right throws them left and forward), then the
    // people far to near
    const seen: Array<{m: Member; q: Pt; d: number; s: number}> = [];
    for (const m of FORMATION) {
      const p: V3 = [m.x, 0, m.z];
      const d = P3.depth(p);
      if (d < 0.8) continue;
      const q = P3.pt(p);
      const sc = P3.s(p);
      if (q[0] < -60 || q[0] > W + 60 || q[1] < LB_TOP - 4 || q[1] - 1.8 * sc > LB_BOT) continue;
      seen.push({m, q, d, s: sc});
    }
    c.fillStyle = css(L.line, 0.1);
    for (const e of seen) {
      const a = P3.pt([e.m.x - 0.45, 0, e.m.z - 0.2]);
      const b = P3.pt([e.m.x - 0.45, 0, e.m.z]);
      c.beginPath();
      c.ellipse(a[0], a[1], 0.42 * e.s, Math.max(0.8, Math.abs(b[1] - a[1]) * 1.1), -0.1, 0, TAU);
      c.fill();
    }
    seen.sort((a, b) => b.d - a.d);
    for (const e of seen) {
      const spec: Spec = e.m.teen ? TEEN16 : student(e.m.i, 2);
      const metres = spec.h / PX_M;
      const P = exercise(t + rsym(e.m.i, 5) * 0.035);
      const fc = e.m.teen ? blendFace(FACES.neutral, FACES.wistful, 0.45) : FACES.neutral;
      person(F, spec, {x: e.q[0], y: e.q[1], h: metres * e.s, yaw: rsym(e.m.i, 6) * 0.08, pose: P, face: fc, t});
    }
  });
  F.post.vignette = 0.3;
  void s;
}

// ---- the building's shadow at sunset ------------------------------------------------------------------
const SUNSET: Light = {...LIGHTS.golden, sunX: 0.44, sunAlt: 330, front: 0.3, rimA: 1, glowR: 1500};
const SUNSET2: Light = {...LIGHTS.golden, sunX: 0.42, sunAlt: 250, front: 0.28, rimA: 1, warm: 0.32, glowR: 1500,
  key: hex('#FFBE84'), horizon: hex('#FFAE6C')};
/** The colour of things in the building's shadow: the fill only, a little blue. */
const inShade = (L: Light): Light => ({...L, key: mix(L.shade, L.key, 0.25), rimA: 0.05, front: 0.4});

/** The low lens on the court: half a metre up, turned a little left and tipped up at the building, so
 *  its verticals lean in and it towers. Metres: x across, y up, z away from the lens. */
const SP = new Persp({x: 960, y: 450, f: 950, eye: [9, 0.55, 0], yaw: -0.12, pitch: 0.26});
const SP_HOR = 450 + 950 * Math.tan(0.26);
const B_Z = 28; // the building's front
const B_D = 12; // its depth
const B_X1 = 1; // its right end
const B_BAYS = 12;
const B_STAIR = 6; // the stair tower comes after this many bays
const B_BW = 3.6;
const B_SW = 4.4;
const B_FH = 3.5;
const B_FLOORS = 5;
const B_H = B_FLOORS * B_FH + 1.3;
const B_X0 = B_X1 - (B_BAYS * B_BW + B_SW);
const bayX = (i: number): number => B_X0 + i * B_BW + (i >= B_STAIR ? B_SW : 0);
const PAL_AT: V3 = [11.3, 0, 7.1];
const HOOP_AT: V3 = [15.8, 0, 10.6];
/** How far the roof's shadow lies from the roof's foot, metres toward the lens (ACROSS of it to the
 *  right: the sun sinks on one bearing). It runs over the court, takes the Teen on the bar (98.64),
 *  then only creeps. */
const reach = (t: number): number => keys(t, [[96.12, 13], [97.4, 18.4], [98.64, 22.6], [99.5, 23.2], [100.36, 23.5]],
  (x) => x);
const ACROSS = 0.39;
/** 0 in the sun ... 1 in the building's shadow, for a point h metres up at (x, z). */
function shadeAt(x: number, z: number, h: number, t: number): number {
  const oz = reach(t) * (1 - h / B_H);
  const ix = smooth(clamp((B_X1 + ACROSS * oz - x) / 0.5 + 0.5));
  const iz = smooth(clamp((z - (B_Z - oz)) / 0.5 + 0.5));
  return ix * iz;
}
/** The building's shadow on the ground: its footprint and its roof laid along the sun, as one hull. */
function shadowHull(oz: number): V3[] {
  const ox = ACROSS * oz;
  return [[B_X0, 0, B_Z + B_D], [B_X1, 0, B_Z + B_D], [B_X1 + ox, 0, B_Z + B_D - oz], [B_X1 + ox, 0, B_Z - oz],
    [B_X0 + ox, 0, B_Z - oz], [B_X0, 0, B_Z]];
}

/** A painted line on the ground from a to b ([x, z] metres), w wide, as a subpath. */
function stripe(c: CanvasRenderingContext2D, a: Pt, b: Pt, w: number): void {
  const dx = b[0] - a[0];
  const dz = b[1] - a[1];
  const l = Math.hypot(dx, dz) || 1;
  const nx = (-dz / l) * (w / 2);
  const nz = (dx / l) * (w / 2);
  SP.quad(c, [[a[0] + nx, 0, a[1] + nz], [b[0] + nx, 0, b[1] + nz], [b[0] - nx, 0, b[1] - nz], [a[0] - nx, 0, a[1] - nz]]);
}
function arcStripes(c: CanvasRenderingContext2D, cx: number, cz: number, r: number, a0: number, a1: number, w: number): void {
  const n = 28;
  for (let i = 0; i < n; i++) {
    const u0 = lerp(a0, a1, i / n);
    const u1 = lerp(a0, a1, (i + 1) / n);
    stripe(c, [cx + r * Math.cos(u0), cz + r * Math.sin(u0)], [cx + r * Math.cos(u1), cz + r * Math.sin(u1)], w);
  }
}

/** The court in the low sun: the land out to the horizon, grass to the building's foot, the red
 *  track, the concrete court with its joints and painted lines. */
function court(F: Frame): void {
  const c = F.ctx;
  const wt = faceW(F, 'top');
  const L = F.light;
  const rect = (x0: number, z0: number, x1: number, z1: number, style: string | CanvasGradient) =>
    SP.fill(c, [[x0, 0, z0], [x1, 0, z0], [x1, 0, z1], [x0, 0, z1]], style);
  const yN = SP.pt([9, 0, 1])[1];
  const land = c.createLinearGradient(0, SP_HOR, 0, yN);
  land.addColorStop(0, css(mix(surf(F, C('#8E9A6E'), wt), L.horizon, 0.5)));
  land.addColorStop(0.25, css(surf(F, C('#7E8A5A'), wt)));
  land.addColorStop(1, css(surf(F, C('#748252'), wt)));
  rect(-300, 1, 300, 600, land);
  rect(-120, 17.4, 120, 23.8, css(surf(F, C('#B65A40'), wt)));
  c.beginPath();
  for (let i = 1; i < 6; i++) stripe(c, [-120, 17.4 + i * 1.07], [120, 17.4 + i * 1.07], 0.05);
  c.fillStyle = css(surf(F, C('#F1E8DA'), wt), 0.6);
  c.fill();
  const yC = SP.pt([9, 0, 17])[1];
  const conc = c.createLinearGradient(0, yC, 0, yN);
  conc.addColorStop(0, css(mix(surf(F, C('#C2B9A9'), wt), L.horizon, 0.15)));
  conc.addColorStop(1, css(surf(F, C('#B3AA9A'), wt)));
  rect(-60, 1, 21, 17, conc);
  c.beginPath();
  for (let x = -55; x < 21; x += 5) stripe(c, [x, 1], [x, 17], 0.03);
  for (let z = 2; z < 17; z += 5) stripe(c, [-60, z], [21, z], 0.03);
  c.fillStyle = css(shade(surf(F, C('#B3AA9A'), wt), -0.25), 0.35);
  c.fill();
  // the court: sidelines, baseline, centre line and circle, the lane, the free-throw circle, the arc
  c.beginPath();
  const w = 0.07;
  stripe(c, [-11, 4.6], [17, 4.6], w);
  stripe(c, [-11, 16.6], [17, 16.6], w);
  stripe(c, [17, 4.6], [17, 16.6], w);
  stripe(c, [3, 4.6], [3, 16.6], w);
  arcStripes(c, 3, 10.6, 1.8, 0, TAU, w);
  stripe(c, [11.2, 8.15], [17, 8.15], w);
  stripe(c, [11.2, 13.05], [17, 13.05], w);
  stripe(c, [11.2, 8.15], [11.2, 13.05], w);
  arcStripes(c, 11.2, 10.6, 1.8, 0, TAU, w);
  const k = Math.asin(5.1 / 6.75);
  arcStripes(c, HOOP_AT[0], HOOP_AT[2], 6.75, Math.PI - k, Math.PI + k, w);
  const ax = HOOP_AT[0] - 6.75 * Math.cos(k);
  stripe(c, [ax, 15.7], [17, 15.7], w);
  stripe(c, [ax, 5.5], [17, 5.5], w);
  c.fillStyle = css(surf(F, C('#F2EEE4'), wt), 0.82);
  c.fill();
}

/** The teaching building against the sun, from the court: one dark mass whose verticals lean in.
 *  Floors of open corridors (balustrade bands, the dark recess behind), columns, the stair tower
 *  through the roof; a few classrooms still lit (one comes on); the low sun rims its roofline and its
 *  far edge. */
function darkBuilding(F: Frame, t: number): void {
  const c = F.ctx;
  const L = F.light;
  const Z = B_Z;
  const wall = mix(surf(F, C('#E6DCC6'), 0), C('#1C2036'), 0.8);
  const recess = shade(wall, -0.16);
  const band = mix(wall, L.upper, 0.05);
  const side = mix(wall, L.horizon, 0.1);
  const front = (x0: number, y0: number, x1: number, y1: number): V3[] => [[x0, y0, Z], [x1, y0, Z], [x1, y1, Z],
    [x0, y1, Z]];
  // the end wall, toward the open sky: a shade lighter, darker at its foot
  const eT = SP.pt([B_X1, B_H, Z]);
  const eF = SP.pt([B_X1, 0, Z]);
  const eg = c.createLinearGradient(0, eT[1], 0, eF[1]);
  eg.addColorStop(0, css(side));
  eg.addColorStop(1, css(shade(side, -0.18)));
  SP.fill(c, [[B_X1, 0, Z], [B_X1, 0, Z + B_D], [B_X1, B_H, Z + B_D], [B_X1, B_H, Z]], eg);
  // the front: the corridors' dark recess, then what stands in the front plane
  const fT = SP.pt([B_X1, B_H, Z]);
  const fF = SP.pt([B_X1, 0, Z]);
  const fg = c.createLinearGradient(0, fT[1], 0, fF[1]);
  fg.addColorStop(0, css(mix(recess, L.upper, 0.06)));
  fg.addColorStop(1, css(shade(recess, -0.1)));
  SP.fill(c, front(B_X0, 0, B_X1, B_H), fg);
  // the classrooms' windows at the back of the corridors: the eastern sky in their glass, faint
  c.beginPath();
  for (let j = 0; j < B_FLOORS; j++) for (let i = 0; i < B_BAYS; i++) {
    const x = bayX(i) + 0.95;
    const y = j * B_FH + (j === 0 ? 0.9 : 1.3);
    SP.quad(c, front(x, y, x + 1.7, y + 1.55));
  }
  c.fillStyle = css(mix(recess, L.zenith, 0.1));
  c.fill();
  // balustrades and slab edges, the plinth, the parapet
  c.beginPath();
  for (let j = 1; j < B_FLOORS; j++) SP.quad(c, front(B_X0, j * B_FH - 0.32, B_X1, j * B_FH + 1.1));
  SP.quad(c, front(B_X0, 0, B_X1, 0.45));
  SP.quad(c, front(B_X0, B_FLOORS * B_FH - 0.32, B_X1, B_H));
  c.fillStyle = css(band);
  c.fill();
  // the handrails catch the sky
  c.beginPath();
  for (let j = 1; j < B_FLOORS; j++) SP.quad(c, front(B_X0, j * B_FH + 1.02, B_X1, j * B_FH + 1.1));
  c.fillStyle = css(mix(band, L.horizon, 0.12));
  c.fill();
  // the red banner along the top floor (deep red in the shade)
  const red = mix(surf(F, C('#C8352B'), 0), wall, 0.45);
  c.beginPath();
  SP.quad(c, front(bayX(1) + 0.4, 4 * B_FH + 0.12, bayX(5) - 0.4, 4 * B_FH + 0.9));
  SP.quad(c, front(bayX(7) + 0.4, 4 * B_FH + 0.12, bayX(11) - 0.4, 4 * B_FH + 0.9));
  c.fillStyle = css(red);
  c.fill();
  // columns between the bays
  c.beginPath();
  for (let i = 0; i <= B_BAYS; i++) {
    if (i === B_STAIR) continue;
    const x = bayX(i);
    SP.quad(c, front(x - 0.21, 0, x + 0.21, B_H));
  }
  c.fillStyle = css(wall);
  c.fill();
  // the stair tower: a solid wall through the roof, a slit of stair windows
  const s0 = bayX(B_STAIR) - B_SW;
  const s1 = s0 + B_SW;
  SP.fill(c, front(s0, 0, s1, B_H + 2.4), css(wall));
  c.beginPath();
  for (let j = 0; j < B_FLOORS; j++) SP.quad(c, front(s0 + 1.7, j * B_FH + 1.6, s1 - 1.7, j * B_FH + 3.0));
  c.fillStyle = css(mix(recess, L.zenith, 0.12));
  c.fill();
  // a few classrooms still lit; one more comes on as the shadow arrives
  const lamp = emit(F, C('#FFC77A'));
  const lit: Array<[number, number, number]> = [[2, 3, 0], [9, 1, 0], [10, 4, 0], [4, 0, 0], [8, 2, 97.95]];
  for (const [i, j, on] of lit) {
    const a = on ? ramp(t, on, on + 0.12) : 1;
    if (a < 0.01) continue;
    const x = bayX(i) + 0.95;
    const y = j * B_FH + (j === 0 ? 0.9 : 1.3);
    const q = front(x, y, x + 1.7, y + 1.55);
    SP.fill(c, q, css(lamp, 0.92 * a));
    const m = SP.pt([x + 0.85, y + 0.8, Z]);
    glowAt(c, m[0], m[1], 1.6 * SP.s([x, y, Z]), lamp, 0.22 * a, 0.8);
  }
  // the rim: the low sun behind it lights its roofline (brightest nearest the sun), the edge of the
  // stair tower and the end wall's top and far edge
  const rim = mix(L.key, C('#FFF2D8'), 0.45);
  const sunX = L.sunX * W;
  const rl = SP.pt([B_X0, B_H, Z]);
  const rr = SP.pt([B_X1, B_H, Z]);
  const rg = c.createLinearGradient(rl[0], 0, rr[0], 0);
  for (let i = 0; i <= 8; i++) {
    const sx = lerp(rl[0], rr[0], i / 8);
    rg.addColorStop(i / 8, css(rim, 0.35 + 0.6 * Math.exp(-(((sx - sunX) / 520) ** 2))));
  }
  c.beginPath();
  SP.quad(c, front(B_X0, B_H - 0.13, s0, B_H));
  SP.quad(c, front(s1, B_H - 0.13, B_X1, B_H));
  SP.quad(c, front(s0, B_H + 2.27, s1, B_H + 2.4));
  c.fillStyle = rg;
  c.fill();
  c.beginPath();
  SP.quad(c, [[B_X1, B_H - 0.13, Z], [B_X1, B_H - 0.13, Z + B_D], [B_X1, B_H, Z + B_D], [B_X1, B_H, Z]]);
  SP.quad(c, [[B_X1, 0, Z + B_D - 0.3], [B_X1, 0, Z + B_D], [B_X1, B_H, Z + B_D], [B_X1, B_H, Z + B_D - 0.3]]);
  c.fillStyle = css(rim, 0.85);
  c.fill();
  const corner = SP.pt([B_X1, B_H, Z + B_D]);
  glowAt(c, corner[0], corner[1], 150, mix(L.glow, L.sun, 0.4), 0.35, 1);
  const top = SP.pt([B_X1, B_H, Z]);
  glowAt(c, top[0] - 40, top[1] + 10, 260, mix(L.glow, L.sun, 0.3), 0.18, 1);
}

/** The court in the building's shadow: no key, the violet fill of the sky. */
const COURT_SHADE = (L: Light): Light => ({...L, key: mix(L.shade, C('#7A86B8'), 0.35), front: 0.4});

/** A thing's own long shadow on the sunlit court: from its foot along the sun, h metres tall. */
function castShadow(F: Frame, x: number, z: number, h: number, w: number, t: number, a: number): void {
  const k = 1 - shadeAt(x, z, 0, t);
  if (k < 0.02) return;
  const len = (h / B_H) * reach(t);
  const tx = x + ACROSS * len;
  const tz = z - len;
  const c = F.ctx;
  c.save();
  c.globalCompositeOperation = 'multiply';
  c.fillStyle = css(mix(F.light.shade, [1, 1, 1], 0.38), a * k);
  c.beginPath();
  SP.quad(c, [[x - w / 2, 0, z + 0.05], [x + w / 2, 0, z + 0.05], [tx + w * 0.3, 0, tz], [tx - w * 0.3, 0, tz]]);
  c.fill();
  c.restore();
}

export function shadowShot(F: Frame, s: Clock): void {
  const t = F.t;
  const base = lightPath(t, [[96.12, SUNSET], [100.36, SUNSET2]]);
  F.light = base;
  world(F, {hor: SP_HOR, g: 60, season: 'summer', wind: 0.2});
  F.cam = new Cam();
  const oz = reach(t);
  sky(F, {p: 0.03});
  clouds(F, {p: 0.04, kind: 'stratus', n: 4, y0: 240, y1: 520, size: 1.3, seed: 41, alpha: 0.8});
  range(F, 0.1, {height: 110, seed: 12, mist: 0.6, rim: 0.8});
  hills(F, 0.2, {height: 50, seed: 14, trees: 0.7});
  F.layer(1, () => {
    const c = F.ctx;
    court(F);
    // the building's shadow on the court: the court again in the sky's fill alone, inside the hull
    // (four nested steps: sharp at its foot, softer where it lies far out)
    F.light = COURT_SHADE(base);
    for (const k of [1.03, 1.01, 0.99, 0.97]) {
      c.save();
      c.beginPath();
      SP.quad(c, shadowHull(oz * k));
      c.clip();
      c.globalAlpha = k > 1.02 ? 0.3 : k > 1 ? 0.45 : k > 0.98 ? 0.6 : 1;
      court(F);
      c.restore();
    }
    F.light = base;
    castShadow(F, HOOP_AT[0] + 0.5, HOOP_AT[2], 3.6, 0.18, t, 0.5);
    castShadow(F, 14.0, 8.8, 1.0, 0.5, t, 0.35);
    castShadow(F, 13.1, 9.5, 1.0, 0.5, t, 0.35);
    castShadow(F, PAL_AT[0], PAL_AT[2], 1.75, 0.5, t, 0.5);
    darkBuilding(F, t);
  });
  // the sun's rays past its far edge, in the open air only
  F.ctx.save();
  F.ctx.beginPath();
  F.ctx.rect(SP.pt([B_X1, B_H, B_Z + B_D])[0] + 6, -10, W, 2000);
  F.ctx.clip();
  godRays(F, {x: 860, y: 330, a: 0.3, n: 8, len: 1500, spread: 0.7, dir: 0.62, seed: 6});
  F.ctx.restore();
  F.layer(1, () => {
    const at = (p: V3) => SP.pt(p);
    const sc = (p: V3) => SP.s(p);
    hoop(F, at(HOOP_AT)[0], at(HOOP_AT)[1], {m: 0.714 * sc(HOOP_AT), dir: -1});
    const b1: V3 = [13.1, 0, 9.5];
    const b2: V3 = [14.0, 0, 8.8];
    bicycle(F, at(b1)[0], at(b1)[1], {m: 0.75 * sc(b1), dir: -1, frame: C('#B8423A'), speed: 0});
    bicycle(F, at(b2)[0], at(b2)[1], {m: 0.75 * sc(b2), dir: -1, frame: C('#2F5E8E'), speed: 0});
    const pull = ramp(t, 99.75, 100.3);
    // the Teen sits on the court; pulled up, he steps toward his friend, up into the sun
    const tp: V3 = [9.4 + 1.0 * pull, 0, 7.6 - 0.25 * pull];
    const shT = shadeAt(tp[0], tp[2], lerp(0.65, 1.3, pull), t);
    const shP = shadeAt(PAL_AT[0], PAL_AT[2], 1.3, t);
    // the Pal dribbles on the beat, catches the ball on the bar (98.64), holds out his hand
    const kb = (t - BEAT0) / BEAT_S;
    const ph = kb - Math.floor(kb);
    const dribble = t < 98.64;
    const bounce = Math.abs(Math.cos(Math.PI * ph));
    const offer = ramp(t, 99.0, 99.4);
    F.light = shP > 0.01 ? mixLight(base, inShade(base), shP) : base;
    let PP = idle(t, 5);
    if (dribble) {
      PP = over(PP, {rS: 0.55 + 0.25 * bounce, rE: 0.5 - 0.3 * bounce, rA: 0.25, lean: 0.12, lH: 0.25, lK: 0.4,
        rH: 0.2, rK: 0.35, tilt: 0.15});
    } else {
      PP = over(PP, {lS: 0.35, lE: 1.6, lA: 0.5, tilt: 0.25 - 0.1 * offer});
      PP = over(PP, holdOut(offer));
      PP.rS = lerp(PP.rS, 1.1, offer);
      PP.lean = 0.12 * offer - 0.15 * pull;
    }
    const pp = at(PAL_AT);
    const hP = (PAL16.h * sc(PAL_AT)) / PX_M;
    const fcP = blendFace(FACES.smile, FACES.laugh, ramp(t, 99.6, 99.95) * 0.7);
    const pa = person(F, PAL16, {x: pp[0], y: pp[1] + 4, h: hP, yaw: -0.95, pose: PP, face: fcP, t, look: [-0.5, 0.3]});
    const br = 0.12 * sc(PAL_AT);
    if (dribble) {
      const hand = pa.hands[1];
      const by = lerp(hand[1] + br, pp[1] + 4 - br, 1 - bounce);
      basketball(F, [hand[0] - 5, by], br, t * 3);
    } else {
      basketball(F, [pa.hands[0][0] - 8, pa.hands[0][1] - 6], br, 98.64 * 3);
    }
    // he sits hugging his knees and looks up at the building; the shadow takes him; he looks up at
    // his friend, smiles, takes the hand and is pulled up
    F.light = shT > 0.01 ? mixLight(base, inShade(base), shT) : base;
    const look = ramp(t, 99.05, 99.35);
    let PT = blendPose(over(sitGround(0), {tilt: -0.32 + 0.35 * ramp(t, 97.9, 98.5) - 0.4 * look,
      turn: 0.7 * look, breath: Math.sin(t * 1.6)}), over(idle(t, 1), {lean: -0.1, tilt: -0.2, turn: 0.5}), smooth(pull));
    PT = over(PT, take(clamp((t - 99.45) / 0.55)), ramp(t, 99.4, 99.6));
    let fcT: Face = blendFace(FACES.neutral, FACES.wistful, ramp(t, 96.4, 97.4));
    fcT = blendFace(fcT, FACES.sad, ramp(t, 98.1, 98.6) * 0.5);
    fcT = blendFace(fcT, FACES.smile, ramp(t, 99.3, 99.7));
    fcT = blendFace(fcT, FACES.laugh, ramp(t, 100.0, 100.3) * 0.6);
    const tq = at(tp);
    person(F, TEEN16, {x: tq[0], y: tq[1], h: (TEEN16.h * sc(tp)) / PX_M, yaw: lerp(-1.05, 0.2, look), pose: PT,
      face: fcT, t, look: [0.6 * look - 0.3 * (1 - look), -0.5 * (1 - look)]});
    F.light = base;
  });
  F.post.vignette = 0.42;
  F.post.warm = 0.08;
  void s;
}

function basketball(F: Frame, p: Pt, R: number, rot: number): void {
  const c = F.ctx;
  const fill = F.tone(hex('#D9672E'), 1, 0.8);
  c.beginPath();
  c.arc(p[0], p[1], R, 0, TAU);
  c.fillStyle = css(fill);
  c.fill();
  c.lineWidth = Math.max(1, R * 0.08);
  c.strokeStyle = css(F.ink(fill));
  c.stroke();
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  c.beginPath();
  c.moveTo(-R, 0);
  c.lineTo(R, 0);
  c.moveTo(0, -R);
  c.lineTo(0, R);
  c.moveTo(-R * 0.7, -R * 0.7);
  c.quadraticCurveTo(-R * 0.25, 0, -R * 0.7, R * 0.7);
  c.moveTo(R * 0.7, -R * 0.7);
  c.quadraticCurveTo(R * 0.25, 0, R * 0.7, R * 0.7);
  c.lineWidth = Math.max(1, R * 0.06);
  c.stroke();
  c.restore();
}

function blendPose(a: Pose, b: Pose, w: number): Pose {
  const out = {...a};
  for (const k of Object.keys(a) as (keyof Pose)[]) out[k] = lerp(a[k], b[k], clamp(w));
  return out;
}

// ---- the race along the river ---------------------------------------------------------------------------
const RIVER: Light = {...LIGHTS.golden, sunX: 0.8, sunAlt: 95, front: 0.3, rimA: 0.95, warm: 0.3,
  horizon: hex('#FFB070'), key: hex('#FFC98E')};
const RIVER_SHADE: Light = inShade(RIVER);
const T0B = 100.36;
const V = 640; // world units a second

/** Where each rider is (road units): the Pal leads; the Teen stands on the pedals on the bar 103.08,
 *  passes him in under a second (about 104.2) and pulls clear. */
function riders(t: number): {xT: number; xP: number; standT: number; standP: number} {
  const b = V * (t - T0B);
  const surge = keys(t, [[103.0, 0], [105.4, 820], [106.32, 900], [107.6, 960]]);
  const xT = b + surge;
  const xP = b + 330 + keys(t, [[100.36, 0], [106.32, 60]]);
  return {xT, xP, standT: ramp(t, 103.0, 103.3) * (1 - ramp(t, 105.2, 105.7)), standP: 0.35 * ramp(t, 103.6, 104.2)};
}
/** The Pal's lane: the far side of the road, so the pass reads in depth (he is smaller and higher). */
const PAL_P = 0.84;
/** His size there: a little larger than the lane depth alone gives (a long lens flattens depth). */
const PAL_K = 0.92;

/** The crank: half a turn a beat (a full turn a beat when standing to sprint). */
function crankAt(t: number, k: number, phase: number): number {
  const kb = (t - BEAT0) / BEAT_S;
  return Math.PI * kb * (1 + k) + phase;
}

/** A rider in the current layer at layer x; k scales figure and bicycle for a lane further back. Layer
 *  x runs F.p times slower than road x there, so the wheels take dist = x * k / F.p to roll true. */
function riderOn(F: Frame, spec: Spec, x: number, yG: number, t: number, o: {stand: number; phase: number; face: Face;
  turn?: number; look?: Pt; brake?: number; k?: number}): void {
  const k = o.k ?? 1;
  const h = spec.h * k;
  const bk = bicycle(F, x, yG, {m: BIKE_M * k, dir: 1, dist: (x * k) / F.p, speed: V * k,
    crank: crankAt(t, o.stand, o.phase),
    frame: spec === TEEN16 ? C('#2F5E8E') : C('#B8423A')});
  const B = bodyOf(spec.heads, h, spec.build ?? 1, spec.headScale ?? 1);
  const r = ride(B, bk, 1, o.stand);
  const P = {...r.pose};
  P.turn = o.turn ?? 0;
  P.lean += 0.08 * o.stand - 0.1 * (o.brake ?? 0);
  // the rocking of a sprint: the bike side to side is not drawn, the body rolls instead
  P.roll = 0.06 * o.stand * Math.sin(crankAt(t, o.stand, o.phase));
  reachArms(P, B, r.x, r.y, Math.PI / 2, [bk.bar[0] - 0.06 * BIKE_M * k, bk.bar[1]]);
  person(F, spec, {x: r.x, y: r.y, h, yaw: Math.PI / 2, pose: P, face: o.face, t, sway: 0.6, wind: -0.5, look: o.look});
}

/** Both arms reaching a point (the handlebar) in a side view: two equal segments, the elbows bent
 *  down and back. Sets the swing and elbow keys of P. */
function reachArms(P: Pose, B: Body, x: number, y: number, yaw: number, target: Pt): void {
  const sk = solve(B, P, x, y, yaw);
  const sh = sk.ra.a;
  const fwd = Math.sin(yaw) >= 0 ? 1 : -1;
  const dz = (target[0] - sh.x) * fwd;
  const dy = target[1] - sh.y;
  const l = B.arm * 0.5;
  const d = Math.min(Math.hypot(dz, dy), 2 * l * 0.995);
  const phi = Math.atan2(dz, dy); // from hanging toward forward
  const beta = Math.acos(clamp(d / (2 * l), -1, 1));
  for (const k of ['l', 'r'] as const) {
    P[(k + 'S') as keyof Pose] = phi - beta - P.lean;
    P[(k + 'E') as keyof Pose] = 2 * beta;
    P[(k + 'A') as keyof Pose] = 0.1;
    P[(k + 'F') as keyof Pose] = 0;
  }
}

/** The river road: far mountains and the town over the water, willows, the near verge, the road. */
function riverWorld(F: Frame): void {
  sky(F, {p: 0.03});
  clouds(F, {p: 0.04, kind: 'stratus', n: 4, y0: 330, y1: 460, size: 1.4, seed: 51, alpha: 0.85});
  clouds(F, {p: 0.05, kind: 'cumulus', n: 2, y0: 300, y1: 380, size: 1.1, tower: 0.4, seed: 52});
  range(F, 0.08, {height: 170, seed: 21, mist: 0.75, rim: 0.8});
  hills(F, 0.15, {height: 80, seed: 23, trees: 0.6});
  F.layer(0.15, () => {
    townStreet(F, -6000, 30000, groundY(F, 0.15), {m: 9, seed: 61, scooters: 0, lamps: false, wires: false,
      pavement: false});
  });
  F.layer(0.17, () => {
    const [l, , r] = F.view(0.17, 300);
    for (let k = Math.floor(l / 200); k * 200 < r; k++) {
      if (rnd(k, 71) < 0.4) continue;
      tree(F, k * 200 + rnd(k, 72) * 120, groundY(F, 0.17) + 3, {kind: 'willow', h: 60 + 40 * rnd(k, 73), seed: k});
    }
  });
  // the river, from the far bank to the near verge; the road two lanes deep (the far one at PAL_P)
  const yAt = (p: number): number => F.lcam(p).toScreen(0, groundY(F, p))[1];
  const yFar = F.lcam(0.175).toScreen(0, groundY(F, 0.175))[1];
  water(F, {y: yFar, y1: yAt(0.74), glint: 'sun', ripple: 0.45, clarity: 0.25, seed: 5});
  F.layer(0.76, () => reeds(F, -4000, 60000, groundY(F, 0.76), {h: 80, density: 0.6, seed: 7}));
  F.layer(0.79, () => {
    const c = F.ctx;
    const [l, , r] = F.view(0.79, 100);
    const y = groundY(F, 0.79);
    c.fillStyle = css(F.tone(C('#7FA05A'), 0.79, 0.7));
    c.fillRect(l, y - 6, r - l, 80);
    grass(F, l, r, y, {h: 30, seed: 9});
  });
  F.layer(1, () => {
    const [l, , r] = F.view(1, 100);
    const yR = F.lcam(1).toWorld(0, yAt(0.81))[1];
    road(F, F.ctx, l, r, yR, groundY(F, 1) + 300, {kind: 'concrete', m: 150, seed: 13});
  });
}

export function bikes(F: Frame, s: Clock): void {
  const t = F.t;
  // out of the school's shadow into the orange light in the first second
  F.light = mixLight(RIVER_SHADE, RIVER, ramp(t, 100.36, 101.1));
  world(F, {hor: 520, g: 380, season: 'summer', wind: 0.45});
  const R = riders(t);
  const cx = lerp((R.xT + R.xP) / 2, R.xT, ramp(t, 103.3, 105.2)) + 60;
  F.cam = Cam.at(cx, 760, 1.55).shake(t, 1.2, 4, 1.1);
  riverWorld(F);
  // the Pal on the far lane (road x mapped into his layer, so both keep the same ground speed); he
  // looks back at the Teen while he leads, then laughs as he is overtaken
  F.layer(PAL_P, () => {
    const lookP = ramp(t, 101.3, 101.6) * (1 - ramp(t, 102.4, 102.8));
    riderOn(F, PAL16, CX + PAL_P * (R.xP - CX), groundY(F, PAL_P), t, {stand: R.standP, phase: 1.1, k: PAL_K,
      turn: -1.3 * lookP, face: blendFace(FACES.smile, FACES.laugh, 0.5 + 0.5 * Math.max(lookP, ramp(t, 104.1, 104.5))),
      look: [-0.6 * lookP, 0]});
  });
  F.layer(1, () => {
    const fcT = blendFace(blendFace(FACES.smile, FACES.determined, ramp(t, 102.6, 103.1) * (1 - ramp(t, 104.4, 104.8))),
      FACES.laugh, ramp(t, 104.6, 105.0));
    riderOn(F, TEEN16, R.xT, groundY(F, 1), t, {stand: R.standT, phase: 0, face: fcT,
      turn: -0.5 * ramp(t, 104.5, 104.8) * (1 - ramp(t, 105.3, 105.6))});
  });
  // the near verge streaming past
  F.layer(1.3, () => grass(F, F.view(1.3, 100)[0], F.view(1.3, 100)[2], groundY(F, 1.3) + 40, {h: 70, seed: 17}));
  F.post.vignette = 0.38;
  F.post.warm = 0.1;
  void s;
}

export function lookBack(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = RIVER;
  world(F, {hor: 520, g: 380, season: 'summer', wind: 0.45});
  // he brakes: the bike runs on, slowing, the camera slowing with him
  const tt = t - 106.32;
  const R0 = riders(106.32);
  const x = R0.xT + V * (tt - 0.5 * tt * tt / 1.3 * (tt < 1.3 ? 1 : 0)) * (tt < 1.3 ? 1 : 0) + (tt >= 1.3 ? V * 0.65 : 0);
  F.cam = Cam.at(x + 10, 610, 2.5, 880, 500);
  riverWorld(F);
  const look = ramp(t, 106.42, 106.7);
  F.layer(1, () => {
    const fc: Face = blendFace(FACES.laugh, {...FACES.neutral, open: 1.08, shine: 0.6, smile: 0.25, low: 0.1}, look);
    riderOn(F, TEEN16, x, groundY(F, 1), t, {stand: 0, phase: 0, face: fc, turn: -1.55 * look, look: [-0.55 * look, 0],
      brake: 1 - look * 0.5});
  });
  // the lines come in on his look and hold still (a held panel: no boil)
  const fa = ramp(t, 106.42, 106.72);
  const held = Object.create(F, {t: {value: 106.5}}) as Frame;
  focusLines(held, fa * 0.62, 880, 470, 340, 5);
  F.post.vignette = 0.45;
  F.post.warm = 0.1;
  void s;
}

// ---- the papers --------------------------------------------------------------------------------------------
const JUNE: Light = {...LIGHTS.noon, sunX: 0.3, sunAlt: 380, front: 0.7};

const WIN_M = 380; // one bay fills the frame
const WIN_X0 = -2.1 * 3.6 * WIN_M; // bay 2's left column at x = 0... the building's left edge
const WIN_YG = 1000 + 4 * 3.5 * WIN_M; // the top floor's corridor deck at y = 1000

/** The corridor of the top floor (j = 4) from outside, close: the Teen and the Pal at the parapet with
 *  their exam papers; the Pal throws on the beat (119.2), the Teen a beat later; the sheets burst up
 *  past the lens; the camera tilts up after them into the sky. */
export function windowShot(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = JUNE;
  // the tilt lands on the sky by 120.84, the roof's edge a strip at the frame's foot; the camera drifts
  // right with the papers (which keeps the roof's water tank, huge at this scale, out of the frame)
  const up = smooth(clamp((t - 119.9) / 0.94));
  const drift = smooth(clamp((t - 119.85) / 0.6));
  // the parapet's top at screen y 820 at the start
  const railTop = 1000 - 1.05 * WIN_M;
  F.cam = Cam.at(1000 + 460 * drift, railTop - 170 - 1490 * up, 1.45).shake(t, 1.2, 2, 0.9);
  const c = F.ctx;
  world(F, {hor: 900, g: 300, season: 'summer'});
  sky(F, {p: 0.03});
  clouds(F, {p: 0.05, kind: 'cumulus', n: 3, y0: 380, y1: 700, size: 1.2, tower: 0.7, seed: 83});
  F.layer(1, () => {
    // the windows: a slow start (the pane fades in over its first 0.15, here about 7 frames), then
    // it flies open and stops hard against the frame
    teachingBuilding(F, WIN_X0, WIN_YG, {m: WIN_M, seed: 1,
      open: (i, j) => {
        const u = clamp((t - (118.5 + 0.2 * Math.abs(i - 3) + 0.15 * rnd(i * 5 + j, 31))) / 0.5);
        return u * u * Math.sqrt(u);
      }});
    const deck = 1000;
    const k = WIN_M / PX_M;
    const people: Array<{spec: Spec; x: number; tThrow: number; yaw: number; face: (w: number) => Face; hand?: Pt}> = [
      {spec: student(40, 9), x: -330, tThrow: 119.0, yaw: 0.5, face: () => FACES.laugh},
      {spec: PAL18, x: 760, tThrow: 119.2, yaw: 0.4, face: (w) => blendFace(FACES.smile, FACES.laugh, w)},
      {spec: TEEN18, x: 1230, tThrow: 119.76, yaw: -0.35, face: (w) => blendFace(FACES.smile, FACES.laugh, w)},
      {spec: student(41, 9), x: 2300, tThrow: 119.5, yaw: -0.6, face: () => FACES.laugh},
    ];
    c.save();
    c.beginPath();
    c.rect(-4000, -4000, 9000, railTop + 4000 + 0.02 * WIN_M);
    c.clip();
    for (const p of people) {
      const u = clamp((t - (p.tThrow - 0.32)) / 0.7);
      let P = over(idle(t, p.spec.seed), throwUp(u));
      // before the throw: the papers held at the chest in both hands, a glance at each other
      const held = 1 - ramp(t, p.tThrow - 0.4, p.tThrow - 0.16);
      P = over(P, {lS: 0.95, lE: 1.45, lA: 0.32, rS: 0.95, rE: 1.45, rA: 0.32}, held);
      P.lean += 0.1;
      const glance = p.spec === TEEN18 ? -0.5 : p.spec === PAL18 ? 0.5 : 0;
      P.turn = glance * (1 - ramp(t, 119.0, 119.3)) + 0.3 * glance * ramp(t, 120.0, 120.3);
      const a = person(F, p.spec, {x: p.x, y: deck, h: p.spec.h * k, yaw: p.yaw, pose: P, t,
        face: p.face(ramp(t, p.tThrow, p.tThrow + 0.3)), look: [glance * 0.6, -0.2]});
      // the papers go with the throwing hand as the other lets go (no jump from the chest to the hand)
      if (t < p.tThrow) {
        const mid: Pt = [(a.hands[0][0] + a.hands[1][0]) / 2, (a.hands[0][1] + a.hands[1][1]) / 2 - a.R * 0.2];
        const w = smooth(held);
        heldPapers(F, [lerp(a.hands[1][0], mid[0], w), lerp(a.hands[1][1], mid[1], w)], a.R * 0.75, lerp(-0.4, -0.15, w), 4);
      }
      p.hand = a.hands[1];
    }
    c.restore();
    // the sheets burst out of the hands and fly up past the lens, fanning out, tumbling
    for (const [n, p] of people.entries()) {
      const hand = p.hand ?? [p.x, railTop];
      const many = p.spec === TEEN18 || p.spec === PAL18 ? 14 : 8;
      for (let q = 0; q < many; q++) {
        const sd = n * 100 + q;
        const u = t - p.tThrow - 0.04 * rnd(sd, 1);
        if (u <= 0) continue;
        const tau = 0.55 + 0.25 * rnd(sd, 2);
        const go = tau * (1 - Math.exp(-u / tau));
        const vx = rsym(sd, 3) * 900 + 250;
        const vy = -(1900 + 900 * rnd(sd, 4));
        const x = hand[0] + vx * go + 50 * Math.sin(u * (3 + 2 * rnd(sd, 5)) + sd);
        const y = hand[1] + vy * go + 90 * u;
        const R = WIN_M * (0.22 + 0.16 * rnd(sd, 6));
        paperSheet(F, [x, y], R, rsym(sd, 7) * 1.5 + u * (2 + 3 * rnd(sd, 8)), Math.cos(u * (5 + 4 * rnd(sd, 9)) + sd), sd);
      }
    }
  });
  F.post.vignette = 0.3;
  void s;
}

/** A flying exam sheet seen close: thin (no thickness band), its long edges bowed a little, the
 *  front printed in faint rows of abstract marks; flip -1..1 its turn about the long axis (the back,
 *  shown when flip < 0, is a shade greyer). Drawn from transformed points so the edge stays even. */
function paperSheet(F: Frame, p: Pt, R: number, rot: number, flip: number, seed: number): void {
  const c = F.ctx;
  const w = R * 0.55;
  const h = R * 0.75;
  const f = Math.max(0.1, Math.abs(flip));
  const cs = Math.cos(rot);
  const sn = Math.sin(rot);
  const q = (x: number, y: number): Pt => [p[0] + x * cs - y * f * sn, p[1] + x * sn + y * f * cs];
  // the curl shows less as the sheet turns edge-on (else it reads as a tube)
  const bow = (0.1 + 0.12 * rnd(seed, 11)) * w * Math.sign(flip || 1) * f;
  const front = flip > 0;
  const base = surf(F, C('#F5F2EA'), front ? 0.95 : 0.72);
  const path = (): void => {
    const a = q(-w, -h);
    const b = q(w, -h);
    const d = q(w, h);
    const e = q(-w, h);
    // a curled sheet: both long edges bend the same way (a quadratic's control twice the bulge out)
    const k0 = q(w + 2 * bow, 0);
    const k1 = q(-w + 1.2 * bow, 0);
    c.beginPath();
    c.moveTo(a[0], a[1]);
    c.lineTo(b[0], b[1]);
    c.quadraticCurveTo(k0[0], k0[1], d[0], d[1]);
    c.lineTo(e[0], e[1]);
    c.quadraticCurveTo(k1[0], k1[1], a[0], a[1]);
    c.closePath();
  };
  // the bow shades one half across the sheet a little
  const g0 = q(-w, 0);
  const g1 = q(w, 0);
  const g = c.createLinearGradient(g0[0], g0[1], g1[0], g1[1]);
  g.addColorStop(0, css(shade(base, -0.07)));
  g.addColorStop(0.55, css(base));
  g.addColorStop(1, css(shade(base, 0.02)));
  path();
  c.fillStyle = g;
  c.fill();
  c.lineWidth = Math.max(0.8 / F.px(), R * 0.014);
  c.lineJoin = 'round';
  c.strokeStyle = css(F.ink(base), 0.8);
  c.stroke();
  if (!front || f < 0.25) return;
  // the print: a header row, then rows of marks of uneven length
  c.strokeStyle = css(mix(base, F.ink(base), 0.45), 0.55 * clamp((f - 0.25) / 0.3));
  c.lineCap = 'round';
  c.lineWidth = Math.max(0.7 / F.px(), R * 0.022 * f);
  c.beginPath();
  for (let i = 0; i < 7; i++) {
    const y = -h * 0.72 + i * h * 0.22;
    const x0 = -w * (i === 0 ? 0.4 : 0.74);
    const x1 = i === 0 ? w * 0.4 : w * (0.2 + 0.52 * rnd(seed * 7 + i, 12));
    const s0 = q(x0, y);
    const s1 = q(x1, y);
    c.moveTo(s0[0], s0[1]);
    c.lineTo(s1[0], s1[1]);
  }
  c.stroke();
}

const FLOCK_M = 38;
const FLOCK_X0 = 960 - ((12 * 3.6 + 4.4) * FLOCK_M) / 2;
const FLOCK_YG = 1010;

export function flock(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = JUNE;
  world(F, {hor: 1010, g: 120, season: 'summer', wind: 0.5});
  // the camera rises with the papers
  const rise = smoother(clamp((t - 121.4) / 5.6));
  F.cam = Cam.at(lerp(960, 1080, rise), lerp(560, -620, rise), lerp(1.0, 0.92, rise));
  sky(F, {p: 0.03});
  clouds(F, {p: 0.05, kind: 'cumulus', n: 4, y0: 520, y1: 900, size: 1.2, tower: 0.75, seed: 81});
  clouds(F, {p: 0.06, kind: 'cirrus', n: 3, y0: -400, y1: 200, seed: 82, alpha: 0.7});
  F.layer(0.75, () => {
    const c = F.ctx;
    c.fillStyle = css(F.tone(C('#BDB8AE'), 0.75, 0.75));
    c.fillRect(-3000, FLOCK_YG, 8000, 600);
    const b = teachingBuilding(F, FLOCK_X0, FLOCK_YG, {m: FLOCK_M, seed: 1,
      open: (i, j) => ramp(t, 120.9 + 0.08 * Math.abs(i - 6) + 0.1 * (4 - j) + 0.25 * rnd(i * 7 + j, 33),
        121.3 + 0.08 * Math.abs(i - 6) + 0.1 * (4 - j) + 0.25 * rnd(i * 7 + j, 33))});
    const from: Array<[number, number]> = [];
    for (let j = 0; j < 5; j++) for (let i = 0; i < 12; i++) {
      const r = b.windows[j][i];
      from.push([r.x + r.w * 0.75, r.y + r.h * 0.5]);
    }
    flockOf(F, {t0: 121.0, from, n: 560, spread: 3.0, to: [1500, -1500], size: 46, seed: 7, lensAt: 127.3});
  });
  // the white of the paper fills the frame by 127.48 and holds into the next part
  F.post.fadeCol = [1, 0.98, 0.95];
  F.post.fade = ramp(t, 127.05, 127.48);
  F.post.vignette = 0.25 * (1 - rise);
  void s;
}

void H;
void easeOut;
void lerp;
void (null as unknown as RGB);





