// Vehicles on a road at morning: the coach passing, a bicycle and a scooter, city cars both ways.
//   node tools/still.mjs --proof sets_vehicles --sheet 0.5:3.5 --n 4 --cols 2 --tile 480 --out _review/sets_tmp.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {road} from '../kit/sets/build';
import {bicycle, bus, car, scooter} from '../kit/sets/vehicles';
import {cruise} from '../kit/sets/motion';
import {proofSky} from './sets_common';

export function draw(F: Frame): void {
  F.light = F.t < 2 ? LIGHTS.morning : LIGHTS.night;
  F.cam = Cam.at(960, 600, 0.85);
  proofSky(F, 760);
  F.layer(1, () => {
    const c = F.ctx;
    road(F, c, -600, 2600, 760, 1200, {kind: 'asphalt', lines: true, seed: 2});
    const co = cruise(F.t, -800, 500);
    bus(F, co.x, 860, co, {kind: 'coach', passengers: 0.7});
    const ca = cruise(F.t, 2400, -700);
    car(F, ca.x, 940, ca, {dir: -1, kind: 'taxi'});
    const cb = cruise(F.t, 300, 400);
    car(F, cb.x, 1000, cb, {kind: 'hatch', seed: 4});
    bicycle(F, 700 + F.t * 260, 1080, {dist: F.t * 260, basket: true});
    scooter(F, 1500, 1060, {seed: 3});
  });
}
