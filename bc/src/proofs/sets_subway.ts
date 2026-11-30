// The subway platform: the train arrives (stops at t 3), the doors open (3.4..4.2), close at 7,
// it pulls out. Then (t 9..10) the entrance steps at sunset.
//   node tools/still.mjs --proof sets_subway --sheet 0.5:9.5 --n 6 --cols 3 --tile 400 --out _review/sets_tmp.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS, Light} from '../kit/light';
import {hex} from '../kit/core';
import {C} from '../kit/sets/paint';
import {subwayTrain} from '../kit/sets/vehicles';
import {stopGo} from '../kit/sets/motion';
import {road} from '../kit/sets/build';
import {subwayEntrance} from '../kit/sets/station';
import {subwayDoorXs, subwayPlatformBack, subwayPlatformFront} from '../kit/sets/subway';
import {proofSky} from './sets_common';

const SUBWAY: Light = {...LIGHTS.indoor, key: hex('#EEF8F2'), shade: hex('#7C8C90'), upper: hex('#C8D8D4'),
  fog: hex('#BCCAC6'), line: hex('#1E2A2C'), front: 0.75};

export function draw(F: Frame): void {
  if (F.t < 9) {
    F.light = SUBWAY;
    F.cam = Cam.at(960, 640, 0.72);
    const stopX = 2300;
    const mv = stopGo(F.t, {x: stopX, tArrive: 3, tLeave: 7.6, v: 2400});
    const open = F.ramp(3.4, 4.2) * (1 - F.ramp(6.6, 7.3));
    F.layer(1, () => {
      subwayPlatformBack(F, -1200, 3200, 880);
      subwayTrain(F, mv.x, 880, {open, speed: mv.v, cars: 4});
      subwayPlatformFront(F, -1200, 3200, 880, {doors: subwayDoorXs(stopX, 4), open});
    });
  } else {
    F.light = LIGHTS.golden;
    F.cam = Cam.at(960, 560, 0.9);
    proofSky(F, 700);
    F.layer(1, () => {
      road(F, F.ctx, -400, 2400, 760, 1200, {kind: 'tiles', seed: 2});
      subwayEntrance(F, 700, 820, {});
    });
  }
}
