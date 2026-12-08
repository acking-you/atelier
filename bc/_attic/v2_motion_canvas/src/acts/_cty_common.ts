/**
 * Shared by the city part (a4_city) and the run back (a5_run): the cast at the sets' scale, the
 * lights of the city, the straw hat drawn exactly as a head wears it (so it can come off without a
 * jump), and the screen yaw of a figure standing in a perspective view.
 *
 * Scale: the sets draw m world units per metre (100 at parallax 1); a figure of real height H metres
 * is drawn with h = H * m, so people and doors agree.
 */
import type {Frame} from '../kit/frame';
import {LIGHTS, Light} from '../kit/light';
import {Pt, clamp, hex} from '../kit/core';
import {Anchors, BOY, Spec, hero} from '../kit/people';
import {Pen} from '../kit/people/paint';
import {strawHat} from '../kit/people/wear';
import type {Persp, V3} from '../kit/sets/persp';

/** The Man at 24 in his work clothes (light-blue shirt, lanyard, laptop bag). */
export const MAN: Spec = hero(24);
/** The same without the laptop bag: at his desk, on the train with the bag at his feet. */
export const MAN_DESK: Spec = {...MAN, outfit: {...MAN.outfit, back: null}};
/** The child self with his straw hat, and bareheaded once he has given it away. */
export const BOY_HAT: Spec = BOY;
export const BOY_BARE: Spec = hero(8);
/** Real heights in metres (the cast's h is centimetres times 2.1). */
export const MAN_M = MAN.h / 210;
export const BOY_M = BOY.h / 210;

/** The green-white light of the underground at rush hour. */
export const SUBWAY: Light = {
  ...LIGHTS.indoor, zenith: hex('#9FB2AC'), upper: hex('#BCCCC6'), horizon: hex('#CFDAD4'), glow: hex('#F2FAF4'),
  fog: hex('#A3B6B0'), key: hex('#EEF8F0'), shade: hex('#6C7E82'), rim: hex('#F4FFF8'), line: hex('#18242A'),
  front: 0.72, rimA: 0.25, sat: 0.84, warm: -0.12, expo: 0, sunX: 0.7,
};

/** The office tower at night, the street below, the overpass after rain. */
export const CITY_NIGHT: Light = {...LIGHTS.night, upper: hex('#16203F'), horizon: hex('#33406A'), fog: hex('#232C4C'),
  key: hex('#8FA4D4'), shade: hex('#1A2240'), sat: 0.92};
export const WET_NIGHT: Light = {...LIGHTS.rainNight, horizon: hex('#3A4568'), fog: hex('#2A3352'), key: hex('#9AACD8'),
  rim: hex('#FFD9A0'), rimA: 0.75, sunX: 0.3, sat: 0.95};

/** The screen yaw (person(): 0 faces the camera, +PI/2 faces screen right) of a figure standing at
 *  room point p of a perspective view and facing the room direction (fx, fz) on the floor. */
export function yawIn(P: Persp, p: V3, fx: number, fz: number): number {
  const v = P.view(p);
  const e = P.eye;
  const o = P.view(e);
  const d = P.view([e[0] + fx, e[1], e[2] + fz]);
  const dx = d[0] - o[0];
  const dz = d[2] - o[2];
  const n = Math.hypot(v[0], v[2]) || 1;
  const sx = v[0] / n;
  const sz = v[2] / n;
  // the figure's own right on screen is perpendicular to the line of sight
  return Math.atan2(dx * sz - dz * sx, -(dx * sx + dz * sz));
}

/** The straw hat with the pen and size rules of person(): pass the wearer's anchors (a.R, a.body.u),
 *  the hat's point, its rotation and the head's yaw; tip tilts the brim (radians). */
export function hatAt(F: Frame, a: Pick<Anchors, 'R' | 'body'>, at: Pt, rot: number, yaw: number, tip = 0,
  self = 0): void {
  const u = a.body.u;
  const pen = new Pen(F, u, {selfLight: self});
  const screenH = a.body.h * F.px();
  pen.lw = Math.max(u * 0.03, pen.px1 * (screenH < 120 ? 0.9 : 1.2));
  const c = F.ctx;
  c.save();
  c.translate(at[0], at[1]);
  c.rotate(rot);
  strawHat(pen, a.R, yaw, tip);
  c.restore();
}

/** 0 before a, 1 after b, eased: a time window that blends two states. */
export const win = (t: number, a: number, b: number): number => {
  const u = clamp((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};

/** A decaying gust: 0 before t0, up over rise seconds, then back down with time constant tau. */
export function gust(t: number, t0: number, rise = 0.25, tau = 0.9): number {
  if (t < t0) return 0;
  const u = t - t0;
  return u < rise ? win(u, 0, rise) : Math.exp(-(u - rise) / tau);
}
