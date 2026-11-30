/**
 * Part 3 helpers shared by its shots: near figures that keep their colours, a lit lawn in front of
 * the subject's plane, beat lists for gusts.
 *
 * The kit sinks everything nearer than depth 1 toward the line colour (a painted foreground);
 * people close to the lens in this part are actors, not foreground masses, so they are drawn with
 * the tones of depth 1 inside their own layer (atOne), and lawns close to the camera keep their
 * light (lawn: world/common ntone instead of F.tone).
 */
import type {Frame} from '../kit/frame';
import {H, RGB, W, css, hex, lerp} from '../kit/core';
import {BEAT0, BEAT_S} from '../kit/timeline';
import {Spec, student} from '../kit/people';
import {gdepth, gsy, ntone} from '../kit/world';

/** The fourth roommate (the cast has two): a quiet one in a grey hoodie. */
export const ROOMIE4: Spec = (() => {
  const s = student(5, 9);
  return {...s, name: 'roomie4', h: 176 * 2.1, heads: 4.8, outfit: {...s.outfit, top: 'hoodie', topCol: hex('#8E949E'),
    sleeve: 'long', bottom: 'pants', bottomCol: hex('#3E4A63'), top2: undefined, bottom2: undefined, back: null}};
})();

/** A person's height in metres (the cast's specs are 2.1 units per cm). */
export const metres = (s: Spec): number => s.h / 210;

/** Draw fn with depth-1 tones (and line widths) in the current layer's geometry. */
export function atOne(F: Frame, fn: () => void): void {
  const p = F.p;
  F.p = 1;
  try {
    fn();
  } finally {
    F.p = p;
  }
}

/** The ground from depth p0 to the bottom of the frame in material col, its near part kept lit. */
export function lawn(F: Frame, p0: number, col: RGB | ((p: number) => RGB), lit = 0.7): void {
  const at = typeof col === 'function' ? col : () => col;
  F.screen(() => {
    const c = F.ctx;
    const y0 = gsy(F, p0);
    if (y0 > H) return;
    const y1 = H + 2;
    const g = c.createLinearGradient(0, y0, 0, y1);
    for (let i = 0; i <= 12; i++) {
      const u = i / 12;
      const y = lerp(y0, y1, u);
      const p = gdepth(F, Math.max(y, y0 + 0.5), 12) ?? p0;
      g.addColorStop(u, css(ntone(F, at(p), p, lit)));
    }
    c.fillStyle = g;
    c.fillRect(-2, y0, W + 4, y1 - y0);
  });
}

/** The beat times in [t0, t1), every `every` beats (gusts of leaves on them). */
export function beatsIn(t0: number, t1: number, every = 1): number[] {
  const out: number[] = [];
  for (let k = Math.ceil((t0 - BEAT0) / BEAT_S); BEAT0 + k * BEAT_S < t1; k++) if (k % every === 0) out.push(BEAT0 + k * BEAT_S);
  return out;
}
