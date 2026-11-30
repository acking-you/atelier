// The city at night: t < 5 three layers of towers, the night street, the overpass in side view
// over the river of car lights; 5 <= t < 10 the overpass in three-quarter view. The draw time of
// each frame is kept in globalThis.__setsMs (read by a perf probe; never drawn into the picture).
//   node tools/still.mjs --proof sets_city --sheet 1:9 --n 4 --cols 2 --tile 480 --out _review/sets_tmp.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {C} from '../kit/sets/paint';
import {lightTrails, nightStreet, overpass, overpass3q, skyline} from '../kit/sets/city';
import {proofSky} from './sets_common';

export function draw(F: Frame): void {
  const t0 = performance.now();
  F.light = LIGHTS.rainNight;
  if (F.t < 5) {
    F.cam = Cam.at(960 + F.t * 30, 560, 1);
    proofSky(F, 700);
    F.layer(0.12, () => skyline(F, -3000, 5000, 700, {m: 11, seed: 1, lit: 0.4, floors: 12, gap: 3}));
    F.layer(0.3, () => skyline(F, -2500, 4500, 730, {m: 18, seed: 2, lit: 0.45, gap: 6, floors: 6}));
    F.layer(0.55, () => {
      skyline(F, -2000, 4000, 770, {m: 26, seed: 3, lit: 0.5, gap: 9, floors: 3});
      nightStreet(F, -2000, 4000, 770, 860, {m: 32, seed: 2});
    });
    F.layer(1, () => {
      lightTrails(F, -600, 2800, 790, 950, {lanes: 6, density: 0.8});
      overpass(F, -200, 2300, 600, {});
    });
  } else {
    F.cam = new Cam();
    proofSky(F, 560);
    F.layer(0.2, () => skyline(F, -3000, 5000, 640, {m: 20, seed: 4, lit: 0.5, floors: 7}));
    F.layer(1, () => overpass3q(F, {}));
  }
  void C;
  (globalThis as unknown as {__setsMs?: number[]}).__setsMs ??= [];
  (globalThis as unknown as {__setsMs: number[]}).__setsMs.push(performance.now() - t0);
}
