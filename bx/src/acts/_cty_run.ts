/**
 * The run back (278.083 to 288.36), the last chorus's hit, as built: four clips of drawn animation
 * (art/shots/p5_road.json), one per place, the Boy (bareheaded, in his own light) and the Man (the hat
 * in his hand) running to the LEFT side on, the camera tracking with them; the places change behind
 * things passing close to the lens (_cty_run_places.ts):
 *
 *   278.083  road_op  278.083 - 280.858, tail 0.76  road_op_a -> road_op_b: the overpass at night: the
 *                     Boy breaks away, the Man after him a beat later, along the deck and down the
 *                     stair to the wet street, the camera closing in and tracking
 *   280.858  road_gk  280.26 - 283.08, tail 0.2     road_gk_a -> road_gk_b: the ginkgo avenue at dusk,
 *                     in behind a ginkgo trunk by the lens
 *   283.080  road_sc  282.98 - 285.302, tail 0.94   road_sc_a -> road_sc_b: the school in the afternoon,
 *                     the papers flying back into its windows (code), in behind the green train
 *   285.302  road_vr  284.56 - 288.36, tail 0.1     road_vr_a -> road_match: the village road in the
 *                     morning, in behind a concrete pole; road_match is a5_field's first picture
 *
 * Each wipe's edge rides its carrier and crosses the middle of the frame on its bar line; the new place
 * is drawn left of the edge. Speed lines while they fly through the places (code).
 */
import type {Frame} from '../kit/frame';
import {clamp, smooth} from '../kit/core';
import {speedLines} from '../kit/fx';
import {WIPE_SPAN, carrier, place, wipeEdge} from './_cty_run_places';

/** The wipe in progress at t (k, its edge's screen x) and the place we are in (i). */
function stateAt(t: number): {i: number; k: number; edge: number} {
  for (let k = 0; k < WIPE_SPAN.length; k++) {
    const [a, b] = WIPE_SPAN[k];
    if (t < a) return {i: k, k: -1, edge: -1};
    if (t < b) return {i: k, k, edge: wipeEdge(k, t)};
  }
  return {i: WIPE_SPAN.length, k: -1, edge: -1};
}

/** The whole run at t. */
export function runShot(F: Frame): void {
  const t = F.t;
  const {i, k, edge} = stateAt(t);
  if (k < 0) place(F, i, t);
  else {
    place(F, k, t);
    F.sub((G) => place(G, k + 1, t), t, {mask: (c) => c.rect(-10, -10, edge + 10, 1100)});
    carrier(F, k, t);
  }
  // speed lines while they fly through the places, easing off over the last bar
  const on = smooth(clamp((t - 280.4) / 0.6)) * (1 - smooth(clamp((t - 286.4) / 1.6)));
  speedLines(F, 0.4 * on, 1, 17);
}
