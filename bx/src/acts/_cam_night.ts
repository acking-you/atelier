/**
 * Part 3 helpers, the campus nights (168.61 to 180.93): the dorm hotpot and Grandma's call, the lake
 * with the Boy's reflection, the crayon sketchbook closed and boxed under the bed. Every shot is a
 * clip (bx/art/shots/p3_campus.json; key frames in bx/art/spec/p3_campus.json).
 *
 *   G 168.61   dorm night   clip cam_g (cam_g_a -> cam_g_b): the three round the hotpot, the tall one
 *                           strumming; the phone on the table lights (169.10), he looks down (169.3).
 *                           Code (G, G2, G3): the screen's cold light on the table, swelling on each
 *                           ring (beats 304 to 307), gone at once on beat 308 (171.416) as he silences it
 *     169.74   the call     clip cam_g2 (cam_g2_a): insert from above, the phone buzzing with Grandma's
 *                           small portrait, his hand beside it, the fingers lift (170.12)
 *     170.58   silenced     clip cam_g3 (cam_g_b -> cam_g3_b, the same room): a small smile at it, his
 *                           thumb on the button (171.1), the screen dark on the hit (171.41), he turns
 *                           back and laughs with them (171.97)
 *     172.526  dark screen  clip cam_g4 (cam_g4_a): insert again, the phone dark on the table, the
 *                           others' shadows passing over it
 *   H 173.37   lake         clip cam_h (cam_h_a -> cam_h_b): the two on the bench share earphones, she
 *                           leans on his shoulder (175.85); the camera tilts down onto the water
 *                           (176.05 to 177.55), where beside their reflections the Boy's reflection sits
 *                           below the empty stone edge (only in the water). Code: a maple leaf let go
 *                           above the willows at the right (175.95) comes down with the camera (its move
 *                           read off the take) past the empty stone edge and lands on the water beside
 *                           the Boy's reflection on beat 319 (177.527); two rings spread through him
 *   I 178.09   sketchbook   clip cam_i (cam_i_a -> cam_i_b): from above, the crayon drawings; his hand
 *                           folds the book shut (178.75 to 179.62)
 *     179.98   under bed    clip cam_i2 (cam_i2_a -> cam_i2_b): at floor level his hand pushes the box
 *                           in under the bed into the dark, lets go (180.3). Code: dust in the room's
 *                           low light, lifted by the push, settling from the beat he lets go (180.305)
 */
import type {Frame} from '../kit/frame';
import {RGB, TAU, clamp, css, glow, hex, lerp, rnd, smooth} from '../kit/core';
import {beatTime} from '../kit/timeline';
import {clipShot} from '../kit/art';

/** The beat of the dark screen (a cut of the shot list). */
export const G_DARK = 172.526;

// ---- the call: the screen's light rings on the beats and goes out on one ------------------------------------
/** The phone lights in cam_g at 169.10 (picture 16); it rings on beats 304 to 307; his thumb silences it and
 *  the screen goes dark on beat 308 (171.416, where the take's screen goes out). */
const G_LIT = 169.1;
const G_RINGS = [304, 305, 306, 307].map(beatTime);
const G_SILENCED = beatTime(308);
const SCREEN: RGB = [0.72, 0.86, 1];

/** How bright the screen's light is: a steady glow with a swell on each ring, and none once silenced. */
function ringLight(t: number): number {
  if (t < G_LIT || t >= G_SILENCED) return 0;
  let a = 0.4 * smooth(clamp((t - G_LIT) / 0.1));
  for (const b of G_RINGS) {
    const age = t - b;
    if (age > -0.04 && age < 0.8) a = Math.max(a, 0.4 + 0.6 * (age < 0 ? 1 + age / 0.04 : Math.exp(-age / 0.2)));
  }
  return a;
}

/** The phone's cold light on the warm table round it (x, y: the phone in the picture; r: how far it falls). */
function screenLight(F: Frame, x: number, y: number, r: number, sy: number, a: number): void {
  const k = ringLight(F.t);
  if (k <= 0) return;
  F.screen(() => {
    glow(F.ctx, x, y, r, SCREEN, a * k, 'screen', 1.6, sy);
  });
}

/** 168.61 - 169.74 and 170.58 - 172.526: the dorm, before and after the insert of the call; the phone
 *  lies on the table at (1000, 792) in both clips. */
export function dormNight(F: Frame): void {
  clipShot('cam_g', 'cam_g3')(F);
  screenLight(F, 1000, 792, 120, 0.42, 0.5);
}

/** 169.74 - 170.58, the insert: the ringing phone, Grandma's face, his hand beside it. */
export function dormInsert(F: Frame): void {
  clipShot('cam_g2')(F);
  screenLight(F, 962, 581, 400, 1, 0.55);
}
/** 172.526 - 173.37: the phone dark on the table. */
export const darkScreen = clipShot('cam_g4');
// ---- the lake: one leaf comes down with the camera and lands beside the Boy's reflection ---------------------
/** cam_h's camera move (read off its pictures by matching the bench and the lamp's foot): from 176.4 it pans
 *  right and tilts down onto the water, done at 178.17. w is how far it has gone; a point (x, y) of the
 *  first picture is then at lakeAt(w, x, y) (the picture slides left and up and shrinks 4 to 6 percent). */
const H_MOVE: ReadonlyArray<readonly [number, number]> = [[176.37, 0], [176.57, 0.013], [176.77, 0.051],
  [176.97, 0.115], [177.17, 0.256], [177.37, 0.436], [177.57, 0.641], [177.77, 0.82], [177.97, 0.936], [178.17, 1]];
function lakeMove(t: number): number {
  if (t <= H_MOVE[0][0]) return 0;
  for (let i = 1; i < H_MOVE.length; i++) {
    const [t1, w1] = H_MOVE[i];
    const [t0, w0] = H_MOVE[i - 1];
    if (t <= t1) return lerp(w0, w1, (t - t0) / (t1 - t0));
  }
  return 1;
}
const lakeAt = (w: number, x: number, y: number): [number, number] =>
  [560 - 312 * w + (x - 560) * (1 - 0.04 * w), 240 - 168 * w + (y - 240) * (1 - 0.06 * w)];

/** The leaf: let go above the willows at the right after she has leant on him (175.95), it falls as the
 *  camera comes down and lands on the water beside the Boy's reflection on beat 319 (177.527); its rings
 *  spread through his reflection. Points in the first picture's px. */
const H_LEAF0 = 175.95;
const H_LAND = beatTime(319);
const H_FROM: [number, number] = [1640, 40];
const H_ON: [number, number] = [1761, 780];

function mapleLeaf(c: CanvasRenderingContext2D, s: number, fill: RGB): void {
  c.beginPath();
  for (let k = 0; k < 5; k++) {
    const a = -Math.PI / 2 + (k - 2) * 0.62;
    const rr = k === 2 ? s * 0.6 : s * 0.48;
    c.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
    c.lineTo(Math.cos(a + 0.31) * rr * 0.4, Math.sin(a + 0.31) * rr * 0.4);
  }
  c.lineTo(0, s * 0.4);
  c.closePath();
  c.fillStyle = css(fill);
  c.fill();
}

function lakeLeaf(F: Frame): void {
  const t = F.t;
  if (t < H_LEAF0) return;
  const w = lakeMove(t);
  const c = F.ctx;
  F.screen(() => {
    if (t < H_LAND) {
      const u = (t - H_LEAF0) / (H_LAND - H_LEAF0);
      const age = t - H_LEAF0;
      const x = lerp(H_FROM[0], H_ON[0], u) + Math.sin(age * 3.1) * 34 * (1 - u * 0.6);
      const y = lerp(H_FROM[1], H_ON[1], u) + Math.cos(age * 6.2) * 6;
      const [sx, sy] = lakeAt(w, x, y);
      const flip = Math.cos(age * 4.4);
      c.save();
      c.translate(sx, sy);
      c.rotate(Math.sin(age * 3.1) * 0.7);
      c.scale(Math.max(0.15, Math.abs(flip)), 1);
      // the lamp's far light catches its face as it turns: a warm red, dull on its back
      mapleLeaf(c, 34, flip > 0 ? hex('#E27C4C') : hex('#94463A'));
      c.restore();
      return;
    }
    // on the water: it floats, and two rings spread from it
    const age = t - H_LAND;
    const [sx, sy] = lakeAt(w, H_ON[0], H_ON[1]);
    c.save();
    c.globalCompositeOperation = 'screen';
    c.lineWidth = 2;
    for (const [d, a0] of [[0, 0.42], [0.22, 0.26]] as const) {
      const g = age - d;
      if (g <= 0) continue;
      const r = 10 + 170 * (1 - Math.exp(-g * 2));
      const a = a0 * Math.pow(clamp(1 - g / 1.1), 1.5);
      c.strokeStyle = css([1, 0.84, 0.58], a);
      c.beginPath();
      c.ellipse(sx, sy, r, r * 0.3, 0, 0, TAU);
      c.stroke();
    }
    c.restore();
    c.save();
    c.translate(sx, sy + Math.sin(age * 5) * 1.5);
    c.scale(1, 0.5);
    c.rotate(0.4 + age * 0.15);
    mapleLeaf(c, 34, hex('#B85A40'));
    c.restore();
  });
}

/** 173.37 - 178.09: the lake at night, the earphones, the Boy in the reflection; the leaf. */
export function lake(F: Frame): void {
  clipShot('cam_h')(F);
  lakeLeaf(F);
}
/** 178.09 - 179.98: the crayon sketchbook, closed. */
export const sketchbook = clipShot('cam_i');
// ---- under the bed: dust in the room's light, stirred by the box, settling once he lets go ----------------
const I2_T0 = 179.98;
const I2_GO = beatTime(324); // 180.305, his hand lets go of the box
const DUST: RGB = [1, 0.86, 0.62];

/** Specks of dust in the warm light that comes in low from the room at the right (the dark under the bed
 *  at the left shows none): the push lifts them a little, and from the beat he lets go they sink. */
function dust(F: Frame): void {
  const t = F.t;
  const lift = smooth(clamp((t - I2_T0) / (I2_GO - I2_T0)));
  const sink = Math.max(0, t - I2_GO);
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.globalCompositeOperation = 'screen';
    for (let i = 0; i < 42; i++) {
      const x0 = lerp(700, 1900, rnd(i, 61));
      const y0 = lerp(380, 920, rnd(i, 62));
      const ph = rnd(i, 63) * TAU;
      const x = x0 + Math.sin(t * 0.7 + ph) * 14 - lift * 30 * rnd(i, 64) - sink * 12;
      const y = y0 + Math.cos(t * 0.55 + ph) * 8 - lift * 26 * rnd(i, 65) + sink * (10 + 16 * rnd(i, 66));
      const lit = smooth(clamp((x - 760) / 520));
      const tw = 0.45 + 0.55 * Math.pow(0.5 + 0.5 * Math.sin(t * (1.4 + 2 * rnd(i, 67)) + ph), 2);
      const r = 1.1 + 1.9 * rnd(i, 68);
      const a = 0.7 * lit * tw;
      if (a < 0.02) continue;
      glow(c, x, y, r * 4, DUST, 0.25 * a, 'screen', 2);
      c.fillStyle = css(DUST, a);
      c.beginPath();
      c.arc(x, y, r, 0, TAU);
      c.fill();
    }
    c.restore();
  });
}

/** 179.98 - 180.93: the box pushed under the bed. */
export function underBed(F: Frame): void {
  clipShot('cam_i2')(F);
  dust(F);
}
