/**
 * world/clouds: painted clouds that drift.
 *
 *   clouds(F, {p: 0.06, kind: 'cumulus', n: 5, y0: 120, y1: 380, size: 1});   // a field of clouds
 *   clouds(F, {p: 0.03, kind: 'stratus', n: 6, y0: 300, y1: 460});             // long flat streaks
 *   clouds(F, {p: 0.02, kind: 'cirrus', n: 4, y0: -200, y1: 200});             // high wisps
 *   F.layer(0.06, () => cumulus(F, 900, 380, 720, 420, {seed: 3, tower: 1}));  // one, by hand
 *
 * y0, y1 bound the layer y (screen y at the rest camera) of the clouds' bases; the field repeats
 * every `period` layer units in x, so any pan sees clouds and never an edge.
 * Clouds drift with `speed` layer units per second (default from the wind), closed-form in F.t.
 * Colours come from F.light: tops lit by the key (warm when the sun is low), undersides in the
 * sky's shade, lit from below by the glow at dawn and dusk (`under`), pulled toward the horizon
 * colour as they near it. A cumulus is cached as a picture per seed, size, quantised colours and
 * resolution; only its position changes per frame.
 */
import type {Frame} from '../frame';
import {RGB, TAU, clamp, css, fbm, lerp, mix, mulberry32, rnd, shade} from '../core';
import {Ctx, ck, env, memo, res, texFill} from './common';
import {sunXY} from './sky';

export type CloudKind = 'cumulus' | 'stratus' | 'cirrus';

export interface CloudOpts {
  p?: number;
  kind?: CloudKind;
  n?: number; // clouds per period
  y0?: number; // base heights range (layer y)
  y1?: number;
  size?: number; // scale of the clouds (1: a cumulus ~ 600 wide)
  tower?: number; // 0 flat fair-weather ... 1 towering summer cumulus
  speed?: number; // drift, layer units per second (default: wind)
  period?: number;
  seed?: number;
  alpha?: number;
  under?: number; // light from below (0..1, default from the sun's height)
  dark?: number; // 0 white ... 1 grey rain clouds
}

interface CloudCols {
  lit: RGB;
  mid: RGB;
  shd: RGB;
  und: RGB;
}

/** The colours of a cloud at height y (layer) for this light. */
export function cloudCols(F: Frame, y: number, dark = 0): CloudCols {
  const L = F.light;
  const hor = env(F).hor;
  const low = clamp(1 - L.sunAlt / 220) * (1 - L.night);
  let lit = mix(mix(L.key, [1, 1, 1], 0.55), L.glow, low * 0.55);
  let shd = mix(mix(L.upper, L.horizon, 0.25), L.shade, 0.42);
  if (L.night > 0.5) {
    lit = mix(lit, mix(L.upper, L.sun, 0.2), L.night);
    shd = mix(shd, mix(L.zenith, L.upper, 0.6), L.night);
  }
  lit = mix(lit, shade(lit, -0.22, 0.4), dark);
  shd = mix(shd, shade(shd, -0.12, 0.5), dark);
  const und = mix(shd, mix(L.glow, L.horizon, 0.3), low * 0.85);
  // toward the horizon the haze takes them
  const hz = clamp(1 - (hor - y) / 700) * 0.35;
  const f = (c: RGB) => mix(c, L.horizon, hz);
  return {lit: f(lit), mid: f(mix(lit, shd, 0.45)), shd: f(shd), und: f(und)};
}

export interface CumulusOpts {
  seed?: number;
  tower?: number;
  under?: number;
  dark?: number;
  alpha?: number;
}

/** One cumulus with its base centred at (x, y) in the current layer, w wide, h tall at most. The
 *  whole cloud (with its soft edge) lies inside the w x h box; nothing is clipped. */
export function cumulus(F: Frame, x: number, y: number, w: number, h: number, o: CumulusOpts = {}): void {
  const c = F.ctx;
  const L = F.light;
  const seed = o.seed ?? 0;
  const tower = Math.round(clamp(o.tower ?? 0.5) * 10) / 10;
  const under = Math.round((o.under ?? clamp(1 - L.sunAlt / 200) * (1 - L.night)) * 10) / 10;
  const high = Math.round(clamp(L.sunAlt / 320) * 8) / 8;
  const cols = cloudCols(F, y, o.dark ?? 0);
  // the light's direction from this cloud: toward the sun's side; from above when the sun is high,
  // from below when it is low and under the cloud (dawn, dusk)
  const [sx, sy] = sunXY(F);
  const q4 = (v: number) => Math.round(clamp(v, -1, 1) * 4) / 4;
  const sideQ = q4((sx - x) / 900);
  const vertQ = q4(lerp((sy - (y - h * 0.5)) / 350, -1, high) * (1 - L.night));
  const front = Math.round(clamp(L.front) * 4) / 4;
  const r = res(F);
  const pad = Math.ceil(Math.max(24, Math.min(w, h) * 0.06));
  const key = 'cu5|' + seed + '|' + tower + '|' + w.toFixed(0) + '|' + h.toFixed(0) + '|' + sideQ + '|' + under +
    '|' + high + '|' + vertQ + front + '|' + ck(cols.lit) + ck(cols.mid) + ck(cols.shd) + ck(cols.und);
  const S = memo(key, w + pad * 2, h + pad * 2, r, (g) => {
    g.translate(pad, pad);
    paintCumulus(g, w, h, seed, tower, sideQ, vertQ, high, under, cols, r, front);
  });
  c.save();
  c.globalAlpha = o.alpha ?? 1;
  c.drawImage(S as CanvasImageSource, x - w / 2 - pad, y - h - pad, w + pad * 2, h + pad * 2);
  c.restore();
}

interface Lobe {
  x: number;
  y: number;
  r: number;
  k: number; // 0 the crown (lit most) ... 1 the base (in the cloud's own shade)
}

/** The lobes of a cumulus fitted inside w x h: a crown along an uneven dome, a body of overlapping
 *  lobes, a scalloped base row. Sizes and spacing come from a seeded sequence: never even. */
export function cloudLobes(w: number, h: number, seed: number, tower: number): Lobe[] {
  const R = mulberry32(seed * 7717 + 13);
  const out: Lobe[] = [];
  const peak = 0.32 + 0.36 * R();
  const sq = 1.6 + 2.4 * tower;
  const second = R() < 0.6 ? 0.15 + 0.7 * R() : -1; // a second, lower dome on many clouds
  const envH = (u: number): number => {
    const d = u < peak ? (peak - u) / peak : (u - peak) / (1 - peak);
    let e = Math.pow(clamp(1 - Math.pow(d, sq)), 0.55 + 0.25 * (1 - tower));
    if (second >= 0) e = Math.max(e, 0.62 * Math.exp(-Math.pow((u - second) / 0.16, 2)));
    return e * (0.82 + 0.36 * fbm(u * 3.3 + seed, seed + 5, 2));
  };
  const base = h;
  // the crown: lobes stepping along the top of the envelope
  let u = 0.03 + 0.03 * R();
  while (u < 0.97) {
    const e = envH(u);
    const rr = h * (0.1 + 0.12 * R()) * (0.45 + 0.75 * e) * (1 - 0.25 * tower);
    out.push({x: u * w, y: base - e * h + rr * 0.9, r: rr, k: 0});
    u += (rr * (0.75 + 0.55 * R())) / w;
  }
  // the body: filling lobes between crown and base, bigger in the middle
  const nb = 5 + Math.floor(R() * 4 + tower * 5);
  for (let i = 0; i < nb; i++) {
    const uu = 0.12 + 0.76 * R();
    const e = envH(uu);
    const rr = h * (0.11 + 0.1 * R()) * (0.5 + 0.6 * e);
    const top = base - e * h + rr * 1.3;
    const yy = lerp(top, base - rr * 0.7, R());
    out.push({x: uu * w, y: Math.min(yy, base - rr * 0.6), r: rr, k: clamp(0.25 + 0.6 * (yy - top) / Math.max(1, base - top))});
  }
  // the base: a row of small flattened scallops (soft, never a ruled cut)
  u = 0.1 + 0.05 * R();
  while (u < 0.9) {
    const rr = h * (0.06 + 0.06 * R()) * (0.5 + 0.6 * envH(u));
    out.push({x: u * w, y: base - rr * (0.75 + 0.35 * R()), r: rr, k: 1});
    u += (rr * (1 + 0.9 * R())) / w;
  }
  // fit everything inside the box (bottom-aligned, centred across)
  let x0 = 1e9;
  let x1 = -1e9;
  let y0 = 1e9;
  let y1 = -1e9;
  for (const l of out) {
    x0 = Math.min(x0, l.x - l.r);
    x1 = Math.max(x1, l.x + l.r);
    y0 = Math.min(y0, l.y - l.r);
    y1 = Math.max(y1, l.y + l.r);
  }
  const s = Math.min(w / (x1 - x0), h / (y1 - y0));
  const ox = (w - (x1 - x0) * s) / 2;
  const oy = h - (y1 - y0) * s;
  for (const l of out) {
    l.x = (l.x - x0) * s + ox;
    l.y = (l.y - y0) * s + oy;
    l.r *= s;
  }
  // far (higher) lobes first, so lower ones overlap them with their lit tops
  out.sort((a, b) => a.y - a.r * 0.3 - (b.y - b.r * 0.3));
  return out;
}

function paintCumulus(g: Ctx, w: number, h: number, seed: number, tower: number, side: number, vert: number,
  high: number, under: number, cols: CloudCols, r: number, front = 0.5): void {
  const lobes = cloudLobes(w, h, seed, tower);
  const edge = Math.max(1, Math.min(w, h) * 0.007);
  // the light's direction in the picture: from the sun's side, from above when it is high
  const fromBelow = clamp(vert);
  let lx = side * 0.7;
  let ly = vert * (1 - fromBelow * 0.7);
  const ln = Math.hypot(lx, ly) || 1;
  lx /= ln;
  ly /= ln;
  // the body under the crown, so the mass has no holes: a polygon through the crown's centres
  const crown = lobes.filter((l) => l.k === 0).sort((p, q) => p.x - q.x);
  const union = (off: number, k: number, kmax = 2) => {
    g.beginPath();
    if (crown.length > 1 && kmax >= 1) {
      // the body under the crown, shifted with the pass; its base corners sit well inside the
      // outer lobes, so no straight edge ever shows
      const dx = lx * h * 0.16 * off;
      const dy = ly * h * 0.16 * off;
      const xa = crown[0].x;
      const xb = crown[crown.length - 1].x;
      const yb = h - h * 0.1;
      g.moveTo(lerp(xa, xb, 0.18) + dx, yb + dy);
      g.lineTo(crown[0].x + crown[0].r * 0.5 + dx, crown[0].y + crown[0].r * 0.5 + dy);
      for (const l of crown) g.lineTo(l.x + dx, l.y + dy);
      const e = crown[crown.length - 1];
      g.lineTo(e.x - e.r * 0.5 + dx, e.y + e.r * 0.5 + dy);
      g.lineTo(lerp(xa, xb, 0.82) + dx, yb + dy);
      g.closePath();
      g.moveTo(w * 0.86 + dx, h * 0.72 + dy);
      g.ellipse(w * 0.5 + dx, h * 0.72 + dy, w * 0.36 * k, h * 0.2 * k, 0, 0, TAU);
    }
    for (const l of lobes) {
      if (l.k > kmax) continue;
      const x = l.x + lx * l.r * off;
      const y = l.y + ly * l.r * off;
      g.moveTo(x + l.r * k, y);
      g.arc(x, y, l.r * k, 0, TAU);
    }
  };
  const blur = (px: number) => {
    g.filter = 'blur(' + (px * r).toFixed(1) + 'px)';
  };
  // 1. the silhouette in the shade colour, soft-edged; nothing reaches the cache's border
  blur(edge);
  union(0, 1);
  g.fillStyle = css(cols.shd);
  g.fill();
  g.globalCompositeOperation = 'source-atop';
  // 2. the half tone: every lobe a little toward the light (a crescent of shade stays under each)
  blur(edge * 2);
  union(0.14, 0.97);
  g.fillStyle = css(mix(mix(cols.mid, cols.shd, 0.25), cols.shd, fromBelow * 0.5));
  g.fill();
  const litC = mix(cols.lit, mix(cols.und, cols.lit, 0.35), fromBelow * 0.75);
  g.globalAlpha = 1 - fromBelow;
  // 3. the lit caps: upper lobes further toward the light, smaller; the brightest at the crown
  blur(edge * 2.5);
  // lit from in front (the sun behind the camera), more of each lobe faces the light
  union(lerp(0.34, 0.14, front), lerp(0.8, 0.92, front), 0.7 + 0.3 * front);
  g.fillStyle = css(mix(litC, cols.mid, 0.25));
  g.fill();
  blur(edge * 3);
  g.beginPath();
  for (const l of lobes) {
    if (l.k > 0.35 + 0.65 * fromBelow) continue;
    const x = l.x + lx * l.r * lerp(0.5, 0.3, front);
    const y = l.y + ly * l.r * lerp(0.5, 0.3, front);
    const rr = l.r * lerp(0.6, 0.72, front);
    g.moveTo(x + rr, y);
    g.arc(x, y, rr, 0, TAU);
  }
  g.fillStyle = css(litC);
  g.fill();
  g.filter = 'none';
  g.globalAlpha = 1;
  // 4. the mass shades toward its base and its far side
  const vg = g.createLinearGradient(0, h * 0.25, 0, h);
  vg.addColorStop(0, css(cols.shd, 0));
  vg.addColorStop(0.65, css(cols.shd, (0.16 + 0.16 * high) * (1 - fromBelow) * (1 - 0.4 * front)));
  vg.addColorStop(1, css(cols.shd, (0.5 + 0.2 * high) * (1 - fromBelow)));
  g.fillStyle = vg;
  g.fillRect(0, 0, w, h);
  if (Math.abs(side) > 0.1) {
    const hg = g.createLinearGradient(side > 0 ? w : 0, 0, side > 0 ? 0 : w, 0);
    hg.addColorStop(0, css(cols.shd, 0));
    hg.addColorStop(1, css(cols.shd, 0.28 * Math.abs(side)));
    g.fillStyle = hg;
    g.fillRect(0, 0, w, h);
  }
  // 5. the underside lit from below by a low sun (dawn, dusk): warm at the base
  if (fromBelow > 0.05) {
    // lit from below, the tops turn toward the cool sky
    const tg = g.createLinearGradient(0, 0, 0, h * 0.7);
    tg.addColorStop(0, css(cols.shd, 0.55 * fromBelow));
    tg.addColorStop(1, css(cols.shd, 0));
    g.fillStyle = tg;
    g.fillRect(0, 0, w, h);
  }
  if (under > 0.02) {
    const ug = g.createLinearGradient(0, h, 0, h * lerp(0.4, 0.05, fromBelow));
    ug.addColorStop(0, css(mix(cols.und, cols.lit, 0.2 * fromBelow), 0.9 * under));
    ug.addColorStop(0.4, css(cols.und, (0.45 + 0.3 * fromBelow) * under));
    ug.addColorStop(1, css(cols.und, 0));
    g.fillStyle = ug;
    g.fillRect(0, 0, w, h);
  }
  // 6. a brushed paint texture inside (not on the soft edge)
  g.globalCompositeOperation = 'source-over';
  g.save();
  union(0, 0.85);
  g.clip();
  union(0, 0.85);
  texFill(g, 0.16);
  g.restore();
}

/** A long flat streak of cloud centred at (x, y), w by h (layer units). */
export function stratus(F: Frame, x: number, y: number, w: number, h: number, seed = 0, alpha = 1, dark = 0): void {
  const c = F.ctx;
  const cols = cloudCols(F, y, dark);
  const r = res(F);
  const key = `st|${seed}|${w.toFixed(0)}|${h.toFixed(0)}|${ck(cols.lit)}${ck(cols.und)}${ck(cols.shd)}`;
  const pad = h;
  const S = memo(key, w + pad * 2, h * 3, r, (g) => {
    g.translate(pad, h);
    const R = mulberry32(seed * 131 + 5);
    g.filter = `blur(${(h * 0.18).toFixed(1)}px)`;
    const n = 5 + Math.floor(R() * 4);
    for (let i = 0; i < n; i++) {
      const u = R();
      const ww = w * (0.25 + 0.45 * R());
      const cx = (w - ww) * u + ww / 2;
      const cy = h * (0.3 + 0.5 * R());
      const hh = h * (0.25 + 0.3 * R());
      const gr = g.createLinearGradient(0, cy - hh, 0, cy + hh);
      gr.addColorStop(0, css(cols.lit, 0.95));
      gr.addColorStop(0.55, css(mix(cols.lit, cols.und, 0.5), 0.9));
      gr.addColorStop(1, css(cols.und, 0.85));
      g.fillStyle = gr;
      g.beginPath();
      g.ellipse(cx, cy, ww / 2, hh, 0, 0, TAU);
      g.fill();
    }
    g.filter = 'none';
  });
  c.save();
  c.globalAlpha = alpha;
  c.drawImage(S as CanvasImageSource, x - w / 2 - pad, y - h * 1.5, w + pad * 2, h * 3);
  c.restore();
}

/** High thin wisps: brushed strokes combed by the wind, centred at (x, y). */
export function cirrus(F: Frame, x: number, y: number, w: number, seed = 0, alpha = 1): void {
  const c = F.ctx;
  const cols = cloudCols(F, y);
  const r = res(F);
  const h = w * 0.35;
  const key = `ci|${seed}|${w.toFixed(0)}|${ck(cols.lit)}${ck(cols.und)}`;
  const S = memo(key, w, h, r, (g) => {
    const R = mulberry32(seed * 977 + 1);
    g.lineCap = 'round';
    g.filter = 'blur(1.5px)';
    const n = 9 + Math.floor(R() * 6);
    for (let i = 0; i < n; i++) {
      const x0 = w * R() * 0.6;
      const len = w * (0.25 + 0.4 * R());
      const y0 = h * (0.2 + 0.6 * R());
      const bend = h * (R() - 0.3) * 0.5;
      g.strokeStyle = css(mix(cols.lit, cols.und, R() * 0.6), 0.35 + 0.4 * R());
      g.lineWidth = 2 + 6 * R();
      g.beginPath();
      g.moveTo(x0, y0);
      g.quadraticCurveTo(x0 + len * 0.5, y0 - bend, x0 + len, y0 + bend * 0.4);
      g.stroke();
    }
    g.filter = 'none';
  });
  c.save();
  c.globalAlpha = alpha;
  c.drawImage(S as CanvasImageSource, x - w / 2, y - h / 2, w, h);
  c.restore();
}

/** A field of clouds over the whole view, drifting; see the header. */
export function clouds(F: Frame, o: CloudOpts = {}): void {
  const p = o.p ?? 0.06;
  const kind = o.kind ?? 'cumulus';
  const E = env(F);
  const size = o.size ?? 1;
  const period = o.period ?? 3200 * size;
  const n = o.n ?? 4;
  const y0 = o.y0 ?? E.hor - 380;
  const y1 = o.y1 ?? E.hor - 120;
  const seed = o.seed ?? 1;
  const speed = o.speed ?? E.wind * E.windDir * 14;
  F.layer(p, () => {
    const [l, , r] = F.view(p, 200);
    const items: Array<[number, () => void]> = [];
    for (let i = 0; i < n; i++) {
      const s = seed * 1000 + i;
      const base = ((i + 0.5 + 0.7 * (rnd(s, 1) - 0.5)) / n) * period + F.t * speed * (0.8 + 0.4 * rnd(s, 2));
      const yy = y0 + (y1 - y0) * rnd(s, 3);
      const depthScale = 1 - 0.45 * clamp((yy - y0) / Math.max(1, y1 - y0)) * (kind === 'cumulus' ? 0.6 : 0);
      const ww = size * depthScale * (kind === 'cumulus' ? 420 + 520 * rnd(s, 4) : kind === 'stratus' ?
        700 + 900 * rnd(s, 4) : 500 + 600 * rnd(s, 4));
      const k0 = Math.floor((l - ww - base) / period);
      for (let k = k0; base + k * period - ww < r; k++) {
        const xx = base + k * period;
        if (xx + ww < l) continue;
        const id = (s * 31 + k * 7) & 0xffff;
        const sd = (seed * 53 + i * 17 + ((k % 3) + 3) % 3) % 997;
        void id;
        if (kind === 'cumulus') {
          const hh = ww * (0.3 + 0.5 * (o.tower ?? 0.4) + 0.1 * rnd(s, 5));
          items.push([yy, () => cumulus(F, xx, yy, ww, hh, {seed: sd, tower: o.tower, under: o.under,
            dark: o.dark, alpha: o.alpha})]);
        } else if (kind === 'stratus') {
          items.push([yy, () => stratus(F, xx, yy, ww, ww * (0.05 + 0.04 * rnd(s, 6)), sd, o.alpha ?? 1, o.dark ?? 0)]);
        } else {
          items.push([yy, () => cirrus(F, xx, yy, ww, sd, (o.alpha ?? 1) * 0.8)]);
        }
      }
    }
    // higher (farther up) first, so lower clouds overlap them
    items.sort((a, b) => a[0] - b[0]);
    for (const [, fn] of items) fn();
  });
}
