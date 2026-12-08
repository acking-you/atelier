/**
 * Part 2 helpers (sch): the bicycle race along the river road, and the look back. Clips
 * (bx/art/shots/p2_school.json) from key frames (bx/art/spec/p2_school.json).
 *
 *   bikes     100.36 - 103.08  clip sch_ride (sch_ride_a -> _b), locked off, from behind and low on the river
 *                              road toward the low sun: the two ride away side by side, each rider and bicycle
 *                              one drawing; the Pal pulls ahead (101.3) and looks back laughing (101.8); the
 *                              Teen rises off the saddle as it cuts (102.7). Touch (with overtake): the low sun
 *                              breathes with the bar, its glow fullest on each bar line (100.86, 103.08, 105.31),
 *                              the same breath on both sides of the cut
 *   overtake  103.08 - 106.32  clip sch_pass (sch_pass_a -> _b), side on, the camera tracking with the race and
 *                              closing in: the Pal seated on the far lane, the Teen standing on the pedals on
 *                              the near lane draws level about 104.1 and pulls clear by 105.4; the sun's breath
 *                              goes on through it (see bikes)
 *   lookBack  106.32 - 107.53  clip sch_glance (sch_glance_a -> _b), locked off: he has stopped at the bend and
 *                              turned round on his saddle; past his shoulder (the right edge of the frame) the
 *                              road runs back the way they came, empty in the long light, and far down it the
 *                              child self (boy) stands in his own summer light, watching him go; a breath of
 *                              wind, his hand to his hat (107.0). No face close-up. Touch: the child's own
 *                              light swells once, like a held breath, from the beat 191 to the beat 192 (106.96)
 *                              and is gone by the cut
 *
 * One sun for both views, as the riders have it: low ahead over the river; their shadows fall back toward
 * the lens from behind and trail behind them side on.
 */
import {Frame} from '../kit/frame';
import {TAU, clamp, glow, ramp} from '../kit/core';
import {barAt, beatTime} from '../kit/timeline';
import {clipShot, halo} from '../kit/art';

/** The sun's breath: a warm glow round the sun's disc, fullest on the bar line and least in mid-bar. Small
 *  (it ends short of the riders) and soft: felt more than seen. */
function sunBreath(F: Frame, x: number, y: number): void {
  const [, , f] = barAt(F.t);
  const b = Math.pow(0.5 + 0.5 * Math.cos(TAU * f), 2);
  F.screen(() => {
    glow(F.ctx, x, y, 200, [1, 0.8, 0.52], 0.04 + 0.2 * b, 'screen', 2);
    glow(F.ctx, x, y, 60, [1, 0.94, 0.8], 0.03 + 0.14 * b, 'screen', 1.5);
  });
}

/** The sun's disc in sch_ride (film px; the take is locked off and the sun holds still). */
const RIDE_SUN: [number, number] = [515, 445];
/** In sch_pass the camera tracks and the far sun slides left a little (read off the take's frames). */
const passSun = (t: number): [number, number] => [1818 - 27 * clamp((t - 103.0828) / 3.3), 510];

export function bikes(F: Frame): void {
  clipShot('sch_ride')(F);
  sunBreath(F, ...RIDE_SUN);
}

export function overtake(F: Frame): void {
  clipShot('sch_pass')(F);
  sunBreath(F, ...passSun(F.t));
}

/** The child far down the road in sch_glance: his feet, his height (film px). */
const CHILD: [number, number, number] = [924, 620, 112];

export function lookBack(F: Frame): void {
  const t = F.t;
  clipShot('sch_glance')(F);
  const k = ramp(t, beatTime(191), beatTime(192)) * (1 - ramp(t, beatTime(192) + 0.1, 107.48));
  if (k > 0) F.screen(() => halo(F, CHILD[0], CHILD[1], CHILD[2], 0.75 * k));
}
