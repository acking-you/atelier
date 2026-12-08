/**
 * The song's clock: sections, lyric cues (index and time only), the beat and bar grid, the measured
 * curves and attacks. Read from data/timeline.json (built once by `python -m bc.analyze`). Video
 * time 0 is audio time 0. No lyric text lives here: a line is its 0-based LRC index.
 */
import data from '../../../bc/data/timeline.json';

export interface Section {
  id: string;
  t0: number;
  t1: number;
  kind: string; // intro verse pre lift chorus interlude bridge outro
  loud: number;
  lrc: number[];
  index: number;
}

export interface Cue {
  lrc: number; // 0-based line index in the LRC file
  t: number; // the line's stamp
  t_end: number; // the line may stay up until here
  n_chars: number;
  groups: number[]; // character count of each phrase group of the line
  next_is_text: boolean;
  section: string;
}

const meta = data.meta;
export const DURATION: number = meta.duration;
export const N_FRAMES: number = meta.n_frames;
export const BEAT0: number = meta.beat0;
export const BEAT_S: number = meta.beat_s;
export const BAR_S: number = BEAT_S * 4;
export const BPM: number = meta.bpm;
export const AUDIO: string = meta.audio;
export const LRC: string = meta.lrc;
export const LAST_SOUND: number = meta.last_sound;

export const SECTIONS: Section[] = data.sections.map((s, index) => ({...s, index}));
export const CUES: Cue[] = data.cues;
export const BEATS: number[] = data.beats;
export const BARS: number[] = data.bars;
const ONSETS: number[][] = data.onsets;
const HZ: number = meta.curve_hz;
const CURVES: Record<string, number[]> = data.curves;

const bySection = new Map(SECTIONS.map((s) => [s.id, s]));
const byLrc = new Map(CUES.map((c) => [c.lrc, c]));

function bisectRight(a: ArrayLike<number>, x: number): number {
  let lo = 0;
  let hi = a.length;
  while (lo < hi) {
    const m = (lo + hi) >> 1;
    if (x < a[m]) hi = m;
    else lo = m + 1;
  }
  return lo;
}

const secT0 = SECTIONS.map((s) => s.t0);
const cueT = CUES.map((c) => c.t);

export function section(id: string): Section {
  const s = bySection.get(id);
  if (!s) throw new Error(`no section ${id}`);
  return s;
}

export function sectionAt(t: number): Section {
  return SECTIONS[Math.max(0, bisectRight(secT0, t) - 1)];
}

/** Position through a section, 0 at its start and 1 at its end (leaves the range outside it). */
export function sectionU(id: string, t: number): number {
  const s = section(id);
  return (t - s.t0) / (s.t1 - s.t0);
}

export function cue(lrc: number): Cue {
  const c = byLrc.get(lrc);
  if (!c) throw new Error(`no cue for LRC line ${lrc}`);
  return c;
}

/** The stamp of LRC line `lrc`. */
export const lineT = (lrc: number): number => cue(lrc).t;

/** The line being sung at t (from its stamp to its t_end), or null. */
export function cueAt(t: number): Cue | null {
  const i = bisectRight(cueT, t) - 1;
  if (i < 0) return null;
  const c = CUES[i];
  return t < c.t_end ? c : null;
}

/** [beat number k, fraction through it]. k is negative before the first beat. */
export function beatAt(t: number): [number, number] {
  const x = (t - BEAT0) / BEAT_S;
  const k = Math.floor(x);
  return [k, x - k];
}

export const beatTime = (k: number): number => BEAT0 + BEAT_S * k;

/** [bar number, beat inside the bar from 0, fraction through the bar]. Bars start on k = 1 (mod 4). */
export function barAt(t: number): [number, number, number] {
  const i = Math.max(0, bisectRight(BARS, t) - 1);
  const b0 = BARS[i];
  const b1 = i + 1 < BARS.length ? BARS[i + 1] : b0 + BAR_S;
  return [i, Math.floor((t - b0) / BEAT_S + 1e-6), (t - b0) / (b1 - b0)];
}

/** The time of the bar line at or after t. */
export function nextBar(t: number): number {
  const i = bisectRight(BARS, t - 1e-6);
  return i < BARS.length ? BARS[i] : BARS[BARS.length - 1];
}

/** A measured curve at t, 0..1: loud (slow loudness), fast (quick envelope), hit (attacks),
 *  kick (low attacks), bright (spectral centroid). */
export function curve(name: 'loud' | 'fast' | 'hit' | 'kick' | 'bright', t: number): number {
  const v = CURVES[name];
  const x = Math.min(Math.max(t, 0) * HZ, v.length - 1);
  const i = Math.floor(x);
  const j = Math.min(i + 1, v.length - 1);
  return v[i] + (v[j] - v[i]) * (x - i);
}

/** Rows [time, strength 0..1] of the recording's measured attacks in [t0, t1). */
export function onsetsBetween(t0: number, t1: number, minStrength = 0): number[][] {
  return ONSETS.filter((o) => o[0] >= t0 && o[0] < t1 && o[1] >= minStrength);
}

/** 1 on the beat (every `every` beats from beat `phase`), decaying with time constant tau seconds. */
export function pulse(t: number, every = 1, tau = 0.18, phase = 0): number {
  const [k] = beatAt(t);
  const last = k - (((k - phase) % every) + every) % every;
  return Math.exp(-Math.max(0, t - beatTime(last)) / tau);
}
