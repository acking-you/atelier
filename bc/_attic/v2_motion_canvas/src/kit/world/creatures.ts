/**
 * world/creatures: small living things, closed-form in F.t, drawn in the current layer's units.
 *
 *   dragonflies(F, {region: [200, 500, 1700, 820], n: 5});          // hover, dart, hover
 *   dragonflies(F, {region: [...], n: 9, lift: {t0: 308, x: 1180, y: 700}});   // rising from a spot
 *   birds(F, {from: [-200, 300], to: [2200, 120], t0: 2, dur: 14, n: 7});    // a flock crossing
 *   fireflies(F, {region: [0, 600, 1920, 900], n: 40});
 *   butterflies(F, {region: [300, 640, 1500, 860], n: 3});
 *
 * region is [x0, y0, x1, y1] in layer units. A dragonfly holds still in the air with a small
 * tremble, then darts to a new point in a fraction of a second (its points come from rnd per leg);
 * with lift they start together at a point and climb away from it. Birds fly in a loose flock
 * along from -> to (looping every dur with loop), flapping on their own rhythms between glides;
 * far birds are simple strokes in the sky's shade. Fireflies drift and blink with a glow;
 * butterflies wander on a fluttering path. Sizes scale with `size` (layer units).
 */
import type {Frame} from '../frame';
import {RGB, TAU, clamp, css, fract, glow, hex, lerp, mix, rnd, rsym, smooth, vn} from '../core';

export type Region = readonly [number, number, number, number];

export interface DragonflyOpts {
  region: Region;
  n?: number;
  size?: number; // body length, layer units
  col?: RGB;
  seed?: number;
  lift?: {t0: number; x: number; y: number}; // they rise from here after t0 (before it: hidden)
}

export function dragonflies(F: Frame, o: DragonflyOpts): void {
  const c = F.ctx;
  const [x0, y0, x1, y1] = o.region;
  const n = o.n ?? 4;
  const size = o.size ?? 26;
  const seed = o.seed ?? 0;
  const body = F.tone(o.col ?? hex('#C8452E'), F.p, 0.8);
  const wing = mix(F.light.key, [1, 1, 1], 0.6);
  for (let i = 0; i < n; i++) {
    const q = i * 71 + seed * 13;
    const leg = 1.1 + 1.3 * rnd(q, 1);
    let t = F.t + rnd(q, 2) * leg;
    let liftU = 1;
    if (o.lift) {
      const age = F.t - o.lift.t0 - rnd(q, 3) * 0.6;
      if (age < 0) continue;
      liftU = smooth(clamp(age / 2.5));
      t = age;
    }
    const k = Math.floor(t / leg);
    const u = t / leg - k;
    const pt = (kk: number): [number, number] => {
      let px = lerp(x0, x1, rnd(q * 977 + kk, 4));
      let py = lerp(y0, y1, rnd(q * 977 + kk, 5));
      if (o.lift) {
        const up = clamp(kk * leg / 6);
        px = lerp(o.lift.x + rsym(q, 6) * 40, px, liftU);
        py = lerp(o.lift.y - 20 * kk, lerp(py, y0 - (y1 - y0) * 1.2, up), liftU);
      }
      return [px, py];
    };
    const a = pt(k);
    const b = pt(k + 1);
    const dart = 0.2;
    const m = u < 1 - dart ? 0 : smooth((u - (1 - dart)) / dart);
    const tremble = (1 - m) * 3;
    const x = lerp(a[0], b[0], m) + Math.sin(F.t * 7 + q) * tremble;
    const y = lerp(a[1], b[1], m) + Math.cos(F.t * 9 + q) * tremble * 0.6;
    const dir = b[0] >= a[0] ? 1 : -1;
    const s = size * (0.85 + 0.3 * rnd(q, 7));
    c.save();
    c.translate(x, y);
    c.scale(dir, 1);
    c.rotate(-0.08 + (b[1] - a[1]) / Math.max(1, Math.abs(b[0] - a[0])) * 0.15 * m);
    // wings: two pairs, a blur of beats (they flicker in size, never in place)
    const fl = 0.7 + 0.3 * Math.abs(Math.sin(F.t * 47 + q));
    c.fillStyle = css(wing, 0.38);
    for (const [wx, wa] of [[0.05, -0.5], [-0.12, -0.75]] as const) {
      c.beginPath();
      c.ellipse(wx * s, -s * 0.16 * fl, s * 0.42 * fl, s * 0.1, wa, 0, TAU);
      c.ellipse(wx * s, s * 0.04, s * 0.38, s * 0.08 * fl, -wa * 0.4, 0, TAU);
      c.fill();
    }
    // the body: head, thorax, a long thin abdomen
    c.fillStyle = css(body);
    c.beginPath();
    c.ellipse(s * 0.33, 0, s * 0.08, s * 0.07, 0, 0, TAU);
    c.ellipse(s * 0.18, 0, s * 0.12, s * 0.07, 0, 0, TAU);
    c.fill();
    c.strokeStyle = css(body);
    c.lineCap = 'round';
    c.lineWidth = s * 0.06;
    c.beginPath();
    c.moveTo(s * 0.1, 0);
    c.quadraticCurveTo(-s * 0.25, s * 0.02, -s * 0.62, s * 0.06);
    c.stroke();
    c.restore();
  }
}

export interface BirdOpts {
  from: readonly [number, number];
  to: readonly [number, number];
  t0?: number;
  dur?: number;
  loop?: boolean;
  n?: number;
  spread?: number; // flock size, layer units
  size?: number; // wingspan, layer units
  col?: RGB;
  seed?: number;
}

/** A loose flock along from -> to between t0 and t0 + dur, flapping and gliding. */
export function birds(F: Frame, o: BirdOpts): void {
  const c = F.ctx;
  const dur = o.dur ?? 12;
  const t0 = o.t0 ?? 0;
  let u = (F.t - t0) / dur;
  if (o.loop) u = fract(u);
  if (u < -0.2 || u > 1.2) return;
  const n = o.n ?? 6;
  const spread = o.spread ?? 160;
  const size = o.size ?? 22;
  const seed = o.seed ?? 0;
  const L = F.light;
  const col = o.col ?? mix(L.line, L.upper, 0.35);
  const dir = o.to[0] >= o.from[0] ? 1 : -1;
  c.save();
  c.strokeStyle = css(col, 0.9);
  c.lineCap = 'round';
  c.lineJoin = 'round';
  for (let i = 0; i < n; i++) {
    const q = i * 53 + seed * 7;
    // each bird's place in the flock wanders slowly; leaders a little ahead
    const lag = rnd(q, 1) * 0.08;
    const uu = u - lag;
    const bx = lerp(o.from[0], o.to[0], uu) + (vn(F.t * 0.3 + q, seed + 1) - 0.5) * spread;
    const by = lerp(o.from[1], o.to[1], uu) + (vn(F.t * 0.25 + q * 1.7, seed + 2) - 0.5) * spread * 0.55 +
      Math.sin(uu * 6 + q) * spread * 0.08;
    const s = size * (0.75 + 0.5 * rnd(q, 3));
    // flap: bursts of beats, then a glide with the wings held level
    const cyc = F.t * (0.45 + 0.2 * rnd(q, 4)) + rnd(q, 5);
    const gliding = fract(cyc) > 0.62;
    const beat = gliding ? 0.15 : Math.sin(F.t * (9 + 3 * rnd(q, 6)) + q);
    const wy = -beat * s * 0.32;
    c.lineWidth = Math.max(1 / F.px(), s * 0.09);
    c.beginPath();
    c.moveTo(bx - s * 0.5, by + wy);
    c.quadraticCurveTo(bx - s * 0.2, by - s * 0.12 + wy * 0.3, bx, by);
    c.quadraticCurveTo(bx + s * 0.2, by - s * 0.12 + wy * 0.3, bx + s * 0.5, by + wy);
    c.stroke();
    c.fillStyle = css(col, 0.9);
    c.beginPath();
    c.ellipse(bx + dir * s * 0.04, by + s * 0.02, s * 0.1, s * 0.045, 0, 0, TAU);
    c.fill();
  }
  c.restore();
}

/** Fireflies: soft green-gold lights drifting low, each blinking on its own slow rhythm. */
export function fireflies(F: Frame, o: {region: Region; n?: number; seed?: number; col?: RGB; size?: number}): void {
  const c = F.ctx;
  const [x0, y0, x1, y1] = o.region;
  const n = o.n ?? 30;
  const seed = o.seed ?? 0;
  const col = o.col ?? hex('#DDF27A');
  const s = o.size ?? 3;
  for (let i = 0; i < n; i++) {
    const q = i * 37 + seed;
    const x = lerp(x0, x1, fract(rnd(q, 1) + (vn(F.t * 0.12 + q, seed + 1) - 0.5) * 0.15));
    const y = lerp(y0, y1, fract(rnd(q, 2) + (vn(F.t * 0.1 + q * 1.3, seed + 2) - 0.5) * 0.2));
    const per = 2 + 2.5 * rnd(q, 3);
    const ph = fract(F.t / per + rnd(q, 4));
    const on = ph < 0.25 ? Math.sin((ph / 0.25) * Math.PI) : 0;
    const a = 0.12 + 0.88 * on;
    glow(c, x, y, s * 7, col, 0.45 * a, 'screen', 2);
    c.fillStyle = css(mix(col, [1, 1, 1], 0.5), a);
    c.beginPath();
    c.arc(x, y, s * 0.6, 0, TAU);
    c.fill();
  }
}

/** Butterflies wandering over the grass, wings beating. */
export function butterflies(F: Frame, o: {region: Region; n?: number; seed?: number; cols?: RGB[]; size?: number}):
  void {
  const c = F.ctx;
  const [x0, y0, x1, y1] = o.region;
  const n = o.n ?? 3;
  const seed = o.seed ?? 0;
  const cols = (o.cols ?? [hex('#F6F2E0'), hex('#F4D45A'), hex('#F6F2E0')]).map((q) => F.tone(q, F.p, 0.9));
  const s = o.size ?? 14;
  for (let i = 0; i < n; i++) {
    const q = i * 89 + seed * 3;
    const x = lerp(x0, x1, vn(F.t * 0.18 + q, seed + 4));
    const y = lerp(y0, y1, vn(F.t * 0.22 + q * 2.1, seed + 5)) + Math.sin(F.t * 5 + q) * s * 0.4;
    const flap = Math.abs(Math.sin(F.t * 13 + q));
    const col = cols[i % cols.length];
    c.save();
    c.translate(x, y);
    c.rotate(Math.sin(F.t * 1.3 + q) * 0.3);
    c.fillStyle = css(col);
    for (const sd of [-1, 1]) {
      c.save();
      c.scale(sd * (0.25 + 0.75 * flap), 1);
      c.beginPath();
      c.ellipse(s * 0.42, -s * 0.18, s * 0.42, s * 0.3, -0.4, 0, TAU);
      c.ellipse(s * 0.3, s * 0.2, s * 0.26, s * 0.2, 0.4, 0, TAU);
      c.fill();
      c.restore();
    }
    c.fillStyle = css(F.tone(hex('#3A3430'), F.p, 0.4));
    c.fillRect(-s * 0.04, -s * 0.3, s * 0.08, s * 0.6);
    c.restore();
  }
}
