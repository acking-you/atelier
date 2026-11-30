/**
 * The run back (278.083 to 288.36), the last chorus's hit: the helper of a5_run.
 *
 * One continuous move to the left. On the hit the Boy (bareheaded now, laughing) turns and runs; the
 * Man follows a beat later with the hat in his hand. They bound down the overpass's left stairs to
 * the street, and from there the road runs back through the film's places, each wiped in behind a
 * near post whipping across the lens (the wipe's edge rides the post), the light running back through
 * the day:
 *
 *   278.083  the overpass, night after rain (the wide: the Man right, the Boy left launching)
 *   280.302  the subway steps at dusk (where the campus part ended)
 *   281.552  the ginkgo avenue, dusk going gold, leaves falling
 *   282.802  the railway in golden light, the green train going by
 *   284.052  the school in the afternoon, the papers flying back into its windows
 *   285.302  the town street at noon
 *   286.552  the village road in the morning: both running left, the Boy well ahead, the Man behind
 *            with the hat (a5_field takes over at 288.36, closer, the same road and light)
 *
 * The runners and every place share one world x (the ground at the layer of parallax 1 moves with
 * the feet); the places' grounds sit at the runners' screen height.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, lightPath, mixLight} from '../kit/light';
import {CX, Pt, RGB, W, clamp, css, hex, lerp, mix, rnd, smoother} from '../kit/core';
import {FACES, blendFace, gaitAt, over, person} from '../kit/people';
import {speedLines} from '../kit/fx';
import {road, pole, streetLamp, wires} from '../kit/sets/build';
import {nightStreet, skyline} from '../kit/sets/city';
import {subwayEntrance} from '../kit/sets/station';
import {campusGate} from '../kit/sets/campus';
import {teachingBuilding} from '../kit/sets/school';
import {townStreet} from '../kit/sets/town';
import {villageHouse, villageRoad} from '../kit/sets/village';
import {greenTrain} from '../kit/sets/vehicles';
import {clouds, fallen, grass, groundY, hills, leaves, mist, paddies, papers, range, sky, tree, village, world} from '../kit/world';
import {glowAt} from '../kit/sets/paint';
import {BOY_BARE, BOY_M, MAN_DESK, MAN_M, WET_NIGHT, hatAt, win} from './_cty_common';
import {BOY_X, DECK_Y, OP_X0, overpassWorld} from './_cty_overpass';

const M = 100;
const T0 = 278.083;
const T1 = 288.36;
/** When each place has fully come in (the centre of its wipe); place 0 is the overpass. */
const AT = [T0, 280.302, 281.552, 282.802, 284.052, 285.302, 286.552];
const WIPE = 0.55;
const STREET_Y = DECK_Y + 600;
const GY = 850; // the places' ground at parallax 1 (world hor 470 + g 380)

// ---- the runners --------------------------------------------------------------------------------
const BOY_X0 = BOY_X - 82; // two paces back, where a4_city left him
const MAN_X0 = BOY_X + 74;
const boyRun = {t0: T0, x0: BOY_X0, h: BOY_M * M, heads: BOY_BARE.heads, dir: -1, onBeat: true,
  keys: [[T0, 0], [278.3, 300], [278.75, 560], [280.6, 560], [281.6, 432], [T1, 432]] as Array<[number, number]>};
const manRun = {t0: 278.36, x0: MAN_X0, h: MAN_M * M, heads: MAN_DESK.heads, dir: -1, onBeat: true,
  keys: [[278.36, 0], [278.7, 330], [279.2, 560], [281.0, 560], [281.9, 415], [T1, 405]] as Array<[number, number]>};

/** The ground under x in the overpass world: the deck, the left stairs, the street below. */
const groundAt = (x: number): number => (x >= OP_X0 ? DECK_Y : DECK_Y + Math.min(600, ((OP_X0 - x) / 900) * 600));

interface Runner {x: number; y: number; gait: ReturnType<typeof gaitAt>}
function runner(t: number, o: typeof boyRun): Runner {
  const g = gaitAt(Math.max(t, o.t0), o);
  return {x: g.x, y: groundAt(g.x), gait: g};
}

/** The camera: wide on the hit, then in on the runners (the Man about 340 px tall, both in frame with
 *  the gap between them) as they reach the street; at the end the framing of a5_field's opening (the
 *  Man at screen x 1260 with his feet at y 910, the Boy far ahead on the left). */
export const RUN_ZOOM = 1.9;
function camAt(t: number): {x: number; gy: number; zoom: number; off: number} {
  const b = runner(t, boyRun);
  const m = runner(t, manRun);
  const k = smoother(clamp((t - 278.45) / 1.25));
  const zoom = 0.74 * Math.pow(RUN_ZOOM / 0.74, k);
  // the pair's middle sits at screen x 820 once in close (the Boy's lead room on the left)
  const x = (b.x + m.x) / 2 + lerp(60, 140 / zoom, k);
  return {x, gy: (b.y + m.y) / 2, zoom, off: lerp(190, 370 / RUN_ZOOM, k)};
}

// ---- the places ------------------------------------------------------------------------------------
const LIGHT_AT: Light[] = [
  WET_NIGHT,
  {...LIGHTS.dusk, sunX: 0.75},
  {...mixLight(LIGHTS.dusk, LIGHTS.golden, 0.55), sunX: 0.7},
  {...LIGHTS.golden, sunX: 0.62},
  {...LIGHTS.afternoon, sunX: 0.55},
  {...LIGHTS.noon, sunX: 0.5},
  {...mixLight(LIGHTS.morning, LIGHTS.sunrise, 0.6), sunX: 0.2},
];

/** The x of layer p's camera at the middle of place i: sets are placed relative to it. */
function midX(i: number, p: number): number {
  const tc = i + 1 < AT.length ? (AT[i] + AT[i + 1]) / 2 : (AT[i] + T1) / 2;
  return CX + (camAt(tc).x - CX) * p;
}

/** Place i's whole picture for the camera at t (its own light, sky, layers and ground). */
function place(F: Frame, i: number, t: number): void {
  const cam = camAt(t);
  F.light = LIGHT_AT[i];
  if (i === 0) {
    F.cam = Cam.at(cam.x, cam.gy - cam.off, cam.zoom);
    overpassWorld(F, t, {near: false, bokeh: 0, wind: 0.5, glow: 1.6}, false);
    // the street at the stairs' foot, going on to the left
    F.layer(1, () => {
      const [vl, , vr] = F.view(1, 60);
      if (vl < OP_X0 - 900) nightStreet(F, vl, Math.min(vr, OP_X0 - 880), STREET_Y - 45, STREET_Y + 700, {m: M, wet: 0.8, seed: 5, lampGap: 16});
    });
    return;
  }
  F.cam = Cam.at(cam.x, GY - cam.off, cam.zoom);
  const c = F.ctx;
  const yp = (p: number) => groundY(F, p);
  const ground = (kind: 'asphalt' | 'earth' | 'concrete' | 'tiles', wet = 0, base?: RGB) =>
    F.layer(1, () => {
      const [vl, , vr] = F.view(1, 80);
      road(F, c, vl, vr, GY - 24, GY + 600, {kind, m: M, wet, base, lines: false});
    });
  if (i === 1) {
    // the subway steps at dusk, the towers coming on
    world(F, {hor: 470, g: 380, season: 'autumn', wind: 0.4});
    sky(F);
    clouds(F, {p: 0.04, kind: 'stratus', n: 5, y0: 280, y1: 430, seed: 91});
    F.layer(0.16, () => skyline(F, midX(i, 0.16) - 2400, midX(i, 0.16) + 2400, yp(0.16), {m: 16, seed: 91, floors: 26, lit: 0.3, warm: 0.7, kind: 'glass', gap: 4}));
    F.layer(0.38, () => skyline(F, midX(i, 0.38) - 2000, midX(i, 0.38) + 2000, yp(0.38), {m: 38, seed: 92, floors: 9, lit: 0.4, warm: 0.7, kind: 'grid', gap: 6}));
    F.layer(0.75, () => {
      const x = midX(i, 0.75) - 150;
      subwayEntrance(F, x, yp(0.75), {m: 75, seed: 3});
      for (const dx of [-900, 700]) streetLamp(F, c, x + dx, yp(0.75), {m: 75, h: 7, dir: 1});
    });
    ground('tiles', 0.2);
  } else if (i === 2) {
    // the ginkgo avenue: the campus gate down it, gold trees, gold leaves on the paving
    world(F, {hor: 470, g: 380, season: 'autumn', wind: 0.55, windDir: 1});
    sky(F);
    clouds(F, {p: 0.04, kind: 'cumulus', n: 4, y0: 260, y1: 420, seed: 92});
    F.layer(0.22, () => hills(F, 0.22, {height: 60, seed: 12}));
    F.layer(0.5, () => campusGate(F, midX(i, 0.5) - 260, yp(0.5), {m: 50, seed: 2}));
    F.layer(0.8, () => {
      const x0 = midX(i, 0.8);
      for (let k = -3; k <= 3; k++) tree(F, x0 + k * 520 + 60 * rnd(k, 93), yp(0.8), {kind: 'ginkgo', h: 720, seed: 30 + k, gold: 1});
      leaves(F, {kind: 'ginkgo', n: 60, from: [x0 - 1600, yp(0.8) - 700, x0 + 1600, yp(0.8) - 380], ground: yp(0.8) + 20, seed: 9});
    });
    ground('tiles', 0, hex('#C8BCA8'));
    F.layer(1, () => {
      const [vl, , vr] = F.view(1, 80);
      fallen(F, {p0: 0.95, p1: 1.4, x0: vl, x1: vr, n: 260, kind: 'ginkgo', seed: 7});
    });
  } else if (i === 3) {
    // the railway on its bank across the fields, the green train going by in the gold
    world(F, {hor: 470, g: 380, season: 'summer', wind: 0.4});
    sky(F);
    clouds(F, {p: 0.04, kind: 'cumulus', n: 5, y0: 250, y1: 420, seed: 93});
    range(F, 0.1, {height: 140, seed: 4, mist: 0.6});
    hills(F, 0.24, {height: 60, seed: 13, trees: 0.6});
    paddies(F, {p0: 0.3, p1: 0.62, seed: 21, mist: 0.4});
    F.layer(0.64, () => {
      const y = yp(0.64);
      const m = 64;
      const [vl, , vr] = F.view(0.64, 80);
      // the bank, the ballast, the sleepers and the two rails
      c.fillStyle = css(F.tone(hex('#8A7E66'), 0.64, 0.6));
      c.beginPath();
      c.moveTo(vl, y);
      c.lineTo(vl, y - 1.1 * m);
      c.lineTo(vr, y - 1.1 * m);
      c.lineTo(vr, y);
      c.fill();
      c.fillStyle = css(F.tone(hex('#9A9488'), 0.64, 0.75));
      c.fillRect(vl, y - 1.3 * m, vr - vl, 0.25 * m);
      c.fillStyle = css(F.tone(hex('#5A4A3A'), 0.64, 0.5));
      for (let x = Math.floor(vl / (0.6 * m)) * 0.6 * m; x < vr; x += 0.6 * m) c.fillRect(x, y - 1.38 * m, 0.22 * m, 0.1 * m);
      c.fillStyle = css(F.tone(hex('#C8CCD0'), 0.64, 0.85));
      c.fillRect(vl, y - 1.47 * m, vr - vl, 0.07 * m);
      greenTrain(F, midX(i, 0.64) + 1400 + 1500 * (t - AT[i]), y - 1.4 * m, {m, cars: 6, speed: 1500, lit: 0, seed: 4});
      const posts = [-2, -1, 0, 1, 2].map((k) => pole(F, c, midX(i, 0.64) + k * 1100, y - 1.2 * m, {m, h: 7.5, seed: 50 + k}));
      wires(F, c, posts, 0.04, 2);
    });
    ground('earth', 0.05);
    F.layer(1, () => {
      const [vl, , vr] = F.view(1, 80);
      grass(F, vl, vr, GY - 22, {h: 50, density: 0.6, seed: 31});
    });
  } else if (i === 4) {
    // the school in the afternoon: the papers fly back into its windows
    world(F, {hor: 470, g: 380, season: 'summer', wind: 0.3});
    sky(F);
    clouds(F, {p: 0.04, kind: 'cumulus', n: 4, y0: 240, y1: 400, seed: 94});
    F.layer(0.2, () => hills(F, 0.2, {height: 70, seed: 14, trees: 0.7}));
    F.layer(0.5, () => {
      const x = midX(i, 0.5) - 1100;
      const s = teachingBuilding(F, x, yp(0.5), {m: 50, floors: 4, seed: 3});
      const from = s.windows.flat().filter((_, k) => k % 3 === 0).map((r) => [r.x + r.w / 2, r.y + r.h / 2] as [number, number]);
      // run backward: the flock comes down out of the sky and each sheet goes back into its window
      papers(F, {t0: AT[i] + 0.9, from, n: 170, spread: 2.2, reverse: true, size: 14, seed: 5, to: [x + 700, yp(0.5) - 900]});
    });
    ground('concrete', 0);
  } else if (i === 5) {
    // the town street at noon
    world(F, {hor: 470, g: 380, season: 'summer', wind: 0.3});
    sky(F);
    clouds(F, {p: 0.04, kind: 'cumulus', n: 3, y0: 230, y1: 380, seed: 95});
    F.layer(0.2, () => hills(F, 0.2, {height: 80, seed: 15, trees: 0.6}));
    F.layer(0.72, () => {
      const x = midX(i, 0.72);
      townStreet(F, x - 2600, x + 2600, yp(0.72), {m: 72, seed: 6, scooters: 2, lamps: true, wires: true});
    });
    ground('asphalt', 0);
  } else {
    // the village road in the morning, as a5_field has it
    world(F, {hor: 470, g: 380, season: 'summer', wind: 0.35, windDir: 1});
    sky(F);
    clouds(F, {p: 0.04, kind: 'stratus', n: 5, y0: 330, y1: 440, seed: 71});
    range(F, 0.09, {height: 200, seed: 6, mist: 0.75});
    hills(F, 0.2, {height: 70, seed: 7, trees: 0.7});
    village(F, 0.28, {seed: 3, x0: midX(i, 0.28) - 600, x1: midX(i, 0.28) + 2200, density: 0.6, trees: 0.8});
    paddies(F, {p0: 0.25, p1: 0.97, seed: 9, mist: 0.7, flood: 0.3});
    mist(F, 0.34, {h: 50, alpha: 0.5, seed: 6});
    F.layer(0.62, () => {
      const x = midX(i, 0.62);
      tree(F, x - 900, yp(0.62) + 6, {kind: 'camphor', h: 380, seed: 4});
      villageHouse(F, x - 500, yp(0.62), {m: 62, seed: 14, floors: 2});
      villageHouse(F, x + 600, yp(0.62), {m: 62, seed: 8, floors: 1});
    });
    F.layer(0.9, () => {
      const x = midX(i, 0.9);
      const out = [-2, -1, 0, 1, 2].map((k) => pole(F, c, x + k * 1000, yp(0.9), {m: 90, seed: 40 + k, h: 8.4}));
      wires(F, c, out, 0.045, 3);
    });
    F.layer(1, () => {
      const [vl, , vr] = F.view(1, 80);
      villageRoad(F, vl, vr, GY - 24, GY + 600, {seed: 7, wet: 0.2, m: M});
    });
  }
}

/** The near post the wipe rides on (screen x of its middle): one per place, dark, blurred by speed. */
function post(F: Frame, i: number, x: number): void {
  const c = F.ctx;
  const L = mixLight(LIGHT_AT[i - 1], LIGHT_AT[i], 0.5);
  const ink = mix(L.line, L.shade, 0.18);
  const w = [0, 230, 170, 90, 210, 110, 120][i];
  F.screen(() => {
    // blurred by its speed across the lens: a hard core, soft edges
    const g = c.createLinearGradient(x - w / 2 - 70, 0, x + w / 2 + 70, 0);
    g.addColorStop(0, css(ink, 0));
    g.addColorStop(0.22, css(ink, 1));
    g.addColorStop(0.78, css(ink, 1));
    g.addColorStop(1, css(ink, 0));
    c.fillStyle = g;
    c.fillRect(x - w / 2 - 70, 0, w + 140, 1080);
    // a sliver of the light on its edge toward the sun
    c.fillStyle = css(mix(L.key, [1, 1, 1], 0.3), 0.18);
    c.fillRect(x + w / 2 - 14, 0, 10, 1080);
    if (i === 2) {
      // the ginkgo's low branch: a spray of gold leaves out of focus
      for (let k = 0; k < 14; k++) {
        glowAt(c, x + (rnd(k, 96) - 0.3) * 420, 150 + 260 * rnd(k, 97), 50 + 40 * rnd(k, 98), hex('#F2B92E'), 0.6);
      }
    }
  });
}

/** The whole run at t. */
export function runShot(F: Frame): void {
  const t = F.t;
  F.post.vignette = 0.45;
  F.post.grain = 0.04;
  // the places: the one we are in, the next wiped in from the left behind its post
  let i = 0;
  while (i + 1 < AT.length && t >= AT[i + 1] + WIPE / 2) i++;
  const next = i + 1 < AT.length && t >= AT[i + 1] - WIPE / 2 ? i + 1 : -1;
  place(F, i, t);
  let edge = -1;
  if (next > 0) {
    const u = (t - (AT[next] - WIPE / 2)) / WIPE;
    edge = lerp(-200, W + 200, u);
    F.sub((G) => place(G, next, t), t, {mask: (m) => m.rect(-10, -10, edge + 10, 1100)});
  }
  // the runners, lit by the place they are in
  const cam = camAt(t);
  const b = runner(t, boyRun);
  const m = runner(t, manRun);
  const lightFor = (worldX: number): Light => {
    if (next < 0) return LIGHT_AT[i];
    const sx = CX + (worldX - cam.x) * cam.zoom;
    return mixLight(LIGHT_AT[i], LIGHT_AT[next], clamp((edge - sx + 120) / 240));
  };
  F.cam = Cam.at(cam.x, cam.gy - cam.off, cam.zoom);
  const flat = (y: number) => (t >= AT[1] - WIPE ? STREET_Y : y);
  F.layer(1, () => {
    // the Boy: turns on the hit and runs, laughing, his hair and shirt streaming
    const turn = win(t, T0, T0 + 0.22);
    F.light = lightFor(b.x);
    glowAt(F.ctx, b.x, flat(b.y) - 0.6 * M, 1.4 * M, hex('#FFD9A0'), 0.25 * (1 - clamp((t - 284) / 3)));
    person(F, BOY_BARE, {x: b.x, y: flat(b.y), h: BOY_M * M, yaw: lerp(Math.PI / 2 - 0.5, -Math.PI / 2 + 0.15, turn),
      pose: over(b.gait.pose, {lean: b.gait.pose.lean + 0.06}, 1), t, sway: b.gait.sway + 0.3, wind: 0.5, selfLight: 1,
      face: blendFace({...FACES.smile, smile: 1}, FACES.laugh, win(t, T0 + 0.2, T0 + 0.6)), look: [-0.5, 0]});
    // the Man: a beat later, the hat in his right hand
    F.light = lightFor(m.x);
    const go = win(t, 278.25, 278.6);
    const ma = person(F, MAN_DESK, {x: m.x, y: flat(m.y), h: MAN_M * M, yaw: lerp(-Math.PI / 2 + 0.42, -Math.PI / 2 + 0.2, go),
      pose: over(m.gait.pose, {lean: m.gait.pose.lean + 0.04, rS: m.gait.pose.rS * 0.7 + 0.2, rE: 1.2}, 1), t,
      sway: m.gait.sway + 0.2, wind: 0.4,
      face: blendFace({...FACES.surprised, mouth: 0.3}, blendFace(FACES.determined, {...FACES.smile, mouth: 0.4}, win(t, 283, 286)), go),
      look: [-0.6, 0]});
    hatAt(F, ma, [ma.hands[1][0], ma.hands[1][1] + ma.R * 0.1], -0.4, ma.yaw, 1.2, 0.3);
  });
  if (next > 0) post(F, next, edge);
  speedLines(F, 0.45 * win(t, 278.5, 279.3), 1, 17);
}

export type {Pt};
