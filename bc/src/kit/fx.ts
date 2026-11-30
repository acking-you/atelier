/**
 * Manga devices and transitions, used sparingly (DESIGN.md): panels on paper, screentone, speed
 * lines, focus lines, flashes, wipes. All screen-space and pure functions of time.
 *
 *   // a stage's joys and pains as panels arriving on bar lines
 *   panels(F, [
 *     {rect: [140, 180, 900, 560], tIn: 78.64, from: 'left', draw: (G) => {...}},
 *     {rect: [940, 180, 1780, 560], tIn: 80.86, from: 'right', tone: 1, draw: (G) => {...}},
 *   ], {paper: 1});
 *
 * A panel's draw(G) gets its own Frame G whose 1920x1080 picture is cover-fitted into the panel
 * (so G.cam, G.layer and the whole kit work unchanged; choose a camera that puts the subject in
 * the panel's crop, see panelView). tone 0 is colour, 1 is screentone grey (pain).
 */
import {CX, CY, H, LB_BOT, LB_TOP, RGB, TAU, W, clamp, css, easeOut, easeOutBack, hex, lerp, rnd, smooth} from './core';
import {Frame} from './frame';

export const PAPER: RGB = hex('#F4EEE2');
export const INK: RGB = hex('#2A2430');

export type Rect = readonly [number, number, number, number];

export interface Panel {
  rect: Rect; // screen px of the 1920x1080 frame
  tIn: number; // the panel arrives (its motion ends about 0.45 s later)
  tOut?: number; // and leaves (slides on out the way it came), optional
  from?: 'left' | 'right' | 'top' | 'bottom' | 'pop' | 'fade';
  tone?: number; // 0 colour ... 1 screentone grey
  tilt?: number; // radians, a slight hand-placed angle
  border?: number; // ink width in px (default 5)
  draw: (G: Frame) => void;
}

/** The world rectangle a panel's Frame shows of its cover-fitted 1920x1080 picture, for a camera. */
export function panelView(rect: Rect): {scale: number; ox: number; oy: number} {
  const pw = rect[2] - rect[0];
  const ph = rect[3] - rect[1];
  const s = Math.max(pw / W, ph / H);
  return {scale: s, ox: rect[0] + (pw - W * s) / 2, oy: rect[1] + (ph - H * s) / 2};
}

function arrival(p: Panel, t: number): {u: number; dx: number; dy: number; a: number; s: number} {
  const dur = 0.45;
  let u = clamp((t - p.tIn) / dur);
  if (p.tOut !== undefined) u = Math.min(u, clamp((p.tOut + dur - t) / dur));
  const from = p.from ?? 'pop';
  const e = from === 'pop' ? easeOutBack(u, 1.2) : easeOut(u, 3);
  const far = 260;
  const dx = from === 'left' ? -far * (1 - e) : from === 'right' ? far * (1 - e) : 0;
  const dy = from === 'top' ? -far * (1 - e) : from === 'bottom' ? far * (1 - e) : 0;
  const s = from === 'pop' ? lerp(0.82, 1, e) : 1;
  return {u, dx, dy, a: from === 'fade' ? smooth(u) : clamp(u * 3), s};
}

/** Draw panels over the picture. paper (0..1) lays the paper page under them first. */
export function panels(F: Frame, list: Panel[], opts: {paper?: number; paperCol?: RGB} = {}): void {
  const t = F.t;
  const c = F.ctx;
  if ((opts.paper ?? 0) > 0) {
    F.screen(() => {
      c.fillStyle = css(opts.paperCol ?? PAPER, clamp(opts.paper ?? 0));
      c.fillRect(0, LB_TOP - 2, W, LB_BOT - LB_TOP + 4);
      paperTooth(F, clamp(opts.paper ?? 0));
    });
  }
  for (const p of list) {
    const m = arrival(p, t);
    if (m.u <= 0) continue;
    const [l, tp, r, b] = p.rect;
    const cx = (l + r) / 2;
    const cy = (tp + b) / 2;
    F.screen(() => {
      c.save();
      c.globalAlpha = m.a;
      c.translate(cx + m.dx, cy + m.dy);
      c.rotate(p.tilt ?? 0);
      c.scale(m.s, m.s);
      c.translate(-cx, -cy);
      // a soft drop shadow, then the panel's picture clipped to its rectangle
      c.fillStyle = 'rgba(30,20,30,0.22)';
      c.fillRect(l + 10, tp + 12, r - l, b - tp);
      c.save();
      c.beginPath();
      c.rect(l, tp, r - l, b - tp);
      c.clip();
      const tone = clamp(p.tone ?? 0);
      const v = panelView(p.rect);
      const drawInner = (cc: CanvasRenderingContext2D) => {
        cc.translate(v.ox, v.oy);
        cc.scale(v.scale, v.scale);
        const G = new Frame(cc, t, F.frameIndex);
        G.post.letterbox = 0;
        p.draw(G);
      };
      if (tone > 0) {
        layered(F, drawInner, `grayscale(${tone.toFixed(3)}) contrast(${(1 + 0.15 * tone).toFixed(3)})`);
        screentone(F, [l, tp, r, b], 0.22 * tone);
      } else {
        c.save();
        drawInner(c);
        c.restore();
      }
      c.restore();
      // a border of 0 draws none (canvas ignores a line width of 0 and keeps the last one)
      const bw = p.border ?? 5;
      if (bw > 0) {
        c.strokeStyle = css(INK);
        c.lineWidth = bw;
        c.lineJoin = 'miter';
        c.strokeRect(l, tp, r - l, b - tp);
      }
      c.restore();
    });
  }
}

/** Draw fn into a spare device-size layer (with the current transform) and composite it back
 *  through a CSS filter (grayscale for screentone panels, blur for memories). */
export function layered(F: Frame, fn: (c: CanvasRenderingContext2D) => void, filter: string): void {
  const c = F.ctx;
  const dev = c.canvas;
  const off = spareCanvas(dev.width, dev.height);
  const oc = off.getContext('2d') as unknown as CanvasRenderingContext2D;
  oc.setTransform(1, 0, 0, 1, 0, 0);
  oc.clearRect(0, 0, dev.width, dev.height);
  oc.setTransform(c.getTransform());
  oc.save();
  fn(oc);
  oc.restore();
  c.save();
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.filter = filter;
  c.drawImage(off as CanvasImageSource, 0, 0);
  c.restore();
  releaseCanvas(off);
}

/** Halftone dots over a screen rectangle (manga screentone), strength a (multiply). */
export function screentone(F: Frame, rect: Rect, a: number, cell = 7): void {
  if (a <= 0.003) return;
  const c = F.ctx;
  c.save();
  c.globalCompositeOperation = 'multiply';
  c.globalAlpha = clamp(a);
  c.fillStyle = tonePattern(c, cell);
  c.fillRect(rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1]);
  c.restore();
}

/** Speed lines: streaks across the frame along dir (+1 the picture flows right, -1 left), boiling on
 *  twos. amount 0..1. Screen space, drawn over the picture. */
export function speedLines(F: Frame, amount: number, dir = -1, seed = 7, col: RGB = [1, 1, 1]): void {
  if (amount <= 0.01) return;
  const c = F.ctx;
  const k = Math.floor(F.t * 15);
  F.screen(() => {
    c.save();
    c.globalCompositeOperation = 'screen';
    const n = Math.round(46 * amount);
    for (let i = 0; i < n; i++) {
      const y = LB_TOP + rnd(i * 31 + k, seed) * (LB_BOT - LB_TOP);
      const len = 160 + rnd(i * 17 + k, seed + 1) * 520;
      const x0 = rnd(i * 13 + k, seed + 2) * (W + len) - len;
      const w = 1 + rnd(i, seed + 3) * 2.6;
      const g = c.createLinearGradient(x0, 0, x0 + len, 0);
      const a = (0.18 + 0.4 * rnd(i * 7 + k, seed + 4)) * amount;
      g.addColorStop(dir > 0 ? 0 : 1, css(col, 0));
      g.addColorStop(dir > 0 ? 1 : 0, css(col, a));
      c.fillStyle = g;
      c.beginPath();
      c.moveTo(x0, y);
      c.lineTo(x0 + len, y - w / 2);
      c.lineTo(x0 + len, y + w / 2);
      c.closePath();
      c.fill();
    }
    c.restore();
  });
}

/** Focus lines 集中線: thin wedges from the frame's edge toward (fx, fy), a clear ellipse round it.
 *  amount 0..1. The pattern holds still (nothing flickers); boil > 0 redraws it that many times a
 *  second, the hand-drawn shimmer of a manga cel, for a beat that wants it. */
export function focusLines(F: Frame, amount: number, fx = CX, fy = CY, clear = 360, seed = 3, col: RGB = INK,
  boil = 0): void {
  if (amount <= 0.01) return;
  const c = F.ctx;
  const k = boil > 0 ? Math.floor(F.t * boil) : 0;
  F.screen(() => {
    c.save();
    c.beginPath();
    c.rect(0, LB_TOP, W, LB_BOT - LB_TOP);
    c.clip();
    c.fillStyle = css(col, 0.85 * clamp(amount));
    const n = 150;
    const R = 1500;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU + rnd(i + k * 101, seed) * 0.03;
      if (rnd(i * 3 + k, seed + 1) < 0.25) continue;
      const r0 = clear * (0.85 + 0.5 * rnd(i * 5 + k, seed + 2)) * (1 + 0.25 * Math.abs(Math.cos(a)));
      const w = (0.004 + 0.01 * rnd(i * 7 + k, seed + 3)) * clamp(amount * 1.4);
      c.beginPath();
      c.moveTo(fx + Math.cos(a) * r0, fy + Math.sin(a) * r0 * 0.62);
      c.lineTo(fx + Math.cos(a - w) * R, fy + Math.sin(a - w) * R);
      c.lineTo(fx + Math.cos(a + w) * R, fy + Math.sin(a + w) * R);
      c.closePath();
      c.fill();
    }
    c.restore();
  });
}

/** A flash of light over the whole picture (a camera flash, the white of a paper in the lens). */
export function flash(F: Frame, a: number, col: RGB = [1, 1, 1]): void {
  if (a <= 0.002) return;
  F.screen(() => {
    F.ctx.fillStyle = css(col, clamp(a));
    F.ctx.fillRect(0, 0, W, H);
  });
}

/** A wipe from picture A (already drawn) to picture B: B is drawn on top inside a moving edge.
 *  u 0..1; dir +1 reveals from the left edge toward the right; soft is the feather in px. */
export function wipe(F: Frame, u: number, drawB: (G: Frame) => void, dir = 1, soft = 60): void {
  if (u <= 0) return;
  const c = F.ctx;
  if (u >= 1) {
    drawB(F);
    return;
  }
  const edge = dir > 0 ? lerp(-soft, W + soft, u) : lerp(W + soft, -soft, u);
  F.sub((G) => drawB(G), F.t, {
    mask: (m) => {
      if (dir > 0) m.rect(-10, -10, edge + 10, H + 20);
      else m.rect(edge, -10, W - edge + 10, H + 20);
    },
  });
  void c;
}

/** The paper's tooth: a faint fibre texture over a paper page (static, part of the paper). */
function paperTooth(F: Frame, a: number): void {
  const c = F.ctx;
  c.save();
  c.globalCompositeOperation = 'multiply';
  c.globalAlpha = 0.5 * a;
  c.fillStyle = fibrePattern(c);
  c.fillRect(0, LB_TOP, W, LB_BOT - LB_TOP);
  c.restore();
}

// ---- patterns and spare canvases (made once per page) -------------------------------------------
const patterns = new Map<string, CanvasPattern>();

function tonePattern(c: CanvasRenderingContext2D, cell: number): CanvasPattern {
  const key = `tone${cell}`;
  let p = patterns.get(key);
  if (p) return p;
  const n = cell * 2;
  const cv = spareCanvas(n, n, false);
  const g = cv.getContext('2d') as unknown as CanvasRenderingContext2D;
  g.fillStyle = '#fff';
  g.fillRect(0, 0, n, n);
  g.fillStyle = '#000';
  for (const [x, y] of [[cell / 2, cell / 2], [cell * 1.5, cell * 1.5]]) {
    g.beginPath();
    g.arc(x, y, cell * 0.3, 0, TAU);
    g.fill();
  }
  p = c.createPattern(cv as CanvasImageSource, 'repeat') as CanvasPattern;
  p.setTransform(new DOMMatrix().rotateSelf(45));
  patterns.set(key, p);
  return p;
}

function fibrePattern(c: CanvasRenderingContext2D): CanvasPattern {
  let p = patterns.get('fibre');
  if (p) return p;
  const n = 256;
  const cv = spareCanvas(n, n, false);
  const g = cv.getContext('2d') as unknown as CanvasRenderingContext2D;
  const img = g.createImageData(n, n);
  for (let i = 0; i < n * n; i++) {
    const v = 236 + Math.floor(rnd(i, 991) * 20);
    img.data[i * 4] = v;
    img.data[i * 4 + 1] = v - 2;
    img.data[i * 4 + 2] = v - 6;
    img.data[i * 4 + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  g.strokeStyle = 'rgba(150,130,110,0.10)';
  for (let i = 0; i < 90; i++) {
    const x = rnd(i, 3) * n;
    const y = rnd(i, 4) * n;
    const a = rnd(i, 5) * TAU;
    const l = 6 + rnd(i, 6) * 18;
    g.lineWidth = 0.6 + rnd(i, 7);
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
    g.stroke();
  }
  p = c.createPattern(cv as CanvasImageSource, 'repeat') as CanvasPattern;
  patterns.set('fibre', p);
  return p;
}

const pool: Array<OffscreenCanvas | HTMLCanvasElement> = [];
function spareCanvas(w: number, h: number, pooled = true): OffscreenCanvas | HTMLCanvasElement {
  if (pooled) {
    for (let i = 0; i < pool.length; i++) {
      if (pool[i].width === w && pool[i].height === h) return pool.splice(i, 1)[0];
    }
  }
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(w, h);
  const el = document.createElement('canvas');
  el.width = w;
  el.height = h;
  return el;
}
function releaseCanvas(cv: OffscreenCanvas | HTMLCanvasElement): void {
  if (pool.length < 4) pool.push(cv);
}
