// The age line: the main character from 8 to 26 in eight steps, side by side on one ground.
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad} from '../kit/core';
import {person} from '../kit/people/figure';
import {hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {idle} from '../kit/people/actions';

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
    F.ctx.fillStyle = css([0.6, 0.55, 0.5], 0.5);
    F.ctx.fillRect(0, 940, W, 3);
  });
  for (let i = 0; i < 8; i++) {
    const age = 8 + (18 * i) / 7;
    const s = hero(age, {backpack: false});
    F.layer(1, () => person(F, s, {x: 150 + i * 232, y: 940, h: s.h * 1.9, yaw: 0.5, pose: idle(F.t, i),
      face: FACES.smile, t: F.t, blinks: false}));
    F.screen(() => {
      F.ctx.fillStyle = css([0.35, 0.3, 0.3]);
      F.ctx.font = '22px Menlo, monospace';
      F.ctx.fillText(age.toFixed(1), 120 + i * 232, 990);
    });
  }
}
