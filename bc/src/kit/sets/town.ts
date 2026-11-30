/**
 * sets/town: the county-town street of part 2. Shop houses two to five storeys tall (tiled or
 * painted, enclosed balconies, air-conditioner boxes, laundry), shopfronts with roll-up shutters,
 * striped awnings that throw their shadow over the doorway, sign boards and light boxes carrying
 * abstract marks (never words), goods stacked outside; the bus station (a hall, a long canopy over
 * the bays, a big roof sign); cables strung across the facades.
 *
 * Units: metres times `m` (100 at parallax 1). x is the left edge, yG the pavement line (the
 * buildings' foot); the pavement itself is `road(..., {kind: 'tiles'})` from sets/build.
 *
 *   F.layer(1, () => {
 *     const shops = townStreet(F, -600, 2600, 860, {seed: 4});   // -> [{rect, door, sign, front}]
 *     const st = busStation(F, 2700, 860);                        // -> {bay, door, sign, canopy}
 *   });
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, blob, clamp, css, fract, lerp, mix, rnd, shade, smoothPoly} from '../core';
import {C, COOL, Ctx, M, Rect, WARM, ao, cached, emit, face, faceW, glowAt, grad, hkey, lkey, look, rr, shadow, sideFace, surf} from './paint';
import {facade, marks, pottedPlant, streetLamp, wall, wire} from './build';
import {Grid, autoState, drawWindow, winPal, winSky} from './windows';
import {scooter} from './vehicles';

const PAINTS = ['#EDE4D2', '#E6D2C4', '#DCE0DA', '#F1E8D0', '#D9CDB8', '#E8E3DA', '#CFD9DC'].map(C);
const TILES = ['#F1F0EC', '#EDE9DF', '#E9ECEC'].map(C);
const SIGNS = ['#C8352B', '#2F6AAE', '#E7B43A', '#2E8A5C', '#D8682A', '#F4F1EA', '#7A3E8E'].map(C);
const AWN: Array<[string, string]> = [['#C8352B', '#F2EEE6'], ['#2F6AAE', '#F2EEE6'], ['#2E8A5C', '#EFE9D8'],
  ['#E39A30', '#F5EEDC'], ['#3E7CB8', '#3E7CB8']];

export interface ShopOpts {
  m?: number; seed?: number; floors?: number; w?: number; // metres wide
  shutter?: number; // 0 up ... 1 down
  lit?: number; // the shop's light at night (0..1)
  awning?: boolean; goods?: boolean;
}
export interface ShopAnchors {rect: Rect; door: Rect; sign: Rect; front: Rect}

/** One shop house (see the header). */
export function shopHouse(F: Frame, x: number, yG: number, o: ShopOpts = {}): ShopAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const floors = o.floors ?? 2 + Math.floor(rnd(sd, 1) * 3);
  const W = (o.w ?? 3.8 + Math.floor(rnd(sd, 2) * 4) * 0.9) * m;
  const gh = 3.9 * m;
  const fh = 3.0 * m;
  const H = gh + (floors - 1) * fh + 0.7 * m;
  const y = yG - H;
  const tiled = rnd(sd, 3) < 0.4;
  const base = tiled ? TILES[Math.floor(rnd(sd, 4) * TILES.length)] : PAINTS[Math.floor(rnd(sd, 4) * PAINTS.length)];
  const shutter = o.shutter ?? (rnd(sd, 5) < 0.2 ? 0.75 : 0.12 + 0.2 * rnd(sd, 6));
  const lit = o.lit ?? 0.7 + 0.3 * rnd(sd, 7);
  const awning = o.awning ?? rnd(sd, 8) < 0.65;
  const cols = Math.max(1, Math.round(W / (2.7 * m)));
  const enclosed = floors > 2 && rnd(sd, 9) < 0.5 ? 1 + Math.floor(rnd(sd, 10) * (floors - 2)) : -1;
  const roofJunk = rnd(sd, 11);
  const grid: Grid = {x: x + (W / cols) * 0.2, y: y + 0.7 * m + 0.75 * m, cols, rows: floors - 1, w: (W / cols) * 0.6,
    h: 1.5 * m, gx: W / cols, gy: fh, kind: 'shop', seed: sd, jitter: 0.15, skip: (_, j) => j === enclosed - 1};
  const sign = {x: x + 0.12 * m, y: yG - gh + 0.12 * m, w: W - 0.24 * m, h: 0.95 * m};
  const fy = sign.y + sign.h + 0.2 * m;
  const front = {x: x + 0.25 * m, y: fy, w: W - 0.5 * m, h: yG - 0.15 * m - fy};
  const top = y - 1.6 * m;
  const key = hkey('shop', sd, floors, W, shutter, lit, awning, o.goods ?? true, m, lkey(F));
  cached(F, key, x - 0.4 * m, top, W + 0.8 * m, yG - top + 0.1 * m, (cc) => {
    facade(F, cc, {x, y, w: W, h: H - gh + 0.05 * m, base, m, seed: sd, wear: tiled ? 0.5 : 1.1, cracks: tiled ? 0 : 1,
      foot: false, corners: 0.6, grids: [grid], kind: 'shop',
      bands: Array.from({length: Math.max(0, floors - 2)}, (_, f) => ({y: y + 0.7 * m + (f + 1) * fh - 0.1 * m, h: 0.14 * m}))});
    if (tiled) tileGrid(F, cc, x, y + 0.7 * m, W, H - gh - 0.65 * m, m, base);
    if (enclosed > 0) enclosedBalcony(F, cc, x + W * 0.12, y + 0.7 * m + (enclosed - 1) * fh + 0.35 * m, W * 0.76, fh - 0.5 * m, m, sd);
    parapet(F, cc, x, y, W, m, base, sd, roofJunk);
    groundFloor(F, cc, x, yG, W, gh, m, sd, base, sign, front, shutter, lit, awning, o.goods ?? true);
  });
  const k = look(F);
  if (k.night > 0.02) {
    // light boxes and the shop's light on the pavement (live: additive over whatever is in front)
    const sc = SIGNS[Math.floor(rnd(sd, 13) * SIGNS.length)];
    if (rnd(sd, 12) < 0.6) glowAt(c, sign.x + sign.w / 2, sign.y + sign.h / 2, sign.w * 0.62, emit(F, mix(sc, C('#FFFFFF'), 0.3)), 0.32 * k.night, 0.55);
    const sl = lit * (1 - shutter) * k.night;
    glowAt(c, front.x + front.w / 2, yG + 0.3 * m, front.w * 0.8, emit(F, rnd(sd, 30) < 0.5 ? COOL : WARM), 0.3 * sl, 0.3);
  }
  return {rect: {x, y, w: W, h: H}, door: {x: front.x + front.w * 0.3, y: front.y, w: front.w * 0.4, h: front.h}, sign, front};
}

function tileGrid(F: Frame, c: Ctx, x: number, y: number, w: number, h: number, m: number, base: RGB): void {
  const s = Math.abs(c.getTransform().a);
  if (0.2 * m * s < 3) return;
  c.fillStyle = css(shade(face(F, base, 'front'), -0.05), 0.35);
  const lw = Math.max(0.012 * m, 0.5 / s);
  for (let yy = y + 0.2 * m; yy < y + h; yy += 0.2 * m) c.fillRect(x, yy, w, lw);
  for (let xx = x + 0.2 * m; xx < x + w; xx += 0.2 * m) c.fillRect(xx, y, lw, h);
}

function parapet(F: Frame, c: Ctx, x: number, y: number, W: number, m: number, base: RGB, sd: number, junk: number): void {
  const k = look(F);
  const pc = shade(base, -0.03);
  if (junk < 0.3) {
    // a water tank on a steel stand
    const tx = x + W * (0.15 + 0.5 * rnd(sd, 20));
    c.fillStyle = css(surf(F, C('#5E646A'), 0.4));
    c.fillRect(tx + 0.1 * m, y - 1.0 * m, 0.06 * m, 0.6 * m);
    c.fillRect(tx + 1.0 * m, y - 1.0 * m, 0.06 * m, 0.6 * m);
    c.fillStyle = grad(c, tx, 0, tx + 1.2 * m, 0, [[0, css(face(F, C('#C9CED2'), k.side < 0 ? 'sun' : 'away'))],
      [1, css(face(F, C('#C9CED2'), k.side < 0 ? 'away' : 'sun'))]]);
    c.beginPath();
    rr(c, tx, y - 1.55 * m, 1.2 * m, 0.7 * m, 0.25 * m);
    c.fill();
  } else if (junk < 0.5) {
    // rebar left for a floor never built
    c.strokeStyle = css(surf(F, C('#7A5A44'), 0.5));
    c.lineWidth = Math.max(0.025 * m, 0.6 / Math.abs(c.getTransform().a));
    c.beginPath();
    for (let i = 0; i < Math.round(W / (0.9 * m)); i++) {
      const rx = x + 0.3 * m + i * 0.9 * m;
      c.moveTo(rx, y - 0.4 * m);
      c.lineTo(rx + (rnd(i, sd + 21) - 0.5) * 0.1 * m, y - (1.0 + 0.4 * rnd(i, sd + 22)) * m);
    }
    c.stroke();
  }
  c.fillStyle = css(face(F, pc, 'front'));
  c.beginPath();
  rr(c, x - 0.08 * m, y - 0.45 * m, W + 0.16 * m, 0.55 * m, 0.03 * m);
  c.fill();
  c.fillStyle = css(face(F, pc, 'top'));
  c.fillRect(x - 0.08 * m, y - 0.45 * m, W + 0.16 * m, 0.06 * m);
  shadow(F, c, faceW(F, 'front'), {x, y: y + 0.1 * m, w: W, h: 2 * m}, (p) => p.rect(x - m, y, W + 2 * m,
    0.1 * m + k.sdy * 0.12 * m), 0.03 * m);
}

function enclosedBalcony(F: Frame, c: Ctx, x: number, y: number, w: number, h: number, m: number, sd: number): void {
  const k = look(F);
  const d = 0.8 * m;
  shadow(F, c, faceW(F, 'front'), null, (p) => {
    p.moveTo(x, y + h);
    p.lineTo(x + w, y + h);
    p.lineTo(x + w + k.sdx * d, y + h + k.sdy * d);
    p.lineTo(x + k.sdx * d, y + h + k.sdy * d);
    p.closePath();
    const sx = k.sdx < 0 ? x : x + w;
    p.rect(Math.min(sx, sx + k.sdx * d), y + k.sdy * d * 0.3, Math.abs(k.sdx * d), h);
  }, 0.1 * m);
  const P = winPal(F, 'shop', 'front', m);
  const n = Math.max(3, Math.round(w / (0.9 * m)));
  const pw = w / n;
  const sky = winSky(c, P, x, y - h, x + w, y + 2 * h);
  for (let i = 0; i < n; i++) {
    const s = autoState('shop', sd + 7, i, 0, 1, {open: 0.1, plants: 0, guard: 0, ac: 0, laundry: 0, brow: 0, towel: 0});
    drawWindow(F, c, {x: x + i * pw, y: y + 0.12 * m, w: pw, h: h - 0.95 * m}, s, P, {skyFill: sky, sill: false});
  }
  c.fillStyle = css(face(F, C('#D8D4CC'), 'front'));
  c.fillRect(x - 0.05 * m, y + h - 0.85 * m, w + 0.1 * m, 0.85 * m);
  c.fillStyle = css(face(F, C('#EEECE6'), 'top'));
  c.fillRect(x - 0.05 * m, y + h - 0.88 * m, w + 0.1 * m, 0.05 * m);
  c.fillStyle = css(face(F, C('#E9E7E0'), 'front'));
  c.fillRect(x - 0.05 * m, y, w + 0.1 * m, 0.12 * m);
}

function groundFloor(F: Frame, c: Ctx, x: number, yG: number, W: number, gh: number, m: number, sd: number, base: RGB,
  sign: Rect, front: Rect, shutter: number, lit: number, awning: boolean, goods: boolean): void {
  const k = look(F);
  const wf = faceW(F, 'front');
  // what kind of shop: shelves behind a roll-up shutter, a glass door shop, or an eatery with
  // plastic strip curtains and stools outside
  const sk = rnd(sd, 40);
  const kind = sk < 0.5 ? 'shelves' : sk < 0.75 ? 'glass' : 'eatery';
  if (kind !== 'shelves') shutter = Math.min(shutter, 0.08);
  wall(F, c, x, yG - gh, W, gh, shade(base, -0.04), {m, seed: sd + 3, wear: 0.9, plinth: 0.35 * m, cracks: 1});
  // the shop inside: lit by tubes at night, dim by day
  const cool = rnd(sd, 30) < 0.5;
  const lamp = emit(F, cool ? COOL : WARM);
  const dayIn = surf(F, C('#4E4844'), 0.15);
  const inC = mix(dayIn, mix(lamp, C('#8A7A70'), 0.35), clamp(lit * k.night + 0.12));
  c.fillStyle = grad(c, 0, front.y, 0, front.y + front.h, [[0, css(shade(inC, 0.04))], [1, css(shade(inC, -0.06))]]);
  c.fillRect(front.x, front.y, front.w, front.h);
  // shelves of goods along the back wall, a counter
  for (let r = 0; r < 4; r++) {
    const sy = front.y + front.h * (0.2 + r * 0.19);
    c.fillStyle = css(shade(inC, -0.1));
    c.fillRect(front.x + 0.1 * m, sy, front.w - 0.2 * m, 0.04 * m);
    let gx = front.x + 0.15 * m;
    let i = 0;
    while (gx < front.x + front.w - 0.3 * m) {
      const gw = (0.1 + 0.18 * rnd(i + r * 40, sd + 31)) * m;
      const ghh = (0.12 + 0.2 * rnd(i + r * 40, sd + 32)) * m;
      if (rnd(i + r * 40, sd + 33) > 0.2) {
        c.fillStyle = css(mix(surf(F, SIGNS[Math.floor(rnd(i + r * 40, sd + 34) * SIGNS.length)], 0.5), inC, 0.4));
        c.fillRect(gx, sy - ghh, gw, ghh);
      }
      gx += gw + 0.03 * m;
      i++;
    }
  }
  c.fillStyle = css(shade(inC, -0.14));
  c.fillRect(front.x + front.w * (rnd(sd, 35) < 0.5 ? 0.05 : 0.6), front.y + front.h * 0.72, front.w * 0.35, front.h * 0.28);
  if (k.night > 0.1 && lit > 0.1) {
    for (let i = 0; i < 2; i++) glowAt(c, front.x + front.w * (0.3 + 0.4 * i), front.y + 0.15 * m, front.w * 0.4, lamp, 0.25 * lit * k.night);
  }
  if (kind === 'glass') glassFront(F, c, front, m, sd, k.night * lit);
  if (kind === 'eatery') eateryFront(F, c, front, yG, m, sd);
  // the roll-up shutter and its box
  const sh = front.h * shutter;
  const sc = surf(F, C('#B9BEC0'), wf);
  c.fillStyle = grad(c, 0, front.y, 0, front.y + sh, [[0, css(sc)], [1, css(shade(sc, -0.06))]]);
  c.fillRect(front.x, front.y, front.w, sh);
  c.fillStyle = css(shade(sc, -0.1), 0.7);
  const rib = 0.09 * m;
  if (rib * Math.abs(c.getTransform().a) > 1.5) for (let yy = front.y + rib; yy < front.y + sh; yy += rib) c.fillRect(front.x, yy, front.w, rib * 0.18);
  c.fillStyle = css(shade(sc, -0.15));
  c.fillRect(front.x + front.w * 0.47, front.y + sh - 0.06 * m, front.w * 0.06, 0.05 * m);
  c.fillStyle = css(face(F, C('#A9AEB2'), 'front'));
  c.fillRect(front.x - 0.05 * m, front.y - 0.2 * m, front.w + 0.1 * m, 0.22 * m);
  if (shutter < 0.6) {
    c.fillStyle = css(surf(F, C('#C9CDD0'), wf), 0.9);
    for (const u of [0.3, 0.5, 0.7]) c.fillRect(front.x + front.w * u - 0.03 * m, front.y + sh, 0.06 * m, front.h - sh);
    c.fillRect(front.x, front.y + sh, front.w, 0.05 * m);
  }
  shadow(F, c, wf, front, (p) => {
    p.rect(front.x - m, front.y - m, front.w + 2 * m, m + k.sdy * 0.35 * m);
    const jx = k.sdx < 0 ? front.x + front.w : front.x;
    p.rect(Math.min(jx, jx + k.sdx * 0.35 * m), front.y, Math.abs(k.sdx * 0.35 * m), front.h);
  }, 0.06 * m);
  ao(F, c, front, 'bottom', 0.25 * m, 0.3);
  // the sign board (a light box on some)
  const sc2 = SIGNS[Math.floor(rnd(sd, 13) * SIGNS.length)];
  const box = rnd(sd, 12) < 0.6;
  const sCol = box ? mix(surf(F, sc2, wf), emit(F, mix(sc2, C('#FFFFFF'), 0.25)), k.night) : surf(F, sc2, wf);
  c.fillStyle = css(shade(sCol, -0.12));
  c.beginPath();
  rr(c, sign.x - 0.04 * m, sign.y - 0.04 * m, sign.w + 0.08 * m, sign.h + 0.08 * m, 0.04 * m);
  c.fill();
  c.fillStyle = grad(c, 0, sign.y, 0, sign.y + sign.h, [[0, css(shade(sCol, 0.04))], [1, css(shade(sCol, -0.03))]]);
  c.fillRect(sign.x, sign.y, sign.w, sign.h);
  const light = sc2[0] + sc2[1] + sc2[2] > 2.3;
  const mk = light ? C('#C8352B') : C(rnd(sd, 15) < 0.5 ? '#FFF4DA' : '#FFE070');
  const mkC = box ? mix(surf(F, mk, wf), emit(F, mk), k.night) : surf(F, mk, wf);
  marks(c, sign.x + sign.w * 0.1, sign.y + sign.h * 0.2, sign.w * 0.66, sign.h * 0.6, css(mkC), sd,
    Math.max(2, Math.round(sign.w / (1.3 * m))));
  c.fillStyle = css(mkC, 0.8);
  c.beginPath();
  c.arc(sign.x + sign.w * 0.86, sign.y + sign.h * 0.5, sign.h * 0.22, 0, TAU);
  c.fill();
  shadow(F, c, wf, null, (p) => p.rect(sign.x, sign.y + sign.h + 0.04 * m, sign.w, k.sdy * 0.12 * m), 0.03 * m);
  // the awning: a striped canopy sloping out over the door, its scalloped edge, its shadow
  if (awning) {
    const [a, b] = AWN[Math.floor(rnd(sd, 16) * AWN.length)];
    const ay = front.y + 0.05 * m;
    const ad = 1.1 * m;
    shadow(F, c, wf, front, (p) => p.rect(front.x - m, ay, front.w + 2 * m, 0.55 * m + k.sdy * ad), ad * (0.08 + 0.4 * k.soft));
    const n = Math.max(4, Math.round(front.w / (0.42 * m)));
    for (let i = 0; i < n; i++) {
      const x0 = front.x - 0.1 * m + (i * (front.w + 0.2 * m)) / n;
      const x1 = front.x - 0.1 * m + ((i + 1) * (front.w + 0.2 * m)) / n;
      const col = surf(F, C(i % 2 ? b : a), faceW(F, 'top') * 0.7 + wf * 0.3);
      c.fillStyle = grad(c, 0, ay - 0.05 * m, 0, ay + 0.55 * m, [[0, css(shade(col, 0.04))], [1, css(shade(col, -0.05))]]);
      c.beginPath();
      c.moveTo(x0, ay - 0.05 * m);
      c.lineTo(x1, ay - 0.05 * m);
      c.lineTo(x1, ay + 0.5 * m);
      c.quadraticCurveTo((x0 + x1) / 2, ay + 0.68 * m, x0, ay + 0.5 * m);
      c.closePath();
      c.fill();
    }
    c.fillStyle = css(shade(surf(F, C(a), wf), -0.12));
    c.fillRect(front.x - 0.12 * m, ay - 0.08 * m, front.w + 0.24 * m, 0.06 * m);
  }
  // goods put out on the pavement
  if (goods && rnd(sd, 17) < 0.7) {
    const gx = rnd(sd, 18) < 0.5 ? x + W * 0.08 : x + W * 0.66;
    const kind = rnd(sd, 19);
    if (kind < 0.35) {
      for (let i = 0; i < 5; i++) {
        c.fillStyle = css(surf(F, C(['#D8402E', '#3E7EC0', '#E9B83A'][(i + sd) % 3]), wf));
        c.beginPath();
        c.ellipse(gx + 0.35 * m, yG - 0.1 * m - i * 0.09 * m, 0.38 * m, 0.08 * m, 0, 0, TAU);
        c.fill();
      }
    } else if (kind < 0.7) {
      for (let i = 0; i < 3; i++) {
        const col = surf(F, C(i % 2 ? '#2E7A4E' : '#D2502E'), wf);
        c.fillStyle = css(col);
        c.beginPath();
        rr(c, gx + (i === 2 ? 0.1 * m : 0), yG - (i + 1) * 0.32 * m, 0.6 * m, 0.3 * m, 0.03 * m);
        c.fill();
        c.fillStyle = css(shade(col, -0.1));
        c.fillRect(gx + 0.08 * m + (i === 2 ? 0.1 * m : 0), yG - (i + 1) * 0.32 * m + 0.08 * m, 0.44 * m, 0.06 * m);
      }
    } else pottedPlant(F, c, gx + 0.3 * m, yG, 0.9 * m, sd);
  }
}

/** A glazed shopfront: aluminium doors and side lights over the lit shop, reflections, a mat. */
function glassFront(F: Frame, c: Ctx, f: Rect, m: number, sd: number, lit: number): void {
  const wf = faceW(F, 'front');
  const fr = surf(F, C('#C9CDD0'), wf);
  const n = 4;
  c.fillStyle = css(mix(F.light.upper, F.light.horizon, 0.4), 0.28 * (1 - 0.7 * lit));
  c.fillRect(f.x, f.y, f.w, f.h);
  c.fillStyle = css([1, 1, 1], 0.12 * (1 - lit));
  for (let i = 0; i < 3; i++) {
    const gx = f.x + f.w * (0.1 + 0.3 * i + 0.1 * rnd(i, sd + 41));
    c.beginPath();
    c.moveTo(gx, f.y + f.h);
    c.lineTo(gx + f.h * 0.4, f.y);
    c.lineTo(gx + f.h * 0.4 + 0.25 * m, f.y);
    c.lineTo(gx + 0.25 * m, f.y + f.h);
    c.fill();
  }
  c.fillStyle = css(fr);
  for (let i = 0; i <= n; i++) c.fillRect(f.x + (f.w * i) / n - 0.04 * m, f.y, 0.08 * m, f.h);
  c.fillRect(f.x, f.y + f.h * 0.22, f.w, 0.06 * m);
  c.fillRect(f.x, f.y + f.h - 0.12 * m, f.w, 0.12 * m);
  // door handles and a red paper strip on the glass (plain, no characters)
  c.fillStyle = css(shade(fr, -0.15));
  c.fillRect(f.x + f.w / 2 - 0.12 * m, f.y + f.h * 0.55, 0.04 * m, 0.4 * m);
  c.fillRect(f.x + f.w / 2 + 0.08 * m, f.y + f.h * 0.55, 0.04 * m, 0.4 * m);
  c.fillStyle = css(surf(F, C('#C8352B'), wf), 0.85);
  c.fillRect(f.x + f.w * 0.3, f.y + f.h * 0.3, f.w * 0.4, 0.14 * m);
}

/** An eatery: clear plastic strip curtains in the doorway, a steamer stack, stools and a low table. */
function eateryFront(F: Frame, c: Ctx, f: Rect, yG: number, m: number, sd: number): void {
  const wf = faceW(F, 'front');
  const strip = mix(F.light.upper, C('#DDEBE6'), 0.5);
  const n = Math.round(f.w / (0.18 * m));
  for (let i = 0; i < n; i++) {
    const sx = f.x + (f.w * i) / n;
    const sw = f.w / n;
    const lift = rnd(i, sd + 42) < 0.15 ? 0.25 * m : 0; // a strip pushed aside
    c.fillStyle = css(strip, 0.22 + 0.1 * (i % 2));
    c.fillRect(sx + (lift ? sw * 0.5 : 0), f.y, sw * 0.92, f.h - lift);
    c.fillStyle = css([1, 1, 1], 0.12);
    c.fillRect(sx + sw * 0.15, f.y, sw * 0.08, f.h);
  }
  // a stack of bamboo steamers on a gas ring outside the door, steam not drawn (no fake effects)
  const bx = f.x + f.w * (rnd(sd, 43) < 0.5 ? 0.06 : 0.72);
  const bam = C('#C8A46A');
  c.fillStyle = css(surf(F, C('#5A5E62'), wf));
  c.fillRect(bx, yG - 0.75 * m, 0.7 * m, 0.75 * m);
  for (let i = 0; i < 4; i++) {
    c.fillStyle = css(surf(F, i % 2 ? bam : shade(bam, -0.06), wf));
    c.beginPath();
    rr(c, bx - 0.03 * m, yG - 0.75 * m - (i + 1) * 0.2 * m, 0.76 * m, 0.19 * m, 0.04 * m);
    c.fill();
  }
  // low plastic stools and a table on the pavement
  const tx = f.x + f.w * 0.42;
  const red = C(rnd(sd, 44) < 0.5 ? '#D8402E' : '#3E7EC0');
  c.fillStyle = css(surf(F, C('#E8E4DA'), wf));
  c.fillRect(tx, yG - 0.55 * m, 1.1 * m, 0.06 * m);
  c.fillRect(tx + 0.1 * m, yG - 0.5 * m, 0.05 * m, 0.5 * m);
  c.fillRect(tx + 0.95 * m, yG - 0.5 * m, 0.05 * m, 0.5 * m);
  for (const u of [-0.45, 1.25]) {
    c.fillStyle = css(surf(F, red, wf));
    c.beginPath();
    rr(c, tx + u * m, yG - 0.32 * m, 0.32 * m, 0.08 * m, 0.03 * m);
    c.fill();
    c.fillRect(tx + u * m + 0.03 * m, yG - 0.26 * m, 0.04 * m, 0.26 * m);
    c.fillRect(tx + u * m + 0.25 * m, yG - 0.26 * m, 0.04 * m, 0.26 * m);
  }
}

/** A street tree (a plane or camphor of a county town): trunk whitewashed to 1.2 m, a broad
 *  painted crown lit on the key's side and blue-violet in its shade, its shadow pooled on the
 *  pavement. Set dressing for the town (the world kit owns the countryside's trees). Returns the
 *  crown's centre. */
export function streetTree(F: Frame, x: number, yG: number, o: {m?: number; h?: number; seed?: number} = {}): Pt {
  const c = F.ctx;
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const h = (o.h ?? 7) * m;
  const k = look(F);
  const leaf = C(['#5E8A46', '#557F48', '#6A9248'][Math.floor(rnd(sd, 1) * 3)]);
  const bark = C('#6E5E4E');
  const cx = x + (rnd(sd, 2) - 0.5) * 0.6 * m;
  const cy = yG - h * 0.72;
  const R = h * 0.36;
  // the shadow on the pavement under and away from the key
  c.fillStyle = css(F.light.line, 0.16 + 0.12 * k.direct);
  c.beginPath();
  c.ellipse(x + k.sdx * 1.8 * m, yG + 0.25 * m, R * 0.95, R * 0.12, 0, 0, TAU);
  c.fill();
  // trunk and two limbs, the whitewash band at the foot
  c.fillStyle = grad(c, x - 0.16 * m, 0, x + 0.16 * m, 0, [[0, css(face(F, bark, sideFace(F, -1)))], [1, css(face(F, bark, sideFace(F, 1)))]]);
  c.beginPath();
  c.moveTo(x - 0.18 * m, yG);
  c.quadraticCurveTo(x - 0.1 * m, yG - h * 0.4, x - 0.5 * m, cy + R * 0.2);
  c.lineTo(x - 0.3 * m, cy + R * 0.25);
  c.quadraticCurveTo(x, yG - h * 0.5, x + 0.4 * m, cy + R * 0.25);
  c.lineTo(x + 0.55 * m, cy + R * 0.3);
  c.quadraticCurveTo(x + 0.12 * m, yG - h * 0.4, x + 0.18 * m, yG);
  c.closePath();
  c.fill();
  c.fillStyle = grad(c, x - 0.18 * m, 0, x + 0.18 * m, 0, [[0, css(face(F, C('#E8E6E0'), sideFace(F, -1)))], [1, css(face(F, C('#F2F0EA'), sideFace(F, 1)))]]);
  c.fillRect(x - 0.18 * m, yG - 1.2 * m, 0.36 * m, 1.2 * m);
  // the crown: a dark mass, then lit clumps toward the key, a few clumps in shade below
  const shadeC = surf(F, leaf, 0.08);
  const midC = surf(F, leaf, faceW(F, 'front') * 0.7 + 0.15);
  const litC = surf(F, leaf, faceW(F, 'sun'));
  const lump = (bx: number, by: number, rx: number, ry: number, col: RGB, s2: number) => {
    smoothPoly(c, blob(bx, by, rx, ry, s2, 0.16, 28));
    c.fillStyle = css(col);
    c.fill();
  };
  lump(cx, cy, R, R * 0.78, shadeC, sd + 3);
  for (let i = 0; i < 7; i++) {
    const a = rnd(i, sd + 4) * TAU;
    const rr2 = R * (0.3 + 0.25 * rnd(i, sd + 5));
    const bx = cx + Math.cos(a) * R * 0.5;
    const by = cy + Math.sin(a) * R * 0.35 - R * 0.1;
    const towardKey = Math.cos(a) * k.side > 0 || Math.sin(a) < -0.3;
    lump(bx, by, rr2, rr2 * 0.75, towardKey ? midC : mix(shadeC, midC, 0.4), sd + 10 + i);
  }
  for (let i = 0; i < 5; i++) {
    const bx = cx + k.side * R * (0.15 + 0.45 * rnd(i, sd + 20));
    const by = cy - R * (0.15 + 0.4 * rnd(i, sd + 21));
    const rr2 = R * (0.15 + 0.12 * rnd(i, sd + 22));
    lump(bx, by, rr2, rr2 * 0.7, litC, sd + 30 + i);
  }
  return [cx, cy];
}

/** A street of shop houses from x0 to x1 (seeded widths and heights; only those near the view are
 *  drawn), cables strung across them, lamps and parked scooters on the pavement in front. */
export function townStreet(F: Frame, x0: number, x1: number, yG: number,
  o: {m?: number; seed?: number; scooters?: number; lamps?: boolean; wires?: boolean; trees?: number[]; pavement?: boolean} = {}): ShopAnchors[] {
  const c = F.ctx;
  const m = o.m ?? M;
  const sd = o.seed ?? 0;
  const [vl, , vr] = F.view(F.p, 100);
  const out: ShopAnchors[] = [];
  let x = x0;
  for (let i = 0; x < x1; i++) {
    const w = 3.8 + Math.floor(rnd(i, sd) * 4) * 0.9;
    if (x + w * m > vl && x < vr) out.push(shopHouse(F, x, yG, {m, seed: sd * 97 + i, w}));
    x += w * m;
  }
  if (o.wires !== false) {
    for (let k = 0; k < 3; k++) {
      const y0 = yG - (4.6 + 0.5 * k) * m;
      for (let xx = x0 + rnd(k, sd + 50) * 6 * m; xx < x1; xx += (7 + 5 * rnd(xx, sd + 51)) * m) {
        const span = (6 + 5 * rnd(xx, sd + 52)) * m;
        if (xx + span < vl || xx > vr) continue;
        wire(F, c, [xx, y0 + rnd(xx, sd + 53) * 0.4 * m], [xx + span, y0 + rnd(xx, sd + 54) * 0.4 * m], span * 0.06, {alpha: 0.7});
      }
    }
  }
  if (o.pavement !== false) {
    // the pavement in front of the shops: worn tiles, a kerb stone lit on top, its shadow on the road
    const pa = Math.max(x0, vl);
    const pb = Math.min(x1, vr);
    const yP = yG + 2.2 * m;
    c.fillStyle = grad(c, 0, yG, 0, yP, [[0, css(surf(F, C('#B8AE9E'), faceW(F, 'top')))], [1, css(surf(F, C('#A89E8E'), faceW(F, 'top')))]]);
    c.fillRect(pa, yG, pb - pa, yP - yG);
    c.fillStyle = css(shade(surf(F, C('#A89E8E'), faceW(F, 'top')), -0.1), 0.35);
    for (let y = yG + 0.45 * m; y < yP; y += 0.5 * m) c.fillRect(pa, y, pb - pa, Math.max(1 / F.px(), 0.02 * m));
    for (let i = 0; i < 10; i++) {
      const qx = lerp(x0, x1, rnd(i, sd + 70));
      c.fillStyle = css(shade(surf(F, C('#A89E8E'), faceW(F, 'top')), rnd(i, sd + 71) < 0.6 ? -0.07 : 0.05), 0.4);
      c.beginPath();
      c.ellipse(qx, yG + (0.4 + 1.5 * rnd(i, sd + 72)) * m, (0.4 + rnd(i, sd + 73)) * m, 0.12 * m, 0, 0, TAU);
      c.fill();
    }
    c.fillStyle = css(surf(F, C('#D8D2C6'), faceW(F, 'top')));
    c.fillRect(pa, yP, pb - pa, 0.12 * m);
    c.fillStyle = css(surf(F, C('#BEB8AC'), faceW(F, 'front')));
    c.fillRect(pa, yP + 0.12 * m, pb - pa, 0.15 * m);
    c.fillStyle = css(F.light.line, 0.18);
    c.fillRect(pa, yP + 0.27 * m, pb - pa, 0.08 * m);
  }
  for (const [i, tx] of (o.trees ?? []).entries()) {
    if (tx > vl - 6 * m && tx < vr + 6 * m) streetTree(F, tx, yG + 1.9 * m, {m, seed: sd * 7 + i, h: 6.5 + 2 * rnd(i, sd + 60)});
  }
  // scooters parked in loose rows, a few apart (never evenly spaced)
  const ns = Math.round(((x1 - x0) / m) * (o.scooters ?? 0.12));
  for (let k = 0; k < ns; k++) {
    // loose rows of two to four, the rows spread along the street (golden-ratio steps, seeded)
    const row = Math.floor(k / 3);
    const sx = x0 + (x1 - x0) * fract(0.17 + rnd(0, sd + 30) + row * 0.618) + (k % 3) * 0.75 * m + rnd(k, sd + 34) * 0.3 * m;
    if (sx < vl - 2 * m || sx > vr + 2 * m) continue;
    scooter(F, sx, yG + (0.5 + 0.3 * rnd(k, sd + 32)) * m, {m, seed: sd * 13 + k, dir: rnd(k, sd + 31) < 0.5 ? 1 : -1});
  }
  if (o.lamps !== false) {
    for (let lx = x0 + 6 * m; lx < x1; lx += 18 * m) {
      if (lx > vl - 3 * m && lx < vr + 3 * m) streetLamp(F, c, lx, yG + 1.1 * m, {m, h: 6.5, dir: 1});
    }
  }
  return out;
}

export interface StationAnchors {bay: [Pt, Pt]; door: Rect; sign: Rect; canopy: Rect}

/** The county-town bus station: a two-storey tiled hall with a big abstract roof sign and a long
 *  canopy on slim columns over the bus bays (its shadow over the bays). x the hall's left edge. */
export function busStation(F: Frame, x: number, yG: number, o: {m?: number; seed?: number} = {}): StationAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const sd = o.seed ?? 5;
  const W = 26 * m;
  const H = 8 * m;
  const k = look(F);
  const sign = {x: x + W * 0.16, y: yG - H - 1.9 * m, w: W * 0.68, h: 1.5 * m};
  const canopy = {x: x - 3 * m, y: yG - 4.5 * m, w: W + 6 * m, h: 0.5 * m};
  const door = {x: x + W * 0.38, y: yG - 3.3 * m, w: W * 0.24, h: 3.3 * m};
  const key = hkey('busst', sd, m, lkey(F));
  cached(F, key, x - 3.2 * m, sign.y - 0.2 * m, W + 6.4 * m, yG - sign.y + 0.3 * m, (cc) => {
    const grid: Grid = {x: x + 1.0 * m, y: yG - H + 1.2 * m, cols: 9, rows: 1, w: 2.0 * m, h: 1.6 * m, gx: 2.75 * m, gy: 0,
      kind: 'office', seed: sd, frac: {lit: 0.8, curtains: 0.3, fig: 0.2}};
    facade(F, cc, {x, y: yG - H, w: W, h: H, base: TILES[0], m, seed: sd, wear: 0.5, plinth: 0.4 * m, grids: [grid],
      bands: [{y: yG - H + 3.4 * m, h: 0.25 * m, col: C('#9DB8C8')}], eave: 0.3 * m});
    tileGrid(F, cc, x, yG - H, W, H - 3.6 * m, m, TILES[0]);
    const P = winPal(F, 'office', 'front', m);
    const sky = winSky(cc, P, door.x, door.y, door.x + door.w, yG);
    for (let i = 0; i < 4; i++) {
      drawWindow(F, cc, {x: door.x + (i * door.w) / 4, y: door.y, w: door.w / 4, h: door.h},
        autoState('office', sd + 3, i, 0, 1, {curtains: 0, fig: 0.3, lit: 1}), P, {skyFill: sky, sill: false});
    }
    cc.fillStyle = css(surf(F, C('#7E848A'), 0.5));
    for (let i = 0; i < 6; i++) cc.fillRect(sign.x + (i + 0.5) * (sign.w / 6) - 0.05 * m, sign.y + sign.h, 0.1 * m, 0.45 * m);
    const red = surf(F, C('#C8352B'), faceW(F, 'front'));
    const redN = mix(red, emit(F, C('#FF5A44')), k.night * 0.6);
    cc.fillStyle = css(shade(redN, -0.1));
    cc.beginPath();
    rr(cc, sign.x - 0.08 * m, sign.y - 0.08 * m, sign.w + 0.16 * m, sign.h + 0.16 * m, 0.06 * m);
    cc.fill();
    cc.fillStyle = css(redN);
    cc.fillRect(sign.x, sign.y, sign.w, sign.h);
    marks(cc, sign.x + sign.w * 0.08, sign.y + sign.h * 0.18, sign.w * 0.84, sign.h * 0.64,
      css(mix(surf(F, C('#FFF0D0'), faceW(F, 'front')), emit(F, C('#FFF0D0')), k.night)), sd + 1, 6);
    const wf = faceW(F, 'front');
    shadow(F, cc, wf, {x, y: canopy.y + canopy.h, w: W, h: yG - canopy.y}, (p) =>
      p.rect(x - m, canopy.y + canopy.h, W + 2 * m, k.sdy * 3.5 * m), 0.4 * m);
    for (let i = 0; i <= 7; i++) {
      const cx = canopy.x + 0.6 * m + (i * (canopy.w - 1.2 * m)) / 7;
      cc.fillStyle = grad(cc, cx - 0.14 * m, 0, cx + 0.14 * m, 0, [[0, css(face(F, C('#D6D8D6'), k.side < 0 ? 'sun' : 'away'))],
        [1, css(face(F, C('#D6D8D6'), k.side < 0 ? 'away' : 'sun'))]]);
      cc.fillRect(cx - 0.14 * m, canopy.y + canopy.h, 0.28 * m, yG - canopy.y - canopy.h);
      cc.fillStyle = css(surf(F, C('#2F6AAE'), wf));
      cc.beginPath();
      rr(cc, cx + 0.2 * m, canopy.y + canopy.h + 0.15 * m, 0.62 * m, 0.42 * m, 0.06 * m);
      cc.fill();
      cc.fillStyle = css(surf(F, C('#FFFFFF'), wf));
      for (let d = 0; d <= i % 3; d++) {
        cc.beginPath();
        cc.arc(cx + 0.36 * m + d * 0.15 * m, canopy.y + canopy.h + 0.36 * m, 0.045 * m, 0, TAU);
        cc.fill();
      }
    }
    cc.fillStyle = css(face(F, C('#E2E2DE'), 'front'));
    cc.beginPath();
    rr(cc, canopy.x, canopy.y, canopy.w, canopy.h, 0.05 * m);
    cc.fill();
    cc.fillStyle = css(face(F, C('#2F6AAE'), 'front'));
    cc.fillRect(canopy.x, canopy.y + canopy.h - 0.14 * m, canopy.w, 0.12 * m);
    cc.fillStyle = css(face(F, C('#F0F0EC'), 'top'));
    cc.fillRect(canopy.x, canopy.y, canopy.w, 0.05 * m);
  });
  if (k.night > 0.02) {
    for (let i = 0; i < 8; i++) {
      const lx = canopy.x + 1.5 * m + (i * (canopy.w - 3 * m)) / 7;
      glowAt(c, lx, canopy.y + canopy.h + 0.05 * m, 1.6 * m, emit(F, COOL), 0.35 * k.night, 0.5);
      glowAt(c, lx, yG, 2.4 * m, emit(F, COOL), 0.18 * k.night, 0.25);
    }
    glowAt(c, sign.x + sign.w / 2, sign.y + sign.h / 2, sign.w * 0.55, emit(F, C('#FF6A50')), 0.3 * k.night, 0.4);
  }
  return {bay: [[canopy.x, yG], [canopy.x + canopy.w, yG]], door, sign, canopy};
}
