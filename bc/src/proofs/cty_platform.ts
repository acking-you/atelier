// The three-quarter platform with the train standing at a fixed front: t is the front's z.
//   node tools/still.mjs --proof cty_platform --t 10 --scale 0.5 --out _review/cty_p.jpg
import {Cam, Frame} from '../kit/frame';
import {subwayPlatform3q} from '../kit/sets/subway';
import {SUBWAY} from '../acts/_cty_common';

export function draw(F: Frame): void {
  F.light = SUBWAY;
  F.cam = new Cam();
  const cam = {eye: [3.55, 1.52, 0] as const, yaw: -0.3, pitch: -0.02, f: 810};
  F.layer(1, () => subwayPlatform3q(F, {cam, train: {zFront: F.t, v: 0, lamps: 1}, L: 48}));
}
