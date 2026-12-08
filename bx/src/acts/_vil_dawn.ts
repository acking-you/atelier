/**
 * Part 1, shot A (0.00 to 9.75): dawn, one clip of drawn animation (art/shots/p5_road.json,
 * `road_dawn`: 3.0 to 9.75 and a 1.0 s tail under the dissolve into the ridge run). From the key
 * frame of the sky before sunrise (road_dawn_a) the camera tilts down to the misty rice field
 * (road_dawn_b: anchor_field's composition, the field the film ends on). Before 3.0 the clip's first
 * picture is held under the fade up from black (code, 0 to 2.5); the title in the sky is
 * film/text.ts's (3.08 to 9.0); a few swallows cross the sky (code) and are carried up out of the
 * picture by the tilt.
 */
import type {Frame} from '../kit/frame';
import {clamp, ramp, rnd, smoother} from '../kit/core';
import {clipShot, sprite} from '../kit/art';

/** How far the clip's tilt has carried the sky up the screen (px): an estimate of the take's own
 *  tilt (3.4 to 9.75), for the swallows only. */
const lift = (t: number): number => 1000 * smoother(clamp((t - 3.4) / 6.35));

/** Swallows crossing the sky in screen px: from `from`, at `v` px/s, from t0 on. */
function birds(F: Frame, t: number, t0: number, from: readonly [number, number], v: readonly [number, number],
  n = 3, s = 0.05): void {
  for (let i = 0; i < n; i++) {
    const dt = t - t0 - i * 0.35;
    const x = from[0] + v[0] * dt + rnd(i, 7) * 160;
    const y = from[1] + v[1] * dt + rnd(i, 8) * 90 + 10 * Math.sin(t * 2 + i);
    const k = Math.floor((t + rnd(i, 9)) * 10) % 4;
    sprite(F, 'road_birds', k, x, y, {s: s * (0.8 + 0.4 * rnd(i, 10)), flip: v[0] < 0});
  }
}

const dawnClip = clipShot('road_dawn');

export function dawn(F: Frame): void {
  const t = F.t;
  F.post.fade = 1 - ramp(t, 0, 2.5);
  dawnClip(F);
  F.screen(() => birds(F, t, 1.0, [-200, 340 - lift(t)], [170, -12], 3, 0.085));
}
