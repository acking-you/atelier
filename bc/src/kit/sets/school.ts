/**
 * sets/school: the county-town school of part 2. The teaching building (five storeys, open
 * corridors along the front behind solid parapets with a rail, columns throwing their shadows onto
 * the classroom wall, the slab above each corridor shading its windows, a stair tower with a name
 * board of abstract marks, a red banner, pot plants on the parapets, wear and rain streaks), the
 * school gate (pillars, a blank name plate, a sliding gate), the playground (running track,
 * basketball hoops, a flagpole).
 *
 * The windows are a varied grid (sets/windows, kind 'school'): blue or cream curtains in different
 * states, some panes slid open with a curtain lifting out, plants on sills, bars on the ground
 * floor, lit classrooms at night. The static building is one cached picture per light; windows
 * that fly open (part 2's paper flock) are drawn live, the moving pane in line art.
 *
 * Sizes in metres times m (default 100 at parallax 1); x the left edge, yG the ground line.
 *
 *   F.layer(0.7, () => {
 *     const b = teachingBuilding(F, 0, 800, {m: 40, open: (i, j) => F.ramp(119 + i * 0.05, 119.6)});
 *     // b.windows[j][i]: window of bay i on floor j (0 = ground); b.corridors[j]: [left, right] of
 *     // floor j's corridor deck; b.shadow(len): the cast shadow polygon on the ground
 *     castShadow(F, F.ctx, b.shadow(900));
 *   });
 *   F.layer(1, () => { playground(F, -400, 2400, 820, 1050); hoop(F, 300, 900); flagpole(F, 1500, 900); });
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, mix, rnd, shade} from '../core';
import {
  C, COOL, Ctx, M, Rect, ao, cached, emit, face, faceW, glowAt, grad, hkey, lkey, look, rr, shadow, sideFace,
  surf, surfS,
} from './paint';
import {banner, marks, pottedPlant, railing, wall} from './build';
import {Grid, drawWindow, gridBloom, gridRect, gridRects, gridState, winPal, windows, autoState} from './windows';

const CREAM = C('#EDE6D6');
const BAND = C('#C8553E');
const RAIL = C('#E4E0D6');

export interface SchoolAnchors {
  rect: Rect;
  /** windows[j][i]: bay i on floor j (0 = ground floor). */
  windows: Rect[][];
  /** corridors[j]: [left, right] points of floor j's corridor deck (where people stand). */
  corridors: Array<[Pt, Pt]>;
  /** The cast shadow on the ground for a shadow of length len toward dir (the sunset sweep). */
  shadow: (len: number, dir?: -1 | 1) => Pt[];
}

export interface SchoolOpts {
  m?: number; floors?: number; bays?: number; seed?: number;
  /** 0..1: window of bay i on floor j slides open (live, line art). */
  open?: (i: number, j: number) => number;
  lit?: number; // the fraction of classrooms lit at night
}

/** The teaching building, front elevation (see the header). */
export function teachingBuilding(F: Frame, x: number, yG: number, o: SchoolOpts = {}): SchoolAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const floors = o.floors ?? 5;
  const bays = o.bays ?? 12;
  const sd = o.seed ?? 1;
  const bw = 3.6 * m;
  const fh = 3.5 * m;
  const stairW = 4.4 * m;
  const W = bays * bw + stairW;
  const roofH = 1.3 * m;
  const h = floors * fh + roofH;
  const y = yG - h;
  const stairAt = Math.floor(bays / 2);
  const bx = (i: number) => x + i * bw + (i >= stairAt ? stairW : 0);
  const sx0 = x + stairAt * bw;
  const yB = (j: number) => yG - j * fh; // the floor line of floor j
  const lit = o.lit ?? 0.85;
  // two grids, left and right of the stair tower; grid rows count from the top
  const mk = (i0: number, n: number, s: number): Grid => ({
    x: bx(i0) + 0.2 * bw, y: yB(floors - 1) - 2.75 * m, cols: n, rows: floors, w: 0.6 * bw, h: 1.9 * m, gx: bw, gy: fh,
    kind: 'school', seed: sd * 31 + s, frac: {lit, curtains: 0.6, plants: 0.12, fig: 0.45},
    state: (i, jr, st) => {
      if (jr === floors - 1) st.guard = rnd(i, sd + s + 7) < 0.6;
      const q = rnd(i * 13 + jr, sd + s + 8);
      // every classroom keeps its curtains its own way: bare, pushed to one side, half drawn,
      // drawn against the sun, or a roller blind pulled part way
      if (q < 0.18) st.curtain = 0;
      else {
        st.curtainKind = q < 0.45 ? 1 : q < 0.62 ? 3 : 0;
        st.curtain = st.curtainKind === 3 ? 0.25 + 0.5 * rnd(i, sd + s + 9) : 0.2 + 0.75 * rnd(i + jr, sd + s + 10);
      }
      st.refl = 0.2 + 0.8 * rnd(i * 3 + jr, sd + s + 11);
    },
  });
  const gL = mk(0, stairAt, 0);
  const gR = mk(stairAt, bays - stairAt, 1);
  const winR = (i: number, j: number): Rect => i < stairAt ? gridRect(gL, i, floors - 1 - j) :
    gridRect(gR, i - stairAt, floors - 1 - j);
  const slid = (i: number, j: number) => rnd(i * 7 + j * 101, sd + 40) < 0.2;
  const key = hkey('school2', sd, floors, bays, m, lit, lkey(F));
  cached(F, key, x - 0.6 * m, y - 2.2 * m, W + 1.2 * m, h + 2.3 * m, (cc) => {
    const k = look(F);
    const wf = faceW(F, 'front');
    const R = {x, y, w: W, h};
    const stains = [...gridRects(gL), ...gridRects(gR)];
    wall(F, cc, x, y, W, h, CREAM, {m, seed: sd, wear: 0.9, stains, plinth: 0.55 * m, plinthCol: C('#A9A196'),
      cracks: 2, corners: 0.8, moss: 0.3});
    // the classroom wall in each corridor's shade: the slab above throws a band down the windows
    for (let j = 0; j < floors; j++) {
      const top = yB(j) - fh;
      shadow(F, cc, wf, {x, y: top, w: W, h: fh}, (p) => p.rect(x - m, top, W + 2 * m, 0.3 * m + k.sdy * 1.9 * m),
        0.25 * m * (1 + 2 * k.soft), 0.8);
      ao(F, cc, {x, y: top, w: W, h: fh}, 'top', 0.5 * m, 0.22);
    }
    const P = winPal(F, 'school', 'front', m);
    windows(F, cc, gL, P, R);
    windows(F, cc, gR, P, R);
    // panes slid open: the room behind, a curtain lifting out of the gap
    for (let j = 0; j < floors; j++) for (let i = 0; i < bays; i++) {
      if (!slid(i, j)) continue;
      const r = winR(i, j);
      const q = rnd(i + j * 17, sd + 41) < 0.5 ? 0 : 3;
      const px = r.x + (r.w * q) / 4 + 0.03 * m;
      const pw = r.w / 4 - 0.06 * m;
      const st = gridState(i < stairAt ? gL : gR, i < stairAt ? i : i - stairAt, floors - 1 - j);
      const room = st.lit * P.night > 0.05 ? mix(P.cool, C('#56606A'), 0.35) : shade(P.deep, -0.08);
      cc.fillStyle = css(room);
      cc.fillRect(px, r.y + r.h * 0.26, pw, r.h * 0.72);
      cc.fillStyle = css(P.curtain[st.curtainCol % P.curtain.length]);
      cc.beginPath();
      cc.moveTo(px + pw * 0.1, r.y + r.h * 0.27);
      cc.quadraticCurveTo(px + pw * 1.3, r.y + r.h * 0.5, px + pw * 0.9, r.y + r.h * 0.85);
      cc.lineTo(px + pw * 0.3, r.y + r.h * 0.8);
      cc.quadraticCurveTo(px + pw * 0.6, r.y + r.h * 0.5, px + pw * 0.1, r.y + r.h * 0.27);
      cc.fill();
    }
    // columns between bays (lit fronts, their shadows thrown onto the classroom wall)
    const cw = 0.42 * m;
    const colX: number[] = [];
    for (let i = 0; i <= bays; i++) if (i !== stairAt) colX.push(i < stairAt ? bx(i) : bx(i) - (i === bays ? 0 : 0));
    colX.push(sx0);
    const sh = new Path2D();
    for (const cxx of colX) sh.rect(cxx - cw / 2 + k.sdx * 1.9 * m, y + roofH, cw, h - roofH);
    shadow(F, cc, wf, {x, y: y + roofH, w: W, h: h - roofH}, (p) => p.addPath(sh), 0.15 * m * (1 + 3 * k.soft), 0.75);
    for (const cxx of colX) {
      cc.fillStyle = grad(cc, cxx - cw / 2, 0, cxx + cw / 2, 0, [[0, css(face(F, CREAM, sideFace(F, -1)))],
        [0.18, css(face(F, CREAM, 'front'))], [0.82, css(face(F, CREAM, 'front'))], [1, css(face(F, CREAM, sideFace(F, 1)))]]);
      cc.fillRect(cxx - cw / 2, y + roofH, cw, h - roofH);
    }
    // the stair tower: a plain block stepping forward, small windows on the half landings
    wall(F, cc, sx0, y - 0.9 * m, stairW, h + 0.9 * m, shade(CREAM, -0.025), {m, seed: sd + 3, wear: 1.1, plinth: 0.55 * m,
      plinthCol: C('#A9A196'), corners: 1});
    const Ps = winPal(F, 'home', 'front', m);
    for (let j = 0; j < floors; j++) {
      const r = {x: sx0 + stairW * 0.36, y: yB(j) - fh * 0.5 - 1.25 * m, w: stairW * 0.28, h: 1.1 * m};
      drawWindow(F, cc, r, autoState('home', sd + 5, 0, j, floors, {curtains: 0, lit: 1, fig: 0, plants: 0, ac: 0}), Ps);
    }
    // the name board on the tower's top: red, gold abstract marks
    const nb = {x: sx0 + 0.35 * m, y: y - 0.6 * m, w: stairW - 0.7 * m, h: 1.0 * m};
    cc.fillStyle = css(surf(F, C('#B8342A'), wf));
    cc.beginPath();
    rr(cc, nb.x, nb.y, nb.w, nb.h, 0.06 * m);
    cc.fill();
    marks(cc, nb.x + 0.3 * m, nb.y + 0.2 * m, nb.w - 0.6 * m, 0.6 * m, css(surf(F, C('#F2CE6A'), wf)), sd + 3, 4);
    // ground floor: a glass notice case and the entrance under the tower
    const door = {x: sx0 + stairW * 0.22, y: yG - 2.6 * m, w: stairW * 0.56, h: 2.6 * m};
    cc.fillStyle = css(surf(F, C('#2E3A44'), 0.15));
    cc.fillRect(door.x, door.y, door.w, door.h);
    ao(F, cc, door, 'top', 0.6 * m, 0.4);
    cc.fillStyle = css(face(F, C('#D9D4C8'), 'top'));
    cc.fillRect(door.x - 0.3 * m, yG - 0.15 * m, door.w + 0.6 * m, 0.15 * m);
    const nx = bx(stairAt - 2) + 0.25 * bw;
    cc.fillStyle = css(surf(F, C('#3E5E7A'), wf));
    cc.fillRect(nx, yG - 2.3 * m, 1.9 * m, 1.2 * m);
    for (let q = 0; q < 4; q++) {
      cc.fillStyle = css(surf(F, C(['#F4F1EA', '#F2D27A', '#F4F1EA', '#E8B4A0'][q]), wf));
      cc.fillRect(nx + 0.12 * m + q * 0.44 * m, yG - 2.18 * m + (q % 2) * 0.1 * m, 0.36 * m, 0.8 * m);
    }
    // floors above ground: slab edge, parapet, rail, plants, a banner
    for (let j = 1; j < floors; j++) {
      const f = yB(j);
      for (const [a, b] of [[x, sx0], [sx0 + stairW, x + W]] as const) {
        const pr = {x: a, y: f - 1.05 * m, w: b - a, h: 1.05 * m};
        cc.fillStyle = grad(cc, 0, pr.y, 0, f + 0.25 * m, [[0, css(face(F, CREAM, 'top'))], [0.06, css(face(F, CREAM, 'front'))],
          [0.85, css(shade(face(F, CREAM, 'front'), -0.03))], [0.86, css(face(F, BAND, 'front'))], [1, css(shade(face(F, BAND, 'front'), -0.05))]]);
        cc.fillRect(pr.x, pr.y, pr.w, 1.3 * m);
        shadow(F, cc, wf, {x: a, y: f + 0.25 * m, w: b - a, h: 0.8 * m}, (p) => p.rect(a - m, f + 0.25 * m, b - a + 2 * m,
          k.sdy * 0.35 * m), 0.05 * m);
        railing(F, cc, a + 0.05 * m, b - 0.05 * m, f - 1.5 * m, 0.45 * m, RAIL, {m, bars: 0, gap: bw, w: 0.07 * m, seed: j});
        // rain streaks below the slab edge
        for (let s = 0; s < (b - a) / (2.5 * m); s++) {
          const qx = a + (b - a) * rnd(s, sd + j * 7 + 60);
          cc.fillStyle = grad(cc, 0, f + 0.25 * m, 0, f + 1.4 * m, [[0, css(C('#6E6250'), 0.12)], [1, css(C('#6E6250'), 0)]]);
          cc.fillRect(qx, f + 0.25 * m, (0.05 + 0.1 * rnd(s, sd + 61)) * m, 1.15 * m);
        }
      }
      for (let i = 0; i < bays; i++) {
        if (rnd(i * 5 + j, sd + 70) < 0.16) pottedPlant(F, cc, bx(i) + bw * (0.3 + 0.4 * rnd(i, sd + j)), f - 1.05 * m,
          (0.45 + 0.25 * rnd(i, sd + 71 + j)) * m, i * 9 + j);
      }
    }
    const bj = Math.min(floors - 1, 2);
    const ba = bx(stairAt + 1) + 0.3 * bw;
    banner(F, cc, [ba, yB(bj) - 0.98 * m], [ba + 3.2 * bw, yB(bj) - 0.98 * m], 0.75 * m, {seed: sd + 9, t: 0});
    // the roof parapet, a red band, a water tank
    cc.fillStyle = grad(cc, 0, y, 0, y + roofH, [[0, css(face(F, CREAM, 'top'))], [0.08, css(face(F, shade(CREAM, -0.03), 'front'))],
      [1, css(face(F, shade(CREAM, -0.05), 'front'))]]);
    cc.fillRect(x - 0.2 * m, y, sx0 - x + 0.2 * m, roofH);
    cc.fillRect(sx0 + stairW, y, x + W - sx0 - stairW + 0.2 * m, roofH);
    cc.fillStyle = css(face(F, BAND, 'front'));
    cc.fillRect(x - 0.2 * m, y + 0.85 * m, W + 0.4 * m, 0.14 * m);
    const tx = x + W * (0.12 + 0.1 * rnd(sd, 80));
    cc.fillStyle = grad(cc, tx, 0, tx + 2.2 * m, 0, [[0, css(face(F, C('#C9CED2'), sideFace(F, -1)))],
      [1, css(face(F, C('#C9CED2'), sideFace(F, 1)))]]);
    cc.beginPath();
    rr(cc, tx, y - 1.4 * m, 2.2 * m, 1.4 * m, 0.4 * m);
    cc.fill();
  });
  // live: corridor lamps and window light at night, windows sliding open
  const k = look(F);
  const P = winPal(F, 'school', 'front', m);
  if (k.night > 0.02) {
    gridBloom(F, gL, P, 0.9);
    gridBloom(F, gR, P, 0.9);
    for (let j = 0; j < floors; j++) for (let i = 0; i < bays; i += 2) {
      const lx = bx(i) + bw;
      glowAt(c, lx, yB(j) - fh + 0.4 * m, 1.6 * m, emit(F, COOL), 0.3 * k.night, 0.6);
    }
  }
  const wins: Rect[][] = [];
  for (let j = 0; j < floors; j++) {
    const row: Rect[] = [];
    for (let i = 0; i < bays; i++) {
      const r = winR(i, j);
      row.push(r);
      const op = o.open ? clamp(o.open(i, j)) : 0;
      if (op > 0.01) slidePane(F, c, r, op, m, P.night);
    }
    wins.push(row);
  }
  const corridors: Array<[Pt, Pt]> = [];
  for (let j = 0; j < floors; j++) corridors.push([[x, yB(j)], [x + W, yB(j)]]);
  const shadowP = (len: number, dir: -1 | 1 = (k.side > 0 ? -1 : 1)): Pt[] => [
    [x, yG], [x + W, yG], [x + W + dir * len * 0.3, yG + len * 0.12], [x + dir * len * 0.3, yG + len * 0.12],
  ];
  return {rect: {x, y, w: W, h}, windows: wins, corridors, shadow: shadowP};
}

/** A sliding window opening: the right half of the window (two panes) slides behind the left, a
 *  moving part with its own line; the dark classroom shows through the gap. */
function slidePane(F: Frame, c: Ctx, r: Rect, op: number, m: number, night: number): void {
  const half = r.w / 2;
  const gap = {x: r.x + half + half * (1 - op), y: r.y + r.h * 0.26, w: half * op, h: r.h * 0.72};
  // the moving pane takes over from the painted closed window gradually (no pop as it starts)
  c.save();
  c.globalAlpha *= clamp(op / 0.15);
  c.fillStyle = css(mix(surf(F, C('#4C5662'), 0.2), emit(F, COOL), 0.2 + 0.5 * night));
  c.fillRect(gap.x, gap.y, gap.w, gap.h);
  const fx = r.x + half * (1 - op) + half * 0.02;
  const fill = surf(F, C('#F1F0EA'), Math.max(0.3, faceW(F, 'front')));
  const glass = mix(surf(F, C('#B9CCE0'), faceW(F, 'front')), F.light.upper, 0.3);
  const lw = Math.max(0.03 * m, 1 / F.px());
  c.beginPath();
  c.rect(fx, gap.y, half, gap.h);
  c.fillStyle = css(glass);
  c.fill();
  c.strokeStyle = css(fill);
  c.lineWidth = 0.06 * m;
  c.stroke();
  c.strokeStyle = css(F.ink(fill));
  c.lineWidth = lw;
  c.strokeRect(fx - 0.03 * m, gap.y - 0.03 * m, half + 0.06 * m, gap.h + 0.06 * m);
  c.fillStyle = css(mix(glass, [1, 1, 1], 0.5), 0.5);
  c.beginPath();
  c.moveTo(fx + half * 0.15, gap.y + gap.h * 0.1);
  c.lineTo(fx + half * 0.35, gap.y + gap.h * 0.1);
  c.lineTo(fx + half * 0.1, gap.y + gap.h * 0.6);
  c.lineTo(fx + half * 0.02, gap.y + gap.h * 0.6);
  c.fill();
  c.restore();
}

/** Multiply a cast shadow polygon (on the ground, lit from the top) into whatever is under it. */
export function castShadow(F: Frame, c: Ctx, P: ReadonlyArray<Pt>, blur = 20, strength = 1): void {
  shadow(F, c, faceW(F, 'top'), null, (p) => {
    p.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < P.length; i++) p.lineTo(P[i][0], P[i][1]);
    p.closePath();
  }, blur, strength);
}

/** The school gate: two square pillars, a blank name plate, a low sliding gate (open 0..1, a
 *  moving part in line art). x is the gate's centre. Returns the opening a person walks through. */
export function schoolGate(F: Frame, x: number, yG: number, o: {m?: number; open?: number; w?: number} = {}): {opening: Rect; board: Rect} {
  const c = F.ctx;
  const m = o.m ?? M;
  const gw = (o.w ?? 9) * m;
  const ph = 4.6 * m;
  const pw = 1.3 * m;
  const k = look(F);
  const stone = C('#D9D3C4');
  for (const s of [-1, 1]) {
    const px = s < 0 ? x - gw / 2 - pw : x + gw / 2;
    wall(F, c, px, yG - ph, pw, ph, stone, {m, seed: 40 + s, wear: 0.8, plinth: 0.5 * m});
    // the side face the camera sees a sliver of
    const sw = 0.25 * pw;
    c.fillStyle = css(face(F, stone, sideFace(F, s)));
    c.fillRect(s < 0 ? px - sw : px + pw, yG - ph, sw, ph);
    c.fillStyle = css(face(F, C('#B0A898'), 'front'));
    c.fillRect(px - 0.12 * m, yG - ph - 0.3 * m, pw + 0.24 * m, 0.32 * m);
    c.fillStyle = css(face(F, C('#C4BCAC'), 'top'));
    c.fillRect(px - 0.12 * m, yG - ph - 0.3 * m, pw + 0.24 * m, 0.06 * m);
  }
  const board = {x: x + gw / 2 + 0.25 * m, y: yG - ph + 0.6 * m, w: pw - 0.5 * m, h: 2.6 * m};
  c.fillStyle = css(face(F, C('#F3F0E6'), 'front'));
  c.fillRect(board.x, board.y, board.w, board.h);
  c.fillStyle = css(face(F, C('#2A2A30'), 'front'));
  for (let q = 0; q < 6; q++) c.fillRect(board.x + board.w / 2 - 0.12 * m, board.y + 0.2 * m + q * 0.38 * m, 0.24 * m, 0.24 * m);
  // the sliding gate: a low run of slanted bars, pulled left by open
  const op = o.open ?? 1;
  const gx0 = x - gw / 2 - op * gw * 0.85;
  const gh = 1.4 * m;
  const col = surf(F, C('#9CA4AA'), Math.max(0.35, faceW(F, 'front')));
  const P = new Path2D();
  for (let q = 0; q <= 18; q++) {
    const bxx = gx0 + (q * gw) / 18;
    P.moveTo(bxx, yG - 0.15 * m);
    P.lineTo(bxx + 0.25 * m, yG - gh);
  }
  P.moveTo(gx0, yG - gh);
  P.lineTo(gx0 + gw, yG - gh);
  P.moveTo(gx0, yG - 0.2 * m);
  P.lineTo(gx0 + gw, yG - 0.2 * m);
  c.lineCap = 'round';
  c.strokeStyle = css(F.ink(col, 0.5));
  c.lineWidth = 0.1 * m;
  c.stroke(P);
  c.strokeStyle = css(col);
  c.lineWidth = 0.06 * m;
  c.stroke(P);
  c.fillStyle = css(F.light.line, 0.15 + 0.15 * k.direct);
  c.fillRect(gx0, yG - 0.04 * m, gw, 0.08 * m);
  return {opening: {x: x - gw / 2, y: yG - ph, w: gw, h: ph}, board};
}

/** The playground: a red track (the far straight at yFar, the near one at yNear) with lane lines,
 *  worn pale where feet go, a green field with mowing stripes and bald patches. */
export function playground(F: Frame, x0: number, x1: number, yFar: number, yNear: number, o: {lanes?: number; seed?: number} = {}): void {
  const c = F.ctx;
  const lanes = o.lanes ?? 6;
  const sd = o.seed ?? 3;
  const red = C('#B9533E');
  const green = C('#5E9A4C');
  const d = yNear - yFar;
  const tw = d * 0.18;
  const top = faceW(F, 'top');
  c.fillStyle = grad(c, 0, yFar, 0, yNear, [[0, css(mix(surf(F, green, top), F.light.horizon, 0.15))], [1, css(surf(F, green, top * 0.9))]]);
  c.fillRect(x0, yFar, x1 - x0, d);
  for (let q = 0; q < 8; q++) {
    const a = yFar + tw + (d - 2 * tw) * Math.pow(q / 8, 1.3);
    const b = yFar + tw + (d - 2 * tw) * Math.pow((q + 0.5) / 8, 1.3);
    c.fillStyle = css(surf(F, shade(green, 0.04), top), 0.5);
    c.fillRect(x0, a, x1 - x0, b - a);
  }
  for (let q = 0; q < 14; q++) {
    const px = x0 + (x1 - x0) * rnd(q, sd);
    const py = yFar + tw + (d - 2 * tw) * rnd(q, sd + 1);
    const rx = (0.4 + rnd(q, sd + 2)) * d * 0.2;
    c.fillStyle = css(surf(F, C('#B9A884'), top), 0.35);
    c.beginPath();
    c.ellipse(px, py, rx, rx * 0.18 * (0.5 + (py - yFar) / d), 0, 0, TAU);
    c.fill();
  }
  for (const [ya, yb] of [[yFar, yFar + tw * 0.7], [yNear - tw * 1.3, yNear]] as const) {
    c.fillStyle = grad(c, 0, ya, 0, yb, [[0, css(surf(F, red, top))], [1, css(surf(F, red, top * 0.85))]]);
    c.fillRect(x0, ya, x1 - x0, yb - ya);
    c.fillStyle = css(surf(F, C('#F4F0E6'), top), 0.7);
    for (let l = 0; l <= lanes; l++) c.fillRect(x0, ya + ((yb - ya) * l) / lanes, x1 - x0, Math.max(1, (yb - ya) * 0.02));
    // the inside lanes worn pale by feet
    c.fillStyle = css(surf(F, C('#D8A590'), top), 0.25);
    c.fillRect(x0, ya + (yb - ya) * (ya === yFar ? 0.7 : 0.05), x1 - x0, (yb - ya) * 0.25);
  }
}

/** A basketball hoop on a post (backboard, rim, a tired net). x the post's foot; dir which way the
 *  board faces. Returns the rim's centre. */
export function hoop(F: Frame, x: number, yG: number, o: {m?: number; dir?: -1 | 1} = {}): Pt {
  const c = F.ctx;
  const m = o.m ?? M;
  const d = o.dir ?? 1;
  const k = look(F);
  const col = C('#4E6E9A');
  c.fillStyle = grad(c, x - 0.08 * m, 0, x + 0.08 * m, 0, [[0, css(face(F, col, sideFace(F, -1)))], [1, css(face(F, col, sideFace(F, 1)))]]);
  c.fillRect(x - 0.08 * m, yG - 3.3 * m, 0.16 * m, 3.3 * m);
  c.strokeStyle = surfS(F, col, faceW(F, 'front'));
  c.lineWidth = 0.12 * m;
  c.beginPath();
  c.moveTo(x, yG - 3.25 * m);
  c.lineTo(x + d * 1.0 * m, yG - 3.3 * m);
  c.stroke();
  const bx = x + d * 1.0 * m;
  c.fillStyle = surfS(F, C('#F2F2EE'), faceW(F, sideFace(F, d)));
  c.fillRect(bx - 0.06 * m, yG - 3.9 * m, 0.12 * m, 1.05 * m);
  const rim: Pt = [bx + d * 0.3 * m, yG - 3.05 * m];
  c.strokeStyle = surfS(F, C('#E0602E'), faceW(F, 'front'));
  c.lineWidth = 0.05 * m;
  c.beginPath();
  c.moveTo(bx, rim[1]);
  c.lineTo(rim[0] + d * 0.23 * m, rim[1]);
  c.stroke();
  c.strokeStyle = surfS(F, C('#F4F2EC'), faceW(F, 'front'), 0.8);
  c.lineWidth = 0.015 * m;
  c.beginPath();
  for (let q = 0; q < 4; q++) {
    const nx = bx + d * (0.05 + q * 0.15) * m;
    c.moveTo(nx, rim[1]);
    c.lineTo(nx + d * 0.06 * m, rim[1] + 0.4 * m);
  }
  c.stroke();
  // its long shadow on the ground
  c.fillStyle = css(F.light.line, 0.12 + 0.12 * k.direct);
  c.beginPath();
  c.ellipse(x + k.sdx * 0.6 * m, yG + 0.05 * m, 0.5 * m + Math.abs(k.sdx) * 0.6 * m, 0.07 * m, 0, 0, TAU);
  c.fill();
  return rim;
}

/** A flagpole on a small stepped plinth; the flag (plain red, no stars, a moving part with a line)
 *  waves with t. Returns the flag's top corner. */
export function flagpole(F: Frame, x: number, yG: number, o: {m?: number; h?: number; wind?: number} = {}): Pt {
  const c = F.ctx;
  const m = o.m ?? M;
  const h = (o.h ?? 12) * m;
  const stone = C('#CFC9BC');
  c.fillStyle = surfS(F, stone, faceW(F, 'front'));
  c.fillRect(x - 1.2 * m, yG - 0.35 * m, 2.4 * m, 0.35 * m);
  c.fillRect(x - 0.8 * m, yG - 0.6 * m, 1.6 * m, 0.25 * m);
  c.fillStyle = surfS(F, stone, faceW(F, 'top'));
  c.fillRect(x - 1.2 * m, yG - 0.35 * m, 2.4 * m, 0.05 * m);
  c.fillRect(x - 0.8 * m, yG - 0.6 * m, 1.6 * m, 0.05 * m);
  c.fillStyle = grad(c, x - 0.05 * m, 0, x + 0.05 * m, 0, [[0, css(face(F, C('#DADCDF'), sideFace(F, -1)))],
    [1, css(face(F, C('#DADCDF'), sideFace(F, 1)))]]);
  c.fillRect(x - 0.05 * m, yG - h, 0.1 * m, h - 0.6 * m);
  const wind = o.wind ?? 1;
  const fw = 2.2 * m;
  const fh = 1.45 * m;
  const top: Pt = [x + 0.05 * m, yG - h + 0.15 * m];
  const col = surf(F, C('#D2322A'), Math.max(0.35, faceW(F, 'front')));
  const N = 16;
  const wav = (u: number, row: number) => Math.sin(u * 5 - F.t * 4.2 + row * 0.6) * 0.12 * m * u * wind;
  const droop = (u: number) => (1 - wind) * fh * u * 0.6;
  c.beginPath();
  c.moveTo(top[0], top[1]);
  for (let i = 1; i <= N; i++) c.lineTo(top[0] + (fw * i) / N, top[1] + wav(i / N, 0) + droop(i / N));
  for (let i = N; i >= 0; i--) c.lineTo(top[0] + ((fw * i) / N) * (0.98 + 0.02 * wind), top[1] + fh + wav(i / N, 1) + droop(i / N));
  c.closePath();
  c.fillStyle = css(col);
  c.fill();
  c.save();
  c.clip();
  for (let i = 0; i < 3; i++) {
    const u = (i + 0.5) / 3;
    const sx = top[0] + fw * u + Math.sin(u * 5 - F.t * 4.2) * 0.3 * m * wind;
    c.fillStyle = css(shade(col, -0.08), 0.6);
    c.fillRect(sx, top[1] - m, 0.25 * m, fh + 2 * m);
  }
  c.restore();
  c.strokeStyle = css(F.ink(col, 0.45));
  c.lineWidth = Math.max(0.02 * m, 1 / F.px());
  c.stroke();
  return top;
}

export type {RGB};

