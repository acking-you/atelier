/**
 * world/water: still and running water that mirrors the world above it.
 *
 *   water(F, {y: 640, reflect: (G) => { sky(G); hills(G, 0.3); }, glint: moonXY, lamps});  // a lake
 *   water(F, {y: 700, y1: 860, ripple: 0.6});                  // a pond showing only the sky
 *   stream(F, [[400, 0.3], [700, 0.7], [600, 1.4]], 120);      // a stream on the ground plane
 *
 * water() fills the screen rows y .. y1 (between x0 and x1, or inside `shape`) with a surface whose
 * waterline is y. With `reflect`, that function draws the world again into a spare frame mirrored
 * about the waterline (same camera, light and world, so the far shore, trees, lit windows and the
 * sky all come back upside down), and the mirror is laid in thin rows shifted by ripples that grow
 * toward the camera; without it the water mirrors the sky (skyAt). The water's own colour shows
 * more near the camera (`clarity`). On top: a glint column under a light (the sun or the moon:
 * broken dashes widening toward the camera), streaks under lamps that shimmer, slow ripple lines,
 * raindrop rings (`rings`). Closed-form in F.t. stream() is a band of water on the ground plane
 * through [X, depth] points (as land.path), mirroring the sky, with glints sliding downstream.
 */
import {Frame} from '../frame';
import {H, RGB, TAU, W, clamp, css, fract, hex, lerp, mix, rnd, rsym, shade} from '../core';
import {Ctx, canvasFor, gpt, gscale, gsy, shareEnv} from './common';
import {stripPath} from './land';
import {skyAt, sunPos} from './sky';

export interface Light2 {
  x: number; // screen px of the light (the sun, the moon)
  y: number;
  col?: RGB;
  a?: number;
  w?: number; // column half width near the waterline, px
}

export interface WaterOpts {
  y: number; // the waterline, screen px
  y1?: number; // the bottom of the water (default the frame's bottom)
  x0?: number;
  x1?: number;
  shape?: (c: Ctx) => void; // an outline in screen px (a pond), instead of the rectangle
  reflect?: (G: Frame) => void;
  col?: RGB; // the water's own colour (default: the light's shade, deep)
  clarity?: number; // 0 a mirror ... 1 its own colour (default 0.3)
  ripple?: number; // 0 glass ... 1 choppy (default 0.35)
  glint?: Light2 | 'sun';
  lamps?: ReadonlyArray<Light2>;
  rings?: number; // raindrops on the surface (0..1)
  seed?: number;
}

export function water(F: Frame, o: WaterOpts): void {
  const L = F.light;
  const y = o.y;
  const y1 = Math.min(H + 2, o.y1 ?? H + 2);
  if (y1 <= y) return;
  const x0 = o.x0 ?? -2;
  const x1 = o.x1 ?? W + 2;
  const rip = o.ripple ?? 0.35;
  const seed = o.seed ?? 0;
  const deep = o.col ?? mix(shade(L.shade, -0.12), L.zenith, 0.35);
  const region = (c: Ctx) => {
    c.beginPath();
    if (o.shape) o.shape(c);
    else c.rect(x0, y, x1 - x0, y1 - y);
  };
  F.screen(() => {
    const c = F.ctx;
    c.save();
    region(c);
    c.clip();
    // 1. the mirror
    if (o.reflect) {
      const dev = c.canvas;
      const off = canvasFor('water', dev.width, dev.height);
      const oc = off.getContext('2d') as unknown as CanvasRenderingContext2D;
      oc.setTransform(1, 0, 0, 1, 0, 0);
      oc.clearRect(0, 0, dev.width, dev.height);
      oc.setTransform(F.base.multiply(new DOMMatrix([1, 0, 0, -1, 0, 2 * y])));
      const G = new Frame(oc, F.t, F.frameIndex);
      G.cam = F.cam;
      G.light = F.light;
      shareEnv(F, G);
      o.reflect(G);
      // laid back in rows, each shifted by the ripples (bigger toward the camera)
      const s = F.base.a;
      c.save();
      c.setTransform(1, 0, 0, 1, 0, 0);
      const rows = 3 * s;
      for (let yy = y * s; yy < y1 * s; yy += rows) {
        const d = (yy / s - y) / Math.max(1, y1 - y);
        const amp = rip * (1.5 + 14 * d * d) * s;
        const ph = yy / s * (0.21 - 0.12 * d) + F.t * (1.6 + rnd(Math.floor(yy / rows), seed) * 0.4);
        const dx = Math.sin(ph) * amp + Math.sin(ph * 2.7 + 1.3) * amp * 0.35;
        c.drawImage(off as CanvasImageSource, 0, yy, dev.width, rows + 1, dx, yy, dev.width, rows + 1);
      }
      c.restore();
    } else {
      const g = c.createLinearGradient(0, y, 0, y1);
      for (let i = 0; i <= 8; i++) {
        const u = i / 8;
        g.addColorStop(u, css(skyAt(F, lerp(0, (y1 - y) * 1.6, u) + 20)));
      }
      c.fillStyle = g;
      c.fillRect(x0, y, x1 - x0, y1 - y);
    }
    // 2. the water's own colour: more of it near the camera (we look into it there)
    const cl = o.clarity ?? 0.3;
    const g = c.createLinearGradient(0, y, 0, y1);
    g.addColorStop(0, css(deep, cl * 0.35));
    g.addColorStop(1, css(deep, Math.min(1, cl * 1.3)));
    c.fillStyle = g;
    c.fillRect(x0, y, x1 - x0, y1 - y);
    // a soft dark line where the far shore meets the water
    const sg = c.createLinearGradient(0, y, 0, y + 10);
    sg.addColorStop(0, css(L.line, 0.35));
    sg.addColorStop(1, css(L.line, 0));
    c.fillStyle = sg;
    c.fillRect(x0, y, x1 - x0, 10);
    // 3. ripple lines: thin light and dark dashes, slowly travelling
    const nr = Math.round(90 * (0.3 + rip));
    const lite = mix(skyAt(F, 200), [1, 1, 1], 0.2);
    for (let i = 0; i < nr; i++) {
      const per = 3 + 3 * rnd(i, seed + 1);
      const cyc = Math.floor(F.t / per + rnd(i, seed + 2));
      const u = fract(F.t / per + rnd(i, seed + 2));
      const q = i * 131 + cyc;
      const d = Math.pow(rnd(q, seed + 3), 0.8);
      const yy = lerp(y + 2, y1, d);
      const xx = rnd(q, seed + 4) * (W + 200) - 100 + u * 30;
      const w = (8 + 60 * rnd(q, seed + 5)) * (0.3 + d * 1.4);
      const a = Math.sin(u * Math.PI) * (0.08 + 0.12 * rip);
      c.fillStyle = css(i % 3 ? lite : deep, a * (i % 3 ? 1 : 1.6));
      c.beginPath();
      c.ellipse(xx, yy, w, Math.max(0.6, 1.2 * d * (1 + rip)), 0, 0, TAU);
      c.fill();
    }
    // 4. the glint column and the lamps' streaks
    const glints = (lt: Light2, k: number) => {
      const col = lt.col ?? mix(L.sun, L.glow, 0.3);
      const a = (lt.a ?? 1) * k;
      const w0 = lt.w ?? 18;
      c.save();
      c.globalCompositeOperation = 'screen';
      const vg = c.createLinearGradient(lt.x - w0 * 4, 0, lt.x + w0 * 4, 0);
      vg.addColorStop(0, css(col, 0));
      vg.addColorStop(0.5, css(col, 0.22 * a));
      vg.addColorStop(1, css(col, 0));
      c.fillStyle = vg;
      c.fillRect(lt.x - w0 * 4, y, w0 * 8, y1 - y);
      const n = 46;
      for (let i = 0; i < n; i++) {
        const per = 0.7 + 0.9 * rnd(i, seed + 11);
        const cyc = Math.floor(F.t / per + rnd(i, seed + 12));
        const u = fract(F.t / per + rnd(i, seed + 12));
        const q = i * 61 + cyc + Math.floor(lt.x);
        const d = Math.pow(rnd(q, seed + 13), 1.3);
        const yy = lerp(y + 1, y1, d);
        const spread = w0 * (0.6 + 4 * d) * (0.5 + rip);
        const xx = lt.x + rsym(q, seed + 14) * spread;
        const w = (4 + 16 * rnd(q, seed + 15)) * (0.4 + 1.2 * d);
        c.fillStyle = css(mix(col, [1, 1, 1], 0.3), a * Math.sin(u * Math.PI) * (1 - 0.5 * d));
        c.beginPath();
        c.ellipse(xx, yy, w, Math.max(0.6, 1.4 * (0.4 + d)), 0, 0, TAU);
        c.fill();
      }
      c.restore();
    };
    if (o.glint) {
      const gl: Light2 = o.glint === 'sun' ? {x: sunPos(F)[0], y: sunPos(F)[1], a: clamp(L.sunA + L.glowA * 0.5)} : o.glint;
      glints(gl, 1);
    }
    for (const lp of o.lamps ?? []) glints({...lp, w: lp.w ?? 6}, 0.9);
    // 5. raindrop rings
    const rings = o.rings ?? 0;
    if (rings > 0.01) {
      c.strokeStyle = css(lite, 0.35);
      c.lineWidth = 1;
      const n = Math.round(60 * rings);
      const P = new Path2D();
      for (let i = 0; i < n; i++) {
        const per = 0.6 + 0.5 * rnd(i, seed + 21);
        const cyc = Math.floor(F.t / per + rnd(i, seed + 22));
        const u = fract(F.t / per + rnd(i, seed + 22));
        const q = i * 17 + cyc;
        const d = Math.pow(rnd(q, seed + 23), 0.7);
        const yy = lerp(y + 4, y1, d);
        const xx = rnd(q, seed + 24) * W;
        const r = (2 + 26 * u) * (0.3 + d);
        P.moveTo(xx + r, yy);
        P.ellipse(xx, yy, r, r * (0.12 + 0.2 * d), 0, 0, TAU);
      }
      c.globalAlpha = 0.8;
      c.stroke(P);
      c.globalAlpha = 1;
    }
    c.restore();
  });
}

/** A stream on the ground plane through [X, depth] points, w road units wide: the sky mirrored,
 *  darker banks, glints drifting downstream (toward the camera). */
export function stream(F: Frame, P: ReadonlyArray<readonly [number, number]>, w: number, o: {seed?: number;
  col?: RGB} = {}): void {
  const L = F.light;
  F.screen(() => {
    const c = F.ctx;
    const seed = o.seed ?? 0;
    const ps = P.map((q) => q[1]);
    const yF = gsy(F, Math.min(...ps));
    const yN = Math.min(H + 2, gsy(F, Math.max(...ps)));
    const yh = gsy(F, 1e-4);
    stripPath(F, c, P, w * 1.35, seed, 0.2);
    c.fillStyle = css(F.tone(o.col ?? hex('#5E5040'), Math.min(1, Math.max(...ps)), 0.3));
    c.fill();
    stripPath(F, c, P, w, seed + 1, 0.15);
    const g = c.createLinearGradient(0, yF, 0, Math.max(yF + 1, yN));
    for (let i = 0; i <= 6; i++) {
      const u = i / 6;
      g.addColorStop(u, css(skyAt(F, Math.max(0, lerp(yF, yN, u) - yh) * 1.6)));
    }
    c.fillStyle = g;
    c.fill();
    c.save();
    c.clip();
    c.globalCompositeOperation = 'screen';
    // glints riding the current: a point along the stream, nearer as it ages
    for (let i = 0; i < 46; i++) {
      const per = 2.5 + 2 * rnd(i, seed + 1);
      const u = fract(F.t / per + rnd(i, seed + 2));
      const cyc = Math.floor(F.t / per + rnd(i, seed + 2));
      const k = Math.min(P.length - 2, Math.floor(u * (P.length - 1)));
      const f = u * (P.length - 1) - k;
      const ip = lerp(1 / P[k][1], 1 / P[k + 1][1], f);
      const p = 1 / ip;
      const X = lerp(P[k][0], P[k + 1][0], f) + rsym(i * 7 + cyc, seed + 3) * w * 0.4;
      const [x, y] = gpt(F, X, p);
      const sz = gscale(F, p);
      c.fillStyle = css(mix(L.sun, L.glow, 0.4), 0.4 * Math.sin(u * Math.PI) * clamp(L.sunA + L.glowA));
      c.beginPath();
      c.ellipse(x, y, (5 + 14 * rnd(i, seed + 4)) * sz, Math.max(0.6, 1.4 * sz), 0, 0, TAU);
      c.fill();
    }
    c.restore();
  });
}
