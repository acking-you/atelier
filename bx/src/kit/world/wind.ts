/**
 * world/wind: the one wind field everything sways with (grass, rice, trees, papers, rain slant).
 *
 *   world(F, {wind: 0.6, gust: 0.7, windDir: 1});
 *   const w = wind(F, x);         // about -1.5 .. 1.5: lean at layer x of the current layer
 *   const w2 = wind(F, x, 0.4);   // the same field seen at parallax 0.4 (gusts reach far layers later)
 *
 * Gusts travel across the ground plane in the wind's direction at env.windSpeed: the field is a
 * function of (ground position - speed * t), so a wave of wind visibly crosses a paddy and reaches
 * the trees after the grass in front of them. Closed-form in F.t; re-exported by weather.ts.
 */
import type {Frame} from '../frame';
import {CX, fbm} from '../core';
import {env} from './common';

/** The lean of the wind at layer x of parallax p (default the current layer). */
export function wind(F: Frame, x: number, p = F.p): number {
  const E = env(F);
  if (E.wind <= 0) return 0;
  const X = CX + (x - CX) / Math.max(p, 0.05); // ground position
  const u = (X - E.windDir * E.windSpeed * F.t) / 900;
  const gust = fbm(u, 71, 3) * 2 - 0.5; // -0.5 .. 1.5, mostly a little over 0.5
  const flutter = Math.sin(F.t * 2.3 + X * 0.011) * 0.12 + Math.sin(F.t * 3.7 + X * 0.023) * 0.06;
  const base = 0.55 + E.gust * (gust - 0.5) * 1.4;
  return E.windDir * E.wind * (base + flutter);
}

/** The gust strength alone (0..1 about) at layer x: for ripples, rustle brightness. */
export function gustAt(F: Frame, x: number, p = F.p): number {
  const E = env(F);
  const X = CX + (x - CX) / Math.max(p, 0.05);
  return gustX(F, X);
}

/** The gust strength at ground position X (road units), whatever the depth. */
export function gustX(F: Frame, X: number): number {
  const E = env(F);
  return fbm((X - E.windDir * E.windSpeed * F.t) / 900, 71, 3);
}
