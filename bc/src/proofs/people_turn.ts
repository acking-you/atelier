// Heads and shoulders through the whole turn (front, three-quarter, side, three-quarter back, back),
// two characters per sheet; --t picks the set. Bowed heads seen from behind are in people_rows.
// node tools/still.mjs --proof people_turn --t 0.5 --scale 0.5 --out _review/people_turn.jpg
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W} from '../kit/core';
import {Spec, person} from '../kit/people/figure';
import {DAD, GIRL, GRANDMA, MOM, ROOMMATE_GLASSES, ROOMMATE_TALL, hero, pal} from '../kit/people/cast';
import {idle} from '../kit/people/actions';
import {FACES} from '../kit/people/face';

const YAWS = [0, 0.25, 0.5, 0.62, 0.75, 0.88, 1].map((k) => k * Math.PI);
const SETS: Spec[][] = [
  [hero(8, {hat: true}), hero(14)],
  [hero(20), hero(26)],
  [GRANDMA, MOM],
  [DAD, GIRL],
  [pal(15), ROOMMATE_TALL],
  [ROOMMATE_GLASSES, hero(8)],
];

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.letterbox = 0;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.cam = new Cam();
  F.screen(() => {
    F.ctx.fillStyle = '#E8E4DA';
    F.ctx.fillRect(0, 0, W, H);
  });
  const set = SETS[Math.min(SETS.length - 1, Math.floor(F.t))];
  F.layer(1, () => {
    set.forEach((s, r) => {
      const y = r === 0 ? 470 : 1010;
      YAWS.forEach((yaw, i) => {
        const x = 150 + i * 232;
        person(F, s, {x, y, h: 400 * s.h / 360, yaw, pose: idle(1, s.seed), face: FACES.smile, t: 1, blinks: false});
      });
    });
  });
}

