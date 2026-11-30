/**
 * person(): one figure drawn from a character spec, a pose and a view, in the current layer.
 *
 *   const a = person(F, BOY, {x: 800, y: 900, h: 380, view: 'side', facing: 1, pose: m.pose, t: F.t});
 *   hat(F, a.hat, ...)   // anchors: head, hat, hands, feet, chest, back, in world units
 *
 * Drawing order follows depth: things behind the body (a backpack seen from the front, the far arm
 * and leg), the legs, the hips, the torso, the near limbs, the neck and the head. Below about 40
 * screen px a figure is drawn as a simple silhouette in its colours (crowds).
 */
import type {Frame} from '../frame';
import {Pt, RGB, clamp, css, hex, lerp, mix, rnd} from '../core';
import {Face, FACES, liveFace} from './face';
import {HeadPose, HeadSpec, drawCowlick, drawHead, napeShows, skinTones} from './head';
import {Ctx, Pen, Tones, ell, halo, limbOutline, loop} from './paint';
import {Body, J, Limb, Pose, STAND, Skel, View, bodyOf, reachLean, reachTucked, solve, yawOf} from './rig';
import {drawBack, drawBackCollar, drawHat, drawHood, drawNeckwear, onBack} from './wear';

export type Top = 'tee' | 'track' | 'hoodie' | 'shirt' | 'blouse' | 'jacket' | 'coat' | 'cardigan' | 'gown'
  | 'sweater';
export type Sleeve = 'short' | 'long' | 'rolled' | 'wide';
export type Bottom = 'shorts' | 'pants' | 'skirt' | 'track';
export type Shoes = 'sandal' | 'sneaker' | 'shoe' | 'cloth' | 'boot';

export interface Outfit {
  top: Top;
  topCol: RGB;
  top2?: RGB; // accent: stripes, yoke, collar, flowers
  sleeve: Sleeve;
  bottom: Bottom;
  bottomCol: RGB;
  bottom2?: RGB;
  shoes: Shoes;
  shoeCol: RGB;
  neck?: 'headphones' | 'lanyard' | 'scarf' | null;
  back?: 'backpack' | 'laptop' | null;
  backCol?: RGB;
  hat?: 'straw' | 'cap' | null;
}

export interface Spec {
  name: string;
  heads: number;
  h: number; // default height at parallax 1
  build?: number;
  headScale?: number;
  head: HeadSpec;
  outfit: Outfit;
  seed: number;
}

export interface PersonOpts {
  x: number;
  y: number; // the ground line under the feet
  h?: number;
  view?: View;
  facing?: number;
  /** An explicit yaw (radians) instead of view/facing: 0 front, PI/2 facing right, PI back. */
  yaw?: number;
  pose?: Pose;
  face?: Face;
  look?: Pt;
  t?: number;
  sway?: number; // hair and cloth follow-through (+ streams back)
  wind?: number; // wind on the clothes, -1..1 (screen x)
  selfLight?: number; // 0..1: the child self's own summer light
  blinks?: boolean;
  /** Force a detail level (0 silhouette .. 1 full); default from the size on screen. */
  lod?: number;
  /** Called between the torso and the near arm (a prop held in front of the body, a guitar). */
  between?: (a: Anchors) => void;
  /** Called before anything else (a prop behind the figure). */
  behind?: (a: Anchors) => void;
  /** Hands placed exactly on world points (arm IK over the pose): l / r targets, w the blend, z how
   *  far in front of the shoulder (body units) the hands are, lat how far out to the side. A point
   *  out of reach leans the body toward it (at most `lean` radians: 0.6 seated, 0.25 standing by
   *  default) and the elbow always keeps a bend. open 0..1 opens the reaching hands (a palm on glass,
   *  on a back) instead of the gripping mitten. */
  reach?: {l?: Pt | null; r?: Pt | null; w?: number; z?: number; lat?: number; lean?: number; open?: number};
  /** Draw only one arm ('l' or 'r'), one hand ('lHand', 'rHand': a hand coming at the camera is in
   *  front of its own sleeve) or both legs ('legs', without the hips and the top's hem) as the full
   *  figure draws them: to lay a hand, a forearm or a shin over something in front of the body (clip
   *  it to the part wanted). */
  only?: 'l' | 'r' | 'lHand' | 'rHand' | 'legs';
}

export interface Anchors {
  head: Pt;
  hat: Pt;
  top: Pt;
  hands: [Pt, Pt]; // [left, right] of the figure
  wrists: [Pt, Pt];
  feet: [Pt, Pt];
  chest: Pt;
  hip: Pt;
  back: Pt;
  near: 0 | 1; // which hand is nearer the camera
  R: number;
  yaw: number;
  headRot: number;
  skel: Skel;
  body: Body;
}

const SKIN_LINE = 0.75;

const pt = (j: J): Pt => [j.x, j.y];
const along = (a: J, b: J, u: number): Pt => [lerp(a.x, b.x, u), lerp(a.y, b.y, u)];

/** Draw a person; returns anchors in world units of the current layer. */
export function person(F: Frame, spec: Spec, o: PersonOpts): Anchors {
  const h = o.h ?? spec.h;
  const body = bodyOf(spec.heads, h, spec.build ?? 1, spec.headScale ?? 1);
  const yaw = o.yaw ?? yawOf(o.view ?? 'side', o.facing ?? 1);
  let p = o.pose ?? STAND;
  if (o.reach) {
    const w = o.reach.w ?? 1;
    const z = o.reach.z ?? body.u * 0.4;
    const lat = o.reach.lat ?? 0;
    const maxLean = (o.reach.lean ?? (p.sit > 0.5 ? 0.6 : 0.25)) * clamp(w);
    let d = 0;
    if (o.reach.l) d = reachLean(body, p, o.x, o.y, yaw, 'l', o.reach.l[0], o.reach.l[1], maxLean);
    if (o.reach.r) d = Math.max(d, reachLean(body, p, o.x, o.y, yaw, 'r', o.reach.r[0], o.reach.r[1], maxLean));
    // leaning in, the head keeps looking where it looked
    if (d > 0) p = {...p, lean: p.lean + d, tilt: p.tilt - d * 0.4};
    if (o.reach.l) p = reachTucked(body, p, o.x, o.y, yaw, 'l', o.reach.l[0], o.reach.l[1], w, z, lat);
    if (o.reach.r) p = reachTucked(body, p, o.x, o.y, yaw, 'r', o.reach.r[0], o.reach.r[1], w, z, lat);
    if (o.reach.open !== undefined) {
      p = {...p, lO: o.reach.l ? lerp(p.lO, o.reach.open, w) : p.lO, rO: o.reach.r ? lerp(p.rO, o.reach.open, w) : p.rO};
    }
  }
  const sk = solve(body, p, o.x, o.y, yaw);
  const t = o.t ?? F.t;
  const screenH = h * F.px();
  const lod = o.lod ?? clamp((screenH - 40) / 220);
  const self = clamp(o.selfLight ?? 0);
  const R = body.R;
  const headRot = p.roll + Math.sin(yaw) * (p.lean * 0.55 + p.tilt);
  const anchors = anchorsOf(sk, headRot, spec);
  const pen = new Pen(F, body.u, {selfLight: self});
  pen.lw = Math.max(body.u * 0.03, pen.px1 * (screenH < 120 ? 0.9 : 1.2));
  pen.cheap = screenH < 110 && o.lod === undefined;
  if (o.only === 'legs') {
    const legs = [sk.ll, sk.rl].sort((a, b) => a.a.d - b.a.d);
    for (const l of legs) leg(pen, sk, l, spec.outfit, spec, l === legs[0] && Math.abs(Math.sin(yaw)) > 0.5);
    return anchors;
  }
  if (o.only === 'lHand' || o.only === 'rHand') {
    const l = o.only === 'lHand' ? sk.la : sk.ra;
    hand(pen, l, body, skinTones(pen, spec.head.skin), sk, clamp(p[o.only === 'lHand' ? 'lO' : 'rO']));
    return anchors;
  }
  if (o.only) {
    arm(pen, sk, o.only === 'l' ? sk.la : sk.ra, spec.outfit, spec, false);
    return anchors;
  }
  if (self > 0.01) halo(F.ctx, sk.chest.x, lerp(sk.hip.y, sk.head.y, 0.55), h, self);
  if (screenH < 40 && o.lod === undefined) {
    simple(pen, spec, sk);
    return anchors;
  }
  o.behind?.(anchors);
  const fit = spec.outfit;
  const cosY = Math.cos(yaw);
  // back-worn things behind the body
  const backD = -cosY;
  if (fit.back && backD < 0) drawBack(pen, sk, fit, false);
  if (fit.top === 'hoodie' && cosY > -0.3) drawHood(pen, sk, fit);
  // limbs: which side is far
  const shD = (l: Limb) => l.a.d;
  const arms = [sk.la, sk.ra].sort((a, b) => shD(a) - shD(b));
  const legs = [sk.ll, sk.rl].sort((a, b) => a.a.d - b.a.d);
  const sideish = Math.abs(Math.sin(yaw)) > 0.5;
  // an arm is drawn behind the torso (its root hidden by the shoulder) unless it is the near arm of
  // a turned view or reaches forward in front of the chest
  const behindArm = (l: Limb) => {
    if (sideish) return l.a.d < -body.sw * 0.25;
    if (Math.abs(Math.sin(yaw)) > 0.3 && l.a.d > body.sw * 0.3) return false;
    return Math.max(l.b.d, l.c.d) - sk.chest.d < body.bd * 0.7;
  };
  for (const a of arms) if (behindArm(a)) arm(pen, sk, a, fit, spec, true);
  for (const l of legs) leg(pen, sk, l, fit, spec, l === legs[0] && sideish);
  bottoms(pen, sk, fit, o.wind ?? 0, o.sway ?? 0);
  const torsoP = torso(pen, sk, fit, spec, o.wind ?? 0, o.sway ?? 0, lod);
  if (fit.back && backD >= 0) drawBack(pen, sk, fit, true);
  else if (fit.back && cosY > 0.2) straps(pen, sk, fit);
  const skin = skinTones(pen, spec.head.skin);
  const nk = sk.neck;
  const hc = sk.head;
  // the neck; from behind its lower end stays inside the collar
  const nb = R * (0.1 - 0.34 * clamp(-cosY * 3));
  const neck = () => {
    if (body.neck > 0.01 * h) pen.tube([[nk.x, nk.y + nb], [lerp(nk.x, hc.x, 0.6), lerp(nk.y, hc.y, 0.6)]], R * 0.42,
      skin, 0.8);
  };
  // a lanyard hangs on the chest: over the neck, under a prop or a forearm in front of the chest
  const lanyard = fit.neck === 'lanyard' && cosY >= -0.2;
  if (lanyard) {
    neck();
    drawNeckwear(pen, sk, fit, spec);
  }
  o.between?.(anchors);
  for (const a of arms) if (!behindArm(a)) arm(pen, sk, a, fit, spec, false, torsoP);
  // neck and head
  if (!lanyard) neck();
  const c = F.ctx;
  // seen from behind, the collar and what is worn round the neck are in front of the neck and under
  // the hair's nape: the head draws them (`under`); otherwise they go before the head
  const headBack = napeShows(sk.headYaw) > 0.01 && lod > 0.1;
  const backNeck = () => {
    if (cosY < -0.08) drawBackCollar(pen, sk, fit);
    if (fit.neck && cosY < -0.2) drawNeckwear(pen, sk, fit, spec);
  };
  if (!headBack) backNeck();
  c.save();
  c.translate(hc.x, hc.y);
  c.rotate(headRot);
  const fc = liveFace(o.face ?? FACES.neutral, t, spec.seed, o.blinks ?? true);
  const headSpec = fit.hat ? {...spec.head, cowlick: false} : spec.head;
  const nX = nk.x - hc.x;
  const nY = nk.y - hc.y;
  const hp: HeadPose = {yaw: sk.headYaw, R, face: fc, look: o.look ?? [0, 0], sway: o.sway ?? 0, rot: headRot,
    ponyAng: (o.sway ?? 0) * 1.2 + Math.sin(t * 2.1 + spec.seed) * 0.05, lod, t, nod: p.lean * 0.55 + p.tilt,
    neckY: -nX * Math.sin(headRot) + nY * Math.cos(headRot),
    under: headBack ? () => {
      c.save();
      c.rotate(-headRot);
      c.translate(-hc.x, -hc.y);
      backNeck();
      c.restore();
    } : undefined};
  drawHead(pen, headSpec, hp);
  c.restore();
  if (fit.neck && cosY >= -0.2 && !lanyard) drawNeckwear(pen, sk, fit, spec);
  if (fit.hat) {
    drawHat(pen, fit.hat, anchors.hat, R, headRot, sk.headYaw, o.sway ?? 0, fit.topCol);
    // the identity mark pokes out above the hat's crown
    if (spec.head.cowlick) {
      c.save();
      c.translate(hc.x, hc.y);
      c.rotate(headRot);
      drawCowlick(pen, spec.head, hp, fit.hat === 'straw' ? 0.3 : 0.16);
      c.restore();
    }
  }
  return anchors;
}

function anchorsOf(sk: Skel, headRot: number, spec: Spec): Anchors {
  const R = sk.body.R;
  const hc = sk.head;
  const rot = (lx: number, ly: number): Pt => [hc.x + lx * Math.cos(headRot) - ly * Math.sin(headRot),
    hc.y + lx * Math.sin(headRot) + ly * Math.cos(headRot)];
  const vol = spec.head.style === 'buzz' ? 1.03 : 1.08;
  const hand = (l: Limb): Pt => along(l.c, l.e, 0.55);
  const back = onBack(sk, sk.body.T * 0.55, sk.body.bd * 1.2);
  return {
    head: [hc.x, hc.y], hat: rot(0.04 * R * Math.sin(sk.headYaw), -R * vol * 0.62), top: rot(0, -R * vol * 1.05),
    hands: [hand(sk.la), hand(sk.ra)], wrists: [pt(sk.la.c), pt(sk.ra.c)],
    feet: [[sk.ll.c.x, sk.ll.c.y + sk.body.ankle], [sk.rl.c.x, sk.rl.c.y + sk.body.ankle]],
    chest: pt(sk.chest), hip: pt(sk.hip), back: pt(back), near: sk.la.a.d >= sk.ra.a.d ? 0 : 1,
    R, yaw: sk.yaw, headRot, skel: sk, body: sk.body,
  };
}

// ---------------------------------------------------------------------------------------------
// limbs
// ---------------------------------------------------------------------------------------------
function sleeveTo(s: Sleeve): number {
  return s === 'short' ? 0.42 : s === 'rolled' ? 1.25 : 2;
}

/** A point a fraction u along the bent limb a -> b -> c (u in 0..2: 1 the middle joint). */
function onLimb(l: Limb, u: number): Pt {
  return u <= 1 ? along(l.a, l.b, u) : along(l.b, l.c, u - 1);
}

function limbPath(l: Limb, u0: number, u1: number): Pt[] {
  const out: Pt[] = [onLimb(l, u0)];
  if (u0 < 1 && u1 > 1) out.push([l.b.x, l.b.y]);
  out.push(onLimb(l, u1));
  return out;
}

function arm(pen: Pen, sk: Skel, l: Limb, fit: Outfit, spec: Spec, far: boolean, torsoP?: Pt[]): void {
  const B = sk.body;
  const k = far ? 0.8 : 1;
  const skin = skinTones(pen, spec.head.skin, k);
  const top = fit.top;
  const bulk = top === 'coat' ? 1.45 : top === 'hoodie' || top === 'jacket' ? 1.15 : top === 'gown' ? 1.3 : 1.05;
  const w = B.armR * 2;
  const su = top === 'gown' ? 2 : sleeveTo(fit.sleeve);
  const cloth = pen.tones(sleeveCol(fit), k);
  // the bare arm starts inside the sleeve, past the shoulder, so nothing of it shows at the root
  if (su < 2) limbShape(pen, limbPath(l, Math.max(su * 0.9, Math.min(su, 0.62)), 1.97),
    w * 0.47 * lerp(1, 0.82, clamp(su * 0.9 - 0.4)), w * 0.36, skin, SKIN_LINE, 0.06);
  hand(pen, l, B, skin, sk, clamp(sk.pose[l.side > 0 ? 'lO' : 'rO']));
  const wide = fit.sleeve === 'wide' || top === 'gown';
  const P = limbPath(l, 0, Math.min(su, wide ? 1.85 : 1.92));
  const wb = w * bulk * (fit.sleeve === 'short' ? 1.04 : 1);
  const r0 = fit.sleeve === 'short' ? wb * 0.5 : wb * 0.56;
  const drawSleeve = () => {
    if (fit.sleeve === 'short') limbShape(pen, P, r0, wb * 0.62, cloth, 1, -0.05);
    else limbShape(pen, P, r0, wb * 0.42, cloth, 1, 0.12);
  };
  // in the shoulder's circle the torso is in front of the arm, so the sleeve grows out from under the
  // shoulder line instead of sitting on the chest like a pad (not for an arm reaching at the camera)
  const reach = (l.b.d - l.a.d) / (B.arm * 0.5);
  if (torsoP && !pen.cheap && reach < 0.6) aroundShoulder(pen.c, torsoP, l.a.x, l.a.y, r0 * 1.15, drawSleeve);
  else drawSleeve();
  if (su >= 1.2) crease(pen, l, wb, cloth, sk.pose[l.side > 0 ? 'lE' : 'rE']);
  if (fit.sleeve === 'short' && !pen.cheap) {
    // the tee's sleeve hem
    const e = onLimb(l, su * 0.92);
    const d = onLimb(l, su * 0.7);
    const ang = Math.atan2(e[1] - d[1], e[0] - d[0]) + Math.PI / 2;
    pen.line([[e[0] - Math.cos(ang) * wb * 0.42, e[1] - Math.sin(ang) * wb * 0.42],
      [e[0] + Math.cos(ang) * wb * 0.42, e[1] + Math.sin(ang) * wb * 0.42]], pen.lw * 0.9, cloth.inkS);
  }
  if (wide) {
    const e = onLimb(l, 1.85);
    const d = onLimb(l, 1.5);
    pen.shape((c, dx, dy) => ell(c, e[0] + dx, e[1] + dy, w * 0.85, w * 0.6, Math.atan2(e[1] - d[1], e[0] - d[0]) +
      Math.PI / 2), cloth, w * 0.7);
  }
  if (top === 'track' && su >= 2) {
    const st = pen.tones(fit.top2 ?? hex('#FFFFFF'), k);
    const off = (B.armR * 0.55) * (l.side * Math.cos(sk.yaw) >= 0 ? 1 : -1);
    const Q = limbPath(l, 0.15, 1.85).map(([x, y], i, A) => {
      const j = Math.min(A.length - 1, i + 1);
      const q = A[j === i ? i - 1 : j];
      const dx = q[0] - x;
      const dy = q[1] - y;
      const d = Math.hypot(dx, dy) || 1;
      return [x - (dy / d) * off * (j === i ? -1 : 1), y + (dx / d) * off * (j === i ? -1 : 1)] as Pt;
    });
    pen.line(Q, B.armR * 0.35, st.litS);
  }
  if (fit.sleeve === 'rolled') {
    const e = onLimb(l, su * 0.97);
    const d = onLimb(l, su * 0.85);
    pen.shape((c, dx, dy) => ell(c, e[0] + dx, e[1] + dy, w * 0.62, w * 0.35, Math.atan2(e[1] - d[1], e[0] - d[0])
      + Math.PI / 2), cloth, w * 0.5);
  }
}

/** Draw fn everywhere except inside (torso and the circle at x, y): two clipped passes that do not
 *  overlap (outside the torso; inside it but outside the circle). */
function aroundShoulder(c: Ctx, torsoP: Pt[], x: number, y: number, r: number, fn: () => void): void {
  const big = 1e5;
  c.save();
  c.beginPath();
  c.rect(-big, -big, 2 * big, 2 * big);
  loop(c, torsoP);
  c.clip('evenodd');
  fn();
  c.restore();
  c.save();
  c.beginPath();
  loop(c, torsoP);
  c.clip();
  c.beginPath();
  c.rect(-big, -big, 2 * big, 2 * big);
  c.moveTo(x + r, y);
  c.arc(x, y, r, 0, Math.PI * 2);
  c.clip('evenodd');
  fn();
  c.restore();
}

/** A tapered, curved limb segment along P (2 or 3 points), shaded like any shape. */
function limbShape(pen: Pen, P: Pt[], r0: number, r1: number, T: Tones, lwk = 1, bulge = 0.1): void {
  pen.shape((c, dx, dy) => limbOutline(c, P, r0, r1, dx, dy, bulge, true), T, Math.max(r0, r1) * 1.6, lwk);
}

/** One or two short crease strokes across a bent joint (elbow, knee) on cloth. */
function crease(pen: Pen, l: Limb, w: number, T: Tones, bend: number): void {
  if (bend < 0.35 || pen.cheap) return;
  const ux = l.c.x - l.a.x;
  const uy = l.c.y - l.a.y;
  const d = Math.hypot(ux, uy) || 1;
  const nx = -uy / d;
  const ny = ux / d;
  const b: Pt = [l.b.x, l.b.y];
  const k = Math.min(1, bend);
  for (const off of [-0.25, 0.22]) {
    const cx = b[0] + (ux / d) * w * off;
    const cy = b[1] + (uy / d) * w * off;
    pen.stroke([[cx - nx * w * 0.42 * k, cy - ny * w * 0.42 * k], [cx + (ux / d) * w * 0.12, cy + (uy / d) * w * 0.12],
      [cx + nx * w * 0.1, cy + ny * w * 0.1]], pen.lw * 1.1, T.inkS, 0.3, 0.5, 0.2);
  }
}

function sleeveCol(fit: Outfit): RGB {
  if (fit.top === 'track') return fit.top2 ?? fit.topCol;
  return fit.topCol;
}

/** A mitten hand (0) opening into a palm with four spread fingers (1): the fingers grow out of the
 *  mitten's tip and the thumb swings out, so the hand opens without a pop. The fingers show on figures
 *  taller than about 300 px on screen; smaller, an open hand is a wide mitten with its thumb out. Palm,
 *  thumb and fingers overlap, so a rim goes on the hand's outline only (Pen.outerRim). */
function hand(pen: Pen, l: Limb, B: Body, skin: Tones, sk?: Skel, open0 = 0): void {
  const c0 = l.c;
  const e = l.e;
  const ang = Math.atan2(e.y - c0.y, e.x - c0.x);
  const hx = lerp(c0.x, e.x, 0.5);
  const hy = lerp(c0.y, e.y, 0.5);
  const r = B.handR;
  const ca = Math.cos(ang);
  const sa = Math.sin(ang);
  // the thumb sits on the side toward the body's front (screen: toward the facing in side views)
  const front = sk ? Math.sin(sk.yaw) : 0;
  let ts = front >= 0 ? 1 : -1;
  if (sk && Math.abs(front) < 0.4) ts = l.side * (Math.cos(sk.yaw) >= 0 ? -1 : 1);
  const px = -sa * ts;
  const py = ca * ts;
  const screenH = B.h * pen.F.px();
  const fine = !pen.cheap && sk !== undefined && screenH > 300;
  const open = pen.cheap ? 0 : open0;
  const fingers = open * clamp((screenH - 220) / 120);
  const cx = hx + ca * r * 0.15;
  const cy = hy + sa * r * 0.15;
  const mitten = (c: Ctx, dx: number, dy: number): void => {
    // a mitten: an egg, narrow at the wrist and round at the fingers, and a thumb on the front side
    const P: Pt[] = [];
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      const along = Math.cos(a);
      const wide = (along > 0 ? 0.8 + 0.06 * open : 0.64) * Math.sin(a);
      const ln = 1.02 - 0.22 * open * Math.max(0, along);
      P.push([cx + ca * along * r * ln - sa * wide * r + dx, cy + sa * along * r * ln + ca * wide * r + dy]);
    }
    loop(c, P);
    const tk = 0.62 + 0.18 * open;
    const tx = cx - ca * r * (0.15 - 0.05 * open) + px * r * tk;
    const ty = cy - sa * r * (0.15 - 0.05 * open) + py * r * tk;
    ell(c, tx + dx, ty + dy, r * (0.44 + 0.06 * open), r * 0.24, ang + ts * (0.75 + 0.45 * open));
    if (fingers > 0.04) {
      // four fingers out of the palm's far edge, fanning apart (index on the thumb's side, s = 1),
      // the middle ones longest and the little finger shortest: about as long as the palm
      for (let i = 0; i < 4; i++) {
        const s = (i - 1.5) / 1.5;
        const fa = ang + ts * s * 0.3 * fingers;
        const bx = cx + ca * r * 0.45 + px * r * s * 0.5;
        const by = cy + sa * r * 0.45 + py * r * s * 0.5;
        const len = r * (0.95 - 0.1 * Math.abs(s) - (i === 0 ? 0.18 : 0)) * fingers;
        const fw = r * 0.19;
        ell(c, bx + Math.cos(fa) * len * 0.5 + dx, by + Math.sin(fa) * len * 0.5 + dy, len * 0.5 + fw, fw, fa);
      }
    }
  };
  pen.shape(mitten, skin, r, SKIN_LINE, 0);
  pen.outerRim(mitten, skin, r, [cx, cy], r * 1.3);
  if (fine && open < 0.3) {
    // finger separations on the far end of the mitten
    for (const k of [-0.32, 0.02]) {
      const bx = cx + ca * r * 0.5 + px * r * k;
      const by = cy + sa * r * 0.5 + py * r * k;
      pen.stroke([[bx, by], [bx + ca * r * 0.42, by + sa * r * 0.42]], pen.lw * 0.85, skin.inkS, 0.3, 0.3, 0.3);
    }
  }
}

function leg(pen: Pen, sk: Skel, l: Limb, fit: Outfit, spec: Spec, far: boolean): void {
  const B = sk.body;
  const k = far ? 0.8 : 1;
  const w = B.legR * 2;
  const skin = skinTones(pen, spec.head.skin, k);
  const cloth = pen.tones(fit.bottomCol, k);
  const long = fit.bottom === 'pants' || fit.bottom === 'track';
  const shortTo = fit.bottom === 'skirt' ? 0 : 0.72;
  if (!long) limbShape(pen, limbPath(l, 0.3, 1.98), w * 0.45, w * 0.33, skin, SKIN_LINE, 0.1);
  shoe(pen, sk, l, fit, k);
  if (long) {
    limbShape(pen, limbPath(l, 0, 1.93), w * 0.58, w * 0.46, cloth, 1, 0.06);
    crease(pen, l, w * 1.1, cloth, sk.pose[l.side > 0 ? 'lK' : 'rK']);
    if (fit.bottom === 'track') {
      const st = pen.tones(fit.bottom2 ?? hex('#FFFFFF'), k);
      const s = Math.sin(sk.yaw);
      const off = Math.abs(s) > 0.6 ? 0 : B.legR * 0.7 * l.side * Math.sign(Math.cos(sk.yaw) || 1);
      const Q = limbPath(l, 0.05, 1.9).map(([x, y]) => [x + off, y] as Pt);
      pen.line(Q, B.legR * 0.32, st.litS);
    }
  }
}

function shoe(pen: Pen, sk: Skel, l: Limb, fit: Outfit, k: number): void {
  const B = sk.body;
  const T = pen.tones(fit.shoeCol, k);
  const ax = l.c.x;
  const ay = l.c.y;
  const tx = l.e.x;
  const ty = l.e.y;
  const dx0 = tx - ax;
  const dy0 = ty - ay;
  const len = Math.hypot(dx0, dy0);
  const ang = len > 1e-3 ? Math.atan2(dy0, dx0) : 0;
  const hlen = Math.max(len * 0.75, B.shoeL * 0.33);
  const cx = ax + Math.cos(ang) * len * 0.42;
  const cy = ay + Math.sin(ang) * len * 0.42 + B.ankle * 0.4;
  const hh = B.shoeH * (fit.shoes === 'sandal' ? 0.42 : 0.62);
  if (fit.shoes === 'sandal') {
    // a sole under a bare foot with a strap
    const skin = skinTones(pen, SKIN_SANDAL, k);
    pen.shape((c, dx, dy) => ell(c, cx + dx, cy - hh * 0.6 + dy, hlen * 0.9, hh * 1.2, ang), skin, hh, SKIN_LINE);
    pen.shape((c, dx, dy) => ell(c, cx + dx, cy + hh * 0.7 + dy, hlen, hh * 0.5, ang), T, hh, 0.8);
    pen.line([[cx - Math.cos(ang) * hlen * 0.1, cy - hh * 1.4], [cx + Math.cos(ang) * hlen * 0.2, cy + hh * 0.4]],
      hh * 0.45, T.shdS);
    return;
  }
  pen.shape((c, dx, dy) => {
    // a rounded shoe: toe bigger than the heel
    const ca = Math.cos(ang);
    const sa = Math.sin(ang);
    const P: Pt[] = [[-hlen, -hh * 0.9], [-hlen * 1.05, hh * 0.6], [hlen * 0.2, hh * 1.0], [hlen * 1.12, hh * 0.85],
      [hlen * 1.12, -hh * 0.5], [hlen * 0.3, -hh * 1.25], [-hlen * 0.4, -hh * 1.5]];
    loop(c, P.map(([x, y]) => [cx + x * ca - y * sa * 0.2, cy + y + x * sa] as Pt), dx, dy);
  }, T, hh * 1.2);
  if (fit.shoes === 'sneaker') {
    const sole = pen.tones(hex('#F4F1EA'), k);
    pen.line([[cx - hlen * Math.cos(ang), cy + hh * 0.7], [cx + hlen * 1.05 * Math.cos(ang), cy + hh * 0.65]],
      hh * 0.42, sole.shdS);
  }
}
const SKIN_SANDAL = hex('#F2C29B');

// ---------------------------------------------------------------------------------------------
// body and clothes
// ---------------------------------------------------------------------------------------------
interface Frame2 {
  hx: number;
  hy: number;
  ux: number;
  uy: number;
  nx: number;
  ny: number;
  len: number;
  wS: number;
  wH: number;
  cf: number; // offset of the front centre line (3/4 views), in n units
  front: number; // cos yaw
}

function frameOf(sk: Skel, bulk = 1): Frame2 {
  const B = sk.body;
  const cy = Math.abs(Math.cos(sk.yaw));
  const sy = Math.abs(Math.sin(sk.yaw));
  const ax = sk.neck.x - sk.hip.x;
  const ay = sk.neck.y - sk.hip.y;
  const len = Math.hypot(ax, ay) || 1;
  const ux = ax / len;
  const uy = ay / len;
  return {hx: sk.hip.x, hy: sk.hip.y, ux, uy, nx: -uy, ny: ux, len,
    wS: Math.hypot(B.sw * cy, B.bd * 1.05 * sy) * bulk, wH: Math.hypot(B.hw * 1.2 * cy, B.bd * 0.98 * sy) * bulk,
    cf: Math.sin(sk.yaw) * 0.55, front: Math.cos(sk.yaw)};
}

/** A point in the torso frame: s across (in n units), k along (0 hip, 1 neck). */
const tp = (f: Frame2, s: number, k: number): Pt => [f.hx + f.nx * s + f.ux * k * f.len, f.hy + f.ny * s + f.uy * k * f.len];

const HEM: Record<Top, number> = {tee: 0.16, track: 0.14, hoodie: 0.28, shirt: 0.12, blouse: 0.26, jacket: 0.28,
  coat: 0.5, cardigan: 0.32, gown: 1.2, sweater: 0.24};

function torsoPts(sk: Skel, f: Frame2, top: Top, wind: number, sway: number): Pt[] {
  const B = sk.body;
  const drop = HEM[top] * B.L * (top === 'gown' ? 0.62 : 1);
  const flare = top === 'gown' ? 1.7 : top === 'coat' ? 1.12 : top === 'tee' ? 1.06 : top === 'blouse' ? 1.1 : 1.02;
  const kd = -drop / f.len;
  const fl = wind * B.u * 0.08 + sway * B.u * 0.05;
  const fwd = Math.sign(Math.sin(sk.yaw)) * Math.min(1, Math.abs(Math.sin(sk.yaw)) * 1.3);
  const belly = fwd * B.bd * 0.12;
  const s = (x: number, k: number, shift = 0): Pt => {
    const q = tp(f, x, k);
    return [q[0] + shift, q[1]];
  };
  const wS = f.wS;
  const wH = f.wH * flare;
  // the neckline, a sloping shoulder, the armpit, a soft waist, the hem
  const wW = lerp(wS, f.wH, 0.62) * (top === 'coat' || top === 'gown' ? 1.02 : 0.95);
  // from behind the shoulders slope a little more from the collar (the back's trapezius)
  const kb = clamp(-Math.cos(sk.yaw) * 2 - 0.4);
  const sh = lerp(0.78, 0.75, kb);
  const shK = lerp(0.94, 0.905, kb);
  return [
    s(-wS * 0.34, 1.02),
    s(-wS * sh, shK),
    s(-wS * 1.0, 0.8),
    s(-wS * 0.98, 0.62),
    s(-wW + Math.min(0, belly), 0.32),
    s(-wH * 1.02 + Math.min(0, belly), kd * 0.5, fl * 0.5),
    s(-wH * 0.97, kd, fl),
    s(0, kd * 1.04, fl),
    s(wH * 0.97, kd, fl),
    s(wH * 1.02 + Math.max(0, belly), kd * 0.5, fl * 0.5),
    s(wW + Math.max(0, belly), 0.32),
    s(wS * 0.98, 0.62),
    s(wS * 1.0, 0.8),
    s(wS * sh, shK),
    s(wS * 0.34, 1.02),
  ];
}

function torso(pen: Pen, sk: Skel, fit: Outfit, spec: Spec, wind: number, sway: number, lod: number): Pt[] {
  const B = sk.body;
  const top = fit.top;
  const bulk = top === 'coat' ? 1.22 : top === 'hoodie' || top === 'jacket' || top === 'sweater' ? 1.06 : 1;
  const f = frameOf(sk, bulk);
  const P = torsoPts(sk, f, top, wind, sway);
  const T = pen.tones(fit.topCol);
  const c = pen.c;
  pen.shape((cc, dx, dy) => loop(cc, P, dx, dy), T, Math.max(f.wS, f.len * 0.5));
  if (lod < 0.2) return P;
  const front = f.front;
  const cfx = f.cf * f.wS;
  c.save();
  c.beginPath();
  loop(c, P);
  c.clip();
  const thin = pen.lw * 1.0;
  const acc = fit.top2 ? pen.tones(fit.top2) : T;
  if (top === 'track') {
    // blue yoke over the shoulders, white body, a zip; from behind the yoke dips over the shoulder
    // blades instead of ruling a line across the back
    const dip = 0.09 * clamp(-front * 2 - 0.4);
    const yoke = (ox: number, oy: number) => {
      const a = tp(f, -f.wS * 1.6, 0.66);
      const m = tp(f, 0, 0.66 - dip * 2);
      const b = tp(f, f.wS * 1.6, 0.66);
      c.moveTo(a[0] + ox, a[1] + oy);
      c.quadraticCurveTo(m[0] + ox, m[1] + oy, b[0] + ox, b[1] + oy);
      for (const q of [tp(f, f.wS * 1.6, 1.4), tp(f, -f.wS * 1.6, 1.4)]) c.lineTo(q[0] + ox, q[1] + oy);
      c.closePath();
    };
    c.beginPath();
    yoke(0, 0);
    c.fillStyle = acc.shdS;
    c.fill();
    c.beginPath();
    yoke(pen.lx * B.u * 0.05, pen.ly * B.u * 0.05 + B.u * 0.01);
    c.fillStyle = acc.litS;
    c.fill();
    const a = tp(f, -f.wS * 1.6, 0.655);
    const m = tp(f, 0, 0.655 - dip * 2);
    const b = tp(f, f.wS * 1.6, 0.655);
    c.beginPath();
    c.moveTo(a[0], a[1]);
    c.quadraticCurveTo(m[0], m[1], b[0], b[1]);
    c.lineWidth = B.u * 0.03;
    c.strokeStyle = acc.inkS;
    c.stroke();
    if (front > -0.1) pen.line([tp(f, cfx, 1.0), tp(f, cfx, -HEM.track * B.L / f.len)], thin, T.inkS);
  } else if (top === 'shirt' && front > -0.1) {
    pen.line([tp(f, cfx, 0.95), tp(f, cfx, -0.12)], thin, T.inkS);
    for (let i = 0; i < 4; i++) {
      const q = tp(f, cfx + f.wS * 0.08, 0.8 - i * 0.24);
      c.beginPath();
      ell(c, q[0], q[1], B.u * 0.022, B.u * 0.022);
      c.fillStyle = T.inkS;
      c.fill();
    }
    if (lod > 0.5) {
      // a chest pocket on the figure's left, and the soft folds where the shirt tucks in
      const px = cfx + f.wS * 0.5 * (front >= 0 ? 1 : -1) * Math.sign(Math.cos(sk.yaw) || 1);
      const q0 = tp(f, px - f.wS * 0.2, 0.74);
      const q1 = tp(f, px + f.wS * 0.2, 0.74);
      const q2 = tp(f, px + f.wS * 0.18, 0.56);
      const q3 = tp(f, px - f.wS * 0.18, 0.56);
      pen.line([q0, q3, q2, q1], thin * 0.9, T.inkS);
      for (const sx of [-0.55, 0.35]) {
        pen.stroke([tp(f, cfx + sx * f.wS, 0.16), tp(f, cfx + (sx + 0.12) * f.wS, 0.05), tp(f, cfx + (sx + 0.2) * f.wS,
          0.02)], thin * 1.1, T.inkS, 0.3, 0.5, 0.2);
      }
    }
  } else if (top === 'hoodie' && front > 0.1) {
    const pk = [tp(f, cfx - f.wS * 0.55, 0.32), tp(f, cfx + f.wS * 0.55, 0.32), tp(f, cfx + f.wS * 0.72, 0.02),
      tp(f, cfx - f.wS * 0.72, 0.02)];
    c.beginPath();
    c.moveTo(pk[0][0], pk[0][1]);
    c.lineTo(pk[1][0], pk[1][1]);
    c.quadraticCurveTo(tp(f, cfx + f.wS * 0.75, 0.2)[0], tp(f, cfx + f.wS * 0.75, 0.2)[1], pk[2][0], pk[2][1]);
    c.moveTo(pk[0][0], pk[0][1]);
    c.quadraticCurveTo(tp(f, cfx - f.wS * 0.75, 0.2)[0], tp(f, cfx - f.wS * 0.75, 0.2)[1], pk[3][0], pk[3][1]);
    c.lineWidth = thin;
    c.strokeStyle = T.inkS;
    c.stroke();
    for (const sgn of [-1, 1]) {
      pen.line([tp(f, cfx + sgn * f.wS * 0.18, 0.98), tp(f, cfx + sgn * f.wS * 0.22, 0.68)], thin * 1.2,
        css(mix(T.lit, [1, 1, 1], 0.6)));
    }
  } else if (top === 'blouse' && lod > 0.4) {
    // tiny white flowers, fixed in the blouse's frame
    c.fillStyle = css(mix(T.lit, [1, 1, 1], 0.75), 0.9);
    for (let i = 0; i < 22; i++) {
      const s = (rnd(i, 11) * 2 - 1) * 1.1;
      const k = rnd(i, 12) * 1.25 - 0.25;
      const q = tp(f, s * f.wS, k);
      const r = B.u * 0.022;
      for (let j = 0; j < 4; j++) {
        c.beginPath();
        ell(c, q[0] + Math.cos(j * 1.57 + i) * r, q[1] + Math.sin(j * 1.57 + i) * r, r * 0.8, r * 0.8);
        c.fill();
      }
    }
    if (front > -0.1) for (let i = 0; i < 4; i++) {
      const q = tp(f, cfx, 0.85 - i * 0.24);
      c.beginPath();
      ell(c, q[0], q[1], B.u * 0.025, B.u * 0.025);
      c.fillStyle = T.inkS;
      c.fill();
    }
  } else if ((top === 'jacket' || top === 'coat') && front > -0.1) {
    pen.line([tp(f, cfx, 1.0), tp(f, cfx, -HEM[top] * B.L / f.len)], thin * 1.3, T.inkS);
    if (top === 'coat') {
      // quilting lines of a padded coat
      for (let i = 1; i < 4; i++) {
        const k = 1 - i * 0.33;
        pen.stroke([tp(f, -f.wS * 1.1, k + 0.03), tp(f, 0, k - 0.02), tp(f, f.wS * 1.1, k + 0.03)], thin * 1.2,
          T.shdS, 0.2, 0.2, 0.3);
      }
    }
  } else if (top === 'cardigan' && front > -0.1) {
    const inner = pen.tones(fit.top2 ?? hex('#FFFFFF'));
    c.beginPath();
    const a = tp(f, cfx - f.wS * 0.38, 1.05);
    const b = tp(f, cfx + f.wS * 0.38, 1.05);
    const m = tp(f, cfx, 0.5);
    c.moveTo(a[0], a[1]);
    c.lineTo(m[0], m[1]);
    c.lineTo(b[0], b[1]);
    c.closePath();
    c.fillStyle = inner.litS;
    c.fill();
    pen.line([a, m, tp(f, cfx, -0.3)], thin, T.inkS);
    for (let i = 0; i < 3; i++) {
      const q = tp(f, cfx + f.wS * 0.06, 0.4 - i * 0.22);
      c.beginPath();
      ell(c, q[0], q[1], B.u * 0.028, B.u * 0.028);
      c.fillStyle = T.inkS;
      c.fill();
    }
  } else if ((top === 'tee' || top === 'sweater') && lod > 0.5) {
    // a hem line and a couple of folds at the waist where the cloth gathers over the hip
    const hk = -HEM[top] * B.L / f.len;
    pen.stroke([tp(f, -f.wH * 0.9, hk + 0.05), tp(f, 0, hk + 0.03), tp(f, f.wH * 0.9, hk + 0.05)], thin * 0.9, T.inkS,
      0.2, 0.2, 0.3);
    const sgn = Math.sin(sk.yaw) >= 0 ? -1 : 1;
    pen.stroke([tp(f, sgn * f.wH * 0.85, 0.3), tp(f, sgn * f.wH * 0.55, 0.18), tp(f, sgn * f.wH * 0.45, 0.12)], thin * 1.1,
      T.inkS, 0.3, 0.5, 0.2);
    if (top === 'sweater') {
      pen.line([tp(f, -f.wH * 0.95, hk + 0.12), tp(f, f.wH * 0.95, hk + 0.12)], thin * 0.8, T.inkS);
    }
  } else if (top === 'gown' && front > -0.1) {
    pen.line([tp(f, cfx, 0.98), tp(f, cfx * 1.3, -1.2)], thin, T.inkS);
  }
  // from behind: two soft folds under the shoulder blades, so the back is a back and not a board
  const kb = clamp(-front * 2 - 0.4);
  if (kb > 0.05 && lod > 0.35 && !pen.cheap && top !== 'gown' && top !== 'coat') {
    const ga = c.globalAlpha;
    c.globalAlpha = ga * kb * 0.8;
    const k0 = top === 'track' ? 0.56 : 0.7;
    for (const sg of [-1, 1]) {
      pen.stroke([tp(f, sg * f.wS * 0.56, k0), tp(f, sg * f.wS * 0.4, k0 - 0.13), tp(f, sg * f.wS * 0.43, k0 - 0.25)],
        thin * 1.1, T.inkS, 0.3, 0.5, 0.2);
    }
    c.globalAlpha = ga;
  }
  c.restore();
  // collars
  if (front > -0.25) {
    const col = top === 'shirt' ? pen.tones(mix(fit.topCol, [1, 1, 1], 0.25)) : acc;
    if (top === 'shirt' || top === 'jacket' || top === 'track' || top === 'coat') {
      for (const sgn of [-1, 1]) {
        const q0 = tp(f, cfx + sgn * f.wS * 0.05, 0.88);
        const q1 = tp(f, cfx + sgn * f.wS * 0.5, 1.07);
        const q2 = tp(f, cfx + sgn * f.wS * 0.45, 0.86);
        pen.shape((cc, dx, dy) => {
          cc.moveTo(q0[0] + dx, q0[1] + dy);
          cc.lineTo(q1[0] + dx, q1[1] + dy);
          cc.lineTo(q2[0] + dx, q2[1] + dy);
          cc.closePath();
        }, top === 'shirt' ? col : T, f.wS * 0.25, 0.7, 0.5);
      }
    } else if (top === 'tee' || top === 'blouse' || top === 'sweater') {
      const a = tp(f, cfx - f.wS * 0.4, 1.0);
      const m = tp(f, cfx, 0.88);
      const b = tp(f, cfx + f.wS * 0.4, 1.0);
      pen.stroke([a, m, b], thin * 1.4, T.inkS, 0.2, 0.2, 0.4);
    }
  }
  return P;
}

/** Shorts, trousers or a skirt over the hips. */
function bottoms(pen: Pen, sk: Skel, fit: Outfit, wind: number, sway: number): void {
  const B = sk.body;
  const f = frameOf(sk);
  const T = pen.tones(fit.bottomCol);
  if (fit.bottom === 'skirt') {
    const k = -B.L * 0.48 / f.len;
    const fl = wind * B.u * 0.08 + sway * B.u * 0.06;
    const P: Pt[] = [tp(f, -f.wH * 0.95, 0.2), tp(f, -f.wH * 1.45, k), tp(f, 0, k * 1.04), tp(f, f.wH * 1.45, k),
      tp(f, f.wH * 0.95, 0.2)].map(([x, y], i) => [x + (i > 0 && i < 4 ? fl : 0), y] as Pt);
    pen.shape((c, dx, dy) => {
      c.moveTo(P[0][0] + dx, P[0][1] + dy);
      c.lineTo(P[1][0] + dx, P[1][1] + dy);
      c.quadraticCurveTo(P[2][0] + dx, P[2][1] + dy + B.u * 0.05, P[3][0] + dx, P[3][1] + dy);
      c.lineTo(P[4][0] + dx, P[4][1] + dy);
      c.closePath();
    }, T, f.wH * 1.3);
    return;
  }
  const crotch = -B.legR * 1.2 / f.len;
  if (fit.bottom === 'shorts') {
    // one piece: the waist, two short legs following the thighs, a hem on each
    const th = (l: Limb, u: number): Pt => onLimb(l, u);
    const l1 = sk.ll.a.x <= sk.rl.a.x ? sk.ll : sk.rl;
    const l2 = l1 === sk.ll ? sk.rl : sk.ll;
    const wl = B.legR * 1.38;
    const hem = (l: Limb, side: number): [Pt, Pt] => {
      const e = th(l, 0.7);
      const d = th(l, 0.5);
      const ang = Math.atan2(e[1] - d[1], e[0] - d[0]) + Math.PI / 2;
      const ox = Math.cos(ang) * wl * side;
      const oy = Math.sin(ang) * wl * side;
      return [[e[0] - ox, e[1] - oy], [e[0] + ox, e[1] + oy]];
    };
    const [a1, b1] = hem(l1, 1);
    const [a2, b2] = hem(l2, 1);
    const outerL = a1[0] < b1[0] ? a1 : b1;
    const innerL = a1[0] < b1[0] ? b1 : a1;
    const innerR = a2[0] < b2[0] ? a2 : b2;
    const outerR = a2[0] < b2[0] ? b2 : a2;
    const waistL = tp(f, -f.wH * 1.0, 0.24);
    const waistR = tp(f, f.wH * 1.0, 0.24);
    const fork = tp(f, 0, crotch * 1.05);
    const P: Pt[] = [waistL, tp(f, -f.wH * 1.08, crotch * 0.3), outerL, innerL, fork, innerR, outerR,
      tp(f, f.wH * 1.08, crotch * 0.3), waistR];
    pen.shape((c, dx, dy) => {
      c.moveTo(P[0][0] + dx, P[0][1] + dy);
      for (let i = 1; i < P.length; i++) c.lineTo(P[i][0] + dx, P[i][1] + dy);
      c.closePath();
    }, T, f.wH, 0.9, 0.6);
    if (!pen.cheap) {
      pen.line([innerL, outerL], pen.lw * 0.9, T.inkS);
      pen.line([innerR, outerR], pen.lw * 0.9, T.inkS);
      const m = tp(f, 0, 0.1);
      pen.stroke([m, tp(f, f.cf * f.wH * 0.1, crotch * 0.6)], pen.lw * 0.9, T.inkS, 0.3, 0.3, 0.3);
    }
  } else {
    pen.shape((c, dx, dy) => loop(c, [tp(f, -f.wH * 0.98, 0.24), tp(f, -f.wH * 1.02, crotch * 0.7), tp(f, 0, crotch * 1.3),
      tp(f, f.wH * 1.02, crotch * 0.7), tp(f, f.wH * 0.98, 0.24)], dx, dy), T, f.wH, 0.9, 0.6);
  }
  if (fit.top === 'shirt') {
    const belt = pen.tones(hex('#3A2E2A'));
    pen.line([tp(f, -f.wH * 0.98, 0.14), tp(f, f.wH * 0.98, 0.14)], B.u * 0.06, belt.litS);
  }
}

function straps(pen: Pen, sk: Skel, fit: Outfit): void {
  const B = sk.body;
  const f = frameOf(sk);
  const T = pen.tones(fit.backCol ?? hex('#3A5A8C'));
  for (const sgn of [-1, 1]) {
    const a = tp(f, sgn * f.wS * 0.58, 1.0);
    const b = tp(f, sgn * f.wS * 0.72, 0.4);
    const d = tp(f, sgn * f.wS * 0.95, 0.12);
    pen.tube([a, b, d], B.u * 0.07, T, 0.7);
  }
}

// ---------------------------------------------------------------------------------------------
// tiny figures
// ---------------------------------------------------------------------------------------------
/** A figure below about 40 screen px: flat silhouette in its colours, no face. */
function simple(pen: Pen, spec: Spec, sk: Skel): void {
  const c = pen.c;
  const B = sk.body;
  const fit = spec.outfit;
  const tb = pen.tones(fit.bottomCol);
  const tt = pen.tones(fit.topCol);
  const ts = skinTones(pen, spec.head.skin);
  const th = pen.tones(spec.head.hair);
  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.lineWidth = B.legR * 2;
  c.strokeStyle = tb.shdS;
  c.beginPath();
  for (const l of [sk.ll, sk.rl]) {
    c.moveTo(l.a.x, l.a.y);
    c.lineTo(l.b.x, l.b.y);
    c.lineTo(l.c.x, l.c.y + B.ankle);
  }
  c.stroke();
  c.lineWidth = B.armR * 2;
  c.strokeStyle = tt.shdS;
  c.beginPath();
  for (const l of [sk.la, sk.ra]) {
    c.moveTo(l.a.x, l.a.y);
    c.lineTo(l.b.x, l.b.y);
    c.lineTo(l.c.x, l.c.y);
  }
  c.stroke();
  const f = frameOf(sk);
  c.beginPath();
  loop(c, torsoPts(sk, f, fit.top, 0, 0));
  c.fillStyle = tt.litS;
  c.fill();
  const h = sk.head;
  c.beginPath();
  ell(c, h.x, h.y, B.R, B.R * 0.97);
  c.fillStyle = ts.litS;
  c.fill();
  c.beginPath();
  const a = Math.cos(sk.headYaw);
  // hair: the top half, all of it from behind
  c.ellipse(h.x, h.y - B.R * 0.08, B.R * 1.04, B.R * 1.0, 0, Math.PI * (a > 0 ? 1.05 : 0.7), Math.PI * (a > 0 ? 1.95 : 2.3));
  c.closePath();
  c.fillStyle = th.litS;
  c.fill();
}
