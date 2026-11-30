/**
 * Part 2 helpers (sch): the bicycle race along the river road, and the look back.
 *
 *   bikes     100.36 - 103.08  from behind and low, toward the low sun (river-road metres, one-point
 *                              perspective): the two ride away from the lens with the river on their left;
 *                              on the bar 100.86 the Teen rides out of the school building's shadow into the
 *                              orange light, the Pal a moment after; the shadow's edge sweeps back under the
 *                              lens and the building slides out of the frame until the sun comes out from
 *                              behind its end (about 102.3) over the glitter path; their long shadows reach
 *                              back toward the lens; the Pal pulls ahead and looks back laughing; the Teen
 *                              rises off the saddle as it cuts
 *   overtake  103.08 - 106.32  side on, tracking with the race (the kit's parallax layers): standing on the
 *                              pedals the Teen draws level with the Pal on the far lane (about 104.1) and
 *                              pulls clear; the lens closes in as he stands and keeps a little ahead of him
 *                              as he passes; the near verge streams past out of focus, the long shadows
 *                              trail on the road
 *   lookBack  106.32 - 107.53  he brakes and looks back over his shoulder into the lens; focus lines
 *
 * One sun for both views, as the riders have it: low (5.5 degrees) ahead and to their left, over the
 * river; their shadows fall back and to their right, toward the lens from behind and toward the near
 * verge side on. The cranks turn half a turn a beat, a full turn standing; their angle is the integral
 * of that cadence, so a change of pace never jumps the pedals.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {CX, H, Pt, RGB, TAU, W, blob, clamp, css, hex, keys, lerp, mix, poly, ramp, rnd, rsym, seg, shade, smooth,
  smoother, vn} from '../kit/core';
import type {Clock} from '../film/shots';
import {BEAT0, BEAT_S} from '../kit/timeline';
import {FOCAL, canvasFor, clouds, gXat, gpt, grass, groundY, gscale, gsy, hills, ntone, range, reeds, shareEnv, sky,
  skyAt, sunFlare, tree, water, wind, world} from '../kit/world';
import {FACES, Face, Pose, blendFace, bodyOf, hero, pal, person, ride, solve} from '../kit/people';
import type {Body, Limb, Spec} from '../kit/people';
import {focusLines} from '../kit/fx';
import {C, faceW, glowAt, surf} from '../kit/sets/paint';
import {townStreet} from '../kit/sets/town';
import {bicycle} from '../kit/sets/vehicles';
import {bicycleBack, bikeSide} from '../kit/sets/bicycle_back';
import {Persp, V3} from '../kit/sets/persp';

type Ctx = CanvasRenderingContext2D;

const TEEN16 = hero(16);
const PAL16 = pal(16);
const BIKE_M = 158; // bicycles a little smaller than real, to fit the figures' short legs
/** People are drawn 210 world units a metre at parallax 1 (cast.ts HEIGHT_AT). */
const U_M = 210;
const BK = BIKE_M / U_M; // a bicycle's metre, in metres
const FRAME_T = C('#2F5E8E');
const FRAME_P = C('#B8423A');
const CONCRETE = C('#BDB8AE');

/** In a building's shadow: the fill only. */
const inShade = (L: Light): Light => ({...L, key: mix(L.shade, L.key, 0.25), rimA: 0.05, front: 0.4});
/** The river road at sunset, side on: the sun ahead of the riders, over the river. */
const RIVER: Light = {...LIGHTS.golden, sunX: 0.8, sunAlt: 95, front: 0.3, rimA: 0.95, warm: 0.3,
  horizon: hex('#FFB070'), key: hex('#FFC98E')};

const T0 = 100.36;
const T_CUT = 103.0828; // the bar line: from behind to side on

/** The sun as the riders have it: low, ahead and to their left. */
const AZ = (27 * Math.PI) / 180;
const ALT = (5.5 * Math.PI) / 180;
/** A point u metres up throws its shadow u * back metres back along the road and u * side to the right. */
interface Sun {back: number; side: number}
const sunAt = (az: number, alt: number): Sun => ({back: Math.cos(az) / Math.tan(alt), side: Math.sin(az) / Math.tan(alt)});
const SUN1 = sunAt(AZ, ALT);
/** Side on the shadows are laid closer along the road (14 degrees off it, the sun at 7) than the sun
 *  from behind gives, so that more of each figure's shadow stays on the narrow band of road. */
const SUN2 = sunAt((14 * Math.PI) / 180, (7 * Math.PI) / 180);

/** The integral of ramp(t, a, b) from long before a up to t. */
function rampInt(t: number, a: number, b: number): number {
  if (t <= a) return 0;
  if (t >= b) return (b - a) / 2 + (t - b);
  const u = (t - a) / (b - a);
  return (b - a) * (u * u * u - (u * u * u * u) / 2);
}

/** The Teen on the pedals, 0 seated .. 1 standing: up as the bar 103.08 comes, down once he is clear. */
const standT = (t: number): number => ramp(t, 102.85, 103.35) - ramp(t, 105.3, 105.8);
/** The Pal half rises as he is caught. */
const standP = (t: number): number => 0.35 * (ramp(t, 103.6, 104.2) - ramp(t, 105.2, 105.8));
/** Crank angles: half a turn a beat plus the standing sprint's extra; the Teen stops pedalling as he
 *  brakes in the look back. */
const crankT = (t: number): number => (Math.PI / BEAT_S) *
  (t - BEAT0 + rampInt(t, 102.85, 103.35) - rampInt(t, 105.3, 105.8) - rampInt(t, 106.32, 106.75));
const crankP = (t: number): number => (Math.PI / BEAT_S) *
  (t - BEAT0 + 0.35 * (rampInt(t, 103.6, 104.2) - rampInt(t, 105.2, 105.8))) + 1.1;

// ---- the long shadows ----------------------------------------------------------------------------------
/** A ground point beside a rider (metres): f ahead of the bicycle's centre, l to the rider's right. */
type G2 = readonly [number, number];
interface Cast {polys: G2[][]; rings: Array<[G2[], G2[]]>}

/** A rider on the bicycle at people scale, side on, the bicycle's centre on the ground at the origin:
 *  ride()'s pose (leant into the sprint when standing) and where it puts the hip. */
function rig(spec: Spec, crank: number, stand: number): {B: Body; pose: Pose; x: number; y: number} {
  const B = bodyOf(spec.heads, spec.h, spec.build ?? 1, spec.headScale ?? 1);
  const r = ride(B, bikeSide(0, 0, BIKE_M, crank), 1, stand);
  return {B, pose: {...r.pose, lean: r.pose.lean + 0.08 * stand}, x: r.x, y: r.y};
}

/** The long shadow of a rider and bicycle: sticks through the side-on skeleton and the frame, each laid
 *  along the sun onto the ground (rider-local metres), and the two wheels as rings. */
function castOf(spec: Spec, crank: number, stand: number, sun: Sun): Cast {
  const R = rig(spec, crank, stand);
  const sk = solve(R.B, R.pose, R.x, R.y, Math.PI / 2);
  const cast = (p: V3): G2 => [p[0] - p[1] * sun.back, p[2] + p[1] * sun.side];
  const polys: G2[][] = [];
  const stick = (a: V3, b: V3, w: number): void => {
    const A = cast(a);
    const Q = cast(b);
    const df = Q[0] - A[0];
    const dl = Q[1] - A[1];
    const len = Math.hypot(df, dl);
    if (len < 1e-4) return;
    const nf = (-dl / len) * w * 0.5;
    const nl = (df / len) * w * 0.5;
    polys.push([[A[0] + nf, A[1] + nl], [Q[0] + nf, Q[1] + nl], [Q[0] - nf, Q[1] - nl], [A[0] - nf, A[1] - nl]]);
  };
  const m3 = (j: {x: number; y: number; d: number}): V3 => [j.x / U_M, -j.y / U_M, j.d / U_M];
  const limb = (l: Limb, w: number[]): void => {
    const js = [l.a, l.b, l.c, l.e];
    for (let i = 0; i < w.length; i++) stick(m3(js[i]), m3(js[i + 1]), w[i]);
  };
  limb(sk.ll, [0.13, 0.1, 0.08]);
  limb(sk.rl, [0.13, 0.1, 0.08]);
  limb(sk.la, [0.085, 0.07]);
  limb(sk.ra, [0.085, 0.07]);
  const back = spec.outfit.back ? 0.42 : 0.36;
  stick(m3(sk.hip), m3(sk.chest), back);
  stick(m3(sk.chest), m3(sk.neck), back * 0.8);
  const hd = m3(sk.head);
  const hr = R.B.R / U_M;
  stick([hd[0], hd[1] - hr, hd[2]], [hd[0], hd[1] + hr, hd[2]], 1.9 * hr);
  const b = (lx: number, ly: number, l = 0): V3 => [lx * BK, ly * BK, l];
  const tubes: Array<[V3, V3]> = [[b(-0.53, 0.34), b(-0.02, 0.3)], [b(-0.02, 0.3), b(-0.24, 0.86)],
    [b(-0.24, 0.86), b(-0.53, 0.34)], [b(-0.24, 0.86), b(0.41, 0.74)], [b(-0.02, 0.3), b(0.41, 0.74)],
    [b(0.41, 0.74), b(0.3, 1.06)], [b(0.53, 0.34), b(0.4, 0.8)], [b(-0.38, 0.94), b(-0.18, 0.94)]];
  for (const [p, q] of tubes) stick(p, q, 0.035);
  stick(b(0.3, 1.06, -0.33), b(0.3, 1.06, 0.33), 0.03);
  const rings: Array<[G2[], G2[]]> = [];
  for (const hx of [-0.53, 0.53]) {
    const ring = (r: number): G2[] => Array.from({length: 24}, (_, i) => {
      const a = (i / 24) * TAU;
      return cast(b(hx + r * Math.cos(a), 0.34 + r * Math.sin(a)));
    });
    rings.push([ring(0.335), ring(0.29)]);
  }
  return {polys, rings};
}

/** Shadows on the ground: painted into a half-size mask, softened, multiplied into the picture in one
 *  cool colour (where shadows overlap they do not darken twice). */
function groundShadows(F: Frame, col: RGB, paint: (mc: Ctx) => void): void {
  const dev = F.ctx.canvas;
  const mw = Math.ceil(dev.width / 2);
  const mh = Math.ceil(dev.height / 2);
  const mask = canvasFor('bikes-mask', mw, mh);
  const soft = canvasFor('bikes-soft', mw, mh);
  const mc = mask.getContext('2d') as unknown as Ctx;
  mc.setTransform(1, 0, 0, 1, 0, 0);
  mc.clearRect(0, 0, mw, mh);
  const b = F.base;
  mc.setTransform(b.a / 2, b.b / 2, b.c / 2, b.d / 2, b.e / 2, b.f / 2);
  mc.fillStyle = css(col);
  mc.globalAlpha = 1;
  paint(mc);
  mc.globalAlpha = 1;
  const sc = soft.getContext('2d') as unknown as Ctx;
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

/** The colour a shadow multiplies into the lit ground: the sky's fill, cool. */
const shadowCol = (L: Light): RGB => mix(L.shade, [1, 1, 1], 0.32);

// ---- 1. from behind, toward the sun ---------------------------------------------------------------------
// River-road metres: x across (+ right of the crown), y up, z along the road toward the sun, from where the
// lens is at 100.36. The river is on the left beyond a narrow verge; fields and a row of poplars on the right.
const LENS = 1150; // px a metre at 1 m: a wide lens, low behind them
const VPX = 1010; // the road's vanishing point
const VPY = 520;
const EYE_X = 0.3;
const EYE_Y = 1.0;
const MPS = 4.2; // the race's pace from behind
const ROAD = 3.0; // half its width
const X_T = 0.9; // the Teen's lane
const X_P = -0.75; // the Pal's, on the river side
const B_X = -4.6; // the school building's flank along the left of the road
const B_H = 17.6;
const T_IN = 100.861; // the bar: the Teen rides out of the building's shadow

const zCam = (t: number): number => MPS * (t - T0);
/** The Teen in front of the lens: the lens gains on him a little while the Pal pulls away. */
const dTeen = (t: number): number => 4.9 - 0.5 * ramp(t, 100.9, 102.7);
/** The Pal ahead of him: he pulls away laughing, then the Teen comes back at him. */
const gapPal = (t: number): number => 1.4 + 1.4 * ramp(t, 100.7, 102.25) - 0.75 * ramp(t, 102.25, 103.3);
const zTeen = (t: number): number => zCam(t) + dTeen(t);
const zPal = (t: number): number => zTeen(t) + gapPal(t);

const COT = 1 / Math.tan(AZ);
/** Where the sun's ray from ground point (x, z) meets the building's flank; it is in the building's
 *  shadow while that is short of the building's far end ZB, placed so the Teen comes out on T_IN. */
const hitZ = (x: number, z: number): number => z + (x - B_X) * COT;
const ZB = hitZ(X_T, zTeen(T_IN));
/** 0 in the sun .. 1 in the building's shadow (a soft edge, so nobody pops into the light). */
const shadeAt = (x: number, z: number): number => smooth(clamp(0.5 + (ZB - hitZ(x, z)) / 1.6));
/** The river's near bank: behind the building, then in close to the road past its end. */
const bankX = (z: number): number => lerp(-17, -5.4, smooth((z - ZB + 1) / 10));

const SUN_X = VPX - LENS * Math.tan(AZ);
const SUN_Y = VPY - (LENS * Math.tan(ALT)) / Math.cos(AZ);
const BACK: Light = {...RIVER, sunX: SUN_X / W, sunAlt: VPY - SUN_Y, front: 0.12, rimA: 1, glowR: 1500};
const BACK_SHADE: Light = inShade(BACK);
/** The parallax whose haze is that of a depth of d metres. */
const pz = (d: number): number => clamp(20 / Math.max(d, 1), 0.03, 1);

/** The lens: low behind them, keeping pace, a whisper of road under it. */
function lensAt(t: number): Persp {
  const bob = 0.004 * Math.sin(t * 8.3) + 0.003 * Math.sin(t * 5.1 + 1.3);
  return new Persp({x: VPX, y: VPY, f: LENS, eye: [EYE_X + 0.05 * Math.sin(t * 0.9), EYE_Y + bob, zCam(t)]});
}

/** The far bank's county town: flat-roofed blocks, a few taller, in irregular runs. */
interface Block {x: number; z0: number; z1: number; d: number; h: number; tone: number; tank: boolean}
const FAR_BANK = -88;
const BLOCKS: Block[] = (() => {
  const out: Block[] = [];
  let z = 96;
  for (let i = 0; z < 1700; i++) {
    const w = (7 + 13 * rnd(i, 801)) * (1 + z / 900);
    const h = 5 + 10 * Math.pow(rnd(i, 802), 1.6) + (rnd(i, 803) > 0.86 ? 8 + 9 * rnd(i, 804) : 0);
    out.push({x: FAR_BANK - 4 - 8 * rnd(i, 805), z0: z, z1: z + w, d: 9 + 6 * rnd(i, 806), h, tone: rnd(i, 807),
      tank: rnd(i, 810) < 0.4});
    z += w + (rnd(i, 808) < 0.3 ? 3 + 12 * rnd(i, 809) : 0.5);
  }
  return out;
})();
/** Willows along the far bank's water. */
const FAR_TREES: Array<{z: number; h: number; r: number}> = (() => {
  const out: Array<{z: number; h: number; r: number}> = [];
  let z = 100;
  for (let i = 0; z < 1500; i++) {
    out.push({z, h: 7 + 5 * rnd(i, 821), r: 3 + 3 * rnd(i, 822)});
    z += (6 + 10 * rnd(i, 823)) * (1 + z / 500) + (rnd(i, 824) < 0.25 ? 25 * rnd(i, 825) : 0);
  }
  return out;
})();
/** The poplars along the right of the road: irregular spacing, gaps. */
const POPLARS: Array<{x: number; z: number; h: number; seed: number}> = (() => {
  const out: Array<{x: number; z: number; h: number; seed: number}> = [];
  let z = 9;
  for (let i = 0; z < 700; i++) {
    if (rnd(i, 951) > 0.12) out.push({x: 5.4 + 0.9 * rnd(i, 952), z, h: 15 + 6 * rnd(i, 953), seed: 60 + (i % 5)});
    z += 6.5 + 5 * rnd(i, 954) + (rnd(i, 955) < 0.15 ? 9 : 0);
  }
  return out;
})();

/** The ground: the fields and the right verge, the left verge to the river's bank, the concrete road with
 *  its patches, its slabs' joints and the crown joint. */
function ground(F: Frame, P: Persp): void {
  const c = F.ctx;
  const ez = P.eye[2];
  const zN = ez + 0.3;
  const zF = ez + 4000;
  const wt = 0.55; // the low sun grazes the ground
  F.screen(() => {
    const q = (pts: V3[], style: string | CanvasGradient): void => P.fill(c, pts, style);
    q([[ROAD, 0, zN], [900, 0, zN], [900, 0, zF], [ROAD, 0, zF]], css(surf(F, C('#A2A65C'), wt * 0.8)));
    q([[ROAD, 0, zN], [7.4, 0, zN], [7.4, 0, zF], [ROAD, 0, zF]], css(surf(F, C('#8AA858'), wt)));
    const left: V3[] = [[-ROAD, 0, zN], [-ROAD, 0, zF]];
    for (let z = zF; z > zN; z = z > ez + 60 ? z / 1.1 : z - 1.5) left.push([bankX(z), 0, z]);
    left.push([bankX(zN), 0, zN]);
    q(left, css(surf(F, C('#86A456'), wt)));
    const near = surf(F, CONCRETE, wt);
    q([[-ROAD, 0, zN], [ROAD, 0, zN], [ROAD, 0, zF], [-ROAD, 0, zF]],
      P.grad(c, [0, 0, ez + 3], [0, 0, ez + 140], [[0, css(near)], [1, css(mix(near, F.light.horizon, 0.3))]]));
    // patches
    const k0 = Math.floor(zN / 3);
    for (let k = k0; k < k0 + 40; k++) {
      if (rnd(k, 431) > 0.4) continue;
      const z = k * 3 + 3 * rnd(k, 432);
      const x = rsym(k, 433) * 2.4;
      const r = 0.3 + 0.8 * rnd(k, 434);
      q([[x - r, 0.003, z - r * 0.5], [x + r * 0.8, 0.003, z - r * 0.6], [x + r, 0.003, z + r * 0.4],
        [x - r * 0.7, 0.003, z + r * 0.5]], css(shade(near, rnd(k, 435) < 0.6 ? -0.06 : 0.04), 0.3));
    }
    // the slabs' joints across the road (every five metres or so) and the crown joint along it
    const jc = css(shade(near, -0.16), 0.6);
    const j0 = Math.floor(zN / 5);
    for (let j = j0; j < j0 + 24; j++) {
      const z = j * 5 + 0.6 * rsym(j, 411);
      if (z < zN) continue;
      const tilt = 0.08 * rsym(j, 412);
      q([[-ROAD, 0.004, z - tilt], [ROAD, 0.004, z + tilt], [ROAD, 0.004, z + tilt + 0.03],
        [-ROAD, 0.004, z - tilt + 0.03]], jc);
    }
    q([[-0.012, 0.004, zN], [0.012, 0.004, zN], [0.012, 0.004, ez + 300], [-0.012, 0.004, ez + 300]],
      css(shade(near, -0.14), 0.4));
    // the road's edges: a lighter lip of concrete
    for (const sd of [-1, 1]) {
      q([[sd * ROAD, 0.005, zN], [sd * (ROAD - 0.06), 0.005, zN], [sd * (ROAD - 0.06), 0.005, ez + 500],
        [sd * ROAD, 0.005, ez + 500]], css(mix(near, F.light.key, 0.25), 0.6));
    }
  });
}

/** The haze over the ground: a wash by the depth each screen row of it shows. */
function groundHaze(F: Frame): void {
  const c = F.ctx;
  F.screen(() => {
    const yAt = (d: number): number => VPY + (LENS * EYE_Y) / d;
    const g = c.createLinearGradient(0, VPY, 0, yAt(4));
    for (const d of [1500, 500, 200, 100, 50, 25, 12, 4]) {
      g.addColorStop(clamp((yAt(d) - VPY) / (yAt(4) - VPY)), css(F.light.fog, F.fogw(pz(d))));
    }
    c.fillStyle = g;
    c.fillRect(0, VPY - 1, W, yAt(4) - VPY + 1);
  });
}

/** The river from its near bank to beyond the far one: the kit's water with the sun's glitter path. */
function river(F: Frame, P: Persp): void {
  const ez = P.eye[2];
  const pts: V3[] = [];
  for (let z = ez + 1; z < 4000; z = z < ez + 60 ? z + 1.5 : z * 1.1) pts.push([bankX(z), 0, z]);
  pts.push([-600, 0, 4000], [-600, 0, ez + 1]);
  water(F, {y: VPY, shape: (c) => {
    P.quad(c, pts);
  }, glint: 'sun', ripple: 0.55, clarity: 0.22, seed: 5});
}

/** The far bank: a low strip of land, the town's blocks against the sun (rimmed along their roofs),
 *  willows along the water; all deep in the haze. */
function farBank(F: Frame, P: Persp): void {
  const c = F.ctx;
  const L = F.light;
  const ez = P.eye[2];
  F.screen(() => {
    P.fill(c, [[FAR_BANK, 0, 92], [-600, 0, 92], [-600, 0, 5000], [FAR_BANK, 0, 5000]],
      css(surf(F, C('#6E7858'), 0, 0.06)));
    const rimC = mix(L.rim, L.sun, 0.35);
    for (let i = BLOCKS.length - 1; i >= 0; i--) {
      const b = BLOCKS[i];
      const p = pz(Math.hypot(b.x, b.z0 - ez));
      const base = mix(C('#D8CDBC'), C('#B7C2C4'), b.tone);
      const col = surf(F, base, 0.03, p);
      const x1 = b.x - b.d;
      c.beginPath();
      if (!P.quad(c, [[x1, 0, b.z0], [b.x, 0, b.z0], [b.x, 0, b.z1], [b.x, b.h, b.z1], [b.x, b.h, b.z0],
        [x1, b.h, b.z0]])) continue;
      c.fillStyle = css(col);
      c.fill();
      P.fill(c, [[b.x, 0, b.z0], [b.x, 0, b.z1], [b.x, b.h, b.z1], [b.x, b.h, b.z0]], css(mix(col, L.horizon, 0.07)));
      if (b.tank) {
        const tx = x1 + b.d * (0.25 + 0.4 * b.tone);
        P.fill(c, [[tx, b.h, b.z0 + 1], [tx + 2.2, b.h, b.z0 + 1], [tx + 2.2, b.h + 1.7, b.z0 + 1],
          [tx, b.h + 1.7, b.z0 + 1]], css(shade(col, -0.03)));
      }
      const a = P.pt([x1, b.h, b.z0]);
      const m = P.pt([b.x, b.h, b.z0]);
      const e = P.pt([b.x, b.h, b.z1]);
      c.beginPath();
      c.moveTo(a[0], a[1]);
      c.lineTo(m[0], m[1]);
      c.lineTo(e[0], e[1]);
      c.strokeStyle = css(rimC, 0.12 + 0.4 * (1 - F.fogw(p)));
      c.lineWidth = 1.1;
      c.stroke();
    }
    for (let i = FAR_TREES.length - 1; i >= 0; i--) {
      const tr = FAR_TREES[i];
      const at = P.pt([FAR_BANK - 1.5, tr.h * 0.5, tr.z]);
      const s = P.s([FAR_BANK - 1.5, 0, tr.z]);
      c.beginPath();
      c.ellipse(at[0], at[1], tr.r * s, tr.h * 0.5 * s, 0, 0, TAU);
      c.fillStyle = css(surf(F, C('#5C7448'), 0.02, pz(Math.hypot(FAR_BANK, tr.z - ez))));
      c.fill();
    }
  });
}

/** The school building's flank along the left of the road, in its own shade against the sun: cream tiles
 *  gone lilac, five floors of classroom windows holding the bright sky ahead (brighter toward the far
 *  end), the slabs' edges, shrubs at its foot; the sun rims its far edge. */
function school(F: Frame, P: Persp): void {
  const c = F.ctx;
  const L = F.light;
  const ez = P.eye[2];
  if (ZB < ez + 0.5) return;
  const z0 = ez - 6;
  const face = (y0: number, y1: number, za: number, zb: number, x = B_X): V3[] =>
    [[x, y0, za], [x, y0, zb], [x, y1, zb], [x, y1, za]];
  F.screen(() => {
    const wall = surf(F, C('#E6DCCA'), 0.02);
    P.fill(c, face(0, B_H, z0, ZB), P.grad(c, [B_X, 2, ez + 1], [B_X, 2, ZB],
      [[0, css(shade(wall, -0.06))], [1, css(mix(wall, L.horizon, 0.1))]]));
    const dark = mix(shade(wall, -0.3), L.zenith, 0.2);
    for (let j = 0; j < 5; j++) {
      const y0 = j * 3.4 + (j === 0 ? 0.9 : 1.0);
      const sky0 = mix(skyAt(F, 140 + 80 * j), L.glow, 0.25);
      for (let i = 0; i < 16; i++) {
        const zb = ZB - 0.8 - i * 3.6;
        const za = zb - 2.6;
        if (zb < z0) break;
        const k = clamp((zb - ez) / (ZB - ez));
        const glass = mix(dark, sky0, 0.3 + 0.5 * k * k * (0.8 + 0.2 * rnd(i * 5 + j, 451)));
        P.fill(c, face(y0, y0 + 1.75, za, zb), css(glass));
        // the frame's middle bar
        P.fill(c, face(y0, y0 + 1.75, za + 1.27, za + 1.33), css(shade(wall, -0.04)));
      }
      // the slab's edge
      P.fill(c, face(j * 3.4 - 0.1, j * 3.4 + 0.2, z0, ZB), css(mix(wall, L.horizon, 0.05)));
    }
    P.fill(c, face(0, 0.5, z0, ZB), css(shade(wall, -0.16)));
    // the sun's rim along its far edge, brightest at the sun's height
    const top = P.pt([B_X, B_H, ZB]);
    const bot = P.pt([B_X, 0, ZB]);
    const g = c.createLinearGradient(0, top[1], 0, bot[1]);
    const u = clamp((SUN_Y - top[1]) / Math.max(1, bot[1] - top[1]));
    g.addColorStop(0, css(L.rim, 0.25));
    g.addColorStop(u, css(mix(L.rim, L.sun, 0.5), 0.9));
    g.addColorStop(1, css(L.rim, 0.35));
    P.fill(c, face(0, B_H, ZB - 0.12, ZB), g);
    // low shrubs along its foot, in its shadow, far to near
    const bush = surf(F, C('#55734A'), 0.02);
    for (let k = Math.floor((ZB - 1.5) / 1.3); k * 1.3 > z0; k--) {
      if (rnd(k, 461) < 0.35) continue;
      const z = k * 1.3 + 0.6 * rnd(k, 462);
      const r = 0.35 + 0.35 * rnd(k, 463);
      const s = P.s([B_X + 0.45, 0, z]);
      if (z < ez + 0.8) continue;
      const at = P.pt([B_X + 0.45, r * 0.75, z]);
      poly(c, blob(at[0], at[1], r * s * 1.2, r * 0.8 * s, k, 0.2, 22));
      c.fillStyle = css(shade(bush, 0.06 * rnd(k, 464) - 0.03));
      c.fill();
    }
  });
}

// ---- tufts on the ground -------------------------------------------------------------------------------
/** A tuft of the verges: grass (0), a reed (1, with a plume), grass with a flower (2). */
interface Tuft {x: number; z: number; h: number; id: number; kind: 0 | 1 | 2}

/** The verges' tufts from z0 to z1 (a pure function of the road: the same tuft on every frame). */
function verge(z0: number, z1: number): Tuft[] {
  const out: Tuft[] = [];
  // a fringe along both edges of the road, thick and thin in clumps
  for (let k = Math.floor(z0 / 0.3); k * 0.3 < z1; k++) {
    const z = (k + rnd(k, 941)) * 0.3;
    if (z < z0 || z > z1) continue;
    if (rnd(k, 942) < 0.25 + 0.7 * vn(k * 0.09, 3)) {
      out.push({x: ROAD + 0.03 + 0.4 * rnd(k, 943), z, h: 0.15 + 0.3 * rnd(k, 944), id: k * 7, kind: 0});
    }
    if (rnd(k, 945) < 0.2 + 0.7 * vn(k * 0.09, 4)) {
      out.push({x: -ROAD - 0.03 - 0.4 * rnd(k, 946), z, h: 0.14 + 0.28 * rnd(k, 947), id: k * 7 + 1, kind: 0});
    }
  }
  // tufts and flowers over the verges; past the building's end the lawn and the reeds at the water
  const cell = 0.6;
  for (let k = Math.floor(z0 / cell); k * cell < z1; k++) {
    const z = (k + rnd(k, 901)) * cell;
    if (z < z0 || z > z1) continue;
    const id = k * 11;
    for (let n = 0; n < 2; n++) {
      if (rnd(k * 2 + n, 905) > 0.75) continue;
      out.push({x: ROAD + 0.5 + 3.9 * rnd(k * 2 + n, 906), z: z + 0.3 * rnd(k * 2 + n, 907),
        h: 0.18 + 0.4 * rnd(k * 2 + n, 908), id: id + 1 + n, kind: rnd(k * 2 + n, 909) < 0.2 ? 2 : 0});
    }
    if (z > ZB - 1) {
      const bx = bankX(z);
      if (rnd(k, 913) < 0.6) {
        out.push({x: lerp(-ROAD - 0.6, bx, rnd(k, 914)), z, h: 0.2 + 0.3 * rnd(k, 915), id: id + 3,
          kind: rnd(k, 916) < 0.2 ? 2 : 0});
      }
      if (rnd(k, 917) < 0.75) out.push({x: bx + 0.15 + 0.5 * rnd(k, 918), z, h: 1.0 + 0.8 * rnd(k, 919), id: id + 4, kind: 1});
    }
  }
  return out;
}

const GREEN = C('#7FA552');

/** One blade from (x, y): height h, base half width w, leaning by lean (radians), added to a path. */
function blade(P2: Path2D, x: number, y: number, h: number, w: number, lean: number): void {
  const tx = x + Math.sin(lean) * h;
  const ty = y - Math.cos(lean) * h;
  const cx = x + Math.sin(lean * 0.45) * h * 0.5;
  const cy = y - h * 0.62;
  P2.moveTo(x - w, y);
  P2.quadraticCurveTo(cx - w * 0.4, cy, tx, ty);
  P2.quadraticCurveTo(cx + w * 0.4, cy, x + w, y);
  P2.closePath();
}

/** Tufts in perspective, between depths dNear and dFar, in the haze of that band: backlit, so their
 *  shade side faces the lens and the blades on the sun's side catch it at the tips; tufts in the
 *  building's shadow take its light. */
function tufts(F: Frame, P: Persp, list: Tuft[], dNear: number, dFar: number): void {
  const c = F.ctx;
  const ez = P.eye[2];
  const t = F.t;
  const p = pz((dNear + dFar) / 2);
  const sets = [BACK, BACK_SHADE].map((L) => {
    const keep = F.light;
    F.light = L;
    const tn = {back: ntone(F, shade(GREEN, -0.1, 1.05), p, 0.15), mid: ntone(F, GREEN, p, 0.4),
      front: ntone(F, shade(GREEN, 0.05, 1.05), p, 0.65), plume: ntone(F, C('#D9CBA6'), p, 0.5),
      flower: ntone(F, C('#F2EEE0'), p, 0.6), rim: mix(L.rim, L.sun, 0.3), rimA: L.rimA};
    F.light = keep;
    return {tn, paths: [new Path2D(), new Path2D(), new Path2D()], tips: new Path2D(), plumes: new Path2D(),
      flowers: new Path2D()};
  });
  let any = false;
  for (const u of list) {
    const d = u.z - ez;
    if (d < dNear || d >= dFar) continue;
    const b = P.pt([u.x, 0, u.z]);
    if (b[0] < -200 || b[0] > W + 200) continue;
    const s = P.s([u.x, 0, u.z]);
    const S = sets[shadeAt(u.x, u.z) > 0.5 ? 1 : 0];
    any = true;
    const reed = u.kind === 1;
    const n = reed ? 3 + (u.id % 3) : 4 + Math.floor(rnd(u.id, 1) * 4);
    const wv = 0.25 * wind(F, b[0]);
    for (let k = 0; k < n; k++) {
      const v = n === 1 ? 0 : k / (n - 1) - 0.5;
      const bh = u.h * s * (0.55 + 0.5 * rnd(u.id + k, 2));
      const lean = v * (reed ? 0.3 : 0.9) + rsym(u.id + k, 3) * 0.15 + wv +
        0.04 * Math.sin(t * (1.6 + rnd(u.id, 4)) + u.id);
      const w = Math.max(0.6, s * (reed ? 0.005 : 0.008));
      const bx = b[0] + v * u.h * s * 0.16;
      blade(S.paths[k % 3], bx, b[1], bh, w, lean);
      if (lean < -0.05 && k % 2 === 0) {
        const tx = bx + Math.sin(lean) * bh;
        const ty = b[1] - Math.cos(lean) * bh;
        blade(S.tips, lerp(bx, tx, 0.72), lerp(b[1], ty, 0.72), bh * 0.28, w * 0.45, lean);
      }
      if (reed && k === 0) {
        const tx = bx + Math.sin(lean) * bh;
        const ty = b[1] - Math.cos(lean) * bh;
        S.plumes.moveTo(tx + 0.03 * s, ty);
        S.plumes.ellipse(tx, ty, 0.035 * s, 0.13 * s, lean, 0, TAU);
      }
    }
    if (u.kind === 2) {
      const fx = b[0] + rsym(u.id, 6) * u.h * s * 0.2;
      const fy = b[1] - u.h * s * (0.8 + 0.2 * rnd(u.id, 7));
      S.flowers.moveTo(fx + 0.02 * s, fy);
      S.flowers.arc(fx, fy, Math.max(0.8, 0.02 * s), 0, TAU);
    }
  }
  if (!any) return;
  F.layer(p, () => {
    for (const S of sets) {
      c.fillStyle = css(S.tn.back);
      c.fill(S.paths[0]);
      c.fillStyle = css(mix(S.tn.mid, S.tn.back, 0.2));
      c.fill(S.paths[1]);
      c.fillStyle = css(S.tn.front);
      c.fill(S.paths[2]);
      c.fillStyle = css(S.tn.plume);
      c.fill(S.plumes);
      c.fillStyle = css(S.tn.flower);
      c.fill(S.flowers);
      if (S.tn.rimA > 0.2) {
        c.fillStyle = css(S.tn.rim, 0.6 * S.tn.rimA);
        c.fill(S.tips);
        c.strokeStyle = css(S.tn.rim, 0.5 * S.tn.rimA);
        c.lineWidth = 1;
        c.stroke(S.plumes);
      }
    }
  });
}

/** A poplar of the row: the kit's tree, drawn at a size rounded to half octaves (so its picture is
 *  cached) and scaled the rest of the way; it is always given the same layer x, so its lit side does
 *  not change as it moves across the frame. */
function poplar(F: Frame, P: Persp, tr: {x: number; z: number; h: number; seed: number}): void {
  const d = tr.z - P.eye[2];
  const b = P.pt([tr.x, 0, tr.z]);
  const hpx = tr.h * P.s([tr.x, 0, tr.z]);
  if (b[0] - 0.3 * hpx > W + 40) return;
  const hq = Math.pow(2, Math.round(Math.log2(hpx) * 2) / 2);
  const k = hpx / hq;
  const X_FIX = 1500;
  F.layer(d > 20 ? Math.round(pz(d) * 40) / 40 : 1, () => {
    const c = F.ctx;
    c.save();
    c.translate(b[0] - X_FIX * k, b[1]);
    c.scale(k, k);
    tree(F, X_FIX, 0, {kind: 'poplar', h: hq, seed: tr.seed, sway: 0.5, lit: 0.8});
    c.restore();
  });
}

// ---- the riders from behind -------------------------------------------------------------------------------
/** A rider from behind at ground point (x, z) (the bicycle's centre): the rear wheel at its own depth,
 *  the front wheel higher by the depth between them; the figure is the people kit at yaw PI turned by
 *  the line of sight, posed by ride() side on (the pose is the same seen from any side). The bicycle
 *  rocks with each stroke (more standing) and the body leans against it. */
function riderBack(F: Frame, P: Persp, spec: Spec, x: number, z: number, t: number,
  o: {crank: number; stand: number; face: Face; turn?: number; col: RGB; light: Light}): void {
  const zr = z - 0.53 * BK;
  const g = P.pt([x, 0, zr]);
  const s = P.s([x, 0, zr]);
  const k = s / U_M;
  const m = BIKE_M * k;
  const front = P.pt([x, 0, z + 0.53 * BK]);
  const B = bodyOf(spec.heads, spec.h * k, spec.build ?? 1, spec.headScale ?? 1);
  const r = ride(B, bikeSide(g[0], g[1], m, o.crank), 1, o.stand);
  const yaw = Math.PI + Math.atan2(x - P.eye[0], z - P.eye[2]);
  const rock = (0.03 + 0.08 * o.stand) * Math.sin(o.crank);
  const pose: Pose = {...r.pose, turn: o.turn ?? 0, lean: r.pose.lean + 0.08 * o.stand, roll: -0.5 * rock};
  const sk = solve(B, pose, g[0], r.y, yaw);
  const grip = (l: Limb): Pt => [lerp(l.c.x, l.e.x, 0.5), lerp(l.c.y, l.e.y, 0.5)];
  const keep = F.light;
  F.light = o.light;
  F.layer(1, () => {
    const c = F.ctx;
    c.save();
    c.translate(g[0], g[1]);
    c.rotate(rock);
    c.translate(-g[0], -g[1]);
    const bk = bicycleBack(F, g[0], g[1], {m, crank: o.crank, frame: o.col, rise: (g[1] - front[1]) / m,
      grips: [grip(sk.la), grip(sk.ra)]});
    person(F, spec, {x: g[0], y: r.y, h: spec.h * k, yaw, pose, face: o.face, t, sway: 0.4});
    bk.near();
    c.restore();
  });
  F.light = keep;
}

export function bikes(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = BACK;
  world(F, {hor: VPY, g: 40, season: 'summer', wind: 0.45});
  F.cam = new Cam();
  const P = lensAt(t);
  const ez = P.eye[2];
  const zt = zTeen(t);
  const zp = zPal(t);
  const shT = shadeAt(X_T, zt);
  const shP = shadeAt(X_P, zp);
  sky(F, {p: 0.03});
  clouds(F, {p: 0.04, kind: 'stratus', n: 4, y0: 300, y1: 450, size: 1.4, seed: 51, alpha: 0.85});
  range(F, 0.05, {height: 75, seed: 21, mist: 0.8, rim: 0.9});
  hills(F, 0.08, {height: 50, seed: 23, trees: 0.7});
  ground(F, P);
  const castT = castOf(TEEN16, crankT(t), standT(t), SUN1);
  const castP = castOf(PAL16, crankP(t), 0, SUN1);
  groundShadows(F, shadowCol(BACK), (mc) => {
    // the building's: behind the line its far end throws back across the road
    mc.beginPath();
    if (P.quad(mc, [[B_X, 0.01, ZB], [B_X + 150 * Math.sin(AZ), 0.01, ZB - 150 * Math.cos(AZ)],
      [B_X - 30, 0.01, ZB - 150 * Math.cos(AZ)], [B_X - 30, 0.01, ZB]])) mc.fill();
    // the poplars' trunks and crowns, long across the fields
    for (const tr of POPLARS) {
      if (tr.z - ez > 500 || tr.z - ez < -40) continue;
      const at = (u: number, w: number): V3[] => {
        const a: Pt = [tr.x + u * SUN1.side, tr.z - u * SUN1.back];
        return [[a[0] - w, 0.01, a[1]], [a[0] + w, 0.01, a[1]]];
      };
      const [a0, a1] = at(0, 0.18);
      const [b0, b1] = at(6, 0.18);
      mc.beginPath();
      if (P.quad(mc, [a0, a1, b1, b0])) mc.fill();
      const [c0, c1] = at(4.5, 0.8);
      const [d0, d1] = at(tr.h * 0.6, 0.28 * tr.h);
      const [e0, e1] = at(tr.h, 0.3);
      mc.beginPath();
      if (P.quad(mc, [c0, c1, d1, e1, e0, d0])) mc.fill();
    }
    // the riders', once they are in the sun
    for (const [k, x, z, a] of [[castP, X_P, zp, 1 - shP], [castT, X_T, zt, 1 - shT]] as Array<[Cast, number, number,
      number]>) {
      if (a < 0.01) continue;
      const w3 = (gp: G2): V3 => [x + gp[1], 0.01, z + gp[0]];
      mc.globalAlpha = a;
      for (const poly of k.polys) {
        mc.beginPath();
        if (P.quad(mc, poly.map(w3))) mc.fill();
      }
      for (const [ro, ri] of k.rings) {
        mc.beginPath();
        P.quad(mc, ro.map(w3));
        P.quad(mc, ri.map(w3));
        mc.fill('evenodd');
      }
      mc.globalAlpha = 1;
    }
  });
  groundHaze(F);
  river(F, P);
  farBank(F, P);
  // far to near: the poplars and the verge on the right, the lawn and the reeds past the building's end;
  // then the building, the strip of verge in front of it and the riders
  const all = verge(ez + 1.2, ez + 90);
  const open = all.filter((u) => u.x > 0 || u.z > ZB);
  const strip = all.filter((u) => u.x < 0 && u.z <= ZB);
  const items: Array<{d: number; draw: () => void}> = [];
  for (const tr of POPLARS) {
    const d = tr.z - ez;
    if (d > 6 && d < 700) items.push({d, draw: () => poplar(F, P, tr)});
  }
  const bands = [90, 60, 40, 27, 18, 12, 8, 5, 3, 1];
  for (let i = 0; i + 1 < bands.length; i++) {
    const [dF, dN] = [bands[i], bands[i + 1]];
    items.push({d: (dF + dN) / 2, draw: () => tufts(F, P, open, dN, dF)});
  }
  items.sort((a, b) => b.d - a.d);
  for (const it of items) it.draw();
  school(F, P);
  for (let i = 0; i + 1 < bands.length; i++) tufts(F, P, strip, bands[i + 1], bands[i]);
  // the Pal pulls ahead and looks back laughing over his right shoulder; the Teen glances across at him
  const lookP = ramp(t, 101.45, 101.8) * (1 - ramp(t, 102.4, 102.8));
  const glance = ramp(t, 101.6, 101.9) * (1 - ramp(t, 102.3, 102.6));
  riderBack(F, P, PAL16, X_P, zp, t, {crank: crankP(t), stand: 0, col: FRAME_P, turn: -1.45 * lookP,
    face: blendFace(FACES.smile, FACES.laugh, 0.4 + 0.6 * lookP), light: mixLight(BACK, BACK_SHADE, shP)});
  riderBack(F, P, TEEN16, X_T, zt, t, {crank: crankT(t), stand: standT(t), col: FRAME_T, turn: 0.3 * glance,
    face: FACES.laugh, light: mixLight(BACK, BACK_SHADE, shT)});
  // the sun out from behind the building's end (and the light round its edge just before)
  const xe = VPX - (LENS * (P.eye[0] - B_X)) / Math.max(ZB - ez, 0.2);
  const vis = clamp((SUN_X + BACK.sunR - xe) / (2 * BACK.sunR));
  if (vis > 0.001) sunFlare(F, {x: SUN_X, y: SUN_Y, a: 0.75 * smooth(vis)});
  const edge = smooth(clamp(1 - (xe - SUN_X) / 360)) * (1 - vis);
  if (edge > 0.01) F.screen(() => glowAt(F.ctx, xe, SUN_Y, 320, mix(BACK.glow, BACK.sun, 0.4), 0.5 * edge, 1, 'screen'));
  F.post.vignette = 0.36;
  F.post.warm = 0.1;
  void s;
}

// ---- 2. side on: the overtake ------------------------------------------------------------------------------
const V2 = 640; // the race's pace side on, road units a second
/** The Pal's lane: the far side of the road, so the pass reads in depth (he is smaller and higher). */
const PAL_P = 0.84;
/** His size there: a little larger than the lane depth alone gives (a long lens flattens depth). */
const PAL_K = 0.92;
/** The Teen's sprint: road units he gains on the pace, from rising off the saddle until he is clear. */
const sprint = (t: number): number => 1000 * smoother(seg(t, 102.85, 105.7));

/** Where each rider is side on (road units): the Pal leads by about the gap of the shot from behind as it
 *  cuts (1.9 m) and eases off laughing; the Teen draws level about 104.1 and pulls clear. */
function riders(t: number): {xT: number; xP: number} {
  const b = V2 * (t - T0);
  return {xT: b + sprint(t), xP: b + 400 - 110 * ramp(t, 103.7, 105.5)};
}

/** A rider side on in the current layer at layer x; k scales figure and bicycle for a lane further back.
 *  Layer x runs F.p times slower than road x there, so the wheels take dist = x * k / F.p to roll true. */
function riderOn(F: Frame, spec: Spec, x: number, yG: number, t: number, o: {stand: number; crank: number; face: Face;
  col: RGB; turn?: number; look?: Pt; brake?: number; k?: number}): void {
  const k = o.k ?? 1;
  const h = spec.h * k;
  const bk = bicycle(F, x, yG, {m: BIKE_M * k, dir: 1, dist: (x * k) / F.p, speed: V2 * k, crank: o.crank,
    frame: o.col});
  const B = bodyOf(spec.heads, h, spec.build ?? 1, spec.headScale ?? 1);
  const r = ride(B, bk, 1, o.stand);
  const P = {...r.pose};
  P.turn = o.turn ?? 0;
  P.lean += 0.08 * o.stand - 0.1 * (o.brake ?? 0);
  // the rocking of a sprint: the bike side to side is not drawn, the body rolls instead
  P.roll = 0.06 * o.stand * Math.sin(o.crank);
  reachArms(P, B, r.x, r.y, Math.PI / 2, [bk.bar[0] - 0.06 * BIKE_M * k, bk.bar[1]]);
  person(F, spec, {x: r.x, y: r.y, h, yaw: Math.PI / 2, pose: P, face: o.face, t, sway: 0.6, wind: -0.5, look: o.look});
}

/** Both arms reaching a point (the handlebar) in a side view: two equal segments, the elbows bent
 *  down and back. Sets the swing and elbow keys of P. */
function reachArms(P: Pose, B: Body, x: number, y: number, yaw: number, target: Pt): void {
  const sk = solve(B, P, x, y, yaw);
  const sh = sk.ra.a;
  const fwd = Math.sin(yaw) >= 0 ? 1 : -1;
  const dz = (target[0] - sh.x) * fwd;
  const dy = target[1] - sh.y;
  const l = B.arm * 0.5;
  const d = Math.min(Math.hypot(dz, dy), 2 * l * 0.995);
  const phi = Math.atan2(dz, dy); // from hanging toward forward
  const beta = Math.acos(clamp(d / (2 * l), -1, 1));
  for (const k of ['l', 'r'] as const) {
    P[(k + 'S') as keyof Pose] = phi - beta - P.lean;
    P[(k + 'E') as keyof Pose] = 2 * beta;
    P[(k + 'A') as keyof Pose] = 0.1;
    P[(k + 'F') as keyof Pose] = 0;
  }
}

/** The road side on: concrete from the far verge (parallax 0.81) to the near one (1.25), the lanes' worn
 *  tracks and blotches fixed to it in depth; the near verge's foot below it, its edge in focus. (No slab
 *  joints: the kit's dolly cheat, zoom ** p, fans lines across the road far more than a lens would.) */
function roadSide(F: Frame): void {
  const c = F.ctx;
  const pF = 0.81;
  const pN = 1.25;
  F.screen(() => {
    const yF = gsy(F, pF);
    const yN = gsy(F, pN);
    const wt = faceW(F, 'top');
    const near = surf(F, CONCRETE, wt);
    const far = mix(surf(F, CONCRETE, wt * 0.85), F.light.horizon, 0.12);
    const g = c.createLinearGradient(0, yF, 0, yN);
    g.addColorStop(0, css(far));
    g.addColorStop(1, css(near));
    c.fillStyle = g;
    c.fillRect(-10, yF, W + 20, yN - yF + 1);
    for (const p of [PAL_P, 1]) {
      const y0 = gsy(F, p - 0.025);
      const y1 = gsy(F, p + 0.035);
      c.fillStyle = css(shade(near, -0.05), 0.35);
      c.fillRect(-10, y0, W + 20, y1 - y0);
    }
    const X0 = Math.min(gXat(F, -60, pF), gXat(F, -60, pN));
    const X1 = Math.max(gXat(F, W + 60, pF), gXat(F, W + 60, pN));
    // blotches and patches, fixed to the road
    const step = 1.6 * U_M;
    for (let i = Math.floor(X0 / step); i * step < X1; i++) {
      const p = lerp(pF + 0.02, pN - 0.02, rnd(i, 471));
      const q = gpt(F, i * step + step * rnd(i, 472), p);
      const sc = gscale(F, p);
      const rx = (0.3 + 0.7 * rnd(i, 473)) * U_M * sc;
      c.fillStyle = css(shade(near, rnd(i, 474) < 0.6 ? -0.05 : 0.04), 0.3);
      c.beginPath();
      c.ellipse(q[0], q[1], rx, rx * 0.12, 0, 0, TAU);
      c.fill();
    }
    // the near verge's foot: grass in the shade of its own blades, darker toward the lens
    const vg = c.createLinearGradient(0, yN, 0, H);
    vg.addColorStop(0, css(surf(F, C('#7E9A52'), wt * 0.6)));
    vg.addColorStop(1, css(shade(surf(F, C('#5E7A44'), wt * 0.3), -0.05)));
    c.fillStyle = vg;
    c.fillRect(-10, yN, W + 20, H - yN + 2);
  });
  // its edge along the road, in focus
  F.layer(pN + 0.02, () => {
    const [l, , r] = F.view(pN + 0.02, 100);
    grass(F, l, r, groundY(F, pN + 0.02), {h: 36, seed: 19, density: 1.2, flowers: 0.1});
  });
}

/** The river road side on: far mountains and the town over the water, willows, the far verge, the road. */
function riverWorld(F: Frame): void {
  sky(F, {p: 0.03});
  clouds(F, {p: 0.04, kind: 'stratus', n: 4, y0: 330, y1: 460, size: 1.4, seed: 51, alpha: 0.85});
  clouds(F, {p: 0.05, kind: 'cumulus', n: 2, y0: 300, y1: 380, size: 1.1, tower: 0.4, seed: 52});
  range(F, 0.08, {height: 170, seed: 21, mist: 0.75, rim: 0.8});
  hills(F, 0.15, {height: 80, seed: 23, trees: 0.6});
  F.layer(0.15, () => {
    townStreet(F, -6000, 30000, groundY(F, 0.15), {m: 9, seed: 61, scooters: 0, lamps: false, wires: false,
      pavement: false});
  });
  F.layer(0.17, () => {
    const [l, , r] = F.view(0.17, 300);
    for (let k = Math.floor(l / 200); k * 200 < r; k++) {
      if (rnd(k, 71) < 0.4) continue;
      tree(F, k * 200 + rnd(k, 72) * 120, groundY(F, 0.17) + 3, {kind: 'willow', h: 60 + 40 * rnd(k, 73), seed: k});
    }
  });
  // the river, from the far bank to the far verge
  const yAt = (p: number): number => F.lcam(p).toScreen(0, groundY(F, p))[1];
  water(F, {y: yAt(0.175), y1: yAt(0.74), glint: 'sun', ripple: 0.45, clarity: 0.25, seed: 5});
  F.layer(0.76, () => reeds(F, -4000, 60000, groundY(F, 0.76), {h: 80, density: 0.6, seed: 7}));
  F.layer(0.79, () => {
    const c = F.ctx;
    const [l, , r] = F.view(0.79, 100);
    const y = groundY(F, 0.79);
    c.fillStyle = css(F.tone(C('#7FA05A'), 0.79, 0.7));
    c.fillRect(l, y - 6, r - l, 80);
    grass(F, l, r, y, {h: 30, seed: 9});
  });
  roadSide(F);
}

/** Draw into a spare full-frame layer with this frame's camera and light, and lay it in out of focus. */
function outOfFocus(F: Frame, px: number, draw: (G: Frame) => void): void {
  const dev = F.ctx.canvas;
  const off = canvasFor('bikes-near', dev.width, dev.height);
  const oc = off.getContext('2d') as unknown as Ctx;
  oc.setTransform(1, 0, 0, 1, 0, 0);
  oc.clearRect(0, 0, dev.width, dev.height);
  oc.setTransform(F.base);
  const G = new Frame(oc, F.t, F.frameIndex);
  G.cam = F.cam;
  G.light = F.light;
  shareEnv(F, G);
  draw(G);
  const c = F.ctx;
  c.save();
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.filter = 'blur(' + (px * F.base.a).toFixed(2) + 'px)';
  c.drawImage(off as CanvasImageSource, 0, 0);
  c.filter = 'none';
  c.restore();
}

export function overtake(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = RIVER;
  world(F, {hor: 520, g: 380, season: 'summer', wind: 0.45});
  const R = riders(t);
  // in close as he stands; a little ahead of him as he passes, then easing back to his place for the
  // look back (the lens keeps 85% of his sprint)
  const zoom = keys(t, [[T_CUT, 1.32], [104.05, 1.72], [106.32, 1.86]]);
  const cy = keys(t, [[T_CUT, 742], [104.05, 730], [106.32, 726]]);
  F.cam = Cam.at(V2 * (t - T0) + 0.85 * sprint(t) + 197, cy, zoom).shake(t, 1.0, 4, 1.1);
  riverWorld(F);
  const stT = standT(t);
  const stP = standP(t);
  const castT = castOf(TEEN16, crankT(t), stT, SUN2);
  const castP = castOf(PAL16, crankP(t), stP, SUN2);
  groundShadows(F, shadowCol(RIVER), (mc) => {
    for (const [k, X, laneP, sc] of [[castP, R.xP, PAL_P, PAL_K / PAL_P], [castT, R.xT, 1, 1]] as Array<[Cast, number,
      number, number]>) {
      const zl = FOCAL / laneP;
      const S = (gp: G2): Pt => gpt(F, X + gp[0] * sc * U_M, FOCAL / Math.max(zl - gp[1] * sc * U_M, FOCAL / 6));
      const path = (pts: G2[]): void => {
        let first = true;
        for (let i = 0; i < pts.length; i++) {
          const a = pts[i];
          const b = pts[(i + 1) % pts.length];
          const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.4));
          for (let j = 0; j < n; j++) {
            const q = S([lerp(a[0], b[0], j / n), lerp(a[1], b[1], j / n)]);
            if (first) mc.moveTo(q[0], q[1]);
            else mc.lineTo(q[0], q[1]);
            first = false;
          }
        }
        mc.closePath();
      };
      for (const poly of k.polys) {
        mc.beginPath();
        path(poly);
        mc.fill();
      }
      for (const [ro, ri] of k.rings) {
        mc.beginPath();
        path(ro);
        path(ri);
        mc.fill('evenodd');
      }
    }
  });
  // the Pal on the far lane (road x mapped into his layer, so both keep the same ground speed): he laughs
  // and turns to the Teen as he is caught
  F.layer(PAL_P, () => {
    const lookP = ramp(t, 103.95, 104.25) * (1 - ramp(t, 104.9, 105.3));
    riderOn(F, PAL16, CX + PAL_P * (R.xP - CX), groundY(F, PAL_P), t, {stand: stP, crank: crankP(t), col: FRAME_P,
      k: PAL_K, turn: -0.8 * lookP, face: blendFace(FACES.smile, FACES.laugh, 0.5 + 0.5 * ramp(t, 104.0, 104.4))});
  });
  F.layer(1, () => {
    const fcT = blendFace(blendFace(FACES.smile, FACES.determined, ramp(t, 102.6, 103.1) * (1 - ramp(t, 104.4, 104.8))),
      FACES.laugh, ramp(t, 104.6, 105.0));
    riderOn(F, TEEN16, R.xT, groundY(F, 1), t, {stand: stT, crank: crankT(t), col: FRAME_T, face: fcT,
      turn: -0.5 * ramp(t, 104.5, 104.8) * (1 - ramp(t, 105.3, 105.6))});
  });
  // the near verge streaming past, close to the lens and out of focus
  outOfFocus(F, 2.4, (G) => {
    G.layer(1.34, () => {
      const [l, , r] = G.view(1.34, 100);
      grass(G, l, r, groundY(G, 1.34) + 28, {h: 92, seed: 17, density: 1.3, flowers: 0.12, seeds: 0.25});
    });
    G.layer(1.62, () => {
      const [l, , r] = G.view(1.62, 120);
      grass(G, l, r, groundY(G, 1.62) + 40, {h: 120, seed: 18, density: 0.35, seeds: 0.4});
    });
  });
  F.post.vignette = 0.38;
  F.post.warm = 0.1;
  void s;
}

export function lookBack(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = RIVER;
  world(F, {hor: 520, g: 380, season: 'summer', wind: 0.45});
  // he brakes: the bike runs on, slowing, the camera slowing with him
  const tt = t - 106.32;
  const x0 = riders(106.32).xT;
  const x = x0 + V2 * (tt - 0.5 * tt * tt / 1.3 * (tt < 1.3 ? 1 : 0)) * (tt < 1.3 ? 1 : 0) + (tt >= 1.3 ? V2 * 0.65 : 0);
  F.cam = Cam.at(x + 10, 610, 2.5, 880, 500);
  riverWorld(F);
  const look = ramp(t, 106.42, 106.7);
  F.layer(1, () => {
    const fc: Face = blendFace(FACES.laugh, {...FACES.neutral, open: 1.08, shine: 0.6, smile: 0.25, low: 0.1}, look);
    riderOn(F, TEEN16, x, groundY(F, 1), t, {stand: 0, crank: crankT(t), col: FRAME_T, face: fc, turn: -1.55 * look,
      look: [-0.55 * look, 0], brake: 1 - look * 0.5});
  });
  // the lines come in on his look and hold still (a held panel: no boil)
  const fa = ramp(t, 106.42, 106.72);
  const held = Object.create(F, {t: {value: 106.5}}) as Frame;
  focusLines(held, fa * 0.62, 880, 470, 340, 5);
  F.post.vignette = 0.45;
  F.post.warm = 0.1;
  void s;
}
