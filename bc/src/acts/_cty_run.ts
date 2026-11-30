/**
 * The run back (278.083 to 288.36), the last chorus's hit: the helper of a5_run.
 *
 * One continuous move to the left. On the hit the Boy (bareheaded now, laughing) turns and runs; the
 * Man follows a beat later with the hat in his hand. They bound down the overpass's left stairs to
 * the street, and from there the road runs back through the film's places on the bar lines while the
 * light runs back through the day (_cty_run_places.ts has the places and the wipes, _cty_run_path.ts
 * the runners and the cameras):
 *
 *   278.083  the overpass, night after rain (the wide: the Man right, the Boy left launching); down
 *            the stairs to the wet street, a lamp post passing the lens
 *   280.861  the campus ginkgo avenue, dusk going gold      (in behind a ginkgo trunk by the lens)
 *   283.083  the school in the afternoon, the papers flying back into its windows (the green train
 *            sweeps across close to the lens and leaves the school behind its tail)
 *   285.305  the village road in the morning: both running left, the Boy well ahead, the Man behind
 *            with the hat (in behind a concrete pole by the lens); over the last bar both ease into
 *            a5_field's first frame at 288.36 (its speeds, poses, framing and finish)
 *
 * Each wipe's edge rides its carrier and crosses the middle of the frame on its bar line. The runners
 * and every place share one world x (the ground at parallax 1 moves with the feet); the runners are
 * lit by the place under them, the light crossing them with the wipe's edge.
 */
import {Cam, Frame} from '../kit/frame';
import {Light, mixLight} from '../kit/light';
import {CX, clamp, hex, lerp, smooth} from '../kit/core';
import {FACES, blendFace, hero, over, person} from '../kit/people';
import {strawHatFree} from '../kit/people/props';
import {speedLines} from '../kit/fx';
import {glowAt} from '../kit/sets/paint';
import {BOY_BARE, MAN_DESK, win} from './_cty_common';
import {BAR, M, RUN_ZOOM, T0, T1, boyRun, camAt, manRun, runner} from './_cty_run_path';
import {Pass, WIPE_SPAN, carrier, lightOf, place, wipeEdge} from './_cty_run_places';

/** The Man as a5_field has him (work clothes, no bag): he takes over behind the village pole. */
const MAN_END = hero(26, {backpack: false});
/** Over the last bar the run eases into a5_field's first frame. */
const END: [number, number] = [287.1, 288.3];

/** The wipe in progress at t (k, its edge's screen x) and the place we are in (i). */
function stateAt(t: number): {i: number; k: number; edge: number} {
  for (let k = 0; k < WIPE_SPAN.length; k++) {
    const [a, b] = WIPE_SPAN[k];
    if (t < a) return {i: k, k: -1, edge: -1};
    if (t < b) return {i: k, k, edge: wipeEdge(k, t)};
  }
  return {i: WIPE_SPAN.length, k: -1, edge: -1};
}

/** One pass of the places: the place we are in, or during a wipe the old one right of the edge and
 *  the new one left of it (the carrier, drawn last, covers the edge). */
function passOf(F: Frame, t: number, i: number, k: number, edge: number, pass: Pass): void {
  const left = (c: CanvasRenderingContext2D) => c.rect(-10, -10, edge + 10, 1100);
  const right = (c: CanvasRenderingContext2D) => c.rect(edge, -10, 1940 - edge, 1100);
  if (k < 0) {
    if (pass === 'back') place(F, i, t, pass);
    else F.sub((G) => place(G, i, t, pass), t);
    return;
  }
  if (pass === 'back') place(F, k, t, pass);
  else F.sub((G) => place(G, k, t, pass), t, {mask: right});
  F.sub((G) => place(G, k + 1, t, pass), t, {mask: left});
}

/** The whole run at t. */
export function runShot(F: Frame): void {
  const t = F.t;
  const e = smooth(clamp((t - END[0]) / (END[1] - END[0])));
  // a5_field's finish at the end (the default vignette, no grain)
  F.post.vignette = lerp(0.45, 0.35, e);
  F.post.grain = lerp(0.04, 0, e);
  const {i, k, edge} = stateAt(t);
  passOf(F, t, i, k, edge, 'back');
  drawRunners(F, t, k, edge, i, e);
  passOf(F, t, i, k, edge, 'front');
  if (k >= 0) carrier(F, k, t);
  F.light = k < 0 ? lightOf(i, t) : mixLight(lightOf(k, t), lightOf(k + 1, t), clamp(edge / 1920));
  speedLines(F, 0.45 * win(t, 278.5, 279.3) * (1 - win(t, 286.4, 288.0)), 1, 17);
}

/** The Boy and the Man on the run camera, lit by the place under each. */
function drawRunners(F: Frame, t: number, k: number, edge: number, i: number, e: number): void {
  const cam = camAt(t);
  const b = runner(t, boyRun);
  const m = runner(t, manRun);
  const lightFor = (worldX: number): Light => {
    if (k < 0) return lightOf(i, t);
    const sx = CX + (worldX - cam.x) * cam.zoom;
    return mixLight(lightOf(k, t), lightOf(k + 1, t), clamp((edge - sx + 120) / 240));
  };
  F.cam = Cam.at(cam.x, cam.gy - cam.off, cam.zoom);
  // on the village road the Boy runs on the far side of the road, as a5_field has him
  const boyY = b.y - (40 / RUN_ZOOM) * smooth(clamp((t - BAR[2]) / 1.6));
  // the Man is a5_field's from the moment the village pole passes in front of him
  const sxMan = CX + (m.x - cam.x) * cam.zoom;
  const late = k > 2 || (k < 0 && i === 3) || (k === 2 && edge > sxMan);
  const MAN = late ? MAN_END : MAN_DESK;
  F.layer(1, () => {
    // the Boy: turns on the hit and runs, laughing, his hair and shirt streaming
    const turn = win(t, T0, T0 + 0.22);
    F.light = lightFor(b.x);
    glowAt(F.ctx, b.x, boyY - 0.6 * M, 1.4 * M, hex('#FFD9A0'), 0.25 * (1 - clamp((t - 284) / 3)));
    person(F, BOY_BARE, {x: b.x, y: boyY, h: boyRun.h, yaw: lerp(Math.PI / 2 - 0.5, -Math.PI / 2 + 0.15 * (1 - e), turn),
      pose: over(b.gait.pose, {lean: b.gait.pose.lean + 0.06 * (1 - e)}, 1), t, sway: b.gait.sway + 0.3 * (1 - e),
      wind: 0.5 * (1 - e), selfLight: 1, face: blendFace({...FACES.smile, smile: 1}, FACES.laugh, win(t, T0 + 0.2, T0 + 0.6)),
      look: [-0.5 * (1 - e), 0]});
    // the Man: a beat later, the hat in his right hand
    F.light = lightFor(m.x);
    const go = win(t, 278.25, 278.6);
    const g = m.gait.pose;
    const face = blendFace(blendFace({...FACES.surprised, mouth: 0.3},
      blendFace(FACES.determined, {...FACES.smile, mouth: 0.4}, win(t, 282.6, 284.2)), go), FACES.determined, e);
    const ma = person(F, MAN, {x: m.x, y: m.y, h: manRun.h,
      yaw: lerp(lerp(-Math.PI / 2 + 0.42, -Math.PI / 2 + 0.2, go), -Math.PI / 2, e),
      pose: over(g, {lean: g.lean + 0.04 * (1 - e), rS: lerp(g.rS * 0.7 + 0.2, 0.35, e), rE: lerp(1.2, 0.5, e)}, 1), t,
      sway: m.gait.sway + 0.2 * (1 - e), wind: 0.4 * (1 - e), face, look: [lerp(-0.6, -0.8, e), -0.1 * e]});
    // the hat: held out as he runs, then as a5_field's hatInHand has it
    const [hx, hy] = ma.hands[1];
    const R = ma.R * lerp(1, 0.78, e);
    const sw = Math.sin(t * 2.1) * 0.06 * e;
    strawHatFree(F, hx + R * 0.1 * e, hy + R * lerp(0.1, 0.55, e), R, lerp(-0.4, 0.45, e) + sw, lerp(1.2, 1.25, e),
      0.3 * (1 - e));
  });
}
