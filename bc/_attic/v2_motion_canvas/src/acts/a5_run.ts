/**
 * Part 5, the run back (278.083 to 288.36): STORYBOARD.md part 5, first row. On the last chorus's
 * hit the Boy runs LEFT, the first long move that way in the film, and the Man runs after him with
 * the hat; the road runs backward through the film's places on the bar lines and the light runs back
 * through the day.
 *
 * One shot (src/acts/_cty_run.ts composes it; _cty_run_places.ts has the places, _cty_run_path.ts the
 * runners and the cameras):
 *   278.083  the overpass, wide, night: the Man right, the Boy left, launching on the hit; down the
 *            stairs to the wet street, the camera pushing in on them
 *   280.861  the campus ginkgo avenue, dusk going gold        (in behind a ginkgo trunk by the lens)
 *   283.083  the school in the afternoon, the papers flying back into its windows (the green train
 *            sweeps across close to the lens and leaves the school behind its tail)
 *   285.305  the village road in the morning                  (in behind a concrete pole by the lens)
 *   288.36   a5_field's first frame: the same camera, scale, speeds and finish (a match cut)
 * Each wipe's edge crosses the middle of the frame on its bar line.
 */
import {Frame} from '../kit/frame';
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import {runShot} from './_cty_run';
import {TRAIN_SWEEP} from './_cty_run_places';

export const SPAN: [number, number] = [PART.run[0], PART.run[1]];

const SHOTS: Shot[] = [{t0: 278.083, draw: runShot, name: 'run'}];

/** The shot's start, and the train's tail sweeping the school into the frame (a whip, in ~8 frames). */
export const CUTS = [...cutsOf(SHOTS), ...TRAIN_SWEEP].sort((a, b) => a - b);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
