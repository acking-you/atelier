/**
 * Things a figure wears that are not clothes: what hangs on the back (a school backpack, a laptop
 * backpack), what sits on the head (the straw hat, a cap) and round the neck (headphones, a work
 * lanyard with its badge, a scarf). Drawn by person() at the right depth; the same pen and light.
 */
import {Pt, RGB, hex, lerp, mix} from '../core';
import {Pen, Tones, ell} from './paint';
import type {Skel} from './rig';
import type {Outfit, Spec} from './figure';

export const STRAW = hex('#E8C66A');
export const STRAW_BAND = hex('#C8503C');

/** The collar seen from behind (a hoodie's hood lying on the back): in front of the neck and under
 *  the nape's tufts, so a figure seen from behind has a neck, a collar and sloping shoulders. */
export function drawBackCollar(pen: Pen, sk: Skel, fit: Outfit): void {
  const B = sk.body;
  const top = fit.top;
  const ax = sk.neck.x - sk.hip.x;
  const ay = sk.neck.y - sk.hip.y;
  const len = Math.hypot(ax, ay) || 1;
  const ux = ax / len;
  const uy = ay / len;
  const cy = Math.abs(Math.cos(sk.yaw));
  const sy = Math.abs(Math.sin(sk.yaw));
  const bulk = top === 'coat' ? 1.22 : top === 'hoodie' || top === 'jacket' || top === 'sweater' ? 1.06 : 1;
  const wS = Math.hypot(B.sw * cy, B.bd * 1.05 * sy) * bulk;
  const u = B.u;
  // s across the back, k up along the torso from the neck base (world units)
  const at = (s: number, k: number): Pt => [sk.neck.x - uy * s + ux * k, sk.neck.y + ux * s + uy * k];
  const T = pen.tones(top === 'track' ? fit.top2 ?? fit.topCol : top === 'shirt' ? mix(fit.topCol, [1, 1, 1], 0.2)
    : fit.topCol);
  if (top === 'hoodie' || top === 'gown') {
    // the hood lies on the upper back: a soft U from shoulder to shoulder, its opening's rim inside
    const H = pen.tones(fit.topCol, 0.92);
    const w = wS * 0.66;
    const d = u * (top === 'gown' ? 0.5 : 0.42);
    const P: Pt[] = [at(-w, u * 0.06), at(-w * 1.05, -d * 0.55), at(0, -d), at(w * 1.05, -d * 0.55), at(w, u * 0.06),
      at(0, u * 0.1)];
    pen.shape((c, dx, dy) => {
      c.moveTo(P[0][0] + dx, P[0][1] + dy);
      c.bezierCurveTo(P[1][0] + dx, P[1][1] + dy, P[2][0] - (P[3][0] - P[1][0]) * 0.3 + dx, P[2][1] + dy, P[2][0] + dx,
        P[2][1] + dy);
      c.bezierCurveTo(P[2][0] + (P[3][0] - P[1][0]) * 0.3 + dx, P[2][1] + dy, P[3][0] + dx, P[3][1] + dy, P[4][0] + dx,
        P[4][1] + dy);
      c.quadraticCurveTo(P[5][0] + dx, P[5][1] + dy, P[0][0] + dx, P[0][1] + dy);
      c.closePath();
    }, H, w * 0.6, 0.9);
    if (!pen.cheap) {
      pen.stroke([at(-w * 0.62, u * 0.02), at(-w * 0.5, -d * 0.45), at(0, -d * 0.7), at(w * 0.5, -d * 0.45),
        at(w * 0.62, u * 0.02)], pen.lw * 1.3, H.inkS, 0.3, 0.3, 0.3);
    }
    return;
  }
  const hgt = u * (top === 'track' ? 0.11 : top === 'coat' ? 0.15 : top === 'shirt' || top === 'jacket' ? 0.09
    : top === 'sweater' ? 0.06 : 0.045);
  const w0 = wS * (top === 'coat' ? 0.5 : 0.42);
  const w1 = w0 * (top === 'track' || top === 'coat' ? 0.86 : 0.9);
  // from the three-quarter back the collar goes round the neck behind the jaw on the face's side
  const fs = Math.sin(sk.yaw) >= 0 ? 1 : -1;
  const wf = lerp(1, Math.min(1, (B.R * 0.24) / w0), Math.min(1, sy * 1.6));
  const at2 = (s: number, k: number): Pt => at(s * fs > 0 ? s * wf : s, k);
  band(pen, at2, w0, w1, -u * 0.035, hgt, T);
  if (top === 'shirt' && !pen.cheap) {
    // the collar's fold: its top edge turned down over the band
    pen.stroke([at2(-w1 * 0.95, hgt * 0.45), at2(0, hgt * 0.35), at2(w1 * 0.95, hgt * 0.45)], pen.lw * 0.9, T.inkS, 0.2,
      0.2, 0.4);
  }
}

/** A hoodie's hood seen from the front and the side: a soft roll behind the neck (from behind the
 *  back collar draws it lying on the back). */
export function drawHood(pen: Pen, sk: Skel, fit: Outfit): void {
  const B = sk.body;
  const T = pen.tones(fit.topCol, 0.85);
  const n = sk.neck;
  const s = Math.sin(sk.yaw);
  const back = -s * B.R * 0.4;
  pen.shape((c, dx, dy) => ell(c, n.x + back + dx, n.y + B.R * 0.08 + dy, B.R * (0.62 + 0.15 * Math.abs(s)),
    B.R * 0.38), T, B.R * 0.5);
}

/** A collar band across the back of the neck: bottom edge at k0 (half width w0), height hgt. */
function band(pen: Pen, at: (s: number, k: number) => Pt, w0: number, w1: number, k0: number, hgt: number,
  T: Tones): void {
  const a = at(-w0, k0 + hgt * 0.15);
  const b = at(0, k0 - hgt * 0.1);
  const e = at(w0, k0 + hgt * 0.15);
  const f = at(w1, k0 + hgt);
  const g = at(0, k0 + hgt * 0.8);
  const h = at(-w1, k0 + hgt);
  pen.shape((c, dx, dy) => {
    c.moveTo(a[0] + dx, a[1] + dy);
    c.quadraticCurveTo(b[0] + dx, b[1] + dy, e[0] + dx, e[1] + dy);
    c.lineTo(f[0] + dx, f[1] + dy);
    c.quadraticCurveTo(g[0] + dx, g[1] + dy, h[0] + dx, h[1] + dy);
    c.closePath();
  }, T, w0 * 0.4, 0.8, 0.6);
}

/** The point on a figure's back at height k of the torso and out by `out` (body units) behind it:
 *  it follows the torso's lean, so a bag rides on the back of a leaning rider. */
export function onBack(sk: Skel, k: number, out: number): {x: number; y: number; d: number} {
  const [, uy, uz] = sk.up;
  // up along the torso (0, uy, uz), and the back's normal behind it (0, -uz, uy)
  return sk.P(0, uy * k - out * uz, uz * k + out * uy);
}

/** The backpack. front: true when it is on the camera's side of the body (back views). */
export function drawBack(pen: Pen, sk: Skel, fit: Outfit, front: boolean): void {
  const B = sk.body;
  const T = pen.tones(fit.backCol ?? hex('#3A5A8C'), front ? 1 : 0.85);
  const laptop = fit.back === 'laptop';
  const s = Math.sin(sk.yaw);
  const cz = Math.cos(sk.yaw);
  const w = B.sw * (laptop ? 1.05 : 0.95) * (0.45 + 0.55 * Math.abs(cz)) + B.bd * 0.5 * Math.abs(s);
  const hgt = B.T * (laptop ? 0.78 : 0.72);
  const c0 = onBack(sk, B.T * 0.55, B.bd * (1.05 + (laptop ? 0.25 : 0.4)));
  const x = c0.x;
  const y = c0.y;
  const r = w * (laptop ? 0.25 : 0.45);
  // in side views the bag tilts with the back (a leaning rider), the light's offset kept in world axes
  const rot = Math.asin(Math.max(-1, Math.min(1, sk.up[2]))) * s;
  const ca = Math.cos(rot);
  const sa = Math.sin(rot);
  const rr = (c: CanvasRenderingContext2D, px: number, py: number, ww: number, hh: number, rad: number, dx: number,
    dy: number) => {
    // a rounded rectangle centred on (px, py) in the bag's frame, rotated about the bag's centre
    const ox = dx * ca + dy * sa;
    const oy = -dx * sa + dy * ca;
    const P: Pt[] = [];
    const q = Math.min(rad, ww / 2, hh / 2);
    const corner = (cx: number, cy: number, a0: number) => {
      for (let i = 0; i <= 3; i++) {
        const a = a0 + (i / 3) * Math.PI / 2;
        P.push([cx + Math.cos(a) * q, cy + Math.sin(a) * q]);
      }
    };
    corner(px + ww / 2 - q, py - hh / 2 + q, -Math.PI / 2);
    corner(px + ww / 2 - q, py + hh / 2 - q, 0);
    corner(px - ww / 2 + q, py + hh / 2 - q, Math.PI / 2);
    corner(px - ww / 2 + q, py - hh / 2 + q, Math.PI);
    P.forEach(([u, v], i) => {
      const X = x + (u + ox) * ca - (v + oy) * sa;
      const Y = y + (u + ox) * sa + (v + oy) * ca;
      if (i === 0) c.moveTo(X, Y);
      else c.lineTo(X, Y);
    });
    c.closePath();
  };
  pen.shape((c, dx, dy) => rr(c, 0, 0, 2 * w, hgt, r, dx, dy), T, w);
  if (front || Math.abs(s) > 0.5) {
    // the front pocket and its zip
    const pw = w * 0.72;
    const ph = hgt * 0.42;
    const px = front ? 0 : -s * w * 0.12;
    pen.shape((c, dx, dy) => rr(c, px, hgt * 0.02 + ph / 2, 2 * pw, ph, r * 0.6, dx, dy), T, pw, 0.7, 0.6);
    const zl = (u: number, v: number): Pt => [x + u * ca - v * sa, y + u * sa + v * ca];
    pen.line([zl(px - pw * 0.7, hgt * 0.1), zl(px + pw * 0.7, hgt * 0.1)], pen.lw, T.inkS);
  }
}

/** A hat at the hat point (world), rotated with the head; `kind` 'straw' or 'cap'. */
export function drawHat(pen: Pen, kind: 'straw' | 'cap', at: Pt, R: number, rot: number, yaw: number, sway: number,
  tint: RGB): void {
  const c = pen.c;
  c.save();
  c.translate(at[0], at[1]);
  c.rotate(rot - sway * 0.25);
  if (kind === 'straw') strawHat(pen, R, yaw, 0);
  else cap(pen, R, yaw, tint);
  c.restore();
}

/** The straw hat in its own frame (origin the crown's base centre); tip tilts the brim (rad). */
export function strawHat(pen: Pen, R: number, yaw: number, tip: number): void {
  const T = pen.tones(STRAW);
  const band = pen.tones(STRAW_BAND);
  const bw = R * 1.62;
  const bh = R * (0.2 + 0.12 * Math.abs(Math.cos(yaw)) + 0.15 * Math.abs(Math.sin(tip)));
  // brim (behind half), crown, band, brim front edge
  pen.shape((c, dx, dy) => ell(c, dx, R * 0.08 + dy, bw, bh, tip * 0.3), T, bw * 0.4);
  const cw = R * 0.86;
  const ch = R * 0.62;
  pen.shape((c, dx, dy) => {
    c.moveTo(-cw + dx, R * 0.08 + dy);
    c.bezierCurveTo(-cw * 1.02 + dx, -ch * 0.8 + dy, -cw * 0.6 + dx, -ch + dy, dx, -ch * 1.02 + dy);
    c.bezierCurveTo(cw * 0.6 + dx, -ch + dy, cw * 1.02 + dx, -ch * 0.8 + dy, cw + dx, R * 0.08 + dy);
    c.ellipse(dx, R * 0.08 + dy, cw, bh * 0.45, 0, 0, Math.PI, false);
    c.closePath();
  }, T, cw);
  pen.shape((c, dx, dy) => {
    c.moveTo(-cw * 1.0 + dx, -R * 0.02 + dy);
    c.ellipse(dx, -R * 0.02 + dy, cw * 1.0, bh * 0.45, 0, Math.PI, 0, true);
    c.lineTo(cw * 1.0 + dx, -R * 0.2 + dy);
    c.ellipse(dx, -R * 0.2 + dy, cw * 0.99, bh * 0.4, 0, 0, Math.PI, false);
    c.closePath();
  }, band, cw * 0.3, 0.6, 0.6);
  // weave hint: two thin lines on the brim
  const ga = pen.c.globalAlpha;
  pen.c.globalAlpha = ga * 0.55;
  pen.stroke([[-bw * 0.8, R * 0.08 + bh * 0.45], [0, R * 0.08 + bh * 0.82], [bw * 0.8, R * 0.08 + bh * 0.45]],
    pen.lw * 0.9, T.inkS, 0.2, 0.2, 0.2);
  pen.c.globalAlpha = ga;
}

function cap(pen: Pen, R: number, yaw: number, tint: RGB): void {
  const T = pen.tones(mix(tint, hex('#22252E'), 0.85));
  const s = Math.sin(yaw);
  // a mortarboard: the skull cap and the board
  pen.shape((c, dx, dy) => {
    c.moveTo(-R * 0.92 + dx, R * 0.15 + dy);
    c.quadraticCurveTo(dx, -R * 0.35 + dy, R * 0.92 + dx, R * 0.15 + dy);
    c.lineTo(R * 0.9 + dx, -R * 0.1 + dy);
    c.lineTo(-R * 0.9 + dx, -R * 0.1 + dy);
    c.closePath();
  }, T, R * 0.5);
  const bw = R * 1.35;
  const bh = R * 0.32 * (0.4 + 0.6 * Math.abs(Math.cos(yaw)));
  pen.shape((c, dx, dy) => {
    c.moveTo(-bw + dx, -R * 0.18 + dy);
    c.lineTo(s * R * 0.1 + dx, -R * 0.18 - bh + dy);
    c.lineTo(bw + dx, -R * 0.18 + dy);
    c.lineTo(s * R * 0.1 + dx, -R * 0.18 + bh + dy);
    c.closePath();
  }, T, bw * 0.5);
  const gold = pen.tones(hex('#E8B84A'));
  pen.line([[s * R * 0.1, -R * 0.18], [bw * 0.75, -R * 0.1], [bw * 0.8, R * 0.35]], pen.lw * 1.4, gold.litS);
}

export function drawNeckwear(pen: Pen, sk: Skel, fit: Outfit, spec: Spec): void {
  const B = sk.body;
  const n = sk.neck;
  const s = Math.sin(sk.yaw);
  const cz = Math.cos(sk.yaw);
  if (fit.neck === 'headphones') {
    const T = pen.tones(hex('#2C2E36'));
    const w = B.R * 0.62 * (0.5 + 0.5 * Math.abs(cz)) + B.R * 0.2;
    const y = n.y + B.R * 0.05;
    pen.stroke([[n.x - w, y - B.R * 0.1], [n.x + s * B.R * 0.2, y + B.R * 0.3], [n.x + w, y - B.R * 0.1]],
      B.R * 0.1, T.inkS, 0.1, 0.1, 0.8);
    for (const sg of [-1, 1]) {
      const ex = n.x + sg * w + s * B.R * 0.05;
      const vis = Math.abs(s) < 0.6 || sg === Math.sign(s) || cz < 0;
      if (!vis) continue;
      pen.shape((c, dx, dy) => ell(c, ex + dx, y + dy, B.R * 0.17 * (0.5 + 0.5 * Math.abs(s)), B.R * 0.22), T, B.R * 0.2,
        0.8);
    }
    return;
  }
  if (fit.neck === 'lanyard') {
    if (cz < -0.2) {
      const T = pen.tones(hex('#2F6FB0'));
      pen.stroke([[n.x - B.R * 0.4, n.y - B.R * 0.04], [n.x, n.y + B.R * 0.06], [n.x + B.R * 0.4, n.y - B.R * 0.04]],
        B.u * 0.045, T.litS, 0.15, 0.15, 0.7);
      return;
    }
    const T = pen.tones(hex('#2F6FB0'));
    const cfx = s * B.sw * 0.5;
    const yb = n.y + B.T * 0.52;
    const bx = n.x + cfx + s * B.bd * 0.5;
    pen.line([[n.x - B.sw * 0.35 * Math.abs(cz) + cfx * 0.3, n.y + B.R * 0.04], [bx, yb - B.u * 0.06],
      [n.x + B.sw * 0.35 * Math.abs(cz) + cfx * 0.3, n.y + B.R * 0.04]], B.u * 0.035, T.litS);
    const card = pen.tones(hex('#F5F3EE'));
    const cw = B.u * 0.13 * (0.35 + 0.65 * Math.abs(cz));
    pen.shape((c, dx, dy) => c.roundRect(bx - cw + dx, yb - B.u * 0.05 + dy, 2 * cw, B.u * 0.3, B.u * 0.03), card, cw,
      0.6, 0.5);
    pen.c.fillStyle = T.litS;
    pen.c.fillRect(bx - cw * 0.8, yb + B.u * 0.0, cw * 1.6, B.u * 0.06);
    return;
  }
  if (fit.neck === 'scarf') {
    // a knitted scarf wound once, the two ends hanging on the chest (or down the back)
    const T = pen.tones(hex('#EDE3CF'));
    const st = pen.tones(hex('#4C6C9C'));
    const w = B.R * 0.62 * (0.55 + 0.45 * Math.abs(cz)) + B.R * 0.2;
    const y = n.y + B.R * 0.12;
    pen.tube([[n.x - w, y - B.R * 0.04], [n.x, y + B.R * 0.1], [n.x + w, y - B.R * 0.04]], B.R * 0.34, T, 0.8);
    if (cz > -0.2) {
      const ex = n.x + s * B.R * 0.2 + (cz >= 0 ? 0.28 : -0.28) * w * Math.sign(s || 1);
      const P: Pt[] = [[ex, y + B.R * 0.05], [ex + B.R * 0.05, y + B.R * 0.6]];
      pen.tube(P, B.R * 0.28, T, 0.8);
      pen.line([[ex - B.R * 0.12, y + B.R * 0.4], [ex + B.R * 0.17, y + B.R * 0.42]], B.R * 0.06, st.litS);
    }
    pen.line([[n.x - w * 0.7, y + B.R * 0.02], [n.x + w * 0.7, y + B.R * 0.02]], B.R * 0.06, st.litS);
  }
  void spec;
  void lerp;
}
