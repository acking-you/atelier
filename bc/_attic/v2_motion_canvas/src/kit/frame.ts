/**
 * The Frame: one picture of the film at the recording's time t.
 *
 *   F.cam = Cam.at(1200, 600, 1.2);           // camera first
 *   F.light = LIGHTS.golden;                  // then the light
 *   F.layer(0.3, () => hills(F));             // a far layer: world coordinates of parallax 0.3
 *   F.layer(1, () => person(F, ...));         // the subject's plane
 *   F.screen(() => rain(F));                  // screen pixels (rain in front, light leaks)
 *
 * World units are the pixels of the 1920x1080 frame at the rest camera on the subject's plane
 * (parallax 1). A layer of parallax p pans p times as far as the camera and zooms zoom ** p
 * (0 the sky, 0.3 far hills, 1 the road the people walk on, above 1 the foreground).
 * The Frame draws onto any 2D context: the base transform it finds is kept (the headless page
 * scales by the render size, the Motion Canvas stage brings its own), so the film code never
 * knows the output resolution.
 */
import {CX, CY, H, RGB, W, clamp, css, lerp, mix, smooth} from './core';
import {LIGHTS, Light} from './light';
import * as clock from './timeline';

export class Cam {
  /** ty: a tilt, in screen px added to every layer alike (a camera that tilts up to the sky moves the
   *  sky and the ground by the same amount, unlike a crane, whose pan is scaled by each parallax). */
  constructor(public readonly cx = CX, public readonly cy = CY, public readonly zoom = 1,
    public readonly rot = 0, public readonly ty = 0) {}

  /** The camera that shows world point (x, y) at screen point (sx, sy). */
  static at(x: number, y: number, zoom = 1, sx = CX, sy = CY, rot = 0): Cam {
    return new Cam(x - (sx - CX) / zoom, y - (sy - CY) / zoom, zoom, rot);
  }

  /** The same camera tilted by ty screen px (positive: looking up, the world moves down). */
  tilt(ty: number): Cam {
    return new Cam(this.cx, this.cy, this.zoom, this.rot, ty);
  }

  /** The camera of a layer of parallax p: its pan is scaled by p and its zoom is zoom ** p; the tilt
   *  is the same for every layer. */
  depth(p: number): Cam {
    return new Cam(CX + (this.cx - CX) * p, CY + (this.cy - CY) * p, Math.pow(this.zoom, p), this.rot, this.ty);
  }

  toScreen(x: number, y: number): [number, number] {
    const dx = (x - this.cx) * this.zoom;
    const dy = (y - this.cy) * this.zoom;
    const c = Math.cos(this.rot);
    const s = Math.sin(this.rot);
    return [CX + dx * c - dy * s, CY + this.ty + dx * s + dy * c];
  }

  toWorld(sx: number, sy: number): [number, number] {
    const c = Math.cos(-this.rot);
    const s = Math.sin(-this.rot);
    const dx = sx - CX;
    const dy = sy - CY - this.ty;
    return [(dx * c - dy * s) / this.zoom + this.cx, (dx * s + dy * c) / this.zoom + this.cy];
  }

  /** The world rectangle [l, t, r, b] on screen, grown by `margin` screen px. */
  view(margin = 0): [number, number, number, number] {
    const ext = Math.abs(Math.cos(this.rot)) + Math.abs(Math.sin(this.rot));
    const hw = ((CX + margin) * ext) / this.zoom;
    const hh = ((CY + margin) * ext) / this.zoom;
    const cy = this.cy - this.ty / this.zoom;
    return [this.cx - hw, cy - hh, this.cx + hw, cy + hh];
  }

  apply(ctx: CanvasRenderingContext2D): void {
    ctx.translate(CX, CY + this.ty);
    if (this.rot) ctx.rotate(this.rot);
    ctx.scale(this.zoom, this.zoom);
    ctx.translate(-this.cx, -this.cy);
  }

  /** The camera between a and b: zoom geometric, the point both views share stays put. */
  static lerp(a: Cam, b: Cam, w: number): Cam {
    w = clamp(w);
    const rot = lerp(a.rot, b.rot, w);
    const ty = lerp(a.ty, b.ty, w);
    if (Math.abs(a.zoom - b.zoom) < 1e-9 * a.zoom) {
      return new Cam(lerp(a.cx, b.cx, w), lerp(a.cy, b.cy, w), a.zoom, rot, ty);
    }
    const z = a.zoom * Math.pow(b.zoom / a.zoom, w);
    const fx = (a.cx * a.zoom - b.cx * b.zoom) / (a.zoom - b.zoom);
    const fy = (a.cy * a.zoom - b.cy * b.zoom) / (a.zoom - b.zoom);
    return new Cam(fx - ((fx - a.cx) * a.zoom) / z, fy - ((fy - a.cy) * a.zoom) / z, z, rot, ty);
  }

  static ease(a: Cam, b: Cam, w: number): Cam {
    return Cam.lerp(a, b, smooth(w));
  }

  /** A move through keyframes [(t, cam), ...], eased between each pair. */
  static path(t: number, keys: ReadonlyArray<readonly [number, Cam]>, ease: (x: number) => number = smooth): Cam {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      if (t < keys[i][0]) {
        const [t0, a] = keys[i - 1];
        const [t1, b] = keys[i];
        return Cam.lerp(a, b, ease((t - t0) / (t1 - t0)));
      }
    }
    return keys[keys.length - 1][1];
  }

  /** The same camera with a hand-held drift (a function of time only). */
  shake(t: number, amp = 2, seed = 0, speed = 0.6): Cam {
    const n = (k: number) => Math.sin(t * speed * (1.3 + k * 0.37) + seed * 3.1 + k * 1.7) +
      0.5 * Math.sin(t * speed * (2.9 + k * 0.21) + seed * 1.3 + k);
    return new Cam(this.cx + (n(0) * amp) / this.zoom, this.cy + (n(1) * amp * 0.7) / this.zoom, this.zoom,
      this.rot + n(2) * amp * 0.00025, this.ty);
  }
}

/** The finish of a frame: scenes set these, the Frame applies them in finish(). */
export interface Post {
  vignette: number; // 0..1
  grain: number; // 0..1 (0.05 is a whisper)
  letterbox: number; // 0 full frame ... 1 the 2.35:1 bars
  fade: number; // 0..1 toward fadeCol
  fadeCol: RGB;
  sat: number; // 1 = as drawn
  bright: number; // 1 = as drawn
  warm: number; // 0 = as drawn, + warmer (sepia mixed in), - cooler
  blur: number; // px of whole-frame blur (a memory going soft); 0 = none
}

export type Draw = (F: Frame) => void;

export class Frame {
  cam = new Cam();
  light: Light = LIGHTS.morning;
  post: Post = {vignette: 0.35, grain: 0, letterbox: 1, fade: 0, fadeCol: [0, 0, 0], sat: 1, bright: 1,
    warm: 0, blur: 0};
  /** Things drawn after the finish in screen px (captions, panel borders that must stay crisp). */
  readonly overlays: Array<(ctx: CanvasRenderingContext2D) => void> = [];
  /** The parallax of the layer being drawn (set by layer()). */
  p = 1;
  readonly base: DOMMatrix;

  constructor(public readonly ctx: CanvasRenderingContext2D, public readonly t: number,
    public readonly frameIndex: number) {
    this.base = ctx.getTransform();
  }

  // ---- layers --------------------------------------------------------------------------------
  /** Draw in the world coordinates of a layer of parallax p. */
  layer(p: number, fn: () => void): void {
    const c = this.ctx;
    c.save();
    c.setTransform(this.base);
    this.cam.depth(p).apply(c);
    const old = this.p;
    this.p = p;
    try {
      fn();
    } finally {
      this.p = old;
      c.restore();
    }
  }

  /** Draw in screen pixels of the 1920x1080 frame. */
  screen(fn: () => void): void {
    const c = this.ctx;
    c.save();
    c.setTransform(this.base);
    try {
      fn();
    } finally {
      c.restore();
    }
  }

  /** The camera of the current layer (or of parallax p). */
  lcam(p = this.p): Cam {
    return this.cam.depth(p);
  }

  /** The world rectangle a layer of parallax p shows, grown by margin screen px. */
  view(p = this.p, margin = 60): [number, number, number, number] {
    return this.lcam(p).view(margin);
  }

  /** Screen px per world unit in the current layer (line widths that should hold on screen). */
  px(p = this.p): number {
    return this.lcam(p).zoom;
  }

  // ---- light -----------------------------------------------------------------------------------
  /** How much of the haze a layer of parallax p takes (0 near ... fogMax at the sky). */
  fogw(p = this.p): number {
    if (p >= 1) return 0;
    const d = 1 / Math.max(p, 1e-3) - 1;
    return clamp(this.light.fogMax * (1 - Math.exp(-this.light.fogK * 0.26 * d)));
  }

  /** The colour of a material at parallax p: lit 0 (turned away) .. 1 (sunlit), then into the haze;
   *  the foreground (p > 1) sinks toward the line colour. */
  tone(base: RGB, p = this.p, lit = 0.7): RGB {
    const L = this.light;
    let c = mix(mulc(base, L.shade), mulc(base, L.key), clamp(lit) * (0.35 + 0.65 * L.front) + (1 - L.front) * 0.2);
    c = mix(c, L.fog, this.fogw(p));
    if (p > 1) c = mix(c, L.line, clamp((p - 1) * 1.2));
    return c;
  }

  /** The line colour for a fill: the fill darkened toward the light's ink (coloured line art). */
  ink(fill: RGB, k = 0.62): RGB {
    return mix(fill, this.light.line, k);
  }

  // ---- the song's clock ------------------------------------------------------------------------
  get sec(): clock.Section {
    return clock.sectionAt(this.t);
  }
  /** Seconds since LRC line `lrc` began (negative before it). */
  since(lrc: number): number {
    return this.t - clock.lineT(lrc);
  }
  ramp(a: number, b: number): number {
    return smooth(clamp((this.t - a) / (b - a || 1e-9)));
  }
  seg(a: number, b: number): number {
    return clamp((this.t - a) / (b - a || 1e-9));
  }
  curve(name: 'loud' | 'fast' | 'hit' | 'kick' | 'bright'): number {
    return clock.curve(name, this.t);
  }
  pulse(every = 1, tau = 0.18, phase = 0): number {
    return clock.pulse(this.t, every, tau, phase);
  }
  beat(): [number, number] {
    return clock.beatAt(this.t);
  }
  bar(): [number, number, number] {
    return clock.barAt(this.t);
  }

  // ---- compositing -------------------------------------------------------------------------------
  /** Draw `fn` into a spare full-frame layer and composite it (for wipes, masks, cross-dissolves of
   *  one module into the next). `mask` (screen px) clips the result; alpha fades it. */
  sub(fn: (F: Frame) => void, t: number, opts: {alpha?: number; mask?: (c: CanvasRenderingContext2D) => void;
    mode?: GlobalCompositeOperation} = {}): Frame {
    const dev = this.ctx.canvas;
    const off = spare(dev.width, dev.height);
    const oc = off.getContext('2d') as unknown as CanvasRenderingContext2D;
    oc.setTransform(1, 0, 0, 1, 0, 0);
    oc.clearRect(0, 0, dev.width, dev.height);
    oc.setTransform(this.base);
    const G = new Frame(oc, t, this.frameIndex);
    fn(G);
    const c = this.ctx;
    c.save();
    c.setTransform(this.base);
    if (opts.mask) {
      c.beginPath();
      opts.mask(c);
      c.clip();
    }
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.globalAlpha = opts.alpha ?? 1;
    if (opts.mode) c.globalCompositeOperation = opts.mode;
    c.drawImage(off as CanvasImageSource, 0, 0);
    c.restore();
    releaseSpare(off);
    return G;
  }

  /** Bloom, grade, vignette, fade, grain, letterbox and the overlays. Call once, last. */
  finish(): void {
    const c = this.ctx;
    const p = this.post;
    const dev = c.canvas;
    c.save();
    // the grade and a whole-frame blur: the picture redrawn through a CSS filter
    const filters: string[] = [];
    if (p.blur > 0.05) filters.push(`blur(${(p.blur * this.base.a).toFixed(2)}px)`);
    if (Math.abs(p.sat - 1) > 1e-3) filters.push(`saturate(${p.sat.toFixed(3)})`);
    if (Math.abs(p.bright - 1) > 1e-3) filters.push(`brightness(${p.bright.toFixed(3)})`);
    if (p.warm > 1e-3) filters.push(`sepia(${(p.warm * 0.35).toFixed(3)})`);
    if (p.warm < -1e-3) filters.push(`hue-rotate(${(p.warm * 12).toFixed(2)}deg)`);
    if (filters.length) {
      const off = spare(dev.width, dev.height);
      const oc = off.getContext('2d') as unknown as CanvasRenderingContext2D;
      oc.setTransform(1, 0, 0, 1, 0, 0);
      oc.clearRect(0, 0, dev.width, dev.height);
      oc.drawImage(dev as CanvasImageSource, 0, 0);
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.filter = filters.join(' ');
      c.drawImage(off as CanvasImageSource, 0, 0);
      c.filter = 'none';
      releaseSpare(off);
    }
    c.setTransform(this.base);
    if (p.vignette > 0) {
      const g = c.createRadialGradient(CX, CY * 0.96, H * 0.32, CX, CY, W * 0.62);
      g.addColorStop(0, 'rgba(0,0,0,0)');
      g.addColorStop(0.6, `rgba(10,8,20,${(0.18 * p.vignette).toFixed(4)})`);
      g.addColorStop(1, `rgba(10,8,20,${(0.62 * p.vignette).toFixed(4)})`);
      c.fillStyle = g;
      c.fillRect(0, 0, W, H);
    }
    if (p.fade > 0) {
      c.fillStyle = css(p.fadeCol, clamp(p.fade));
      c.fillRect(0, 0, W, H);
    }
    if (p.grain > 0) {
      const pat = grainPattern(c);
      const s = 1 / this.base.a;
      c.save();
      c.setTransform(1, 0, 0, 1, 0, 0);
      const ox = (this.frameIndex * 197) % 256;
      const oy = (this.frameIndex * 113) % 256;
      c.translate(-ox, -oy);
      c.globalAlpha = clamp(p.grain * 4);
      c.globalCompositeOperation = 'overlay';
      c.fillStyle = pat;
      c.fillRect(0, 0, dev.width + 256, dev.height + 256);
      c.restore();
      void s;
    }
    for (const fn of this.overlays) {
      c.save();
      c.setTransform(this.base);
      fn(c);
      c.restore();
    }
    if (p.letterbox > 0) {
      const h = ((H - W / 2.35) / 2) * clamp(p.letterbox);
      c.fillStyle = '#000';
      c.fillRect(0, 0, W, h);
      c.fillRect(0, H - h, W, h);
    }
    c.restore();
  }
}

const mulc = (a: RGB, b: RGB): RGB => [a[0] * b[0], a[1] * b[1], a[2] * b[2]];

/** The finish between two shots' finishes (a transition must not jump in grade or vignette). */
export function mixPost(a: Post, b: Post, w: number): Post {
  return {
    vignette: lerp(a.vignette, b.vignette, w), grain: lerp(a.grain, b.grain, w),
    letterbox: lerp(a.letterbox, b.letterbox, w), fade: lerp(a.fade, b.fade, w),
    fadeCol: mix(a.fadeCol, b.fadeCol, w), sat: lerp(a.sat, b.sat, w), bright: lerp(a.bright, b.bright, w),
    warm: lerp(a.warm, b.warm, w), blur: lerp(a.blur, b.blur, w),
  };
}

// ---- spare surfaces and the grain tile (made once per page) ------------------------------------------
const pool: Array<OffscreenCanvas | HTMLCanvasElement> = [];
function spare(w: number, h: number): OffscreenCanvas | HTMLCanvasElement {
  for (let i = 0; i < pool.length; i++) {
    const s = pool[i];
    if (s.width === w && s.height === h) {
      pool.splice(i, 1);
      return s;
    }
  }
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(w, h);
  const el = document.createElement('canvas');
  el.width = w;
  el.height = h;
  return el;
}
function releaseSpare(s: OffscreenCanvas | HTMLCanvasElement): void {
  if (pool.length < 4) pool.push(s);
}

let grain: CanvasPattern | null = null;
let grainOwner: CanvasRenderingContext2D | null = null;
function grainPattern(c: CanvasRenderingContext2D): CanvasPattern {
  if (grain && grainOwner === c) return grain;
  const n = 256;
  const g = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(n, n) : document.createElement('canvas');
  g.width = n;
  g.height = n;
  const gc = g.getContext('2d') as unknown as CanvasRenderingContext2D;
  const img = gc.createImageData(n, n);
  let s = 0x2545f491;
  for (let i = 0; i < n * n; i++) {
    s ^= s << 13;
    s ^= s >>> 17;
    s ^= s << 5;
    const v = 128 + (((s >>> 0) % 1000) / 1000 - 0.5) * 64;
    img.data[i * 4] = v;
    img.data[i * 4 + 1] = v;
    img.data[i * 4 + 2] = v;
    img.data[i * 4 + 3] = 255;
  }
  gc.putImageData(img, 0, 0);
  grain = c.createPattern(g as CanvasImageSource, 'repeat') as CanvasPattern;
  grainOwner = c;
  return grain;
}
