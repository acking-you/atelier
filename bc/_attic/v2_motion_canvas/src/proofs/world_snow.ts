// Snow falling on the village fields: snow on the ground, the trees and the bamboo.
//   node tools/still.mjs --proof world_snow --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_snow.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, mixLight} from '../kit/light';
import {hex} from '../kit/core';
import {bamboo, grove, meadow, paddies, range, sky, smoke, snow, tree, village, world, mist, groundY} from '../kit/world';

export function draw(F: Frame): void {
  F.light = mixLight(LIGHTS.winter, LIGHTS.overcast, 0.7);
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 540, g: 380, season: 'winter', wind: 0.25});
  sky(F);
  range(F, 0.1, {height: 180, seed: 14, mist: 0.9, col: hex('#C8D0DA')});
  paddies(F, {p0: 0.25, p1: 1.5, snow: 1, flood: 0.2, seed: 7, sheen: 0});
  const ch = village(F, 0.32, {seed: 6, x0: 500, x1: 1500, trees: 0.4});
  F.layer(0.32, () => ch.forEach(([x, y], i) => smoke(F, x, y, {h: 130, w: 5, alpha: 0.4, seed: i})));
  grove(F, 0.33, {p1: 0.45, kinds: ['broadleaf', 'poplar'], h: [180, 320], density: 0.6, seed: 4, snow: 0.9});
  mist(F, 0.45, {h: 60, alpha: 0.4, seed: 6});
  F.layer(0.7, () => {
    bamboo(F, 1500, groundY(F, 0.7), {h: 380, n: 16, seed: 7, snow: 0.8});
    tree(F, 420, groundY(F, 0.7), {kind: 'camphor', h: 460, seed: 3, snow: 0.9});
  });
  F.layer(1.2, () => meadow(F, (x) => 930 + 14 * Math.sin(x / 400), {x0: -800, x1: 3000, col: hex('#F2F5F8'), h: 28, tufts: 0.3, frost: 1}));
  snow(F, {density: 1});
}
