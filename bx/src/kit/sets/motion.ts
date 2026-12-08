/**
 * sets/motion: how vehicles move, in closed form. A `Move` is the position x (world units, along
 * the road), the speed v (units/s) and the acceleration a at time t; a vehicle is drawn from it,
 * and its wheels turn by the distance travelled (x / radius), so they never skate.
 *
 *   cruise(t, x0, v)                        x = x0 + v t
 *   stopGo(t, {x: 1200, tArrive: 3, tLeave: 6, v: 600})
 *       comes in at v, brakes evenly to stand at x from tArrive, waits, pulls away at tLeave
 *       (accelerating to vMax); `dir: -1` for leftward. tLeave = Infinity: it stays.
 *   profile(t, x0, v0, [[2, 300], [3, 0], [1.5, -400]])
 *       piecewise constant acceleration ([duration, accel] segments from t = 0); speed never goes
 *       below zero (a stop holds); the last segment holds forever
 *   ease(t, t0, t1, x0, x1)                 a smooth move from x0 to x1 (a train on a timetable)
 *
 * All of them are pure functions of t: any frame can be drawn in any order.
 */
import {clamp, lerp, smooth} from '../core';

export interface Move {x: number; v: number; a: number}

export const still = (x: number): Move => ({x, v: 0, a: 0});

export const cruise = (t: number, x0: number, v: number): Move => ({x: x0 + v * t, v, a: 0});

export function profile(t: number, x0: number, v0: number, segs: ReadonlyArray<readonly [number, number]>): Move {
  let x = x0;
  let v = v0;
  let left = Math.max(0, t);
  for (let i = 0; i < segs.length; i++) {
    const [d, a] = segs[i];
    const span = i === segs.length - 1 ? left : Math.min(left, d);
    if (a < 0 && v + a * span < 0) {
      const ts = -v / a;
      x += v * ts + 0.5 * a * ts * ts;
      v = 0;
    } else {
      x += v * span + 0.5 * a * span * span;
      v += a * span;
    }
    left -= span;
    if (left <= 0) return {x, v, a: v > 0 || a > 0 ? (i === segs.length - 1 || span < d ? a : 0) : 0};
  }
  return {x, v, a: 0};
}

export interface StopGo {
  x: number; // where it stands
  tArrive: number; // when it comes to rest there
  tLeave: number; // when it pulls away (Infinity: never)
  v: number; // the speed it comes in at
  decel?: number; // braking, units/s^2 (default v * 0.8: a stop of about 1.25 s)
  accel?: number; // pulling away (default v * 0.45)
  vMax?: number; // speed after (default v)
  dir?: 1 | -1;
}

export function stopGo(t: number, o: StopGo): Move {
  const dir = o.dir ?? 1;
  const d = o.decel ?? o.v * 0.8;
  const a = o.accel ?? o.v * 0.45;
  const vm = o.vMax ?? o.v;
  const tb = o.v / d;
  let s: number;
  let v: number;
  let ac: number;
  if (t < o.tArrive - tb) {
    s = -(o.v * o.v) / (2 * d) - o.v * (o.tArrive - tb - t);
    v = o.v;
    ac = 0;
  } else if (t < o.tArrive) {
    const tau = o.tArrive - t;
    s = -0.5 * d * tau * tau;
    v = d * tau;
    ac = -d;
  } else if (t < o.tLeave) {
    s = 0;
    v = 0;
    ac = 0;
  } else {
    const u = t - o.tLeave;
    const ta = vm / a;
    if (u < ta) {
      s = 0.5 * a * u * u;
      v = a * u;
      ac = a;
    } else {
      s = 0.5 * a * ta * ta + vm * (u - ta);
      v = vm;
      ac = 0;
    }
  }
  return {x: o.x + dir * s, v: dir * v, a: dir * ac};
}

export function ease(t: number, t0: number, t1: number, x0: number, x1: number): Move {
  const u = clamp((t - t0) / (t1 - t0));
  const span = t1 - t0;
  const dv = 6 * u * (1 - u);
  const da = 6 - 12 * u;
  return {
    x: lerp(x0, x1, smooth(u)),
    v: u > 0 && u < 1 ? ((x1 - x0) * dv) / span : 0,
    a: u > 0 && u < 1 ? ((x1 - x0) * da) / (span * span) : 0,
  };
}
