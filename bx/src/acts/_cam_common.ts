/**
 * Part 3 helpers shared by its shots: near figures and leaves drawn with the tones of depth 1, and the
 * beat lists the gusts of leaves fall on (the downbeats: one wind through the ride, the close ride and
 * the departure).
 *
 * The kit sinks everything nearer than depth 1 toward the line colour (a painted foreground); the
 * leaves that sweep close past the lens in this part keep their colours, so they are drawn with the
 * tones of depth 1 inside their own layer (atOne).
 */
import type {Frame} from '../kit/frame';
import {BARS} from '../kit/timeline';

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

/** The downbeats (bar lines) in [t0, t1): the gusts that let the ginkgo leaves go. */
export const barsIn = (t0: number, t1: number): number[] => BARS.filter((b) => b >= t0 && b < t1);

