// Not a picture: checks rig.armIK (exports measure()); run by bundling with esbuild.
import {armIK, bodyOf, pose, solve} from '../kit/people/rig';
import {rnd} from '../kit/core';

export function measure(): string[] {
  const out: string[] = [];
  for (const yaw of [0, 0.5, 1.2, Math.PI / 2, -Math.PI / 2, 2.6]) {
    const B = bodyOf(5.2, 400);
    const p = pose({lean: 0.1});
    let worst = 0;
    let n = 0;
    for (let i = 0; i < 40; i++) {
      const sk = solve(B, p, 0, 0, yaw);
      const side = i % 2 ? 'l' : 'r';
      const sh = side === 'l' ? sk.la.a : sk.ra.a;
      const ang = rnd(i, 1) * Math.PI * 2;
      const rr = B.arm * (0.3 + 0.6 * rnd(i, 2));
      const tx = sh.x + Math.cos(ang) * rr;
      const ty = sh.y + Math.sin(ang) * rr;
      const k = armIK(B, p, 0, 0, yaw, side, tx, ty, 0);
      const q = {...p, [side + 'S']: k.S, [side + 'A']: k.A, [side + 'E']: k.E, [side + 'F']: k.F};
      const s2 = solve(B, q, 0, 0, yaw);
      const w = side === 'l' ? s2.la.c : s2.ra.c;
      const e = Math.hypot(w.x - tx, w.y - ty);
      worst = Math.max(worst, e);
      n++;
    }
    out.push('yaw=' + yaw.toFixed(2) + ' worst=' + worst.toFixed(1) + ' (arm ' + B.arm.toFixed(0) + ') n=' + n);
  }
  return out;
}
export function draw(): void {}
