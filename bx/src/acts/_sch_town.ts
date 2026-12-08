/**
 * Part 2 helpers (sch): the arrival in the county town and the three pain panels. Pictures are clips
 * (bx/art/shots/p2_school.json) made from key frames (bx/art/spec/p2_school.json).
 *
 *   arrive      71.45 - 74.19  clip sch_arrive (sch_arrive_a -> sch_arrive_b), locked off, side on at the
 *                              bus station: the minibus he boarded in the village brakes in from the left and
 *                              stops on 72.53; its door slides open and the Teen (13) steps down onto the
 *                              concrete and looks toward the town
 *   street      74.19 - 77.77  clip sch_walkup (sch_walkup_a -> sch_walkup_b), locked off, up the morning
 *                              street: he walks away from us toward the school gate; far off on the cross
 *                              road in front of the gate a woman on a scooter rides out to the right
 *   panelsShot  77.77 - 82.59  three tall manga panels side by side on paper (code, 78.64, 80.86, 81.70):
 *                              the ranking board scrolled down to his row near the bottom, which an ink ring
 *                              finds (plate sch_pan_rank); the eye test, clip sch_eyetest (80.61 - 82.59,
 *                              sch_eyetest_a -> sch_eyetest_b) inside the panel: he squints, puts the first
 *                              glasses on, blinks, eyes wide, a small smile; the building from its very foot,
 *                              the Teen tiny at the bottom, the view climbing the wall (plate sch_pan_bldg)
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {TAU, css, lerp, ramp, smooth} from '../kit/core';
import type {Clock} from '../film/shots';
import {INK, panels} from '../kit/fx';
import {clip, clipShot, plate} from '../kit/art';

export const arrive = clipShot('sch_arrive');
export const street = clipShot('sch_walkup');

// ---- the panels -------------------------------------------------------------------------------------
/** Three tall panels side by side: the board, the eye test, the building towering over him. */
const P1: [number, number, number, number] = [150, 168, 700, 918];
const P2: [number, number, number, number] = [740, 168, 1380, 918];
const P3: [number, number, number, number] = [1420, 168, 1772, 918];
/** The eye test's panel arrives on its stamp; its clip starts as it appears. */
const T_EYE = 80.86 - 0.25;

export function panelsShot(F: Frame, s: Clock): void {
  F.light = LIGHTS.indoor;
  F.post.vignette = 0.15;
  panels(F, [
    // each lands on its stamp (an arrival takes 0.45 s, most of it in the first 0.25)
    {rect: P1, tIn: 78.64 - 0.25, from: 'left', tilt: -0.012, draw: rankingBoard},
    {rect: P2, tIn: T_EYE, from: 'fade', tilt: 0.008, draw: eyeChart},
    {rect: P3, tIn: 81.7 - 0.25, from: 'bottom', tilt: -0.006, draw: hugeBuilding},
  ], {paper: 1});
  void s;
}

/** The ranking board's picture as the panel's frame shows it: 794 of its 1920 units wide. */
const RANK_W = 800;
const RANK_H = (RANK_W * 16) / 9;
const RANK_ROW: [number, number] = [738, 1251]; // his row, near the bottom, beside his head (panel units)

/** Panel 1: the camera runs down the board to his row, near the bottom, and an ink ring finds it. */
function rankingBoard(G: Frame): void {
  const t = G.t;
  const scroll = ramp(t, 78.7, 80.3);
  G.cam = Cam.at(960, lerp(540, 540 + RANK_H - 1080, scroll), 1);
  G.layer(1, () => {
    plate(G, 'sch_pan_rank', {x: 960 - RANK_W / 2, y: 0, w: RANK_W});
    const on = ramp(t, 80.2, 80.5);
    if (on > 0) {
      const c = G.ctx;
      c.strokeStyle = css(INK, 0.9);
      c.lineWidth = 8;
      c.lineCap = 'round';
      c.beginPath();
      c.ellipse(RANK_ROW[0], RANK_ROW[1], 150, 30, -0.04, -2.6, -2.6 + TAU * 1.05 * on);
      c.stroke();
    }
  });
}

/** Panel 2: the eye test as a clip; the tall panel shows the middle 922 units of its width, where his
 *  face is. */
function eyeChart(G: Frame): void {
  G.screen(() => clip(G, 'sch_eyetest', G.t - T_EYE));
}

/** Panel 3: the teaching building from below, a cliff of windows, and the Teen tiny at its foot. */
function hugeBuilding(G: Frame): void {
  const t = G.t;
  // a tall picture in a tall panel: from the boy at its foot the eye climbs the wall
  G.cam = Cam.at(960, lerp(590, 500, smooth(ramp(t, 81.75, 82.9))), 1.1);
  G.layer(1, () => plate(G, 'sch_pan_bldg', {x: 960 - 305, y: -2, w: 610}));
}
