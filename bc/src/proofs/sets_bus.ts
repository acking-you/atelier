// The village road with poles and the minibus arriving (stands at t 2.5), opening its door, and
// leaving (t 5.5) into the morning haze.
//   node tools/still.mjs --proof sets_bus --sheet 0:8 --n 8 --tile 320 --out _review/sets_tmp.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {C} from '../kit/sets/paint';
import {roadPoles, villageHouse, villageRoad, busStop} from '../kit/sets/village';
import {bus} from '../kit/sets/vehicles';
import {stopGo} from '../kit/sets/motion';
import {proofField, proofHills, proofSky} from './sets_common';

export function draw(F: Frame): void {
  F.light = LIGHTS.sunrise;
  F.cam = Cam.at(1000, 600, 0.8);
  proofSky(F, 740);
  proofHills(F, 0.15, 700, C('#7C8CA8'), 3, 80);
  proofHills(F, 0.3, 730, C('#6F8A7A'), 5, 50);
  F.layer(0.55, () => {
    proofField(F, 765, 1400, C('#8FA66A'));
    villageHouse(F, -700, 775, {m: 55, seed: 5});
    villageHouse(F, 300, 770, {m: 55, seed: 8, floors: 2});
    villageHouse(F, 1500, 772, {m: 55, seed: 11});
  });
  F.layer(1, () => {
    proofField(F, 860, 1600, C('#86A060'));
    villageRoad(F, -900, 3200, 880, 1080, {seed: 3});
    roadPoles(F, -700, 3200, 900, {seed: 2, gap: 19});
    busStop(F, 1280, 905);
    const mv = stopGo(F.t, {x: 1000, tArrive: 2.5, tLeave: 5.5, v: 900});
    bus(F, mv.x, 960, mv, {kind: 'minibus', door: F.ramp(2.8, 3.3) * (1 - F.ramp(5.0, 5.4)),
      settle: F.t - 2.5, dust: 0.8, luggage: true, passengers: 0.6});
  });
}
