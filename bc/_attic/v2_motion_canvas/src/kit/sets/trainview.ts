/**
 * sets/trainview: the green train seen from inside, side view: the key shot of act 3. A wide window
 * (about two thirds of the frame), the carriage around it warm and lived-in: cream walls in the
 * afternoon light, a green dado, a luggage rack with bags, a curtain gathered and tied at one side,
 * a jacket on its hook, the little table under the window with a tea glass that trembles with the
 * track (rail joints every 12.5 m, a hum between), the aluminium frame and its raised lower sash,
 * and on the glass a faint reflection of the interior (the opposite lamp and seat backs; strong in
 * the tunnel's dark). The carriage moves with the train, so it is drawn as coloured line art.
 *
 * The world outside is drawn by o.outside(G, dist): G is a fresh Frame (same time, F.light, its own
 * camera at rest) composited through the glass, so the act author can paint it with the nature kit
 * in G.layer(p, ...) and pan by dist * p. Without it the default layers here are used: far
 * mountains, hills, paddies and ridges, poles flicking past, marked passing objects (o.items), the
 * tunnel's dark and lamps (o.tunnel). Everything outside is a pure function of dist.
 *
 *   const v = trainWindow(F, {x: 320, y: 250, w: 1280, h: 560}, {dist: mv.x,
 *     outside: (G, d) => { G.cam = Cam.at(960 + d, 540); G.layer(0.3, () => hills(G)); }});
 *   v.glass          // the glass rect (world units): the Student's hand goes on it
 *   v.at(0.6, 1800)  // the window x of world point 1800 on the default paddy layer
 *   v.seat, v.table  // where the Student sits; the table top's y
 *   v.reflect        // where his reflection belongs on the glass
 *
 *   hardSeat(F, xBack, yFloor, m, facing)   one bench of the hard-seat bay seen end-on from the
 *       aisle: its tall back at xBack, the cushion reaching toward `facing` (-1 left, +1 right),
 *       a solid end panel with an armrest. Draw it after the person who sits on it: the panel
 *       stands between him and the aisle and hides his legs. -> {seat: the hip point, back}
 */
import type {Frame} from '../frame';
import {Pt, RGB, TAU, clamp, css, fbm, fract, mix, rnd, shade} from '../core';
import {C, Ctx, M, Rect, WARM, emit, faceW, glowAt, rr, surf} from './paint';
import {cel} from './vehicles';

export interface PassItem {p: number; x: number; kind: 'tree' | 'roofs' | 'pole' | 'house'; seed?: number}
export interface TrainWinOpts {
  dist: number; // distance travelled (world units of parallax 1)
  /** Draw the world outside (see the header); replaces the default layers. */
  outside?: (G: Frame, dist: number) => void;
  tunnel?: number; // 0 open country ... 1 inside the tunnel (darkens whatever is outside)
  /** The train's speed, world units of dist per second: the tunnel lamps smear over a 1/30 s
   *  exposure (default 0: sharp lamps). */
  speed?: number;
  items?: PassItem[]; // marked things to pass on the default layers
  /** Paint into the default outside after the layer of parallax p (a running Boy in the paddies). */
  extra?: (p: number, at: (x: number) => number) => void;
  sash?: number; // 0..1 the lower sash raised
  curtain?: -1 | 1; // the side the curtain is tied at (default left)
  jacket?: boolean; // the jacket on its hook beside the window (default true)
  reflect?: number; // 0..1 the interior's reflection on the glass (default from the outside light)
  seed?: number;
}
export interface TrainWinAnchors {
  glass: Rect; frame: Rect; seat: Pt; table: number; at: (p: number, x: number) => number; reflect: Rect; tea: Pt;
}

const LAYERS = [0.04, 0.12, 0.3, 0.6, 1.0];

/** The window and the carriage around it (see the header). r: the window's outer frame. */
export function trainWindow(F: Frame, r: Rect, o: TrainWinOpts): TrainWinAnchors {
  const c = F.ctx;
  const m = r.h / 0.95; // the window is about 0.95 m tall: m is world units per metre here
  const tun = clamp(o.tunnel ?? 0);
  const ft = 0.07 * m;
  const glass = {x: r.x + ft, y: r.y + ft, w: r.w - 2 * ft, h: r.h - 2 * ft};
  const s = glass.h / M; // window units per world unit of the default outside (1 m of view per window metre)
  const at = (p: number, x: number) => glass.x + glass.w / 2 + (x - o.dist * p) * s;
  // ---- outside, through the glass
  if (o.outside) {
    const cam = F.lcam();
    const [ax, ay] = cam.toScreen(glass.x, glass.y);
    const [bx, by] = cam.toScreen(glass.x + glass.w, glass.y + glass.h);
    F.sub((G) => {
      G.light = F.light;
      o.outside!(G, o.dist);
    }, F.t, {mask: (cc) => cc.rect(ax, ay, bx - ax, by - ay)});
    c.save();
    c.beginPath();
    c.rect(glass.x, glass.y, glass.w, glass.h);
    c.clip();
  } else {
    c.save();
    c.beginPath();
    c.rect(glass.x, glass.y, glass.w, glass.h);
    c.clip();
    defaultOutside(F, c, glass, s, o);
  }
  if (tun > 0.01) {
    c.fillStyle = css(C('#06080C'), tun);
    c.fillRect(glass.x, glass.y, glass.w, glass.h);
    const gap = glass.w * 0.85;
    const ph = ((-(o.dist / (12 * M)) * gap % gap) + gap) % gap;
    // the smear of one 1/30 s exposure, in window units
    const smear = Math.max(glass.h * 0.16, (Math.abs(o.speed ?? 0) / 30 / (12 * M)) * gap);
    for (let x = glass.x + ph - gap; x < glass.x + glass.w + gap; x += gap) {
      glowAt(c, x + smear / 2, glass.y + glass.h * 0.55, glass.h * 0.45 + smear * 0.3, C('#FFD9A0'), 0.9 * tun, 0.4);
      c.fillStyle = css(C('#FFE8C0'), tun);
      c.beginPath();
      rr(c, x, glass.y + glass.h * 0.53, smear, glass.h * 0.04, glass.h * 0.02);
      c.fill();
    }
  }
  // the interior's reflection: the lamp across the aisle, seat backs, a warm haze
  const rk = clamp(o.reflect ?? 0.12 + 0.55 * tun + 0.3 * F.light.night);
  if (rk > 0.01) {
    c.globalCompositeOperation = 'screen';
    c.fillStyle = css(mix(C('#F2E2C0'), emit(F, WARM), tun), 0.06 * rk + 0.04);
    c.fillRect(glass.x, glass.y, glass.w, glass.h);
    glowAt(c, glass.x + glass.w * 0.78, glass.y + glass.h * 0.12, glass.h * 0.35, C('#FFE6B8'), 0.5 * rk, 0.6, 'screen');
    c.fillStyle = css(C('#C8A880'), 0.22 * rk);
    for (const u of [0.08, 0.62]) {
      c.beginPath();
      rr(c, glass.x + glass.w * u, glass.y + glass.h * 0.55, glass.w * 0.26, glass.h * 0.6, glass.h * 0.08);
      c.fill();
    }
    c.globalCompositeOperation = 'source-over';
  }
  c.fillStyle = css([1, 1, 1], 0.06 * (1 - tun));
  c.beginPath();
  c.moveTo(glass.x + glass.w * 0.1, glass.y + glass.h);
  c.lineTo(glass.x + glass.w * 0.22, glass.y);
  c.lineTo(glass.x + glass.w * 0.27, glass.y);
  c.lineTo(glass.x + glass.w * 0.15, glass.y + glass.h);
  c.fill();
  c.restore();
  carriage(F, c, r, glass, m, o, tun);
  const tableY = r.y + r.h + 0.06 * m;
  const tea = teaGlass(F, c, r, tableY, m, o.dist);
  return {glass, frame: r, seat: [r.x + r.w * 0.5, tableY + 0.4 * m], table: tableY, at, tea,
    reflect: {x: glass.x + glass.w * 0.3, y: glass.y + glass.h * 0.12, w: glass.w * 0.4, h: glass.h * 0.85}};
}

/** The default world outside (see the header), clipped to the glass by the caller. */
function defaultOutside(F: Frame, c: Ctx, glass: Rect, s: number, o: TrainWinOpts): void {
  const L = F.light;
  const hz = glass.y + glass.h * 0.45;
  const g = c.createLinearGradient(0, glass.y, 0, hz);
  g.addColorStop(0, css(L.zenith));
  g.addColorStop(0.6, css(L.upper));
  g.addColorStop(1, css(L.horizon));
  c.fillStyle = g;
  c.fillRect(glass.x, glass.y, glass.w, glass.h);
  if (L.sunA > 0.05) glowAt(c, glass.x + glass.w * L.sunX, hz - glass.h * 0.2, glass.h * 0.9, L.glow, L.glowA * 0.5);
  const at = (p: number, x: number) => glass.x + glass.w / 2 + (x - o.dist * p) * s;
  for (const p of LAYERS) {
    const base = hz + glass.h * (p - 0.04) * 0.6;
    const off = o.dist * p * s;
    const ridge = (x: number) => base - glass.h * (0.22 - p * 0.15) * fbm((x + off) / (glass.h * (0.8 + p)), 7 + p * 10, 4);
    const col = p < 0.2 ? C('#7C8CA8') : p < 0.5 ? C('#6F9A6A') : C(p < 0.9 ? '#8FB866' : '#9CC46C');
    const tone = mix(surf(F, col, faceW(F, 'front') * 0.8 + 0.2, p), L.fog, F.fogw(p) * 0.8);
    c.fillStyle = css(tone);
    c.beginPath();
    c.moveTo(glass.x - 5, glass.y + glass.h + 5);
    for (let x = glass.x - 5; x <= glass.x + glass.w + 10; x += 8) c.lineTo(x, p >= 0.6 ? base : ridge(x));
    c.lineTo(glass.x + glass.w + 10, glass.y + glass.h + 5);
    c.fill();
    if (p >= 0.6) {
      const rows = p > 0.9 ? 3 : 5;
      for (let i = 0; i < rows; i++) {
        const y = base + (glass.y + glass.h - base) * (i / rows);
        c.fillStyle = css(shade(tone, i % 2 ? 0.05 : -0.04));
        c.fillRect(glass.x, y, glass.w, ((glass.y + glass.h - base) / rows) * 0.6);
        c.fillStyle = css(mix(L.upper, tone, 0.5), 0.35);
        c.fillRect(glass.x, y + ((glass.y + glass.h - base) / rows) * 0.55, glass.w, 1.2);
      }
    }
    for (const it of o.items ?? []) if (Math.abs(it.p - p) < 0.01) passing(c, at(p, it.x), base, glass.h * (0.4 + p * 0.5), it, tone);
    if (p === 1.0) {
      const gap = 50 * M * s;
      const ph = ((-off % gap) + gap) % gap;
      for (let x = glass.x + ph - gap; x < glass.x + glass.w + gap; x += gap) {
        c.fillStyle = css(surf(F, C('#8A8478'), 0.4, 1));
        c.fillRect(x, glass.y - 5, glass.h * 0.05, glass.h + 10);
      }
    }
    o.extra?.(p, (x) => at(p, x));
  }
}

/** The carriage around the window: walls, rack, bags, curtain, jacket, frame, sash, table. */
function carriage(F: Frame, c: Ctx, r: Rect, glass: Rect, m: number, o: TrainWinOpts, tun: number): void {
  const L = F.light;
  const lw = Math.max(0.01 * m, 1.2 / F.px());
  const ink = (col: RGB, k = 1) => {
    c.strokeStyle = css(F.ink(col));
    c.lineWidth = lw * k;
    c.lineJoin = 'round';
    c.lineCap = 'round';
    c.stroke();
  };
  // the interior's own light: the afternoon through the windows, the carriage lamps in the tunnel
  const warm = (base: RGB, k = 1): RGB => mix(cel(F, base, k).fill, mulW(base), 0.35 + 0.4 * tun);
  const [vl, vt, vr, vb] = F.view(F.p, 40);
  const wallC = warm(C('#EFE2C2'));
  const hole = new Path2D();
  hole.rect(vl, vt, vr - vl, vb - vt);
  hole.rect(glass.x + glass.w, glass.y, -glass.w, glass.h); // the frame covers the rest: no gaps at its round corners
  c.fillStyle = c.createLinearGradient(0, vt, 0, vb);
  (c.fillStyle as CanvasGradient).addColorStop(0, css(shade(wallC, -0.06)));
  (c.fillStyle as CanvasGradient).addColorStop(0.5, css(wallC));
  (c.fillStyle as CanvasGradient).addColorStop(1, css(shade(wallC, -0.08)));
  c.fill(hole, 'evenodd');
  // the sun's patch on the wall beside the window (gone in the tunnel)
  if (L.sunA > 0.05 && tun < 0.95) {
    const sx = L.sunX > 0.5 ? r.x - 0.5 * m : r.x + r.w + 0.5 * m;
    glowAt(c, sx, r.y + r.h * 0.7, 0.7 * m, mix(L.key, WARM, 0.5), 0.22 * (1 - tun), 1.3);
  }
  // the green dado below the table, its chrome strip
  const tableY = r.y + r.h + 0.06 * m;
  const green = warm(C('#2E6A4C'));
  c.fillStyle = css(green);
  c.fillRect(vl, tableY + 0.05 * m, vr - vl, vb - tableY);
  c.fillStyle = css(warm(C('#C8CCCE')));
  c.fillRect(vl, tableY + 0.05 * m, vr - vl, 0.025 * m);
  // the luggage rack: two bars on brackets, bags and a bedroll on it
  const rackY = r.y - 0.45 * m;
  const steel = warm(C('#B8BCC0'));
  c.fillStyle = css(steel);
  c.fillRect(vl, rackY, vr - vl, 0.03 * m);
  c.fillRect(vl, rackY + 0.12 * m, vr - vl, 0.025 * m);
  for (let x = r.x - 1.2 * m; x < r.x + r.w + 1.2 * m; x += 0.85 * m) c.fillRect(x, rackY - 0.02 * m, 0.025 * m, 0.4 * m);
  const bags: Array<[number, number, number, string]> = [[0.08, 0.55, 0.34, '#3E5E8E'], [0.3, 0.35, 0.26, '#B8463A'],
    [0.62, 0.7, 0.3, '#7A6A4A'], [0.86, 0.3, 0.22, '#E8DCC4']];
  for (const [u, bw, bh, col] of bags) {
    const bc = warm(C(col));
    c.beginPath();
    rr(c, r.x + r.w * u, rackY - bh * m, bw * m, bh * m, 0.07 * m);
    c.fillStyle = css(bc);
    c.fill();
    ink(bc);
    c.fillStyle = css(shade(bc, -0.1));
    c.fillRect(r.x + r.w * u, rackY - bh * m * 0.35, bw * m, 0.025 * m);
  }
  // the frame: a rounded aluminium surround, the raised lower sash, its catch
  const fr = warm(C('#C8CCCE'));
  c.beginPath();
  rr(c, r.x, r.y, r.w, r.h, 0.05 * m);
  rr(c, glass.x, glass.y, glass.w, glass.h, 0.025 * m);
  c.fillStyle = css(fr);
  c.fill('evenodd');
  ink(fr);
  const sash = clamp(o.sash ?? 0.35);
  const sy = glass.y + glass.h * (0.55 - 0.4 * sash);
  c.beginPath();
  c.rect(glass.x, sy, glass.w, 0.035 * m);
  c.fillStyle = css(fr);
  c.fill();
  ink(fr, 0.7);
  for (const u of [0.25, 0.75]) {
    c.beginPath();
    rr(c, glass.x + glass.w * u - 0.04 * m, sy - 0.03 * m, 0.08 * m, 0.03 * m, 0.01 * m);
    c.fillStyle = css(shade(fr, -0.1));
    c.fill();
  }
  c.fillStyle = css(shade(fr, -0.08));
  c.fillRect(glass.x + glass.w / 2 - 0.012 * m, glass.y, 0.024 * m, sy - glass.y);
  // the curtain: on its rail above, gathered and tied with a band at one side
  const side = o.curtain ?? -1;
  const cc = warm(C('#D8C090'));
  const railY = r.y - 0.08 * m;
  c.fillStyle = css(steel);
  c.fillRect(r.x - 0.2 * m, railY, r.w + 0.4 * m, 0.025 * m);
  const ex = side < 0 ? r.x - 0.12 * m : r.x + r.w + 0.12 * m;
  const d = -side;
  const cw = 0.42 * m;
  const tieY = r.y + r.h * 0.55;
  c.beginPath();
  c.moveTo(ex, railY);
  c.lineTo(ex + d * cw, railY);
  c.quadraticCurveTo(ex + d * cw * 0.7, tieY - 0.25 * m, ex + d * cw * 0.32, tieY);
  c.quadraticCurveTo(ex + d * cw * 0.85, tieY + 0.3 * m, ex + d * cw * 0.75, r.y + r.h + 0.05 * m);
  c.lineTo(ex, r.y + r.h + 0.05 * m);
  c.closePath();
  c.fillStyle = css(cc);
  c.fill();
  ink(cc);
  c.save();
  c.clip();
  // folds: soft darker bands converging on the tie
  c.strokeStyle = css(shade(cc, -0.1));
  c.lineWidth = lw * 1.6;
  for (let i = 1; i < 5; i++) {
    const u = i / 5;
    c.beginPath();
    c.moveTo(ex + d * cw * u, railY);
    c.quadraticCurveTo(ex + d * cw * u * 0.6, tieY - 0.1 * m, ex + d * cw * 0.22 * u, tieY);
    c.quadraticCurveTo(ex + d * cw * u * 0.75, tieY + 0.2 * m, ex + d * cw * u * 0.7, r.y + r.h + 0.05 * m);
    c.stroke();
  }
  // a thin stripe printed near the hem
  c.fillStyle = css(warm(C('#B8463A')), 0.8);
  c.fillRect(ex - m, r.y + r.h - 0.06 * m, 2 * m, 0.025 * m);
  c.restore();
  const band = warm(C('#B8463A'));
  c.beginPath();
  rr(c, ex + d * cw * 0.1 - 0.02 * m, tieY - 0.03 * m, cw * 0.32, 0.06 * m, 0.02 * m);
  c.fillStyle = css(band);
  c.fill();
  ink(band, 0.7);
  // a jacket on its hook on the far side of the window
  const jx = side < 0 ? r.x + r.w + 0.3 * m : r.x - 0.6 * m;
  const jc = warm(C('#5A6E8A'));
  if (o.jacket === false) return tableAndThings(F, c, r, m, warm, ink, tableY);
  c.beginPath();
  c.moveTo(jx + 0.15 * m, r.y + 0.05 * m);
  c.quadraticCurveTo(jx, r.y + 0.15 * m, jx - 0.02 * m, r.y + 0.75 * m);
  c.lineTo(jx + 0.32 * m, r.y + 0.78 * m);
  c.quadraticCurveTo(jx + 0.3 * m, r.y + 0.15 * m, jx + 0.15 * m, r.y + 0.05 * m);
  c.fillStyle = css(jc);
  c.fill();
  ink(jc);
  c.beginPath();
  c.arc(jx + 0.15 * m, r.y + 0.03 * m, 0.025 * m, 0, TAU);
  c.fillStyle = css(steel);
  c.fill();
  tableAndThings(F, c, r, m, warm, ink, tableY);
}

/** The table under the window: a laminate top on a bracket, a bag of sunflower seeds, oranges. */
function tableAndThings(F: Frame, c: Ctx, r: Rect, m: number, warm: (b: RGB, k?: number) => RGB,
  ink: (col: RGB, k?: number) => void, tableY: number): void {
  // the table under the window: a laminate top on a bracket, crumbs of life on it
  const tb = warm(C('#B89A6A'));
  c.beginPath();
  rr(c, r.x + r.w * 0.22, tableY - 0.035 * m, r.w * 0.56, 0.07 * m, 0.02 * m);
  c.fillStyle = css(tb);
  c.fill();
  ink(tb);
  c.beginPath();
  c.moveTo(r.x + r.w * 0.45, tableY + 0.035 * m);
  c.lineTo(r.x + r.w * 0.5, tableY + 0.3 * m);
  c.lineTo(r.x + r.w * 0.55, tableY + 0.035 * m);
  c.fillStyle = css(shade(tb, -0.12));
  c.fill();
  // a bag of sunflower seeds and two oranges at the table's end
  const oc = warm(C('#E8862E'));
  for (const u of [0.66, 0.7]) {
    c.beginPath();
    c.arc(r.x + r.w * u, tableY - 0.085 * m, 0.05 * m, 0, TAU);
    c.fillStyle = css(oc);
    c.fill();
    ink(oc, 0.8);
  }
  const bagC = warm(C('#D8402E'));
  c.beginPath();
  rr(c, r.x + r.w * 0.27, tableY - 0.16 * m, 0.16 * m, 0.13 * m, 0.03 * m);
  c.fillStyle = css(bagC);
  c.fill();
  ink(bagC, 0.8);
}

/** The tea glass on the table: a tall glass in a mesh sleeve with tea and leaves, its lid; it
 *  trembles with the track (a jolt at every rail joint, a hum between), the tea's surface tilts. */
function teaGlass(F: Frame, c: Ctx, r: Rect, tableY: number, m: number, dist: number): Pt {
  const joint = fract(dist / (12.5 * M));
  const jolt = Math.exp(-joint * 30) * Math.sin(joint * 160);
  const hum = Math.sin(dist * 0.031) * 0.3 + Math.sin(dist * 0.077 + 1) * 0.2;
  const dx = (jolt * 0.006 + hum * 0.0015) * m;
  const dy = -Math.abs(jolt) * 0.004 * m;
  const tilt = jolt * 0.05 + hum * 0.012;
  const x = r.x + r.w * 0.56 + dx;
  const yB = tableY - 0.035 * m + dy;
  const gw = 0.085 * m;
  const gh = 0.2 * m;
  const lw = Math.max(0.008 * m, 1.1 / F.px());
  const gl = mix(F.light.upper, C('#E8F0EC'), 0.6);
  const tea = mix(cel(F, C('#C8962E')).fill, emit(F, C('#E8B040')), 0.3);
  // tea with its leaves, the surface tilted by the shake
  c.save();
  c.beginPath();
  c.rect(x - gw / 2, yB - gh, gw, gh);
  c.clip();
  const ty = yB - gh * 0.72;
  c.beginPath();
  c.moveTo(x - gw / 2, ty + tilt * gw * 0.5);
  c.lineTo(x + gw / 2, ty - tilt * gw * 0.5);
  c.lineTo(x + gw / 2, yB);
  c.lineTo(x - gw / 2, yB);
  c.closePath();
  c.fillStyle = css(tea, 0.85);
  c.fill();
  c.fillStyle = css(shade(tea, -0.25, 0.8), 0.8);
  for (let i = 0; i < 6; i++) {
    c.beginPath();
    c.ellipse(x + (rnd(i, 3) - 0.5) * gw * 0.7, yB - gh * (0.05 + 0.6 * rnd(i, 4)) + Math.sin(dist * 0.01 + i) * 0.004 * m,
      0.012 * m, 0.005 * m, rnd(i, 5) * 3, 0, TAU);
    c.fill();
  }
  c.restore();
  // the glass, its mesh sleeve, the lid
  c.beginPath();
  rr(c, x - gw / 2, yB - gh, gw, gh, 0.012 * m);
  c.fillStyle = css(gl, 0.25);
  c.fill();
  c.strokeStyle = css(F.ink(gl, 0.4), 0.9);
  c.lineWidth = lw;
  c.stroke();
  c.strokeStyle = css(cel(F, C('#3E6A9A')).fill, 0.7);
  c.lineWidth = lw * 0.8;
  c.beginPath();
  for (let i = 0; i < 4; i++) {
    const yy = yB - gh * (0.1 + i * 0.12);
    c.moveTo(x - gw / 2, yy);
    c.lineTo(x + gw / 2, yy - gh * 0.06);
  }
  c.stroke();
  const lid = cel(F, C('#E8E4DA'));
  c.beginPath();
  rr(c, x - gw * 0.55, yB - gh - 0.03 * m, gw * 1.1, 0.035 * m, 0.012 * m);
  c.fillStyle = css(lid.fill);
  c.fill();
  c.strokeStyle = css(lid.ink);
  c.lineWidth = lw;
  c.stroke();
  c.fillStyle = css([1, 1, 1], 0.45);
  c.fillRect(x - gw * 0.35, yB - gh * 0.9, gw * 0.08, gh * 0.75);
  return [x, yB - gh];
}

/** A colour lit warm by the carriage's own light. */
const mulW = (b: RGB): RGB => mix(b, mix(b, C('#FFD9A0'), 0.45), 0.6);

/** One hard-seat bench seen end-on from the aisle (see the header). m: world units per metre. */
export function hardSeat(F: Frame, xBack: number, yFloor: number, m: number, facing: -1 | 1 = -1,
  o: {tunnel?: number} = {}): {seat: Pt; back: number} {
  const c = F.ctx;
  const tun = clamp(o.tunnel ?? 0);
  const lw = Math.max(0.01 * m, 1.2 / F.px());
  const warm = (base: RGB, k = 1): RGB => mix(cel(F, base, k).fill, mulW(base), 0.35 + 0.4 * tun);
  const d = facing;
  const backW = 0.16 * m;
  const backH = 1.18 * m;
  const seatH = 0.46 * m;
  const depth = 0.5 * m;
  const xb0 = d < 0 ? xBack : xBack - backW; // the back's two faces
  const xb1 = xb0 + backW;
  const xFront = xBack + d * depth; // the cushion's front edge
  // the end panel: an L of painted steel with a vinyl cap, a rounded top to the back
  const panel = warm(C('#3E6E78'));
  c.beginPath();
  c.moveTo(xb0, yFloor);
  c.lineTo(xb0, yFloor - backH + 0.08 * m);
  c.quadraticCurveTo(xb0, yFloor - backH, xb0 + backW / 2, yFloor - backH);
  c.quadraticCurveTo(xb1, yFloor - backH, xb1, yFloor - backH + 0.08 * m);
  c.lineTo(xb1, yFloor);
  c.closePath();
  c.fillStyle = css(panel);
  c.fill();
  c.strokeStyle = css(F.ink(panel));
  c.lineWidth = lw;
  c.lineJoin = 'round';
  c.stroke();
  // the end panel under the armrest: painted steel from the floor to the armrest, rounded at the
  // front, a darker kick band at the floor; the cushion's edge shows just behind it
  const vin = warm(C('#2F5E6E'));
  const front = xFront + d * 0.1 * m; // the panel reaches a little past the cushion (over the knees)
  const cx0 = Math.min(front, xBack);
  const cx1 = Math.max(front, xBack);
  const armY = yFloor - 0.64 * m;
  c.beginPath();
  rr(c, cx0, yFloor - seatH - 0.09 * m, cx1 - cx0, 0.12 * m, 0.05 * m);
  c.fillStyle = css(shade(vin, -0.05));
  c.fill();
  const panelC = warm(C('#3A5E66'));
  c.beginPath();
  c.moveTo(cx0, yFloor);
  c.lineTo(cx0, armY + 0.1 * m);
  c.quadraticCurveTo(cx0, armY, cx0 + 0.1 * m, armY);
  c.lineTo(cx1 - 0.1 * m, armY);
  c.quadraticCurveTo(cx1, armY, cx1, armY + 0.1 * m);
  c.lineTo(cx1, yFloor);
  c.closePath();
  c.fillStyle = c.createLinearGradient(0, armY, 0, yFloor);
  (c.fillStyle as CanvasGradient).addColorStop(0, css(panelC));
  (c.fillStyle as CanvasGradient).addColorStop(1, css(shade(panelC, -0.12)));
  c.fill();
  c.strokeStyle = css(F.ink(panelC));
  c.lineWidth = lw;
  c.stroke();
  c.fillStyle = css(shade(panelC, -0.2), 0.8);
  c.fillRect(cx0 + 0.02 * m, yFloor - 0.12 * m, cx1 - cx0 - 0.04 * m, 0.1 * m);
  // the armrest: a vinyl-capped rail along the panel's top
  c.beginPath();
  rr(c, cx0 - 0.02 * m, armY - 0.05 * m, cx1 - cx0 + 0.04 * m, 0.08 * m, 0.04 * m);
  c.fillStyle = css(vin);
  c.fill();
  c.strokeStyle = css(F.ink(vin));
  c.lineWidth = lw;
  c.stroke();
  c.fillStyle = css(mix(vin, [1, 1, 1], 0.2), 0.8);
  c.fillRect(cx0 + 0.04 * m, armY - 0.04 * m, cx1 - cx0 - 0.08 * m, 0.018 * m);
  // the grab rail on top of the back, its chrome catching the light
  c.beginPath();
  rr(c, xb0 - 0.02 * m, yFloor - backH - 0.035 * m, backW + 0.04 * m, 0.05 * m, 0.025 * m);
  c.fillStyle = css(warm(C('#C8CCCE')));
  c.fill();
  c.strokeStyle = css(F.ink(warm(C('#C8CCCE'))));
  c.lineWidth = lw * 0.8;
  c.stroke();
  // the floor's shadow under the bench
  c.fillStyle = css(F.light.line, 0.25);
  c.beginPath();
  c.ellipse((cx0 + cx1) / 2, yFloor, (cx1 - cx0) * 0.6, 0.03 * m, 0, 0, TAU);
  c.fill();
  return {seat: [xBack + d * 0.22 * m, yFloor - seatH - 0.04 * m], back: d < 0 ? xb0 : xb1};
}

/** One passing object in the default outside (x its foot, yB the layer's ground, h its scale). */
function passing(c: Ctx, x: number, yB: number, h: number, it: PassItem, tone: RGB): void {
  const sd = it.seed ?? 0;
  if (it.kind === 'tree') {
    c.fillStyle = css(shade(tone, -0.2, 0.8));
    c.fillRect(x - h * 0.04, yB - h * 0.4, h * 0.08, h * 0.4);
    c.fillStyle = css(shade(mix(tone, C('#3E6A3A'), 0.5), -0.05));
    for (let i = 0; i < 7; i++) {
      c.beginPath();
      c.arc(x + (rnd(i, sd) - 0.5) * h * 0.7, yB - h * (0.5 + 0.3 * rnd(i, sd + 1)), h * (0.18 + 0.1 * rnd(i, sd + 2)), 0, TAU);
      c.fill();
    }
  } else if (it.kind === 'roofs' || it.kind === 'house') {
    const n = it.kind === 'roofs' ? 5 : 1;
    for (let i = 0; i < n; i++) {
      const hx = x + i * h * 0.55 + rnd(i, sd) * h * 0.1;
      const hw = h * (0.35 + 0.1 * rnd(i, sd + 1));
      const hh = h * (0.22 + 0.1 * rnd(i, sd + 2));
      c.fillStyle = css(mix(C('#F0ECE2'), tone, 0.35));
      c.fillRect(hx, yB - hh, hw, hh);
      c.fillStyle = css(mix(C('#5A5E66'), tone, 0.3));
      c.beginPath();
      c.moveTo(hx - hw * 0.08, yB - hh);
      c.lineTo(hx + hw / 2, yB - hh - hw * 0.22);
      c.lineTo(hx + hw * 1.08, yB - hh);
      c.fill();
      c.fillStyle = css(mix(C('#3A4252'), tone, 0.3));
      c.fillRect(hx + hw * 0.2, yB - hh * 0.65, hw * 0.15, hh * 0.25);
      c.fillRect(hx + hw * 0.6, yB - hh * 0.65, hw * 0.15, hh * 0.25);
    }
  } else {
    c.fillStyle = css(shade(tone, -0.25));
    c.fillRect(x, yB - h, h * 0.03, h);
  }
}
