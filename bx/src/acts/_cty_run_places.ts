/**
 * The run back's places (a5_run; _cty_run.ts composes them) and the three things passing close to the
 * lens whose edges carry the wipes, each edge crossing the middle of the frame on its bar line. Each
 * place is one clip of drawn animation (art/shots/p5_road.json): the Boy and the Man running to the
 * left, side on, the camera tracking with them, at the same places and sizes in every clip, so that
 * they run on unbroken while the place changes behind the carrier.
 *
 *   0  278.083 - 280.86  road_op  the overpass at night: the Boy breaks away, the Man after him, down
 *                                 the stair to the street, the camera closing in
 *   1  280.86  - 283.08  road_gk  the campus ginkgo avenue at dusk  in behind a ginkgo trunk by the lens
 *   2  283.08  - 285.30  road_sc  the school in the afternoon, the exam papers flying back into its
 *                                 windows (code)  in behind the green train driving across close to
 *                                 the lens, left behind by its tail
 *   3  285.30  - 288.36  road_vr  the village road in the morning  in behind a concrete pole; its last
 *                                 picture (road_match) is a5_field's first
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light} from '../kit/light';
import {H, RGB, W, css, hex, mix, rnd, shade} from '../kit/core';
import {BARS} from '../kit/timeline';
import {Tint, clipShot, meta, sprite} from '../kit/art';
import {papers} from '../kit/world';

/** The bar lines the places change on: the campus, the school, the village (data/timeline.json). */
const barNear = (t: number): number => BARS.reduce((a, b) => (Math.abs(b - t) < Math.abs(a - t) ? b : a));
export const BAR = [barNear(280.86), barNear(283.08), barNear(285.31)] as const;

/** The place clips, in order. Each runs from before its wipe begins to after the next one ends. */
const PLACES = ['road_op', 'road_gk', 'road_sc', 'road_vr'].map((id) => clipShot(id));

/** Place i at t (screen px). */
export function place(F: Frame, i: number, t: number): void {
  PLACES[i](F);
  if (i === 2) flockBack(F, t);
}

// ---- the flock of exam papers going home ---------------------------------------------------------------
const AFTERNOON: Light = {...LIGHTS.afternoon, sunX: 0.3};
/** The flock's clock runs faster than the song's so that its whole way home fits in the bar. */
const FLOCK_IN = 285.0;
const FLOCK_K = 3.4;
/** The school's two rows of windows in road_sc_a (screen px at SC_T), and how fast the building
 *  slides to the right while the camera tracks with the runners (px/s, read off the key frames). */
const SC_T = 283.08;
const SC_V = 600;
const WINDOWS: Array<[number, number]> = [];
for (let i = 0; i < 11; i++) for (const sy of [235, 383]) WINDOWS.push([80 + i * 160, sy]);

/** The film running back: the flock of papers comes down out of the sky into the windows. */
function flockBack(F: Frame, t: number): void {
  const tw = FLOCK_IN - (FLOCK_IN + 0.05 - t) * FLOCK_K;
  F.sub((G) => {
    G.cam = Cam.at(960 - SC_V * (t - SC_T), 540, 1);
    G.light = AFTERNOON;
    G.layer(1, () => papers(G, {t0: FLOCK_IN - 1.1, from: WINDOWS, n: 150, spread: 1.1, reverse: true, size: 26,
      seed: 5, to: [1500, -300]}));
  }, tw);
}

// ---- the things that carry the wipes ------------------------------------------------------------------------
/** Each carrier passes the lens at its own screen speed (px/s, to the right: they are nearer than the
 *  runners, who run left), its edge crossing the middle of the frame on its bar line. */
const TRUNK_V = 1900;
const TRAIN_V = 12500;
const POLE_V = 1500;
const TRAIN_S = 2.7; // the carriage's scale on screen: it covers the whole picture band
const TRAIN_BOTTOM = 1180; // its wheels below the frame
const TAIL_IN = 120; // the wipe's edge is this far inside the carriage from its tail
const SPEED = [TRUNK_V, TRAIN_V, POLE_V];

/** Screen x of wipe k's edge at t (the new place is drawn left of it). */
export function wipeEdge(k: number, t: number): number {
  return 960 + SPEED[k] * (t - BAR[k]);
}
const trainLen = (): number => {
  const m = meta('road_car_bits');
  return ((m?.frames[1].w ?? 757) + 2 * (m?.frames[0].w ?? 1672)) * TRAIN_S;
};
/** When each wipe is on: from its carrier coming in on the left to its edge leaving on the right. */
export const WIPE_SPAN: ReadonlyArray<readonly [number, number]> = [0, 1, 2].map((k) => {
  const enter = k === 1 ? -trainLen() - 200 : -300;
  return [BAR[k] + (enter - 960) / SPEED[k], BAR[k] + (W + 300 - 960) / SPEED[k]] as const;
});
/** The train's tail uncovers the school across the frame in a few frames: for tools/pops.mjs that sweep
 *  is a cut (declared at three points along it). */
export const TRAIN_SWEEP: number[] = [200, 1000, 1800].map((s) => BAR[1] + (s - 960) / TRAIN_V);

/** The ginkgo trunk right by the lens (screen px, out of focus): version 2's, kept. */
function lensTrunk(F: Frame, t: number): void {
  const c = F.ctx;
  const x = wipeEdge(0, t);
  const bark: RGB = shade(hex('#3E3230'), -0.05);
  const rim: RGB = hex('#FFB070');
  const w = 230;
  F.screen(() => {
    const g = c.createLinearGradient(x - w / 2 - 50, 0, x + w / 2 + 50, 0);
    g.addColorStop(0, css(bark, 0));
    g.addColorStop(0.16, css(shade(bark, -0.03), 1));
    g.addColorStop(0.66, css(bark, 1));
    g.addColorStop(0.84, css(mix(bark, rim, 0.3), 1));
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
      const gx = x + (rnd(k, 96) - 0.3) * 560;
      const gy = 110 + 230 * rnd(k, 97);
      const R = 40 + 45 * rnd(k, 98);
      const gg = c.createRadialGradient(gx, gy, 0, gx, gy, R);
      gg.addColorStop(0, 'rgba(242,185,46,0.5)');
      gg.addColorStop(1, 'rgba(242,185,46,0)');
      c.fillStyle = gg;
      c.fillRect(gx - R, gy - R, 2 * R, 2 * R);
    }
  });
}

/** The green train at time tj, in screen px: the tail of the last car (its end on the left) and two
 *  stretches of its side, driving right close to the lens, lit by the afternoon from behind the camera. */
function trainAt(F: Frame, tj: number): void {
  const m = meta('road_car_bits');
  if (!m) return;
  const [f0, f1] = m.frames;
  const tail = wipeEdge(1, tj) - TAIL_IN;
  F.screen(() => {
    const tint: Tint = {mul: [1.0, 0.95, 0.86]};
    sprite(F, 'road_car_bits', 1, tail + (f1.w - f1.ax) * TRAIN_S, TRAIN_BOTTOM, {s: TRAIN_S, flip: true, tint});
    const p0 = tail + f1.w * TRAIN_S;
    for (let i = 0; i < 2; i++) {
      sprite(F, 'road_car_bits', 0, p0 + i * (f0.w - 2) * TRAIN_S + f0.ax * TRAIN_S, TRAIN_BOTTOM, {s: TRAIN_S, tint});
    }
  });
}

/** The train blurred by its speed: exposures over half the frame's time, summed. */
function train(F: Frame, t: number): void {
  const N = 16;
  F.sub((G) => {
    for (let j = 0; j < N; j++) {
      const tj = t - j / N / 60;
      G.sub((S) => trainAt(S, tj), tj, {alpha: 1 / N, mode: 'lighter'});
    }
  }, t);
}

/** The village pole right by the lens, between the school and the village (screen px, soft). */
function lensPole(F: Frame, t: number): void {
  F.screen(() => sprite(F, 'road_pole', 1, wipeEdge(2, t), 1240, {s: 1.45, filter: 'blur(6px) brightness(0.85)'}));
}

/** Wipe k's carrier, drawn over everything: the trunk, the train, the pole. */
export function carrier(F: Frame, k: number, t: number): void {
  if (k === 0) lensTrunk(F, t);
  else if (k === 1) train(F, t);
  else lensPole(F, t);
}
