/**
 * Part 2, the school (71.45 to 127.527): STORYBOARD.md part 2. The Teen at 13 arrives in the county
 * town; the school's pains as manga panels; the dorm and the Pal's snacks; night study; morning
 * exercises; the building's shadow at sunset; the bicycle race and the look back; the exam; the
 * papers flying out of the windows into the white of the chorus hit.
 *
 * Shots (seconds of the recording; cuts on bar lines or line stamps):
 *   71.45  arrive     LRC 24 stamp: the bus station, low and close; the minibus brakes in from the left
 *                     and settles; the Teen (13) steps down and looks round
 *   74.19  street     bar: from behind, low (_sch_street); he walks up the morning street toward the gate
 *   77.77  panels     LRC 25 stamp: paper turns in (wipe); panels on 78.64, 80.86, 81.70
 *   82.59  dorm       LRC 26 stamp: the moonlit dorm, wide; the phone goes dark; he turns to the wall (15)
 *   85.31  dormClose  bar: the gap between two top bunks; the Pal's snacks; he turns back and smiles
 *   87.02  study      LRC 27 stamp: evening self-study under the tubes; his pen; the moon (15)
 *   89.80  exercise   LRC 29 stamp: morning exercises on the beat; the camera pulls back (16)
 *   96.12  shadow     LRC 30 stamp: sunset; the building, dark against the sun from a low lens; its
 *                     shadow sweeps across the court and takes the Teen; the Pal pulls him up into the sun
 *  100.36  bikes      LRC 31 stamp: from behind and low, the two race down the river road toward the low sun,
 *                     out of the school building's shadow into the orange light (_sch_bikes)
 *  103.08  overtake   bar: side on, tracking; he stands on the pedals and passes the Pal (about 104.1)
 *  106.32  lookback   LRC 32 stamp: he brakes and looks back into the lens; focus lines
 *  107.53  exam       bar: the exam hall in June (18); the clock ticks on the beats
 *  111.97  examClose  bar: close on the Teen, sweat, the pen
 *  114.19  clock      bar: the clock in the June glare; a fan's shadow sweeps the window patch
 *  116.42  bell       bar: the final bell; pens down; he breathes out
 *  118.64  window     bar: the Teen and the Pal at a classroom window throwing their papers
 *  120.86  flock      bar: the building wide, the papers flood the sky, the camera rises; a sheet
 *                     flies into the lens and the frame is white by 127.50
 */
import {Frame} from '../kit/frame';
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import {arrive, panelsShot} from './_sch_town';
import {street} from './_sch_street';
import {clockShot, dormClose, dormShot, exam, examBell, examClose, studyShot} from './_sch_rooms';
import {exerciseShot, flock, shadowShot, windowShot} from './_sch_yard';
import {bikes, lookBack, overtake} from './_sch_bikes';

export const SPAN: [number, number] = [PART.school[0], PART.school[1]];

const SHOTS: Shot[] = [
  {t0: 71.45, draw: arrive, name: 'arrive'},
  {t0: 74.19, draw: street, name: 'street'},
  {t0: 77.77, draw: panelsShot, name: 'panels', enter: {kind: 'wipe', dur: 0.75, dir: 1, soft: 120}},
  {t0: 82.59, draw: dormShot, name: 'dorm', enter: {kind: 'dissolve', dur: 0.5}},
  {t0: 85.31, draw: dormClose, name: 'dorm close'},
  {t0: 87.02, draw: studyShot, name: 'study'},
  {t0: 89.8, draw: exerciseShot, name: 'exercise'},
  {t0: 96.12, draw: shadowShot, name: 'shadow', enter: {kind: 'dissolve', dur: 0.6}},
  {t0: 100.36, draw: bikes, name: 'bikes'},
  {t0: 103.0828, draw: overtake, name: 'overtake'},
  {t0: 106.32, draw: lookBack, name: 'lookback'},
  {t0: 107.53, draw: exam, name: 'exam'},
  {t0: 111.97, draw: examClose, name: 'examClose'},
  {t0: 114.19, draw: clockShot, name: 'clock'},
  {t0: 116.42, draw: examBell, name: 'bell'},
  {t0: 118.64, draw: windowShot, name: 'window'},
  {t0: 120.86, draw: flock, name: 'flock'},
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}


