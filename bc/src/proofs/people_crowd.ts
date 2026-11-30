// Crowd test: 200 small commuters walking both ways and a block of students exercising; the cost of
// one 400 px figure and of the 200 crowd figures is measured with performance.now() on an offscreen
// canvas (best of several batches: the machine is shared) and printed. The measurement is an overlay
// only: the picture itself does not depend on it.
import {Frame} from '../kit/frame';
import {LIGHTS, mixLight} from '../kit/light';
import {H, W, vgrad} from '../kit/core';
import {crowd, CrowdOpts} from '../kit/people/crowd';
import {person} from '../kit/people/figure';
import {hero} from '../kit/people/cast';
import {FACES} from '../kit/people/face';
import {idle} from '../kit/people/actions';

const COMMUTERS = (t: number): CrowdOpts => ({n: 200, kind: 'commuter', y: 560, x0: -40, x1: 1960, h: 70, rows: 5,
  rowGap: 22, speed: 34, mixDir: 0.4, t, seed: 2, fade: [0.8, 0.82, 0.85]});

function timed(fn: () => void, ctx: CanvasRenderingContext2D, reps: number): number {
  ctx.getImageData(0, 0, 1, 1);
  const a = performance.now();
  for (let i = 0; i < reps; i++) fn();
  ctx.getImageData(0, 0, 1, 1); // wait for the queued drawing
  return (performance.now() - a) / reps;
}

export function draw(F: Frame): void {
  F.light = LIGHTS.overcast;
  F.post.grain = 0;
  F.post.letterbox = 0;
  const man = hero(26);
  // measure on a spare canvas of the frame's size
  const off = new OffscreenCanvas(F.ctx.canvas.width, F.ctx.canvas.height);
  const oc = off.getContext('2d') as unknown as CanvasRenderingContext2D;
  oc.setTransform(F.base);
  const G = new Frame(oc, F.t, F.frameIndex);
  G.light = F.light;
  let tCrowd = Infinity;
  let tOne = Infinity;
  // the worst case for the tone cache: a light mixed afresh (as lightPath does every frame), cold;
  // the best of three such lights (each one new to the cache)
  let tCold = Infinity;
  for (let k = 0; k < 3; k++) {
    G.light = mixLight(LIGHTS.overcast, LIGHTS.dusk, 0.3 + 0.1 * Math.sin(F.t * 7.3) + 0.013 * k);
    G.layer(1, () => {
      tCold = Math.min(tCold, timed(() => crowd(G, COMMUTERS(F.t)), oc, 1));
    });
  }
  G.light = F.light;
  G.layer(1, () => {
    for (let k = 0; k < 4; k++) tCrowd = Math.min(tCrowd, timed(() => crowd(G, COMMUTERS(F.t)), oc, 1));
    for (let k = 0; k < 5; k++) tOne = Math.min(tOne, timed(() => person(G, man, {x: 1560, y: 1040, h: 400, yaw: -0.6,
      pose: idle(F.t, 3), face: FACES.tired, t: F.t}), oc, 10));
  });
  // the picture
  F.screen(() => {
    F.ctx.fillStyle = vgrad(F.ctx, 0, H, [[0.82, 0.84, 0.86], [0.7, 0.72, 0.74]]);
    F.ctx.fillRect(0, 0, W, H);
  });
  F.layer(1, () => {
    crowd(F, COMMUTERS(F.t));
    crowd(F, {n: 48, kind: 'student', y: 1030, x0: 60, x1: 1180, h: 120, rows: 4, rowGap: 70, act: 'exercise',
      view: 'front', t: F.t, seed: 4});
    person(F, man, {x: 1560, y: 1040, h: 400, yaw: -0.6, pose: idle(F.t, 3), face: FACES.tired, t: F.t});
  });
  F.screen(() => {
    F.ctx.fillStyle = 'rgba(0,0,0,0.7)';
    F.ctx.fillRect(0, 0, 1180, 44);
    F.ctx.fillStyle = '#fff';
    F.ctx.font = '24px Menlo, monospace';
    F.ctx.fillText('200 crowd: ' + tCrowd.toFixed(1) + ' ms (new light, cold: ' + tCold.toFixed(1) + ')   one 400px: ' +
      tOne.toFixed(2) + ' ms', 12, 30);
  });
}
