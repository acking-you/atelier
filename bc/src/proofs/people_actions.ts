// The action sheet: one cell per action of actions.ts (and the props in use), ground at each cell's foot.
// node tools/still.mjs --proof people_actions --t 1.3 --scale 0.5 --out _review/people_actions.jpg
import {Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {H, Pt, W, css, lerp, vgrad} from '../kit/core';
import {Anchors, Spec, person} from '../kit/people/figure';
import {DAD, MOM, hero} from '../kit/people/cast';
import {FACES, Face} from '../kit/people/face';
import {Pose, bodyOf, over, solve} from '../kit/people/rig';
import * as A from '../kit/people/actions';
import {bicycle} from '../kit/sets/vehicles';
import {shoulderRide} from '../acts/_vil_kit';
import {capFlight, capFree, guitar, hatFlight, kiteString, papers, phone, sparkler, strawHatFree, suitcase, umbrella,
  washbasin} from '../kit/people/props';

const COLS = 8;
const CW = W / COLS;
const CH = H / 4;

export function draw(F: Frame): void {
  F.light = LIGHTS.afternoon;
  F.post.grain = 0;
  F.post.vignette = 0;
  F.post.letterbox = 0;
  const t = F.t;
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.95, 0.93, 0.88], [0.89, 0.87, 0.82]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  const boy = hero(8, {hat: true});
  const man = hero(26);
  const sizeOf = (s: Spec) => (s === boy || s.heads < 3.3 ? 150 : 140 + 22 * s.heads);
  let n = 0;
  /** The next cell: [x centre, ground y]; draws its ground and label. */
  const cell = (name: string): [number, number] => {
    const cx = (n % COLS) * CW + CW / 2;
    const gy = Math.floor(n / COLS) * CH + CH - 34;
    n++;
    F.screen(() => {
      F.ctx.fillStyle = css([0.6, 0.55, 0.5], 0.45);
      F.ctx.fillRect(cx - CW / 2 + 8, gy, CW - 16, 2);
      F.ctx.fillStyle = css([0.35, 0.3, 0.3]);
      F.ctx.font = '17px Menlo, monospace';
      F.ctx.fillText(name, cx - CW / 2 + 12, gy + 24);
    });
    return [cx, gy];
  };
  const fig = (x: number, y: number, s: Spec, p: Pose, face: Face = FACES.smile, yaw = 0.5, h = sizeOf(s)): Anchors =>
    person(F, s, {x, y, h, yaw, pose: p, face, t});
  const box = (x: number, y: number, w: number, h: number, col: [number, number, number]) => {
    F.ctx.fillStyle = css(F.tone(col, 1, 0.8));
    F.ctx.strokeStyle = css(F.ink(F.tone(col, 1, 0.8)));
    F.ctx.lineWidth = 2;
    F.ctx.beginPath();
    F.ctx.roundRect(x, y, w, h, 4);
    F.ctx.fill();
    F.ctx.stroke();
  };
  F.layer(1, () => {
    let x: number;
    let y: number;
    [x, y] = cell('idle');
    fig(x, y, boy, A.idle(t));
    [x, y] = cell('wave big');
    fig(x, y, boy, over(A.idle(t), A.wave(t, 'big')), FACES.laugh);
    [x, y] = cell('wave small');
    fig(x, y, man, over(A.idle(t), A.wave(t, 'small')), FACES.smile);
    [x, y] = cell('look up');
    fig(x, y, boy, over(A.idle(t), A.lookUp(1)), FACES.wonder, 1.2);
    [x, y] = cell('turn head');
    fig(x, y, man, over(A.idle(t), A.turnHead(0.9 * Math.sin(t * 1.5))), FACES.neutral, 0.3);
    [x, y] = cell('crouch');
    fig(x, y, boy, A.crouch(1), FACES.neutral, 1.2);
    [x, y] = cell('jump');
    fig(x, y, boy, A.jumpAt(t, 1.0, 0.6), FACES.laugh, 1.57);
    [x, y] = cell('stumble');
    fig(x, y, boy, A.stumble(0.45), FACES.surprised, 1.57);
    [x, y] = cell('sit (bench)');
    {
      const bb = bodyOf(boy.heads, 150, boy.build ?? 1);
      const seatY = y - bb.L * 0.95;
      box(x - 70, seatY, 120, 12, [0.62, 0.45, 0.3]);
      box(x - 60, seatY + 12, 10, y - seatY - 12, [0.5, 0.36, 0.25]);
      box(x + 30, seatY + 12, 10, y - seatY - 12, [0.5, 0.36, 0.25]);
      fig(x - 15, seatY, boy, A.sitPose(t), FACES.smile, 1.3);
    }
    [x, y] = cell('sit ground');
    fig(x, y, boy, A.sitGround(0.4), FACES.wistful, 1.3);
    [x, y] = cell('lie back');
    fig(x + 20, y, boy, A.lieBack(t, 1), FACES.peaceful, 1.57);
    [x, y] = cell('carry basin');
    let a = fig(x, y, boy, over(A.idle(t), A.carry('front')), FACES.determined, 1.0);
    washbasin(F, mid(a.hands[0], a.hands[1]), a.R * 0.75);
    [x, y] = cell('hold hat');
    fig(x, y, boy, over(A.idle(t), A.holdHat()), FACES.smile, 1.3);
    [x, y] = cell('kite string');
    a = fig(x - 30, y, boy, over(A.idle(t), {rS: 2.3, rA: 0.3, rE: 0.2}), FACES.laugh, 1.2);
    kiteString(F, a.hands[1], [x + CW / 2 - 10, y - CH + 40]);
    [x, y] = cell('hold out / take');
    {
      // the Boy holds the hat out; the Man's hand comes to take it (IK onto the hat)
      a = fig(x - 40, y, boy, over(A.idle(t), A.holdOut(1)), FACES.smile, 1.3, 140);
      const hatP: Pt = [a.hands[1][0] + 8, a.hands[1][1] - 6];
      const mb = bodyOf(man.heads, 220, man.build ?? 1);
      const mp = over(A.idle(t), {lean: 0.15, tilt: 0.35});
      person(F, man, {x: x + 50, y, h: 220, yaw: -1.3, pose: mp, face: FACES.wistful, t, reach: {r: hatP, w: 0.95, z: 30}});
      strawHatFree(F, hatP[0], hatP[1] - 4, a.R * 0.8, 0.0, 0.9);
      void mb;
    }
    [x, y] = cell('ride');
    const teen = hero(16);
    const hT = 200;
    const bk = bicycle(F, x, y, {m: 58, dir: 1, crank: t * 6, speed: 0});
    const rr = A.ride(bodyOf(teen.heads, hT, teen.build ?? 1), bk, 1);
    person(F, teen, {x: rr.x, y: rr.y, h: hT, yaw: 1.57, pose: rr.pose, face: FACES.laugh, t});
    [x, y] = cell('type (desk)');
    {
      const mb = bodyOf(man.heads, 220, man.build ?? 1);
      const seatY = y - mb.L * 0.52;
      const deskY = seatY - mb.T * 0.42;
      box(x - 70, seatY, 60, 10, [0.4, 0.4, 0.44]);
      box(x - 45, seatY + 10, 8, y - seatY - 10, [0.35, 0.35, 0.38]);
      box(x + 5, deskY, 100, 8, [0.75, 0.72, 0.68]);
      box(x + 92, deskY + 8, 8, y - deskY - 8, [0.55, 0.52, 0.5]);
      const key: Pt = [x + 30, deskY - 2];
      box(key[0] - 18, deskY - 5, 36, 5, [0.3, 0.3, 0.34]);
      person(F, man, {x: x - 40, y: seatY, h: 220, yaw: 1.57, pose: A.typingAt(mb, t, x - 40, seatY, 1.57, key), face: FACES.tired,
        t});
    }
    [x, y] = cell('doze (desk)');
    {
      const mb = bodyOf(man.heads, 220, man.build ?? 1);
      const seatY = y - mb.L * 0.52;
      const deskY = seatY - mb.T * 0.42;
      box(x - 70, seatY, 60, 10, [0.4, 0.4, 0.44]);
      box(x - 45, seatY + 10, 8, y - seatY - 10, [0.35, 0.35, 0.38]);
      box(x + 5, deskY, 100, 8, [0.75, 0.72, 0.68]);
      box(x + 92, deskY + 8, 8, y - deskY - 8, [0.55, 0.52, 0.5]);
      person(F, man, {x: x - 40, y: seatY, h: 220, yaw: 1.57, pose: A.dozeAt(mb, t, x - 40, seatY, 1.57, deskY),
        face: FACES.asleep, t});
    }
    [x, y] = cell('exercise');
    fig(x, y, hero(14), A.exercise(t), FACES.neutral, 0);
    [x, y] = cell('throw papers');
    a = fig(x, y, hero(18), over(A.idle(t), A.throwUp(0.35)), FACES.laugh, 1.2);
    papers(F, a.hands[1], a.R * 0.6, -0.4);
    [x, y] = cell('toss cap');
    a = fig(x, y, hero(21, {costume: 'gown', hat: false}), over(A.idle(t), A.tossUp(0.6)), FACES.laugh, 0.3);
    const cf = capFlight(t, 0.9, [x, y - 200], 3, 300);
    capFree(F, cf.p, a.R * 0.9, cf.rot, cf.tip);
    [x, y] = cell('stumble 2 / catch');
    fig(x, y, man, A.stumble(0.8), FACES.surprised, 1.57, 220);
    [x, y] = cell('shoulders');
    // layered the way the film draws it (_vil_kit shoulderRide): the rider behind the head, his shins
    // down in front of the shoulders, the parent's hands on them
    shoulderRide(F, DAD, {x, y, h: 190, yaw: 0.3, pose: over(A.idle(t, 4), {tilt: -0.1}), face: FACES.smile, t},
      boy, {h: 190 * boy.h / DAD.h, yaw: 0.3, pose: A.shouldersRider(t, 0.7), face: FACES.wonder, t}, {back: 1, up: 0.7});
    [x, y] = cell('hug');
    {
      const mb = bodyOf(MOM.heads, 200, MOM.build ?? 1);
      const bb = bodyOf(boy.heads, 130, boy.build ?? 1);
      const hp = A.hugPair(mb, bb, x - 30, x + 22, y, t, 1, 1);
      person(F, boy, {x: x + 22, y, h: 130, yaw: -1.57, pose: hp.b, face: FACES.crying, t, reach: hp.reachB});
      person(F, MOM, {x: x - 30, y, h: 200, yaw: 1.57, pose: hp.a, face: FACES.sad, t, reach: hp.reachA});
    }
    [x, y] = cell('suitcase');
    a = fig(x + 50, y, hero(20), over(A.idle(t), {rS: -0.3, rA: 0.15, rE: 0.12}), FACES.neutral, 1.57);
    suitcase(F, a.hands[1], y, a.R * 0.9, -1, undefined, t * 80);
    [x, y] = cell('umbrella');
    a = fig(x, y, hero(20), over(A.idle(t), {rS: 0.9, rE: 1.3, rA: 0.2}), FACES.sad, 0.6);
    umbrella(F, a.hands[1], a.R * 0.7, 0.05);
    [x, y] = cell('phone');
    a = fig(x, y, hero(16), over(A.idle(t), {rS: 1.1, rE: 1.7, rA: 0.25, tilt: 0.3}), FACES.wistful, 0.7);
    phone(F, a.hands[1], a.R * 0.6, {glow: 1});
    [x, y] = cell('guitar');
    a = person(F, hero(20), {x, y, h: sizeOf(hero(20)), yaw: 0.4, pose: over(A.idle(t), {rS: 0.9, rE: 1.4, lS: 0.8, lE: 1.3}),
      face: FACES.laugh, t});
    guitar(F, a.hip, a.R * 0.9, -0.4);
    [x, y] = cell('sparkler');
    a = fig(x, y, boy, over(A.idle(t), {rS: 1.8, rE: 0.6, rA: 0.3}), FACES.wonder, 0.8);
    sparkler(F, a.hands[1], a.R * 0.9, 0.5, t);
    [x, y] = cell('hat in wind');
    const hf = hatFlight(t % 0.6, 0, [x - 90, y - 60], 1, 0.4);
    strawHatFree(F, hf.x, hf.y, 30, hf.rot, hf.tip);
  });
}

const mid = (a: Pt, b: Pt): Pt => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
