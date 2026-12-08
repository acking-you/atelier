/**
 * Part 1, shot B (9.75 to 18.48): the ridge run, side view, the camera tracking right (two chained
 * clips, art/shots/p1_village.json: vil_b1 to the landing after the leap at 14.75, and vil_b2,
 * which starts from the picture vil_b1 ends on, to the stop; neither has a painted last frame). The Boy runs in after a dragonfly with the Dog, leaps the ditch on 14.19, slows on 16.42
 * and stops at 17.5 to watch it go. The dragonfly is drawn here over the clips: a small thing in
 * the air comes back from the video model as flicker.
 */
import {Frame} from '../kit/frame';
import {Pt, clamp, smooth} from '../kit/core';
import {Tint, clipShot, sprite} from '../kit/art';
import {Clock} from '../film/shots';
import {yAt} from './_vil_sets';

const clips = clipShot('vil_b1', 'vil_b2');
/** Where the Boy's head is on the screen, read off the takes in the film (vil_b1 take 2 from its
 *  second 1.0, vil_b2 take 2): the dragonfly keeps ahead of it. [time, screen x] and [time, y];
 *  read them again if either take is replaced. */
const HEAD_X: Pt[] = [[9.75, 700], [11.75, 780], [13.75, 800], [14.75, 950], [15.5, 960], [16.25, 880], [17.0, 740],
  [17.75, 560], [18.6, 560]];
const HEAD_Y: Pt[] = [[9.75, 480], [14.75, 500], [15.5, 430], [18.6, 400]];
/** Early sun from the right. */
const DAWN: Tint = {mul: [1.0, 0.94, 0.9], rim: {col: [1.0, 0.82, 0.6], a: 0.3, side: 1}};

export function ridgeRun(F: Frame, _s: Clock): void {
  clips(F);
  F.post.vignette = 0.3;
  F.screen(() => dragonfly(F, F.t));
}

/** It hovers ahead of him and above, darts on as he comes, and climbs away over the field when he
 *  slows (16.7), out of the picture at the upper right as he waves after it. */
function dragonfly(F: Frame, t: number): void {
  const head = yAt(HEAD_X, t);
  const away = smooth(clamp((t - 16.7) / 1.7));
  const x = head + 300 + away * 900 + 16 * Math.sin(t * 5.1) + 10 * Math.sin(t * 1.7);
  const y = yAt(HEAD_Y, t) - 150 - away * 420 + 18 * Math.sin(t * 2.3) + 6 * Math.sin(t * 7.7);
  sprite(F, 'dragonfly', Math.floor(t * 15) % 2, x, y, {s: 0.085, rot: -0.12 - 0.3 * away, tint: DAWN});
}
