/**
 * The animals: 大黄, the family's yellow village dog (pointed ears, a curled tail, a cream muzzle and
 * chest, two eyebrow dots), and a cat on a windowsill. Same pen as the people.
 *
 *   dog(F, {x, y, h: 120, facing: 1, act: 'run', t: F.t, dist: d})   // anchors {head, nose, back}
 *   cat(F, {x, y, h: 60, facing: -1, t: F.t, act: 'sit'})
 *
 * The dog is built on a little skeleton in its own 100-unit box (y up is negative, the ground at 0,
 * facing +x): a spine from the hips to the withers, four legs of three segments (the hind leg bends
 * forward at the knee and back at the hock, the foreleg back at the elbow and forward at the wrist),
 * a neck and head, a tail. Gaits are driven by distance like the people's (dist, or speed * t): a
 * walk (four beats), a springy trot (diagonal pairs, a little float) and a gallop (a gathered and an
 * extended phase, a flight). The tail and ears follow the body's bounce with a lag; they are
 * functions of time, not state.
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, hex, lerp, mix} from '../core';
import {blink} from './face';
import {Pen, Tones, ell, limbOutline, loop} from './paint';

export type DogAct = 'stand' | 'walk' | 'run' | 'sit' | 'lie' | 'bark' | 'trot';

export interface DogOpts {
  x: number;
  y: number;
  h?: number;
  facing?: number;
  act?: DogAct;
  t?: number;
  speed?: number;
  /** Distance travelled (overrides speed * t; pass the integral when speed varies). */
  dist?: number;
  wag?: number; // 0..1 how happily
  look?: number; // head up (+) / down (-), radians
  col?: RGB;
  selfLight?: number;
  front?: boolean;
}

export const DOG_YELLOW = hex('#E0A853');
const CREAM = hex('#F8E6C4');
const NOSE = hex('#2E2426');

export interface DogAnchors {head: Pt; nose: Pt; back: Pt; paws?: Pt[]}

interface Leg {hip: Pt; a1: number; a2: number; a3: number; l1: number; l2: number; l3: number; lift: number}

/** Joint angles (from straight down, + toward the front) of a leg reaching for a foot at (fx, fy). */
function legTo(hip: Pt, foot: Pt, l1: number, l2: number, l3: number, hind: boolean): [Pt, Pt, Pt] {
  // the lowest segment (pastern / paw) stays near vertical; solve the upper two by two-bone IK
  const pasternA = hind ? -0.25 : 0.15;
  const ax = foot[0] - Math.sin(pasternA) * l3;
  const ay = foot[1] - Math.cos(pasternA) * l3;
  const dx = ax - hip[0];
  const dy = ay - hip[1];
  let d = Math.hypot(dx, dy);
  d = clamp(d, Math.abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3);
  const base = Math.atan2(dx, dy);
  const cosA = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1);
  const off = Math.acos(cosA) * (hind ? 1 : -1);
  const a = base + off;
  const knee: Pt = [hip[0] + Math.sin(a) * l1, hip[1] + Math.cos(a) * l1];
  const ankle: Pt = [knee[0] + (ax - knee[0]), knee[1] + (ay - knee[1])];
  return [knee, ankle, foot];
}
void (null as unknown as Leg);

/** 大黄. */
export function dog(F: Frame, o: DogOpts): DogAnchors {
  const h = o.h ?? 110;
  const t = o.t ?? F.t;
  const s = o.facing && o.facing < 0 ? -1 : 1;
  const act = o.act ?? 'stand';
  const u = h / 100;
  const P = new Pen(F, h * 0.9, {selfLight: o.selfLight});
  P.lw = Math.max(u * 1.5, P.px1 * 1.1);
  const furB = o.col ?? DOG_YELLOW;
  const fur = P.tones(furB);
  const furFar = P.tones(furB, 0.72);
  const cream = P.tones(CREAM);
  const c = F.ctx;
  const gait = act === 'run' ? 'gallop' : act === 'trot' ? 'trot' : act === 'walk' ? 'walk' : 'none';
  const moving = gait !== 'none';
  const v = o.speed ?? (gait === 'gallop' ? 520 * u : gait === 'trot' ? 300 * u : moving ? 170 * u : 0);
  const dist = o.dist ?? v * t;
  const stride = gait === 'gallop' ? 120 * u : gait === 'trot' ? 78 * u : 56 * u;
  const cyc = moving ? dist / stride : t * 0.2;
  const ph = (cyc - Math.floor(cyc)) * TAU;
  const sit = act === 'sit' ? 1 : 0;
  const lie = act === 'lie' ? 1 : 0;
  const bark = act === 'bark' ? Math.pow(Math.max(0, Math.sin(t * 8)), 0.6) : 0;
  const br = Math.sin(t * (gait === 'gallop' ? 9 : 2.4));

  // ---- the body's bounce and the spine ----
  let bob = br * 0.5 * u;
  let pitch = 0; // spine tilt (+ nose up)
  let flex = 0; // gallop: + gathered (spine arched), - extended
  if (gait === 'walk') bob = -Math.abs(Math.sin(ph * 2)) * 2 * u;
  if (gait === 'trot') bob = -Math.sin(ph * 2) * 4 * u - 2 * u;
  if (gait === 'gallop') {
    flex = Math.sin(ph);
    bob = -6 * u - Math.cos(ph) * 7 * u;
    pitch = -0.12 * Math.cos(ph);
  }
  if (bark) bob += -bark * 2 * u;
  if (act === 'lie') bob = br * 0.9 * u; // a slow breath lifts the back
  // withers (shoulder top) and hip (croup) points; sit tips the spine up, lie lowers it
  const spine = 56 * u * (1 + 0.1 * flex);
  let hipP: Pt = [-spine / 2, -50 * u + bob];
  let shP: Pt = [spine / 2, -53 * u + bob];
  if (sit) {
    hipP = [-14 * u, -24 * u];
    shP = [16 * u, -66 * u];
  }
  if (lie) {
    // flat on the ground: the chest and belly down, the back low (a sphinx)
    hipP = [-25 * u, -15.5 * u + bob * 0.4];
    shP = [21 * u, -19.5 * u + bob * 0.4];
  }
  const rot = (p: Pt, cx: number, cy: number, a: number): Pt => [cx + (p[0] - cx) * Math.cos(a) - (p[1] - cy) * Math.sin(a),
    cy + (p[0] - cx) * Math.sin(a) + (p[1] - cy) * Math.cos(a)];
  if (pitch) {
    hipP = rot(hipP, 0, -58 * u, -pitch);
    shP = rot(shP, 0, -58 * u, -pitch);
  }

  // ---- feet: planted by distance (no skating) ----
  // A planted paw sweeps back relative to the body by exactly the distance the body covers while it is
  // down (duty * stride), so in the world it holds still; the swing brings it forward by the same
  // amount plus nothing (the cycle closes). base: the paw's neutral spot under the body.
  const footX = (base: number, phase: number, liftH: number, duty: number): Pt => {
    if (!moving) return [base, 0];
    const q = ((cyc + phase) % 1 + 1) % 1;
    const sx = duty * stride;
    if (q < duty) {
      const k = q / duty;
      return [base + sx * (0.5 - k), 0];
    }
    const k = (q - duty) / (1 - duty);
    const e = k * k * (3 - 2 * k);
    return [base + sx * (-0.5 + e), -liftH * Math.sin(Math.PI * k)];
  };
  const duty = gait === 'gallop' ? 0.32 : gait === 'trot' ? 0.42 : 0.62;
  const lift = gait === 'gallop' ? 16 * u : gait === 'trot' ? 10 * u : 6 * u;
  // phases: walk lateral sequence; trot diagonals; gallop: hind pair then fore pair
  const PH = gait === 'trot' ? [0, 0.5, 0.5, 0] : gait === 'gallop' ? [0, 0.08, 0.45, 0.55] : [0, 0.5, 0.25, 0.75];
  // [far hind, near hind, far fore, near fore]
  // paw spots under the rest spine (not the stretching, pitching one) so planted paws hold still
  const hipBase = -28 * u + 4 * u;
  const shBase = 28 * u + 2 * u;
  const feet: Pt[] = [
    footX(hipBase - 2 * u, PH[0], lift, duty), footX(hipBase + 2 * u, PH[1], lift, duty),
    footX(shBase - 2 * u, PH[2], lift, duty), footX(shBase + 2 * u, PH[3], lift, duty),
  ];
  if (sit) {
    feet[0] = [-6 * u, 0];
    feet[1] = [-2 * u, 0];
    feet[2] = [18 * u, 0];
    feet[3] = [24 * u, 0];
  }
  if (lie) {
    // the hind paws tucked under the haunch, the fore paws forward side by side
    feet[0] = [-13 * u, -2 * u];
    feet[1] = [-10 * u, -1.4 * u];
    feet[2] = [49 * u, -2.6 * u];
    feet[3] = [53 * u, -1.6 * u];
  }

  c.save();
  c.translate(o.x, o.y);
  c.scale(s, 1);
  const legW = 9.5 * u;
  const drawLeg = (hip: Pt, foot: Pt, hind: boolean, T: Tones) => {
    if (lie && hind) {
      // folded: the big round haunch (thigh to the knee, forward) and the foot along the ground from
      // the heel under the croup to the paw (the shin is hidden under the haunch)
      const knee: Pt = [hip[0] + 16 * u, -7.5 * u];
      const heel: Pt = [hip[0] - 4 * u, -3.6 * u];
      P.shape((cc, dx, dy) => limbOutline(cc, [heel, foot], 4.6 * u, 4.2 * u, dx, dy, 0), T, 4 * u, 0.9);
      P.shape((cc, dx, dy) => limbOutline(cc, [hip, knee], legW * 1.08, legW * 0.72, dx, dy, 0.2), T, legW, 0.9);
      P.shape((cc, dx, dy) => ell(cc, foot[0] + 3 * u + dx, foot[1] - 1.4 * u + dy, 5 * u, 3 * u), cream, 4 * u, 0.8, 0.5);
      return;
    }
    let J: [Pt, Pt, Pt];
    if (sit && hind) J = [[hip[0] + 16 * u, hip[1] + 10 * u], [hip[0] + 4 * u, -4 * u], foot];
    else if (lie) J = [[hip[0] + 3 * u, -5 * u], [foot[0] - 10 * u, -3.4 * u], foot];
    else J = legTo(hip, foot, hind ? 19 * u : 18 * u, hind ? 18 * u : 16 * u, hind ? 12 * u : 9 * u, hind);
    // thigh (thick) to the knee, then the shin and the paw (thin)
    P.shape((cc, dx, dy) => limbOutline(cc, [hip, J[0]], legW * (hind ? 1.25 : 0.95), legW * 0.6, dx, dy, 0.15), T,
      legW, 0.9);
    P.shape((cc, dx, dy) => limbOutline(cc, [J[0], J[1], J[2]], legW * 0.55, legW * 0.42, dx, dy, 0.05), T, legW * 0.6,
      0.9);
    P.shape((cc, dx, dy) => ell(cc, J[2][0] + 3.2 * u + dx, J[2][1] - 1.6 * u + dy, 5.4 * u, 3.2 * u), cream, 4 * u, 0.8,
      0.5);
  };

  // ---- the tail: curled up over the back, wagging (follows the bounce with a lag) ----
  const wagA = (o.wag ?? (moving ? 0.6 : 0.4)) * Math.sin(t * (gait === 'gallop' ? 15 : 11));
  const lagBob = gait === 'gallop' ? Math.cos(ph - 1.1) : Math.sin(ph * 2 - 1.0) * (moving ? 1 : 0);
  const tail = () => {
    if (lie) {
      // curled round on the grass from the croup past the hind paws, the tip flicking with the wag
      const b: Pt = [hipP[0] - 7 * u, hipP[1] + 3 * u];
      const flick = wagA * 2.5 * u;
      const pts: Pt[] = [b, [b[0] - 9 * u, b[1] + 6 * u], [b[0] - 10 * u, -4 * u], [b[0] - 3 * u, -2.6 * u],
        [b[0] + 7 * u, -2.8 * u - flick * 0.3], [b[0] + 15 * u, -4 * u - flick]];
      P.stroke(pts, 11 * u + 2 * P.lw, fur.inkS, 0.12, 0.5, 0.35);
      P.stroke(pts, 11 * u, fur.litS, 0.12, 0.5, 0.3);
      P.stroke(pts.slice(3), 6 * u, cream.litS, 0.2, 0.55, 0.3);
      return;
    }
    const base: Pt = [hipP[0] - 6 * u, hipP[1] - 6 * u];
    const pts: Pt[] = [];
    const curl = lie ? 0.35 : gait === 'gallop' ? 0.55 : 1;
    const R0 = 15 * u;
    // the centre of the curl sits above the croup; the tail climbs back and up, then rolls forward
    for (let i = 0; i <= 12; i++) {
      const k = i / 12;
      const a = Math.PI * (1.05 - 1.25 * k * curl) + wagA * 0.3 * k + lagBob * 0.22 * k;
      const r = R0 * (1 - 0.45 * k);
      pts.push([base[0] + 4 * u + Math.cos(a) * r * 1.1, base[1] - R0 * 0.9 + Math.sin(a) * r * -1.0 - k * 4 * u]);
    }
    pts.unshift(base);
    P.stroke(pts, 13 * u + 2 * P.lw, fur.inkS, 0.12, 0.45, 0.35);
    P.stroke(pts, 13 * u, fur.litS, 0.12, 0.45, 0.3);
    P.stroke(pts.slice(8), 7 * u, cream.litS, 0.2, 0.55, 0.3);
  };
  if (!lie) tail();
  drawLeg([hipP[0] + 2 * u, hipP[1] + 6 * u], feet[0], true, furFar);
  drawLeg([shP[0] - 2 * u, shP[1] + 12 * u], feet[2], false, furFar);

  // ---- the body: a bean from the croup to the chest, a tucked belly ----
  const mid: Pt = [(hipP[0] + shP[0]) / 2, (hipP[1] + shP[1]) / 2];
  const nx = -(shP[1] - hipP[1]);
  const ny = shP[0] - hipP[0];
  const nl = Math.hypot(nx, ny) || 1;
  const up: Pt = [nx / nl, ny / nl]; // perpendicular, pointing up (negative y) for a level body
  const upS = up[1] > 0 ? -1 : 1;
  const U = (p: Pt, k: number): Pt => [p[0] + up[0] * upS * k, p[1] + up[1] * upS * k];
  const body: Pt[] = [
    U(hipP, 10 * u), U([lerp(hipP[0], mid[0], 0.5), lerp(hipP[1], mid[1], 0.5)], 11 * u - flex * 2 * u),
    U(mid, 9.5 * u + flex * 3 * u), U(shP, 12 * u), [shP[0] + 13 * u, shP[1] + 4 * u], [shP[0] + 10 * u, shP[1] + 20 * u],
    U([lerp(mid[0], shP[0], 0.4), lerp(mid[1], shP[1], 0.4)], -16 * u), U(mid, -11 * u), U(hipP, -12 * u),
    [hipP[0] - 11 * u, hipP[1] + 2 * u],
  ];
  P.shape((cc, dx, dy) => loop(cc, body, dx, dy), fur, 24 * u);
  // cream chest and belly
  c.save();
  c.beginPath();
  loop(c, body);
  c.clip();
  c.beginPath();
  ell(c, shP[0] + 9 * u, shP[1] + 14 * u, 11 * u, 12 * u, -0.5);
  ell(c, mid[0], mid[1] + 15 * u, 18 * u, 6 * u);
  c.fillStyle = cream.litS;
  c.fill();
  c.restore();
  drawLeg([hipP[0] + 2 * u, hipP[1] + 6 * u], feet[1], true, fur);
  drawLeg([shP[0] - 2 * u, shP[1] + 12 * u], feet[3], false, fur);
  if (lie) tail();

  // ---- head ----
  const look = (o.look ?? 0) + (act === 'bark' ? -0.12 : 0) + sit * -0.15 + lie * 0.1;
  const neckBase: Pt = [shP[0] + 6 * u, shP[1] - 2 * u];
  // lying, a lowered look puts the chin down on the fore paws; otherwise the head is up, alert
  const chin = lie * clamp(-(o.look ?? 0) / 0.08);
  const hx = lerp(neckBase[0] + 12 * u + (gait === 'gallop' ? 6 * u : 0), 31 * u, chin);
  const hy = lerp(neckBase[1] - 16 * u + (gait === 'gallop' ? 8 * u : 0) + lie * 2 * u + bob * 0.25 - bark * 3 * u,
    -13.5 * u + bob * 0.2, chin);
  // neck
  P.shape((cc, dx, dy) => limbOutline(cc, [neckBase, [hx - 4 * u, hy + 4 * u]], 11 * u, 9 * u, dx, dy, 0), fur, 10 * u);
  c.save();
  c.translate(hx, hy);
  c.rotate(-look + (gait === 'gallop' ? 0.15 : 0));
  const earLag = (moving ? Math.sin(ph * 2 - 1.4) * 0.12 : 0) + Math.sin(t * 0.9) * 0.03;
  const ear = (near: boolean, T: Tones) => {
    const ox = near ? -7 * u : -1 * u;
    const tip: Pt = [ox - 3 * u - earLag * 14 * u - (gait === 'gallop' ? 6 * u : 0), -30 * u + Math.abs(earLag) * 6 * u];
    P.shape((cc, dx, dy) => {
      cc.moveTo(ox - 8 * u + dx, -8 * u + dy);
      cc.quadraticCurveTo(ox - 9 * u + dx, -20 * u + dy, tip[0] + dx, tip[1] + dy);
      cc.quadraticCurveTo(ox + 4 * u + dx, -20 * u + dy, ox + 6 * u + dx, -10 * u + dy);
      cc.closePath();
    }, T, 8 * u, 0.9);
    if (near) {
      c.fillStyle = css(mix(T.lit, hex('#F2B8A8'), 0.45));
      c.beginPath();
      c.moveTo(ox - 5 * u, -11 * u);
      c.quadraticCurveTo(ox - 5 * u, -19 * u, tip[0] + 2 * u, tip[1] + 5 * u);
      c.quadraticCurveTo(ox + 1 * u, -18 * u, ox + 2 * u, -12 * u);
      c.closePath();
      c.fill();
    }
  };
  ear(false, furFar);
  // skull and the light muzzle
  P.shape((cc, dx, dy) => ell(cc, dx, dy, 16 * u, 14.5 * u), fur, 15 * u);
  const jaw = bark * 0.4;
  P.shape((cc, dx, dy) => {
    cc.moveTo(2 * u + dx, -5 * u + dy);
    cc.quadraticCurveTo(22 * u + dx, -7 * u + dy, 25 * u + dx, 1 * u + dy);
    cc.quadraticCurveTo(25 * u + dx, (8 + jaw * 10) * u + dy, 10 * u + dx, (11 + jaw * 6) * u + dy);
    cc.quadraticCurveTo(0 + dx, 10 * u + dy, 2 * u + dx, -5 * u + dy);
    cc.closePath();
  }, cream, 10 * u, 0.85);
  if (bark > 0.05) {
    c.fillStyle = css(mix(hex('#8A3438'), P.L.line, 0.2));
    c.beginPath();
    c.moveTo(11 * u, 5 * u);
    c.quadraticCurveTo(20 * u, 4 * u, 24 * u, 4 * u);
    c.quadraticCurveTo(20 * u, (6 + jaw * 12) * u, 12 * u, (6 + jaw * 8) * u);
    c.closePath();
    c.fill();
  } else {
    // a happy closed mouth line
    P.stroke([[24 * u, 3 * u], [19 * u, 6 * u], [14 * u, 5 * u]], 1.4 * u, cream.inkS, 0.3, 0.3, 0.4);
  }
  c.fillStyle = css(mix(NOSE, P.L.line, 0.2));
  c.beginPath();
  ell(c, 24.5 * u, -3 * u, 3.8 * u, 3 * u);
  c.fill();
  c.fillStyle = 'rgba(255,255,255,0.7)';
  c.beginPath();
  ell(c, 23.6 * u, -4.2 * u, 1.1 * u, 0.8 * u);
  c.fill();
  // eye and eyebrow dot: closed in blinks and in the gallop's joy
  const shut = Math.max(blink(t, 31), gait === 'gallop' ? 1 : 0);
  const ex = 6 * u;
  const ey = -4 * u;
  if (shut < 0.6) {
    c.fillStyle = css(mix(NOSE, P.L.line, 0.15));
    c.beginPath();
    ell(c, ex, ey, 3.1 * u, 3.9 * u * (1 - shut * 0.8));
    c.fill();
    c.fillStyle = 'rgba(255,255,255,0.95)';
    c.beginPath();
    ell(c, ex + 0.9 * u, ey - 1.5 * u, 1.15 * u, 1.25 * u);
    c.fill();
  } else {
    P.stroke([[ex - 3 * u, ey + 0.5 * u], [ex, ey - 2 * u], [ex + 3 * u, ey + 0.5 * u]], 1.7 * u, css(NOSE), 0.3, 0.3,
      0.4);
  }
  c.fillStyle = css(mix(furB, hex('#7A4A22'), 0.55));
  c.beginPath();
  ell(c, ex + 1 * u, ey - 7.5 * u - bark * 1.5 * u, 2.2 * u, 1.5 * u, -0.2);
  c.fill();
  ear(true, fur);
  c.restore();
  c.restore();
  const Wp = (lx: number, ly: number): Pt => [o.x + s * lx, o.y + ly];
  return {head: Wp(hx, hy), nose: Wp(hx + 25 * u, hy), back: Wp(mid[0], mid[1] - 11 * u),
    paws: feet.map(([fx, fy]) => Wp(fx, fy))};
}

// ---------------------------------------------------------------------------------------------
// the cat
// ---------------------------------------------------------------------------------------------
export interface CatOpts {
  x: number;
  y: number; // the sill
  h?: number; // sitting height
  facing?: number;
  t?: number;
  act?: 'sit' | 'loaf' | 'lie';
  col?: RGB;
  look?: number; // head turned toward the viewer 0..1
}

/** A cat on a windowsill: sitting upright (tail curled round the paws, or hanging over the edge),
 *  loafing (paws tucked), or lying stretched out; the tail tip flicks, the ears twitch. */
export function cat(F: Frame, o: CatOpts): void {
  const h = o.h ?? 60;
  const t = o.t ?? F.t;
  const u = h / 100;
  const s = o.facing && o.facing < 0 ? -1 : 1;
  const P = new Pen(F, h, {});
  P.lw = Math.max(u * 1.7, P.px1);
  const base = o.col ?? hex('#9A929C');
  const fur = P.tones(base);
  const pale = P.tones(mix(base, [1, 1, 1], 0.62));
  const c = F.ctx;
  const act = o.act ?? 'sit';
  const br = Math.sin(t * 1.8);
  const look = clamp(o.look ?? 0);
  c.save();
  c.translate(o.x, o.y);
  c.scale(s, 1);
  const flick = Math.sin(t * 1.3) * 0.5 + Math.sin(t * 3.7) * 0.18;
  let hx: number;
  let hy: number;
  if (act === 'sit') {
    // the tail curls round the front of the paws, its tip lifting and flicking
    const tail: Pt[] = [];
    for (let i = 0; i <= 10; i++) {
      const k = i / 10;
      tail.push([-30 * u + 52 * u * k, -2 * u - Math.sin(Math.PI * k) * 3 * u - (k > 0.8 ? (k - 0.8) * 40 * u * (1 + 0.3 * flick) : 0)]);
    }
    // haunch and the upright chest: a pear
    const body: Pt[] = [[-30 * u, 0], [-34 * u, -22 * u], [-24 * u, -44 * u + br * 0.6 * u], [-8 * u, -66 * u + br * u],
      [8 * u, -64 * u + br * u], [14 * u, -44 * u], [14 * u, -14 * u], [18 * u, 0]];
    P.shape((cc, dx, dy) => loop(cc, body, dx, dy), fur, 30 * u);
    const tailDraw = () => {
      P.stroke(tail, 9 * u + 2 * P.lw, fur.inkS, 0.05, 0.25, 0.55);
      P.stroke(tail, 9 * u, fur.litS, 0.05, 0.25, 0.5);
    };
    // the haunch line and the front legs
    P.stroke([[-26 * u, -6 * u], [-22 * u, -26 * u], [-8 * u, -30 * u]], P.lw * 1.2, fur.inkS, 0.2, 0.4, 0.2);
    P.shape((cc, dx, dy) => limbOutline(cc, [[4 * u, -40 * u], [10 * u, -2 * u]], 5 * u, 4.2 * u, dx, dy, 0), fur, 5 * u,
      0.9);
    P.shape((cc, dx, dy) => ell(cc, 12 * u + dx, -2.5 * u + dy, 6 * u, 3 * u), pale, 4 * u, 0.8, 0.5);
    tailDraw();
    c.save();
    c.beginPath();
    loop(c, body);
    c.clip();
    c.fillStyle = pale.litS;
    c.beginPath();
    ell(c, 6 * u, -46 * u, 9 * u, 14 * u, 0.2);
    c.fill();
    c.restore();
    hx = 0;
    hy = -74 * u + br * u;
  } else if (act === 'loaf') {
    const tail: Pt[] = [];
    for (let i = 0; i <= 8; i++) {
      const k = i / 8;
      tail.push([-30 * u + 40 * u * k, -2 * u + Math.sin(k * 3.1) * 3 * u - k * k * 4 * u * (1 + 0.2 * flick)]);
    }
    const body: Pt[] = [[-36 * u, 0], [-38 * u, -20 * u], [-24 * u, -40 * u + br * 0.6 * u], [6 * u, -42 * u + br * 0.6 * u],
      [22 * u, -28 * u], [24 * u, 0]];
    P.shape((cc, dx, dy) => loop(cc, body, dx, dy), fur, 30 * u);
    P.stroke(tail, 8 * u + 2 * P.lw, fur.inkS, 0.05, 0.2, 0.6);
    P.stroke(tail, 8 * u, fur.litS, 0.05, 0.2, 0.55);
    P.shape((cc, dx, dy) => ell(cc, 18 * u + dx, -3 * u + dy, 7 * u, 3.2 * u), pale, 4 * u, 0.8, 0.5);
    hx = 12 * u;
    hy = -46 * u + br * 0.6 * u;
  } else {
    // lying stretched along the sill, the tail long behind
    const tail: Pt[] = [];
    for (let i = 0; i <= 10; i++) {
      const k = i / 10;
      tail.push([-42 * u - 40 * u * k, -6 * u - Math.sin(k * 2.6 + flick * 0.6) * 6 * u * k]);
    }
    P.stroke(tail, 8 * u + 2 * P.lw, fur.inkS, 0.05, 0.25, 0.55);
    P.stroke(tail, 8 * u, fur.litS, 0.05, 0.25, 0.5);
    const body: Pt[] = [[-46 * u, 0], [-48 * u, -14 * u], [-30 * u, -26 * u + br * 0.5 * u], [8 * u, -26 * u + br * 0.5 * u],
      [28 * u, -18 * u], [30 * u, 0]];
    P.shape((cc, dx, dy) => loop(cc, body, dx, dy), fur, 30 * u);
    P.shape((cc, dx, dy) => limbOutline(cc, [[18 * u, -8 * u], [44 * u, -3 * u]], 4.5 * u, 4 * u, dx, dy, 0), fur, 5 * u,
      0.9);
    P.shape((cc, dx, dy) => ell(cc, 46 * u + dx, -3 * u + dy, 5 * u, 3 * u), pale, 4 * u, 0.8, 0.5);
    hx = 28 * u;
    hy = -28 * u + br * 0.5 * u;
  }
  // head: round with two triangular ears that twitch now and then
  const tw = Math.max(0, Math.sin(t * 0.7) - 0.92) * 6;
  const R = 17 * u;
  const ears = (T: Tones) => {
    for (const e of [-1, 1]) {
      const bx = hx + e * R * 0.62 + look * 2 * u;
      const tipx = bx + e * R * 0.3 - (e > 0 ? tw * 2 * u : 0);
      P.shape((cc, dx, dy) => {
        cc.moveTo(bx - R * 0.42 + dx, hy - R * 0.5 + dy);
        cc.lineTo(tipx + dx, hy - R * 1.3 + dy);
        cc.lineTo(bx + R * 0.42 + dx, hy - R * 0.55 + dy);
        cc.closePath();
      }, T, R * 0.4, 0.9);
      c.fillStyle = css(mix(T.lit, hex('#F2B4BC'), 0.5));
      c.beginPath();
      c.moveTo(bx - R * 0.22, hy - R * 0.62);
      c.lineTo(tipx - e * R * 0.04, hy - R * 1.08);
      c.lineTo(bx + R * 0.22, hy - R * 0.64);
      c.closePath();
      c.fill();
    }
  };
  ears(fur);
  P.shape((cc, dx, dy) => ell(cc, hx + dx, hy + dy, R * 1.05, R * 0.9), fur, R);
  c.fillStyle = pale.litS;
  c.beginPath();
  ell(c, hx + look * 2 * u, hy + R * 0.38, R * 0.48, R * 0.34);
  c.fill();
  const shut = blink(t, 77);
  const ey = hy - R * 0.05;
  for (const e of [-1, 1]) {
    const ex = hx + e * R * 0.42 + look * 3 * u;
    if (look < 0.3 || shut > 0.6) {
      P.stroke([[ex - R * 0.2, ey], [ex, ey + R * 0.12], [ex + R * 0.2, ey]], R * 0.09, css(mix(NOSE, P.L.line, 0.2)),
        0.3, 0.3, 0.4);
    } else {
      c.fillStyle = css(mix(hex('#B8C25A'), P.L.key, 0.2));
      c.beginPath();
      ell(c, ex, ey, R * 0.2, R * 0.24 * (1 - shut));
      c.fill();
      c.fillStyle = css(mix(NOSE, P.L.line, 0.2));
      c.beginPath();
      ell(c, ex, ey, R * 0.07, R * 0.2 * (1 - shut));
      c.fill();
      c.fillStyle = 'rgba(255,255,255,0.9)';
      c.beginPath();
      ell(c, ex + R * 0.07, ey - R * 0.1, R * 0.05, R * 0.05);
      c.fill();
    }
  }
  c.fillStyle = css(hex('#E58C98'));
  c.beginPath();
  c.moveTo(hx - R * 0.08 + look * 3 * u, hy + R * 0.22);
  c.lineTo(hx + R * 0.08 + look * 3 * u, hy + R * 0.22);
  c.lineTo(hx + look * 3 * u, hy + R * 0.32);
  c.closePath();
  c.fill();
  const wc = css(mix(pale.lit, P.L.line, 0.35), 0.7);
  for (const e of [-1, 1]) for (const k of [-0.06, 0.06]) {
    P.line([[hx + e * R * 0.3, hy + R * (0.36 + k)], [hx + e * R * 1.15, hy + R * (0.3 + k * 2)]], P.lw * 0.6, wc);
  }
  c.restore();
}
