/**
 * Part 5, the field: from the village road to the end (288.36 to 337.5), STORYBOARD.md part 5 from
 * 288.36. The Boy runs on into the sunrise and the light takes him; the Man stays, puts on the hat and
 * walks back toward his life. Drawn animation: clips of art/shots/p5_road.json (key frames in
 * art/spec/p5_road.json, road_*); the field is the opening's (road_dawn_b, anchor_field's composition).
 * Bars 289.75 291.97 294.19 296.42 298.64 300.86 303.08 305.31 307.53 309.75 311.97 314.19 316.42
 * 318.64 320.87 323.08 325.31 327.53 329.75 331.97 334.19; LRC 59 @ 288.36, LRC 60 @ 304.04.
 * As built (every change a hard cut):
 *
 *   P 288.36 - 296.42  road_p1 (288.36 - 291.46; road_match -> road_p_m) then road_p2 (291.46 -
 *                      296.42, tail 0.1; road_p_m -> road_p_b): the village road, the run's camera
 *                      going on through the match cut; the Man slows (289.25), stops short of a ridge
 *                      path (290.15), the camera comes to rest with him; bent, hands on his knees,
 *                      heaving; he straightens (293.85) and stands breathing, looking after the Boy,
 *                      the hat in his hand. The Boy turns off onto the path (289.45) and runs away
 *                      along it into the paddies, smaller and smaller
 *   Q 296.42 - 303.08  road_q (tail 0.1; road_q_a -> road_q_b): behind the Man, low, in the field at
 *                      sunrise; he stands breathing, the hat hanging from his hand; down the ridge path
 *                      the Boy runs away toward the sun
 *   R 303.08 - 305.31  road_r (tail 0.1; road_r_a -> road_r_b): the opening's composition: the Boy on
 *                      the path; he stops (304.6)
 *   S 305.31 - 309.75  road_s (tail 0.1; road_s_a -> road_s_b): closer, against the sun: he turns
 *                      (305.6), waves with his whole arm (306.2), both arms up (308.4), turns away (309.2)
 *   T 309.75 - 314.30  road_t (tail 0.1; road_r_b -> road_t_b): the opening's composition: he runs into
 *                      the sun (310.05); the gold bloom takes him (code, 310.95 to 312.4); dragonflies
 *                      lift where he was (code); the band ends on 314.30
 *   U 314.30 - 325.31  road_u1 (314.30 - 319.80; road_u_a -> road_u_m) then road_u2 (319.80 - 325.31,
 *                      tail 0.1; road_u_m -> road_u_b): low in the rice, the sky plain for the caption
 *                      (film/text.ts, from 318.64): the Man looks at the hat, turns it (315.15), lifts it
 *                      (318.0), puts it on on the bar (318.64: too small, it perches), a small smile
 *                      (319.3), looks out (320.6), turns (323.35) and walks off right (323.66)
 *   V 325.31 - 337.5   road_v1 (325.31 - 329.21; road_v_a -> road_v_m) then road_v2 (329.21 - 335.3,
 *                      tail 0.1; road_v_m -> road_v_b): wide, the opening's field: he walks back right
 *                      along the near cross ridge, the hat on; smoke from Grandma's chimney; from 329.5
 *                      the camera tilts up into the sky; black on the last sound (code, 333 to 335.3)
 */
import {Cam, Frame} from '../kit/frame';
import {clamp, rnd, smooth} from '../kit/core';
import {Shot, cutsOf, sequence} from '../film/shots';
import {LAST_SOUND, PART} from '../film/story';
import {clipShot, sprite} from '../kit/art';
import {goldBloom} from '../kit/world';

export const SPAN: [number, number] = [PART.field[0], PART.field[1]];

// ---- T, 309.75 - 314.30: he runs into the sun ------------------------------------------------------------
/** The ridge path in road_r_b (film px): its line, the Boy's feet where he sets off (T_Y0) and its
 *  vanishing point's height (HZ); a figure on it at screen y is SIZE * (y - HZ) tall. */
const PATH_X = 1000;
const HZ = 650;
const T_Y0 = 886;
const SIZE = 1.07;
const T_GO = 310.05;
const BLOOM: [number, number] = [310.95, 312.4];
/** Where his feet are on the path while he runs away (the script's pace: quick, then slowing in depth). */
const tY = (t: number): number => HZ + (T_Y0 - HZ) / (1 + 0.9 * Math.max(0, t - T_GO));
const sunClip = clipShot('road_t');

function intoTheSun(F: Frame): void {
  const t = F.t;
  F.cam = new Cam(960, 540, 1);
  sunClip(F);
  // dragonflies lift from where he went
  const ly = tY(BLOOM[1]) - 6;
  const up = t - (BLOOM[1] - 0.3);
  if (up > 0) {
    F.layer(1, () => {
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2 + rnd(i, 3);
        const r = up * (14 + 10 * rnd(i, 4));
        const x = PATH_X + Math.cos(a) * r * 1.6 + 6 * Math.sin(t * 3 + i);
        const yy = ly - up * (16 + 12 * rnd(i, 5)) + Math.sin(a) * r * 0.4;
        sprite(F, 'dragonfly', Math.floor(t * 15 + i) % 2, x, yy, {s: 0.018 + 0.008 * rnd(i, 6), rot: -0.2,
          alpha: clamp(up / 0.5) * (1 - clamp((up - 2.6) / 1.2))});
      }
    });
  }
  const y = tY(t);
  goldBloom(F, PATH_X, y - SIZE * (y - HZ) * 0.5, {t0: BLOOM[0], t1: BLOOM[1], r: 110, hold: 1.7});
}

// ---- V, 325.31 - 337.5: the walk back, the tilt to the sky, black ---------------------------------------
const walkClip = clipShot('road_v1', 'road_v2');

function walkBack(F: Frame): void {
  walkClip(F);
  F.post.fade = smooth(clamp((F.t - 333) / (LAST_SOUND - 333)));
}

const SHOTS: Shot[] = [
  {t0: 288.36, draw: clipShot('road_p1', 'road_p2'), name: 'the village road'},
  {t0: 296.42, draw: clipShot('road_q'), name: 'behind the man'},
  {t0: 303.08, draw: clipShot('road_r'), name: 'the field'},
  {t0: 305.31, draw: clipShot('road_s'), name: 'the wave'},
  {t0: 309.75, draw: intoTheSun, name: 'into the sun'},
  {t0: 314.3, draw: clipShot('road_u1', 'road_u2'), name: 'the hat'},
  {t0: 325.31, draw: walkBack, name: 'the walk back'},
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
