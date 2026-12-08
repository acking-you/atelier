/**
 * Part 3, leaving (127.527 to 147.527): the station, the window seat, the tunnel: STORYBOARD.md part 3.
 * Drawn animation: clips of art/shots/p5_road.json (key frames in art/spec/p5_road.json, road_*),
 * wired in _cam_travel.ts, whose header has the clips as built.
 *
 * Shots (times measured, data/timeline.json; lines by 0-based LRC index). Every change is a hard cut
 * on a bar, a line's stamp or a strong onset.
 *   A 127.527  station      road_sta: out of the white, the county station in late-summer gold;
 *                           Grandma large in the foreground waving, seen from behind her shoulder;
 *                           the Student inside the last carriage, framed by his window, waving back;
 *                           the train pulls out to the right along its rails until its end has passed
 *   B 131.97   window       road_win, LRC 34: the window seat; the country passes; the Boy runs the
 *                           other way on a ridge holding his hat on; the Student's hand on the glass
 *   C 137.29   tunnel       road_tun_1, road_tun_2, LRC 35: lamps on the beats (code), his
 *                           reflection; the Boy's face in the glass until 138.65; his hand to the
 *                           glass (140.3); white by 147.527 (code)
 */
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import type {Frame} from '../kit/frame';
import {station, tunnel, windowSeat} from './_cam_travel';

export const SPAN: [number, number] = [PART.travel[0], PART.travel[1]];

const SHOTS: Shot[] = [
  {t0: 127.527, draw: station, name: 'station'},
  {t0: 131.97, draw: windowSeat, name: 'window'},
  {t0: 137.29, draw: tunnel, name: 'tunnel'},
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
