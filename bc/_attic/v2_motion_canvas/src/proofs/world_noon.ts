// Noon on the grassy hill above the paddies, towering cumulus, cloud shadows sliding over the land.
//   node tools/still.mjs --proof world_noon --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_noon.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {
  butterflies, cloudShadows, clouds, grove, meadow, paddies, range, sky, tree, village, wildflowers, world, hills, bush,
} from '../kit/world';

export function draw(F: Frame): void {
  F.light = LIGHTS.noon;
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 470, g: 540, season: 'summer', wind: 0.6, gust: 0.8});
  sky(F);
  clouds(F, {p: 0.035, kind: 'cumulus', n: 3, y0: 170, y1: 240, size: 0.45, tower: 0.3, seed: 5, alpha: 0.9});
  clouds(F, {p: 0.05, kind: 'cumulus', n: 3, y0: 430, y1: 455, size: 0.75, tower: 0.95, seed: 11, period: 2600});
  range(F, 0.07, {height: 170, seed: 6, mist: 0.5});
  range(F, 0.11, {height: 110, seed: 7, rough: 0.4, scale: 0.6, mist: 0.5});
  hills(F, 0.17, {height: 70, seed: 8, trees: 0.9, scale: 0.7});
  village(F, 0.24, {seed: 3, x0: 300, x1: 1100, trees: 0.8});
  paddies(F, {p0: 0.2, p1: 1.1, seed: 5, flood: 0.12, ditch: 3400, curve: 220});
  grove(F, 0.22, {p1: 0.3, kinds: ['broadleaf', 'camphor'], h: [180, 300], density: 0.6, seed: 2, x0: -1800, x1: 500});
  grove(F, 0.35, {p1: 0.5, kinds: ['camphor', 'broadleaf', 'poplar'], h: [260, 420], density: 0.45, seed: 6, x0: 2200, x1: 4200});
  cloudShadows(F, {y0: 440, y1: 1000, a: 0.3, scale: 1.2, seed: 2});
  // the hill: a slope rising to the right, its crest against the sky
  F.layer(1, () => {
    const top = (x: number) => 990 - 300 * Math.pow(Math.max(0, Math.min(1, (x + 100) / 2300)), 0.8) +
      14 * Math.sin(x / 210);
    meadow(F, top, {x0: -400, x1: 2600, h: 46, flowers: 0.5, tufts: 0.7, seed: 3});
    bush(F, 1650, top(1650) + 30, {w: 190, h: 120, seed: 2});
    tree(F, 1880, top(1880) + 26, {kind: 'broadleaf', h: 420, seed: 7});
    wildflowers(F, 300, 1500, (x) => top(x) + 40, {h: 40, density: 0.5, seed: 4});
    butterflies(F, {region: [500, 720, 1400, 880], n: 3, size: 16});
  });
}
