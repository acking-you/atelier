// Large strides (round 4): one walk or run cycle as five phases side by side at a big figure height,
// to judge the knee (one clean bend, a straight shin) and the elbow. --t picks the row:
// 0.5 the Man walking (600 px), 1.5 the Man running, 2.5 the Boy walking (520 px), 3.5 the Boy running.
// node tools/still.mjs --proof people_stride --t 0.5 --scale 1 --out _review/people_stride.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css} from '../kit/core';
import {person} from '../kit/people/figure';
import {hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {gaitAt} from '../kit/people/motion';
import {BEAT_S} from '../kit/timeline';

const ROWS: Array<{age: number; h: number; v: number}> = [
  {age: 26, h: 600, v: 560},
  {age: 26, h: 600, v: 1700},
  {age: 8, h: 520, v: 380},
  {age: 8, h: 520, v: 1250},
];

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.letterbox = 0;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.cam = new Cam();
  const row = ROWS[Math.min(ROWS.length - 1, Math.floor(F.t))];
  const yG = 1000;
  F.screen(() => {
    const c = F.ctx;
    c.fillStyle = '#E8E4DA';
    c.fillRect(0, 0, W, H);
    c.fillStyle = css([0.6, 0.56, 0.48]);
    c.fillRect(0, yG, W, 4);
  });
  const s = hero(row.age, {hat: false});
  const run = row.v > 900;
  // one stride is two steps: two beats walking, one beat running (steps on the half beat)
  const stride = run ? BEAT_S : 2 * BEAT_S;
  F.layer(1, () => {
    for (let k = 0; k < 5; k++) {
      const tk = 2 + (k / 5) * stride;
      const g = gaitAt(tk, {t0: 0, x0: 0, h: row.h, heads: s.heads, speed: row.v, onBeat: true});
      person(F, s, {x: 200 + k * 380, y: yG, h: row.h, view: 'side', facing: 1, pose: g.pose, sway: g.sway, t: tk,
        blinks: false, face: run ? FACES.laugh : FACES.smile});
    }
  });
}
