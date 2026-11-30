// The child self in his own light: on a dark subway platform, a normal Boy beside the memory one.
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad} from '../kit/core';
import {person} from '../kit/people/figure';
import {BOY, hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {idle, over} from '../kit/people';
import {holdHat} from '../kit/people/actions';

export function draw(F: Frame): void {
  F.light = LIGHTS.night;
  F.post.grain = 0;
  F.post.letterbox = 1;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.05, 0.07, 0.12], [0.1, 0.13, 0.2], [0.07, 0.08, 0.12]]);
    F.ctx.fillRect(0, 0, W, H);
    F.ctx.fillStyle = css([0.12, 0.15, 0.22]);
    F.ctx.fillRect(0, 860, W, 220);
  });
  F.layer(1, () => {
    person(F, BOY, {x: 560, y: 860, h: 470, yaw: 0.4, pose: idle(F.t, 1), face: FACES.neutral, t: F.t});
    person(F, BOY, {x: 1150, y: 860, h: 470, yaw: -0.4, pose: over(idle(F.t, 2), holdHat(), 0),
      face: FACES.smile, t: F.t, selfLight: 1});
    person(F, hero(26), {x: 1620, y: 860, h: 600, yaw: -0.6, pose: idle(F.t, 3), face: FACES.tired, t: F.t});
  });
}
