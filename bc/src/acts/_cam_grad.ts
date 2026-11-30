/**
 * Part 3 helpers, the end of the campus (198.64 to 216.416): graduation in bright June (the photo
 * and its flash, the caps thrown up on 203.08, the huddle) and the parting (the Roommates go off
 * every way with their suitcases; alone at sunset he goes down the subway steps).
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {Pt, RGB, clamp, css, hex, lerp, mix, ramp, rnd, rsym} from '../kit/core';
import type {Clock} from '../film/shots';
import {
  Anchors, FACES, Face, Outfit, Pose, ROOMMATE_GLASSES, ROOMMATE_TALL, Spec, blendFace, bodyOf, capFree, gaitAt, hero, idle,
  over, person, solve, suitcase, tossUp, wave,
} from '../kit/people';
import {libraryHall} from '../kit/sets/campus';
import {subwayEntrance} from '../kit/sets/station';
import {bus, car} from '../kit/sets/vehicles';
import {still} from '../kit/sets/motion';
import {skyline} from '../kit/sets/city';
import {road} from '../kit/sets/build';
import {flash} from '../kit/fx';
import {clouds, gX, godRays, ground, groundY, grove, motes, sky, world} from '../kit/world';
import {ROOMIE4, atOne, lawn, metres} from './_cam_common';

const FOCAL = 2000; // world/common: depth z = FOCAL / p, in road units

const GOWN: Partial<Outfit> = {top: 'gown', topCol: hex('#30354A'), sleeve: 'wide', bottom: 'pants', bottomCol: hex('#3A3F4E'),
  shoes: 'shoe', shoeCol: hex('#2A2624'), top2: undefined, bottom2: undefined, back: null, neck: null};
const gowned = (s: Spec, cap: boolean): Spec => ({...s, outfit: {...s.outfit, ...GOWN, hat: cap ? 'cap' : null}});
/** The four in gowns, left to right in the photo: the tall one, the Student, glasses, the quiet one. */
const FOUR = (cap: boolean): Spec[] => [gowned(ROOMMATE_TALL, cap), hero(22, {costume: 'gown', hat: cap}),
  gowned(ROOMMATE_GLASSES, cap), gowned(ROOMIE4, cap)];
const WITH_CAPS = FOUR(true);
const NO_CAPS = FOUR(false);
const SUITCASES = ['#3E6A8A', '#B8433A', '#4E7A5A', '#D8B04A'].map(hex);
/** The colours of the four's hoods (worn as a V over the shoulders): faculty colours. */
const STOLES = ['#E0B84A', '#C8506A', '#9AA4B0', '#C8506A'].map(hex);

const JUNE: Light = {...mixLight(LIGHTS.noon, LIGHTS.morning, 0.25), warm: 0.06};

// ---- shot N, 198.64 - 203.08: the graduation photo, the flash --------------------------------------
const N_M = 340; // px per metre at the four
export const N_FLASH = 201.97; // the photo (an onset): two white frames, cut in and cut out
export const N_FLASH_END = N_FLASH + 2 / 30;
const N_HOLD = 0.3; // the picture holds for a moment after the flash
const N_ARMS = [199.75, 200.3] as const; // arms go round each other
const N_Y = 925;

/** The campus lawn by the library on a June day (the photo and the huddle share it). */
function juneLawn(F: Frame): void {
  world(F, {hor: 520, g: N_Y - 520, season: 'summer', wind: 0.25});
  sky(F);
  clouds(F, {p: 0.04, kind: 'cumulus', n: 4, y0: 250, y1: 420, size: 1.1, tower: 0.3, seed: 81});
  F.layer(0.3, () => libraryHall(F, gX(960, 0.3) - 20 * N_M * 0.12, groundY(F, 0.3), {m: N_M * 0.12, seed: 9}));
  grove(F, 0.36, {p1: 0.5, kinds: ['camphor', 'broadleaf'], h: [900, 1400], density: 0.7, seed: 41, season: 'summer',
    x0: -1400, x1: 600});
  grove(F, 0.36, {p1: 0.5, kinds: ['camphor', 'broadleaf'], h: [900, 1400], density: 0.7, seed: 43, season: 'summer',
    x0: 1500, x1: 3400});
  ground(F, 0.25, 1, {col: hex('#7EAE58')});
  lawn(F, 1, hex('#78A852'), 0.8);
  // other graduates in small groups on the lawn behind
  const groups: Array<[number, number, number]> = [[-260, 0.4, 3], [1500, 0.36, 2], [2150, 0.42, 3]];
  groups.forEach(([X, p, n], gi) => F.layer(p, () => atOne(F, () => {
    for (let k = 0; k < n; k++) {
      const i = gi * 5 + k;
      const base = rnd(i, 3) < 0.5 ? hero(22, {costume: 'gown'}) : gowned(ROOMIE4, true);
      const spec: Spec = {...base, head: {...base.head, hair: hex(['#3A2A26', '#4A3430', '#2A2422'][i % 3]),
        style: (['bob', 'man', 'ponytail', 'short'] as const)[i % 4], glasses: rnd(i, 4) < 0.3 ? hex('#2A2A30') : null}};
      const h = metres(spec) * N_M * p * (0.95 + 0.08 * rnd(i, 5));
      person(F, spec, {x: gX(X + k * 70 + 20 * rsym(i, 6), p), y: groundY(F, p), h, yaw: rsym(i, 7) * 1.2,
        pose: idle(F.t, i, 0.8), face: FACES.smile, t: F.t});
    }
  })));
}

/** The hood worn as a V of faculty colour from the shoulders to the chest (front views). */
function stole(F: Frame, a: Anchors, col: RGB): void {
  const front = Math.cos(a.yaw);
  if (front < 0.3) return;
  const sk = a.skel;
  const u = sk.body.u;
  const tip: Pt = [lerp(sk.neck.x, sk.chest.x, 0.5), sk.chest.y + u * 0.42];
  const c = F.ctx;
  const T = F.tone(col, F.p, 0.75);
  c.fillStyle = css(T);
  c.strokeStyle = css(F.ink(T), 0.6);
  c.lineWidth = Math.max(1, u * 0.02);
  for (const s of [sk.la.a, sk.ra.a]) {
    const out: Pt = [lerp(sk.neck.x, s.x, 0.62), lerp(sk.neck.y, s.y, 0.62) - u * 0.02];
    const inn: Pt = [lerp(sk.neck.x, s.x, 0.25), lerp(sk.neck.y, s.y, 0.25) + u * 0.04];
    c.beginPath();
    c.moveTo(out[0], out[1]);
    c.quadraticCurveTo(lerp(out[0], tip[0], 0.5) + (out[0] - tip[0]) * 0.1, lerp(out[1], tip[1], 0.55), tip[0], tip[1]);
    c.lineTo(inn[0] + (tip[0] - inn[0]) * 0.75, inn[1] + (tip[1] - inn[1]) * 0.72);
    c.quadraticCurveTo(lerp(inn[0], tip[0], 0.3), lerp(inn[1], tip[1], 0.3), inn[0], inn[1]);
    c.closePath();
    c.fill();
    c.stroke();
  }
}

/** Where the four stand (layer x at depth 1), drawn outer ones first so the middle hands lie on top. */
const N_X = [700, 878, 1056, 1232];
const N_ORDER = [0, 3, 2, 1];

/** The four standing with arms round each other's shoulders (arms 0..1), their poses and faces. */
function four(F: Frame, specs: Spec[], xs: number[], y: number, m: number, t: number, arms: number,
  poses: Pose[], faces: Face[], yaws: number[]): Anchors[] {
  const bodies = specs.map((s) => bodyOf(s.heads, metres(s) * m, s.build ?? 1, s.headScale ?? 1));
  const sk = specs.map((_s, i) => solve(bodies[i], poses[i], xs[i], y, yaws[i]));
  const sh = (i: number, side: 'l' | 'r', dy = 0.15): Pt => {
    const a = side === 'l' ? sk[i].la.a : sk[i].ra.a;
    return [a.x, a.y + bodies[i].u * dy];
  };
  // the figures' right hands are on screen left (they face us): hands go to the neighbours' near shoulders,
  // or round the back of the one beside them (hidden behind the body drawn after)
  const reach: Array<{l?: Pt; r?: Pt}> = [
    {l: sh(1, 'r', 0.5)},
    {r: sh(0, 'l'), l: sh(2, 'r')},
    {r: sh(1, 'l', 0.5), l: sh(3, 'r')},
    {r: sh(2, 'l', 0.5)},
  ];
  const out: Anchors[] = [];
  for (const i of N_ORDER) {
    out[i] = person(F, specs[i], {x: xs[i], y, h: metres(specs[i]) * m, yaw: yaws[i], pose: poses[i], face: faces[i], t,
      sway: 0.2, reach: arms > 0.01 ? {...reach[i], w: arms, z: bodies[i].u * 0.15, open: 1} : undefined});
    stole(F, out[i], STOLES[i]);
  }
  return out;
}

export function photo(F: Frame, s: Clock): void {
  const t = F.t;
  // the picture holds still for a moment at the flash
  const tp = t < N_FLASH ? t : t < N_FLASH + N_HOLD ? N_FLASH : t - N_HOLD;
  F.light = JUNE;
  F.cam = Cam.path(tp, [[198.64, Cam.at(960, 560, 1.06)], [N_FLASH, Cam.at(960, 548, 1.0)], [203.08, Cam.at(960, 546, 0.99)]]);
  juneLawn(F);
  const arms = ramp(tp, N_ARMS[0], N_ARMS[1]);
  const laugh = ramp(t, N_FLASH + N_HOLD, N_FLASH + N_HOLD + 0.25);
  const fix = ramp(tp, 198.75, 199.0) * (1 - ramp(tp, 199.35, 199.6));
  const poses: Pose[] = [0, 1, 2, 3].map((i) => over(idle(tp, i + 2, 0.7), {roll: 0.03 * laugh * (i < 2 ? 1 : -1),
    lean: 0.06 * laugh, tilt: -0.05 * laugh}));
  poses[0] = over(poses[0], {rS: 2.5, rE: 2.1, rA: 0.4}, fix); // the tall one fixes his cap
  poses[0] = over(poses[0], {rS: 0.35, rE: 1.7, rA: 0.65}, arms * (1 - fix)); // a hand on his hip for the photo
  poses[3] = over(poses[3], {lS: 0.35, lE: 1.7, lA: 0.65}, arms);
  const smile: Face = {...FACES.smile, shine: 0.3};
  const talk: Face = {...FACES.smile, talk: 1, mouth: 0.2};
  const before = 1 - ramp(tp, N_ARMS[0], N_ARMS[1]);
  const faces = [0, 1, 2, 3].map((i): Face => {
    let f = blendFace(smile, talk, before * (i % 2 === 0 ? 1 : 0.4));
    f = blendFace(f, FACES.laugh, laugh);
    return f;
  });
  // glasses blinks right on the flash; the others laugh at him after
  const blink = ramp(t, N_FLASH - 0.08, N_FLASH - 0.02) * (1 - ramp(t, N_FLASH + N_HOLD + 0.05, N_FLASH + N_HOLD + 0.15));
  faces[2] = blendFace(faces[2], {...faces[2], open: 0, curve: -0.3}, blink);
  const yaws = [0.25, 0.08, -0.1, -0.28];
  F.layer(1, () => four(F, WITH_CAPS, N_X, N_Y, N_M, tp, arms, poses, faces, yaws));
  // the flash: two white frames; after it the held picture is a touch overexposed and grey, then
  // comes back to life as they laugh
  if (t >= N_FLASH && t < N_FLASH_END) flash(F, 1);
  const after = t >= N_FLASH_END ? clamp(1 - (t - N_FLASH_END) / 0.8) : 0;
  F.post.bright = 1.04 + 0.16 * after;
  F.post.sat = t < N_FLASH ? 1 : 1 - 0.15 * clamp(1 - (t - N_FLASH - N_HOLD) / 0.3);
  void s;
}

// ---- 203.08 - 206.42: the caps go up into the June sky, in slow motion --------------------------------
const C_T0 = 203.08;
const C_X = [560, 840, 1110, 1380];
const C_FALL = 330; // gravity, px/s^2 (slow motion)

/** A cap thrown up at t0 from p0 with upward speed v, drifting dx per second. */
function capAt(t: number, t0: number, p0: Pt, v: number, dx: number, seed: number): {p: Pt; rot: number; tip: number} | null {
  const u = t - t0;
  if (u < 0) return null;
  return {p: [p0[0] + dx * u, p0[1] - v * u + 0.5 * C_FALL * u * u], rot: rsym(seed, 1) * 0.4 + rsym(seed, 2) * 1.6 * u,
    tip: Math.sin(u * (2.2 + rnd(seed, 3)) + seed)};
}

export function capsUp(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = JUNE;
  world(F, {hor: 1250, g: 300, season: 'summer', wind: 0.25});
  F.cam = Cam.path(t, [[C_T0, Cam.at(960, 600, 1.0)], [204.4, Cam.at(960, 500, 1.04)], [206.42, Cam.at(960, 470, 1.05)]]);
  sky(F);
  clouds(F, {p: 0.05, kind: 'cumulus', n: 5, y0: 300, y1: 820, size: 1.25, tower: 0.45, seed: 83});
  godRays(F, {x: 1560, y: 210, a: 0.45, n: 9, len: 1500, seed: 5});
  // the far caps: other graduates' throws, rising from below the frame
  F.layer(0.6, () => {
    for (let i = 0; i < 14; i++) {
      const c = capAt(t, C_T0 - 0.1 + 0.35 * rnd(i, 11), [-200 + 2300 * rnd(i, 12), 1150], 560 + 220 * rnd(i, 13),
        rsym(i, 14) * 50, i + 20);
      if (c) capFree(F, c.p, 22 + 16 * rnd(i, 15), c.rot, c.tip);
    }
  });
  // the four from below: heads back, arms flung up, laughing
  F.layer(1, () => {
    const u = clamp((t - C_T0 + 0.25) / 0.9);
    NO_CAPS.forEach((spec, i) => {
      const h = metres(spec) * 720;
      const lean = rsym(i, 4) * 0.08;
      const a = person(F, spec, {x: C_X[i], y: 1080 + 0.81 * h - 230 + 40 * (i % 2), h, yaw: (i - 1.5) * 0.18, t,
        pose: over(idle(t, i, 0.6), {...tossUp(u), roll: lean}), face: blendFace(FACES.laugh, FACES.wonder, 0.25 * (i % 2)),
        look: [0, -1]});
      stole(F, a, STOLES[i]);
    });
  });
  // their own caps, big and close, turning against the sky
  F.layer(1, () => {
    C_X.forEach((x, i) => {
      const c = capAt(t, C_T0 + 0.04 * i, [x + 10, 540], 640 + 40 * rnd(i, 21), rsym(i, 22) * 40, i + 3);
      if (c) capFree(F, c.p, 74 + 8 * rnd(i, 23), c.rot, c.tip);
    });
  });
  motes(F, {x0: 200, y0: 150, x1: 1720, y1: 800, n: 24, col: hex('#FFF4D0')});
  F.post.bright = 1.05;
  void s;
}

// ---- 206.42 - 209.75: the huddle on the lawn, the caps coming down round them ------------------------------
export function huddle(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = JUNE;
  F.cam = Cam.path(t, [[206.42, Cam.at(960, 585, 1.2)], [209.75, Cam.at(960, 575, 1.27)]]);
  juneLawn(F);
  const squeeze = ramp(t, 208.64, 208.95) * (1 - 0.4 * ramp(t, 209.1, 209.6));
  const gap = lerp(150, 128, ramp(t, 206.42, 207.2)) - 14 * squeeze;
  const xs = [0, 1, 2, 3].map((i) => 960 + (i - 1.5) * gap);
  const poses: Pose[] = [0, 1, 2, 3].map((i) => over(idle(t, i + 6, 0.8), {lean: 0.08 + 0.06 * squeeze,
    roll: (i < 2 ? 1 : -1) * (0.04 + 0.06 * squeeze), tilt: -0.08}));
  const quiet = ramp(t, 209.15, 209.6);
  const faces: Face[] = [0, 1, 2, 3].map((i) => blendFace(FACES.laugh, FACES.smile, 0.3 * (i % 2)));
  faces[1] = blendFace(faces[1], {...FACES.wistful, smile: 0.5, low: 0.35}, quiet);
  const yaws = [0.62, 0.22 - 0.4 * quiet, -0.25, -0.6];
  // the caps coming down round them and lying in the grass
  const capFallen = (i: number): {p: Pt; rot: number; tip: number} => {
    const land = 206.9 + 0.22 * i + 0.1 * rnd(i, 31);
    const X = 960 + rsym(i, 32) * 520;
    const yG = N_Y - 20 + 60 * rnd(i, 33);
    const u = clamp((t - (land - 0.9)) / 0.9);
    if (u >= 1) return {p: [X, yG], rot: rsym(i, 34) * 0.3, tip: 0.85};
    return {p: [X - 60 * (1 - u), lerp(-80, yG, u * u)], rot: rsym(i, 34) * 0.3 + (1 - u) * 3 * rsym(i, 35), tip: Math.sin(u * 6 + i)};
  };
  F.layer(1, () => {
    for (let i = 0; i < 7; i++) {
      const c = capFallen(i);
      if (c.p[1] >= N_Y - 30) capFree(F, c.p, 30, c.rot, c.tip);
    }
    four(F, NO_CAPS, xs, N_Y, N_M, t, 1, poses, faces, yaws);
    for (let i = 0; i < 7; i++) {
      const c = capFallen(i);
      if (c.p[1] < N_Y - 30) capFree(F, c.p, 30, c.rot, c.tip);
    }
  });
  F.post.bright = 1.04;
  void s;
}

// ---- shot O, 209.75 - 211.97: the parting, medium: the friends' backs going off with their cases --------
// Him from behind on the right edge, large; the three go three ways, the tall one turns on the onset
// 210.86 and waves. 211.97: his wave, close, in profile, the three small down the road.
const O_M = 200;
const PARTING: Light = {...LIGHTS.golden, front: 0.35};
const O_ME = {X: 1180, p: 2.6};
const O_TURN = 210.86;
/** Each roommate's walk: from (X, z) to (X, z), starting at t0, at v road units per second; back is
 *  when they turn to wave (none: they do not). */
const O_WALKS: ReadonlyArray<{spec: Spec; a: [number, number]; b: [number, number]; t0: number; v: number; back?: number}> = [
  {spec: ROOMMATE_TALL, a: [760, 1150], b: [380, 2700], t0: 209.75, v: 1.45 * O_M, back: O_TURN},
  {spec: ROOMMATE_GLASSES, a: [1080, 1220], b: [1500, 2700], t0: 209.85, v: 1.35 * O_M},
  {spec: ROOMIE4, a: [900, 1350], b: [880, 3600], t0: 209.75, v: 1.4 * O_M},
];
const SPEC22 = hero(22, {costume: 'campus'});

function walkerAt(F: Frame, w: typeof O_WALKS[number], i: number, t: number, k = 1): {p: number; draw: () => void} {
  const [ax, az] = w.a;
  const [bx, bz] = w.b;
  const m = O_M * k;
  const len = Math.hypot(bx - ax, bz - az);
  const g = gaitAt(t, {t0: w.t0, x0: 0, h: metres(w.spec) * m, heads: w.spec.heads, speed: w.v});
  const d = Math.min(len, g.d);
  const X = ax + ((bx - ax) * d) / len;
  const z = az + ((bz - az) * d) / len;
  const p = FOCAL / z;
  const yaw = Math.atan2(bx - ax, -(bz - az));
  return {p, draw: () => F.layer(p, () => atOne(F, () => {
    const look = w.back === undefined ? 0 : ramp(t, w.back, w.back + 0.35) * (1 - ramp(t, w.back + 1.0, w.back + 1.35));
    const h = metres(w.spec) * m * p;
    const P = over(t > w.t0 ? g.pose : idle(t, i), {turn: (bx < ax ? -1 : 1) * 1.0 * look, tilt: -0.06 * look}, 1);
    const raised = over(P, wave(t, 'big', bx < ax ? 'r' : 'l'), look);
    const x = gX(X, p);
    const y = groundY(F, p);
    const a = person(F, w.spec, {x, y, h, yaw, t, pose: raised, face: blendFace(FACES.smile, FACES.laugh, look), sway: 0.3});
    const dir = Math.sign(bx - ax) || 1;
    suitcase(F, a.hands[bx < ax ? 0 : 1], y, a.R * 0.95, dir, SUITCASES[i + 1], g.d * 0.05);
  }))};
}

/** The gate road at golden hour behind the parting (the world must be set). */
function partingSet(F: Frame, m: number): void {
  sky(F);
  clouds(F, {p: 0.03, kind: 'stratus', n: 4, y0: 260, y1: 420, size: 1.3, seed: 91, alpha: 0.8});
  F.layer(0.1, () => skyline(F, -2400, 4400, groundY(F, 0.1), {m: m * 0.1, seed: 7, floors: 16}));
  grove(F, 0.2, {p1: 0.3, kinds: ['camphor', 'broadleaf', 'poplar'], h: [700, 1100], density: 0.6, seed: 61, season: 'summer'});
  ground(F, 0.12, 1, {col: hex('#B8B0A0')});
  F.layer(0.45, () => road(F, F.ctx, -2400, 4400, groundY(F, 0.42), groundY(F, 0.5), {kind: 'asphalt', m: m * 0.45, seed: 3}));
  lawn(F, 0.9, hex('#C8BCA8'), 0.7);
}

export function parting(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = PARTING;
  world(F, {hor: 470, g: 1.35 * O_M, season: 'summer', wind: 0.2});
  F.cam = Cam.path(t, [[209.75, Cam.at(960, 520, 1.0)], [211.97, Cam.at(950, 512, 1.04)]]);
  partingSet(F, O_M);
  const draws: Array<{p: number; draw: () => void}> = [];
  // the taxi at the kerb on the left, the coach at its stop on the right, both waiting
  const taxiMv = still(gX(240, 0.47));
  draws.push({p: 0.47, draw: () => F.layer(0.47, () => atOne(F, () => car(F, taxiMv.x, groundY(F, 0.47), taxiMv,
    {kind: 'taxi', dir: -1, m: O_M * 0.47}))) });
  const busMv = still(gX(1800, 0.44));
  draws.push({p: 0.44, draw: () => F.layer(0.44, () => atOne(F, () => bus(F, busMv.x, groundY(F, 0.44), busMv,
    {kind: 'coach', dir: 1, m: O_M * 0.44, door: 1, passengers: 0.5}))) });
  O_WALKS.forEach((w, i) => draws.push(walkerAt(F, w, i, t)));
  // him, from behind on the right edge, his case upright beside him, watching them go
  draws.push({p: O_ME.p, draw: () => F.layer(O_ME.p, () => atOne(F, () => {
    const h = metres(SPEC22) * O_M * O_ME.p;
    const x = gX(O_ME.X, O_ME.p);
    const y = groundY(F, O_ME.p);
    const P = over(idle(t, 2, 0.5), {turn: -0.15 * ramp(t, O_TURN, O_TURN + 0.5), lS: 0.15, lE: 0.5});
    const a = person(F, SPEC22, {x, y, h, yaw: Math.PI + 0.12, t, pose: P, face: FACES.smile, sway: 0.2});
    suitcase(F, [a.hands[0][0] - a.R * 0.4, a.hands[0][1]], y, a.R * 0.95, -1, SUITCASES[0], 0, 1);
  }))});
  draws.sort((a, b) => a.p - b.p).forEach((d) => d.draw());
  godRays(F, {a: 0.3, n: 9, len: 1700, seed: 8});
  motes(F, {x0: 200, y0: 200, x1: 1720, y1: 800, n: 24, col: hex('#FFE0A0')});
  void s;
}

/** 211.97 - 213.08: his wave, close and in profile; the three small down the road beyond him. */
export function partingWave(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = PARTING;
  world(F, {hor: 560, g: 0.6 * O_M, season: 'summer', wind: 0.2});
  F.cam = Cam.path(t, [[211.97, Cam.at(960, 540, 1.0)], [213.08, Cam.at(975, 536, 1.03)]]);
  partingSet(F, O_M * 0.45);
  O_WALKS.map((w, i) => walkerAt(F, w, i, t, 0.42)).sort((a, b) => a.p - b.p).forEach((d) => d.draw());
  F.layer(1, () => atOne(F, () => {
    const h = 980;
    const waveW = ramp(t, 211.97, 212.15) * (1 - ramp(t, 212.75, 213.05));
    const P = over(over(idle(t, 2, 0.5), {tilt: -0.04, lean: 0.03}), wave(t, 'big', 'l'), waveW);
    const fc = blendFace({...FACES.smile, smile: 0.95, mouth: 0.25}, {...FACES.wistful, smile: 0.45, low: 0.3},
      ramp(t, 212.55, 213.0));
    person(F, SPEC22, {x: 1440, y: 1260, h, yaw: -Math.PI / 2 + 0.4, t, pose: P, face: fc, look: [-1, -0.05], sway: 0.25});
  }));
  godRays(F, {a: 0.28, n: 9, len: 1700, seed: 8});
  F.post.vignette = 0.3;
  void s;
}

// ---- 213.08 - 216.416: sunset, alone, down the subway steps --------------------------------------------------
// 213.08 wide: side on, the sun going down over the city on the left behind the campus trees, him
// small at the entrance looking back at it, his shadow long toward the steps. 214.19 close at the
// top of the steps: a breath, a look back over his shoulder, then down; the stone wall of the stair
// rises over him and his head is the last to sink, just before the bar at 216.414 (the city part
// cuts there to the platform below).
const SUNSET: Light = {...mixLight(LIGHTS.golden, LIGHTS.dusk, 0.4), front: 0.3, sunX: 0.28, sunAlt: 200, sunA: 1, glowA: 1,
  glowR: 1400, rimA: 1, sun: hex('#FFF2CC'), glow: hex('#FF9A58'), horizon: hex('#F7A472'), sunR: 62};
const S_CLOSE = 214.19;
const S_GO = 215.25; // he starts down
const S_V = 1.2; // metres per second
const S_PARAPET = 1.2; // metres: the wall he sinks behind

/** A long shadow on the street from a figure's feet away from the low sun (to the right). */
function longShadow(F: Frame, x: number, y: number, h: number, a: number): void {
  if (a <= 0.01) return;
  const c = F.ctx;
  const L = 2.6 * h;
  const g = c.createLinearGradient(x, y, x + L, y);
  const col = mix(F.light.shade, F.light.line, 0.45);
  g.addColorStop(0, css(col, 0.5 * a));
  g.addColorStop(1, css(col, 0));
  c.fillStyle = g;
  c.beginPath();
  c.moveTo(x - h * 0.06, y);
  c.lineTo(x + L, y + h * 0.05);
  c.lineTo(x + L * 0.95, y + h * 0.12);
  c.lineTo(x + h * 0.05, y + h * 0.04);
  c.closePath();
  c.fill();
}

export function subwayDown(F: Frame, s: Clock): void {
  const t = F.t;
  const close = t >= S_CLOSE;
  // one set at two scales: m units per metre, the street line yS, the top step at xT, him at x0
  const m = close ? 380 : 150;
  const yS = close ? 880 : 800;
  const xT = close ? 1060 : 1300;
  const x0 = close ? xT - 0.5 * m : xT - 3.6 * m; // wide: clear of the sign pillar, against the sun's glow
  F.light = SUNSET;
  world(F, {hor: close ? 600 : 650, g: (close ? 0.55 : 1) * (yS - 650), season: 'autumn', wind: 0.15});
  F.cam = close
    ? Cam.path(t, [[S_CLOSE, Cam.at(930, 540, 1.14)], [S_GO, Cam.at(950, 542, 1.15)], [216.42, Cam.at(1180, 560, 1.12)]])
    : Cam.path(t, [[213.08, Cam.at(960, 540, 1.0)], [S_CLOSE, Cam.at(980, 544, 1.02)]]);
  sky(F);
  clouds(F, {p: 0.03, kind: 'stratus', n: 5, y0: 250, y1: 450, size: 1.4, seed: 95, alpha: 0.8});
  F.layer(0.12, () => {
    skyline(F, -2400, 330, groundY(F, 0.12), {m: 9.5, seed: 11, floors: 12, lit: 0.15});
    skyline(F, 900, 4400, groundY(F, 0.12), {m: 9.5, seed: 12, floors: 12, lit: 0.15});
  });
  godRays(F, {a: close ? 0.36 : 0.48, n: 11, len: 1900, seed: 12});
  grove(F, 0.3, {p1: 0.42, kinds: ['ginkgo', 'camphor'], h: [650, 950], density: 0.6, seed: 71, season: 'autumn', gold: 1,
    x0: -3200, x1: close ? 200 : -900});
  ground(F, 0.12, 1, {col: hex('#B8A89A')});
  lawn(F, 1, hex('#B4A496'), 0.6);
  F.layer(1, () => {
    const h = metres(SPEC22) * m;
    const g = gaitAt(t, {t0: S_GO, x0, h, heads: SPEC22.heads, keys: [[S_GO, 0], [S_GO + 0.3, S_V * m]], dir: 1});
    const run = 0.3 * m;
    const rise = 0.16 * m;
    const stepY = (x: number): number => yS + Math.max(0, x - xT) * (rise / run);
    const walking = close && t > S_GO;
    const x = walking ? g.x : x0;
    subwayEntrance(F, xT, yS, {m, n: 16, parapet: close ? S_PARAPET : undefined, between: () => {
      const y = stepY(x);
      longShadow(F, x, yS, h, 1 - clamp((x - xT + 40) / 160));
      let P: Pose;
      let fc: Face;
      let yaw: number;
      if (!close) {
        // looking back at the sun, still; the slow breath of the end of the day
        P = over(idle(t, 2, 0.5), {turn: 0.2, tilt: -0.08});
        fc = blendFace({...FACES.wistful, open: 0.8}, {...FACES.peaceful, smile: 0.3}, ramp(t, 213.4, 213.9));
        yaw = -Math.PI / 2 + 0.35;
      } else {
        // the top step: a breath (head up), a look back over his shoulder at the campus, then down
        const br = Math.sin(Math.PI * clamp((t - S_CLOSE) / 0.6));
        const look = ramp(t, 214.5, 214.9) * (1 - ramp(t, 215.1, 215.45));
        P = walking ? over(g.pose, {tilt: 0.12, lean: 0.03})
          : over(idle(t, 2, 0.4), {tilt: -0.12 * br + 0.04 * look, lean: -0.03 * br, turn: 1.15 * look});
        fc = blendFace({...FACES.wistful, open: 0.75, low: 0.2}, {...FACES.peaceful, open: 0.5, curve: 0, smile: 0.3}, look);
        yaw = Math.PI / 2 - 0.15;
      }
      // the case stands behind his heel; his near (right) hand reaches back for its handle, lifts it
      // and carries it down beside his leg, so it sinks behind the stair wall with him (his head last)
      const Rc = bodyOf(SPEC22.heads, h, SPEC22.build ?? 1, SPEC22.headScale ?? 1).R * 1.45;
      const top = 3.47 * Rc; // the suitcase's wheels-to-handle height (kit: 2R + 1.35R + the wheel)
      const grab = close ? ramp(t, S_GO - 0.25, S_GO + 0.05) : 0;
      const lift = close ? ramp(t, S_GO, S_GO + 0.45) : 0;
      const stand: Pt = [x0 - 0.42 * m, yS - top];
      const carried: Pt = [x + 0.1 * m, y - 0.08 * m - top];
      const handle: Pt = [lerp(stand[0], carried[0], lift), lerp(stand[1], carried[1], lift)];
      person(F, SPEC22, {x, y, h, yaw, t, sway: 0.25, pose: over(P, {lS: 0.3, lE: 0.2, lA: 0.12}), face: fc,
        reach: grab > 0 ? {r: handle, w: grab} : undefined});
      suitcase(F, handle, handle[1] + top, Rc, 1, SUITCASES[0], 0, 1);
    }});
  });
  F.post.vignette = 0.45;
  F.post.warm = 0.08;
  void s;
}
