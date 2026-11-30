// The green train: t in [0,4) passing the county platform (side view, it pulls out right),
// [4,8) the view out of its window (default outside: deep parallax, the camphor tree and roofs),
// [8,9) the window with an outside(G, dist) callback (stand-in hills drawn through G.layer),
// [9,10) the tunnel: lamps through the window.
//   node tools/still.mjs --proof sets_train --sheet 0.5:9.5 --n 6 --cols 3 --tile 400 --out _review/sets_tmp.png
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {C} from '../kit/sets/paint';
import {greenTrain} from '../kit/sets/vehicles';
import {ease} from '../kit/sets/motion';
import {countyPlatform, countyStation} from '../kit/sets/station';
import {trainWindow} from '../kit/sets/trainview';
import {proofField, proofHills, proofSky} from './sets_common';

const WIN = {x: 330, y: 250, w: 1260, h: 520};

export function draw(F: Frame): void {
  if (F.t < 4) {
    F.light = LIGHTS.golden;
    F.cam = Cam.at(960, 560, 0.62);
    proofSky(F, 640);
    proofHills(F, 0.15, 640, C('#7C8CA8'), 3, 80);
    F.layer(0.5, () => countyStation(F, -400, 690, {m: 50}));
    F.layer(1, () => {
      const mv = ease(F.t, 0.5, 4.5, 1700, 4200);
      greenTrain(F, mv.x, 860, {speed: mv.v, cars: 5});
      countyPlatform(F, -900, 3000, 760, 1500, {benches: [300, 1500], lamps: [-200, 2400]});
    });
  } else if (F.t < 8) {
    F.light = LIGHTS.golden;
    F.cam = new Cam();
    F.layer(1, () => trainWindow(F, WIN, {dist: (F.t - 4) * 1400, sash: 0.4,
      items: [{p: 0.6, x: 1500, kind: 'tree', seed: 2}, {p: 0.3, x: 900, kind: 'roofs', seed: 5}]}));
  } else if (F.t < 9) {
    F.light = LIGHTS.golden;
    F.cam = new Cam();
    F.layer(1, () => trainWindow(F, WIN, {dist: F.t * 1400, curtain: 1, outside: (G, d) => {
      G.cam = Cam.at(960 + d, 540);
      proofSky(G, 600);
      proofHills(G, 0.2, 560, C('#7C8CA8'), 4, 90);
      proofHills(G, 0.5, 640, C('#6F9A6A'), 6, 60);
      G.layer(0.9, () => proofField(G, 700, 1300, C('#9CC46C')));
    }}));
  } else {
    F.light = LIGHTS.lamp;
    F.cam = new Cam();
    F.layer(1, () => trainWindow(F, WIN, {dist: F.t * 2200, tunnel: 1}));
  }
}
