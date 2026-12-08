/**
 * Parts of the film are registered by TIME SPAN on the song's clock. A part is a module in
 * src/acts/ that exports
 *
 *   export const SPAN: [number, number] = [t0, t1];   // seconds of the recording, t0 <= t < t1
 *   export function draw(F: Frame): void { ... }      // the whole picture at F.t
 *
 * (or SPANS: [number, number][]), and optionally CUTS: number[], the times of its intended hard cuts
 * (tools/pops.mjs reports every other jump in the picture). Modules whose names start with an
 * underscore are helpers and are not registered. A time nobody draws gets the placeholder, so
 * stills and renders never fail on a gap.
 *
 * The parts load independently (`loaded`): a part that fails to load, or whose span overlaps an
 * earlier part's, is left out and reported in problems() instead of stopping the others, so the
 * parts can be worked on side by side. A final render refuses to run while there are problems.
 */
import {Frame} from '../kit/frame';
import {H, W, css, hex, mix} from '../kit/core';

interface Part {
  t0: number;
  t1: number;
  draw: (F: Frame) => void;
  name: string;
}

interface PartModule {
  SPAN?: [number, number];
  SPANS?: [number, number][];
  CUTS?: number[];
  draw?: (F: Frame) => void;
}

const loaders = import.meta.glob('../acts/*.ts') as Record<string, () => Promise<PartModule>>;

const PARTS: Part[] = [];
const CUTS: number[] = [];
const PROBLEMS: string[] = [];

/** Resolves once every part has loaded or failed to (see problems()). */
export const loaded: Promise<void> = (async () => {
  const entries = Object.entries(loaders)
    .map(([path, load]) => [path.split('/').pop()!.replace(/\.ts$/, ''), load] as const)
    .filter(([name]) => !name.startsWith('_'));
  const settled = await Promise.allSettled(entries.map(([, load]) => load()));
  const found: Part[] = [];
  settled.forEach((s, i) => {
    const name = entries[i][0];
    if (s.status === 'rejected') {
      PROBLEMS.push(`part ${name} did not load: ${String(s.reason)}`);
      return;
    }
    const mod = s.value;
    if (!mod.draw) return;
    const spans = mod.SPANS ?? (mod.SPAN ? [mod.SPAN] : []);
    for (const [t0, t1] of spans) {
      if (t1 > t0) found.push({t0, t1, draw: mod.draw, name});
      else PROBLEMS.push(`part ${name}: empty span ${t0}..${t1}`);
    }
    CUTS.push(...(mod.CUTS ?? []));
  });
  found.sort((a, b) => a.t0 - b.t0);
  for (const p of found) {
    const last = PARTS[PARTS.length - 1];
    if (last && p.t0 < last.t1) {
      PROBLEMS.push(`parts ${last.name} (${last.t0}-${last.t1}) and ${p.name} (${p.t0}-${p.t1}) overlap: ` +
        `${p.name} is left out there`);
    } else {
      PARTS.push(p);
    }
  }
  for (const p of PROBLEMS) console.warn(`[parts] ${p}`);
})();

/** What went wrong while loading the parts (empty when all is well). */
export function problems(): readonly string[] {
  return PROBLEMS;
}

export function partAt(t: number): Part | null {
  for (const p of PARTS) if (p.t0 <= t && t < p.t1) return p;
  return null;
}

export function parts(): ReadonlyArray<Readonly<Part>> {
  return PARTS;
}

/** Every intended hard cut: the parts' declared CUTS and the starts of the parts themselves. */
export function cuts(): number[] {
  return [...new Set([...CUTS, ...PARTS.map((p) => p.t0).filter((t) => t > 0)])].sort((a, b) => a - b);
}

/** Stand-in for a time nobody draws yet: a quiet gradient and the time, so a gap is obvious. */
export function placeholder(F: Frame): void {
  F.screen(() => {
    const c = F.ctx;
    const g = c.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, css(hex('#2B3550')));
    g.addColorStop(1, css(mix(hex('#2B3550'), hex('#E8B48A'), 0.6)));
    c.fillStyle = g;
    c.fillRect(0, 0, W, H);
    c.fillStyle = 'rgba(255,255,255,0.5)';
    c.font = '600 44px Menlo, monospace';
    c.textAlign = 'center';
    c.fillText(`${F.t.toFixed(2)} s`, W / 2, H / 2);
  });
}
