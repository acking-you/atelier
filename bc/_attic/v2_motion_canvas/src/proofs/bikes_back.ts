// The bicycle seen from behind (sets/bicycle_back) with a rider of the people kit at yaw PI: the
// crank at four angles, seated and standing, and the Pal's look back over his shoulder.
//   node tools/still.mjs --proof bikes_back --t 1 --scale 0.5 --out _review/bikes_back.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, vgrad} from '../kit/core';
import {FACES, bodyOf, hero, pal, person, ride} from '../kit/people';
import type {Spec} from '../kit/people';
import {C} from '../kit/sets/paint';
import {bicycleBack, bikeSide} from '../kit/sets/bicycle_back';

function rider(F: Frame, spec: Spec, x: number, yG: number, crank: number, stand: number, turn: number, col: string): void {
  const m = 158;
  const B = bodyOf(spec.heads, spec.h, spec.build ?? 1, spec.headScale ?? 1);
  const r = ride(B, bikeSide(x, yG, m, crank), 1, stand);
  const b = bicycleBack(F, x, yG, {m, crank, frame: C(col), bar: 0.44});
  person(F, spec, {x, y: r.y, h: spec.h, yaw: Math.PI + 0.06, pose: {...r.pose, turn}, face: FACES.laugh, t: F.t,
    sway: 0.5});
  b.near();
}

export function draw(F: Frame): void {
  F.light = {...LIGHTS.golden, sunX: 0.5, front: 0.15, rimA: 1};
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.86, 0.74], [0.78, 0.66, 0.58]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  const T = hero(16);
  const P = pal(16);
  F.layer(1, () => {
    rider(F, T, 200, 1000, 0, 0, 0, '#2F5E8E');
    rider(F, T, 560, 1000, Math.PI / 2, 0, 0, '#2F5E8E');
    rider(F, T, 920, 1000, Math.PI, 1, 0, '#2F5E8E');
    rider(F, P, 1300, 1000, -Math.PI / 2, 0, 0, '#B8423A');
    rider(F, P, 1680, 1000, 0.6, 0.3, -1.2, '#B8423A');
  });
}
