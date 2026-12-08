/**
 * Part 3 helpers, the end of the campus (198.64 to 216.416): graduation in bright June and the
 * parting. Every shot is a clip (bx/art/shots/p4_city.json, key frames in bx/art/spec/p4_city.json);
 * code draws only what flies or flashes over it.
 *
 *   photo    198.64  cty_photo: the three friends in gowns gather on the lawn (the tall one hauls the
 *                    hero in, the small one squeezes in), arms round each other by 199.75, still for
 *                    the camera; the flash is code: two white frames from 201.97 and a moment of
 *                    overexposure after it; they burst out laughing (202.3)
 *   capsUp   203.08  cty_caps: from low down against the June sky, arms flung up, watching; the caps
 *                    are code: theirs leave their hands and hang and turn against the sky in slow
 *                    motion, other graduates' caps rise from below the frame
 *   huddle   206.42  cty_huddle: closer, waist up, bareheaded, heads together, laughing, then quiet
 *                    smiles; the caps tumbling down in front of them are code
 *   parting  209.75  cty_part: the street at the gate in late gold, from behind him: the taxi drives
 *                    off right with the tall one waving from it (210.86), the coach off left, the small
 *                    one walks away along the far pavement; he waves
 *   wave     211.97  cty_wave: close, in profile: he waves them off, the smile fading
 *   down     213.08  cty_sunset: the subway entrance at sunset, wide, him alone looking back;
 *                    214.19 cty_steps: from the top of the stairs behind him, he walks down them step
 *                    by step pulling his case, six steps down by the bar at 216.416
 */
import {Cam, Frame} from '../kit/frame';
import {clamp, lerp, rnd, rsym} from '../kit/core';
import type {Clock} from '../film/shots';
import {flash} from '../kit/fx';
import {Tint, clipShot, sprite} from '../kit/art';

export const N_FLASH = 201.97; // the photo (an onset): two white frames, cut in and cut out
export const N_FLASH_END = N_FLASH + 2 / 30;

/** High June sun on the cap drawings. */
const JUNE: Tint = {mul: [1.0, 1.0, 0.97]};

// ---- 198.64 - 203.08: the photo, the flash ------------------------------------------------------------
const photoClip = clipShot('cty_photo');

export function photo(F: Frame, s: Clock): void {
  const t = F.t;
  photoClip(F);
  // the flash: two white frames; after it the picture is a touch overexposed for a moment
  if (t >= N_FLASH && t < N_FLASH_END) flash(F, 1);
  const after = t >= N_FLASH_END ? clamp(1 - (t - N_FLASH_END) / 0.8) : 0;
  F.post.bright = 1 + 0.14 * after;
  void s;
}

// ---- 203.08 - 206.42: the caps go up into the June sky, in slow motion --------------------------------
const C_T0 = 203.08;
const C_FALL = 90; // gravity for their own caps, px/s^2 (slow motion)
const FAR_FALL = 330; // the far caps rise and fall quicker
/** Just above their open hands in cty_caps_a (film px): the caps have left them as the shot starts. */
const HANDS: ReadonlyArray<readonly [number, number]> = [[520, 330], [990, 370], [1400, 430]];

/** A cap thrown up at t0 from p0 with upward speed v, drifting dx a second, turning as it flies. */
function capAt(t: number, t0: number, p0: readonly [number, number], v: number, dx: number, seed: number,
  g = C_FALL): {x: number; y: number; rot: number; k: number} | null {
  const u = t - t0;
  if (u < 0) return null;
  return {x: p0[0] + dx * u, y: p0[1] - v * u + 0.5 * g * u * u, rot: rsym(seed, 1) * 0.5 + rsym(seed, 2) * 0.9 * u,
    k: Math.floor((u * (5 + 3 * rnd(seed, 3)) + 4 * rnd(seed, 4))) % 4};
}

function cap(F: Frame, c: {x: number; y: number; rot: number; k: number} | null, s: number, tint?: Tint): void {
  if (c) sprite(F, 'cty_cap', c.k, c.x, c.y, {s, rot: c.rot, tint});
}

const capsClip = clipShot('cty_caps');

export function capsUp(F: Frame, s: Clock): void {
  const t = F.t;
  capsClip(F);
  F.cam = Cam.at(960, 540, 1.0);
  // other graduates' caps, far off, rising from below the frame
  F.layer(1, () => {
    for (let i = 0; i < 14; i++) {
      cap(F, capAt(t, C_T0 - 0.1 + 0.35 * rnd(i, 11), [-200 + 2300 * rnd(i, 12), 1250], 600 + 220 * rnd(i, 13), rsym(i, 14) * 50, i + 20,
        FAR_FALL), 0.05 + 0.03 * rnd(i, 15), {mul: [0.9, 0.93, 1.0], add: [0.75, 0.85, 1.0], addA: 0.12});
    }
    // their own caps, big and close, from their hands up to their height by about 205, then down
    HANDS.forEach((p, i) => {
      cap(F, capAt(t, C_T0, p, 150 + 25 * rnd(i, 21), (i - 1) * 40 + rsym(i, 22) * 20, i + 3), CAP_S * (0.95 + 0.1 * rnd(i, 23)), JUNE);
    });
  });
  void s;
}
const CAP_S = 0.5; // their own caps' size

// ---- 206.42 - 209.75: the huddle on the lawn, the caps coming down in front of them --------------------------
const huddleClip = clipShot('cty_huddle');

export function huddle(F: Frame, s: Clock): void {
  const t = F.t;
  huddleClip(F);
  F.cam = Cam.at(960, 540, 1.0);
  F.layer(1, () => {
    for (let i = 0; i < 6; i++) {
      const t0 = 206.3 + 0.5 * i + 0.15 * rnd(i, 31);
      const u = (t - t0) / 1.6;
      if (u < 0 || u > 1) continue;
      const x = 960 + rsym(i, 32) * 820;
      cap(F, {x: x + rsym(i, 37) * 90 * u, y: lerp(-180, 1260, u * (0.6 + 0.4 * u)), rot: rsym(i, 34) * 0.6 + u * 4 * rsym(i, 35),
        k: Math.floor(u * 10 + i) % 4}, 0.42, JUNE);
    }
  });
  void s;
}

// ---- 209.75 - 216.416: the parting, his wave, down into the subway -----------------------------------------
export const parting = clipShot('cty_part');
export const partingWave = clipShot('cty_wave');
/** The sunset at the entrance (213.08), then the stairs from the top (214.19). */
const sunsetClip = clipShot('cty_sunset');
const stepsClip = clipShot('cty_steps');
export function subwayDown(F: Frame, s: Clock): void {
  (F.t < S_CLOSE ? sunsetClip : stepsClip)(F);
  void s;
}
const S_CLOSE = 214.19;
