/**
 * Locomotion as a function of time: walks and runs whose planted foot never slides.
 *
 * The gait is driven by the distance travelled, not by time: each foot is planted at a world
 * position when it strikes and stays there until it lifts; in its swing it travels to the next plant
 * (predicted from the current speed, exact at landing). The leg angles are solved by IK from the hip
 * to the foot, so whatever the speed does the foot holds the ground. Cadence comes from the beat
 * (`onBeat`: walks step on every beat, runs on every half beat, phase-locked to the measured grid)
 * or from speed and leg length. Speed may change over time (keys), walk blends into run by speed.
 *
 *   const m = walkAt(F.t, 2, 160, {x0: 200, h: 380, onBeat: true});   // constant speed
 *   person(F, BOY, {x: m.x, y: 900, h: 380, view: 'side', facing: 1, pose: m.pose, sway: m.sway});
 *   const g = gaitAt(F.t, {t0: 0, x0: 100, h: 380, keys: [[0, 0], [1, 160], [6, 160], [7, 520]]});
 *
 * A pure function of t: the phase is integrated from t0 every call (no state between frames).
 */
import {clamp, lerp, smooth} from '../core';
import {BEAT0, BEAT_S} from '../timeline';
import {Pose, STAND, legIK, pose} from './rig';
import {bodyOf} from './rig';

export interface GaitOpts {
  t0: number; // when the motion starts (the figure is at x0 then)
  x0: number;
  h: number; // the figure's height (world units)
  heads?: number; // proportions (leg length); default 3 (the Boy)
  dir?: number; // +1 toward screen right, -1 left
  /** Speed keyframes [(t, v)] in world units per second, eased; or one constant speed. */
  keys?: ReadonlyArray<readonly [number, number]>;
  speed?: number;
  onBeat?: boolean;
  /** 0 walk .. 1 run; default from speed. */
  run?: number;
  /** Personality: bounce (1 normal), arm swing (1 normal), lean. */
  bounce?: number;
  arms?: number;
  lean?: number;
  /** Hold the hat on (the right arm stays up at the head). */
  holdHat?: boolean;
}

export interface Gait {
  x: number; // the hip's world x (pass to person as x)
  d: number; // distance travelled
  v: number; // speed now
  pose: Pose;
  sway: number; // hair and cloth follow-through
  phase: number; // cycles (two steps per cycle)
  run: number;
  feet: [number, number]; // world x of each foot
  planted: [boolean, boolean];
}

/** Speed at t from keys (eased between keys, held outside). */
export function speedAt(t: number, o: GaitOpts): number {
  if (o.keys && o.keys.length) {
    const k = o.keys;
    if (t <= k[0][0]) return k[0][1];
    for (let i = 1; i < k.length; i++) {
      if (t < k[i][0]) return lerp(k[i - 1][1], k[i][1], smooth((t - k[i - 1][0]) / (k[i][0] - k[i - 1][0])));
    }
    return k[k.length - 1][1];
  }
  return o.speed ?? 0;
}

interface Shape {
  L: number;
  run: number;
  cad: number; // steps per second
  S: number; // step length
  duty: number; // stance share of a cycle per foot
}

function shapeAt(v: number, L: number, o: GaitOpts): Shape {
  const vr = Math.abs(v) / L; // leg lengths per second
  const run = o.run ?? clamp((vr - 2.1) / 0.9);
  let cad: number;
  if (o.onBeat) cad = lerp(1, 2, run) / BEAT_S;
  else cad = lerp(clamp(0.9 + vr * 0.55, 1.2, 2.3), clamp(2.3 + vr * 0.12, 2.5, 3.4), run);
  const S = Math.abs(v) / Math.max(cad, 1e-3);
  return {L, run, cad, S, duty: lerp(0.62, 0.34, run)};
}

/** Where a foot is at cycle position u (0 strike .. duty lift .. 1 next strike). */
interface FootState {d: number; lift: number; pitch: number; planted: boolean}

/** The gait at t. */
export function gaitAt(t: number, o: GaitOpts): Gait {
  const B = bodyOf(o.heads ?? 3, o.h);
  const L = B.L;
  const dir = o.dir ?? 1;
  // integrate distance and phase from t0 (fixed step; the last step partial)
  const dt = 1 / 60;
  let d = 0;
  let c = o.onBeat ? ((o.t0 - BEAT0) / BEAT_S) / 2 : 0;
  // per foot: the last plant (distance) and where its swing started
  const plant = [0 + 0.3 * L * 0, 0];
  const lastU = [0, 0];
  const OFF = [0, 0.5];
  const t1 = Math.max(o.t0, t);
  let tt = o.t0;
  let sh = shapeAt(speedAt(tt, o), L, o);
  // initial plants: feet placed as the phase says at constant speed
  for (let f = 0; f < 2; f++) {
    const u = fr(c + OFF[f]);
    lastU[f] = u;
    plant[f] = u < sh.duty ? (sh.duty / 2 - u) * 2 * sh.S : (sh.duty / 2 + (1 - u)) * 2 * sh.S * 0;
  }
  while (tt < t1 - 1e-9) {
    const h = Math.min(dt, t1 - tt);
    const v = Math.abs(speedAt(tt + h / 2, o));
    sh = shapeAt(v, L, o);
    let cad = sh.cad;
    if (o.onBeat) {
      // lock strikes to beats (walk) or half beats (run): steer the phase toward the grid
      const per = sh.run > 0.5 ? 2 : 1;
      const target = ((tt - BEAT0) / BEAT_S) * per / 2;
      let e = fr(target - c + 0.5) - 0.5;
      e = per === 2 ? fr(2 * e + 0.5) / 2 - 0.25 : e;
      cad += clamp(e * 2.5, -0.4, 0.4) / Math.max(1e-3, 0.5) * 0.5;
    }
    const dc = v < 1e-3 ? 0 : (cad / 2) * h;
    d += v * h;
    c += dc;
    tt += h;
    for (let f = 0; f < 2; f++) {
      const u = fr(c + OFF[f]);
      if (u < lastU[f] - 0.5) plant[f] = d + (sh.duty / 2) * 2 * sh.S; // a strike: plant ahead
      lastU[f] = u;
    }
  }
  const v = Math.abs(speedAt(t1, o));
  sh = shapeAt(v, L, o);
  const moving = clamp(v / (0.25 * L));
  // the feet now
  const feet: FootState[] = [];
  for (let f = 0; f < 2; f++) {
    const u = fr(c + OFF[f]);
    if (u < sh.duty || moving <= 0) {
      const pu = u / sh.duty;
      feet.push({d: plant[f], lift: 0, pitch: lerp(0.12, -0.25, smooth(pu)) * moving * (pu > 0.7 ? 1 : pu < 0.15 ? 1 : 0.2),
        planted: true});
    } else {
      const s = (u - sh.duty) / (1 - sh.duty);
      // next plant: where the hip will be at the next strike plus the reach ahead
      const rem = (1 - u) / Math.max(1e-3, sh.cad / 2);
      const next = d + v * rem + (sh.duty / 2) * 2 * sh.S;
      const x = lerp(plant[f], next, smoothSwing(s));
      const liftH = lerp(0.09, 0.3, sh.run) * L * Math.min(1, sh.S / (0.5 * L) + 0.3);
      const lift = liftH * Math.pow(Math.sin(Math.PI * Math.pow(s, lerp(1, 0.65, sh.run))), 0.9);
      feet.push({d: x, lift, pitch: lerp(-0.5, 0.15, s) * moving, planted: false});
    }
  }
  // hip height: low at the strikes of a walk, high in a run's flight
  const q = fr(2 * c);
  const bounce = o.bounce ?? 1;
  const reach = Math.max(...feet.map((fs) => Math.abs(fs.d - d) / L));
  let hipH: number;
  const stretch = Math.sqrt(Math.max(0.3, 0.975 * 0.975 - Math.pow(sh.duty * sh.S / L, 2)));
  if (sh.run < 0.5) {
    const b = 0.03 * bounce * moving;
    hipH = Math.min(0.96, stretch) - b * (1 + Math.cos(2 * Math.PI * q)) / 2;
  } else {
    const flight = 1 - 2 * sh.duty;
    const mid = sh.duty * 2 + flight / 2;
    hipH = Math.min(0.9, stretch) - 0.04 * bounce + 0.04 * bounce * Math.cos(2 * Math.PI * (q - mid));
  }
  hipH = lerp(STAND_H, hipH, moving);
  void reach;
  const air = sh.run >= 0.5 ? Math.max(0, hipH - Math.min(0.9, stretch)) : 0;
  // legs from IK
  const P = pose({hipH: Math.min(hipH, 0.99) - air, air});
  const legs: Array<[number, number]> = feet.map((fs) => {
    const fx = (fs.d - d) / L;
    const fy = Math.min(hipH, 0.99) - fs.lift / L;
    return legIK(fx, Math.max(0.05, fy));
  });
  P.lH = lerp(STAND.lH, legs[0][0], moving);
  P.lK = lerp(STAND.lK, legs[0][1], moving);
  P.rH = lerp(STAND.rH, legs[1][0], moving);
  P.rK = lerp(STAND.rK, legs[1][1], moving);
  P.lP = feet[0].pitch;
  P.rP = feet[1].pitch;
  // arms swing against the legs, from the gait phase (a smooth pendulum a little behind the legs):
  // forward further than back, the forearm bending on the way forward; the torso counter-turns
  const am = (o.arms ?? 1) * moving;
  const amp = lerp(0.5, 0.95, sh.run) * am;
  const swingPh = 2 * Math.PI * (c + 0.5) - 0.35;
  const sL = Math.sin(swingPh);
  const sR = -sL;
  const arm = (x: number): number => (x > 0 ? x * amp * lerp(1.0, 0.75, sh.run) : x * amp * lerp(0.95, 0.8, sh.run));
  P.lS = arm(sL) + 0.04;
  P.rS = arm(sR) + 0.04;
  const bendW = lerp(0.3, 1.45, sh.run);
  P.lE = (bendW + Math.max(0, sL) * lerp(0.45, 0.1, sh.run)) * moving + 0.26 * (1 - moving);
  P.rE = (bendW + Math.max(0, sR) * lerp(0.45, 0.1, sh.run)) * moving + 0.26 * (1 - moving);
  P.lA = lerp(0.1, 0.18, sh.run);
  P.rA = lerp(0.1, 0.18, sh.run);
  P.lF = -0.05;
  P.rF = -0.05;
  P.turn = 0.06 * sL * moving;
  P.lean = (lerp(0.06, 0.26, sh.run) * moving + (o.lean ?? 0));
  P.tilt = -P.lean * 0.45 + 0.02 * Math.sin(2 * Math.PI * q) * moving;
  P.mv = moving;
  P.ph = c;
  if (o.holdHat) {
    P.rS = 2.6;
    P.rA = 0.35;
    P.rE = 1.9;
  }
  // hair and clothes: lag the bounce, stream back with speed
  const sway = clamp(v / (6 * L)) * 0.5 + 0.12 * bounce * moving * Math.sin(2 * Math.PI * q - 1.2);
  return {x: o.x0 + dir * d, d, v, pose: P, sway, phase: c, run: sh.run,
    feet: [o.x0 + dir * feet[0].d, o.x0 + dir * feet[1].d], planted: [feet[0].planted, feet[1].planted]};
}

const STAND_H = 0.99;

function smoothSwing(s: number): number {
  // the foot leaves slowly, travels fast, and reaches forward before it drops
  return s * s * (3 - 2 * s);
}

const fr = (x: number): number => x - Math.floor(x);

/** A walk or run at constant speed from x0 starting at t0. */
export function walkAt(t: number, t0: number, speed: number, o: Omit<GaitOpts, 't0' | 'speed' | 'keys'>): Gait {
  return gaitAt(t, {...o, t0, speed});
}

/** A cheap analytic walk for crowds (no integration): phase from distance; returns pose and x. */
export function walkCycle(t: number, speed: number, h: number, heads: number, seed: number, x0 = 0, dir = 1): Gait {
  const B = bodyOf(heads, h);
  const L = B.L;
  const S = Math.max(0.2 * L, Math.abs(speed) / clamp(0.9 + (Math.abs(speed) / L) * 0.55, 1.2, 2.3));
  const d = Math.abs(speed) * t;
  const c = d / (2 * S) + seed;
  const duty = 0.62;
  const feet: number[] = [];
  const lifts: number[] = [];
  for (let f = 0; f < 2; f++) {
    const u = fr(c + f * 0.5);
    const k = Math.floor(c + f * 0.5);
    const base = (k - seed - f * 0.5) * 2 * S + duty * S;
    if (u < duty) {
      feet.push(base);
      lifts.push(0);
    } else {
      const s = (u - duty) / (1 - duty);
      feet.push(lerp(base, base + 2 * S, smoothSwing(s)));
      lifts.push(0.09 * L * Math.sin(Math.PI * s));
    }
  }
  const q = fr(2 * c);
  const hipH = Math.min(0.96, Math.sqrt(0.95 - Math.pow(duty * S / L, 2))) - 0.015 * (1 + Math.cos(2 * Math.PI * q));
  const P = pose({hipH});
  const l0 = legIK((feet[0] - d) / L, hipH - lifts[0] / L);
  const l1 = legIK((feet[1] - d) / L, hipH - lifts[1] / L);
  P.lH = l0[0];
  P.lK = l0[1];
  P.rH = l1[0];
  P.rK = l1[1];
  P.lS = ((feet[1] - d) / S) * 0.3;
  P.rS = ((feet[0] - d) / S) * 0.3;
  // arms close to the body (a cheap walk is seen small and side on)
  P.lA = 0.06;
  P.rA = 0.06;
  P.lE = 0.3 + Math.max(0, P.lS) * 0.4;
  P.rE = 0.3 + Math.max(0, P.rS) * 0.4;
  P.lF = 0;
  P.rF = 0;
  P.lean = 0.05;
  P.mv = 1;
  return {x: x0 + dir * d, d, v: speed, pose: P, sway: 0, phase: c, run: 0, feet: [x0 + dir * feet[0], x0 + dir * feet[1]],
    planted: [lifts[0] === 0, lifts[1] === 0]};
}
