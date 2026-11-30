// The model sheet: every character in front, three-quarter, side and back views.
// node tools/still.mjs --proof people_sheet --t 1 --scale 0.5 --out _review/people_sheet.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad} from '../kit/core';
import {Spec, person} from '../kit/people/figure';
import {DAD, GIRL, GRANDMA, MOM, ROOMMATE_GLASSES, ROOMMATE_TALL, hero, pal} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {idle} from '../kit/people/actions';
import type {View} from '../kit/people/rig';

const VIEWS: Array<[View, number]> = [['front', 1], ['threeQ', 1], ['side', 1], ['back', 1]];
const SHOW: Array<[View, number]> = [['front', 1], ['threeQ', 1], ['back', 1]];

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  const top: Spec[] = [hero(8, {hat: true}), hero(8, {costume: 'winter'}), hero(14), hero(17), hero(20),
    hero(21, {costume: 'gown'}), hero(26)];
  const bottom: Spec[] = [GRANDMA, MOM, DAD, pal(15), ROOMMATE_TALL, ROOMMATE_GLASSES, GIRL];
  const rowsY = [520, 1040];
  [top, bottom].forEach((row, r) => {
    const k = 0.66;
    row.forEach((s, j) => {
      SHOW.forEach(([v, f], i) => {
        const x = 62 + j * 274 + i * 78;
        F.layer(1, () => person(F, s, {x, y: rowsY[r], h: s.h * k, view: v, facing: f, face: FACES.smile,
          pose: idle(F.t, s.seed), t: F.t, blinks: false}));
      });
    });
  });
  void VIEWS;
  F.screen(() => {
    F.ctx.fillStyle = css([0.55, 0.5, 0.45], 0.4);
    F.ctx.fillRect(0, 520, W, 3);
    F.ctx.fillRect(0, 1040, W, 3);
  });
}
