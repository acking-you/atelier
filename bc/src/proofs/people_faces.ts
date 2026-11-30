// The expression sheet: the main character at 8, 14 and 26 in close-up (three-quarter busts), every named
// face, and below a row of whole figures 200 px tall (the size the brief asks the faces to read at).
// node tools/still.mjs --proof people_faces --t 1 --scale 0.5 --out _review/people_faces.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad} from '../kit/core';
import {person} from '../kit/people/figure';
import {hero} from '../kit/people/cast';
import {FACES, FaceName} from '../kit/people/face';
import {idle} from '../kit/people/actions';
import {bodyOf, solve} from '../kit/people/rig';

const NAMES: FaceName[] = ['neutral', 'smile', 'laugh', 'wistful', 'sad', 'crying', 'surprised', 'tired',
  'determined', 'peaceful'];

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  // busts: the head about 190 px across whatever the age
  [8, 14, 26].forEach((age, r) => {
    const s = hero(age, {hat: false, backpack: false});
    // the head (2 R) about 150 px whatever the age
    const h = (150 / 0.94) * s.heads;
    NAMES.forEach((n, i) => {
      const x = 96 + i * 192;
      const top = 20 + r * 250;
      // the ground line that puts the head centre 125 px below the cell top (from the solved skeleton)
      const pose0 = idle(1.3, 2, 0);
      const head0 = solve(bodyOf(s.heads, h, s.build ?? 1, s.headScale ?? 1), pose0, 0, 0, 0.45).head.y;
      const y = top + 125 - head0;
      F.screen(() => {
        const c = F.ctx;
        c.save();
        c.beginPath();
        c.rect(x - 94, top, 188, 242);
        c.clip();
        person(F, s, {x, y, h, yaw: 0.45, pose: idle(1.3, 2, 0), face: FACES[n], look: [0.3, 0], t: 1.3, blinks: false});
        c.restore();
        if (r === 0) {
          c.fillStyle = css([0.35, 0.3, 0.3]);
          c.font = '18px Menlo, monospace';
          c.fillText(n, x - 50, top + 16);
        }
      });
    });
  });
  // whole figures at 200 px: the Boy, then the Man, every face
  F.screen(() => {
    F.ctx.fillStyle = css([0.6, 0.55, 0.5], 0.4);
    F.ctx.fillRect(0, 1060, W, 3);
  });
  NAMES.forEach((n, i) => {
    const boy = hero(8, {hat: false});
    const man = hero(26);
    F.layer(1, () => {
      person(F, boy, {x: 50 + i * 192, y: 1060, h: 200 * 0.55, yaw: 0.5, pose: idle(1.3, i), face: FACES[n], t: 1.3,
        blinks: false});
      person(F, man, {x: 130 + i * 192, y: 1060, h: 200, yaw: 0.5, pose: idle(1.3, i), face: FACES[n], t: 1.3,
        blinks: false});
    });
  });
}
