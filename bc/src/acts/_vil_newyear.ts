/**
 * Part 1 shots G to M (worker vil): New Year's Eve, the fireworks, the morning coach, the seasons
 * at the village entrance, the growing walk and the minibus into the haze. a1_village.ts has the
 * shot list and the times; every shot here is a pure function of F.t.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {H, Pt, RGB, W, clamp, css, hex, lerp, mix, smooth} from '../kit/core';
import {beatTime} from '../kit/timeline';
import {
  Burst, FOCAL, FireLight, clouds, fireLight, fireworks, gX, ground, groundY, hills, leaves, mist, paddies, path,
  range, riceRow, sky, snow, tree, village, world,
} from '../kit/world';
import {
  BOY, DAD, FACES, GRANDMA, MOM, Pose, Spec, blend, blendFace, bodyOf, carry, crouch, dog, faceAt, gaitAt, hero, hug,
  idle, lookUp, over, person, shoulderSeat, shouldersParent, shouldersRider, sitPose, stumble, turnHead, wave,
} from '../kit/people';
import {bedroll, sparkler, washbasin} from '../kit/people/props';
import {bus} from '../kit/sets/vehicles';
import {stopGo} from '../kit/sets/motion';
import {pole, wire} from '../kit/sets/build';
import {courtyardGate, houseLayout, nearPole, villageHouse} from '../kit/sets/village';
import {distOf, family, setM, shoulderRide, wovenBag} from './_vil_kit';
import {ENTRANCE, entranceSet, roadSet} from './_vil_sets';

const BOY_W = hero(8.3, {costume: 'winter'});

/** A light whose key leans toward a colour (fireworks on faces), quantised so the people kit's
 *  tone caches stay small: one light object per (colour, step). */
const tints = new Map<string, Light>();
function tinted(L: Light, col: RGB, a: number): Light {
  const q = Math.round(clamp(a) * 8);
  if (q === 0) return L;
  const qc = col.map((v) => Math.round(v * 8) / 8) as unknown as RGB;
  const key = `${L.key.join(',')}|${qc.join(',')}|${q}`;
  let out = tints.get(key);
  if (!out) {
    const w = q / 8;
    out = {...L, key: mix(L.key, mix(qc, [1, 1, 1], 0.25), 0.75 * w), rim: mix(L.rim, qc, 0.8 * w),
      rimA: lerp(L.rimA, 0.9, w), front: lerp(L.front, 0.75, w)};
    if (tints.size > 200) tints.clear();
    tints.set(key, out);
  }
  return out;
}

/** Draw fn with F.light swapped for L (a figure in its own light), then put it back. */
function inLight(F: Frame, L: Light, fn: () => void): void {
  const old = F.light;
  F.light = L;
  try {
    fn();
  } finally {
    F.light = old;
  }
}

// ---- G1, 36.21 - 38.31: the family at the table, through the window ---------------------------------------
const G_K = 1.1;
const G_YG = 1010;
const G_X = -900;
/** The house: four bays, the door in the second, the family's window in the third (bay 2). */
const G_HOUSE = {m: setM(G_K), seed: 21, floors: 2 as const, bays: 4, roof: 'tile' as const};
const G_WIN = houseLayout(G_X, G_YG, G_HOUSE).window(2, 1);

export function windowShot(F: Frame): void {
  const t = F.t;
  F.light = LIGHTS.night;
  world(F, {hor: 560, g: 360, season: 'winter', wind: 0.12});
  // a slow push in on the window, right of centre: the red door and a lantern at its left
  const wx = G_WIN.x + G_WIN.w / 2;
  const wy = G_WIN.y + G_WIN.h / 2;
  const u = smooth(F.seg(36.21, 38.6));
  F.cam = Cam.lerp(Cam.at(wx, wy, 1.22, 1080, 600), Cam.at(wx, wy, 1.4, 1060, 590), u).shake(t, 0.8, 2, 0.3);
  sky(F, {stars: 0.5});
  F.layer(1, () => {
    villageHouse(F, G_X, G_YG, {...G_HOUSE, newYear: 1, door: 0, doorLit: 0.8,
      lit: (i, j) => (j === 1 ? (i === 2 ? 1 : 0.6) : i === 3 ? 0.45 : 0), depth: 0,
      inside: (r, i, j) => {
        if (j !== 1 || i !== 2) return;
        // he slips down from his chair (37.45) below the table's edge, gone toward the door at the
        // left; the others turn after him, laughing
        const down = smooth(F.seg(37.45, 37.95));
        const go = smooth(F.seg(37.75, 38.25));
        const look = smooth(F.seg(37.6, 38.1));
        family(F, r, [
          [DAD, 0.12, lerp(0.75, -0.2, look), 0, blendFace(FACES.smile, FACES.laugh, look)],
          [BOY_W, 0.34 - 0.14 * go, lerp(0.1, -1.3, smooth(F.seg(37.5, 37.75))), 2.2 * down,
            blendFace(FACES.laugh, FACES.wonder, down)],
          [MOM, 0.66, lerp(-0.7, -1.0, look), 0, blendFace(FACES.smile, FACES.laugh, 0.5 * look)],
          [GRANDMA, 0.88, -0.6, 0, FACES.smile],
        ], t, G_K);
      }});
  });
}

// ---- G2, 38.31 - 42.27: departure 2, from behind in the doorway -------------------------------------------
const G2_BURSTS: Burst[] = [
  {t: 38.31, x: 780, y: 330, r: 190, col: hex('#FF5A48'), col2: hex('#FFC46A'), kind: 'peony', seed: 3},
  {t: 39.93, x: 1230, y: 300, r: 220, col: hex('#FFD36A'), kind: 'willow', seed: 5},
  {t: beatTime(73), x: 520, y: 370, r: 130, col: hex('#7AD2FF'), kind: 'ring', seed: 7},
  {t: beatTime(74), x: 1500, y: 350, r: 160, col: hex('#FF7FB0'), col2: hex('#FFE6F0'), seed: 9},
];
const DOOR_LIGHT: Light = {...mixLight(LIGHTS.night, LIGHTS.lamp, 0.55), front: 0.9, sunX: 0.5, rimA: 0.5};
const G2_BOY_KEYS = [[38.31, 640], [39.7, 640], [40.6, 0]] as const;
const G2_DAD_KEYS = [[38.31, 0], [39.25, 0], [39.6, 430], [41.2, 430], [41.9, 0]] as const;

export function doorwayShot(F: Frame): void {
  const t = F.t;
  F.light = LIGHTS.night;
  world(F, {hor: 640, g: 300, season: 'winter', wind: 0.15});
  F.cam = new Cam(960, 540, 1).shake(t, 1.2, 3, 0.4);
  const k = 0.8;
  sky(F, {stars: 0.6});
  let fl: FireLight = {col: [1, 1, 1], a: 0};
  F.layer(0.04, () => {
    fl = fireworks(F, G2_BURSTS, {smoke: 0.6});
  });
  yardBeyond(F, k, 0.55);
  // the Boy bursts out from behind the camera and runs into the yard; Dad follows him out
  const bz = 1000 + distOf(t, 38.31, G2_BOY_KEYS);
  const dz = 1150 + distOf(t, 38.31, G2_DAD_KEYS);
  doorPool(F);
  inLight(F, tinted(DOOR_LIGHT, fl.col, fl.a), () => {
    const boy = () => {
      const p = FOCAL / bz;
      const g = gaitAt(t, {t0: 38.31, x0: 0, h: BOY.h * k, heads: BOY_W.heads, keys: G2_BOY_KEYS, onBeat: true});
      const look = smooth(clamp((t - 39.7) / 0.8));
      F.layer(p, () => {
        let P: Pose = over(g.pose, {rS: 2.3, rE: 0.4, rA: 0.25});
        if (look > 0) P = blend(P, over(over(idle(t, 3), {rS: 2.5, rE: 0.3, rA: 0.3}), lookUp(0.9)), look);
        const a = person(F, BOY_W, {x: gX(900, p), y: groundY(F, p), h: BOY.h * k * p, yaw: Math.PI * 0.96, pose: P,
          face: FACES.wonder, sway: g.sway, t});
        sparkler(F, a.hands[1], a.R * 0.9, 0.3, t, smooth(F.seg(38.31, 44)));
      });
    };
    const dad = () => {
      const p = FOCAL / dz;
      const g = gaitAt(t, {t0: 38.31, x0: 0, h: DAD.h * k, heads: DAD.heads, keys: G2_DAD_KEYS, onBeat: true});
      // he comes out past the camera's right edge and angles in behind the Boy
      const X = lerp(1750, 1030, smooth(F.seg(39.25, 40.6)));
      F.layer(p, () => person(F, DAD, {x: gX(X, p), y: groundY(F, p), h: DAD.h * k * p, yaw: Math.PI * 0.9,
        pose: g.v < 5 ? over(idle(t, 4), lookUp(0.7)) : g.pose, face: FACES.smile, sway: g.sway, t}));
    };
    // far to near
    if (dz > bz) {
      if (t > 39.25) dad();
      boy();
    } else {
      boy();
      if (t > 39.25) dad();
    }
  });
  doorFrame(F);
  fireLight(F, fl, 0.14);
}

/** The far side of the yard: the courtyard wall with its gate at depth pw, the neighbours' upper
 *  floors and roofs low over it (far enough to leave the sky to the fireworks), bare trees; the
 *  yard's ground from the wall to the camera. */
function yardBeyond(F: Frame, k: number, pw: number): void {
  range(F, 0.1, {height: 90, seed: 3, mist: 0.2});
  const pn = 0.2;
  F.layer(pn, () => {
    const y = groundY(F, pn);
    tree(F, 330, y, {kind: 'broadleaf', h: 330, seed: 12, bare: 1});
    villageHouse(F, 420, y, {m: setM(k) * pn, seed: 31, floors: 2, bays: 3, newYear: 1, lit: 0.7, depth: 0});
    villageHouse(F, 1180, y, {m: setM(k) * pn, seed: 33, floors: 2, bays: 4, newYear: 1, lit: 0.5, depth: 0});
    tree(F, 1700, y, {kind: 'camphor', h: 360, seed: 14});
  });
  ground(F, pw, 6, {col: hex('#9A9186'), lit: 0.55});
  F.layer(pw, () => courtyardGate(F, 960, groundY(F, pw), {m: setM(k) * pw, newYear: 1, wallL: 7, open: 0.2, seed: 6}));
}

/** The doorway's light spilling onto the yard (screen px, additive). */
function doorPool(F: Frame): void {
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalCompositeOperation = 'screen';
    const g = c.createLinearGradient(0, H, 0, 700);
    g.addColorStop(0, 'rgba(255,190,110,0.42)');
    g.addColorStop(1, 'rgba(255,170,90,0)');
    c.fillStyle = g;
    c.beginPath();
    c.moveTo(150, H);
    c.lineTo(760, 700);
    c.lineTo(1160, 700);
    c.lineTo(1770, H);
    c.closePath();
    c.fill();
    c.restore();
  });
}

/** The doorway seen from inside: dark posts at the frame's edges, their inner faces warm. */
function doorFrame(F: Frame): void {
  F.screen(() => {
    const c = F.ctx;
    const wood = F.tone(hex('#5A3A2A'), 1, 0.2);
    const warm = mix(wood, hex('#F0A060'), 0.45);
    for (const s of [-1, 1]) {
      const x0 = s < 0 ? 0 : W - 120;
      const g = c.createLinearGradient(x0, 0, x0 + 120, 0);
      g.addColorStop(s < 0 ? 0 : 1, css(mix(wood, [0, 0, 0], 0.4)));
      g.addColorStop(s < 0 ? 0.75 : 0.25, css(wood));
      g.addColorStop(s < 0 ? 1 : 0, css(warm));
      c.fillStyle = g;
      c.fillRect(x0, 0, 120, H);
    }
    const g = c.createLinearGradient(0, 110, 0, 168);
    g.addColorStop(0, css(mix(wood, [0, 0, 0], 0.4)));
    g.addColorStop(1, css(warm));
    c.fillStyle = g;
    c.fillRect(0, 0, W, 168);
  });
}

// ---- H, 42.27 - 46.45: fireworks from Dad's shoulders --------------------------------------------------------
const H_BURSTS: Burst[] = [
  {t: beatTime(76), x: 1420, y: 330, r: 230, col: hex('#FF5A48'), col2: hex('#FFC46A'), seed: 11},
  {t: beatTime(77), x: 1720, y: 450, r: 170, col: hex('#7CF29A'), col2: hex('#FFF3B0'), kind: 'crackle', seed: 13},
  {t: beatTime(78), x: 1230, y: 280, r: 250, col: hex('#FFD36A'), kind: 'willow', seed: 15},
  {t: beatTime(79), x: 1600, y: 260, r: 160, col: hex('#C58BFF'), kind: 'ring', seed: 17},
  {t: beatTime(81), x: 1380, y: 360, r: 290, col: hex('#FF7FB0'), col2: hex('#FFE6F0'), seed: 19},
  {t: beatTime(82), x: 1750, y: 300, r: 200, col: hex('#7AD2FF'), kind: 'willow', seed: 21},
];
/** Dad and the Boy close (cut at the thighs); the house across the yard at H_PH. */
const H_K = 1.8;
const H_PH = 0.25;
const H_BAYS = 3;
const H_HOUSE_R = 720; // screen x of the house's right corner
const H_DAD_X = 880;

/** How much the Boy flings up his arms: up on each burst, settling back down between them. */
function thrill(t: number): number {
  let w = 0;
  for (const b of H_BURSTS) {
    if (t < b.t - 0.12) continue;
    const up = smooth(clamp((t - b.t + 0.12) / 0.22));
    w = Math.max(w, up * Math.exp(-Math.max(0, t - b.t - 0.25) / 0.9));
  }
  return w;
}

export function fireworksShot(F: Frame): void {
  const t = F.t;
  F.light = LIGHTS.night;
  // low in the yard, looking up a little: home at the left, the sky and its bursts at the right
  world(F, {hor: 900, g: 160, season: 'winter', wind: 0.18});
  const u = smooth(F.seg(42.27, 46.45));
  F.cam = Cam.lerp(new Cam(960, 540, 1), new Cam(940, 528, 1.05), u).shake(t, 1.0, 6, 0.35);
  sky(F, {stars: 0.55});
  let fl: FireLight = {col: [1, 1, 1], a: 0};
  F.layer(0.04, () => {
    fl = fireworks(F, H_BURSTS, {smoke: 0.9});
  });
  const L = tinted(LIGHTS.night, fl.col, fl.a);
  // bare treetops beyond the yard wall
  F.layer(0.18, () => {
    const y = groundY(F, 0.18);
    tree(F, 1180, y, {kind: 'broadleaf', h: 620, seed: 41, bare: 1});
    tree(F, 1900, y, {kind: 'broadleaf', h: 540, seed: 43, bare: 1});
  });
  const pH = H_PH;
  const mH = setM(H_K) * pH;
  F.layer(pH, () => {
    const yH = groundY(F, pH);
    // the house: its right corner at H_HOUSE_R (the shot's camera starts centred at zoom 1, so this
    // layer's x is the screen's)
    const wH = houseLayout(0, yH, {m: mH, seed: 21, bays: H_BAYS}).rect.w;
    const xH = H_HOUSE_R - wH;
    // the yard wall runs on to the right from the corner, its gate under the bursts
    const wl = 6;
    courtyardGate(F, xH + wH + (1.25 + wl) * mH, yH, {m: mH, newYear: 1, wallL: wl, seed: 6});
    const h = villageHouse(F, xH, yH, {m: mH, seed: 21, floors: 2, bays: H_BAYS, roof: 'tile', newYear: 1,
      door: 1, doorLit: 1, lit: (i, j) => (j === 1 ? 1 : 0.5), depth: 0});
    // Mom and Grandma in the lit doorway
    const dx = h.door.x + h.door.w / 2;
    inLight(F, mixLight(L, DOOR_LIGHT, 0.45), () => {
      person(F, MOM, {x: dx - h.door.w * 0.18, y: h.foot[1], h: MOM.h * H_K * pH, yaw: 0.7,
        pose: over(idle(t, 3), lookUp(0.5)), face: FACES.smile, t});
      person(F, GRANDMA, {x: dx + h.door.w * 0.2, y: h.foot[1], h: GRANDMA.h * H_K * pH, yaw: 0.6,
        pose: over(idle(t, 2), {...lookUp(0.4), lS: 0.9, lE: 1.9, rS: 0.7, rE: 1.7}), face: FACES.smile, t});
    });
  });
  ground(F, pH, 4, {col: hex('#8F887E'), lit: 0.5});
  // Dad with the Boy on his shoulders, faces turned up to the bursts; the Boy flings up his arms
  // on every burst (_vil_kit shoulderRide draws the two so the ride reads)
  F.layer(1, () => inLight(F, L, () => {
    const yG = groundY(F, 1) + 235;
    const hD = DAD.h * H_K;
    const glance = Math.sin(Math.PI * smooth(F.seg(44.2, 45.4)));
    const dadP = over(over(idle(t, 4), lookUp(0.5 - 0.3 * glance)), turnHead(-0.25 * glance));
    const up = thrill(t);
    shoulderRide(F, DAD, {x: H_DAD_X, y: yG, h: hD, yaw: 0.5, pose: dadP,
      face: blendFace(FACES.smile, FACES.laugh, 0.6 * glance), t, look: [0.4 - 0.5 * glance, -0.5]},
    BOY_W, {h: BOY_W.h * H_K, yaw: 0.5, pose: shouldersRider(t, 0.25 + 0.75 * up),
      face: blendFace(FACES.wonder, FACES.laugh, 0.45 * up), t, look: [0.55, -0.6]}, {back: 1, up: 0.7});
  }));
  fireLight(F, fl, 0.16);
}

// ---- I, 46.45 - 50.97: the grey winter morning, the coach ---------------------------------------------------
const I_K = 0.85;
const I_LIGHT = mixLight(LIGHTS.winter, LIGHTS.overcast, 0.55);
/** The coach comes in from the left behind the family and stops with its front at the frame's left
 *  third (its door near the front); the family stand on the near verge in front of Grandma's gate. */
const I_PC = 0.88;
const I_PF = 1.08;
const I_COACH_X = 760 - 5.5 * setM(I_K) * I_PC; // the bus's middle (its front 5.5 m ahead)
const coachI = (t: number) => stopGo(t, {x: I_COACH_X, tArrive: 48.6, tLeave: 50.97, v: 900, dir: 1});

export function bagsShot(F: Frame): void {
  const t = F.t;
  F.light = I_LIGHT;
  world(F, {hor: 470, g: 380, season: 3.05, wind: 0.2});
  // a slow push in on the hug
  const u = smooth(F.seg(47.6, 50.97));
  F.cam = Cam.lerp(new Cam(960, 540, 1), new Cam(1040, 560, 1.07), u);
  const mv = coachI(t);
  roadSet(F, {k: I_K, season: 'winter', frost: 0.75, paper: 1, gate: 1720, smoke: 0.8, cloud: 'grey', mist: 0.5});
  F.layer(I_PC, () => {
    bus(F, mv.x, groundY(F, I_PC) + 8, mv, {kind: 'coach', m: setM(I_K) * I_PC, door: smooth(F.seg(48.75, 49.3)),
      settle: t - 48.6, luggage: true, seed: 3});
  });
  F.layer(I_PF, () => {
    const yP = groundY(F, I_PF) + 10;
    const k = I_K * I_PF;
    // Grandma by her gate, a hand at her chest
    person(F, GRANDMA, {x: 1580, y: yP - 8, h: GRANDMA.h * k, yaw: -0.5, pose: over(idle(t, 2), {lS: 0.8, lE: 1.9,
      rS: 0.7, rE: 1.8}), face: FACES.wistful, t});
    wovenBag(F, [700, yP + 4], 150, {ground: true});
    dog(F, {x: 1340, y: yP + 6, h: 130, facing: -1, act: 'sit', t, look: -0.25, wag: 0.2});
    // Mom turns to the Boy, crouches and hugs him (from 48.35); he turns into her arms
    const turn = smooth(F.seg(48.35, 48.7));
    const down = smooth(F.seg(48.55, 49.0));
    const arms = smooth(F.seg(48.85, 49.35));
    const momP = over(blend(idle(t, 3), crouch(0.8), down), hug(arms));
    person(F, MOM, {x: lerp(1230, 1170, turn), y: yP, h: MOM.h * k, yaw: lerp(-0.35, -1.5, turn), pose: momP,
      face: faceAt(t, [[46.45, FACES.wistful], [48.7, FACES.sad], [49.4, blendFace(FACES.sad, FACES.smile, 0.35)]]),
      t});
    const bTurn = smooth(F.seg(48.6, 48.95));
    const boy = person(F, BOY_W, {x: 1050, y: yP + 2, h: BOY_W.h * k, yaw: lerp(0.4, 1.5, bTurn),
      pose: over(idle(t, 1), hug(smooth(F.seg(49.0, 49.4)), 0.6)),
      face: faceAt(t, [[46.45, FACES.neutral], [48.7, FACES.sad], [49.6, FACES.crying]]), t});
    // Dad with the other bag by the coach's door; his hand comes to rest on the Boy's head (49.3)
    const pat = smooth(F.seg(49.25, 49.75));
    const head: Pt = [boy.head[0] - boy.R * 0.35, boy.head[1] - boy.R * 1.0];
    const dadA = person(F, DAD, {x: lerp(900, 960, pat), y: yP - 4, h: DAD.h * k,
      yaw: lerp(0.35, 1.2, smooth(F.seg(48.7, 49.2))),
      pose: over(idle(t, 4), carry('side')), face: blendFace(FACES.wistful, FACES.sad, pat), t,
      reach: pat > 0 ? {r: null, l: head, w: pat} : undefined});
    wovenBag(F, dadA.hands[1], 140, {seed: 2});
  });
}

// ---- J, 50.97 - 54.19: the road into the distance -----------------------------------------------------------
/** The road from near the camera into the distance, rising to the right: [ground X, depth]. */
const J_ROAD: Array<[number, number]> = [[720, 1.7], [860, 1.15], [1030, 0.8], [1230, 0.55], [1420, 0.38],
  [1580, 0.27], [1700, 0.19]];
/** Ground X of the road's centre at depth p (piecewise linear in depth z). */
function roadX(p: number): number {
  const z = FOCAL / p;
  for (let i = 1; i < J_ROAD.length; i++) {
    const za = FOCAL / J_ROAD[i - 1][1];
    const zb = FOCAL / J_ROAD[i][1];
    if (z <= zb || i === J_ROAD.length - 1) return lerp(J_ROAD[i - 1][0], J_ROAD[i][0], clamp((z - za) / (zb - za)));
  }
  return J_ROAD[J_ROAD.length - 1][0];
}

export function afterBusShot(F: Frame): void {
  const t = F.t;
  F.light = I_LIGHT;
  world(F, {hor: 470, g: 380, season: 3.05, wind: 0.25});
  F.cam = new Cam(960, 540, 1);
  const k = 0.95;
  sky(F);
  clouds(F, {p: 0.04, kind: 'stratus', n: 5, y0: 300, y1: 430, seed: 51, dark: 0.3});
  range(F, 0.09, {height: 170, seed: 6, mist: 0.75});
  hills(F, 0.18, {height: 80, seed: 7, trees: 0.6});
  village(F, 0.3, {seed: 12, x0: -800, x1: 700, density: 0.8, trees: 0.7});
  paddies(F, {p0: 0.22, p1: 2.2, seed: 13, frost: 0.8, plot: 600, width: 1600});
  path(F, J_ROAD, 150, {col: hex('#C9C2B6')});
  // poles along the right of the road, wires between them (screen space); none near the camera,
  // where one would cut the frame in two
  const poles: Pt[] = [];
  for (const p of [0.22, 0.28, 0.36, 0.48, 0.66]) {
    const X = roadX(p) + 200;
    F.layer(p, () => {
      const pts = pole(F, F.ctx, gX(X, p), groundY(F, p), {m: setM(k) * p, seed: Math.round(p * 100), h: 8.6});
      poles.push(F.lcam(p).toScreen(pts[0][0], pts[0][1]));
    });
  }
  F.screen(() => {
    for (let i = 1; i < poles.length; i++) {
      const a = poles[i - 1];
      const b = poles[i];
      wire(F, F.ctx, a, b, Math.hypot(b[0] - a[0], b[1] - a[1]) * 0.05, {w: 1.4});
    }
  });
  // the coach pulling away along the road, shrinking
  const d = distOf(t, 50.97, [[50.97, 300], [51.3, 900], [52.2, 2200], [54.2, 3600]]);
  const zc = FOCAL / 0.5 + d;
  const pc = FOCAL / zc;
  F.layer(pc, () => {
    bus(F, gX(roadX(pc), pc), groundY(F, pc), {x: d, v: 600, a: 0}, {kind: 'coach', m: setM(k) * pc, dust: 0.5,
      seed: 3});
  });
  // the dog runs after it a little way, then stands barking
  const dd = distOf(t, 50.97, [[50.97, 0], [51.2, 420], [52.0, 420], [52.6, 0]]);
  const pd = FOCAL / (FOCAL / 1.05 + dd);
  F.layer(pd, () => dog(F, {x: gX(roadX(pd) + 80, pd), y: groundY(F, pd), h: 126 * k * pd, facing: 1,
    act: t < 52.5 ? 'run' : 'bark', dist: dd, t}));
  // the Boy runs after it, stumbles, stops; Grandma comes up behind him
  const bk = [[50.97, 0], [51.2, 330], [52.1, 330], [52.6, 0]] as const;
  const g = gaitAt(t, {t0: 50.97, x0: 0, h: BOY_W.h * k, heads: BOY_W.heads, keys: bk, onBeat: true});
  const pb = FOCAL / (FOCAL / 1.2 + g.d);
  const gk = [[50.97, 0], [52.3, 0], [52.6, 300], [53.25, 300], [53.6, 0]] as const;
  const pgm = FOCAL / (FOCAL / 1.24 + distOf(t, 50.97, gk));
  const bx = roadX(pb) - 40;
  const reach = smooth(F.seg(53.25, 53.6));
  F.layer(pb, () => {
    let P: Pose = g.pose;
    const st = clamp((t - 52.05) / 0.6);
    if (st > 0 && st < 1) P = blend(P, stumble(st), Math.sin(Math.PI * st));
    const drop = smooth(F.seg(52.75, 53.2));
    P = blend(P, over(idle(t, 1), {lS: 0, rS: 0, lA: 0.06, rA: 0.06, tilt: 0.25, lean: 0.06}), drop);
    const wipe = clamp((t - 53.65) / 0.55);
    if (wipe > 0) P = over(P, {rS: 2.2, rE: 2.5, rA: 0.15, tilt: 0.32}, Math.sin(Math.PI * Math.min(1, wipe * 1.2)));
    person(F, BOY_W, {x: gX(bx, pb), y: groundY(F, pb), h: BOY_W.h * k * pb, yaw: Math.PI * 0.95, pose: P,
      face: FACES.crying, sway: g.sway, t});
  });
  if (t > 52.3) {
    F.layer(pgm, () => {
      const gm = gaitAt(t, {t0: 50.97, x0: 0, h: GRANDMA.h * k, heads: GRANDMA.heads, keys: gk, onBeat: true});
      const P = over(gm.pose, {rS: lerp(0.1, 1.15, reach), rA: lerp(0.13, 0.45, reach), rE: lerp(0.2, 0.5, reach)});
      person(F, GRANDMA, {x: gX(bx - 120, pgm), y: groundY(F, pgm), h: GRANDMA.h * k * pgm, yaw: Math.PI * 0.9,
        pose: P, face: FACES.sad, sway: gm.sway, t});
    });
  }
}

// ---- K, 54.19 - 63.08: the seasons at the village entrance ---------------------------------------------------
/** The one composition of the four seasons: a slow drift across all four keeps the wipes registered. */
function entranceCam(F: Frame): void {
  const u = smooth(F.seg(54.19, 63.6));
  F.cam = Cam.lerp(new Cam(960, 540, 1), new Cam(1000, 546, 1.035), u);
}
const K_K = ENTRANCE.k;
/** The field behind the road where Grandma cuts the rice (autumn). */
const K_FIELD = 0.8;

export function entranceSummer(F: Frame): void {
  const t = F.t;
  F.light = mixLight(LIGHTS.afternoon, LIGHTS.golden, 0.3);
  world(F, {hor: 520, g: 270, season: 'summer', wind: 0.3});
  entranceCam(F);
  const e = entranceSet(F, {season: 'summer'});
  F.layer(1, () => {
    const [a, b] = e.seat;
    const spec = hero(8.6, {hat: true});
    // he sits watching the road's far end, chin up; the dog lies at his feet
    person(F, spec, {x: lerp(a[0], b[0], 0.42), y: a[1] + 2, h: spec.h * K_K, yaw: 1.2,
      pose: over(sitPose(t, 1), turnHead(-0.15, 0.08)), face: FACES.wistful, t, look: [0.75, -0.05]});
    dog(F, {x: lerp(a[0], b[0], 0.86), y: e.yRoad + 36, h: 140, facing: 1, act: 'lie', t, look: 0.1, wag: 0.15});
  });
}

export function entranceAutumn(F: Frame): void {
  const t = F.t;
  F.light = LIGHTS.autumn;
  world(F, {hor: 520, g: 270, season: 'autumn', wind: 0.35});
  entranceCam(F);
  // Grandma bent in the gold rice behind the road, the Boy (taller) carrying a sheaf to her
  const p = K_FIELD;
  const e = entranceSet(F, {season: 'autumn', mid: () => {
    F.layer(p, () => {
      const yF = groundY(F, p) + 10;
      const cut = Math.sin(t * 2.4);
      person(F, GRANDMA, {x: 1520, y: yF, h: GRANDMA.h * K_K * p, yaw: -1.2, pose: over(crouch(0.55),
        {lS: 1.1 + 0.15 * cut, rS: 0.95, lE: 0.6, rE: 0.8}), face: FACES.smile, t});
      const spec = hero(9.6);
      const g = gaitAt(t, {t0: 56.42, x0: 1080, h: spec.h * K_K * p, heads: spec.heads, dir: 1, speed: 80,
        onBeat: true});
      const a = person(F, spec, {x: g.x, y: yF + 4, h: spec.h * K_K * p, view: 'side', facing: 1,
        pose: over(g.pose, carry('front')), face: FACES.smile, sway: g.sway, t});
      sheaf(F, [(a.hands[0][0] + a.hands[1][0]) / 2, (a.hands[0][1] + a.hands[1][1]) / 2], a.R * 1.4);
    });
    riceRow(F, p + 0.04, {y: groundY(F, p + 0.04) + 4, h: 70, seed: 8, density: 10});
  }});
  F.layer(1, () => leaves(F, {kind: 'leaf', n: 12, from: [120, 200, 820, 520], ground: e.yRoad + 20, size: 18, seed: 3}));
}

export function entranceWinter(F: Frame): void {
  const t = F.t;
  F.light = LIGHTS.winter;
  world(F, {hor: 520, g: 270, season: 'winter', wind: 0.3, windDir: -1});
  entranceCam(F);
  // a coach goes by on the far road without stopping, right to left, small in the white field
  const pf = ENTRANCE.farP;
  const cx = 1950 - 640 * (t - 58.64);
  const e = entranceSet(F, {season: 'winter', snow: 0.85, mid: () => F.layer(pf, () => {
    if (cx > -300) bus(F, cx, groundY(F, pf) + 2, {x: cx, v: -640, a: 0}, {kind: 'coach', m: ENTRANCE.farM, dust: 0.6,
      seed: 4});
  })});
  F.layer(1, () => {
    // he stands by the seat in his padded coat; his head follows the coach across and past
    const spec = hero(10.6, {costume: 'winter'});
    const sx = F.lcam(pf).toScreen(cx, e.yFar)[0];
    const follow = smooth(clamp((1450 - sx) / 1100));
    person(F, spec, {x: 880, y: e.yRoad + 40, h: spec.h * K_K, yaw: lerp(0.75, -0.55, follow),
      pose: over(over(idle(t, 1), {lS: 0.12, rS: 0.12, lE: 0.5, rE: 0.5}), turnHead(lerp(0.25, -0.3, follow), 0.05)),
      face: blendFace(FACES.wistful, FACES.sad, follow * 0.6), t});
  });
  snow(F, {density: 0.8});
}

export function entranceSpring(F: Frame): void {
  const t = F.t;
  F.light = LIGHTS.spring;
  world(F, {hor: 520, g: 270, season: 'spring', wind: 0.35});
  entranceCam(F);
  const e = entranceSet(F, {season: 'spring'});
  F.layer(1, () => {
    leaves(F, {kind: 'petal', n: 26, from: [150, 250, 900, 520], ground: e.yRoad + 40, size: 14, seed: 5});
    const spec = hero(12, {backpack: true});
    const g = gaitAt(t, {t0: 60.86, x0: 640, h: spec.h * K_K, heads: spec.heads, dir: 1, speed: 170, onBeat: true});
    person(F, spec, {x: g.x, y: e.yRoad + 70, h: spec.h * K_K, view: 'side', facing: 1, pose: g.pose,
      face: FACES.smile, sway: g.sway, t});
    dog(F, {x: g.x - 190, y: e.yRoad + 78, h: 138, facing: 1, act: 'walk', dist: g.d, t, wag: 0.8});
  });
}

/** A sheaf of cut rice held at p (gold stalks, tied at the middle). */
function sheaf(F: Frame, p: Pt, R: number): void {
  const c = F.ctx;
  const col = F.tone(hex('#E2B24A'), F.p, 0.9);
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(-0.5);
  c.strokeStyle = css(col);
  c.lineWidth = Math.max(1, R * 0.05);
  c.lineCap = 'round';
  for (let i = 0; i < 14; i++) {
    const a = (i / 13 - 0.5) * 0.5;
    c.beginPath();
    c.moveTo(Math.sin(a) * R * 0.2, R * 0.6);
    c.quadraticCurveTo(0, 0, Math.sin(a) * R * 0.9 + R * 0.15, -R * 0.9 - (i % 3) * R * 0.05);
    c.stroke();
  }
  c.fillStyle = css(F.tone(hex('#B0703A'), F.p, 0.6));
  c.fillRect(-R * 0.12, -R * 0.02, R * 0.24, R * 0.12);
  c.restore();
}

// ---- L, 63.08 - 69.75: the growing walk ------------------------------------------------------------------------
const L_K = 0.8;
const L_T0 = 63.08;
const L_V = 190;
const L_X0 = 300;
const L_KEYS = [[L_T0, 0], [63.5, L_V], [68.4, L_V], [68.9, 0]] as const;
const gaitL = (t: number, spec: Spec) => gaitAt(t, {t0: L_T0, x0: L_X0, h: spec.h * L_K, heads: spec.heads, dir: 1,
  keys: L_KEYS, onBeat: true});
const FG_P = 2.0;
/** The near poles' layer x: he passes behind each and grows a half year (at about 65.4 and 66.9). */
const FG_POLES = [680, 1230];
/** Their scale: true size at their depth (half the road's distance from the camera). */
const FG_M = setM(L_K) * FG_P;
/** The minibus waits with its door where his walk ends (the door is 1.36 m ahead of its middle). */
const MINIBUS_X = 1190;

/** His age: 12, growing a half year while each near pole sweeps across his middle on screen (the
 *  poles cross him right to left, faster than he walks; the growth runs while the pole's middle
 *  covers his, a few frames, so no step shows at its edges). */
function ageAt(F: Frame, x: number, y: number): number {
  const sx = F.lcam(1).toScreen(x, y)[0];
  const c = 0.3 * 0.24 * FG_M;
  let a = 12;
  for (const X of FG_POLES) a += 0.5 * smooth(clamp((sx - F.lcam(FG_P).toScreen(X, y)[0] + c) / (2 * c)));
  return a;
}
/** The same light for a stretch of frames (the set caches key on the light). */
const q = (w: number, n = 32) => Math.round(w * n) / n;

function camL(t: number): number {
  const x = gaitL(t, hero(12, {costume: 'school'})).x;
  return 260 + 300 * Math.log1p(Math.exp((x + 140 - 260) / 300));
}

export function leavingShot(F: Frame): void {
  const t = F.t;
  // sunrise, the low sun behind the camera warming the white walls
  const w = q(0.3 + 0.35 * smooth(F.seg(63.08, 69.75)));
  F.light = {...mixLight(LIGHTS.sunrise, LIGHTS.morning, w), front: lerp(0.58, 0.64, w)};
  world(F, {hor: 470, g: 380, season: 'summer', wind: 0.3});
  const cx = camL(t);
  F.cam = new Cam(cx, 560, 1);
  const set = roadSet(F, {k: L_K, gate: 120, smoke: 0.7, mist: 0.6, rowP: 0.22});
  const yR = set.yRoad;
  F.layer(1, () => {
    // the minibus comes up the road behind him (in frame from about 65.3), stops ahead and waits
    // with its door open; it pulls away after he is in
    const mv = stopGo(t, {x: MINIBUS_X, tArrive: 67.8, tLeave: 69.5, v: 900, dir: 1});
    const ba = bus(F, mv.x, yR - 40, mv, {kind: 'minibus', m: setM(L_K),
      door: smooth(F.seg(67.95, 68.35)) * (1 - smooth(F.seg(69.15, 69.45))), settle: t - 67.8, luggage: true, seed: 5});
    // Grandma at her gate, waving after him
    const gw = smooth(F.seg(63.3, 63.7));
    person(F, GRANDMA, {x: 150, y: yR + 20, h: GRANDMA.h * L_K, yaw: 0.9,
      pose: over(idle(t, 2), wave(t, 'big'), gw), face: FACES.smile, t});
    // the dog runs alongside, stops at the village edge and sits
    const dKeys = [[L_T0, 0], [63.6, 260], [66.6, 230], [67.4, 0]] as const;
    const dd = distOf(t, L_T0, dKeys);
    dog(F, {x: L_X0 + 80 + dd, y: yR + 92, h: 110, facing: 1, act: t < 67.4 ? 'run' : 'sit', dist: dd, t, wag: 0.7,
      look: t > 67.4 ? 0.2 : 0});
    // the walk: older behind each near pole (the school clothes he arrives in at the county town)
    const g0 = gaitL(t, hero(12, {costume: 'school'}));
    const age = ageAt(F, g0.x, yR);
    const spec = hero(age, {costume: 'school'});
    const g = gaitL(t, spec);
    const climb = smooth(F.seg(68.9, 69.35));
    const yB = yR + 64 - climb * 0.38 * setM(L_K);
    // the bedroll tied on top of his school bag, the red washbasin in the near (left) hand
    const P = over(g.pose, {lS: 0.05, lA: 0.32, lE: 0.12, roll: 0.05, rA: 0.3});
    const draw = () => {
      const a = person(F, spec, {x: lerp(g.x, ba.step[0], climb), y: yB, h: spec.h * L_K,
        yaw: lerp(Math.PI / 2, Math.PI * 0.9, climb), pose: P, face: FACES.determined, sway: g.sway, t});
      washbasin(F, [a.hands[0][0], a.hands[0][1] + a.R * 0.15], a.R * 0.62, 0.15);
      bedroll(F, [a.back[0] - a.R * 0.15, a.back[1] - a.R * 0.75], a.R * 0.8, 0.05);
    };
    if (climb > 0.6) {
      F.ctx.save();
      F.ctx.beginPath();
      F.ctx.rect(ba.door.x, ba.door.y, ba.door.w, ba.door.h + 0.6 * setM(L_K));
      F.ctx.clip();
      draw();
      F.ctx.restore();
    } else draw();
  });
  // the near poles he passes behind: concrete, out of focus, a cable down the first
  F.layer(FG_P, () => {
    for (const X of FG_POLES) {
      nearPole(F, X, groundY(F, FG_P) + 30, {m: FG_M, seed: X, h: 9, haze: 0.12, soft: 2.5, downWire: X === 680,
        notice: X !== 680});
    }
  });
}

// ---- M, 69.75 - 71.45: the minibus into the haze ----------------------------------------------------------------
export function wideBusShot(F: Frame): void {
  const t = F.t;
  F.light = mixLight(LIGHTS.sunrise, LIGHTS.morning, 0.55);
  world(F, {hor: 520, g: 300, season: 'summer', wind: 0.3});
  F.cam = new Cam(960, 540, 1);
  sky(F);
  clouds(F, {p: 0.05, kind: 'stratus', n: 5, y0: 380, y1: 470, seed: 61});
  range(F, 0.09, {height: 160, seed: 2, mist: 0.8});
  hills(F, 0.2, {height: 60, seed: 5, trees: 0.6});
  paddies(F, {p0: 0.2, p1: 1.4, seed: 21, mist: 0.9, flood: 0.3});
  mist(F, 0.4, {h: 70, alpha: 0.7, seed: 4});
  const pr = 0.55;
  village(F, pr, {seed: 31, x0: -400, x1: 520, density: 0.9, trees: 0.9, size: 1.2});
  F.layer(pr, () => {
    const y = groundY(F, pr);
    const u = t - 69.75;
    const mv = {x: 760 + u * 260 + 60 * u * u, v: 260 + 120 * u, a: 120};
    bus(F, mv.x, y + 4, mv, {kind: 'minibus', m: setM(L_K) * pr * 0.55, dust: 1, seed: 5});
    dog(F, {x: 560, y: y + 8, h: 30, facing: 1, act: 'sit', t, look: 0.2});
  });
  mist(F, 0.6, {h: 80, alpha: 0.6, seed: 7, x0: 1100, x1: 2600});
}
