/**
 * sets/vehicles: things that move, drawn like the characters: coloured line art (each fill's line
 * is the fill darkened toward the light's ink, `F.ink`), round caps, one cel-shade tone on the side
 * away from the key and a thin rim on the key's side when backlit. Side views.
 *
 * Motion comes from sets/motion (`Move`: position, speed, acceleration at t). Wheels turn by the
 * distance travelled; bodies bob on their springs with speed, pitch when braking or pulling away,
 * and rock once when they come to rest (`settle`: seconds since stopping, from the caller).
 *
 * Sizes are metres times `m` (100 at parallax 1). Anchors in world units:
 *   bus(F, x, yG, mv, o)          x = the bus's middle on the road line yG
 *     -> {body, door, step, windows, driver, front, back}  step: where a foot lands getting in
 *   greenTrain(F, xFront, yRail, o) -> {cars: [{body, windows, doors}], front}  (running right)
 *   subwayTrain(F, xFront, yFloor, o) -> {cars, doors: [{rect, gap}], windows, front}
 *     o.open 0..1 slides every door's leaves apart; gap: the opening a person walks through
 *   bicycle(F, x, yG, o)          x = the bottom bracket -> {seat, bar, pedalL, pedalR, hubF, hubR, bb}
 *     draw the rider's far leg before it and the near leg after it
 *   scooter(F, x, yG, o), car(F, x, yG, mv, o) -> {body, lights}
 *
 *   const mv = stopGo(F.t, {x: 900, tArrive: 3, tLeave: 7, v: 700});
 *   F.layer(1, () => bus(F, mv.x, 900, mv, {kind: 'minibus', door: F.ramp(3.4, 4), settle: F.t - 3}));
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, lerp, mix, rnd, shade} from '../core';
import {C, Ctx, M, Rect, WARM, emit, faceW, glowAt, look, rr, rrect, surf} from './paint';
import type {Move} from './motion';

// ---- cel shading --------------------------------------------------------------------------------------
interface Cel {fill: RGB; dark: RGB; ink: RGB; hi: RGB}

/** The two tones and the line of a moving thing's material in this light. */
export function cel(F: Frame, base: RGB, k = 1): Cel {
  const w = Math.max(0.3, faceW(F, 'front')) * k;
  const fill = surf(F, base, w);
  const dark = surf(F, base, w * 0.3);
  return {fill, dark: mix(dark, fill, 0.15), ink: F.ink(fill), hi: mix(fill, mix(F.light.key, [1, 1, 1], 0.4), 0.45)};
}

/** Fill the current path in a cel colour and line it. */
function inked(F: Frame, c: Ctx, col: RGB, lw: number): void {
  c.fillStyle = css(col);
  c.fill();
  if (lw > 0) {
    c.strokeStyle = css(F.ink(col));
    c.lineWidth = lw;
    c.lineJoin = 'round';
    c.lineCap = 'round';
    c.stroke();
  }
}

function pen(c: Ctx, P: ReadonlyArray<Pt>, col: RGB, lw: number): void {
  c.beginPath();
  c.moveTo(P[0][0], P[0][1]);
  for (let i = 1; i < P.length; i++) c.lineTo(P[i][0], P[i][1]);
  c.strokeStyle = css(col);
  c.lineWidth = lw;
  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.stroke();
}

/** A line width for metre scale m that holds at least `px` screen pixels. */
const lineW = (F: Frame, m: number, k = 1, px = 1.3): number => Math.max(0.035 * m * k, (px * k) / F.px());

/** A road wheel of radius r turned by `ang`; `spin` (rad/s) smears the hub when fast. */
export function wheel(F: Frame, c: Ctx, x: number, y: number, r: number, ang: number, spin = 0,
  o: {hub?: RGB; bolts?: number; lw?: number} = {}): void {
  const lw = o.lw ?? Math.max(r * 0.07, 1.2 / F.px());
  const tyre = cel(F, C('#2E2C31'));
  const blur = clamp((Math.abs(spin) - 6) / 14);
  c.beginPath();
  c.arc(x, y, r, 0, TAU);
  c.fillStyle = css(tyre.fill);
  c.fill();
  c.strokeStyle = css(tyre.ink);
  c.lineWidth = lw;
  c.stroke();
  const hub = cel(F, o.hub ?? C('#C9CCD1'));
  c.beginPath();
  c.arc(x, y, r * 0.56, 0, TAU);
  c.fillStyle = css(hub.fill);
  c.fill();
  c.beginPath();
  c.arc(x, y, r * 0.56, 0.1 * Math.PI, 0.9 * Math.PI);
  c.fillStyle = css(hub.dark, 0.8);
  c.fill();
  const n = o.bolts ?? 5;
  c.fillStyle = css(shade(hub.fill, -0.3), 1 - blur);
  for (let i = 0; i < n; i++) {
    const a = ang + (i / n) * TAU;
    c.beginPath();
    c.arc(x + Math.cos(a) * r * 0.33, y + Math.sin(a) * r * 0.33, r * 0.075, 0, TAU);
    c.fill();
  }
  if (blur > 0) {
    c.beginPath();
    c.arc(x, y, r * 0.33, 0, TAU);
    c.strokeStyle = css(shade(hub.fill, -0.2), 0.5 * blur);
    c.lineWidth = r * 0.13;
    c.stroke();
  }
  c.beginPath();
  c.arc(x, y, r * 0.14, 0, TAU);
  c.fillStyle = css(shade(hub.fill, -0.12));
  c.fill();
  c.beginPath();
  c.arc(x, y, r * 0.56, 0, TAU);
  c.strokeStyle = css(hub.ink, 0.7);
  c.lineWidth = lw * 0.5;
  c.stroke();
}

/** Bob and pitch of a body on its springs. */
function springs(dist: number, v: number, a: number, m: number, seed: number, settle?: number): {dy: number; pitch: number} {
  const sp = clamp(Math.abs(v) / (8 * m));
  const road = Math.sin(dist / (1.7 * m) + seed) * 0.6 + Math.sin(dist / (0.63 * m) + seed * 2.3) * 0.4;
  let pitch = clamp(-a / (6 * m), -1, 1) * 0.012 + road * 0.004 * sp;
  let dy = road * 0.035 * m * sp;
  if (settle !== undefined && settle >= 0 && settle < 2.5) {
    const e = Math.exp(-settle * 2.6) * Math.sin(settle * 9);
    pitch -= 0.012 * e;
    dy += 0.02 * m * e;
  }
  return {dy, pitch};
}

function headlight(F: Frame, c: Ctx, x: number, y: number, dir: number, m: number, on: number, beam = true): void {
  if (on < 0.01) return;
  const col = emit(F, C('#FFF1CC'));
  glowAt(c, x, y, 0.45 * m, col, 0.9 * on);
  glowAt(c, x, y, 1.5 * m, col, 0.35 * on);
  if (beam) {
    c.save();
    c.globalCompositeOperation = 'lighter';
    const g = c.createLinearGradient(x, y, x + dir * 8 * m, y);
    g.addColorStop(0, css(col, 0.2 * on));
    g.addColorStop(1, css(col, 0));
    c.fillStyle = g;
    c.beginPath();
    c.moveTo(x, y - 0.1 * m);
    c.lineTo(x + dir * 8 * m, y - 0.4 * m);
    c.lineTo(x + dir * 8 * m, y + 1.5 * m);
    c.lineTo(x, y + 0.12 * m);
    c.fill();
    c.restore();
  }
}

function taillight(F: Frame, c: Ctx, x: number, y: number, m: number, on: number, brake = 0): void {
  const k = clamp(on * 0.6 + brake);
  if (k < 0.01) return;
  const col = emit(F, C('#FF4A3A'));
  glowAt(c, x, y, 0.4 * m, col, 0.9 * k);
  glowAt(c, x, y, 1.2 * m, col, 0.3 * k);
}

/** Heads and shoulders seen through a window (dark against day glass, lit from inside at night). */
export function passengers(c: Ctx, r: Rect, seed: number, n: number, col: RGB): void {
  // heads and shoulders seen through the glass: clipped to the window, never spilling onto the body
  c.save();
  c.beginPath();
  c.rect(r.x, r.y, r.w, r.h);
  c.clip();
  c.fillStyle = css(col);
  for (let i = 0; i < n; i++) {
    if (rnd(seed + i, 3) < 0.3) continue;
    const px = r.x + r.w * (0.22 + 0.56 * rnd(seed + i, 4)) + (i - (n - 1) / 2) * r.w * 0.28;
    const hr = r.h * (0.15 + 0.04 * rnd(seed + i, 6));
    const hy = r.y + r.h * (0.5 + 0.12 * rnd(seed + i, 5));
    c.beginPath();
    c.arc(px, hy, hr, 0, TAU);
    rr(c, px - hr * 1.65, hy + hr * 0.85, hr * 3.3, r.h, hr);
    c.fill();
  }
  c.restore();
}

function glassCol(F: Frame, lit: number, inside: RGB = WARM): RGB {
  const L = F.light;
  const day = mix(surf(F, C('#4C6278'), 0.5), mix(L.upper, L.horizon, 0.4), 0.35);
  return mix(day, mix(emit(F, inside), L.line, 0.25), clamp(lit));
}

// ---- buses ----------------------------------------------------------------------------------------------
export interface BusOpts {
  kind?: 'minibus' | 'coach';
  m?: number;
  dir?: 1 | -1; // the way it faces (default: the way it moves, else right)
  body?: RGB;
  stripe?: RGB;
  door?: number; // 0 shut ... 1 open
  passengers?: number; // 0..1
  seed?: number;
  dust?: number; // a dirt road's dust (0..1)
  lights?: number; // headlights (default: on at night)
  settle?: number; // seconds since it came to rest
  luggage?: boolean; // bundles on the minibus's rack
}

export interface BusAnchors {body: Rect; door: Rect; step: Pt; windows: Rect[]; driver: Pt; front: Pt; back: Pt}

/** A rural minibus (6.2 m, white and blue, a roof rack) or a long-distance coach (11 m, cream with
 *  red bands, luggage bays). See the header for anchors. */
export function bus(F: Frame, x: number, yG: number, mv: Move, o: BusOpts = {}): BusAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const coach = o.kind === 'coach';
  const dir = o.dir ?? (mv.v < -1e-6 ? -1 : 1);
  const L = (coach ? 11 : 6.2) * m;
  const Hb = (coach ? 3.35 : 2.6) * m;
  const wr = (coach ? 0.52 : 0.38) * m;
  const sd = o.seed ?? 0;
  const k = look(F);
  const dist = mv.x * dir;
  const {dy, pitch} = springs(dist, mv.v, mv.a * dir, m, sd, o.settle);
  const body = cel(F, o.body ?? (coach ? C('#EFE6D2') : C('#F3F1EA')));
  const stripe = cel(F, o.stripe ?? (coach ? C('#C0453A') : C('#3C78B8')));
  const lw = lineW(F, m);
  const night = k.night;
  // dust behind it on a dirt road
  const dust = (o.dust ?? 0) * clamp(Math.abs(mv.v) / (5 * m));
  if (dust > 0.01) {
    const dc = surf(F, C('#D9C8A6'), faceW(F, 'front') + 0.2);
    for (let i = 0; i < 10; i++) {
      const ph = (((F.t * 0.7 + dist / (6 * m) + i / 10) % 1) + 1) % 1;
      const px = x - dir * (L * 0.48 + ph * 5.5 * m + rnd(i, sd + 50) * m);
      const py = yG - (0.25 + ph * 1.7 + rnd(i, sd + 51) * 0.4) * m;
      const pr = (0.5 + ph * 2.4) * m;
      c.fillStyle = css(dc, 0.3 * dust * (1 - ph) * (1 - ph));
      c.beginPath();
      c.ellipse(px, py, pr * 1.35, pr * 0.8, 0, 0, TAU);
      c.fill();
    }
  }
  c.fillStyle = css(F.light.line, 0.24);
  c.beginPath();
  c.ellipse(x + k.sdx * 0.4 * m, yG + 0.02 * m, L * 0.56, 0.2 * m, 0, 0, TAU);
  c.fill();
  const ax = coach ? [x - dir * L * 0.3, x - dir * L * 0.18, x + dir * L * 0.33] : [x - dir * L * 0.31, x + dir * L * 0.3];
  // the body, in its own frame: front at +L/2, y up from the axle line
  c.save();
  c.translate(x, yG - wr * 0.55 + dy);
  c.rotate(pitch * dir);
  c.scale(dir, 1);
  const by0 = -0.08 * m;
  const top = -Hb;
  const hl = L / 2;
  c.beginPath();
  c.moveTo(-hl, by0);
  c.lineTo(-hl, top + 0.28 * m);
  c.quadraticCurveTo(-hl, top, -hl + 0.32 * m, top);
  c.lineTo(hl - (coach ? 0.55 : 0.95) * m, top);
  c.quadraticCurveTo(hl - (coach ? 0.15 : 0.35) * m, top + 0.05 * m, hl - 0.05 * m, top + (coach ? 0.65 : 1.05) * m);
  c.lineTo(hl, by0 - 0.28 * m);
  c.quadraticCurveTo(hl, by0, hl - 0.28 * m, by0);
  c.closePath();
  const outline = new Path2D();
  c.fillStyle = css(body.fill);
  c.fill();
  c.save();
  c.clip();
  // one cel tone: the lower body and the skirt, and the rear corner away from the key
  c.fillStyle = css(body.dark);
  c.beginPath();
  c.moveTo(-hl - m, by0 - 0.62 * m);
  c.bezierCurveTo(-hl * 0.3, by0 - 0.55 * m, hl * 0.3, by0 - 0.68 * m, hl + m, by0 - 0.6 * m);
  c.lineTo(hl + m, by0 + m);
  c.lineTo(-hl - m, by0 + m);
  c.fill();
  if (k.side * dir < 0) c.fillRect(hl - 0.3 * m, top, 0.4 * m, Hb);
  else c.fillRect(-hl - 0.1 * m, top, 0.38 * m, Hb);
  c.fillStyle = css(stripe.fill);
  c.fillRect(-hl - m, by0 - (coach ? 1.0 : 0.9) * m, L + 2 * m, (coach ? 0.24 : 0.2) * m);
  if (coach) c.fillRect(-hl - m, by0 - 0.66 * m, L + 2 * m, 0.08 * m);
  c.fillStyle = css(body.hi, 0.7);
  c.fillRect(-hl - m, top, L + 2 * m, 0.13 * m);
  c.restore();
  c.beginPath();
  c.moveTo(-hl, by0);
  c.lineTo(-hl, top + 0.28 * m);
  c.quadraticCurveTo(-hl, top, -hl + 0.32 * m, top);
  c.lineTo(hl - (coach ? 0.55 : 0.95) * m, top);
  c.quadraticCurveTo(hl - (coach ? 0.15 : 0.35) * m, top + 0.05 * m, hl - 0.05 * m, top + (coach ? 0.65 : 1.05) * m);
  c.lineTo(hl, by0 - 0.28 * m);
  c.quadraticCurveTo(hl, by0, hl - 0.28 * m, by0);
  c.closePath();
  c.strokeStyle = css(body.ink);
  c.lineWidth = lw * 1.25;
  c.lineJoin = 'round';
  c.stroke();
  void outline;
  // wheel arches
  for (const a of ax) {
    const lx = (a - x) * dir;
    c.beginPath();
    c.arc(lx, wr * 0.55, wr * 1.22, Math.PI, TAU);
    c.fillStyle = css(surf(F, C('#2A2830'), 0.2));
    c.fill();
  }
  // windows: windscreen, side windows, passengers and the glass sheen
  const glass = glassCol(F, night, coach ? C('#F2E6C6') : WARM);
  const wy0 = top + 0.36 * m;
  const wy1 = by0 - (coach ? 1.2 : 1.08) * m;
  const doorW = (coach ? 0.95 : 0.88) * m;
  const doorX = hl - (coach ? 1.4 : 1.3) * m - doorW;
  c.beginPath();
  c.moveTo(hl - (coach ? 1.25 : 1.18) * m, wy0);
  c.lineTo(hl - (coach ? 0.58 : 0.98) * m, wy0);
  c.quadraticCurveTo(hl - (coach ? 0.27 : 0.37) * m, wy0 + 0.2 * m, hl - 0.13 * m, top + (coach ? 1.2 : 1.28) * m);
  c.lineTo(hl - 0.09 * m, wy1);
  c.lineTo(hl - (coach ? 1.25 : 1.18) * m, wy1);
  c.closePath();
  inked(F, c, glass, lw * 0.6);
  const wins: Rect[] = [];
  const n = coach ? 7 : 4;
  const x0 = -hl + 0.3 * m;
  const x1 = doorX - 0.15 * m;
  const pw = (x1 - x0) / n;
  for (let i = 0; i < n; i++) {
    const r = {x: x0 + i * pw + 0.06 * m, y: wy0, w: pw - 0.12 * m, h: wy1 - wy0};
    rrect(c, r.x, r.y, r.w, r.h, 0.12 * m);
    inked(F, c, glass, lw * 0.6);
    wins.push(r);
  }
  const figC = mix(mix(surf(F, C('#2C3040'), 0.4), glass, 0.3), mix(emit(F, WARM), C('#4A3028'), 0.62), night);
  wins.forEach((r, i) => passengers(c, r, sd * 31 + i * 7, Math.round((o.passengers ?? 0.6) * 2), figC));
  passengers(c, {x: hl - 1.12 * m, y: wy0, w: 0.62 * m, h: wy1 - wy0}, sd + 99, 1, figC);
  c.fillStyle = css(F.light.key, 0.16 * (1 - night));
  for (const r of [...wins, {x: hl - 1.15 * m, y: wy0, w: 1.0 * m, h: wy1 - wy0}]) {
    c.beginPath();
    c.moveTo(r.x + r.w * 0.18, r.y + r.h);
    c.lineTo(r.x + r.w * 0.52, r.y);
    c.lineTo(r.x + r.w * 0.72, r.y);
    c.lineTo(r.x + r.w * 0.38, r.y + r.h);
    c.fill();
  }
  // the door: two leaves folding to the sides
  const dOpen = clamp(o.door ?? 0);
  const dTop = top + 0.32 * m;
  const dBot = by0 - 0.05 * m;
  rrect(c, doorX, dTop, doorW, dBot - dTop, 0.08 * m);
  inked(F, c, mix(surf(F, C('#2A2630'), 0.2), emit(F, WARM), night * 0.6), lw * 0.7);
  const leafW = (doorW / 2) * (1 - 0.8 * dOpen);
  for (const side of [0, 1]) {
    const lx = side === 0 ? doorX : doorX + doorW - leafW;
    rrect(c, lx, dTop, leafW, dBot - dTop, 0.05 * m);
    inked(F, c, body.fill, lw * 0.6);
    if (leafW > 0.14 * m) {
      rrect(c, lx + leafW * 0.16, dTop + 0.12 * m, leafW * 0.68, (dBot - dTop) * 0.55, 0.05 * m);
      inked(F, c, glass, 0);
    }
  }
  c.fillStyle = css(surf(F, C('#5A5860'), 0.4));
  c.fillRect(doorX + 0.05 * m, by0 - 0.02 * m, doorW - 0.1 * m, 0.1 * m);
  // mirror, lamps, bumpers, rack or luggage bays, rim on the key's side when backlit
  pen(c, [[hl - 0.05 * m, top + 0.78 * m], [hl + 0.32 * m, top + 0.72 * m], [hl + 0.32 * m, top + 1.18 * m]],
    cel(F, C('#3A3A40')).ink, lw * 1.2);
  c.fillStyle = css(surf(F, C('#4A4850'), 0.4));
  c.fillRect(hl - 0.45 * m, by0 - 0.12 * m, 0.48 * m, 0.16 * m);
  c.fillRect(-hl - 0.03 * m, by0 - 0.12 * m, 0.4 * m, 0.16 * m);
  const lightsOn = o.lights ?? night;
  rrect(c, hl - 0.22 * m, by0 - 0.56 * m, 0.2 * m, 0.22 * m, 0.05 * m);
  inked(F, c, mix(surf(F, C('#F4EEDC'), 0.8), C('#FFF8E0'), lightsOn), lw * 0.5);
  rrect(c, -hl + 0.02 * m, by0 - 0.64 * m, 0.12 * m, 0.3 * m, 0.04 * m);
  inked(F, c, mix(surf(F, C('#C8382E'), 0.8), C('#FF5040'), lightsOn), lw * 0.5);
  if (!coach) {
    c.fillStyle = css(cel(F, C('#55565E')).ink);
    c.fillRect(-hl + 0.8 * m, top - 0.2 * m, L * 0.46, 0.06 * m);
    for (let q = 0; q < 4; q++) c.fillRect(-hl + 0.85 * m + q * L * 0.14, top - 0.2 * m, 0.05 * m, 0.2 * m);
    if (o.luggage !== false) {
      rrect(c, -hl + 1.15 * m, top - 0.58 * m, 1.1 * m, 0.42 * m, 0.16 * m);
      inked(F, c, cel(F, C('#CDB88E')).fill, lw * 0.6);
      rrect(c, -hl + 2.35 * m, top - 0.5 * m, 0.8 * m, 0.32 * m, 0.12 * m);
      inked(F, c, cel(F, C('#4E7AB0')).fill, lw * 0.6);
    }
  } else {
    c.strokeStyle = css(body.ink, 0.6);
    c.lineWidth = lw * 0.5;
    for (let q = 0; q < 3; q++) c.strokeRect(-hl + (1.4 + q * 2.1) * m, by0 - 0.56 * m, 1.8 * m, 0.43 * m);
  }
  if (k.front < 0.45 && night < 0.5) {
    c.strokeStyle = css(mix(F.light.rim, [1, 1, 1], 0.3), 0.55 * F.light.rimA);
    c.lineWidth = lw * 0.8;
    c.beginPath();
    c.moveTo(-hl + 0.32 * m, top + lw);
    c.lineTo(hl - (coach ? 0.55 : 0.95) * m, top + lw);
    c.stroke();
  }
  c.restore();
  for (const a of ax) wheel(F, c, a, yG - wr, wr, dist / wr, mv.v / wr, {lw});
  const fx = x + (dir * L) / 2;
  headlight(F, c, fx, yG - wr * 0.55 - 0.5 * m + dy, dir, m, lightsOn);
  taillight(F, c, x - (dir * L) / 2, yG - wr * 0.55 - 0.55 * m + dy, m, lightsOn, mv.a * dir < -0.5 * m ? 0.8 : 0);
  const oy = yG - wr * 0.55 + dy;
  const toW = (r: Rect): Rect => {
    const xa = x + dir * r.x;
    const xb = x + dir * (r.x + r.w);
    return {x: Math.min(xa, xb), y: oy + r.y, w: Math.abs(xb - xa), h: r.h};
  };
  const dr = toW({x: doorX, y: dTop, w: doorW, h: dBot - dTop});
  return {
    body: toW({x: -hl, y: top, w: L, h: by0 - top}), door: dr, step: [dr.x + dr.w / 2, oy - 0.02 * m],
    windows: wins.map(toW), driver: [x + dir * (hl - 0.8 * m), oy + wy0 + 0.6 * m], front: [fx, yG], back: [x - (dir * L) / 2, yG],
  };
}

// ---- the green train ---------------------------------------------------------------------------------------
export interface TrainOpts {
  m?: number;
  cars?: number;
  dist?: number; // distance travelled (turns the wheels; default the front's x)
  speed?: number; // units/s (blurs the bogies)
  loco?: boolean;
  passengers?: number;
  seed?: number;
  lit?: number; // the carriages' lights (default: night)
  /** Paint a face at a window (world rect of the glass), e.g. the Student waving: car k, window i. */
  atWindow?: (r: Rect, car: number, i: number) => void;
}
export interface CarAnchors {body: Rect; windows: Rect[]; doors: Rect[]}

/** The 绿皮火车 from the side, running right, its front at xFront on the rail line yRail: a red and
 *  cream diesel, then dark green carriages with a yellow band, paired windows, doors at the ends. */
export function greenTrain(F: Frame, xFront: number, yRail: number, o: TrainOpts = {}): {cars: CarAnchors[]; front: Pt} {
  const c = F.ctx;
  const m = o.m ?? M;
  const lw = lineW(F, m);
  const k = look(F);
  const night = k.night;
  const dist = o.dist ?? xFront;
  const wr = 0.46 * m;
  const spin = (o.speed ?? 0) / wr;
  // the classic 22-type livery: dark bottle green, a pale cream-yellow band under the windows, a grey roof
  const green = cel(F, C('#1F4E39'));
  const yellow = cel(F, C('#E8DCA6'));
  const roof = cel(F, C('#8C918E'));
  const cars: CarAnchors[] = [];
  const [vl, , vr] = F.view(F.p, 80);
  const carL = 25.5 * m;
  const gap = 0.9 * m;
  const hb = 4.0 * m;
  const yB = yRail - 1.0 * m;
  const glass = glassCol(F, night * (o.lit ?? 1), C('#FFE6B0'));
  const bogie = (bx: number) => {
    c.fillStyle = css(surf(F, C('#2A2A2E'), 0.3));
    c.beginPath();
    rr(c, bx - 1.5 * m, yRail - 0.95 * m, 3 * m, 0.36 * m, 0.06 * m);
    c.fill();
    for (const u of [-0.8, 0.8]) wheel(F, c, bx + u * m, yRail - wr, wr, dist / wr, spin, {bolts: 6, lw});
  };
  let x = xFront;
  if (o.loco !== false) {
    const L = 21 * m;
    const x0 = x - L;
    if (x0 < vr && x > vl) {
      const red = cel(F, C('#2C5E52')); // the locomotive: teal green, a shade apart from the carriages
      const cream = cel(F, C('#EFE4C8'));
      c.beginPath();
      c.moveTo(x0, yB);
      c.lineTo(x0, yB - hb + 0.4 * m);
      c.quadraticCurveTo(x0, yB - hb, x0 + 0.4 * m, yB - hb);
      c.lineTo(x - 2.3 * m, yB - hb);
      c.quadraticCurveTo(x - 1.1 * m, yB - hb + 0.2 * m, x - 0.5 * m, yB - hb + 1.5 * m);
      c.lineTo(x, yB - 1.1 * m);
      c.lineTo(x, yB);
      c.closePath();
      c.fillStyle = css(red.fill);
      c.fill();
      c.save();
      c.clip();
      c.fillStyle = css(cream.fill);
      c.fillRect(x0, yB - 1.55 * m, L, 0.5 * m);
      c.fillStyle = css(red.dark);
      c.fillRect(x0, yB - 0.55 * m, L, 0.6 * m);
      c.fillStyle = css(red.hi, 0.6);
      c.fillRect(x0, yB - hb, L, 0.14 * m);
      c.restore();
      c.strokeStyle = css(red.ink);
      c.lineWidth = lw * 1.2;
      c.stroke();
      rrect(c, x - 2.15 * m, yB - hb + 0.55 * m, 1.15 * m, 1.0 * m, 0.12 * m);
      inked(F, c, glass, lw * 0.6);
      for (let q = 0; q < 6; q++) {
        c.fillStyle = css(red.dark);
        c.beginPath();
        rr(c, x0 + (2 + q * 2.6) * m, yB - hb + 0.75 * m, 1.6 * m, 0.7 * m, 0.08 * m);
        c.fill();
      }
      bogie(x0 + 4 * m);
      bogie(x - 4 * m);
      headlight(F, c, x - 0.2 * m, yB - 1.6 * m, 1, m, night);
    }
    x = x0 - gap;
  }
  for (let q = 0; q < (o.cars ?? 6); q++) {
    const x0 = x - carL;
    const anchors: CarAnchors = {body: {x: x0, y: yB - hb, w: carL, h: hb}, windows: [], doors: []};
    const nw = 11;
    const wx0 = x0 + 2.1 * m;
    const pwin = (carL - 4.2 * m) / nw;
    for (let i = 0; i < nw; i++) {
      const pair = i % 2 === 0 ? 0.06 * m : -0.06 * m;
      anchors.windows.push({x: wx0 + i * pwin + 0.13 * m + pair, y: yB - hb + 1.0 * m, w: pwin - 0.26 * m, h: 1.18 * m});
    }
    for (const dx of [0.6 * m, carL - 1.6 * m]) anchors.doors.push({x: x0 + dx, y: yB - hb + 0.85 * m, w: 1.0 * m, h: hb - 1.0 * m});
    cars.push(anchors);
    if (x0 > vr || x < vl) {
      x = x0 - gap;
      continue;
    }
    c.fillStyle = css(surf(F, C('#38383A'), 0.3));
    c.fillRect(x, yB - hb + 0.55 * m, gap, hb - 1.05 * m);
    rrect(c, x0, yB - hb, carL, hb, 0.38 * m);
    c.fillStyle = css(green.fill);
    c.fill();
    c.save();
    c.clip();
    c.fillStyle = css(roof.fill);
    c.fillRect(x0, yB - hb, carL, 0.55 * m);
    c.fillStyle = css(roof.hi, 0.7);
    c.fillRect(x0, yB - hb, carL, 0.1 * m);
    c.fillStyle = css(roof.dark);
    c.fillRect(x0, yB - hb + 0.55 * m, carL, 0.06 * m);
    // the cream band just under the windows, a thin line low on the body, the dark skirt
    c.fillStyle = css(yellow.fill);
    c.fillRect(x0, yB - hb + 2.3 * m, carL, 0.2 * m);
    c.fillStyle = css(yellow.dark);
    c.fillRect(x0, yB - hb + 2.46 * m, carL, 0.04 * m);
    c.fillStyle = css(yellow.fill);
    c.fillRect(x0, yB - 0.66 * m, carL, 0.07 * m);
    c.fillStyle = css(green.dark);
    c.fillRect(x0, yB - 0.5 * m, carL, 0.55 * m);
    c.restore();
    rrect(c, x0, yB - hb, carL, hb, 0.38 * m);
    c.strokeStyle = css(green.ink);
    c.lineWidth = lw * 1.2;
    c.stroke();
    for (const r of anchors.doors) {
      rrect(c, r.x, r.y, r.w, r.h, 0.08 * m);
      inked(F, c, shade(green.fill, -0.03), lw * 0.5);
      rrect(c, r.x + 0.25 * m, r.y + 0.25 * m, 0.5 * m, 0.8 * m, 0.08 * m);
      inked(F, c, glass, 0);
    }
    const figC = mix(mix(surf(F, C('#26303A'), 0.4), glass, 0.3), mix(glass, C('#4A3028'), 0.62), night);
    const inC = mix(surf(F, C('#6A5644'), 0.35), emit(F, C('#FFE2A8')), 0.25 + 0.55 * night);
    anchors.windows.forEach((r, i) => {
      const sd = (o.seed ?? 0) + q * 41 + i * 5;
      const u = (k2: number) => rnd(sd, k2 + 60);
      const open = u(0) < 0.3; // the lower sash pushed up: the carriage seen straight in
      rrect(c, r.x, r.y, r.w, r.h, 0.1 * m);
      inked(F, c, glass, lw * 0.5);
      c.save();
      rrect(c, r.x, r.y, r.w, r.h, 0.1 * m);
      c.clip();
      if (open) {
        c.fillStyle = css(inC);
        c.fillRect(r.x, r.y + r.h * 0.5, r.w, r.h * 0.5);
      }
      if (o.atWindow) o.atWindow(r, q, i);
      else {
        const pv = u(1) * (o.passengers ?? 0.7) / 0.7;
        passengers(c, r, sd, pv < 0.3 ? 0 : pv < 0.78 ? 1 : 2, open ? mix(figC, C('#3A2A24'), 0.4) : figC);
      }
      // railway curtains: tied back to both sides, or drawn part way down from the rail
      const cv = u(2);
      if (cv < 0.68) {
        const cc = cel(F, C(['#E6D6A8', '#CDBB8E', '#DCCBB0', '#BCC8A4', '#D8B89C'][Math.floor(u(3) * 5)]));
        c.beginPath();
        if (cv < 0.4) {
          for (const sgn of [-1, 1]) {
            const e = sgn < 0 ? r.x : r.x + r.w;
            const d = -sgn;
            const wv = r.w * (0.22 + 0.12 * u(4 + sgn));
            c.moveTo(e, r.y);
            c.lineTo(e + d * wv, r.y);
            c.quadraticCurveTo(e + d * wv * 0.45, r.y + r.h * 0.4, e + d * wv * 0.3, r.y + r.h * 0.6);
            c.quadraticCurveTo(e + d * wv * 0.75, r.y + r.h * 0.82, e + d * wv * 0.55, r.y + r.h);
            c.lineTo(e, r.y + r.h);
            c.closePath();
          }
        } else {
          const dh = r.h * (0.25 + 0.35 * u(5));
          c.moveTo(r.x, r.y);
          c.lineTo(r.x + r.w, r.y);
          c.lineTo(r.x + r.w, r.y + dh);
          for (let f = 4; f >= 0; f--) c.quadraticCurveTo(r.x + r.w * (f + 0.5) / 5, r.y + dh + r.h * 0.06, r.x + r.w * f / 5, r.y + dh);
          c.closePath();
        }
        inked(F, c, cc.fill, lw * 0.35);
      }
      c.restore();
      if (open) {
        // the raised sash's frame across the middle, sometimes an elbow on the sill
        c.fillStyle = css(surf(F, C('#C8CCCE'), 0.6));
        c.fillRect(r.x, r.y + r.h * 0.46, r.w, 0.06 * m);
        if (u(6) < 0.35) {
          rrect(c, r.x + r.w * (0.3 + 0.3 * u(7)), r.y + r.h - 0.12 * m, 0.3 * m, 0.16 * m, 0.07 * m);
          inked(F, c, surf(F, C('#E8B898'), 0.6), lw * 0.4);
        }
      }
      c.fillStyle = css(F.light.key, 0.14 * (1 - night));
      c.fillRect(r.x + r.w * 0.1, r.y + r.h * 0.06, r.w * 0.8, r.h * (open ? 0.06 : 0.1));
    });
    // a blank plate under the windows mid-car (marks, never numbers)
    c.fillStyle = css(surf(F, C('#F1EEE4'), faceW(F, 'front')));
    rrect(c, x0 + carL * 0.44, yB - 1.45 * m, carL * 0.12, 0.3 * m, 0.04 * m);
    c.fill();
    bogie(x0 + 3 * m);
    bogie(x - 3 * m);
    x = x0 - gap;
  }
  return {cars, front: [xFront, yRail]};
}

// ---- the subway train ---------------------------------------------------------------------------------------
export interface SubwayOpts {
  m?: number; cars?: number; open?: number; stripe?: RGB; speed?: number; seed?: number; passengers?: number;
  /** Paint what is seen inside each door gap and window (world rects). */
  inside?: (r: Rect, kind: 'window' | 'door') => void;
}
export interface SubwayAnchors {doors: Array<{rect: Rect; gap: Rect}>; windows: Rect[]; front: Pt; cars: Rect[]}

/** A subway train from the platform, running right, front at xFront; yFloor is the platform edge
 *  (the car floor). Draw the platform's edge after it to hide the running gear. */
export function subwayTrain(F: Frame, xFront: number, yFloor: number, o: SubwayOpts = {}): SubwayAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const lw = lineW(F, m);
  const L = 19 * m;
  const hb = 3.0 * m;
  const top = yFloor - 2.55 * m;
  const bot = top + hb + 0.3 * m;
  const silver = cel(F, C('#CBD0D5'));
  const stripe = cel(F, o.stripe ?? C('#2F9E6A'));
  const open = clamp(o.open ?? 0);
  const blurK = clamp(Math.abs(o.speed ?? 0) / (25 * m));
  const inside = emit(F, C('#EAF4EE'));
  const out: SubwayAnchors = {doors: [], windows: [], front: [xFront, yFloor], cars: []};
  const [vl, , vr] = F.view(F.p, 80);
  let x = xFront;
  for (let q = 0; q < (o.cars ?? 6); q++) {
    const x0 = x - L;
    out.cars.push({x: x0, y: top, w: L, h: hb});
    if (x0 > vr || x < vl) {
      x = x0 - 0.7 * m;
      continue;
    }
    c.fillStyle = css(surf(F, C('#3C4046'), 0.3));
    c.fillRect(x, top + 0.4 * m, 0.7 * m, hb - 0.6 * m);
    const shape = () => {
      c.beginPath();
      if (q === 0) {
        c.moveTo(x0, top);
        c.lineTo(x - 1.3 * m, top);
        c.quadraticCurveTo(x, top + 0.2 * m, x, top + 1.45 * m);
        c.lineTo(x, bot);
        c.lineTo(x0, bot);
        c.closePath();
      } else rr(c, x0, top, L, bot - top, 0.25 * m);
    };
    shape();
    c.fillStyle = css(silver.fill);
    c.fill();
    c.save();
    c.clip();
    c.fillStyle = css(stripe.fill);
    c.fillRect(x0, top + 2.15 * m, L + m, 0.22 * m);
    c.fillStyle = css(silver.hi);
    c.fillRect(x0, top, L + m, 0.14 * m);
    c.fillStyle = css(silver.dark);
    c.fillRect(x0, top + 2.4 * m, L + m, m);
    c.restore();
    shape();
    c.strokeStyle = css(silver.ink);
    c.lineWidth = lw * 1.2;
    c.stroke();
    const dxs = [2.4, 7.2, 12.0, 16.8].map((d) => x0 + d * m);
    const dw = 1.4 * m;
    const dTop = top + 0.25 * m;
    const glass = mix(surf(F, C('#26323A'), 0.4), inside, 0.72);
    for (let i = 0; i < 3; i++) {
      const wx = dxs[i] + dw / 2 + 0.55 * m;
      const r = {x: wx, y: top + 0.55 * m, w: dxs[i + 1] - dxs[i] - dw - 1.1 * m, h: 1.15 * m};
      rrect(c, r.x, r.y, r.w, r.h, 0.12 * m);
      inked(F, c, glass, lw * 0.5);
      out.windows.push(r);
      c.save();
      rrect(c, r.x, r.y, r.w, r.h, 0.12 * m);
      c.clip();
      if (o.inside) o.inside(r, 'window');
      else passengers(c, r, (o.seed ?? 0) + q * 13 + i * 3, Math.round((o.passengers ?? 0.8) * 3), mix(glass, surf(F, C('#3A4650'), 0.3), 0.6));
      c.fillStyle = css([1, 1, 1], 0.12);
      c.fillRect(r.x, r.y, r.w, r.h * 0.12);
      c.restore();
    }
    for (const dc of dxs) {
      const gw = dw * open;
      const gap = {x: dc - gw / 2, y: dTop, w: gw, h: yFloor - dTop};
      if (open > 0.01) {
        c.fillStyle = css(inside);
        c.fillRect(gap.x, gap.y, gap.w, gap.h);
        c.fillStyle = css(surf(F, C('#B8C4C0'), 0.5));
        c.fillRect(gap.x, yFloor - 0.12 * m, gap.w, 0.12 * m);
        if (o.inside) {
          c.save();
          c.beginPath();
          c.rect(gap.x, gap.y, gap.w, gap.h);
          c.clip();
          o.inside(gap, 'door');
          c.restore();
        }
        glowAt(c, dc, yFloor, dw * 0.9 * open, inside, 0.25 * open, 0.3);
      }
      const leaf = dw / 2;
      for (const s of [-1, 1]) {
        const lx = s < 0 ? dc - gw / 2 - leaf : dc + gw / 2;
        rrect(c, lx, dTop, leaf, yFloor - dTop, 0.05 * m);
        inked(F, c, shade(silver.fill, -0.02), lw * 0.6);
        rrect(c, lx + leaf * 0.18, dTop + 0.3 * m, leaf * 0.64, 1.1 * m, 0.06 * m);
        inked(F, c, glass, 0);
      }
      out.doors.push({rect: {x: dc - dw / 2, y: dTop, w: dw, h: yFloor - dTop}, gap});
    }
    if (q === 0) {
      rrect(c, x - 1.05 * m, top + 0.5 * m, 0.9 * m, 1.0 * m, 0.15 * m);
      inked(F, c, mix(surf(F, C('#2A3440'), 0.4), F.light.upper, 0.2), lw * 0.5);
      headlight(F, c, x - 0.15 * m, top + 2.0 * m, 1, m, 1, false);
    }
    if (blurK > 0.02) {
      c.fillStyle = css(mix(silver.fill, [1, 1, 1], 0.4), 0.35 * blurK);
      for (let s = 0; s < 6; s++) c.fillRect(x0, top + (0.4 + s * 0.38) * m, L, 0.06 * m);
    }
    x = x0 - 0.7 * m;
  }
  return out;
}

// ---- bicycle ---------------------------------------------------------------------------------------------------
export interface BikeOpts {
  m?: number; dir?: 1 | -1; dist?: number; speed?: number; frame?: RGB; basket?: boolean;
  crank?: number; // crank angle override (radians); default follows the distance (gear 2.6)
  rack?: boolean;
}
export interface BikeAnchors {seat: Pt; bar: Pt; pedalL: Pt; pedalR: Pt; hubF: Pt; hubR: Pt; crank: number; bb: Pt}

function bikeWheel(F: Frame, c: Ctx, x: number, y: number, r: number, ang: number, spin: number): void {
  const blur = clamp((Math.abs(spin) - 5) / 12);
  const tyre = cel(F, C('#2D2B30'));
  c.beginPath();
  c.arc(x, y, r * 0.95, 0, TAU);
  c.strokeStyle = css(tyre.fill);
  c.lineWidth = r * 0.1;
  c.stroke();
  c.strokeStyle = css(surf(F, C('#B9BCC2'), 0.7), 0.75);
  c.lineWidth = r * 0.035;
  c.beginPath();
  c.arc(x, y, r * 0.86, 0, TAU);
  c.stroke();
  const sp = 14;
  c.strokeStyle = css(surf(F, C('#C4C7CC'), 0.7), 0.7 * (1 - blur));
  c.lineWidth = Math.max(r * 0.014, 0.5 / F.px());
  c.beginPath();
  for (let i = 0; i < sp; i++) {
    const a = ang + (i / sp) * TAU;
    c.moveTo(x + Math.cos(a + 0.3) * r * 0.06, y + Math.sin(a + 0.3) * r * 0.06);
    c.lineTo(x + Math.cos(a) * r * 0.85, y + Math.sin(a) * r * 0.85);
  }
  c.stroke();
  if (blur > 0) {
    c.beginPath();
    c.arc(x, y, r * 0.5, 0, TAU);
    c.strokeStyle = css(surf(F, C('#C4C7CC'), 0.6), 0.22 * blur);
    c.lineWidth = r * 0.7;
    c.stroke();
  }
  c.beginPath();
  c.arc(x, y, r * 0.08, 0, TAU);
  c.fillStyle = css(surf(F, C('#8E9096'), 0.8));
  c.fill();
}

/** A city bicycle (28-inch, upright), side view; see the header for anchors. */
export function bicycle(F: Frame, x: number, yG: number, o: BikeOpts = {}): BikeAnchors {
  const c = F.ctx;
  const m = o.m ?? M;
  const d = o.dir ?? 1;
  const r = 0.34 * m;
  const dist = o.dist ?? x * d;
  const ang = dist / r;
  const crank = o.crank ?? ang / 2.6;
  const lw = Math.max(0.045 * m, 1.4 / F.px());
  const fr = cel(F, o.frame ?? C('#2F5E8E'));
  const P = (lx: number, ly: number): Pt => [x + d * lx * m, yG - ly * m];
  const hubR = P(-0.53, 0.34);
  const hubF = P(0.53, 0.34);
  const bb = P(-0.02, 0.3);
  const seatT = P(-0.24, 0.86);
  const head = P(0.37, 0.88);
  const headB = P(0.41, 0.74);
  const seat = P(-0.28, 0.94);
  const bar = P(0.3, 1.06);
  const cl = 0.17 * m;
  const pedal = (a: number): Pt => [bb[0] + d * Math.cos(a) * cl, bb[1] + Math.sin(a) * cl];
  const pedalL = pedal(crank + Math.PI);
  const pedalR = pedal(crank);
  bikeWheel(F, c, hubR[0], hubR[1], r, ang * d, (o.speed ?? 0) / r);
  bikeWheel(F, c, hubF[0], hubF[1], r, ang * d, (o.speed ?? 0) / r);
  pen(c, [bb, pedalL], surf(F, C('#55585E'), 0.3), lw * 0.8);
  const tubes: Pt[][] = [[hubR, bb, seatT, hubR], [seatT, headB], [bb, headB], [headB, head], [head, bar],
    [hubF, P(0.43, 0.72)], [seatT, seat]];
  if (o.rack) tubes.push([P(-0.7, 0.62), P(-0.28, 0.66)], [hubR, P(-0.62, 0.62)]);
  for (const T of tubes) pen(c, T, fr.ink, lw * 1.55);
  for (const T of tubes) pen(c, T, fr.fill, lw);
  pen(c, [seatT, headB], fr.hi, lw * 0.35);
  c.beginPath();
  c.arc(hubR[0], hubR[1], r * 1.08, d > 0 ? Math.PI * 1.05 : -0.05, d > 0 ? Math.PI * 1.85 : -Math.PI * 0.85 + TAU);
  c.strokeStyle = css(fr.fill);
  c.lineWidth = lw * 0.8;
  c.stroke();
  c.beginPath();
  c.ellipse((bb[0] + hubR[0]) / 2, (bb[1] + hubR[1]) / 2 + 0.01 * m, 0.3 * m, 0.06 * m, 0, 0, TAU);
  c.fillStyle = css(surf(F, C('#2E3036'), 0.4), 0.85);
  c.fill();
  c.beginPath();
  c.ellipse(seat[0] - d * 0.02 * m, seat[1], 0.13 * m, 0.045 * m, 0, 0, TAU);
  inked(F, c, cel(F, C('#2B2A2E')).fill, lw * 0.5);
  pen(c, [bar, [bar[0] - d * 0.12 * m, bar[1] + 0.02 * m]], surf(F, C('#2B2A2E'), 0.4), lw * 1.5);
  if (o.basket) {
    rrect(c, hubF[0] - 0.15 * m + d * 0.02 * m, head[1] - 0.07 * m, 0.34 * m, 0.25 * m, 0.04 * m);
    inked(F, c, cel(F, C('#B9A27A')).fill, lw * 0.5);
  }
  pen(c, [bb, pedalR], surf(F, C('#6A6E74'), 0.6), lw * 0.9);
  for (const p of [pedalL, pedalR]) {
    c.fillStyle = css(surf(F, C('#2B2A2E'), 0.5));
    c.fillRect(p[0] - 0.05 * m, p[1] - 0.015 * m, 0.1 * m, 0.03 * m);
  }
  c.beginPath();
  c.arc(bb[0], bb[1], 0.07 * m, 0, TAU);
  inked(F, c, cel(F, C('#9A9EA6')).fill, lw * 0.4);
  return {seat, bar, pedalL, pedalR, hubF, hubR, crank, bb};
}

// ---- scooters and cars ------------------------------------------------------------------------------------------
/** A parked electric scooter (the county town's), side view. Returns its box. */
export function scooter(F: Frame, x: number, yG: number, o: {m?: number; dir?: 1 | -1; body?: RGB; seed?: number} = {}): Rect {
  const c = F.ctx;
  const m = o.m ?? M;
  const d = o.dir ?? 1;
  const sd = o.seed ?? 0;
  const lw = lineW(F, m, 0.8);
  const cols = ['#D64B3C', '#3F7BC4', '#F2F0EA', '#2E2E34', '#E7B23A', '#6FB0A8'].map(C);
  const body = cel(F, o.body ?? cols[Math.floor(rnd(sd, 1) * cols.length)]);
  const r = 0.24 * m;
  const P = (lx: number, ly: number): Pt => [x + d * lx * m, yG - ly * m];
  c.fillStyle = css(F.light.line, 0.2);
  c.beginPath();
  c.ellipse(x, yG, 0.85 * m, 0.08 * m, 0, 0, TAU);
  c.fill();
  wheel(F, c, P(-0.55, 0)[0], yG - r, r, 0, 0, {bolts: 3, lw});
  wheel(F, c, P(0.58, 0)[0], yG - r, r, 0, 0, {bolts: 3, lw});
  const S = [P(-0.8, 0.45), P(-0.75, 0.75), P(-0.1, 0.78), P(0.1, 0.42), P(0.38, 0.42), P(0.5, 1.0), P(0.62, 1.0),
    P(0.7, 0.5), P(0.62, 0.3), P(-0.3, 0.3)];
  c.beginPath();
  c.moveTo(S[0][0], S[0][1]);
  for (let i = 1; i < S.length; i++) c.lineTo(S[i][0], S[i][1]);
  c.closePath();
  inked(F, c, body.fill, lw);
  c.save();
  c.clip();
  c.fillStyle = css(body.dark);
  c.fillRect(x - m, yG - 0.45 * m, 2 * m, 0.2 * m);
  c.restore();
  c.beginPath();
  c.ellipse(P(-0.42, 0.82)[0], P(-0.42, 0.82)[1], 0.36 * m, 0.07 * m, 0, 0, TAU);
  inked(F, c, cel(F, C('#2A282C')).fill, lw * 0.6);
  pen(c, [P(0.56, 1.0), P(0.5, 1.18), P(0.4, 1.2)], body.ink, lw * 1.2);
  if (rnd(sd, 2) < 0.5) {
    const bx = d > 0 ? P(-0.85, 1.25)[0] : P(-0.85, 1.25)[0] - 0.4 * m;
    rrect(c, bx, P(-0.85, 1.25)[1], 0.4 * m, 0.38 * m, 0.08 * m);
    inked(F, c, cel(F, C('#3A3A40')).fill, lw * 0.6);
  }
  if (rnd(sd, 3) < 0.4) {
    // a rain cover / a helmet hung on the mirror
    c.beginPath();
    c.arc(P(0.5, 1.12)[0], P(0.5, 1.12)[1] + 0.12 * m, 0.13 * m, Math.PI, TAU);
    inked(F, c, cel(F, C(rnd(sd, 4) < 0.5 ? '#F0D040' : '#E9E6E0')).fill, lw * 0.6);
  }
  return {x: x - 0.85 * m, y: yG - 1.25 * m, w: 1.7 * m, h: 1.25 * m};
}

export interface CarOpts {m?: number; dir?: 1 | -1; body?: RGB; kind?: 'sedan' | 'hatch' | 'taxi' | 'van'; seed?: number; lights?: number}

/** A city car, side view, x its middle on the road line yG. Returns its box and its light points
 *  (front, rear). */
export function car(F: Frame, x: number, yG: number, mv: Move, o: CarOpts = {}): {body: Rect; lights: Pt[]} {
  const c = F.ctx;
  const m = o.m ?? M;
  const d = o.dir ?? (mv.v < -1e-6 ? -1 : 1);
  const sd = o.seed ?? 0;
  const kind = o.kind ?? (['sedan', 'hatch', 'sedan', 'van'] as const)[Math.floor(rnd(sd, 1) * 4)];
  const pal = ['#E9E7E2', '#2E3138', '#8E959C', '#B8433A', '#3A5E8C', '#D9D2C2'].map(C);
  const body = cel(F, o.body ?? (kind === 'taxi' ? C('#3E9A5A') : pal[Math.floor(rnd(sd, 2) * pal.length)]));
  const L = (kind === 'van' ? 4.8 : kind === 'hatch' ? 3.9 : 4.6) * m;
  const r = 0.31 * m;
  const lw = lineW(F, m, 0.8);
  const {dy, pitch} = springs(mv.x * d, mv.v, mv.a * d, m, sd);
  const k = look(F);
  c.fillStyle = css(F.light.line, 0.24);
  c.beginPath();
  c.ellipse(x, yG, L * 0.55, 0.14 * m, 0, 0, TAU);
  c.fill();
  c.save();
  c.translate(x, yG - r + dy);
  c.rotate(pitch * d);
  c.scale(d, 1);
  const h = L / 2;
  const roofH = kind === 'van' ? 1.75 : 1.42;
  const S: Pt[] = kind === 'van'
    ? [[-h, 0.05 * m], [-h, -1.4 * m], [-h + 0.4 * m, -roofH * m], [h - 1.4 * m, -roofH * m], [h - 0.4 * m, -0.85 * m], [h, -0.6 * m], [h, 0.05 * m]]
    : [[-h, 0.05 * m], [-h + 0.05 * m, -0.62 * m], [-h + (kind === 'hatch' ? 0.25 : 0.8) * m, -0.75 * m],
      [-h + (kind === 'hatch' ? 0.5 : 1.25) * m, -roofH * m], [h - 1.75 * m, -roofH * m], [h - 1.05 * m, -0.78 * m],
      [h - 0.05 * m, -0.6 * m], [h, 0.05 * m]];
  const outline = () => {
    c.beginPath();
    c.moveTo(S[0][0], S[0][1]);
    for (let i = 1; i < S.length; i++) {
      const a = S[i - 1];
      const b = S[i];
      c.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
    }
    c.lineTo(S[S.length - 1][0], S[S.length - 1][1]);
    c.closePath();
  };
  outline();
  c.fillStyle = css(body.fill);
  c.fill();
  c.save();
  c.clip();
  c.fillStyle = css(body.dark);
  c.fillRect(-h - m, -0.32 * m, L + 2 * m, m);
  c.fillStyle = css(body.hi, 0.7);
  c.fillRect(-h - m, -roofH * m, L + 2 * m, 0.08 * m);
  if (kind === 'taxi') {
    c.fillStyle = css(cel(F, C('#F0D56A')).fill);
    c.fillRect(-h - m, -0.64 * m, L + 2 * m, 0.1 * m);
  }
  c.restore();
  outline();
  c.strokeStyle = css(body.ink);
  c.lineWidth = lw * 1.15;
  c.stroke();
  const glass = mix(glassCol(F, 0), F.light.line, k.night * 0.5);
  const g0 = kind === 'van' ? -h + 0.3 * m : -h + (kind === 'hatch' ? 0.55 : 1.3) * m;
  const g1 = kind === 'van' ? h - 1.45 * m : h - 1.8 * m;
  c.beginPath();
  c.moveTo(g0, -0.8 * m);
  c.lineTo(g0 + 0.15 * m, (-roofH + 0.1) * m);
  c.lineTo(g1, (-roofH + 0.1) * m);
  c.lineTo(g1 + 0.55 * m, -0.8 * m);
  c.closePath();
  inked(F, c, glass, lw * 0.5);
  c.fillStyle = css(body.fill);
  c.fillRect((g0 + g1) / 2 + 0.1 * m, (-roofH + 0.1) * m, 0.09 * m, (roofH - 0.9) * m);
  for (const a of [-h + 0.95 * m, h - 0.85 * m]) {
    c.beginPath();
    c.arc(a, 0, r * 1.2, Math.PI, TAU);
    c.fillStyle = css(surf(F, C('#222024'), 0.2));
    c.fill();
  }
  c.restore();
  for (const a of [-h + 0.95 * m, h - 0.85 * m]) wheel(F, c, x + d * a, yG - r + dy * 0.2, r, (mv.x * d) / r, mv.v / r, {lw});
  const lightsOn = o.lights ?? k.night;
  const fl: Pt = [x + d * (h - 0.08 * m), yG - r + dy - 0.5 * m];
  const tl: Pt = [x - d * (h - 0.06 * m), yG - r + dy - 0.55 * m];
  headlight(F, c, fl[0], fl[1], d, m * 0.7, lightsOn);
  taillight(F, c, tl[0], tl[1], m * 0.7, lightsOn, mv.a * d < -0.5 * m ? 0.8 : 0);
  c.fillStyle = css(mix(surf(F, C('#F4EEDC'), 0.9), C('#FFFFFF'), lightsOn));
  c.fillRect(Math.min(fl[0], fl[0] - d * 0.16 * m), fl[1] - 0.06 * m, 0.16 * m, 0.12 * m);
  c.fillStyle = css(mix(surf(F, C('#B8382E'), 0.8), C('#FF5A44'), lightsOn));
  c.fillRect(Math.min(tl[0], tl[0] + d * 0.1 * m), tl[1] - 0.07 * m, 0.1 * m, 0.14 * m);
  return {body: {x: x - h, y: yG - roofH * m - r, w: L, h: roofH * m + r}, lights: [fl, tl]};
}

void lerp;
