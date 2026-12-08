/**
 * The overpass after rain (259.05 to 278.083), the soft chorus: helpers of a4_city. Every shot is a
 * clip (bx/art/shots/p4_city.json, key frames in bx/art/spec/p4_city.json); code draws the rain-washed
 * lights drifting in the air and, in the last shot, the wind's bloom and its speed lines. The Boy
 * waits at the left end in his own warm light (painted into every key frame); the Man comes up the
 * right stairs.
 *
 *   arrive   259.05  cty_arrive: on the walkway, side on; the band has stopped; he comes up the top
 *                    step, hurries along the walkway, stops in its middle, hands on his hips, catching
 *                    his breath (261.2); looks along it to the left on LRC 55 (261.63)
 *   overpass 262.40  cty_over: from behind him, along the walkway: the Boy waits at its far end in
 *                    his own light; the Man walks to him, a step a beat (262.76). Both shots are seen
 *                    from on the walkway: the first wide views from below, with a figure at the
 *                    bridge's edge above the traffic, were refused by Flow's content filter, and they
 *                    were the wrong picture for this film anyway (DESIGN.md, care with hard subjects)
 *   smile    265.31  cty_smile: the Boy, close: his eyes on the Man coming, he smiles (266.0)
 *   meet     267.53  cty_meet: on the deck, side on: the Man walks the last steps, stops a step away
 *                    (269.5), kneels, face to face; LRC 56 (270.56) the Boy lifts off his hat and holds
 *                    it out (the take locked off, a slow push in by code)
 *   hat      271.97  cty_hat: close on the two: the Man takes it, the small hands let go (273.05), he
 *                    draws it to his chest
 *   wind     274.19  cty_wind: a medium on the two: the Boy steps back two paces on the beats, smiling;
 *                    the Man rises with the hat at his chest; the wind rises toward the left from
 *                    275.86, the lights bloom, to the hit (278.08: a5_run cuts to its own wide of this
 *                    bridge)
 */
import {Cam, Frame} from '../kit/frame';
import {clamp, hex, mix, rnd, smoother} from '../kit/core';
import {WARM, glowAt} from '../kit/sets/paint';
import {speedLines} from '../kit/fx';
import {clipShot} from '../kit/art';
import type {Clock} from '../film/shots';
import {WET_NIGHT} from './_cty_common';
import {clipCam} from '../kit/art';

/** Rain-washed air: soft lights drifting in front of the far city (a function of t). */
function motes(F: Frame, t: number, n: number, a: number, wind = 0): void {
  F.screen(() => {
    const c = F.ctx;
    for (let i = 0; i < n; i++) {
      const x = ((rnd(i, 61) * 2200 - 140 - (12 + 30 * rnd(i, 62)) * t * (1 + 6 * wind)) % 2200 + 2200) % 2200 - 140;
      const y = 140 + 800 * rnd(i, 63) + 10 * Math.sin(t * 0.7 + i);
      const col = rnd(i, 64) < 0.4 ? WARM : hex('#BFD4F4');
      glowAt(c, x, y, 10 + 26 * rnd(i, 65), col, a * (0.25 + 0.35 * rnd(i, 66)));
    }
  });
}

/** A clip with the drifting lights over it. */
const withMotes = (id: string, n: number, a: number) => {
  const draw = clipShot(id);
  return (F: Frame, s: Clock): void => {
    draw(F);
    motes(F, F.t, n, a);
    void s;
  };
};

export const arriveShot = withMotes('cty_arrive', 14, 0.5);
export const overpassShot = withMotes('cty_over', 16, 0.4);
export const smileShot = withMotes('cty_smile', 14, 0.55);
export const hatShot = withMotes('cty_hat', 12, 0.5);

export function meetShot(F: Frame, s: Clock): void {
  const t = F.t;
  clipCam(F, 'cty_meet', Cam.path(t, [[267.53, Cam.at(960, 540, 1.0)], [271.97, Cam.at(930, 560, 1.1)]]));
  motes(F, t, 12, 0.45);
  void s;
}

const windClip = clipShot('cty_wind');

export function windShot(F: Frame, s: Clock): void {
  const t = F.t;
  const wind = smoother(clamp((t - 275.6) / 2.48));
  windClip(F);
  // the lights bloom as the wind rises
  F.screen(() => glowAt(F.ctx, 960, 520, 1100, mix(WET_NIGHT.horizon, hex('#B8C8F0'), 0.5), 0.12 + 0.25 * wind, 0.8, 'screen'));
  motes(F, t, 22, 0.5 + 0.3 * wind, wind);
  if (wind > 0.05) speedLines(F, 0.16 * wind, -1, 11, mix(WET_NIGHT.key, [1, 1, 1], 0.5));
  void s;
}
