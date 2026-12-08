/**
 * Part 1 shots G to M (a1_village.ts has the shot list as built, with the times): New Year's Eve, the
 * fireworks, the morning coach, the seasons at the village entrance, the growing walk and the
 * minibus into the haze. Each shot is a clip (art/shots/p1_village.json) with what falls, drifts or
 * bursts in the air drawn over it here: the fireworks on their measured hits and their light, the
 * lantern's glow, the leaves, the snow and the petals. Every shot is a pure function of F.t.
 * The small touches (each tied to the music or the story, never over a face):
 *   I, J   the first snow: from 48.6, as the minibus stops, a few flakes begin to fall, more and more through
 *          the coach's leaving, the same flakes on across the cut (screen space), so that the winter page
 *          (58.64) is where it has been leading (firstSnow)
 *   K      summer: the dragonfly of the ridge run comes back once, small, in the boy's line of sight down the
 *          road: in from the right, landing its darts on the beats 55.30 and 55.86, away to the right as the
 *          autumn page turns in (summerDragonfly)
 *   K      spring: a pair of swallows come home over the paddies, the bottom of their swoop on beat 61.97,
 *          right of the boy and clear of the tree (springSwallows)
 * (afterBusShot is version 6's J, kept beside the clip that replaced it.)
 */
import {Cam, Frame} from '../kit/frame';
import {H, Pt, TAU, W, clamp, css, fract, hex, lerp, rnd, smooth} from '../kit/core';
import {beatTime} from '../kit/timeline';
import {Burst, FireLight, fireLight, fireworks, leaves, snow, world} from '../kit/world';
import {Tint, beatPhase, clipCam, clipShot, cyc, hold, paceOf, plate, sprite, travel, inSky, clip, clipMeta} from '../kit/art';
import {LIT, hazed, startOn, wheel, xAtY} from './_vil_sets';

// ---- G, 36.21 - 38.31: the family at the table, through the window (vil_g) --------------------------------
export function windowShot(F: Frame): void {
  world(F, {wind: 0.12});
  clipCam(F, 'vil_g', Cam.lerp(Cam.at(960, 540, 1.0), Cam.at(1060, 580, 1.12), smooth(F.seg(36.21, 38.6))));
  F.post.vignette = 0.4;
  // the lantern above the door (vil_g_a) breathing a little with its flame
  F.layer(1, () => lanternGlow(F, 490, 180, F.t));
}

/** The lantern's light breathing a little (its flame). */
function lanternGlow(F: Frame, x: number, y: number, t: number): void {
  const c = F.ctx;
  const a = 0.22 + 0.05 * Math.sin(t * 7.3) + 0.03 * Math.sin(t * 13.1);
  const g = c.createRadialGradient(x, y, 10, x, y, 260);
  g.addColorStop(0, css([1, 0.62, 0.3], a));
  g.addColorStop(1, css([1, 0.5, 0.2], 0));
  c.save();
  c.globalCompositeOperation = 'screen';
  c.fillStyle = g;
  c.fillRect(x - 260, y - 260, 520, 520);
  c.restore();
}

/** Fireworks over a locked-off clip, in its open sky only: they burst behind the roofs, the trees and the
 *  people of the take on every frame (the clip's sky masks: "sky" in its script); their light on the whole
 *  picture. */
function skyFireworks(F: Frame, id: string, bursts: ReadonlyArray<Burst>, smoke: number, light: number,
  cam = Cam.at(960, 540, 1)): void {
  F.cam = cam;
  let fl: FireLight = {col: [1, 1, 1], a: 0};
  F.layer(1, () => {
    clip(F, id, F.t - (clipMeta(id)?.t0 ?? F.t));
    inSky(F, id, () => {
      fl = fireworks(F, bursts, {smoke});
    });
  });
  fireLight(F, fl, light);
}

// ---- G, 38.31 - 42.27: departure 2, from inside the doorway (vil_g2) ---------------------------------------
/** The bursts on the measured hits, kept in the band of sky between the door's lintel and the roofs. */
const G2_BURSTS: Burst[] = [
  {t: 38.31, x: 620, y: 215, r: 190, col: hex('#FF5A48'), col2: hex('#FFC46A'), kind: 'peony', seed: 3},
  {t: 39.93, x: 1250, y: 200, r: 230, col: hex('#FFD36A'), kind: 'willow', seed: 5},
  {t: beatTime(73), x: 900, y: 175, r: 150, col: hex('#7AD2FF'), kind: 'ring', seed: 7},
  {t: beatTime(74), x: 1420, y: 215, r: 190, col: hex('#FF7FB0'), col2: hex('#FFE6F0'), seed: 9},
];
export function doorwayShot(F: Frame): void {
  world(F, {wind: 0.15});
  F.post.vignette = 0.35;
  skyFireworks(F, 'vil_g2', G2_BURSTS, 0.6, 0.16);
}

// ---- H, 42.27 - 46.45: fireworks from Dad's shoulders (vil_h) ------------------------------------------------
/** The show, every burst on a measured beat (76 to 82: 42.53 to 45.86), over the whole sky and behind the two
 *  of them: it builds from one shell to pairs to a last volley of three; small crackling shells answer on the
 *  half beats. */
const HALF = (beatTime(77) - beatTime(76)) / 2;
const H_BURSTS: Burst[] = [
  {t: beatTime(76), x: 1380, y: 300, r: 300, col: hex('#FF5A48'), col2: hex('#FFC46A'), seed: 11},
  {t: beatTime(77), x: 1720, y: 420, r: 200, col: hex('#7CF29A'), col2: hex('#FFF3B0'), kind: 'crackle', seed: 13},
  {t: beatTime(77), x: 300, y: 130, r: 150, col: hex('#7AD2FF'), kind: 'ring', seed: 14},
  {t: beatTime(78), x: 1150, y: 210, r: 320, col: hex('#FFD36A'), kind: 'willow', seed: 15},
  {t: beatTime(78) + HALF, x: 1700, y: 180, r: 130, col: hex('#FFE6F0'), kind: 'crackle', seed: 16},
  {t: beatTime(79), x: 1580, y: 330, r: 240, col: hex('#C58BFF'), kind: 'ring', seed: 17},
  {t: beatTime(79), x: 760, y: 150, r: 230, col: hex('#FF7FB0'), col2: hex('#FFE6F0'), seed: 18},
  {t: beatTime(80), x: 1300, y: 250, r: 280, col: hex('#7AD2FF'), col2: hex('#E8FBFF'), seed: 23},
  {t: beatTime(80) + HALF, x: 1780, y: 300, r: 120, col: hex('#FFD36A'), kind: 'crackle', seed: 24},
  {t: beatTime(81), x: 1480, y: 280, r: 340, col: hex('#FF7FB0'), col2: hex('#FFE6F0'), seed: 19},
  {t: beatTime(81), x: 420, y: 170, r: 180, col: hex('#7CF29A'), col2: hex('#FFF3B0'), kind: 'crackle', seed: 25},
  {t: beatTime(82), x: 1100, y: 190, r: 360, col: hex('#FFD36A'), kind: 'willow', seed: 21},
  {t: beatTime(82), x: 1660, y: 260, r: 300, col: hex('#FF5A48'), col2: hex('#FFC46A'), seed: 26},
  {t: beatTime(82), x: 700, y: 120, r: 220, col: hex('#C58BFF'), col2: hex('#F3E6FF'), kind: 'ring', seed: 27},
];

export function fireworksShot(F: Frame): void {
  world(F, {wind: 0.18});
  F.post.vignette = 0.35;
  // the picture sits 70 px lower in the frame: the boy's raised hands clear the upper bar
  skyFireworks(F, 'vil_h', H_BURSTS, 0.9, 0.2, Cam.at(960, 470, 1));
}

// ---- I, 46.45 - 50.97: the grey winter morning, the minibus (vil_i), a slow push in ----------------------------
export function bagsShot(F: Frame): void {
  world(F, {wind: 0.2});
  clipCam(F, 'vil_i', Cam.lerp(Cam.at(960, 540, 1), Cam.at(1020, 560, 1.07), smooth(F.seg(47.6, 50.97))));
  F.post.vignette = 0.35;
  firstSnow(F);
}

/** The first snow begins as the minibus stops (48.6) and grows to a light fall by about 53.6. */
const SNOW_T0 = 48.6;
const SNOW_SPREAD = 5;
/** A few flakes, then more: each flake has its own moment to appear (growing from nothing over a second, the
 *  far ones first) and falls like snow()'s flakes, drifting a little left like the winter page's; screen pixels, so the
 *  same flakes fall on across the cut from I to J. */
function firstSnow(F: Frame): void {
  const t = F.t;
  if (t < SNOW_T0) return;
  F.screen(() => {
    const c = F.ctx;
    const layers = [
      {n: 90, v: 42, r: 1.9, a: 0.75, sw: 14, late: 0},
      {n: 24, v: 80, r: 2.6, a: 0.8, sw: 24, late: 0.25},
      {n: 3, v: 150, r: 6.5, a: 0.4, sw: 50, late: 0.55},
    ];
    layers.forEach((Ly, li) => {
      const P = new Path2D();
      const span = H + 80;
      for (let i = 0; i < Ly.n; i++) {
        const on = SNOW_T0 + SNOW_SPREAD * (Ly.late + (1 - Ly.late) * Math.pow(rnd(i, li * 5 + 9), 1.4));
        const a = clamp((t - on) / 1.2);
        if (a <= 0) continue;
        const per = span / (Ly.v * (0.75 + 0.5 * rnd(i, li * 5 + 1)));
        const ph = rnd(i, li * 5 + 2);
        const cy = Math.floor(t / per + ph);
        const u = fract(t / per + ph);
        const age = u * per;
        const x = rnd(i * 17 + cy, li * 5 + 3) * (W + 300) - 150 - 6 * (li + 1) * age +
          Math.sin(age * (0.8 + rnd(i, li * 5 + 4)) + ph * TAU) * Ly.sw;
        const y = -40 + u * span;
        const r = Ly.r * (0.6 + 0.8 * rnd(i, li * 5 + 5)) * a;
        P.moveTo(x + r, y);
        P.arc(x, y, r, 0, TAU);
      }
      c.fillStyle = css([0.96, 0.97, 0.99], Ly.a);
      if (li === 2) c.filter = 'blur(3px)';
      c.fill(P);
      c.filter = 'none';
    });
  });
}

// ---- J, 50.97 - 54.19: after the coach (vil_j), the first snow falling on ------------------------------------
export function afterCoachShot(F: Frame): void {
  clipShot('vil_j')(F);
  firstSnow(F);
}

// ---- J, 50.97 - 54.19: the road into the distance -----------------------------------------------------------
/** vil_j_road: the road's middle from near to far (screen px off its grid), its vanishing point at
 *  y 525; on the ground a metre at height y is J_A * (y - J_HOR) px (read off the near pole). */
const J_ROAD: Pt[] = [[675, 1000], [720, 900], [775, 800], [835, 700], [960, 600], [1025, 550], [1035, 532]];
const J_HOR = 525;
const J_A = 0.34;
const J_C = 3450; // y - J_HOR = J_C / z, z in metres
/** At the far end the road bends right into the wood (y 530); the trees right of the bend are laid
 *  back over the coach as it drives round it. */
const J_WOOD: Pt[] = [[1052, 430], [1320, 430], [1320, 531], [1052, 531]];
const J_BEND = 700;
const onRoad = (z: number, side = 0): [number, number, number] => {
  const y = J_HOR + J_C / z;
  const k = J_A * (y - J_HOR);
  return [xAtY(J_ROAD, y) + side * k, y, k];
};
const J_COMFORT_DX = -0.25;
const J_STUMBLE = 52.05;
const jBoyZ = (t: number): number => 5.0 + travel(t, [[50.97, 3.3], [J_STUMBLE, 3.3], [52.5, 0]]);
const jDogZ = (t: number): number => 5.6 + travel(t, [[50.97, 4.2], [52.2, 4.2], [52.6, 0]]);
/** Grandma hurries up the road from below the frame (51.25) and stops beside him, at his own distance,
 *  as her hand goes to his shoulder (J_TOUCH): the drawing of the two then takes over without a jump. */
const J_GMA = 51.25;
const J_TOUCH = 53.35;
const J_GMA_Z0 = 4.0;
const J_GMA_V = (jBoyZ(99) - J_GMA_Z0) / (J_TOUCH - 0.15 - J_GMA);
const jGmaZ = (t: number): number => J_GMA_Z0 + travel(t, [[J_GMA, J_GMA_V], [J_TOUCH - 0.3, J_GMA_V], [J_TOUCH, 0]]);

export function afterBusShot(F: Frame): void {
  const t = F.t;
  world(F, {wind: 0.25});
  F.cam = Cam.at(960, 540, 1);
  F.post.vignette = 0.35;
  F.layer(1, () => {
    plate(F, 'vil_j_road');
    // the coach drives away down the road, smaller with distance, into the wood
    const tc = t - 50.97;
    const zc = 18 + 30 * tc + 90 * tc * tc;
    let [cx, cy, ck] = onRoad(Math.min(zc, J_BEND), 0.4);
    // round the bend it turns off to the right, behind the trees
    if (zc > J_BEND) cx += (zc - J_BEND) * 0.12;
    sprite(F, 'vil_coach_back', wheel(zc * 3, 1), cx, cy, {h: Math.max(ck * 3.2, 4), tint: hazed(LIT.grey, [0.86, 0.87, 0.9],
      clamp(0.15 + tc * 0.2))});
    plate(F, 'vil_j_road', {clip: J_WOOD});
    const zb = jBoyZ(t);
    const zd = jDogZ(t);
    const zg = t < J_GMA ? 0 : jGmaZ(t);
    const draws: Array<[number, () => void]> = [];
    // the dog runs after it beside him, stops and barks after it
    draws.push([zd, () => {
      const [x, y, k] = onRoad(zd, -0.7);
      if (t < 52.55) sprite(F, 'vil_dog_away', cyc('vil_dog_away', (zd - 5.6) / 1.1), x, y, {h: k * 0.55, tint: LIT.grey, shadow: 0.3});
      else sprite(F, 'vil_c_dog', 2, x, y, {h: k * 0.55, tint: LIT.grey, shadow: 0.3});
    }]);
    if (t < J_TOUCH) {
      // he runs after it, stumbles, stops, his head down
      draws.push([zb, () => {
        const [x, y, k] = onRoad(zb, 0.15);
        if (t < J_STUMBLE) sprite(F, 'vil_run_back', cyc('vil_run_back', beatPhase(t, 1)), x, y, {h: k * 1.3, tint: LIT.grey, shadow: 0.3});
        else sprite(F, 'vil_j_stop', hold(t, [[J_STUMBLE, 0], [52.3, 1], [52.75, 2], [53.05, 3]]), x, y, {h: k * 1.3, tint: LIT.grey, shadow: 0.3});
      }]);
      // Grandma comes up the road behind him
      if (t >= J_GMA) {
        draws.push([zg, () => {
          const [x, y, k] = onRoad(zg, -0.35);
          sprite(F, 'vil_gma_walk', cyc('vil_gma_walk', beatPhase(t, 1, startOn(J_GMA, 1))), x, y, {h: k * 1.5, tint: LIT.grey, shadow: 0.3});
        }]);
      }
    } else {
      // her hand on his shoulder (one drawing of the two); he wipes his eyes, leans on her
      draws.push([zb, () => {
        const [x, y, k] = onRoad(zb, 0.15);
        sprite(F, 'vil_j_comfort', hold(t, [[J_TOUCH, 0], [53.6, 1], [53.85, 2], [54.05, 3]]), x + J_COMFORT_DX * k, y,
          {h: k * 1.5, tint: LIT.grey, shadow: 0.3});
      }]);
    }
    draws.sort((a, b) => b[0] - a[0]).forEach(([, d]) => d());
  });
}

// ---- K, 54.19 - 63.08: the seasons at the village entrance ---------------------------------------------------
/** One composition painted in four seasons from the same spot (vil_k_*_a), so that the page-turn wipes
 *  stay registered; each is a clip, with the season's falling things drawn over it. */
export function entranceSummer(F: Frame): void {
  clipShot('vil_k_summer')(F);
  F.screen(() => summerDragonfly(F, F.t));
}

/** Where the dragonfly hangs in the air [time it gets there, x, y]: it waits out of the picture until the page
 *  has turned, darts in over the field right of the Dog (x 1100 to 1700 is open air in front of the far
 *  fields), lands each dart on a beat, and goes away to the upper right just as the autumn page wipes in from
 *  the left (56.42). */
const SUMMER_FLY: ReadonlyArray<readonly [number, number, number]> = [
  [54.9, 2020, 610], [beatTime(99), 1340, 650], [beatTime(100), 1230, 600], [56.62, 2040, 300],
];
const SUMMER_FLY_LIT: Tint = {mul: [1.0, 0.93, 0.84], rim: {col: [1.0, 0.8, 0.55], a: 0.3, side: 1}};

function summerDragonfly(F: Frame, t: number): void {
  const K = SUMMER_FLY;
  if (t < K[0][0] || t > K[K.length - 1][0]) return;
  let i = 0;
  while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const [, ax, ay] = K[i];
  const [tb, bx, by] = K[i + 1];
  // it hangs where it is, then darts to the next point in the last moment (the last leg is a longer flight)
  const dart = i === K.length - 2 ? 0.45 : 0.28;
  const u = smooth(clamp((t - (tb - dart)) / dart));
  const still = 1 - u;
  const x = lerp(ax, bx, u) + still * (5 * Math.sin(t * 7.1) + 3 * Math.sin(t * 2.3));
  const y = lerp(ay, by, u) + still * 4 * Math.cos(t * 8.3);
  sprite(F, 'dragonfly', Math.floor(t * 15) % 2, x, y, {s: 0.07, flip: bx < ax, rot: (bx < ax ? 0.1 : -0.1) - 0.3 * u * Math.sign(ay - by),
    tint: SUMMER_FLY_LIT});
}

export function entranceAutumn(F: Frame): void {
  world(F, {wind: 0.35});
  clipShot('vil_k_autumn')(F);
  F.layer(1, () => leaves(F, {kind: 'leaf', n: 12, from: [120, 200, 820, 520], ground: 900, size: 18, seed: 3}));
}

export function entranceWinter(F: Frame): void {
  world(F, {wind: 0.3, windDir: -1});
  clipShot('vil_k_winter')(F);
  snow(F, {density: 0.45});
}

export function entranceSpring(F: Frame): void {
  world(F, {wind: 0.35});
  clipShot('vil_k_spring')(F);
  F.layer(1, () => leaves(F, {kind: 'petal', n: 26, from: [150, 250, 900, 520], ground: 900, size: 14, seed: 5}));
  F.screen(() => springSwallows(F, F.t));
}

/** The swallows' swoop: in from the upper right, low over the paddies (the bottom of the curve on beat 111,
 *  61.97), and up and out to the right again; a quadratic curve, which keeps it right of x 1450 (the boy walks
 *  at x 760 to 1060, the tree's crown ends at x 1200 above y 480). */
const SWALLOW_MID = beatTime(111);
const SWALLOW_DUR = 1.0;
const SWALLOW_PATH: ReadonlyArray<readonly [number, number]> = [[2010, 150], [900, 960], [2010, 360]];

function springSwallows(F: Frame, t: number): void {
  const [p0, p1, p2] = SWALLOW_PATH;
  const at = (u: number): [number, number] => [
    (1 - u) * (1 - u) * p0[0] + 2 * u * (1 - u) * p1[0] + u * u * p2[0],
    (1 - u) * (1 - u) * p0[1] + 2 * u * (1 - u) * p1[1] + u * u * p2[1],
  ];
  // the pair: the second a little behind, above and further away
  for (const [lag, dx, dy, s] of [[0, 0, 0, 44], [0.14, 60, -40, 36]] as const) {
    const u = (t - (SWALLOW_MID - SWALLOW_DUR / 2) - lag) / SWALLOW_DUR;
    if (u < 0 || u > 1) continue;
    const [x, y] = at(u);
    const [x2, y2] = at(Math.min(1, u + 0.01));
    const [x1, y1] = at(Math.max(0, u - 0.01));
    // wings swept back in the dive, beating as they climb out
    const flap = u < 0.5 ? 0.15 : Math.abs(Math.sin(t * 26 + lag * 9));
    swallow(F.ctx, x + dx, y + dy, s, Math.atan2(y2 - y1, x2 - x1), flap);
  }
}

/** A swallow seen from below and to the side, heading along ang: swept wings, a forked tail; s is its span. */
function swallow(c: CanvasRenderingContext2D, x: number, y: number, s: number, ang: number, flap: number): void {
  c.save();
  c.translate(x, y);
  c.rotate(ang);
  c.fillStyle = css([0.13, 0.15, 0.24], 0.92);
  c.strokeStyle = css([0.13, 0.15, 0.24], 0.92);
  c.lineCap = 'round';
  // the body
  c.beginPath();
  c.ellipse(0, 0, s * 0.2, s * 0.055, 0, 0, TAU);
  c.fill();
  // the wings: two swept crescents, their tips reaching back; flap lifts and lowers them
  const reach = s * 0.5 * (0.55 + 0.45 * flap);
  for (const side of [-1, 1]) {
    c.beginPath();
    c.moveTo(s * 0.06, 0);
    c.quadraticCurveTo(-s * 0.02, side * reach * 0.7, -s * 0.28, side * reach);
    c.quadraticCurveTo(-s * 0.06, side * reach * 0.45, -s * 0.08, 0);
    c.closePath();
    c.fill();
  }
  // the forked tail
  c.lineWidth = Math.max(1, s * 0.035);
  c.beginPath();
  c.moveTo(-s * 0.16, 0);
  c.lineTo(-s * 0.42, -s * 0.08);
  c.moveTo(-s * 0.16, 0);
  c.lineTo(-s * 0.42, s * 0.08);
  c.stroke();
  c.restore();
}

// ---- L, 63.08 - 69.75: the growing walk (vil_l1 to the near pole at 65.6, vil_l2 to the minibus's door at
// 68.45, vil_l3 to its pulling away) -------------------------------------------------------------------------
export function leavingShot(F: Frame): void {
  world(F, {wind: 0.25});
  clipShot('vil_l1', 'vil_l2', 'vil_l3')(F);
  F.post.vignette = 0.3;
}

// ---- M, 69.75 - 71.45: the minibus into the haze (vil_m) ----------------------------------------------------
export function wideBusShot(F: Frame): void {
  world(F, {wind: 0.2});
  clipShot('vil_m')(F);
  F.post.vignette = 0.3;
}
