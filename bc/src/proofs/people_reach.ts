// Reaching arms, large (fault 2 of round 3). Top: the train-window seat of t 136.9 rebuilt from the act's
// own reach call (_cam_travel seated, scaled), the hand as the act draws it (a mitten) and with
// reach.open 1; handOnGlass standing at a pane. Bottom: a rider at four crank angles (bent elbows,
// thighs on the saddle, the bag on the back). Red crosses mark the reach targets.
// node tools/still.mjs --proof people_reach --t 1 --scale 1 --out _review/people_reach.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, Pt, W, css} from '../kit/core';
import {person} from '../kit/people/figure';
import {hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {bodyOf, over, solve} from '../kit/people/rig';
import {handOnGlass, idle, ride, sitPose} from '../kit/people/actions';
import {bicycle} from '../kit/sets/vehicles';

const STUDENT = hero(18);
const TEEN = hero(16);

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.letterbox = 0;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.cam = new Cam();
  const t = F.t;
  const c = F.ctx;
  F.screen(() => {
    c.fillStyle = '#E6E3D6';
    c.fillRect(0, 0, W, H);
    c.fillStyle = css([0.55, 0.6, 0.45], 0.5);
    c.fillRect(0, 1040, W, 3);
  });
  const cross = (p: Pt) => {
    c.strokeStyle = '#D0302A';
    c.lineWidth = 2;
    c.beginPath();
    c.moveTo(p[0] - 9, p[1]);
    c.lineTo(p[0] + 9, p[1]);
    c.moveTo(p[0], p[1] - 9);
    c.lineTo(p[0], p[1] + 9);
    c.stroke();
  };
  const pane = (x0: number, y0: number, x1: number, y1: number) => {
    c.fillStyle = 'rgba(170, 205, 225, 0.55)';
    c.strokeStyle = '#8A8C92';
    c.lineWidth = 6;
    c.beginPath();
    c.roundRect(x0, y0, x1 - x0, y1 - y0, 10);
    c.fill();
    c.stroke();
  };
  F.layer(1, () => {
    // the window seat at t 136.9: the act's numbers (seat, target, pose, reach) at scale k
    const seat = (x: number, yS: number, k: number, open?: number) => {
      const WM = (430 / 0.95) * k;
      const far: Pt = [x - 378 * k, yS - 303 * k];
      pane(x - 800 * k, yS - 566 * k, x - 201 * k, yS - 136 * k);
      c.fillStyle = '#4E6A78';
      c.fillRect(x - 0.45 * WM, yS, 0.6 * WM, 0.08 * WM);
      const P = over(sitPose(t, 1), {lean: 0.14, turn: 0.04, tilt: -0.04, lS: 0.2, lE: 0.95, lA: 0.1, rS: 0.45,
        rE: 1.2, rA: 0.15});
      person(F, STUDENT, {x, y: yS, h: 1.76 * WM, view: 'side', facing: -1, t, pose: P, look: [-1, 0.15],
        face: FACES.wistful, blinks: false,
        reach: {l: [x - 0.36 * WM, yS - 0.04 * WM], r: far, w: 1, z: 0.2 * WM, lat: 0.25 * WM, open}});
      cross(far);
    };
    seat(560, 420, 0.55);
    seat(1180, 420, 0.55, 1);
    // handOnGlass standing, side view: the pane edge-on where the open hand meets it
    const hS = 440;
    const bS = bodyOf(STUDENT.heads, hS, STUDENT.build ?? 1);
    const pS = over(idle(t, 3), handOnGlass(1));
    const sk = solve(bS, pS, 1720, 540, -Math.PI / 2);
    const gx = Math.min(sk.ra.e.x, sk.la.e.x) - bS.handR * 0.4;
    c.fillStyle = 'rgba(170, 205, 225, 0.6)';
    c.fillRect(gx - 8, 120, 8, 420);
    person(F, STUDENT, {x: 1720, y: 540, h: hS, yaw: -Math.PI / 2, pose: pS, face: FACES.wistful, t, blinks: false});
    // the rider at four crank angles
    for (let i = 0; i < 4; i++) {
      const hT = 300;
      const bk = bicycle(F, 240 + i * 480, 1040, {m: 87, dir: 1, crank: (i * Math.PI) / 2, speed: 0});
      const r = ride(bodyOf(TEEN.heads, hT, TEEN.build ?? 1), bk, 1);
      person(F, TEEN, {x: r.x, y: r.y, h: hT, yaw: Math.PI / 2, pose: r.pose, face: FACES.smile, t, blinks: false});
      cross(bk.bar);
    }
  });
}
