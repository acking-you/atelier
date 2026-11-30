/**
 * Part 2 helpers (sch): the rooms.
 *
 *   dormShot   82.59 - 87.02  the moonlit dorm, two top bunks end to end: the Teen (14) hugs his knees
 *                             over the phone that does not ring; the screen goes dark; he turns to the
 *                             wall; the Pal on the next bunk leans out with a bag of snacks; on the bar
 *                             (85.31) the Teen turns back, hesitates, smiles and takes one
 *   studyShot  87.02 - 89.80  evening self-study from the back: rows of bent heads, books stacked like
 *                             blocks; the Teen (15) lifts his head to the moon in the window
 *   exam       107.53 - 111.97  the exam hall in June (18), from the back, pushing in; among the bent
 *                             heads he looks up at the clock, then back down
 *   examClose  111.97 - 114.19  facing him: the pen, the sweat
 *   clockShot  114.19 - 116.42  the clock in the June glare: a hot window patch across it, dust in the beam,
 *                               a fan's shadow sweeping the patch every two beats; the second hand on
 *                               the beats; the light whitening toward the bell
 *   examBell   116.42 - 118.64  the bell: pens down all round; he leans back and breathes out
 *
 * Figures in the rooms take their yaw from the camera's (yawIn), and seats behind or right at the lens
 * are left empty (near), so a camera may turn round in a room.
 */
import {Frame} from '../kit/frame';
import {Light, mixLight} from '../kit/light';
import {H, Pt, TAU, W, clamp, css, hex, keys, lerp, mix, ramp, rnd, smooth} from '../kit/core';
import type {Clock} from '../film/shots';
import {beatAt, beatTime} from '../kit/timeline';
import {FACES, Face, Pose, blendFace, hero, over, pal, person, sitPose, student} from '../kit/people';
import type {Anchors, Spec} from '../kit/people';
import {phone} from '../kit/people/props';
import {glowAt} from '../kit/sets/paint';
import {Persp, PerspOpts, V3} from '../kit/sets/persp';
import {ROOM_LIGHTS, Seat, classroom, dorm, examHall} from '../kit/sets/interiors';
import type {ExamAnchors} from '../kit/sets/interiors';
import {motes} from '../kit/world';
import {BEAT0, BEAT_S} from '../kit/timeline';

const TEEN14 = hero(14, {backpack: false});
const TEEN15 = hero(15, {backpack: false});
const TEEN18 = hero(18, {costume: 'school', backpack: false});
const PAL14 = {...pal(15), outfit: {...pal(15).outfit, back: null}};

/** The yaw of a figure facing room direction phi (0 toward +z, the blackboard) seen by a camera of
 *  yaw camYaw. */
const yawIn = (camYaw: number, phi = 0): number => Math.PI - phi + camYaw;

/** A seated student bent over a desk, writing: upper arms down and forward, forearms on the desk,
 *  the pen hand moving a little on its own clock. */
function writing(t: number, seed: number, k = 1): Pose {
  const sc = Math.sin(t * (5 + 2 * rnd(seed, 1)) + seed) * 0.05 * k;
  const lean = 0.3 + 0.06 * rnd(seed, 2);
  return over(sitPose(t, seed), {lean, tilt: 0.4, lS: 0.25, lE: 1.1, lA: 0.38, lF: -0.55,
    rS: 0.3 + sc, rE: 1.05 - sc * 0.5, rA: 0.3, rF: -0.45});
}

function blendPose(a: Pose, b: Pose, w: number): Pose {
  const out = {...a};
  for (const k of Object.keys(a) as (keyof Pose)[]) out[k] = lerp(a[k], b[k], clamp(w));
  return out;
}

/** Draw a seated figure at a seat (its height in metres scaled by the seat). */
function seated(F: Frame, spec: Spec, s: Seat, P: Pose, yaw: number, face: Face, metres: number, look?: Pt): Anchors {
  return person(F, spec, {x: s.at[0], y: s.at[1], h: metres * s.s, yaw, pose: P, face, t: F.t, look});
}

/** True when a seat is too near the lens (or behind it) to draw a figure there. */
const near = (s: Seat, f: number, d = 0.95): boolean => s.s > f / d || s.s <= 0;

/** A pen in a hand: a short stroke toward the paper. */
function pen(F: Frame, hand: Pt, R: number, ang: number): void {
  const c = F.ctx;
  c.lineCap = 'round';
  c.strokeStyle = css(F.ink(F.tone(hex('#2E4E8E'), F.p, 0.6)));
  c.lineWidth = R * 0.14;
  c.beginPath();
  c.moveTo(hand[0] - Math.cos(ang) * R * 0.25, hand[1] - Math.sin(ang) * R * 0.25);
  c.lineTo(hand[0] + Math.cos(ang) * R * 0.9, hand[1] + Math.sin(ang) * R * 0.9);
  c.stroke();
}

/** A manga sweat drop (round foot, pointed top) at p, size R. */
function sweat(F: Frame, p: Pt, R: number, a = 1): void {
  if (a <= 0.01) return;
  const c = F.ctx;
  c.save();
  c.globalAlpha = a;
  c.beginPath();
  c.moveTo(p[0], p[1] - R * 1.6);
  c.quadraticCurveTo(p[0] + R * 1.05, p[1] - R * 0.1, p[0], p[1] + R * 0.6);
  c.quadraticCurveTo(p[0] - R * 1.05, p[1] - R * 0.1, p[0], p[1] - R * 1.6);
  c.fillStyle = css(mix(hex('#CFE8FF'), [1, 1, 1], 0.3));
  c.fill();
  c.strokeStyle = css(hex('#5E8CC0'));
  c.lineWidth = R * 0.16;
  c.stroke();
  c.fillStyle = '#ffffff';
  c.beginPath();
  c.ellipse(p[0] - R * 0.3, p[1] - R * 0.15, R * 0.18, R * 0.28, 0.3, 0, TAU);
  c.fill();
  c.restore();
}

/** A bag of snacks held at p: a crinkled pillow bag in foil colours, line art. */
function snackBag(F: Frame, p: Pt, R: number, rot: number): void {
  const c = F.ctx;
  const fill = F.tone(hex('#E8574A'), F.p, 0.85);
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  c.beginPath();
  c.moveTo(-R * 0.55, -R * 0.75);
  for (let i = 0; i <= 6; i++) c.lineTo(-R * 0.55 + (i * R * 1.1) / 6, -R * 0.75 + (i % 2 ? -R * 0.07 : 0));
  c.quadraticCurveTo(R * 0.7, 0, R * 0.55, R * 0.75);
  for (let i = 6; i >= 0; i--) c.lineTo(-R * 0.55 + (i * R * 1.1) / 6, R * 0.75 + (i % 2 ? R * 0.07 : 0));
  c.quadraticCurveTo(-R * 0.7, 0, -R * 0.55, -R * 0.75);
  c.fillStyle = css(fill);
  c.fill();
  c.lineWidth = Math.max(1, R * 0.06);
  c.strokeStyle = css(F.ink(fill));
  c.stroke();
  c.fillStyle = css(F.tone(hex('#F6D04A'), F.p, 0.9));
  c.beginPath();
  c.ellipse(0, -R * 0.05, R * 0.3, R * 0.24, 0, 0, TAU);
  c.fill();
  c.fillStyle = css([1, 1, 1], 0.45);
  c.fillRect(-R * 0.4, -R * 0.55, R * 0.1, R * 0.9);
  c.restore();
}

/** One snack (a small round biscuit) between the fingers at p. */
function snack(F: Frame, p: Pt, R: number): void {
  const c = F.ctx;
  const fill = F.tone(hex('#E2B46A'), F.p, 0.9);
  c.beginPath();
  c.ellipse(p[0], p[1], R, R * 0.8, 0.3, 0, TAU);
  c.fillStyle = css(fill);
  c.fill();
  c.lineWidth = Math.max(1, R * 0.15);
  c.strokeStyle = css(F.ink(fill));
  c.stroke();
}

// ---- the dorm ---------------------------------------------------------------------------------------
// Two top bunks along the left wall end to end: the Teen's (1.4 - 3.35 m, he sits at its far end) and
// the Pal's (3.9 - 5.85 m, at its near end), the gap between them. Room directions for the figures:
// phi 0 faces the window (+z), PI / 2 the aisle (+x).
const TEEN_BED: V3 = [0.5, 1.55, 3.0];
const PAL_BED: V3 = [0.5, 1.55, 4.42];
const DORM_SEED = 3; // no curtain or clothes in the gap between the two top bunks

/** The Teen on his bunk: knees up, the phone in both hands until it is lowered; phi his facing. */
function teenInBed(F: Frame, P3: Persp, camYaw: number, phi: number, o: {lowered: number; glow: number; curl: number;
  takeU: number; face: Face; turn?: number; look?: Pt}): Anchors {
  const t = F.t;
  const q = P3.pt(TEEN_BED);
  const sc = P3.s(TEEN_BED);
  let P = over(sitPose(t, 3), {lH: 2.05, lK: 2.55, rH: 1.95, rK: 2.45, lW: 0.15, rW: 0.2,
    lean: 0.16 + 0.16 * o.curl, tilt: lerp(0.3, 0.12, o.lowered) + 0.2 * o.curl});
  const hold = 1 - o.lowered;
  // the phone held up in both hands, then the arms fold round the knees
  P = over(P, {lS: lerp(0.75, 1.2, hold), lE: lerp(1.35, 1.6, hold), lA: 0.25, rS: lerp(0.8, 1.15, hold),
    rE: lerp(1.3, 1.65, hold), rA: 0.3});
  const reach = Math.sin(Math.PI * Math.min(1, o.takeU * 1.25));
  P.rS = lerp(P.rS, 1.55, reach);
  P.rE = lerp(P.rE, 0.25, reach);
  P.rA = lerp(P.rA, 0.12, reach);
  P.turn = o.turn ?? 0;
  const a = person(F, TEEN15, {x: q[0], y: q[1], h: 1.65 * sc, yaw: yawIn(camYaw, phi), pose: P, face: o.face, t,
    look: o.look ?? [0, hold > 0.5 ? 0.7 : 0.1]});
  const mid: Pt = [(a.hands[0][0] + a.hands[1][0]) / 2, (a.hands[0][1] + a.hands[1][1]) / 2];
  if (hold > 0.05) phone(F, [mid[0], mid[1] - a.R * 0.15], a.R * 0.62, {face: 1, glow: o.glow, rot: 0.15});
  if (o.glow > 0.02) glowAt(F.ctx, mid[0], mid[1] - a.R * 0.6, a.R * 3.4, hex('#A8D4FF'), 0.55 * o.glow * hold, 0.9);
  if (o.takeU > 0.55) snack(F, a.hands[1], a.R * 0.15);
  return a;
}

/** The Pal at the near end of his bunk, cross-legged; reach 0..1 holds the bag out toward the Teen. */
function palInBed(F: Frame, P3: Persp, camYaw: number, phi: number, reach: number, rustle: number, face: Face): void {
  const t = F.t;
  const q = P3.pt(PAL_BED);
  const sc = P3.s(PAL_BED);
  let P = over(sitPose(t, 5), {lH: 1.9, lK: 2.5, rH: 1.7, rK: 2.4, lW: 0.45, rW: 0.35, lean: 0.12 + 0.3 * reach});
  P = over(P, {rS: lerp(0.6, 1.5, reach) + rustle, rE: lerp(1.3, 0.25, reach), rA: lerp(0.25, 0.2, reach),
    lS: 0.55, lE: 1.2, lA: 0.4, tilt: 0.08 - 0.12 * reach});
  const b = person(F, PAL14, {x: q[0], y: q[1], h: 1.6 * sc, yaw: yawIn(camYaw, phi), pose: P, face, t});
  if (reach > 0.02) snackBag(F, [b.hands[1][0], b.hands[1][1] - b.R * 0.3], b.R * 0.8, 0.3 + rustle * 2);
}

/** 82.59 - 85.31, wide from the door: the dark room, the moon in the window at the end, the one glow
 *  of his phone; it goes dark on the beat (83.64); he lowers it and turns to the wall; on his bunk
 *  the Pal sits up and reaches for his bag of snacks. */
export function dormShot(F: Frame, s: Clock): void {
  F.light = ROOM_LIGHTS.moon;
  const t = F.t;
  const u = smooth(s.u);
  const cam: PerspOpts = {x: 960, y: 560, f: 900 + 70 * u, eye: [2.45, 2.05, 0.3 + 0.25 * u], yaw: -0.16, pitch: -0.1};
  const P3 = new Persp(cam);
  const glow = 0.95 * (1 - ramp(t, 83.62, 83.8));
  const lowered = ramp(t, 83.85, 84.3);
  const curl = ramp(t, 84.3, 84.9);
  const phi = keys(t, [[84.1, Math.PI / 2], [84.8, -Math.PI / 2 + 0.25]]);
  let fc: Face = blendFace(FACES.neutral, FACES.wistful, ramp(t, 82.7, 83.4));
  fc = blendFace(fc, FACES.sad, ramp(t, 83.7, 84.3) * 0.7);
  dorm(F, {phone: 0, cam, seed: DORM_SEED, who: (_seat, i) => {
    if (i === 3) teenInBed(F, P3, cam.yaw ?? 0, phi, {lowered, glow, curl, takeU: 0, face: fc});
    if (i === 1) {
      const up = ramp(t, 84.6, 85.2);
      palInBed(F, P3, cam.yaw ?? 0, lerp(Math.PI / 2 + 0.4, Math.PI - 0.2, up), 0.35 * up, 0,
        blendFace(FACES.neutral, {...FACES.wistful, browTilt: 0.35}, ramp(t, 83.8, 84.3)));
    }
  }});
  F.post.vignette = 0.55;
  F.post.bright = 1.12;
}

/** 85.31 - 87.02, from the aisle at the gap between the bunks: the Teen curled toward the wall, the
 *  Pal holding the bag across and rustling it; the Teen looks over his shoulder, turns, hesitates,
 *  smiles and takes one. */
export function dormClose(F: Frame, s: Clock): void {
  F.light = ROOM_LIGHTS.moon;
  const t = F.t;
  const u = smooth(s.u);
  const cam: PerspOpts = {x: 960, y: 560, f: 1100 + 60 * u, eye: [2.8, 1.95, 3.42], yaw: -1.42, pitch: -0.04};
  const P3 = new Persp(cam);
  const look = ramp(t, 85.42, 85.7);
  const phi = keys(t, [[85.62, -Math.PI / 2 + 0.25], [86.05, 0.45]]);
  const takeU = clamp((t - 86.28) / 0.72);
  const rustle = Math.sin(t * 17) * 0.07 * (1 - ramp(t, 85.5, 85.65));
  let fc: Face = blendFace(FACES.sad, {...FACES.surprised, mouth: 0.12}, look * 0.6);
  fc = blendFace(fc, {...FACES.wistful, low: 0.3}, ramp(t, 85.95, 86.15));
  fc = blendFace(fc, FACES.smile, ramp(t, 86.2, 86.6));
  dorm(F, {phone: 0, cam, seed: DORM_SEED, who: (_seat, i) => {
    if (i === 3) {
      teenInBed(F, P3, cam.yaw ?? 0, phi, {lowered: 1, glow: 0, curl: 1 - ramp(t, 85.7, 86.1), takeU, face: fc,
        turn: 0.9 * look * (1 - ramp(t, 85.65, 86.05)), look: [0.8 * look, 0.15]});
    }
    if (i === 1) {
      const fcP = blendFace(FACES.smile, FACES.laugh, ramp(t, 86.5, 86.8) * 0.8);
      palInBed(F, P3, cam.yaw ?? 0, Math.PI - 0.35, 1 - 0.35 * ramp(t, 86.6, 87.0), rustle, fcP);
    }
  }});
  F.post.vignette = 0.5;
  F.post.bright = 1.12;
}

// ---- night study --------------------------------------------------------------------------------------
export function studyShot(F: Frame, s: Clock): void {
  const u = smooth(s.u);
  F.light = ROOM_LIGHTS.tubes;
  const ME = 15;
  const up = ramp(F.t, 88.08, 88.5) * (1 - ramp(F.t, 89.3, 89.7));
  classroom(F, {out: 'moon', cam: {eye: [4.55 - 0.2 * u, 2.25 - 0.08 * u, 0.3 + 0.45 * u], pitch: -0.3, f: 820},
    who: (seat, i) => {
      if (i === ME) {
        const P = writing(F.t, 1, 1.4 * (1 - up));
        P.tilt = lerp(P.tilt, -0.05, up);
        P.turn = -0.7 * up;
        P.lean = lerp(P.lean, 0.12, up);
        const a = seated(F, TEEN15, seat, P, Math.PI - 0.12, blendFace(FACES.tired, FACES.wistful, up), 1.65);
        pen(F, a.hands[1], a.R * 0.5, -2.2 + 0.6 * up);
        return;
      }
      if (rnd(i, 61) < 0.08) return; // an empty seat or two
      seated(F, student(i, 4), seat, writing(F.t, i, 1), Math.PI + (rnd(i, 62) - 0.5) * 0.3, FACES.tired,
        1.55 + 0.12 * rnd(i, 63));
    }});
  F.post.vignette = 0.4;
}

// ---- the exam ----------------------------------------------------------------------------------------------
/** The wall clock: the second hand jumps a quarter turn on every beat (a bar a minute), reaching
 *  eleven sharp on the bell at 116.42; each tick overshoots a little and settles. */
function clockSec(t: number): number {
  const [k] = beatAt(t);
  const [kb] = beatAt(116.42 + 0.01);
  const since = t - beatTime(k);
  return 11 * 3600 - 15 * Math.max(0, kb - k) + 1.2 * Math.exp(-since * 16) * Math.sin(since * 40);
}

/** The June glare: warm noon to white by the bell. */
function examLight(t: number): Light {
  // noon from the left windows: a warm key, a cooler fill on what faces away, less light from the lens
  const noon: Light = {...ROOM_LIGHTS.june, key: hex('#FFEFD2'), shade: hex('#979CAA'), front: 0.55, warm: 0.08};
  return mixLight(noon, {...noon, key: hex('#FFFFFF'), fog: hex('#FFFFFF'), upper: hex('#FBFAF6'), front: 0.7},
    ramp(t, 107.53, 116.42));
}

const SEAT18 = 9;

interface ExamCam extends Partial<PerspOpts> {f: number}

/** The hall with everyone in it: writing until settle rises, then heads up and stretching. */
function examRoom(F: Frame, cam: ExamCam, me: (seat: Seat, yaw: number) => void,
  o: {settle?: number; clear?: number} = {}): ExamAnchors {
  F.light = examLight(F.t);
  const yaw = yawIn(cam.yaw ?? 0);
  const settle = o.settle ?? 0;
  return examHall(F, {clock: clockSec(F.t), glare: 0.4 + 0.6 * ramp(F.t, 107.5, 116.4), cam,
    who: (seat, i) => {
      if (i === SEAT18) return me(seat, yaw);
      if (near(seat, cam.f, o.clear ?? 0.95)) return;
      const w = settle * (0.7 + 0.3 * rnd(i, 74));
      const stretch = rnd(i, 75) < 0.25 ? w : 0;
      let P = writing(F.t, i);
      if (w > 0) {
        P = blendPose(P, over(sitPose(F.t, i), {lean: -0.08, tilt: -0.12, lS: 0.4, rS: 0.35, lE: 0.5, rE: 0.5}), w);
        P = over(P, {lS: 2.7, rS: 2.75, lE: 0.3, rE: 0.25, lA: 0.35, rA: 0.35, tilt: -0.3, lean: -0.1}, stretch);
      }
      const down = 1 - w;
      const fc = blendFace({...FACES.tired, open: 0.72, lid: 0.55}, rnd(i, 76) < 0.4 ? FACES.smile : FACES.neutral, w);
      seated(F, student(i, 7), seat, P, yaw + (rnd(i, 72) - 0.5) * 0.25, fc, 1.6 + 0.1 * rnd(i, 73),
        [(rnd(i, 77) - 0.5) * 0.4 * w, 0.85 * down]);
    }});
}

export function exam(F: Frame, s: Clock): void {
  const u = smooth(s.u);
  // he looks up at the clock on the bar (109.75) and back down to the paper by the next (111.0)
  const up = ramp(F.t, 109.75, 110.15) * (1 - ramp(F.t, 110.9, 111.35));
  const A = examRoom(F, {eye: [lerp(3.6, 3.1, u), lerp(2.3, 2.05, u), lerp(0.2, 1.0, u)], yaw: -0.05 * u, pitch: lerp(-0.3, -0.22, u),
    f: lerp(820, 900, u)}, (seat, yaw) => {
    const P = writing(F.t, 2, 1.3 * (1 - up));
    P.tilt = lerp(P.tilt, -0.32, up);
    P.lean = lerp(P.lean, 0.1, up);
    const a = seated(F, TEEN18, seat, P, yaw - 0.1, FACES.determined, 1.72);
    pen(F, a.hands[1], a.R * 0.5, -2.2);
  }, {clear: 0.8});
  sunShafts(F, A, 0.8 + 0.4 * u);
  F.post.vignette = 0.35;
  F.post.bright = 1 + 0.05 * ramp(F.t, 107.5, 112);
}

/** The noon sun's shafts through the three left windows, down through the air to their patches on the
 *  floor, and dust turning in them (drawn over the room; a the strength). */
function sunShafts(F: Frame, A: ExamAnchors, a: number): void {
  const P = A.room.P;
  const sun: V3 = [-0.8, 0.9, 0.25];
  const noon = examLight(107.53);
  const col = mix(noon.key, hex('#FFE2B4'), 0.5);
  const shafts: Pt[][] = [];
  for (const z of [2.4, 5.3, 8.2]) {
    const pts: Pt[] = [];
    for (const [v, dz] of [[1.0, -1.2], [1.0, 1.2], [2.7, 1.2], [2.7, -1.2]] as const) {
      const w: V3 = [0, v, z + dz];
      const s = v / sun[1];
      const f: V3 = [-sun[0] * s, 0, z + dz - sun[2] * s];
      if (P.depth(w) > 0.3) pts.push(P.pt(w));
      if (P.depth(f) > 0.3) pts.push(P.pt(f));
    }
    if (pts.length >= 3) shafts.push(hull2(pts));
  }
  const path = (c: CanvasRenderingContext2D, grow = 0) => {
    for (const Q of shafts) polyPath(c, Q, grow);
  };
  const low = mix(mix(noon.shade, hex('#C9B9A6'), 0.6), hex('#FFFFFF'), 0.65);
  F.screen(() => {
    const c = F.ctx;
    c.save();
    // the room out of the shafts a shade lower, so the sun in them reads (three nested steps soften
    // the edges)
    c.globalCompositeOperation = 'multiply';
    c.fillStyle = css([Math.cbrt(low[0]), Math.cbrt(low[1]), Math.cbrt(low[2])]);
    for (const grow of [-10, 0, 10]) {
      c.beginPath();
      c.rect(-10, -10, W + 20, H + 20);
      path(c, grow);
      c.fill('evenodd');
    }
    c.globalCompositeOperation = 'screen';
    c.fillStyle = css(col, 0.06 * a);
    for (const grow of [-12, 0, 12]) {
      c.beginPath();
      path(c, grow);
      c.fill();
    }
    c.restore();
  });
  F.ctx.save();
  F.ctx.beginPath();
  path(F.ctx);
  F.ctx.clip();
  motes(F, {x0: 0, y0: 140, x1: W * 0.6, y1: 940, n: 110, col: hex('#FFF6E0'), alpha: 0.9 * a, seed: 31});
  F.ctx.restore();
}

/** Convex hull of screen points (monotone chain). */
function hull2(P: Pt[]): Pt[] {
  const Q = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o: Pt, a: Pt, b: Pt) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: Pt[] = [];
  for (const p of Q) {
    while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop();
    lo.push(p);
  }
  const up: Pt[] = [];
  for (let i = Q.length - 1; i >= 0; i--) {
    const p = Q[i];
    while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop();
    up.push(p);
  }
  return lo.slice(0, -1).concat(up.slice(0, -1));
}

export function examClose(F: Frame, s: Clock): void {
  const tt = F.t - 111.97;
  const u = smooth(s.u);
  examRoom(F, {eye: [3.3, 1.25, 4.79 - 0.06 * u], yaw: Math.PI + 0.3, pitch: -0.08, f: 1100}, (seat, yaw) => {
    const P = writing(F.t, 2, 1.6);
    P.tilt = 0.32;
    const fc = blendFace(FACES.determined, {...FACES.tired, browTilt: 0.6}, 0.35 + 0.3 * Math.sin(tt * 1.3));
    const a = seated(F, TEEN18, seat, P, yaw, fc, 1.72, [0.05, 0.9]);
    pen(F, a.hands[1], a.R * 0.5, 2.0);
    const k = clamp((tt - 0.6) / 1.4);
    sweat(F, [a.head[0] + a.R * 0.85, a.head[1] - a.R * 0.25 + k * a.R * 0.9], a.R * 0.15, ramp(tt, 0.4, 0.7));
  }, {clear: 1.5});
  F.post.vignette = 0.4;
  F.post.bright = 1.05 + 0.04 * F.seg(111.97, 114.19);
}

/** The window's sun on the back wall, in metres from the clock's centre (x right, y down): two by two
 *  panes leaning right (the sun high on the left), the frame's bars left as gaps. */
function sunPanes(k: number, cx: number, cy: number): Pt[][] {
  const out: Pt[][] = [];
  const lean = 0.36;
  const slope = 0.1;
  const at = (x: number, y: number): Pt => [cx + k * (x + lean * y), cy + k * (y + slope * x)];
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
    const x0 = -1.12 + i * 0.56;
    const y0 = -0.62 + j * 0.8;
    const x1 = x0 + 0.5;
    const y1 = y0 + 0.73;
    out.push([at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)]);
  }
  return out;
}

const polyPath = (c: CanvasRenderingContext2D, Q: Pt[], grow = 0): void => {
  const mx = Q.reduce((s, p) => s + p[0], 0) / Q.length;
  const my = Q.reduce((s, p) => s + p[1], 0) / Q.length;
  Q.forEach((p, i) => {
    const d = Math.hypot(p[0] - mx, p[1] - my) || 1;
    const x = p[0] + ((p[0] - mx) / d) * grow;
    const y = p[1] + ((p[1] - my) / d) * grow;
    if (i === 0) c.moveTo(x, y);
    else c.lineTo(x, y);
  });
  c.closePath();
};

export function clockShot(F: Frame, s: Clock): void {
  const t = F.t;
  const u = smooth(s.u);
  // the back wall square on, the clock high and right of centre, the blackboard's top at the foot;
  // a slow push in
  const A = examRoom(F, {eye: [3.55, 2.6, 8.25 + 0.12 * u], yaw: 0, pitch: 0, f: 1300}, () => undefined, {clear: 3});
  const [cx, cy] = A.clock.c;
  const k = A.clock.r / 0.2; // screen px per metre of wall
  const g = ramp(t, 115.3, 116.42); // the glare whitening toward the bell
  const panes = sunPanes(k, cx, cy);
  const L = examLight(107.53); // the noon before the whitening
  const warm = mix(L.key, hex('#FFE0B0'), 0.6);
  // the room as drawn is the wall in the sun; out of the sun it takes the fill alone (three nested
  // steps make the patch's edge soft), and what stands in the beam throws its shadow into the patch
  const out = mix(mix(L.shade, hex('#C9B9A6'), 0.6), hex('#FFFFFF'), 0.5 * g);
  const step = css([Math.cbrt(out[0]), Math.cbrt(out[1]), Math.cbrt(out[2])]);
  const tl = panes[0][0];
  const tr = panes[2][1];
  const bl = panes[1][3];
  const beam = (c: CanvasRenderingContext2D) => {
    c.moveTo(tl[0], tl[1]);
    c.lineTo(tr[0], tr[1]);
    c.lineTo(tr[0] - 1612, tr[1] - 2028);
    c.lineTo(bl[0] - 1612, bl[1] - 2028);
    c.lineTo(bl[0], bl[1]);
    c.closePath();
  };
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalCompositeOperation = 'multiply';
    c.fillStyle = step;
    for (const grow of [-4, 1.5, 7]) {
      c.beginPath();
      c.rect(-10, -10, W + 20, H + 20);
      for (const Q of panes) polyPath(c, Q, grow);
      c.fill('evenodd');
    }
    // in the patch: the clock's own shadow, and the fan's blades sweeping through every two beats
    c.beginPath();
    for (const Q of panes) polyPath(c, Q, 7);
    c.clip();
    const rr = A.clock.r;
    c.save();
    c.beginPath();
    c.rect(0, 0, W, H);
    c.arc(cx, cy, rr * 1.01, 0, TAU, true);
    c.clip('evenodd');
    for (const grow of [7, 2, -3]) {
      c.beginPath();
      c.ellipse(cx + 0.07 * k, cy + 0.09 * k, rr + grow, rr + grow, 0, 0, TAU);
      c.fill();
    }
    c.restore();
    const fx = cx - 0.6 * k;
    const fy = cy - 0.62 * k;
    const R = 1.3 * k;
    const om = TAU / 3 / (2 * BEAT_S);
    const toClock = Math.atan2((cy - fy) / 0.5, cx - fx);
    const ang = toClock + om * (t - BEAT0);
    for (let b = 0; b < 3; b++) {
      for (const [lag, sc] of [[0, 1.025], [0.02, 1], [0.04, 0.975]] as const) {
        const th = ang + (b * TAU) / 3 - lag;
        c.save();
        c.translate(fx, fy);
        c.scale(1, 0.5);
        c.rotate(th);
        c.beginPath();
        c.moveTo(R * 0.12, -R * 0.07 * sc);
        c.quadraticCurveTo(R * 0.6, -R * 0.2 * sc, R * sc, -R * 0.13 * sc);
        c.quadraticCurveTo(R * 1.05 * sc, 0, R * sc, R * 0.11 * sc);
        c.quadraticCurveTo(R * 0.6, R * 0.15 * sc, R * 0.12, R * 0.07 * sc);
        c.closePath();
        c.fill();
        c.restore();
      }
    }
    c.restore();
    // the beam through the air, from the windows off the top left down to the patch
    c.save();
    c.globalCompositeOperation = 'screen';
    c.beginPath();
    beam(c);
    c.fillStyle = css(warm, 0.08 + 0.06 * g);
    c.fill();
    // the heat of the patch: a warm bloom, growing toward the bell
    c.beginPath();
    for (const Q of panes) polyPath(c, Q, 2);
    c.fillStyle = css(warm, 0.32 + 0.3 * g);
    c.fill();
    c.restore();
    const mid = panes[3][0];
    glowAt(c, mid[0], mid[1], 1.6 * k * (1 + 0.6 * g), warm, 0.2 + 0.3 * g, 0.8, 'screen');
  });
  // dust turning in the beam
  F.ctx.save();
  F.ctx.beginPath();
  beam(F.ctx);
  F.ctx.clip();
  motes(F, {x0: 0, y0: 100, x1: tr[0], y1: bl[1], n: 90, col: hex('#FFF6E0'), alpha: 1, seed: 23});
  motes(F, {x0: 200, y0: 160, x1: tr[0], y1: bl[1], n: 40, col: hex('#FFFFFF'), alpha: 1, seed: 29});
  F.ctx.restore();
  F.post.vignette = 0.3;
  F.post.bright = 1.0 + 0.16 * g;
}

export function examBell(F: Frame, s: Clock): void {
  const tt = F.t - 116.42;
  const done = ramp(tt, 0.06, 0.5);
  const u = smooth(s.u);
  examRoom(F, {eye: [3.5, 1.3, 5.0 + 0.1 * u], yaw: Math.PI + 0.3, pitch: -0.07, f: 1000}, (seat, yaw) => {
    const P = blendPose(writing(F.t, 2, 1.3), over(sitPose(F.t, 2), {lean: -0.2, tilt: -0.28, lS: 0.3, rS: 0.25,
      lE: 0.45, rE: 0.5, lA: 0.3, rA: 0.3}), done);
    P.breath += 2.5 * Math.sin(Math.PI * clamp((tt - 0.45) / 1.3));
    const fc = blendFace(blendFace(FACES.determined, FACES.surprised, ramp(tt, 0, 0.1) * (1 - ramp(tt, 0.35, 0.6))),
      FACES.peaceful, ramp(tt, 0.5, 1.0));
    seated(F, TEEN18, seat, P, yaw, fc, 1.72, [0, -0.3 * done]);
  }, {settle: ramp(tt, 0.0, 0.45), clear: 1.6});
  F.post.vignette = 0.25;
  F.post.bright = 1.18 + 0.04 * s.u;
}

void keys;


