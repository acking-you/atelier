/**
 * sets/bicycle_back: the city bicycle of sets/vehicles seen from straight behind (a rider going away
 * from the lens), and the side anchors of the same bicycle, so that the people kit's ride() poses the
 * rider in body space and the figure is drawn at yaw PI on top of this view.
 *
 *   const g = bikeSide(x, yG, m, crank);             // side anchors (nothing drawn), for ride()
 *   const b = bicycleBack(F, x, yG, {m, crank});     // the far parts: front wheel, saddle, bar, cranks
 *   person(F, spec, {x, y: ride(B, g).y, yaw: Math.PI, ...});
 *   b.near();                                        // the near parts: rear wheel, mudguard, rack
 *
 * m is world units per metre of the bicycle (as in sets/vehicles). From behind it is a few upright
 * shapes: the rear wheel a thin ellipse (the tyre's width by its height), the mudguard and the rack
 * over it with a red reflector, the handlebar's ends standing out either side with the grips seen end
 * on, and the pedals going up and down beside the wheel. The front wheel shows as a sliver above the
 * rear one (further off, so nearer the horizon from a lens above the hubs): rise, in metres. grips
 * puts the bar's ends where the rider's hands are (the people kit's skeleton), so they hold it.
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, css, lerp} from '../core';
import {C, Ctx, rrect} from './paint';
import {cel} from './vehicles';

const CL = 0.17; // crank length (m), as in sets/vehicles
const HUB = 0.34;
const BB = 0.3;

export interface BikeSide {seat: Pt; bar: Pt; pedalL: Pt; pedalR: Pt; bb: Pt}

/** The side-view anchors of sets/vehicles bicycle (dir 1) at x, for ride(); nothing is drawn. */
export function bikeSide(x: number, yG: number, m: number, crank: number): BikeSide {
  const P = (lx: number, ly: number): Pt => [x + lx * m, yG - ly * m];
  const bb = P(-0.02, BB);
  const ped = (a: number): Pt => [bb[0] + Math.cos(a) * CL * m, bb[1] + Math.sin(a) * CL * m];
  return {seat: P(-0.28, 0.94), bar: P(0.3, 1.06), bb, pedalL: ped(crank + Math.PI), pedalR: ped(crank)};
}

/** bar: the handlebar's half width in metres (wider than real, so its ends clear a cartoon rider's
 *  broad shoulders and read beside them); grips: the hands' points [left, right], instead. */
export interface BackOpts {m?: number; crank?: number; frame?: RGB; rise?: number; bar?: number; grips?: [Pt, Pt]}
export interface BackBike {barL: Pt; barR: Pt; pedalL: Pt; pedalR: Pt; near: () => void}

function line(c: Ctx, a: Pt, b: Pt, col: RGB, lw: number): void {
  c.beginPath();
  c.moveTo(a[0], a[1]);
  c.lineTo(b[0], b[1]);
  c.strokeStyle = css(col);
  c.lineWidth = lw;
  c.lineCap = 'round';
  c.stroke();
}

/** A wheel seen from behind: the tyre a thin upright ellipse, the sun's rim along its top. */
function tyreBack(F: Frame, c: Ctx, p: Pt, r: number, w: number, lw: number): void {
  const t = cel(F, C('#2D2B30'));
  c.beginPath();
  c.ellipse(p[0], p[1], w, r, 0, 0, TAU);
  c.fillStyle = css(t.fill);
  c.fill();
  c.strokeStyle = css(t.ink);
  c.lineWidth = lw * 0.5;
  c.stroke();
  const L = F.light;
  if (L.rimA > 0.05) {
    c.beginPath();
    c.ellipse(p[0], p[1], w * 0.8, r * 0.98, 0, Math.PI * 1.25, Math.PI * 1.75);
    c.strokeStyle = css(L.rim, 0.55 * L.rimA);
    c.lineWidth = lw * 0.45;
    c.stroke();
  }
}

/** The bicycle from behind, the far parts drawn now; call near() after the rider. */
export function bicycleBack(F: Frame, x: number, yG: number, o: BackOpts = {}): BackBike {
  const c = F.ctx;
  const m = o.m ?? 100;
  const a = o.crank ?? 0;
  const lw = Math.max(0.035 * m, 1.1 / F.px());
  const fr = cel(F, o.frame ?? C('#2F5E8E'));
  const dark = cel(F, C('#2B2A2E'));
  const steel = cel(F, C('#A9ADB4'));
  const P = (lx: number, ly: number): Pt => [x + lx * m, yG - ly * m];
  const rise = o.rise ?? 0.05;
  // the front wheel, its fork, the head tube and the stem (mostly hidden by the rider)
  tyreBack(F, c, P(0, HUB + rise), HUB * 0.97 * m, 0.024 * m, lw);
  for (const s of [-1, 1]) line(c, P(s * 0.035, HUB + rise), P(s * 0.03, 0.74 + rise * 0.5), fr.fill, lw * 0.8);
  line(c, P(0, 0.72), P(0, 1.02), fr.fill, lw * 1.3);
  // the handlebar: a shallow arc, its ends a little low, the grips end on
  const bw = o.bar ?? 0.27;
  const barL = o.grips ? o.grips[0] : P(-bw, 1.03);
  const barR = o.grips ? o.grips[1] : P(bw, 1.03);
  c.beginPath();
  c.moveTo(barL[0], barL[1]);
  c.quadraticCurveTo(x, Math.min(barL[1], barR[1]) - 0.07 * m, barR[0], barR[1]);
  c.strokeStyle = css(steel.ink);
  c.lineWidth = lw * 1.25;
  c.stroke();
  c.strokeStyle = css(steel.fill);
  c.lineWidth = lw * 0.7;
  c.stroke();
  for (const g of [barL, barR]) {
    c.beginPath();
    c.ellipse(g[0], g[1] + 0.005 * m, 0.024 * m, 0.028 * m, 0, 0, TAU);
    c.fillStyle = css(dark.fill);
    c.fill();
  }
  // a bell by the left grip
  c.beginPath();
  c.arc(lerp(x, barL[0], 0.62), lerp(yG - 1.1 * m, barL[1], 0.62) - 0.03 * m, 0.022 * m, Math.PI, TAU);
  c.fillStyle = css(steel.fill);
  c.fill();
  // seat tube and saddle
  line(c, P(0, BB), P(0, 0.9), fr.fill, lw * 1.3);
  rrect(c, x - 0.085 * m, yG - 0.975 * m, 0.17 * m, 0.06 * m, 0.03 * m);
  c.fillStyle = css(dark.fill);
  c.fill();
  // the cranks and pedals: seen from behind the pedals only rise and fall
  const bbY = yG - BB * m;
  const ped = (ang: number, s: number): Pt => [x + s * 0.125 * m, bbY + Math.sin(ang) * CL * m];
  const pedalL = ped(a + Math.PI, -1);
  const pedalR = ped(a, 1);
  for (const [p, s] of [[pedalL, -1], [pedalR, 1]] as const) {
    line(c, [x + s * 0.06 * m, bbY], [p[0] - s * 0.02 * m, p[1]], steel.dark, lw * 0.9);
    rrect(c, p[0] - 0.045 * m, p[1] - 0.014 * m, 0.09 * m, 0.028 * m, 0.008 * m);
    c.fillStyle = css(dark.fill);
    c.fill();
  }
  const near = (): void => {
    tyreBack(F, c, P(0, HUB), HUB * m, 0.027 * m, lw);
    // the rack's stays to the axle ends, the mudguard, the rack, the reflector
    line(c, P(-0.07, HUB), P(0.07, HUB), steel.dark, lw * 0.7);
    for (const s of [-1, 1]) line(c, P(s * 0.065, HUB), P(s * 0.085, 0.655), steel.fill, lw * 0.7);
    rrect(c, x - 0.04 * m, yG - 0.71 * m, 0.08 * m, 0.47 * m, 0.035 * m);
    c.fillStyle = css(fr.fill);
    c.fill();
    c.strokeStyle = css(fr.ink);
    c.lineWidth = lw * 0.45;
    c.stroke();
    rrect(c, x - 0.095 * m, yG - 0.68 * m, 0.19 * m, 0.03 * m, 0.01 * m);
    c.fillStyle = css(steel.fill);
    c.fill();
    c.strokeStyle = css(steel.ink);
    c.stroke();
    rrect(c, x - 0.026 * m, yG - 0.6 * m, 0.052 * m, 0.07 * m, 0.012 * m);
    c.fillStyle = css(cel(F, C('#C8352B')).fill);
    c.fill();
  };
  return {barL, barR, pedalL, pedalR, near};
}
