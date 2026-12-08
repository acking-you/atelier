/**
 * world/trees: painted trees without outlines, swaying with the shared wind.
 *
 *   F.layer(1, () => {
 *     const t = tree(F, 1200, 860, {kind: 'camphor', h: 620, seed: 3});   // the village tree
 *     tree(F, 400, 860, {kind: 'ginkgo', h: 420, gold: 1});                // autumn gold
 *     bamboo(F, 1700, 880, {h: 520, n: 14, seed: 2});                     // a clump of bamboo
 *   });
 *   grove(F, 0.45, {kinds: ['broadleaf', 'camphor', 'poplar'], h: [380, 700], density: 0.6});
 *
 * tree() draws one tree in the current layer with its foot at (x, y), `h` layer units tall, and
 * returns where its crown is (for falling leaves, a swing, a figure in its shade). Kinds: the
 * great camphor (a wide dome on a short trunk that splits into heavy limbs), ginkgo (upright, green
 * to gold with `gold`), poplar (a tall narrow crown, white bark), willow (drooping strands that
 * swing), broadleaf (a generic round tree). The crown is a pile of lobes, each with a lit side
 * toward the sun and a shaded side, broken at the edge by leaf dabs, with gaps that show what is
 * behind; limbs show through the gaps and under the crown. Seasons (env or `season`): fresh green
 * in spring (bronze new leaves on the camphor, `blossom` on the broadleaf), deep green in summer, gold to rust in autumn, bare branches in winter
 * (`bare`, the deciduous default; the village camphor follows the storyboard and goes bare too),
 * `snow` on limbs and crowns. Backlit trees take a rim on the sun's side. The picture of a tree
 * is cached per kind, seed, size, quantised season, light and resolution; per frame it is drawn
 * sheared by the wind (stiff camphor, supple poplar), willow strands and bamboo culms move live.
 * grove() plants clumps of trees along the ground at parallax p (sizes in road units), never evenly
 * spaced, repeating without end across any pan.
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, W, blob, clamp, css, fbm, hex, hue, lerp, mix, mulberry32, ribbon, rnd, rsym, shade, smoothPoly, taper} from '../core';
import {Ctx, SeasonV, bySeason, ck, env, gX, gXat, groundY, memo, ntone, res, seasonW, sv, texFill} from './common';
import {sunPos} from './sky';
import {wind} from './wind';

export type TreeKind = 'camphor' | 'ginkgo' | 'poplar' | 'willow' | 'broadleaf';

export interface TreeOpts {
  kind?: TreeKind;
  h?: number; // height, layer units
  seed?: number;
  season?: SeasonV;
  bare?: number; // 0 in leaf ... 1 bare (default: winter)
  gold?: number; // ginkgo: 0 green ... 1 gold (default: autumn)
  blossom?: number; // 0..1 blossom over the crown (default: spring on camphor and broadleaf)
  snow?: number; // 0..1
  sway?: number; // 1 the shared wind, 0 still
  lit?: number; // how lit its sunny side is (0..1, default 0.85)
  shadow?: number; // the soft contact shadow at the foot (0..1, default 1)
}

export interface TreeInfo {
  x: number;
  y: number;
  crown: [number, number, number, number]; // cx, cy, rx, ry in layer units (at rest)
}

interface Spec {
  env: readonly [number, number, number]; // crown envelope: centre height, half width, half height (/ h)
  fork: number; // trunk to the first fork / h
  trunk: number; // trunk width at the foot / h
  limbs: readonly [number, number]; // main limbs from the fork (0: a leader with side branches)
  spread: number; // angle between a branch and its children (rad)
  depth: number; // levels of branching
  len: number; // main limb length / h
  lobeR: number; // foliage clump radius / h
  perTip: number; // clumps per branch tip
  leaf: readonly [string, string, string, string];
  turn: string; // the colour lobes turn to in autumn, patchily
  bark: string;
  flex: number;
}

const SPEC: Record<TreeKind, Spec> = {
  camphor: {env: [0.6, 0.8, 0.36], fork: 0.22, trunk: 0.1, limbs: [4, 6], spread: 0.55, depth: 3, len: 0.36, lobeR: 0.115,
    perTip: 2.5, leaf: ['#7DBA55', '#3F7A3A', '#4F7A38', '#47703C'], turn: '#D08A34', bark: '#5B4B40', flex: 0.012},
  broadleaf: {env: [0.62, 0.52, 0.34], fork: 0.34, trunk: 0.065, limbs: [3, 4], spread: 0.6, depth: 3, len: 0.3,
    lobeR: 0.115, perTip: 2, leaf: ['#93C25A', '#4C8A3E', '#C9963A', '#5A7040'], turn: '#C9672E', bark: '#64554A', flex: 0.02},
  ginkgo: {env: [0.56, 0.32, 0.41], fork: 0.2, trunk: 0.05, limbs: [0, 0], spread: 0.5, depth: 2, len: 0.3, lobeR: 0.075,
    perTip: 2.5, leaf: ['#A6CE62', '#6AA444', '#F2C232', '#6AA444'], turn: '#FFD43A', bark: '#5E5248', flex: 0.018},
  poplar: {env: [0.58, 0.17, 0.42], fork: 0.16, trunk: 0.036, limbs: [0, 0], spread: 0.3, depth: 2, len: 0.2, lobeR: 0.075,
    perTip: 2, leaf: ['#A2C86A', '#5D984A', '#D6B648', '#5D984A'], turn: '#E0C050', bark: '#C8C5B6', flex: 0.03},
  willow: {env: [0.62, 0.62, 0.27], fork: 0.32, trunk: 0.075, limbs: [3, 5], spread: 0.5, depth: 2, len: 0.32, lobeR: 0.1,
    perTip: 1.5, leaf: ['#B2D06A', '#78AC4E', '#C8B45A', '#B8A870'], turn: '#D2B850', bark: '#5E5042', flex: 0.016},
};

interface Lobe {
  x: number;
  y: number;
  r: number;
  k: number; // 0 back and low (in the crown's shade) ... 1 front and high (lit)
  id: number;
  edge: number; // 0 inside ... 1 on the crown's rim
}

interface Limb {
  P: Pt[];
  w0: number;
  w1: number;
  d: number; // 0 trunk ... deeper: finer branches; twigs are deeper than the leafy tips
}

interface Shape {
  lobes: Lobe[];
  limbs: Limb[];
  anchors: Pt[]; // willow: where strands hang from
  box: [number, number, number, number]; // x0, y0, x1, y1 / h (y up negative)
  crown: [number, number, number, number]; // cx, cy, rx, ry / h
}

// ---- the shape: a pure function of kind and seed, in units of the height (y up is negative) ------
const shapes = new Map<string, Shape>();

function shapeOf(kind: TreeKind, seed: number): Shape {
  const key = kind + seed;
  const hit = shapes.get(key);
  if (hit) return hit;
  const S = SPEC[kind];
  const R = mulberry32(seed * 9173 + kind.length * 131 + 7);
  const lean = (R() - 0.5) * (kind === 'willow' ? 0.14 : 0.06);
  const [ecy, erx, ery] = S.env;
  const cx = lean * 1.2;
  const cy = -ecy;
  const rx = erx * (0.9 + 0.2 * R());
  const ry = ery * (0.9 + 0.2 * R());
  const limbs: Limb[] = [];
  const tips: Array<[number, number, number]> = [];
  const inner: Pt[] = [];
  const outside = (x: number, y: number) => ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1;
  // a gently curving branch: the heading turns by `bend` along it
  const seg = (a: Pt, ang: number, len: number, bend: number): Pt[] => {
    const out: Pt[] = [a];
    let x = a[0];
    let y = a[1];
    let th = ang;
    for (let i = 1; i <= 6; i++) {
      th += bend / 6;
      x += (Math.sin(th) * len) / 6;
      y -= (Math.cos(th) * len) / 6;
      out.push([x, y]);
    }
    return out;
  };
  const branch = (a: Pt, ang: number, len: number, w: number, d: number, maxD: number): void => {
    let Ln = len;
    for (let k = 0; k < 5 && outside(a[0] + Math.sin(ang) * Ln, a[1] - Math.cos(ang) * Ln); k++) Ln *= 0.78;
    const bend = (kind === 'willow' ? 0.45 * Math.sign(ang) : -ang * 0.22) + (R() - 0.5) * 0.35;
    const P = seg(a, ang, Ln, bend);
    limbs.push({P, w0: w, w1: w * 0.55, d});
    const end = P[P.length - 1];
    if (d >= maxD) {
      tips.push([end[0], end[1], d]);
      // twigs, seen only when the tree is bare: fine, curving, each with a few smaller ones
      const nt = 3 + Math.floor(R() * 3);
      for (let q = 0; q < nt; q++) {
        const ta = ang + bend + (R() - 0.5) * 1.8;
        const tl = Ln * (0.3 + 0.45 * R());
        const tw = seg(end, ta, tl, (R() - 0.5) * 1.1);
        limbs.push({P: tw, w0: w * 0.42, w1: w * 0.08, d: 9});
        if (R() < 0.6) {
          const m = tw[3 + Math.floor(R() * 2)];
          limbs.push({P: seg(m, ta + (R() - 0.5) * 1.6, tl * (0.3 + 0.3 * R()), (R() - 0.5) * 0.9), w0: w * 0.2,
            w1: w * 0.04, d: 9});
        }
      }
      return;
    }
    inner.push(end);
    const nc = 2 + (R() < 0.45 ? 1 : 0);
    for (let i = 0; i < nc; i++) {
      const last = i === nc - 1;
      const u = last ? 1 : 0.4 + 0.45 * R();
      const q = P[Math.round(u * (P.length - 1))];
      const side = i % 2 ? 1 : -1;
      const dir = last ? ang + bend + (R() - 0.5) * 0.4 : ang + bend * u + side * S.spread * (0.6 + 0.7 * R());
      branch(q, dir, Ln * (0.6 + 0.18 * R()), w * (last ? 0.55 : 0.5), d + 1, maxD);
    }
  };
  const fork: Pt = [lean, -S.fork * (0.9 + 0.2 * R())];
  if (S.limbs[1] > 0) {
    // a trunk that splits into heavy limbs, fanned across the crown
    limbs.push({P: seg([0, 0], lean * 1.5, Math.hypot(fork[0], fork[1]), (R() - 0.5) * 0.12), w0: S.trunk * 1.25,
      w1: S.trunk * 0.8, d: 0});
    const n = S.limbs[0] + Math.floor(R() * (S.limbs[1] - S.limbs[0] + 1));
    for (let i = 0; i < n; i++) {
      const u = n === 1 ? 0.5 : i / (n - 1);
      const ang = (u - 0.5) * 2 * (kind === 'camphor' ? 1.05 : 0.8) + (R() - 0.5) * 0.25;
      branch(fork, ang, S.len * (0.85 + 0.3 * R()) * (1 - 0.25 * Math.abs(u - 0.5)), S.trunk * 0.62, 1, S.depth);
    }
  } else {
    // a leader up through the crown with side branches, shorter toward the top
    const top: Pt = [cx, cy - ry * 0.98];
    const lead = seg([0, 0], Math.atan2(top[0], -top[1]), Math.hypot(top[0], top[1]), (R() - 0.5) * 0.1);
    limbs.push({P: lead, w0: S.trunk * 1.2, w1: S.trunk * 0.15, d: 0});
    let side = R() < 0.5 ? 1 : -1;
    for (let hgt = S.fork; hgt < ecy + ery * 0.8; hgt += 0.05 + 0.05 * R()) {
      const u = clamp((hgt - S.fork) / (ecy + ery * 0.8 - S.fork));
      const q: Pt = [lerp(0, top[0], hgt / -top[1]), -hgt];
      const ang = side * (kind === 'poplar' ? 0.32 + 0.15 * R() : 0.75 + 0.35 * R());
      branch(q, ang, S.len * (1 - 0.6 * u) * (0.8 + 0.4 * R()), S.trunk * 0.4 * (1 - 0.5 * u), 1, S.depth);
      side = -side;
    }
  }
  // foliage clumps at the tips, bigger darker ones filling the inside
  const lobes: Lobe[] = [];
  let id = seed * 1000;
  const crownBot = cy + ry;
  for (const [x, y, d] of tips) {
    const n = Math.floor(S.perTip) + (R() < S.perTip % 1 ? 1 : 0);
    for (let j = 0; j < n; j++) {
      const r = S.lobeR * (0.6 + 0.75 * R());
      const ox = (x - cx) / Math.max(1e-3, rx);
      const lx = x + (R() - 0.5) * r * 1.4 + ox * r * 0.25;
      const ly = y - r * (0.1 + 0.5 * R());
      lobes.push({x: lx, y: ly, r, k: clamp(0.3 + 0.5 * R() + 0.3 * (crownBot - ly) / (2 * ry) - 0.15), id: id++, edge: 0});
      void d;
    }
  }
  for (const [x, y] of inner) {
    lobes.push({x: x + (R() - 0.5) * S.lobeR, y: y - S.lobeR * 0.3, r: S.lobeR * (1.15 + 0.5 * R()), k: 0.12 * R(),
      id: id++, edge: 0});
  }
  for (const l of lobes) l.edge = clamp(Math.hypot((l.x - cx) / rx, (l.y - cy) / ry) * 1.3 - 0.45);
  lobes.sort((a, b) => a.k - b.k);
  const anchors: Pt[] = kind === 'willow' ? tips.map(([x, y]) => [x, y] as Pt) : [];
  let x0 = -S.trunk;
  let x1 = S.trunk;
  let y0 = -0.1;
  for (const l of lobes) {
    x0 = Math.min(x0, l.x - l.r * 1.25);
    x1 = Math.max(x1, l.x + l.r * 1.25);
    y0 = Math.min(y0, l.y - l.r * 1.25);
  }
  for (const lb of limbs) for (const q of lb.P) {
    x0 = Math.min(x0, q[0] - 0.02);
    x1 = Math.max(x1, q[0] + 0.02);
    y0 = Math.min(y0, q[1] - 0.02);
  }
  const sh: Shape = {lobes, limbs, anchors, box: [x0, y0, x1, 0.03], crown: [cx, cy, rx, ry]};
  shapes.set(key, sh);
  return sh;
}

// ---- colours of a tree for this frame (quantised: they go into the cache key) -----------------------
interface TreeCols {
  leaf: (l: Lobe) => [RGB, RGB, RGB]; // shade, mid, lit of a lobe
  rim: RGB;
  barkL: RGB;
  barkS: RGB;
  flower: RGB;
  flower2: RGB; // the deeper pink of the blossom
  snow: RGB;
  key: string;
}

function treeCols(F: Frame, kind: TreeKind, s: number, gold: number, lit: number): TreeCols {
  const S = SPEC[kind];
  const pal = S.leaf.map(hex) as unknown as [RGB, RGB, RGB, RGB];
  const turn = hex(S.turn);
  const fall = kind === 'ginkgo' ? gold : seasonW(s, 'autumn') * (kind === 'camphor' ? 0.3 : 1);
  const p = F.p;
  // the shade of warm foliage turns warmer still (gold to amber), never toward olive
  const tones = (base: RGB): [RGB, RGB, RGB] => {
    const warm = clamp((base[0] - base[2]) * 1.6 - 0.5) * clamp(base[0] + base[1] - 1.1);
    const sh = mix(ntone(F, shade(base, -0.07, 1.05), p, 0.06), ntone(F, hue(shade(base, -0.12, 1.2), -0.045), p, 0.4),
      warm * 0.85);
    const md = mix(ntone(F, base, p, lit * 0.55), ntone(F, hue(shade(base, -0.03, 1.15), -0.025), p, 0.8), warm * 0.7);
    const lt = mix(ntone(F, shade(base, 0.05, 1.08), p, lit), ntone(F, shade(base, 0.07, 1.12), p, 1), warm * 0.4);
    return [sh, md, lt];
  };
  const cache = new Map<number, [RGB, RGB, RGB]>();
  const leaf = (l: Lobe): [RGB, RGB, RGB] => {
    // autumn turns the crown patchily, high lobes first; spring's new leaves are brightest on top
    const t = Math.round(clamp(fall * 1.5 - rnd(l.id, 31) * 0.6 - (1 - l.k) * 0.3) * 4) / 4;
    const fresh = Math.round(seasonW(s, 'spring') * clamp(l.k * 1.4 - 0.35 + 0.3 * rnd(l.id, 34)) * 2) / 2;
    const q = t * 10 + fresh;
    let c = cache.get(q);
    if (!c) {
      const young = kind === 'camphor' && rnd(l.id, 33) < 0.3 ? hex('#C99A58') : hex('#B4E07A');
      const base = mix(mix(bySeason(s, pal), turn, t), young, fresh * 0.45);
      c = tones(base);
      cache.set(q, c);
    }
    return c;
  };
  const L = F.light;
  const bark = hex(S.bark);
  const probe = tones(bySeason(s, pal));
  return {
    leaf,
    rim: mix(L.rim, L.sun, 0.3),
    barkL: ntone(F, bark, p, lit * 0.8),
    // the shaded bark stays a warm mid-dark: the darkest shape on screen belongs to the figures
    barkS: ntone(F, shade(bark, 0.02), p, 0.36),
    flower: ntone(F, mix(hex('#F6D6DE'), hex('#FFFFFF'), 0.3), p, 0.9),
    flower2: ntone(F, hex('#E9A6B8'), p, 0.8),
    snow: ntone(F, hex('#F4F7FA'), p, 0.9),
    key: ck(probe[0]) + ck(probe[1]) + ck(probe[2]) + ck(ntone(F, turn, p, lit)) + ck(L.rim),
  };
}

// ---- painting -----------------------------------------------------------------------------------
/** Width along a limb: w0 at its foot to w1 at its tip, with a flare at the root of a trunk. */
const limbW = (w0: number, w1: number, flare: number) => (u: number): number =>
  lerp(w0, w1, Math.pow(u, 0.85)) * (1 + flare * Math.pow(clamp(1 - u / 0.14), 2));

function paintTree(g: Ctx, sh: Shape, kind: TreeKind, h: number, C: TreeCols, side: number, back: number,
  bare: number, blossom: number, snow: number): void {
  const lx = side * 0.7;
  const ly = -0.7;
  const P = (q: Pt): Pt => [q[0] * h, q[1] * h];
  const leafy = 1 - bare;
  const minW = 0.7;
  const skeleton = () => {
    // the skeleton: trunk and limbs (twigs only as the leaves go)
  const order = [...sh.limbs].sort((a, b) => (leafy > 0.02 ? b.d - a.d : a.d - b.d));
  for (const l of order) {
    const vis = l.d === 9 ? bare : 1;
    if (vis < 0.05) continue;
    g.globalAlpha = vis;
    const pts = l.P.map(P);
    const w0 = Math.max(minW, l.w0 * h);
    const w1 = Math.max(minW * 0.6, l.w1 * h);
    ribbon(g, pts, limbW(w0, l.d === 9 ? w1 * 0.3 : w1, l.d === 0 ? 0.55 : 0));
    g.fillStyle = css(l.d >= 3 ? mix(C.barkS, C.barkL, 0.35) : C.barkS);
    g.fill();
    if (l.d <= 2 && w0 > 2.5) {
      // the lit side of the bark
      const lp = pts.map((q) => [q[0] + side * w0 * 0.2, q[1]] as Pt);
      ribbon(g, lp, limbW(w0 * 0.5, w1 * 0.4, l.d === 0 ? 0.4 : 0));
      g.fillStyle = css(C.barkL);
      g.fill();
      if (kind === 'poplar' && l.d === 0) {
        for (let i = 0; i < 7; i++) {
          const q = pts[Math.min(pts.length - 1, 1 + Math.floor(rnd(i, 17) * (pts.length - 2)))];
          g.fillStyle = css(shade(C.barkS, -0.12), 0.8);
          g.beginPath();
          g.ellipse(q[0] + rsym(i, 18) * w0 * 0.15, q[1], w0 * 0.24, w0 * 0.1, 0, 0, TAU);
          g.fill();
        }
      }
    }
    const flat = Math.abs(pts[pts.length - 1][0] - pts[0][0]) / Math.max(1e-3, Math.hypot(pts[pts.length - 1][0] - pts[0][0],
      pts[pts.length - 1][1] - pts[0][1]));
    if (snow > 0.02 && l.d >= 1 && l.d <= 3 && flat > 0.35) {
      // snow lies on the upper side of limbs that are more level than upright
      const sp = pts.map((q) => [q[0], q[1] - w0 * 0.42] as Pt);
      ribbon(g, sp, taper(Math.max(1.6, w0 * 0.6 * flat), 0.15, 0.3, 0.25));
      g.fillStyle = css(C.snow, snow * (0.4 + 0.6 * bare));
      g.fill();
    }
  }
    g.globalAlpha = 1;
  };
  if (leafy <= 0.02) {
    skeleton();
    return;
  }
  // 2. foliage clumps, back to front: a body in the crown's shade, a lit cap toward the sun
  for (const l of sh.lobes) {
    if (rnd(l.id, 5) < bare) continue;
    const [cS, cM, cL] = C.leaf(l);
    const x = l.x * h;
    const y = l.y * h;
    const r = l.r * h;
    const pts = blob(x, y, r * 1.08, r * 0.86, l.id % 97, 0.18, 22);
    smoothPoly(g, pts);
    g.fillStyle = css(mix(cS, cM, 0.15 + 0.55 * l.k));
    g.fill();
    g.save();
    smoothPoly(g, pts);
    g.clip();
    texFill(g, 0.22);
    const off = 0.3 + 0.14 * rnd(l.id, 6);
    smoothPoly(g, blob(x + lx * r * off, y + ly * r * off, r * 0.86, r * 0.7, (l.id + 3) % 97, 0.22, 20));
    g.fillStyle = css(mix(cM, cL, (0.2 + 0.8 * l.k) * (1 - back * 0.75)));
    g.fill();
    if (snow > 0.02) {
      smoothPoly(g, blob(x, y - r * 0.6, r * 0.95, r * 0.42, (l.id + 5) % 97, 0.25, 18));
      g.fillStyle = css(C.snow, snow);
      g.fill();
    }
    g.restore();
    // leaf dabs break the clump's edge on the crown's rim
    if (l.edge > 0.3) {
      const n = 4 + Math.floor(rnd(l.id, 7) * 5);
      for (let i = 0; i < n; i++) {
        const a = -Math.PI / 2 + (rnd(l.id * 13 + i, 8) - 0.5) * 4.2;
        const rr = r * (0.1 + 0.09 * rnd(l.id * 13 + i, 9));
        const toward = Math.cos(a) * lx + Math.sin(a) * ly > 0.1;
        g.fillStyle = css(toward ? mix(cM, cL, 0.7) : mix(cS, cM, 0.5));
        g.beginPath();
        g.ellipse(x + Math.cos(a) * r * 1.02, y + Math.sin(a) * r * 0.84, rr, rr * 0.72, a, 0, TAU);
        g.fill();
      }
    }
    if (blossom > 0.02) {
      // blossom: a pale flush over the lobe's lit side, then clusters of flowers in two pinks
      const ca = Math.atan2(ly, lx) + (rnd(l.id, 14) - 0.5) * 1.6;
      g.fillStyle = css(C.flower, 0.3 * blossom);
      g.beginPath();
      g.ellipse(x + lx * r * 0.3, y + ly * r * 0.3, r * 0.62, r * 0.48, ca, 0, TAU);
      g.fill();
      const n = Math.round(28 * blossom);
      for (let pass = 0; pass < 2; pass++) {
        g.fillStyle = css(pass ? C.flower : C.flower2, 0.95);
        g.beginPath();
        for (let i = pass; i < n; i += 2) {
          const a = ca + (rnd(l.id * 7 + i, 10) - 0.5) * 2.6;
          const d = Math.sqrt(rnd(l.id * 7 + i, 11)) * r * 0.85;
          const bx = x + Math.cos(a) * d + lx * r * 0.2;
          const by = y + Math.sin(a) * d * 0.8 + ly * r * 0.2;
          const br = r * (0.04 + 0.06 * Math.pow(rnd(l.id * 7 + i, 12), 2));
          g.moveTo(bx + br, by);
          g.arc(bx, by, br, 0, TAU);
        }
        g.fill();
      }
    }
    if (back > 0.1 && l.edge > 0.45) {
      const a0 = Math.atan2(ly, lx);
      g.beginPath();
      g.arc(x, y, r * 0.95, a0 - 0.8, a0 + 0.8);
      g.strokeStyle = css(C.rim, 0.45 * back);
      g.lineWidth = Math.max(1, r * 0.07);
      g.stroke();
    }
  }
  // 3. the crown's own shade: darker toward its underside
  const [, ccy, , cry] = sh.crown;
  g.save();
  g.globalCompositeOperation = 'source-atop';
  const sg = g.createLinearGradient(0, (ccy - cry * 0.2) * h, 0, (ccy + cry * 1.1) * h);
  const [shd] = C.leaf({x: 0, y: 0, r: 0, k: 0, id: 0, edge: 0});
  sg.addColorStop(0, css(shd, 0));
  sg.addColorStop(1, css(shade(shd, -0.04), 0.45));
  g.fillStyle = sg;
  g.fillRect(sh.box[0] * h, (ccy - cry * 0.2) * h, (sh.box[2] - sh.box[0]) * h, cry * 1.3 * h);
  g.restore();
  // 4. gaps where the light comes through, away from the crown's middle
  g.save();
  g.globalCompositeOperation = 'destination-out';
  const [gcx, , grx] = sh.crown;
  const ng = 2 + Math.floor(rnd(sh.lobes.length, 13) * 3);
  for (let i = 0; i < ng; i++) {
    const a = -Math.PI * (0.1 + 0.8 * rnd(i, sh.lobes.length + 14)) + (i % 2 ? 0 : Math.PI * 0.15);
    const d = 0.55 + 0.3 * rnd(i, sh.lobes.length + 15);
    const gx = (gcx + Math.cos(a) * grx * d) * h;
    const gy = (ccy + Math.sin(a) * cry * d * 0.8) * h;
    const gr = h * SPEC[kind].lobeR * (0.22 + 0.22 * rnd(i, sh.lobes.length + 16)) * leafy;
    smoothPoly(g, blob(gx, gy, gr, gr * 0.75, i, 0.35, 12));
    g.fill();
  }
  g.restore();
  // 5. the limbs behind the leaves: they show under the crown and through the gaps
  g.save();
  g.globalCompositeOperation = 'destination-over';
  skeleton();
  g.restore();
}

/** One tree with its foot at (x, y) in the current layer; see the header. */
export function tree(F: Frame, x: number, y: number, o: TreeOpts = {}): TreeInfo {
  const c = F.ctx;
  const kind = o.kind ?? 'broadleaf';
  const h = o.h ?? 300;
  const seed = o.seed ?? 0;
  const s = Math.round(sv(o.season ?? env(F).season) * 10) / 10;
  const wint = seasonW(s, 'winter');
  // every kind goes bare in winter by default, the camphor too: the storyboard's winter tile has a
  // bare village tree (a real camphor is evergreen; pass bare: 0 for that)
  const bare = Math.round(clamp(o.bare ?? clamp((wint - 0.35) / 0.5)) * 10) / 10;
  const gold = Math.round(clamp(o.gold ?? seasonW(s, 'autumn')) * 10) / 10;
  const blossom = Math.round(clamp(o.blossom ?? (kind === 'broadleaf' ? seasonW(s, 'spring') : 0)) * 10) / 10;
  const snow = Math.round(clamp(o.snow ?? 0) * 10) / 10;
  const L = F.light;
  const sh = shapeOf(kind, seed);
  const C = treeCols(F, kind, s, gold, o.lit ?? 0.85);
  const [sx] = sunPos(F);
  const [tx] = F.lcam().toScreen(x, y);
  const side = Math.round(clamp((sx - tx) / 700, -1, 1) * 2) / 2;
  const back = Math.round(clamp(1 - L.front * 1.6) * (1 - L.night) * 4) / 4;
  const [ccx, ccy, crx, cry] = sh.crown;
  const [x0, y0, x1, yb] = sh.box;
  const willow = kind === 'willow';
  const r = res(F);
  const key = 'tr2|' + kind + seed + '|' + h.toFixed(0) + '|' + s + bare + gold + blossom + snow + '|' + side + back + '|' +
    C.key + ck(C.barkL) + ck(C.barkS);
  const wpx = (x1 - x0) * h;
  const hpx = (yb - y0) * h;
  const img = memo(key, wpx, hpx, r, (g) => {
    g.translate(-x0 * h, -y0 * h);
    paintTree(g, sh, kind, h, C, side, back, bare, blossom, snow);
  });
  // the contact shadow
  const sa = (o.shadow ?? 1) * (1 - L.night * 0.5) * 0.3 * (0.35 + 0.65 * clamp(L.sunA));
  if (sa > 0.01) {
    const g = c.createRadialGradient(x, y, 0, x, y, crx * h * 0.8);
    g.addColorStop(0, css(L.line, sa));
    g.addColorStop(1, css(L.line, 0));
    c.save();
    c.translate(x, y);
    c.scale(1, 0.18);
    c.translate(-x, -y);
    c.fillStyle = g;
    c.beginPath();
    c.arc(x, y, crx * h * 0.8, 0, TAU);
    c.fill();
    c.restore();
  }
  // the wind: a shear about the foot (the crown leans, the foot stays)
  const sway = (o.sway ?? 1) * SPEC[kind].flex * (wind(F, x) * 1.0 + 0.25 * Math.sin(F.t * 1.3 + seed * 1.7));
  c.save();
  c.translate(x, y);
  c.transform(1, 0, -sway, 1, 0, 0);
  c.drawImage(img as CanvasImageSource, x0 * h, y0 * h, wpx, hpx);
  c.restore();
  if (willow) strands(F, x, y, h, sh, C, bare, seed, o.sway ?? 1, sway);
  return {x, y, crown: [x + ccx * h, y + ccy * h, crx * h, cry * h]};
}

/** The willow's hanging strands, live: curtains of narrow leaves, broad where they hang from a tip
 *  and tapering to a point, shade ones behind and lit ones in front; they swing with the wind, the
 *  longer the more. */
function strands(F: Frame, x: number, y: number, h: number, sh: Shape, C: TreeCols, bare: number, seed: number,
  swayK: number, shear: number): void {
  const c = F.ctx;
  const wv = wind(F, x) * swayK;
  const [cS, cM, cL] = C.leaf({x: 0, y: 0, r: 0, k: 0.6, id: seed, edge: 1});
  const twig = mix(C.barkL, hex('#C8B070'), 0.5);
  // back to front: shade, mid, lit (bare twigs in winter: thin and brown)
  const cols = bare > 0.5 ? [C.barkS, C.barkS, twig, twig, twig, twig] :
    [cS, mix(cS, cM, 0.5), cM, cM, mix(cM, cL, 0.5), cL];
  const sunSide = F.light.sunX >= 0.5 ? 1 : -1;
  const wBase = h * (bare > 0.5 ? 0.007 : 0.021);
  for (let q = 0; q < cols.length; q++) {
    c.fillStyle = css(cols[q]);
    sh.anchors.forEach((an, i) => {
      const id = i * 6 + q;
      // lit curtains hang on the sun's side of the crown, shade ones on the far side
      const side = (an[0] - sh.crown[0]) * sunSide;
      if (q >= 4 && side < -0.05 && rnd(id, seed + 9) < 0.7) return;
      const ax = x + an[0] * h + rsym(id, seed + 3) * h * 0.05 - shear * an[1] * h;
      const ay = y + an[1] * h + rsym(id, seed + 6) * h * 0.02;
      const len = h * (0.24 + 0.34 * rnd(id, seed + 4)) * (1 - 0.3 * bare);
      const w0 = wBase * (0.6 + 0.8 * rnd(id, seed + 7));
      const out = (an[0] - sh.crown[0]) * 0.25;
      const pts: Pt[] = [];
      for (let k = 0; k <= 7; k++) {
        const u = k / 7;
        const sw = (wv * 0.22 + 0.03 * Math.sin(F.t * (1.4 + rnd(id, 5)) + id)) * len * Math.pow(u, 1.5);
        pts.push([ax + out * len * u + sw, ay + len * u]);
      }
      ribbon(c, pts, (u) => w0 * Math.min(1, 0.4 + u * 6) * Math.pow(1 - u, 0.7) + 0.6);
      c.fill();
    });
  }
}

// ---- bamboo -------------------------------------------------------------------------------------------
export interface BambooOpts {
  h?: number; // culm height, layer units
  n?: number; // culms
  spread?: number; // clump width / h
  seed?: number;
  season?: SeasonV;
  snow?: number;
  sway?: number;
  lit?: number;
}

/** A clump of bamboo with its foot centred at (x, y): culms with nodes, sprays of narrow leaves, the
 *  tall ones bowing and swaying in the wind (live; the leaf sprays are cached). */
export function bamboo(F: Frame, x: number, y: number, o: BambooOpts = {}): void {
  const c = F.ctx;
  const h = o.h ?? 480;
  const n = o.n ?? 16;
  const seed = o.seed ?? 0;
  const s = sv(o.season ?? env(F).season);
  const lit = o.lit ?? 0.85;
  const leaf = bySeason(s, [hex('#7FB04E'), hex('#5E9442'), hex('#7E9A48'), hex('#5E7E48')]);
  const cols = [ntone(F, shade(leaf, -0.07), F.p, 0.1), ntone(F, leaf, F.p, lit * 0.6), ntone(F, shade(leaf, 0.05), F.p, lit)];
  const culmC = [ntone(F, hex('#6E8E46'), F.p, 0.15), ntone(F, hex('#9DBA62'), F.p, lit)];
  const snow = clamp(o.snow ?? 0);
  const r = res(F);
  const [sx] = sunPos(F);
  const side = F.lcam().toScreen(x, y)[0] < sx ? 1 : -1;
  // a spray of leaves, cached per shade
  const spray = (k: number) => memo('bspray|' + k + '|' + ck(cols[k]) + (snow > 0.3 ? 's' : ''), 120, 90, r, (g) => {
    g.translate(60, 10);
    const R = mulberry32(k * 31 + 5);
    for (let i = 0; i < 9; i++) {
      const a = Math.PI * (0.15 + 0.7 * R());
      const len = 40 + 28 * R();
      const ex = Math.cos(a) * len;
      const ey = Math.sin(a) * len * 0.8;
      g.beginPath();
      g.moveTo(0, 0);
      g.quadraticCurveTo(ex * 0.5 - ey * 0.12, ey * 0.5 + ex * 0.12 - 6, ex, ey);
      g.quadraticCurveTo(ex * 0.5 + ey * 0.12, ey * 0.5 - ex * 0.12 + 6, 0, 0);
      g.fillStyle = css(cols[k]);
      g.fill();
      if (snow > 0.3) {
        g.fillStyle = css(ntone(F, hex('#F4F7FA'), F.p, 0.9), 0.8);
        g.beginPath();
        g.ellipse(ex * 0.45, ey * 0.45 - 3, len * 0.18, 2.2, a, 0, TAU);
        g.fill();
      }
    }
  });
  const spr = [spray(0), spray(1), spray(2)];
  const spread = (o.spread ?? 0.4) * h;
  const wv = wind(F, x) * (o.sway ?? 1);
  for (let i = 0; i < n; i++) {
    const id = seed * 97 + i;
    const bx = x + rsym(id, 1) * spread * 0.5;
    const hh = h * (0.7 + 0.4 * rnd(id, 2));
    const back = rnd(id, 3) < 0.45;
    const w0 = h * 0.022 * (0.8 + 0.4 * rnd(id, 4));
    const bow = (rsym(id, 5) * 0.12 + (bx - x) / Math.max(1, spread) * 0.25) * hh +
      (wv * 0.16 + 0.03 * Math.sin(F.t * (1.1 + 0.5 * rnd(id, 6)) + id)) * hh;
    const pt = (u: number): Pt => [bx + bow * u * u, y - hh * u + Math.abs(bow) * u * u * 0.25];
    const pts: Pt[] = [];
    for (let k = 0; k <= 12; k++) pts.push(pt(k / 12));
    ribbon(c, pts, taper(w0, 0, 0.4, 0.35));
    c.fillStyle = css(back ? cols[0] : culmC[0]);
    c.fill();
    if (!back) {
      const lp = pts.map((q) => [q[0] + side * w0 * 0.2, q[1]] as Pt);
      ribbon(c, lp, taper(w0 * 0.45, 0, 0.4, 0.35));
      c.fillStyle = css(culmC[1]);
      c.fill();
      // nodes
      c.fillStyle = css(shade(culmC[0], -0.06), 0.9);
      for (let k = 1; k < 9; k++) {
        const u = k / 9 + 0.02 * rsym(id + k, 7);
        const q = pt(u);
        c.fillRect(q[0] - w0 * 0.55, q[1] - 1, w0 * 1.1, 2);
      }
    }
    // leaf sprays along the upper culm, hanging toward the bow
    const ns = 9 + Math.floor(rnd(id, 8) * 7);
    for (let k = 0; k < ns; k++) {
      const u = 0.35 + 0.65 * Math.sqrt(rnd(id * 11 + k, 9));
      const q = pt(u);
      const sc = (h / 480) * (0.9 + 0.6 * rnd(id * 11 + k, 10)) * (0.7 + 0.6 * u);
      const flip = rnd(id * 11 + k, 11) < 0.5 ? -1 : 1;
      const img = spr[back ? 0 : k % 3 === 0 ? 1 : 2];
      c.save();
      c.translate(q[0], q[1]);
      c.rotate((bow / hh) * 0.8 * u + flip * 0.35 + 0.08 * Math.sin(F.t * 2.1 + id + k));
      c.scale(flip * sc, sc);
      c.drawImage(img as CanvasImageSource, -60, -10, 120, 90);
      c.restore();
    }
  }
}

// ---- groves --------------------------------------------------------------------------------------------
export interface GroveOpts {
  kinds?: TreeKind[] | 'bamboo';
  p1?: number; // trees stand at depths from p to p1 (default p alone)
  h?: readonly [number, number]; // tree heights, road units
  density?: number; // 0..1
  clump?: number; // 0 scattered ... 1 strongly clumped (default 0.75)
  x0?: number; // ground X range, road units (default the whole view)
  x1?: number;
  seed?: number;
  season?: SeasonV;
  lit?: number;
  snow?: number;
  bare?: number;
  gold?: number;
  y?: number; // lift above the ground plane, layer units (negative is up: trees on a raised crest)
}

/** Clumps of trees standing on the ground between depths p and p1, across the view: positions in
 *  ground X (road units), so the clumps hold together under any pan; drawn far to near. */
export function grove(F: Frame, p: number, o: GroveOpts = {}): void {
  const pa = Math.min(p, o.p1 ?? p);
  const pb = Math.max(p, o.p1 ?? p);
  const [hA, hB] = o.h ?? [360, 640];
  const seed = o.seed ?? 0;
  const cell = (hA + hB) * 0.2;
  const Xl = Math.max(gXat(F, -500, pa), o.x0 ?? -1e9);
  const Xr = Math.min(gXat(F, W + 500, pa), o.x1 ?? 1e9);
  const clumpy = clamp(o.clump ?? 0.75);
  const items: Array<[number, () => void]> = [];
  for (let i = Math.floor(Xl / cell); i * cell < Xr; i++) {
    // clumps: a slow noise along the ground says where trees gather
    const gather = fbm(i / 7.3, seed + 1, 2);
    const keep = (o.density ?? 0.6) * lerp(1, clamp(gather * 2.4 - 0.7) * 1.6, clumpy);
    if (rnd(i, seed + 2) > keep) continue;
    const X = (i + rnd(i, seed + 3)) * cell;
    const pi = lerp(pa, pb, rnd(i, seed + 4));
    const hh = lerp(hA, hB, Math.pow(rnd(i, seed + 5), 1.3)) * pi * (0.8 + 0.4 * gather);
    const draw = () => F.layer(pi, () => {
      const x = gX(X, pi);
      const y = groundY(F, pi) + (o.y ?? 0);
      if (o.kinds === 'bamboo') {
        bamboo(F, x, y, {h: hh, n: 8 + Math.floor(rnd(i, seed + 6) * 8), seed: i + seed * 31, season: o.season, lit: o.lit,
          snow: o.snow});
        return;
      }
      const kinds = o.kinds ?? ['broadleaf', 'camphor', 'poplar'];
      const kind = kinds[Math.floor(rnd(i, seed + 7) * kinds.length) % kinds.length];
      tree(F, x, y, {kind, h: hh, seed: (i * 7 + seed * 13) & 63, season: o.season, lit: o.lit, snow: o.snow, bare: o.bare,
        gold: o.gold, shadow: 0.6});
    });
    items.push([pi, draw]);
  }
  items.sort((a, b) => a[0] - b[0]);
  for (const [, fn] of items) fn();
}
