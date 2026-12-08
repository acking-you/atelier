// County-town street on the morning of arrival (t < 5: a low sun from the right, long side
// shadows) and at dusk (t >= 5, light boxes and shop light on the pavement).
//   node tools/still.mjs --proof sets_town --t 2 --scale 0.5 --out _review/sets_tmp.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS, Light} from '../kit/light';
import {C} from '../kit/sets/paint';
import {road} from '../kit/sets/build';
import {busStation, townStreet} from '../kit/sets/town';
import {proofHills, proofSky} from './sets_common';

const ARRIVAL: Light = {...LIGHTS.morning, sunX: 0.86, sunAlt: 150, front: 0.45, warm: 0.1};

export function draw(F: Frame): void {
  F.light = F.t < 5 ? ARRIVAL : LIGHTS.dusk;
  F.cam = Cam.at(1100 + F.t * 20, 520, 0.62);
  proofSky(F, 700);
  proofHills(F, 0.15, 700, C('#7C8CA8'), 6, 70);
  F.layer(0.5, () => {
    road(F, F.ctx, -1800, 4200, 700, 1000, {kind: 'tiles', m: 50, seed: 4});
    townStreet(F, -1800, 4200, 700, {m: 50, seed: 9, scooters: 0.06, lamps: false});
  });
  F.layer(1, () => {
    road(F, F.ctx, -1400, 4200, 860, 1500, {kind: 'asphalt', lines: true, seed: 3});
    townStreet(F, -1400, 1500, 860, {seed: 2, trees: [-520, 900], scooters: 0.25});
    busStation(F, 1700, 870);
  });
}
