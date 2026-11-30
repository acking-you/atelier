// The ginkgo avenue in autumn: gold crowns receding in pairs, leaves falling, a carpet of gold.
//   node tools/still.mjs --proof world_ginkgo --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_ginkgo.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {hex} from '../kit/core';
import {clouds, fallen, ground, groundY, gX, leaves, path, sky, tree, world, godRays} from '../kit/world';

export function draw(F: Frame): void {
  F.light = {...LIGHTS.autumn, sunX: 0.3, sunAlt: 260};
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 520, g: 420, season: 'autumn', wind: 0.35});
  sky(F);
  clouds(F, {p: 0.05, kind: 'cumulus', n: 3, y0: 250, y1: 360, size: 0.7, tower: 0.3, seed: 8});
  ground(F, 0.15, 8, {col: hex('#C9B26A')});
  path(F, [[960, 0.16], [960, 1.8]], 300, {col: hex('#B8AC98'), edge: hex('#E2B43E')});
  fallen(F, {p0: 0.17, p1: 1.8, x0: 300, x1: 1620, n: 1400, kind: 'ginkgo', size: 16});
  const ps = [0.18, 0.22, 0.27, 0.33, 0.41, 0.51, 0.64, 0.8, 1.02, 1.3];
  ps.forEach((p, k) => {
    F.layer(p, () => {
      for (const side of [-1, 1]) {
        const X = 960 + side * 430;
        tree(F, gX(X, p), groundY(F, p), {kind: 'ginkgo', h: 680 * p, seed: k * 2 + (side > 0 ? 1 : 0), gold: 1});
      }
      if (p > 0.45) {
        const y = groundY(F, p);
        leaves(F, {kind: 'ginkgo', n: Math.round(10 * p), from: [gX(600, p), y - 760 * p, gX(1320, p), y - 300 * p],
          ground: y, size: 13 * p + 3, fall: 6, seed: k, beats: p > 0.7 ? [0.4, 1.5] : undefined});
      }
    });
  });
  godRays(F, {a: 0.35});
}
