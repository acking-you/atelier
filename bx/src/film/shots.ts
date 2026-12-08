/**
 * A part is a list of shots on the song's clock. Each shot draws the whole picture (light, camera,
 * layers) for the times it covers; the sequence picks the shot by time and makes the transition
 * into it.
 *
 *   const SHOTS: Shot[] = [
 *     {t0: 0.0, draw: dawnSky},                                  // until the next shot starts
 *     {t0: 9.75, draw: ridgeRun, enter: {kind: 'dissolve', dur: 1.2}},
 *     {t0: 18.48, draw: departure},                              // a hard cut on the voice
 *   ];
 *   export const SPAN: [number, number] = [0, 71.45];
 *   export const CUTS = cutsOf(SHOTS);                           // for tools/pops.mjs
 *   export function draw(F: Frame) { sequence(F, SHOTS); }
 *
 * draw(F, s) gets the Frame and the shot's own clock s: s.t (seconds since the shot began), s.u
 * (0..1 through it) and s.t0/s.t1. Transitions: 'cut' (default), 'dissolve' (the two pictures mixed
 * over dur), 'wipe' (the new picture slides in behind a soft edge, dir +1 from the left), 'white'
 * and 'black' (through a flash or a dip). The overlap of a transition is taken from the end of the
 * outgoing shot: it keeps drawing for dur seconds past its end, so it must be ready to.
 */
import {Frame, mixPost} from '../kit/frame';
import {H, W, clamp, smooth} from '../kit/core';
import {wipe} from '../kit/fx';

export interface Clock {
  t: number; // seconds since the shot began
  u: number; // 0..1 through the shot
  t0: number;
  t1: number;
}

export type Enter =
  | {kind: 'cut'}
  | {kind: 'dissolve'; dur: number}
  | {kind: 'wipe'; dur: number; dir?: number; soft?: number}
  | {kind: 'white' | 'black'; dur: number};

export interface Shot {
  t0: number;
  draw: (F: Frame, s: Clock) => void;
  enter?: Enter;
  name?: string;
}

function clockOf(shots: Shot[], i: number, t: number, end: number): Clock {
  const t0 = shots[i].t0;
  const t1 = i + 1 < shots.length ? shots[i + 1].t0 : end;
  return {t: t - t0, u: clamp((t - t0) / (t1 - t0)), t0, t1};
}

/** Draw the picture of the shot list at F.t. `end` closes the last shot (the part's end). */
export function sequence(F: Frame, shots: Shot[], end = Infinity): void {
  const t = F.t;
  let i = shots.length - 1;
  while (i > 0 && shots[i].t0 > t) i--;
  const cur = shots[i];
  const e = cur.enter ?? {kind: 'cut'};
  const since = t - cur.t0;
  if (i === 0 || e.kind === 'cut' || since >= e.dur) {
    cur.draw(F, clockOf(shots, i, t, end));
    return;
  }
  const prev = shots[i - 1];
  const w = smooth(since / e.dur);
  const drawPrev = (G: Frame) => prev.draw(G, clockOf(shots, i - 1, t, end));
  const drawCur = (G: Frame) => cur.draw(G, clockOf(shots, i, t, end));
  if (e.kind === 'dissolve' || e.kind === 'wipe') {
    drawPrev(F);
    const before = F.post;
    let after = F.post;
    const grab = (G: Frame) => {
      drawCur(G);
      after = G.post;
    };
    if (e.kind === 'dissolve') F.sub(grab, t, {alpha: w});
    else wipe(F, w, grab, e.dir ?? 1, e.soft ?? 80);
    F.post = mixPost(before, after, w);
  } else {
    // through white or black: the old picture fades to the colour, the new one comes out of it
    const col = e.kind === 'white' ? '#fffaf2' : '#000';
    const a = since < e.dur / 2 ? smooth(since / (e.dur / 2)) : 1 - smooth((since - e.dur / 2) / (e.dur / 2));
    // both finishes are needed to blend: the hidden one is drawn into a sub-frame at zero alpha
    if (since < e.dur / 2) {
      drawPrev(F);
      const before = F.post;
      const G = F.sub(drawCur, t, {alpha: 0});
      F.post = mixPost(before, G.post, w);
    } else {
      const G = F.sub(drawPrev, t, {alpha: 0});
      drawCur(F);
      F.post = mixPost(G.post, F.post, w);
    }
    F.screen(() => {
      F.ctx.globalAlpha = a;
      F.ctx.fillStyle = col;
      F.ctx.fillRect(0, 0, W, H);
      F.ctx.globalAlpha = 1;
    });
  }
}

/** The times of the hard cuts in a shot list (what tools/pops.mjs should not flag). */
export function cutsOf(shots: Shot[]): number[] {
  return shots.slice(1).filter((s) => (s.enter ?? {kind: 'cut'}).kind === 'cut').map((s) => s.t0);
}
