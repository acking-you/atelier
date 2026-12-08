// 大黄 the dog in every act, and the cat on its sill.
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad} from '../kit/core';
import {DogAct, cat, dog} from '../kit/people/animals';

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
    F.ctx.fillStyle = css([0.6, 0.55, 0.5], 0.5);
    F.ctx.fillRect(0, 470, W, 3);
    F.ctx.fillRect(0, 960, W, 3);
    F.ctx.fillStyle = css([0.72, 0.64, 0.55]);
    F.ctx.fillRect(1180, 820, 700, 26);
  });
  const acts: DogAct[] = ['stand', 'walk', 'trot', 'run', 'sit', 'lie', 'bark'];
  F.layer(1, () => {
    acts.forEach((a, i) => dog(F, {x: 200 + (i % 4) * 420, y: i < 4 ? 470 : 960, h: 230, facing: 1,
      act: a, t: F.t + i * 0.13, wag: 0.8}));
  });
  F.layer(1, () => {
    F.ctx.save();
    F.ctx.translate(0, 0);
    cat(F, {x: 1330, y: 820, h: 170, facing: 1, t: F.t, act: 'sit', look: 1});
    cat(F, {x: 1560, y: 820, h: 170, facing: -1, t: F.t, act: 'loaf', look: 0.6});
    cat(F, {x: 1700, y: 820, h: 170, facing: 1, t: F.t, act: 'lie', look: 0});
    F.ctx.restore();
  });
}
