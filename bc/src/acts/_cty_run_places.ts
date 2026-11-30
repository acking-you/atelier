/**
 * The run back's places (a5_run; runShot in _cty_run.ts composes them), their light, and the three
 * things passing close to the lens whose edges carry the wipes:
 *
 *   0  T0     - 280.86  the overpass at night, the wet street at the stairs' foot, a lamp post
 *   1  280.86 - 283.08  the campus ginkgo avenue, dusk going gold     (in behind a ginkgo trunk)
 *   2  283.08 - 285.31  the school in the afternoon, the papers flying back into its windows
 *                       (left behind by the green train sweeping across close to the lens)
 *   3  285.31 - 288.36  the village road in the morning: a5_field's first picture at 288.36
 *                       (in behind a concrete pole)
 *
 * Every place after the overpass is drawn with the set camera of _cty_run_path.ts (one world x with
 * the runners) in two passes: 'back' (the sky, far buildings or hills, a middle row of trees, houses
 * or a wall, the road under the feet) and 'front' (in front of the runners: trunks, weeds and grass
 * streaming past at 1.3 to 1.6). Repeated things are laid out by a hash of their index along the
 * ground, so a frame draws the same in any order.
 */
import {Frame} from '../kit/frame';
import {LIGHTS, Light, lightPath, mixLight} from '../kit/light';
import {H, RGB, W, clamp, css, hex, mix, rnd, shade} from '../kit/core';
import {railing, road, streetLamp} from '../kit/sets/build';
import {nightStreet} from '../kit/sets/city';
import {dormBlock, libraryHall, teachingBlock} from '../kit/sets/campus';
import {flagpole, teachingBuilding} from '../kit/sets/school';
import {nearPole, poleCable, villageHouse, villageRoad} from '../kit/sets/village';
import {greenTrain} from '../kit/sets/vehicles';
import {glowAt} from '../kit/sets/paint';
import {
  bush, clouds, fallen, grass, ground, groundY, grove, hills, leaves, mist, paddies, papers, range, sky, tree, village, world,
} from '../kit/world';
import {WET_NIGHT} from './_cty_common';
import {OP_X0, overpassWorld} from './_cty_overpass';
import {layerY} from './_vil_kit';
import {BAR, M, STREET_Y, SM, crossX, runCam, runCrossX, setCam, setSX, setX} from './_cty_run_path';

export type Pass = 'back' | 'front';

// ---- the light --------------------------------------------------------------------------------------
const DUSK: Light = {...mixLight(LIGHTS.dusk, LIGHTS.golden, 0.3), sunX: 0.74};
const GOLD: Light = {...LIGHTS.golden, sunX: 0.68};
const AFTERNOON: Light = {...LIGHTS.afternoon, sunX: 0.58};
/** a5_field's P light (the village road at 288.36). */
const MORNING: Light = {...mixLight(LIGHTS.morning, LIGHTS.sunrise, 0.6), sunX: 0.2};

/** Place i's light at t (the campus goes from dusk to gold while we are in it). */
export function lightOf(i: number, t: number): Light {
  if (i === 0) return WET_NIGHT;
  if (i === 1) return lightPath(t, [[BAR[0] - 0.3, DUSK], [BAR[1] - 0.2, GOLD]]);
  if (i === 2) return AFTERNOON;
  return MORNING;
}

// ---- helpers ------------------------------------------------------------------------------------------
/** Call fn(x, k) for things about every period layer units (each moved by its own hash) in view. */
function tiles(F: Frame, period: number, seed: number, fn: (x: number, k: number) => void, margin = 600, jit = 0.35): void {
  const [vl, , vr] = F.view(F.p, margin);
  for (let k = Math.floor(vl / period) - 1; k <= Math.ceil(vr / period) + 1; k++) {
    fn(k * period + (rnd(k, seed) - 0.5) * 2 * jit * period, k);
  }
}

/** The road at parallax 1 under the runners' feet (a5_field's road line: groundY(1) - 30). */
function pavement(F: Frame, kind: 'concrete' | 'tiles', base: string): void {
  F.layer(1, () => {
    const [vl, , vr] = F.view(1, 80);
    const y = groundY(F, 1);
    road(F, F.ctx, vl, vr, y - 30, y + 400, {kind, m: SM, wet: 0, base: hex(base), lines: false});
  });
}

/** A tree trunk near the camera, its crown above the frame: tapered, leaning a little, the side toward
 *  the sun lit, bark marks (ginkgo: dark furrows; plane: pale patches). In the current layer. */
function nearTrunk(F: Frame, x: number, yG: number, w: number, seed: number, bark: 'ginkgo' | 'plane'): void {
  const c = F.ctx;
  const p = F.p;
  const [, vt] = F.view(p, 60);
  const h = yG - vt;
  const lean = (rnd(seed, 3) - 0.5) * 0.05;
  const base = hex(bark === 'ginkgo' ? '#7A6A5C' : '#8C8A72');
  const sunR = F.light.sunX > 0.5;
  // toned as at the focal plane with a light push toward the ink (the kit's own push for layers in
  // front of it would make the trunk darker than the runners)
  const tone = (col: RGB, lit: number) => mix(F.tone(col, 1, lit), F.light.line, 0.12);
  const g = c.createLinearGradient(x - w, 0, x + w, 0);
  g.addColorStop(0, css(tone(base, sunR ? 0.32 : 0.85)));
  g.addColorStop(0.55, css(tone(base, 0.52)));
  g.addColorStop(1, css(tone(base, sunR ? 0.85 : 0.32)));
  c.fillStyle = g;
  c.beginPath();
  c.moveTo(x - w * 1.3, yG);
  c.quadraticCurveTo(x - w * 0.98, yG - h * 0.06, x - w * 0.92 + lean * h * 0.5, yG - h * 0.5);
  c.lineTo(x - w * 0.82 + lean * h, yG - h);
  c.lineTo(x + w * 0.82 + lean * h, yG - h);
  c.lineTo(x + w * 0.92 + lean * h * 0.5, yG - h * 0.5);
  c.quadraticCurveTo(x + w * 0.98, yG - h * 0.06, x + w * 1.3, yG);
  c.closePath();
  c.fill();
  for (let i = 0; i < 12; i++) {
    const u = rnd(seed * 17 + i, 4);
    const yy = yG - h * (0.04 + 0.9 * u);
    const xx = x - w * 0.7 + lean * (yG - yy) + w * 1.3 * rnd(seed * 17 + i, 5);
    if (bark === 'ginkgo') {
      c.fillStyle = css(tone(hex('#4A3E36'), 0.3), 0.3);
      c.fillRect(xx, yy, w * 0.1, h * (0.02 + 0.03 * rnd(seed * 17 + i, 6)));
    } else {
      c.fillStyle = css(tone(hex(i % 3 ? '#C9C6A8' : '#6E7258'), 0.6), 0.5);
      c.beginPath();
      c.ellipse(xx, yy, w * (0.18 + 0.2 * rnd(seed * 17 + i, 7)), w * (0.3 + 0.4 * rnd(seed * 17 + i, 8)), 0, 0, Math.PI * 2);
      c.fill();
    }
  }
}

// ---- 0: the overpass and the night street ------------------------------------------------------------
function night(F: Frame, t: number, pass: Pass): void {
  F.cam = runCam(t);
  if (pass === 'front') {
    // a lamp post on the near kerb passes the lens as they reach the street
    F.layer(1.4, () => streetLamp(F, F.ctx, runCrossX(279.95, 1.4), layerY(F, 1.4, 1150), {m: M * 1.4, h: 7, dir: 1}));
    return;
  }
  overpassWorld(F, t, {near: false, bokeh: 0, wind: 0.5, glow: 1.6}, false);
  F.layer(1, () => {
    const [vl, , vr] = F.view(1, 60);
    if (vl < OP_X0 - 900) {
      nightStreet(F, vl, Math.min(vr, OP_X0 - 880), STREET_Y - 45, STREET_Y + 700, {m: M, wet: 0.8, seed: 5, lampGap: 16});
    }
  });
}

// ---- 1: the ginkgo avenue at dusk ----------------------------------------------------------------------
function campus(F: Frame, t: number, pass: Pass): void {
  F.cam = setCam(t);
  world(F, {hor: 470, g: 380, season: 'autumn', wind: 0.55, windDir: 1});
  if (pass === 'front') {
    // the avenue's near row (trunks, their crowns above the frame) and the grass by the lens
    F.layer(1.36, () => {
      const y = groundY(F, 1.36);
      tiles(F, 7.5 * SM * 1.36, 23, (x, k) => nearTrunk(F, x, y, 0.2 * SM * 1.36 * (0.85 + 0.3 * rnd(k, 24)), k, 'ginkgo'),
        400, 0.3);
    });
    F.layer(1.6, () => {
      const [vl, , vr] = F.view(1.6, 100);
      grass(F, vl, vr, layerY(F, 1.6, 985), {h: 0.32 * SM * 1.6, density: 0.65, seed: 8, season: 'autumn'});
    });
    return;
  }
  sky(F);
  clouds(F, {p: 0.04, kind: 'stratus', n: 5, y0: 260, y1: 430, seed: 92});
  // the campus behind the trees: teaching blocks, a dorm, the library
  F.layer(0.2, () => tiles(F, 1700, 43, (x, k) => {
    const y = groundY(F, 0.2);
    const m = 0.2 * SM * 0.5;
    const q = ((k % 3) + 3) % 3;
    if (q === 0) teachingBlock(F, x, y, {m, seed: 3 + (k & 3), floors: 6, bays: 9, lit: 0.25});
    else if (q === 1) dormBlock(F, x, y, {m, seed: 6 + (k & 3), floors: 7, bays: 7, lit: 0.3});
    else libraryHall(F, x, y, {m, seed: 9, lit: 0.3});
  }, 900, 0.2));
  grove(F, 0.27, {p1: 0.42, kinds: ['ginkgo', 'camphor', 'ginkgo'], h: [1300, 2000], density: 0.7, seed: 12, gold: 0.9});
  ground(F, 0.27, 1, {col: hex('#A89A62')});
  // the avenue's far row, its crowns a gold ceiling over the frame
  F.layer(0.5, () => {
    const y = groundY(F, 0.5);
    tiles(F, 7.5 * SM * 0.5, 11, (x, k) => {
      const h = (11.5 + 3 * rnd(k, 12)) * SM * 0.5;
      tree(F, x, y + 4, {kind: 'ginkgo', h, seed: (k & 7) + 11, gold: 1});
      leaves(F, {kind: 'ginkgo', n: 6, from: [x - 0.3 * h, y - 0.8 * h, x + 0.3 * h, y - 0.4 * h], ground: y + 8,
        size: 9, fall: 4, seed: 900 + k});
    }, 900, 0.3);
  });
  pavement(F, 'tiles', '#C8BCA8');
  F.layer(1, () => {
    const x0 = setX(BAR[1] + 0.4) - 2400;
    const x1 = setX(BAR[0] - 0.6) + 2400;
    fallen(F, {p0: 0.92, p1: 1.25, x0, x1, n: Math.round((x1 - x0) / 9), kind: 'ginkgo', size: 0.12 * SM, seed: 7});
    const [vl, , vr] = F.view(1, 100);
    const y = groundY(F, 1);
    leaves(F, {kind: 'ginkgo', n: 22, from: [vl, y - 9 * SM, vr, y - 5 * SM], ground: y + 10, size: 0.13 * SM, fall: 4.5,
      seed: 3});
  });
}

// ---- 2: the school in the afternoon --------------------------------------------------------------------
const SCHOOL_P = 0.4;
const SCHOOL_M = SM * SCHOOL_P * 0.55;
const SCHOOL_GAP = 2300;
const SCHOOL_W = (12 * 3.6 + 4.4) * SCHOOL_M; // teachingBuilding's width with 12 bays
const WALL_P = 0.65;
/** The flock's clock runs this much faster than the song's, so its whole way back fits in the bar. */
const FLOCK_K = 3.4;
const FLOCK_IN = 285.0; // every sheet is back in its window by then (song time)
function school(F: Frame, t: number, pass: Pass): void {
  F.cam = setCam(t);
  const W0 = {hor: 470, g: 380, season: 'summer', wind: 0.3, windDir: 1} as const;
  world(F, W0);
  if (pass === 'front') {
    // low shrubs by the kerb and its weeds, streaming past
    F.layer(1.45, () => {
      const y = groundY(F, 1.45);
      tiles(F, 1700, 57, (x, k) => {
        if (rnd(k, 58) < 0.55) return;
        bush(F, x, y, {w: (1.2 + 0.7 * rnd(k, 59)) * SM * 1.45, h: (0.34 + 0.12 * rnd(k, 60)) * SM * 1.45, seed: k & 15,
          lit: 0.8});
      }, 500, 0.3);
    });
    F.layer(1.55, () => {
      const [vl, , vr] = F.view(1.55, 100);
      grass(F, vl, vr, layerY(F, 1.55, 990), {h: 0.3 * SM * 1.55, density: 0.45, seed: 19, flowers: 0.15});
    });
    return;
  }
  sky(F);
  clouds(F, {p: 0.04, kind: 'cumulus', n: 4, y0: 220, y1: 380, seed: 94});
  F.layer(0.15, () => hills(F, 0.15, {height: 70, seed: 14, trees: 0.7}));
  grove(F, 0.22, {p1: 0.3, kinds: ['broadleaf', 'camphor', 'poplar'], h: [900, 1400], density: 0.5, seed: 15});
  ground(F, 0.22, 1, {col: hex('#BDB7A8')});
  // the teaching buildings; the one in the middle of the frame at 284.3 takes the flock back in
  const kIn = Math.round((crossX(284.3, SCHOOL_P) + 1100 - SCHOOL_W / 2) / SCHOOL_GAP);
  let from: Array<[number, number]> = [];
  let at = 0;
  F.layer(SCHOOL_P, () => tiles(F, SCHOOL_GAP, 52, (x, k) => {
    const y = groundY(F, SCHOOL_P);
    const s = teachingBuilding(F, x - 1100, y, {m: SCHOOL_M, floors: 4, bays: 12, seed: 2 + (k & 1)});
    if (k % 2 === 0) flagpole(F, x + 1050, y, {m: SCHOOL_M, h: 14, wind: 0.5});
    if (k !== kIn) return;
    from = s.windows.flat().map((r) => [r.x + r.w * 0.5, r.y + r.h * 0.5] as [number, number]);
    at = x - 1100 + SCHOOL_W * 0.6;
  }, 1600, 0.04));
  if (from.length) {
    // the film running back: the flock comes down out of the sky and every sheet goes back in at its
    // window (drawn on its own faster clock: the kit's flock takes about six seconds to come home)
    const tw = FLOCK_IN - (FLOCK_IN + 0.05 - t) * FLOCK_K;
    F.sub((G) => {
      G.cam = setCam(t);
      world(G, W0);
      G.light = lightOf(2, t);
      G.layer(SCHOOL_P, () => papers(G, {t0: FLOCK_IN - 1.1, from, n: 190, spread: 1.1, reverse: true, size: 30, seed: 5,
        to: [at + 500, groundY(G, SCHOOL_P) - 1700]}));
    }, tw);
  }
  // the school's boundary wall: a rendered base with iron railings on it
  F.layer(WALL_P, () => {
    const c = F.ctx;
    const [vl, , vr] = F.view(WALL_P, 200);
    const y = groundY(F, WALL_P) + 4;
    const m = SM * WALL_P;
    c.fillStyle = css(F.tone(hex('#D8CFBE'), WALL_P, 0.75));
    c.fillRect(vl, y - 0.7 * m, vr - vl, 0.7 * m + 4);
    c.fillStyle = css(F.tone(hex('#A99E8A'), WALL_P, 0.5));
    c.fillRect(vl, y - 0.76 * m, vr - vl, 0.08 * m);
    railing(F, c, vl, vr, y - 2.0 * m, 1.26 * m, hex('#3F5A6E'), {m, gap: 0.16 * m, seed: 3});
    tiles(F, 3.2 * m, 61, (x) => {
      c.fillStyle = css(F.tone(hex('#C9BFAE'), WALL_P, 0.7));
      c.fillRect(x - 0.22 * m, y - 2.2 * m, 0.44 * m, 2.2 * m);
      c.fillStyle = css(F.tone(hex('#9C917E'), WALL_P, 0.4));
      c.fillRect(x + 0.1 * m, y - 2.2 * m, 0.12 * m, 2.2 * m);
    }, 200, 0.06);
  });
  // a verge of grass before the pavement
  F.layer(0.8, () => {
    const [vl, , vr] = F.view(0.8, 100);
    grass(F, vl, vr, groundY(F, 0.8), {h: 0.3 * SM * 0.8, density: 0.6, seed: 18});
  });
  pavement(F, 'concrete', '#C4BEB2');
}

// ---- 3: the village road in the morning (a5_field's P shot: the same layers and seeds) ----------------
const P_TURN_X = -880 - 520 * (289.4 - 288.36); // a5_field: where the Boy turns onto the ridge path
function villageMorning(F: Frame, t: number, pass: Pass): void {
  F.cam = setCam(t);
  world(F, {hor: 470, g: 380, season: 'summer', wind: 0.35, windDir: 1});
  if (pass === 'back') {
    sky(F);
    clouds(F, {p: 0.04, kind: 'stratus', n: 5, y0: 330, y1: 440, seed: 71});
    range(F, 0.09, {height: 200, seed: 6, mist: 0.75});
    hills(F, 0.2, {height: 70, seed: 7, trees: 0.7});
    village(F, 0.28, {seed: 3, x0: 1200, x1: 4000, density: 0.6, trees: 0.8});
    paddies(F, {p0: 0.25, p1: 0.97, seed: 9, mist: 0.7, flood: 0.3, path: {X: P_TURN_X, w: 64, bend: 60}});
    mist(F, 0.34, {h: 50, alpha: 0.5, seed: 6});
    const pm = 0.45;
    F.layer(pm, () => {
      const y = groundY(F, pm);
      tree(F, 900, y + 6, {kind: 'camphor', h: 300, seed: 4});
      villageHouse(F, 1080, y, {m: SM * pm, seed: 14, floors: 2, depth: 0});
      villageHouse(F, 1750, y, {m: SM * pm, seed: 8, floors: 1, depth: 0});
      tree(F, 2250, y + 6, {kind: 'broadleaf', h: 240, seed: 5});
      // further back along the road (off the frame to the right by 288.36)
      villageHouse(F, 2750, y, {m: SM * pm, seed: 21, floors: 2, depth: 0});
      tree(F, 3480, y + 6, {kind: 'camphor', h: 280, seed: 9});
      villageHouse(F, 3760, y, {m: SM * pm, seed: 5, floors: 1, depth: 0});
    });
    F.layer(0.9, () => {
      const y = groundY(F, 0.9);
      const m = SM * 0.9;
      const xs = [-2600, -1500, -380, 760, 1880, 3010, 4150];
      const at = xs.map((x, i) => nearPole(F, x, y, {m, seed: 40 + i, h: 8.4, haze: 0.07, notice: i % 2 === 0}));
      poleCable(F, at.map((f) => f(3.85)), m);
    });
    const yR = groundY(F, 1);
    F.layer(1, () => villageRoad(F, -9000, 9000, yR - 30, yR + 400, {seed: 7, wet: 0.2, m: SM}));
    return;
  }
  F.layer(1.3, () => grass(F, -9000, 9000, layerY(F, 1.3, 975), {h: 70, density: 0.8, seed: 12, flowers: 0.3}));
  // clumps of tall weeds at the road's edge, nearer still (off the frame to the right by 288.36)
  F.layer(1.5, () => {
    const y = layerY(F, 1.5, 985);
    for (const [x, k] of [[1150, 0], [2650, 1], [3700, 2], [4900, 3]] as const) {
      const w = (0.9 + 0.6 * rnd(k, 61)) * SM * 1.5;
      grass(F, x - w / 2, x + w / 2, y, {h: (0.55 + 0.2 * rnd(k, 62)) * SM * 1.5, density: 1.1, seed: 50 + k, flowers: 0.4});
    }
  });
}

/** Place i at t, one pass: its light, world and camera, and the layers of that pass. */
export function place(F: Frame, i: number, t: number, pass: Pass): void {
  F.light = lightOf(i, t);
  if (i === 0) night(F, t, pass);
  else if (i === 1) campus(F, t, pass);
  else if (i === 2) school(F, t, pass);
  else villageMorning(F, t, pass);
  F.light = lightOf(i, t);
}

// ---- the things that carry the wipes ------------------------------------------------------------------
const TRUNK_P = 3.0;
const POLE_P = 2.0;
const TRAIN_P = 1.3;
const TRAIN_M = SM * TRAIN_P;
const TRAIN_V = 7000; // its own speed, layer units/s: it covers the frame for about half a second
const CAR = 25.5 * TRAIN_M; // one carriage
/** The rail in the train's layer: low enough that the carriage covers the whole picture band. */
const TRAIN_RAIL = 1247;
/** The wipe's edge is this far inside the carriage from its tail (clear of the speed blur). */
const TAIL_IN = 120;
/** The train's front in its layer at t: the edge crosses the middle of the frame on BAR[1]. */
const trainFront = (t: number): number => crossX(BAR[1], TRAIN_P) - TAIL_IN + CAR + TRAIN_V * (t - BAR[1]);

/** Screen x of wipe k's edge at t (the new place is drawn left of it). */
export function wipeEdge(k: number, t: number): number {
  if (k === 0) return setSX(crossX(BAR[0], TRUNK_P), TRUNK_P, t);
  if (k === 2) return setSX(crossX(BAR[2], POLE_P), POLE_P, t);
  return setSX(trainFront(t) - CAR, TRAIN_P, t) + TAIL_IN;
}

/** The time near BAR[k] when wipe k's edge is at screen x sx (the edges only move right). */
function edgeTime(k: number, sx: number): number {
  let a = BAR[k] - 2;
  let b = BAR[k] + 2;
  for (let n = 0; n < 40; n++) {
    const m = (a + b) / 2;
    if (wipeEdge(k, m) < sx) a = m;
    else b = m;
  }
  return (a + b) / 2;
}
/** When wipe k is on: from its carrier coming in on the left (the carriage's front for the train) to
 *  it leaving on the right. */
export const WIPE_SPAN: ReadonlyArray<readonly [number, number]> = [0, 1, 2].map((k) =>
  [edgeTime(k, k === 1 ? -CAR - 400 : -300), edgeTime(k, W + 300)] as const);

/** The train's tail uncovers the school across the whole frame in about eight frames: for
 *  tools/pops.mjs that sweep is a cut (declared at three points along it, each covering three frames). */
export const TRAIN_SWEEP: number[] = [200, 1000, 1800].map((sx) => edgeTime(1, sx));

/** The ginkgo trunk right by the lens, between the night and the campus (screen px, out of focus). */
function lensTrunk(F: Frame, t: number): void {
  const c = F.ctx;
  const x = wipeEdge(0, t);
  const L = mixLight(lightOf(0, t), lightOf(1, t), 0.65);
  const bark = mix(shade(hex('#4E4038'), -0.1), L.shade, 0.2);
  const w = 0.3 * SM * TRUNK_P;
  F.screen(() => {
    const g = c.createLinearGradient(x - w / 2 - 50, 0, x + w / 2 + 50, 0);
    g.addColorStop(0, css(bark, 0));
    g.addColorStop(0.16, css(shade(bark, -0.03), 1));
    g.addColorStop(0.66, css(bark, 1));
    g.addColorStop(0.84, css(mix(bark, L.rim, 0.28), 1));
    g.addColorStop(1, css(bark, 0));
    c.fillStyle = g;
    c.fillRect(x - w / 2 - 50, 0, w + 100, H);
    c.save();
    c.filter = 'blur(6px)';
    for (let k = 0; k < 8; k++) {
      c.fillStyle = css(shade(bark, -0.07), 0.5);
      c.fillRect(x + (rnd(k, 101) - 0.5) * w * 0.7, 0, 5 + 9 * rnd(k, 102), H);
    }
    c.restore();
    // its low branch: gold leaves out of focus over the top of the frame
    for (let k = 0; k < 18; k++) {
      glowAt(c, x + (rnd(k, 96) - 0.3) * 560, 110 + 230 * rnd(k, 97), 40 + 45 * rnd(k, 98), hex('#F2B92E'), 0.5);
    }
  });
}

/** The green train at time tj (one carriage), lit from behind the camera so that its green and its
 *  cream band read, warm at first and the school's afternoon as its tail goes by at t. */
function trainAt(F: Frame, tj: number, t: number): void {
  F.cam = setCam(tj);
  world(F, {hor: 470, g: 380, season: 'summer'});
  const L = mixLight(lightOf(1, t), lightOf(2, t), 0.35 + 0.65 * clamp((wipeEdge(1, t) + 200) / (W + 400)));
  F.light = {...L, front: 0.8, sunX: 0.3};
  F.layer(TRAIN_P, () => {
    greenTrain(F, trainFront(tj), TRAIN_RAIL, {m: TRAIN_M, cars: 1, loco: false, speed: TRAIN_V, passengers: 0.45, lit: 0,
      seed: 4});
  });
}

/** The train blurred by its speed: ten exposures over half the frame's time, summed. */
function train(F: Frame, t: number): void {
  const N = 10;
  F.sub((G) => {
    for (let j = 0; j < N; j++) {
      const tj = t - j / N / 60;
      G.sub((S) => trainAt(S, tj, t), tj, {alpha: 1 / N, mode: 'lighter'});
    }
  }, t);
}

/** The village pole right by the lens, between the school and the village. */
function lensPole(F: Frame, t: number): void {
  F.cam = setCam(t);
  world(F, {hor: 470, g: 380, season: 'summer'});
  F.light = mixLight(lightOf(2, t), lightOf(3, t), 0.5);
  F.layer(POLE_P, () => {
    nearPole(F, crossX(BAR[2], POLE_P), groundY(F, POLE_P), {m: SM * POLE_P, seed: 44, h: 9, haze: 0.03, soft: 6});
  });
}

/** Wipe k's carrier, drawn over everything: the trunk, the train, the pole. */
export function carrier(F: Frame, k: number, t: number): void {
  if (k === 0) lensTrunk(F, t);
  else if (k === 1) train(F, t);
  else lensPole(F, t);
}
