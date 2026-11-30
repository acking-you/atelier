// The bareheaded Boy at night at selfLight 0, 0.5, 1 (and the Man at 0.5): the hair's rim.
//   node tools/still.mjs --proof cty_hair --t 0.5 --scale 0.5 --out _review/cty_hair
import {Cam, Frame} from '../kit/frame';
import {FACES, person} from '../kit/people';
import {BOY_BARE, MAN_DESK, WET_NIGHT} from '../acts/_cty_common';

export function draw(F: Frame): void {
  F.light = WET_NIGHT;
  F.cam = new Cam();
  F.screen(() => {
    F.ctx.fillStyle = '#2A3352';
    F.ctx.fillRect(0, 0, 1920, 1080);
  });
  F.layer(1, () => {
    [0.4, 0.8, 1.3].forEach((yaw, i) => person(F, BOY_BARE, {x: 360 + i * 420, y: 900, h: 560, yaw, t: F.t, selfLight: 1, face: FACES.smile}));
    person(F, MAN_DESK, {x: 1640, y: 900, h: 720, yaw: -1.15, t: F.t, selfLight: 0.5, face: FACES.smile});
  });
}
