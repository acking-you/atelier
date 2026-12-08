/**
 * Faces as numbers: an expression is a small record (eye opening and curve, lids, brows, mouth,
 * tears, blush) that blends key by key, so a smile can grow over a second and a face can go from
 * surprised to wistful without a pop. Blinks and talking are functions of time and a per-character
 * seed: no state.
 *
 *   face: blendFace(FACES.smile, FACES.wistful, F.ramp(3, 4))
 *   face: {...FACES.neutral, talk: 1}              // the mouth moves in syllables while talk > 0
 */
import {clamp, lerp, rnd} from '../core';

export interface Face {
  open: number; // eye opening 0 closed .. 1 open (1.25 wide)
  curve: number; // shape of a closed eye: +1 a happy arc, -1 a sleeping (peaceful) arc
  lid: number; // heavy upper lid 0..1 (tired)
  low: number; // lower lid pushed up 0..1 (a soft smile in the eyes, sadness)
  browUp: number; // -1 low .. 1 raised
  browTilt: number; // + worried (inner ends up), - cross or determined (inner ends down)
  smile: number; // mouth curve -1 down .. 1 up
  mouth: number; // mouth opening 0..1
  wide: number; // mouth width factor (1 normal)
  tears: number; // 0..1 wet eyes, then streams
  blush: number; // extra cheek colour 0..1
  shine: number; // extra eye sparkle 0..1 (wonder)
  talk: number; // 0..1 how much the mouth is talking
}

const base: Face = {open: 1, curve: 0.3, lid: 0, low: 0, browUp: 0, browTilt: 0, smile: 0.15, mouth: 0, wide: 1,
  tears: 0, blush: 0, shine: 0, talk: 0};
const f = (o: Partial<Face>): Face => ({...base, ...o});

export const FACES = {
  neutral: f({}),
  smile: f({smile: 0.85, low: 0.25, browUp: 0.15}),
  laugh: f({open: 0, curve: 1, smile: 1, mouth: 0.85, wide: 1.25, browUp: 0.45, blush: 0.4}),
  wistful: f({open: 0.78, lid: 0.2, low: 0.15, browTilt: 0.45, smile: 0.25, browUp: 0.05}),
  sad: f({open: 0.85, lid: 0.15, browTilt: 0.85, smile: -0.7, browUp: 0.1, low: 0.1}),
  crying: f({open: 0.45, lid: 0.1, low: 0.3, browTilt: 1, smile: -0.9, mouth: 0.35, wide: 0.9, tears: 1,
    blush: 0.5}),
  surprised: f({open: 1.25, browUp: 1, smile: 0, mouth: 0.55, wide: 0.55, shine: 0.6}),
  wonder: f({open: 1.18, browUp: 0.7, smile: 0.5, mouth: 0.7, wide: 0.8, shine: 1, blush: 0.3}),
  tired: f({open: 0.62, lid: 0.75, browTilt: 0.2, browUp: -0.3, smile: -0.1}),
  determined: f({open: 0.92, lid: 0.25, browTilt: -0.75, browUp: -0.35, smile: -0.05, wide: 0.75}),
  peaceful: f({open: 0, curve: -1, smile: 0.55, browUp: 0.05, browTilt: 0.1}),
  asleep: f({open: 0, curve: -0.8, smile: 0, mouth: 0.12, wide: 0.5, browUp: -0.1}),
} satisfies Record<string, Face>;

export type FaceName = keyof typeof FACES;

export function blendFace(a: Face, b: Face, w: number): Face {
  w = clamp(w);
  const out = {} as Face;
  for (const k of Object.keys(a) as (keyof Face)[]) out[k] = lerp(a[k], b[k], w);
  return out;
}

/** A face through keyframes [(t, face), ...], each change taking `dur` seconds. */
export function faceAt(t: number, keys: ReadonlyArray<readonly [number, Face]>, dur = 0.35): Face {
  let out = keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const w = clamp((t - keys[i][0]) / dur);
    if (w <= 0) break;
    out = blendFace(out, keys[i][1], w * w * (3 - 2 * w));
  }
  return out;
}

/** How closed the eyes are by blinking at t: 0 open .. 1 shut. Every 2.4 to 5.6 s, hashed by seed. */
export function blink(t: number, seed: number): number {
  const cell = 4;
  const k = Math.floor(t / cell);
  let v = 0;
  for (let j = k - 1; j <= k; j++) {
    const tb = j * cell + rnd(j, seed * 7 + 3) * (cell - 0.4);
    const d = t - tb;
    if (d >= 0 && d < 0.17) v = Math.max(v, d < 0.06 ? d / 0.06 : 1 - (d - 0.06) / 0.11);
    // now and then a double blink
    if (rnd(j, seed * 7 + 5) < 0.2) {
      const d2 = d - 0.24;
      if (d2 >= 0 && d2 < 0.17) v = Math.max(v, d2 < 0.06 ? d2 / 0.06 : 1 - (d2 - 0.06) / 0.11);
    }
  }
  return v;
}

/** A talking mouth opening at t: syllables of about 0.16 s with varied size and short pauses. */
export function talkMouth(t: number, seed: number): number {
  const s = t / 0.16;
  const k = Math.floor(s);
  const u = s - k;
  const pause = rnd(Math.floor(t / 1.1), seed + 41) < 0.25 && fractOf(t / 1.1) > 0.6;
  if (pause) return 0;
  const amp = 0.25 + 0.75 * rnd(k, seed + 17);
  return amp * Math.sin(Math.PI * u);
}

const fractOf = (x: number): number => x - Math.floor(x);

/** The face actually drawn at t: blinks and talking folded in. */
export function liveFace(fc: Face, t: number, seed: number, blinks = true): Face {
  let open = fc.open;
  if (blinks && open > 0.05) open *= 1 - blink(t, seed);
  let mouth = fc.mouth;
  if (fc.talk > 0) mouth = Math.max(mouth, fc.talk * 0.7 * talkMouth(t, seed));
  return {...fc, open, mouth};
}
