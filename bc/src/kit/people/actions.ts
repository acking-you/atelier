/**
 * Actions as poses of time. Each returns a full Pose (or keys to put over another pose with
 * rig.over / rig.layer), so they compose: a wave over a walk, a look-up over an idle stand.
 *
 *   pose: idle(F.t, spec.seed)                                   // breathing, a little weight shift
 *   pose: over(walk.pose, wave(F.t, 'big'), F.ramp(3, 3.3))      // waving while walking
 *   pose: sitPose(F.t, seed)  with  y = the seat height           // sit=1 puts the hip on y
 *   const r = ride(body, bike, 1); person(F, spec, {x: r.x, y: r.y, pose: r.pose, ...})
 *
 * Arms: S swing forward (PI/2 straight ahead, PI straight up), A out to the side, E elbow bend.
 * Every function is pure: time in, pose out.
 */
import {Pt, clamp, easeOutBack, lerp, rnd, smooth} from '../core';
import {BEAT0, BEAT_S} from '../timeline';
import {Body, Pose, STAND, legIK, over, pose, solve, withReach} from './rig';

type Keys = Partial<Pose>;

/** Standing still and alive: weight on one leg (contrapposto: that hip up, the other knee soft, the
 *  shoulders tilted the other way), breathing, a slow shift of weight, arms settling, a tilted head. */
export function idle(t: number, seed = 0, amount = 1): Pose {
  const br = Math.sin(t * 1.65 + seed * 1.3);
  const sw = Math.sin(t * 0.37 + seed * 2.1) * amount;
  const side = rnd(seed, 51) < 0.5 ? 1 : -1; // which leg carries the weight
  const w = side * (0.7 + 0.3 * sw);
  return pose({breath: br * amount, bob: -0.004 * br * amount, roll: -0.035 * w, tilt: 0.01 * br * amount,
    turn: 0.04 * Math.sin(t * 0.23 + seed),
    lS: 0.06 + 0.015 * br * amount, rS: 0.0 - 0.012 * br * amount, lA: 0.2 + 0.02 * sw, rA: 0.17 - 0.02 * sw,
    lE: 0.32 + 0.03 * br, rE: 0.26, lF: -0.14, rF: -0.11,
    lH: 0.02 + (w < 0 ? 0.1 : -0.02), lK: w < 0 ? 0.24 : 0.05, rH: -0.03 + (w > 0 ? 0.1 : -0.02),
    rK: w > 0 ? 0.24 : 0.05, lW: w > 0 ? 0.09 : 0.03, rW: w < 0 ? 0.09 : 0.03});
}

/** A wave of the right arm ('big': the whole arm over the head; 'small': a hand by the shoulder). */
export function wave(t: number, size: 'big' | 'small' = 'big', side: 'l' | 'r' = 'r'): Keys {
  const w = Math.sin(t * (size === 'big' ? 9 : 11));
  const k = side === 'r' ? {S: 'rS', A: 'rA', E: 'rE', F: 'rF', O: 'rO'} : {S: 'lS', A: 'lA', E: 'lE', F: 'lF', O: 'lO'};
  if (size === 'big') {
    return {[k.S]: 2.75, [k.A]: 0.55 + 0.35 * w, [k.E]: 0.25, [k.F]: 0.35 * w, [k.O]: 1, roll: 0.03 * w};
  }
  return {[k.S]: 1.0, [k.A]: 0.35, [k.E]: 1.9 + 0.25 * w, [k.F]: 0.3 * w, [k.O]: 1};
}

/** Head up toward the sky by w (and the body a touch back). */
export const lookUp = (w = 1): Keys => ({tilt: -0.42 * w, lean: -0.05 * w});
/** Head turned by a (radians, + toward the figure's left) and tilted. */
export const turnHead = (a: number, tilt = 0): Keys => ({turn: a, tilt});

/** Sitting on a seat (pass y = the seat's height); legs hanging forward. */
export function sitPose(t = 0, seed = 0): Pose {
  const br = Math.sin(t * 1.6 + seed);
  return pose({sit: 1, hipH: 0, breath: br, lean: 0.1, tilt: -0.04, lH: 1.5, lK: 1.45, rH: 1.42, rK: 1.55, lW: 0.12,
    rW: 0.08, lS: 0.42, rS: 0.5, lE: 0.9, rE: 0.8, lA: 0.14, rA: 0.12, lP: 0.1, rP: 0.05});
}

/** Sitting on the ground, arms round the knees (w 0) or leaning back on the hands (w 1). */
export function sitGround(w = 0): Pose {
  return pose({sit: 1, hipH: 0, lean: lerp(0.35, -0.35, w), lH: 1.15, lK: 2.0, rH: 1.25, rK: 1.9, lW: 0.15, rW: 0.15,
    lS: lerp(1.25, -0.6, w), rS: lerp(1.3, -0.6, w), lE: lerp(0.9, 0.05, w), rE: lerp(0.9, 0.05, w), lA: 0.25, rA: 0.25});
}

/** Lying on the back in the grass, seen from the side (pass y = the ground): the back on the ground,
 *  the head resting on it with the face to the sky, the far knee up; armsSpread 0 the arms along the
 *  body, 1 out on the grass. Pass the figure's Body for exact contact (else the Boy's proportions). */
export function lieBack(t = 0, armsSpread = 1, B?: Body): Pose {
  const br = Math.sin(t * 1.4);
  // in head units when no body is given: the Boy at 8
  const [R, bd, T, L, ank] = B ? [B.R, B.bd, B.T, B.L, B.ankle] : [0.47, 0.26, 1.13, 0.87, 0.055];
  // the shoulders a little up off the ground, so the bigger head rests on it too
  const lean = -Math.PI / 2 + Math.asin(clamp((0.95 * R - bd) / T, 0, 0.5));
  const down = (bd - 1.3 * ank) / L;
  const flat = legIK(Math.sqrt(Math.max(0, 0.93 - down * down)), down);
  const knee = legIK(0.52, down);
  const s = clamp(armsSpread);
  // the arms swing out from along the body (s 0) to the sides (s 1), always a little down onto the
  // grass and toward the feet (never into the ground)
  const lA = lerp(0.16, 1.18, s);
  const rA = lerp(0.14, 1.12, s);
  const sw = (A: number) => Math.acos(clamp(0.3 / Math.cos(A), -1, 1));
  return pose({sit: 1, hipH: 0, lean, tilt: -Math.PI / 2 - lean * 0.55, breath: br,
    lH: knee[0], lK: knee[1], lP: 0.12, lW: 0.08, rH: flat[0], rK: flat[1], rP: 1.25, rW: 0.03,
    lS: sw(lA) - lean, lA, lE: lerp(0.2, 0.3, s), lF: 0, rS: sw(rA) + 0.05 - lean, rA, rE: lerp(0.25, 0.35, s), rF: 0,
    lO: 0.5, rO: 0.5});
}

/** A crouch by w (a hug at child height, picking something up). */
export function crouch(w = 1): Pose {
  w = clamp(w);
  return pose({lean: 0.42 * w, tilt: -0.3 * w, lH: 1.7 * w, lK: 2.55 * w, rH: 1.2 * w, rK: 2.2 * w, rP: -0.6 * w,
    lS: 0.5 * w, rS: 0.5 * w, lE: 0.5 * w + 0.18, rE: 0.5 * w + 0.18});
}

/** A jump from t0 lasting dur: crouch, push off, flight with knees tucked, land and absorb. */
export function jumpAt(t: number, t0: number, dur = 0.55, height = 0.45): Pose {
  const u = (t - t0) / dur;
  if (u < -0.25 || u > 1.3) return {...STAND};
  if (u < 0) return crouch(smooth((u + 0.25) / 0.25) * 0.45);
  if (u > 1) return crouch((1 - smooth((u - 1) / 0.3)) * 0.5);
  const air = 4 * u * (1 - u) * height;
  const tuck = Math.sin(Math.PI * u);
  return pose({air, hipH: 0.92, lean: 0.25, lH: 0.9 * tuck + 0.2, lK: 1.5 * tuck, rH: -0.3 + 0.5 * tuck, rK: 1.1 * tuck,
    lS: 2.2 - 1.2 * u, rS: -0.4 + 2.4 * u, lE: 0.5, rE: 0.5, lA: 0.35, rA: 0.35, lP: -0.4, rP: -0.6});
}

/** A stumble at u in 0..1: a foot catches, the body pitches forward, arms fly out, then it rights. */
export function stumble(u: number): Pose {
  u = clamp(u);
  const pitch = Math.sin(Math.PI * Math.min(1, u * 1.4)) * (u < 0.7 ? 1 : 1 - (u - 0.7) / 0.3);
  return pose({lean: 0.75 * pitch, tilt: -0.4 * pitch, lH: 0.9 * pitch, lK: 0.9 * pitch, rH: -0.45 * pitch,
    rK: 0.4 * pitch, lS: 1.6 * pitch, rS: 1.3 * pitch, lA: 0.8 * pitch + 0.13, rA: 0.9 * pitch + 0.13, lE: 0.3, rE: 0.4});
}

/** Kneeling on one knee (the other foot planted): an adult coming down to a child's height. */
export function kneel(w = 1): Pose {
  w = clamp(w);
  return pose({lean: 0.12 * w, tilt: -0.1 * w, lH: 1.55 * w, lK: 1.6 * w, lP: 0.1 * w, rH: -0.15 * w, rK: 2.35 * w,
    rP: -1.2 * w, lS: 0.3 * w, rS: 0.3 * w, lE: 0.4, rE: 0.4});
}

/** Two figures hugging: A (the bigger, kneeling or crouching by `down`) at xa facing +1, B at xb facing
 *  -1. Returns their poses and reach targets (pass as person's pose and reach). Hands land on the
 *  other's back. Bodies: anatomy of each (bodyOf), yA/yB their ground lines (the same ground). */
export function hugPair(BA: Body, BB: Body, xa: number, xb: number, y: number, t: number, w = 1, down = 1):
  {a: Pose; b: Pose; reachA: {l: Pt; r: Pt; w: number; z: number}; reachB: {l: Pt; r: Pt; w: number; z: number}} {
  const pa = over(idle(t, 3, 0.4), kneel(down), 1);
  const pb = over(idle(t, 1, 0.4), {tilt: 0.25, lean: 0.12}, 1);
  const skA = solve(BA, pa, xa, y, Math.PI / 2);
  const skB = solve(BB, pb, xb, y, -Math.PI / 2);
  // A's hands round B's upper back; B's hands round A's neck or shoulders
  const backB: Pt = [skB.chest.x + BB.bd * 0.9, lerp(skB.chest.y, skB.hip.y, 0.25)];
  const neckA: Pt = [skA.neck.x - BA.bd * 0.6, skA.neck.y + BA.R * 0.2];
  const z = 0.9;
  return {a: pa, b: pb, reachA: {l: [backB[0] + BA.u * 0.05, backB[1] - BA.u * 0.1], r: [backB[0], backB[1] + BA.u * 0.15], w,
    z: BA.u * 0.2 * z}, reachB: {l: [neckA[0], neckA[1]], r: [neckA[0] - BB.u * 0.05, neckA[1] + BB.u * 0.2], w, z: BB.u * 0.2}};
}

/** Arms round someone in front (w 0..1); reach is how far forward (0.6 a child, 1 an adult). */
export function hug(w = 1, reach = 1): Keys {
  return {lS: lerp(0.02, 1.35, w), rS: lerp(0.02, 1.35, w), lA: lerp(0.13, 0.55, w) * reach,
    rA: lerp(0.13, 0.55, w) * reach, lE: lerp(0.18, 1.35, w), rE: lerp(0.18, 1.35, w), lF: -0.9 * w, rF: -0.9 * w,
    lO: 0.7 * w, rO: 0.7 * w};
}

/** Carrying something in both arms in front (a washbasin, a box, a bedroll), or on one side. */
export function carry(kind: 'front' | 'side' | 'shoulder' = 'front'): Keys {
  if (kind === 'front') return {lS: 0.75, rS: 0.75, lE: 1.1, rE: 1.1, lA: 0.38, rA: 0.38, lF: -0.5, rF: -0.5, lean: -0.04};
  if (kind === 'side') return {rS: 0.05, rA: 0.32, rE: 0.1, roll: -0.05, lA: 0.35};
  return {rS: 2.1, rA: 0.45, rE: 2.4, rF: -0.3};
}

/** A hand held flat against a window in front (w 0..1): the upper arm forward, the elbow bent, the
 *  open palm up against the glass at the face's height. For an exact point use person's reach with
 *  open: 1 instead. */
export const handOnGlass = (w = 1, side: 'l' | 'r' = 'r'): Keys =>
  side === 'r' ? {rS: lerp(0.02, 1.2, w), rE: lerp(0.18, 1.05, w), rA: 0.15, rF: 0, rO: w}
    : {lS: lerp(0.02, 1.2, w), lE: lerp(0.18, 1.05, w), lA: 0.15, lF: 0, lO: w};

/** Holding an object out in front (an offer); w 0..1. Pair with take() on the other figure. */
export const holdOut = (w = 1): Keys => ({rS: lerp(0.02, 1.35, w), rE: lerp(0.18, 0.22, w), rA: 0.12, lean: 0.05 * w});
/** Reaching to take what is held out, then drawing it in to the chest (u 0..1). */
export function take(u: number): Keys {
  const reach = Math.sin(Math.PI * Math.min(1, u * 1.5));
  const keep = smooth((u - 0.5) / 0.5);
  return {rS: 0.02 + 1.3 * reach + 0.8 * keep, rE: 0.18 + 0.1 * reach + 1.4 * keep, rA: 0.12 + 0.2 * keep,
    rF: -0.6 * keep, rO: 0.8 * reach * (1 - keep)};
}

/** The rider on a bicycle (anchors of sets/vehicles bicycle): the bottom on the saddle (not sunk into
 *  it), the balls of the feet on the pedals with the toes dipping toward the bottom of the stroke,
 *  and the body leant in until the hands hold the grips with bent elbows (arms at their own length).
 *  stand 0..1 rises off the saddle, forward over the cranks, the lower leg straight. */
export function ride(B: Body, bike: {seat: Pt; bar: Pt; pedalL: Pt; pedalR: Pt}, dir = 1, stand = 0):
  {x: number; y: number; pose: Pose} {
  const yaw = dir * Math.PI / 2;
  const cr = Math.hypot(bike.pedalL[0] - bike.pedalR[0], bike.pedalL[1] - bike.pedalR[1]) / 2 || B.L * 0.25;
  const m = cr / 0.17; // the bicycle's metre (its cranks are 0.17 m)
  const bb: Pt = [(bike.pedalL[0] + bike.pedalR[0]) / 2, (bike.pedalL[1] + bike.pedalR[1]) / 2];
  const drop = B.ankle * 0.4 + B.shoeH * 0.55 - 0.012 * m;
  const foot = (p: Pt): {a: Pt; pitch: number} => {
    const pitch = -0.12 - 0.3 * Math.max(0, clamp((p[1] - bb[1]) / cr, -1, 1));
    const f = 0.35 * B.shoeL;
    return {a: [p[0] - dir * Math.cos(pitch) * f, p[1] - drop + Math.sin(pitch) * f], pitch};
  };
  // the hip as high as wanted, but low enough for the feet to keep a bent knee all round the crank
  // (the same height at every crank angle: no bobbing)
  const reachL = 0.985 * B.L;
  const hipAt = (hx: number, want: number): number => {
    let y = want;
    for (let i = 0; i < 8; i++) {
      const q = (i / 8) * Math.PI * 2;
      const a = foot([bb[0] + Math.cos(q) * cr, bb[1] + Math.sin(q) * cr]).a;
      const dx = a[0] - hx;
      if (Math.abs(dx) < reachL) y = Math.max(y, a[1] - Math.sqrt(reachL * reachL - dx * dx));
    }
    return y;
  };
  const seatX = bike.seat[0] - dir * B.legR * 0.3;
  const seatY = hipAt(seatX, bike.seat[1] - 0.035 * m - B.legR * 0.8);
  const upX = lerp(seatX, bb[0] - dir * 0.12 * m, 0.7);
  const hipX = lerp(seatX, upX, stand);
  const hipY = lerp(seatY, hipAt(upX, seatY - B.L * 0.35), stand);
  const leg = (p: Pt): [number, number, number] => {
    const f = foot(p);
    const [H, K] = legIK(((f.a[0] - hipX) * dir) / B.L, (f.a[1] - hipY) / B.L);
    return [H, K, f.pitch];
  };
  const l = leg(bike.pedalL);
  const r = leg(bike.pedalR);
  const y = hipY + B.legR * 0.9;
  let P = pose({sit: 1, hipH: 0, lean: 0.3, lH: l[0], lK: l[1], rH: r[0], rK: r[1], lP: l[2], rP: r[2], lW: 0.03,
    rW: 0.03, lA: 0.08, rA: 0.08});
  // lean in until the grips are at a comfortable reach (elbows bent), the head kept up
  const grip: Pt = [bike.bar[0] - dir * (0.06 * m + 0.45 * B.handR), bike.bar[1] + 0.01 * m + 0.1 * B.handR];
  const want = lerp(0.85, 0.9, stand) * B.arm;
  const dist = (lean: number): number => {
    const a = solve(B, {...P, lean}, hipX, y, yaw).ra.a;
    return Math.hypot(grip[0] - a.x, grip[1] - a.y);
  };
  let lo = 0.12;
  let hi = 0.75;
  if (dist(lo) <= want) hi = lo;
  else if (dist(hi) >= want) lo = hi;
  for (let i = 0; i < 12 && hi - lo > 1e-3; i++) {
    const mid = (lo + hi) / 2;
    if (dist(mid) > want) lo = mid;
    else hi = mid;
  }
  const lean = (lo + hi) / 2;
  P = {...P, lean, tilt: -0.45 * lean};
  P = withReach(B, P, hipX, y, yaw, 'l', grip[0], grip[1], 1, 0, B.u * 0.04);
  P = withReach(B, P, hipX, y, yaw, 'r', grip[0], grip[1], 1, 0, B.u * 0.04);
  return {x: hipX, y, pose: P};
}

/** Typing at a desk (sitting; fingers tap on the beat and its halves): the upper arms hang a little
 *  forward with the elbows by the body and the forearms level, so the hands rest at a desk top about
 *  0.42 T over the seat with no reach; a tap drops one hand onto the keys. typingAt puts the hands on
 *  a keyboard at a world point. */
export function typing(t: number, seed = 0): Pose {
  const k = Math.floor((t - BEAT0) / (BEAT_S / 2));
  const u = ((t - BEAT0) / (BEAT_S / 2)) % 1;
  const tap = Math.exp(-u * 8);
  const which = rnd(k, seed + 9) < 0.5;
  return {...sitPose(t, seed), lean: 0.26, tilt: 0.16, lS: 0.17, rS: 0.21, lE: 1.21 - (which ? 0.08 * tap : 0),
    rE: 1.17 - (!which ? 0.08 * tap : 0), lA: 0.14, rA: 0.12, lF: -0.22, rF: -0.22};
}

/** Typing with the hands on a keyboard at world point key (the keys' centre on the desk). */
export function typingAt(B: Body, t: number, x: number, y: number, yaw: number, key: Pt, seed = 0): Pose {
  const k = Math.floor((t - BEAT0) / (BEAT_S / 2));
  const u = ((t - BEAT0) / (BEAT_S / 2)) % 1;
  const tap = Math.exp(-u * 8) * B.u * 0.05;
  const which = rnd(k, seed + 9) < 0.5;
  let p = typing(t, seed);
  p = withReach(B, p, x, y, yaw, 'l', key[0] - B.u * 0.1, key[1] - (which ? tap : 0), 1, B.u * 0.5, B.u * 0.12);
  p = withReach(B, p, x, y, yaw, 'r', key[0] + B.u * 0.05, key[1] - (!which ? tap : 0), 1, B.u * 0.5, B.u * 0.12);
  return p;
}

/** Dozing on a desk: forearms folded flat on the desk, the head resting on them, slow breathing.
 *  For exact contact use dozeAt (it puts the arms on the desk top). */
export function doze(t: number): Pose {
  const br = Math.sin(t * 1.1);
  return {...sitPose(t), lean: 1.05 + 0.012 * br, tilt: 0.55, roll: 0.06, turn: 0.35, breath: br,
    lS: 1.05, rS: 1.1, lE: 2.35, rE: 2.3, lA: 0.42, rA: 0.42, lF: -0.9, rF: -0.9};
}

/** A sitting figure (at x on the seat line y, yaw) dozing on a desk whose top is at world y deskY: the
 *  body leans until the head rests on the folded forearms on the desk top; returns the pose. */
export function dozeAt(B: Body, t: number, x: number, y: number, yaw: number, deskY: number): Pose {
  const br = Math.sin(t * 1.1);
  let p: Pose = {...doze(t), tilt: 0.95, turn: 0.55};
  const fw = Math.sin(yaw) >= 0 ? 1 : -1;
  // lean until the head's lower side rests just above the forearms lying on the desk
  const want = deskY - B.armR * 2.2 - B.R * 0.78;
  let lo = 0.3;
  let hi = 1.3;
  for (let i = 0; i < 14; i++) {
    const m = (lo + hi) / 2;
    const sk = solve(B, {...p, lean: m}, x, y, yaw);
    if (sk.head.y < want) lo = m;
    else hi = m;
  }
  p = {...p, lean: (lo + hi) / 2 + 0.01 * br};
  const sk = solve(B, p, x, y, yaw);
  // the forearms cross under the head: the hands meet below and a little past the face
  const hx = sk.head.x + fw * B.R * 0.15;
  const ay = deskY - B.armR * 1.05;
  p = withReach(B, p, x, y, yaw, 'l', hx + fw * B.R * 0.85, ay, 1, B.u * 0.35, B.u * 0.05);
  p = withReach(B, p, x, y, yaw, 'r', hx + fw * B.R * 0.55, ay, 1, B.u * 0.15, 0);
  return p;
}

/** Morning exercises (广播操 style): arms out and up on the beat, a knee bend every other beat. */
export function exercise(t: number): Pose {
  const b = (t - BEAT0) / BEAT_S;
  const ph = ((b % 4) + 4) % 4; // four beats a figure
  const up = ph < 1 ? smooth(ph) : ph < 2 ? 1 : ph < 3 ? 1 - smooth(ph - 2) * 0.5 : 0.5 - smooth(ph - 3) * 0.5;
  const side = ph < 2 ? up : up;
  const bend = Math.max(0, Math.sin(Math.PI * b)) * (ph >= 2 ? 1 : 0);
  return pose({lA: lerp(0.13, 2.9, side), rA: lerp(0.13, 2.9, side), lE: 0.05, rE: 0.05, lS: 0, rS: 0,
    lH: 0.35 * bend, lK: 0.7 * bend, rH: 0.35 * bend, rK: 0.7 * bend, lW: 0.12, rW: 0.12, tilt: -0.1 * up});
}

/** Throwing papers out (u 0..1): a wind-up behind the head and a release forward and up. */
export function throwUp(u: number, side: 'l' | 'r' = 'r'): Keys {
  u = clamp(u);
  const wind = Math.sin(Math.PI * Math.min(1, u / 0.45));
  const rel = smooth((u - 0.4) / 0.25);
  const S = lerp(2.4 + 0.5 * wind, 2.6, rel);
  const E = lerp(1.6 * wind + 0.3, 0.1, rel);
  const k = side === 'r' ? {S: 'rS', E: 'rE', A: 'rA'} : {S: 'lS', E: 'lE', A: 'lA'};
  return {[k.S]: S * smooth(u / 0.15), [k.E]: E, [k.A]: 0.25, lean: -0.08 * wind + 0.06 * rel, tilt: -0.3 * rel};
}

/** Both arms flung up (tossing a cap, a cheer); u 0..1. */
export function tossUp(u: number): Keys {
  const k = easeOutBack(clamp(u / 0.35), 1.2);
  return {lS: 2.8 * k, rS: 2.8 * k, lA: 0.45, rA: 0.45, lE: 0.25 * (1 - k), rE: 0.25 * (1 - k), tilt: -0.35 * k,
    lean: -0.08 * k};
}

/** Holding the hat on against the wind (right hand on the head). */
export const holdHat = (): Keys => ({rS: 2.45, rA: 0.55, rE: 2.0, rF: 0.4});

/** A child riding on a parent's shoulders: astride the neck, the thighs over the shoulders and the
 *  shins hanging straight down in front of them (the shin width V undoes the thighs' spread, so it
 *  holds when a caller changes H, K or W); hands on the parent's head or up in wonder. */
export function shouldersRider(t: number, wonder = 0): Pose {
  const br = Math.sin(t * 1.7);
  return pose({sit: 1, hipH: 0, breath: br, lH: 1.3, lK: 1.45, rH: 1.3, rK: 1.45, lW: 0.72, rW: 0.72, lV: -0.74,
    rV: -0.74, lP: -0.25, rP: -0.3,
    lS: lerp(1.0, 2.6, wonder), rS: lerp(1.0, 2.5, wonder), lE: lerp(1.2, 0.3, wonder), rE: lerp(1.2, 0.3, wonder),
    lA: lerp(0.35, 0.6, wonder), rA: lerp(0.35, 0.6, wonder), lO: wonder, rO: wonder, tilt: -0.3 * wonder});
}

/** The parent under a shoulder rider: elbows down, the hands up in front of the shoulders holding the
 *  child's shins (for an exact hold pass the shins as person's reach targets). */
export const shouldersParent = (): Keys => ({lS: 0.55, rS: 0.55, lA: 0.42, rA: 0.42, lE: 2.15, rE: 2.15, lF: -0.3,
  rF: -0.3, lO: 0.4, rO: 0.4});

/** Where the rider's hip goes on a parent: the base of the parent's neck (pass the parent's
 *  anchors.skel.neck), seated with y as the seat line for shouldersRider. */
export function shoulderSeat(neck: {x: number; y: number}, riderB: Body): Pt {
  return [neck.x, neck.y + riderB.legR * 0.9];
}
