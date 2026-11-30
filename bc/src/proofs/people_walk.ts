// Walk and run strips: the Boy (8) and the Man (26), camera tracking, ground ticks to judge foot slide.
// node tools/still.mjs --proof people_walk --sheet 0:2.22 --n 8 --cols 8 --tile 240 --out _review/people_walk.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad} from '../kit/core';
import {person} from '../kit/people/figure';
import {hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {gaitAt} from '../kit/people/motion';

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.93, 0.9, 0.84], [0.86, 0.84, 0.78]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  // four bands, one gait each: Boy walk, Boy run, Man walk, Man run
  const rows: Array<[number, number]> = [[8, 150], [8, 520], [26, 190], [26, 640]];
  rows.forEach(([age, v], i) => {
    const s = hero(age, {hat: false});
    const h = 230;
    const yG = i * 270 + 255;
    const g = gaitAt(F.t, {t0: 0, x0: 0, h, heads: s.heads, speed: v, onBeat: true});
    const ox = 960 - g.x;
    F.screen(() => {
      const c = F.ctx;
      c.fillStyle = css([0.78, 0.74, 0.66]);
      c.fillRect(0, yG, W, 10);
      c.fillStyle = css([0.4, 0.36, 0.3]);
      const k0 = Math.floor(-ox / 40) - 1;
      for (let k = k0; k < k0 + 52; k++) c.fillRect(ox + k * 40, yG, 2, 10);
      c.save();
      c.beginPath();
      c.rect(0, yG - 262, W, 272);
      c.clip();
      c.translate(ox, 0);
      person(F, s, {x: g.x, y: yG, h, view: 'side', facing: 1, pose: g.pose, sway: g.sway, t: F.t,
        face: g.run > 0.5 ? FACES.laugh : FACES.smile});
      c.restore();
    });
  });
}
