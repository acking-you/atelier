// A grey winter morning with frost: bare trees, frosted paddies and grass, low mist, chimney smoke.
//   node tools/still.mjs --proof world_winter --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_winter.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, mixLight} from '../kit/light';
import {clouds, grass, grove, hedge, meadow, paddies, range, sky, smoke, tree, village, world, mist} from '../kit/world';

export function draw(F: Frame): void {
  F.light = mixLight(LIGHTS.winter, LIGHTS.overcast, 0.55);
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 520, g: 400, season: 'winter', wind: 0.15});
  sky(F);
  clouds(F, {p: 0.05, kind: 'stratus', n: 6, y0: 150, y1: 470, seed: 21, dark: 0.3, size: 1.4});
  range(F, 0.09, {height: 200, seed: 8, mist: 0.8});
  range(F, 0.15, {height: 90, seed: 9, scale: 0.5, mist: 0.8});
  const ch = village(F, 0.3, {seed: 11, x0: 900, x1: 1900, trees: 0.6});
  F.layer(0.3, () => ch.forEach(([x, y], i) => smoke(F, x, y, {h: 160, w: 6, alpha: 0.45, seed: i})));
  paddies(F, {p0: 0.3, p1: 1.4, frost: 0.9, seed: 4, mist: 0.6, flood: 0.25});
  grove(F, 0.32, {p1: 0.45, kinds: ['broadleaf', 'poplar'], h: [180, 320], density: 0.7, seed: 12, x0: -2500, x1: 700});
  mist(F, 0.42, {h: 70, alpha: 0.5, seed: 4});
  F.layer(0.75, () => {
    tree(F, 1400, 520 + 400 * 0.75, {kind: 'poplar', h: 520, seed: 4});
    tree(F, 1560, 520 + 400 * 0.75 + 6, {kind: 'poplar', h: 470, seed: 6});
  });
  F.layer(1.2, () => {
    const top = (x: number) => 905 + 18 * Math.sin(x / 330);
    meadow(F, top, {x0: -800, x1: 3000, frost: 0.8, h: 34, tufts: 0.5, seed: 6});
    hedge(F, 1050, 2100, top(1500) + 10, {h: 80, trimmed: 0.3, frost: 0.7, seed: 3});
    grass(F, -800, 3000, top, {h: 40, density: 1.1, frost: 0.85, seed: 8});
  });
}
