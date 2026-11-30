// The shoulder ride for the fireworks (worker vil): _vil_kit shoulderRide in a few views and seats.
//   node tools/still.mjs --proof vil_ride --t 1 --scale 0.6 --out _review/vil_ride.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, vgrad} from '../kit/core';
import {DAD, FACES, hero, idle, lookUp, over, shouldersRider} from '../kit/people';
import {shoulderRide} from '../acts/_vil_kit';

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
  const hD = 520;
  const hB = boy.h * (hD / DAD.h);
  const legs = {lH: 0.6, rH: 0.6, lK: 0.7, rK: 0.7, lW: 0.65, rW: 0.65};
  const v = (x: number, yaw: number, back: number, up: number, wonder: number, leg = 1) =>
    shoulderRide(F, DAD, {x, y: 1000, h: hD, yaw, pose: over(idle(t, 4), lookUp(0.4)), face: FACES.smile, t}, boy,
      {h: hB, yaw, pose: over(shouldersRider(t, wonder), legs, leg), face: FACES.wonder, t}, {back, up});
  F.layer(1, () => {
    v(200, 0.5, 1.0, 0.4, 0.3);
    v(560, 0.5, 1.0, 0.7, 0.3);
    v(920, 0.5, 1.0, 0.7, 1);
    v(1280, 0.8, 1.0, 0.6, 1);
    v(1660, 0.3, 1.0, 0.6, 0.3);
  });
}
