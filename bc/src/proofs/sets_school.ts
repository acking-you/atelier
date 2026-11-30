// School building and playground: day (t < 5), sunset (5..10) with the building's shadow and
// windows sliding open from t 6.
//   node tools/still.mjs --proof sets_school --t 2 --scale 0.5 --out _review/sets_school_day.jpg
//   node tools/still.mjs --proof sets_school --t 8 --scale 0.5 --out _review/sets_school_sunset.jpg
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {clamp, rnd, smooth} from '../kit/core';
import {C} from '../kit/sets/paint';
import {road} from '../kit/sets/build';
import {castShadow, flagpole, hoop, playground, schoolGate, teachingBuilding} from '../kit/sets/school';
import {proofHills, proofSky} from './sets_common';

export function draw(F: Frame): void {
  const sunset = F.t >= 5;
  F.light = sunset ? LIGHTS.golden : LIGHTS.morning;
  F.cam = Cam.at(960, 520, 0.9);
  proofSky(F, 700);
  proofHills(F, 0.25, 700, C('#7C8CA8'), 4, 60);
  F.layer(0.7, () => {
    const c = F.ctx;
    road(F, c, -900, 3200, 720, 900, {kind: 'concrete', m: 70, seed: 2});
    const b = teachingBuilding(F, -60, 720, {m: 40,
      open: (i, j) => smooth(clamp((F.t - 6 - rnd(i * 5 + j, 3) * 1.5) / 0.5))});
    if (sunset) castShadow(F, c, b.shadow(900, -1), 30);
  });
  F.layer(1, () => {
    playground(F, -600, 2600, 800, 1060);
    hoop(F, 200, 900, {dir: 1});
    hoop(F, 1700, 900, {dir: -1});
    flagpole(F, 1150, 810, {m: 70});
    schoolGate(F, -260, 860, {open: 0.7});
  });
}
