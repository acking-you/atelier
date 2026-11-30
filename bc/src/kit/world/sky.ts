/**
 * world/sky: the sky behind everything.
 *
 *   world(F, {hor: 520});
 *   sky(F);                          // gradient, sun halo and disc, stars at night (parallax 0.04)
 *   sky(F, {p: 0.08, sun: false});   // a sky that pans a little more, no disc (the sun is off frame)
 *   moon(F, 1500, 260, {r: 34, phase: 0.8});   // layer units of the sky's parallax
 *
 * The gradient is anchored to the horizon at the sky's parallax: zenith at hor - 1100, `upper` half
 * way, `horizon` at hor, and below the horizon the colour sinks into the haze, so a camera tilted
 * up (a crane from the sky to the fields) always sees a continuous sky. It covers the whole view
 * (F.view). Colours come from F.light (zenith, upper, horizon, glow, sun; stars and night). The sun
 * sits at x = sunX * W, y = hor - sunAlt in layer units; sunPos(F) gives its screen point for
 * lightfx and reflections.
 */
import type {Frame} from '../frame';
import {RGB, TAU, W, css, glow, mix, rnd, shade} from '../core';
import {Ctx, env} from './common';

export interface SkyOpts {
  p?: number; // parallax of the sky (0 ... 0.12)
  sun?: boolean; // draw the disc and halo (default when F.light.sunA > 0)
  stars?: number; // override F.light.stars
  band?: number; // height of the warm band above the horizon, layer units (default 260)
  haze?: RGB; // colour below the horizon (default F.light.fog)
}

/** The sun's layer position at the sky's parallax. */
export function sunXY(F: Frame): [number, number] {
  const L = F.light;
  return [L.sunX * W, env(F).hor - L.sunAlt];
}

function stops(F: Frame, band = 260, haze?: RGB): [number, RGB][] {
  const L = F.light;
  const hor = env(F).hor;
  const hz = haze ?? L.fog;
  return [
    [hor - 1100, L.zenith],
    [hor - 760, mix(L.zenith, L.upper, 0.55)],
    [hor - 480, L.upper],
    [hor - band, mix(L.upper, L.horizon, 0.6)],
    [hor - band * 0.35, mix(L.horizon, L.glow, 0.18 * L.glowA)],
    [hor, L.horizon],
    [hor + 60, mix(L.horizon, hz, 0.6)],
    [hor + 200, hz],
  ];
}

/** The sky's colour `d` layer units above the horizon (water mirrors it). */
export function skyAt(F: Frame, d: number): RGB {
  const S = stops(F);
  const y = env(F).hor - d;
  if (y <= S[0][0]) return S[0][1];
  for (let i = 1; i < S.length; i++) {
    if (y < S[i][0]) return mix(S[i - 1][1], S[i][1], (y - S[i - 1][0]) / (S[i][0] - S[i - 1][0]));
  }
  return S[S.length - 1][1];
}

/** The sun's screen point (for flares, rays, reflections), seen from the sky at parallax p. */
export function sunPos(F: Frame, p = 0.04): [number, number] {
  const [x, y] = sunXY(F);
  return F.lcam(p).toScreen(x, y);
}

export function sky(F: Frame, o: SkyOpts = {}): void {
  const p = o.p ?? 0.04;
  F.layer(p, () => {
    const c = F.ctx;
    const L = F.light;
    const hor = env(F).hor;
    const [l, t, r, b] = F.view(p, 80);
    const top = Math.min(t, hor - 1100);
    const bot = Math.max(b, hor + 200);
    const haze = o.haze ?? L.fog;
    const g = c.createLinearGradient(0, top, 0, bot);
    const at = (y: number) => (y - top) / (bot - top);
    // above hor - 1100 the zenith holds, a little deeper
    if (top < hor - 1100) g.addColorStop(0, css(shade(L.zenith, -0.04)));
    const ys = stops(F, o.band ?? 260, haze);
    for (const [y, col] of ys) g.addColorStop(Math.min(1, Math.max(0, at(y))), css(col));
    c.fillStyle = g;
    c.fillRect(l, top, r - l, bot - top);
    if (b > bot) {
      c.fillStyle = css(haze);
      c.fillRect(l, bot - 1, r - l, b - bot + 2);
    }
    const st = o.stars ?? L.stars;
    if (st > 0.01) stars(F, c, l, t, r, Math.min(b, hor), st);
    if (o.sun ?? L.sunA > 0.01) sun(F, c);
    else if (L.glowA > 0.01) {
      // the sun below the horizon still warms the sky above where it sank
      const [sx] = sunXY(F);
      glow(c, sx, hor + 40, L.glowR * 0.8, L.glow, L.glowA * 0.55, 'screen', 2.2, 0.42);
    }
  });
}

function sun(F: Frame, c: Ctx): void {
  const L = F.light;
  const [x, y] = sunXY(F);
  const hor = env(F).hor;
  // a wide flat halo along the horizon, then the round halo, then the disc
  glow(c, x, Math.min(y, hor), L.glowR * 1.2, L.glow, L.glowA * 0.45, 'screen', 1.6, 0.35);
  glow(c, x, y, L.glowR * 0.55, L.glow, L.glowA * 0.7, 'screen', 2.4);
  glow(c, x, y, L.sunR * 3.2, L.sun, 0.55 * L.sunA, 'screen', 2);
  if (L.sunA > 0.01) {
    c.save();
    // the disc is cut by the horizon haze: below hor it is not drawn
    c.beginPath();
    c.rect(x - L.sunR * 2, y - L.sunR * 2, L.sunR * 4, hor - (y - L.sunR * 2) + 6);
    c.clip();
    const g = c.createRadialGradient(x, y, 0, x, y, L.sunR);
    g.addColorStop(0, css(L.sun, L.sunA));
    g.addColorStop(0.82, css(L.sun, L.sunA));
    g.addColorStop(1, css(mix(L.sun, L.glow, 0.5), 0));
    c.fillStyle = g;
    c.beginPath();
    c.arc(x, y, L.sunR, 0, TAU);
    c.fill();
    c.restore();
  }
}

function stars(F: Frame, c: Ctx, l: number, t: number, r: number, b: number, a: number): void {
  const hor = env(F).hor;
  const cell = 46;
  const L = F.light;
  c.save();
  for (let gy = Math.floor(t / cell); gy * cell < b; gy++) {
    for (let gx = Math.floor(l / cell); gx * cell < r; gx++) {
      const id = gx * 7919 + gy * 104729;
      if (rnd(id, 1) > 0.42) continue;
      const x = (gx + rnd(id, 2)) * cell;
      const y = (gy + rnd(id, 3)) * cell;
      const hfade = Math.min(1, Math.max(0, (hor - 60 - y) / 380));
      const m = rnd(id, 4);
      const tw = 0.75 + 0.25 * Math.sin(F.t * (1.3 + rnd(id, 5) * 2.2) + rnd(id, 6) * TAU);
      const al = a * hfade * tw * (0.25 + 0.75 * m * m);
      if (al < 0.02) continue;
      const s = 0.7 + 1.6 * m * m * m;
      c.fillStyle = css(mix(L.sun, [1, 0.92, 0.8], rnd(id, 7) * 0.5), Math.min(1, al * 1.4));
      c.beginPath();
      c.arc(x, y, s, 0, TAU);
      c.fill();
      if (m > 0.93) glow(c, x, y, 9 * s, L.sun, al * 0.35, 'screen');
    }
  }
  c.restore();
}

export interface MoonOpts {
  r?: number;
  phase?: number; // 1 full, 0.5 half (lit side right), 0 new
  col?: RGB;
  halo?: number;
}

/** A moon at (x, y) in the current layer's units (call inside the sky's layer or any layer). */
export function moon(F: Frame, x: number, y: number, o: MoonOpts = {}): void {
  const c = F.ctx;
  const R = o.r ?? 30;
  const col = o.col ?? mix(F.light.sun, [1, 0.97, 0.88], 0.5);
  glow(c, x, y, R * 9, col, 0.16 * (o.halo ?? 1), 'screen', 2.2);
  glow(c, x, y, R * 2.6, col, 0.28 * (o.halo ?? 1), 'screen', 2);
  c.save();
  c.beginPath();
  c.arc(x, y, R, 0, TAU);
  c.clip();
  c.fillStyle = css(col);
  c.fill();
  // soft maria
  for (let i = 0; i < 5; i++) {
    c.fillStyle = css(shade(col, -0.07), 0.35);
    c.beginPath();
    c.ellipse(x + (rnd(i, 31) - 0.5) * R, y + (rnd(i, 32) - 0.5) * R, R * (0.18 + 0.2 * rnd(i, 33)),
      R * (0.14 + 0.16 * rnd(i, 34)), rnd(i, 35) * 3, 0, TAU);
    c.fill();
  }
  const ph = o.phase ?? 1;
  if (ph < 0.99) {
    // the dark part: a disc offset to the left, coloured like the sky near the moon
    c.fillStyle = css(mix(F.light.upper, F.light.zenith, 0.5), 0.94);
    c.beginPath();
    c.arc(x - R * 2 * ph, y - R * 0.1, R * 1.05, 0, TAU);
    c.fill();
  }
  c.restore();
}
