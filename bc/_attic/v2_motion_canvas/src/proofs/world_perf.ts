// Performance: a full landscape frame (sky, clouds, three ridges, paddies, a few trees, foreground
// grass) drawn warm several times; the mean and worst times are written on the frame. Each timing
// ends with a one-pixel read, which forces the canvas to rasterise what was recorded.
//   node tools/still.mjs --proof world_perf --t 1 --scale 1 --out _review/world_perf.jpg
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {css} from '../kit/core';
import {clouds, fieldRidge, grass, paddies, range, sky, tree, world} from '../kit/world';
import {scene as dawn} from './world_dawn';

function scene(F: Frame): void {
  world(F, {hor: 500, g: 420, season: 'summer', wind: 0.4});
  sky(F);
  clouds(F, {p: 0.05, kind: 'cumulus', n: 4, y0: 250, y1: 380, size: 0.9, tower: 0.5, seed: 2});
  range(F, 0.08, {height: 240, seed: 1, mist: 0.6});
  range(F, 0.13, {height: 140, seed: 2, mist: 0.6});
  range(F, 0.2, {height: 70, seed: 3, scale: 0.5, mist: 0.5});
  paddies(F, {p0: 0.3, p1: 1.7, flood: 0.25, ditch: 2300, mist: 0.5});
  F.layer(0.45, () => {
    tree(F, 300, 500 + 420 * 0.45, {kind: 'camphor', h: 300, seed: 3});
    tree(F, 1500, 500 + 420 * 0.45, {kind: 'broadleaf', h: 240, seed: 5});
    tree(F, 1640, 500 + 420 * 0.45, {kind: 'poplar', h: 300, seed: 7});
  });
  F.layer(1.35, () => {
    const top = fieldRidge(F, -900, 3200, 870, {h: 90, path: 0.6, seed: 4});
    grass(F, -900, 3200, top, {h: 56, density: 1.2, flowers: 0.4, seed: 2});
  });
}

/** Times of n draws of a scene at successive frames (ms), each flushed by a one-pixel read. */
function timeIt(F: Frame, fn: (G: Frame) => void, light: Frame['light'], n = 12): number[] {
  const times: number[] = [];
  for (let i = 0; i < n; i++) {
    const G = new Frame(F.ctx, F.t + i / 30, F.frameIndex + i);
    G.light = light;
    G.cam = Cam.at(960, 540, 1);
    const t0 = performance.now();
    fn(G);
    F.ctx.getImageData(0, 0, 1, 1);
    times.push(performance.now() - t0);
  }
  return times;
}

export function draw(F: Frame): void {
  const dawnT = timeIt(F, dawn, LIGHTS.dawn).slice(2);
  F.light = LIGHTS.morning;
  F.cam = Cam.at(960, 540, 1);
  const times = timeIt(F, scene, F.light);
  scene(F);
  const warm = times.slice(2);
  const mean = warm.reduce((a, b) => a + b, 0) / warm.length;
  const worst = Math.max(...warm);
  const dMean = dawnT.reduce((a, b) => a + b, 0) / dawnT.length;
  const dWorst = Math.max(...dawnT);
  const res = F.ctx.canvas.width + 'x' + F.ctx.canvas.height;
  F.overlays.push((c) => {
    c.fillStyle = 'rgba(0,0,0,0.7)';
    c.fillRect(20, 150, 900, 160);
    c.fillStyle = css([1, 1, 1]);
    c.font = '32px Menlo, monospace';
    c.fillText('first ' + times[0].toFixed(1) + ' ms (cold caches)', 40, 190);
    c.fillText('warm mean ' + mean.toFixed(1) + ' ms, worst ' + worst.toFixed(1) + ' ms', 40, 230);
    c.fillText('device ' + res, 40, 262);
    c.fillText('dawn opening: mean ' + dMean.toFixed(1) + ' ms, worst ' + dWorst.toFixed(1) + ' ms', 40, 296);
  });
}
