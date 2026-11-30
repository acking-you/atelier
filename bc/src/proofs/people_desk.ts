// Typing at a desk (round 4): typing() alone, with no reach, against a desk top 0.42 T over the seat
// (--t 0.5), and typingAt on a keyboard at the same desk for comparison (--t 1.5). Side views of the
// Man, the 20- and the 14-year-old, and the Man at three-quarter.
// node tools/still.mjs --proof people_desk --times 0.5,1.5 --scale 0.5 --out _tmp/people_desk
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, Pt, W, css} from '../kit/core';
import {person} from '../kit/people/figure';
import {hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {bodyOf} from '../kit/people/rig';
import {typing, typingAt} from '../kit/people/actions';

const CELLS: Array<{age: number; h: number; yaw: number}> = [
  {age: 26, h: 420, yaw: Math.PI / 2},
  {age: 20, h: 400, yaw: Math.PI / 2},
  {age: 14, h: 360, yaw: Math.PI / 2},
  {age: 26, h: 420, yaw: 0.7},
];

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.letterbox = 0;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.cam = new Cam();
  const c = F.ctx;
  const at = F.t >= 1;
  const yG = 860;
  F.screen(() => {
    c.fillStyle = '#E8E4DA';
    c.fillRect(0, 0, W, H);
    c.fillStyle = css([0.6, 0.56, 0.48]);
    c.fillRect(0, yG, W, 4);
  });
  const box = (x: number, y: number, w: number, h: number, col: [number, number, number]) => {
    c.fillStyle = css(F.tone(col, 1, 0.8));
    c.fillRect(x, y, w, h);
  };
  F.layer(1, () => {
    CELLS.forEach((k, i) => {
      const s = hero(k.age, {hat: false});
      const B = bodyOf(s.heads, k.h, s.build ?? 1, s.headScale ?? 1);
      const x = 260 + i * 470;
      const seatY = yG - B.L * 0.52;
      const deskY = seatY - B.T * 0.42;
      const fwd = Math.sin(k.yaw);
      // the chair, the desk (its front edge a little in front of the knees) and a keyboard
      box(x - B.u * 0.9, seatY, B.u * 1.5, B.u * 0.12, [0.4, 0.4, 0.44]);
      box(x - B.u * 0.2, seatY, B.u * 0.12, yG - seatY, [0.35, 0.35, 0.38]);
      const d0 = x + fwd * B.u * 0.75;
      box(d0, deskY, B.u * 2.4, B.u * 0.12, [0.75, 0.72, 0.68]);
      box(d0 + B.u * 2.2, deskY, B.u * 0.12, yG - deskY, [0.55, 0.52, 0.5]);
      const key: Pt = [x + fwd * B.u * 1.6, deskY - B.u * 0.04];
      box(key[0] - B.u * 0.45, deskY - B.u * 0.08, B.u * 0.9, B.u * 0.08, [0.3, 0.3, 0.34]);
      const pose = at ? typingAt(B, F.t, x, seatY, k.yaw, key) : typing(F.t);
      person(F, s, {x, y: seatY, h: k.h, yaw: k.yaw, pose, face: FACES.tired, t: F.t, blinks: false});
      // the desk top's line again over the figure's lap, where the desk is in front of him
      c.fillStyle = css([0.2, 0.2, 0.2], 0.5);
      c.fillRect(d0, deskY - 1, B.u * 2.4, 2);
    });
  });
}
