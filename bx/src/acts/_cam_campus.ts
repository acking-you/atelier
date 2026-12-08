/**
 * Part 3 helpers, the campus by day (147.527 to 168.61): the university gate in the big city
 * morning, the three friends cycling down the ginkgo avenue, and the departure motif at golden hour.
 * Every shot is a clip (bx/art/shots/p3_campus.json; key frames in bx/art/spec/p3_campus.json);
 * code draws only what falls or glows over it.
 *
 *   D 147.527  gate         clip cam_d (cam_d_a -> cam_d_b): out of the white, the camera tilts down
 *                           from the sky over the gate to the plaza (resting at 149.75); he stands with
 *                           his suitcase, looks up (149.2), walks in (150.87); families walk in,
 *                           volunteers wave. Code: the white it comes out of
 *   E 151.97   ride, wide   clip cam_e (cam_e_a -> cam_e_b): side view tracking right, the tall one
 *                           ahead (looks back and talks, 152.8 to 155.2), him in the middle (laughs back,
 *                           153.5), the glasses one behind. Code: ginkgo leaves, let go in gusts on the
 *                           downbeats (the same wind in E, E2 and F)
 *   E 156.42   ride, close  clip cam_e2 (cam_e2_a -> cam_e2_b): closer; the glasses one catches up
 *                           standing on his pedals (158.0 to 159.6); the gust (159.46), his hand closes
 *                           on a leaf (160.15), he shows it to them on the bar (160.86). Code: leaves,
 *                           the gust's burst near the lens, and the leaf he catches: in the take it
 *                           turns up in his hand inside the upper bar (160.39); drawn here, it glides in
 *                           on the gust from the right, meets his fingertips as they rise (160.05) and
 *                           goes up with them out of the picture, where the take's leaf takes over
 *   F 162.79   departure    clip cam_f (cam_f_a -> cam_f_b, locked off): departure motif 4, down the
 *                           avenue at golden hour he walks away from us into the low sun, a step a beat.
 *                           Code: god rays, leaves on the downbeats
 */
import type {Frame} from '../kit/frame';
import {RGB, TAU, clamp, css, easeOut, hex, lerp, smooth} from '../kit/core';
import {LIGHTS, Light} from '../kit/light';
import {clipShot} from '../kit/art';
import {godRays, leaves, world} from '../kit/world';
import {atOne, barsIn} from './_cam_common';

// ---- shot D, 147.527 - 151.97: out of the white, the gate --------------------------------------------
const D_T0 = 147.527;

export function gate(F: Frame): void {
  clipShot('cam_d')(F);
  F.post.fadeCol = [1, 0.98, 0.95];
  F.post.fade = 1 - smooth(clamp((F.t - D_T0) / 0.8));
}

// ---- the ginkgo avenue from the side (E wide, E2 close) ------------------------------------------------
// The camera tracks right with the riders, so the avenue (and the leaves falling in it) slides left.
const E_T0 = 151.97;
const E2_T0 = 156.42;
const CATCH0 = 159.46; // the gust (a measured hit): he looks up and reaches for a leaf

export function rideWide(F: Frame): void {
  world(F, {season: 'autumn', wind: 0.5, windDir: -1});
  clipShot('cam_e')(F);
  F.layer(1, () => leaves(F, {kind: 'ginkgo', n: 24, from: [0, 60, 1920, 420], ground: 930, size: 16, fall: 5,
    seed: 3, beats: barsIn(E_T0 - 6, E_T0 + 12), burst: 10}));
}

export function rideClose(F: Frame): void {
  world(F, {season: 'autumn', wind: 0.6, windDir: -1});
  clipShot('cam_e2')(F);
  F.layer(1, () => leaves(F, {kind: 'ginkgo', n: 26, from: [0, -100, 1920, 300], ground: 1000, size: 26, fall: 5,
    seed: 7, beats: [...barsIn(E2_T0 - 6, E2_T0 + 7), CATCH0, CATCH0 + 0.12, CATCH0 + 0.25], burst: 8}));
  caughtLeaf(F);
  // the gust: a few big leaves sweep past close to the lens
  F.layer(1.8, () => {
    const [l, tp, r] = F.view(1.8, 100);
    atOne(F, () => leaves(F, {kind: 'ginkgo', n: 5, from: [l, tp - 400, r, tp], ground: 1400, size: 50, fall: 3,
      seed: 13, beats: [CATCH0], burst: 3}));
  });
}

/** In the take a leaf turns up in his hand inside the upper bar (picture 119, 160.39), out of nothing.
 *  This is that leaf, seen coming: let go by the gust, it glides in from the right, meets his fingertips
 *  as they rise (picture 109, 160.05) and goes up with them out of the picture, where the take's own
 *  leaf takes over; he brings it down into view on the bar (160.86). */
const LEAF_IN = 159.15;
const LEAF_MEET = E2_T0 + 109 / 30;
const LEAF_GONE = E2_T0 + 119.5 / 30;
/** His palm in cam_e2's pictures 109 to 120 (film px, read off the frames, smoothed): [picture, x, y]. */
const PALM: ReadonlyArray<readonly [number, number, number]> = [[109, 1018, 262], [111, 1004, 239], [113, 1006, 211],
  [115, 1009, 180], [117, 1012, 166], [120, 1019, 150]];
const GRIP = -54; // the leaf's middle above the palm: its stalk between the fingers

function palmAt(t: number): [number, number] {
  const k = (t - E2_T0) * 30;
  if (k <= PALM[0][0]) return [PALM[0][1], PALM[0][2]];
  for (let i = 1; i < PALM.length; i++) {
    const [k1, x1, y1] = PALM[i];
    const [k0, x0, y0] = PALM[i - 1];
    if (k <= k1) return [lerp(x0, x1, (k - k0) / (k1 - k0)), lerp(y0, y1, (k - k0) / (k1 - k0))];
  }
  const last = PALM[PALM.length - 1];
  return [last[1], last[2]];
}

/** A ginkgo fan on its stalk, the stalk's end at (0, s / 2), in the take's cel manner (a thin line): a
 *  wedge widening to a wavy top edge with a small cleft (not two round lobes: small, that reads as a heart). */
function ginkgoLeaf(c: CanvasRenderingContext2D, s: number, fill: RGB, line: RGB): void {
  c.strokeStyle = css(line, 0.85);
  c.lineWidth = 1.6;
  c.beginPath();
  c.moveTo(0, s * 0.5);
  c.lineTo(0, s * 0.1);
  c.stroke();
  c.beginPath();
  c.moveTo(0, s * 0.12);
  c.lineTo(-s * 0.56, -s * 0.26);
  c.quadraticCurveTo(-s * 0.36, -s * 0.6, -s * 0.04, -s * 0.52);
  c.lineTo(0, -s * 0.42);
  c.lineTo(s * 0.04, -s * 0.52);
  c.quadraticCurveTo(s * 0.36, -s * 0.6, s * 0.56, -s * 0.26);
  c.closePath();
  c.fillStyle = css(fill);
  c.fill();
  c.stroke();
}

function caughtLeaf(F: Frame): void {
  const t = F.t;
  if (t < LEAF_IN || t > LEAF_GONE) return;
  const [px, py] = palmAt(Math.max(t, LEAF_MEET));
  let x: number;
  let y: number;
  let rot: number;
  let flip: number;
  if (t < LEAF_MEET) {
    // down out of the crown at the right, gliding in on the gust, swaying and turning over, lifted a
    // little at the end into his hand
    const u = (t - LEAF_IN) / (LEAF_MEET - LEAF_IN);
    const v = easeOut(u, 1.3);
    const [x0, y0, x1, y1, x2, y2] = [1520, 100, 1290, 330, px, py + GRIP];
    x = (1 - v) * (1 - v) * x0 + 2 * v * (1 - v) * x1 + v * v * x2 + Math.sin(u * TAU * 1.5) * 24 * (1 - u);
    y = (1 - v) * (1 - v) * y0 + 2 * v * (1 - v) * y1 + v * v * y2 + Math.sin(u * TAU * 2.2) * 10 * (1 - u);
    rot = 0.6 * Math.sin(u * 9) * (1 - u) - 0.12 * u;
    flip = Math.cos(4 * Math.PI * easeOut(u, 2));
  } else {
    x = px - 4;
    y = py + GRIP;
    rot = -0.12;
    flip = 1;
  }
  const a = 1 - smooth(clamp((t - (LEAF_GONE - 0.05)) / 0.05));
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalAlpha = a * smooth(clamp((t - LEAF_IN) / 0.15));
    c.translate(x, y);
    c.rotate(rot);
    c.scale(Math.max(0.14, Math.abs(flip)), 1);
    ginkgoLeaf(c, 52, flip > 0 ? hex('#FFE06A') : hex('#E8B33C'), hex('#8A5A1E'));
    c.restore();
  });
}

// ---- shot F, 162.79 - 168.61: departure motif 4, the avenue at golden hour from behind ----------------
/** The low sun at the avenue's end, for the god rays. */
const GOLDEN_AVENUE: Light = {...LIGHTS.golden, sunX: 0.49, sunAlt: 120, front: 0.42, rimA: 1, glowR: 1400,
  glowA: 1};

export function departure(F: Frame): void {
  F.light = GOLDEN_AVENUE;
  world(F, {season: 'autumn', wind: 0.3, windDir: 1});
  clipShot('cam_f')(F);
  godRays(F, {x: 956, y: 530, a: 0.25, n: 11, len: 1800, seed: 4}); // the sun in cam_f_a
  F.layer(0.6, () => leaves(F, {kind: 'ginkgo', n: 36, from: [0, 0, 1920, 380], ground: 760, size: 12, fall: 6,
    seed: 21, beats: barsIn(156, 169), burst: 9}));
  F.layer(1.3, () => atOne(F, () => leaves(F, {kind: 'ginkgo', n: 10, from: [-200, -500, 2200, 0], ground: 1150,
    size: 30, fall: 5, seed: 22, beats: barsIn(156, 169), burst: 3})));
}
