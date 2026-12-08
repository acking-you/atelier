/**
 * Part 2 helpers (sch): the rooms. Every picture is a clip (bx/art/shots/p2_school.json) made from key
 * frames (bx/art/spec/p2_school.json); code draws the clock's hands and the June light whitening.
 *
 *   dormShot   82.59 - 85.31  clip sch_dormwide (sch_dormwide_a -> _b), locked off: the moonlit dorm down the
 *                             aisle; the Teen (glasses from here on) on the near-left top bunk over the phone
 *                             that does not ring; the screen goes dark (83.7); he curls up toward the wall
 *                             (84.5); across the aisle the Pal turns his head, reaches under his pillow and
 *                             sits up with a bag of snacks. Touch: stars in the window (code), each brightening
 *                             on its own off-beat (every fourth "and"), a few at a time: the night keeps time
 *   dormClose  85.31 - 87.02  clip sch_bunks (sch_bunks_a -> _b), locked off: two top bunks end to end, head
 *                             rails back to back; the Pal holds the bag out to the Teen's back; he looks round
 *                             (85.6), props himself on an elbow, his hand stops halfway (85.9), takes one
 *                             (86.3), the first shy smile (86.5). Touch: the same night's stars in the big
 *                             window, on the off-beats; through the clip's sky masks ("sky"), never over a head
 *   studyShot  87.02 - 89.80  clip sch_study (sch_study_a -> _b), locked off: evening self-study from the back,
 *                             books stacked like city blocks, every pen moving; the Teen near on the right
 *                             lifts his head to the moon in the window (88.1) and goes back to his page (89.4).
 *                             Touch: the moon answers his look: its halo swells from the beat he looks up
 *                             (88.09) to the next and ebbs as he goes back to his page (gone by the bar 89.75)
 *   exam       107.53 - 111.97  clip sch_hall (sch_hall_a -> _b), pushing in: the exam in June (18, the summer
 *                             shirt), every pen moving, the fans turning; he looks up at the clock on the bar
 *                             109.75 and back down by 111.0. Touch (with examClose): dust turning in the June
 *                             sunlight across the room, before the clock he looks up at, never on him; each
 *                             speck catches the light on its own beat of four, so the air glints on the beats
 *                             the clock will tick on
 *   examClose  111.97 - 114.19  clip sch_face (sch_face_a -> _b), locked off, facing him close: the pen runs
 *                             along the line, sweat runs down his temple (112.9), he pushes his glasses up
 *                             (113.6); behind him the windows' glare, out of focus. Touch: the same dust,
 *                             larger, before the dark blackboard left of his hair (never on his face or hands)
 *   clockShot  114.19 - 116.42  clip sch_tick (sch_tick_a alone): the clock face in the June glare, the fan's
 *                             shadow sweeping the sunlit wall; its hands are code: the second hand ticks on
 *                             the beats and reaches the hour on the bell; the light whitens toward it
 *   examBell   116.42 - 118.64  clip sch_bell (sch_face_b -> sch_bell_b), the close again: the bell; the pen
 *                             goes down (116.9), he leans back and breathes out, then smiles up at the window
 *                             light (117.7). Touch: the bell is struck: the picture jolts three pixels and
 *                             settles in five frames (116.42)
 */
import {Cam, Frame} from '../kit/frame';
import {BEAT_S, beatTime, pulse} from '../kit/timeline';
import {RGB, TAU, clamp, css, fract, glow, lerp, ramp, rnd, smooth} from '../kit/core';
import type {Clock} from '../film/shots';
import {clipCam, clipShot, inSky} from '../kit/art';

// ---- the night window: stars on the off-beats ------------------------------------------------------------
type Star = readonly [number, number, number]; // x, y (film px), how bright at rest 0..1
/** Stars in the open panes of sch_dormwide (read off its frames: sky that nothing crosses, clear of the
 *  moon's glow and the window's bars). */
const DORM_STARS: Star[] = [[943, 467, 0.5], [948, 528, 0.35], [988, 443, 0.7], [1031, 475, 0.45],
  [1051, 430, 0.4], [1093, 512, 0.55], [1169, 508, 0.4], [1175, 406, 0.65]];
/** Stars in the big window of sch_bunks: only where its sky masks are open on every frame (no head ever
 *  comes there, so none of them blinks with the mask). */
const BUNK_STARS: Star[] = [[723, 306, 0.6], [798, 319, 0.4], [816, 483, 0.5], [894, 341, 0.7], [936, 500, 0.35],
  [983, 335, 0.45], [1007, 470, 0.6], [1060, 516, 0.4], [1138, 515, 0.5], [1225, 320, 0.65]];

/** Each star brightens on its own off-beat (the "and" between two beats), every fourth one, phased so that a
 *  few catch it together, and dims over a fifth of a second. Light only (screen). */
function stars(F: Frame, list: ReadonlyArray<Star>, seed: number, size = 1): void {
  const c = F.ctx;
  c.save();
  c.globalCompositeOperation = 'screen';
  list.forEach(([x, y, base], i) => {
    const ph = Math.floor(rnd(i, seed) * 4);
    const p = pulse(F.t - BEAT_S / 2, 4, 0.2, ph);
    const a = clamp(base * (0.55 + 0.45 * p) + 0.35 * p);
    glow(c, x, y, (5 + 4 * p) * size, [0.8, 0.88, 1], 0.45 * a, 'screen', 2);
    c.fillStyle = css([0.95, 0.97, 1], a);
    c.beginPath();
    c.arc(x, y, 1.1 * size, 0, TAU);
    c.fill();
  });
  c.restore();
}

export function dormShot(F: Frame): void {
  clipShot('sch_dormwide')(F);
  F.screen(() => stars(F, DORM_STARS, 3, 0.8));
}

export function dormClose(F: Frame): void {
  clipShot('sch_bunks')(F);
  F.layer(1, () => inSky(F, 'sch_bunks', () => stars(F, BUNK_STARS, 5)));
}

// ---- night study: the moon answers his look ----------------------------------------------------------------
/** The moon in the left window of sch_study (film px; nobody crosses the pane round it). */
const MOON: [number, number] = [379, 417];

export function studyShot(F: Frame): void {
  const t = F.t;
  clipShot('sch_study')(F);
  // he looks up on the beat 158 (88.09); the light swells to the next beat and ebbs as he looks down
  const k = ramp(t, beatTime(158), beatTime(159)) * (1 - ramp(t, beatTime(160), 89.75));
  F.screen(() => {
    glow(F.ctx, MOON[0], MOON[1], 64, [0.85, 0.92, 1], 0.32 * k, 'screen', 2);
    glow(F.ctx, MOON[0], MOON[1], 22, [1, 1, 1], 0.25 * k, 'screen', 1.5);
  });
}

// ---- the June sunlight: dust that glints on the beats ------------------------------------------------------
type Box = readonly [number, number, number, number];
/** The sunlit air of sch_hall where dust can be seen (film px of the clip as drawn): across the room
 *  between the windows and the sunlit wall, before the clock and the top of the blackboard (against the
 *  bright windows and walls it would vanish), above the back rows. His head is at x 1150 to 1260: clear. */
const HALL_DUST: Box = [600, 290, 1110, 480];
/** The same air in sch_face: before the dark blackboard, left of his hair; his face and hands stay clear. */
const FACE_DUST: Box = [390, 300, 760, 560];

/** Dust turning slowly in sunlight inside a box: tiny warm specks drifting up and round, faded toward the
 *  box's edges (so the wrap never shows); each catches the light on its own beat of four. */
function sunDust(F: Frame, box: Box, n: number, seed: number, size = 1, alpha = 1): void {
  const c = F.ctx;
  const t = F.t;
  const [x0, y0, x1, y1] = box;
  const col: RGB = [1, 0.94, 0.8];
  c.save();
  c.globalCompositeOperation = 'screen';
  for (let i = 0; i < n; i++) {
    const ph = rnd(i, seed + 1) * TAU;
    const sp = 0.25 + 0.35 * rnd(i, seed + 2);
    const u = fract(rnd(i, seed + 3) + 0.006 * t + 0.035 * Math.sin(t * sp + ph));
    const v = fract(rnd(i, seed + 4) - 0.012 * t * (0.6 + rnd(i, seed + 5)) + 0.025 * Math.cos(t * sp * 1.3 + ph));
    const edge = Math.sin(Math.PI * u) * Math.sin(Math.PI * v);
    const p = pulse(t, 4, 0.22, Math.floor(rnd(i, seed + 6) * 4));
    const a = alpha * edge * (0.22 + 0.2 * rnd(i, seed + 7) + 0.6 * p);
    if (a < 0.01) continue;
    const x = lerp(x0, x1, u);
    const y = lerp(y0, y1, v);
    const r = (0.8 + 1.1 * rnd(i, seed + 8)) * size;
    glow(c, x, y, r * 4, col, 0.35 * a, 'screen', 2);
    c.fillStyle = css(col, a);
    c.beginPath();
    c.arc(x, y, r, 0, TAU);
    c.fill();
  }
  c.restore();
}

export function exam(F: Frame, s: Clock): void {
  clipCam(F, 'sch_hall', Cam.lerp(Cam.at(960, 540, 1.0), Cam.at(1060, 585, 1.13), smooth(s.u)));
  F.layer(1, () => sunDust(F, HALL_DUST, 30, 11));
  F.post.bright = 1 + 0.05 * smooth(s.u);
}

export function examClose(F: Frame, s: Clock): void {
  clipShot('sch_face')(F);
  F.screen(() => sunDust(F, FACE_DUST, 18, 31, 1.6, 0.9));
  F.post.bright = 1.05 + 0.04 * s.u;
}

/** The clock's centre on sch_tick_a and the radius its hands reach to (film pixels). */
const CLOCK: [number, number, number] = [960, 455, 300];

export function clockShot(F: Frame, s: Clock): void {
  const t = F.t;
  const g = ramp(t, 115.3, 116.42);
  clipShot('sch_tick')(F);
  F.screen(() => hands(F, t));
  F.post.bright = 1.04 + 0.25 * g;
  F.post.sat = 1 - 0.3 * g;
  void s;
}

/** The time on the clock: a second a beat, so the second hand ticks on the beats; it comes to the hour
 *  exactly on the bell (116.42). Each tick overshoots a little and settles. */
function hands(F: Frame, t: number): void {
  const c = F.ctx;
  const [cx, cy, R] = CLOCK;
  const beats = (t - 116.42) / BEAT_S;
  const n = Math.floor(beats);
  const f = beats - n;
  const sec = n + Math.min(1, f / 0.08) + 0.06 * Math.exp(-f * 18) * Math.sin(f * 40) * (f > 0.08 ? 1 : 0);
  const min = sec / 60;
  const ang = (turns: number) => turns * TAU - Math.PI / 2;
  const hand = (a: number, len: number, w: number, col: string, back = 0.12) => {
    c.strokeStyle = col;
    c.lineWidth = w;
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(cx - Math.cos(a) * R * back, cy - Math.sin(a) * R * back);
    c.lineTo(cx + Math.cos(a) * R * len, cy + Math.sin(a) * R * len);
    c.stroke();
  };
  hand(ang(11 / 12 + min / 720), 0.5, 13, 'rgba(34,30,36,0.92)');
  hand(ang(min / 60), 0.78, 9, 'rgba(34,30,36,0.92)');
  hand(ang(sec / 60), 0.86, 3.5, 'rgba(176,40,36,0.95)', 0.2);
  c.fillStyle = 'rgba(34,30,36,1)';
  c.beginPath();
  c.arc(cx, cy, 11, 0, TAU);
  c.fill();
}

/** The bell's jolt, frame by frame from 116.42 (film px the picture moves): struck, it shudders and settles. */
const JOLT: ReadonlyArray<readonly [number, number]> = [[0.6, 3], [-0.5, -2.2], [0.3, 1.4], [-0.2, -0.8], [0, 0.3]];

export function examBell(F: Frame, s: Clock): void {
  const k = Math.floor((F.t - 116.42) * 30 + 1e-6);
  const [dx, dy] = k >= 0 && k < JOLT.length ? JOLT[k] : [0, 0];
  // a hair larger than the frame for the whole shot, so that the jolt never shows an edge
  clipCam(F, 'sch_bell', Cam.at(960 - dx, 540 - dy, 1.006));
  F.post.bright = 1.12 - 0.07 * smooth(clamp(s.t / 1.5));
}
