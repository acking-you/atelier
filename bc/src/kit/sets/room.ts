/**
 * sets/room: the perspective room every interior is built in (sets/interiors, sets/carriage).
 *
 * A Room is a box of w x h x d metres seen through a Persp (sets/persp): x across from the left
 * wall, y up from the floor, z away from the front wall. It paints its walls, floor and ceiling
 * (dado paint, skirting, floor tiles, soft occlusion in every corner), and offers the pieces
 * interiors are furnished with: shaded boxes, fluorescent tubes, windows in any wall (the world
 * outside, the frame, reveals, curtains, the light patch they throw on the floor), a wall clock
 * with hands, a ceiling fan, a blackboard, posters with abstract marks.
 *
 * Light: the room's key comes from direction key (toward the light: up for ceiling tubes) with
 * strength lamp (0 lights off). A face's share of it is lightW(normal, key), falling off with
 * distance from the eye; the colour is surf(F, base, w) (sets/paint), so the same plaster is cream
 * under the tubes and blue in the moonlight of a dark dorm (F.light decides the fill and the key).
 *
 * Depth: furniture is queued with add(point, draw) and painted far to near by flush(); callers put
 * people into the same queue (the anchors of each interior), so a student sits between his desk
 * and the row in front.
 *
 *   const P = new Persp({x: 960, y: 520, f: 820, eye: [4, 1.4, -0.5]});
 *   const R = new Room(F, P, {w: 8, h: 3.4, d: 9});
 *   R.shell({floor: C('#B9B0A2'), wall: C('#F0EBDD'), ceil: C('#F4F1EA'), dado: {h: 1.2, col: C('#9FC2B0')}});
 *   R.add([2, 0.75, 4], () => R.box([1.7, 0, 3.8], [2.3, 0.76, 4.2], WOOD));
 *   R.flush();
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, mix, rnd, shade} from '../core';
import {C, Ctx, WARM, emit, glowAt, look, surf} from './paint';
import {Persp, V3, castOnto, lightW} from './persp';

export interface RoomSpec {w: number; h: number; d: number; key?: V3; lamp?: number; fall?: number}
export interface Mats {
  floor: RGB; wall: RGB; ceil: RGB; back?: RGB; front?: RGB;
  dado?: {h: number; col: RGB}; skirt?: RGB; tiles?: number; // tile size in metres (0: none)
}
export type Wall = 'left' | 'right' | 'back' | 'front';
export interface WinSpec {
  bars?: number[]; // mullion fractions across
  rails?: number[]; // transom fractions down
  frame?: RGB;
  depth?: number; // reveal depth, metres
  sill?: boolean;
  curtain?: {col: RGB; l: number; r: number}; // drawn width of each side 0..0.5
  /** Paint the world outside, clipped to the glass; bbox is the glass's world bbox. */
  outside?: (bbox: [number, number, number, number]) => void;
  sun?: V3; // direction toward the outside light: throws the window's patch on the floor
  sunCol?: RGB;
  sunA?: number;
  glass?: number; // 0..1 reflection on the glass
}

const N: Record<Wall | 'floor' | 'ceil', V3> = {
  left: [1, 0, 0], right: [-1, 0, 0], back: [0, 0, -1], front: [0, 0, 1], floor: [0, 1, 0], ceil: [0, -1, 0],
};

export class Room {
  readonly c: Ctx;
  readonly key: V3;
  readonly lamp: number;
  private items: Array<{z: number; i: number; draw: () => void}> = [];

  constructor(readonly F: Frame, readonly P: Persp, readonly r: RoomSpec) {
    this.c = F.ctx;
    this.key = r.key ?? [0.15, 1, -0.35];
    this.lamp = r.lamp ?? 1;
  }

  /** The share of the key a face with normal n at point p takes. */
  wt(n: V3, p?: V3): number {
    const k = lightW(n, this.key, 0.45) * this.lamp;
    const z = p ? clamp(this.P.depth(p) / Math.max(this.r.d, 1)) : 0;
    return clamp((0.1 + 0.9 * k) * (1 - (this.r.fall ?? 0.3) * z) * (0.25 + 0.75 * this.lamp));
  }
  col(base: RGB, n: V3, p?: V3): RGB {
    return surf(this.F, base, this.wt(n, p));
  }
  S(base: RGB, n: V3, p?: V3, a = 1): string {
    return css(this.col(base, n, p), a);
  }
  /** A polygon of room points in a style. */
  poly(P3: ReadonlyArray<V3>, style: string | CanvasGradient): void {
    this.P.fill(this.c, P3, style);
  }
  /** A shaded box (a top colour of its own if given). */
  box(a: V3, b: V3, base: RGB, top?: RGB): void {
    const mid: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
    this.P.box(this.c, a, b, (n) => this.S(n[1] > 0.5 && top ? top : base, n, mid));
  }
  /** Queue a piece of furniture (or a person) at room point p for the far-to-near pass. */
  add(p: V3, draw: () => void): void {
    this.items.push({z: this.P.depth(p), i: this.items.length, draw});
  }
  flush(): void {
    const it = this.items.sort((a, b) => b.z - a.z || a.i - b.i);
    this.items = [];
    for (const x of it) x.draw();
  }
  pt(p: V3): Pt {
    return this.P.pt(p);
  }
  /** World units per metre at p. */
  s(p: V3): number {
    return this.P.s(p);
  }

  /** A point on a wall from (u across the wall, v up): u is z on the side walls, x on the others. */
  onWall(wall: Wall, u: number, v: number, off = 0): V3 {
    const {w, d} = this.r;
    if (wall === 'left') return [off, v, u];
    if (wall === 'right') return [w - off, v, u];
    if (wall === 'back') return [u, v, d - off];
    return [u, v, off];
  }
  wallQuad(wall: Wall, u0: number, u1: number, v0: number, v1: number, off = 0): V3[] {
    return [this.onWall(wall, u0, v0, off), this.onWall(wall, u1, v0, off), this.onWall(wall, u1, v1, off),
      this.onWall(wall, u0, v1, off)];
  }

  // ---- the shell -------------------------------------------------------------------------------
  shell(m: Mats): void {
    const {w, h, d} = this.r;
    const P = this.P;
    const c = this.c;
    const z0 = Math.min(0, P.eye[2] - 3);
    const zn = Math.max(0, P.eye[2] + 0.6);
    const g = (a: V3, b: V3, base: RGB, n: V3, k0 = 0.03) => P.grad(c, a, b,
      [[0, css(shade(this.col(base, n, a), k0))], [1, css(this.col(base, n, b))]]);
    // ceiling, walls, floor (a convex box: no ordering needed between them)
    this.poly([[0, h, z0], [w, h, z0], [w, h, d], [0, h, d]], g([w / 2, h, zn], [w / 2, h, d], m.ceil, N.ceil));
    const walls: Array<[Wall, RGB]> = [['left', m.wall], ['right', m.wall], ['back', m.back ?? m.wall], ['front', m.front ?? m.wall]];
    for (const [wl, col] of walls) {
      const side = wl === 'left' || wl === 'right';
      const Q = side ? this.wallQuad(wl, z0, d, 0, h) : this.wallQuad(wl, 0, w, 0, h);
      const top = side ? this.onWall(wl, (zn + d) / 2, h) : this.onWall(wl, w / 2, h);
      const bot = side ? this.onWall(wl, (zn + d) / 2, 0) : this.onWall(wl, w / 2, 0);
      this.poly(Q, P.grad(c, top, bot, [[0, css(shade(this.col(col, N[wl], top), -0.02))], [0.5, css(this.col(col, N[wl], top))],
        [1, css(shade(this.col(col, N[wl], bot), -0.04))]]));
      if (m.dado) {
        const D = side ? this.wallQuad(wl, z0, d, 0, m.dado.h, 0.002) : this.wallQuad(wl, 0, w, 0, m.dado.h, 0.002);
        this.poly(D, this.S(m.dado.col, N[wl], bot));
        const L = side ? this.wallQuad(wl, z0, d, m.dado.h - 0.03, m.dado.h, 0.003) : this.wallQuad(wl, 0, w, m.dado.h - 0.03, m.dado.h, 0.003);
        this.poly(L, this.S(shade(m.dado.col, -0.1), N[wl], bot));
      }
      const sk = side ? this.wallQuad(wl, z0, d, 0, 0.1, 0.004) : this.wallQuad(wl, 0, w, 0, 0.1, 0.004);
      this.poly(sk, this.S(m.skirt ?? shade(m.dado?.col ?? col, -0.18), N[wl], bot));
    }
    this.poly([[0, 0, z0], [w, 0, z0], [w, 0, d], [0, 0, d]], g([w / 2, 0, zn], [w / 2, 0, d], m.floor, N.floor, 0.04));
    if (m.tiles && m.tiles > 0) {
      const t = m.tiles;
      c.beginPath();
      for (let z = Math.ceil(zn / t) * t; z < d; z += t) this.seg([0, 0.001, z], [w, 0.001, z]);
      for (let x = t; x < w; x += t) this.seg([x, 0.001, zn], [x, 0.001, d]);
      c.strokeStyle = css(shade(this.col(m.floor, N.floor), -0.12), 0.28);
      c.lineWidth = Math.max(0.7 / this.F.px(), 0.008 * this.s([w / 2, 0, d]));
      c.stroke();
      // a few tiles a shade off, and the sheen of the tubes on the floor
      for (let i = 0; i < 40; i++) {
        const x = Math.floor(rnd(i, 7) * w / t) * t;
        const z = Math.ceil(zn / t) * t + Math.floor(rnd(i, 8) * (d - zn) / t) * t;
        if (z + t > d) continue;
        this.poly([[x, 0.001, z], [x + t, 0.001, z], [x + t, 0.001, z + t], [x, 0.001, z + t]],
          css(rnd(i, 9) < 0.5 ? shade(m.floor, -0.1) : shade(m.floor, 0.08), 0.12));
      }
    }
    // occlusion along every inside corner
    const k = 0.32;
    const o = 0.45;
    this.ao([0, 0, d], [w, 0, d], [0, 0, -o], k);
    this.ao([0, 0, d], [w, 0, d], [0, o, 0], k);
    this.ao([0, h, d], [w, h, d], [0, -o, 0], k * 0.8);
    for (const x of [0, w]) {
      const s = x === 0 ? 1 : -1;
      this.ao([x, 0, z0], [x, 0, d], [s * o, 0, 0], k);
      this.ao([x, 0, z0], [x, 0, d], [0, o, 0], k);
      this.ao([x, h, z0], [x, h, d], [s * o, 0, 0], k * 0.7);
      this.ao([x, h, z0], [x, h, d], [0, -o, 0], k * 0.7);
      this.ao([x, 0, d], [x, h, d], [s * o, 0, 0], k * 0.8);
      this.ao([x, 0, d], [x, h, d], [0, 0, -o], k * 0.8);
    }
  }

  private seg(a: V3, b: V3): void {
    const c = this.c;
    const A = this.P.view(a);
    const B = this.P.view(b);
    const n = this.P.near;
    if (A[2] < n && B[2] < n) return;
    let p = a;
    let q = b;
    if (A[2] < n || B[2] < n) {
      const u = (n - A[2]) / (B[2] - A[2]);
      const m: V3 = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
      if (A[2] < n) p = m;
      else q = m;
    }
    const P0 = this.P.pt(p);
    const P1 = this.P.pt(q);
    c.moveTo(P0[0], P0[1]);
    c.lineTo(P1[0], P1[1]);
  }
  /** Stroke room segments [a, b] (one path). */
  lines(S: ReadonlyArray<readonly [V3, V3]>, style: string, w: number): void {
    const c = this.c;
    c.beginPath();
    for (const [a, b] of S) this.seg(a, b);
    c.strokeStyle = style;
    c.lineWidth = w;
    c.lineCap = 'round';
    c.stroke();
  }

  /** Soft occlusion along the edge a..b, fading over the offset dir. */
  ao(a: V3, b: V3, dir: V3, k: number): void {
    const P = this.P;
    const c = this.c;
    const add = (p: V3): V3 => [p[0] + dir[0], p[1] + dir[1], p[2] + dir[2]];
    const mid: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
    const ink = shade(look(this.F).amb, -0.35, 1.1);
    c.save();
    c.globalCompositeOperation = 'multiply';
    c.beginPath();
    if (P.quad(c, [a, b, add(b), add(a)])) {
      c.fillStyle = P.grad(c, mid, add(mid), [[0, css(mix([1, 1, 1], ink, k))], [1, 'rgba(255,255,255,1)']]);
      c.fill();
    }
    c.restore();
  }

  // ---- fittings ------------------------------------------------------------------------------------
  /** A fluorescent fixture along z (axis 'z') or x at the ceiling; on 0..1 lights it. */
  tube(x: number, z: number, len: number, on: number, axis: 'x' | 'z' = 'z', col: RGB = C('#EAF6FF')): void {
    const h = this.r.h;
    const a: V3 = axis === 'z' ? [x - 0.08, h - 0.07, z - len / 2] : [x - len / 2, h - 0.07, z - 0.08];
    const b: V3 = axis === 'z' ? [x + 0.08, h, z + len / 2] : [x + len / 2, h, z + 0.08];
    this.box(a, b, C('#E8E6E0'));
    const e = emit(this.F, col);
    const lo: V3 = axis === 'z' ? [x, h - 0.075, z - len / 2 + 0.05] : [x - len / 2 + 0.05, h - 0.075, z];
    const hi: V3 = axis === 'z' ? [x, h - 0.075, z + len / 2 - 0.05] : [x + len / 2 - 0.05, h - 0.075, z];
    const s = this.s([x, h, z]);
    this.lines([[lo, hi]], css(on > 0.05 ? mix(C('#C8CCD0'), e, on) : this.col(C('#D8D8D4'), N.ceil)), Math.max(1, 0.05 * s));
    if (on > 0.05) {
      const c = this.c;
      for (let i = 0; i <= 3; i++) {
        const p = this.P.pt([lo[0] + (hi[0] - lo[0]) * i / 3, lo[1], lo[2] + (hi[2] - lo[2]) * i / 3]);
        glowAt(c, p[0], p[1], 0.55 * s, e, 0.22 * on);
      }
    }
  }

  /** A window in a wall from (u0, v0) to (u1, v1) (see WinSpec); returns the glass's world corners. */
  window(wall: Wall, u0: number, u1: number, v0: number, v1: number, o: WinSpec = {}): Pt[] {
    const c = this.c;
    const F = this.F;
    const dep = o.depth ?? 0.22;
    const G = this.wallQuad(wall, u0, u1, v0, v1, -dep);
    const G2 = G.map((p) => this.P.pt(p));
    const xs = G2.map((p) => p[0]);
    const ys = G2.map((p) => p[1]);
    const bb: [number, number, number, number] = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    c.save();
    c.beginPath();
    this.P.quad(c, G);
    c.clip();
    const L = F.light;
    if (o.outside) o.outside(bb);
    else {
      const g = c.createLinearGradient(0, bb[1], 0, bb[3]);
      g.addColorStop(0, css(L.zenith));
      g.addColorStop(0.7, css(L.upper));
      g.addColorStop(1, css(L.horizon));
      c.fillStyle = g;
      c.fillRect(bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]);
    }
    const gl = o.glass ?? 0.25;
    if (gl > 0) {
      c.fillStyle = css(mix(L.upper, [1, 1, 1], 0.4), gl * 0.35);
      const wv = bb[2] - bb[0];
      c.beginPath();
      c.moveTo(bb[0] + wv * 0.1, bb[3]);
      c.lineTo(bb[0] + wv * 0.45, bb[1]);
      c.lineTo(bb[0] + wv * 0.6, bb[1]);
      c.lineTo(bb[0] + wv * 0.25, bb[3]);
      c.fill();
    }
    c.restore();
    // frame bars in the glass plane
    const fc = o.frame ?? C('#EEEDE8');
    const n = N[wall];
    const ft = 0.045;
    const bars: V3[][] = [];
    for (const f of o.bars ?? [0.5]) {
      const u = u0 + (u1 - u0) * f;
      bars.push(this.wallQuad(wall, u - ft / 2, u + ft / 2, v0, v1, -dep + 0.01));
    }
    for (const f of o.rails ?? []) {
      const v = v1 - (v1 - v0) * f;
      bars.push(this.wallQuad(wall, u0, u1, v - ft / 2, v + ft / 2, -dep + 0.01));
    }
    bars.push(this.wallQuad(wall, u0, u1, v0, v0 + ft, -dep + 0.01), this.wallQuad(wall, u0, u1, v1 - ft, v1, -dep + 0.01),
      this.wallQuad(wall, u0, u0 + ft, v0, v1, -dep + 0.01), this.wallQuad(wall, u1 - ft, u1, v0, v1, -dep + 0.01));
    const mid = this.onWall(wall, (u0 + u1) / 2, (v0 + v1) / 2);
    for (const B of bars) this.poly(B, this.S(fc, n, mid));
    // reveals: the wall's thickness around the opening
    const rv = (a0: number, a1: number, b0: number, b1: number, nn: V3) => {
      const A = this.wallQuad(wall, a0, a1, b0, b1, 0);
      const B = this.wallQuad(wall, a0, a1, b0, b1, -dep);
      return [A, B, nn] as const;
    };
    const wallBase = C('#E6E1D6');
    const sides: Array<readonly [V3[], V3[], V3]> = [rv(u0, u1, v0, v0, [0, 1, 0]), rv(u0, u1, v1, v1, [0, -1, 0]),
      rv(u0, u0, v0, v1, wall === 'back' || wall === 'front' ? [1, 0, 0] : [0, 0, 1]),
      rv(u1, u1, v0, v1, wall === 'back' || wall === 'front' ? [-1, 0, 0] : [0, 0, -1])];
    for (const [A, B, nn] of sides) {
      const Q: V3[] = [A[0], A[1], B[1], B[0]];
      if (A[0][0] === A[1][0] && A[0][1] === A[1][1] && A[0][2] === A[1][2]) {
        Q.splice(0, 4, A[0], A[3], B[3], B[0]);
      }
      this.poly(Q, this.S(wallBase, nn, mid));
    }
    if (o.sill !== false) {
      const s0 = this.onWall(wall, u0 - 0.06, v0 - 0.04, -0.02);
      const s1 = this.onWall(wall, u1 + 0.06, v0, 0.12);
      this.box([Math.min(s0[0], s1[0]), s0[1], Math.min(s0[2], s1[2])], [Math.max(s0[0], s1[0]), s1[1], Math.max(s0[2], s1[2])],
        C('#E8E4DA'));
    }
    if (o.curtain) this.curtains(wall, u0, u1, v0, v1, o.curtain);
    if (o.sun && (o.sunA ?? 0.3) > 0.01) {
      const S = G.map((p) => castOnto(p, o.sun!, 1, 0.002));
      if (S.every((p) => p[0] >= -0.01 && p[0] <= this.r.w + 0.01 && p[2] <= this.r.d)) {
        c.save();
        c.globalCompositeOperation = 'lighter';
        this.poly(S, css(emit(F, o.sunCol ?? WARM), o.sunA ?? 0.3));
        c.restore();
      }
    }
    return G2;
  }

  /** Curtains gathered on both sides of a window, l and r the drawn share (0..0.5) of each. */
  curtains(wall: Wall, u0: number, u1: number, v0: number, v1: number, o: {col: RGB; l: number; r: number}): void {
    const n = N[wall];
    const w = u1 - u0;
    const mid = this.onWall(wall, (u0 + u1) / 2, (v0 + v1) / 2);
    for (const [a, b, s] of [[u0 - 0.12, u0 + w * o.l, 1], [u1 - w * o.r, u1 + 0.12, -1]] as const) {
      if (b - a < 0.05) continue;
      const folds = Math.max(3, Math.round((b - a) / 0.12));
      for (let i = 0; i < folds; i++) {
        const fa = a + (b - a) * i / folds;
        const fb = a + (b - a) * (i + 1) / folds;
        const lit = i % 2 === 0 ? 1 : 0.7;
        this.poly(this.wallQuad(wall, fa, fb, v0 - 0.15, v1 + 0.08, 0.06 + 0.03 * (i % 2)),
          css(shade(this.col(o.col, n, mid), lit > 0.9 ? 0 : -0.07)));
      }
      void s;
    }
    this.poly(this.wallQuad(wall, u0 - 0.2, u1 + 0.2, v1 + 0.08, v1 + 0.12, 0.08), this.S(C('#9A9690'), n, mid));
  }

  /** A wall clock (a circle of radius r metres on a wall, at (u, v)); sec is the time shown in
   *  seconds of a 12-hour face. Returns its centre and radius in world units. */
  clock(wall: Wall, u: number, v: number, r: number, sec: number): {c: Pt; r: number} {
    const n = N[wall];
    const ring = (rad: number, off: number): V3[] => Array.from({length: 28}, (_, i) => {
      const a = (i / 28) * TAU;
      return this.onWall(wall, u + Math.cos(a) * rad * (wall === 'right' || wall === 'back' ? -1 : 1), v + Math.sin(a) * rad, off);
    });
    const mid = this.onWall(wall, u, v);
    this.poly(ring(r, 0.03), this.S(C('#3C3E44'), n, mid));
    this.poly(ring(r * 0.88, 0.035), this.S(C('#F6F4EE'), n, mid));
    const ink = css(this.col(C('#2A2A30'), n, mid));
    const hand = (ang: number, len: number, wid: number) => {
      const a = Math.PI / 2 - ang;
      const flip = wall === 'right' || wall === 'back' ? -1 : 1;
      const tip = this.onWall(wall, u + Math.cos(a) * len * flip, v + Math.sin(a) * len, 0.04);
      const tail = this.onWall(wall, u - Math.cos(a) * len * 0.15 * flip, v - Math.sin(a) * len * 0.15, 0.04);
      this.lines([[tail, tip]], ink, Math.max(1, wid * this.s(mid)));
    };
    const ticks: Array<[V3, V3]> = [];
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * TAU;
      const flip = wall === 'right' || wall === 'back' ? -1 : 1;
      ticks.push([this.onWall(wall, u + Math.cos(a) * r * 0.72 * flip, v + Math.sin(a) * r * 0.72, 0.036),
        this.onWall(wall, u + Math.cos(a) * r * 0.82 * flip, v + Math.sin(a) * r * 0.82, 0.036)]);
    }
    this.lines(ticks, ink, Math.max(0.8, 0.02 * this.s(mid)));
    hand(((sec / 43200) % 1) * TAU, r * 0.45, 0.03);
    hand(((sec / 3600) % 1) * TAU, r * 0.68, 0.022);
    hand(((sec / 60) % 1) * TAU, r * 0.75, 0.008);
    const q = this.pt(mid);
    return {c: q, r: r * this.s(mid)};
  }

  /** A ceiling fan at (x, z): three blades turned by ang (radians); fast spin shows a soft disc. */
  fan(x: number, z: number, r: number, ang: number, spin = 0): void {
    const y = this.r.h - 0.55;
    const hub: V3 = [x, y, z];
    this.lines([[[x, this.r.h, z], hub]], this.S(C('#E6E4DE'), [0, 0, -1], hub), Math.max(1, 0.03 * this.s(hub)));
    const blur = clamp((Math.abs(spin) - 4) / 10);
    const ring: V3[] = Array.from({length: 24}, (_, i) => [x + Math.cos(i / 24 * TAU) * r, y, z + Math.sin(i / 24 * TAU) * r]);
    if (blur > 0.02) this.poly(ring, this.S(C('#DCDDD8'), [0, -1, 0], hub, 0.25 * blur));
    for (let i = 0; i < 3; i++) {
      const a = ang + (i * TAU) / 3;
      const B: V3[] = [];
      for (const [u, wv] of [[0.12, -0.05], [1, -0.09], [1, 0.09], [0.12, 0.05]] as const) {
        const ca = Math.cos(a);
        const sa = Math.sin(a);
        B.push([x + ca * u * r - sa * wv * r, y, z + sa * u * r + ca * wv * r]);
      }
      this.poly(B, this.S(C('#E9E7E0'), [0, -1, 0], hub, 1 - 0.7 * blur));
    }
    this.box([x - 0.08, y - 0.06, z - 0.08], [x + 0.08, y + 0.04, z + 0.08], C('#D8D6CE'));
  }

  /** A blackboard on a wall with abstract chalk marks (strokes, never characters); alpha of the
   *  marks 0..1 (a cleaned board keeps a haze). */
  blackboard(wall: Wall, u0: number, u1: number, v0: number, v1: number, marks = 1, seed = 0): void {
    const n = N[wall];
    const mid = this.onWall(wall, (u0 + u1) / 2, (v0 + v1) / 2);
    this.poly(this.wallQuad(wall, u0 - 0.06, u1 + 0.06, v0 - 0.06, v1 + 0.06, 0.01), this.S(C('#8A7A62'), n, mid));
    this.poly(this.wallQuad(wall, u0, u1, v0, v1, 0.015), this.S(C('#2F4A3E'), n, mid));
    this.poly(this.wallQuad(wall, u0 + (u1 - u0) * 0.1, u0 + (u1 - u0) * 0.5, v0 + 0.1, v1 - 0.15, 0.016),
      this.S(C('#3E5A4C'), n, mid, 0.5));
    const S: Array<[V3, V3]> = [];
    const rows = 5;
    for (let j = 0; j < rows; j++) {
      const v = v1 - 0.25 - j * (v1 - v0 - 0.4) / (rows - 1);
      let u = u0 + 0.2 + rnd(j, seed) * 0.4;
      const end = u1 - 0.2 - rnd(j, seed + 1) * (u1 - u0) * 0.4;
      let i = 0;
      while (u < end) {
        const l = 0.05 + 0.12 * rnd(i + j * 50, seed + 2);
        const dv = (rnd(i + j * 50, seed + 3) - 0.5) * 0.08;
        S.push([this.onWall(wall, u, v + dv, 0.02), this.onWall(wall, u + l, v - dv, 0.02)]);
        u += l + 0.04 + (rnd(i + j * 50, seed + 4) < 0.15 ? 0.25 : 0.03);
        i++;
      }
    }
    if (marks > 0.01) this.lines(S, css(this.col(C('#F2F0E6'), n, mid), 0.75 * marks), Math.max(0.8, 0.018 * this.s(mid)));
    // the chalk tray
    const a = this.onWall(wall, u0, v0 - 0.08, 0);
    const b = this.onWall(wall, u1, v0 - 0.04, 0.08);
    this.box([Math.min(a[0], b[0]), a[1], Math.min(a[2], b[2])], [Math.max(a[0], b[0]), b[1], Math.max(a[2], b[2])], C('#8A7A62'));
  }

  /** A poster or notice on a wall: a pale sheet with blocks of colour and bars of abstract marks. */
  poster(wall: Wall, u: number, v: number, w: number, h: number, seed = 0, col?: RGB): void {
    const n = N[wall];
    const mid = this.onWall(wall, u, v);
    const base = col ?? C(['#F4F0E4', '#E8EEF2', '#F6E8D0', '#E2EAD8'][Math.floor(rnd(seed, 1) * 4)]);
    this.poly(this.wallQuad(wall, u - w / 2, u + w / 2, v - h / 2, v + h / 2, 0.008), this.S(base, n, mid));
    const acc = C(['#C8352B', '#2F6AAE', '#E7B43A', '#2E8A5C'][Math.floor(rnd(seed, 2) * 4)]);
    this.poly(this.wallQuad(wall, u - w * 0.4, u + w * 0.4, v + h * 0.18, v + h * 0.42, 0.01), this.S(acc, n, mid));
    const S: Array<[V3, V3]> = [];
    for (let j = 0; j < 4; j++) {
      const vv = v + h * (0.05 - j * 0.11);
      S.push([this.onWall(wall, u - w * 0.38, vv, 0.01), this.onWall(wall, u - w * 0.38 + w * (0.4 + 0.36 * rnd(j, seed + 3)), vv, 0.01)]);
    }
    this.lines(S, this.S(C('#6A6A72'), n, mid, 0.7), Math.max(0.7, 0.012 * this.s(mid)));
  }
}

export {N as NORMALS};
