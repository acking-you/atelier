/**
 * Part 2, the school (71.45 to 127.527): STORYBOARD.md part 2. The Teen at 13 arrives in the county
 * town; the school's pains as manga panels; the dorm and the Pal's snacks; night study; morning
 * exercises; basketball and the building's shadow at sunset; the bicycle race and the look back at the
 * child self; the exam; the papers flying out of the windows into the white of the chorus hit.
 * Every shot is drawn animation: a clip (bx/art/shots/p2_school.json, ids sch_*) made from its key
 * frames (bx/art/spec/p2_school.json); code draws the panels, the clock's hands, the papers and the white.
 * Each helper file's header has its shots in detail.
 *
 * Shots (seconds of the recording; cuts on bar lines or line stamps) and their clips:
 *   71.45  arrive     LRC 24 stamp: sch_arrive: the bus station side on; the minibus brakes in from the
 *                     left and stops on 72.53; the door slides open, the Teen (13) steps down, looks round
 *   74.19  street     bar: sch_walkup: from behind, he walks up the morning street toward the school gate;
 *                     a scooter far off on the cross road in front of the gate
 *   77.77  panels     LRC 25 stamp: paper wipes in; three tall manga panels on 78.64, 80.86, 81.70: the
 *                     ranking board (plate), the eye test and the first glasses (clip sch_eyetest, 80.61 on,
 *                     inside the panel), the building towering over him (plate)
 *   82.59  dorm       LRC 26 stamp: sch_dormwide: the moonlit dorm, wide; the phone goes dark; he curls up
 *                     to the wall; the Pal sits up with a bag of snacks
 *   85.31  dormClose  bar: sch_bunks: two top bunks end to end; the Pal's snacks held out; he looks round,
 *                     hesitates, takes one, smiles
 *   87.02  study      LRC 27 stamp: sch_study: evening self-study from the back; every pen moving; he looks
 *                     up at the moon (88.1) and back down (89.4)
 *   89.80  exercise   LRC 29 stamp: sch_drill: morning exercises on the beat; the lens pulls back to hundreds
 *   96.12  shadow     LRC 30 stamp: sch_hoops: sunset court: dribble, pass, shot; the shadow takes him; the
 *                     Pal pulls him out of it
 *  100.36  bikes      LRC 31 stamp: sch_ride: from behind and low, they ride toward the low sun
 *  103.08  overtake   bar: sch_pass: side on, tracking; he stands on the pedals and passes the Pal (about 104.1)
 *  106.32  lookback   LRC 32 stamp: sch_glance: past his shoulder, far down the road, the child self in his
 *                     own light
 *  107.53  exam       bar: sch_hall: the exam in June (18), pushing in; he looks up at the clock on 109.75
 *  111.97  examClose  bar: sch_face: facing him: the pen, the sweat, his glasses pushed up
 *  114.19  clock      bar: sch_tick: the clock in the June glare (its hands are code, ticking on the beats)
 *  116.42  bell       bar: sch_bell (from sch_face's last frame): the final bell; pen down; he breathes out
 *                     and smiles
 *  118.64  window     bar: sch_fling: the Teen and the Pal fling their papers from a window, classmates at
 *                     the windows either side (the sheets are code)
 *  120.86  flock      bar: sch_sky: the building wide, the papers flood the sky, the camera tilts up; a sheet
 *                     flies into the lens and the frame is white by 127.48
 *
 * Small touches drawn over the clips (each helper's header has its line): the dorm's stars brightening on the
 * off-beats (dorm, dormClose); the moon's halo answering his look (study, 88.09); the low sun breathing with
 * the bar, fullest on each bar line (bikes, overtake); the child's own light swelling once (lookback, 106.96);
 * dust in the June sunlight glinting on the beats (exam, examClose); the bell's jolt (bell, 116.42).
 */
import {Frame} from '../kit/frame';
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import {arrive, panelsShot, street} from './_sch_town';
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


