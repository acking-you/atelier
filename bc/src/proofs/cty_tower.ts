// One city tower at night at three distances (t 0..1 close on a window, 1..2 a few floors, 2..3 the
// whole tower with its neighbours).
//   node tools/still.mjs --proof cty_tower --sheet 0.5:2.5 --n 3 --cols 3 --tile 480 --out _review/cty_tw.jpg
import {Cam, Frame} from '../kit/frame';
import {skyline, tower} from '../kit/sets/city';
import {sky, world} from '../kit/world';
import {CITY_NIGHT} from '../acts/_cty_common';

export function draw(F: Frame): void {
  F.light = CITY_NIGHT;
  world(F, {hor: 700});
  const k = Math.floor(F.t);
  const zoom = [2.6, 0.8, 0.14][Math.min(2, k)];
  F.cam = Cam.at(1500, -9000, zoom);
  sky(F);
  F.layer(1, () => {
    skyline(F, -6000, -200, 0, {m: 100, seed: 5, floors: 30, lit: 0.8, gap: 8});
    tower(F, 0, 0, {m: 100, seed: 2, floors: 34, cols: 13, kind: 'glass', lit: 0.85, warm: 0, dim: 0.05, fig: 1});
    skyline(F, 3800, 9000, 0, {m: 100, seed: 6, floors: 30, lit: 0.8, gap: 8});
  });
}
