// Village houses at dawn (t < 5) and on New Year's night (t >= 5, lanterns lit).
//   node tools/still.mjs --proof sets_village --t 2 --scale 1 --out _review/sets_village_dawn.png
//   node tools/still.mjs --proof sets_village --t 7 --scale 1 --out _review/sets_village_night.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {W, H, css, mix} from '../kit/core';
import {C, face, faceW, surf} from '../kit/sets/paint';
import {courtyardGate, roadPoles, stoneSeat, villageHouse, villageRoad, busStop} from '../kit/sets/village';
import {proofSky, proofHills, proofField} from './sets_common';

export function draw(F: Frame): void {
  const night = F.t >= 5;
  F.light = night ? LIGHTS.night : LIGHTS.dawn;
  F.cam = Cam.at(1000, 610, 0.78);
  proofSky(F);
  proofHills(F, 0.18, 690, C('#7C8CA8'), 3);
  proofHills(F, 0.32, 720, C('#6F8A7A'), 5);
  const ny = night ? 1 : 0;
  F.layer(0.55, () => {
    proofField(F, 760, 1400, C('#8FA66A'));
    villageHouse(F, -1150, 772, {m: 55, seed: 5, newYear: ny});
    villageHouse(F, -260, 768, {m: 55, seed: 8, floors: 2, newYear: ny});
    villageHouse(F, 520, 775, {m: 55, seed: 2, floors: 1, roof: 'tile', newYear: ny});
    villageHouse(F, 1180, 770, {m: 55, seed: 11, newYear: ny});
    villageHouse(F, 2010, 772, {m: 55, seed: 14, floors: 2, newYear: ny});
  });
  F.layer(1, () => {
    proofField(F, 860, 1600, C('#86A060'));
    villageHouse(F, 60, 870, {seed: 3, bays: 3, roof: 'tile', newYear: ny,
      lit: night ? (i, j) => (j === 1 ? 1 : i === 0 ? 1 : 0) : 0.5});
    courtyardGate(F, 1500, 870, {newYear: ny, wallL: 3.2, seed: 4});
    villageRoad(F, -900, 3000, 870, 1080, {seed: 3, wet: 0.25});
    stoneSeat(F, 2400, 905);
    busStop(F, 2150, 960);
    roadPoles(F, -700, 3200, 1040, {seed: 2, gap: 21});
  });
}
