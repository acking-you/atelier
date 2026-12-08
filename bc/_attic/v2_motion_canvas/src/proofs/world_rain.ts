// Grey rain on a path between trees: three depths of rain, splashes, the wet ground mirroring.
//   node tools/still.mjs --proof world_rain --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_rain.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {hex} from '../kit/core';
import {clouds, ground, hedge, mist, path, rain, sky, tree, wetGround, world, groundY} from '../kit/world';

export function draw(F: Frame): void {
  F.light = LIGHTS.rain;
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 560, g: 420, season: 'summer', wind: 0.45});
  sky(F);
  clouds(F, {p: 0.04, kind: 'stratus', n: 7, y0: 100, y1: 500, size: 1.6, dark: 0.7, seed: 3});
  ground(F, 0.04, 8, {col: hex('#5E7A52')});
  path(F, [[960, 0.25], [990, 0.5], [940, 0.9], [960, 1.6]], 260, {col: hex('#8C8A86')});
  const rows: Array<[number, number]> = [[0.26, 3], [0.33, 5], [0.42, 7], [0.55, 9], [0.74, 11], [1.02, 13]];
  for (const [p, sd] of rows) {
    F.layer(p, () => {
      for (const side of [-1, 1]) {
        const X = 960 + side * (560 + 60 * Math.sin(sd));
        tree(F, 960 + (X - 960) * p, groundY(F, p), {kind: 'broadleaf', h: (400 + 40 * Math.sin(sd * 3)) * p,
          seed: sd + (side > 0 ? 1 : 0), lit: 0.6});
      }
    });
  }
  F.layer(0.9, () => hedge(F, -600, 400, groundY(F, 0.9), {h: 70, trimmed: 0.9, seed: 2}));
  mist(F, 0.32, {h: 140, alpha: 0.55, seed: 5});
  wetGround(F, groundY(F, 0.55), {alpha: 0.22, blur: 3});
  rain(F, {density: 1, splash: {y0: groundY(F, 0.6), y1: 1000}});
}
