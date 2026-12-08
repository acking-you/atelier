/**
 * The numbers every part of 《不重逢》 must agree on (STORYBOARD.md is the film beat by beat).
 * Times are seconds of the recording, measured (data/timeline.json); lyric lines are 0-based LRC
 * indices, never text.
 */

/** The parts and their spans: [t0, t1). Part 3 is three modules (leaving, the campus, graduation),
 *  part 5 two (the run back, then the field at sunrise to the end). */
export const PART = {
  village: [0, 71.45],
  school: [71.45, 127.527],
  travel: [127.527, 147.527],
  campus: [147.527, 198.64],
  grad: [198.64, 216.416],
  city: [216.416, 278.083],
  run: [278.083, 288.36],
  field: [288.36, 337.5],
} as const;

/** The owner's line: the one caption in the picture (the outro), written one character a beat. */
export const CAPTION = '长大是一件无人生还的事情';
export const CAPTION_T0 = 318.64; // the bar line where the first character starts to appear
export const CAPTION_FADE: readonly [number, number] = [329.75, 331.97];

/** The title and artist come from reference/buchongfeng/meta.json at render time. */
export const TITLE_IN: readonly [number, number] = [3.08, 4.6];
export const TITLE_OUT: readonly [number, number] = [7.6, 9.0];

/** Measured moments. */
export const HIT_CH1 = 127.52; // the first chorus's hit: the white frame clears
export const DROP = 259.05; // the band stops out of the bridge: the soft chorus
export const HIT_CH4 = 278.08; // the last chorus's hit: the Boy runs
export const BAND_END = 314.3; // the band stops: the outro
export const LAST_SOUND = 335.3; // black

/** The departure motif: 他 sets out (LRC 14, 19, 24, 37), at 8, 8, 13 and 19. */
export const DEPARTURES = [
  {lrc: 14, t: 18.48, age: 8},
  {lrc: 19, t: 36.21, age: 8},
  {lrc: 24, t: 71.45, age: 13},
  {lrc: 37, t: 162.79, age: 19},
] as const;
