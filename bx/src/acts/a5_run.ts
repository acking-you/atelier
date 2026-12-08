/**
 * Part 5, the run back (278.083 to 288.36): STORYBOARD.md part 5, first row. On the last chorus's
 * hit the Boy runs LEFT, the first long move that way in the film, and the Man runs after him with
 * the hat; the road runs backward through the film's places on the bar lines and the light runs back
 * through the day. One shot of four clips (art/shots/p5_road.json; src/acts/_cty_run.ts composes them
 * and has the clips as built, _cty_run_places.ts the places and the wipes):
 *   278.083  road_op  the overpass at night: the Boy breaks away, the Man after him; down the stair
 *   280.858  road_gk  the campus ginkgo avenue at dusk     (in behind a ginkgo trunk by the lens)
 *   283.080  road_sc  the school in the afternoon, the papers flying back into its windows (in behind
 *                     the green train driving across close to the lens)
 *   285.302  road_vr  the village road in the morning      (in behind a concrete pole by the lens)
 *   288.36   a5_field's first clip starts from road_vr's last picture (road_match): a match cut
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
