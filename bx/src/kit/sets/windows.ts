/**
 * sets/windows: windows as a painter sees them. Each window is a recess in its wall: the room
 * behind (dark by day, lit at night), curtains in their own state and colour, the glass reflecting
 * the frame's sky (one reflection across a whole facade, so it reads as one sky), a glint on some,
 * the lintel and the jamb on the key's side throwing a shadow into the opening, a lit sill with its
 * shadow on the wall below. Some are open (the sash tilted out, catching the light), some have a
 * plant, a towel on the guard bars, a pole of laundry, an air-conditioner box beside them.
 *
 *   const P = winPal(F, 'home', 'front', m);             // colours of this facade, once
 *   const g: Grid = {x, y, cols: 4, rows: 2, w: 1.4 * m, h: 1.5 * m, gx: 3 * m, gy: 3.1 * m,
 *     kind: 'home', seed: 7, frac: {lit: 0.6, curtains: 0.7, plants: 0.3}};
 *   const rects = windows(F, c, g, P, wallRect);         // painted; returns rects (row-major)
 *   // per-window control: g.state = (i, j, s) => { s.lit = i === 2 && j === 0 ? 1 : 0; }
 *
 * Kinds: 'home' (aluminium casements, a top light), 'old' (painted wooden frames, six panes),
 * 'school' (four sliding panes and a transom), 'office' (tall panes, thin dark frames, blinds),
 * 'shop' (as home). Rows count from the top (j = 0 is the top row of the grid). Sizes in world
 * units; `P.m` is world units per metre (details scale with it).
 */
import type {Frame} from '../frame';
import {Pt, RGB, clamp, css, lerp, mix, rnd, shade} from '../core';
import {C, COOL, Ctx, Face, Rect, SCREEN, WARM, emit, faceW, glowAt, grad, look, rr, rrect, shadow, surf} from './paint';

export type WinKind = 'home' | 'old' | 'school' | 'office' | 'shop';

export interface WinState {
  lit: number; // 0 dark ... 1 lit (shows at night)
  cool: boolean; // fluorescent instead of warm
  fig: number; // 0 nobody, 1 someone standing, 2 at a desk with a screen, 3 two people
  curtain: number; // 0 none ... 1 drawn
  curtainKind: number; // 0 gathered to both sides, 1 to one side, 2 a sheer, 3 a roller blind
  curtainCol: number;
  open: number; // 0 shut ... 1 one casement swung right out
  openSide: -1 | 1;
  plant: boolean;
  towel: boolean;
  guard: boolean; // burglar bars (a cage in front of the window)
  ac: -1 | 0 | 1; // an air-conditioner box left / right of the window
  laundry: boolean; // a pole of laundry out of the window
  brow: boolean; // a small concrete canopy above the window
  refl: number; // 0..1 how much sky the glass shows by day
  glint: number; // 0..1
  seed: number;
}

export interface WinFrac {
  lit?: number; cool?: number; fig?: number; curtains?: number; open?: number; plants?: number; towel?: number;
  guard?: number; ac?: number; laundry?: number; brow?: number; glint?: number;
}

const DEFAULTS: Record<WinKind, Required<WinFrac>> = {
  home: {lit: 0.55, cool: 0.2, fig: 0.25, curtains: 0.7, open: 0.15, plants: 0.25, towel: 0.08, guard: 0.25,
    ac: 0.35, laundry: 0.08, brow: 0.3, glint: 0.4},
  old: {lit: 0.5, cool: 0.1, fig: 0.2, curtains: 0.6, open: 0.2, plants: 0.3, towel: 0.1, guard: 0.1, ac: 0.1,
    laundry: 0.12, brow: 0.5, glint: 0.3},
  shop: {lit: 0.55, cool: 0.25, fig: 0.2, curtains: 0.6, open: 0.15, plants: 0.2, towel: 0.08, guard: 0.35,
    ac: 0.45, laundry: 0.12, brow: 0.2, glint: 0.4},
  school: {lit: 0.85, cool: 1, fig: 0.4, curtains: 0.55, open: 0.18, plants: 0.06, towel: 0, guard: 0, ac: 0,
    laundry: 0, brow: 0, glint: 0.35},
  office: {lit: 0.7, cool: 0.8, fig: 0.5, curtains: 0.35, open: 0, plants: 0.04, towel: 0, guard: 0, ac: 0,
    laundry: 0, brow: 0, glint: 0.5},
};

/** A varied state for window (i, j) of a grid with this seed. */
export function autoState(kind: WinKind, seed: number, i: number, j: number, rows: number,
  f: WinFrac = {}): WinState {
  const d = {...DEFAULTS[kind], ...f};
  const sd = seed * 977 + i * 131 + j * 71;
  const r = (k: number) => rnd(sd, k);
  const low = j >= rows - 2;
  return {
    lit: r(1) < d.lit ? 0.75 + 0.25 * r(21) : 0, cool: r(2) < d.cool,
    fig: r(3) < d.fig ? (kind === 'office' ? 2 : r(4) < 0.25 ? 3 : 1) : 0,
    curtain: r(5) < d.curtains ? 0.35 + 0.65 * r(6) : 0, curtainKind: Math.floor(r(7) * (kind === 'office' ? 1 : 4)) +
      (kind === 'office' ? 3 : 0), curtainCol: Math.floor(r(8) * 6),
    open: r(9) < d.open ? 0.35 + 0.55 * r(10) : 0, openSide: r(11) < 0.5 ? -1 : 1,
    plant: r(12) < d.plants, towel: r(13) < d.towel, guard: r(14) < d.guard * (low ? 1.6 : 0.6),
    ac: r(15) < d.ac ? (r(16) < 0.5 ? -1 : 1) : 0, laundry: r(17) < d.laundry, brow: r(18) < d.brow,
    refl: 0.35 + 0.65 * r(19), glint: r(20) < d.glint ? 0.6 + 0.4 * r(22) : 0, seed: sd,
  };
}

// ---- palette ------------------------------------------------------------------------------------------
const CURTAINS: Record<WinKind, string[]> = {
  home: ['#E9D9B6', '#B7CCDB', '#E4B7A2', '#CBD8B0', '#F0D88E', '#CDBDDA'],
  old: ['#E2CFA6', '#C9A27E', '#B8C9B0', '#D9B4A0', '#E8DCC0', '#9FB6C8'],
  shop: ['#E9D9B6', '#B7CCDB', '#E4B7A2', '#F0D88E', '#D8D2C8', '#CDBDDA'],
  school: ['#6F9DCB', '#86AECF', '#6F9DCB', '#E5D49A', '#7FA8C8', '#9DBAD2'],
  office: ['#DAD8D0', '#CFCFC9', '#E2DED4', '#D0D4D8', '#DAD8D0', '#C9CCD0'],
};
const FRAMES: Record<WinKind, string[]> = {
  home: ['#ECEBE6', '#D9DCDE', '#ECEBE6', '#C9CDD1'],
  old: ['#5E7D6A', '#7B4B3B', '#6C8BA0', '#8A6A48'],
  shop: ['#ECEBE6', '#D9DCDE', '#B9BEC2', '#ECEBE6'],
  school: ['#F1F0EA', '#F1F0EA', '#E6E8E6', '#F1F0EA'],
  office: ['#4C545E', '#5A626C', '#4C545E', '#3E464E'],
};

/** The colours of one facade's windows (worked out once per facade and frame). */
export interface WinPal {
  kind: WinKind; m: number; w: number; night: number;
  sky: [RGB, RGB, RGB]; deep: RGB; deepTop: RGB; dark: RGB; darkTop: RGB; warm: RGB; cool: RGB; screen: RGB;
  frame: RGB[]; frameS: RGB[]; curtain: RGB[]; curtainLit: RGB[]; sillTop: RGB; sillFront: RGB; fig: RGB;
  glintA: number; sashGlass: RGB; key: RGB; metal: RGB; metalS: RGB; plantG: RGB[]; pot: RGB[];
  towel: RGB[]; ac: RGB; acS: RGB;
}

export function winPal(F: Frame, kind: WinKind, f: Face = 'front', m = 100): WinPal {
  const L = F.light;
  const k = look(F);
  const w = faceW(F, f);
  const fog = F.fogw();
  const sky = (c: RGB) => mix(c, L.fog, fog * 0.6);
  const night = k.night;
  const tint = kind === 'school' ? C('#3E5E66') : kind === 'office' ? C('#2E3E52') : C('#36404E');
  const S = (h: string, ww = w) => surf(F, C(h), ww);
  return {
    kind, m, w, night,
    sky: [sky(shade(mix(L.upper, L.zenith, 0.25), 0.06)), sky(mix(mix(L.horizon, L.upper, 0.55), tint, 0.3)),
      sky(mix(mix(L.horizon, L.upper, 0.5), tint, 0.75))],
    deep: surf(F, tint, 0.15), deepTop: surf(F, shade(tint, -0.08), 0.1),
    dark: sky(mix(mix(L.zenith, L.line, 0.55), tint, 0.25)), darkTop: sky(mix(L.upper, L.line, 0.45)),
    warm: emit(F, WARM), cool: emit(F, COOL), screen: emit(F, SCREEN),
    frame: FRAMES[kind].map((h) => S(h)), frameS: FRAMES[kind].map((h) => S(h, w * 0.25)),
    curtain: CURTAINS[kind].map((h) => surf(F, C(h), 0.3 + 0.3 * w)),
    curtainLit: CURTAINS[kind].map((h) => emit(F, mix(C(h), WARM, 0.45))),
    sillTop: surf(F, C('#E6E1D6'), faceW(F, 'top')), sillFront: S('#D6D0C4', w * 0.8),
    fig: mix(emit(F, WARM), C('#4A2E2A'), 0.62), glintA: 0.2 * (1 - night) * (0.4 + 0.6 * k.direct),
    sashGlass: sky(mix(mix(L.upper, L.horizon, 0.5), L.key, 0.35 * k.direct)), key: L.key,
    metal: S('#7D848A'), metalS: S('#5E646A', w * 0.3),
    plantG: ['#5E8F4A', '#4F7F55', '#7A9A48'].map((h) => S(h, w * 0.9)),
    pot: ['#B0603E', '#8E9AA2', '#C98A52'].map((h) => S(h)),
    towel: ['#E8A0A0', '#9FC0E0', '#F0E0A0', '#F2F0EA', '#B8D8B0'].map((h) => S(h)),
    ac: S('#EDECE7'), acS: S('#C9C8C2', w * 0.3),
  };
}

// ---- one window -------------------------------------------------------------------------------------------
/** Bars of a frame (x and y fractions of mullions and transoms) by kind. */
function bars(kind: WinKind): {mx: number[]; ty: number[]; ft: number} {
  if (kind === 'old') return {mx: [0.5], ty: [0.34, 0.67], ft: 0.065};
  if (kind === 'school') return {mx: [0.25, 0.5, 0.75], ty: [0.24], ft: 0.05};
  if (kind === 'office') return {mx: [0.5], ty: [], ft: 0.03};
  return {mx: [0.5], ty: [0.3], ft: 0.05};
}

export interface WinCtx {
  /** The facade's reflection gradient (shared by its windows), from winSky(). */
  skyFill?: CanvasGradient;
  /** Shadow shapes are added here and multiplied once per facade (see windows()). */
  shadows?: Path2D;
  depth?: number; // recess depth, world units
  sill?: boolean;
}

/** One sky reflection for all the glass of a facade spanning y0..y1. */
export function winSky(c: Ctx, P: WinPal, x0: number, y0: number, x1: number, y1: number): CanvasGradient {
  const g = c.createLinearGradient(x0, y0, x1 * 0.3 + x0 * 0.7, y1);
  g.addColorStop(0, css(P.sky[0]));
  g.addColorStop(0.45, css(P.sky[1]));
  g.addColorStop(1, css(P.sky[2]));
  return g;
}

/** Paint one window into c (see the header). */
export function drawWindow(F: Frame, c: Ctx, r: Rect, s: WinState, P: WinPal, o: WinCtx = {}): void {
  const m = P.m;
  const k = look(F);
  const {x, y, w, h} = r;
  const d = o.depth ?? 0.16 * m;
  const lit = s.lit * P.night;
  const fi = s.seed % FRAMES[P.kind].length;
  const B = bars(P.kind);
  const ft = Math.max(B.ft * m, 0.6 / Math.max(1e-3, c.getTransform().a));
  const rad = Math.min(w, h) * 0.035;
  const casement = P.kind === 'home' || P.kind === 'old' || P.kind === 'shop';
  const yT = B.ty.length ? y + h * B.ty[0] : y; // casements open below the top light
  const half = s.openSide < 0 ? [x, x + w / 2] : [x + w / 2, x + w];
  const openA = s.open * (casement ? 1 : 0);
  // ---- the room behind
  c.save();
  rrect(c, x, y, w, h, rad);
  c.clip();
  c.fillStyle = grad(c, 0, y, 0, y + h, [[0, css(P.deepTop)], [1, css(P.deep)]]);
  c.fillRect(x, y, w, h);
  if (P.night > 0) {
    c.globalAlpha = P.night;
    c.fillStyle = grad(c, 0, y, 0, y + h, [[0, css(P.darkTop)], [0.6, css(P.dark)], [1, css(P.dark)]]);
    c.fillRect(x, y, w, h);
    c.globalAlpha = 1;
  }
  const col = s.cool ? P.cool : P.warm;
  if (lit > 0.01) {
    c.globalAlpha = clamp(lit);
    c.fillStyle = grad(c, 0, y, 0, y + h, [[0, css(mix(col, [1, 1, 1], 0.35))], [0.5, css(col)],
      [1, css(shade(col, -0.14, 1.1))]]);
    c.fillRect(x, y, w, h);
    c.globalAlpha = 1;
  }
  // what is in the room: a lamp, a cupboard or a shelf, a picture on the wall, people
  const vis = Math.max(lit, 0.18 * (1 - P.night));
  if (vis > 0.02) {
    const roomC = lit > 0.01 ? mix(col, C('#3A2A30'), 0.5) : shade(P.deep, -0.06);
    if (lit > 0.01) {
      const lx = x + w * (0.2 + 0.6 * rnd(s.seed, 35));
      glowAt(c, lx, y + h * 0.12, w * 0.9, mix(col, [1, 1, 1], 0.4), 0.35 * lit);
    }
    c.globalAlpha = vis * (lit > 0.01 ? 0.85 : 0.6);
    const furn = rnd(s.seed, 30);
    const soft = mix(roomC, col, 0.45);
    if (furn < 0.35) {
      // a tall cupboard against one side
      c.fillStyle = css(soft);
      const fx = rnd(s.seed, 31) < 0.5 ? x - w * 0.02 : x + w * 0.76;
      c.beginPath();
      rr(c, fx, y + h * 0.22, w * 0.26, h, w * 0.02);
      c.fill();
    } else if (furn < 0.65) {
      // a picture and a shelf on the back wall
      c.fillStyle = css(soft);
      c.fillRect(x + w * (0.15 + 0.4 * rnd(s.seed, 31)), y + h * 0.3, w * 0.24, h * 0.16);
      c.fillRect(x + w * 0.05, y + h * 0.7, w * 0.6, h * 0.04);
    } else if (lit > 0.01) {
      // a table lamp
      const tx = x + w * (0.2 + 0.6 * rnd(s.seed, 31));
      c.fillStyle = css(mix(col, [1, 1, 1], 0.5));
      c.beginPath();
      c.moveTo(tx - w * 0.07, y + h * 0.72);
      c.lineTo(tx + w * 0.07, y + h * 0.72);
      c.lineTo(tx + w * 0.045, y + h * 0.62);
      c.lineTo(tx - w * 0.045, y + h * 0.62);
      c.fill();
      glowAt(c, tx, y + h * 0.7, w * 0.35, col, 0.5 * lit);
    }
    figures(c, r, s, roomC, P);
    c.globalAlpha = 1;
  }
  // curtains
  if (s.curtain > 0.01) curtains(c, r, s, P, lit);
  // the glass: the shared sky reflection, less where the room is lit or the sash is open
  const reflA = (0.4 + 0.5 * s.refl) * (1 - 0.75 * P.night) * (1 - 0.85 * clamp(lit));
  if (reflA > 0.01 && o.skyFill) {
    c.globalAlpha = reflA;
    c.fillStyle = o.skyFill;
    if (openA > 0.01) {
      c.fillRect(x, y, w, yT - y);
      c.fillRect(s.openSide < 0 ? x + w / 2 : x, yT, w / 2, y + h - yT);
    } else c.fillRect(x, y, w, h);
    c.globalAlpha = 1;
  }
  if (s.glint > 0 && P.glintA > 0.01 && lit < 0.3) {
    c.fillStyle = css(mix(P.key, [1, 1, 1], 0.5), P.glintA * s.glint);
    const u = rnd(s.seed, 32);
    const gx = x + w * (0.05 + 0.5 * u);
    c.beginPath();
    c.moveTo(gx, y + h);
    c.lineTo(gx + h * 0.55, y);
    c.lineTo(gx + h * 0.55 + w * 0.16, y);
    c.lineTo(gx + w * 0.16, y + h);
    c.moveTo(gx + w * 0.24, y + h);
    c.lineTo(gx + h * 0.55 + w * 0.24, y);
    c.lineTo(gx + h * 0.55 + w * 0.29, y);
    c.lineTo(gx + w * 0.29, y + h);
    c.fill();
  }
  // the frame: bars with a lit edge toward the key and the top
  const fc = P.frame[fi];
  drawFrameBars(c, r, P.kind, P, s.seed);
  c.restore();
  // the open casement: tilted out, its glass catching the light (or the room's light at night)
  if (openA > 0.01) sash(c, half[0], yT, w / 2, y + h - yT, openA, s.openSide < 0 ? -1 : 1, fc, P, lit, ft);
  // shadows: the lintel and the jamb on the key's side shade the recess (not a lit room)
  const sh = o.shadows;
  const sdx = k.sdx * d;
  const sdy = k.sdy * d;
  if (sh && lit < 0.3) {
    sh.moveTo(x, y);
    sh.lineTo(x + w, y);
    sh.lineTo(x + w, y + sdy);
    sh.lineTo(x, y + sdy * 0.95);
    sh.closePath();
    const jx = sdx < 0 ? x + w : x;
    sh.moveTo(jx, y);
    sh.lineTo(jx + sdx * 1.1, y + sdy);
    sh.lineTo(jx + sdx * 1.1, y + h);
    sh.lineTo(jx, y + h);
    sh.closePath();
  }
  // a small canopy above (casts a long shadow), the sill below (lit top, shadow under it)
  if (s.brow) {
    const bw = w + 0.3 * m;
    const bt = 0.12 * m;
    c.fillStyle = css(P.sillFront);
    c.fillRect(x - 0.15 * m, y - 0.32 * m, bw, bt);
    c.fillStyle = css(P.sillTop);
    c.fillRect(x - 0.15 * m, y - 0.32 * m, bw, bt * 0.3);
    if (sh) {
      const bd = 0.45 * m;
      sh.moveTo(x - 0.15 * m, y - 0.2 * m);
      sh.lineTo(x - 0.15 * m + bw, y - 0.2 * m);
      sh.lineTo(x - 0.15 * m + bw + k.sdx * bd, y - 0.2 * m + k.sdy * bd);
      sh.lineTo(x - 0.15 * m + k.sdx * bd, y - 0.2 * m + k.sdy * bd);
      sh.closePath();
    }
  }
  if (o.sill !== false && P.kind !== 'office') {
    const sw = w + 0.16 * m;
    const sx = x - 0.08 * m;
    const st = 0.09 * m;
    c.fillStyle = css(P.sillFront);
    c.beginPath();
    rr(c, sx, y + h, sw, st, st * 0.3);
    c.fill();
    c.fillStyle = css(P.sillTop);
    c.fillRect(sx + st * 0.2, y + h, sw - st * 0.4, st * 0.32);
    if (sh) {
      const sd = 0.12 * m;
      sh.moveTo(sx, y + h + st);
      sh.lineTo(sx + sw, y + h + st);
      sh.lineTo(sx + sw + k.sdx * sd, y + h + st + k.sdy * sd);
      sh.lineTo(sx + k.sdx * sd, y + h + st + k.sdy * sd);
      sh.closePath();
    }
  }
  if (s.guard) guard(c, r, P, sh, k.sdx, k.sdy);
  if (s.plant) sillPlant(c, x + w * (0.12 + 0.55 * rnd(s.seed, 33)), y + h, m, P, s.seed);
  if (s.towel && s.guard) towel(c, x + w * (0.2 + 0.5 * rnd(s.seed, 34)), y + h * 0.55, m, P, s.seed);
  if (s.laundry) laundry(c, s.openSide < 0 ? x + w : x, y + h * 0.15, s.openSide < 0 ? 1 : -1, m, P, s.seed);
}

/** The frame of a window (outer frame, mullions, transoms) over whatever is inside it. */
export function drawFrameBars(c: Ctx, r: Rect, kind: WinKind, P: WinPal, seed: number): void {
  const {x, y, w, h} = r;
  const B = bars(kind);
  const ft = Math.max(B.ft * P.m, 0.6 / Math.max(1e-3, c.getTransform().a));
  const rad = Math.min(w, h) * 0.035;
  const casement = kind === 'home' || kind === 'old' || kind === 'shop';
  const yT = B.ty.length ? y + h * B.ty[0] : y;
  const fi = seed % FRAMES[kind].length;
  c.fillStyle = css(P.frame[fi]);
  c.beginPath();
  rr(c, x, y, w, h, rad);
  rr(c, x + ft, y + ft, w - 2 * ft, h - 2 * ft, rad * 0.5);
  c.fill('evenodd');
  for (const u of B.mx) c.fillRect(x + w * u - ft * 0.45, u === 0.5 || !casement ? y : yT, ft * 0.9, h);
  for (const v of B.ty) c.fillRect(x, y + h * v - ft * 0.4, w, ft * 0.8);
  c.fillStyle = css(P.frameS[fi], 0.85);
  c.fillRect(x + ft, y + ft, w - 2 * ft, ft * 0.35);
  for (const v of B.ty) c.fillRect(x + ft, y + h * v + ft * 0.4, w - 2 * ft, ft * 0.3);
}

function figures(c: Ctx, r: Rect, s: WinState, col: RGB, P: WinPal): void {
  if (!s.fig) return;
  const {x, y, w, h} = r;
  const hs = Math.min(w, h * 0.9);
  c.fillStyle = css(col);
  if (s.fig === 2) {
    const fx = x + w * (0.3 + 0.4 * rnd(s.seed, 40));
    c.beginPath();
    c.arc(fx, y + h * 0.56, hs * 0.1, 0, Math.PI * 2);
    rr(c, fx - hs * 0.19, y + h * 0.66, hs * 0.38, h * 0.4, hs * 0.08);
    c.fill();
    c.fillStyle = css(mix(P.screen, col, 0.25));
    c.fillRect(fx + hs * 0.06, y + h * 0.62, hs * 0.24, hs * 0.17);
    c.fillStyle = css(shade(col, -0.05));
    c.fillRect(x, y + h * 0.8, w, h * 0.2);
    return;
  }
  const n = s.fig === 3 ? 2 : 1;
  for (let k = 0; k < n; k++) {
    const px = n === 1 ? x + w * (0.28 + 0.44 * rnd(s.seed, 41)) : x + w * (0.3 + 0.36 * k);
    const hy = y + h * (0.4 + 0.07 * k + 0.08 * rnd(s.seed, 42));
    c.beginPath();
    c.arc(px, hy, hs * 0.11, 0, Math.PI * 2);
    rr(c, px - hs * 0.19, hy + hs * 0.12, hs * 0.38, h, hs * 0.14);
    c.fill();
  }
}

function curtains(c: Ctx, r: Rect, s: WinState, P: WinPal, lit: number): void {
  const {x, y, w, h} = r;
  const ci = s.curtainCol % P.curtain.length;
  const day = P.curtain[ci];
  const glow = P.curtainLit[ci];
  const colr = mix(mix(day, P.dark, P.night * 0.7), glow, clamp(lit));
  const folds = mix(colr, P.deep, 0.25);
  const cw = (w / 2) * s.curtain;
  const panel = (x0: number, pw: number, flip: boolean) => {
    c.fillStyle = css(colr, s.curtainKind === 2 ? 0.55 : 0.95);
    c.beginPath();
    const sag = h * 0.04;
    c.moveTo(x0, y);
    c.lineTo(x0 + pw, y);
    c.quadraticCurveTo(x0 + pw + (flip ? -1 : 1) * pw * 0.1, y + h * 0.6, x0 + pw * (flip ? 1.05 : 0.95), y + h + sag);
    c.lineTo(x0, y + h);
    c.closePath();
    c.fill();
    c.fillStyle = css(folds, 0.5);
    const n = Math.max(2, Math.round(pw / (w * 0.08)));
    for (let i = 1; i < n; i++) c.fillRect(x0 + (pw * i) / n - pw * 0.02, y, pw * 0.04, h);
  };
  if (s.curtainKind === 3) {
    // a roller blind (offices: venetian slats)
    const bh = h * s.curtain;
    c.fillStyle = css(colr, 0.95);
    c.fillRect(x, y, w, bh);
    c.fillStyle = css(folds, 0.4);
    for (let k = 1; k < bh / (h * 0.06); k++) c.fillRect(x, y + k * h * 0.06, w, h * 0.012);
    return;
  }
  if (s.curtainKind === 1) panel(rnd(s.seed, 43) < 0.5 ? x : x + w - cw * 1.4, cw * 1.4, false);
  else {
    panel(x, cw, false);
    panel(x + w - cw * 0.8, cw * 0.8, true);
  }
  c.fillStyle = css(shade(colr, -0.1), 0.8);
  c.fillRect(x, y, w, h * 0.05);
}

function sash(c: Ctx, x: number, y: number, w: number, h: number, a: number, hinge: -1 | 1, fc: RGB, P: WinPal,
  lit: number, ft: number): void {
  const ang = a * 1.3;
  const hx = hinge < 0 ? x : x + w;
  const reach = w * Math.cos(ang);
  const lift = w * Math.sin(ang) * 0.14;
  const fx = hx - hinge * reach;
  const Q: Pt[] = [[hx, y], [fx, y - lift], [fx, y + h + lift], [hx, y + h]];
  c.beginPath();
  c.moveTo(Q[0][0], Q[0][1]);
  for (let i = 1; i < 4; i++) c.lineTo(Q[i][0], Q[i][1]);
  c.closePath();
  const glass = mix(P.sashGlass, P.warm, clamp(lit) * 0.4);
  c.fillStyle = grad(c, 0, y - lift, 0, y + h + lift, [[0, css(mix(glass, [1, 1, 1], 0.2))], [1, css(glass)]]);
  c.fill();
  c.lineWidth = ft;
  c.lineJoin = 'round';
  c.strokeStyle = css(fc);
  c.stroke();
}

function guard(c: Ctx, r: Rect, P: WinPal, sh: Path2D | undefined, sdx: number, sdy: number): void {
  const m = P.m;
  const x0 = r.x - 0.08 * m;
  const x1 = r.x + r.w + 0.08 * m;
  const y0 = r.y - 0.12 * m;
  const y1 = r.y + r.h + 0.04 * m;
  const bw = Math.max(0.02 * m, 0.5 / Math.max(1e-3, c.getTransform().a));
  const n = Math.max(3, Math.round((x1 - x0) / (0.13 * m)));
  const dd = 0.28 * m;
  c.fillStyle = css(P.metal);
  for (let i = 0; i <= n; i++) {
    const bx = lerp(x0, x1, i / n);
    c.fillRect(bx - bw / 2, y0, bw, y1 - y0);
    if (sh) sh.rect(bx - bw / 2 + sdx * dd, y0 + sdy * dd, bw, y1 - y0);
  }
  for (const v of [0, 0.5, 1]) {
    const by = lerp(y0, y1, v);
    c.fillRect(x0, by - bw, x1 - x0, bw * 2);
    if (sh) sh.rect(x0 + sdx * dd, by - bw + sdy * dd, x1 - x0, bw * 2);
  }
  // the cage's little roof
  c.fillStyle = css(P.sillTop);
  c.fillRect(x0 - 0.04 * m, y0 - 0.06 * m, x1 - x0 + 0.08 * m, 0.07 * m);
  c.fillStyle = css(P.metalS);
  c.fillRect(x0 - 0.04 * m, y0 + 0.005 * m, x1 - x0 + 0.08 * m, 0.02 * m);
}

function sillPlant(c: Ctx, x: number, yB: number, m: number, P: WinPal, seed: number): void {
  const s = (0.32 + 0.2 * rnd(seed, 50)) * m;
  c.fillStyle = css(P.pot[Math.floor(rnd(seed, 51) * 3)]);
  c.beginPath();
  c.moveTo(x - s * 0.34, yB - s * 0.5);
  c.lineTo(x + s * 0.34, yB - s * 0.5);
  c.lineTo(x + s * 0.25, yB);
  c.lineTo(x - s * 0.25, yB);
  c.fill();
  const g = P.plantG[Math.floor(rnd(seed, 52) * 3)];
  const kind = rnd(seed, 53);
  for (let k = 0; k < 6; k++) {
    const a = -Math.PI / 2 + (k - 2.5) * (kind < 0.5 ? 0.42 : 0.3) + 0.2 * (rnd(seed + k, 54) - 0.5);
    const l = s * (0.5 + 0.45 * rnd(seed + k, 55));
    c.fillStyle = css(k % 2 ? shade(g, -0.05) : shade(g, 0.04));
    c.beginPath();
    c.ellipse(x + Math.cos(a) * l * 0.45, yB - s * 0.5 + Math.sin(a) * l * 0.45, l * 0.5,
      s * (kind < 0.5 ? 0.13 : 0.08), a, 0, Math.PI * 2);
    c.fill();
  }
}

function towel(c: Ctx, x: number, y: number, m: number, P: WinPal, seed: number): void {
  const col = P.towel[Math.floor(rnd(seed, 60) * P.towel.length)];
  const tw = (0.35 + 0.2 * rnd(seed, 61)) * m;
  const th = (0.45 + 0.25 * rnd(seed, 62)) * m;
  c.fillStyle = css(col);
  c.beginPath();
  rr(c, x, y, tw, th, 0.03 * m);
  c.fill();
  c.fillStyle = css(shade(col, -0.08), 0.8);
  c.fillRect(x, y, tw, 0.06 * m);
  c.fillRect(x + tw * 0.3, y + th * 0.85, tw * 0.5, 0.03 * m);
}

function laundry(c: Ctx, x: number, y: number, dir: 1 | -1, m: number, P: WinPal, seed: number): void {
  const L = (1.1 + 0.4 * rnd(seed, 70)) * m;
  const x1 = x + dir * L;
  const y1 = y - 0.18 * m;
  c.strokeStyle = css(P.metalS);
  c.lineWidth = Math.max(0.03 * m, 0.6 / Math.max(1e-3, c.getTransform().a));
  c.lineCap = 'round';
  c.beginPath();
  c.moveTo(x, y);
  c.lineTo(x1, y1);
  c.stroke();
  const n = 2 + Math.floor(rnd(seed, 71) * 2);
  for (let i = 0; i < n; i++) {
    const u = (i + 0.7) / (n + 0.4);
    const px = lerp(x, x1, u);
    const py = lerp(y, y1, u);
    const col = P.towel[Math.floor(rnd(seed + i, 72) * P.towel.length)];
    c.fillStyle = css(col);
    const kind = rnd(seed + i, 73);
    c.beginPath();
    if (kind < 0.4) {
      // a shirt
      const sw = 0.36 * m;
      c.moveTo(px - sw * 0.5, py);
      c.lineTo(px + sw * 0.5, py);
      c.lineTo(px + sw * 0.62, py + 0.14 * m);
      c.lineTo(px + sw * 0.36, py + 0.16 * m);
      c.lineTo(px + sw * 0.36, py + 0.5 * m);
      c.lineTo(px - sw * 0.36, py + 0.5 * m);
      c.lineTo(px - sw * 0.36, py + 0.16 * m);
      c.lineTo(px - sw * 0.62, py + 0.14 * m);
    } else if (kind < 0.7) {
      // trousers
      c.moveTo(px - 0.14 * m, py);
      c.lineTo(px + 0.14 * m, py);
      c.lineTo(px + 0.16 * m, py + 0.62 * m);
      c.lineTo(px + 0.03 * m, py + 0.62 * m);
      c.lineTo(px, py + 0.2 * m);
      c.lineTo(px - 0.03 * m, py + 0.62 * m);
      c.lineTo(px - 0.16 * m, py + 0.62 * m);
    } else rr(c, px - 0.16 * m, py, 0.32 * m, 0.42 * m, 0.03 * m);
    c.closePath();
    c.fill();
    c.fillStyle = css(shade(col, -0.1), 0.7);
    c.fillRect(px - 0.02 * m, py, 0.04 * m, 0.4 * m);
  }
}

// ---- grids ----------------------------------------------------------------------------------------------
export interface Grid {
  x: number; y: number; // top-left of the first window (top row)
  cols: number; rows: number;
  w: number; h: number; // window size
  gx: number; gy: number; // pitch: left edge to left edge, top to top
  kind: WinKind;
  seed?: number;
  frac?: WinFrac;
  /** Change any window's state (lit pattern, figures, curtains): s is the varied default. */
  state?: (i: number, j: number, s: WinState) => void;
  skip?: (i: number, j: number) => boolean;
  jitter?: number; // hand-set irregularity of place and width (village 0.3, offices 0)
  depth?: number;
}

export function gridRect(g: Grid, i: number, j: number): Rect {
  const jt = g.jitter ?? 0;
  const sd = (g.seed ?? 0) * 977 + i * 131 + j * 71;
  const dw = jt * g.w * 0.1 * (rnd(sd, 90) - 0.5);
  const dx = jt * (g.gx - g.w) * 0.25 * (rnd(i, (g.seed ?? 0) + 91) - 0.5);
  const dy = jt * g.h * 0.03 * (rnd(sd, 92) - 0.5);
  return {x: g.x + i * g.gx + dx, y: g.y + j * g.gy + dy, w: g.w + dw, h: g.h};
}

export function gridState(g: Grid, i: number, j: number): WinState {
  const s = autoState(g.kind, g.seed ?? 0, i, j, g.rows, g.frac);
  if (g.state) g.state(i, j, s);
  return s;
}

export function gridRects(g: Grid): Rect[] {
  const out: Rect[] = [];
  for (let j = 0; j < g.rows; j++) for (let i = 0; i < g.cols; i++) if (!g.skip?.(i, j)) out.push(gridRect(g, i, j));
  return out;
}

/** Paint a grid of windows on a wall (wall: the face they sit in, for the shadows and the light
 *  that spills onto it at night). Air-conditioner boxes go beside the windows that have one. */
export function windows(F: Frame, c: Ctx, g: Grid, P: WinPal, wall: Rect | null = null): Rect[] {
  const out: Rect[] = [];
  const sh = new Path2D();
  const y1 = g.y + (g.rows - 1) * g.gy + g.h;
  const skyFill = winSky(c, P, g.x, g.y - g.gy * 0.5, g.x + g.cols * g.gx, y1 + g.gy * 0.5);
  const m = P.m;
  const k = look(F);
  const lits: Array<[Rect, WinState]> = [];
  for (let j = 0; j < g.rows; j++) {
    for (let i = 0; i < g.cols; i++) {
      if (g.skip?.(i, j)) continue;
      const r = gridRect(g, i, j);
      const s = gridState(g, i, j);
      drawWindow(F, c, r, s, P, {skyFill, shadows: sh, depth: g.depth});
      if (s.ac && wall) {
        const ax = s.ac < 0 ? r.x - 1.05 * m : r.x + r.w + 0.25 * m;
        if (ax > wall.x && ax + 0.8 * m < wall.x + wall.w) acBox(c, ax, r.y + r.h - 0.55 * m, m, P, sh, k.sdx, k.sdy);
      }
      if (s.lit * P.night > 0.05) lits.push([r, s]);
      out.push(r);
    }
  }
  shadow(F, c, P.w, null, (p) => p.addPath(sh), 0.03 * m * (1 + 4 * k.soft));
  // at night the rooms' light spills onto the wall around them
  if (lits.length && wall) {
    c.save();
    c.beginPath();
    c.rect(wall.x, wall.y, wall.w, wall.h);
    c.clip();
    for (const [r, s] of lits) {
      const col = s.cool ? P.cool : P.warm;
      const a = s.lit * P.night;
      glowAt(c, r.x + r.w / 2, r.y + r.h * 0.55, Math.max(r.w, r.h) * 1.35, col, 0.3 * a);
      glowAt(c, r.x + r.w / 2, r.y + r.h + 0.15 * m, r.w * 1.1, col, 0.26 * a, 0.5);
    }
    c.restore();
  }
  return out;
}

/** An air-conditioner box on its bracket with a drip stain under it. */
export function acBox(c: Ctx, x: number, y: number, m: number, P: WinPal, sh?: Path2D, sdx = 0, sdy = 0): void {
  const w = 0.82 * m;
  const h = 0.56 * m;
  c.fillStyle = css(P.deep, 0.08);
  c.fillRect(x + w * 0.45, y + h + 0.1 * m, 0.06 * m, 0.9 * m);
  c.fillStyle = css(P.metalS);
  c.fillRect(x + w * 0.08, y + h, 0.04 * m, 0.16 * m);
  c.fillRect(x + w * 0.86, y + h, 0.04 * m, 0.16 * m);
  c.fillStyle = css(P.ac);
  c.beginPath();
  rr(c, x, y, w, h, 0.04 * m);
  c.fill();
  c.fillStyle = css(P.acS);
  c.fillRect(x, y + h * 0.84, w, h * 0.16);
  c.beginPath();
  c.arc(x + w * 0.64, y + h * 0.46, h * 0.31, 0, Math.PI * 2);
  c.fill();
  c.fillStyle = css(P.ac);
  for (let k = -2; k <= 2; k++) c.fillRect(x + w * 0.64 - h * 0.3, y + h * 0.46 + k * h * 0.1 - h * 0.015, h * 0.6, h * 0.03);
  c.fillStyle = css(P.sillTop);
  c.fillRect(x + 0.02 * m, y, w - 0.04 * m, 0.03 * m);
  if (sh) {
    const dd = 0.4 * m;
    sh.moveTo(x, y + h);
    sh.lineTo(x + w, y + h);
    sh.lineTo(x + w + sdx * dd, y + h + sdy * dd);
    sh.lineTo(x + sdx * dd, y + h + sdy * dd);
    sh.closePath();
    sh.rect(sdx < 0 ? x + sdx * dd : x + w, y + Math.max(0, sdy * dd * 0.3), Math.abs(sdx * dd), h);
  }
}

/** Night light of the lit windows of a grid as a halo outside the facade (live, cheap). */
export function gridBloom(F: Frame, g: Grid, P: WinPal, k = 1): void {
  const a0 = P.night * k;
  if (a0 < 0.02) return;
  for (let j = 0; j < g.rows; j++) {
    for (let i = 0; i < g.cols; i++) {
      if (g.skip?.(i, j)) continue;
      const s = gridState(g, i, j);
      if (s.lit < 0.05) continue;
      const r = gridRect(g, i, j);
      glowAt(F.ctx, r.x + r.w / 2, r.y + r.h / 2, Math.max(r.w, r.h) * 1.4, s.cool ? P.cool : P.warm, 0.17 * a0 * s.lit);
    }
  }
}
