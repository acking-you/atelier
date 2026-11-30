// Pose tuning for the village part and the ending (worker vil): candidates side by side.
//   node tools/still.mjs --proof vil_poses --t 1 --scale 0.5 --out _review/vil_poses.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, vgrad} from '../kit/core';
import {FACES, bodyOf, hero, idle, lieBack, over, person, shoulderSeat, shouldersParent, shouldersRider, DAD,
  crouch} from '../kit/people';

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
    F.ctx.fillStyle = css([0.6, 0.55, 0.5], 0.5);
    F.ctx.fillRect(0, 500, W, 2);
    F.ctx.fillRect(0, 1040, W, 2);
  });
  const t = F.t;
  const man = hero(26);
  const boy = hero(8);
  F.layer(1, () => {
    // row 1: hands on knees, four tries
    const knees = [
      {lean: 0.62, tilt: -0.25, lH: 0.55, rH: 0.45, lK: 0.6, rK: 0.55, lS: 0.95, rS: 0.95, lE: 0.15, rE: 0.15},
      {lean: 0.75, tilt: -0.45, lH: 0.35, rH: 0.3, lK: 0.55, rK: 0.5, lS: 0.35, rS: 0.35, lE: 0.1, rE: 0.1},
      {lean: 0.85, tilt: -0.55, lH: 0.25, rH: 0.2, lK: 0.45, rK: 0.4, lS: -0.1, rS: -0.1, lE: 0.05, rE: 0.05},
      {lean: 0.7, tilt: -0.4, lH: 0.45, rH: 0.35, lK: 0.7, rK: 0.6, lS: 0.15, rS: 0.2, lE: 0.25, rE: 0.25},
    ];
    knees.forEach((k, i) => person(F, man, {x: 160 + i * 300, y: 490, h: 400, view: 'side', facing: -1,
      pose: over(idle(t, 7), k), face: FACES.tired, t}));
    // the lying boy, the near arm raised to the sky: rS tries
    [-1.6, -0.6, 0.6, 1.6].forEach((s, i) => person(F, boy, {x: 1350 + i * 150, y: 300 + (i % 2) * 180, h: 200,
      view: 'side', facing: -1, pose: over(lieBack(t, 0.9), {rS: s, rA: 0.2, rE: 0.3}), face: FACES.peaceful, t}));
    // row 2: top-down lying (front view, arms out), the shoulder ride with the head drawn again
    F.ctx.save();
    F.ctx.translate(300, 800);
    F.ctx.rotate(-1.3);
    person(F, boy, {x: 0, y: 160, h: 330, yaw: 0, pose: over(idle(t, 1), {lA: 1.25, rA: 1.1, lE: 0.35, rE: 0.5,
      lS: 0.1, rS: 0.1, lW: 0.18, rW: 0.12}), face: FACES.peaceful, t});
    F.ctx.restore();
    const hD = 420;
    const d = person(F, DAD, {x: 900, y: 1030, h: hD, yaw: 0.85, pose: over(idle(t, 4), shouldersParent()),
      face: FACES.smile, t});
    const hB = 300;
    const seat = shoulderSeat(d.skel.neck, bodyOf(boy.heads, hB));
    person(F, boy, {x: seat[0], y: seat[1], h: hB, yaw: 0.8, pose: over(shouldersRider(t, 0.8), {lW: 0.4, rW: 0.4}),
      face: FACES.wonder, t});
    F.ctx.save();
    F.ctx.beginPath();
    F.ctx.arc(d.head[0], d.head[1], d.R * 1.12, 0, Math.PI * 2);
    F.ctx.clip();
    person(F, DAD, {x: 900, y: 1030, h: hD, yaw: 0.85, pose: over(idle(t, 4), shouldersParent()), face: FACES.smile, t});
    F.ctx.restore();
    // the crouching hug sizes
    person(F, hero(8, {costume: 'winter'}), {x: 1400, y: 1030, h: 200, yaw: 1.5, pose: idle(t, 1), face: FACES.crying, t});
    person(F, man, {x: 1650, y: 1030, h: 380, yaw: -0.9, pose: over(idle(t, 7), {lS: 0.75, rS: 0.75, lE: 1.35,
      rE: 1.35, lA: 0.32, rA: 0.32}), face: FACES.wistful, t});
    void crouch;
  });
}
