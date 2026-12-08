/**
 * Part 3 helpers, the hard years (180.93 to 198.64): the parting in the rain, the job fair, the
 * library at night, the dorm washroom mirror. Every shot is a clip (bx/art/shots/p3_campus.json; key
 * frames in bx/art/spec/p3_campus.json); code draws the rain and the rejection panels over them.
 *
 *   J 180.93   rain         clip cam_j (cam_j_a -> cam_j_b, locked off): the ginkgo avenue in grey
 *                           rain, the Girl walks away under her umbrella, slows (182.7), half turns her
 *                           head (183.2), walks on (184.35); he stands at the left, his head going down
 *                           (from 183.6). Code: the rain, its splashes on the path (never on him or
 *                           on her and her reflection), a soft halo round each lamp with the rain lit
 *                           as it falls through it
 *     184.74   rain, close  clip cam_j2 (cam_j2_a -> cam_j2_b): his head and shoulders in profile in the
 *                           rain, eyes shut on 186.14; far down the avenue her umbrella going into the
 *                           grey. Code: the rain, the lamps' halos
 *   K 187.05   job fair     clip cam_k (cam_k_a -> cam_k_b, locked off): the hall packed with a crowd
 *                           that presses and raises its papers; the knot behind him surges past and he
 *                           staggers (187.52), fixes his glasses (187.94), raises his paper (188.35), is
 *                           bumped (189.19), holds it to his chest (189.75). Code: the rejection panels
 *                           (188.35, 189.19, 189.75, 190.58), a red mark each, the hall dimming under them
 *   L 191.46   library      clips cam_l1 .. cam_l4 (cam_l1_a, cam_l2_a, cam_l3_a, cam_l4_a -> cam_l4_b,
 *                           one set, locked off): the night reading room empties in jumps (192.80,
 *                           193.63, 195.02: ten readers, four, two, him alone under the last lamp, the
 *                           clock going on), the readers busy; alone, he sits back and looks up (195.3)
 *   M 196.95   mirror       clip cam_m (cam_m_a -> cam_m_b, locked off): the washroom from behind him,
 *                           leaning on the trough, head down, the tap running; in the mirror the Boy
 *                           stands in the reflected doorway in his own light; the real doorway at the
 *                           right is empty. Hard cut at 198.64.
 */
import type {Frame} from '../kit/frame';
import {LIGHTS, mixLight} from '../kit/light';
import {H, RGB, TAU, W, clamp, css, glow, hex, lerp, mix, ramp, rnd, smooth} from '../kit/core';
import {clipShot} from '../kit/art';
import {ROOM_LIGHTS} from '../kit/sets/interiors';
import {Panel, panels} from '../kit/fx';
import {rain, world} from '../kit/world';

// ---- shot J, 180.93 - 187.05: the Girl walks away under her umbrella; his face in the rain ------------
const RAINY = {...LIGHTS.rain, front: 0.5};

/** The avenue's lamps in each clip (film px, read off the pictures: x, y, the lamp's size), each with a
 *  soft halo in the wet air and the rain lit where it falls through it. The lamp just behind his head in
 *  cam_j is left out (its halo would lie on him); the one beside his face in cam_j2 keeps a small one. */
type Lamp = readonly [number, number, number];
const J_LAMPS: Lamp[] = [[390, 528, 20], [718, 543, 7], [1193, 542, 9], [1289, 545, 9], [1354, 539, 12],
  [1533, 531, 21]];
const J2_LAMPS: Lamp[] = [[839, 549, 10], [1041, 587, 12], [1591, 606, 5], [1693, 584, 15], [1882, 549, 27]];
const LAMP: RGB = [1, 0.82, 0.55];

function lampHalos(F: Frame, lamps: Lamp[]): void {
  const t = F.t;
  F.screen(() => {
    const c = F.ctx;
    c.save();
    c.lineCap = 'round';
    lamps.forEach(([x, y, s], li) => {
      const R = s * 4.5;
      glow(c, x, y, R, LAMP, 0.32, 'screen', 1.8);
      // the drops passing through the light: short warm streaks, brighter near the lamp
      c.globalCompositeOperation = 'screen';
      for (let i = 0; i < 10; i++) {
        const q = li * 31 + i;
        const per = (2 * R) / (900 + 500 * rnd(q, 71));
        const u = (t / per + rnd(q, 72)) % 1;
        const dx = (rnd(q + Math.floor(t / per + rnd(q, 72)) * 7, 73) - 0.5) * 1.6 * R;
        const dy = -R + u * 2 * R;
        const d = Math.hypot(dx, dy) / R;
        if (d >= 1) continue;
        const len = Math.max(4, s * 0.9);
        c.strokeStyle = css(LAMP, 0.55 * (1 - d) * (1 - d));
        c.lineWidth = Math.max(1, s * 0.08);
        c.beginPath();
        c.moveTo(x + dx + 0.1 * dy * 0.3, y + dy);
        c.lineTo(x + dx + 0.1 * (dy - len) * 0.3, y + dy - len);
        c.stroke();
      }
      c.globalCompositeOperation = 'source-over';
    });
    c.restore();
  });
}

/** Where the rain lands on the wet path in cam_j: a ring and a few droplets, each a quarter second, at a
 *  new place each time; never on him (he stands still at the left) or on her and her reflection (she
 *  walks away down the middle). */
const J_FIGURES: ReadonlyArray<readonly [number, number, number, number]> = [[515, 470, 665, 1000],
  [905, 520, 1055, 900]];
function splashes(F: Frame, y0: number, y1: number, n: number): void {
  const col = mix(F.light.fog, [1, 1, 1], 0.45);
  F.screen(() => {
    const c = F.ctx;
    const P = new Path2D();
    const D = new Path2D();
    for (let i = 0; i < n; i++) {
      const per = 0.26 + 0.2 * rnd(i, 41);
      const cyc = Math.floor(F.t / per + rnd(i, 42));
      const u = F.t / per + rnd(i, 42) - cyc;
      const q = i * 977 + cyc;
      const y = lerp(y0, y1, Math.pow(rnd(q, 43), 0.7));
      const x = rnd(q, 44) * W;
      if (J_FIGURES.some(([l, tp, r, b]) => x > l && x < r && y > tp && y < b)) continue;
      const k = 0.35 + 0.65 * (y - y0) / (y1 - y0);
      const r = (3 + 9 * u) * k;
      if (u < 0.85) {
        P.moveTo(x + r, y);
        P.ellipse(x, y, r, r * 0.28, 0, 0, TAU);
      }
      if (u < 0.5) {
        for (let j = 0; j < 3; j++) {
          const a = -Math.PI / 2 + (j - 1) * 0.7;
          const dx = x + Math.cos(a) * u * 22 * k;
          const dy = y + Math.sin(a) * u * 30 * k + u * u * 60 * k;
          D.moveTo(dx + 1.2 * k, dy);
          D.arc(dx, dy, 1.2 * k, 0, TAU);
        }
      }
    }
    c.strokeStyle = css(col, 0.3);
    c.lineWidth = 1;
    c.stroke(P);
    c.fillStyle = css(col, 0.34);
    c.fill(D);
  });
}

export function rainBack(F: Frame): void {
  F.light = RAINY;
  world(F, {wind: 0.3, windDir: 1});
  clipShot('cam_j')(F);
  lampHalos(F, J_LAMPS);
  rain(F, {density: 0.9, alpha: 0.85});
  splashes(F, 700, 1000, 126);
}

export function rainFace(F: Frame): void {
  F.light = RAINY;
  world(F, {wind: 0.3, windDir: 1});
  clipShot('cam_j2')(F);
  lampHalos(F, J2_LAMPS);
  rain(F, {density: 1, alpha: 0.9});
}

// ---- shot K, 187.05 - 191.46: the job fair; the rejections stack up -------------------------------------
const FAIR = {...mixLight(LIGHTS.indoor, ROOM_LIGHTS.tubes, 0.6), front: 0.7};
const K_PANELS = [188.35, 189.19, 189.75, 190.58];

/** A grey screen of a rejection: a header, a round sender mark, lines of marks (in the panel's frame). */
function rejection(seed: number) {
  return (G: Frame): void => {
    const c = G.ctx;
    c.fillStyle = css(hex('#E4E4E2'));
    c.fillRect(0, 0, W, H);
    c.fillStyle = css(hex('#9A9CA0'));
    c.fillRect(0, 0, W, 190);
    c.fillStyle = css(hex('#F4F4F2'));
    c.beginPath();
    c.arc(170, 95, 56, 0, TAU);
    c.fill();
    c.fillRect(270, 70, 520 + 200 * rnd(seed, 1), 22);
    c.fillRect(270, 112, 300 + 160 * rnd(seed, 2), 16);
    c.fillStyle = css(hex('#8A8C90'));
    for (let j = 0; j < 7; j++) {
      c.fillRect(150, 300 + j * 82, (j === 6 ? 0.4 : 0.75 + 0.2 * rnd(j, seed + 3)) * 1300, 30);
    }
  };
}

const PANEL_RECTS: Array<readonly [number, number, number, number]> = [[1040, 175, 1480, 455], [1290, 300, 1730, 580],
  [1110, 450, 1550, 730], [1380, 610, 1820, 890]];
const PANEL_TILT = [-0.035, 0.03, -0.02, 0.04];
const PANEL_FROM: Panel['from'][] = ['pop', 'right', 'pop', 'pop'];

/** The red mark on each landed panel: a hand-drawn cross stamped in just after it lands. */
function redMarks(F: Frame, t: number): void {
  F.screen(() => {
    const c = F.ctx;
    K_PANELS.forEach((t0, i) => {
      const u = (t - t0 - 0.38) / 0.14;
      if (u <= 0) return;
      const [l, tp, r, b] = PANEL_RECTS[i];
      const s = lerp(1.5, 1, smooth(clamp(u)));
      const cx = (l + r) / 2;
      const cy = (tp + b) / 2;
      c.save();
      c.translate(cx, cy);
      c.rotate(PANEL_TILT[i]);
      c.translate(-cx, -cy);
      c.translate(r - 92, b - 86);
      c.scale(s, s);
      c.globalAlpha = clamp(u * 2);
      c.strokeStyle = css(hex('#D8352A'));
      c.lineCap = 'round';
      c.lineWidth = 15;
      c.beginPath();
      c.moveTo(-38, -36);
      c.quadraticCurveTo(0, -4, 40, 38);
      c.moveTo(36, -40);
      c.quadraticCurveTo(-4, 2, -40, 34);
      c.stroke();
      c.restore();
    });
  });
}

export function jobFair(F: Frame): void {
  const t = F.t;
  F.light = FAIR;
  clipShot('cam_k')(F);
  const dim = ramp(t, K_PANELS[0], K_PANELS[0] + 0.5) * 0.6;
  if (dim > 0.01) {
    F.screen(() => {
      F.ctx.fillStyle = css(F.light.shade, 0.35 * dim);
      F.ctx.fillRect(0, 0, W, H);
    });
  }
  panels(F, K_PANELS.map((t0, i): Panel => ({rect: PANEL_RECTS[i], tIn: t0, from: PANEL_FROM[i], tone: 1,
    tilt: PANEL_TILT[i], border: 5, draw: rejection(i + 1)})));
  redMarks(F, t);
}

// ---- shot L, 191.46 - 196.95: the library at night, emptying in jumps until he is alone ------------------
export const libraryNight = clipShot('cam_l1', 'cam_l2', 'cam_l3', 'cam_l4');

// ---- shot M, 196.95 - 198.64: the washroom mirror; the Boy in the reflected doorway -----------------------
export const mirror = clipShot('cam_m');
