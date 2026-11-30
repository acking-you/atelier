/**
 * Part 5, the field: from the village road to the end (288.36 to 337.5), STORYBOARD.md part 5
 * from 288.36. The emotional landing: the Boy runs on into the sunrise and the light takes him;
 * the Man stays, puts on the hat, smiles, and walks back toward his life. Shot list (bars at
 * 289.75 291.97 294.19 296.42 298.64 300.86 303.08 305.31 307.53 309.75 311.97 314.19 316.42 318.64
 * 320.87 323.08 325.31 327.53 329.75 331.97 334.19; LRC 59 @ 288.36, LRC 60 @ 304.04):
 *
 *   P 288.36 - 296.42  the village road, side view, leftward (the run's hand-off, closer): the Man
 *                      slows, stops by 291.4, hands on his knees, breathing on the beat; the Boy runs
 *                      on and turns off the road onto a ridge into the paddies, toward the low sun;
 *                      concrete poles along the field edge, a low cable along the top of the frame
 *   Q 296.42 - 303.08  behind the Man, low: he straightens, the hat in his hand; far down the ridge
 *                      path the Boy runs into the sunrise, small and bright
 *   R 303.08 - 305.31  the opening's composition, the light it began with: the Boy on the far ridge
 *                      path; he stops (304.6)
 *   S 305.31 - 309.75  closer, against the sun: he turns, waves with his whole arm, a huge smile
 *   T 309.75 - 314.30  the opening's composition: he runs into the sun; the gold bloom takes him
 *                      (311 to 312.4); dragonflies lift where he was; the band ends on 314.30
 *   U 314.30 - 325.31  low camera, the sky two thirds of the frame: the Man in three quarters on the
 *                      right third, in the rice, the wind in his hair, shirt and lanyard; he looks
 *                      down at the hat in his hands, turns it once, one breath; he puts it on on the
 *                      bar at 318.64 (too small: it perches, the cowlick pokes out); the eyes
 *                      soften, a small smile, a look out over the field where the Boy went; the
 *                      caption writes itself in the sky above him; from 323.35 he turns and walks
 *                      off right (first step on the beat at 323.66)
 *   V 325.31 - 337.5   (a cut on the bar) wide, the opening's field in clear morning: he walks back
 *                      right toward the village, where Grandma's chimney smokes, a thin column
 *                      bending with the wind; from 329 the camera tilts up to the sky (the opening's
 *                      tilt reversed) and the smoke slides out of the frame; black on the last sound
 *                      (fade 333 to 335.3)
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, lightPath, mixLight} from '../kit/light';
import {Pt, TAU, clamp, css, fbm, hex, lerp, smooth, smoother} from '../kit/core';
import {beatAt} from '../kit/timeline';
import {Clock, Shot, cutsOf, sequence} from '../film/shots';
import {BAND_END, CAPTION_T0, LAST_SOUND, PART} from '../film/story';
import {
  FOCAL, clouds, dragonflies, fieldRidge, gX, goldBloom, godRays, grass, groundY, hills, mist, paddies, range,
  riceRow, sky, smoke, tree, village, wind, world,
} from '../kit/world';
import {
  FACES, Pose, REACH, blend, blendFace, faceAt, gaitAt, hero, idle, lookUp, over, person, turnHead, wave, withReach,
} from '../kit/people';
import type {Anchors} from '../kit/people';
import {Pen, ell} from '../kit/people/paint';
import {strawHatFree} from '../kit/people/props';
import {nearPole, poleCable, villageHouse, villageRoad} from '../kit/sets/village';
import {
  FIELD_PATH_X, chimneySmoke, cowlickTuft, distOf, hatInHand, layerY, openingField, setM, smallHatOn,
} from './_vil_kit';

export const SPAN: [number, number] = [PART.field[0], PART.field[1]];

/** The Man as the run back leaves him: work clothes, no laptop bag (a5_run draws him without it). */
const MAN = hero(26, {backpack: false});
const CHILD = hero(8); // hatless now: the hat is in the Man's hand

/** Breathing hard after the run: the chest and shoulders rise on every beat, easing off by `calm`. */
function heave(t: number, calm: number): Partial<Pose> {
  const [, f] = beatAt(t);
  const b = Math.sin(f * Math.PI * 2) * (1 - calm);
  return {breath: 2.2 * b, bob: -0.006 * b, lS: 0.06 + 0.05 * b, rS: 0.06 + 0.05 * b, tilt: 0.04 * b};
}

// ---- P, 288.36 - 296.42: the village road --------------------------------------------------------------
const P_T0 = 288.36;
const P_K = 0.9;
const P_MAN_KEYS = [[P_T0, 560], [289.4, 470], [290.4, 230], [291.4, 0]] as const;
const P_BOY_V = 520;
const P_TURN = 289.4;
const P_BOY_X0 = -880;
const P_TURN_X = P_BOY_X0 - P_BOY_V * (P_TURN - P_T0);
const P_LIGHT: Light = {...mixLight(LIGHTS.morning, LIGHTS.sunrise, 0.6), sunX: 0.2};

function villageRoadShot(F: Frame): void {
  const t = F.t;
  F.light = P_LIGHT;
  world(F, {hor: 470, g: 380, season: 'summer', wind: 0.35, windDir: 1});
  const g = gaitAt(t, {t0: P_T0, x0: 0, h: MAN.h * P_K, heads: MAN.heads, dir: -1, keys: P_MAN_KEYS, onBeat: true});
  F.cam = new Cam(g.x - 300, 560, 1);
  sky(F);
  clouds(F, {p: 0.04, kind: 'stratus', n: 5, y0: 330, y1: 440, seed: 71});
  range(F, 0.09, {height: 200, seed: 6, mist: 0.75});
  hills(F, 0.2, {height: 70, seed: 7, trees: 0.7});
  village(F, 0.28, {seed: 3, x0: 1200, x1: 4000, density: 0.6, trees: 0.8});
  paddies(F, {p0: 0.25, p1: 0.97, seed: 9, mist: 0.7, flood: 0.3, path: {X: P_TURN_X, w: 64, bend: 60}});
  mist(F, 0.34, {h: 50, alpha: 0.5, seed: 6});
  // the last houses of the village on the right, trees among them (far enough to read as houses)
  const pm = 0.45;
  F.layer(pm, () => {
    const y = groundY(F, pm);
    tree(F, 900, y + 6, {kind: 'camphor', h: 300, seed: 4});
    villageHouse(F, 1080, y, {m: setM(P_K) * pm, seed: 14, floors: 2, depth: 0});
    villageHouse(F, 1750, y, {m: setM(P_K) * pm, seed: 8, floors: 1, depth: 0});
    tree(F, 2250, y + 6, {kind: 'broadleaf', h: 240, seed: 5});
  });
  F.layer(0.9, () => {
    const y = groundY(F, 0.9);
    // the road's poles, concrete, shaded round by the low sun; a low cable glimpsed along the top
    const m = setM(P_K) * 0.9;
    const at = [-2600, -1500, -380, 760, 1880].map((x, i) => nearPole(F, x, y, {m, seed: 40 + i, h: 8.4, haze: 0.07,
      notice: i % 2 === 0}));
    poleCable(F, at.map((f) => f(3.85)), m);
  });
  const yR = groundY(F, 1);
  F.layer(1, () => villageRoad(F, -9000, 9000, yR - 30, yR + 400, {seed: 7, wet: 0.2, m: setM(P_K)}));
  // the Boy: on the road ahead, then off it onto the ridge path into the field
  const turn = smooth(clamp((t - P_TURN) / 0.45));
  if (t < P_TURN) {
    const gb = gaitAt(t, {t0: P_T0, x0: P_BOY_X0, h: CHILD.h * P_K, heads: CHILD.heads, dir: -1, speed: P_BOY_V,
      onBeat: true});
    F.layer(1, () => person(F, CHILD, {x: gb.x, y: yR + 20, h: CHILD.h * P_K, view: 'side', facing: -1, pose: gb.pose,
      face: FACES.laugh, sway: gb.sway, t, selfLight: 1}));
  } else {
    const gb = gaitAt(t, {t0: P_TURN, x0: 0, h: CHILD.h * P_K, heads: CHILD.heads, speed: P_BOY_V, onBeat: true});
    const z = FOCAL / 1.0 + gb.d;
    const p = FOCAL / z;
    F.layer(p, () => person(F, CHILD, {x: gX(P_TURN_X, p) - (1 - turn) * 40, y: groundY(F, p) + 20 * p, h: CHILD.h * P_K * p,
      yaw: -lerp(Math.PI / 2, Math.PI * 0.96, turn), pose: gb.pose, face: FACES.laugh, sway: gb.sway, t, selfLight: 1}));
  }
  // the Man slows, stops, bends with his hands on his knees, straightens
  F.layer(1, () => {
    const bend = smooth(clamp((t - 291.2) / 0.55)) * (1 - smooth(clamp((t - 294.0) / 0.9)));
    const calm = smooth(clamp((t - 293.0) / 3.4));
    let P: Pose = over(g.pose, {rS: 0.35, rE: 0.5});
    const stand = over(over(idle(t, 7), heave(t, calm)), {...turnHead(0.25), rS: 0.15, rE: 0.4});
    P = blend(P, stand, smooth(clamp((t - 290.9) / 0.6)));
    // hands on his knees (the pose proof's third try)
    const bent = over(stand, {lean: 0.85, tilt: -0.55, lH: 0.25, rH: 0.2, lK: 0.45, rK: 0.4, lS: -0.1, rS: -0.1,
      lE: 0.05, rE: 0.05, lA: 0.2, rA: 0.2});
    P = blend(P, bent, bend);
    const fc = faceAt(t, [[P_T0, FACES.determined], [290.2, FACES.tired], [294.4, FACES.wistful]]);
    const a = person(F, MAN, {x: g.x, y: yR + 60, h: MAN.h * P_K, view: 'side', facing: -1, pose: P, face: fc,
      sway: g.sway, t, look: [-0.8, -0.1]});
    hatInHand(F, a, 1, t);
  });
  F.layer(1.3, () => grass(F, -9000, 9000, layerY(F, 1.3, 975), {h: 70, density: 0.8, seed: 12, flowers: 0.3}));
}

// ---- Q, 296.42 - 303.08: behind the Man, the Boy far down the ridge path --------------------------------
const Q_PATH = 1060;
const qPathX = (z: number) => Q_PATH + 90 * (2 * fbm(z / 1500, 49, 2) - 1);

function behindShot(F: Frame): void {
  const t = F.t;
  F.light = {...LIGHTS.sunrise, sunX: 0.57, sunAlt: 80};
  world(F, {hor: 520, g: 330, season: 'summer', wind: 0.35});
  F.cam = new Cam(960, 540, 1).shake(t, 1.0, 9, 0.3);
  sky(F);
  clouds(F, {p: 0.04, kind: 'stratus', n: 4, y0: 360, y1: 470, seed: 81});
  range(F, 0.08, {height: 220, seed: 1, mist: 0.75});
  range(F, 0.14, {height: 100, seed: 2, rough: 0.5, scale: 0.6, mist: 0.75});
  paddies(F, {p0: 0.3, p1: 1.6, seed: 9, flood: 0.35, mist: 0.6, path: {X: Q_PATH, w: 70, bend: 90}});
  mist(F, 0.36, {h: 60, alpha: 0.5, seed: 1});
  // the Boy running away down the path, into the sunrise
  const gb = gaitAt(t, {t0: 296.42, x0: 0, h: CHILD.h, heads: CHILD.heads, speed: 520, onBeat: true});
  const z = FOCAL / 0.5 + gb.d;
  const p = FOCAL / z;
  F.layer(p, () => person(F, CHILD, {x: gX(qPathX(z), p), y: groundY(F, p), h: CHILD.h * 0.9 * p, yaw: Math.PI * 0.97,
    pose: gb.pose, face: FACES.laugh, sway: gb.sway, t, selfLight: 1}));
  godRays(F, {a: 0.25});
  // the Man in the foreground, his back to us, the hat hanging from his hand
  F.layer(1, () => {
    const calm = smooth(clamp((t - 296.42) / 5));
    const up = smooth(clamp((t - 296.6) / 1.2));
    const P = over(blend(over(idle(t, 7), {lean: 0.18, tilt: 0.15}), idle(t, 7), up), heave(t, 0.4 + 0.6 * calm));
    const a = person(F, MAN, {x: 600, y: 1080, h: MAN.h * 1.55, yaw: Math.PI * 0.8, pose: over(P, {rS: 0.1, rE: 0.35}),
      face: FACES.wistful, t});
    hatInHand(F, a, 1, t);
  });
}

// ---- R, S, T: the field at sunrise ------------------------------------------------------------------------
const FIELD_LIGHT = mixLight(LIGHTS.dawn, LIGHTS.sunrise, 0.35);
const R_T0 = 303.08;
const R_KEYS = [[R_T0, 400], [304.1, 400], [304.6, 0]] as const;
const T_T0 = 309.75;
const T_KEYS = [[T_T0, 0], [310.2, 0], [310.6, 430], [313, 430]] as const;
const BLOOM: [number, number] = [310.95, 312.4];
const fieldPathX = (z: number) => FIELD_PATH_X + 120 * (2 * fbm(z / 1500, 40, 2) - 1);
const R_Z0 = FOCAL / 0.64;
const zStop = R_Z0 + distOf(305, R_T0, R_KEYS);

/** Where the Boy is on the far ridge path at t (depth z), and his gait. */
function boyOnPath(t: number): {z: number; pose: Pose; sway: number; yaw: number; run: boolean} {
  if (t < T_T0) {
    const g = gaitAt(t, {t0: R_T0, x0: 0, h: CHILD.h * 0.9, heads: CHILD.heads, keys: R_KEYS, onBeat: true});
    const stop = smooth(clamp((t - 304.5) / 0.5));
    return {z: R_Z0 + g.d, pose: blend(g.pose, idle(t, 1), stop), sway: g.sway, yaw: Math.PI * 0.97, run: g.v > 1};
  }
  const g = gaitAt(t, {t0: T_T0, x0: 0, h: CHILD.h * 0.9, heads: CHILD.heads, keys: T_KEYS, onBeat: true});
  const turn = smooth(clamp((t - T_T0) / 0.4));
  return {z: zStop + g.d, pose: g.v > 1 ? g.pose : idle(t, 1), sway: g.sway, yaw: lerp(0.2, Math.PI * 0.97, turn),
    run: g.v > 1};
}

function fieldWide(F: Frame, s: Clock, end: boolean): void {
  const t = F.t;
  F.light = FIELD_LIGHT;
  world(F, {hor: 500, g: 420, season: 'summer', wind: 0.35});
  F.cam = new Cam(960, 540, 1);
  const b = boyOnPath(t);
  const p = FOCAL / b.z;
  const X = fieldPathX(b.z);
  const gone = end && t > BLOOM[1];
  const pos = F.lcam(p).toScreen(gX(X, p), groundY(F, p) - CHILD.h * 0.9 * p * 0.45);
  openingField(F, {mist: 0.7, smoke: 0.5, far: () => {
    if (!gone) {
      F.layer(p, () => person(F, CHILD, {x: gX(X, p), y: groundY(F, p), h: CHILD.h * 0.9 * p, yaw: b.yaw, pose: b.pose,
        face: FACES.laugh, sway: b.sway, t, selfLight: 1}));
    }
    if (end) {
      const pz = FOCAL / (zStop + distOf(BLOOM[1] - 0.1, T_T0, T_KEYS));
      const lx = gX(fieldPathX(FOCAL / pz), pz);
      const ly = groundY(F, pz);
      F.layer(pz, () => dragonflies(F, {region: [lx - 260, ly - 260, lx + 260, ly - 40], n: 7, size: 24, seed: 5,
        lift: {t0: BLOOM[1] - 0.2, x: lx, y: ly - 30}}));
    }
  }});
  if (end) goldBloom(F, pos[0], pos[1], {t0: BLOOM[0], t1: BLOOM[1], r: 110, hold: 1.7});
  void s;
}

const fieldStart = (F: Frame, s: Clock) => fieldWide(F, s, false);
const fieldEnd = (F: Frame, s: Clock) => fieldWide(F, s, true);

/** S: closer on the Boy against the sun; he turns back, waves with his whole arm, a huge smile. */
function waveShot(F: Frame): void {
  const t = F.t;
  F.light = {...FIELD_LIGHT, sunX: 0.6, sunAlt: 120};
  world(F, {hor: 600, g: 250, season: 'summer', wind: 0.45});
  F.cam = new Cam(960, 540, 1).shake(t, 0.8, 11, 0.3);
  sky(F);
  clouds(F, {p: 0.04, kind: 'stratus', n: 4, y0: 450, y1: 560, seed: 91});
  range(F, 0.08, {height: 230, seed: 1, mist: 0.8});
  range(F, 0.13, {height: 110, seed: 2, rough: 0.5, scale: 0.6, mist: 0.8});
  paddies(F, {p0: 0.3, p1: 1.5, seed: 9, flood: 0.35, mist: 0.6, path: {X: 990, w: 90, bend: 60}});
  F.layer(0.5, () => {
    tree(F, 1600, groundY(F, 0.5) + 4, {kind: 'camphor', h: 330, seed: 9});
  });
  mist(F, 0.42, {h: 60, alpha: 0.45, seed: 3});
  godRays(F, {a: 0.3});
  F.layer(1, () => {
    const turn = smooth(clamp((t - 305.55) / 0.55));
    const away = smooth(clamp((t - 309.35) / 0.4));
    const yaw = lerp(lerp(Math.PI * 0.97, 0.18, turn), Math.PI * 0.97, away);
    const arm = smooth(clamp((t - 306.15) / 0.3)) * (1 - smooth(clamp((t - 309.0) / 0.35)));
    // the whole arm up and out to the side, swinging over his head (the kit's big wave reaches
    // forward, toward the lens, when he faces us)
    const sw = Math.sin(t * 9);
    const P = over(idle(t, 1), {rS: 0.35, rA: 2.62 + 0.28 * sw, rE: 0.3 + 0.12 * sw, rF: 0.3 * sw, roll: 0.03 * sw,
      lA: 0.25});
    const pose = blend(idle(t, 1), P, arm);
    const fc = faceAt(t, [[305.31, FACES.smile], [306.0, FACES.laugh]]);
    // his own light, as everywhere else he appears (the kit's rim follows the hair's outer edge only)
    person(F, CHILD, {x: 960, y: groundY(F, 1) + 20, h: CHILD.h * 1.85, yaw, pose, face: fc, t, selfLight: 1,
      wind: 0.5, sway: 0.25});
  });
}

// ---- U, 314.30 - 325.31: the Man alone with the hat -----------------------------------------------------------
// A low camera (the horizon at y 680: the sky takes the upper two thirds, the caption's band y 280 to
// 372 plain), the Man on the right third in a three-quarter view toward the left, where the Boy went;
// the key from there too. The acting: he looks down at the hat in his hands (from the cut), turns it
// once round (315.15 to 316.95: the band's knot comes round the front), one breath, the shoulders up
// and down (317.0 to 318.05), a dip and the lift, the hat on on the bar (318.64, too small: it
// perches, the cowlick out), pressed on, the far hand down, then the near one (319.0 to 319.7); the
// eyes soften (319.3), a small smile (319.9), a look out over the field (321), the head comes round
// first (323.1), then he turns right and walks off at the pace of the wide that follows (the first
// step on the beat at 323.66).
const U_LIGHT0: Light = {...LIGHTS.sunrise, front: 0.55, sunA: 0, glowA: 0.3, sunX: 0.22};
const U_LIGHT1: Light = {...LIGHTS.morning, front: 0.6, sunA: 0, glowA: 0.2, sunX: 0.25};
const U_K = 1.95;
const HAT_ON = CAPTION_T0; // 318.64, the bar line
const U_X = 1290; // the right third
const U_Y = 1190; // his feet, under the frame (the rice at his knees)
const U_YAW = -0.8; // three quarters toward the left
const U_WALK = 323.66; // the first step, on a beat
const U_V = 420; // about 1 m/s at this size, the wide's pace
/** He wears his own lanyard here, drawn swinging in the wind (the kit's hangs still). */
const MAN_U = {...MAN, outfit: {...MAN.outfit, neck: null}};

const seg = (t: number, a: number, b: number) => smooth(clamp((t - a) / (b - a)));
/** A hump 0 -> 1 -> 0 over [a, b]. */
const bump = (t: number, a: number, b: number) => (t > a && t < b ? Math.sin(Math.PI * (t - a) / (b - a)) : 0);

function hatShot(F: Frame): void {
  const t = F.t;
  F.light = lightPath(t, [[314.3, U_LIGHT0], [330, U_LIGHT1]]);
  world(F, {hor: 680, g: 150, season: 'summer', wind: 0.6, gust: 0.9, windDir: 1});
  // a slow push in while he looks at the hat, held from the hat on
  const push = seg(t, 314.3, HAT_ON);
  F.cam = Cam.lerp(new Cam(960, 540, 1), new Cam(1010, 560, 1.06), push).shake(t, 0.6, 13, 0.25);
  sky(F, {sun: false});
  // only thin stratus along the horizon: the caption's sky stays plain
  clouds(F, {p: 0.05, kind: 'stratus', n: 5, y0: 600, y1: 660, seed: 101, alpha: 0.6});
  range(F, 0.1, {height: 90, seed: 4, mist: 0.65});
  village(F, 0.3, {seed: 2, x0: 1700, x1: 2600, trees: 0.8});
  paddies(F, {p0: 0.3, p1: 2.2, seed: 9, flood: 0.25, sheen: 1, mist: 0.4});
  F.layer(1, () => riceRow(F, 1, {y: 1000, h: 110, seed: 5, density: 6}));
  const turn = seg(t, 323.35, 324.0);
  const g = gaitAt(t, {t0: U_WALK, x0: U_X, h: MAN.h * U_K, heads: MAN.heads, dir: 1,
    keys: [[U_WALK, 0], [324.2, U_V], [330, U_V]], onBeat: true});
  F.layer(1, () => {
    const x = t > U_WALK ? g.x : U_X;
    const w = clamp(wind(F, x) * 1.2, -1, 1);
    // the shot opens on him looking down at the hat (the last of the bow still going)
    const bow = lerp(0.6, 1, seg(t, 314.3, 315.1)) * (1 - seg(t, 317.9, 318.35));
    const inhale = bump(t, 317.0, 317.95);
    const exhale = bump(t, 317.55, 318.05);
    const dip = bump(t, 317.95, 318.2);
    const lift = seg(t, 318.08, HAT_ON);
    const press = bump(t, HAT_ON, 319.1);
    // letting go: the far hand first, the near one after a last touch to the brim
    const dropR = seg(t, 319.0, 319.45);
    const dropL = seg(t, 319.2, 319.7);
    const out = seg(t, 321.0, 321.9) * (1 - seg(t, 323.0, 323.45));
    const lead = seg(t, 323.1, 323.5) * (1 - seg(t, 323.6, 324.0));
    // the body: settling from the run, the bow, the breath, the look out
    let P: Pose = over(idle(t, 7, 0.6), heave(t, 0.7 + 0.3 * seg(t, 314.3, 316)));
    P = over(P, {tilt: P.tilt + 0.78 * bow - 0.18 * inhale + 0.08 * dip - 0.12 * out,
      lean: 0.07 * bow - 0.03 * inhale + 0.04 * dip, turn: P.turn - 0.5 * out + 0.5 * lead,
      breath: P.breath + 4 * inhale - 1.5 * exhale, bob: P.bob - 0.01 * dip});
    // the arms at rest, a little uneven (the weight on one leg)
    P = over(P, {lS: 0.1 + 0.03 * Math.sin(t * 0.9), rS: -0.02, lE: 0.42, rE: 0.28, lA: 0.2, rA: 0.16, lF: -0.2});
    if (t > U_WALK) P = blend(P, g.pose, seg(t, U_WALK, U_WALK + 0.4));
    const yaw = lerp(U_YAW, Math.PI / 2, turn);
    const look: Pt = [lerp(-0.3 - 0.6 * out + 0.6 * lead, 0.5, turn),
      lerp(lerp(0.15, 0.95, bow) * (1 - 0.35 * inhale), -0.2, out)];
    // the face: quiet; the eyes soften first, then a small smile
    const soft = seg(t, 319.3, 320.0);
    const smile = seg(t, 319.9, 320.9);
    let fc = blendFace(FACES.wistful, {...FACES.wistful, lid: 0.45, low: 0.1, browTilt: 0.3}, bow);
    fc = blendFace(fc, {...fc, lid: 0.7, browTilt: 0.4}, exhale * 0.8);
    fc = blendFace(fc, {...FACES.wistful, lid: 0.3, low: 0.45, browTilt: 0.15, smile: 0.35}, soft);
    // small, closed (the kit's mouth curve is shallow: 1 is a quiet smile at this size)
    fc = blendFace(fc, {...FACES.smile, smile: 1, wide: 1.1, low: 0.5, lid: 0.25, browUp: 0.05, browTilt: 0.1}, smile);
    // the wind from behind him (to screen right) streams his hair back; walking off with it at his
    // back, forward a little
    const opts = {x, y: U_Y, h: MAN.h * U_K, yaw, face: fc, t, look, wind: w,
      sway: lerp(0.1 + 0.45 * w, 0.5 * g.sway - 0.25 * w, turn)};
    // where the hat is: a dry run (off the canvas) for the body's anchors under this pose (the arms
    // do not move the head)
    F.ctx.save();
    F.ctx.translate(-1e5, 0);
    const a0 = person(F, MAN_U, {...opts, pose: P, lod: 0});
    F.ctx.restore();
    const u = a0.body.u;
    const R = a0.R * 0.78;
    const bw = R * 1.62;
    // in his hands before his stomach, the crown tipped toward his face; up in an arc over the head
    // and down onto it (the same place and angle as smallHatOn), pressed on once, let go
    const held: Pt = [lerp(a0.chest[0], a0.hip[0], 0.45) + Math.sin(yaw) * u * 0.6, lerp(a0.chest[1], a0.hip[1], 0.45)];
    const on: Pt = [a0.hat[0] + Math.sin(a0.headRot) * a0.R * 0.2, a0.hat[1] - a0.R * 0.22 + R * 0.06 * press];
    // the turn: slow, once round (the knot of the band shows across the front for most of a second)
    const su = clamp((t - 315.15) / 1.8);
    const spin = 0.6 * su + 0.4 * smooth(su);
    const wob = Math.sin(spin * TAU * 2) * 0.06 * Math.sin(Math.PI * spin);
    const hp: Pt = [lerp(held[0], on[0], lift) + Math.sin(yaw) * u * 0.2 * Math.sin(Math.PI * lift),
      lerp(held[1], on[1], lift) - Math.sin(Math.PI * lift) * u * 0.3];
    const rot = lerp(0.28 + wob, a0.headRot - 0.08, lift) + 0.05 * Math.sin(press * TAU);
    const tip = lerp(0.42, 0.12, lift);
    const end = (s: number): Pt => [hp[0] + s * bw * 0.88 * Math.cos(rot), hp[1] + s * bw * 0.88 * Math.sin(rot) + R * 0.12];
    // both hands on the brim (his left, the near one, at its right end), then let go
    let PA = P;
    if (dropL < 1) {
      PA = {...P};
      const tz = u * 0.45;
      // as the hat goes up the near elbow swings out to his side (the reach alone bends it forward,
      // across the chest)
      const kOut = seg(t, 318.1, 318.5);
      for (const [s, wd] of [['l', dropL], ['r', dropR]] as const) {
        const i = s === 'l' ? 0 : 1;
        const sh = s === 'l' ? a0.skel.la.a : a0.skel.ra.a;
        // the hand's way down: from the brim past the front of the shoulder to where the pose has it
        const e0 = end(s === 'l' ? 1 : -1);
        const m: Pt = [sh.x + Math.sin(yaw) * u * 0.3, sh.y + u * 0.15];
        const h1 = a0.hands[i];
        const v = smooth(wd);
        const tg: Pt = [(1 - v) ** 2 * e0[0] + 2 * (1 - v) * v * m[0] + v * v * h1[0],
          (1 - v) ** 2 * e0[1] + 2 * (1 - v) * v * m[1] + v * v * h1[1]];
        const ik = withReach(a0.body, P, x, U_Y, yaw, s, tg[0], tg[1], 1, tz);
        let S = ik[`${s}S`];
        let A = ik[`${s}A`];
        let E = ik[`${s}E`];
        let Fa = ik[`${s}F`];
        const ko = s === 'l' ? kOut * (1 - smooth(clamp(v / 0.5))) : 0;
        if (ko > 0) ({S, A, E, F: Fa} = elbowOut(a0, P, yaw, tg, tz, lerp(A, 0.95, ko), ko));
        const back = smooth(clamp((v - 0.6) / 0.4));
        PA[`${s}S`] = lerp(S, P[`${s}S`], back);
        PA[`${s}A`] = lerp(A, P[`${s}A`], back);
        PA[`${s}E`] = lerp(E, P[`${s}E`], back);
        PA[`${s}F`] = lerp(Fa, P[`${s}F`], back);
      }
    }
    const a = person(F, MAN_U, {...opts, pose: PA, between: (b) => lanyard(F, b, w, t)});
    // the hat over him always (in his hands it is nearer than his body), the thumbs over its brim
    strawHatFree(F, hp[0], hp[1], R, rot, tip);
    if (spin > 0 && spin < 1) bandKnot(F, hp, R, rot, tip, spin);
    if (t >= HAT_ON) cowlickTuft(F, a);
    if (dropR < 0.05) thumbs(F, a, rot);
  });
  // the rice before him, at his thighs, combed by the gusts
  riceRow(F, 1.12, {y: layerY(F, 1.12, 1010), h: 135, seed: 8, density: 8});
}

/** His lanyard and badge: the cord from the collar, the badge swinging out with the wind. */
/** The near (left) arm's angles putting its wrist on screen point tg with the upper arm raised out
 *  to the side by A0 (rig.ts limbDir: lateral sin A, then the swing S in the tilted plane; the
 *  forearm's own F brings it back in). The kit's reach keeps the elbow in the swing plane, so a hand
 *  raised to the side of the head brings the elbow forward across the chest; with A0 its depth goes
 *  from the reach's (tz in front of the shoulder, k = 0) to the side of the head (k = 1). */
function elbowOut(a0: Anchors, p: Pose, yaw: number, tg: Pt, tz: number, A0: number,
  k: number): {S: number; A: number; E: number; F: number} {
  const B = a0.body;
  const sh = a0.skel.la.a;
  const c = Math.cos(yaw);
  const s = Math.sin(yaw);
  const L = B.arm * 0.5;
  const Dm = 2 * L * REACH;
  const dx = tg[0] - sh.x;
  let by = tg[1] - sh.y;
  // the depth of the hand before the shoulder plane: the reach's own, then beside the head
  const kz = clamp(Math.sqrt(Math.max(0, Dm * Dm - dx * dx - by * by)) / Math.max(1e-6, Math.abs(tz * c)), 0, 1);
  const dd = lerp(tz * kz * c, B.u * 0.1, k);
  let bx = dx * c - dd * s;
  let bz = dx * s + dd * c;
  const n = Math.hypot(bx, by, bz);
  if (n > Dm) {
    bx *= Dm / n;
    by *= Dm / n;
    bz *= Dm / n;
  }
  const ca = Math.cos(A0);
  const sa = Math.sin(A0);
  const q = ((bx * bx + by * by + bz * bz) / (2 * L) - bx * sa) / ca;
  const rho = Math.max(1e-6, Math.hypot(by, bz));
  const S = Math.atan2(bz, by) - Math.acos(clamp(q / rho, -1, 1));
  const el: [number, number, number] = [L * sa, L * ca * Math.cos(S), L * ca * Math.sin(S)];
  const d2 = [(bx - el[0]) / L, (by - el[1]) / L, (bz - el[2]) / L];
  const AF = Math.asin(clamp(d2[0], -1, 1));
  let E = Math.atan2(d2[2], d2[1]) - S;
  while (E > Math.PI) E -= TAU;
  while (E <= -Math.PI) E += TAU;
  return {S: S - p.lean, A: A0, E, F: AF - A0};
}

/** His lanyard and badge: the cord from the collar, the badge swinging out with the wind. */
function lanyard(F: Frame, a: Anchors, w: number, t: number): void {
  const B = a.body;
  const n = a.skel.neck;
  const s = Math.sin(a.yaw);
  const cz = Math.cos(a.yaw);
  const pen = new Pen(F, B.u);
  const T = pen.tones(hex('#2F6FB0'));
  const card = pen.tones(hex('#F5F3EE'));
  const L = B.T * 0.5;
  const th = 0.35 * w + 0.05 * Math.sin(t * 5.3) + 0.03 * Math.sin(t * 8.1);
  const px = n.x + s * B.sw * 0.5 * 0.3 + s * B.bd * 0.4;
  const bx = px + Math.sin(th) * L;
  const by = n.y + Math.cos(th) * L;
  const side = B.sw * 0.35 * Math.abs(cz);
  pen.line([[n.x - side + s * B.sw * 0.15, n.y + B.R * 0.04], [bx, by - B.u * 0.06],
    [n.x + side + s * B.sw * 0.15, n.y + B.R * 0.04]], B.u * 0.035, T.litS);
  const cw = B.u * 0.13 * (0.35 + 0.65 * Math.abs(cz));
  F.ctx.save();
  F.ctx.translate(bx, by);
  F.ctx.rotate(-th * 0.6);
  pen.shape((c, dx, dy) => c.roundRect(-cw + dx, -B.u * 0.05 + dy, 2 * cw, B.u * 0.3, B.u * 0.03), card, cw, 0.6, 0.5);
  F.ctx.fillStyle = T.litS;
  F.ctx.fillRect(-cw * 0.8, 0, cw * 1.6, B.u * 0.06);
  F.ctx.restore();
}

/** The knot of the hat's band (at its back, never seen in the other shots) coming round the front
 *  once as he turns the hat in his hands: the mark that shows the turn on a round hat. The band's
 *  geometry is strawHat's (wear.ts): its front arcs at -0.02 R and -0.2 R under the crown. */
function bandKnot(F: Frame, hp: Pt, R: number, rot: number, tip: number, spin: number): void {
  const th = -Math.PI / 2 + spin * TAU;
  const sn = Math.sin(th);
  if (sn <= 0.02) return;
  const yaw = Math.cos(tip) * 0.3;
  const bh = R * (0.2 + 0.12 * Math.abs(Math.cos(yaw)) + 0.15 * Math.abs(Math.sin(tip)));
  const kx = R * 0.86 * Math.cos(th);
  const ky = -R * 0.11 + bh * 0.43 * sn;
  const fw = 0.3 + 0.7 * sn; // edge on at the crown's sides
  const pen = new Pen(F, R * 2.1);
  pen.lw = Math.max(R * 0.05, pen.px1);
  const T = pen.tones(hex('#C8503C'));
  const c = F.ctx;
  c.save();
  c.translate(hp[0], hp[1]);
  c.rotate(rot);
  // the tails hang over the crown and the brim (red on the straw: what reads), the loops on the band
  for (const [s, l] of [[-1, 0.5], [1, 0.42]]) {
    const tail: Pt[] = [[kx + s * R * 0.03 * fw, ky], [kx + s * R * 0.1 * fw, ky + R * l * 0.5],
      [kx + s * R * 0.16 * fw, ky + R * l]];
    pen.stroke(tail, R * 0.16, T.inkS, 0.2, 0.2, 0.5);
    pen.stroke(tail, R * 0.11, T.litS, 0.2, 0.2, 0.5);
  }
  pen.shape((cc, dx, dy) => {
    ell(cc, kx - R * 0.15 * fw + dx, ky - R * 0.03 + dy, R * 0.15 * fw, R * 0.09, -0.35);
    ell(cc, kx + R * 0.15 * fw + dx, ky - R * 0.03 + dy, R * 0.15 * fw, R * 0.09, 0.35);
    ell(cc, kx + dx, ky + dy, R * (0.03 + 0.04 * fw), R * 0.07);
  }, T, R * 0.18, 0.9, 0.5);
  c.restore();
}

/** Thumbs over the brim at the hands (the hands hold it from below; the thumbs show on top). */
function thumbs(F: Frame, a: Anchors, rot: number): void {
  const c = F.ctx;
  const col = F.tone(hex('#FADCC4'), 1, 0.8);
  for (const h of a.hands) {
    c.beginPath();
    c.ellipse(h[0], h[1] - a.R * 0.1, a.R * 0.16, a.R * 0.08, rot - 0.3 * Math.sign(h[0] - a.chest[0]), 0, TAU);
    c.fillStyle = css(col);
    c.fill();
    c.strokeStyle = css(F.ink(col, 0.5));
    c.lineWidth = Math.max(1 / F.px(), a.R * 0.03);
    c.stroke();
  }
}

// ---- V, 325.31 - 337.5: the walk back, the tilt to the sky, black --------------------------------------------
const V_LIGHT = mixLight(LIGHTS.morning, LIGHTS.sunrise, 0.25);
/** Grandma's chimney: on the roof of the house just left of the bamboo, in layer 0.3 units (y from
 *  the ground line there). Measured on the world kit's village (seed 2) as V frames it; the kit's
 *  own chimney tops (returned by village()) all stand behind the trees. */
const V_CHIMNEY: Pt = [1457, -27];

function walkBackShot(F: Frame): void {
  const t = F.t;
  F.light = {...V_LIGHT, sunX: 0.86, sunAlt: 190};
  world(F, {hor: 560, g: 380, season: 'summer', wind: 0.35});
  const ty = 130 + 900 * smoother(clamp((t - 329) / 6.5));
  F.cam = new Cam(960, 540, 1).tilt(ty);
  F.post.fade = smooth(clamp((t - 333) / (LAST_SOUND - 333)));
  openingField(F, {mist: 0.4, smoke: 0, cloud: 0.8, far: () => {
    // Grandma's chimney, the last sign of home: on the roof just left of the bamboo (the village's
    // own chimneys here are all behind the bamboo and the camphor), one thin column rising and
    // bending with the wind, tall enough to stay in the frame through the tilt until the fade
    F.layer(0.3, () => {
      const [cx, cy] = V_CHIMNEY;
      const yc = groundY(F, 0.3) + cy;
      F.ctx.fillStyle = css(F.tone(hex('#8A8378'), 0.3, 0.4));
      F.ctx.fillRect(cx - 1.6, yc, 3.2, 9);
      chimneySmoke(F, cx, yc, {h: 660, w0: 4.5, w1: 60, lean: 0.3, alpha: 0.85, seed: 3});
    });
  }});
  // the Man walking right on a ridge across the field, the hat on
  const pr = 0.72;
  const g = gaitAt(t, {t0: 325.31, x0: 620, h: MAN.h * 0.7, heads: MAN.heads, dir: 1, speed: 150, onBeat: true});
  F.layer(pr, () => {
    const a = person(F, MAN, {x: gX(g.x, pr), y: groundY(F, pr), h: MAN.h * 0.7 * pr, view: 'side', facing: 1,
      pose: g.pose, face: {...FACES.smile, smile: 0.5}, sway: g.sway, t, wind: 0.3});
    smallHatOn(F, a, 1);
  });
}

const SHOTS: Shot[] = [
  {t0: 288.36, draw: villageRoadShot, name: 'the village road'},
  {t0: 296.42, draw: behindShot, name: 'behind the man'},
  {t0: 303.08, draw: fieldStart, name: 'the field', enter: {kind: 'dissolve', dur: 0.8}},
  {t0: 305.31, draw: waveShot, name: 'the wave'},
  {t0: 309.75, draw: fieldEnd, name: 'into the sun'},
  {t0: BAND_END, draw: hatShot, name: 'the hat'},
  // a cut on the bar (a dissolve would ghost the large Man over the wide)
  {t0: 325.31, draw: walkBackShot, name: 'the walk back'},
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
