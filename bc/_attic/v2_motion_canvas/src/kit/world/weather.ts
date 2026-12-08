/**
 * world/weather: what moves through the air. Every effect is closed-form in F.t: a particle's life is
 * a cycle of its own period and phase, its look in that cycle comes from rnd(index, cycle), so any
 * frame renders alone in any order.
 *
 *   rain(F, {density: 1, splash: {y0: 820, y1: 950}});   // three depths of streaks, splashes below
 *   wetGround(F, 760, {alpha: 0.45});                    // the picture above y mirrored on wet ground
 *   snow(F, {density: 0.8});                             // flakes in three depths, swaying down
 *   mist(F, 0.35, {y: 640, h: 70, alpha: 0.7});          // a bank of mist lying in a layer
 *   leaves(F, {kind: 'ginkgo', from: [300, 200, 900, 420], ground: 860});   // leaves off a crown
 *   fallen(F, {p0: 0.3, p1: 1.6, x0: 500, x1: 1400, n: 600, kind: 'ginkgo'}); // lying on the ground
 *   papers(F, {t0: 118.64, from: [[600, 500], [900, 520]], n: 300, lensAt: 127.52});
 *   motes(F, {x0: 700, y0: 200, x1: 1100, y1: 900});    // dust in a sunbeam
 *   const fl = fireworks(F, [{t: 42.6, x: 700, y: 260, col: hex('#FF5A48')}]);  // returns the light
 *   smoke(F, 1200, 560, {h: 260});                       // chimney smoke in the current layer
 *
 * rain, snow, motes and the lens sheet draw in screen pixels; mist, leaves, papers, fireworks and
 * smoke in the current layer's units (call them inside F.layer(p) for parallax; fireworks belong to
 * the sky's layer). Wind (env: wind, windDir) slants the rain, drifts the snow, carries leaves,
 * papers and smoke. Colours come from F.light. fireworks() returns {col, a}: the coloured light of
 * the bursts at this moment, for tinting the scene (fireLight lays it over the frame).
 */
import type {Frame} from '../frame';
import {H, RGB, TAU, W, clamp, css, fbm, fract, glow, hex, lerp, mix, rnd, rsym, shade, smooth} from '../core';
import {canvasFor, env} from './common';
import {wind} from './wind';

export {wind, gustAt, gustX} from './wind';

// ---- rain ------------------------------------------------------------------------------------------
export interface RainOpts {
  density?: number; // 1 steady rain
  alpha?: number;
  col?: RGB;
  speed?: number; // 1 normal
  splash?: {y0: number; y1: number; n?: number}; // a band of ground (screen y) where drops land
}

/** Rain in three depths: fine far streaks, middle ones, a few long soft ones close to the lens. */
export function rain(F: Frame, o: RainOpts = {}): void {
  const E = env(F);
  const L = F.light;
  const d = o.density ?? 1;
  const col = o.col ?? mix(L.fog, [1, 1, 1], 0.45);
  const slant = clamp(E.wind * E.windDir * 0.35, -0.6, 0.6);
  const sp = o.speed ?? 1;
  F.screen(() => {
    const c = F.ctx;
    const layers = [
      {n: 700, v: 1500, len: 22, w: 0.9, a: 0.28},
      {n: 260, v: 2300, len: 46, w: 1.4, a: 0.32},
      {n: 26, v: 3400, len: 150, w: 3.2, a: 0.16},
    ];
    c.lineCap = 'round';
    layers.forEach((Ly, li) => {
      const P = new Path2D();
      const n = Math.round(Ly.n * d);
      const span = H + Ly.len + 200;
      for (let i = 0; i < n; i++) {
        const per = span / (Ly.v * sp * (0.85 + 0.3 * rnd(i, li * 7 + 1)));
        const ph = rnd(i, li * 7 + 2);
        const cyc = Math.floor(F.t / per + ph);
        const u = fract(F.t / per + ph);
        const y = -Ly.len - 100 + u * span;
        const x0 = rnd(i * 31 + cyc, li * 7 + 3) * (W + 400) - 200;
        const x = x0 + slant * y;
        P.moveTo(x, y);
        P.lineTo(x - slant * Ly.len, y - Ly.len);
      }
      c.strokeStyle = css(col, Ly.a * (o.alpha ?? 1));
      c.lineWidth = Ly.w;
      if (li === 2) c.filter = 'blur(1.5px)';
      c.stroke(P);
      c.filter = 'none';
    });
    const s = o.splash;
    if (s) {
      // splashes: a ring and a few droplets, each living a quarter second at a new place each cycle
      const n = Math.round((s.n ?? 140) * d);
      const P = new Path2D();
      const D = new Path2D();
      for (let i = 0; i < n; i++) {
        const per = 0.26 + 0.2 * rnd(i, 41);
        const ph = rnd(i, 42);
        const cyc = Math.floor(F.t / per + ph);
        const u = fract(F.t / per + ph);
        const q = i * 977 + cyc;
        const yy = lerp(s.y0, s.y1, Math.pow(rnd(q, 43), 0.7));
        const k = 0.35 + 0.65 * (yy - s.y0) / Math.max(1, s.y1 - s.y0);
        const x = rnd(q, 44) * W;
        const r = (3 + 9 * u) * k;
        if (u < 0.85) {
          P.moveTo(x + r, yy);
          P.ellipse(x, yy, r, r * 0.28, 0, 0, TAU);
        }
        if (u < 0.5) {
          for (let j = 0; j < 3; j++) {
            const a = -Math.PI / 2 + (j - 1) * 0.7;
            const dx = x + Math.cos(a) * u * 22 * k;
            const dy = yy + Math.sin(a) * u * 30 * k + u * u * 60 * k;
            D.moveTo(dx + 1.2 * k, dy);
            D.arc(dx, dy, 1.2 * k, 0, TAU);
          }
        }
      }
      c.strokeStyle = css(col, 0.35 * (o.alpha ?? 1));
      c.lineWidth = 1;
      c.stroke(P);
      c.fillStyle = css(col, 0.4 * (o.alpha ?? 1));
      c.fill(D);
    }
  });
}

/** Wet ground: the picture above screen y mirrored into the band below it (to y + depth), streaked
 *  downward and broken by ripples; for rain and the night after rain. */
export function wetGround(F: Frame, y: number, o: {depth?: number; alpha?: number; blur?: number; y1?: number} = {}):
  void {
  F.screen(() => {
    const c = F.ctx;
    const dev = c.canvas;
    const s = F.base.a;
    const depth = o.depth ?? Math.min(H - y, 420);
    if (depth <= 2) return;
    const a = o.alpha ?? 0.45;
    // the mirror: rows above y, flipped, stretched a little (wet ground smears reflections down);
    // copied once, then laid in bands whose alpha rises from nothing at y (no ruled edge)
    const yd = y * s;
    const hd = depth * s;
    const src = Math.max(1, Math.round(hd / 1.25));
    const off = canvasFor('wet', dev.width, src);
    const oc = off.getContext('2d') as unknown as CanvasRenderingContext2D;
    oc.setTransform(1, 0, 0, 1, 0, 0);
    oc.clearRect(0, 0, dev.width, src);
    oc.filter = 'blur(' + ((o.blur ?? 2.5) * s).toFixed(1) + 'px)';
    oc.translate(0, src);
    oc.scale(1, -1);
    oc.drawImage(dev as CanvasImageSource, 0, Math.max(0, yd - src), dev.width, src, 0, 0, dev.width, src);
    oc.filter = 'none';
    // a smooth alpha mask on the copy: nothing at y, full a third of the way down, thinning at the end
    oc.setTransform(1, 0, 0, 1, 0, 0);
    oc.globalCompositeOperation = 'destination-in';
    const mk = oc.createLinearGradient(0, 0, 0, src);
    mk.addColorStop(0, 'rgba(0,0,0,0)');
    mk.addColorStop(0.35, 'rgba(0,0,0,1)');
    mk.addColorStop(0.8, 'rgba(0,0,0,0.85)');
    mk.addColorStop(1, 'rgba(0,0,0,0.4)');
    oc.fillStyle = mk;
    oc.fillRect(0, 0, dev.width, src);
    oc.globalCompositeOperation = 'source-over';
    c.save();
    c.setTransform(1, 0, 0, 1, 0, 0);
    const yEnd = o.y1 !== undefined ? o.y1 * s : yd + hd;
    c.globalAlpha = a;
    c.drawImage(off as CanvasImageSource, 0, 0, dev.width, src, 0, yd, dev.width, Math.max(1, yEnd - yd));
    c.restore();
    // the wet sheen and the haze of the ground under it
    c.save();
    const g = c.createLinearGradient(0, y, 0, y + depth);
    g.addColorStop(0, css(F.light.horizon, 0.0));
    g.addColorStop(1, css(F.light.shade, 0.35 * a));
    c.fillStyle = g;
    c.fillRect(0, y, W, depth);
    c.restore();
  });
}

// ---- snow ------------------------------------------------------------------------------------------
export interface SnowOpts {
  density?: number;
  size?: number;
  alpha?: number;
  col?: RGB;
  speed?: number;
}

/** Snow in three depths: small slow far flakes, middle ones, a few big soft ones near the lens;
 *  each sways on its own rhythm and drifts with the wind. Screen pixels. */
export function snow(F: Frame, o: SnowOpts = {}): void {
  const E = env(F);
  const d = o.density ?? 1;
  const col = o.col ?? mix(F.light.key, [1, 1, 1], 0.6);
  const drift = E.wind * E.windDir * 60;
  F.screen(() => {
    const c = F.ctx;
    const layers = [
      {n: 380, v: 45, r: 1.4, a: 0.7, sw: 14},
      {n: 160, v: 85, r: 2.8, a: 0.85, sw: 26},
      {n: 22, v: 170, r: 9, a: 0.55, sw: 60},
    ];
    layers.forEach((Ly, li) => {
      const n = Math.round(Ly.n * d);
      const P = new Path2D();
      const span = H + 80;
      for (let i = 0; i < n; i++) {
        const v = Ly.v * (o.speed ?? 1) * (0.75 + 0.5 * rnd(i, li * 5 + 1));
        const per = span / v;
        const ph = rnd(i, li * 5 + 2);
        const cyc = Math.floor(F.t / per + ph);
        const u = fract(F.t / per + ph);
        const y = -40 + u * span;
        const age = u * per;
        const x0 = rnd(i * 17 + cyc, li * 5 + 3) * (W + 300) - 150;
        const x = x0 + drift * (li + 1) * 0.5 * age / 10 + Math.sin(age * (0.8 + rnd(i, li * 5 + 4)) + ph * TAU) * Ly.sw;
        const r = Ly.r * (o.size ?? 1) * (0.6 + 0.8 * rnd(i, li * 5 + 5));
        P.moveTo(x + r, y);
        P.arc(x, y, r, 0, TAU);
      }
      c.fillStyle = css(col, Ly.a * (o.alpha ?? 1));
      if (li === 2) c.filter = 'blur(3px)';
      c.fill(P);
      c.filter = 'none';
    });
  });
}

// ---- mist ------------------------------------------------------------------------------------------
export interface MistOpts {
  y?: number; // layer y of the bank's base (default: the ground at this layer)
  h?: number; // thickness, layer units
  alpha?: number;
  col?: RGB;
  speed?: number; // drift, layer units per second (default from the wind)
  seed?: number;
  x0?: number;
  x1?: number;
}

/** A bank of mist in the layer of parallax p: long soft lobes, patchy along its length, drifting. */
export function mist(F: Frame, p: number, o: MistOpts = {}): void {
  F.layer(p, () => {
    const c = F.ctx;
    const E = env(F);
    const L = F.light;
    const [l, , r] = F.view(p, 300);
    const y = o.y ?? E.hor + E.g * p;
    const h = o.h ?? 80;
    const a = o.alpha ?? 0.6;
    const seed = o.seed ?? 0;
    const col = o.col ?? mix(mix(L.fog, [1, 1, 1], 0.3), L.horizon, 0.25);
    const speed = o.speed ?? E.wind * E.windDir * 10;
    const cell = h * 3.2;
    const off = F.t * speed;
    const x0 = Math.max(l, o.x0 ?? -1e9);
    const x1 = Math.min(r, o.x1 ?? 1e9);
    // the base wash: an even band, then lobes over it
    // the wash fades out below as well as above: a band ending at some alpha leaves a ruled edge
    const g = c.createLinearGradient(0, y - h, 0, y + h * 0.8);
    g.addColorStop(0, css(col, 0));
    g.addColorStop(0.55, css(col, a * 0.45));
    g.addColorStop(0.75, css(col, a * 0.3));
    g.addColorStop(1, css(col, 0));
    c.fillStyle = g;
    c.fillRect(x0, y - h, x1 - x0, h * 1.8);
    for (let i = Math.floor((x0 - off) / cell) - 2; (i - 2) * cell + off < x1; i++) {
      const id = i * 13 + seed * 101;
      const k = fbm(i * 0.35, seed + 3, 2);
      if (k < 0.3) continue;
      const cx = (i + rnd(id, 1)) * cell + off;
      const rx = cell * (0.9 + 0.9 * rnd(id, 2));
      const ry = h * (0.35 + 0.45 * rnd(id, 3));
      const cy = y - ry * (0.4 + 0.3 * rnd(id, 4));
      const al = a * clamp((k - 0.3) * 2) * (0.5 + 0.5 * rnd(id, 5));
      const gg = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      gg.addColorStop(0, css(col, al));
      gg.addColorStop(0.55, css(col, al * 0.6));
      gg.addColorStop(1, css(col, 0));
      c.save();
      c.translate(cx, cy);
      c.scale(rx, ry);
      c.fillStyle = gg;
      c.beginPath();
      c.arc(0, 0, 1, 0, TAU);
      c.fill();
      c.restore();
    }
  });
}

// ---- falling leaves and petals ----------------------------------------------------------------------
export type LeafKind = 'ginkgo' | 'leaf' | 'petal' | 'maple';

export interface LeafOpts {
  kind?: LeafKind;
  n?: number;
  from?: readonly [number, number, number, number]; // where they let go: a crown rect (layer units)
  ground?: number; // layer y where they land (they rest there a while, then fade)
  size?: number; // layer units
  fall?: number; // seconds to fall from the crown to the ground
  cols?: RGB[];
  seed?: number;
  beats?: readonly number[]; // times (s) when a gust lets an extra handful go (the song's downbeats)
  burst?: number; // leaves let go per beat (default 6)
}

const LEAF_COLS: Record<LeafKind, string[]> = {
  ginkgo: ['#F6C93A', '#F2B92E', '#FFD95A', '#E9A92A'],
  leaf: ['#D98A3A', '#C9642E', '#E2B04A', '#A8502A'],
  maple: ['#E2542E', '#C9302A', '#F08A3A'],
  petal: ['#F9D6DE', '#FFE8EE', '#F4BFCB', '#FFFFFF'],
};

/** Leaves (or petals) letting go of a crown and tumbling down in the wind; in the current layer. */
export function leaves(F: Frame, o: LeafOpts = {}): void {
  const c = F.ctx;
  const E = env(F);
  const kind = o.kind ?? 'leaf';
  const [l, t, r, b] = F.view(F.p, 100);
  const from = o.from ?? [l, t - 100, r, t];
  const ground = o.ground ?? b + 40;
  const n = o.n ?? 40;
  const fall = o.fall ?? 5;
  const size = o.size ?? (kind === 'petal' ? 9 : 16);
  const seed = o.seed ?? 0;
  const cols = (o.cols ?? LEAF_COLS[kind].map(hex)).map((q) => F.tone(q, F.p, 0.85));
  const shadeC = cols.map((q) => shade(q, -0.12, 0.95));
  const drift = E.wind * E.windDir * 90;
  // one leaf q, age seconds after it let go: falls for tf, rests, fades out by per
  const one = (q: number, age: number, tf: number, per: number): void => {
    const x0 = lerp(from[0], from[2], rnd(q, seed + 3));
    const y0 = lerp(from[1], from[3], rnd(q, seed + 4));
    const u = Math.min(1, age / tf);
    // a fall that flutters: side to side, slowing as it swings
    const sw = (18 + 30 * rnd(q, seed + 6)) * (size / 16);
    const fr = 1.4 + 1.2 * rnd(q, seed + 7);
    let x = x0 + drift * age * (0.6 + 0.6 * rnd(q, seed + 8)) + Math.sin(age * fr + rnd(q, 9) * TAU) * sw;
    let y = lerp(y0, ground, u) + Math.cos(age * fr * 2 + rnd(q, 10) * TAU) * sw * 0.15;
    if (x < l - 60 || x > r + 60) return;
    // on the ground: it rests, then fades
    let a = 1;
    if (u >= 1) {
      x = x0 + drift * tf * (0.6 + 0.6 * rnd(q, seed + 8)) + Math.sin(tf * fr + rnd(q, 9) * TAU) * sw;
      y = ground + rnd(q, 11) * size;
      a = 1 - clamp((age - tf) / Math.max(0.1, per - tf));
    }
    a *= clamp(age / 0.4);
    const spin = age * (2 + 3 * rnd(q, 12)) + rnd(q, 13) * TAU;
    const flip = u >= 1 ? 0.4 : Math.cos(spin);
    const rot = u >= 1 ? rnd(q, 14) * TAU : Math.sin(age * fr) * 0.8 + rnd(q, 15) * TAU;
    const ci = Math.floor(rnd(q, 16) * cols.length);
    const sz = size * (0.7 + 0.6 * rnd(q, 17));
    c.save();
    c.translate(x, y);
    c.rotate(rot);
    c.scale(Math.max(0.12, Math.abs(flip)), 1);
    c.globalAlpha = a;
    c.fillStyle = css(flip > 0 ? cols[ci] : shadeC[ci]);
    leafShape(c, kind, sz);
    c.fill();
    c.restore();
  };
  // the steady fall: each leaf lets go once per cycle, at a new place each cycle
  for (let i = 0; i < n; i++) {
    const per = fall * (1.1 + 0.8 * rnd(i, seed + 1));
    const ph = rnd(i, seed + 2);
    const cyc = Math.floor(F.t / per + ph);
    const q = i * 131 + cyc * 7;
    one(q, fract(F.t / per + ph) * per, fall * (0.8 + 0.4 * rnd(q, seed + 5)), per);
  }
  // the beats: a handful let go together (a few tenths apart), then fall like the rest
  const burst = o.burst ?? 6;
  (o.beats ?? []).forEach((bt, bi) => {
    const age0 = F.t - bt;
    if (age0 < 0 || age0 > fall * 2.6) return;
    for (let j = 0; j < burst; j++) {
      const q = 900001 + bi * 977 + j * 13;
      const tf = fall * (0.7 + 0.4 * rnd(q, seed + 5));
      const age = age0 - 0.3 * rnd(q, seed + 18);
      if (age > 0) one(q, age, tf, tf + fall * 1.2);
    }
  });
}

function leafShape(c: CanvasRenderingContext2D, kind: LeafKind, s: number): void {
  c.beginPath();
  if (kind === 'ginkgo') {
    // a fan on a short stem
    c.moveTo(0, s * 0.5);
    c.lineTo(-s * 0.08, s * 0.1);
    c.quadraticCurveTo(-s * 0.75, -s * 0.15, -s * 0.5, -s * 0.55);
    c.quadraticCurveTo(-s * 0.05, -s * 0.72, 0, -s * 0.48);
    c.quadraticCurveTo(s * 0.05, -s * 0.72, s * 0.5, -s * 0.55);
    c.quadraticCurveTo(s * 0.75, -s * 0.15, s * 0.08, s * 0.1);
    c.closePath();
  } else if (kind === 'petal') {
    c.moveTo(0, -s * 0.5);
    c.bezierCurveTo(s * 0.55, -s * 0.35, s * 0.35, s * 0.4, 0, s * 0.5);
    c.bezierCurveTo(-s * 0.35, s * 0.4, -s * 0.55, -s * 0.35, 0, -s * 0.5);
  } else if (kind === 'maple') {
    for (let k = 0; k < 5; k++) {
      const a = -Math.PI / 2 + (k - 2) * 0.62;
      const rr = k === 2 ? s * 0.6 : s * 0.48;
      c.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
      c.lineTo(Math.cos(a + 0.31) * rr * 0.4, Math.sin(a + 0.31) * rr * 0.4);
    }
    c.lineTo(0, s * 0.4);
    c.closePath();
  } else {
    c.moveTo(0, -s * 0.55);
    c.quadraticCurveTo(s * 0.42, -s * 0.1, 0, s * 0.55);
    c.quadraticCurveTo(-s * 0.42, -s * 0.1, 0, -s * 0.55);
  }
}

/** Leaves lying on the ground plane between depths p0 and p1 and ground X x0..x1 (a carpet of
 *  fallen gold, petals on a path): static dabs sized by depth, in screen pixels. */
export function fallen(F: Frame, o: {p0: number; p1: number; x0: number; x1: number; n?: number; kind?: LeafKind;
  size?: number; cols?: RGB[]; seed?: number}): void {
  const kind = o.kind ?? 'leaf';
  const cols = (o.cols ?? LEAF_COLS[kind].map(hex));
  const n = o.n ?? 400;
  const seed = o.seed ?? 0;
  const E = env(F);
  F.screen(() => {
    const c = F.ctx;
    for (let i = 0; i < n; i++) {
      // uniform over the ground: depth drawn in 1/p so near and far get their share
      const ip = lerp(1 / o.p1, 1 / o.p0, rnd(i, seed + 1));
      const p = 1 / ip;
      const X = lerp(o.x0, o.x1, rnd(i, seed + 2));
      const [x, y] = F.lcam(p).toScreen(960 + (X - 960) * p, E.hor + E.g * p);
      if (x < -20 || x > W + 20 || y > H + 20) continue;
      const s = (o.size ?? 14) * p * F.lcam(p).zoom;
      if (s < 0.6) continue;
      const col = F.tone(cols[Math.floor(rnd(i, seed + 3) * cols.length)], Math.min(p, 1), 0.5 + 0.4 * rnd(i, seed + 4));
      c.save();
      c.translate(x, y);
      c.rotate(rnd(i, seed + 5) * TAU);
      c.scale(1, 0.45);
      c.fillStyle = css(col, 0.95);
      leafShape(c, kind, s);
      c.fill();
      c.restore();
    }
  });
}

// ---- papers ------------------------------------------------------------------------------------------
export interface PaperOpts {
  t0: number; // when the first sheets are thrown
  from: ReadonlyArray<readonly [number, number]>; // windows they come out of (layer units)
  n?: number;
  spread?: number; // seconds over which they are thrown
  to?: readonly [number, number]; // where the flock heads (layer units, high in the sky)
  size?: number; // a sheet's long side, layer units
  reverse?: boolean; // the film running back: the sheets fall back into the windows
  seed?: number;
  lensAt?: number; // one sheet flies into the lens and covers the frame at this time
}

/** White sheets thrown from windows: they tumble out, drop a little, then the wind lifts them and
 *  they stream up together into the sky like a flock of birds, each tumbling on its own. In the
 *  current layer; the lens sheet is in screen pixels. */
export function papers(F: Frame, o: PaperOpts): void {
  const c = F.ctx;
  const L = F.light;
  const n = o.n ?? 200;
  const spread = o.spread ?? 3;
  const seed = o.seed ?? 0;
  const size = o.size ?? 26;
  const to = o.to ?? [W * 0.75, -900];
  const lit = mix(L.key, [1, 1, 1], 0.7);
  const shd = mix(mix(L.upper, L.shade, 0.4), [1, 1, 1], 0.45);
  const T = o.reverse ? -1 : 1;
  // the flock's heading: from the windows' centre toward `to`
  let cx0 = 0;
  let cy0 = 0;
  for (const f of o.from) {
    cx0 += f[0] / o.from.length;
    cy0 += f[1] / o.from.length;
  }
  const hl = Math.max(1, Math.hypot(to[0] - cx0, to[1] - cy0));
  const hx = (to[0] - cx0) / hl;
  const hy = (to[1] - cy0) / hl;
  for (let i = 0; i < n; i++) {
    const q = i * 37 + seed * 101;
    const born = o.t0 + spread * Math.pow(rnd(q, 1), 1.3);
    const age = (F.t - born) * T;
    if (age <= 0) continue;
    const src = o.from[Math.floor(rnd(q, 2) * o.from.length) % o.from.length];
    const x0 = src[0] + rsym(q, 3) * 30;
    const y0 = src[1] + rsym(q, 4) * 14;
    // the path: out of the window, a short drop, then up along the flock's stream
    const lift = smooth(clamp((age - 0.5) / 2.2));
    const out = (30 + 70 * rnd(q, 5)) * Math.min(1, age * 1.5) * (rnd(q, 6) < 0.5 ? -1 : 1);
    const drop = 60 * Math.sin(Math.min(age, 1.6) / 1.6 * Math.PI) * (1 - lift);
    const reach = clamp(age / (7 + 4 * rnd(q, 7)));
    // a place in the flock: a lumpy body, dense at its core, stretched along its heading (fu along,
    // fv across); neighbours move alike, so waves run through it
    const ang = rnd(q, 8) * TAU;
    const rr = Math.pow(rnd(q, 9), 0.8);
    const lump = 1 + 0.3 * Math.sin(ang * 3 + seed) + 0.18 * Math.sin(ang * 5 + 1.3);
    const fu = Math.cos(ang) * rr * lump;
    const fv = Math.sin(ang) * rr * lump;
    const tight = 1 - 0.4 * reach;
    const bx = (fu * hx * 330 - fv * hy * 140) * tight;
    const by = (fu * hy * 330 + fv * hx * 140) * tight;
    // the way up is a sweep, not a straight line: the flock swings out to one side and back
    const k = smooth(reach) * lift;
    const bulge = 300 * Math.sin(Math.PI * k);
    const fx = lerp(x0 + out, to[0] + bx, k) - hy * bulge;
    const fy = lerp(y0 + drop, to[1] + by, k) + hx * bulge;
    const wv = 120 * lift * (1 - reach * 0.4);
    const x = fx + Math.sin(F.t * 0.9 + fu * 2.2 + fv * 1.3) * wv + Math.sin(age * 2.3 + q) * 10;
    const y = fy + Math.cos(F.t * 0.7 + fu * 1.6 - fv * 2.1) * wv * 0.55 + Math.cos(age * 2.9 + q) * 8;
    const far = 1 - 0.55 * reach * rnd(q, 14);
    // a few sheets pass close to the camera, big
    const near = rnd(q, 20) < 0.06 ? 2.2 + 1.5 * rnd(q, 21) : 1;
    const s = size * (0.7 + 0.5 * rnd(q, 15)) * far * near;
    const spin = age * (2.5 + 3 * rnd(q, 16)) + rnd(q, 17) * TAU;
    const roll = age * (1.5 + 2 * rnd(q, 18)) + rnd(q, 19) * TAU;
    const fl = Math.cos(spin);
    c.save();
    c.translate(x, y);
    c.rotate(roll);
    c.scale(Math.max(0.08, Math.abs(fl)), 0.35 + 0.65 * Math.abs(Math.cos(roll * 0.7)));
    // a sheet that bends: a curved quad
    c.beginPath();
    const bend = s * 0.12 * Math.sin(spin * 1.3);
    c.moveTo(-s * 0.36, -s * 0.5);
    c.quadraticCurveTo(0, -s * 0.5 + bend, s * 0.36, -s * 0.5);
    c.lineTo(s * 0.36, s * 0.5);
    c.quadraticCurveTo(0, s * 0.5 + bend, -s * 0.36, s * 0.5);
    c.closePath();
    c.fillStyle = css(mix(shd, lit, fl > 0 ? 0.6 + 0.4 * fl : 0.15));
    c.globalAlpha = Math.min(1, age * 3) * (0.75 + 0.25 * far);
    c.fill();
    if (fl > 0.4 && s > 10) {
      // printed lines, barely there
      c.fillStyle = css(shd, 0.35);
      for (let k = 0; k < 4; k++) c.fillRect(-s * 0.26, -s * 0.36 + k * s * 0.17, s * 0.5, s * 0.03);
    }
    c.restore();
  }
  if (o.lensAt !== undefined) {
    // the sheet that flies into the lens: from a speck in the flock to the whole frame
    const u = clamp(1 - (o.lensAt - F.t) / 1.4);
    if (u > 0) {
      F.screen(() => {
        const g = F.ctx;
        const k = Math.pow(u, 3);
        const s = lerp(30, W * 2.4, k);
        g.save();
        g.translate(lerp(W * 0.62, W * 0.5, k), lerp(H * 0.3, H * 0.5, k));
        g.rotate(lerp(0.9, 0.1, u));
        g.fillStyle = css(mix(lit, [1, 1, 1], k));
        g.fillRect(-s * 0.36, -s * 0.5, s * 0.72, s);
        g.restore();
      });
    }
  }
}

// ---- dust motes -------------------------------------------------------------------------------------
/** Dust motes drifting in a sunbeam: tiny bright specks in the screen rect, slowly turning over,
 *  twinkling as they catch the light. */
export function motes(F: Frame, o: {x0: number; y0: number; x1: number; y1: number; n?: number; col?: RGB;
  alpha?: number; seed?: number}): void {
  const col = o.col ?? mix(F.light.sun, [1, 1, 1], 0.3);
  F.screen(() => {
    const c = F.ctx;
    const n = o.n ?? 90;
    const seed = o.seed ?? 0;
    c.save();
    c.globalCompositeOperation = 'screen';
    const P = new Path2D();
    const B = new Path2D();
    for (let i = 0; i < n; i++) {
      const ph = rnd(i, seed + 1) * TAU;
      const sp = 0.05 + 0.08 * rnd(i, seed + 2);
      const x = lerp(o.x0, o.x1, fract(rnd(i, seed + 3) + Math.sin(F.t * sp + ph) * 0.06 + F.t * 0.004));
      const y = lerp(o.y0, o.y1, fract(rnd(i, seed + 4) + F.t * sp * 0.08 + Math.cos(F.t * sp * 1.3 + ph) * 0.04));
      const tw = Math.pow(0.5 + 0.5 * Math.sin(F.t * (0.7 + rnd(i, seed + 5) * 1.6) + ph), 3);
      const r = 0.8 + 1.6 * rnd(i, seed + 6);
      (tw > 0.6 ? B : P).moveTo(x + r, y);
      (tw > 0.6 ? B : P).arc(x, y, r, 0, TAU);
    }
    c.fillStyle = css(col, 0.35 * (o.alpha ?? 1));
    c.fill(P);
    c.fillStyle = css(col, 0.85 * (o.alpha ?? 1));
    c.fill(B);
    c.restore();
  });
}

// ---- fireworks ----------------------------------------------------------------------------------------
export interface Burst {
  t: number; // the moment it bursts (a measured hit)
  x: number; // burst point, layer units of the current layer (the sky's)
  y: number;
  r?: number; // radius of the shell, layer units
  col?: RGB;
  col2?: RGB; // the colour the sparks turn to as they die
  kind?: 'peony' | 'willow' | 'ring' | 'crackle';
  rise?: number; // seconds of the climbing trail before the burst
  from?: number; // layer y the shell is launched from
  seed?: number;
}

export interface FireLight {
  col: RGB;
  a: number; // 0 none ... 1 the brightest moment of a burst
}

/** Fireworks in the current layer: the climbing trail, the burst (sparks fly out, slow, fall and
 *  fade, some crackle), drifting smoke lit by the bursts, a glow in the sky. Returns the light. */
export function fireworks(F: Frame, bursts: ReadonlyArray<Burst>, o: {smoke?: number} = {}): FireLight {
  const c = F.ctx;
  const E = env(F);
  let lr = 0;
  let lg = 0;
  let lb = 0;
  let la = 0;
  const drift = E.wind * E.windDir * 14;
  for (let bi = 0; bi < bursts.length; bi++) {
    const b = bursts[bi];
    const seed = b.seed ?? bi * 17 + 3;
    const R = b.r ?? 220;
    const col = b.col ?? hex('#FFC25A');
    const col2 = b.col2 ?? mix(col, hex('#FFE6B0'), 0.5);
    const rise = b.rise ?? 1.1;
    const age = F.t - b.t;
    // the climb
    if (age < 0 && age > -rise) {
      const u = 1 + age / rise;
      const y0 = b.from ?? b.y + 700;
      const yy = lerp(y0, b.y, 1 - Math.pow(1 - u, 2));
      const xx = b.x + Math.sin(u * 9 + seed) * 4;
      const g = c.createLinearGradient(xx, yy, xx, yy + 90);
      g.addColorStop(0, css(col2, 0.9));
      g.addColorStop(1, css(col2, 0));
      c.strokeStyle = g;
      c.lineWidth = 2.4;
      c.lineCap = 'round';
      c.beginPath();
      c.moveTo(xx, yy);
      c.lineTo(xx - Math.cos(u * 9 + seed) * 4, yy + 90);
      c.stroke();
      glow(c, xx, yy, 14, col2, 0.6, 'screen');
      continue;
    }
    if (age < 0 || age > 6) continue;
    // the light it throws: a flash, then the glow of the sparks
    const L0 = age < 0.12 ? age / 0.12 : Math.exp(-(age - 0.12) * 1.6);
    la += L0;
    lr += col[0] * L0;
    lg += col[1] * L0;
    lb += col[2] * L0;
    glow(c, b.x, b.y + age * 20, R * (1.6 + age * 0.3), col, 0.22 * L0, 'screen', 1.8);
    if (age < 0.3) glow(c, b.x, b.y, R * 0.35, mix(col2, [1, 1, 1], 0.6), 0.9 * (1 - age / 0.3), 'screen', 1.4);
    // the smoke: a soft cloud that grows and drifts, lit from inside while the sparks live
    const sm = (o.smoke ?? 1) * clamp(age / 0.6) * clamp(1 - (age - 2.5) / 3.5);
    if (sm > 0.01) {
      for (let k = 0; k < 5; k++) {
        const sx = b.x + rsym(seed * 7 + k, 1) * R * 0.5 + drift * age;
        const sy = b.y + rsym(seed * 7 + k, 2) * R * 0.3 + age * 12;
        const sr = R * (0.35 + 0.2 * rnd(seed * 7 + k, 3)) * (0.6 + age * 0.25);
        const scol = mix(mix(F.light.fog, F.light.upper, 0.5), col, 0.35 * L0 + 0.1);
        const g = c.createRadialGradient(sx, sy, 0, sx, sy, sr);
        g.addColorStop(0, css(scol, 0.16 * sm));
        g.addColorStop(1, css(scol, 0));
        c.fillStyle = g;
        c.beginPath();
        c.arc(sx, sy, sr, 0, TAU);
        c.fill();
      }
    }
    // the sparks
    const kind = b.kind ?? 'peony';
    const ns = kind === 'ring' ? 70 : 110;
    const drag = kind === 'willow' ? 1.2 : 2.4;
    const grav = kind === 'willow' ? 70 : 45;
    const life = kind === 'willow' ? 3.8 : 2.4;
    const P = new Path2D();
    const P2 = new Path2D();
    const heads = new Path2D();
    for (let i = 0; i < ns; i++) {
      const q = seed * 1000 + i;
      let ax: number;
      let ay: number;
      if (kind === 'ring') {
        const a = (i / ns) * TAU;
        ax = Math.cos(a);
        ay = Math.sin(a) * 0.45;
      } else {
        // directions on a sphere seen from the side: more at the rim, a full round burst
        const a = rnd(q, 1) * TAU;
        const z = rsym(q, 2);
        const s = Math.sqrt(1 - z * z);
        ax = Math.cos(a) * s;
        ay = Math.sin(a) * s;
      }
      const sp = R * drag * (0.85 + 0.3 * rnd(q, 3));
      const lt = life * (0.7 + 0.5 * rnd(q, 4));
      if (age > lt) continue;
      const pos = (tt: number): [number, number] => {
        const k = (1 - Math.exp(-drag * tt)) / drag;
        return [b.x + ax * sp * k + drift * tt, b.y + ay * sp * k + grav * tt * tt * 0.5];
      };
      const [x, y] = pos(age);
      const [px, py] = pos(Math.max(0, age - 0.16 - (kind === 'willow' ? 0.3 : 0)));
      const fade = 1 - age / lt;
      const crackle = kind === 'crackle' && age > lt * 0.55 ? (rnd(q * 31 + Math.floor(age * 14), 5) < 0.4 ? 1 : 0) : 1;
      const path = age / lt < 0.5 ? P : P2;
      path.moveTo(px, py);
      path.lineTo(x, y);
      if (crackle) {
        heads.moveTo(x + 2.2, y);
        heads.arc(x, y, 1.4 + 1.6 * fade, 0, TAU);
      }
    }
    const f = clamp(1 - age / life);
    c.save();
    c.globalCompositeOperation = 'screen';
    c.lineCap = 'round';
    c.strokeStyle = css(col, 0.75 * f + 0.2);
    c.lineWidth = 2.2;
    c.stroke(P);
    c.strokeStyle = css(col2, 0.6 * f);
    c.lineWidth = 1.6;
    c.stroke(P2);
    c.fillStyle = css(mix(col2, [1, 1, 1], 0.5), Math.min(1, 0.4 + f));
    c.fill(heads);
    c.restore();
  }
  if (la <= 1e-4) return {col: [1, 1, 1], a: 0};
  return {col: [clamp(lr / la), clamp(lg / la), clamp(lb / la)], a: clamp(la)};
}

/** Lay the fireworks' light over the frame (screen pixels): a coloured wash from above. */
export function fireLight(F: Frame, l: FireLight, k = 0.16): void {
  if (l.a <= 0.01) return;
  const a = Math.pow(l.a, 1.5) * k;
  F.screen(() => {
    const c = F.ctx;
    const g = c.createLinearGradient(0, 0, 0, H);
    g.addColorStop(0, css(l.col, a));
    g.addColorStop(1, css(l.col, a * 0.3));
    c.save();
    c.globalCompositeOperation = 'screen';
    c.fillStyle = g;
    c.fillRect(0, 0, W, H);
    c.restore();
  });
}

// ---- chimney smoke -------------------------------------------------------------------------------------
/** Smoke rising from (x, y) in the current layer: puffs that grow, lean downwind and thin out. */
export function smoke(F: Frame, x: number, y: number, o: {h?: number; w?: number; alpha?: number; col?: RGB;
  seed?: number} = {}): void {
  const c = F.ctx;
  const E = env(F);
  const L = F.light;
  const h = o.h ?? 220;
  const w = o.w ?? 16;
  const seed = o.seed ?? 0;
  const col = o.col ?? mix(mix(L.fog, L.shade, 0.35), [1, 1, 1], 0.25);
  const litC = mix(col, L.key, 0.35);
  const n = 16;
  const per = 7;
  for (let i = 0; i < n; i++) {
    const age = fract(F.t / per + i / n + rnd(i, seed) * 0.03) * per;
    const u = age / per;
    const lean = wind(F, x) * 0.6 + 0.25 * E.windDir;
    const yy = y - h * u;
    const xx = x + lean * h * u * u + Math.sin(age * 0.9 + i) * w * 0.6 * u;
    const r = w * (0.6 + 3.2 * u);
    const a = (o.alpha ?? 0.5) * Math.sin(Math.PI * Math.min(1, u * 1.15)) * (1 - u * 0.4);
    if (a < 0.01) continue;
    const g = c.createRadialGradient(xx - r * 0.2, yy - r * 0.2, 0, xx, yy, r);
    g.addColorStop(0, css(litC, a));
    g.addColorStop(0.6, css(col, a * 0.7));
    g.addColorStop(1, css(col, 0));
    c.fillStyle = g;
    c.beginPath();
    c.arc(xx, yy, r, 0, TAU);
    c.fill();
  }
  void fbm;
}
