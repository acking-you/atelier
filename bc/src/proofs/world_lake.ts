// The campus lake at night: the far shore's trees and lamps mirrored, the moon's glint, ripples.
//   node tools/still.mjs --proof world_lake --sheet 2:2 --n 1 --cols 1 --tile 960 --out _review/world_lake.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {css, glow, hex} from '../kit/core';
import {grove, moon, range, sky, water, world, groundY, fireflies} from '../kit/world';

const LAMPS = [270, 800, 1010, 1590]; // along the shore path, unevenly (two close by the bridge)

function shore(G: Frame): void {
  sky(G, {stars: 0.6});
  G.layer(0.04, () => moon(G, 1380, 260, {r: 30}));
  range(G, 0.12, {height: 120, seed: 31, mist: 0.2});
  grove(G, 0.34, {p1: 0.4, kinds: ['broadleaf', 'camphor', 'willow', 'poplar'], h: [160, 440], density: 0.75, seed: 9,
    season: 'summer'});
  G.layer(0.4, () => {
    const y = groundY(G, 0.4);
    const c = G.ctx;
    for (const x of LAMPS) {
      c.fillStyle = css(hex('#1A2036'));
      c.fillRect(x - 2, y - 70, 4, 70);
      c.fillStyle = css(hex('#FFE2A8'));
      c.beginPath();
      c.arc(x, y - 72, 5, 0, Math.PI * 2);
      c.fill();
      glow(c, x, y - 72, 60, hex('#FFC873'), 0.5, 'screen');
    }
  });
}

export function draw(F: Frame): void {
  F.light = LIGHTS.night;
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 560, g: 360, season: 'autumn', wind: 0.15});
  shore(F);
  const yw = groundY(F, 0.4) + 2;
  const mx = F.lcam(0.04).toScreen(1380, 260);
  const lamps = LAMPS.map((x) => {
    const [sx, sy] = F.lcam(0.4).toScreen(x, groundY(F, 0.4) - 72);
    return {x: sx, y: sy, col: hex('#FFC873'), a: 0.9};
  });
  water(F, {y: yw, reflect: shore, glint: {x: mx[0], y: mx[1], col: hex('#DDE6FF'), a: 0.8, w: 14}, lamps, ripple: 0.4});
  F.layer(1, () => fireflies(F, {region: [100, 700, 900, 900], n: 12}));
}
