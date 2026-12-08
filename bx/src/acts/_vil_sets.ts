/**
 * Part 1 (village), what its shots share (a1_village.ts, _vil_ridge.ts, _vil_newyear.ts): the light
 * the drawings take in each scene, lines read off a plate's grid (`python -m bx.art grid ID`), a
 * vehicle's wheels and the start of a walk on the beat (version 6's shot J still uses them).
 */
import {Pt, RGB, clamp, lerp} from '../kit/core';
import type {Tint} from '../kit/art';
import {BEAT0, BEAT_S} from '../kit/timeline';

/** The light of each scene on drawings made in neutral light. */
export const LIT = {
  morning: {mul: [1.0, 0.95, 0.9], rim: {col: [1.0, 0.84, 0.62], a: 0.22, side: 1}},
  noon: {mul: [1.0, 1.0, 0.97], rim: {col: [1.0, 0.97, 0.85], a: 0.12, side: -1}},
  afternoon: {mul: [1.0, 0.95, 0.86], rim: {col: [1.0, 0.85, 0.6], a: 0.2, side: 1}},
  night: {mul: [0.5, 0.55, 0.78], rim: {col: [1.0, 0.72, 0.42], a: 0.28, side: 0}},
  grey: {mul: [0.86, 0.89, 0.94], add: [0.8, 0.83, 0.88], addA: 0.06},
  autumn: {mul: [1.0, 0.9, 0.74], rim: {col: [1.0, 0.8, 0.5], a: 0.25, side: 1}},
  snow: {mul: [0.88, 0.92, 0.99], add: [0.9, 0.93, 0.98], addA: 0.08},
  spring: {mul: [1.0, 0.98, 0.95], rim: {col: [1.0, 0.95, 0.85], a: 0.15, side: -1}},
  sunrise: {mul: [1.0, 0.9, 0.82], rim: {col: [1.0, 0.78, 0.52], a: 0.3, side: 1}},
} as const satisfies Record<string, Tint>;

/** A far thing taking the haze: base tint, then the haze colour screened in at w. */
export const hazed = (base: Tint, col: RGB, w: number): Tint => ({...base, add: col, addA: clamp(w)});

/** y of a polyline [[x, y], ...] (sorted by x) at x, linear between points, held past the ends. */
export function yAt(pts: ReadonlyArray<Pt>, x: number): number {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) {
    if (x <= pts[i][0]) return lerp(pts[i - 1][1], pts[i][1], (x - pts[i - 1][0]) / (pts[i][0] - pts[i - 1][0]));
  }
  return pts[pts.length - 1][1];
}

/** The x of a polyline road at height y (the road given from near to far, y decreasing). */
export function xAtY(pts: ReadonlyArray<Pt>, y: number): number {
  for (let i = 1; i < pts.length; i++) {
    const [x0, y0] = pts[i - 1];
    const [x1, y1] = pts[i];
    if ((y <= y0 && y >= y1) || i === pts.length - 1) return lerp(x0, x1, y0 === y1 ? 0 : clamp((y0 - y) / (y0 - y1)));
  }
  return pts[0][0];
}

/** A vehicle's two-drawing wheel loop: the spokes step on with the distance it has driven. */
export const wheel = (dist: number, step = 26): number => Math.floor(Math.abs(dist) / step) % 2;

/** The beat-phase offset that puts a cycle's first drawing on time t0 (a walk that starts there). */
export const startOn = (t0: number, beats: number): number => -((t0 - BEAT0) / (BEAT_S * beats));
