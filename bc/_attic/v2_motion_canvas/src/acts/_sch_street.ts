/**
 * Part 2 helpers (sch): the county-town street in one-point perspective, for the walk seen from
 * behind (74.19 - 77.77): the Teen (13) goes up the street toward the school gate across its end.
 *
 * Street metres: x across (0 the crown of the road, + right), y up, z up the street away from the
 * lens. The road is 8 m wide, the pavements 2.6 m, the shop houses stand on |x| = 6.6 + their
 * set-back; alleys and a cross street open on the right, the cross street on the left too; the
 * street ends at a cross road in front of the school wall, the gate and the teaching building.
 *
 * Light (TOWN): a low warm sun from the right, nearly square to the street. The right-hand row throws
 * long cool shadows across the street and up the left-hand fronts (their upper floors take the key);
 * bands of sun come through the alleys and the cross street; the right-hand fronts stand in the fill.
 * Haze by depth takes the far end paler and bluer.
 *
 * Fronts are the town kit's elevations (shopHouse), each drawn once into an image with its haze and
 * the shadow cast on it baked in (both fixed in the world), then laid on its plane in thin vertical
 * strips scaled by depth. Everything else at depth d is drawn in F.layer(pz(d)) under the identity
 * camera: screen pixels, with the kit's own haze for that depth.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {Pt, RGB, TAU, W, clamp, css, hex, lerp, mix, rnd, shade} from '../kit/core';
import type {Clock} from '../film/shots';
import {clouds, sky, smoke, world} from '../kit/world';
import {FACES, commuter, gaitAt, hero, idle, over, person, sitPose} from '../kit/people';
import type {Pose, Spec} from '../kit/people';
import {bedroll} from '../kit/people/props';
import {C, surf} from '../kit/sets/paint';
import {marks, wire} from '../kit/sets/build';
import {shopHouse, streetTree} from '../kit/sets/town';
import {flagpole, schoolGate, teachingBuilding} from '../kit/sets/school';
import {cel, scooter} from '../kit/sets/vehicles';
import {Persp, V3, lightW, norm} from '../kit/sets/persp';

// ---- light and lens ---------------------------------------------------------------------------------
/** A county-town morning: the sun low on the right (off the frame), warm; the haze pale blue. */
export const TOWN: Light = {...LIGHTS.morning, sunX: 0.97, sunAlt: 210, sunA: 0, glowA: 0.15, front: 0.5, rimA: 0.7,
  warm: 0.1, key: hex('#FFCC90'), fog: hex('#C6D8EA'), fogK: 1.35, fogMax: 0.86};
/** Toward the sun: from the right, 33 degrees up, nearly square to the street (a touch behind the
 *  lens): the low right-hand row shades the road but not the fronts across it, and the bands of sun
 *  through its gaps cross the road almost straight. */
const SUN: V3 = norm([0.83, 0.55, -0.1]);
/** What the right-hand row's shadow multiplies into a lit surface: cool, a painter's shadow (the kit's
 *  own shadowMul is mild in this bright fill). */
const SHADOW: RGB = mix(TOWN.shade, [1, 1, 1], 0.06);
/** The right-hand fronts, turned from the sun, a step down into the fill. */
const AWAY: RGB = mix(TOWN.shade, [1, 1, 1], 0.16);
/** Things in the right-hand row's shadow: the fill only, a little blue. */
const SHADE_L: Light = {...TOWN, key: mix(TOWN.shade, TOWN.key, 0.3), rimA: 0.05, front: 0.5};
/** The fronts: the left-hand ones face the sun, the right-hand ones stand in the fill. */
const LIT_L: Light = {...TOWN, front: 0.95};
const FILL_L: Light = {...TOWN, front: 0.08};

const T_ST = 74.19;
const T_END = 77.77;
const LENS = 1080; // px per metre at 1 m
const EYE_X = -1.4;
const EYE_Y = 0.95;
const VPX = 1080; // the vanishing point: the gate at the street's end
const VPY = 575;
/** The lens follows him up the street, a little slower than he walks. */
const camZ = (t: number): number => 0.8 * (t - T_ST);
/** The parallax whose haze is that of a depth d metres (the kit's ground puts parallax p at 20 / p m). */
const pz = (d: number): number => clamp(20 / Math.max(d, 1), 0.04, 1);

// ---- the street plan ----------------------------------------------------------------------------------
/** [z0, width, floors, set-back, seed], near to far. */
type House = readonly [number, number, number, number, number];
const ROAD = 4.0; // half width of the road (the kerb line)
const FRONT = 6.6; // the building line
const DEEP = 8; // how deep the houses run back from the building line
const CROSS: [number, number] = [33.7, 39.5]; // the cross street
const END = 54; // the cross road in front of the school
const WALL_Z = 60; // the school wall and the gate
const BLDG_Z = 74; // the teaching building
const LEFT: House[] = [
  [-6, 6.3, 3, 0, 11], [0.3, 4.7, 4, 0.6, 12], [5.0, 5.6, 4, 0, 13], [10.6, 3.8, 3, 0.35, 14], [14.4, 6.5, 5, 0, 15],
  [20.9, 4.7, 3, 0.9, 16], [25.6, 3.8, 4, 0.2, 17], [29.4, 4.3, 3, 0, 9],
  [39.5, 5.6, 4, 0, 18], [45.1, 4.6, 5, 0.4, 19], [49.7, 4.3, 3, 0, 20],
];
const RIGHT: House[] = [
  [-6, 5.6, 2, 0, 31], [-0.4, 4.4, 3, 0.4, 32], [6.2, 5.0, 2, 0, 33], [13.4, 6.6, 3, 0.5, 34],
  [20.0, 4.0, 2, 0, 35], [26.6, 7.1, 4, 0.3, 37],
  [39.5, 6.5, 2, 0, 38], [48.0, 6.0, 3, 0.3, 39],
];
/** The kit's shop-house height for its floors (shopHouse: ground floor 3.9 m, 3.0 m above, parapet). */
const houseH = (floors: number): number => 3.9 + (floors - 1) * 3.0 + 0.7;

// ---- sun and shadow -----------------------------------------------------------------------------------
/** The boxes that shade the street: the right-hand houses (x from their front to DEEP behind it). */
const BOXES: Array<[number, number, number, number, number]> = RIGHT.map(([z0, w, fl, set]) =>
  [FRONT + set, FRONT + set + DEEP, z0, z0 + w, houseH(fl)]);

/** True when the ray from p toward the sun hits a right-hand house. */
function shaded(p: V3): boolean {
  for (const [x0, x1, z0, z1, h] of BOXES) {
    let lo = 0;
    let hi = 1e9;
    const slab = (o: number, d: number, a: number, b: number): boolean => {
      if (Math.abs(d) < 1e-9) return o >= a && o <= b;
      let u0 = (a - o) / d;
      let u1 = (b - o) / d;
      if (u0 > u1) [u0, u1] = [u1, u0];
      lo = Math.max(lo, u0);
      hi = Math.min(hi, u1);
      return lo <= hi;
    };
    if (slab(p[0], SUN[0], x0, x1) && slab(p[1], SUN[1], 0, h) && slab(p[2], SUN[2], z0, z1)) return true;
  }
  return false;
}

/** 0 in the sun .. 1 in shadow at p, softened over half a metre along the street. */
const shadeAt = (p: V3): number =>
  [-0.3, -0.1, 0.1, 0.3].reduce((s, dz) => s + (shaded([p[0], p[1], p[2] + dz]) ? 1 : 0), 0) / 4;

/** The light of a figure standing at (x, z): the key where the sun reaches its chest. */
function lightAt(x: number, z: number): Light {
  const k = shadeAt([x, 1.1, z]);
  return k <= 0 ? TOWN : k >= 1 ? SHADE_L : mixLight(TOWN, SHADE_L, k);
}

/** Convex hull (monotone chain) of ground points [x, z]. */
function hull(P: Pt[]): Pt[] {
  const Q = [...P].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o: Pt, a: Pt, b: Pt) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo: Pt[] = [];
  for (const p of Q) {
    while (lo.length >= 2 && cross(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop();
    lo.push(p);
  }
  const up: Pt[] = [];
  for (let i = Q.length - 1; i >= 0; i--) {
    const p = Q[i];
    while (up.length >= 2 && cross(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop();
    up.push(p);
  }
  return lo.slice(0, -1).concat(up.slice(0, -1));
}

/** The shadow of each right-hand house on the ground: the hull of its foot and its top laid along the
 *  sun onto the ground. */
const GROUND_SHADOWS: Pt[][] = BOXES.map(([x0, x1, z0, z1, h]) => {
  const L = h / SUN[1];
  const top = (x: number, z: number): Pt => [x - SUN[0] * L, z - SUN[2] * L];
  return hull([[x0, z0], [x1, z0], [x0, z1], [x1, z1], top(x0, z0), top(x1, z0), top(x0, z1), top(x1, z1)]);
});

/** The right-hand row's shadow on the left-hand front plane x = xp: per house, its z range there and
 *  the height below which the plane is shaded. */
const shadowsOn = (xp: number): Array<[number, number, number]> => RIGHT.map(([z0, w, fl, set]) => {
  const t = (FRONT + set - xp) / SUN[0];
  return [z0 - SUN[2] * t, z0 + w - SUN[2] * t, houseH(fl) - SUN[1] * t];
});

// ---- the fronts ---------------------------------------------------------------------------------------
interface Img {cv: CanvasImageSource; res: number; ph: number}
const IMGS = new Map<string, Img>();
const PAD_X = 0.3; // margin left and right of the house in its image (metres)
const PAD_TOP = 1.9; // room above the roof line for tanks and rebar
const PAD_FOOT = 0.25;

function canvasOf(w: number, h: number): OffscreenCanvas | HTMLCanvasElement {
  return typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h)
    : Object.assign(document.createElement('canvas'), {width: w, height: h});
}

/** A house's elevation drawn once (a pure function of the house): the kit's shop house, the shadow the
 *  right-hand row throws on it (left-hand fronts) and its haze by depth along the street. */
function houseImg(side: -1 | 1, h: House): Img {
  const [z0, w, floors, set, seed] = h;
  const key = `${side}|${z0}|${seed}`;
  const hit = IMGS.get(key);
  if (hit) return hit;
  const H = houseH(floors);
  const near = Math.max(z0 - camZ(T_END), 6.5);
  const res = clamp(LENS / near, 18, 110);
  const pw = Math.ceil((w + 2 * PAD_X) * res);
  const ph = Math.ceil((H + PAD_TOP + PAD_FOOT) * res);
  const cv = canvasOf(pw, ph);
  const oc = cv.getContext('2d') as unknown as CanvasRenderingContext2D;
  oc.setTransform(res / 100, 0, 0, res / 100, 0, 0);
  const G = new Frame(oc, T_ST, 0);
  G.light = side < 0 ? LIT_L : FILL_L;
  G.cam = new Cam();
  world(G, {hor: 600, g: 300, season: 'summer'});
  G.layer(1, () => shopHouse(G, PAD_X * 100, (H + PAD_TOP) * 100, {m: 100, seed, floors, w, awning: false, goods: false}));
  oc.setTransform(1, 0, 0, 1, 0, 0);
  const u = (z: number): number => (PAD_X + (side < 0 ? z - z0 : z0 + w - z)) * res;
  {
    // the right-hand row's shadow, soft edged, multiplied into the front's own pixels only (the
    // right-hand fronts are turned from the sun: their light alone puts them in the fill)
    const tmp = canvasOf(pw, ph);
    const tc = tmp.getContext('2d') as unknown as CanvasRenderingContext2D;
    tc.drawImage(cv as CanvasImageSource, 0, 0);
    tc.globalCompositeOperation = 'multiply';
    tc.filter = `blur(${(0.15 * res).toFixed(1)}px)`;
    tc.fillStyle = css(side > 0 ? AWAY : SHADOW);
    if (side > 0) {
      tc.filter = 'none';
      tc.fillRect(0, 0, pw, ph);
    }
    for (const [za, zb, yTop] of side > 0 ? [] : shadowsOn(-(FRONT + set))) {
      if (yTop <= 0 || zb <= z0 - 1 || za >= z0 + w + 1) continue;
      const xa = u(za);
      const xb = u(zb);
      tc.fillRect(Math.min(xa, xb), ph - PAD_FOOT * res - yTop * res, Math.abs(xb - xa), (yTop + PAD_FOOT) * res + 20);
    }
    tc.filter = 'none';
    tc.globalCompositeOperation = 'destination-in';
    tc.drawImage(cv as CanvasImageSource, 0, 0);
    oc.clearRect(0, 0, pw, ph);
    oc.drawImage(tmp as CanvasImageSource, 0, 0);
  }
  // the haze of its depth (the lens's middle position up the street)
  const zm = camZ((T_ST + T_END) / 2);
  const g = oc.createLinearGradient(u(z0), 0, u(z0 + w), 0);
  g.addColorStop(0, css(TOWN.fog, G.fogw(pz(z0 - zm))));
  g.addColorStop(1, css(TOWN.fog, G.fogw(pz(z0 + w - zm))));
  oc.globalCompositeOperation = 'source-atop';
  oc.fillStyle = g;
  oc.fillRect(0, 0, pw, ph);
  oc.globalCompositeOperation = 'source-over';
  const img = {cv: cv as CanvasImageSource, res, ph};
  IMGS.set(key, img);
  return img;
}

/** Lay a house's front on its plane: vertical strips about 2.5 px wide, each scaled by its depth. */
function front(F: Frame, side: -1 | 1, h: House, ez: number): void {
  const [z0, w, , set] = h;
  const z1 = z0 + w;
  if (z1 < ez + 0.6) return;
  const img = houseImg(side, h);
  const c = F.ctx;
  const dx = side * (FRONT + set) - EYE_X;
  const foot = img.ph - PAD_FOOT * img.res;
  let z = Math.max(z0, ez + 0.6);
  while (z < z1 - 1e-6) {
    const d = z - ez;
    const zb = Math.min(z1, z + clamp((2.5 * d * d) / (LENS * Math.abs(dx)), 0.006, 2));
    const xa = VPX + (LENS * dx) / d;
    const xb = VPX + (LENS * dx) / (zb - ez);
    const lo = Math.min(xa, xb);
    const hi = Math.max(xa, xb);
    if (hi > -10 && lo < W + 10) {
      const s = LENS / (0.5 * (z + zb) - ez);
      const ua = side < 0 ? z - z0 : z1 - zb;
      const ub = side < 0 ? zb - z0 : z1 - z;
      const k = s / img.res;
      const yFoot = VPY + (EYE_Y - 0.15) * s;
      c.drawImage(img.cv, (PAD_X + ua) * img.res, 0, Math.max(0.5, (ub - ua) * img.res), img.ph,
        lo, yFoot - foot * k, hi - lo + 0.8, img.ph * k);
    }
    z = zb;
  }
}

/** Where a house stands out from the one nearer it, its end wall faces the lens: a plain painted wall
 *  (taking the key a little, the sun being a touch behind). */
function endWall(F: Frame, P: Persp, side: -1 | 1, z: number, xIn: number, xOut: number, h: number, seed: number): void {
  const c = F.ctx;
  const base = C(['#E6DCCB', '#DDE2DC', '#EADFD0', '#D9D2C4'][seed % 4]);
  F.layer(pz(z - P.eye[2]), () => {
    const col = surf(F, base, lightW([0, 0, -1], SUN) * 0.9);
    P.fill(c, [[side * xIn, 0.15, z], [side * xOut, 0.15, z], [side * xOut, h, z], [side * xIn, h, z]], css(col));
  });
}

// ---- the ground ---------------------------------------------------------------------------------------
const ASPHALT = C('#7A797C');
const PAVING = C('#C2B6A4');

/** The road, the pavements and kerbs, the cross street and the cross road at the end, lit. */
function ground(F: Frame, P: Persp, ez: number): void {
  const c = F.ctx;
  const zN = ez + 0.4;
  const lit = (base: RGB): string => css(surf(F, base, clamp(lightW([0, 1, 0], SUN) * 1.7)));
  const q = (pts: V3[], style: string) => P.fill(c, pts, style);
  F.screen(() => {
    q([[-60, 0, zN], [60, 0, zN], [60, 0, WALL_Z], [-60, 0, WALL_Z]], lit(PAVING));
    q([[-ROAD, 0, zN], [ROAD, 0, zN], [ROAD, 0, END], [-ROAD, 0, END]], lit(ASPHALT));
    q([[-40, 0, END], [40, 0, END], [40, 0, WALL_Z - 1.5], [-40, 0, WALL_Z - 1.5]], lit(ASPHALT));
    q([[-30, 0, CROSS[0]], [30, 0, CROSS[0]], [30, 0, CROSS[1]], [-30, 0, CROSS[1]]], lit(ASPHALT));
    // pavements (a step up) and kerbs, broken by the cross street
    for (const sd of [-1, 1]) {
      for (const [a, b] of [[zN, CROSS[0]], [CROSS[1], END]] as const) {
        q([[sd * ROAD, 0.15, a], [sd * (FRONT + 1.2), 0.15, a], [sd * (FRONT + 1.2), 0.15, b], [sd * ROAD, 0.15, b]],
          lit(PAVING));
        q([[sd * ROAD, 0, a], [sd * ROAD, 0.15, a], [sd * ROAD, 0.15, b], [sd * ROAD, 0, b]],
          css(surf(F, C('#D2CCC0'), lightW([-sd, 0, 0], SUN))));
        q([[sd * ROAD, 0.15, a], [sd * (ROAD + 0.2), 0.15, a], [sd * (ROAD + 0.2), 0.15, b], [sd * ROAD, 0.15, b]],
          lit(C('#D6D0C4')));
      }
    }
    // paving joints across the pavement, every 0.5 m near the lens
    c.strokeStyle = css(shade(surf(F, PAVING, 0.6), -0.12), 0.35);
    c.lineWidth = 1;
    c.beginPath();
    for (let z = Math.ceil(zN * 2) / 2; z < 30; z += 0.5) {
      for (const sd of [-1, 1]) {
        const a = P.pt([sd * (ROAD + 0.2), 0.15, z]);
        const b = P.pt([sd * FRONT, 0.15, z]);
        c.moveTo(a[0], a[1]);
        c.lineTo(b[0], b[1]);
      }
    }
    c.stroke();
    // the road's patches and its painted lines: a dashed crown line, the zebra at the end
    for (let i = 0; i < 22; i++) {
      const z = 2 + 50 * rnd(i, 401);
      const x = (rnd(i, 402) - 0.5) * 6;
      const r = 0.6 + 1.4 * rnd(i, 403);
      q([[x - r, 0, z - r * 0.4], [x + r, 0, z - r * 0.5], [x + r * 0.8, 0, z + r * 0.4], [x - r * 0.9, 0, z + r * 0.5]],
        css(shade(surf(F, ASPHALT, 0.7), rnd(i, 404) < 0.6 ? -0.05 : 0.04), 0.4));
    }
    const paint = css(surf(F, C('#F2F0E8'), 0.9), 0.85);
    for (let z = 1; z < END - 2; z += 6) {
      if (z + 3 > CROSS[0] && z < CROSS[1]) continue;
      q([[-0.07, 0.005, z], [0.07, 0.005, z], [0.07, 0.005, z + 3], [-0.07, 0.005, z + 3]], paint);
    }
    for (let x = -3.6; x < 3.7; x += 0.9) {
      q([[x, 0.005, END - 3.2], [x + 0.45, 0.005, END - 3.2], [x + 0.45, 0.005, END - 0.6], [x, 0.005, END - 0.6]], paint);
    }
  });
}

/** The cool shadow of the right-hand row over the ground: drawn at half size, softened, multiplied in. */
let mask: OffscreenCanvas | HTMLCanvasElement | null = null;
let soft: OffscreenCanvas | HTMLCanvasElement | null = null;
function groundShadow(F: Frame, P: Persp, extra: V3[][]): void {
  const dev = F.ctx.canvas;
  const mw = Math.ceil(dev.width / 2);
  const mh = Math.ceil(dev.height / 2);
  if (!mask || !soft || mask.width !== mw || mask.height !== mh) {
    mask = canvasOf(mw, mh);
    soft = canvasOf(mw, mh);
  }
  const mc = mask.getContext('2d') as unknown as CanvasRenderingContext2D;
  mc.setTransform(1, 0, 0, 1, 0, 0);
  mc.clearRect(0, 0, mw, mh);
  const b = F.base;
  mc.setTransform(b.a / 2, b.b / 2, b.c / 2, b.d / 2, b.e / 2, b.f / 2);
  mc.fillStyle = css(SHADOW);
  mc.beginPath();
  for (const S of GROUND_SHADOWS) P.quad(mc, S.map(([x, z]) => [x, 0.02, z] as V3));
  for (const S of extra) P.quad(mc, S);
  mc.fill('nonzero');
  const sc = soft.getContext('2d') as unknown as CanvasRenderingContext2D;
  sc.setTransform(1, 0, 0, 1, 0, 0);
  sc.clearRect(0, 0, mw, mh);
  sc.filter = 'blur(1.5px)';
  sc.drawImage(mask as CanvasImageSource, 0, 0);
  sc.filter = 'none';
  const c = F.ctx;
  c.save();
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.globalCompositeOperation = 'multiply';
  c.drawImage(soft as CanvasImageSource, 0, 0, dev.width, dev.height);
  c.restore();
}

/** The long shadow a thing of height h standing at (x, z) throws along the ground, away from the sun
 *  (a tapering strip from its foot, w wide there); y the ground under it. */
function longShadow(x: number, z: number, h: number, w: number, y = 0.15): V3[] {
  const L = h / SUN[1];
  const tx = x - SUN[0] * L;
  const tz = z - SUN[2] * L;
  const nx = -(tz - z);
  const nz = tx - x;
  const k = (0.5 * w) / Math.hypot(nx, nz);
  return [[x + nx * k, y + 0.01, z + nz * k], [tx + nx * k * 0.6, y + 0.01, tz + nz * k * 0.6],
    [tx - nx * k * 0.6, y + 0.01, tz - nz * k * 0.6], [x - nx * k, y + 0.01, z - nz * k]];
}

/** The ground's haze: a vertical wash, its strength by the depth each screen row of the road shows. */
function groundHaze(F: Frame): void {
  const c = F.ctx;
  F.screen(() => {
    const yAt = (d: number) => VPY + (LENS * EYE_Y) / d;
    const g = c.createLinearGradient(0, VPY, 0, yAt(6));
    for (const d of [80, 50, 30, 18, 10, 6]) g.addColorStop(clamp((yAt(d) - VPY) / (yAt(6) - VPY)), css(F.light.fog, F.fogw(pz(d))));
    c.fillStyle = g;
    c.fillRect(0, VPY - 2, W, yAt(6) - VPY + 2);
  });
}

// ---- the far end --------------------------------------------------------------------------------------
/** The teaching building over the town, the school wall across the cross road with the gate open in
 *  it, the campus trees behind the wall; all in the haze of their depth. */
function farEnd(F: Frame, P: Persp, ez: number): void {
  const at = (x: number, z: number): {p: Pt; s: number} => ({p: P.pt([x, 0, z]), s: P.s([x, 0, z])});
  const b = at(3 - 47.6 / 2, BLDG_Z);
  F.layer(pz(BLDG_Z - ez), () => {
    teachingBuilding(F, b.p[0], b.p[1], {m: b.s, bays: 12, seed: 2});
  });
  for (const [i, x] of [-17, -9.5, 12, 19.5].entries()) {
    const tr = at(x, WALL_Z + 3 + 2 * rnd(i, 7));
    F.layer(pz(WALL_Z + 3 - ez), () => streetTree(F, tr.p[0], tr.p[1], {m: tr.s, h: 7 + 2 * rnd(i, 8), seed: 60 + i}));
  }
  // the flag over the school, red at the street's vanishing point
  const fl = at(2.2, WALL_Z + 6);
  F.layer(pz(WALL_Z + 6 - ez), () => flagpole(F, fl.p[0], fl.p[1], {m: fl.s, h: 13, wind: 0.6}));
  const c = F.ctx;
  const wz = WALL_Z;
  F.layer(pz(wz - ez), () => {
    // the wall: cream with a red-brown coping, a little sun on its face
    const col = surf(F, C('#E9E1D2'), lightW([0, 0, -1], SUN) * 1.1);
    P.fill(c, [[-60, 0, wz], [60, 0, wz], [60, 2.3, wz], [-60, 2.3, wz]], css(col));
    P.fill(c, [[-60, 2.3, wz], [60, 2.3, wz], [60, 2.55, wz], [-60, 2.55, wz]], css(surf(F, C('#A8553E'), 0.6)));
    const g = at(1.0, wz);
    // the gate drawn a third over its size: the picture's goal; a gateway beam over it, red with
    // gold marks, in the sun
    schoolGate(F, g.p[0], g.p[1], {m: g.s * 1.35, open: 0.9, w: 6});
    const k = 1.35;
    const sun = lightW([0, 0, -1], SUN) + 0.35;
    for (const sx of [-1, 1]) {
      P.fill(c, [[1 + sx * 4.1 * k - 0.35, 0, wz - 0.1], [1 + sx * 4.1 * k + 0.35, 0, wz - 0.1],
        [1 + sx * 4.1 * k + 0.35, 5.6, wz - 0.1], [1 + sx * 4.1 * k - 0.35, 5.6, wz - 0.1]], css(surf(F, C('#EDE6D8'), sun)));
    }
    P.fill(c, [[1 - 4.6 * k, 4.75, wz - 0.12], [1 + 4.6 * k, 4.75, wz - 0.12], [1 + 4.6 * k, 5.75, wz - 0.12],
      [1 - 4.6 * k, 5.75, wz - 0.12]], css(surf(F, C('#B8322A'), sun)));
    const A = P.pt([1 - 2.6 * k, 5.55, wz - 0.13]);
    const B = P.pt([1 + 2.6 * k, 4.95, wz - 0.13]);
    marks(c, A[0], A[1], B[0] - A[0], B[1] - A[1], css(surf(F, C('#F6D27A'), sun)), 77, 6);
  });
}

// ---- things on the fronts -----------------------------------------------------------------------------
const AWN: Array<[string, string]> = [['#C8352B', '#F2EEE6'], ['#2F6AAE', '#F2EEE6'], ['#2E8A5C', '#EFE9D8'],
  ['#E39A30', '#F5EEDC']];
/** A striped awning sloping out from a front over the shop door (z0 - z1), seen in perspective. */
function awning(F: Frame, P: Persp, side: -1 | 1, xf: number, z0: number, z1: number, cols: [string, string]): void {
  const c = F.ctx;
  const xo = side * (xf - 1.15);
  const xi = side * xf;
  const n = Math.max(4, Math.round((z1 - z0) / 0.45));
  const wTop = lightW(norm([-side * 0.4, 1, 0]), SUN);
  F.layer(pz((z0 + z1) / 2 - P.eye[2]), () => {
    for (let i = 0; i < n; i++) {
      const a = lerp(z0, z1, i / n);
      const b = lerp(z0, z1, (i + 1) / n);
      P.fill(c, [[xi, 3.15, a], [xo, 2.65, a], [xo, 2.65, b], [xi, 3.15, b]], css(surf(F, C(cols[i % 2]), wTop)));
    }
    // the valance along its outer edge and its darker hem
    const wv = lightW([-side, 0, 0], SUN);
    P.fill(c, [[xo, 2.65, z0], [xo, 2.38, z0], [xo, 2.38, z1], [xo, 2.65, z1]], css(surf(F, C(cols[0]), wv)));
    P.fill(c, [[xo, 2.42, z0], [xo, 2.36, z0], [xo, 2.36, z1], [xo, 2.42, z1]], css(shade(surf(F, C(cols[0]), wv), -0.15)));
  });
}

/** A sign blade standing out from a front at z, facing down the street: a coloured board with marks
 *  (a light box glows a little even by day). */
function blade(F: Frame, P: Persp, side: -1 | 1, xf: number, z: number, y0: number, y1: number, col: string,
  seed: number, box = false): void {
  const c = F.ctx;
  F.layer(pz(z - P.eye[2]), () => {
    const xi = side * (xf - 0.12);
    const xo = side * (xf - 0.85);
    const w = lightW([0, 0, -1], SUN);
    const base = box ? mix(surf(F, C(col), w), C(col), 0.35) : surf(F, C(col), w);
    P.fill(c, [[side * xf, y1 - 0.12, z], [xo, y1 - 0.12, z], [xo, y1 - 0.06, z], [side * xf, y1 - 0.06, z]],
      css(surf(F, C('#5E646A'), 0.4)));
    P.fill(c, [[xi, y0, z], [xo, y0, z], [xo, y1 - 0.15, z], [xi, y1 - 0.15, z]], css(base));
    P.fill(c, [[xo, y0, z], [xo, y0, z + 0.12], [xo, y1 - 0.15, z + 0.12], [xo, y1 - 0.15, z]],
      css(surf(F, C(col), lightW([-side, 0, 0], SUN))));
    const A = P.pt([xi, y1 - 0.25, z]);
    const B = P.pt([xo, y0 + 0.1, z]);
    const cc = C(col);
    const ink = surf(F, cc[0] + cc[1] + cc[2] > 2.3 ? C('#C8352B') : C('#FFF4DA'), w);
    marks(c, Math.min(A[0], B[0]) + Math.abs(B[0] - A[0]) * 0.22, A[1], Math.abs(B[0] - A[0]) * 0.56, B[1] - A[1],
      css(ink), seed, Math.max(2, Math.round((y1 - y0) / 0.55)));
  });
}

/** Laundry on a bamboo pole stuck out of a window at height y: shirts and a towel facing the lens. */
function laundry(F: Frame, P: Persp, side: -1 | 1, xf: number, z: number, y: number, seed: number): void {
  const c = F.ctx;
  F.layer(pz(z - P.eye[2]), () => {
    const a = P.pt([side * xf, y, z]);
    const b = P.pt([side * (xf - 1.5), y + 0.12, z]);
    c.strokeStyle = css(surf(F, C('#B89A5E'), 0.6));
    c.lineWidth = Math.max(1, P.s([side * xf, y, z]) * 0.035);
    c.beginPath();
    c.moveTo(a[0], a[1]);
    c.lineTo(b[0], b[1]);
    c.stroke();
    const cols = ['#D8402E', '#F4F1EA', '#3E6FB0', '#E9B83A', '#7FB0A0'];
    for (let i = 0; i < 3; i++) {
      const u = 0.2 + i * 0.28 + 0.05 * rnd(i, seed);
      const x = side * (xf - 1.5 * u);
      const s = P.s([x, y, z]);
      const p = P.pt([x, y + 0.12 * u, z]);
      const w = (0.32 + 0.12 * rnd(i, seed + 1)) * s;
      const h = (0.45 + 0.3 * rnd(i, seed + 2)) * s;
      const col = surf(F, C(cols[Math.floor(rnd(i, seed + 3) * cols.length)]), lightW([0, 0, -1], SUN) + 0.15);
      c.fillStyle = css(col);
      c.beginPath();
      c.moveTo(p[0] - w / 2, p[1]);
      c.lineTo(p[0] + w / 2, p[1]);
      c.lineTo(p[0] + w * 0.45, p[1] + h);
      c.quadraticCurveTo(p[0], p[1] + h * 1.06, p[0] - w * 0.45, p[1] + h);
      c.closePath();
      c.fill();
      c.fillStyle = css(shade(col, -0.12), 0.8);
      c.fillRect(p[0] - w / 2, p[1], w, Math.max(1, h * 0.08));
    }
  });
}

/** The red banner across the street at z (abstract marks), slung between the fronts. */
function banner(F: Frame, P: Persp, z: number, xl: number, xr: number): void {
  const c = F.ctx;
  F.layer(pz(z - P.eye[2]), () => {
    const y0 = 5.05;
    const y1 = 5.85;
    const sag = 0.22;
    const pt = (x: number, y: number): Pt => P.pt([x, y - sag * (1 - Math.pow((2 * (x - xl)) / (xr - xl) - 1, 2)), z]);
    const n = 16;
    const col = surf(F, C('#C8352B'), lightW([0, 0, -1], SUN) + 0.2);
    c.beginPath();
    for (let i = 0; i <= n; i++) {
      const p = pt(lerp(xl, xr, i / n), y1);
      if (i === 0) c.moveTo(p[0], p[1]);
      else c.lineTo(p[0], p[1]);
    }
    for (let i = n; i >= 0; i--) {
      const p = pt(lerp(xl, xr, i / n), y0);
      c.lineTo(p[0], p[1]);
    }
    c.closePath();
    c.fillStyle = css(col);
    c.fill();
    const ink = css(surf(F, C('#F7E7B0'), 0.8));
    for (let i = 0; i < 9; i++) {
      const u = 0.12 + (i / 8) * 0.76;
      const x = lerp(xl, xr, u);
      const p = pt(x, y1 - 0.2);
      const q = pt(x + (xr - xl) * 0.05, y0 + 0.2);
      marks(c, p[0], p[1], q[0] - p[0], q[1] - p[1], ink, 300 + i, 1);
    }
  });
}

/** Phone and power cables across the street. */
function cables(F: Frame, P: Persp): void {
  const c = F.ctx;
  for (const [i, z] of [9, 19, 27.5, 44].entries()) {
    F.layer(pz(z - P.eye[2]), () => {
      for (let k = 0; k < 2; k++) {
        const a = P.pt([-FRONT, 6.2 + 0.5 * k + 0.3 * rnd(i, 81), z]);
        const b = P.pt([FRONT, 6.6 + 0.4 * k + 0.4 * rnd(i, 82), z + 1.2 * rnd(i * 2 + k, 83)]);
        const s = P.s([0, 6, z]);
        wire(F, c, a, b, 0.45 * s, {w: Math.max(0.9, 0.022 * s), alpha: 0.75});
      }
    });
  }
}

// ---- street life --------------------------------------------------------------------------------------
/** The breakfast cart on the left pavement: a white box on castors, a gas ring under four bamboo
 *  steamers, steam rising into the band of sun. */
function steamerCart(F: Frame, P: Persp, x: number, z: number): void {
  const c = F.ctx;
  F.light = lightAt(x, z);
  F.layer(pz(z - P.eye[2]), () => {
    const box = (a: V3, b: V3, base: RGB) => P.box(c, a, b, (n) => css(surf(F, base, lightW(n, SUN))));
    box([x - 0.32, 0.25, z - 0.55], [x + 0.32, 0.95, z + 0.55], C('#E8E6E0'));
    box([x - 0.34, 0.95, z - 0.58], [x + 0.34, 0.99, z + 0.58], C('#B9BEC2'));
    for (const dz of [-0.45, 0.45]) {
      const p = P.pt([x + 0.25, 0.08, z + dz]);
      c.fillStyle = css(surf(F, C('#3A3A40'), 0.3));
      c.beginPath();
      c.arc(p[0], p[1], 0.08 * P.s([x, 0, z]), 0, TAU);
      c.fill();
    }
    // the steamers: four tiers and a domed lid, lit on the sun's side
    const s = P.s([x, 1, z]);
    const top = P.pt([x, 1.0, z - 0.1]);
    const bam = C('#C8A46A');
    for (let i = 0; i < 4; i++) {
      const y = top[1] - (i + 1) * 0.13 * s;
      const g = c.createLinearGradient(top[0] - 0.27 * s, 0, top[0] + 0.27 * s, 0);
      g.addColorStop(0, css(surf(F, shade(bam, i % 2 ? -0.05 : 0), 0.25)));
      g.addColorStop(1, css(surf(F, shade(bam, i % 2 ? -0.05 : 0), 1)));
      c.fillStyle = g;
      c.beginPath();
      c.roundRect(top[0] - 0.27 * s, y, 0.54 * s, 0.125 * s, 0.03 * s);
      c.fill();
    }
    c.fillStyle = css(surf(F, bam, 0.8));
    c.beginPath();
    c.ellipse(top[0], top[1] - 0.52 * s, 0.26 * s, 0.1 * s, 0, Math.PI, TAU);
    c.fill();
    smoke(F, top[0], top[1] - 0.58 * s, {h: 2.2 * s, w: 0.09 * s, alpha: 0.6, col: mix(C('#FFFFFF'), F.light.key, 0.25), seed: 5});
  });
  F.light = TOWN;
}

/** A cargo tricycle parked along the kerb, seen from behind: the blue steel box, the two back wheels,
 *  the saddle and bars beyond (line art, like every vehicle). */
function tricycle(F: Frame, P: Persp, x: number, z: number): void {
  const c = F.ctx;
  F.light = lightAt(x, z);
  F.layer(pz(z - P.eye[2]), () => {
    const s = P.s([x, 0, z]);
    const p = P.pt([x, 0.15, z]);
    const lw = Math.max(1, 0.03 * s);
    const box = cel(F, C('#3E6E9E'));
    for (const dx of [-0.42, 0.42]) {
      c.fillStyle = css(cel(F, C('#2E2C31')).fill);
      c.beginPath();
      c.ellipse(p[0] + dx * s, p[1] - 0.3 * s, 0.06 * s, 0.3 * s, 0, 0, TAU);
      c.fill();
    }
    const seat = P.pt([x, 1.0, z + 1.1]);
    const bar = P.pt([x, 1.1, z + 1.7]);
    c.strokeStyle = css(cel(F, C('#4A4E56')).ink);
    c.lineWidth = lw;
    c.beginPath();
    c.moveTo(seat[0], seat[1]);
    c.lineTo(seat[0], p[1] - 0.45 * s);
    c.moveTo(bar[0] - 0.22 * s, bar[1]);
    c.lineTo(bar[0] + 0.22 * s, bar[1]);
    c.stroke();
    c.fillStyle = css(cel(F, C('#2A282C')).fill);
    c.beginPath();
    c.ellipse(seat[0], seat[1], 0.1 * s, 0.045 * s, 0, 0, TAU);
    c.fill();
    c.beginPath();
    c.rect(p[0] - 0.55 * s, p[1] - 0.95 * s, 1.1 * s, 0.5 * s);
    c.fillStyle = css(box.fill);
    c.fill();
    c.strokeStyle = css(box.ink);
    c.lineWidth = lw;
    c.stroke();
    c.fillStyle = css(box.dark);
    c.fillRect(p[0] - 0.55 * s, p[1] - 0.58 * s, 1.1 * s, 0.13 * s);
    c.fillStyle = css(surf(F, C('#C8352B'), 0.6));
    c.fillRect(p[0] - 0.5 * s, p[1] - 0.55 * s, 0.1 * s, 0.07 * s);
    c.fillRect(p[0] + 0.4 * s, p[1] - 0.55 * s, 0.1 * s, 0.07 * s);
  });
  F.light = TOWN;
}

/** A parked scooter on a pavement, its side to the lens (parked nose in toward the shops). */
function parked(F: Frame, P: Persp, x: number, z: number, dir: 1 | -1, seed: number): void {
  F.light = lightAt(x, z);
  F.layer(pz(z - P.eye[2]), () => {
    const p = P.pt([x, 0.15, z]);
    scooter(F, p[0], p[1], {m: P.s([x, 0, z]) * 0.92, dir, seed});
  });
  F.light = TOWN;
}

/** Townspeople: the kit's grown-ups in county-town clothes. */
const townsman = (i: number, seed: number, top: string, o: Partial<Spec> = {}): Spec => {
  const s = commuter(i, seed);
  return {...s, ...o, outfit: {...s.outfit, top: 'shirt', topCol: hex(top), sleeve: 'rolled', back: null, neck: null}};
};
const VENDOR = townsman(12, 3, '#F2F0EA');
const SHOPPER = townsman(7, 5, '#C85A6A');
const WALKER = townsman(21, 2, '#7FA07A');
const ELDER: Spec = (() => {
  const s = townsman(33, 9, '#4E5A70', {heads: 5.4, build: 1.05});
  return {...s, head: {...s.head, hair: hex('#D8D4CC')}};
})();
const RIDERS: Spec[] = [townsman(41, 4, '#3F5F8E'), townsman(44, 6, '#B8423A')];

/** A figure standing at street point (x, z), scaled and lit for where it stands. */
function standing(F: Frame, P: Persp, spec: Spec, x: number, z: number, o: {yaw: number; pose: Pose; look?: Pt}): void {
  const d = z - P.eye[2];
  if (d < 1) return;
  F.light = lightAt(x, z);
  F.layer(pz(d), () => {
    const p = P.pt([x, 0.15, z]);
    person(F, spec, {x: p[0], y: p[1], h: (spec.h / 210) * P.s([x, 0, z]), yaw: o.yaw, pose: o.pose, t: F.t,
      face: FACES.neutral, look: o.look});
  });
  F.light = TOWN;
}

/** A scooter crossing the street through the cross street, its rider seated, crossing x = 0 at tc. */
function crossing(F: Frame, P: Persp, z: number, tc: number, dir: 1 | -1, spec: Spec, seed: number): void {
  const t = F.t;
  const x = dir * 5.5 * (t - tc);
  if (Math.abs(x) > 16) return;
  const d = z - P.eye[2];
  const c = F.ctx;
  // seen only where the cross street opens between the near corner houses
  const xl = P.pt([-FRONT, 0, CROSS[0]])[0];
  const xr = P.pt([FRONT, 0, CROSS[0]])[0];
  F.light = lightAt(x, z);
  c.save();
  F.screen(() => {
    c.beginPath();
    c.rect(xl, 0, xr - xl, 2000);
  });
  c.clip();
  F.layer(pz(d), () => {
    const s = P.s([x, 0, z]);
    const p = P.pt([x, 0, z]);
    const bump = 0.012 * s * Math.sin((t - tc) * 14 + seed);
    const m = s * 0.95;
    const sc = (lx: number, ly: number): Pt => [p[0] + dir * lx * m, p[1] - ly * m + bump];
    scooter(F, p[0], p[1] + bump, {m, dir, seed});
    // the rider sits upright on the saddle, feet on the floorboard, hands on the bars
    const seat = sc(-0.36, 0.84);
    const bar = sc(0.5, 1.13);
    person(F, spec, {x: seat[0], y: seat[1], h: (spec.h / 210) * s, yaw: (dir * Math.PI) / 2, t, face: FACES.neutral,
      pose: over(sitPose(t, seed), {lean: 0.1, lH: 1.25, rH: 1.2, lK: 1.15, rK: 1.25}), sway: 0.5,
      reach: {l: bar, r: bar, w: 1}});
  });
  c.restore();
  F.light = TOWN;
}

// ---- the shot -----------------------------------------------------------------------------------------
const TEEN13 = hero(13);

/** Things fixed to each side's fronts: awnings, blades, laundry (z for the painter's order). */
type Thing = {z: number; draw: (F: Frame, P: Persp, side: -1 | 1) => void};
const LEFT_THINGS: Thing[] = [
  {z: 4.7, draw: (F, P, sd) => awning(F, P, sd, FRONT + 0.6, 0.7, 4.7, AWN[0])},
  {z: 14.0, draw: (F, P, sd) => awning(F, P, sd, FRONT + 0.35, 11.0, 14.0, AWN[2])},
  {z: 25.2, draw: (F, P, sd) => awning(F, P, sd, FRONT + 0.9, 21.3, 25.2, AWN[3])},
  {z: 7.4, draw: (F, P, sd) => blade(F, P, sd, FRONT, 7.4, 3.6, 6.5, '#C8352B', 41)},
  {z: 16.0, draw: (F, P, sd) => blade(F, P, sd, FRONT, 16.0, 4.0, 6.2, '#F4F1EA', 42, true)},
  {z: 31.0, draw: (F, P, sd) => blade(F, P, sd, FRONT, 31.0, 3.8, 6.0, '#2E8A5C', 43)},
  {z: 46.0, draw: (F, P, sd) => blade(F, P, sd, FRONT + 0.4, 46.0, 4.0, 7.0, '#E7B43A', 44)},
  {z: 17.6, draw: (F, P, sd) => laundry(F, P, sd, FRONT, 17.6, 8.4, 51)},
  {z: 41.5, draw: (F, P, sd) => laundry(F, P, sd, FRONT, 41.5, 7.6, 52)},
];
const RIGHT_THINGS: Thing[] = [
  {z: 3.6, draw: (F, P, sd) => awning(F, P, sd, FRONT + 0.4, 0.2, 3.6, AWN[1])},
  {z: 22.0, draw: (F, P, sd) => awning(F, P, sd, FRONT, 18.0, 22.0, AWN[0])},
  {z: 14.2, draw: (F, P, sd) => blade(F, P, sd, FRONT + 0.5, 14.2, 3.8, 6.6, '#E7B43A', 45, true)},
  {z: 23.8, draw: (F, P, sd) => blade(F, P, sd, FRONT + 0.7, 23.8, 3.4, 5.6, '#2F6AAE', 46)},
  {z: 29.5, draw: (F, P, sd) => blade(F, P, sd, FRONT, 29.5, 4.4, 6.8, '#C8352B', 47, true)},
  {z: 48.0, draw: (F, P, sd) => blade(F, P, sd, FRONT + 0.3, 48.0, 3.8, 6.0, '#7A3E8E', 48)},
  {z: 30.6, draw: (F, P, sd) => laundry(F, P, sd, FRONT, 30.6, 6.2, 53)},
];

/** From behind and low: the Teen walks up the street toward the school gate, the lens following. */
export function street(F: Frame, s: Clock): void {
  const t = F.t;
  const tt = t - T_ST;
  const ez = camZ(t);
  F.light = TOWN;
  world(F, {hor: VPY, g: 300, season: 'summer', wind: 0.35});
  F.cam = new Cam();
  const P = new Persp({x: VPX, y: VPY, f: LENS, eye: [EYE_X, EYE_Y, ez]});
  sky(F, {p: 0.03});
  clouds(F, {p: 0.04, kind: 'cumulus', n: 3, y0: 150, y1: 330, size: 0.75, tower: 0.2, seed: 27});
  farEnd(F, P, ez);
  ground(F, P, ez);
  const zw = 27.5 - 1.05 * tt;
  const zt = ez + 3.0 + 0.2 * tt;
  const casters: Array<[number, number, number, number, number]> = [
    [TEEN_X, zt, 1.55, 0.42, 0], [5.3, zw, 1.62, 0.42, 0.15], [5.95, 11.9, 1.7, 0.45, 0.15], [4.35, 10.9, 1.6, 0.42, 0.15],
    [5.15, 11.3, 1.5, 0.7, 0.15], [-5.7, 38.2, 1.6, 0.45, 0.15], [5.5, 19.5, 6.5, 1.2, 0.15], [-5.4, 44.5, 6.0, 1.2, 0.15],
  ];
  groundShadow(F, P, casters.filter(([x, z, h]) => !shaded([x, h * 0.6, z])).map(([x, z, h, w, y]) => longShadow(x, z, h, w, y)));
  groundHaze(F);
  // each side far to near: its fronts, the end walls that face the lens, the things on the fronts
  type Item = {z: number; draw: () => void};
  for (const side of [-1, 1] as const) {
    const row = side < 0 ? LEFT : RIGHT;
    const items: Item[] = [];
    row.forEach((h, i) => {
      items.push({z: h[0] + h[1], draw: () => F.screen(() => front(F, side, h, ez))});
      const prev = row[i - 1];
      const joined = prev && Math.abs(prev[0] + prev[1] - h[0]) < 0.01;
      // an end wall faces the lens where a house stands out from its nearer neighbour, or opens a gap
      const xBack = joined ? (h[3] < prev[3] ? FRONT + prev[3] : null) : FRONT + DEEP;
      if (xBack !== null) items.push({z: h[0] + 0.001, draw: () => endWall(F, P, side, h[0], FRONT + h[3], xBack, houseH(h[2]), h[4])});
    });
    for (const th of side < 0 ? LEFT_THINGS : RIGHT_THINGS) items.push({z: th.z, draw: () => th.draw(F, P, side)});
    items.sort((a, b) => b.z - a.z);
    for (const it of items) it.draw();
  }
  banner(F, P, 17.2, -FRONT, FRONT + 0.5);
  cables(F, P);
  // people and things in the street, far to near; the scooters cross on the beats 75.31 and 76.97
  const gw = gaitAt(t, {t0: T_ST - 1, x0: 0, h: 380, heads: WALKER.heads, speed: (380 / 1.62) * 1.05, onBeat: true});
  const things: Item[] = [
    {z: 36.2, draw: () => crossing(F, P, 36.2, 75.305, -1, RIDERS[0], 3)},
    {z: 37.4, draw: () => crossing(F, P, 37.4, 76.97, 1, RIDERS[1], 6)},
    {z: 38.2, draw: () => standing(F, P, ELDER, -5.7, 38.2, {yaw: 0.7, pose: over(idle(t, 9, 0.6), {lS: -0.25, rS: -0.25,
      lE: 0.9, rE: 0.9, lean: 0.06}), look: [0.4, 0.1]})},
    {z: 11.3, draw: () => steamerCart(F, P, 5.15, 11.3)},
    {z: 11.9, draw: () => standing(F, P, VENDOR, 5.95, 11.9, {yaw: -0.9, pose: over(idle(t, 4, 0.7), {lS: 0.6, lE: 1.2,
      rS: 0.5, rE: 1.1})})},
    {z: 10.9, draw: () => standing(F, P, SHOPPER, 4.35, 10.9, {yaw: 1.4, pose: idle(t, 6, 0.6)})},
    {z: 7.6, draw: () => tricycle(F, P, 5.2, 7.6)},
    {z: 22.6, draw: () => parked(F, P, -5.1, 22.6, -1, 21)},
    {z: 23.4, draw: () => parked(F, P, -5.3, 23.4, -1, 24)},
    {z: 5.6, draw: () => parked(F, P, 5.0, 5.6, 1, 27)},
    {z: zw, draw: () => standing(F, P, WALKER, 5.3, zw, {yaw: 0.12, pose: gw.pose})},
    {z: 19.5, draw: () => {
      F.light = lightAt(5.5, 19.5);
      F.layer(pz(19.5 - ez), () => {
        const p = P.pt([5.5, 0.15, 19.5]);
        streetTree(F, p[0], p[1], {m: P.s([5.5, 0, 19.5]), h: 7.2, seed: 71});
      });
      F.light = TOWN;
    }},
    {z: 44.5, draw: () => F.layer(pz(44.5 - ez), () => {
      const p = P.pt([-5.4, 0.15, 44.5]);
      streetTree(F, p[0], p[1], {m: P.s([-5.4, 0, 44.5]), h: 7, seed: 72});
    })},
  ];
  things.sort((a, b) => b.z - a.z);
  for (const it of things) it.draw();
  teen(F, P, tt);
  F.post.vignette = 0.32;
  void s;
}

/** The Teen from behind, big at the left third: bedroll under his arm, backpack, walking on the beat. */
const TEEN_X = -2.55;
function teen(F: Frame, P: Persp, tt: number): void {
  const z = P.eye[2] + 3.0 + 0.2 * tt;
  const x = TEEN_X;
  const s = P.s([x, 0, z]);
  const h = (TEEN13.h / 210) * s;
  const g = gaitAt(T_ST + tt, {t0: T_ST - 0.3, x0: 0, h: 400, heads: TEEN13.heads, speed: (400 / 1.575) * 1.0, onBeat: true,
    arms: 0.7});
  // a look up at the building over the town, then on; both thumbs in his backpack straps
  const up = Math.sin(Math.PI * clamp((tt - 0.9) / 1.9));
  const pose = over(g.pose, {tilt: -0.2 * up, turn: 0.12 * up, lS: 0.3, lE: 1.9, lA: 0.2, rS: 0.3, rE: 1.9, rA: 0.2});
  F.light = lightAt(x, z);
  F.layer(1, () => {
    const p = P.pt([x, 0, z]);
    // his bedroll strapped across the foot of his backpack, riding with his walk
    person(F, TEEN13, {x: p[0], y: p[1], h, yaw: Math.PI - 0.1, pose, face: FACES.neutral, t: F.t, sway: g.sway,
      between: (a) => bedroll(F, [a.back[0], a.back[1] + a.R * 1.0], a.R * 0.82, 0.04 * Math.sin(g.phase * Math.PI * 2))});
  });
  F.light = TOWN;
}
