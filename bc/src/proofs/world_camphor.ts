// The village entrance under the great camphor tree, one composition in four seasons: t in [0, 1)
// summer, [1, 2) autumn, [2, 3) winter (snow), [3, 4) spring (blossom), as the storyboard turns them.
//   node tools/still.mjs --proof world_camphor --sheet 0:4 --n 4 --cols 2 --tile 480 --out _review/world_camphor.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {hex} from '../kit/core';
import {bamboo, clouds, grove, hills, paddies, range, sky, tree, world, type Season} from '../kit/world';

const SEASONS: Season[] = ['summer', 'autumn', 'winter', 'spring'];

export function draw(F: Frame): void {
  const i = Math.max(0, Math.min(3, Math.floor(F.t)));
  const season = SEASONS[i];
  F.light = [LIGHTS.afternoon, LIGHTS.autumn, LIGHTS.winter, LIGHTS.spring][i];
  world(F, {hor: 560, g: 380, season, wind: 0.4});
  F.cam = Cam.at(960, 540, 1);
  sky(F);
  clouds(F, {p: 0.05, kind: 'cumulus', n: 3, y0: 300, y1: 420, size: 0.8, tower: i === 0 ? 0.6 : 0.2, seed: 5,
    dark: i === 2 ? 0.4 : 0});
  range(F, 0.12, {height: 170, seed: 4, mist: 0.5});
  hills(F, 0.25, {height: 110, seed: 6});
  grove(F, 0.35, {kinds: ['broadleaf', 'camphor'], h: [380, 560], density: 0.5, seed: 2, snow: i === 2 ? 0.8 : 0});
  paddies(F, {p0: 0.35, p1: 1.4, seed: 3, frost: i === 2 ? 0.8 : 0});
  F.layer(0.6, () => bamboo(F, 1650, 560 + 380 * 0.6, {h: 330, n: 10, seed: 4, snow: i === 2 ? 0.7 : 0}));
  F.layer(1, () => {
    tree(F, 640, 905, {kind: 'camphor', h: 640, seed: 3, snow: i === 2 ? 0.8 : 0});
    tree(F, 1240, 900, {kind: 'broadleaf', h: 300, seed: 5, snow: i === 2 ? 0.8 : 0});
  });
  void hex;
}
