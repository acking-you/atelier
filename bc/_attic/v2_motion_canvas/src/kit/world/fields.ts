/**
 * world/fields: rice paddies on the ground plane and the field ridges between them (田埂). The
 * side-view pieces near the camera (a ridge to run on, a row of rice) are in rice.ts.
 *
 *   world(F, {hor: 520, g: 380, season: 'summer', wind: 0.6});
 *   paddies(F, {p0: 0.2, p1: 1.6});                                     // the plain, far to near
 *   paddies(F, {p0: 0.2, p1: 1.6, flood: 0.3, ditch: 2600, mist: 0.8}); // dawn: mirrors, ditch, mist
 *   paddies(F, {rise: {z0: 4200, z1: 6400, h: 150}, tilt: 0.04});       // terraces climbing far right
 *   paddies(F, {path: {X: 900, w: 70}});                    // a broad ridge path running into the field
 *
 * THE LAYOUT is a pure function of the ground (common.ts: X across, z = FOCAL / p deep, both in
 * road units). Ridges across the view are contour lines of the land: levels c_k about `plot` apart
 * (never evenly), bent by a slow warp of X (`curve`), so they run in gentle near-parallel curves
 * that never cross. Ridges along the view are long lines that continue over a few bands, drifting
 * a little off the vanishing point, plus short ones, so plots differ in width (about `width`) and
 * shape and meet in T-junctions like a real field. With `rise` the land climbs between depths z0
 * and z1 (contour levels): each band is a level terrace and each ridge on the slope a riser facing
 * the camera; `tilt` (|tilt| <= 0.08) slants the contours so the climb happens toward one side.
 *
 * THE LOOK. Each plot takes a crop by season (spring: flooded mirrors, rapeseed, ploughed mud;
 * summer: young bright rice, mid and deep greens, some fresh-planted water; autumn: golds and
 * stubble; winter: stubble, earth, still water; `flood` sets the share of water), varied in tone.
 * Water mirrors the sky (skyAt), the far bank and the sun's column of glints. Ridges are low banks:
 * a lit top with a soft rim when backlit, a face in shade, and with a low sun ahead a cool shadow
 * on the plot in front. Rows of rice show only near the camera, as fine texture. Wind waves cross
 * the rice (gustX). The near ground darkens, the far field goes to a hazy gold under a low sun
 * (`haze`), and `mist` lies in soft banks over the far plots. Bands finer than about two pixels
 * merge into one hazy fill. The path and the ditch lie on the flat part (below rise.z0). Everything
 * is closed-form in F.t and covers the width of any camera that is not rolled.
 */
import type {Frame} from '../frame';
import {CX, CY, H, RGB, TAU, W, clamp, css, fbm, glow, hex, hue, lerp, mix, rnd, rsym, shade, smooth, vn2} from '../core';
import {Ctx, FOCAL, SeasonV, bySeason, env, seasonW, sv, texFill} from './common';
import {skyAt, sunPos} from './sky';
import {gustX, wind} from './wind';

export const RICE_LIT: readonly [RGB, RGB, RGB, RGB] = [hex('#A8C870'), hex('#93C855'), hex('#F2CF68'), hex('#BBAA88')];
export const BANK: readonly [RGB, RGB, RGB, RGB] = [hex('#8DB860'), hex('#7FAA55'), hex('#B0A05A'), hex('#A69E90')];
export const MUD = hex('#6E604C');
export const FROST = hex('#E6EBF0');
const STUBBLE = hex('#857456');
const SEEDLING = hex('#6FA845'); // young rice standing in water // rice stubble and earth showing through snow

/** Crops per season: the share of water and the dry kinds [weight, colour, kind]; kind 0 rice,
 *  1 young rice, 3 bare (mud, stubble, earth), 4 flowers (rapeseed). */
const CROPS: ReadonlyArray<{water: number; under: string; dry: ReadonlyArray<readonly [number, string, number]>}> = [
  {water: 0.45, under: '#6F7650', dry: [[0.32, '#E0C64A', 4], [0.33, '#8DBE5A', 1], [0.35, '#7D6A52', 3]]},
  {water: 0.16, under: '#5E7448', dry: [[0.3, '#97C356', 1], [0.4, '#5E9F45', 0], [0.3, '#467E3D', 0]]},
  {water: 0.04, under: '#7A6A4E', dry: [[0.42, '#DDB24A', 0], [0.25, '#C89A3A', 0], [0.16, '#B9B252', 0],
    [0.17, '#B49A6A', 3]]},
  {water: 0.22, under: '#6A6258', dry: [[0.5, '#A28F6E', 3], [0.3, '#8A735C', 3], [0.2, '#7F9A5A', 1]]},
];
const CROP_RGB = CROPS.map((S) => ({under: hex(S.under), dry: S.dry.map((d) => hex(d[1]))}));
const AVG = CROPS.map((S, i) => {
  let col: RGB = CROP_RGB[i].dry[0];
  let acc = S.dry[0][0];
  for (let k = 1; k < S.dry.length; k++) {
    acc += S.dry[k][0];
    col = mix(col, CROP_RGB[i].dry[k], S.dry[k][0] / acc);
  }
  return col;
});

interface Look {
  col: RGB;
  water: number;
  kind: number;
}

function cropOf(id: number, si: number, seed: number, flood: number | undefined, near: number): Look {
  const S = CROPS[si];
  // neighbours tend to share a crop (a farmer's plots, a planting day): a slow field mixed in
  const u = clamp(0.5 * rnd(id, seed + 21) + 0.5 * near);
  if (u < (flood ?? S.water)) return {col: CROP_RGB[si].under, water: 1, kind: 2};
  const v = rnd(id, seed + 22);
  let acc = 0;
  const tot = S.dry.reduce((a, d) => a + d[0], 0);
  for (let k = 0; k < S.dry.length; k++) {
    acc += S.dry[k][0] / tot;
    if (v < acc || k === S.dry.length - 1) return {col: CROP_RGB[si].dry[k], water: 0, kind: S.dry[k][2]};
  }
  return {col: CROP_RGB[si].dry[0], water: 0, kind: 0};
}

/** The crop of plot `id` in season s (fractions blend to the next season). */
function plotLook(id: number, s: number, seed: number, flood: number | undefined, near = 0.5): Look {
  const i = Math.floor(s) % 4;
  const f = s - Math.floor(s);
  const a = cropOf(id, i, seed, flood, near);
  if (f < 0.01) return a;
  const b = cropOf(id, (i + 1) % 4, seed, flood, near);
  return {col: mix(a.col, b.col, f), water: lerp(a.water, b.water, f), kind: f < 0.5 ? a.kind : b.kind};
}

export interface PaddyOpts {
  p0?: number; // far edge (parallax)
  p1?: number; // near edge
  season?: SeasonV;
  seed?: number;
  plot?: number; // mean ridge spacing in depth, road units
  width?: number; // mean spacing of the long ridges across, road units
  ridge?: number; // ridge width
  ridgeH?: number; // ridge height
  curve?: number; // how far the ridges bend (road units)
  tilt?: number; // slant of the contours (dz per dX)
  rise?: {z0: number; z1: number; h: number}; // terraces: the land climbs h between levels z0 and z1
  flood?: number; // share of flooded plots (default by season)
  frost?: number;
  snow?: number; // 0..1 snow lying on plots and ridges (water turns to ice)
  sheen?: number; // strength of the wind waves
  rows?: number; // strength of the rows near the camera
  mist?: number; // 0..1 mist banks over the far plots
  haze?: number; // 0..1 the low sun's gold over the far field (default 1)
  ditch?: number; // a ditch along the ridge nearest this depth (road units)
  path?: {X: number; w?: number; bend?: number; z1?: number}; // a broad ridge path into the field
  X?: number; // shift of the layout across (road units)
}

interface Band {
  k: number;
  e: number; // elevation of the band (road units)
  eNear: number; // elevation of the band in front of it
  divs: Div[];
  al: number; // how much of its ridges to show (fades where bands get thin)
  path: Path2D; // the band's outline on screen
}

interface Div {
  id: number;
  Xn: number; // X on the near ridge
  Xf: number; // X on the far ridge
}

export function paddies(F: Frame, o: PaddyOpts = {}): void {
  const E = env(F);
  const L = F.light;
  const s = sv(o.season ?? E.season);
  const seed = o.seed ?? 0;
  const zNear = FOCAL / (o.p1 ?? 1.5);
  const zFar = FOCAL / (o.p0 ?? 0.15);
  const plot = o.plot ?? 480;
  const width = o.width ?? 1500;
  const rw = o.ridge ?? 36;
  const rh = o.ridgeH ?? 12;
  const A = o.curve ?? 170;
  const tilt = clamp(o.tilt ?? 0, -0.08, 0.08);
  const frost = clamp(o.frost ?? 0);
  const snowK = clamp(o.snow ?? 0);
  const SNOW = hex('#F3F6FA');
  const X0 = o.X ?? 0;
  const winter = seasonW(s, 'winter');
  // ---- the camera, inlined: ground point (X, z, elevation e) to screen px
  const cam = F.cam;
  const cr = Math.cos(cam.rot);
  const sr = Math.sin(cam.rot);
  const zc = (z: number) => clamp(z, zNear, zFar);
  const proj = (X: number, z: number, e = 0): [number, number] => {
    const p = FOCAL / zc(z);
    const zoom = Math.pow(cam.zoom, p);
    const dx = (CX + (X - CX) * p - (CX + (cam.cx - CX) * p)) * zoom;
    const dy = (E.hor + E.g * p - e * p - (CY + (cam.cy - CY) * p)) * zoom;
    return [CX + dx * cr - dy * sr, CY + dx * sr + dy * cr];
  };
  const gs = (z: number) => {
    const p = FOCAL / zc(z);
    return Math.pow(cam.zoom, p) * p;
  };
  const sy = (z: number, e = 0) => proj(cam.cx, z, e)[1];
  const Xat = (sx: number, z: number) => {
    const p = FOCAL / zc(z);
    const zoom = Math.pow(cam.zoom, p);
    return CX + ((sx - CX) / zoom + CX + (cam.cx - CX) * p - CX) / p;
  };
  // ---- the land: contour levels, their bend, the terraces
  const lev = (k: number) => (k + 0.36 * rsym(k, seed + 1)) * plot;
  const warp = (X: number, c: number) => A * (2 * fbm((X - X0) / 1100, seed + 2, 3) - 1) +
    A * 0.3 * (2 * fbm((X - X0) / 520 + c / 900, seed + 3, 2) - 1) + tilt * (X - CX);
  const zr = (k: number, X: number) => lev(k) - warp(X, lev(k));
  const rise = o.rise;
  const elev = (k: number) => (rise ? rise.h * smooth((lev(k) - rise.z0) / Math.max(1, rise.z1 - rise.z0)) : 0);
  const yFar = sy(zFar, rise ? rise.h : 0);
  const yNear = Math.min(H + 4, sy(zNear));
  if (yNear <= yFar || yFar > H + 2) return;
  // ---- colours
  const toneG = (col: RGB, z: number, lit: number) => {
    const p = FOCAL / zc(z);
    return F.tone(col, Math.min(p, 1), lit * (1 - 0.55 * clamp((p - 0.85) / 0.8)));
  };
  const bankCol = mix(mix(mix(bySeason(s, BANK), FROST, frost * 0.7), MUD, 0.08), SNOW, snowK * 0.95);
  const yh = sy(1e7);
  const [sunSX] = sunPos(F);
  const back = clamp(1 - L.front * 1.4) * (1 - L.night);
  const glintA = clamp(L.sunA + L.glowA * 0.6) * (1 - L.night * 0.8);
  // the mirror of the sky for the whole field: steep near the camera (some mud seen through)
  const refl = (c: Ctx) => {
    const g = c.createLinearGradient(0, yFar, 0, yNear);
    for (let i = 0; i <= 9; i++) {
      const u = i / 9;
      const y = lerp(yFar, yNear, u);
      const d = Math.max(0, y - yh);
      const z = FOCAL / Math.max(0.02, (y - yh) / Math.max(1, E.g * Math.pow(cam.zoom, 1)));
      const p = FOCAL / zc(z);
      let col = skyAt(F, d * 1.1);
      col = mix(col, L.fog, F.fogw(Math.min(p, 1)) * 0.25);
      col = mix(col, shade(mix(col, MUD, 0.35), -0.1), clamp((p - 0.6) * 0.4));
      g.addColorStop(u, css(col));
    }
    return g;
  };
  const R = refl(F.ctx);
  // ridge samples (X along a ridge, its depth), one array per ridge, wide enough for its bands
  const ridges = new Map<number, {X: number[]; z: number[]}>();
  const ridgeS = (kk: number) => {
    let rS = ridges.get(kk);
    if (rS) return rS;
    let z = zc(lev(kk));
    let Xl = Xat(-80, z);
    let Xr = Xat(W + 80, z);
    z = zc(Math.max(z, zr(kk, Xl), zr(kk, Xr), zr(kk + 1, Xl), zr(kk + 1, Xr)));
    Xl = Xat(-80, z);
    Xr = Xat(W + 80, z);
    const step = Math.max(8, 30 / gs(zc(lev(kk))));
    const n = Math.min(400, Math.ceil((Xr - Xl) / step));
    rS = {X: [], z: []};
    for (let i = 0; i <= n; i++) {
      const X = lerp(Xl, Xr, i / n);
      rS.X.push(X);
      rS.z.push(zr(kk, X));
    }
    ridges.set(kk, rS);
    return rS;
  };
  // the points of ridge kk from Xa to Xb at elevation e (screen px, left to right)
  const along = (kk: number, Xa: number, Xb: number, e: number, out: [number, number][]) => {
    const rS = ridgeS(kk);
    out.push(proj(Xa, zr(kk, Xa), e));
    for (let i = 0; i < rS.X.length; i++) if (rS.X[i] > Xa && rS.X[i] < Xb) out.push(proj(rS.X[i], rS.z[i], e));
    out.push(proj(Xb, zr(kk, Xb), e));
    return out;
  };
  F.screen(() => {
    const c = F.ctx;
    // ---- which bands: from the near edge until they get thinner than ~2 px
    const maxW = A * 1.35 + Math.abs(tilt) * 9000;
    let k = Math.floor((zNear - maxW) / plot) - 1;
    while (k < 1e5 && lev(k + 1) + maxW < zNear) k++;
    const k1 = k;
    let kCut = k1;
    for (let kk = k1; kk < k1 + 4000; kk++) {
      const Xc = Xat(CX, zc(lev(kk)));
      const za = zr(kk, Xc);
      const zb = zr(kk + 1, Xc);
      if (za > zFar + maxW) break;
      kCut = kk + 1;
      if (za > zNear && sy(za) - sy(zb) < 2.2) break;
    }
    // ---- the far fill: everything beyond the cut, one hazy band (its top melts into the hills)
    const cutR = ridgeS(kCut);
    let yCut = yFar;
    for (let i = 0; i < cutR.X.length; i++) yCut = Math.max(yCut, proj(cutR.X[i], cutR.z[i], elev(kCut - 1))[1]);
    yCut = Math.min(yNear, yCut + 2);
    if (yCut > yFar + 0.5) {
      const g = c.createLinearGradient(0, yFar - 4, 0, yCut);
      const sI = Math.floor(s) % 4;
      const avg = mix(mix(mix(AVG[sI], AVG[(sI + 1) % 4], s - Math.floor(s)), FROST, frost * 0.5), SNOW, snowK * 0.9);
      const wat = o.flood ?? bySeasonW(s);
      for (let i = 0; i <= 6; i++) {
        const u = i / 6;
        const y = lerp(yFar - 4, yCut, u);
        const p = clamp((y - yh) / Math.max(1, E.g * Math.pow(cam.zoom, 0.3)), 0.01, 1);
        let col = F.tone(avg, p, 0.6);
        col = mix(col, skyAt(F, Math.max(0, y - yh) * 1.1), wat * 0.45);
        g.addColorStop(u, css(col, u < 0.12 ? u / 0.12 : 1));
      }
      c.fillStyle = g;
      c.beginPath();
      for (let i = 0; i <= 24; i++) {
        const x = lerp(-4, W + 4, i / 24);
        const X = Xat(x, zFar);
        const ee = rise ? rise.h * smooth((zFar + warp(X, zFar) - rise.z0) / Math.max(1, rise.z1 - rise.z0)) : 0;
        c.lineTo(x, sy(zFar, ee) - 4);
      }
      c.lineTo(W + 4, yCut + 0.6);
      c.lineTo(-4, yCut + 0.6);
      c.closePath();
      c.fill();
    }
    // ---- pass 1: the plots, far to near
    const bands: Band[] = [];
    const sheenK = (o.sheen ?? 1) * Math.min(1, E.wind * 1.6) * (1 - winter * 0.7);
    for (let kk = kCut - 1; kk >= k1; kk--) {
      const e = elev(kk);
      const nearS = ridgeS(kk);
      const farS = ridgeS(kk + 1);
      const Xl = Math.min(nearS.X[0], farS.X[0]);
      const Xr = Math.max(nearS.X[nearS.X.length - 1], farS.X[farS.X.length - 1]);
      const Xc = Xat(CX, zc(lev(kk)));
      const thick = sy(zr(kk, Xc), e) - sy(zr(kk + 1, Xc), e);
      // the band outline
      const nearP = along(kk, Xl, Xr, e, []);
      const farP = along(kk + 1, Xl, Xr, e, []);
      if (Math.max(...nearP.map((q) => q[1])) < -20) continue;
      const band = new Path2D();
      band.moveTo(nearP[0][0], nearP[0][1]);
      for (const q of nearP) band.lineTo(q[0], q[1]);
      for (let i = farP.length - 1; i >= 0; i--) band.lineTo(farP[i][0], farP[i][1]);
      band.closePath();
      const divs = dividers(kk, Xl, Xr);
      bands.push({k: kk, e, eNear: elev(kk - 1), divs, al: clamp((thick - 3) / 16), path: band});
      for (let j = 0; j < divs.length - 1; j++) {
        const a = divs[j];
        const b = divs[j + 1];
        if (b.Xn < Xl - 400 || a.Xn > Xr + 400) continue;
        const id = (kk * 7919 + a.id * 104729 + seed * 31) | 0;
        const pts: [number, number][] = [];
        along(kk, a.Xn, b.Xn, e, pts);
        for (let u = 1; u <= 3; u++) pts.push(divPt(kk, b, u / 4, e));
        const far: [number, number][] = along(kk + 1, a.Xf, b.Xf, e, []);
        for (let i = far.length - 1; i >= 0; i--) pts.push(far[i]);
        for (let u = 3; u >= 1; u--) pts.push(divPt(kk, a, u / 4, e));
        let xmin = 1e9;
        let xmax = -1e9;
        for (const q of pts) {
          xmin = Math.min(xmin, q[0]);
          xmax = Math.max(xmax, q[0]);
        }
        if (xmax < -10 || xmin > W + 10) continue;
        const P2 = new Path2D();
        P2.moveTo(pts[0][0], pts[0][1]);
        for (const q of pts) P2.lineTo(q[0], q[1]);
        P2.closePath();
        const Xm = (a.Xn + b.Xn) / 2;
        const zN = zr(kk, Xm);
        const zF = zr(kk + 1, (a.Xf + b.Xf) / 2);
        const mass = 0.65 * vn2((Xm - X0) / 2600, zN / 1500, seed + 60) + 0.35 * vn2((Xm - X0) / 900, zN / 600, seed + 61);
        const look = plotLook(id, s, seed, o.flood, mass);
        let col = shade(look.col, 0.045 * rsym(id, 9), 1 + 0.16 * rsym(id, 10));
        col = hue(col, 0.012 * rsym(id, 11));
        if (frost > 0) col = mix(col, FROST, frost * (0.45 + 0.35 * rnd(id, 2)) * (1 - look.water * 0.5));
        if (snowK > 0) {
          // snow lies unevenly: thinner over some plots, where stubble and earth show through
          const cover = clamp(0.58 + 0.36 * mass + 0.1 * rsym(id, 3));
          col = mix(mix(col, STUBBLE, 0.3 * snowK), SNOW, snowK * cover);
        }
        const lit = 0.52 + 0.08 * rsym(id, 8) + (look.kind === 1 || look.kind === 4 ? 0.12 : 0) + 0.22 * snowK;
        const yF = proj(Xm, zF, e)[1];
        const yN = proj(Xm, zN, e)[1];
        const g = c.createLinearGradient(0, yF, 0, Math.max(yF + 1, yN));
        g.addColorStop(0, css(toneG(col, zF, lit + 0.05)));
        g.addColorStop(1, css(toneG(col, zN, lit)));
        c.fillStyle = g;
        c.fill(P2);
        const wat = look.water * (1 - snowK * 0.75);
        const near = gs(zN);
        if (wat > 0.02) water(c, P2, wat, id, xmin, xmax, yF, yN, zF, zN, kk, a, b, e, near);
        const rowPx = 34 * near;
        const rowA = clamp((rowPx - (look.water > 0.5 ? 12 : 7)) / 16) * (o.rows ?? 1);
        if (rowA > 0.02 && (look.kind !== 3 || snowK > 0.05)) rows(c, P2, kk, a, b, e, wat, col, zN, rowA, id);
      }
      // the wind waves: a sheen running across the band, fronts slanted with depth
      if (sheenK > 0.02) {
        const zm = zr(kk, Xc) * 0.5 + zr(kk + 1, Xc) * 0.5;
        const g = c.createLinearGradient(-20, 0, W + 20, 0);
        const lit = F.tone(bySeason(s, RICE_LIT), Math.min(1, FOCAL / zc(zm)), 1);
        for (let i = 0; i <= 14; i++) {
          const u = i / 14;
          const gu = gustX(F, Xat(lerp(-20, W + 20, u), zm) + zm * 0.45);
          g.addColorStop(u, css(lit, clamp((gu - 0.42) * 2.4) * sheenK * 0.36));
        }
        c.fillStyle = g;
        c.fill(band);
      }
    }
    c.save();
    c.beginPath();
    c.rect(-2, yFar - 4, W + 4, yNear - yFar + 4);
    texFill(c, 0.14);
    c.restore();
    // ---- pass 2: ridges, far to near (a band's ridges along the view, then the one at its near edge)
    const kD = o.ditch !== undefined ? nearestRidge(o.ditch) : null;
    for (const b of bands) {
      if (b.al <= 0.02 && !rise) continue;
      c.globalAlpha = Math.max(b.al, 0.02);
      for (const d of b.divs) divider(c, b, d);
      if (kD === b.k) ditch(c, b.k, b.eNear);
      c.globalAlpha = 1;
      acrossRidge(c, b);
    }
    if (o.path) ridgePath(c, o.path);
    // ---- the low sun's gold over the far field and the mist lying in it
    const haze = (o.haze ?? 1) * L.glowA * (1 - L.night * 0.7);
    c.save();
    c.beginPath();
    c.rect(-2, yFar - 6, W + 4, yNear - yFar + 6);
    c.clip();
    if (haze > 0.02) {
      glow(c, sunSX, yh + 6, L.glowR * 0.9, mix(L.glow, L.horizon, 0.3), haze * 0.5, 'screen', 1.7, 0.2);
      glow(c, sunSX, yh + 2, L.glowR * 0.4, L.glow, haze * 0.35, 'screen', 2, 0.12);
    }
    const mist = clamp(o.mist ?? 0);
    if (mist > 0.01) mistBanks(c, mist);
    c.restore();
  });

  // ---------------------------------------------------------------------------------------------
  function bySeasonW(sv0: number): number {
    const i = Math.floor(sv0) % 4;
    return lerp(CROPS[i].water, CROPS[(i + 1) % 4].water, sv0 - Math.floor(sv0));
  }

  function nearestRidge(z: number): number {
    let best = 0;
    let bd = 1e9;
    for (let kk = Math.floor(z / plot) - 3; kk <= Math.ceil(z / plot) + 3; kk++) {
      const d = Math.abs(lev(kk) - z);
      if (d < bd) {
        bd = d;
        best = kk;
      }
    }
    return best;
  }

  /** The ridges along the view in band k: long lines (continuing over a few bands) and short ones. */
  function dividers(kk: number, Xl: number, Xr: number): Div[] {
    const cN = lev(kk);
    const cF = lev(kk + 1);
    const out: Div[] = [];
    const lineX = (i: number, cc: number) => X0 + (i + 0.32 * rsym(i, seed + 30)) * width +
      rsym(i, seed + 31) * 0.03 * (cc - 3000);
    const i0 = Math.floor((Xl - X0) / width) - 3;
    const i1 = Math.ceil((Xr - X0) / width) + 3;
    for (let i = i0; i <= i1; i++) {
      const run = 2 + Math.floor(rnd(i, seed + 32) * 3);
      const ph = Math.floor(rnd(i, seed + 33) * run);
      const xn = lineX(i, cN);
      const xf = lineX(i, cF);
      if (rnd(i * 7 + Math.floor((kk + ph) / run) * 131, seed + 34) < 0.74) out.push({id: i * 4, Xn: xn, Xf: xf});
      const xn2 = lineX(i + 1, cN);
      const xf2 = lineX(i + 1, cF);
      const h = i * 131 + kk * 17;
      const m = rnd(h, seed + 35);
      const extra = m < 0.4 ? 1 : m < 0.52 ? 2 : 0;
      for (let q = 1; q <= extra; q++) {
        const f = extra === 1 ? 0.3 + 0.4 * rnd(h, seed + 36) : (q - 0.5) / 2 + 0.1 * rsym(h + q, seed + 37);
        out.push({id: i * 4 + q, Xn: lerp(xn, xn2, f), Xf: lerp(xf, xf2, f + 0.05 * rsym(h + q, seed + 38))});
      }
    }
    out.sort((p, q) => p.Xn - q.Xn);
    // a plot narrower than a few metres is merged into its neighbour
    return out.filter((d, i) => i === 0 || d.Xn - out[i - 1].Xn > 90);
  }

  /** A point on divider d of band k at u (0 near ridge ... 1 far ridge), screen px. */
  function divPt(kk: number, d: Div, u: number, e: number, dx = 0, de = 0): [number, number] {
    const X = lerp(d.Xn, d.Xf, u);
    return proj(X + dx, lerp(zr(kk, X), zr(kk + 1, X), u), e + de);
  }

  function water(c: Ctx, P2: Path2D, wat: number, id: number, xmin: number, xmax: number, yF: number, yN: number,
    zF: number, zN: number, kk: number, a: Div, b: Div, e: number, near: number): void {
    c.save();
    c.globalAlpha = wat * (0.86 + 0.14 * rnd(id, 4));
    c.fillStyle = R;
    c.fill(P2);
    // a little mud in the water, more in some plots than others
    c.globalAlpha = wat * (0.06 + 0.14 * rnd(id, 5));
    c.fillStyle = css(toneG(MUD, (zF + zN) / 2, 0.5));
    c.fill(P2);
    c.globalAlpha = 1;
    c.clip(P2);
    const dg = c.createLinearGradient(0, yF, 0, Math.max(yF + 1, yN));
    dg.addColorStop(0, css(L.shade, 0));
    dg.addColorStop(1, css(shade(L.shade, -0.1), 0.22 * wat));
    c.fillStyle = dg;
    c.fill(P2);
    // wind ripples: a few thin light strokes across the water, of mixed length, never ruled
    const nr = Math.min(9, Math.floor((yN - yF) / 4));
    if (nr > 0) {
      c.beginPath();
      for (let i = 0; i < nr; i++) {
        const q = id * 53 + i;
        const y = lerp(yF, yN, (i + 0.2 + 0.6 * rnd(q, 21)) / nr);
        const x = lerp(xmin, xmax, rnd(q, 22)) + Math.sin(F.t * 0.4 + q) * 6;
        const len = (xmax - xmin) * (0.06 + 0.22 * rnd(q, 23)) * (0.5 + 0.5 * (y - yF) / Math.max(1, yN - yF));
        c.moveTo(x - len / 2, y);
        c.lineTo(x + len / 2, y);
      }
      c.strokeStyle = css(mix(skyAt(F, 30), L.sun, 0.25), 0.3 * wat);
      c.lineWidth = Math.max(0.6, near * 1.4);
      c.lineCap = 'round';
      c.stroke();
    }
    // the far bank mirrored under the far edge
    const hb = rh * 1.7 * gs(zF);
    if (hb > 0.4) {
      const far = along(kk + 1, a.Xf, b.Xf, e, []);
      c.beginPath();
      far.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
      for (let i = far.length - 1; i >= 0; i--) c.lineTo(far[i][0], far[i][1] + hb);
      c.closePath();
      c.fillStyle = css(shade(toneG(bankCol, zF, 0.35), -0.05), 0.5 * wat);
      c.fill();
    }
    // the sun's column of light and its glints
    const spread = 70 + (yN - yh) * 0.55;
    if (glintA > 0.02 && xmax > sunSX - spread && xmin < sunSX + spread) {
      c.globalCompositeOperation = 'screen';
      const g = c.createLinearGradient(sunSX - spread, 0, sunSX + spread, 0);
      const gc = mix(L.glow, L.sun, 0.3);
      g.addColorStop(0, css(gc, 0));
      g.addColorStop(0.5, css(gc, 0.38 * glintA * wat));
      g.addColorStop(1, css(gc, 0));
      c.fillStyle = g;
      c.fill(P2);
      const n = Math.min(12, 2 + Math.floor((yN - yF) / 5));
      for (let i = 0; i < n; i++) {
        const q = id * 61 + i;
        const y = lerp(yF, yN, rnd(q, 1));
        const sp = 70 + (y - yh) * 0.55;
        const x = sunSX + rsym(q, 2) * sp * (0.3 + 0.7 * rnd(q, 3)) + Math.sin(F.t * 1.3 + q) * 3;
        const aa = wat * glintA * (0.3 + 0.7 * Math.max(0, Math.sin(F.t * (1.6 + rnd(q, 4) * 2.4) + q))) *
          clamp(1 - Math.abs(x - sunSX) / (sp * 1.05));
        if (aa < 0.03) continue;
        c.fillStyle = css(mix(L.sun, L.glow, 0.3), aa);
        const w = (4 + 16 * rnd(q, 5)) * Math.max(0.35, near * 0.8);
        c.beginPath();
        c.ellipse(x, y, w, Math.max(0.5, w * 0.07), 0, 0, TAU);
        c.fill();
      }
    }
    c.restore();
  }

  /** Rows of rice near the camera: fine lines toward the vanishing point (dotted seedlings in water). */
  function rows(c: Ctx, P2: Path2D, kk: number, a: Div, b: Div, e: number, wat: number, col: RGB, zN: number,
    rowA: number, id: number): void {
    c.save();
    c.clip(P2);
    const rs = 34 * (0.92 + 0.16 * rnd(id, 6));
    const rowPxS = rs * gs(zN);
    const x0 = Math.min(a.Xn, a.Xf);
    const x1 = Math.max(b.Xn, b.Xf);
    const dark = new Path2D();
    const light = new Path2D();
    let ri = 0;
    for (let X = x0 + rs * rnd(id, 7); X < x1; X += rs, ri++) {
      const w = 0.6 * rsym(Math.floor(X), id);
      const za = zr(kk, X) - 40;
      const zb = zr(kk + 1, X) + 40;
      if (wat > 0.5) {
        // seedlings: far off a faint green line per row; near, tufts standing up out of the water
        if (rowPxS < 40) {
          const pa = proj(X + w, za, e);
          const pb = proj(X - w, zb, e);
          dark.moveTo(pa[0], pa[1]);
          dark.lineTo(pb[0], pb[1]);
          continue;
        }
        for (let zz = za + 30 * rnd(ri, id); zz < zb; zz += 26 + 22 * rnd(ri * 97 + Math.floor(zz), id + 1)) {
          const q0 = proj(X + w, zz, e);
          const hgt = 9 * gs(zz) * (0.7 + 0.6 * rnd(Math.floor(zz), ri));
          dark.moveTo(q0[0] - hgt * 0.35, q0[1] - hgt);
          dark.lineTo(q0[0], q0[1]);
          dark.lineTo(q0[0] + hgt * 0.3, q0[1] - hgt * 0.9);
        }
        continue;
      }
      const pa = proj(X + w, za, e);
      const pb = proj(X - w, zb, e);
      dark.moveTo(pa[0], pa[1]);
      dark.lineTo(pb[0], pb[1]);
      const qa = proj(X + rs * 0.3, zr(kk, X) - 40, e);
      const qb = proj(X + rs * 0.3, zr(kk + 1, X) + 40, e);
      light.moveTo(qa[0], qa[1]);
      light.lineTo(qb[0], qb[1]);
    }
    const px = rs * gs(zN);
    c.lineCap = 'round';
    const dl = px * (0.7 + 0.6 * rnd(id, 12));
    if (snowK > 0.05 && wat <= 0.5) {
      // under snow only the stubble shows, in some plots: short broken tufts along the rows
      if (rnd(id, 13) > 0.55) {
        c.restore();
        return;
      }
      c.setLineDash([dl * 0.3, dl * 0.8, dl * 0.2, dl * 1.4, dl * 0.45, dl * 0.7]);
      c.lineWidth = Math.max(0.6, px * 0.16);
      c.strokeStyle = css(toneG(STUBBLE, zN, 0.5), rowA * (0.08 + 0.16 * snowK) * (0.5 + 0.5 * rnd(id, 14)));
      c.stroke(dark);
      c.setLineDash([]);
      c.restore();
      return;
    }
    if (wat <= 0.5) c.setLineDash([dl * 3, dl * 0.6, dl * 1.7, dl * 0.9]);
    else if (px < 40) c.setLineDash([dl * 0.9, dl * 0.7, dl * 0.5, dl * 1.2, dl * 1.4, dl * 0.6]);
    c.lineWidth = Math.max(0.6, px * (wat > 0.5 ? (px < 40 ? 0.09 : 0.05) : 0.2));
    c.strokeStyle = css(toneG(wat > 0.5 ? SEEDLING : shade(col, -0.12, 1.1), zN, 0.7),
      rowA * (wat > 0.5 ? (px < 40 ? 0.2 : 0.42) : 0.13));
    c.stroke(dark);
    c.setLineDash([]);
    if (wat <= 0.5) {
      c.lineWidth = Math.max(0.5, px * 0.12);
      c.strokeStyle = css(toneG(shade(col, 0.08), zN, 0.9), rowA * 0.07);
      c.stroke(light);
    }
    c.restore();
  }

  /** A ridge along the view (the side seen from the camera and its top). */
  function divider(c: Ctx, b: Band, d: Div): void {
    const kk = b.k;
    const wd = rw * 0.72 * (0.85 + 0.3 * rnd(d.id + kk * 3, 11));
    const hd = rh * 0.8;
    const n = 4;
    const top: [number, number][] = [];
    const topR: [number, number][] = [];
    const base: [number, number][] = [];
    const s0 = divPt(kk, d, 0, b.e);
    if (s0[0] < -60 && divPt(kk, d, 1, b.e)[0] < -60) return;
    if (s0[0] > W + 60 && divPt(kk, d, 1, b.e)[0] > W + 60) return;
    const vpx = proj(cam.cx, 1e7)[0];
    const seeRight = s0[0] < vpx;
    const sx = seeRight ? 1 : -1;
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      top.push(divPt(kk, d, u, b.e, -sx * wd / 2, hd));
      topR.push(divPt(kk, d, u, b.e, sx * wd / 2, hd));
      base.push(divPt(kk, d, u, b.e, sx * wd / 2, 0));
    }
    const zm = zr(kk, d.Xn);
    const sunSide = clamp((L.sunX - 0.5) * 3, -1, 1);
    const faceLit = clamp(0.4 + 0.35 * sunSide * sx + 0.25 * L.front + 0.3 * snowK);
    c.beginPath();
    base.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
    for (let i = n; i >= 0; i--) c.lineTo(topR[i][0], topR[i][1]);
    c.closePath();
    c.fillStyle = css(toneG(mix(mix(bankCol, MUD, 0.2 * (1 - snowK * 0.9)), L.shade, 0.12 * snowK), zm, faceLit));
    c.fill();
    c.beginPath();
    top.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
    for (let i = n; i >= 0; i--) c.lineTo(topR[i][0], topR[i][1]);
    c.closePath();
    c.fillStyle = css(mix(toneG(bankCol, zm, 0.85), L.rim, back * 0.18));
    c.fill();
  }

  /** The ridge at band b's near edge: a riser on the slope, the bank, its lit top, its shadow. */
  function acrossRidge(c: Ctx, b: Band): void {
    const kk = b.k;
    const rS = ridgeS(kk);
    const eHi = b.e;
    const eLo = b.eNear;
    const riser = eHi - eLo;
    const zm = zc(lev(kk));
    const sc = gs(zm);
    const bot: [number, number][] = [];
    const tn: [number, number][] = [];
    const tf: [number, number][] = [];
    const shd: [number, number][][] = [[], [], []];
    // a low sun ahead throws long cool shadows; snow shows a soft blue lee under every ridge
    const shadowK = Math.max(back * clamp(1 - L.sunAlt / 600) * 0.75, snowK * 0.55);
    const sl0 = Math.min(0.45 * (lev(kk) - lev(kk - 1)),
      (rh + riser) * Math.max(clamp(1000 / Math.max(40, L.sunAlt), 1, 6), 3.2 * snowK));
    let anyOn = false;
    for (let i = 0; i < rS.X.length; i++) {
      const X = rS.X[i];
      const z = rS.z[i];
      const w2 = (rw / 2) * (0.72 + 0.56 * fbm(X / 420, seed + kk * 3, 2));
      const hh = rh * (0.65 + 0.7 * fbm(X / 300, seed + kk * 5 + 1, 2));
      const q = proj(X, z - w2, eLo);
      bot.push(q);
      tn.push(proj(X, z - w2, eHi + hh));
      tf.push(proj(X, z + w2, eHi + hh));
      if (shadowK > 0.02) for (let j = 0; j < 3; j++) shd[j].push(proj(X, z - w2 - sl0 * (j + 1) / 3 * (0.8 + 0.4 * fbm(X / 260, kk, 2)), eLo));
      if (q[1] > -20 && q[1] < H + 40) anyOn = true;
    }
    if (!anyOn) return;
    const fillBetween = (A0: [number, number][], B0: [number, number][], style: string | CanvasGradient) => {
      c.beginPath();
      A0.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
      for (let i = B0.length - 1; i >= 0; i--) c.lineTo(B0[i][0], B0[i][1]);
      c.closePath();
      c.fillStyle = style;
      c.fill();
    };
    // the cool shadow on the plot in front (a low sun ahead)
    if (shadowK > 0.02) {
      c.globalAlpha = b.al;
      const sc0 = mix(L.shade, L.zenith, 0.35);
      for (let j = 2; j >= 0; j--) fillBetween(bot, shd[j], css(sc0, shadowK * 0.11));
      c.globalAlpha = 1;
    }
    // the face (the riser on a slope): in shade when backlit
    const faceCol = toneG(mix(mix(bankCol, MUD, (0.18 + clamp(riser / 60) * 0.25) * (1 - snowK * 0.9)), L.shade,
      0.05 + 0.1 * snowK), zm, clamp(0.34 + 0.5 * L.front + 0.3 * snowK));
    c.globalAlpha = riser > 0.5 ? 1 : b.al;
    if (riser > 0.5) {
      // a terrace face: lit at its lip, deeper toward the water at its foot
      let yT = 1e9;
      let yB = -1e9;
      for (let i = 0; i < tn.length; i++) {
        if (tn[i][0] < -40 || tn[i][0] > W + 40) continue;
        yT = Math.min(yT, tn[i][1]);
        yB = Math.max(yB, bot[i][1]);
      }
      const fg = c.createLinearGradient(0, Math.min(yT, yB - 1), 0, Math.max(yB, yT + 1));
      fg.addColorStop(0, css(mix(faceCol, toneG(bankCol, zm, 0.8), 0.35)));
      fg.addColorStop(1, css(shade(faceCol, -0.07)));
      fillBetween(bot, tn, fg);
    } else fillBetween(bot, tn, css(faceCol));
    c.globalAlpha = b.al;
    // the top: lit, varying along its length, warmer toward the sun
    const g = c.createLinearGradient(-20, 0, W + 20, 0);
    const topCol = mix(toneG(bankCol, zm, 0.78), L.rim, back * 0.16);
    for (let i = 0; i <= 10; i++) {
      const u = i / 10;
      const x = lerp(-20, W + 20, u);
      const v = fbm(Xat(x, zm) / 380, seed + kk * 7, 2);
      const sun = clamp(1 - Math.abs(x - sunSX) / 700) * back;
      g.addColorStop(u, css(shade(mix(topCol, L.glow, sun * 0.3), (v - 0.5) * 0.08)));
    }
    fillBetween(tn, tf, g);
    // the rim: the far edge of the top catching a light from ahead, broken along its length
    if (back * L.rimA > 0.05 && sc > 0.08) {
      const rg = c.createLinearGradient(-20, 0, W + 20, 0);
      for (let i = 0; i <= 12; i++) {
        const u = i / 12;
        const x = lerp(-20, W + 20, u);
        const v = fbm(Xat(x, zm) / 240, seed + kk * 11, 2);
        rg.addColorStop(u, css(mix(L.rim, L.sun, 0.3), back * L.rimA * clamp(v * 1.6 - 0.35) * 0.6));
      }
      c.beginPath();
      tf.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
      c.strokeStyle = rg;
      c.lineWidth = Math.max(0.7, rh * 0.22 * sc);
      c.stroke();
    }
    // grass on the bank when near enough to read
    if (sc > 0.5) {
      const blades = new Path2D();
      for (let i = 0; i < tf.length - 1; i++) {
        const [xa, ya] = tf[i];
        const [xb, yb] = tf[i + 1];
        for (let x = xa; x < xb; x += 9 * (0.5 + rnd(Math.floor(x * 7), kk))) {
          if (x < -10 || x > W + 10) continue;
          const u = (x - xa) / Math.max(1e-3, xb - xa);
          const y = lerp(ya, yb, u) + lerp(0, tn[i][1] - ya, rnd(Math.floor(x * 3), 5) * 0.8);
          const hgt = sc * (4 + 10 * Math.pow(rnd(Math.floor(x * 3), 4), 2));
          const lean = wind(F, x, FOCAL / zm) * hgt * 0.5 + rsym(Math.floor(x), 6) * hgt * 0.2;
          blades.moveTo(x - sc * 1.2, y + 1);
          blades.quadraticCurveTo(x + lean * 0.3, y - hgt * 0.6, x + lean, y - hgt);
          blades.lineTo(x + sc * 1.2, y + 1);
        }
      }
      c.fillStyle = css(shade(topCol, -0.05));
      c.fill(blades);
    }
    c.globalAlpha = 1;
  }

  /** A ditch in front of ridge k: a strip of water catching the light, a dark near bank. */
  function ditch(c: Ctx, kk: number, e: number): void {
    const rS = ridgeS(kk);
    const dw = 30;
    const A0: [number, number][] = [];
    const B0: [number, number][] = [];
    const C0: [number, number][] = [];
    for (let i = 0; i < rS.X.length; i++) {
      const X = rS.X[i];
      const w2 = (rw / 2) * (0.72 + 0.56 * fbm(X / 420, seed + kk * 3, 2));
      const z = rS.z[i] - w2;
      const wv = dw * clamp(0.15 + 1.3 * fbm(X / 260, seed + 77, 3), 0.1, 1.4);
      A0.push(proj(X, z, e));
      B0.push(proj(X, z - wv, e));
      C0.push(proj(X, z - wv - 8, e));
    }
    const strip = (P: [number, number][], Q: [number, number][]) => {
      c.beginPath();
      P.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
      for (let i = Q.length - 1; i >= 0; i--) c.lineTo(Q[i][0], Q[i][1]);
      c.closePath();
    };
    const zm = zc(lev(kk));
    strip(B0, C0);
    c.fillStyle = css(toneG(mix(bankCol, MUD, 0.5), zm, 0.3));
    c.fill();
    strip(A0, B0);
    c.fillStyle = R;
    c.fill();
    c.fillStyle = css(toneG(mix(MUD, bankCol, 0.3), zm, 0.3), 0.45);
    c.fill();
    c.save();
    c.clip();
    c.globalCompositeOperation = 'screen';
    const g = c.createLinearGradient(-20, 0, W + 20, 0);
    for (let i = 0; i <= 16; i++) {
      const x = lerp(-20, W + 20, i / 16);
      const v = clamp(fbm(Xat(x, zm) / 300, seed + 78, 2) * 1.8 - 0.55);
      const sun = Math.pow(clamp(1 - Math.abs(x - sunSX) / 650), 1.5);
      g.addColorStop(i / 16, css(mix(L.glow, L.sun, 0.3 * sun), glintA * v * (0.08 + 0.5 * sun)));
    }
    c.fillStyle = g;
    c.fillRect(-2, Math.min(...A0.map((q) => q[1])) - 4, W + 4, 80);
    c.restore();
  }

  /** A broad ridge path running from the camera into the field (on the flat part). */
  function ridgePath(c: Ctx, pa: {X: number; w?: number; bend?: number; z1?: number}): void {
    const w = pa.w ?? 70;
    const z1 = Math.min(pa.z1 ?? zFar * 0.6, zFar);
    const n = 40;
    const Lp: [number, number][] = [];
    const Rp: [number, number][] = [];
    const Lt: [number, number][] = [];
    const Rt: [number, number][] = [];
    const Mt: [number, number][] = [];
    const Nt: [number, number][] = [];
    const ph = rh * 1.2;
    for (let i = 0; i <= n; i++) {
      const z = 1 / lerp(1 / zNear, 1 / z1, i / n);
      const X = pa.X + (pa.bend ?? 160) * (2 * fbm(z / 1500, seed + 40, 2) - 1);
      const ww = w * (0.9 + 0.2 * fbm(z / 400, seed + 41, 2));
      Lp.push(proj(X - ww / 2 - 6, z, 0));
      Rp.push(proj(X + ww / 2 + 6, z, 0));
      Lt.push(proj(X - ww / 2, z, ph));
      Rt.push(proj(X + ww / 2, z, ph));
      Mt.push(proj(X - ww * 0.22, z, ph));
      Nt.push(proj(X + ww * 0.18, z, ph));
    }
    const strip = (P: [number, number][], Q: [number, number][]) => {
      c.beginPath();
      P.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
      for (let i = Q.length - 1; i >= 0; i--) c.lineTo(Q[i][0], Q[i][1]);
      c.closePath();
    };
    const yA = Lt[n][1];
    const yB = Lt[0][1];
    const vg = (col: RGB, lit: number) => {
      const g = c.createLinearGradient(0, yA, 0, Math.max(yA + 1, yB));
      g.addColorStop(0, css(toneG(col, z1, lit)));
      g.addColorStop(1, css(toneG(col, zNear, lit)));
      return g;
    };
    const vpx = proj(cam.cx, 1e7)[0];
    // the sides seen from the camera
    strip(Lp, Lt);
    c.fillStyle = vg(mix(bankCol, MUD, 0.25), Lt[0][0] < vpx ? 0.55 : 0.3);
    c.fill();
    strip(Rp, Rt);
    c.fillStyle = vg(mix(bankCol, MUD, 0.25), Rt[0][0] > vpx ? 0.55 : 0.3);
    c.fill();
    // grass top and the worn earth track
    strip(Lt, Rt);
    c.fillStyle = vg(mix(bankCol, L.rim, back * 0.12), 0.85);
    c.fill();
    texFill(c, 0.25);
    strip(Mt, Nt);
    c.fillStyle = vg(mix(hex('#BFA67E'), FROST, frost * 0.6), 0.8);
    c.globalAlpha = 0.75;
    c.fill();
    c.globalAlpha = 1;
  }

  /** Soft banks of mist lying on the far plots, drifting with the wind. */
  function mistBanks(c: Ctx, mist: number): void {
    const n = Math.round(14 + 14 * mist);
    const zA = Math.max(zNear * 1.5, zFar * 0.22);
    const base = mix(mix(L.fog, [1, 1, 1], 0.25), L.horizon, 0.3);
    const camX = Xat(CX, zFar);
    const period = (W / gs(zFar)) * 1.4 + 9000;
    for (let i = 0; i < n; i++) {
      const z = lerp(zFar * 0.97, zA, Math.pow(rnd(i, seed + 50), 1.3));
      const ww = (1000 + 2200 * rnd(i, seed + 52)) * (0.6 + 0.4 * z / zFar);
      const hh = (40 + 90 * rnd(i, seed + 53));
      const X00 = rnd(i, seed + 51) * period + F.t * E.wind * E.windDir * (14 + 10 * rnd(i, seed + 54));
      const X = camX + ((((X00 - camX) % period) + period * 1.5) % period) - period / 2;
      const [x, y] = proj(X, z, elev(Math.floor(z / plot)) + hh * 0.25);
      const sc = gs(z);
      const rx = (ww * sc) / 2;
      const ry = Math.max(3, hh * sc);
      if (x + rx < -20 || x - rx > W + 20) continue;
      const sun = clamp(1 - Math.abs(x - sunSX) / 900);
      const col = mix(base, L.glow, sun * 0.35 * L.glowA);
      const a = mist * (0.42 + 0.4 * rnd(i, seed + 55));
      const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, css(col, a));
      g.addColorStop(0.5, css(col, a * 0.55));
      g.addColorStop(1, css(col, 0));
      c.save();
      c.translate(x, y);
      c.scale(rx, ry);
      c.fillStyle = g;
      c.beginPath();
      c.arc(0, 0, 1, 0, TAU);
      c.fill();
      c.restore();
    }
  }
}
