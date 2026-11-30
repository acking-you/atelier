/**
 * The puppet rig of a cartoon figure: a pose is a flat record of joint angles (radians), poses blend
 * key by key, and forward kinematics place the joints in a small 3-D body space that is turned by
 * the view's yaw and flattened onto the screen. Because the view is a continuous yaw (0 front,
 * +PI/2 side facing right, PI back), a view change is a turn and never a pop.
 *
 * Body space: origin at the hip centre, x to the figure's left (screen right in the front view),
 * y down, z forward. Screen: X = x cos(yaw) + z sin(yaw), depth D = z cos(yaw) - x sin(yaw)
 * (larger D is nearer the camera).
 *
 * Arms: swing S (forward from hanging), abduction A (out to the side), elbow E (forearm bends
 * forward), forearm abduction F, hand O (0 a mitten that grips, 1 an open hand, fingers spread).
 * Legs: hip H (thigh forward), knee K (shin bends back), width W, shin width V (added to W for the
 * shin: sitting astride, the thighs spread and the shins hang straight down), foot pitch P (toe up).
 * Lengths of the legs are in units of the leg length L where a pose needs them (hipH, bob, air,
 * fwd), so a pose fits any figure.
 */
import {clamp, lerp} from '../core';

export type View = 'front' | 'threeQ' | 'side' | 'back' | 'threeQBack';

/** The yaw of a named view; facing 1 turns toward screen right, -1 toward screen left. */
export function yawOf(view: View, facing: number = 1): number {
  const f = facing < 0 ? -1 : 1;
  switch (view) {
    case 'front': return 0;
    case 'threeQ': return f * Math.PI / 4;
    case 'side': return f * Math.PI / 2;
    case 'threeQBack': return f * Math.PI * 0.75;
    case 'back': return f * Math.PI;
  }
}

export const POSE_KEYS = [
  'lean', 'tilt', 'roll', 'turn', 'bob', 'air', 'fwd', 'sit', 'hipH', 'ph', 'mv', 'breath',
  'lS', 'lA', 'lE', 'lF', 'lO', 'rS', 'rA', 'rE', 'rF', 'rO',
  'lH', 'lK', 'lW', 'lV', 'lP', 'rH', 'rK', 'rW', 'rV', 'rP',
] as const;
export type PoseKey = typeof POSE_KEYS[number];
/** A pose. hipH < 0 means "stand on the lowest foot"; sit 1 puts the hip on the given y (a seat). */
export type Pose = Record<PoseKey, number>;

export const STAND: Readonly<Pose> = Object.freeze({
  lean: 0, tilt: 0, roll: 0, turn: 0, bob: 0, air: 0, fwd: 0, sit: 0, hipH: -1, ph: 0, mv: 0, breath: 0,
  lS: 0.06, lA: 0.2, lE: 0.32, lF: -0.14, lO: 0, rS: 0.0, rA: 0.17, rE: 0.26, rF: -0.11, rO: 0,
  lH: 0.02, lK: 0.08, lW: 0.05, lV: 0, lP: 0, rH: -0.03, rK: 0.05, rW: 0.02, rV: 0, rP: 0,
});

/** A pose from the standing one with some keys changed. */
export function pose(over: Partial<Pose> = {}, base: Readonly<Pose> = STAND): Pose {
  return {...base, ...over};
}

/** Normalised forward kinematics of one leg: [forward, down] of the ankle in leg lengths. */
function ankleN(h: number, k: number, w: number, v = 0): [number, number] {
  const cw = Math.cos(w);
  const cv = Math.cos(w + v);
  return [0.5 * (Math.sin(h) * cw + Math.sin(h - k) * cv), 0.5 * (Math.cos(h) * cw + Math.cos(h - k) * cv)];
}

/** The hip height (in leg lengths) that puts the lower foot on the ground. */
export function standHeight(p: Readonly<Pose>): number {
  return Math.max(ankleN(p.lH, p.lK, p.lW, p.lV)[1], ankleN(p.rH, p.rK, p.rW, p.rV)[1]);
}

function resolved(p: Readonly<Pose>): Readonly<Pose> {
  return p.hipH >= 0 ? p : {...p, hipH: standHeight(p)};
}

/** a -> b by w, key by key (the feet stay grounded through a blend of grounded poses). */
export function blend(a: Readonly<Pose>, b: Readonly<Pose>, w: number): Pose {
  w = clamp(w);
  if (w <= 0) return {...a};
  if (w >= 1) return {...b};
  const A = a.hipH < 0 && b.hipH < 0 ? a : resolved(a);
  const B = a.hipH < 0 && b.hipH < 0 ? b : resolved(b);
  const out = {} as Pose;
  for (const k of POSE_KEYS) out[k] = lerp(A[k], B[k], w);
  return out;
}

/** A pose on top of another: the deltas of `add` from STAND are added to `base` (a wave on a walk). */
export function layer(base: Readonly<Pose>, add: Partial<Pose>, w = 1): Pose {
  const out = {...base};
  for (const k of Object.keys(add) as PoseKey[]) {
    if (k === 'hipH' || k === 'sit') continue;
    out[k] = base[k] + ((add[k] as number) - STAND[k]) * w;
  }
  return out;
}

/** Replace the given keys with weight w (an arm action that overrides the walk's arm swing). */
export function over(base: Readonly<Pose>, set: Partial<Pose>, w = 1): Pose {
  const out = {...base};
  for (const k of Object.keys(set) as PoseKey[]) out[k] = lerp(base[k], set[k] as number, clamp(w));
  return out;
}

/** Swap left and right (a mirrored pose). */
export function mirror(p: Readonly<Pose>): Pose {
  const out = {...p};
  for (const s of ['S', 'A', 'E', 'F', 'O', 'H', 'K', 'W', 'V', 'P'] as const) {
    out[`l${s}` as PoseKey] = p[`r${s}` as PoseKey];
    out[`r${s}` as PoseKey] = p[`l${s}` as PoseKey];
  }
  out.roll = -p.roll;
  out.turn = -p.turn;
  return out;
}

/** Two-bone IK in the leg's plane: the ankle at (forward, down) in leg lengths -> [hip, knee]. */
export function legIK(fx: number, fy: number): [number, number] {
  const l = 0.5;
  let d = Math.hypot(fx, fy);
  d = clamp(d, 0.05, 0.999);
  const knee = Math.PI - Math.acos(clamp((l * l + l * l - d * d) / (2 * l * l), -1, 1));
  const a = Math.atan2(fx, fy) + Math.acos(clamp(d / (2 * l), -1, 1));
  return [a, knee];
}

// ---------------------------------------------------------------------------------------------
// measures and kinematics
// ---------------------------------------------------------------------------------------------
/** The lengths of one figure in world units. */
export interface Body {
  h: number;
  heads: number;
  u: number; // one head unit
  R: number; // head radius (skin)
  L: number; // hip joint to ankle
  ankle: number; // ankle height above the ground
  T: number; // hip to neck base along the torso
  neck: number;
  sw: number; // shoulder half width
  hw: number; // hip half width
  bd: number; // torso half depth
  arm: number; // shoulder to wrist
  armR: number;
  legR: number;
  handR: number;
  shoeL: number;
  shoeH: number;
  build: number;
}

const tab = (x: number, k: ReadonlyArray<readonly [number, number]>): number => {
  if (x <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) {
    if (x <= k[i][0]) return lerp(k[i - 1][1], k[i][1], (x - k[i - 1][0]) / (k[i][0] - k[i - 1][0]));
  }
  return k[k.length - 1][1];
};

/** Proportions of a figure `heads` heads tall and h world units high; build widens the body. */
export function bodyOf(heads: number, h: number, build = 1, headScale = 1): Body {
  const u = h / heads;
  const R = 0.47 * u * headScale;
  const L = tab(heads, [[3, 0.29], [4, 0.37], [4.8, 0.415], [5.2, 0.435], [6, 0.46]]) * h;
  const ankle = 0.055 * u;
  const neck = tab(heads, [[3, 0.0], [4, 0.07], [4.8, 0.13], [5.2, 0.15]]) * u;
  const T = h - ankle - L - neck - 2 * R * 0.97 - 0.03 * u;
  return {
    h, heads, u, R, L, ankle, T, neck, build,
    sw: tab(heads, [[3, 0.37], [4, 0.46], [4.8, 0.6], [5.2, 0.66]]) * u * build,
    hw: tab(heads, [[3, 0.21], [4, 0.25], [4.8, 0.32], [5.2, 0.34]]) * u * build,
    bd: tab(heads, [[3, 0.25], [4, 0.27], [4.8, 0.33], [5.2, 0.35]]) * u * build,
    arm: tab(heads, [[3, 0.95], [4, 1.3], [4.8, 1.72], [5.2, 1.9]]) * u,
    armR: tab(heads, [[3, 0.118], [4, 0.115], [4.8, 0.125], [5.2, 0.13]]) * u * Math.sqrt(build),
    legR: tab(heads, [[3, 0.145], [4, 0.14], [4.8, 0.15], [5.2, 0.155]]) * u * Math.sqrt(build),
    handR: tab(heads, [[3, 0.135], [5.2, 0.125]]) * u,
    shoeL: tab(heads, [[3, 0.36], [5.2, 0.44]]) * u,
    shoeH: tab(heads, [[3, 0.12], [5.2, 0.12]]) * u,
  };
}

/** A projected joint: screen x, y and depth (larger is nearer). */
export interface J {
  x: number;
  y: number;
  d: number;
}

export interface Limb {
  a: J; // shoulder or hip
  b: J; // elbow or knee
  c: J; // wrist or ankle
  e: J; // toe (legs) or the knuckles (arms)
  side: 1 | -1; // 1 = the figure's left
}

/** A posed, projected skeleton. */
export interface Skel {
  body: Body;
  pose: Readonly<Pose>;
  yaw: number;
  headYaw: number;
  hip: J;
  chest: J; // centre between the shoulders
  neck: J;
  head: J; // head centre
  la: Limb;
  ra: Limb;
  ll: Limb;
  rl: Limb;
  /** Project a body-space point (relative to the hip). */
  P: (x: number, y: number, z: number) => J;
  /** Unit vectors of the torso axis (up) in body space. */
  up: [number, number, number];
  fwdX: number; // screen x of the body's forward unit (sin yaw)
}

function limbDir(s: number, a: number, side: number): [number, number, number] {
  const ca = Math.cos(a);
  return [side * Math.sin(a), ca * Math.cos(s), ca * Math.sin(s)];
}

/** A point or direction in body space: x to the figure's left, y down, z forward, from the hip centre. */
export type V3 = [number, number, number];

/** The torso's points in body space, as solve() places them (bodyPoints exports them). */
function torsoPoints(B: Body, p: Readonly<Pose>): {up: V3; chest: V3; neck: V3; head: V3; sh: (side: 1 | -1) => V3} {
  const up: V3 = [0, -Math.cos(p.lean), Math.sin(p.lean)];
  const T = B.T * (1 + 0.012 * p.breath);
  const kc = T * 0.9;
  const chest: V3 = [up[0] * kc, up[1] * kc, up[2] * kc];
  const neck: V3 = [up[0] * T, up[1] * T, up[2] * T];
  const q = p.lean * 0.55 + p.tilt;
  const nl = B.neck + B.R * 0.86;
  const head: V3 = [neck[0], neck[1] - Math.cos(q) * nl, neck[2] + Math.sin(q) * nl];
  // shoulders sit just inside the torso's edge and dip with the roll (one shoulder down)
  const sh = (side: 1 | -1): V3 => [chest[0] + side * (B.sw - B.armR * 0.55),
    chest[1] + B.armR * 0.6 + side * p.roll * B.sw * 0.9, chest[2]];
  return {up, chest, neck, head, sh};
}

/** Pose a body at ground point (x, y) seen from yaw: the skeleton in screen (world) units. */
export function solve(body: Body, p0: Readonly<Pose>, x: number, y: number, yaw: number): Skel {
  const p = p0;
  const B = body;
  const cy = Math.cos(yaw);
  const sy = Math.sin(yaw);
  // the root height
  const hipH = p.hipH >= 0 ? p.hipH : standHeight(p);
  const standY = y - B.ankle - hipH * B.L;
  // seated the hip is a thigh's thickness above the seat; lying on the back (leant back past about
  // 1.2 rad) the torso's half depth above the ground, so the back rests on it
  const lie = clamp((-p.lean - 1.0) / 0.3) * clamp(p.sit);
  const seatY = y - lerp(B.legR * 0.9, B.bd * 1.02, lie);
  const rootY = lerp(standY, seatY, clamp(p.sit)) - (p.air + p.bob) * B.L;
  const rootX = x + p.fwd * B.L * sy;
  const P = (bx: number, by: number, bz: number): J => ({
    x: rootX + bx * cy + bz * sy, y: rootY + by, d: bz * cy - bx * sy,
  });
  const {up, chest, neck: neckB, head: headC, sh: shoulder} = torsoPoints(B, p);

  const arm = (side: 1 | -1, S: number, A: number, E: number, Fa: number): Limb => {
    const sh = shoulder(side);
    const u1 = limbDir(S + p.lean, A, side);
    const u2 = limbDir(S + p.lean + E, A + Fa, side);
    const l1 = B.arm * 0.5;
    const l2 = B.arm * 0.5;
    const el = [sh[0] + u1[0] * l1, sh[1] + u1[1] * l1, sh[2] + u1[2] * l1];
    const wr = [el[0] + u2[0] * l2, el[1] + u2[1] * l2, el[2] + u2[2] * l2];
    const kn = [wr[0] + u2[0] * B.handR, wr[1] + u2[1] * B.handR, wr[2] + u2[2] * B.handR];
    return {a: P(sh[0], sh[1], sh[2]), b: P(el[0], el[1], el[2]), c: P(wr[0], wr[1], wr[2]),
      e: P(kn[0], kn[1], kn[2]), side};
  };
  const leg = (side: 1 | -1, H: number, K: number, Wd: number, V: number, Pf: number): Limb => {
    const hp = [side * B.hw * 0.62, 0, 0];
    const u1 = limbDir(H, Wd, side);
    const u2 = limbDir(H - K, Wd + V, side);
    const l = B.L * 0.5;
    const kn = [hp[0] + u1[0] * l, hp[1] + u1[1] * l, hp[2] + u1[2] * l];
    const an = [kn[0] + u2[0] * l, kn[1] + u2[1] * l, kn[2] + u2[2] * l];
    const toe = [an[0], an[1] - Math.sin(Pf) * B.shoeL * 0.7, an[2] + Math.cos(Pf) * B.shoeL * 0.7];
    return {a: P(hp[0], hp[1], hp[2]), b: P(kn[0], kn[1], kn[2]), c: P(an[0], an[1], an[2]),
      e: P(toe[0], toe[1], toe[2]), side};
  };
  return {
    body: B, pose: p, yaw, headYaw: yaw + p.turn,
    hip: P(0, 0, 0), chest: P(chest[0], chest[1], chest[2]), neck: P(neckB[0], neckB[1], neckB[2]),
    head: P(headC[0], headC[1], headC[2]),
    la: arm(1, p.lS, p.lA, p.lE, p.lF), ra: arm(-1, p.rS, p.rA, p.rE, p.rF),
    ll: leg(1, p.lH, p.lK, p.lW, p.lV, p.lP), rl: leg(-1, p.rH, p.rK, p.rW, p.rV, p.rP),
    P, up, fwdX: sy,
  };
}

// ---------------------------------------------------------------------------------------------
// posing in body space: one figure against another (a child on a parent's shoulders)
// ---------------------------------------------------------------------------------------------
/** Where solve() puts the torso's joints of pose p, in body space: the shoulder joints, the hip
 *  joints, the base of the neck and the head's centre. A point placed against these can be put on
 *  the screen with the figure's Skel.P, and limbs aimed at it with armTo and legTo. */
export function bodyPoints(B: Body, p: Readonly<Pose>): {shoulder: {l: V3; r: V3}; hip: {l: V3; r: V3}; neck: V3;
  head: V3; chest: V3} {
  const tp = torsoPoints(B, p);
  return {shoulder: {l: tp.sh(1), r: tp.sh(-1)}, hip: {l: [B.hw * 0.62, 0, 0], r: [-B.hw * 0.62, 0, 0]},
    neck: tp.neck, head: tp.head, chest: tp.chest};
}

const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3, k = 1): V3 => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const dot = (a: V3, b: V3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a: V3): V3 => {
  const n = Math.hypot(a[0], a[1], a[2]) || 1;
  return [a[0] / n, a[1] / n, a[2] / n];
};

/** limbDir inverted: the swing (from straight down toward forward) and the abduction of a direction. */
function dirAngles(u: V3, side: 1 | -1): [number, number] {
  return [Math.atan2(u[2], u[1]), Math.asin(clamp(side * u[0], -1, 1))];
}

/** Two equal bones of length l from root a toward end w: the middle joint on the circle of all
 *  possible ones, at the point nearest the pole direction. An end out of reach is pulled in along
 *  the line, so the limb keeps a small bend. */
function bend2(a: V3, w: V3, l: number, pole: V3): {j: V3; end: V3} {
  let d = Math.hypot(...sub(w, a));
  const n = d > 1e-9 ? unit(sub(w, a)) : ([0, 1, 0] as V3);
  d = Math.min(d, 2 * l * REACH);
  let across = sub(pole, [n[0] * dot(pole, n), n[1] * dot(pole, n), n[2] * dot(pole, n)]);
  if (Math.hypot(...across) < 1e-6) across = Math.abs(n[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0];
  const r = Math.sqrt(Math.max(0, l * l - (d / 2) * (d / 2)));
  return {j: add(add(a, n, d / 2), unit(across), r), end: add(a, n, d)};
}

/** The arm keys that put the wrist of arm `side` on body-space point w with the elbow bent toward
 *  `pole` (a body-space direction; out and down for hands held in front of the chest, which reads
 *  from the front and from the side). Unlike armIK this is exact in depth, for points placed in
 *  body space (bodyPoints); past REACH the hand stops short on the line to w. */
export function armTo(B: Body, p: Readonly<Pose>, side: 'l' | 'r', w: V3, pole: V3): Partial<Pose> {
  const sg = side === 'l' ? 1 : -1;
  const sh = torsoPoints(B, p).sh(sg);
  const {j, end} = bend2(sh, w, B.arm * 0.5, pole);
  const [s1, a1] = dirAngles(unit(sub(j, sh)), sg);
  const [s2, a2] = dirAngles(unit(sub(end, j)), sg);
  // the elbow folds forward: E in [-PI/2, 3PI/2), the same direction whichever way it is written
  let E = s2 - s1;
  E -= 2 * Math.PI * Math.floor((E + Math.PI / 2) / (2 * Math.PI));
  return {[side + 'S']: s1 - p.lean, [side + 'A']: a1, [side + 'E']: E, [side + 'F']: a2 - a1};
}

/** The leg keys that aim the thigh of leg `side` at body-space point k (the knee lands a thigh's
 *  length along that line) and the shin at point a (sitting astride: a shin hanging over a chest). */
export function legTo(B: Body, side: 'l' | 'r', k: V3, a: V3): Partial<Pose> {
  const sg = side === 'l' ? 1 : -1;
  const hp: V3 = [sg * B.hw * 0.62, 0, 0];
  const u1 = unit(sub(k, hp));
  const kn = add(hp, u1, B.L * 0.5);
  const [h1, w1] = dirAngles(u1, sg);
  const [h2, w2] = dirAngles(unit(sub(a, kn)), sg);
  return {[side + 'H']: h1, [side + 'W']: w1, [side + 'K']: h1 - h2, [side + 'V']: w2 - w1};
}

// ---------------------------------------------------------------------------------------------
// reaching: arm angles that put a hand on a point
// ---------------------------------------------------------------------------------------------
/** The farthest a hand goes from its shoulder, as a share of the arm's length: the elbow always keeps
 *  a bend (about 43 degrees at full reach), an arm is never a straight tube. */
export const REACH = 0.93;

/** The arm keys that put the wrist of arm \`side\` ('l' or 'r') exactly on world point (tx, ty), for a
 *  figure drawn with pose p at (x, y) and yaw. The screen cannot show depth, so tz (body units, +
 *  in front of the shoulder) and lat (+ out to that arm's side) say where the hand should be across
 *  the view; the nearest such point that lands on the target is used (continuous in yaw). Closed
 *  form of the forward kinematics: the chord from shoulder to wrist has its sideways part
 *  2L sin A and the rest 2L cos A cos(E/2) at angle S + lean + E/2. A far target first takes the
 *  unseen depth (tz, lat) away; past REACH of the arm the arm points at the target, elbow still
 *  bent, and the hand stops short (reachLean leans the body in first). F must be 0 to be exact. */
export function armIK(body: Body, p: Readonly<Pose>, x: number, y: number, yaw: number, side: 'l' | 'r', tx: number,
  ty: number, tz = 0, lat = 0): {S: number; A: number; E: number; F: number} {
  const sk = solve(body, p, x, y, yaw);
  const l = side === 'l' ? sk.la : sk.ra;
  const sg = side === 'l' ? 1 : -1;
  const c = Math.cos(yaw);
  const s = Math.sin(yaw);
  const dX = tx - l.a.x;
  let by = ty - l.a.y;
  const L = body.arm * 0.5;
  const Dm = 2 * L * REACH;
  let bx0 = sg * lat;
  let bz0 = tz;
  const dep = Math.abs(bz0 * c - bx0 * s);
  if (dep > 1e-9) {
    const k = clamp(Math.sqrt(Math.max(0, Dm * Dm - dX * dX - by * by)) / dep, 0, 1);
    bx0 *= k;
    bz0 *= k;
  }
  const e = dX - (bx0 * c + bz0 * s);
  let bx = bx0 + e * c;
  let bz = bz0 + e * s;
  const D = Math.hypot(bx, by, bz);
  if (D > Dm) {
    bx *= Dm / D;
    by *= Dm / D;
    bz *= Dm / D;
  }
  const A = Math.asin(clamp((sg * bx) / (2 * L), -1, 1));
  const m = Math.hypot(by, bz);
  const E = 2 * Math.acos(clamp(m / (2 * L * Math.max(1e-6, Math.cos(A))), 0, 1));
  const S = Math.atan2(bz, by) - E / 2 - p.lean;
  return {S, A, E, F: 0};
}

/** How much more the body must lean forward (radians, up to maxLean) for arm `side` to reach world
 *  point (tx, ty) within REACH; 0 when it already does or the point is behind the figure. */
export function reachLean(body: Body, p: Readonly<Pose>, x: number, y: number, yaw: number, side: 'l' | 'r', tx: number,
  ty: number, maxLean: number): number {
  const Dm = body.arm * REACH;
  const far = (d: number): number => {
    const sk = solve(body, d === 0 ? p : {...p, lean: p.lean + d}, x, y, yaw);
    const a = side === 'l' ? sk.la.a : sk.ra.a;
    return Math.hypot(tx - a.x, ty - a.y) - Dm;
  };
  const fwd = (tx - x) * (Math.sin(yaw) >= 0 ? 1 : -1);
  if (maxLean <= 0 || Math.abs(Math.sin(yaw)) < 0.3 || fwd <= 0 || far(0) <= 0) return 0;
  if (far(maxLean) > 0) return far(maxLean) < far(0) ? maxLean : 0;
  let lo = 0;
  let hi = maxLean;
  for (let i = 0; i < 10; i++) {
    const m = (lo + hi) / 2;
    if (far(m) > 0) lo = m;
    else hi = m;
  }
  return hi;
}

/** The pose p with one arm reaching to world point (tx, ty) (see armIK), blended in by w. */
export function withReach(body: Body, p: Readonly<Pose>, x: number, y: number, yaw: number, side: 'l' | 'r', tx: number,
  ty: number, w = 1, tz = 0, lat = 0): Pose {
  const k = armIK(body, p, x, y, yaw, side, tx, ty, tz, lat);
  const out = {...p};
  const W = clamp(w);
  out[(side + 'S') as PoseKey] = lerp(p[(side + 'S') as PoseKey], k.S, W);
  out[(side + 'A') as PoseKey] = lerp(p[(side + 'A') as PoseKey], k.A, W);
  out[(side + 'E') as PoseKey] = lerp(p[(side + 'E') as PoseKey], k.E, W);
  out[(side + 'F') as PoseKey] = lerp(p[(side + 'F') as PoseKey], k.F, W);
  return out;
}

/** withReach as person's reach option uses it, with one guard: the far arm of a turned view whose
 *  reach folds it up tight with the elbow at or over the shoulder (a target close to that shoulder,
 *  above or behind it, like a child's shin on a parent's shoulders: it reads as a wing) hangs down
 *  behind the body instead, out of sight (in such a view the far hand would hide behind the body
 *  anyway). The guard grows continuously with the fold, the elbow's height and how far the view is
 *  turned; front views, near arms and open or low reaches keep the plain reach. */
export function reachTucked(body: Body, p: Readonly<Pose>, x: number, y: number, yaw: number, side: 'l' | 'r',
  tx: number, ty: number, w = 1, tz = 0, lat = 0): Pose {
  const q = withReach(body, p, x, y, yaw, side, tx, ty, w, tz, lat);
  const turned = clamp((Math.abs(Math.sin(yaw)) - 0.55) / 0.25);
  if (turned <= 0) return q;
  const key = (s: string): PoseKey => (side + s) as PoseKey;
  const fold = clamp((q[key('E')] - 2.2) / 0.4);
  if (fold <= 0) return q;
  const sk = solve(body, q, x, y, yaw);
  const l = side === 'l' ? sk.la : sk.ra;
  const other = side === 'l' ? sk.ra : sk.la;
  const rise = (l.a.y - l.b.y) / (body.arm * 0.5);
  const k = l.a.d < other.a.d ? turned * fold * clamp((rise + 0.25) / 0.25) : 0;
  if (k <= 0) return q;
  const out = {...q};
  // hanging a touch back of straight down (hidden by the body); the swing unwrapped next to that
  // one first, so the blend never swings the long way round
  const S = q[key('S')];
  const S0 = -0.12 - p.lean;
  out[key('S')] = lerp(S + 2 * Math.PI * Math.round((S0 - S) / (2 * Math.PI)), S0, k);
  out[key('A')] = lerp(q[key('A')], 0.05, k);
  out[key('E')] = lerp(q[key('E')], 0.22, k);
  out[key('F')] = lerp(q[key('F')], 0, k);
  return out;
}
