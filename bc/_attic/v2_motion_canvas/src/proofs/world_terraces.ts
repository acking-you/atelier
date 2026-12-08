// Terraces: flooded spring paddies climbing a slope, each level's riser in shade, the sky in the water.
//   node tools/still.mjs --proof world_terraces --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_terraces.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {clouds, grove, paddies, range, sky, world} from '../kit/world';

export function draw(F: Frame): void {
  F.light = LIGHTS.morning;
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 430, g: 520, season: 'spring', wind: 0.3});
  sky(F);
  clouds(F, {p: 0.04, kind: 'cumulus', n: 4, y0: 120, y1: 300, size: 0.6, tower: 0.2, seed: 3});
  range(F, 0.08, {height: 260, seed: 21, mist: 0.6});
  range(F, 0.14, {height: 160, seed: 22, rough: 0.5, scale: 0.6, mist: 0.5});
  // the wooded crest the terraces climb to, drawn first: the top terrace hides its foot
  range(F, 0.215, {height: 70, base: -105, seed: 23, rough: 0.6, scale: 0.35, mist: 0.15, lit: 0.7});
  grove(F, 0.215, {p1: 0.23, kinds: ['broadleaf', 'camphor'], h: [120, 200], density: 0.9, seed: 5, y: -100});
  paddies(F, {p0: 0.22, p1: 1.3, season: 'spring', seed: 12, flood: 0.7, plot: 380, curve: 620, tilt: 0.03,
    rise: {z0: 2200, z1: 9800, h: 560}});
}
