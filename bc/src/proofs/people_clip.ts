// The clip: the Boy walks right on the beat with the Dog, then breaks into a run (from 3 s), laughing.
// node tools/render.mjs --proof people_clip --t0 0 --t1 6 --draft --out ../output/people_clip.mp4
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad, smooth, clamp} from '../kit/core';
import {person} from '../kit/people/figure';
import {BOY} from '../kit/people/cast';
import {FACES, blendFace} from '../kit/people/face';
import {gaitAt} from '../kit/people/motion';
import {dog} from '../kit/people/animals';

const KEYS: ReadonlyArray<readonly [number, number]> = [[0, 170], [2.8, 170], [3.6, 560], [6, 560]];

/** Distance covered by the eased speed keys (for the dog and the camera), by sampling. */
function dist(t: number): number {
  let d = 0;
  const n = Math.ceil(t * 60);
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / 60;
    let v = KEYS[0][1];
    for (let k = 1; k < KEYS.length; k++) if (a < KEYS[k][0]) {
      const u = (a - KEYS[k - 1][0]) / (KEYS[k][0] - KEYS[k - 1][0]);
      v = KEYS[k - 1][1] + (KEYS[k][1] - KEYS[k - 1][1]) * smooth(u);
      break;
    } else v = KEYS[k][1];
    d += v * Math.min(1 / 60, t - i / 60);
  }
  return d;
}

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0.03;
  const t = F.t;
  const g = gaitAt(t, {t0: 0, x0: 300, h: 300, heads: BOY.heads, keys: KEYS, onBeat: true});
  F.cam = Cam.at(g.x + 260, 640);
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.55, 0.72, 0.9], [0.86, 0.9, 0.88], [0.93, 0.88, 0.74]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  F.layer(1, () => {
    const [l, , r] = F.view();
    F.ctx.fillStyle = css(F.tone([0.55, 0.68, 0.36], 1, 0.8));
    F.ctx.fillRect(l, 820, r - l, 400);
    F.ctx.fillStyle = css(F.tone([0.4, 0.52, 0.28], 1, 0.6));
    for (let k = Math.floor(l / 90); k < r / 90; k++) F.ctx.fillRect(k * 90 + (k * 37) % 30, 820, 4, 14 + (k * 13) % 10);
    const dd = dist(t);
    const run = clamp((t - 2.9) / 0.6);
    dog(F, {x: 300 + dd + 120 - 40 * run, y: 840, h: 120, facing: 1, act: run > 0.4 ? 'run' : 'walk', dist: dd, t,
      wag: 0.9});
    person(F, BOY, {x: g.x, y: 820, h: 300, view: 'side', facing: 1, pose: g.pose, sway: g.sway, t,
      face: blendFace(FACES.smile, FACES.laugh, run), selfLight: 0});
  });
}
