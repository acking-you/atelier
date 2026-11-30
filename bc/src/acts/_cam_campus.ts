/**
 * Part 3 helpers, the campus by day (147.527 to 168.61): the university gate in the big city
 * morning, the three friends cycling down the ginkgo avenue, and the departure motif at golden hour.
 *
 * Depth follows the world kit's ground plane (world/common): a thing at depth p stands on
 * groundY(p) and is p times its size at depth 1; units per metre at depth 1 are given per shot.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light} from '../kit/light';
import {Pt, RGB, clamp, css, hex, lerp, mix, rnd, smooth} from '../kit/core';
import type {Clock} from '../film/shots';
import {
  FACES, Face, Pose, ROOMMATE_GLASSES, ROOMMATE_TALL, Spec, bedroll, blendFace, bodyOf, commuter, gaitAt, guitar, hero, idle,
  over, person, ride, student, walkCycle, washbasin, wave,
} from '../kit/people';
import {
  clouds, fallen, gX, godRays, grass, ground, groundY, grove, leaves, motes, path, sky, tree, world,
} from '../kit/world';
import {bicycle} from '../kit/sets/vehicles';
import {campusGate, dormBlock, libraryHall, teachingBlock} from '../kit/sets/campus';
import {marks} from '../kit/sets/build';
import {skyline} from '../kit/sets/city';
import {atOne, beatsIn, lawn} from './_cam_common';

const FOCAL = 2000; // world/common: depth z = FOCAL / p, in road units

/** A person's height in metres (the cast's specs are 2.1 units per cm). */
const metres = (s: Spec): number => s.h / 210;

/** A freshman (or a parent, k < 0.3): the crowd kit's students out of their school tracksuits. */
function freshman(i: number): Spec {
  if (rnd(i, 71) < 0.3) return commuter(i + 40, 5);
  const s = student(i, 9);
  const tops = ['#E8E2D2', '#8EB4D8', '#D8826A', '#F2D27A', '#7E9E7A', '#C8B8E0', '#F4F4EE'].map(hex);
  const bottoms = ['#3E4A63', '#7A8CA8', '#2E3036', '#B8A886'].map(hex);
  const top = rnd(i, 72) < 0.5 ? 'tee' : 'hoodie';
  return {...s, h: s.h * 1.04, outfit: {...s.outfit, top, topCol: tops[Math.floor(rnd(i, 73) * tops.length)],
    sleeve: top === 'tee' ? 'short' : 'long', bottom: 'pants', bottomCol: bottoms[Math.floor(rnd(i, 74) * bottoms.length)],
    top2: undefined, bottom2: undefined, back: rnd(i, 75) < 0.6 ? 'backpack' : null}};
}

/** What an arrival carries: a rolling case, a bedroll on the back, the red washbasin, nothing. */
type Load = 'case' | 'bed' | 'basin' | '';
const CASES = ['#4E7E92', '#B8433A', '#3E4A63', '#D8B04A', '#6A8A5A'].map(hex);
const QUILTS = ['#7DA3C8', '#E2A6A0', '#9CC09A', '#E8C878'].map(hex);

/** Someone walking on the ground plane from (X, z0) at speed v (road units/s; + away from the
 *  camera), seen from behind (or in front, v < 0), with what they carry. Returns its depth for
 *  sorting and a drawer. */
function walker(F: Frame, spec: Spec, X: number, z0: number, v: number, t0: number, m: number, seed: number,
  load: Load = ''): {p: number; draw: () => void} {
  const t = F.t;
  const z = Math.max(80, z0 + v * Math.max(0, t - t0));
  const p = FOCAL / z;
  return {p, draw: () => F.layer(p, () => atOne(F, () => {
    const h = metres(spec) * m * p;
    const g = walkCycle(t - t0, Math.abs(v) * p * 0.9, h, spec.heads, rnd(seed, 3));
    const x = gX(X, p);
    const y = groundY(F, p);
    let hand: Pt | null = null;
    if (load === 'case') {
      hand = [x + h * 0.22, y - h * 0.44];
      caseFromBehind(F, hand, y, h, 0.1 + 0.03 * Math.sin(t * 6 + seed), CASES[seed % CASES.length]);
    }
    const a = person(F, spec, {x, y, h, yaw: v >= 0 ? Math.PI + rnd(seed, 4) * 0.3 - 0.15 : 0.1, t, pose: g.pose,
      face: FACES.smile, reach: hand ? {r: hand, w: 0.9} : undefined});
    if (load === 'bed') bedroll(F, [a.back[0], a.back[1] + a.R * 0.9], a.R * 0.85, 0.04 * Math.sin(t * 5 + seed),
      QUILTS[seed % QUILTS.length]);
    if (load === 'basin') washbasin(F, [a.hands[0][0], a.hands[0][1] + a.R * 0.15], a.R * 0.62, 0.15);
  }))};
}

// ---- shot D, 147.527 - 151.97: out of the tunnel's white, the big city morning, the gate -----------
// The camera tilts down from the towers to the gate, high over everyone; the plaza is full of
// arrivals with their families and luggage, welcome tents on both sides; he stands small in the
// middle of the opening, looks up at it, and goes in with the others.
const D_M = 40; // units per metre at depth 1: the gate
const D_HOR = 760;
export const MORNING: Light = {...LIGHTS.morning, sunX: 0.24, sunAlt: 360, front: 0.62, glowA: 0.55};
const D_ME = hero(18, {backpack: true});
const D_ME_Z = 1200; // road units: in the open lane before the gate
const D_GO = 150.87; // on a beat
/** The arrivals: screen x where they start, depth z0 (road units), speed (+ away), what they carry,
 *  a parent (1). An open lane runs down the middle to the opening: he stands in it. */
const D_CROWD: ReadonlyArray<readonly [number, number, number, Load, number]> = [
  // close to the lens: two families with their things
  [430, 700, 48, 'bed', 1], [560, 720, 48, 'case', 0], [320, 760, 46, 'basin', 1],
  [1540, 740, 50, 'case', 1], [1420, 780, 50, '', 0],
  // the plaza
  [700, 980, 52, 'case', 0], [1230, 1020, 50, 'case', 0], [1330, 1080, 50, 'bed', 1], [590, 1150, 54, '', 0],
  [1190, 1300, 48, 'basin', 1], [740, 1330, 52, 'case', 0], [1420, 1300, 55, '', 0],
  // at the gate and through it
  [690, 1620, 50, 'case', 0], [1235, 1660, 52, '', 0], [1150, 1900, 48, 'case', 1], [770, 1950, 50, 'bed', 1],
  [640, 2150, 55, '', 0], [1280, 2250, 50, 'case', 0], [830, 2600, 50, '', 0], [1110, 2900, 52, 'case', 0],
  [1040, 3500, 50, '', 0],
];
const PARENT_TOPS = ['#D8C8A8', '#9EB8D0', '#C89888', '#B8C4A0', '#E0D8C8'].map(hex);
const PARENT_BOTTOMS = ['#6A7080', '#8A8070', '#5A6478', '#7A6A5A'].map(hex);
/** A parent in light summer clothes (lighter than him: he stays the darkest shape). */
function parent(i: number): Spec {
  const s = commuter(i + 40, 5);
  return {...s, outfit: {...s.outfit, top: 'shirt', topCol: PARENT_TOPS[i % PARENT_TOPS.length], sleeve: 'rolled',
    bottomCol: PARENT_BOTTOMS[i % PARENT_BOTTOMS.length], back: null, neck: null}};
}
/** A welcome volunteer in the white tee of the day. */
function volunteer(i: number): Spec {
  const s = student(i + 20, 4);
  return {...s, h: s.h * 1.04, outfit: {...s.outfit, top: 'tee', topCol: hex('#F4F2EA'), sleeve: 'short', bottom: 'pants',
    bottomCol: hex('#3E4A63'), top2: undefined, bottom2: undefined, back: null}};
}

export function gate(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = MORNING;
  world(F, {hor: D_HOR, g: 1.5 * D_M, season: 0.62, wind: 0.25});
  // the white clears on the sky over the towers; the camera tilts down to the gate and to him
  F.post.fadeCol = [1, 0.98, 0.95];
  F.post.fade = 1 - smooth(clamp((t - 147.527) / 0.8));
  const tilt = 600 * (1 - smooth(clamp((t - 147.7) / 2.05))); // down on the bar at 149.75
  F.cam = Cam.path(t, [[147.527, Cam.at(960, 540, 1)], [151.97, Cam.at(960, 545, 1.035)]]).tilt(tilt);
  sky(F);
  clouds(F, {p: 0.03, kind: 'cumulus', n: 3, y0: 120, y1: 300, size: 0.9, tower: 0.25, seed: 31});
  clouds(F, {p: 0.04, kind: 'cirrus', n: 3, y0: -300, y1: 50, seed: 32});
  // the city: towers in the morning haze, gathered to the sides so the gate stands against sky
  F.layer(0.1, () => {
    skyline(F, -900, 640, groundY(F, 0.1), {m: 0.1 * D_M, seed: 11, kind: 'glass', gap: 10});
    skyline(F, 1560, 3100, groundY(F, 0.1), {m: 0.1 * D_M, seed: 12, kind: 'glass', gap: 12});
  });
  F.layer(0.17, () => {
    skyline(F, -1300, 330, groundY(F, 0.17), {m: 0.17 * D_M, seed: 14, gap: 16, floors: 24});
    skyline(F, 1660, 3300, groundY(F, 0.17), {m: 0.17 * D_M, seed: 15, gap: 14, floors: 30});
  });
  // the campus behind the gate: trees, the library at the end of the avenue
  grove(F, 0.3, {p1: 0.42, kinds: ['broadleaf', 'ginkgo', 'camphor'], h: [420, 620], density: 0.85, seed: 7, gold: 0.25});
  F.layer(0.5, () => libraryHall(F, gX(960, 0.5) - 20 * D_M * 0.5, groundY(F, 0.5), {m: D_M * 0.5}));
  ground(F, 0.3, 8, {col: hex('#8FAE6A')});
  path(F, [[960, 0.5], [960, 1.0]], 420, {col: hex('#C9BFA8'), edge: hex('#7E9A5A')});
  // the avenue of ginkgo in the opening, two rows converging on the library
  const ps = [0.52, 0.58, 0.65, 0.74, 0.85, 0.97];
  ps.forEach((p, k) => F.layer(p, () => {
    for (const side of [-1, 1]) {
      const X = 960 + side * (320 + 30 * rnd(k, 3));
      tree(F, gX(X, p), groundY(F, p), {kind: 'ginkgo', h: 11 * D_M * p * (0.9 + 0.2 * rnd(k * 2 + side, 5)), seed: k * 2 +
        (side > 0 ? 1 : 0), gold: 0.3});
    }
  }));
  // everyone, nearest last; those already through the gate go before it
  const fig: Array<{p: number; draw: () => void}> = D_CROWD.map(([sx, z0, v, load, par], i) =>
    walker(F, par ? parent(i) : freshman(i), 960 + ((sx - 960) * z0) / FOCAL, z0, v, 147.3 - 0.13 * i, D_M, i,
      load));
  const go = smooth(clamp((t - D_GO) / 0.6));
  const myP = FOCAL / (D_ME_Z + 52 * Math.max(0, t - D_GO) * go);
  fig.push({p: myP, draw: () => F.layer(myP, () => atOne(F, () => {
    const h = metres(D_ME) * D_M * myP;
    const x = gX(960, myP);
    const y = groundY(F, myP);
    const g = gaitAt(t, {t0: D_GO, x0: 0, h, heads: D_ME.heads, onBeat: true, keys: [[D_GO, 0], [D_GO + 0.55, 0.9 * h]],
      arms: 0.5});
    const look = smooth(clamp((t - 149.2) / 0.9)) * (1 - 0.6 * go);
    const P: Pose = over(go > 0.01 ? g.pose : idle(t, 1), {tilt: -0.42 * look, lean: -0.05 * look, rS: 0.15, rE: 0.35,
      rA: 0.25});
    // the suitcase stands at his right hand, then rolls after him
    const hand: Pt = [x + h * 0.22, y - h * 0.44];
    caseFromBehind(F, hand, y, h, 0.12 * go);
    person(F, D_ME, {x, y, h, yaw: Math.PI - 0.2, t, pose: P, face: FACES.wonder, reach: {r: hand, w: 1 - go * 0.2}});
  }))});
  fig.sort((a, b) => a.p - b.p);
  fig.filter((f) => f.p < 1).forEach((f) => f.draw());
  // the gate and its banner, the welcome tents before its wings
  F.layer(1, () => {
    const g = campusGate(F, 960, groundY(F, 1), {m: D_M});
    welcomeBanner(F, g.opening.x + g.opening.w * 0.1, g.lintel.y + g.lintel.h + 0.25 * D_M, g.opening.w * 0.8, 1.5 * D_M, t);
  });
  lawn(F, 1.0, hex('#CFC6B4'), 0.75);
  const tents: Array<{p: number; draw: () => void}> = ([[235, 1250, 0], [1690, 1230, 1]] as const).map(([sx, z, k]) => {
    const p = FOCAL / z;
    const X = 960 + (sx - 960) / p;
    return {p, draw: () => F.layer(p, () => atOne(F, () => welcomeTent(F, gX(X, p), groundY(F, p), D_M * p, k, (x0, w, yB) => {
      for (let j = 0; j < 2; j++) {
        const spec = volunteer(k * 2 + j);
        const h = metres(spec) * D_M * p;
        const waving = j === k ? smooth(clamp((t - 148.6 - 0.4 * k) / 0.4)) : 0;
        person(F, spec, {x: x0 + w * (0.3 + 0.4 * j), y: yB, h, yaw: (j ? -0.35 : 0.35) * (k ? -1 : 1), t,
          pose: over(idle(t, 7 + j + 2 * k, 0.6), wave(t, 'small', k ? 'l' : 'r'), waving), face: FACES.smile});
      }
    })))};
  });
  [...fig.filter((f) => f.p >= 1), ...tents].sort((a, b) => a.p - b.p).forEach((f) => f.draw());
  motes(F, {x0: 0, y0: 150, x1: 1920, y1: 900, n: 18, col: hex('#FFF6DA')});
  void s;
}

/** A welcome tent at x (centre) on the ground line yG, m units per metre: a red pop-up canopy on
 *  four legs, its valance printed with pale marks (never characters), a table in a white cloth;
 *  staff(x0, w, y) draws whoever stands behind the table (x0 its left end, w its width). */
function welcomeTent(F: Frame, x: number, yG: number, m: number, seed: number,
  staff: (x0: number, w: number, y: number) => void): void {
  const c = F.ctx;
  const w = 3.2 * m;
  const hp = 2.45 * m;
  const red = F.tone(hex('#C8352B'), 1, 0.85);
  const leg = css(F.tone(hex('#B8BCC2'), 1, 0.6));
  const lw = Math.max(1, 0.05 * m);
  // the back legs, the people behind the table, the table
  c.fillStyle = leg;
  for (const u of [0.1, 0.9]) c.fillRect(x - w / 2 + u * w - lw / 2, yG - 0.25 * m - hp, lw, hp);
  staff(x - 0.9 * m, 1.8 * m, yG - 0.2 * m);
  const tw = 2.0 * m;
  const th = 0.78 * m;
  const cloth = F.tone(hex('#F2EFE6'), 1, 0.85);
  c.fillStyle = css(cloth);
  c.fillRect(x - tw / 2, yG - th, tw, th);
  c.fillStyle = css(mix(cloth, F.light.shade, 0.25));
  c.fillRect(x - tw / 2, yG - th, tw, 0.06 * m);
  marks(c, x - tw * 0.35, yG - th * 0.62, tw * 0.7, th * 0.26, css(F.tone(hex('#C8352B'), 1, 0.8)), 40 + seed, 4);
  // a stack of papers and a water bottle on the table
  c.fillStyle = css(F.tone(hex('#FAF8F2'), 1, 0.9));
  c.fillRect(x - tw * 0.3, yG - th - 0.05 * m, 0.4 * m, 0.05 * m);
  c.fillStyle = css(F.tone(hex('#8EC0D8'), 1, 0.7));
  c.fillRect(x + tw * 0.25, yG - th - 0.26 * m, 0.08 * m, 0.26 * m);
  // the front legs and the canopy: a shallow peaked roof over a straight valance
  c.fillStyle = leg;
  for (const u of [0, 1]) c.fillRect(x - w / 2 + u * w - lw / 2, yG - hp, lw, hp);
  const yV = yG - hp;
  const vh = 0.32 * m;
  c.beginPath();
  c.moveTo(x - w / 2 - 0.08 * m, yV);
  c.lineTo(x - w * 0.12, yV - 0.55 * m);
  c.lineTo(x + w * 0.12, yV - 0.55 * m);
  c.lineTo(x + w / 2 + 0.08 * m, yV);
  c.closePath();
  const g = c.createLinearGradient(0, yV - 0.55 * m, 0, yV);
  g.addColorStop(0, css(mix(red, F.light.key, 0.22)));
  g.addColorStop(1, css(red));
  c.fillStyle = g;
  c.fill();
  c.fillStyle = css(mix(red, F.light.shade, 0.12));
  c.fillRect(x - w / 2 - 0.08 * m, yV, w + 0.16 * m, vh);
  marks(c, x - w * 0.34, yV + vh * 0.25, w * 0.68, vh * 0.5, css(F.tone(hex('#F6EEDA'), 1, 0.9)), 50 + seed, 6);
  // a scalloped hem
  c.fillStyle = css(mix(red, F.light.shade, 0.2));
  const n = 8;
  for (let i = 0; i < n; i++) {
    c.beginPath();
    c.arc(x - w / 2 - 0.08 * m + ((i + 0.5) / n) * (w + 0.16 * m), yV + vh, (w + 0.16 * m) / n / 2, 0, Math.PI);
    c.fill();
  }
}

/** The red welcome banner strung under the gate's lintel: the cloth sags a little and ripples in the
 *  breeze; on it a row of gilt marks (never characters). */
function welcomeBanner(F: Frame, x: number, y: number, w: number, h: number, t: number): void {
  const c = F.ctx;
  const red = F.tone(hex('#C8322A'), 1, 0.8);
  const n = 24;
  const edge = (u: number, k: number): Pt => {
    const sag = Math.sin(u * Math.PI) * h * 0.22;
    const ripple = Math.sin(u * 9 - t * 3.1) * h * 0.04 * Math.sin(u * Math.PI) * (0.4 + 0.6 * k);
    return [x + u * w, y + sag + ripple + k * h];
  };
  c.beginPath();
  for (let i = 0; i <= n; i++) {
    const p = edge(i / n, 0);
    if (i === 0) c.moveTo(p[0], p[1]);
    else c.lineTo(p[0], p[1]);
  }
  for (let i = n; i >= 0; i--) {
    const p = edge(i / n, 1);
    c.lineTo(p[0], p[1]);
  }
  c.closePath();
  const g = c.createLinearGradient(0, y, 0, y + h * 1.3);
  g.addColorStop(0, css(mix(red, F.light.key, 0.12)));
  g.addColorStop(1, css(mix(red, F.light.shade, 0.25)));
  c.fillStyle = g;
  c.fill();
  c.strokeStyle = css(F.ink(red), 0.7);
  c.lineWidth = Math.max(1, 0.05 * h);
  c.stroke();
  // the cords up to the piers
  c.beginPath();
  const a = edge(0, 0);
  const b = edge(1, 0);
  c.moveTo(a[0], a[1]);
  c.lineTo(a[0] - 0.4 * h, a[1] - 0.25 * h);
  c.moveTo(b[0], b[1]);
  c.lineTo(b[0] + 0.4 * h, b[1] - 0.25 * h);
  c.stroke();
  // the gilt marks: short strokes and dots along the middle
  const gold = css(F.tone(hex('#F2D27A'), 1, 0.95));
  c.fillStyle = gold;
  for (let i = 0; i < 11; i++) {
    const u = 0.1 + (i / 10) * 0.8;
    const p = edge(u, 0.5);
    const wide = i % 3 === 1 ? 0.5 : 0.28;
    c.fillRect(p[0] - wide * h * 0.5, p[1] - h * 0.12, wide * h, h * 0.24);
  }
}

/** A rolling suitcase seen from behind its owner: upright beside him, its handle up to his hand;
 *  tilt leans it toward him as it rolls. Coloured line art like every prop that moves. */
function caseFromBehind(F: Frame, hand: Pt, yG: number, h: number, tilt: number, base = hex('#4E7E92')): void {
  const c = F.ctx;
  const w = h * 0.2;
  const hh = h * 0.3;
  const col = F.tone(base, 1, 0.55);
  const ink = F.ink(col);
  const lw = Math.max(1, h * 0.006);
  c.save();
  c.translate(hand[0], yG);
  c.rotate(-tilt);
  c.lineJoin = 'round';
  c.lineWidth = lw;
  c.strokeStyle = css(ink);
  // the telescopic handle
  c.fillStyle = css(F.tone(hex('#9AA0A8'), 1, 0.6));
  for (const dx of [-w * 0.18, w * 0.18]) c.fillRect(dx - lw, -(yG - hand[1]), lw * 2, yG - hand[1] - hh);
  c.beginPath();
  c.roundRect(-w * 0.26, -(yG - hand[1]) - lw * 2, w * 0.52, lw * 4, lw * 2);
  c.fillStyle = css(F.tone(hex('#2E3036'), 1, 0.4));
  c.fill();
  // the shell, its ribs and a shaded side
  c.beginPath();
  c.roundRect(-w / 2, -hh - h * 0.02, w, hh, w * 0.12);
  c.fillStyle = css(col);
  c.fill();
  c.stroke();
  c.fillStyle = css(mix(col, F.light.line, 0.25));
  c.fillRect(w * 0.18, -hh - h * 0.02 + lw, w * 0.3, hh - lw * 2);
  c.strokeStyle = css(mix(col, ink, 0.5));
  for (const k of [-0.2, 0.05]) {
    c.beginPath();
    c.moveTo(w * k, -hh);
    c.lineTo(w * k, -h * 0.04);
    c.stroke();
  }
  c.fillStyle = css(F.tone(hex('#26262A'), 1, 0.3));
  for (const dx of [-w * 0.34, w * 0.34]) {
    c.beginPath();
    c.arc(dx, -h * 0.015, h * 0.016, 0, Math.PI * 2);
    c.fill();
  }
  c.restore();
}

// ---- the ginkgo avenue from the side (E1 wide, E2 close) -------------------------------------------
export const AUTUMN: Light = {...LIGHTS.autumn, sunX: 0.2, sunAlt: 300, front: 0.5, rimA: 0.8};
const RIDER = hero(19);

/** A rider: ground X (road units) and the depth of his line on the path (the path is a few metres
 *  wide, so the three never ride in one line). */
interface Rider {spec: Spec; X: number; p: number; v: number; seed: number; frame: RGB; basket?: boolean; guitar?: boolean}

/** One rider on his bicycle, riding right, in his own depth layer; m units per metre at depth 1. */
function rider(F: Frame, r: Rider, m: number, o: {face: Face; turn?: number; wave?: number}): void {
  F.layer(r.p, () => atOne(F, () => riderHere(F, r, m * r.p, gX(r.X, r.p), groundY(F, r.p), o)));
}

function riderHere(F: Frame, r: Rider, m: number, x: number, yG: number, o: {face: Face; turn?: number; wave?: number}):
  void {
  const t = F.t;
  const h = metres(r.spec) * m;
  const bk = bicycle(F, x, yG, {m, dir: 1, dist: x, speed: r.v * r.p, frame: r.frame, basket: r.basket});
  const B = bodyOf(r.spec.heads, h, r.spec.build ?? 1);
  const rr = ride(B, bk, 1);
  const bob = Math.sin(t * 7 + r.seed) * 0.004;
  let P: Pose = over(rr.pose, {turn: o.turn ?? 0, bob, tilt: -0.05});
  if (o.wave) P = over(P, {lS: 2.6, lA: 0.5, lE: 0.3 + 0.25 * Math.sin(t * 9)}, o.wave);
  person(F, r.spec, {x: rr.x, y: rr.y, h, yaw: Math.PI / 2, t, pose: P, face: o.face, sway: 0.4, wind: -0.5,
    behind: r.guitar ? (a) => guitar(F, [a.back[0] - a.R * 0.4, a.back[1] + a.R * 0.2], a.R * 1.4, -1.25) : undefined});
}

/** The avenue's two rows seen from the side: the far row behind the riders, trunks only for the
 *  near row (their crowns are above the frame), never evenly spaced. */
function avenueSide(F: Frame, m: number, pFar: number, pNear: number, gold = 1): void {
  const spacing = 7.5 * m; // metres between trees, at depth 1
  const row = (p: number, salt: number, near: boolean) => F.layer(p, () => {
    const [l, , r] = F.view(p, 400);
    const gap = spacing * p;
    const y = groundY(F, p);
    for (let k = Math.floor(l / gap) - 1; k * gap < r + gap; k++) {
      const x = (k + 0.35 * (rnd(k, salt) - 0.5)) * gap;
      const h = (12 + 3 * rnd(k, salt + 1)) * m * p;
      if (near) trunk(F, x, y, h, p, k + salt);
      else tree(F, x, y, {kind: 'ginkgo', h, seed: (k & 7) + salt, gold});
    }
  });
  row(pFar, 11, false);
  return void row(pNear, 23, true);
}

/** A near ginkgo's trunk: tall, slightly leaning, lit on the sun side, bark marks; the crown is out
 *  of the frame above. */
function trunk(F: Frame, x: number, yG: number, h: number, p: number, seed: number): void {
  const c = F.ctx;
  const w = h * 0.017 * (0.85 + 0.3 * rnd(seed, 2));
  const lean = (rnd(seed, 3) - 0.5) * 0.06;
  const bark = hex('#4E4038');
  const g = c.createLinearGradient(x - w, 0, x + w, 0);
  const lit = F.light.sunX < 0.5;
  g.addColorStop(0, css(F.tone(bark, p, lit ? 0.75 : 0.15)));
  g.addColorStop(0.5, css(F.tone(bark, p, 0.4)));
  g.addColorStop(1, css(F.tone(bark, p, lit ? 0.12 : 0.75)));
  c.fillStyle = g;
  c.beginPath();
  c.moveTo(x - w * 1.25, yG);
  c.quadraticCurveTo(x - w, yG - h * 0.08, x - w * 0.9 + lean * h * 0.5, yG - h * 0.5);
  c.lineTo(x - w * 0.8 + lean * h, yG - h);
  c.lineTo(x + w * 0.8 + lean * h, yG - h);
  c.lineTo(x + w * 0.9 + lean * h * 0.5, yG - h * 0.5);
  c.quadraticCurveTo(x + w, yG - h * 0.08, x + w * 1.25, yG);
  c.closePath();
  c.fill();
  c.fillStyle = css(F.tone(hex('#2E2622'), p, 0.2), 0.35);
  for (let i = 0; i < 9; i++) {
    const yy = yG - h * (0.05 + 0.6 * rnd(seed * 13 + i, 4));
    c.fillRect(x - w * 0.6 + lean * (yG - yy) + w * 0.9 * rnd(seed * 13 + i, 5), yy, w * 0.12, h * 0.03);
  }
}

/** The light through the canopy: soft warm dapples sliding over the riders' plane. */
function dapple(F: Frame, k: number, speed: number, seed: number): void {
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalCompositeOperation = 'soft-light';
    for (let i = 0; i < 16; i++) {
      const x = ((rnd(i, seed) * 2600 - F.t * speed * (0.8 + 0.4 * rnd(i, seed + 1))) % 2600 + 2600) % 2600 - 340;
      const y = 220 + 600 * rnd(i, seed + 2);
      const r = 90 + 160 * rnd(i, seed + 3);
      const g = c.createRadialGradient(x, y, 0, x, y, r);
      g.addColorStop(0, css(hex('#FFE7A8'), 0.55 * k));
      g.addColorStop(1, css(hex('#FFE7A8'), 0));
      c.fillStyle = g;
      c.fillRect(x - r, y - r, 2 * r, 2 * r);
    }
    c.restore();
  });
}

const E_M = 120; // units per metre at depth 1 (the riders), wide
const E_V = 4.2 * E_M; // riding speed, units/s
const E_T0 = 151.97;

export function rideWide(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = AUTUMN;
  world(F, {hor: 560, g: 1.6 * E_M, season: 'autumn', wind: 0.4, windDir: 1});
  const base = E_V * (t - E_T0);
  const riders: Rider[] = [
    {spec: ROOMMATE_TALL, X: base + 1010 + 60 * Math.sin((t - E_T0) * 0.7), p: 0.94, v: E_V, seed: 1,
      frame: hex('#2F2F36'), guitar: true},
    {spec: RIDER, X: base + 40 + 110 * smooth(clamp((t - 153.4) / 2.2)), p: 1.0, v: E_V, seed: 2, frame: hex('#2F5E8E')},
    {spec: ROOMMATE_GLASSES, X: base - 330 + 50 * Math.sin((t - E_T0) * 0.9 + 1), p: 1.05, v: E_V, seed: 3,
      frame: hex('#8E3A3A'), basket: true},
  ];
  F.cam = Cam.at(base + 150, 600, 0.92);
  sky(F);
  clouds(F, {p: 0.03, kind: 'cumulus', n: 3, y0: 260, y1: 380, size: 0.8, tower: 0.3, seed: 41});
  F.layer(0.26, () => {
    teachingBlock(F, -400, groundY(F, 0.26), {m: 0.26 * E_M * 0.5, seed: 3});
    dormBlock(F, 1900, groundY(F, 0.26), {m: 0.26 * E_M * 0.5, seed: 6});
  });
  grove(F, 0.34, {p1: 0.44, kinds: ['ginkgo', 'camphor'], h: [900, 1400], density: 0.6, seed: 12, gold: 0.9});
  ground(F, 0.3, 1, {col: hex('#A8A060')});
  lawn(F, 1, hex('#A49A5A'), 0.65);
  avenueSide(F, E_M, 0.62, 1.32);
  F.layer(1, () => {
    const c = F.ctx;
    const [l, , r] = F.view(1, 100);
    c.fillStyle = css(F.tone(hex('#C8BCA4'), 1, 0.7));
    c.fillRect(l, groundY(F, 0.92) - 0.02 * E_M, r - l, groundY(F, 1.08) - groundY(F, 0.92));
    fallen(F, {p0: 0.9, p1: 1.1, x0: l, x1: r, n: 160, kind: 'ginkgo', size: 0.12 * E_M});
  });
  const fTall = blendFace(FACES.laugh, {...FACES.smile, talk: 1}, F.ramp(153.2, 153.6) * (1 - F.ramp(155, 155.4)));
  rider(F, riders[0], E_M, {face: fTall, turn: -0.9 * F.ramp(152.8, 153.3) * (1 - F.ramp(155.2, 155.8))});
  rider(F, riders[1], E_M, {face: blendFace(FACES.smile, FACES.laugh, F.ramp(153.5, 153.9)), turn: 0.15});
  rider(F, riders[2], E_M, {face: FACES.laugh, turn: -0.3});
  F.layer(1, () => {
    const y = groundY(F, 1);
    const [l, , r] = F.view(1, 100);
    leaves(F, {kind: 'ginkgo', n: 26, from: [l, y - 14 * E_M, r, y - 7 * E_M], ground: y + 0.2 * E_M, size: 0.14 * E_M,
      fall: 5, seed: 3, beats: beatsIn(E_T0 - 6, E_T0 + 12), burst: 3});
  });
  dapple(F, 0.8, 120, 5);
  F.layer(1.6, () => {
    const [l, , r] = F.view(1.6, 100);
    atOne(F, () => grass(F, l, r, groundY(F, 1.6), {h: 0.35 * E_M * 1.6, density: 0.7, seed: 8, season: 'autumn'}));
    leaves(F, {kind: 'ginkgo', n: 6, from: [l, groundY(F, 1.6) - 9 * E_M * 1.6, r, groundY(F, 1.6) - 6 * E_M * 1.6],
      ground: groundY(F, 1.6) + 40, size: 0.2 * E_M * 1.6, fall: 4, seed: 9});
  });
  void s;
}

// ---- shot E2, 156.42 - 162.79: closer, riding with them; a leaf caught on the hit -------------------
const E2_M = 250;
const E2_V = 4.2 * E2_M;
const E2_T0 = 156.42;
const CATCH0 = 159.46; // the gust (a measured hit): he looks up
const CATCH1 = 160.15; // the leaf lands in his hand
const SHOW = 160.86; // the bar: he holds it up to show them

/** A ginkgo leaf: a little fan on a stalk, at p, rotated by rot. */
function ginkgoLeaf(F: Frame, p: Pt, size: number, rot: number): void {
  const c = F.ctx;
  const col = F.tone(hex('#F6C93A'), 1, 0.8);
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  c.beginPath();
  c.moveTo(0, 0);
  c.lineTo(-size * 0.08, size * 0.55);
  c.strokeStyle = css(F.ink(col, 0.5));
  c.lineWidth = Math.max(1, size * 0.06);
  c.stroke();
  c.beginPath();
  c.moveTo(0, 0);
  c.bezierCurveTo(-size * 0.7, -size * 0.1, -size * 0.75, -size * 0.75, -size * 0.1, -size * 0.85);
  c.lineTo(0, -size * 0.6);
  c.lineTo(size * 0.1, -size * 0.85);
  c.bezierCurveTo(size * 0.75, -size * 0.75, size * 0.7, -size * 0.1, 0, 0);
  c.fillStyle = css(col);
  c.fill();
  c.strokeStyle = css(F.ink(col, 0.45));
  c.lineWidth = Math.max(1, size * 0.05);
  c.stroke();
  c.restore();
}

export function rideClose(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = AUTUMN;
  world(F, {hor: 470, g: 1.3 * E2_M, season: 'autumn', wind: 0.5, windDir: 1});
  const base = E2_V * (t - E2_T0);
  // the glasses one stands on his pedals on the hit and catches up; the tall one drifts ahead
  const catchUp = smooth(clamp((t - 158.07) / 1.4));
  const me: Rider = {spec: RIDER, X: base, p: 1, v: E2_V, seed: 2, frame: hex('#2F5E8E')};
  const tall: Rider = {spec: ROOMMATE_TALL, X: base + 650 + 90 * Math.sin((t - E2_T0) * 0.5), p: 0.95, v: E2_V, seed: 1,
    frame: hex('#2F2F36'), guitar: true};
  const glas: Rider = {spec: ROOMMATE_GLASSES, X: base - 1350 + 820 * catchUp, p: 1.06, v: E2_V, seed: 3,
    frame: hex('#8E3A3A'), basket: true};
  F.cam = Cam.at(base + 80, 560, 0.9).shake(t, 2, 4, 0.8);
  sky(F);
  grove(F, 0.3, {p1: 0.4, kinds: ['ginkgo', 'camphor', 'ginkgo'], h: [1400, 2200], density: 0.8, seed: 21, gold: 1});
  ground(F, 0.3, 1, {col: hex('#B0A262')});
  lawn(F, 1, hex('#A89C5C'), 0.65);
  avenueSide(F, E2_M, 0.55, 1.4);
  F.layer(1, () => {
    const c = F.ctx;
    const [l, , r] = F.view(1, 100);
    c.fillStyle = css(F.tone(hex('#C8BCA4'), 1, 0.7));
    c.fillRect(l, groundY(F, 0.93) - 0.02 * E2_M, r - l, groundY(F, 1.09) - groundY(F, 0.93));
    fallen(F, {p0: 0.95, p1: 1.05, x0: l, x1: r, n: 120, kind: 'ginkgo', size: 0.1 * E2_M});
  });
  const talk = F.ramp(156.6, 156.9) * (1 - F.ramp(157.6, 157.9));
  const back2 = F.ramp(160.9, 161.3) * (1 - F.ramp(162.2, 162.6));
  rider(F, tall, E2_M, {face: blendFace(blendFace(FACES.smile, {...FACES.smile, talk: 1}, talk), FACES.laugh, back2),
    turn: -1.1 * Math.max(talk, back2)});
  F.layer(1, () => {
    const y = groundY(F, 1);
    const [l, , r] = F.view(1, 100);
    // him: laughing at the joke, then the gust: he looks up, a hand off the bar, the leaf is his
    const up = smooth(clamp((t - CATCH0) / 0.35)) * (1 - smooth(clamp((t - SHOW) / 0.4)));
    const reach = smooth(clamp((t - (CATCH0 + 0.2)) / 0.45)) * (1 - 0.35 * smooth(clamp((t - CATCH1) / 0.3)));
    const show = smooth(clamp((t - SHOW) / 0.45)) * (1 - smooth(clamp((t - 162.3) / 0.4)));
    let fc = blendFace(FACES.smile, FACES.laugh, F.ramp(157.2, 157.5) * (1 - F.ramp(158.6, 159.2)));
    fc = blendFace(fc, FACES.wonder, up);
    fc = blendFace(fc, FACES.laugh, show);
    const h = metres(RIDER) * E2_M;
    const bk = bicycle(F, me.X, y, {m: E2_M, dir: 1, dist: me.X, speed: E2_V, frame: me.frame});
    const rr = ride(bodyOf(RIDER.heads, h, RIDER.build ?? 1), bk, 1);
    let P: Pose = over(rr.pose, {bob: Math.sin(t * 7 + 2) * 0.004, tilt: -0.05 - 0.4 * up, turn: -0.9 * show});
    P = over(P, {rS: 2.65, rA: 0.35, rE: 0.35}, reach * (1 - show));
    P = over(P, {rS: 2.0, rA: 0.2, rE: 0.9, rF: 0.3}, show);
    const a = person(F, RIDER, {x: rr.x, y: rr.y, h, yaw: Math.PI / 2, t, pose: P, face: fc, sway: 0.4, wind: -0.5,
      look: [0.2 - 0.6 * show, -0.8 * up]});
    // the leaf: falling and swinging toward the hand, then held in it
    const hand = a.hands[1];
    const u = clamp((t - (CATCH0 - 0.3)) / (CATCH1 - CATCH0 + 0.3));
    if (t > CATCH0 - 0.3) {
      const fly: Pt = [hand[0] + 260 * (1 - u) + 90 * Math.sin(u * 7), hand[1] - 520 * (1 - u)];
      const k = smooth(clamp((u - 0.7) / 0.3));
      ginkgoLeaf(F, [lerp(fly[0], hand[0], k), lerp(fly[1], hand[1] - 0.05 * E2_M, k)], 0.11 * E2_M,
        lerp(Math.sin(u * 9) * 1.2, -0.4, k));
    }
    leaves(F, {kind: 'ginkgo', n: 30, from: [l, y - 13 * E2_M, r, y - 6 * E2_M], ground: y + 0.2 * E2_M, size: 0.12 * E2_M,
      fall: 5, seed: 7, beats: [...beatsIn(E2_T0 - 6, E2_T0 + 7, 2), CATCH0, CATCH0 + 0.12, CATCH0 + 0.25], burst: 4});
  });
  rider(F, glas, E2_M, {face: blendFace(FACES.smile, FACES.laugh, catchUp), turn: -0.2 * catchUp});
  dapple(F, 0.9, 260, 7);
  F.layer(1.8, () => {
    const [l, tp, r] = F.view(1.8, 100);
    atOne(F, () => leaves(F, {kind: 'ginkgo', n: 5, from: [l, tp - 400, r, tp], ground: groundY(F, 1.8) + 300,
      size: 0.14 * E2_M * 1.8, fall: 3, seed: 13, beats: [CATCH0], burst: 3}));
  });
  void s;
}

// ---- shot F, 162.79 - 168.61: departure motif 4, the avenue at golden hour from behind -------------
const F_M = 150;
export const GOLDEN_AVENUE: Light = {...LIGHTS.golden, sunX: 0.4, sunAlt: 120, front: 0.42, rimA: 1, glowR: 1400,
  glowA: 1, key: hex('#FFD088'), shade: hex('#8A6A7A')};
const F_GO = 163.08; // the bar: he sets off
const F_V = 1.45 * F_M; // his pace, road units/s
const F_Z0 = FOCAL / 2.3;
/** The low sun is ahead and a little to the left: shadows run toward the camera and to the right. */
const SH_X = 0.55;
const SH_LEN = 13 * F_M;
const SH_W = 1.6 * F_M;

/** The soft shadow of a tree's crown on the ground plane, from its foot (X, z) toward the camera. */
function treeShadow(F: Frame, X: number, z: number, a: number): void {
  const c = F.ctx;
  const z1 = Math.max(120, z - SH_LEN);
  const corners: Array<[number, number]> = [[X - SH_W / 2, z], [X + SH_W / 2, z],
    [X + SH_W / 2 + SH_X * (z - z1), z1], [X - SH_W / 2 + SH_X * (z - z1), z1]];
  F.screen(() => {
    for (const [k, al] of [[1.25, 0.4], [1, 0.6], [0.7, 1]] as const) {
      c.beginPath();
      corners.forEach(([cx, cz], i) => {
        const mid = X + SH_X * (z - cz);
        const [sx, sy] = F.lcam(FOCAL / cz).toScreen(gX(mid + (cx - mid) * k, FOCAL / cz), groundY(F, FOCAL / cz));
        if (i === 0) c.moveTo(sx, sy);
        else c.lineTo(sx, sy);
      });
      c.closePath();
      c.fillStyle = css(F.light.shade, a * al * 0.33);
      c.fill();
    }
  });
}

/** How deep in the tree shadows ground point (X, z) is, 0..1. */
function shadeAt(trees: Array<[number, number]>, X: number, z: number): number {
  let s = 0;
  for (const [tx, tz] of trees) {
    if (z > tz || z < tz - SH_LEN) continue;
    const mid = tx + SH_X * (tz - z);
    s = Math.max(s, clamp(1 - (Math.abs(X - mid) - SH_W * 0.3) / (SH_W * 0.35)));
  }
  return s;
}

export function departure(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = GOLDEN_AVENUE;
  world(F, {hor: 520, g: 1.2 * F_M, season: 'autumn', wind: 0.3, windDir: 1});
  F.cam = Cam.path(t, [[162.79, Cam.at(960, 540, 1)], [168.61, Cam.at(960, 530, 1.05)]]).shake(t, 1.2, 9, 0.5);
  sky(F);
  clouds(F, {p: 0.03, kind: 'stratus', n: 4, y0: 300, y1: 440, size: 1.3, seed: 51, alpha: 0.8});
  grove(F, 0.1, {p1: 0.16, kinds: ['ginkgo', 'broadleaf'], h: [900, 1300], density: 0.9, seed: 31, gold: 1});
  ground(F, 0.1, 1, {col: hex('#C8A850')});
  lawn(F, 1, hex('#C2A24E'), 0.6);
  path(F, [[960, 0.12], [960, 3.5]], 340, {col: hex('#CDBA90'), edge: hex('#D8A830')});
  fallen(F, {p0: 0.16, p1: 2.6, x0: 200, x1: 1720, n: 1500, kind: 'ginkgo', size: 0.12 * F_M});
  const ps = [0.17, 0.2, 0.235, 0.275, 0.32, 0.375, 0.44, 0.52, 0.62, 0.74, 0.9, 1.1, 1.38, 1.8];
  const pairs = ps.map((p, k) => ({p, k}));
  const Xof = (k: number, side: number): number => 960 + side * (560 + 40 * rnd(k, 3));
  const foot: Array<[number, number]> = [];
  for (const {p, k} of pairs) for (const side of [-1, 1]) foot.push([Xof(k, side), FOCAL / p]);
  for (const [X, z] of foot) treeShadow(F, X, z, 1);
  // him, walking away on the beat into the light
  const go = Math.max(0, t - F_GO);
  const z = F_Z0 + F_V * (go - 0.25 * (1 - Math.exp(-go / 0.25)));
  const myP = FOCAL / z;
  // young ginkgo about 5 m tall: the near crowns meet overhead at the top of the frame
  const draws: Array<{p: number; draw: () => void}> = pairs.map(({p, k}) => ({p, draw: () => F.layer(p, () => atOne(F, () => {
    for (const side of [-1, 1]) {
      const X = Xof(k, side);
      const h = (5.0 + 0.8 * rnd(k * 2 + side, 5)) * F_M * p;
      tree(F, gX(X, p), groundY(F, p), {kind: 'ginkgo', h, seed: (k * 2 + (side > 0 ? 1 : 0)) % 9, gold: 1});
    }
  }))}));
  draws.push({p: myP, draw: () => F.layer(myP, () => atOne(F, () => {
    const h = 1.76 * F_M * myP;
    const g = gaitAt(t, {t0: F_GO, x0: 0, h: 1.76 * F_M, heads: RIDER.heads, onBeat: true,
      keys: [[F_GO, 0], [F_GO + 0.5, F_V]], arms: 0.7});
    const P: Pose = go > 0 ? g.pose : idle(t, 2);
    // walking through the bands of light and shade
    const sh = shadeAt(foot, 985, z);
    const L = F.light;
    F.light = {...L, key: mix(L.key, L.shade, 0.55 * sh), rimA: L.rimA * (1 - 0.7 * sh)};
    person(F, RIDER, {x: gX(985, myP), y: groundY(F, myP), h, yaw: Math.PI - 0.12, t, pose: P, face: FACES.peaceful,
      sway: 0.3});
    F.light = L;
  }))});
  draws.sort((a, b) => a.p - b.p).forEach((d) => d.draw());
  godRays(F, {a: 0.35, n: 11, len: 1800, seed: 4});
  F.layer(0.6, () => leaves(F, {kind: 'ginkgo', n: 40, from: [0, 0, 1920, 400], ground: groundY(F, 0.6), size: 10,
    fall: 6, seed: 21, beats: beatsIn(156, 169, 2), burst: 5}));
  F.layer(1.3, () => atOne(F, () => leaves(F, {kind: 'ginkgo', n: 12, from: [-200, -600, 2200, 0],
    ground: groundY(F, 1.3), size: 26, fall: 5, seed: 22, beats: beatsIn(156, 169, 4), burst: 3})));
  motes(F, {x0: 300, y0: 200, x1: 1620, y1: 800, n: 36, col: hex('#FFE0A0')});
  void s;
}

