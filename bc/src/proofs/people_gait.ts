// Walk and run strips, one figure per tile: the Boy (8) and the Man (26) side by side, walking (top) and
// running (bottom), the camera tracking each; ground ticks every 40 units show any foot slide.
// node tools/still.mjs --proof people_gait --sheet 0:1.11 --n 12 --cols 6 --tile 320 --out _review/people_gait.jpg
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
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  const cells: Array<[number, number, number, number, number]> = [
    // age, speed, cell x0, ground y, height
    [8, 150, 0, 520, 380], [26, 190, 960, 520, 480], [8, 520, 0, 1060, 380], [26, 640, 960, 1060, 480]];
  for (const [age, v, cx, yG, h] of cells) {
    const s = hero(age, {hat: false, backpack: false});
    const g = gaitAt(F.t, {t0: 0, x0: 0, h, heads: s.heads, speed: v, onBeat: true});
    const ox = cx + 480 - g.x;
    F.screen(() => {
      const c = F.ctx;
      c.save();
      c.beginPath();
      c.rect(cx, yG - 520, 960, 530);
      c.clip();
      c.fillStyle = css([0.78, 0.74, 0.66]);
      c.fillRect(cx, yG, 960, 12);
      c.fillStyle = css([0.4, 0.36, 0.3]);
      const k0 = Math.floor((cx - ox) / 40) - 1;
      for (let k = k0; k < k0 + 26; k++) c.fillRect(ox + k * 40, yG, 3, 12);
      c.translate(ox, 0);
      person(F, s, {x: g.x, y: yG, h, view: 'side', facing: 1, pose: g.pose, sway: g.sway, t: F.t,
        face: g.run > 0.5 ? FACES.laugh : FACES.smile});
      c.restore();
    });
  }
}
