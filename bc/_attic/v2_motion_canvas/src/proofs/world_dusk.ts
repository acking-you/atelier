// Golden dusk over the paddies: the low sun at the right, rays, birds flying home, chimney smoke.
//   node tools/still.mjs --proof world_dusk --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_dusk.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {
  birds, clouds, fieldRidge, godRays, grass, grove, paddies, range, reeds, sky, smoke, tree, village, world, mist,
  sunFlare,
} from '../kit/world';

export function draw(F: Frame): void {
  F.light = {...LIGHTS.golden, sunX: 0.74, sunAlt: 60};
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 520, g: 400, season: 1.55, wind: 0.4});
  sky(F);
  clouds(F, {p: 0.04, kind: 'cirrus', n: 4, y0: -300, y1: 150, seed: 9});
  clouds(F, {p: 0.05, kind: 'cumulus', n: 4, y0: 250, y1: 380, size: 0.8, tower: 0.2, seed: 13});
  clouds(F, {p: 0.06, kind: 'stratus', n: 4, y0: 420, y1: 490, seed: 5});
  F.layer(0.04, () => birds(F, {from: [1600, 260], to: [200, 330], t0: -6, dur: 20, n: 9, size: 16, spread: 180}));
  range(F, 0.08, {height: 220, seed: 4, mist: 0.6});
  range(F, 0.14, {height: 110, seed: 5, scale: 0.6, mist: 0.6});
  const ch = village(F, 0.28, {seed: 7, x0: 150, x1: 1000, trees: 0.8});
  F.layer(0.28, () => ch.forEach(([x, y], i) => smoke(F, x, y, {h: 150, w: 6, alpha: 0.4, seed: i})));
  paddies(F, {p0: 0.28, p1: 1.6, seed: 9, flood: 0.18, ditch: 2600, mist: 0.3, curve: 200});
  grove(F, 0.3, {p1: 0.4, kinds: ['broadleaf', 'camphor', 'poplar'], h: [160, 300], density: 0.6, seed: 3, x0: 1700, x1: 5000});
  mist(F, 0.4, {h: 50, alpha: 0.3, seed: 2});
  F.layer(0.62, () => tree(F, 420, 520 + 400 * 0.62, {kind: 'camphor', h: 420, seed: 5}));
  F.layer(1.3, () => {
    const top = fieldRidge(F, -900, 3200, 880, {h: 90, path: 0.6, seed: 2, lit: 0.9});
    grass(F, -900, 3200, top, {h: 60, density: 1.3, seeds: 0.4, flowers: 0.2, seed: 5});
    reeds(F, 1300, 1900, top, {h: 150, plumes: 0.8, seed: 3});
  });
  godRays(F, {a: 0.45, n: 12});
  sunFlare(F, {a: 0.5});
}
