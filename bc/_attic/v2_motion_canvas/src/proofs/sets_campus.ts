// The campus: t < 5 an autumn day, t >= 5 the blue campus night. Behind, the teaching block, the
// library and the dorm block; in front, the gate, its opening left clear where the ginkgo avenue
// (the nature kit) will run back toward the library (marked here only by the avenue's paving).
//   node tools/still.mjs --proof sets_campus --sheet 2:7 --n 2 --cols 2 --tile 480 --out _review/sets_tmp.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {C} from '../kit/sets/paint';
import {road} from '../kit/sets/build';
import {campusGate, dormBlock, libraryHall, teachingBlock} from '../kit/sets/campus';
import {proofHills, proofSky} from './sets_common';

export function draw(F: Frame): void {
  F.light = F.t < 5 ? LIGHTS.autumn : LIGHTS.blue;
  F.cam = Cam.at(960, 520, 0.62);
  proofSky(F, 640);
  proofHills(F, 0.2, 640, C('#7C8CA8'), 8, 60);
  F.layer(0.45, () => {
    road(F, F.ctx, -2400, 4400, 700, 1100, {kind: 'concrete', m: 45, seed: 3});
    teachingBlock(F, -1900, 700, {m: 26});
    libraryHall(F, 440, 700, {m: 26});
    dormBlock(F, 2050, 700, {m: 26});
  });
  F.layer(1, () => {
    road(F, F.ctx, -1400, 3400, 880, 1400, {kind: 'tiles', seed: 5});
    campusGate(F, 960, 900, {m: 52});
  });
}
