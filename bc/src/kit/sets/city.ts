/**
 * sets/city: the big city at night (and by day). Side views in world units, sizes in metres times
 * m (100 at parallax 1; far layers pass less).
 *
 *   tower(F, x, yG, o)        one tower: a facade of glass bays and spandrels, a crown, a lit
 *                             window grid whose pattern o.lit(i, j) -> 0..1 and tiny figures at
 *                             desks o.fig(i, j) -> 0..1 are under control (row j from the top).
 *                             The facade is cached per light (dark windows baked in); the lit
 *                             windows and figures are batched live paths (cheap for thousands).
 *                             -> {rect, win(i, j), cols, rows}
 *   skyline(F, x0, x1, yG, o) a row of seeded towers for one parallax layer -> TowerAnchors[]
 *   nightStreet(F, x0, x1, yG, yNear, o)
 *                             a wet street: asphalt with lane marks and puddle reflections, the
 *                             kerb, the pavement, lamps with their pools -> lamp heads
 *   lightTrails(F, x0, x1, y0, y1, o)
 *                             the river of cars: lanes of white headlight trails coming, red
 *                             tail-light trails going, each a long-exposure streak moving with t
 *   lightRiver(F, o)          the same river seen along the road (from a bridge over it): lanes
 *                             converging on a vanishing point, white lights coming toward the
 *                             camera in the left half (traffic keeps right), red going away on the
 *                             right, their long reflections in the wet asphalt
 *   overpass(F, x0, x1, yDeck, o)
 *                             the pedestrian bridge, side view: deck slab, piers, glass-and-rail
 *                             parapet (railing line returned), stair flights at both ends, lamps
 *                             -> {deck: [Pt, Pt], rail: [Pt, Pt], stairs, lamps}. o.part 'back'
 *                             draws all but the near parapet (people go next, on the deck behind
 *                             it), 'front' only the near parapet and the stairs' near handrails
 *   overpass3q(F, o)          the same bridge in three-quarter view, in perspective (sets/persp):
 *                             the deck running away from the camera with both railings, the road
 *                             and its trails below -> {deck(u, v), rail(u, side), s(u)}
 *
 *   F.layer(0.25, () => skyline(F, -2000, 4000, 760, {m: 25, seed: 3}));
 *   F.layer(1, () => {
 *     lightTrails(F, -400, 2400, 900, 1080, {});
 *     const b = overpass(F, -200, 2200, 700, {});    // b.deck[0][1]: where feet stand
 *   });
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, canvas, clamp, css, ctx2d, fract, lerp, mix, rnd, shade} from '../core';
import {
  C, COOL, Ctx, M, Rect, Surface, WARM, cached, devScale, emit, face, faceW, glowAt, grad, hkey, lkey, look, rr, sideFace, surf,
} from './paint';
import {streetLamp} from './build';
import {Persp, PerspOpts, V3} from './persp';

const GLASS = ['#3E5266', '#4A5A6E', '#36485C', '#56667A', '#2E3E52'].map(C);
const STONE = ['#C8C2B6', '#B8BCC0', '#D8D0C2', '#A8AEB4', '#E0DCD2'].map(C);

// ---- towers --------------------------------------------------------------------------------------
export interface TowerOpts {
  m?: number; seed?: number;
  floors?: number; cols?: number; // window grid
  bay?: number; // metres per bay
  floorH?: number;
  kind?: 'glass' | 'grid' | 'band'; // curtain wall, punched windows, ribbon windows
  lit?: number | ((i: number, j: number) => number); // the lit pattern (default: a seeded share)
  fig?: number | ((i: number, j: number) => number); // a figure at a desk in lit windows
  warm?: number; // share of warm-lit windows
  dim?: number; // share of lit windows that are only dimly lit (a desk lamp far back; default 0.3)
  blinds?: number; // share with a blind part way down (default 0.2)
  crown?: boolean;
}
export interface TowerAnchors {rect: Rect; cols: number; rows: number; win: (i: number, j: number) => Rect}

/** One tower (see the header). x its left edge, yG its foot. */
export function tower(F: Frame, x: number, yG: number, o: TowerOpts = {}): TowerAnchors {
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const rows = o.floors ?? 18 + Math.floor(rnd(sd, 1) * 22);
  const cols = o.cols ?? 6 + Math.floor(rnd(sd, 2) * 8);
  const bay = (o.bay ?? 2.6) * m;
  const fh = (o.floorH ?? 3.6) * m;
  const kind = o.kind ?? (['glass', 'grid', 'band'] as const)[Math.floor(rnd(sd, 3) * 3)];
  const W = cols * bay + 1.2 * m;
  const Hb = rows * fh + 1.5 * m;
  const y = yG - Hb;
  const crownH = o.crown === false ? 0 : (1 + rnd(sd, 4) * 3) * m;
  const k = look(F);
  const win = (i: number, j: number): Rect => {
    const wx = x + 0.6 * m + i * bay;
    const wy = y + 1.5 * m + j * fh;
    if (kind === 'glass') return {x: wx + 0.06 * m, y: wy + 0.35 * m, w: bay - 0.12 * m, h: fh - 0.9 * m};
    if (kind === 'band') return {x: wx, y: wy + 0.8 * m, w: bay, h: fh - 1.6 * m};
    return {x: wx + 0.45 * m, y: wy + 0.6 * m, w: bay - 0.9 * m, h: fh - 1.4 * m};
  };
  const body = (kind === 'glass' ? GLASS : STONE)[Math.floor(rnd(sd, 5) * 5)];
  // the static picture: body, spandrels, dark glass, mullions, crown, a light/shade side strip
  cached(F, hkey('tw', sd, rows, cols, bay, fh, kind, m, crownH, lkey(F)), x - 0.4 * m, y - crownH - 0.2 * m, W + 0.8 * m, Hb + crownH + 0.3 * m, (c) => {
    const wf = faceW(F, 'front');
    const top = surf(F, body, wf);
    c.fillStyle = grad(c, 0, y, 0, yG, [[0, css(shade(mix(top, F.light.upper, 0.15), 0.03))], [1, css(shade(top, -0.06))]]);
    c.fillRect(x, y, W, Hb);
    // glass: one sky reflection across the whole face, darker low
    const dark = mix(surf(F, C('#1A2434'), 0.1), F.light.upper, 0.18 * (1 - k.night));
    const refl = mix(F.light.upper, F.light.zenith, 0.4);
    const g = c.createLinearGradient(x, y, x + W * 0.4, yG);
    g.addColorStop(0, css(mix(dark, refl, 0.5 * (1 - k.night) + 0.1)));
    g.addColorStop(1, css(dark));
    c.fillStyle = g;
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
      const r = win(i, j);
      c.fillRect(r.x, r.y, r.w, r.h);
    }
    if (kind === 'glass') {
      // mullions over a curtain wall
      c.fillStyle = css(shade(top, 0.04), 0.6);
      for (let i = 0; i <= cols; i++) c.fillRect(x + 0.6 * m + i * bay - 0.05 * m, y + 1.5 * m, 0.1 * m, rows * fh);
    }
    // the side face toward the key as a thin lit strip, the other as shade
    const sw = 0.8 * m;
    c.fillStyle = css(face(F, body, sideFace(F, -1)));
    c.fillRect(x, y, sw * 0.5, Hb);
    c.fillStyle = css(face(F, body, sideFace(F, 1)), 0.7);
    c.fillRect(x + W - sw * 0.5, y, sw * 0.5, Hb);
    // the crown: a setback box, antennas, aviation lights mounts
    if (crownH > 0) {
      c.fillStyle = css(surf(F, shade(body, -0.05), wf));
      c.fillRect(x + W * 0.18, y - crownH, W * 0.64, crownH);
      c.fillStyle = css(surf(F, C('#6A7078'), wf));
      c.fillRect(x + W * (0.3 + 0.3 * rnd(sd, 6)), y - crownH - 2.5 * m, 0.12 * m, 2.5 * m);
    }
    c.fillStyle = css(surf(F, shade(body, -0.1), wf));
    c.fillRect(x - 0.1 * m, y, W + 0.2 * m, 0.5 * m);
  });
  // live: lit windows (batched by colour), figures, the red aviation light
  if (k.night > 0.02) {
    const c = F.ctx;
    const share = typeof o.lit === 'number' ? o.lit : 0.55;
    const warmK = o.warm ?? 0.35;
    const dimK = o.dim ?? 0.3;
    const blindK = o.blinds ?? 0.2;
    const figShare = typeof o.fig === 'number' ? o.fig : 0.5;
    const cool = emit(F, mix(COOL, C('#BFD8F0'), 0.3));
    const warm = emit(F, WARM);
    const pc = new Path2D();
    const pw = new Path2D();
    const pf = new Path2D();
    const pd = new Path2D();
    const pb = new Path2D();
    const [vl, vt, vr, vb] = F.view(F.p, 20);
    const j0 = Math.max(0, Math.floor((vt - y - 1.5 * m) / fh));
    const j1 = Math.min(rows - 1, Math.ceil((vb - y) / fh));
    const i0 = Math.max(0, Math.floor((vl - x) / bay) - 1);
    const i1 = Math.min(cols - 1, Math.ceil((vr - x) / bay));
    const tiny = fh * F.px() < 6; // too small for figures to read
    // windows big enough on screen get a painted interior (a sprite per light and size) instead of a
    // flat fill: the ceiling's tube along the top, the room darker low, a desk's edge, a figure
    const winPx = win(0, 0).h * F.px();
    const sprites = winPx >= 14;
    const spr = sprites ? winSprites(F, win(0, 0).w / win(0, 0).h, winPx) : null;
    const blits: Array<[CanvasImageSource, Rect]> = [];
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const l = typeof o.lit === 'function' ? o.lit(i, j) : rnd(i * 977 + j * 131, sd + 7) < share ? 1 : 0;
      if (l < 0.05) continue;
      const r = win(i, j);
      const isWarm = rnd(i * 31 + j, sd + 8) < warmK;
      const q = rnd(i * 7 + j * 977, sd + 15);
      if (spr) blits.push([q < dimK ? spr.dim : isWarm ? spr.warm : spr.cool, r]);
      else if (q < dimK) pd.rect(r.x, r.y, r.w, r.h); // a dim room (a desk lamp far back, blinds down)
      else (isWarm ? pw : pc).rect(r.x, r.y, r.w, r.h);
      if (q > dimK && q < dimK + blindK) pb.rect(r.x, r.y, r.w, r.h * (0.25 + 0.5 * rnd(i + j, sd + 16))); // a blind part way
      const f = typeof o.fig === 'function' ? o.fig(i, j) : rnd(i * 53 + j * 7, sd + 9) < figShare ? 1 : 0;
      if (f > 0.05 && spr) {
        const fx = r.x + r.w * (0.3 + 0.4 * rnd(i + j * 91, sd + 10));
        blits.push([spr.fig, {x: fx - r.h * 0.42, y: r.y + r.h * 0.22, w: r.h * 0.84, h: r.h * 0.78}]);
      } else if (f > 0.05 && !tiny) {
        // a figure at a desk: a head and shoulders behind a monitor, in silhouette
        const fx = r.x + r.w * (0.3 + 0.4 * rnd(i + j * 91, sd + 10));
        const hr = Math.min(r.h * 0.11, r.w * 0.12);
        const by = r.y + r.h;
        pf.moveTo(fx + hr, by - r.h * 0.5);
        pf.arc(fx, by - r.h * 0.5, hr, 0, TAU);
        pf.rect(fx - hr * 1.7, by - r.h * 0.5 + hr * 0.9, hr * 3.4, r.h * 0.5 - hr * 0.9);
        pf.rect(fx + hr * 1.9, by - r.h * 0.42, hr * 2.2, hr * 1.6);
      }
    }
    c.save();
    c.globalAlpha = k.night;
    let room: Rect | null = null;
    for (const [img, r] of blits) {
      if (img === spr?.fig && room) blitIn(c, img, r, room);
      else {
        c.drawImage(img, r.x, r.y, r.w, r.h);
        room = r;
      }
    }
    c.fillStyle = css(cool);
    c.fill(pc);
    c.fillStyle = css(warm);
    c.fill(pw);
    c.fillStyle = css(mix(warm, C('#2A2430'), 0.6));
    c.fill(pd);
    c.fillStyle = css(mix(cool, C('#5A6070'), 0.45));
    c.fill(pb);
    c.fillStyle = css(mix(cool, C('#1E2434'), 0.75));
    c.fill(pf);
    c.restore();
    if (crownH > 0 && fract(F.t * 0.5 + rnd(sd, 11)) < 0.5) {
      glowAt(c, x + W * (0.3 + 0.3 * rnd(sd, 6)), y - crownH - 2.5 * m, 0.6 * m, C('#FF4A3A'), 0.8 * k.night);
    }
  }
  return {rect: {x, y, w: W, h: Hb}, cols, rows, win};
}

/** Draw img into dst, clipped to the rectangle clip (a source sub-rectangle, no canvas clip). */
function blitIn(c: Ctx, img: CanvasImageSource & {width: number; height: number}, dst: Rect, clip: Rect): void {
  const x0 = Math.max(dst.x, clip.x);
  const y0 = Math.max(dst.y, clip.y);
  const x1 = Math.min(dst.x + dst.w, clip.x + clip.w);
  const y1 = Math.min(dst.y + dst.h, clip.y + clip.h);
  if (x1 <= x0 || y1 <= y0) return;
  const sx = img.width / dst.w;
  const sy = img.height / dst.h;
  c.drawImage(img, (x0 - dst.x) * sx, (y0 - dst.y) * sy, (x1 - x0) * sx, (y1 - y0) * sy, x0, y0, x1 - x0, y1 - y0);
}

interface WinSprites {cool: Surface; warm: Surface; dim: Surface; fig: Surface}
const SPRITES = new Map<string, WinSprites>();

/** Painted window interiors for lit office windows of aspect w/h seen at px screen pixels tall: the
 *  tube light along the ceiling, the room darker toward the floor, the edge of a desk; and one seated
 *  figure behind a monitor (its glow on the face). A pure function of the light and the size step. */
function winSprites(F: Frame, aspect: number, px: number): WinSprites {
  const dev = devScale(F.ctx) / Math.max(F.px(), 1e-6);
  const step = Math.pow(2, Math.ceil(Math.log2(Math.max(8, px * dev)) * 4) / 4);
  const key = hkey('win', look(F).id, aspect.toFixed(3), step.toFixed(1));
  const hit = SPRITES.get(key);
  if (hit) return hit;
  const H = Math.ceil(step);
  const Wd = Math.max(4, Math.ceil(step * aspect));
  const room = (tone: RGB, depth: RGB, tube: number): Surface => {
    const cv = canvas(Wd, H);
    const g = ctx2d(cv);
    const gr = g.createLinearGradient(0, 0, 0, H);
    gr.addColorStop(0, css(mix(tone, [1, 1, 1], 0.35 * tube)));
    gr.addColorStop(0.12, css(tone));
    gr.addColorStop(0.55, css(mix(tone, depth, 0.35)));
    gr.addColorStop(0.72, css(mix(tone, depth, 0.7)));
    gr.addColorStop(1, css(depth));
    g.fillStyle = gr;
    g.fillRect(0, 0, Wd, H);
    // the tube light and its spill, the far wall's partitions, the desk's edge
    g.fillStyle = css(mix(tone, [1, 1, 1], 0.8), tube);
    g.fillRect(Wd * 0.08, H * 0.035, Wd * 0.84, Math.max(1, H * 0.03));
    g.fillStyle = css(mix(tone, depth, 0.5), 0.5);
    g.fillRect(0, H * 0.52, Wd, H * 0.05);
    g.fillStyle = css(mix(tone, [1, 1, 1], 0.25), 0.55);
    g.fillRect(0, H * 0.7, Wd, Math.max(1, H * 0.018));
    // a faint sheen on the glass
    g.fillStyle = 'rgba(255,255,255,0.06)';
    g.beginPath();
    g.moveTo(Wd * 0.55, 0);
    g.lineTo(Wd * 0.75, 0);
    g.lineTo(Wd * 0.35, H);
    g.lineTo(Wd * 0.15, H);
    g.fill();
    return cv;
  };
  const cool = emit(F, mix(COOL, C('#BFD8F0'), 0.3));
  const warm = emit(F, WARM);
  const deep = C('#2C3448');
  const out: WinSprites = {
    cool: room(cool, mix(cool, deep, 0.55), 0.9),
    warm: room(warm, mix(warm, C('#3A2C30'), 0.55), 0.6),
    dim: room(mix(warm, C('#2A2430'), 0.6), C('#1E1A24'), 0),
    fig: figSprite(F, Math.ceil(step * 0.84), Math.ceil(step * 0.78), cool),
  };
  if (SPRITES.size > 160) SPRITES.clear();
  SPRITES.set(key, out);
  return out;
}

/** One worker at a desk seen through the window: head and shoulders over a monitor's back, lit by
 *  its glow from below; a w x h sprite (the window's height is h / 0.78). */
function figSprite(F: Frame, w: number, h: number, room: RGB): Surface {
  const cv = canvas(Math.max(4, w), Math.max(4, h));
  const g = ctx2d(cv);
  const u = h / 0.78; // the window's height
  const cx = w / 2;
  const shirt = mix(C('#46506A'), room, 0.18);
  const skin = mix(C('#C9B3A8'), C('#9FC4F0'), 0.35);
  const hair = C('#1E2230');
  const headY = u * 0.22;
  const hr = u * 0.085;
  // shoulders and arms toward the keyboard
  g.fillStyle = css(shirt);
  g.beginPath();
  g.moveTo(cx - u * 0.2, h);
  g.bezierCurveTo(cx - u * 0.21, headY + hr * 1.6, cx - u * 0.12, headY + hr * 1.05, cx, headY + hr * 1.05);
  g.bezierCurveTo(cx + u * 0.12, headY + hr * 1.05, cx + u * 0.21, headY + hr * 1.6, cx + u * 0.2, h);
  g.closePath();
  g.fill();
  // the head, lit from the screen below
  const fg = g.createLinearGradient(0, headY - hr, 0, headY + hr);
  fg.addColorStop(0, css(mix(skin, C('#20263A'), 0.45)));
  fg.addColorStop(1, css(skin));
  g.fillStyle = fg;
  g.beginPath();
  g.ellipse(cx, headY, hr * 0.92, hr, 0, 0, TAU);
  g.fill();
  g.fillStyle = css(hair);
  g.beginPath();
  g.ellipse(cx, headY - hr * 0.3, hr * 0.98, hr * 0.78, 0, Math.PI, TAU);
  g.fill();
  // the monitor's back, dark, its glow round the edges
  const mw = u * 0.3;
  const mh = u * 0.2;
  const my = u * 0.4;
  g.fillStyle = css(C('#9FD0FF'), 0.25);
  g.fillRect(cx - mw / 2 - u * 0.015, my - u * 0.015, mw + u * 0.03, mh + u * 0.02);
  g.fillStyle = css(C('#1C2030'));
  g.fillRect(cx - mw / 2, my, mw, mh);
  g.fillRect(cx - u * 0.015, my + mh, u * 0.03, u * 0.08);
  return cv;
}

/** A row of seeded towers for one parallax layer (only those in view are drawn). gap: metres
 *  between towers (varied). Options pass through to every tower. */
export function skyline(F: Frame, x0: number, x1: number, yG: number, o: TowerOpts & {gap?: number} = {}): TowerAnchors[] {
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const [vl, , vr] = F.view(F.p, 100);
  const out: TowerAnchors[] = [];
  let x = x0;
  for (let i = 0; x < x1; i++) {
    const s = sd * 131 + i;
    const cols = 5 + Math.floor(rnd(s, 2) * 9);
    const w = cols * (o.bay ?? 2.6) * m + 1.2 * m;
    // heights vary around o.floors (never one even wall of towers)
    const floors = o.floors ? Math.max(4, Math.round(o.floors * (0.55 + 0.9 * rnd(s, 14)))) : undefined;
    if (x + w > vl && x < vr) out.push(tower(F, x, yG + rnd(s, 12) * 2 * m, {...o, seed: s, cols, floors}));
    x += w + (o.gap ?? 2 + 6 * rnd(s, 13)) * m;
  }
  return out;
}

// ---- the street ------------------------------------------------------------------------------------
/** A wet night street (see the header). Returns the lamp heads. */
export function nightStreet(F: Frame, x0: number, x1: number, yG: number, yNear: number,
  o: {m?: number; seed?: number; lampGap?: number; wet?: number} = {}): Pt[] {
  const m = o.m ?? M;
  const c = F.ctx;
  const sd = o.seed ?? 0;
  const k = look(F);
  const wet = o.wet ?? 0.7;
  const [vl, , vr] = F.view(F.p, 80);
  const a = Math.max(x0, vl);
  const b = Math.min(x1, vr);
  // pavement strip, kerb, road
  const pav = yG + 0.9 * m;
  c.fillStyle = css(surf(F, C('#8E8C88'), faceW(F, 'top')));
  c.fillRect(a, yG, b - a, pav - yG);
  c.fillStyle = css(surf(F, C('#B8B6B0'), faceW(F, 'top')));
  c.fillRect(a, pav - 0.08 * m, b - a, 0.12 * m);
  c.fillStyle = css(surf(F, C('#3E4046'), faceW(F, 'top')));
  c.fillRect(a, pav + 0.04 * m, b - a, yNear - pav);
  const d = yNear - pav;
  c.fillStyle = css(surf(F, C('#E8E4D8'), faceW(F, 'top')), 0.55);
  for (let x = Math.floor(a / (6 * m)) * 6 * m; x < b; x += 6 * m) c.fillRect(x, pav + d * 0.5, 3 * m, Math.max(1 / F.px(), 0.08 * m));
  // puddles: the sky and the lamps in them
  for (let i = 0; i < 12; i++) {
    const px = lerp(x0, x1, rnd(i, sd + 1));
    if (px < a - 4 * m || px > b + 4 * m) continue;
    const py = pav + d * (0.15 + 0.8 * rnd(i, sd + 2));
    const rw = (1 + 3 * rnd(i, sd + 3)) * m;
    c.fillStyle = css(mix(F.light.upper, F.light.horizon, 0.5), 0.35 * wet);
    c.beginPath();
    c.ellipse(px, py, rw, rw * 0.08 * (1 + (py - pav) / d), 0, 0, TAU);
    c.fill();
  }
  const heads: Pt[] = [];
  const gap = (o.lampGap ?? 22) * m;
  for (let x = Math.floor(a / gap) * gap; x < b + gap; x += gap) {
    const h = streetLamp(F, c, x, yG + 0.5 * m, {m, h: 8, dir: 1});
    heads.push(h);
    if (k.night > 0.02 && wet > 0) {
      // the lamp's long reflection down the wet road
      const g = c.createLinearGradient(0, pav, 0, yNear);
      g.addColorStop(0, css(emit(F, WARM), 0.35 * wet * k.night));
      g.addColorStop(1, css(emit(F, WARM), 0));
      c.fillStyle = g;
      c.fillRect(h[0] - 0.25 * m, pav, 0.5 * m, d);
    }
  }
  return heads;
}

/** The river of car lights (see the header): lanes between y0 (far) and y1 (near); half the lanes
 *  come toward the camera (white trails), half go (red). density 0..1. */
export function lightTrails(F: Frame, x0: number, x1: number, y0: number, y1: number,
  o: {m?: number; lanes?: number; density?: number; seed?: number; speed?: number; t?: number} = {}): void {
  const c = F.ctx;
  const m = o.m ?? M;
  const lanes = o.lanes ?? 6;
  const sd = o.seed ?? 0;
  const t = o.t ?? F.t;
  const k = look(F);
  const [vl, , vr] = F.view(F.p, 100);
  const a = Math.max(x0, vl);
  const b = Math.min(x1, vr);
  const span = b - a;
  // the road's sheen under the trails
  c.fillStyle = grad(c, 0, y0, 0, y1, [[0, css(surf(F, C('#2A2C34'), 0.2))], [1, css(surf(F, C('#1E2028'), 0.15))]]);
  c.fillRect(a, y0, span, y1 - y0);
  const white = emit(F, C('#FFF4E0'));
  const red = emit(F, C('#FF4A3A'));
  const amber = emit(F, C('#FFB050'));
  c.save();
  c.globalCompositeOperation = 'lighter';
  for (let l = 0; l < lanes; l++) {
    const u = (l + 0.5) / lanes;
    const ly = lerp(y0, y1, Math.pow(u, 1.2));
    const toward = l >= lanes / 2;
    const dir = toward ? -1 : 1;
    const v = (o.speed ?? 14) * m * (0.8 + 0.4 * rnd(l, sd + 1)) * (0.6 + 0.4 * u);
    const n = Math.round((4 + 10 * (o.density ?? 0.7)) * (span / (30 * m)) + 2);
    const pitch = span / n + 6 * m;
    const lw = (0.05 + 0.12 * u) * m;
    const col = toward ? white : red;
    // the faint continuous glow of the lane (long exposure of all the cars)
    c.fillStyle = css(col, 0.08 + 0.06 * u);
    c.fillRect(a, ly - lw * 2, span, lw * 4);
    for (let i = -1; i <= n + 1; i++) {
      const base = (i + rnd(i + l * 100, sd + 2)) * pitch;
      const x = a + (((base + dir * v * t) % (span + 2 * pitch)) + span + 2 * pitch) % (span + 2 * pitch) - pitch;
      const len = (3 + 7 * rnd(i + l * 100, sd + 3)) * m * (0.5 + u);
      const g = c.createLinearGradient(x, 0, x - dir * len, 0);
      g.addColorStop(0, css(col, 0.9));
      g.addColorStop(1, css(col, 0));
      c.fillStyle = g;
      c.beginPath();
      rr(c, Math.min(x, x - dir * len), ly - lw / 2, len, lw, lw / 2);
      c.fill();
      // a pair of points at the head (the car's lights), sometimes an amber indicator
      glowAt(c, x, ly, lw * 3, col, 0.45);
      if (rnd(i + l * 100, sd + 4) < 0.08 && fract(t * 1.6 + i) < 0.5) glowAt(c, x, ly - lw, lw * 2.5, amber, 0.6);
    }
  }
  c.restore();
  void k;
}

// ---- the overpass -----------------------------------------------------------------------------------
export interface RiverOpts {
  vx: number; vy: number; // the vanishing point (layer units)
  yNear: number; xl: number; xr: number; // the road's near edge
  yTop?: number; // nothing above this line (the bridge's soffit)
  lanes?: number; density?: number; speed?: number; t?: number; seed?: number; wet?: number;
}

/** The river of car lights seen along the road (see the header). Depth z runs from 1 at the near
 *  edge to 60 toward the vanishing point; a point at depth z sits at 1/z of the way from the
 *  vanishing point to the near edge. Cars are closed-form in t. */
export function lightRiver(F: Frame, o: RiverOpts): void {
  const c = F.ctx;
  const t = o.t ?? F.t;
  const lanes = o.lanes ?? 6;
  const sd = o.seed ?? 0;
  const wet = o.wet ?? 0.7;
  const Z0 = 1;
  const Z1 = 60;
  const at = (u: number, z: number): Pt => {
    const k = 1 / z;
    return [o.vx + (lerp(o.xl, o.xr, u) - o.vx) * k, o.vy + (o.yNear - o.vy) * k];
  };
  const top = o.yTop ?? -1e9;
  c.save();
  c.beginPath();
  c.rect(-1e5, top, 2e5, 2e5);
  c.clip();
  // the asphalt, darker far off, with a wet sheen down the middle
  const A = at(0, Z0);
  const B = at(1, Z0);
  const V = at(0.5, Z1);
  c.fillStyle = grad(c, 0, V[1], 0, A[1], [[0, css(surf(F, C('#2A2E3A'), 0.1))], [1, css(surf(F, C('#1C1E26'), 0.15))]]);
  c.beginPath();
  c.moveTo(A[0], A[1]);
  c.lineTo(B[0], B[1]);
  c.lineTo(V[0] + 2, V[1]);
  c.lineTo(V[0] - 2, V[1]);
  c.closePath();
  c.fill();
  // lane marks: dashes shortening into the distance
  c.fillStyle = css(surf(F, C('#E8E4D8'), 0.35), 0.35);
  for (let l = 1; l < lanes; l++) {
    const u = l / lanes;
    for (let z = Z0 + fract(t * 0) * 0; z < Z1; z *= 1.32) {
      const p = at(u, z);
      const q = at(u, z * 1.12);
      const w = Math.max(0.6 / F.px(), (0.12 / z) * (o.xr - o.xl) / 10);
      c.beginPath();
      c.moveTo(p[0] - w, p[1]);
      c.lineTo(p[0] + w, p[1]);
      c.lineTo(q[0] + w * 0.89, q[1]);
      c.lineTo(q[0] - w * 0.89, q[1]);
      c.fill();
    }
  }
  // the cars: a pair of lights each, a streak behind along the lane, a reflection below
  const white = emit(F, C('#FFF4E0'));
  const red = emit(F, C('#FF4A3A'));
  const halfW = (o.xr - o.xl) / 2;
  c.globalCompositeOperation = 'lighter';
  for (let l = 0; l < lanes; l++) {
    const toward = l < lanes / 2;
    const col = toward ? white : red;
    const n = Math.round(6 + 10 * (o.density ?? 0.7));
    const v = (o.speed ?? 1) * (0.8 + 0.4 * rnd(l, sd + 1)) * 0.9; // depth-log units per second
    for (let i = 0; i < n; i++) {
      // cars spread evenly in log depth, each with its own offset, flowing with t
      const ph = fract((i + rnd(i + l * 50, sd + 2) * 0.8) / n + (toward ? -1 : 1) * v * t * 0.05);
      const z = Z0 * Math.pow(Z1 / Z0, ph);
      if (z < 1.05) continue;
      const u = (l + 0.5) / lanes;
      const p = at(u, z);
      const k = 1 / z;
      const sep = halfW * 0.16 / lanes * 2 * k;
      const r = Math.max(0.8 / F.px(), halfW * 0.011 * k);
      const fade = clamp((Z1 * 0.9 - z) / (Z1 * 0.4));
      // the streak behind it (long exposure)
      const back = at(u, toward ? z * 1.35 : z / 1.18);
      const g = c.createLinearGradient(p[0], p[1], back[0], back[1]);
      g.addColorStop(0, css(col, 0.55 * fade));
      g.addColorStop(1, css(col, 0));
      c.strokeStyle = g;
      c.lineWidth = r * 1.6;
      c.lineCap = 'round';
      c.beginPath();
      c.moveTo(p[0], p[1]);
      c.lineTo(back[0], back[1]);
      c.stroke();
      glowAt(c, p[0] - sep, p[1], r * 2.4, col, 0.75 * fade);
      glowAt(c, p[0] + sep, p[1], r * 2.4, col, 0.75 * fade);
      if (wet > 0) glowAt(c, p[0], p[1] + r * 5, r * 3, col, 0.22 * wet * fade, 3.5);
    }
  }
  c.restore();
}

export interface OverpassAnchors {deck: [Pt, Pt]; rail: [Pt, Pt]; stairs: Array<[Pt, Pt]>; lamps: Pt[]; under: number}

/** The pedestrian overpass, side view (see the header): x0..x1 the span, yDeck the walking
 *  surface. Draws in the current layer; the trails go before it, people after. */
export function overpass(F: Frame, x0: number, x1: number, yDeck: number,
  o: {m?: number; wet?: number; seed?: number; part?: 'all' | 'back' | 'front'; glow?: number;
    /** the lamps' x (default every 12 m from x0 + 6 m) and their colour (default warm) */
    lamps?: number[]; lampCol?: RGB} = {}): OverpassAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const k = look(F);
  const conc = C('#9A9C9E');
  const wf = Math.max(0.35, faceW(F, 'front'));
  const slab = 0.9 * m;
  const under = yDeck + slab;
  const part = o.part ?? 'all';
  const back = part !== 'front';
  const front = part !== 'back';
  const rh = 1.2 * m;
  const rail: [Pt, Pt] = [[x0, yDeck - rh], [x1, yDeck - rh]];
  const steel = surf(F, C('#C8CED4'), wf);
  const stairs: Array<[Pt, Pt]> = [];
  for (const s of [-1, 1] as const) {
    const xe = s < 0 ? x0 : x1;
    stairs.push([[xe, yDeck], [xe + s * 9 * m, yDeck + 6 * m]]);
  }
  /** A parapet: glass panels on posts under a steel rail; the far one fainter, behind the people. */
  const parapet = (far: boolean) => {
    const a = far ? 0.55 : 1;
    const gl = c.createLinearGradient(0, yDeck - rh, 0, yDeck);
    gl.addColorStop(0, css(mix(F.light.upper, C('#C8E0E8'), 0.45), 0.24 * a));
    gl.addColorStop(1, css(mix(F.light.upper, C('#C8E0E8'), 0.3), 0.1 * a));
    c.fillStyle = gl;
    c.fillRect(x0, yDeck - rh + 0.1 * m, x1 - x0, rh - 0.1 * m);
    const posts = new Path2D();
    for (let x = x0; x <= x1 + 1; x += 1.8 * m) posts.rect(x - 0.04 * m, yDeck - rh, 0.08 * m, rh);
    posts.rect(x0, yDeck - rh, x1 - x0, 0.07 * m);
    if (!far) posts.rect(x0, yDeck - 0.12 * m, x1 - x0, 0.05 * m);
    c.fillStyle = css(far ? mix(steel, F.light.fog, 0.35) : steel);
    c.fill(posts);
    c.fillStyle = css(mix(steel, [1, 1, 1], 0.4), 0.6 * (o.wet ?? 0.6) * a);
    c.fillRect(x0, yDeck - rh, x1 - x0, 0.02 * m);
  };
  if (front) {
    if (!back) {
      parapet(false);
      stairRails();
      return {deck: [[x0, yDeck], [x1, yDeck]], rail, stairs, lamps: [], under};
    }
  }
  // piers
  for (const px of [x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7]) {
    c.fillStyle = grad(c, px - 0.5 * m, 0, px + 0.5 * m, 0, [[0, css(surf(F, conc, wf * 0.4))], [0.4, css(surf(F, conc, wf))], [1, css(surf(F, conc, wf * 0.3))]]);
    c.fillRect(px - 0.5 * m, under, m, 8 * m);
  }
  // stair flights down at both ends, stepped along their top edge
  for (const [[xe, ye], [xb, yb]] of stairs) {
    const s = Math.sign(xb - xe);
    c.fillStyle = css(surf(F, shade(conc, -0.05), wf * 0.8));
    c.beginPath();
    c.moveTo(xe, ye);
    const n = 36;
    for (let i = 0; i < n; i++) {
      const xa = xe + ((xb - xe) * i) / n;
      const ya = ye + ((yb - ye) * (i + 1)) / n;
      c.lineTo(xa, ya);
      c.lineTo(xa + ((xb - xe) / n), ya);
    }
    c.lineTo(xb, yb + 0.6 * m);
    c.lineTo(xe, under);
    c.closePath();
    c.fill();
    void s;
  }
  // the deck slab with a lit edge, the soffit dark, a blue band of the bridge's paint
  c.fillStyle = grad(c, 0, yDeck, 0, under, [[0, css(surf(F, conc, faceW(F, 'top')))], [0.15, css(surf(F, conc, wf))], [1, css(surf(F, shade(conc, -0.1), wf * 0.6))]]);
  c.fillRect(x0, yDeck, x1 - x0, slab);
  c.fillStyle = css(surf(F, C('#2F6AAE'), wf));
  c.fillRect(x0, yDeck + slab * 0.55, x1 - x0, slab * 0.12);
  if ((o.wet ?? 0.6) > 0) {
    c.fillStyle = css(mix(surf(F, conc, faceW(F, 'top')), F.light.upper, 0.5), 0.8 * (o.wet ?? 0.6));
    c.fillRect(x0, yDeck, x1 - x0, Math.max(1 / F.px(), 0.03 * m));
  }
  if (part === 'back') parapet(true);
  // lamps on the far parapet, every 12 m (or where o.lamps puts them)
  const lamps: Pt[] = [];
  const gl = o.glow ?? 1;
  const lampC = o.lampCol ?? WARM;
  const lampXs: number[] = o.lamps ?? [];
  if (!o.lamps) for (let x = x0 + 6 * m; x < x1; x += 12 * m) lampXs.push(x);
  for (const x of lampXs) {
    lamps.push([x, yDeck - 3.6 * m]);
    c.fillStyle = css(steel);
    c.fillRect(x - 0.05 * m, yDeck - 3.6 * m, 0.1 * m, 2.4 * m);
    c.fillStyle = css(mix(surf(F, C('#E8E4D8'), wf), emit(F, lampC), k.night));
    c.beginPath();
    rr(c, x - 0.25 * m, yDeck - 3.75 * m, 0.5 * m, 0.18 * m, 0.08 * m);
    c.fill();
    if (k.night > 0.02) {
      glowAt(c, x, yDeck - 3.66 * m, 1.6 * m * gl, emit(F, lampC), 0.55 * k.night);
      glowAt(c, x, yDeck, 3 * m * gl, emit(F, lampC), 0.22 * k.night, 0.3);
    }
  }
  if (part === 'all') {
    parapet(false);
    stairRails();
  }
  return {deck: [[x0, yDeck], [x1, yDeck]], rail, stairs, lamps, under};

  function stairRails(): void {
    c.strokeStyle = css(steel);
    c.lineWidth = Math.max(0.06 * m, 1 / F.px());
    c.beginPath();
    for (const [[xe, ye], [xb, yb]] of stairs) {
      c.moveTo(xe, ye - 1.1 * m);
      c.lineTo(xb, yb - 1.1 * m);
    }
    c.stroke();
  }
}

export interface Overpass3qAnchors {deck: (u: number, v: number) => Pt; rail: (u: number, side: -1 | 1) => Pt; s: (u: number) => number; P: Persp}

/** The overpass in three-quarter view (see the header). The deck is 3.5 m wide and L m long,
 *  running away from the camera along z; the road crosses under it along x. u 0..1 along the deck,
 *  v -1..1 across it. */
export function overpass3q(F: Frame, o: {cam?: Partial<PerspOpts>; L?: number; wet?: number; seed?: number; t?: number} = {}): Overpass3qAnchors {
  const c = F.ctx;
  const L = o.L ?? 40;
  const P = new Persp({x: 960, y: 600, f: 900, eye: [2.6, 1.6, -3], yaw: -0.22, pitch: -0.05, ...o.cam});
  const k = look(F);
  const deckW = 3.5;
  const hDeck = 0; // the deck is the eye's floor
  const road = -6.5;
  const t = o.t ?? F.t;
  // the road below, crossing along x; its trails
  const col = (b: RGB, w: number) => css(surf(F, b, w));
  P.fill(c, [[-60, road, 8], [60, road, 8], [60, road, 30], [-60, road, 30]], col(C('#24262E'), 0.15));
  c.save();
  c.globalCompositeOperation = 'lighter';
  for (let l = 0; l < 6; l++) {
    const z = 10 + l * 3.2;
    const toward = l >= 3;
    const cc = emit(F, toward ? C('#FFF4E0') : C('#FF4A3A'));
    for (let i = 0; i < 9; i++) {
      const v = 16 * (0.8 + 0.4 * rnd(l, 3));
      const x = ((((i * 13.7 + rnd(i + l * 20, 4) * 9) + (toward ? -1 : 1) * v * t) % 120) + 120) % 120 - 60;
      const len = 4 + 6 * rnd(i + l * 20, 5);
      const A = P.pt([x, road + 0.6, z]);
      const B = P.pt([x - (toward ? -1 : 1) * len, road + 0.6, z]);
      const g = c.createLinearGradient(A[0], A[1], B[0], B[1]);
      g.addColorStop(0, css(cc, 0.9));
      g.addColorStop(1, css(cc, 0));
      c.strokeStyle = g;
      c.lineWidth = Math.max(1, 0.12 * P.s([x, road, z]));
      c.lineCap = 'round';
      c.beginPath();
      c.moveTo(A[0], A[1]);
      c.lineTo(B[0], B[1]);
      c.stroke();
    }
  }
  c.restore();
  // the deck: its soffit edge, the walking surface (wet sheen), the two parapets
  const conc = C('#8E9094');
  P.fill(c, [[0, hDeck, 0], [deckW, hDeck, 0], [deckW, hDeck, L], [0, hDeck, L]],
    P.grad(c, [deckW / 2, 0, 0], [deckW / 2, 0, L], [[0, col(conc, faceW(F, 'top'))], [1, css(mix(surf(F, conc, 0.3), F.light.fog, 0.4))]]));
  P.fill(c, [[deckW, hDeck, 0], [deckW, hDeck - 0.9, 0], [deckW, hDeck - 0.9, L], [deckW, hDeck, L]], col(shade(conc, -0.08), 0.4));
  if ((o.wet ?? 0.6) > 0 && k.night > 0.02) {
    for (let z = 4; z < L; z += 8) {
      const q = P.pt([deckW * 0.5, 0, z]);
      glowAt(c, q[0], q[1], 1.2 * P.s([deckW * 0.5, 0, z]), emit(F, WARM), 0.25 * k.night, 0.25);
    }
  }
  const rh = 1.2;
  const steel = surf(F, C('#C8CED4'), 0.7);
  for (const x of [0, deckW]) {
    P.fill(c, [[x, 0.1, 0.2], [x, rh, 0.2], [x, rh, L], [x, 0.1, L]], css(mix(F.light.upper, C('#C8E0E8'), 0.4), 0.15));
    c.strokeStyle = css(steel);
    c.lineCap = 'round';
    c.beginPath();
    for (let z = 0.5; z < L; z += 1.8) {
      const a = P.pt([x, 0, z]);
      const b = P.pt([x, rh, z]);
      c.moveTo(a[0], a[1]);
      c.lineTo(b[0], b[1]);
    }
    c.lineWidth = Math.max(1, 0.04 * P.s([x, 0, 4]));
    c.stroke();
    c.beginPath();
    for (const y of [rh, rh * 0.5]) {
      const a = P.pt([x, y, 0.2]);
      const b = P.pt([x, y, L]);
      c.moveTo(a[0], a[1]);
      c.lineTo(b[0], b[1]);
    }
    c.lineWidth = Math.max(1, 0.06 * P.s([x, rh, 2]));
    c.stroke();
  }
  // lamps on the parapets
  for (let z = 3; z < L; z += 10) {
    for (const x of [0, deckW]) {
      const a = P.pt([x, rh, z]);
      const b = P.pt([x, 3.4, z]);
      c.strokeStyle = css(steel);
      c.lineWidth = Math.max(1, 0.06 * P.s([x, 2, z]));
      c.beginPath();
      c.moveTo(a[0], a[1]);
      c.lineTo(b[0], b[1]);
      c.stroke();
      if (k.night > 0.02) glowAt(c, b[0], b[1], 0.9 * P.s([x, 3.4, z]), emit(F, WARM), 0.6 * k.night);
    }
  }
  const deck = (u: number, v: number): Pt => P.pt([deckW * (0.5 + 0.5 * v), 0, u * L]);
  return {deck, rail: (u, side) => P.pt([side < 0 ? 0 : deckW, rh, u * L]), s: (u) => P.s([deckW / 2, 0, u * L]), P};
}

export type {V3};
