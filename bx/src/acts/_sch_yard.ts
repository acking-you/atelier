/**
 * Part 2 helpers (sch): outdoors at school. Clips (bx/art/shots/p2_school.json) from key frames
 * (bx/art/spec/p2_school.json); code draws the flock of test papers and the white of the chorus hit.
 *
 *   exerciseShot  89.80 - 96.12   clip sch_drill (sch_drill_a -> _b): morning exercises; the camera holds on the
 *                                 Teen, then from 90.6 pulls back and up until he is one of hundreds doing the
 *                                 same moves on the beat (arms up 91.1, out 92.2, a turn 93.3, back 94.4)
 *   shadowShot    96.12 - 100.36  clip sch_hoops (sch_hoops_a -> _b), locked off: the sunset court; the Pal
 *                                 dribbles and passes (97.9); the Teen catches (98.2), shoots (98.6) and the ball
 *                                 drops through the hoop (99.2); the building's shadow creeps over the court and
 *                                 takes him as he lands; the Pal grabs his wrist (99.6) and they run off right
 *   windowShot    118.64 - 120.86 clip sch_fling (sch_fling_a -> _b), locked off: the Teen (18) and the Pal at
 *                                 the middle window of the top floor, classmates at the windows either side;
 *                                 they fling their papers on 119.1 (the sheets are code: the flock bursts from
 *                                 the three windows) and cheer
 *   flock         120.86 - 127.527 clip sch_sky (sch_sky_a -> _b): the building wide, students waving at every
 *                                 window; from 121.2 the camera tilts up into the sky (by 126.5); the papers
 *                                 flood the sky like a flock of birds (code, carried down the frame as the camera
 *                                 rises); a sheet flies into the lens and the frame is white by 127.48
 *
 * The bicycle race and the look back (100.36 - 107.53) are in _sch_bikes.
 */
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {clamp, ramp, smoother} from '../kit/core';
import type {Clock} from '../film/shots';
import {papers} from '../kit/world/weather';
import {clipShot} from '../kit/art';

export const exerciseShot = clipShot('sch_drill');
export const shadowShot = clipShot('sch_hoops');

/** Where the stacks of papers are held up in sch_fling_a (film pixels): the three windows. */
const STACKS: Array<[number, number]> = [[330, 560], [470, 560], [880, 560], [1040, 560], [1430, 560], [1590, 560]];

export function windowShot(F: Frame, s: Clock): void {
  F.light = LIGHTS.noon;
  clipShot('sch_fling')(F);
  F.screen(() => papers(F, {t0: 119.1, from: STACKS, n: 170, spread: 1.4, to: [1500, -1400], size: 44, seed: 5}));
  void s;
}

/** The windows of sch_sky_a (film pixels): three rows across the building's front. */
const B_ROWS = [488, 575, 653];
const B_COLS = Array.from({length: 17}, (_, i) => 290 + i * 84);
/** The camera's tilt in sch_sky as its script asks for it: from 121.2 to 126.5 the building sinks by
 *  this many pixels (its roof from the middle of the frame to the bottom edge). */
const TILT = 640;
const tiltAt = (t: number): number => TILT * smoother(clamp((t - 121.2) / 5.3));

export function flock(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = LIGHTS.noon;
  clipShot('sch_sky')(F);
  const from: Array<[number, number]> = [];
  for (const y of B_ROWS) for (const x of B_COLS) from.push([x, y]);
  F.screen(() => {
    F.ctx.translate(0, tiltAt(t));
    papers(F, {t0: 120.9, from, n: 560, spread: 3.0, to: [1250, -1300], size: 40, seed: 7, lensAt: 127.3});
  });
  // the white of the paper fills the frame by 127.48 and holds into the next part
  F.post.fadeCol = [1, 0.98, 0.95];
  F.post.fade = ramp(t, 127.05, 127.48);
  void s;
}
