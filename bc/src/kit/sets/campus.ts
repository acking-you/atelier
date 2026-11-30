/**
 * sets/campus: the university of part 3, front elevations in world units (metres times m, 100 at
 * parallax 1; x the left edge, yG the ground line). Built from sets/build facades and sets/windows
 * grids, each building one cached picture per light, lit windows blooming at night.
 *
 *   campusGate(F, x, yG, o)       a tall, proud gate: two 13 m stone piers, a deep 22 m lintel with
 *                                 a gilt bar of abstract marks, wing walls with railings, two guard
 *                                 booths; x the opening's centre. The opening is left empty for an
 *                                 avenue of trees (the nature kit) -> {opening, lintel, avenue}
 *   teachingBlock(F, x, yG, o)    red brick and white bands, six storeys, ribbon windows, a glass
 *                                 entrance hall with steps -> {rect, door, windows}
 *   dormBlock(F, x, yG, o)        a tall dorm: balconies with laundry, rails, varied curtains, a
 *                                 lit pattern under control (o.lit(i, j)) -> {rect, windows, balconies}
 *   libraryHall(F, x, yG, o)      a broad library: a colonnade, a tall window grid, wide steps
 *                                 -> {rect, door, steps}
 *
 *   F.layer(0.6, () => { libraryHall(F, 0, 820, {m: 45}); dormBlock(F, 1800, 820, {m: 45}); });
 */
import type {Frame} from '../frame';
import {Pt, css, mix, rnd, shade} from '../core';
import {C, M, Rect, ao, cached, emit, face, faceW, glowAt, hkey, lkey, look, rr, shadow, sideFace, surf, WARM} from './paint';
import {facade, marks, railing, steps, wall} from './build';
import {Grid, gridBloom, gridRect, winPal} from './windows';

const BRICK = C('#B8624A');
const WHITE = C('#EEEAE0');
const STONE = C('#D6CFC0');

/** The university gate (see the header): two tall stone piers (13 m) stepping in toward their
 *  tops, a deep lintel spanning 22 m with a gilt bar of abstract marks, lower wing walls and two
 *  guard booths. The opening is left empty: an avenue of trees (the nature kit) runs back through
 *  it from avenue[0] to avenue[1] on the ground line. */
export function campusGate(F: Frame, x: number, yG: number, o: {m?: number; seed?: number} = {}): {opening: Rect; lintel: Rect; avenue: [Pt, Pt]} {
  const m = o.m ?? M;
  const c = F.ctx;
  const gw = 22 * m;
  const ph = 13 * m;
  const pw = 3.6 * m;
  const lh = 2.6 * m;
  const lintel = {x: x - gw / 2 - pw - 0.6 * m, y: yG - ph - lh, w: gw + 2 * pw + 1.2 * m, h: lh};
  const wing = 10 * m;
  cached(F, hkey('cgate2', m, o.seed ?? 0, lkey(F)), lintel.x - wing - 1 * m, lintel.y - 1.2 * m, lintel.w + 2 * wing + 2 * m, yG - lintel.y + 1.4 * m, (cc) => {
    const k = look(F);
    const wf = faceW(F, 'front');
    for (const s of [-1, 1]) {
      const px = s < 0 ? x - gw / 2 - pw : x + gw / 2;
      // the pier: a base course, the shaft, a set-back upper stage, inner reveal toward the opening
      wall(F, cc, px - 0.3 * m, yG - 1.6 * m, pw + 0.6 * m, 1.6 * m, shade(STONE, -0.08), {m, seed: 40 + s, wear: 0.8});
      wall(F, cc, px, yG - ph, pw, ph - 1.6 * m, STONE, {m, seed: 30 + s, wear: 0.7, cracks: 1, corners: 1});
      cc.fillStyle = css(face(F, shade(STONE, 0.03), 'front'));
      cc.fillRect(px + 0.35 * m, yG - ph + 1.2 * m, pw - 0.7 * m, ph - 4.5 * m);
      cc.fillStyle = css(face(F, STONE, 'top'));
      cc.fillRect(px + 0.35 * m, yG - ph + 1.2 * m, pw - 0.7 * m, 0.08 * m);
      // the inner reveal the camera sees a sliver of, in shade or sun
      cc.fillStyle = css(face(F, STONE, sideFace(F, -s)));
      cc.fillRect(s < 0 ? px + pw : px - 0.5 * m, yG - ph, 0.5 * m, ph);
      // string courses
      for (const hy of [3.2, 7.4]) {
        cc.fillStyle = css(face(F, shade(STONE, -0.05), 'front'));
        cc.fillRect(px - 0.1 * m, yG - hy * m, pw + 0.2 * m, 0.22 * m);
        shadow(F, cc, wf, {x: px, y: yG - hy * m + 0.22 * m, w: pw, h: m}, (p) => p.rect(px - m, yG - hy * m + 0.22 * m, pw + 2 * m, k.sdy * 0.25 * m), 0.04 * m);
      }
    }
    // the lintel: a deep beam with a cornice, its shadow on the piers' tops
    wall(F, cc, lintel.x, lintel.y, lintel.w, lintel.h, shade(STONE, 0.04), {m, seed: 33, wear: 0.5, foot: false});
    cc.fillStyle = css(face(F, shade(STONE, 0.06), 'front'));
    cc.fillRect(lintel.x - 0.4 * m, lintel.y - 0.5 * m, lintel.w + 0.8 * m, 0.55 * m);
    cc.fillStyle = css(face(F, STONE, 'top'));
    cc.fillRect(lintel.x - 0.4 * m, lintel.y - 0.5 * m, lintel.w + 0.8 * m, 0.1 * m);
    shadow(F, cc, wf, {x: x - gw / 2 - pw, y: lintel.y + lintel.h, w: gw + 2 * pw, h: ph}, (p) =>
      p.rect(lintel.x, lintel.y + lintel.h, lintel.w, k.sdy * 1.6 * m), 0.25 * m);
    ao(F, cc, {x: x - gw / 2, y: lintel.y + lintel.h, w: gw, h: 2 * m}, 'top', 1.2 * m, 0.0);
    // the name bar: dark stone with gilt abstract marks (never characters)
    const nb = {x: x - gw * 0.36, y: lintel.y + lh * 0.22, w: gw * 0.72, h: lh * 0.56};
    cc.fillStyle = css(face(F, C('#5A5048'), 'front'));
    cc.beginPath();
    rr(cc, nb.x, nb.y, nb.w, nb.h, 0.08 * m);
    cc.fill();
    marks(cc, nb.x + nb.w * 0.08, nb.y + nb.h * 0.2, nb.w * 0.84, nb.h * 0.6, css(face(F, C('#D8B460'), 'front')), 7, 6);
    // wing walls with railings, and a guard booth on each side
    for (const s of [-1, 1]) {
      const wx = s < 0 ? lintel.x - wing : lintel.x + lintel.w;
      wall(F, cc, wx, yG - 2.2 * m, wing, 2.2 * m, STONE, {m, seed: 36 + s, wear: 0.8, plinth: 0.4 * m});
      railing(F, cc, wx, wx + wing, yG - 3.4 * m, 1.2 * m, C('#5A626A'), {m, bars: 6, gap: 2 * m});
      const bx = s < 0 ? x - gw / 2 - pw - 4.6 * m : x + gw / 2 + pw + 1.0 * m;
      wall(F, cc, bx, yG - 3.2 * m, 3.4 * m, 3.2 * m, WHITE, {m, seed: 35 + s, wear: 0.5, eave: 0.3 * m});
      cc.fillStyle = css(mix(surf(F, C('#3E5266'), 0.3), F.light.upper, 0.2 * (1 - k.night)));
      cc.fillRect(bx + 0.4 * m, yG - 2.5 * m, 2.6 * m, 1.2 * m);
      cc.fillStyle = css(face(F, C('#8A8C90'), 'top'));
      cc.fillRect(bx - 0.2 * m, yG - 3.5 * m, 3.8 * m, 0.3 * m);
    }
  });
  const k = look(F);
  if (k.night > 0.02) {
    glowAt(c, x, lintel.y + lintel.h * 0.5, lintel.w * 0.35, emit(F, WARM), 0.22 * k.night, 0.3);
    for (const s of [-1, 1]) glowAt(c, x + s * (gw / 2 + pw + 2.7 * m), yG - 1.9 * m, 2 * m, emit(F, WARM), 0.35 * k.night, 0.6);
  }
  return {opening: {x: x - gw / 2, y: yG - ph, w: gw, h: ph}, lintel, avenue: [[x - gw * 0.3, yG], [x + gw * 0.3, yG]]};
}

function liveWindows(F: Frame, g: Grid, m: number): Rect[][] {
  gridBloom(F, g, winPal(F, g.kind, 'front', m), 0.9);
  const out: Rect[][] = [];
  for (let j = 0; j < g.rows; j++) {
    const row: Rect[] = [];
    for (let i = 0; i < g.cols; i++) row.push(gridRect(g, i, j));
    out.push(row);
  }
  return out;
}

/** A teaching block (see the header). */
export function teachingBlock(F: Frame, x: number, yG: number, o: {m?: number; seed?: number; floors?: number; bays?: number; lit?: number} = {}): {rect: Rect; door: Rect; windows: Rect[][]} {
  const m = o.m ?? M;
  const sd = o.seed ?? 3;
  const floors = o.floors ?? 6;
  const bays = o.bays ?? 10;
  const bw = 3.8 * m;
  const fh = 3.8 * m;
  const W = bays * bw;
  const H = floors * fh + 1.2 * m;
  const y = yG - H;
  const door = {x: x + W * 0.4, y: yG - 3.4 * m, w: W * 0.2, h: 3.4 * m};
  const g: Grid = {x: x + 0.35 * m, y: y + 1.2 * m + 0.9 * m, cols: bays, rows: floors - 1, w: bw - 0.7 * m, h: 2.0 * m, gx: bw, gy: fh,
    kind: 'school', seed: sd, frac: {lit: o.lit ?? 0.55, curtains: 0.5, plants: 0.08}};
  cached(F, hkey('tblock', sd, floors, bays, m, o.lit ?? 0.55, lkey(F)), x - 1 * m, y - 1 * m, W + 2 * m, H + 1.2 * m, (cc) => {
    const k = look(F);
    facade(F, cc, {x, y, w: W, h: H, base: BRICK, m, seed: sd, wear: 0.6, plinth: 0.8 * m, plinthCol: C('#8A8478'), eave: 0.4 * m, grids: [g],
      bands: Array.from({length: floors}, (_, f) => ({y: y + 1.2 * m + f * fh + 3.0 * m, h: 0.4 * m, col: WHITE, depth: 0.25 * m}))});
    // the parapet, a white cornice
    cc.fillStyle = css(face(F, WHITE, 'front'));
    cc.fillRect(x - 0.3 * m, y, W + 0.6 * m, 1.2 * m);
    cc.fillStyle = css(face(F, WHITE, 'top'));
    cc.fillRect(x - 0.3 * m, y, W + 0.6 * m, 0.12 * m);
    // the glass entrance hall stepping forward
    cc.fillStyle = css(mix(surf(F, C('#3E5266'), 0.3), F.light.upper, 0.25 * (1 - k.night)));
    cc.fillRect(door.x - 1 * m, yG - 4.4 * m, door.w + 2 * m, 4.4 * m);
    cc.fillStyle = css(face(F, C('#C8CCD0'), 'front'));
    for (let i = 0; i <= 6; i++) cc.fillRect(door.x - 1 * m + (i * (door.w + 2 * m)) / 6 - 0.05 * m, yG - 4.4 * m, 0.1 * m, 4.4 * m);
    cc.fillRect(door.x - 1.3 * m, yG - 4.7 * m, door.w + 2.6 * m, 0.35 * m);
    steps(F, cc, door.x - 1.5 * m, yG, door.w + 3 * m, 3, 0.15 * m, STONE, {m, inset: 0.3 * m});
  });
  const k = look(F);
  if (k.night > 0.02) glowAt(F.ctx, door.x + door.w / 2, yG - 2 * m, door.w, emit(F, WARM), 0.4 * k.night, 0.6);
  return {rect: {x, y, w: W, h: H}, door, windows: liveWindows(F, g, m)};
}

/** A dorm block (see the header); lit(i, j) chooses lit rooms (row j from the top). */
export function dormBlock(F: Frame, x: number, yG: number, o: {m?: number; seed?: number; floors?: number; bays?: number;
  lit?: number | ((i: number, j: number) => number)} = {}): {rect: Rect; windows: Rect[][]; balconies: Array<[Pt, Pt]>} {
  const m = o.m ?? M;
  const sd = o.seed ?? 6;
  const floors = o.floors ?? 7;
  const bays = o.bays ?? 8;
  const bw = 3.4 * m;
  const fh = 3.1 * m;
  const W = bays * bw;
  const H = floors * fh + 0.9 * m;
  const y = yG - H;
  const litF = o.lit;
  const g: Grid = {x: x + 0.7 * m, y: y + 0.9 * m + 0.4 * m, cols: bays, rows: floors, w: bw - 1.4 * m, h: 1.7 * m, gx: bw, gy: fh,
    kind: 'home', seed: sd, jitter: 0.05, frac: {lit: typeof litF === 'number' ? litF : 0.6, curtains: 0.8, laundry: 0.35, plants: 0.2, ac: 0.4},
    state: typeof litF === 'function' ? (i, j, s) => { s.lit = litF(i, j); } : undefined};
  const litKey = typeof litF === 'function' ? Array.from({length: bays * floors}, (_, n) => litF(n % bays, Math.floor(n / bays)) > 0.5 ? 1 : 0).join('') : String(litF ?? '');
  const balconies: Array<[Pt, Pt]> = [];
  for (let j = 0; j < floors; j++) balconies.push([[x, y + 0.9 * m + (j + 1) * fh - 0.1 * m], [x + W, y + 0.9 * m + (j + 1) * fh - 0.1 * m]]);
  cached(F, hkey('dorm', sd, floors, bays, m, litKey, lkey(F)), x - 1 * m, y - 1 * m, W + 2 * m, H + 1.2 * m, (cc) => {
    facade(F, cc, {x, y, w: W, h: H, base: C('#E8DCC4'), m, seed: sd, wear: 1.0, plinth: 0.7 * m, cracks: 2, eave: 0.3 * m, grids: [g]});
    // a balcony slab and rail under every row of rooms, the rail's shadow on the wall
    for (const [[a, by], [b]] of balconies) {
      cc.fillStyle = css(face(F, WHITE, 'front'));
      cc.beginPath();
      rr(cc, a, by, b - a, 0.22 * m, 0.03 * m);
      cc.fill();
      railing(F, cc, a + 0.1 * m, b - 0.1 * m, by - 1.0 * m, 1.0 * m, C('#8E949A'), {m, bars: 5, gap: bw,
        onto: {r: {x: a, y: by - 2.8 * m, w: b - a, h: 2.8 * m}, depth: 0.8 * m}});
    }
    cc.fillStyle = css(face(F, shade(C('#E8DCC4'), -0.04), 'front'));
    cc.fillRect(x - 0.2 * m, y, W + 0.4 * m, 0.9 * m);
  });
  return {rect: {x, y, w: W, h: H}, windows: liveWindows(F, g, m), balconies};
}

/** The library (see the header). */
export function libraryHall(F: Frame, x: number, yG: number, o: {m?: number; seed?: number; lit?: number} = {}): {rect: Rect; door: Rect; steps: Pt} {
  const m = o.m ?? M;
  const sd = o.seed ?? 9;
  const W = 40 * m;
  const H = 16 * m;
  const y = yG - H - 1.2 * m;
  const base = yG - 1.2 * m; // the building stands on a podium of steps
  const door = {x: x + W * 0.42, y: base - 4.5 * m, w: W * 0.16, h: 4.5 * m};
  const g: Grid = {x: x + 2.6 * m, y: y + 2.4 * m, cols: 12, rows: 3, w: 2.2 * m, h: 3.2 * m, gx: 3.0 * m, gy: 3.8 * m, kind: 'office', seed: sd,
    frac: {lit: o.lit ?? 0.8, curtains: 0.1, fig: 0.3}, skip: (i, j) => j === 2 && i >= 5 && i <= 6};
  let stepTop: Pt = [x + W / 2, base];
  cached(F, hkey('lib', sd, m, o.lit ?? 0.8, lkey(F)), x - 3 * m, y - 1.2 * m, W + 6 * m, H + 2.6 * m, (cc) => {
    const k = look(F);
    facade(F, cc, {x, y, w: W, h: H, base: STONE, m, seed: sd, wear: 0.5, eave: 1.0 * m, plinth: 0.6 * m, grids: [g],
      bands: [{y: y + 1.6 * m, h: 0.3 * m, col: shade(STONE, -0.05)}]});
    // the cornice
    cc.fillStyle = css(face(F, shade(STONE, 0.04), 'front'));
    cc.fillRect(x - 0.8 * m, y - 1.2 * m, W + 1.6 * m, 1.4 * m);
    cc.fillStyle = css(face(F, STONE, 'under'));
    cc.fillRect(x - 0.8 * m, y + 0.1 * m, W + 1.6 * m, 0.2 * m);
    // the colonnade before the ground floor: columns with their shadows on the wall
    const cols = 10;
    const sh = new Path2D();
    for (let i = 0; i < cols; i++) {
      const cx = x + 2 * m + (i * (W - 4 * m)) / (cols - 1);
      sh.rect(cx - 0.4 * m + k.sdx * 1.5 * m, base - 5.6 * m, 0.8 * m, 5.6 * m);
    }
    shadow(F, cc, faceW(F, 'front'), {x, y: base - 6 * m, w: W, h: 6 * m}, (p) => p.addPath(sh), 0.2 * m, 0.7);
    cc.fillStyle = css(surf(F, C('#2E3A44'), 0.2));
    cc.fillRect(door.x, door.y, door.w, door.h);
    for (let i = 0; i < cols; i++) {
      const cx = x + 2 * m + (i * (W - 4 * m)) / (cols - 1);
      cc.fillStyle = css(face(F, STONE, sideFace(F, -1)));
      cc.fillRect(cx - 0.4 * m, base - 5.8 * m, 0.25 * m, 5.8 * m);
      cc.fillStyle = css(face(F, shade(STONE, 0.04), 'front'));
      cc.fillRect(cx - 0.15 * m, base - 5.8 * m, 0.3 * m, 5.8 * m);
      cc.fillStyle = css(face(F, STONE, sideFace(F, 1)));
      cc.fillRect(cx + 0.15 * m, base - 5.8 * m, 0.25 * m, 5.8 * m);
    }
    cc.fillStyle = css(face(F, STONE, 'front'));
    cc.fillRect(x, base - 6.3 * m, W, 0.5 * m);
    stepTop = steps(F, cc, x - 2 * m, yG, W + 4 * m, 8, 0.15 * m, STONE, {m, inset: 0.3 * m});
  });
  const k = look(F);
  if (k.night > 0.02) glowAt(F.ctx, door.x + door.w / 2, base - 2 * m, door.w, emit(F, WARM), 0.45 * k.night, 0.6);
  liveWindows(F, g, m);
  return {rect: {x, y, w: W, h: H}, door, steps: stepTop};
}

export {rnd};
