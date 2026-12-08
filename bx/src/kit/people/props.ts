/**
 * Props in the figures' line style (same Pen: coloured outline, one hard shadow, rim when backlit).
 * Each is drawn at an anchor of person() (a hand, the head) or free in the world, with its size
 * given by the holder's head radius R so it fits any figure.
 *
 *   const a = person(F, BOY, {...});
 *   washbasin(F, a.hands[1], a.R);
 *   const hp = hatFlight(F.t, 3, [800, 600], 1);  strawHatFree(F, hp.x, hp.y, R, hp.rot, hp.tip);
 *   phone(F, a.hands[0], R, {glow: 1});
 *
 * Free-flying things (the hat in the wind, papers) take their path as a function of time.
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, glow, hex, lerp, mix, rnd, rsym, vn} from '../core';
import {Pen, ell} from './paint';
import {strawHat} from './wear';

const pen = (F: Frame, R: number, self = 0): Pen => {
  const p = new Pen(F, R * 2.1, {selfLight: self});
  p.lw = Math.max(R * 0.05, p.px1);
  return p;
};

/** The straw hat free of a head: at (x, y), rotated, brim tipped (rad). */
export function strawHatFree(F: Frame, x: number, y: number, R: number, rot = 0, tip = 0, self = 0): void {
  const c = F.ctx;
  c.save();
  c.translate(x, y);
  c.rotate(rot);
  strawHat(pen(F, R, self), R, Math.cos(tip) * 0.3, tip);
  c.restore();
}

/** The hat blowing away from p0 at t0 with the wind (dir +1 right): tumbling, lifting, falling. */
export function hatFlight(t: number, t0: number, p0: Pt, dir = 1, gust = 1): {x: number; y: number; rot: number;
  tip: number} {
  const u = Math.max(0, t - t0);
  const vx = 420 * gust;
  const x = p0[0] + dir * (vx * u - 40 * u * u * 0.5);
  const lift = 260 * gust * (1 - Math.exp(-u * 1.6)) - 55 * u * u;
  const y = p0[1] - lift + 30 * Math.sin(u * 3.1);
  return {x, y, rot: dir * (u * 4.2 + 0.4 * Math.sin(u * 5)), tip: 0.6 * Math.sin(u * 2.3)};
}

/** A school backpack standing or held by its top handle at p. */
export function backpack(F: Frame, p: Pt, R: number, col: RGB = hex('#3B4E7A')): void {
  const P = pen(F, R);
  const T = P.tones(col);
  const w = R * 0.75;
  const h = R * 1.05;
  P.line([[p[0] - w * 0.25, p[1] + R * 0.05], [p[0], p[1] - R * 0.12], [p[0] + w * 0.25, p[1] + R * 0.05]], P.lw * 2,
    T.inkS);
  P.shape((c, dx, dy) => c.roundRect(p[0] - w + dx, p[1] + dy, 2 * w, h, w * 0.45), T, w);
  P.shape((c, dx, dy) => c.roundRect(p[0] - w * 0.7 + dx, p[1] + h * 0.45 + dy, 1.4 * w, h * 0.45, w * 0.3), T, w * 0.7,
    0.7, 0.5);
}

/** A bedroll (rolled quilt tied with string), held under an arm or on the back; centre p. */
export function bedroll(F: Frame, p: Pt, R: number, rot = 0, col: RGB = hex('#7DA3C8')): void {
  const P = pen(F, R);
  const T = P.tones(col);
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  const w = R * 1.25;
  const r = R * 0.48;
  P.shape((cc, dx, dy) => cc.roundRect(-w + dx, -r + dy, 2 * w, 2 * r, r), T, r);
  P.shape((cc, dx, dy) => ell(cc, w - r * 0.35 + dx, dy, r * 0.42, r * 0.95), P.tones(mix(col, [1, 1, 1], 0.3)), r * 0.4,
    0.7);
  P.c.strokeStyle = P.tones(hex('#E9DFC6')).inkS;
  for (const k of [-0.45, 0.35]) P.line([[w * k, -r * 1.02], [w * k + r * 0.1, r * 1.02]], P.lw * 1.6,
    P.tones(hex('#D9CBA6')).shdS);
  // a floral print hint
  c.fillStyle = css(mix(T.lit, hex('#F2C4C8'), 0.6), 0.8);
  for (let i = 0; i < 6; i++) {
    c.beginPath();
    ell(c, (rnd(i, 3) * 2 - 1) * w * 0.7, (rnd(i, 4) * 2 - 1) * r * 0.55, r * 0.12, r * 0.12);
    c.fill();
  }
  c.restore();
}

/** The red enamel washbasin, held by its rim at p (tilted by rot), the open side toward the viewer. */
export function washbasin(F: Frame, p: Pt, R: number, rot = 0): void {
  const P = pen(F, R);
  const T = P.tones(hex('#D23A2E'));
  const inner = P.tones(hex('#F3E6D0'));
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  const w = R * 1.35;
  P.shape((cc, dx, dy) => {
    cc.moveTo(-w + dx, dy);
    cc.lineTo(w + dx, dy);
    cc.quadraticCurveTo(w * 0.8 + dx, R * 0.75 + dy, dx, R * 0.78 + dy);
    cc.quadraticCurveTo(-w * 0.8 + dx, R * 0.75 + dy, -w + dx, dy);
    cc.closePath();
  }, T, w);
  P.shape((cc, dx, dy) => ell(cc, dx, dy, w, R * 0.22), inner, w * 0.5, 0.8, 0.4);
  const ga = c.globalAlpha;
  c.globalAlpha = ga * 0.9;
  c.fillStyle = P.tones(hex('#E86A4A')).litS;
  c.beginPath();
  ell(c, w * 0.3, R * 0.38, R * 0.18, R * 0.12);
  c.fill();
  c.globalAlpha = ga;
  c.restore();
}

/** A kite string from the hand to the kite (a sagging curve). */
export function kiteString(F: Frame, hand: Pt, kite: Pt, sag = 0.12, col: RGB = hex('#F2EEE4')): void {
  const c = F.ctx;
  const mx = (hand[0] + kite[0]) / 2;
  const my = (hand[1] + kite[1]) / 2 + Math.hypot(kite[0] - hand[0], kite[1] - hand[1]) * sag;
  c.beginPath();
  c.moveTo(hand[0], hand[1]);
  c.quadraticCurveTo(mx, my, kite[0], kite[1]);
  c.strokeStyle = css(F.tone(col, F.p, 0.9), 0.9);
  c.lineWidth = Math.max(1.2, 0.9 / F.px());
  c.stroke();
}

/** A lit sparkler held at hand p, pointing up-forward (angle rot from up), sparks hashed per frame. */
export function sparkler(F: Frame, p: Pt, R: number, rot = 0.4, t = F.t, burn = 0): void {
  const c = F.ctx;
  const len = R * 1.6;
  const tipU = 1 - 0.7 * clamp(burn);
  const ex = p[0] + Math.sin(rot) * len;
  const ey = p[1] - Math.cos(rot) * len;
  const tx = lerp(p[0], ex, tipU);
  const ty = lerp(p[1], ey, tipU);
  c.beginPath();
  c.moveTo(p[0], p[1]);
  c.lineTo(ex, ey);
  c.strokeStyle = css(F.tone(hex('#5A5A60'), F.p, 0.6));
  c.lineWidth = R * 0.05;
  c.stroke();
  glow(c, tx, ty, R * 2.4, [1, 0.8, 0.45], 0.55);
  glow(c, tx, ty, R * 0.6, [1, 0.95, 0.8], 0.9);
  const f = Math.floor(t * 30);
  c.lineCap = 'round';
  for (let i = 0; i < 26; i++) {
    const a = rnd(i, f) * TAU;
    const r0 = R * (0.15 + 0.3 * rnd(i, f + 7));
    const r1 = r0 + R * (0.3 + 1.1 * rnd(i, f + 13));
    const bend = rsym(i, f + 3) * 0.5;
    c.beginPath();
    c.moveTo(tx + Math.cos(a) * r0, ty + Math.sin(a) * r0);
    c.quadraticCurveTo(tx + Math.cos(a + bend) * (r0 + r1) / 2, ty + Math.sin(a + bend) * (r0 + r1) / 2,
      tx + Math.cos(a + bend * 1.5) * r1, ty + Math.sin(a + bend * 1.5) * r1 + R * 0.1);
    c.strokeStyle = css(mix([1, 0.92, 0.7], [1, 0.6, 0.25], rnd(i, f + 1)), 0.9);
    c.lineWidth = R * 0.035;
    c.stroke();
  }
}

/** A phone held at p (screen toward the viewer when face 1, its back when 0); glow lights the screen. */
export function phone(F: Frame, p: Pt, R: number, o: {rot?: number; face?: number; glow?: number;
  screen?: (c: CanvasRenderingContext2D, w: number, h: number) => void} = {}): void {
  const P = pen(F, R);
  const c = F.ctx;
  const w = R * 0.32;
  const h = R * 0.62;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(o.rot ?? 0);
  const body = P.tones(hex('#2A2C33'));
  P.shape((cc, dx, dy) => cc.roundRect(-w + dx, -h + dy, 2 * w, 2 * h, w * 0.3), body, w);
  if ((o.face ?? 1) > 0.5) {
    const g = clamp(o.glow ?? 0);
    c.fillStyle = css(mix(hex('#1B2030'), hex('#CFE6FF'), g));
    c.beginPath();
    c.roundRect(-w * 0.82, -h * 0.88, 1.64 * w, 1.76 * h, w * 0.18);
    c.fill();
    if (o.screen) {
      c.save();
      c.clip();
      c.translate(-w * 0.82, -h * 0.88);
      o.screen(c, 1.64 * w, 1.76 * h);
      c.restore();
    }
    if (g > 0.01) {
      c.restore();
      glow(c, p[0], p[1], R * 2.2, [0.75, 0.88, 1], 0.35 * g);
      return;
    }
  }
  c.restore();
}

/** Over-ear headphones on their own (held, on a desk) at p. */
export function headphones(F: Frame, p: Pt, R: number, rot = 0): void {
  const P = pen(F, R);
  const T = P.tones(hex('#2C2E36'));
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  P.stroke([[-R * 0.6, R * 0.2], [-R * 0.55, -R * 0.45], [0, -R * 0.7], [R * 0.55, -R * 0.45], [R * 0.6, R * 0.2]],
    R * 0.12, T.inkS, 0.05, 0.05, 0.9);
  for (const s of [-1, 1]) P.shape((cc, dx, dy) => ell(cc, s * R * 0.62 + dx, R * 0.25 + dy, R * 0.2, R * 0.3), T,
    R * 0.25);
  c.restore();
}

/** A folk guitar held across the body: neck from body centre `p` toward angle rot (0 = to the right). */
export function guitar(F: Frame, p: Pt, R: number, rot = -0.45, strum = 0): void {
  const P = pen(F, R);
  const wood = P.tones(hex('#C98A4B'));
  const dark = P.tones(hex('#5A3A22'));
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  P.shape((cc, dx, dy) => cc.roundRect(R * 0.45 + dx, -R * 0.1 + dy, R * 2.0, R * 0.2, R * 0.05), dark, R * 0.1);
  P.shape((cc, dx, dy) => cc.roundRect(R * 2.35 + dx, -R * 0.16 + dy, R * 0.45, R * 0.32, R * 0.08), dark, R * 0.15);
  P.shape((cc, dx, dy) => {
    ell(cc, -R * 0.45 + dx, dy, R * 0.78, R * 0.7);
    ell(cc, R * 0.4 + dx, dy, R * 0.55, R * 0.5);
  }, wood, R * 0.7);
  c.fillStyle = dark.shdS;
  c.beginPath();
  ell(c, R * 0.1, 0, R * 0.2, R * 0.2);
  c.fill();
  c.strokeStyle = css([0.95, 0.93, 0.86], 0.8);
  c.lineWidth = Math.max(R * 0.012, P.px1 * 0.7);
  for (let i = 0; i < 4; i++) {
    const y = (i - 1.5) * R * 0.045 + Math.sin(strum * 40 + i) * R * 0.01 * strum;
    c.beginPath();
    c.moveTo(-R * 0.75, y);
    c.lineTo(R * 2.4, y * 0.8);
    c.stroke();
  }
  c.restore();
}

/** A rolling suitcase pulled by its handle, whose top is exactly at hand p; wheels on the ground yG;
 *  dir the way it is pulled (the case trails behind the hand, tilted back on its wheels). Standing
 *  upright beside the hand when the hand is low (set upright 1). */
export function suitcase(F: Frame, hand: Pt, yG: number, R: number, dir = 1, col: RGB = hex('#3E6A8A'), roll = 0,
  upright = 0): void {
  const P = pen(F, R);
  const T = P.tones(col);
  const h = R * 2.0; // case height
  const w = R * 1.25; // case width (side view: depth)
  const wr = R * 0.12; // wheel radius
  const hl = R * 1.35; // handle extension above the case
  // tilt a (rad from vertical, toward the hand) so the handle top is at the hand's height
  const L = h + hl;
  const rise = clamp((yG - wr - hand[1]) / L, 0.2, 1);
  const a = lerp(Math.acos(rise), 0, clamp(upright));
  // the pivot on the ground: the handle top at hand[0] -> pivot = hand - (sin a, -cos a) * L along dir
  const px = hand[0] - dir * Math.sin(a) * L;
  const py = yG - wr;
  const c = F.ctx;
  const grey = P.tones(hex('#8E9298'));
  c.save();
  c.translate(px, py);
  c.rotate(dir * a);
  // local: up is -y, the case from the wheels at 0 to -h, the handle rods to -(h + hl)
  P.line([[-w * 0.18, -h], [-w * 0.18, -L]], R * 0.055, grey.shdS);
  P.line([[w * 0.06, -h], [w * 0.06, -L]], R * 0.055, grey.litS);
  P.shape((cc, dx, dy) => cc.roundRect(-w * 0.28 + dx, -L - R * 0.05 + dy, w * 0.42, R * 0.13, R * 0.06), grey, R * 0.1,
    0.6, 0.5);
  P.shape((cc, dx, dy) => cc.roundRect(-w / 2 + dx, -h + dy, w, h, R * 0.16), T, w * 0.6);
  for (const k of [0.32, 0.66]) P.line([[-w * 0.42, -h * k], [w * 0.42, -h * k]], P.lw, T.inkS);
  const wh = P.tones(hex('#2A2A2E'));
  const spin = roll / wr;
  for (const sx of [-w * 0.32, w * 0.32]) {
    P.shape((cc, dx, dy) => ell(cc, sx + dx, dy, wr, wr), wh, wr, 0.6);
    P.line([[sx, 0], [sx + Math.cos(spin) * wr * 0.7, Math.sin(spin) * wr * 0.7]], P.lw * 0.8, wh.litS);
  }
  c.restore();
}

/** An umbrella held at hand p: shaft up to the canopy (open 0..1), tilted by rot. */
export function umbrella(F: Frame, hand: Pt, R: number, rot = 0, open = 1, col: RGB = hex('#D9DDE4')): void {
  const P = pen(F, R);
  const T = P.tones(col);
  const c = F.ctx;
  c.save();
  c.translate(hand[0], hand[1]);
  c.rotate(rot);
  const L = R * 3.2;
  P.line([[0, R * 0.3], [0, -L]], R * 0.07, P.tones(hex('#3A3A40')).litS);
  P.stroke([[0, R * 0.3], [R * 0.12, R * 0.5], [R * 0.25, R * 0.35]], R * 0.08, P.tones(hex('#3A3A40')).inkS);
  const w = lerp(R * 0.4, R * 2.6, clamp(open));
  const hh = lerp(R * 2.2, R * 1.1, clamp(open));
  P.shape((cc, dx, dy) => {
    cc.moveTo(-w + dx, -L + hh + dy);
    cc.quadraticCurveTo(-w * 0.9 + dx, -L - hh * 0.2 + dy, dx, -L - R * 0.1 + dy);
    cc.quadraticCurveTo(w * 0.9 + dx, -L - hh * 0.2 + dy, w + dx, -L + hh + dy);
    for (let i = 3; i >= 0; i--) {
      const x0 = -w + (2 * w * i) / 4;
      cc.quadraticCurveTo(x0 + w / 4 + dx, -L + hh * 0.8 + dy, x0 + dx, -L + hh + dy);
    }
    cc.closePath();
  }, T, w);
  for (const k of [-0.5, 0, 0.5]) P.line([[0, -L - R * 0.05], [k * w, -L + hh * 0.92]], P.lw * 0.9, T.inkS);
  c.restore();
}

/** Glasses on their own (held, folded on a desk) at p. */
export function glassesProp(F: Frame, p: Pt, R: number, rot = 0, col: RGB = hex('#22222A')): void {
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  c.strokeStyle = css(F.tone(col, F.p, 0.6));
  c.lineWidth = R * 0.05;
  for (const s of [-1, 1]) {
    c.beginPath();
    c.roundRect(s * R * 0.25 - R * 0.2, -R * 0.14, R * 0.4, R * 0.3, R * 0.1);
    c.fillStyle = 'rgba(255,255,255,0.15)';
    c.fill();
    c.stroke();
  }
  c.beginPath();
  c.moveTo(-R * 0.05, -R * 0.04);
  c.lineTo(R * 0.05, -R * 0.04);
  c.stroke();
  c.restore();
}

/** A work badge on its own (held up, on a desk) at p. */
export function badge(F: Frame, p: Pt, R: number, rot = 0): void {
  const P = pen(F, R);
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  P.shape((cc, dx, dy) => cc.roundRect(-R * 0.25 + dx, -R * 0.35 + dy, R * 0.5, R * 0.7, R * 0.05), P.tones(hex('#F5F3EE')),
    R * 0.3);
  c.fillStyle = P.tones(hex('#2F6FB0')).litS;
  c.fillRect(-R * 0.22, -R * 0.3, R * 0.44, R * 0.12);
  c.fillStyle = P.tones(hex('#C9D3DE')).litS;
  c.fillRect(-R * 0.12, -R * 0.12, R * 0.24, R * 0.26);
  c.restore();
}

/** A mortarboard in the air (tossed): at p, spinning by rot, seen tilted by tip (0 edge-on .. 1 flat). */
export function capFree(F: Frame, p: Pt, R: number, rot = 0, tip = 0.5): void {
  const P = pen(F, R);
  const T = P.tones(hex('#24262F'));
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  const bw = R * 1.35;
  const bh = R * 0.15 + R * 0.6 * clamp(Math.abs(tip));
  P.shape((cc, dx, dy) => cc.roundRect(-R * 0.6 + dx, dy, R * 1.2, R * 0.45, R * 0.1), T, R * 0.5);
  P.shape((cc, dx, dy) => {
    cc.moveTo(-bw + dx, dy);
    cc.lineTo(dx, -bh + dy);
    cc.lineTo(bw + dx, dy);
    cc.lineTo(dx, bh * 0.5 + dy);
    cc.closePath();
  }, T, bw * 0.5);
  const g = P.tones(hex('#E8B84A'));
  P.stroke([[0, -bh * 0.25], [bw * 0.5, R * 0.1], [bw * 0.62, R * 0.5]], R * 0.06, g.litS, 0.1, 0.5, 0.7);
  c.restore();
}

/** A cap's flight: thrown up from p0 at t0 with spin; gravity brings it back. */
export function capFlight(t: number, t0: number, p0: Pt, seed = 0, v = 1200): {p: Pt; rot: number; tip: number} {
  const u = Math.max(0, t - t0);
  const vx = rsym(seed, 5) * 140;
  const y = p0[1] - v * u + 0.5 * 1500 * u * u;
  return {p: [p0[0] + vx * u, y], rot: rsym(seed, 6) * 6 * u, tip: Math.sin(u * (5 + 3 * rnd(seed, 7)) + seed)};
}

/** A small stack of papers in a hand at p (or one sheet when n = 1), held at rot. */
export function papers(F: Frame, p: Pt, R: number, rot = 0, n = 3): void {
  const P = pen(F, R);
  const T = P.tones(hex('#F6F3EA'));
  const c = F.ctx;
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  for (let i = 0; i < n; i++) {
    const o = (i - (n - 1) / 2) * R * 0.06;
    const r = (rnd(i, 21) - 0.5) * 0.12;
    c.save();
    c.rotate(r);
    P.shape((cc, dx, dy) => cc.rect(-R * 0.55 + o + dx, -R * 0.75 + o + dy, R * 1.1, R * 1.5), T, R * 0.6, 0.6, 0.5);
    c.restore();
  }
  c.strokeStyle = css(mix(T.shd, hex('#7D8BA0'), 0.4), 0.7);
  c.lineWidth = Math.max(R * 0.02, P.px1 * 0.7);
  for (let k = 0; k < 6; k++) {
    c.beginPath();
    c.moveTo(-R * 0.4, -R * 0.55 + k * R * 0.2);
    c.lineTo(R * (0.15 + 0.25 * rnd(k, 2)), -R * 0.55 + k * R * 0.2);
    c.stroke();
  }
  c.restore();
}

/** One flying sheet of paper at time t: released at t0 from p0, it flutters and drifts (wind dx). */
export function sheetFlight(t: number, t0: number, p0: Pt, seed: number, wind = 120): {p: Pt; rot: number; flip: number} {
  const u = Math.max(0, t - t0);
  const up = 380 * (0.6 + 0.6 * rnd(seed, 1));
  const y = p0[1] - up * (1 - Math.exp(-u * 1.3)) + 18 * u * u * rnd(seed, 2);
  const x = p0[0] + wind * u + 60 * Math.sin(u * (1.5 + rnd(seed, 3)) + seed) + rsym(seed, 4) * 90 * u;
  return {p: [x, y], rot: rsym(seed, 5) * 2 + Math.sin(u * 2.2 + seed) * 0.8, flip: Math.cos(u * (3 + 2 * rnd(seed, 6)) + seed)};
}

/** Draw a flying sheet (flip -1..1: its turn about the long axis). */
export function sheet(F: Frame, p: Pt, R: number, rot: number, flip: number): void {
  const c = F.ctx;
  const P = pen(F, R);
  const T = P.tones(hex('#F7F5EF'), flip > 0 ? 1 : 0.7);
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(rot);
  c.scale(1, Math.max(0.08, Math.abs(flip)));
  P.shape((cc, dx, dy) => cc.rect(-R * 0.55 + dx, -R * 0.75 + dy, R * 1.1, R * 1.5), T, R * 0.5, 0.6, 0.4);
  c.restore();
}

/** Grass-blade-free helper: a soft hand-held motion wobble for props (small, smooth). */
export const wobble = (t: number, seed: number, amp = 1): number => (vn(t * 1.3, seed) - 0.5) * 2 * amp;
