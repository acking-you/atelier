// The opening: misty dawn over the paddies. t < 6 the camera rests on the horizon; from 6 to 12 it
// tilts from the sky down to the horizon, as the film's intro does (t = 6 is the sky view).
//   node tools/still.mjs --proof world_dawn --sheet 3:3 --n 1 --cols 1 --tile 960 --out _review/world_dawn.jpg
//   node tools/still.mjs --proof world_dawn --sheet 6:6 --n 1 --cols 1 --tile 960 --out _review/world_dawn_sky.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {keys} from '../kit/core';
import {
  bamboo, birds, clouds, clover, fieldRidge, grass, grove, paddies, range, sky, smoke, tree, village, wildflowers,
  world, mist,
} from '../kit/world';

export function scene(F: Frame): void {
  world(F, {hor: 500, g: 420, season: 'summer', wind: 0.35});
  sky(F);
  clouds(F, {p: 0.03, kind: 'cirrus', n: 3, y0: -900, y1: -100, seed: 4});
  clouds(F, {p: 0.045, kind: 'cumulus', n: 5, y0: -700, y1: 120, size: 0.9, tower: 0.15, seed: 7});
  clouds(F, {p: 0.05, kind: 'stratus', n: 4, y0: 250, y1: 380, size: 0.8, seed: 2});
  clouds(F, {p: 0.07, kind: 'stratus', n: 4, y0: 400, y1: 470, seed: 3, alpha: 0.8});
  F.layer(0.04, () => birds(F, {from: [300, 300], to: [1500, 180], t0: -4, dur: 22, n: 5, size: 14, spread: 120}));
  range(F, 0.08, {height: 250, seed: 1, mist: 0.75});
  range(F, 0.13, {height: 120, seed: 2, rough: 0.5, scale: 0.6, mist: 0.75});
  range(F, 0.2, {height: 60, seed: 3, rough: 0.3, scale: 0.45, mist: 0.6, lit: 0.6});
  const ch = village(F, 0.3, {seed: 2, x0: 300, x1: 1150, trees: 0.7});
  village(F, 0.3, {seed: 5, x0: -500, x1: 250, trees: 0.8, density: 0.5});
  F.layer(0.3, () => ch.slice(0, 2).forEach(([x, y], i) => smoke(F, x, y, {h: 120, w: 5, alpha: 0.35, seed: i})));
  paddies(F, {p0: 0.3, p1: 1.7, flood: 0.45, ditch: 2300, mist: 0.85});
  // far clumps at the field's edge, to the sides; the middle stays open toward the sun
  grove(F, 0.3, {p1: 0.36, kinds: ['broadleaf', 'camphor'], h: [150, 260], density: 0.8, seed: 4, x0: -2600, x1: -300});
  grove(F, 0.3, {p1: 0.34, kinds: ['broadleaf', 'poplar'], h: [140, 240], density: 0.6, seed: 8, x0: 2700, x1: 4200});
  mist(F, 0.34, {h: 60, alpha: 0.4, seed: 1});
  F.layer(0.48, () => {
    bamboo(F, 1560, 500 + 420 * 0.48, {h: 300, n: 18, seed: 3});
    tree(F, 1700, 500 + 420 * 0.48 + 4, {kind: 'camphor', h: 330, seed: 9});
    bamboo(F, 1860, 500 + 420 * 0.48 + 6, {h: 250, n: 12, seed: 5});
  });
  mist(F, 0.5, {h: 50, alpha: 0.35, seed: 3, x0: -400, x1: 1200});
  F.layer(0.7, () => tree(F, 230, 500 + 420 * 0.7, {kind: 'willow', h: 360, seed: 2}));
  // the ridge path near the camera, with grass, clover and wildflowers
  F.layer(1.35, () => {
    const top = fieldRidge(F, -900, 3200, 860, {h: 90, path: 0.7, seed: 4, lit: 1});
    clover(F, -900, 3200, (x) => top(x) + 14, {h: 18, density: 0.5});
    grass(F, -900, 3200, top, {h: 58, density: 1.2, flowers: 0.5, seed: 2});
    wildflowers(F, -900, 3200, (x) => top(x) + 6, {h: 44, density: 0.3, seed: 9});
  });
}

export function draw(F: Frame): void {
  F.light = LIGHTS.dawn;
  const tilt = F.t < 6 ? 0 : keys(F.t, [[6, -1500], [12, 0]]);
  F.cam = Cam.at(960, 540 + tilt, 1);
  scene(F);
}
