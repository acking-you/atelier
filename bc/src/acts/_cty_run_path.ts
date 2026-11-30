/**
 * The run back's clock and geometry (a5_run; _cty_run.ts draws it): the runners' paths, the run
 * camera, and the set camera every place after the overpass is drawn with.
 *
 * The runners live in the overpass world (100 units a metre, the deck at DECK_Y, the street 6 m
 * below it). The run camera is wide on the hit and pushes in (to RUN_ZOOM by CLOSE_T) as they go
 * down the stairs, framing on the Boy, who is ahead and lower, so that the Man behind and above stays
 * in the frame too. The places after the overpass are drawn in a5_field's convention (zoom 1, the
 * camera at height 560, the road at groundY(1) = 850, SM units a metre at parallax 1): the set
 * camera's x is the run camera's x times RUN_ZOOM, so the ground at parallax 1 moves with the feet,
 * and at 288.36 it is a5_field's first camera (x -300), the runners where a5_field has them (the Man
 * at screen x 1260 with his feet at y 890, the Boy at x 380 and y 850) and running at its speeds.
 */
import {Cam} from '../kit/frame';
import {CX, clamp, lerp, smooth, smoother} from '../kit/core';
import {BARS, BEAT_S} from '../kit/timeline';
import {gaitAt} from '../kit/people';
import {BOY_BARE, BOY_M, MAN_DESK, MAN_M} from './_cty_common';
import {BOY_X, DECK_Y, OP_X0} from './_cty_overpass';
import {setM} from './_vil_kit';

export const M = 100;
export const T0 = 278.083;
export const T1 = 288.36;
export const STREET_Y = DECK_Y + 600;
/** The stairs: from the deck's left end (OP_X0) down to the street over STAIRS units. */
const STAIRS = 900;

/** The bar line nearest t (the measured bars of data/timeline.json). */
const barNear = (t: number): number => BARS.reduce((a, b) => (Math.abs(b - t) < Math.abs(a - t) ? b : a));
/** The bar lines the places change on: the campus, the school, the village. */
export const BAR = [barNear(280.86), barNear(283.08), barNear(285.31)] as const;

// ---- the runners --------------------------------------------------------------------------------
export const RUN_ZOOM = 1.9;
/** a5_field's opening speeds (screen px/s at zoom 1: the Man 560, the Boy 520) in run units. */
const END_MAN = 560 / RUN_ZOOM;
const END_BOY = 520 / RUN_ZOOM;
const BOY_X0 = BOY_X - 82; // two paces back, where a4_city left him
const MAN_X0 = BOY_X + 74;
/** Speeds (units/s): off on the hit, flat out down the stairs, then the long run; over the last bar
 *  both ease to a5_field's speeds. The Boy stays faster: the Man cannot close the gap. */
export const boyRun = {t0: T0, x0: BOY_X0, h: BOY_M * M, heads: BOY_BARE.heads, dir: -1, onBeat: true,
  keys: [[T0, 0], [278.3, 300], [278.75, 560], [280.6, 560], [281.6, 438.4], [287.0, 438.4], [T1, END_BOY]] as Array<[number, number]>};
// (his gait's clock starts a beat before he moves, so that his stride at 288.36 is nearer a5_field's)
export const manRun = {t0: 278.36 - BEAT_S, x0: MAN_X0, h: MAN_M * M, heads: MAN_DESK.heads, dir: -1, onBeat: true,
  keys: [[278.36, 0], [278.7, 330], [279.2, 560], [281.0, 560], [281.9, 412], [287.0, 412], [T1, END_MAN]] as Array<[number, number]>};
export type RunOpts = typeof boyRun;

/** The ground under x in the overpass world: the deck, the left stairs, the street below. */
const groundAt = (x: number): number => DECK_Y + Math.min(600, Math.max(0, ((OP_X0 - x) / STAIRS) * 600));
/** The same ground as the camera follows it: eased in and out over the stairs' ends. */
const groundCam = (x: number): number => DECK_Y + 600 * smooth(clamp((OP_X0 + 120 - x) / (STAIRS + 240)));

export interface Runner {x: number; y: number; gait: ReturnType<typeof gaitAt>}
export function runner(t: number, o: RunOpts): Runner {
  const g = gaitAt(Math.max(t, o.t0), o);
  return {x: g.x, y: groundAt(g.x), gait: g};
}

/** The camera is in close (RUN_ZOOM) from here on; the set camera is exact from here. */
export const CLOSE_T = 280.6;
/** The run camera at t: x, the ground it frames on (gy), zoom, and the height it looks above it. */
export function camAt(t: number): {x: number; gy: number; zoom: number; off: number} {
  const b = runner(t, boyRun);
  const m = runner(t, manRun);
  const k = smoother(clamp((t - 278.45) / (CLOSE_T - 278.45)));
  const zoom = 0.74 * Math.pow(RUN_ZOOM / 0.74, k);
  // the pair's middle at screen x 820 once in close (the Boy's lead room on the left)
  const x = (b.x + m.x) / 2 + lerp(60, 140 / zoom, k);
  // the Boy's feet at screen y 681 in the wide, 890 in close
  return {x, gy: groundCam(b.x), zoom, off: lerp(190, 350 / RUN_ZOOM, k)};
}
export const runCam = (t: number): Cam => {
  const c = camAt(t);
  return Cam.at(c.x, c.gy - c.off, c.zoom);
};

// ---- the set camera (a5_field's convention) --------------------------------------------------------
/** Set units a metre at parallax 1 (a5_field's setM(P_K)). */
export const SM = setM(0.9);
export const SET_Y = 560;
const CAM_END = camAt(T1).x;
/** The set camera's x at t (a5_field's first camera, x -300, at 288.36). */
export const setX = (t: number): number => (camAt(t).x - CAM_END) * RUN_ZOOM - 300;
export const setCam = (t: number): Cam => new Cam(setX(t), SET_Y, 1);
/** The x in layer p that the set camera has at the middle of the screen at time tc. */
export const crossX = (tc: number, p: number): number => CX + (setX(tc) - CX) * p;
/** Screen x of layer-p point X under the set camera at t. */
export const setSX = (X: number, p: number, t: number): number => X - (setX(t) - CX) * p;
/** The run camera's layer-p x at the middle of the screen at time tc. */
export const runCrossX = (tc: number, p: number): number => {
  const c = runCam(tc);
  return CX + (c.cx - CX) * p;
};
