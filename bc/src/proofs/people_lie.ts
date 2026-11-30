// Lying, the shoulder ride and the dog lying down, large: faults 3 to 5 of round 3.
// node tools/still.mjs --proof people_lie --t 1 --scale 0.5 --out _review/people_lie.jpg
import {Frame, Cam} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, W, css, lerp} from '../kit/core';
import {person} from '../kit/people/figure';
import {BOY, DAD, hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {bodyOf} from '../kit/people/rig';
import {idle, lieBack, shouldersRider} from '../kit/people/actions';
import {shoulderRide} from '../acts/_vil_kit';
import {dog} from '../kit/people/animals';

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
    for (const y of [330, 700, 1040]) c.fillRect(0, y, W, 3);
  });
  const boy = hero(8);
  F.layer(1, () => {
    // lying: the Boy both ways (arms out, arms along), the Teen
    const hb = 300;
    const bb = bodyOf(boy.heads, hb, boy.build ?? 1);
    person(F, boy, {x: 330, y: 330, h: hb, yaw: Math.PI / 2, pose: lieBack(t, 1, bb), face: FACES.peaceful, t, blinks: false});
    person(F, boy, {x: 900, y: 330, h: hb, yaw: -Math.PI / 2, pose: lieBack(t, 0, bb), face: blendSmile(), t, blinks: false});
    const teen = hero(15);
    const bt = bodyOf(teen.heads, 330, teen.build ?? 1);
    person(F, teen, {x: 1450, y: 330, h: 330, yaw: Math.PI / 2, pose: lieBack(t, 0.5, bt), face: FACES.peaceful, t});
    // the dog lying, both ways (chin on the paws, chin up), and sitting
    dog(F, {x: 260, y: 700, h: 250, facing: -1, act: 'lie', wag: 0.3, look: -0.1, t});
    dog(F, {x: 760, y: 700, h: 250, facing: 1, act: 'lie', wag: 0.6, look: 0.4, t});
    dog(F, {x: 520, y: 1040, h: 230, facing: 1, act: 'lie', wag: 0.2, look: 0.1, t: t + 1.3});
    // the shoulder ride at the film's sizes, layered the way the film draws it (_vil_kit shoulderRide)
    [[0.5, 1180], [1.2, 1650]].forEach(([yaw, x]) => {
      const hD = 440;
      shoulderRide(F, DAD, {x, y: 1040, h: hD, yaw, pose: idle(t, 4), face: FACES.smile, t},
        BOY, {h: hD * BOY.h / DAD.h, yaw, pose: shouldersRider(t, 0.6), face: FACES.wonder, t}, {back: 1, up: 0.7});
    });
  });
  void lerp;
}

function blendSmile() {
  return {...FACES.peaceful, smile: 0.6};
}

