// Papers thrown from the school's windows flock up into a blue sky; one flies into the lens (8.2).
//   node tools/still.mjs --proof world_papers --sheet 1.5:7.8 --n 4 --cols 2 --tile 480 --out _review/world_papers.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {css, hex, keys} from '../kit/core';
import {clouds, papers, sky, world} from '../kit/world';

const WINDOWS: Array<[number, number]> = [];
for (let j = 0; j < 4; j++) for (let i = 0; i < 9; i++) WINDOWS.push([380 + i * 150, 620 + j * 110]);

export function draw(F: Frame): void {
  F.light = LIGHTS.noon;
  const rise = keys(F.t, [[2, 0], [8, -700]]);
  F.cam = Cam.at(960, 540 + rise, 1);
  world(F, {hor: 1000, g: 300, season: 'summer', wind: 0.5});
  sky(F);
  clouds(F, {p: 0.05, kind: 'cumulus', n: 4, y0: 600, y1: 900, size: 1.1, tower: 0.7, seed: 4});
  F.layer(1, () => {
    // a stand-in for the school building (the sets kit draws the real one)
    const c = F.ctx;
    c.fillStyle = css(F.tone(hex('#E8E2D6'), 1, 0.8));
    c.fillRect(260, 560, 1400, 700);
    for (const [x, y] of WINDOWS) {
      c.fillStyle = css(F.tone(hex('#5C7FA8'), 1, 0.5));
      c.fillRect(x - 50, y - 36, 100, 72);
    }
  });
  F.layer(1, () => papers(F, {t0: 0.5, from: WINDOWS, n: 320, spread: 3.5, to: [700, -1350], size: 30, lensAt: 8.2}));
}
