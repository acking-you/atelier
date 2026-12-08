/**
 * Part 3, the campus (147.527 to 198.64): STORYBOARD.md part 3, made of pictures
 * (bx/art/spec/p3_campus.json, prefix cam_). The shots draw in _cam_campus.ts (day), _cam_night.ts
 * (nights) and _cam_late.ts (the hard years); each file's header has its shots' staging.
 *
 * Shots (times measured, data/timeline.json; lines by 0-based LRC index). Every change is a hard cut
 * on a bar, a line's stamp or a strong onset; the library's jumps are declared cuts on one set. Every
 * shot is a clip of bx/art/shots/p3_campus.json (its key frames: first -> last); code draws over it only
 * the white, leaves, god rays, rain, the rejection panels and the small touches below. Every clip's tail
 * is 0.1 (hard cuts).
 *
 * Small touches (code over the clips, each on the music or the story; the helper files have the detail):
 *   - the ginkgo leaves let go in gusts on the downbeats, one wind through E, E2 and F
 *   - E2: the one leaf he catches is seen coming in on the gust and meeting his rising hand (160.05)
 *   - G, G2, G3: Grandma's call lights the table, swelling on each ring (beats 304 to 307), and goes dark
 *     at once on beat 308 (171.416) when he silences it
 *   - H: a maple leaf comes down with the camera and lands on the water beside the Boy's reflection on
 *     beat 319 (177.527); its rings spread through him
 *   - I2: dust in the room's light, lifted by the box, settles from the beat he lets go (180.305)
 *   - J, J2: a soft halo round each lamp of the avenue, the rain lit as it falls through it (and the
 *     splashes on the path kept off him and her)
 *   D 147.527  gate         cam_d (d_a -> d_b) inter2: out of the white the camera tilts down from the
 *                           sky over the gate to the plaza (149.75); he stands with his suitcase, looks
 *                           up (149.2), walks in (150.87); families arrive, volunteers wave
 *   E 151.97   ginkgo ride  cam_e (e_a -> e_b) the three on bicycles under the ginkgos, side view
 *                           tracking right; leaves on the beats (code)
 *     156.42   ride, close  cam_e2 (e2_a -> e2_b) the glasses one catches up (158.0); the gust (159.46),
 *                           the leaf caught (160.15), shown to them (160.86)
 *   F 162.79   departure    cam_f (f_a -> f_b) LRC 37, departure motif 4: down the avenue at golden hour
 *                           he walks away from us into the light, a step a beat
 *   G 168.61   dorm night   cam_g (g_a -> g_b) LRC 38: the three round the hotpot, the guitar; the phone
 *                           on the table lights (169.10), he looks down at it (169.3)
 *     169.74   the call     cam_g2 (g2_a) insert from above: the phone buzzing, Grandma's small
 *                           portrait, his hand beside it
 *     170.58   silenced     cam_g3 (g_b -> g3_b) a small smile; his thumb on the button (171.1), dark on
 *                           the hit (171.41); he turns back laughing with them (171.97)
 *     172.526  dark screen  cam_g4 (g4_a) insert: the phone dark on the table
 *   H 173.37   lake         cam_h (h_a -> h_b) LRC 39: the bench in the lamp's pool, the two share
 *                           earphones, she leans on his shoulder (175.85); the camera tilts down onto the
 *                           water (176.05 to 177.55), where beside their reflections the Boy sits (only
 *                           in the water)
 *   I 178.09   sketchbook   cam_i (i_a -> i_b) LRC 40: from above, the crayon drawings; his hands fold
 *                           the book shut (178.75 to 179.62)
 *     179.98   under bed    cam_i2 (i2_a -> i2_b) his hand pushes the box under the bed into the dark,
 *                           lets go (180.3)
 *   J 180.93   rain         cam_j (j_a -> j_b) LRC 42: the Girl walks away under her umbrella down the
 *                           wet avenue, slows, half turns her head (183.2), walks on (184.35); he stands,
 *                           his head going down; rain (code)
 *     184.74   rain, close  cam_j2 (j2_a -> j2_b) his face in profile in the rain, eyes shut (186.14);
 *                           her umbrella going into the grey; rain (code)
 *   K 187.05   job fair     cam_k (k_a -> k_b) LRC 43: a hall packed with a living crowd; the crowd surges
 *                           on the hits and he staggers (187.52, 189.19); rejection panels stack up
 *                           (code: 188.35, 189.19, 189.75, 190.58), a red mark each
 *   L 191.46   library      cam_l1 (l1_a) LRC 44: the night reading room, ten readers at work
 *     192.80   later        cam_l2 (l2_a) four readers left, the clock on
 *     193.63   later still  cam_l3 (l3_a) two left, she packs up
 *     195.02   alone        cam_l4 (l4_a -> l4_b) him alone under the last lamp; he looks up (195.3)
 *   M 196.95   mirror       cam_m (m_a -> m_b) LRC 45, redesigned: the washroom from behind him, leaning
 *                           on the basin, head down, the tap running; in the mirror the Boy stands in the
 *                           reflected doorway in his own light; the real doorway at the right is empty.
 *                           Hard cut at 198.64.
 */
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import type {Frame} from '../kit/frame';
import {departure, gate, rideClose, rideWide} from './_cam_campus';
import {G_DARK, darkScreen, dormInsert, dormNight, lake, sketchbook, underBed} from './_cam_night';
import {jobFair, libraryNight, mirror, rainBack, rainFace} from './_cam_late';

export const SPAN: [number, number] = [PART.campus[0], PART.campus[1]];

const SHOTS: Shot[] = [
  {t0: 147.527, draw: gate, name: 'gate'},
  {t0: 151.97, draw: rideWide, name: 'ginkgo ride'},
  {t0: 156.42, draw: rideClose, name: 'ginkgo ride close'},
  {t0: 162.79, draw: departure, name: 'departure'},
  {t0: 168.61, draw: dormNight, name: 'dorm night'},
  {t0: 169.74, draw: dormInsert, name: 'the call'},
  {t0: 170.58, draw: dormNight, name: 'dorm night, silenced'},
  {t0: G_DARK, draw: darkScreen, name: 'the dark screen'},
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
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
