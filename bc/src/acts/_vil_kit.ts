/**
 * Helpers of the village part and the ending (worker vil): pieces the kits do not have (the kite,
 * the woven travel bag, the family seen through a window, the too-small hat on the grown man) and
 * the two compositions shared by several shots: the opening field at dawn (part 1 shot A and the
 * ending's field) and the village entrance under the camphor tree (the four seasons).
 *
 * Scale. The people kit draws 2.1 world units per centimetre (BOY.h = 269 at parallax 1) while the
 * sets take m world units per metre; a set that stands next to people uses m = 210 * k when the
 * people are drawn at k times their own height.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light} from '../kit/light';
import {CX, Pt, RGB, TAU, clamp, css, hex, keys, lerp, mix, rnd, shade, smooth} from '../kit/core';
import {
  PaddyOpts, bamboo, birds, clouds, clover, fieldRidge, grass, grove, mist, paddies, range, shareEnv, sky, smoke,
  groundY, tree, village, wildflowers, wind,
} from '../kit/world';
import {
  Anchors, DogOpts, FACES, Face, Limb, MOM, DAD, GRANDMA, PersonOpts, Spec, bodyOf, dog, idle, person, shoulderSeat,
} from '../kit/people';
import {strawHatFree} from '../kit/people/props';
import type {Rect} from '../kit/sets/paint';

/** People are drawn at k times their height; sets beside them take this many units per metre. */
export const setM = (k: number): number => 210 * k;

/** Distance travelled from t0 to t under eased speed keys [(t, v)] (a pure function of t). */
export function distOf(t: number, t0: number, k: ReadonlyArray<readonly [number, number]>): number {
  const n = Math.max(0, Math.ceil((t - t0) * 60));
  if (n === 0) return 0;
  const h = (t - t0) / n;
  let d = 0;
  for (let i = 0; i < n; i++) d += keys(t0 + (i + 0.5) * h, k) * h;
  return d;
}

/** Draw fn with the camera's tilt applied as a screen translation (world/fields' paddies project
 *  with their own inlined camera, which leaves out Cam.ty: under a tilt the field would stay put
 *  while the sky moves). Cheap: the same context, a frame whose base is moved by the tilt. */
export function untilted(F: Frame, fn: (G: Frame) => void): void {
  const ty = F.cam.ty;
  if (Math.abs(ty) < 0.01) {
    fn(F);
    return;
  }
  const c = F.ctx;
  c.save();
  c.setTransform(F.base);
  c.translate(0, ty);
  const G = new Frame(c, F.t, F.frameIndex);
  G.cam = new Cam(F.cam.cx, F.cam.cy, F.cam.zoom, F.cam.rot, 0);
  G.light = F.light;
  shareEnv(F, G);
  try {
    fn(G);
  } finally {
    c.restore();
  }
}

/** paddies() that follows a tilting camera. */
export const paddiesT = (F: Frame, o: PaddyOpts): void => untilted(F, (G) => paddies(G, o));

/** The layer y of parallax p that the camera shows at screen y sy (to put a foreground row's base
 *  just below the frame, whatever the camera). */
export const layerY = (F: Frame, p: number, sy: number): number => F.lcam(p).toWorld(CX, sy)[1];

/** The dog changing from one act to another (stand to lie, walk to sit) over dur seconds from t0:
 *  the two drawings crossfade quickly, a smear rather than a pop (dog() has discrete acts). */
export function dogBlend(F: Frame, t0: number, dur: number, a: DogOpts, b: DogOpts): void {
  const u = clamp((F.t - t0) / dur);
  if (u <= 0) {
    dog(F, a);
    return;
  }
  if (u >= 1) {
    dog(F, b);
    return;
  }
  const c = F.ctx;
  c.save();
  c.globalAlpha = 1 - smooth(u);
  dog(F, a);
  c.globalAlpha = smooth(u);
  dog(F, b);
  c.restore();
}

// ---- the kite --------------------------------------------------------------------------------------
/** A diamond kite (red and yellow halves, a cross spar) at (x, y), tilted by rot, `s` from nose to
 *  tail, with a long tail of bows that waves with the wind; line art like every moving prop. */
export function kite(F: Frame, x: number, y: number, s: number, rot = 0, t = F.t, seed = 0): void {
  const c = F.ctx;
  const red = F.tone(hex('#D8402E'), F.p, 0.9);
  const yel = F.tone(hex('#F2C442'), F.p, 0.95);
  const lw = Math.max(1.2 / F.px(), s * 0.03);
  c.save();
  c.translate(x, y);
  c.rotate(rot);
  // the tail first (behind): a curve from the bottom point with bows along it
  const tail: Pt[] = [];
  for (let i = 0; i <= 14; i++) {
    const u = i / 14;
    const w = Math.sin(t * 4.2 - u * 5.5 + seed) * s * 0.35 * u + Math.sin(t * 2.3 - u * 3 + seed) * s * 0.12;
    tail.push([w, s * 0.62 + u * s * 3.2]);
  }
  c.beginPath();
  tail.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
  c.strokeStyle = css(F.ink(yel, 0.4));
  c.lineWidth = lw * 0.8;
  c.lineCap = 'round';
  c.stroke();
  for (let i = 3; i <= 14; i += 3) {
    const [bx, by] = tail[i];
    const col = i % 6 === 0 ? red : yel;
    c.beginPath();
    c.moveTo(bx, by);
    c.lineTo(bx - s * 0.13, by - s * 0.06);
    c.lineTo(bx - s * 0.13, by + s * 0.06);
    c.closePath();
    c.moveTo(bx, by);
    c.lineTo(bx + s * 0.13, by - s * 0.06);
    c.lineTo(bx + s * 0.13, by + s * 0.06);
    c.closePath();
    c.fillStyle = css(col);
    c.fill();
    c.strokeStyle = css(F.ink(col));
    c.lineWidth = lw * 0.6;
    c.stroke();
  }
  // the sail: four triangles, two colours
  const N: Pt = [0, -s * 0.38];
  const L: Pt = [-s * 0.3, -s * 0.12];
  const R: Pt = [s * 0.3, -s * 0.12];
  const B: Pt = [0, s * 0.62];
  const C0: Pt = [0, -s * 0.12];
  const tri = (a: Pt, b: Pt, d: Pt, col: RGB) => {
    c.beginPath();
    c.moveTo(a[0], a[1]);
    c.lineTo(b[0], b[1]);
    c.lineTo(d[0], d[1]);
    c.closePath();
    c.fillStyle = css(col);
    c.fill();
  };
  tri(N, L, C0, red);
  tri(N, R, C0, yel);
  tri(L, B, C0, yel);
  tri(R, B, C0, shade(red, -0.06));
  c.beginPath();
  c.moveTo(N[0], N[1]);
  c.lineTo(R[0], R[1]);
  c.lineTo(B[0], B[1]);
  c.lineTo(L[0], L[1]);
  c.closePath();
  c.strokeStyle = css(F.ink(red));
  c.lineWidth = lw;
  c.lineJoin = 'round';
  c.stroke();
  c.beginPath();
  c.moveTo(N[0], N[1]);
  c.lineTo(B[0], B[1]);
  c.moveTo(L[0], L[1]);
  c.lineTo(R[0], R[1]);
  c.lineWidth = lw * 0.6;
  c.stroke();
  c.restore();
}

/** Where the kite flies at time t: climbing from `p0` toward a height on the wind, wandering. */
export function kiteAt(t: number, t0: number, hand: Pt, climb: number, back: number): {p: Pt; rot: number} {
  const u = smooth(clamp((t - t0) / 3.2));
  const wx = Math.sin(t * 0.9) * 26 + Math.sin(t * 2.1) * 9;
  const wy = Math.sin(t * 1.3 + 1) * 18;
  const p: Pt = [hand[0] - lerp(back * 0.35, back, u) + wx, hand[1] - lerp(30, climb, u) + wy];
  return {p, rot: -0.35 + Math.sin(t * 1.7) * 0.18};
}

// ---- the woven travel bag (蛇皮袋 style stripes) ---------------------------------------------------------
/** A big woven bag hanging from a hand at p (or standing on the ground when `ground` is its foot):
 *  stripes of red, blue and white plastic weave, bulging with what it holds. */
export function wovenBag(F: Frame, p: Pt, s: number, o: {ground?: boolean; rot?: number; seed?: number} = {}): void {
  const c = F.ctx;
  const base = F.tone(hex('#ECE6DA'), F.p, 0.8);
  const ink = F.ink(base);
  const w = s * 0.9;
  const h = s * 0.75;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(o.rot ?? 0);
  const y0 = o.ground ? -h : s * 0.12;
  const shape = () => {
    c.beginPath();
    c.moveTo(-w * 0.45, y0);
    c.quadraticCurveTo(0, y0 - s * 0.06, w * 0.45, y0);
    c.quadraticCurveTo(w * 0.62, y0 + h * 0.5, w * 0.5, y0 + h);
    c.quadraticCurveTo(0, y0 + h * 1.06, -w * 0.5, y0 + h);
    c.quadraticCurveTo(-w * 0.62, y0 + h * 0.5, -w * 0.45, y0);
    c.closePath();
  };
  shape();
  c.fillStyle = css(base);
  c.fill();
  c.save();
  c.clip();
  const bands: Array<[number, RGB]> = [[0.18, hex('#C8423A')], [0.3, hex('#3D6BB0')], [0.62, hex('#3D6BB0')],
    [0.74, hex('#C8423A')]];
  for (const [u, col] of bands) {
    c.fillStyle = css(F.tone(col, F.p, 0.8));
    c.fillRect(-w, y0 + h * u, 2 * w, h * 0.06);
  }
  // the shade side (away from the key) as one soft tone
  c.fillStyle = css(F.light.shade, 0.28);
  c.fillRect(w * 0.12, y0 - s, w, h + 2 * s);
  c.restore();
  shape();
  c.strokeStyle = css(ink);
  c.lineWidth = Math.max(1 / F.px(), s * 0.025);
  c.lineJoin = 'round';
  c.stroke();
  if (!o.ground) {
    // the gathered neck and the knot in the hand
    c.beginPath();
    c.moveTo(-w * 0.12, y0 + s * 0.02);
    c.quadraticCurveTo(0, -s * 0.05, w * 0.12, y0 + s * 0.02);
    c.stroke();
  }
  c.restore();
}

// ---- the family through the window on New Year's Eve -------------------------------------------------
/** One at the table: [spec, u across the window, facing yaw, drop (head heights below the seated
 *  height: slipping down from the chair), face]. */
export type Diner = readonly [Spec, number, number, number?, Face?];

/** The room's light: the lamp over the table, from in front of the faces. */
const ROOM: Light = {...LIGHTS.lamp, front: 0.85, sunX: 0.5, rimA: 0.35};

/** Heads and shoulders of the family at the table, seen through window r (clipped by the caller);
 *  k is the people's scale (the same as outside). They sit in the room's lamp light, and round red
 *  paper-cuts (plain petals) hang in the panes' top corners. */
export function family(F: Frame, r: Rect, who: ReadonlyArray<Diner>, t: number, k: number): void {
  const c = F.ctx;
  const old = F.light;
  F.light = ROOM;
  try {
    // the room: a warm back wall, the lamp's pool high in the middle
    c.fillStyle = css(F.tone(hex('#D9A27A'), 1, 0.55));
    c.fillRect(r.x, r.y, r.w, r.h);
    const cx = r.x + r.w * 0.5;
    const g = c.createRadialGradient(cx, r.y + r.h * 0.1, 0, cx, r.y + r.h * 0.1, r.w * 0.75);
    g.addColorStop(0, css(mix(F.light.key, [1, 1, 1], 0.45), 0.85));
    g.addColorStop(1, css(F.light.key, 0));
    c.fillStyle = g;
    c.fillRect(r.x, r.y, r.w, r.h);
    for (const [spec, u, yaw, drop = 0, face = FACES.smile] of who) {
      const h = spec.h * k * (spec.heads < 3.5 ? 1.12 : 1);
      // seated: the head sits a little above the window's middle, the table hides the rest
      const head = h / spec.heads;
      person(F, spec, {x: r.x + r.w * u, y: r.y + r.h * 0.42 - head * 0.5 + h + drop * head, h, yaw,
        pose: idle(t, spec.seed), face, t});
    }
    // the table's edge across the bottom, a little steam over the dishes
    const yT = r.y + r.h * 0.78;
    c.fillStyle = css(F.tone(hex('#7A3E28'), 1, 0.6));
    c.fillRect(r.x, yT, r.w, r.h * 0.22);
    c.fillStyle = css(F.tone(hex('#9A5A3A'), 1, 0.9));
    c.fillRect(r.x, yT, r.w, r.h * 0.025);
    c.strokeStyle = css([1, 0.97, 0.92], 0.16);
    c.lineWidth = r.w * 0.02;
    c.lineCap = 'round';
    for (let i = 0; i < 3; i++) {
      const x0 = r.x + r.w * (0.42 + 0.08 * i);
      const ph = t * 1.3 + i * 2.1;
      c.beginPath();
      c.moveTo(x0, yT);
      c.bezierCurveTo(x0 + r.w * 0.03 * Math.sin(ph), yT - r.h * 0.08, x0 - r.w * 0.03 * Math.sin(ph + 1),
        yT - r.h * 0.15, x0 + r.w * 0.02 * Math.sin(ph + 2), yT - r.h * 0.22);
      c.stroke();
    }
    // paper-cuts in the top corners of the two panes
    for (const [u, s] of [[0.12, 0], [0.88, 1]] as const) paperCut(F, r.x + r.w * u, r.y + r.h * 0.12, r.w * 0.075, s);
  } finally {
    F.light = old;
  }
}

/** A round red paper-cut stuck on the glass: a disc with a ring of petal holes and a centre hole. */
function paperCut(F: Frame, x: number, y: number, R: number, seed: number): void {
  const c = F.ctx;
  const p = new Path2D();
  p.arc(x, y, R, 0, TAU);
  const n = 6 + (seed % 2) * 2;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * TAU + seed;
    const px = x + Math.cos(a) * R * 0.58;
    const py = y + Math.sin(a) * R * 0.58;
    p.moveTo(px + R * 0.17, py);
    p.ellipse(px, py, R * 0.17, R * 0.1, a, 0, TAU);
  }
  p.moveTo(x + R * 0.2, y);
  p.arc(x, y, R * 0.2, 0, TAU);
  c.fillStyle = css(F.tone(hex('#D8382C'), 1, 0.9), 0.92);
  c.fill(p, 'evenodd');
}

export const FAMILY = {MOM, DAD, GRANDMA};

// ---- the shoulder ride -------------------------------------------------------------------------------
/** A child on a parent's shoulders, drawn so that it reads. The kit's shoulderSeat sets the rider on
 *  the parent's neck and the rider, drawn after, covers the parent's face; here the rider sits
 *  behind the parent's head (moved back along the facing by `back` head radii and up by `up`) and is
 *  drawn first, the parent over him with both hands on his shins, then the rider's legs again over
 *  the parent's chest and the parent's hands again over the shins. rO has no x, y: the seat sets
 *  them. Returns both figures' anchors. */
export function shoulderRide(F: Frame, parent: Spec, pO: PersonOpts, rider: Spec, rO: Omit<PersonOpts, 'x' | 'y'>,
  o: {back?: number; up?: number} = {}): {parent: Anchors; rider: Anchors} {
  const c = F.ctx;
  // where the parent's neck is: a dry run far off the canvas
  c.save();
  c.translate(-1e5, 0);
  const d0 = person(F, parent, pO);
  c.restore();
  const B = bodyOf(rider.heads, rO.h ?? rider.h, rider.build ?? 1);
  const s = shoulderSeat(d0.skel.neck, B);
  const yaw = rO.yaw ?? pO.yaw ?? 0;
  const rOpts: PersonOpts = {...rO, x: s[0] - Math.sin(yaw) * d0.R * (o.back ?? 1), y: s[1] - d0.R * (o.up ?? 0.3)};
  const a = person(F, rider, rOpts);
  const shin = (l: Limb): Pt => [lerp(l.b.x, l.c.x, 0.5), lerp(l.b.y, l.c.y, 0.5)];
  const pOpts: PersonOpts = {...pO, reach: {l: shin(a.skel.ll), r: shin(a.skel.rl)}};
  const d = person(F, parent, pOpts);
  const clipped = (path: Path2D, fn: () => void) => {
    c.save();
    c.clip(path);
    fn();
    c.restore();
  };
  // the legs from below mid-thigh down, as capsules round the bones (higher up they would bring the
  // rider's coat hem over the parent's chest)
  const legs = new Path2D();
  const r = B.legR * 1.35;
  for (const l of [a.skel.ll, a.skel.rl]) {
    const p0 = {x: lerp(l.a.x, l.b.x, 0.55), y: lerp(l.a.y, l.b.y, 0.55)};
    for (const [p, q] of [[p0, l.b], [l.b, l.c], [l.c, l.e]] as const) {
      const ang = Math.atan2(q.y - p.y, q.x - p.x);
      legs.moveTo(p.x + Math.cos(ang + Math.PI / 2) * r, p.y + Math.sin(ang + Math.PI / 2) * r);
      legs.arc(p.x, p.y, r, ang + Math.PI / 2, ang - Math.PI / 2);
      legs.arc(q.x, q.y, r, ang - Math.PI / 2, ang + Math.PI / 2);
      legs.closePath();
    }
  }
  // ...but never over the parent's head and neck (one stadium from the head's centre to the neck's
  // base, cut out of the frame with even-odd)
  const hx = d.head[0];
  const hy = d.head[1];
  const nx = d.skel.neck.x;
  const ny = d.skel.neck.y;
  const ang = Math.atan2(ny - hy, nx - hx);
  const R = d.R * 1.08;
  const keep = new Path2D();
  keep.rect(-1e5, -1e5, 2e5, 2e5);
  keep.moveTo(hx + Math.cos(ang + Math.PI / 2) * R, hy + Math.sin(ang + Math.PI / 2) * R);
  keep.arc(hx, hy, R, ang + Math.PI / 2, ang - Math.PI / 2);
  keep.arc(nx, ny, R * 0.7, ang - Math.PI / 2, ang + Math.PI / 2);
  keep.closePath();
  c.save();
  c.clip(keep, 'evenodd');
  clipped(legs, () => person(F, rider, rOpts));
  c.restore();
  const hands = new Path2D();
  for (const h of d.hands) {
    hands.moveTo(h[0] + d.R * 0.42, h[1]);
    hands.arc(h[0], h[1], d.R * 0.42, 0, TAU);
  }
  clipped(hands, () => person(F, parent, pOpts));
  return {parent: d, rider: a};
}

// ---- the man's hat ------------------------------------------------------------------------------------
/** The child's straw hat on the grown man's head: perched (too small for him), tipped back a little,
 *  the cowlick poking out from under its brim (the figure keeps the cowlick when drawn hatless). */
export function smallHatOn(F: Frame, a: Anchors, w = 1, from?: Pt, self = 0): void {
  const R = a.R * 0.78;
  const on: Pt = [a.hat[0] + Math.sin(a.headRot) * a.R * 0.2, a.hat[1] - a.R * 0.22];
  const p: Pt = from ? [lerp(from[0], on[0], w), lerp(from[1], on[1], w)] : on;
  strawHatFree(F, p[0], p[1], R, a.headRot * w - 0.08 * w, lerp(0.9, 0.12, w), self);
}

/** The hat held in a hand at p: brim toward the camera, swinging a little with the arm. */
export function hatInHand(F: Frame, a: Anchors, hand: 0 | 1, t: number, look = 0): void {
  const [hx, hy] = a.hands[hand];
  const R = a.R * 0.78;
  const sw = Math.sin(t * 2.1) * 0.06;
  strawHatFree(F, hx + R * 0.1, hy + R * 0.55 * (1 - look), R, 0.35 * (1 - look) + sw + (hand ? 0.1 : -0.1),
    lerp(1.25, 0.7, look));
}

/** The cowlick poking out from under the perched hat: a tuft of hair at the back of the crown,
 *  curling up past the brim (drawn after the hat). */
export function cowlickTuft(F: Frame, a: Anchors, col: RGB = hex('#2B2530')): void {
  const c = F.ctx;
  const R = a.R;
  const s = Math.sin(a.yaw) >= 0 ? -1 : 1; // the back of the head, away from where he faces
  const bx = a.hat[0] + s * R * 0.5 + Math.sin(a.headRot) * R * 0.3;
  const by = a.hat[1] - R * 0.02;
  const sway = Math.sin(F.t * 2.3) * R * 0.05;
  c.save();
  c.beginPath();
  c.moveTo(bx - R * 0.07, by);
  c.quadraticCurveTo(bx + s * R * 0.18, by - R * 0.32, bx + s * R * 0.05 + sway, by - R * 0.5);
  c.quadraticCurveTo(bx + s * R * 0.28 + sway, by - R * 0.36, bx + R * 0.09, by + R * 0.02);
  c.closePath();
  c.fillStyle = css(F.tone(col, F.p, 0.8));
  c.fill();
  c.strokeStyle = css(F.ink(F.tone(col, F.p, 0.8), 0.5));
  c.lineWidth = Math.max(1 / F.px(), R * 0.035);
  c.lineJoin = 'round';
  c.stroke();
  c.restore();
}

// ---- the opening field at dawn -------------------------------------------------------------------------
export interface FieldHooks {
  /** Drawn after the paddies and the far mist, before the near trees: the far ridge's people. Gets
   *  the chimney tops of Grandma's village (layer 0.3 units). */
  far?: (chimneys: ReadonlyArray<[number, number]>) => void;
  /** The near ridge's top (layer 1.35 units), for feet on it; called inside that layer. */
  near?: (top: (x: number) => number) => void;
  /** Mist over the field (0..1, default 0.85: dawn). */
  mist?: number;
  /** Smoke from Grandma's chimney (0..1). */
  smoke?: number;
  /** Birds crossing (0..1). */
  birds?: number;
  /** Draw the near ridge (default true). */
  ridge?: boolean;
  /** Clouds' presence (0..1, default 1). */
  cloud?: number;
  /** Near rows' strength and the share of flooded plots (the field kit's own defaults otherwise). */
  rows?: number;
  flood?: number;
}

/** The opening composition: misty paddies under a dawn sky, far mountains, a village with bamboo
 *  and a camphor to the right, the ridge path running into the field toward the sun (ground X
 *  1180), a willow framing the left, the near ridge with grass and flowers. Call after world().
 *  The clouds sit high (bases above layer y -1000), so they show only when the camera looks up:
 *  the opening tilt leaves them above the title's band by 3.08, and the ending's tilt meets them
 *  again after the caption has gone. */
export function openingField(F: Frame, o: FieldHooks = {}): void {
  const cl = o.cloud ?? 1;
  sky(F);
  if (cl > 0) {
    clouds(F, {p: 0.03, kind: 'cirrus', n: 3, y0: -1650, y1: -1250, seed: 4, alpha: 0.6 * cl});
    clouds(F, {p: 0.045, kind: 'cumulus', n: 3, y0: -1330, y1: -1030, size: 1.1, tower: 0.2, seed: 7, alpha: cl});
    clouds(F, {p: 0.07, kind: 'stratus', n: 4, y0: 420, y1: 470, seed: 3, alpha: 0.75 * cl});
  }
  if ((o.birds ?? 0) > 0) {
    F.layer(0.04, () => birds(F, {from: [-200, -1020], to: [2100, -1160], t0: -1, dur: 9, n: 5, size: 13,
      spread: 110}));
  }
  range(F, 0.08, {height: 250, seed: 1, mist: 0.75});
  range(F, 0.13, {height: 120, seed: 2, rough: 0.5, scale: 0.6, mist: 0.75});
  range(F, 0.2, {height: 60, seed: 3, rough: 0.3, scale: 0.45, mist: 0.6, lit: 0.6});
  const ch = village(F, 0.3, {seed: 2, x0: 1350, x1: 2150, trees: 0.7});
  village(F, 0.3, {seed: 5, x0: -500, x1: 250, trees: 0.8, density: 0.5});
  const sm = o.smoke ?? 0.6;
  if (sm > 0) {
    F.layer(0.3, () => ch.slice(0, 2).forEach(([x, y], i) => smoke(F, x, y, {h: 120, w: 5, alpha: 0.35 * sm, seed: i})));
  }
  const ms = o.mist ?? 0.85;
  paddiesT(F, {p0: 0.3, p1: 1.7, flood: o.flood ?? 0.3, ditch: 2300, mist: ms, path: {X: 1180, w: 70, bend: 120},
    rows: o.rows});
  grove(F, 0.3, {p1: 0.36, kinds: ['broadleaf', 'camphor'], h: [150, 260], density: 0.8, seed: 4, x0: -2600, x1: -300});
  grove(F, 0.3, {p1: 0.34, kinds: ['broadleaf', 'poplar'], h: [140, 240], density: 0.6, seed: 8, x0: 2700, x1: 4200});
  mist(F, 0.34, {h: 60, alpha: 0.55 * ms, seed: 1});
  o.far?.(ch);
  const y48 = groundY(F, 0.48);
  F.layer(0.48, () => {
    bamboo(F, 1560, y48, {h: 300, n: 18, seed: 3});
    tree(F, 1700, y48 + 4, {kind: 'camphor', h: 330, seed: 9});
    bamboo(F, 1860, y48 + 6, {h: 250, n: 12, seed: 5});
  });
  mist(F, 0.5, {h: 50, alpha: 0.35 * ms, seed: 3, x0: -400, x1: 1000});
  F.layer(0.7, () => tree(F, 230, groundY(F, 0.7), {kind: 'willow', h: 360, seed: 2}));
  if (o.ridge === false) return;
  F.layer(1.35, () => {
    const top = fieldRidge(F, -900, 3200, groundY(F, 1.35) - 207, {h: 90, path: 0.7, seed: 4, lit: 1});
    clover(F, -900, 3200, (x) => top(x) + 14, {h: 18, density: 0.5});
    o.near?.(top);
    grass(F, -900, 3200, top, {h: 58, density: 1.2, flowers: 0.5, seed: 2});
    wildflowers(F, -900, 3200, (x) => top(x) + 6, {h: 44, density: 0.3, seed: 9});
  });
}

/** The screen point of a ground position X at depth p in the opening field (hor 500, g 420). */
export const FIELD_PATH_X = 1180;

// ---- small things ----------------------------------------------------------------------------------------
/** A sweat drop or a tear: a small bright drop at p falling a little (manga, sparingly). */
export function drop(F: Frame, p: Pt, R: number, a: number, col: RGB = hex('#CFE6FF')): void {
  if (a <= 0.01) return;
  const c = F.ctx;
  c.save();
  c.globalAlpha = clamp(a);
  c.beginPath();
  c.moveTo(p[0], p[1] - R * 1.6);
  c.quadraticCurveTo(p[0] + R, p[1] - R * 0.2, p[0], p[1] + R * 0.6);
  c.quadraticCurveTo(p[0] - R, p[1] - R * 0.2, p[0], p[1] - R * 1.6);
  c.fillStyle = css(F.tone(col, F.p, 1));
  c.fill();
  c.strokeStyle = css(F.ink(col, 0.5));
  c.lineWidth = R * 0.18;
  c.stroke();
  c.restore();
}

/** The wind's lean at x (for clothes): the shared wind of the frame. */
export const windAt = (F: Frame, x: number): number => wind(F, x);

/** One chimney's smoke as a single thin column, drawn in the current layer from the chimney's top
 *  (x, y): it rises straight, bends over with the wind as it climbs (lean: its drift per unit of
 *  height at the top, on top of the frame's wind), widens and thins; slow waves travel up it. The
 *  soft edge is three passes of falling alpha (no blur filter); the side toward the sun is lighter. */
export function chimneySmoke(F: Frame, x: number, y: number, o: {h: number; w0?: number; w1?: number;
  lean?: number; alpha?: number; seed?: number}): void {
  const c = F.ctx;
  const t = F.t;
  const H = o.h;
  const sd = o.seed ?? 0;
  const lean = (o.lean ?? 0.15) + 0.4 * wind(F, x);
  const w0 = o.w0 ?? 3;
  const w1 = o.w1 ?? 30;
  const a = o.alpha ?? 0.7;
  const n = 56;
  const mid: Pt[] = [];
  const half: number[] = [];
  for (let i = 0; i <= n; i++) {
    const s = i / n;
    const ph = s * 7.5 - t * 0.9 + sd;
    const wig = (Math.sin(ph) * 0.6 + Math.sin(ph * 1.9 + 1.3) * 0.3) * (3 + 24 * s) * s;
    mid.push([x + lean * H * Math.pow(s, 1.8) + wig, y - H * s]);
    half.push(((w0 + (w1 - w0) * Math.pow(s, 1.6)) / 2) * (1 + 0.22 * s * Math.sin(s * 23 - t * 1.6 + sd)));
  }
  const L = F.light;
  const col = mix(mix(hex('#A89D90'), L.shade, 0.15), L.fog, 0.3);
  const lit = mix(col, L.key, 0.5);
  const sun = L.sunX >= 0.5 ? 1 : -1;
  const pass = (k: number, dx: number, cc: RGB, aa: number) => {
    c.beginPath();
    mid.forEach(([mx, my], i) => (i ? c.lineTo(mx - half[i] * k + dx * half[i], my) : c.moveTo(mx - half[i] * k, my)));
    for (let i = n; i >= 0; i--) c.lineTo(mid[i][0] + half[i] * k + dx * half[i], mid[i][1]);
    c.closePath();
    const g = c.createLinearGradient(0, y, 0, y - H);
    // denser low, thinning as it spreads, gone at the top
    g.addColorStop(0, css(cc, aa));
    g.addColorStop(0.1, css(cc, aa));
    g.addColorStop(0.4, css(cc, aa * 0.62));
    g.addColorStop(0.75, css(cc, aa * 0.22));
    g.addColorStop(1, css(cc, 0));
    c.fillStyle = g;
    c.fill();
  };
  pass(2.6, 0, col, a * 0.1);
  pass(1.7, 0, col, a * 0.22);
  pass(1, 0, col, a * 0.6);
  pass(0.55, sun * 0.4, lit, a * 0.4);
}

export {TAU, rnd};
