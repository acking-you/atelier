/**
 * world/land: the shape of the land, far to near.
 *
 *   world(F, {hor: 520, g: 380, season: 'summer'});
 *   range(F, 0.12, {height: 220, seed: 1, col: hex('#6C7FA0')});   // far mountains, own layer
 *   range(F, 0.2, {height: 150, seed: 2, rough: 0.7});
 *   hills(F, 0.4, {height: 120, seed: 3});                        // rounded green hills
 *   ground(F, 0.25, 6);                                           // the ground plane, p 0.25 .. 6
 *   path(F, [[700, 0.3], [820, 0.6], [960, 1.4]], 90);            // a dirt path, X per depth
 *   ditch(F, 0.9, 1.1);                                           // a water ditch across the view
 *   const chimneys = village(F, 0.32, {seed: 2, x0: 200, x1: 1300}); // roofs among trees, in the haze
 *
 * range() and hills() draw inside their own F.layer(p); their foot sits on the ground at groundY(p)
 * (so they meet the paddies of that depth), they cover the whole view in x (closed-form ridge lines
 * from fbm of the layer x, so any pan continues them) and fill down past the bottom of the view.
 * Colour: `col` is the material (bluish rock far, green near); F.tone adds the light and the haze.
 * The side facing the sun takes the key, slopes away take the shade, and a mist band lies at the
 * foot (`mist`, 0..1). ground(), path() and ditch() span many depths and draw in screen pixels
 * through the ground plane (common.ts), so they converge correctly under any pan or zoom.
 * village() stands a cluster of houses (white walls, grey tile roofs with lifted ridge ends, a few
 * chimneys) among round trees on the ground at parallax p: far off it melts into the haze, at
 * night its windows glow (`lit`), and it returns the chimney tops for weather's smoke().
 */
import type {Frame} from '../frame';
import {H, RGB, W, clamp, css, fbm, hex, lerp, mix, rnd, rsym, shade} from '../core';
import {Ctx, bySeason, env, gdepth, gpt, groundY, gsy, texFill} from './common';
import {sunPos} from './sky';

export interface RangeOpts {
  height?: number; // tallest peaks above the foot, layer units
  seed?: number;
  col?: RGB; // material colour (default: blue-grey rock under season green)
  rough?: number; // 0 rounded ... 1 jagged
  scale?: number; // horizontal size of the forms (1: peaks ~ 700 apart)
  mist?: number; // mist at the foot
  lit?: number; // how lit the sun side is (0..1)
  rim?: number; // rim light on the ridge (backlit scenes)
  base?: number; // extra drop of the foot below groundY(p), layer units
}

/** The ridge height (layer units above the foot) at layer x. */
export function ridgeH(x: number, o: RangeOpts): number {
  const s = o.scale ?? 1;
  const seed = o.seed ?? 0;
  const rough = o.rough ?? 0.5;
  const big = fbm(x / (900 * s), seed, 3);
  const mid = fbm(x / (260 * s), seed + 7, 3);
  const fine = fbm(x / (70 * s), seed + 13, 2);
  const pk = Math.pow(clamp((big - 0.25) / 0.6), 1.3);
  const v = 0.18 + 0.62 * pk + (mid - 0.5) * 0.35 * (0.4 + rough) + (fine - 0.5) * 0.12 * rough;
  return (o.height ?? 200) * clamp(v, 0.04, 1.1);
}

function defaultRock(F: Frame, p: number): RGB {
  const green = bySeason(env(F).season, [hex('#6E9A6A'), hex('#4F7F52'), hex('#8E8A5A'), hex('#8E9AA6')]);
  return mix(green, hex('#5E6F92'), clamp(1 - (p - 0.1) / 0.35));
}

/** A mountain range at parallax p over the whole view. */
export function range(F: Frame, p: number, o: RangeOpts = {}): void {
  F.layer(p, () => {
    const c = F.ctx;
    const L = F.light;
    const [l, t, r, b] = F.view(p, 120);
    const foot = groundY(F, p) + (o.base ?? 0);
    const step = Math.max(6, (r - l) / 260);
    const mat = o.col ?? defaultRock(F, p);
    const xs: number[] = [];
    const ys: number[] = [];
    for (let x = Math.floor(l / step) * step; x <= r + step; x += step) {
      xs.push(x);
      ys.push(foot - ridgeH(x, o));
    }
    const n = xs.length;
    const bottom = Math.max(b, foot + 40);
    const outline = () => {
      c.beginPath();
      c.moveTo(xs[0], bottom);
      for (let i = 0; i < n; i++) c.lineTo(xs[i], ys[i]);
      c.lineTo(xs[n - 1], bottom);
      c.closePath();
    };
    const hTop = foot - (o.height ?? 200);
    // body: lit at the top, into the haze at the foot
    const lit = o.lit ?? 0.55;
    const top = F.tone(mat, p, lit);
    const low = mix(F.tone(shade(mat, -0.03), p, lit * 0.6), L.fog, 0.35);
    const g = c.createLinearGradient(0, hTop, 0, foot);
    g.addColorStop(0, css(top));
    g.addColorStop(1, css(low));
    outline();
    c.fillStyle = g;
    c.fill();
    // facets: the slopes turned away from the sun, a darker wash, soft edged
    c.save();
    outline();
    c.clip();
    const sunR = L.sunX >= 0.5 ? 1 : -1;
    const away = F.tone(mat, p, 0.05);
    // the facets fade out toward the foot: run down into the mist they showed as streaks
    const fa = 0.55 * (1 - L.night * 0.5);
    const fg = c.createLinearGradient(0, hTop, 0, foot);
    fg.addColorStop(0, css(away, fa));
    fg.addColorStop(0.45, css(away, fa * 0.85));
    fg.addColorStop(0.85, css(away, 0));
    c.fillStyle = fg;
    c.filter = `blur(${Math.max(1, 3 * F.px(p)).toFixed(1)}px)`;
    c.beginPath();
    let open = false;
    for (let i = 1; i < n - 1; i++) {
      const slope = (ys[i + 1] - ys[i - 1]) * sunR; // > 0: the ground falls toward the sun ... lit
      const shaded = slope < -step * 0.08;
      if (shaded && !open) {
        c.moveTo(xs[i], ys[i]);
        open = true;
      }
      if (open) c.lineTo(xs[i], ys[i]);
      if (open && (!shaded || i === n - 2)) {
        // close the facet down along a spur that leans away from the light
        const d = (ys[i] - hTop) * 0.9 + 30;
        c.lineTo(xs[i] - sunR * d * 0.35, ys[i] + d);
        c.lineTo(xs[i] - sunR * d * 0.8, foot + 20);
        c.closePath();
        open = false;
      }
    }
    c.fill();
    c.filter = 'none';
    // texture and the mist at the foot
    outline();
    texFill(c, 0.25);
    const mist = o.mist ?? 0.5;
    if (mist > 0) {
      const mh = (o.height ?? 200) * 0.7;
      // one gradient down to the bottom: two overlapping fills left a bright seam at the foot
      const mg = c.createLinearGradient(0, foot - mh, 0, bottom);
      mg.addColorStop(0, css(L.fog, 0));
      mg.addColorStop(mh / (bottom - foot + mh), css(L.fog, 0.85 * mist));
      mg.addColorStop(1, css(L.fog, 0.85 * mist));
      c.fillStyle = mg;
      c.fillRect(l, foot - mh, r - l, bottom - foot + mh);
    }
    c.restore();
    // rim on the ridge line when backlit
    const rim = (o.rim ?? L.rimA * (1 - L.front)) * (1 - F.fogw(p) * 0.6);
    if (rim > 0.05) {
      c.save();
      c.beginPath();
      for (let i = 0; i < n; i++) (i ? c.lineTo(xs[i], ys[i]) : c.moveTo(xs[i], ys[i]));
      c.strokeStyle = css(mix(L.rim, L.glow, 0.3), rim * 0.55);
      c.lineWidth = 1.6 / F.px(p);
      c.filter = 'blur(0.6px)';
      c.stroke();
      c.restore();
    }
    void t;
    void W;
  });
}

export interface HillOpts extends RangeOpts {
  trees?: number; // dots of far trees on the hills (0..1)
}

/** Rounded hills at parallax p: a softer range with a grassy colour and dabs of trees. */
export function hills(F: Frame, p: number, o: HillOpts = {}): void {
  const mat = o.col ?? bySeason(env(F).season, [hex('#86B46A'), hex('#5E9650'), hex('#B6A25C'), hex('#A6AEB0')]);
  range(F, p, {rough: 0.15, scale: 1.6, mist: 0.25, lit: 0.75, ...o, col: mat});
  const trees = o.trees ?? 0.6;
  if (trees <= 0) return;
  F.layer(p, () => {
    const c = F.ctx;
    const [l, , r] = F.view(p, 60);
    const foot = groundY(F, p) + (o.base ?? 0);
    const dark = F.tone(shade(mat, -0.12, 1.05), p, 0.35);
    const lit = F.tone(shade(mat, -0.03, 1.05), p, 0.85);
    const cell = 26;
    for (let i = Math.floor(l / cell); i * cell < r; i++) {
      if (rnd(i, (o.seed ?? 0) + 77) > trees * 0.55) continue;
      // clumps: denser where a slow noise says so (never evenly spaced)
      if (fbm(i * 0.08, (o.seed ?? 0) + 5, 2) < 0.45) continue;
      const x = (i + rnd(i, 3)) * cell;
      const hy = foot - ridgeH(x, {rough: 0.15, scale: 1.6, ...o});
      const y = lerp(hy + 8, foot, Math.pow(rnd(i, 4), 1.6) * 0.7);
      const rr = (7 + 9 * rnd(i, 5)) * (0.7 + 0.6 * (y - hy) / Math.max(1, foot - hy));
      c.fillStyle = css(dark);
      c.beginPath();
      c.ellipse(x, y - rr * 0.6, rr, rr * 0.85, 0, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = css(lit, 0.8);
      c.beginPath();
      const sx = F.light.sunX >= 0.5 ? 1 : -1;
      c.ellipse(x + sx * rr * 0.25, y - rr * 0.85, rr * 0.6, rr * 0.5, 0, 0, Math.PI * 2);
      c.fill();
    }
  });
}

export interface GroundOpts {
  col?: RGB | ((p: number) => RGB); // material at a depth
  lit?: number;
}

/** The ground plane from depth p0 to p1 (and beyond the bottom of the frame), in screen pixels.
 *  Its colour at each depth goes through F.tone, so far ground melts into the haze. */
export function ground(F: Frame, p0: number, p1 = 8, o: GroundOpts = {}): void {
  const mat = o.col ?? bySeason(env(F).season, [hex('#86AE5E'), hex('#5F9244'), hex('#B49A52'), hex('#C9CED2')]);
  const at = typeof mat === 'function' ? mat : () => mat;
  F.screen(() => {
    const c = F.ctx;
    const y0 = gsy(F, p0);
    const y1 = Math.min(H + 2, gsy(F, p1));
    if (y1 <= y0 || y0 > H) return;
    const g = c.createLinearGradient(0, y0, 0, y1);
    for (let i = 0; i <= 10; i++) {
      const u = i / 10;
      const y = lerp(y0, y1, u);
      const p = gdepth(F, Math.max(y, y0 + 0.5)) ?? p0;
      g.addColorStop(u, css(F.tone(at(p), p, o.lit ?? 0.65)));
    }
    c.fillStyle = g;
    c.fillRect(-2, y0, W + 4, y1 - y0 + 1);
    c.beginPath();
    c.rect(-2, y0, W + 4, y1 - y0 + 1);
    texFill(c, 0.18);
  });
}

/** Screen outline of a strip on the ground: centre X(p) (road units) at depths, width w (road
 *  units), from the first depth to the last. */
export function stripPath(F: Frame, c: Ctx, P: ReadonlyArray<readonly [number, number]>, w: number | ((p: number) => number),
  seed = 0, wob = 0.08): void {
  const L: [number, number][] = [];
  const R: [number, number][] = [];
  const wf = typeof w === 'function' ? w : () => w;
  for (let k = 0; k < P.length - 1; k++) {
    const [xa, pa] = P[k];
    const [xb, pb] = P[k + 1];
    const n = 10;
    for (let j = 0; j <= n; j++) {
      if (j === n && k < P.length - 2) continue;
      const u = j / n;
      // interpolate in 1 / p (straight lines on the ground stay straight on screen)
      const ip = lerp(1 / pa, 1 / pb, u);
      const p = 1 / ip;
      const x = lerp(xa, xb, smoothu(u));
      const ww = wf(p) * (1 + wob * (fbm(p * 9, seed, 2) - 0.5) * 2);
      L.push(gpt(F, x - ww / 2, p));
      R.push(gpt(F, x + ww / 2, p));
    }
  }
  c.beginPath();
  c.moveTo(L[0][0], L[0][1]);
  for (const q of L) c.lineTo(q[0], q[1]);
  for (let i = R.length - 1; i >= 0; i--) c.lineTo(R[i][0], R[i][1]);
  c.closePath();
}

const smoothu = (u: number) => u;

export interface PathOpts {
  col?: RGB;
  seed?: number;
  edge?: RGB; // grass edge colour
}

/** A dirt path on the ground through [X, depth] points, w road units wide. */
export function path(F: Frame, P: ReadonlyArray<readonly [number, number]>, w: number, o: PathOpts = {}): void {
  const mat = o.col ?? bySeason(env(F).season, [hex('#B49A78'), hex('#BFA078'), hex('#C2A47A'), hex('#B8B4AE')]);
  F.screen(() => {
    const c = F.ctx;
    const pn = P[0][1];
    const pf = P[P.length - 1][1];
    const yA = gsy(F, Math.min(pn, pf));
    const yB = gsy(F, Math.max(pn, pf));
    const g = c.createLinearGradient(0, yA, 0, yB);
    g.addColorStop(0, css(F.tone(mat, Math.min(pn, pf), 0.7)));
    g.addColorStop(1, css(F.tone(mat, Math.min(1, Math.max(pn, pf)), 0.7)));
    stripPath(F, c, P, w * 1.25, o.seed ?? 0, 0.15);
    c.fillStyle = css(F.tone(o.edge ?? shade(mat, -0.1, 0.8), Math.min(pn, pf), 0.4), 0.5);
    c.fill();
    stripPath(F, c, P, w, o.seed ?? 0, 0.1);
    c.fillStyle = g;
    c.fill();
    texFill(c, 0.3);
  });
}

/** An irrigation ditch across the view between depths pa (far bank) and pb (near bank): a band of
 *  water reflecting the sky, with dark banks. */
export function ditch(F: Frame, pa: number, pb: number, o: {seed?: number} = {}): void {
  F.screen(() => {
    const c = F.ctx;
    const L = F.light;
    const ya = gsy(F, pa);
    const yb = gsy(F, pb);
    const n = 48;
    const edge = (yy: number, s: number) => {
      const pts: [number, number][] = [];
      for (let i = 0; i <= n; i++) {
        const x = (i / n) * (W + 80) - 40;
        pts.push([x, yy + (fbm(x / 140, (o.seed ?? 0) + s, 2) - 0.5) * (yb - ya) * 0.35]);
      }
      return pts;
    };
    const top = edge(ya, 1);
    const bot = edge(yb, 2);
    c.beginPath();
    top.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])));
    for (let i = bot.length - 1; i >= 0; i--) c.lineTo(bot[i][0], bot[i][1]);
    c.closePath();
    const bank = F.tone(hex('#5A4A3A'), (pa + pb) / 2, 0.3);
    c.fillStyle = css(bank);
    c.fill();
    // the water: a narrower band inside, the sky's upper colour mirrored
    c.beginPath();
    top.forEach((q, i) => {
      const y = lerp(q[1], bot[i][1], 0.35);
      return i ? c.lineTo(q[0], y) : c.moveTo(q[0], y);
    });
    for (let i = bot.length - 1; i >= 0; i--) c.lineTo(bot[i][0], lerp(top[i][1], bot[i][1], 0.85));
    c.closePath();
    const wg = c.createLinearGradient(0, ya, 0, yb);
    wg.addColorStop(0, css(mix(L.upper, L.horizon, 0.3)));
    wg.addColorStop(1, css(mix(L.horizon, L.zenith, 0.25)));
    c.fillStyle = wg;
    c.fill();
    // glints that travel along the water
    c.save();
    c.clip();
    for (let i = 0; i < 18; i++) {
      const x = ((rnd(i, 11) * W + F.t * 24 * (0.5 + rnd(i, 12))) % (W + 200)) - 100;
      const y = lerp(ya, yb, 0.45 + 0.35 * rnd(i, 13));
      const a = 0.25 + 0.4 * Math.max(0, Math.sin(F.t * 2.1 + i * 2.3));
      c.fillStyle = css(mix(L.sun, L.horizon, 0.3), a);
      c.fillRect(x, y, 10 + 30 * rnd(i, 14), 1.4);
    }
    c.restore();
  });
}

export interface VillageOpts {
  seed?: number;
  x0?: number; // layer x range of the cluster (default the whole view)
  x1?: number;
  size?: number; // house size in road units (1: a house ~ 160 wide)
  density?: number; // 0..1
  trees?: number; // 0..1 round trees among the houses
  lit?: number; // 0..1 windows lit (default from the light's night)
  y?: number; // layer y of the ground (default groundY(p))
}

/** A village at parallax p: houses and trees closed-form in x; returns chimney tops (layer units). */
export function village(F: Frame, p: number, o: VillageOpts = {}): Array<[number, number]> {
  const tops: Array<[number, number]> = [];
  F.layer(p, () => {
    const c = F.ctx;
    const L = F.light;
    const [l, , r] = F.view(p, 200);
    const x0 = Math.max(l, o.x0 ?? -1e9);
    const x1 = Math.min(r, o.x1 ?? 1e9);
    if (x1 <= x0) return;
    const seed = o.seed ?? 0;
    const sz = (o.size ?? 1) * p;
    const yG = o.y ?? groundY(F, p);
    const cell = 95 * sz;
    const lit = o.lit ?? clamp((L.night - 0.3) / 0.5);
    const [sx] = sunPos(F);
    const treeC = bySeason(env(F).season, [hex('#7DAA58'), hex('#4F7E44'), hex('#8E8446'), hex('#7A7A6A')]);
    const midX = F.lcam(p).toWorld(960, 540)[0];
    const items: Array<[number, () => void]> = [];
    for (let i = Math.floor(x0 / cell) - 2; i * cell < x1 + cell * 2; i++) {
      const id = i * 31 + seed * 977;
      // clusters: a slow noise gathers the houses into hamlets with fields between
      const gather = fbm(i * 0.11, seed + 1, 2);
      const x = (i + rnd(id, 1)) * cell;
      if (x < x0 - cell * 2 || x > x1 + cell * 2) continue;
      const row = rnd(id, 2) < 0.4 ? 1 : 0; // a house in the row behind
      const y = yG - row * sz * (10 + 14 * rnd(id, 3));
      if (rnd(id, 4) < (o.trees ?? 0.6) * (0.5 + gather)) {
        const tx = x + rsym(id, 5) * cell * 0.8;
        const tr = sz * (22 + 34 * rnd(id, 6));
        const ty = y - sz * 6 * rnd(id, 7);
        items.push([ty - 40 - row * 5, () => {
          const tc = F.tone(treeC, p, 0.5);
          const lx = sx > tx ? 1 : -1;
          c.fillStyle = css(shade(tc, -0.03));
          c.beginPath();
          c.ellipse(tx, ty - tr * 1.05, tr, tr * 0.95, 0, 0, Math.PI * 2);
          c.ellipse(tx - lx * tr * 0.6, ty - tr * 0.75, tr * 0.7, tr * 0.65, 0, 0, Math.PI * 2);
          c.fill();
          c.fillStyle = css(F.tone(shade(treeC, 0.05), p, 0.9), 0.8);
          c.beginPath();
          c.ellipse(tx + lx * tr * 0.25, ty - tr * 1.3, tr * 0.6, tr * 0.5, 0, 0, Math.PI * 2);
          c.fill();
        }]);
      }
      if (rnd(id, 8) > (o.density ?? 0.75) * clamp(gather * 2.2 - 0.45)) continue;
      const kind = rnd(id, 9); // < 0.6 a tiled two-slope roof, < 0.85 a flat roof, else gable to the front
      const floors = kind < 0.6 ? (rnd(id, 10) < 0.5 ? 1 : 2) : 2 + (rnd(id, 10) < 0.3 ? 1 : 0);
      const w = sz * (70 + 110 * rnd(id, 11)) * (kind >= 0.85 ? 0.7 : 1);
      const wh = sz * floors * (30 + 6 * rnd(id, 12));
      const rh = sz * (20 + 14 * rnd(id, 13));
      const wall = mix(hex('#EEE7DA'), hex('#D9CDB8'), rnd(id, 14) * 0.6);
      const roof = mix(hex('#626873'), hex('#7A6E66'), rnd(id, 15) * 0.5);
      const seeR = x > midX;
      const houseLit = rnd(id, 16) < 0.55;
      items.push([y, () => {
        const x0h = x - w / 2;
        const front = F.tone(wall, p, clamp(0.35 + 0.55 * L.front));
        const side = F.tone(shade(wall, -0.05), p, 0.12);
        // the end wall the camera sees
        const ew = w * (0.18 + 0.12 * rnd(id, 17));
        const ex = seeR ? x0h - ew : x0h + w;
        c.fillStyle = css(side);
        c.beginPath();
        c.moveTo(ex, y);
        c.lineTo(ex, y - wh);
        if (kind < 0.6) c.lineTo(ex + ew * 0.5, y - wh - rh * 0.7);
        c.lineTo(ex + ew, y - wh);
        c.lineTo(ex + ew, y);
        c.closePath();
        c.fill();
        c.fillStyle = css(front);
        if (kind >= 0.85) {
          // a gable to the front
          c.beginPath();
          c.moveTo(x0h, y);
          c.lineTo(x0h, y - wh);
          c.lineTo(x, y - wh - rh);
          c.lineTo(x0h + w, y - wh);
          c.lineTo(x0h + w, y);
          c.closePath();
          c.fill();
        } else c.fillRect(x0h, y - wh, w, wh);
        // windows: dark by day; at night some houses glow, not every window
        const nw = Math.max(1, Math.round(w / (sz * 42)));
        for (let k = 0; k < nw; k++) {
          const wx = x0h + w * ((k + 0.5) / nw) + rsym(id + k, 18) * sz * 4;
          for (let fl = 0; fl < floors; fl++) {
            const on = lit > 0.02 && houseLit && rnd(id * 7 + k * 3 + fl, 19) < 0.55;
            const wy = y - wh + wh * ((fl + 0.3) / floors);
            const win = on ? mix(F.tone(hex('#3E4552'), p, 0.3), hex('#FFC873'), lit) : F.tone(hex('#46505E'), p, 0.3);
            c.fillStyle = css(win);
            c.fillRect(wx - sz * 6, wy, sz * 12, sz * 11);
            if (on) {
              const gg = c.createRadialGradient(wx, wy + sz * 5, 0, wx, wy + sz * 5, sz * 34);
              gg.addColorStop(0, css(hex('#FFC873'), 0.3 * lit));
              gg.addColorStop(1, css(hex('#FFC873'), 0));
              c.fillStyle = gg;
              c.fillRect(wx - sz * 34, wy - sz * 29, sz * 68, sz * 68);
            }
          }
        }
        if (kind < 0.6) {
          // the tiled roof: front slope, eave shadow, a ridge with lifted ends
          const ov = sz * 8;
          const ry = y - wh - rh;
          const lift = rh * 0.28;
          c.fillStyle = css(F.tone(roof, p, 0.45));
          c.beginPath();
          c.moveTo(x0h - ov, y - wh + sz * 3);
          c.quadraticCurveTo(x0h - ov * 0.5, y - wh - rh * 0.5, x0h + ov * 0.6, ry - lift * 0.2);
          c.quadraticCurveTo(x, ry + lift * 0.4, x0h + w - ov * 0.6, ry - lift * 0.2);
          c.quadraticCurveTo(x0h + w + ov * 0.5, y - wh - rh * 0.5, x0h + w + ov, y - wh + sz * 3);
          c.closePath();
          c.fill();
          c.fillStyle = css(F.tone(shade(roof, -0.1), p, 0.2), 0.5);
          c.fillRect(x0h, y - wh, w, sz * 4);
          c.strokeStyle = css(F.tone(shade(roof, -0.12), p, 0.3));
          c.lineWidth = sz * 4;
          c.lineCap = 'round';
          c.beginPath();
          c.moveTo(x0h + ov * 0.2, ry - lift);
          c.quadraticCurveTo(x, ry + lift * 0.5, x0h + w - ov * 0.2, ry - lift);
          c.stroke();
          if (rnd(id, 20) < 0.55) {
            const cx = x0h + w * (0.2 + 0.6 * rnd(id, 21));
            c.fillStyle = css(F.tone(hex('#8A8378'), p, 0.4));
            c.fillRect(cx - sz * 5, ry - sz * 12, sz * 10, rh * 0.8 + sz * 12);
            tops.push([cx, ry - sz * 12]);
          }
        } else if (kind < 0.85) {
          // a flat roof: a parapet and, often, a water tank
          c.fillStyle = css(F.tone(shade(wall, -0.08), p, 0.5));
          c.fillRect(x0h - sz * 2, y - wh - sz * 6, w + sz * 4, sz * 7);
          if (rnd(id, 22) < 0.6) {
            const tx = x0h + w * (0.25 + 0.5 * rnd(id, 23));
            c.fillStyle = css(F.tone(hex('#A8AEB6'), p, 0.6));
            c.fillRect(tx - sz * 12, y - wh - sz * 20, sz * 24, sz * 12);
          }
        } else {
          // the gable's roof edge
          c.strokeStyle = css(F.tone(shade(roof, -0.05), p, 0.4));
          c.lineWidth = sz * 6;
          c.lineJoin = 'round';
          c.beginPath();
          c.moveTo(x0h - sz * 6, y - wh + sz * 4);
          c.lineTo(x, y - wh - rh - sz * 3);
          c.lineTo(x0h + w + sz * 6, y - wh + sz * 4);
          c.stroke();
        }
      }]);
    }
    items.sort((p1, p2) => p1[0] - p2[0]);
    for (const [, fn] of items) fn();
  });
  return tops;
}
