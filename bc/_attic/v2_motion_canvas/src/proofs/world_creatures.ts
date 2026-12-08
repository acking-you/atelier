// Dragonflies hovering and darting over the paddies, a flock crossing, butterflies on the bank.
//   node tools/still.mjs --proof world_creatures --sheet 1:4 --n 4 --cols 2 --tile 480 --out _review/world_creatures.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {hex} from '../kit/core';
import {birds, butterflies, clouds, dragonflies, fieldRidge, grass, paddies, range, sky, world} from '../kit/world';

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 470, g: 420, season: 'summer', wind: 0.4});
  sky(F);
  clouds(F, {p: 0.05, kind: 'cumulus', n: 4, y0: 330, y1: 420, size: 0.9, tower: 0.6, seed: 3});
  F.layer(0.04, () => birds(F, {from: [-300, 300], to: [2300, 160], t0: 0, dur: 6, n: 9, size: 44, spread: 260}));
  range(F, 0.09, {height: 160, seed: 2, mist: 0.4});
  paddies(F, {p0: 0.25, p1: 1.6, seed: 2, flood: 0.15});
  F.layer(1.25, () => {
    const top = fieldRidge(F, -900, 3200, 880, {h: 90, path: 0.6, seed: 3});
    grass(F, -900, 3200, top, {h: 54, density: 1.2, flowers: 0.5, seed: 4});
    butterflies(F, {region: [200, 760, 1000, 860], n: 3, size: 30});
  });
  F.layer(1.2, () => dragonflies(F, {region: [150, 600, 1750, 820], n: 5, size: 80, col: hex('#D0462E')}));
}
