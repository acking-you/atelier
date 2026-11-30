// The shoulder ride turning (_vil_kit shoulderRide): front, three-quarter both ways, near profile,
// the film's own angle (0.5) in the middle; the top row with the arms flung up, the bottom row calm.
//   node tools/still.mjs --proof vil_ride --t 1 --scale 0.6 --out _review/vil_ride.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, vgrad} from '../kit/core';
import {DAD, FACES, hero, idle, lookUp, over, shouldersRider} from '../kit/people';
import {shoulderRide} from '../acts/_vil_kit';

const YAWS = [-1.45, -0.8, 0, 0.5, 0.9, 1.45];

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  const t = F.t;
  const boy = hero(8.3, {costume: 'winter'});
  const hD = 330;
  F.layer(1, () => {
    [[1, 520], [0.25, 1060]].forEach(([wonder, y]) => {
      YAWS.forEach((yaw, i) => {
        shoulderRide(F, DAD, {x: 170 + i * 316, y, h: hD, yaw, pose: over(idle(t, 4), lookUp(0.4)), face: FACES.smile, t},
          boy, {h: boy.h * (hD / DAD.h), pose: shouldersRider(t, wonder), face: FACES.wonder, t});
      });
    });
  });
}
