/**
 * Part 1, the village (0.00 to 71.45): STORYBOARD.md part 1. Shot list on the measured clock
 * (bars at 0.8606 + 2.2222 m; LRC stamps 14@18.48 15@24.73 16@29.13 17@33.24 19@36.21 20@42.27
 * 21@46.45 22@50.97):
 *
 *   A  0.00 -  9.75  dawn: black fades up on the sky; the camera tilts down to the misty field
 *                    (the opening composition, _vil_kit openingField); the title in the sky
 *   B  9.75 - 18.48  the ridge run, side view: the Boy chases a dragonfly in from the left, the Dog
 *                    bounding beside him; the ditch leap on 14.19; slows on 16.42, stops 17.5 and
 *                    watches the dragonfly go
 *   C 18.48 - 24.73  departure 1 (LRC 14): low, from behind, the Boy at the head of the ridge path
 *                    into the shining field; he sets off on 19.3, the Dog trotting after
 *   D 24.73 - 29.13  noon (LRC 15): wide, the hill above the paddies, towering cumulus; he runs up
 *                    paying out the kite, which climbs on the wind
 *   E 29.13 - 33.24  close, from straight above (LRC 16): on his back in the hilltop grass, arms
 *                    spread, the string from a finger up out of the frame, eyes closed, his hat in
 *                    the grass; cloud shadows; the Dog pads in and flops down (31.3); a slow push in
 *   F 33.24 - 36.21  (LRC 17) he sits up; past him the road runs away to the hills, a far coach
 *                    raises dust; his face goes quiet; the Dog nudges his hand (35.3)
 *   G 36.21 - 38.31  New Year's Eve (LRC 19, _vil_newyear): a push in on the lit window beside the
 *                    red door and a lantern, the four at the table; the Boy slips down below the
 *                    table's edge (37.45) and the others turn after him, laughing
 *     38.31 - 42.27  departure 2, from behind in the doorway: the first burst (38.31), the Boy runs
 *                    out into the yard with a sparkler, Dad after him; the second burst (39.93)
 *   H 42.27 - 46.45  fireworks (LRC 20), low in the yard: home at the left with Mom and Grandma in
 *                    the lit doorway, the Boy on Dad's shoulders flinging up his arms on each burst
 *                    (on the beats, at the right over the gate), their colour on the faces
 *   I 46.45 - 50.97  (LRC 21) through the smoke to the grey winter morning on the road: the bags,
 *                    the coach pulls in behind them (48.6), Mom crouches and hugs him, Dad's hand on
 *                    his head (49.3), the Dog sits by; a slow push in on the hug
 *   J 50.97 - 54.19  (LRC 22) the road into the distance: the coach goes, he runs after it,
 *                    stumbles, stops; Grandma's hand on his shoulder
 *   K 54.19 - 63.08  the village entrance close under the camphor, one bar each, each wiping in from
 *                    the left on its bar line: summer (on the stone seat), autumn (bringing a sheaf
 *                    to Grandma in the gold rice), winter (a small coach going by on the far road),
 *                    spring (12, walking to school with the Dog)
 *   L 63.08 - 69.75  the growing walk: sunrise, Grandma waves at the gate, he walks right in his
 *                    school clothes, a half year older behind each near pole (about 65.4, 66.9);
 *                    the minibus comes up behind him and stops ahead (67.8); the Dog stays; he gets in
 *   M 69.75 - 71.45  wide: the minibus drives off right into the morning haze (the hand-off)
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, mixLight} from '../kit/light';
import {Pt, clamp, css, fbm, keys, lerp, ramp, smooth, smoother} from '../kit/core';
import {Clock, Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import {
  FOCAL, cloudShadows, clouds, dragonflies, fieldRidge, gX, gpt, grass, groundY, hills, meadow, mist, path, range,
  riceRow, sky, tree, village, world,
} from '../kit/world';
import {
  BOY, FACES, Pose, blend, blendFace, dog, faceAt, gaitAt, hero, idle, jumpAt, kiteString, lieBack, lookUp, over,
  person, sitGround, turnHead,
} from '../kit/people';
import {strawHatFree} from '../kit/people/props';
import {bus} from '../kit/sets/vehicles';
import {FIELD_PATH_X, distOf, dogBlend, kite, kiteAt, layerY, openingField, paddiesT} from './_vil_kit';
import {
  afterBusShot, bagsShot, doorwayShot, entranceSummer, entranceAutumn, entranceWinter, entranceSpring, fireworksShot,
  leavingShot, wideBusShot, windowShot,
} from './_vil_newyear';

export const SPAN: [number, number] = [PART.village[0], PART.village[1]];

/** The Boy without his hat (it lies in the grass, or he has grown out of it). */
const BOY_BARE = hero(8);

// ---- A, 0.00 - 9.75: dawn, the camera tilts down from the sky to the field ------------------------------
function dawn(F: Frame): void {
  const t = F.t;
  F.light = mixLight(LIGHTS.predawn, LIGHTS.dawn, smooth(clamp((t - 0.5) / 9)));
  world(F, {hor: 500, g: 420, season: 'summer', wind: 0.3});
  const ty = 1380 * (1 - smoother(clamp((t - 0.9) / 8.85)));
  F.cam = new Cam(960, 540, 1).tilt(ty);
  F.post.fade = 1 - ramp(t, 0, 2.5);
  openingField(F, {mist: 0.9, smoke: 0.5, birds: 1});
}

// ---- B, 9.75 - 18.48: the ridge run -----------------------------------------------------------------
const RIDGE_Y = 800;
const B_T0 = 9.75;
const B_ZOOM = 1.2;
const RUN_V = 470;
const B_KEYS = [[B_T0, RUN_V], [16.42, RUN_V], [17.5, 0]] as const;
const B_X0 = -1250;
const B_C0 = 160; // where the camera waits while he runs in
const B_LEAD = 200; // then it rides this far ahead of him (he sits a little left of centre)
const LEAP = 14.19;
const boyB = (t: number) => gaitAt(t, {t0: B_T0, x0: B_X0, h: BOY.h, heads: BOY.heads, dir: 1, keys: B_KEYS,
  onBeat: true});
const DITCH_X = boyB(LEAP + 0.27).x + 30;
const DITCH_W = 150;
/** A smooth max: the camera holds at B_C0, then takes up his speed without a jolt (softplus). */
const camFollow = (x: number, c0: number, w = 240) => c0 + w * Math.log1p(Math.exp((x - c0) / w));

function ridgeRun(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = mixLight(LIGHTS.dawn, LIGHTS.sunrise, smooth(clamp(s.t / 7)));
  world(F, {hor: 600, g: 200, season: 'summer', wind: 0.35});
  const g = boyB(t);
  const camX = camFollow(g.x + B_LEAD, B_C0);
  F.cam = Cam.at(camX, RIDGE_Y - 230, B_ZOOM);
  sky(F);
  clouds(F, {p: 0.04, kind: 'cumulus', n: 4, y0: 200, y1: 380, size: 1, tower: 0.35, seed: 7});
  clouds(F, {p: 0.06, kind: 'stratus', n: 4, y0: 470, y1: 560, seed: 8});
  range(F, 0.1, {height: 180, seed: 1, mist: 0.7});
  hills(F, 0.22, {height: 60, seed: 3, trees: 0.8});
  village(F, 0.28, {seed: 4, density: 0.45, trees: 0.9});
  paddiesT(F, {p0: 0.28, p1: 0.8, seed: 6, plot: 900, width: 2600, curve: 380, flood: 0.25, mist: 0.5});
  mist(F, 0.33, {h: 40, alpha: 0.4, seed: 2});
  riceRow(F, 0.86, {y: groundY(F, 0.86) + 4, h: 46, seed: 3, density: 8});
  // the dragonfly he chases: it hovers where it waits, then keeps ahead of him; at the stop it
  // climbs away over the field
  const ahead = g.x + 330;
  const ax0 = 260 * Math.log1p(Math.exp((ahead - 420) / 260)) + 420;
  const away = smooth(clamp((t - 16.7) / 1.7));
  const ax = ax0 + away * 520;
  const ay = RIDGE_Y - 300 - away * 260 + 18 * Math.sin(t * 2.3);
  F.layer(1, () => {
    const top = fieldRidge(F, -6000, DITCH_X - DITCH_W / 2 + 10, RIDGE_Y, {seed: 2, path: 0.55, h: 80});
    fieldRidge(F, DITCH_X + DITCH_W / 2 - 10, 20000, RIDGE_Y, {seed: 2, path: 0.55, h: 80});
    ditchCut(F, DITCH_X, DITCH_W, top);
    dragonflies(F, {region: [ax - 70, ay - 40, ax + 70, ay + 40], n: 1, size: 44, seed: 3});
    // the dog: on the far side of the path, bounding level with him, then behind; it leaps the
    // ditch after him and runs on ahead when he slows
    const lag = 140 + 110 * Math.sin((t - B_T0) * 0.8 - 0.6) - 620 * smooth(clamp((t - 16.5) / 2));
    const dx = g.x - lag;
    const hop = clamp(1 - Math.abs(dx - DITCH_X) / 140);
    dog(F, {x: dx, y: top(dx) + 2 - 64 * Math.sin(Math.PI * hop * 0.5), h: 104, facing: 1, act: 'run', dist: dx,
      wag: 0.9});
    // the Boy: the leap blends in around its take-off; at the stop he looks up after the dragonfly
    let P: Pose = g.pose;
    const wj = clamp(1 - Math.abs(t - (LEAP + 0.2)) / 0.55);
    if (wj > 0) P = blend(g.pose, jumpAt(t, LEAP, 0.56, 0.42), smooth(clamp(wj * 2)));
    const stop = smooth(clamp((t - 17.2) / 0.6));
    if (stop > 0) P = blend(P, over(idle(t, 1), lookUp(0.75)), stop);
    const fc = faceAt(t, [[B_T0, FACES.smile], [13.9, FACES.determined], [14.3, FACES.laugh], [15.6, FACES.smile],
      [17.3, FACES.wonder]]);
    person(F, BOY, {x: g.x, y: top(g.x) + 10, h: BOY.h, view: 'side', facing: 1, pose: P, face: fc, sway: g.sway, t,
      look: [0.8, -0.5 - 0.4 * stop]});
  });
  // the near paddy's rice in front of the ridge, tips swaying below his feet
  riceRow(F, 1.25, {y: layerY(F, 1.25, 1010), h: 120, seed: 4, density: 7});
}

/** The irrigation ditch cutting the ridge: a notch with earth banks, the channel running toward
 *  the camera with a strip of water mirroring the sky. */
function ditchCut(F: Frame, x: number, w: number, top: (x: number) => number): void {
  const c = F.ctx;
  const yT = top(x);
  const [, , , b] = F.view(1, 60);
  const bank = (s: -1 | 1) => {
    c.beginPath();
    c.moveTo(x + s * (w / 2 + 26), yT - 3);
    c.bezierCurveTo(x + s * (w / 2 - 6), yT, x + s * w * 0.32, yT + 40, x + s * w * 0.2, yT + 66);
    c.lineTo(x + s * w * 0.26, b);
    c.lineTo(x + s * (w / 2 + 26), b);
    c.closePath();
    // the left bank faces the low sun ahead (lit), the right one is turned away
    c.fillStyle = css(F.tone([0.5, 0.4, 0.3], 1, s < 0 ? 0.8 : 0.25));
    c.fill();
  };
  // the water first, the banks over its edges
  const wx = w * 0.24;
  const g = c.createLinearGradient(0, yT + 60, 0, b);
  g.addColorStop(0, css(F.light.horizon));
  g.addColorStop(1, css(F.tone(F.light.upper, 0.9, 0.5)));
  c.fillStyle = g;
  c.fillRect(x - wx - 6, yT + 60, 2 * wx + 12, b - yT);
  bank(-1);
  bank(1);
  c.fillStyle = css(F.light.sun, 0.55);
  c.fillRect(x - wx * 0.6, yT + 70, wx * 1.1, 2.5);
}

// ---- C, 18.48 - 24.73: departure 1 ------------------------------------------------------------------------
const C_Z0 = 2150;
const C_K = 1.0;
const C_V = 104;
const C_KEYS = [[18.48, 0], [19.3, 0], [19.9, C_V], [24.73, C_V]] as const;
const pathX = (z: number) => FIELD_PATH_X + 120 * (2 * fbm(z / 1500, 40, 2) - 1);

function departure(F: Frame): void {
  const t = F.t;
  F.light = mixLight(LIGHTS.sunrise, LIGHTS.morning, 0.12);
  world(F, {hor: 540, g: 330, season: 'summer', wind: 0.3});
  F.cam = Cam.at(1110, 540, 1);
  const hB = BOY.h * C_K;
  const g = gaitAt(t, {t0: 18.48, x0: 0, h: hB, heads: BOY.heads, keys: C_KEYS, onBeat: true});
  const z = C_Z0 + g.d;
  const p = FOCAL / z;
  // the dog sits a little behind him and to the left, gets up as he goes and trots after him
  const dKeys = [[18.48, 0], [20.2, 0], [20.9, 150], [22.4, 112], [24.73, 108]] as const;
  const dd = distOf(t, 18.48, dKeys);
  const zd = C_Z0 - 330 + dd;
  const Xd = lerp(FIELD_PATH_X - 260, pathX(zd) - 30, smooth(clamp(dd / 420)));
  openingField(F, {ridge: false, mist: 0.55, smoke: 0.4, rows: 1, far: () => {
    const pd = FOCAL / zd;
    F.layer(pd, () => {
      dog(F, {x: gX(Xd, pd), y: groundY(F, pd), h: 112 * C_K * pd, facing: 1, act: t > 20.2 ? 'walk' : 'sit',
        dist: dd, wag: 0.8, look: 0.2});
    });
    F.layer(p, () => {
      person(F, BOY, {x: gX(pathX(z), p), y: groundY(F, p), h: hB * p, yaw: Math.PI * 0.94,
        pose: t < 19.3 ? idle(t, 1) : g.pose, face: FACES.smile, sway: g.sway, t});
    });
  }});
}

// ---- D, 24.73 - 29.13: the kite over the hill -------------------------------------------------------------
const D_KEYS = [[24.73, 280], [27.7, 280], [28.6, 0]] as const;
const hillTop = (x: number) => 905 - 300 * smooth(clamp((x - 200) / 1500)) + 18 * Math.sin(x / 260);

function kiteShot(F: Frame): void {
  const t = F.t;
  F.light = LIGHTS.noon;
  world(F, {hor: 640, g: 300, season: 'summer', wind: 0.55, windDir: -1});
  F.cam = Cam.at(980 + 120 * smooth(F.seg(24.73, 28.6)), 540, 1);
  sky(F);
  clouds(F, {p: 0.03, kind: 'cumulus', n: 3, y0: 470, y1: 560, size: 1.7, tower: 1, seed: 21});
  clouds(F, {p: 0.05, kind: 'cumulus', n: 4, y0: 520, y1: 600, size: 0.9, tower: 0.5, seed: 22});
  range(F, 0.1, {height: 120, seed: 5, mist: 0.6});
  hills(F, 0.2, {height: 70, seed: 8, trees: 0.8});
  village(F, 0.3, {seed: 6, x0: -600, x1: 700, density: 0.6, trees: 0.8});
  paddiesT(F, {p0: 0.3, p1: 1.4, seed: 11, plot: 700, width: 1900, curve: 420, tilt: 0.03});
  const k = 0.7;
  const g = gaitAt(t, {t0: 24.73, x0: 520, h: BOY.h * k, heads: BOY.heads, keys: D_KEYS, onBeat: true});
  F.layer(1, () => {
    const top = meadow(F, hillTop, {x0: 150, x1: 4000, h: 30, flowers: 0.4, seed: 3});
    const y = top(g.x);
    const fc = blendFace(FACES.laugh, FACES.smile, F.ramp(28.4, 28.9));
    const arm = {rS: 2.45, rA: 0.35, rE: 0.25};
    const stop = smooth(clamp((t - 28.2) / 0.5));
    let P = over(g.pose, arm, 1);
    if (stop > 0) P = blend(P, over(over(idle(t, 1), arm), lookUp(0.6)), stop);
    const a = person(F, BOY, {x: g.x, y: y + 4, h: BOY.h * k, view: 'side', facing: 1, pose: P, face: fc,
      sway: g.sway + 0.2, t});
    const kp = kiteAt(t, 24.85, a.hands[1], 300, 640);
    kiteString(F, a.hands[1], kp.p, 0.1);
    kite(F, kp.p[0], kp.p[1], 70, kp.rot, t, 1);
  });
  F.layer(1.3, () => {
    grass(F, -600, 3000, (x) => hillTop(x) + 230, {h: 70, density: 1, seed: 6, flowers: 0.4});
  });
}

// ---- E, 29.13 - 33.24: on his back in the grass, seen from above -----------------------------------------
/** Where he lies (screen px) and how his body is turned: head up-left, feet down-right. */
const E_AT: Pt = [900, 560];
const E_ROT = -1.3;
const E_H = 430;

function grassShot(F: Frame): void {
  const t = F.t;
  F.light = mixLight(LIGHTS.noon, LIGHTS.afternoon, 0.25);
  // looking straight down: the ground fills the frame, so the horizon sits far above it
  world(F, {hor: -2000, g: 3000, season: 'summer', wind: 0.45, windDir: -1});
  // a very slow push in, down onto his face
  const z = 1.16 + 0.07 * smooth(F.seg(29.13, 33.24));
  F.cam = Cam.at(1000, 540, z).shake(t, 1.2, 4, 0.3);
  F.layer(1, () => {
    meadow(F, () => -400, {h: 40, flowers: 0.6, tufts: 1, seed: 4});
    // tufts scattered over the ground in uneven bands (each band a wandering line)
    for (let i = 0; i < 7; i++) {
      const y0 = 40 + i * 165 + 50 * Math.sin(i * 2.3);
      grass(F, -300, 2300, (x) => y0 + 60 * Math.sin(x / (230 + 40 * i) + i * 1.7), {h: 34 + 10 * (i % 3),
        density: 0.55 + 0.15 * (i % 2), seed: 40 + i, flowers: 0.35});
    }
    // the hat in the grass by his head
    strawHatFree(F, 610, 300, 62, -0.5, 0.9);
    const c = F.ctx;
    c.save();
    c.translate(E_AT[0], E_AT[1]);
    c.rotate(E_ROT);
    const br = Math.sin(t * 1.4);
    const a = person(F, BOY_BARE, {x: 0, y: E_H * 0.5, h: E_H, yaw: 0,
      pose: over(idle(t, 1, 0.4), {lA: 1.25, rA: 1.1 + 0.03 * br, lE: 0.35, rE: 0.5, lS: 0.1, rS: 0.1, lW: 0.18,
        rW: 0.12}),
      face: faceAt(t, [[29.13, FACES.peaceful], [32.55, FACES.peaceful], [33.05, FACES.smile]]), t});
    c.restore();
    // the kite string from his finger up out of the frame (the kite is high above the camera)
    const hand = a.hands[1];
    const cr = Math.cos(E_ROT);
    const sr = Math.sin(E_ROT);
    const hp: Pt = [E_AT[0] + hand[0] * cr - (hand[1] - 0) * sr, E_AT[1] + hand[0] * sr + hand[1] * cr];
    kiteString(F, hp, [hp[0] + 520 + 30 * Math.sin(t * 0.9), -200], 0.05);
    // the dog pads in from the right, stops by his side and flops down
    const tStop = 30.95;
    const dx = t < tStop ? 1420 + 320 * (tStop - t) : 1420;
    if (t > 29.4) {
      dogBlend(F, 31.25, 0.18, {x: dx, y: 720, h: 260, facing: -1, act: t < tStop ? 'walk' : 'stand', dist: -dx,
        wag: 0.7}, {x: dx + 10, y: 726, h: 260, facing: -1, act: 'lie', wag: 0.3, look: -0.1});
    }
  });
  cloudShadows(F, {y0: 0, y1: 1080, a: 0.28, scale: 1.4, seed: 2});
}

// ---- F, 33.24 - 36.21: the road out of the village ---------------------------------------------------------
/** The road from the hill's foot away to the hills: [ground X, depth] points. */
const FAR_ROAD: Array<[number, number]> = [[1500, 1.1], [1640, 0.8], [1560, 0.55], [1760, 0.38], [1700, 0.26],
  [1800, 0.2]];

function roadShot(F: Frame): void {
  const t = F.t;
  F.light = mixLight(LIGHTS.afternoon, LIGHTS.golden, 0.25);
  world(F, {hor: 470, g: 380, season: 'summer', wind: 0.3, windDir: -1});
  F.cam = Cam.at(960, 540, 1).shake(t, 1.0, 5, 0.3);
  sky(F);
  clouds(F, {p: 0.04, kind: 'cumulus', n: 3, y0: 230, y1: 330, size: 0.8, tower: 0.4, seed: 41});
  range(F, 0.09, {height: 190, seed: 9, mist: 0.65});
  hills(F, 0.18, {height: 90, seed: 10, trees: 0.8});
  paddiesT(F, {p0: 0.2, p1: 1.2, seed: 12, plot: 700, width: 1900, curve: 420, tilt: -0.03});
  path(F, FAR_ROAD, 110);
  // the coach far off where the road meets the hills, going away, dust behind it
  const u = clamp((t - 33.24) / 3.2);
  const pc = lerp(0.3, 0.24, u);
  const Xc = lerp(1730, 1760, u);
  const [cx, cy] = gpt(F, Xc, pc);
  F.screen(() => {
    F.ctx.save();
    F.ctx.translate(cx, cy);
    bus(F, 0, 0, {x: (t - 33.24) * 90, v: 90, a: 0}, {kind: 'coach', m: 7, dust: 1, seed: 2});
    F.ctx.restore();
  });
  F.layer(0.4, () => tree(F, gX(900, 0.4), groundY(F, 0.4), {kind: 'camphor', h: 260, seed: 6}));
  F.layer(1, () => {
    // the hill he sits on, its foot running on along the bottom of the frame (the road comes out
    // from behind it)
    const top = meadow(F, (x) => 830 + 60 * smooth(clamp((x - 300) / 900)), {x0: -400, x1: 2400, h: 40, flowers: 0.5,
      seed: 7});
    const yb = top(560);
    strawHatFree(F, 330, top(330) - 8, 52, 0.15, 1.0);
    const quiet = F.ramp(34.1, 34.9);
    const P = blend(sitGround(1), sitGround(0.15), F.ramp(33.24, 34.3));
    person(F, BOY_BARE, {x: 560, y: yb + 10, h: BOY.h * 1.6, yaw: Math.PI * 0.56,
      pose: over(P, turnHead(-0.1 * quiet, 0.06 * quiet)), face: blendFace(FACES.smile, FACES.wistful, quiet), t,
      look: [0.5, -0.1]});
    // the dog sits at his right and nudges his hand
    const nudge = t > 35.3 ? Math.sin(Math.PI * clamp((t - 35.3) / 0.5)) : 0;
    dog(F, {x: 830 - 22 * nudge, y: top(830) + 16, h: 170, facing: -1, act: 'sit', t, look: -0.05 - 0.3 * nudge,
      wag: 0.5});
  });
  F.layer(1.35, () => grass(F, -400, 1500, (x) => 1010 + 20 * Math.sin(x / 150), {h: 80, density: 0.9, seed: 9}));
}

const SHOTS: Shot[] = [
  {t0: 0, draw: dawn, name: 'dawn'},
  {t0: 9.75, draw: ridgeRun, name: 'ridge run', enter: {kind: 'dissolve', dur: 0.9}},
  {t0: 18.48, draw: departure, name: 'departure 1'},
  {t0: 24.73, draw: kiteShot, name: 'kite'},
  {t0: 29.13, draw: grassShot, name: 'grass'},
  {t0: 33.24, draw: roadShot, name: 'the road'},
  {t0: 36.21, draw: windowShot, name: 'new year window'},
  {t0: 38.31, draw: doorwayShot, name: 'departure 2'},
  {t0: 42.27, draw: fireworksShot, name: 'fireworks'},
  {t0: 46.45, draw: bagsShot, name: 'the coach', enter: {kind: 'dissolve', dur: 1.4}},
  {t0: 50.97, draw: afterBusShot, name: 'after the coach'},
  {t0: 54.19, draw: entranceSummer, name: 'summer', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 56.42, draw: entranceAutumn, name: 'autumn', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 58.64, draw: entranceWinter, name: 'winter', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 60.86, draw: entranceSpring, name: 'spring', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 63.08, draw: leavingShot, name: 'leaving', enter: {kind: 'dissolve', dur: 0.8}},
  {t0: 69.75, draw: wideBusShot, name: 'minibus away'},
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
