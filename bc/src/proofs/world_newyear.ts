// New Year's night: fireworks over the rooftops, their light on the roofs, smoke drifting.
//   node tools/still.mjs --proof world_newyear --sheet 1.2:4.2 --n 4 --cols 2 --tile 480 --out _review/world_newyear.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {hex} from '../kit/core';
import {fireLight, fireworks, range, sky, smoke, village, world, type Burst} from '../kit/world';

const BURSTS: Burst[] = [
  {t: 0.6, x: 700, y: 360, r: 200, col: hex('#FF5A48'), col2: hex('#FFC46A')},
  {t: 1.3, x: 1250, y: 300, r: 240, col: hex('#FFD36A'), kind: 'willow'},
  {t: 2.0, x: 980, y: 430, r: 150, col: hex('#7AD2FF'), kind: 'ring'},
  {t: 2.6, x: 430, y: 330, r: 180, col: hex('#C58BFF'), kind: 'crackle'},
  {t: 3.3, x: 1500, y: 400, r: 200, col: hex('#7CF29A'), col2: hex('#FFF3B0')},
  {t: 3.9, x: 860, y: 280, r: 260, col: hex('#FF7FB0'), kind: 'willow'},
];

export function draw(F: Frame): void {
  F.light = LIGHTS.night;
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 700, g: 300, season: 'winter', wind: 0.2});
  sky(F, {stars: 0.5});
  let fl = {col: [1, 1, 1] as const, a: 0} as {col: readonly [number, number, number]; a: number};
  F.layer(0.04, () => {
    fl = fireworks(F, BURSTS);
  });
  range(F, 0.1, {height: 120, seed: 3, mist: 0.3});
  const far = village(F, 0.35, {seed: 4, trees: 0.6, density: 0.8});
  F.layer(0.35, () => far.forEach(([x, y], i) => smoke(F, x, y, {h: 90, w: 4, alpha: 0.25, seed: i})));
  village(F, 0.7, {seed: 9, trees: 0.4, density: 0.9, size: 1.1});
  fireLight(F, fl);
}
