/**
 * The film's pictures (bx/art/): painted plates and the drawings of the actors, made with
 * `python -m bx.art` and placed by the shots.
 *
 *   F.layer(0.1, () => plate(F, 'vil_dawn_sky'));               // a plate fills the frame at the rest camera
 *   F.layer(1, () => band(F, 'vil_ridge', {y: 640, h: 440}));     // a strip of scenery repeated along x
 *   F.layer(1, () => sprite(F, 'boy_run', cyc('boy_run', ph), x, groundY, {h: 250, shadow: 0.3}));
 *
 * A plate is art/plates/ID.jpg. A sprite is art/sprites/ID.png (the drawings of one action side by
 * side) with ID.json: each drawing's rectangle and its anchor (ax, ay: where the figure stands), and
 * `stand`, the height in source pixels of the tallest drawing, `tall` times the character's standing
 * height. sprite() puts the anchor of drawing k at (x, y) in the current layer and scales it so that
 * the standing character is `h` world units tall.
 *
 * Pictures load when first asked for; until then nothing is drawn. The headless tools draw a frame
 * again until everything it asked for is there (settle()), so a rendered frame is still a pure
 * function of its time. An id that does not exist is drawn as a hatched box and reported.
 */
import type {Cam, Frame} from './frame';
import {BEAT0, BEAT_S} from './timeline';
import {H, Pt, RGB, W, clamp, css, fract} from './core';

interface Cell {x: number; y: number; w: number; h: number; ax: number; ay: number}
export interface SpriteMeta {id: string; w: number; h: number; stand: number; tall: number; frames: Cell[]}

const PLATES = import.meta.glob('../../art/plates/*.jpg', {eager: true, query: '?url', import: 'default'}) as
  Record<string, string>;
const SHEETS = import.meta.glob('../../art/sprites/*.png', {eager: true, query: '?url', import: 'default'}) as
  Record<string, string>;
const METAS = import.meta.glob('../../art/sprites/*.json', {eager: true, import: 'default'}) as
  Record<string, SpriteMeta>;
const plateUrl = (id: string): string | undefined => PLATES[`../../art/plates/${id}.jpg`];
const sheetUrl = (id: string): string | undefined => SHEETS[`../../art/sprites/${id}.png`];
export const meta = (id: string): SpriteMeta | undefined => METAS[`../../art/sprites/${id}.json`];

// ---- loading ----------------------------------------------------------------------------------------
const pics = new Map<string, ImageBitmap>();
const waiting = new Map<string, Promise<void>>();
const missing = new Set<string>();
const lastUse = new Map<string, number>();

function pic(url: string | undefined, id: string, F: Frame): ImageBitmap | null {
  if (!url) {
    missing.add(id);
    return null;
  }
  const p = pics.get(url);
  if (p) {
    lastUse.set(url, F.frameIndex);
    return p;
  }
  if (!waiting.has(url)) {
    waiting.set(url, fetch(url)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.blob();
      })
      .then((b) => createImageBitmap(b, {colorSpaceConversion: 'none'}))
      .then((bm) => {
        pics.set(url, bm);
      }, () => {
        missing.add(id);
      })
      .finally(() => {
        waiting.delete(url);
      }));
  }
  return null;
}

/** A promise for the pictures still loading, or null when the last frame drawn had them all. */
export function settle(): Promise<void> | null {
  return waiting.size ? Promise.all([...waiting.values()]).then(() => undefined) : null;
}

/** Ids the film asked for that bx/art does not have. */
export function artProblems(): string[] {
  return [...missing].sort().map((id) => `art: no picture '${id}' in bx/art (python -m bx.art gen ${id})`);
}

/** Let go of pictures no frame has used for a while (a long render walks through hundreds). */
export function trim(frameIndex: number, keep = 360): void {
  for (const [url, n] of lastUse) {
    if (Math.abs(frameIndex - n) > keep) {
      pics.get(url)?.close();
      pics.delete(url);
      lastUse.delete(url);
      feathered.delete(url);
    }
  }
}

function hatch(F: Frame, id: string, x: number, y: number, w: number, h: number): void {
  const c = F.ctx;
  c.save();
  c.fillStyle = 'rgba(255,0,200,0.35)';
  c.fillRect(x, y, w, h);
  c.strokeStyle = '#f0c';
  c.lineWidth = 3;
  c.strokeRect(x, y, w, h);
  c.fillStyle = '#fff';
  c.font = '28px Menlo, monospace';
  c.fillText(id, x + 8, y + 34);
  c.restore();
}

// ---- plates -------------------------------------------------------------------------------------------
export interface PlateOpts {
  /** Where the plate's top-left corner goes and how wide it is drawn, in the layer's units (0, 0, 1920). */
  x?: number;
  y?: number;
  w?: number;
  alpha?: number;
  flip?: boolean;
  /** Draw only inside this polygon, given in the plate's own film pixels (the grid of `bx.art grid`:
   *  the plate 1920 wide). For putting a piece of the plate back in front of an actor. */
  clip?: ReadonlyArray<Pt>;
  /** A CSS filter for this plate alone ('blur(3px)', 'brightness(0.7)'). */
  filter?: string;
}

export function plate(F: Frame, id: string, o: PlateOpts = {}): void {
  const im = pic(plateUrl(id), id, F);
  const w = o.w ?? W;
  const x = o.x ?? 0;
  const y = o.y ?? 0;
  if (!im) {
    if (missing.has(id)) hatch(F, id, x, y, w, (w * H) / W);
    return;
  }
  const c = F.ctx;
  const k = w / W;
  c.save();
  c.translate(x, y);
  c.scale(k, k);
  if (o.clip) {
    c.beginPath();
    o.clip.forEach(([px, py], i) => (i ? c.lineTo(px, py) : c.moveTo(px, py)));
    c.closePath();
    c.clip();
  }
  if (o.flip) {
    c.translate(W, 0);
    c.scale(-1, 1);
  }
  if (o.alpha !== undefined) c.globalAlpha *= clamp(o.alpha);
  if (o.filter) c.filter = o.filter;
  c.drawImage(im, 0, 0, W, (W * im.height) / im.width);
  c.restore();
}

// ---- sprites ----------------------------------------------------------------------------------------------
/** How the scene's light falls on a drawing made in neutral light. */
export interface Tint {
  /** Multiplied in: the ambient colour ([0.5, 0.55, 0.8] for a blue night). */
  mul?: RGB;
  /** Screened in at strength `addA`: haze, a glow that lifts the darks. */
  add?: RGB;
  addA?: number;
  /** A light from one side (+1 from the right, -1 from the left, 0 from above), screened in. */
  rim?: {col: RGB; a: number; side: 1 | -1 | 0};
}

/** Starting points for the light of a scene (add a rim from the side the light comes from). */
export const TINTS = {
  dawn: {mul: [1.0, 0.94, 0.9]},
  noon: {mul: [1.0, 1.0, 0.97]},
  golden: {mul: [1.0, 0.88, 0.72]},
  dusk: {mul: [0.84, 0.74, 0.8]},
  overcast: {mul: [0.86, 0.9, 0.94]},
  winter: {mul: [0.88, 0.92, 0.98]},
  night: {mul: [0.42, 0.5, 0.78]},
  lamp: {mul: [0.92, 0.8, 0.62]},
  tube: {mul: [0.9, 0.97, 0.98]},
} as const satisfies Record<string, Tint>;

/** The child self carries his own summer light into every scene: this tint, over halo(). */
export const OWN_LIGHT: Tint = {mul: [1.0, 0.97, 0.9], add: [1.0, 0.86, 0.55], addA: 0.1,
  rim: {col: [1.0, 0.85, 0.5], a: 0.3, side: 0}};

/** A soft warm glow round a figure standing at (x, y), h tall: draw it before the figure. */
export function halo(F: Frame, x: number, y: number, h: number, a = 1): void {
  const c = F.ctx;
  const g = c.createRadialGradient(x, y - h * 0.5, h * 0.1, x, y - h * 0.5, h * 1.25);
  g.addColorStop(0, `rgba(255,214,140,${(0.42 * clamp(a)).toFixed(3)})`);
  g.addColorStop(0.45, `rgba(255,200,120,${(0.16 * clamp(a)).toFixed(3)})`);
  g.addColorStop(1, 'rgba(255,190,110,0)');
  c.save();
  c.globalCompositeOperation = 'screen';
  c.fillStyle = g;
  c.fillRect(x - h * 1.3, y - h * 1.8, h * 2.6, h * 2.6);
  c.restore();
}

export interface SpriteOpts {
  /** The standing character's height in the layer's units. */
  h?: number;
  /** Or: layer units per source pixel. */
  s?: number;
  flip?: boolean;
  flipY?: boolean;
  alpha?: number;
  rot?: number;
  tint?: Tint;
  /** A soft contact shadow under the anchor, 0..1. */
  shadow?: number;
  /** The shadow's half width in units of the drawing's width (0.34). */
  shadowW?: number;
  filter?: string;
  /** Fade the drawing's edges out: [left, right, top, bottom] as parts of its size (a patch of
   *  scenery laid over a band). Not together with tint. */
  fade?: Fade;
}

let scratch: OffscreenCanvas | null = null;
function tinted(im: ImageBitmap, f: Cell, t: Tint, flip = false): OffscreenCanvas {
  if (!scratch) scratch = new OffscreenCanvas(f.w, f.h);
  if (scratch.width !== f.w || scratch.height !== f.h) {
    scratch.width = f.w;
    scratch.height = f.h;
  }
  const c = scratch.getContext('2d') as OffscreenCanvasRenderingContext2D;
  c.globalAlpha = 1;
  c.globalCompositeOperation = 'copy';
  // a mirrored drawing is mirrored here, not by a negative scale when it is drawn: the headless
  // renderer drew a canvas source unmirrored under a negative scale (and the rim stays on its side)
  if (flip) c.setTransform(-1, 0, 0, 1, f.w, 0);
  c.drawImage(im, f.x, f.y, f.w, f.h, 0, 0, f.w, f.h);
  c.setTransform(1, 0, 0, 1, 0, 0);
  if (t.mul) {
    c.globalCompositeOperation = 'multiply';
    c.fillStyle = css(t.mul);
    c.fillRect(0, 0, f.w, f.h);
  }
  if (t.add && (t.addA ?? 0) > 0) {
    c.globalCompositeOperation = 'screen';
    c.globalAlpha = clamp(t.addA ?? 0);
    c.fillStyle = css(t.add);
    c.fillRect(0, 0, f.w, f.h);
    c.globalAlpha = 1;
  }
  if (t.rim && t.rim.a > 0) {
    const g = t.rim.side === 0 ? c.createLinearGradient(0, 0, 0, f.h * 0.6)
      : t.rim.side > 0 ? c.createLinearGradient(f.w, 0, f.w * 0.35, 0) : c.createLinearGradient(0, 0, f.w * 0.65, 0);
    g.addColorStop(0, css(t.rim.col, clamp(t.rim.a)));
    g.addColorStop(1, css(t.rim.col, 0));
    c.globalCompositeOperation = 'screen';
    c.fillStyle = g;
    c.fillRect(0, 0, f.w, f.h);
  }
  c.globalCompositeOperation = 'destination-in';
  if (flip) c.setTransform(-1, 0, 0, 1, f.w, 0);
  c.drawImage(im, f.x, f.y, f.w, f.h, 0, 0, f.w, f.h);
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.globalCompositeOperation = 'source-over';
  return scratch;
}

/** Layer units per source pixel of a sprite drawn with these options. */
export function scaleOf(id: string, o: SpriteOpts = {}): number {
  const m = meta(id);
  if (!m) return 1;
  return o.h !== undefined ? (o.h * m.tall) / m.stand : o.s ?? W / 1672;
}

/** Drawing k of sprite id with its anchor at (x, y). */
export function sprite(F: Frame, id: string, k: number, x: number, y: number, o: SpriteOpts = {}): void {
  const m = meta(id);
  const im = pic(sheetUrl(id), id, F);
  if (!m || !im) {
    if (!m || missing.has(id)) {
      missing.add(id);
      hatch(F, id, x - 60, y - (o.h ?? 200), 120, o.h ?? 200);
    }
    return;
  }
  const f = m.frames[clamp(Math.round(k), 0, m.frames.length - 1)];
  const s = scaleOf(id, o);
  const c = F.ctx;
  if (o.shadow && o.shadow > 0) {
    const rx = f.w * s * (o.shadowW ?? 0.34);
    const ry = Math.max(3, rx * 0.17);
    c.save();
    c.translate(x, y);
    c.scale(1, ry / rx);
    const g = c.createRadialGradient(0, 0, 0, 0, 0, rx);
    g.addColorStop(0, `rgba(20,16,30,${(0.5 * clamp(o.shadow) * (o.alpha ?? 1)).toFixed(3)})`);
    g.addColorStop(1, 'rgba(20,16,30,0)');
    c.fillStyle = g;
    c.beginPath();
    c.arc(0, 0, rx, 0, Math.PI * 2);
    c.fill();
    c.restore();
  }
  c.save();
  c.translate(x, y);
  if (o.rot) c.rotate(o.rot);
  c.scale(o.flip && !o.tint ? -s : s, o.flipY ? -s : s);
  if (o.alpha !== undefined) c.globalAlpha *= clamp(o.alpha);
  if (o.filter) c.filter = o.filter;
  if (o.tint) c.drawImage(tinted(im, f, o.tint, o.flip), 0, 0, f.w, f.h, o.flip ? f.ax - f.w : -f.ax, -f.ay, f.w, f.h);
  else if (o.fade) c.drawImage(feather(sheetUrl(id)!, im, f, o.fade), 0, 0, f.w, f.h, -f.ax, -f.ay, f.w, f.h);
  else c.drawImage(im, f.x, f.y, f.w, f.h, -f.ax, -f.ay, f.w, f.h);
  c.restore();
}

/** The figure's shape laid on the ground as a cast shadow: `len` times its height, leaning `skew`. */
export function castShadow(F: Frame, id: string, k: number, x: number, y: number,
  o: SpriteOpts & {len?: number; skew?: number; col?: RGB; a?: number} = {}): void {
  const m = meta(id);
  const im = pic(sheetUrl(id), id, F);
  if (!m || !im) return;
  const f = m.frames[clamp(Math.round(k), 0, m.frames.length - 1)];
  const s = scaleOf(id, o);
  const sh = tinted(im, f, {mul: [0, 0, 0], add: o.col ?? [0.08, 0.07, 0.14], addA: 1}, o.flip);
  const c = F.ctx;
  c.save();
  c.translate(x, y);
  c.transform(1, 0, o.skew ?? -0.8, -(o.len ?? 0.35), 0, 0);
  c.scale(s, s);
  c.globalAlpha *= clamp(o.a ?? 0.3);
  c.drawImage(sh, 0, 0, f.w, f.h, o.flip ? f.ax - f.w : -f.ax, -f.ay, f.w, f.h);
  c.restore();
}

// ---- strips of scenery --------------------------------------------------------------------------------------
const feathered = new Map<string, OffscreenCanvas>();
/** Parts of a drawing's width or height over which its edges fade out: [left, right, top, bottom]. */
export type Fade = readonly [number, number, number, number];
/** The drawing with its edges faded out (kept: a strip of scenery is asked for again every frame). */
function feather(url: string, im: ImageBitmap, f: Cell, fade: Fade): OffscreenCanvas {
  const key = `${url}#${f.x},${f.y},${f.h}#${fade.join(',')}`;
  let cv = feathered.get(key);
  if (cv) return cv;
  cv = new OffscreenCanvas(f.w, f.h);
  const c = cv.getContext('2d') as OffscreenCanvasRenderingContext2D;
  c.drawImage(im, f.x, f.y, f.w, f.h, 0, 0, f.w, f.h);
  c.globalCompositeOperation = 'destination-out';
  const edge = (x0: number, y0: number, x1: number, y1: number, rx: number, ry: number, rw: number, rh: number) => {
    const g = c.createLinearGradient(x0, y0, x1, y1);
    g.addColorStop(0, 'rgba(0,0,0,1)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = g;
    c.fillRect(rx, ry, rw, rh);
  };
  const [l, r, t, b] = fade;
  if (l > 0) edge(0, 0, f.w * l, 0, 0, 0, f.w * l, f.h);
  if (r > 0) edge(f.w, 0, f.w * (1 - r), 0, f.w * (1 - r), 0, f.w * r, f.h);
  if (t > 0) edge(0, 0, 0, f.h * t, 0, 0, f.w, f.h * t);
  if (b > 0) edge(0, f.h, 0, f.h * (1 - b), 0, f.h * (1 - b), f.w, f.h * b);
  feathered.set(key, cv);
  return cv;
}

export interface BandOpts {
  /** The band's top edge and its height in the layer's units. */
  y: number;
  h: number;
  /** Which drawings of the sprite to lay side by side, in order, repeated ([0]). */
  order?: ReadonlyArray<number>;
  /** For each entry of `order`: lay that copy mirrored (so one painting gives two different stretches). */
  flips?: ReadonlyArray<boolean>;
  /** How much of each copy overlaps the one before, as a part of its width (0.14). */
  lap?: number;
  /** Where copy 0 starts (0). */
  x0?: number;
  /** The top of the band fades out over this part of its height (a field that joins the one behind). */
  fadeTop?: number;
  /** Take the band from a plate instead of a sprite: the slice of plate `id` between these two
   *  heights (0 its top edge, 1 its bottom). One painting in true perspective, cut into slices that
   *  pass at different speeds, is the ground of a tracking shot. */
  slice?: readonly [number, number];
  alpha?: number;
  filter?: string;
  tint?: Tint;
}

/** A strip of scenery (a 'layer' sprite whose drawings fill their width) repeated along x for as far
 *  as the camera sees: the ground of a tracking shot, a far line of trees. */
export function band(F: Frame, id: string, o: BandOpts): void {
  const url = o.slice ? plateUrl(id) : sheetUrl(id);
  const im = pic(url, id, F);
  let m = o.slice ? undefined : meta(id);
  if (o.slice && im) {
    const [a, b] = o.slice;
    m = {id, w: im.width, h: im.height, stand: im.height, tall: 1,
      frames: [{x: 0, y: Math.round(im.height * a), w: im.width, h: Math.round(im.height * (b - a)), ax: 0, ay: 0}]};
  }
  if (!m || !im || !url) {
    if (!url || (!o.slice && !m)) missing.add(id);
    return;
  }
  const order = o.order ?? [0];
  const lap = o.lap ?? 0.14;
  const widths = order.map((k) => {
    const f = m.frames[k % m.frames.length];
    return (f.w * o.h) / f.h;
  });
  const pitch = widths.map((w) => w * (1 - lap));
  const period = pitch.reduce((a, b) => a + b, 0);
  const [l, , r] = F.view(F.p, 40);
  const c = F.ctx;
  c.save();
  if (o.alpha !== undefined) c.globalAlpha *= clamp(o.alpha);
  if (o.filter) c.filter = o.filter;
  const x0 = o.x0 ?? 0;
  let n = Math.floor((l - x0) / period) - 1;
  for (let x = x0 + n * period; x < r; n++) {
    for (let j = 0; j < order.length; j++) {
      const w = widths[j];
      if (x + w > l && x < r) {
        const f = m.frames[order[j] % m.frames.length];
        const flip = o.flips?.[j] ?? false;
        // every copy fades in over the end of the one before it: a mirrored copy fades its other edge
        const src = feather(url, im, f, flip ? [0, lap, o.fadeTop ?? 0, 0] : [lap, 0, o.fadeTop ?? 0, 0]);
        c.save();
        c.translate(x, o.y);
        if (flip) {
          c.translate(w, 0);
          c.scale(-1, 1);
        }
        c.drawImage(o.tint ? tintCanvas(src, o.tint) : src, 0, 0, f.w, f.h, 0, 0, w, o.h);
        c.restore();
      }
      x += pitch[j];
    }
  }
  c.restore();
}

let scratch2: OffscreenCanvas | null = null;
function tintCanvas(src: OffscreenCanvas, t: Tint): OffscreenCanvas {
  if (!scratch2) scratch2 = new OffscreenCanvas(src.width, src.height);
  if (scratch2.width !== src.width || scratch2.height !== src.height) {
    scratch2.width = src.width;
    scratch2.height = src.height;
  }
  const c = scratch2.getContext('2d') as OffscreenCanvasRenderingContext2D;
  c.globalAlpha = 1;
  c.globalCompositeOperation = 'copy';
  c.drawImage(src, 0, 0);
  if (t.mul) {
    c.globalCompositeOperation = 'multiply';
    c.fillStyle = css(t.mul);
    c.fillRect(0, 0, src.width, src.height);
  }
  if (t.add && (t.addA ?? 0) > 0) {
    c.globalCompositeOperation = 'screen';
    c.globalAlpha = clamp(t.addA ?? 0);
    c.fillStyle = css(t.add);
    c.fillRect(0, 0, src.width, src.height);
    c.globalAlpha = 1;
  }
  c.globalCompositeOperation = 'destination-in';
  c.drawImage(src, 0, 0);
  c.globalCompositeOperation = 'source-over';
  return scratch2;
}

// ---- shots as moving pictures (bx/video.py) --------------------------------------------------------------
/** A shot as drawn animation (bx/frames.py): art/clips/ID/0000.jpg ... one picture a frame, or
 *  0000.png with alpha when the shot is a layer of figures alone; and ID.json. */
export interface ClipMeta {id: string; n: number; t0: number; t1: number; ext?: 'jpg' | 'png'; sky?: boolean}
const CLIPS = import.meta.glob('../../art/clips/*.json', {eager: true, import: 'default'}) as
  Record<string, ClipMeta>;
export const clipMeta = (id: string): ClipMeta | undefined => CLIPS[`../../art/clips/${id}.json`];

// the pictures of clips are big and each is shown once: only the last few are kept
const frames = new Map<string, ImageBitmap>();
const KEEP_FRAMES = 14;
function frameOf(url: string, id: string): ImageBitmap | null {
  const have = frames.get(url);
  if (have) {
    frames.delete(url);
    frames.set(url, have); // most recently used last
    return have;
  }
  if (!waiting.has(url)) {
    waiting.set(url, fetch(url)
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.blob();
      })
      .then((b) => createImageBitmap(b, {colorSpaceConversion: 'none'}))
      .then((bm) => {
        frames.set(url, bm);
        while (frames.size > KEEP_FRAMES) {
          const [old, gone] = frames.entries().next().value as [string, ImageBitmap];
          gone.close();
          frames.delete(old);
        }
      }, () => {
        missing.add(id);
      })
      .finally(() => {
        waiting.delete(url);
      }));
  }
  return null;
}
const frameUrl = (id: string, k: number, ext = 'jpg'): string =>
  new URL(`../../art/clips/${id}/${String(k).padStart(4, '0')}.${ext}`, import.meta.url).href;

export interface ClipOpts {
  /** Where the picture's top-left corner goes and how wide it is drawn (0, 0, 1920: the frame). */
  x?: number;
  y?: number;
  w?: number;
  alpha?: number;
  filter?: string;
}

/** The picture of clip `id` at `t` seconds after the clip's start (it holds its first and last
 *  pictures outside its length). Draw it in F.screen() to fill the frame, or in a layer under a
 *  camera of its own (a slow push in). A clip that has not been made is a hatched frame. */
export function clip(F: Frame, id: string, t: number, o: ClipOpts = {}): void {
  const m = clipMeta(id);
  const w = o.w ?? W;
  const x = o.x ?? 0;
  const y = o.y ?? 0;
  if (!m) {
    missing.add(`clip ${id}`);
    hatch(F, `clip ${id}`, x, y, w, (w * H) / W);
    return;
  }
  const k = clamp(Math.floor(t * 30 + 1e-6), 0, m.n - 1);
  const im = frameOf(frameUrl(id, k, m.ext), `clip ${id} frame ${k}`);
  if (k + 1 < m.n) frameOf(frameUrl(id, k + 1, m.ext), `clip ${id} frame ${k + 1}`); // ahead of time
  if (!im) return;
  const c = F.ctx;
  c.save();
  if (o.alpha !== undefined) c.globalAlpha *= clamp(o.alpha);
  if (o.filter) c.filter = o.filter;
  c.drawImage(im, x, y, w, (w * H) / W);
  c.restore();
}

/** A shot made of one clip, or of several one after another (each knows its own span): the clip
 *  whose span holds the time is drawn; past the last one's end its last picture is held (the tail a
 *  dissolve or wipe into the next shot needs is part of the clip).
 *  `{t0: 50.97, draw: clipShot('vil_j')}`, and with code drawn over it:
 *  `(F) => { clipShot('vil_k_winter')(F); snow(F, {density: 0.8}); }`. */
export const clipShot = (...ids: string[]) => (F: Frame): void => {
  let id = ids[0];
  for (const k of ids) {
    const m = clipMeta(k);
    if (m && F.t >= m.t0) id = k;
  }
  const m = clipMeta(id);
  F.screen(() => clip(F, id, m ? F.t - m.t0 : 0));
};

let skyScratch: OffscreenCanvas | undefined;
/** Draws only into the open sky of the clip's picture at this moment, so that what is drawn (fireworks) bursts
 *  BEHIND the roofs, the trees and the people of the take, whatever they do. The masks
 *  (art/clips/ID/NNNN.sky.png) are made by `bx.flow pick` for a shot with "sky" in its script; a clip without
 *  them is drawn into unmasked. Call it in the layer the clip is drawn in at (0, 0), under the same camera;
 *  what `draw` puts down is laid over the picture as light (screen). */
export function inSky(F: Frame, id: string, draw: () => void): void {
  const m = clipMeta(id);
  if (!m || !m.sky) {
    draw();
    return;
  }
  const k = clamp(Math.floor((F.t - m.t0) * 30 + 1e-6), 0, m.n - 1);
  const mask = frameOf(frameUrl(id, k, 'sky.png'), `clip ${id} sky ${k}`);
  if (!mask) return;
  const real = F.ctx;
  const cw = real.canvas.width;
  const ch = real.canvas.height;
  if (!skyScratch || skyScratch.width !== cw || skyScratch.height !== ch) skyScratch = new OffscreenCanvas(cw, ch);
  const c = skyScratch.getContext('2d') as unknown as CanvasRenderingContext2D;
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.globalCompositeOperation = 'source-over';
  c.globalAlpha = 1;
  c.clearRect(0, 0, cw, ch);
  c.setTransform(real.getTransform());
  const hold = F as unknown as {ctx: CanvasRenderingContext2D};
  hold.ctx = c;
  try {
    draw();
  } finally {
    hold.ctx = real;
  }
  // the mask lies where the picture lies: under the same camera
  c.globalCompositeOperation = 'destination-in';
  c.drawImage(mask, 0, 0, W, H);
  c.setTransform(1, 0, 0, 1, 0, 0);
  real.save();
  real.setTransform(1, 0, 0, 1, 0, 0);
  real.globalCompositeOperation = 'screen';
  real.drawImage(skyScratch, 0, 0);
  real.restore();
}

/** A clip under a camera of its own: a push in or a drift made by code over a locked-off take (a
 *  camera move asked of the video model between two paintings that do not match comes back as a
 *  dissolve). Give the shot `"res"` in art/shots so that the picture stays sharp when enlarged. */
export function clipCam(F: Frame, id: string, cam: Cam): void {
  const m = clipMeta(id);
  F.cam = cam;
  F.layer(1, () => clip(F, id, m ? F.t - m.t0 : 0));
}

// ---- which drawing, when ------------------------------------------------------------------------------------
export const count = (id: string): number => meta(id)?.frames.length ?? 1;

/** The drawing of a cycle at `phase` (1 = the whole cycle once round). */
export const cyc = (id: string, phase: number): number => Math.floor(fract(phase) * count(id) + 1e-6) % count(id);

/** The drawing of an action played once through as u goes 0..1, each drawing held equally long. */
export const act = (id: string, u: number): number => Math.min(count(id) - 1, Math.floor(clamp(u) * count(id)));

/** The drawing set by keys [(time, drawing), ...]: each is held until the next key's time. */
export function hold(t: number, keys: ReadonlyArray<readonly [number, number]>): number {
  let k = keys[0][1];
  for (const [tt, d] of keys) if (t >= tt) k = d;
  return k;
}

/** The phase of a cycle that takes `beats` beats and starts on a beat (a walk: 2, a run: 1). */
export const beatPhase = (t: number, beats: number, offset = 0): number => (t - BEAT0) / (BEAT_S * beats) + offset;

/** Distance covered at time t by something whose speed follows keys [(time, speed), ...], linear
 *  between keys, held before the first and after the last. Zero at the first key's time. */
export function travel(t: number, keys: ReadonlyArray<readonly [number, number]>): number {
  let d = (Math.min(t, keys[0][0]) - keys[0][0]) * keys[0][1];
  for (let i = 0; i + 1 < keys.length; i++) {
    const [t0, v0] = keys[i];
    const [t1, v1] = keys[i + 1];
    if (t <= t0) break;
    const u = Math.min(t, t1) - t0;
    d += v0 * u + ((v1 - v0) * u * u) / (2 * (t1 - t0));
  }
  const last = keys[keys.length - 1];
  if (t > last[0]) d += (t - last[0]) * last[1];
  return d;
}

/** The speed (layer units a second) at which a walk or run cycle's planted foot stays where it is:
 *  each of the cycle's two steps covers about `step` of the standing height (0.42 a child's walk,
 *  0.85 a run). */
export const paceOf = (h: number, beats: number, step = 0.42): number => (2 * step * h) / (BEAT_S * beats);
