// Rows seen from behind: students writing at desks (the classroom camera looks down on them) and
// commuters waiting on a platform, some heads bowed over phones.
// node tools/still.mjs --proof people_rows --t 1 --scale 0.5 --out _review/people_rows.jpg
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, rnd} from '../kit/core';
import {person} from '../kit/people/figure';
import {commuter, student} from '../kit/people/crowd';
import {hero} from '../kit/people/cast';
import {idle, sitPose} from '../kit/people/actions';
import {over} from '../kit/people/rig';
import {FACES} from '../kit/people/face';

function writing(t: number, seed: number) {
  const sc = Math.sin(t * 6 + seed) * 0.05;
  return over(sitPose(t, seed), {lean: 0.3 + 0.06 * rnd(seed, 2), tilt: 0.4, lS: 0.25, lE: 1.1, lA: 0.38, lF: -0.55,
    rS: 0.3 + sc, rE: 1.05 - sc * 0.5, rA: 0.3, rF: -0.45});
}

export function draw(F: Frame): void {
  F.light = LIGHTS.indoor;
  F.post.letterbox = 0;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.cam = new Cam();
  const c = F.ctx;
  F.screen(() => {
    c.fillStyle = '#D9DCD6';
    c.fillRect(0, 0, W, H);
  });
  F.layer(1, () => {
    // three rows of writers, the far ones smaller; a plain desk edge in front of each
    const rows = [[0.55, 330], [0.8, 520], [1.15, 800]] as const;
    rows.forEach(([k, y], r) => {
      for (let i = 0; i < 6; i++) {
        const x = 260 + i * 290 + (r % 2) * 60;
        const id = r * 6 + i;
        const s = id === 8 ? hero(15) : student(id, 4);
        // the desk is beyond the student (drawn first), its top at the elbows
        c.fillStyle = '#C9A877';
        c.fillRect(x - 120 * k, y - 150 * k, 240 * k, 16 * k);
        person(F, s, {x, y, h: 330 * k, yaw: Math.PI + (rnd(id, 62) - 0.5) * 0.3, pose: writing(F.t, id),
          face: FACES.tired, t: F.t});
      }
    });
    // the platform: commuters from behind, some looking at phones
    for (let i = 0; i < 7; i++) {
      const s = commuter(i, 3);
      const bow = rnd(i, 5) < 0.55 ? 0.5 : -0.05;
      person(F, s, {x: 140 + i * 270, y: 1075, h: s.h * 0.62, yaw: Math.PI + (rnd(i, 6) - 0.5) * 0.4,
        pose: over(idle(F.t, s.seed), {tilt: bow, rS: bow > 0 ? 1.0 : 0.05, rE: bow > 0 ? 1.6 : 0.3}), t: F.t});
    }
  });
}

