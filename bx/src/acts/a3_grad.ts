/**
 * Part 3, graduation and the parting (198.64 to 216.416): STORYBOARD.md part 3, made as drawn
 * animation: each shot is a clip (bx/art/shots/p4_city.json) animated between key frames
 * (bx/art/spec/p4_city.json); code draws the flash and the caps over them (_cam_grad).
 *
 * Shots (times measured, data/timeline.json; lines by 0-based LRC index) and their clips. Every
 * change is a hard cut on a bar, a line's stamp or a strong onset.
 *   N 198.64   photo        cty_photo (198.64-203.08; cty_photo_a -> cty_photo_b): the lawn by the
 *                           library in bright June: the three friends in gowns gather (the tall one
 *                           hauls the hero in, the small one squeezes in), arms round each other
 *                           (199.75), still for the camera (201.4); the flash: two white frames from
 *                           201.97 (code, declared cuts); they burst out laughing (202.3)
 *     203.08   caps up      cty_caps (cty_caps_a -> cty_caps_b): from low down against the sky, arms
 *                           flung up; their caps (code) rise from their hands and hang and turn
 *     206.42   huddle       cty_huddle (cty_huddle_a -> cty_huddle_b): closer, waist up, bareheaded:
 *                           laughing at the sky, the hair ruffled (207.53), a head on a shoulder
 *                           (208.08), quieter smiles; caps (code) tumbling down in front
 *   O 209.75   parting      cty_part (cty_part_a -> cty_part_b): the street at the gate in late gold,
 *                           from behind him: the taxi drives off right along the near lane, the tall
 *                           one waving from it (210.86); the coach drives off left along the far lane;
 *                           the small one walks away along the far pavement; he waves (210.5)
 *     211.97   his wave     cty_wave (cty_wave_a only): close, in profile: he waves them off, the
 *                           smile fading to wistful
 *     213.08   sunset       cty_sunset (cty_sunset_a only): wide: alone at the subway entrance in the
 *                           low sun, looking back, then to the stairs (213.7)
 *     214.19   the stairs   cty_steps (cty_steps_a -> cty_steps_b): from the top of the stairs behind
 *                           him: a breath, then down the steps one at a time from 214.75, the case
 *                           bumping after him, six steps down by 216.4 (the city part cuts on the bar
 *                           at 216.416 to the platform below)
 */
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import type {Frame} from '../kit/frame';
import {N_FLASH, N_FLASH_END, capsUp, huddle, parting, partingWave, photo, subwayDown} from './_cam_grad';

export const SPAN: [number, number] = [PART.grad[0], PART.grad[1]];

const SHOTS: Shot[] = [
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
