/**
 * sets/persp: a pinhole camera for interiors and three-quarter views, in room metres.
 *
 * Room coordinates: x across (metres, 0 at the left wall), y up from the floor, z away from the
 * camera's side of the room (0 at the front plane). `new Persp({x, y, f, eye, yaw, pitch})` shows
 * the room so that the line of sight lands on world point (x, y); f is world units per metre at
 * 1 m in front of the eye (the lens: 900 a normal lens at rest zoom, 600 wide). The eye stands at
 * `eye` (metres), turned by `yaw` (radians, + to the right) and `pitch` (+ up).
 *
 *   const P = new Persp({x: 960, y: 560, f: 820, eye: [4.5, 1.35, -1.2]});
 *   P.pt([1, 0.75, 3])         world point of a desk corner
 *   P.s([1, 0.75, 3])          world units per metre there (scale a figure standing there by it)
 *   P.box(c, [x0, y0, z0], [x1, y1, z1], (n) => colourFor(n))   the faces that face the eye
 *   P.quad(c, [a, b, cc, d])   a polygon (clipped at the near plane) as a subpath; false if unseen
 *
 * Shading: `lightW(n, key)` is the share of the key a face with outward normal n takes when the
 * key comes from direction `key` (toward the light); feed it to `surf` (sets/paint).
 */
import type {Pt} from '../core';
import {clamp} from '../core';
import type {Ctx} from './paint';

export type V3 = readonly [number, number, number];

export const v3 = (x: number, y: number, z: number): V3 => [x, y, z];
export const norm = (a: V3): V3 => {
  const l = Math.hypot(a[0], a[1], a[2]) || 1;
  return [a[0] / l, a[1] / l, a[2] / l];
};
export const dot = (a: V3, b: V3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

/** The share of a key light from direction `key` (toward the light) on a face with normal n:
 *  a little wrap so faces just turned away are not black. */
export const lightW = (n: V3, key: V3, wrap = 0.25): number => clamp((dot(n, norm(key)) + wrap) / (1 + wrap));

export interface PerspOpts {
  x: number; y: number; // world point the line of sight lands on
  f: number; // world units per metre at 1 m
  eye: V3;
  yaw?: number;
  pitch?: number;
  near?: number;
}

export class Persp {
  readonly x: number;
  readonly y: number;
  readonly f: number;
  readonly eye: V3;
  readonly near: number;
  private readonly R: number[];

  constructor(o: PerspOpts) {
    this.x = o.x;
    this.y = o.y;
    this.f = o.f;
    this.eye = o.eye;
    this.near = o.near ?? 0.12;
    const ya = o.yaw ?? 0;
    const pi = o.pitch ?? 0;
    const cy = Math.cos(ya);
    const sy = Math.sin(ya);
    const cp = Math.cos(pi);
    const sp = Math.sin(pi);
    // rows: right, up, forward
    this.R = [cy, 0, -sy, -sy * sp, cp, -cy * sp, sy * cp, sp, cy * cp];
  }

  /** Camera space: x right, y up, z forward (metres). */
  view(p: V3): V3 {
    const dx = p[0] - this.eye[0];
    const dy = p[1] - this.eye[1];
    const dz = p[2] - this.eye[2];
    const R = this.R;
    return [R[0] * dx + R[1] * dy + R[2] * dz, R[3] * dx + R[4] * dy + R[5] * dz, R[6] * dx + R[7] * dy + R[8] * dz];
  }

  private proj(v: V3): Pt {
    const z = Math.max(v[2], this.near);
    return [this.x + (this.f * v[0]) / z, this.y - (this.f * v[1]) / z];
  }

  pt(p: V3): Pt {
    return this.proj(this.view(p));
  }

  /** Distance in front of the eye (painter's order: larger first). */
  depth(p: V3): number {
    return this.view(p)[2];
  }

  /** World units per metre at p. */
  s(p: V3): number {
    return this.f / Math.max(this.view(p)[2], this.near);
  }

  /** A polygon clipped at the near plane, added as a subpath. False when nothing is in front. */
  quad(c: Ctx | Path2D, P: ReadonlyArray<V3>): boolean {
    const V = P.map((p) => this.view(p));
    const n = this.near;
    const out: V3[] = [];
    for (let i = 0; i < V.length; i++) {
      const a = V[i];
      const b = V[(i + 1) % V.length];
      const ia = a[2] >= n;
      const ib = b[2] >= n;
      if (ia) out.push(a);
      if (ia !== ib) {
        const u = (n - a[2]) / (b[2] - a[2]);
        out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, n]);
      }
    }
    if (out.length < 3) return false;
    const q = out.map((v) => this.proj(v));
    c.moveTo(q[0][0], q[0][1]);
    for (let i = 1; i < q.length; i++) c.lineTo(q[i][0], q[i][1]);
    c.closePath();
    return true;
  }

  /** Fill a polygon with a style. */
  fill(c: Ctx, P: ReadonlyArray<V3>, style: string | CanvasGradient): void {
    c.beginPath();
    if (this.quad(c, P)) {
      c.fillStyle = style;
      c.fill();
    }
  }

  /** An axis-aligned box a..b: each face that faces the eye, coloured by its outward normal. */
  box(c: Ctx, a: V3, b: V3, col: (n: V3) => string | CanvasGradient | null): void {
    const [x0, y0, z0] = a;
    const [x1, y1, z1] = b;
    const e = this.eye;
    const faces: Array<[V3, V3[]]> = [];
    if (e[2] < z0) faces.push([[0, 0, -1], [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]]]);
    if (e[2] > z1) faces.push([[0, 0, 1], [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]]]);
    if (e[0] < x0) faces.push([[-1, 0, 0], [[x0, y0, z0], [x0, y1, z0], [x0, y1, z1], [x0, y0, z1]]]);
    if (e[0] > x1) faces.push([[1, 0, 0], [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]]]);
    if (e[1] > y1) faces.push([[0, 1, 0], [[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]]]);
    if (e[1] < y0) faces.push([[0, -1, 0], [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]]]);
    for (const [n, P] of faces) {
      const s = col(n);
      if (s) this.fill(c, P, s);
    }
  }

  /** The world-space linear gradient between two room points. */
  grad(c: Ctx, a: V3, b: V3, stops: ReadonlyArray<readonly [number, string]>): CanvasGradient {
    const A = this.pt(a);
    const B = this.pt(b);
    const g = c.createLinearGradient(A[0], A[1], B[0], B[1]);
    for (const [u, s] of stops) g.addColorStop(clamp(u), s);
    return g;
  }
}

/** Where a light ray from direction `key` (toward the light) through point p hits the plane
 *  axis = v (axis 0 x, 1 y, 2 z): a window's light patch on the floor or a wall. */
export function castOnto(p: V3, key: V3, axis: 0 | 1 | 2, v: number): V3 {
  const d = key[axis] || 1e-6;
  const u = (v - p[axis]) / d;
  return [p[0] + key[0] * u, p[1] + key[1] * u, p[2] + key[2] * u];
}
