// The ending: on the far ridge at sunrise a small figure waves, the light takes him (a gold bloom),
// dragonflies lift where he was. The figure here is a stand-in shape (the people kit draws the Boy).
//   node tools/still.mjs --proof world_bloom --sheet 0.5:5.5 --n 4 --cols 2 --tile 480 --out _review/world_bloom.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {css, hex} from '../kit/core';
import {dragonflies, goldBloom, groundY, gX, paddies, range, sky, world, mist, godRays} from '../kit/world';

export function draw(F: Frame): void {
  F.light = LIGHTS.sunrise;
  F.cam = Cam.at(960, 540, 1);
  world(F, {hor: 500, g: 420, season: 'summer', wind: 0.3});
  sky(F);
  range(F, 0.08, {height: 240, seed: 1, mist: 0.7});
  range(F, 0.14, {height: 110, seed: 2, scale: 0.6, mist: 0.7});
  paddies(F, {p0: 0.3, p1: 1.7, flood: 0.3, mist: 0.6, path: {X: 1180, w: 70, bend: 120}});
  mist(F, 0.36, {h: 60, alpha: 0.4});
  const p = 0.5;
  const X = 1180 + 0;
  const [fx, fy] = F.lcam(p).toScreen(gX(X, p), groundY(F, p));
  if (F.t < 3) {
    F.layer(p, () => {
      const c = F.ctx;
      c.fillStyle = css(F.tone(hex('#3A3040'), p, 0.3));
      c.beginPath();
      c.ellipse(gX(X, p), groundY(F, p) - 60 * p, 14 * p * 2, 60 * p, 0, 0, Math.PI * 2);
      c.fill();
    });
  }
  godRays(F, {a: 0.3});
  goldBloom(F, fx, fy - 30, {t0: 1.2, t1: 3, r: 120, hold: 2});
  F.layer(p, () => dragonflies(F, {region: [gX(X, p) - 300, groundY(F, p) - 300, gX(X, p) + 300, groundY(F, p) - 60], n: 8,
    lift: {t0: 2.8, x: gX(X, p), y: groundY(F, p) - 40}, size: 26}));
}
