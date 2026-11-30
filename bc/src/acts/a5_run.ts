/**
 * Part 5, the run back (278.083 to 288.36): STORYBOARD.md part 5, first row. On the last chorus's
 * hit the Boy runs LEFT, the first long move that way in the film, and the Man runs after him with
 * the hat; the road runs backward through the film's places and the light back through the day.
 *
 * One shot (src/acts/_cty_run.ts has the places and their times):
 *   278.083  the overpass, wide, night: the Man right, the Boy left, launching on the hit; down the
 *            stairs to the street; then the subway steps at dusk (280.30), the ginkgo avenue (281.55),
 *            the railway in gold (282.80), the school in the afternoon with the papers flying back
 *            into its windows (284.05), the town street at noon (285.30), the village road in the
 *            morning (286.55) to the hand-off at 288.36. Each place is wiped in behind a near post.
 */
import {Frame} from '../kit/frame';
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import {runShot} from './_cty_run';

export const SPAN: [number, number] = [PART.run[0], PART.run[1]];

const SHOTS: Shot[] = [{t0: 278.083, draw: runShot, name: 'run'}];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
