/**
 * Part 3, leaving and the campus (127.527 to 216.416): STORYBOARD.md part 3.
 *
 * Shots (times measured, data/timeline.json; lines by 0-based LRC index). Every change is a hard cut
 * on a bar, a line's stamp or a strong onset; the library's jumps are a time-lapse of one set.
 *   A 127.527  station      out of the white: the county station in late-summer gold; Grandma large in
 *                           the foreground, three-quarter toward the train, her hand up, smiling through
 *                           tears; the Student waves back from a window of the last car; the train
 *                           pulls out, the sun sweeps over her as the tail passes; her hand comes down
 *   B 131.97   window       LRC 34: the window seat; the Boy runs the other way on a ridge holding his
 *                           hat on; the Student's hand on the glass, he does not call out
 *   C 137.29   tunnel       LRC 35: lamps on the beats, his reflection; two beats of the Boy's face
 *                           (137.54 to 138.65); the far end's light, white by 147.527
 *   D 147.527  gate         inter2: out of the white, the big city morning; the camera tilts down to
 *                           the gate over the arrivals (families, cases, bedrolls, welcome tents); he
 *                           stands small in the lane before it, looks up, goes in (150.87)
 *   E 151.97   ginkgo ride  three friends cycling down the ginkgo avenue, leaves on the beats
 *     156.42   ride, close  the glasses roommate catches up (158.07); a leaf caught (160.15)
 *   F 162.79   departure    LRC 37, departure motif 4: from behind he walks away into golden hour
 *   G 168.61   dorm night   LRC 38: hotpot and the guitar, the four laughing; the phone on the table
 *                           lights (169.10)
 *     169.74   the call     insert: the ringing phone, Grandma's face as the caller picture
 *     170.58   silenced     a small smile, his hand silences it (171.41); he turns back laughing;
 *                           the camera goes down to the dark screen
 *   H 173.37   lake         LRC 39: the bench in the lamp's pool, shared earphones; the camera tilts
 *                           down onto the water, to the Boy's reflection where nobody sits
 *   I 178.09   sketchbook   LRC 40: the crayon drawings (the Dog, the kite, the fields), closed
 *     179.98   under bed    the box pushed under the bed into the dark
 *   J 180.93   rain         LRC 42: the Girl walks away under her umbrella, pauses, goes on; he stands
 *     184.74   rain, close  his face in the rain, eyes shut (186.14); her umbrella gone into the grey
 *   K 187.05   job fair     LRC 43: dark suits and raised CVs, he is shoved on the hits; rejection
 *                           panels stack up (188.35, 189.19, 189.75, 190.58), a red mark each
 *   L 191.46   library      LRC 44: the night library empties in jumps (192.80, 193.63, 195.02), the
 *                           reading lamps going out, until he sits alone in his pool and looks up
 *   M 196.95   mirror       LRC 45: his tired face in the dorm mirror, focus lines
 *   N 198.64   photo        lift2: the four in gowns, arms round each other; the flash: two white
 *                           frames from 201.97 (declared cuts), the picture holds, glasses blinked,
 *                           they laugh
 *     203.08   caps up      the caps thrown up into the June sky, slow
 *     206.42   huddle       the four together, the caps coming down round them
 *   O 209.75   parting      medium, from behind him: the Roommates go three ways with their cases (the
 *                           taxi, the coach, the road); the tall one turns and waves (210.86)
 *     211.97   his wave     close, in profile: he waves them off, the smile fading to wistful
 *     213.08   sunset       wide: alone at the subway entrance in the long low sun, looking back
 *     214.19   top step     close: a breath, a look back over the empty campus, then down behind
 *                           the stair's stone wall, his head the last to sink by 216.40 (the city
 *                           part cuts on the bar at 216.416 to the platform below)
 */
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import type {Frame} from '../kit/frame';
import {station, tunnel, windowSeat} from './_cam_travel';
import {departure, gate, rideClose, rideWide} from './_cam_campus';
import {dormInsert, dormNight, lake, sketchbook, underBed} from './_cam_night';
import {jobFair, libraryNight, mirror, rainBack, rainFace} from './_cam_late';
import {N_FLASH, N_FLASH_END, capsUp, huddle, parting, partingWave, photo, subwayDown} from './_cam_grad';

export const SPAN: [number, number] = [PART.campus[0], PART.campus[1]];

const SHOTS: Shot[] = [
  {t0: 127.527, draw: station, name: 'station'},
  {t0: 131.97, draw: windowSeat, name: 'window'},
  {t0: 137.29, draw: tunnel, name: 'tunnel'},
  {t0: 147.527, draw: gate, name: 'gate'},
  {t0: 151.97, draw: rideWide, name: 'ginkgo ride'},
  {t0: 156.42, draw: rideClose, name: 'ginkgo ride close'},
  {t0: 162.79, draw: departure, name: 'departure'},
  {t0: 168.61, draw: dormNight, name: 'dorm night'},
  {t0: 169.74, draw: dormInsert, name: 'the call'},
  {t0: 170.58, draw: dormNight, name: 'dorm night, silenced'},
  {t0: 173.37, draw: lake, name: 'lake'},
  {t0: 178.09, draw: sketchbook, name: 'sketchbook'},
  {t0: 179.98, draw: underBed, name: 'under the bed'},
  {t0: 180.93, draw: rainBack, name: 'rain'},
  {t0: 184.74, draw: rainFace, name: 'rain, close'},
  {t0: 187.05, draw: jobFair, name: 'job fair'},
  // the library empties in time-lapse jumps (declared cuts, same set)
  {t0: 191.46, draw: libraryNight, name: 'library'},
  {t0: 192.8, draw: libraryNight, name: 'library, later'},
  {t0: 193.63, draw: libraryNight, name: 'library, later still'},
  {t0: 195.02, draw: libraryNight, name: 'library, alone'},
  {t0: 196.95, draw: mirror, name: 'mirror'},
  {t0: 198.64, draw: photo, name: 'graduation photo'},
  {t0: N_FLASH, draw: photo, name: 'the flash'},
  {t0: N_FLASH_END, draw: photo, name: 'the photo'},
  {t0: 203.08, draw: capsUp, name: 'caps up'},
  {t0: 206.42, draw: huddle, name: 'huddle'},
  {t0: 209.75, draw: parting, name: 'parting'},
  {t0: 211.97, draw: partingWave, name: 'his wave'},
  {t0: 213.08, draw: subwayDown, name: 'sunset, the entrance'},
  {t0: 214.19, draw: subwayDown, name: 'the top of the steps'},
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
