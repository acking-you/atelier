/**
 * The bridge's second half (247.50 to 256.42): helpers of a4_city. Both shots are clips
 * (bx/art/shots/p4_city.json, key frames in bx/art/spec/p4_city.json).
 *
 *   office  247.50  LRC 52, cty_office: the open-plan floor at midnight in one-point perspective, the
 *                   night shift typing at the rows, the empty seats; the Man side on at his desk in the
 *                   foreground in his monitor's glow, typing; he stops (250.86) and looks up at the
 *                   dark windows. The take is locked off; the slow push in on him is code.
 *   glass   251.94  LRC 53, cty_glass: the dark window: his reflection in it, and through it, far below
 *                   on the empty wet street under one lamp, the Boy in his own warm light looking up.
 *                   The camera pushes through the reflection and down toward the Boy; he smiles a
 *                   little (254.9).
 *   (stands 256.42 is _cty_tower's: his window from outside.)
 */
import {Cam, Frame} from '../kit/frame';
import {clamp, smoother} from '../kit/core';
import {clipShot} from '../kit/art';
import type {Clock} from '../film/shots';
import {clipCam} from '../kit/art';

const O_T0 = 247.5;
const GL_T0 = 251.94;

export function officeShot(F: Frame, s: Clock): void {
  const push = smoother(clamp((F.t - O_T0) / (GL_T0 - O_T0)));
  clipCam(F, 'cty_office', Cam.lerp(Cam.at(960, 540, 1.0), Cam.at(860, 600, 1.14), push));
  void s;
}

export const glassShot = clipShot('cty_glass');
