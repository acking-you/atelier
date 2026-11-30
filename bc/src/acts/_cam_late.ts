/**
 * Part 3 helpers, the hard years (180.93 to 198.64): the parting in the rain, the job fair, the
 * library at night, the dorm mirror.
 *
 * Ground-plane shots follow world/common (a thing at depth p stands on groundY(p) and is p times its
 * size at depth 1); J_M is units per metre at depth 1. Rooms use sets/persp metres.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {H, LB_BOT, LB_TOP, RGB, TAU, W, clamp, css, hex, lerp, mix, ramp, rnd, rsym, smooth} from '../kit/core';
import type {Clock} from '../film/shots';
import {
  FACES, Face, GIRL, Pose, Spec, blendFace, commuter, gaitAt, hero, idle, over, papers, person, sitPose, student, umbrella,
} from '../kit/people';
import {streetLamp} from '../kit/sets/build';
import {teachingBlock} from '../kit/sets/campus';
import {ROOM_LIGHTS} from '../kit/sets/interiors';
import {library} from '../kit/sets/interiors_campus';
import {emit, glowAt} from '../kit/sets/paint';
import {Panel, focusLines, panels} from '../kit/fx';
import {clouds, fallen, gX, ground, groundY, mist, path, rain, sky, tree, wetGround, world} from '../kit/world';
import {atOne, lawn} from './_cam_common';

const FOCAL = 2000; // world/common: depth z = FOCAL / p, in road units
const metres = (s: Spec): number => s.h / 210;

/** The Student at twenty, his hoodie and jeans darkened by the rain. */
const WET: Spec = (() => {
  const s = hero(20);
  return {...s, outfit: {...s.outfit, topCol: hex('#5C6440'), bottomCol: hex('#7890AA')}};
})();

/** A soft disc (bokeh, a dark mass) in normal compositing. */
function soft(c: CanvasRenderingContext2D, x: number, y: number, r: number, col: RGB, a: number, sy = 1): void {
  if (a <= 0.005 || r <= 0) return;
  c.save();
  c.translate(x, y);
  c.scale(1, sy);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
  g.addColorStop(0, css(col, a));
  g.addColorStop(0.55, css(col, a * 0.6));
  g.addColorStop(1, css(col, 0));
  c.fillStyle = g;
  c.fillRect(-r, -r, 2 * r, 2 * r);
  c.restore();
}

// ---- shot J, 180.93 - 184.74: the Girl walks away under her umbrella; he stands in the rain ----------
const J_M = 110;
const RAIN: Light = {...LIGHTS.rain, night: 0.3, front: 0.5};
const J_ME = {X: 800, p: 2.35};
const J_GIRL = {X: 1012, z0: 1150, v: 1.45 * J_M};
const J_PAUSE = [182.7, 183.1, 183.95, 184.35] as const; // she slows, stands, walks on
const J_LOOK = [183.2, 183.6, 183.95, 184.3] as const; // she half turns her head, then away again
const UMBRELLA = hex('#C97E7A');
const J_ROWS = [0.16, 0.2, 0.25, 0.31, 0.39, 0.49, 0.62, 0.8, 1.05, 1.4, 1.9];

/** Her distance down the path (road units) and her gait at time t. */
function girlAt(t: number) {
  const v = J_GIRL.v;
  const g = gaitAt(t, {t0: 180.93, x0: 0, h: metres(GIRL) * J_M, heads: GIRL.heads,
    keys: [[180.93, v], [J_PAUSE[0], v], [J_PAUSE[1], 0], [J_PAUSE[2], 0], [J_PAUSE[3], v]]});
  return {z: J_GIRL.z0 + g.d, g};
}

/** A wet reflection under a figure on the path: a soft streak of its colour going down. */
function wetStreak(F: Frame, x: number, y: number, w: number, h: number, col: RGB, a: number): void {
  const c = F.ctx;
  const g = c.createLinearGradient(0, y, 0, y + h);
  g.addColorStop(0, css(col, a));
  g.addColorStop(1, css(col, 0));
  c.fillStyle = g;
  c.beginPath();
  c.ellipse(x, y + h * 0.35, w / 2, h * 0.6, 0, 0, TAU);
  c.fill();
}

export function rainBack(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = RAIN;
  world(F, {hor: 520, g: 1.3 * J_M, season: 'autumn', wind: 0.35, windDir: -1});
  F.cam = Cam.path(t, [[180.93, Cam.at(960, 540, 1.0)], [184.74, Cam.at(948, 548, 1.045)]]);
  sky(F);
  clouds(F, {p: 0.03, kind: 'stratus', n: 6, y0: 200, y1: 470, size: 1.5, dark: 0.75, seed: 61});
  F.layer(0.12, () => teachingBlock(F, gX(960, 0.12) - 19 * J_M * 0.12, groundY(F, 0.12), {m: J_M * 0.12, seed: 4, lit: 0.5}));
  mist(F, 0.13, {h: 200, alpha: 0.7, seed: 4});
  ground(F, 0.1, 1, {col: hex('#56684A')});
  lawn(F, 1, hex('#50624A'), 0.45);
  path(F, [[960, 0.1], [960, 4]], 300, {col: hex('#6E6C6A')});
  fallen(F, {p0: 0.2, p1: 2.8, x0: 640, x1: 1280, n: 420, kind: 'leaf', size: 0.09 * J_M, seed: 7});
  wetGround(F, groundY(F, 0.2) + 1, {depth: 150, alpha: 0.32, blur: 3});
  const {z, g} = girlAt(t);
  const herP = FOCAL / z;
  const draws: Array<{p: number; draw: () => void}> = [];
  J_ROWS.forEach((p, k) => draws.push({p, draw: () => F.layer(p, () => atOne(F, () => {
    for (const side of [-1, 1]) {
      const X = 960 + side * (330 + 40 * rnd(k, 3));
      tree(F, gX(X, p), groundY(F, p), {kind: 'broadleaf', h: (7.2 + 1.2 * rnd(k * 2 + side, 5)) * J_M * p,
        seed: (k * 2 + (side > 0 ? 1 : 0)) % 9, lit: 0.35});
      if (side > 0 && k % 2 === 1) {
        streetLamp(F, F.ctx, gX(X - 60, p), groundY(F, p), {m: J_M * p, h: 3.6, kind: 'post', on: 0.85});
      }
    }
  }))}));
  draws.push({p: 0.3, draw: () => mist(F, 0.3, {h: 90, alpha: 0.35, seed: 6})});
  // the Girl under her umbrella, walking away; she slows, half turns her head, and goes on
  draws.push({p: herP, draw: () => F.layer(herP, () => atOne(F, () => {
    const look = ramp(t, J_LOOK[0], J_LOOK[1]) * (1 - ramp(t, J_LOOK[2], J_LOOK[3]));
    const h = metres(GIRL) * J_M * herP;
    const x = gX(J_GIRL.X, herP);
    const y = groundY(F, herP);
    wetStreak(F, x, y, h * 0.4, h * 0.9, mix(UMBRELLA, F.light.shade, 0.5), 0.25);
    const a = person(F, GIRL, {x, y, h, yaw: Math.PI - 0.05, t, sway: 0.25,
      pose: over(g.pose, {rS: 0.95, rE: 1.25, rA: 0.15, turn: 0.75 * look, tilt: 0.08}), face: FACES.sad});
    umbrella(F, a.hands[1], a.R * 0.78, -0.14 + 0.06 * look, 1, UMBRELLA);
  }))});
  // him, from behind, in the rain without an umbrella; his head goes down as she walks on
  draws.push({p: J_ME.p, draw: () => F.layer(J_ME.p, () => atOne(F, () => {
    const h = metres(WET) * J_M * J_ME.p;
    const x = gX(J_ME.X, J_ME.p);
    const y = groundY(F, J_ME.p);
    wetStreak(F, x, y, h * 0.35, h * 0.7, F.light.shade, 0.3);
    const down = ramp(t, 184.0, 184.6);
    const lean = ramp(t, J_LOOK[0], J_LOOK[1]) * (1 - ramp(t, J_LOOK[2] + 0.2, J_PAUSE[3] + 0.3));
    person(F, WET, {x, y, h, yaw: Math.PI - 0.14, t, sway: 0.12, wind: -0.15,
      pose: over(idle(t, 3, 0.5), {tilt: 0.04 + 0.22 * down, lean: 0.04 * lean, lS: 0.04, rS: 0.06, lE: 0.2, rE: 0.25}),
      face: FACES.sad});
  }))});
  draws.sort((a, b) => a.p - b.p).forEach((d) => d.draw());
  rain(F, {density: 1.1, splash: {y0: groundY(F, 0.45) - 30, y1: 940}});
  F.post.vignette = 0.5;
  F.post.sat = 0.85;
  void s;
}

// ---- 184.74 - 187.05: close on him in the rain, her umbrella a dot going into the grey ------------------
const RAIN_LAMPS: ReadonlyArray<readonly [number, number, number]> = [[1210, 380, 70], [1560, 330, 54], [1745, 300, 40],
  [300, 360, 90], [80, 290, 60], [1880, 420, 80]];

export function rainFace(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = RAIN;
  world(F, {hor: 560, g: 300, season: 'autumn', wind: 0.35, windDir: -1});
  F.cam = Cam.path(t, [[184.74, Cam.at(960, 540, 1.0)], [187.05, Cam.at(978, 532, 1.07)]]);
  F.screen(() => {
    const c = F.ctx;
    const L = F.light;
    const g = c.createLinearGradient(0, LB_TOP, 0, LB_BOT);
    g.addColorStop(0, css(mix(L.upper, L.fog, 0.3)));
    g.addColorStop(0.5, css(L.fog));
    g.addColorStop(1, css(mix(L.shade, L.fog, 0.45)));
    c.fillStyle = g;
    c.fillRect(0, 0, W, H);
    // the avenue out of focus: dark tree masses, the path's pale band, the lamps as bokeh
    for (let i = 0; i < 9; i++) {
      const x = (i / 8) * 2100 - 90 + 60 * rsym(i, 2);
      soft(c, x, 330 + 60 * rnd(i, 3), 230 + 90 * rnd(i, 4), mix(hex('#3A4640'), L.fog, 0.35), 0.55, 0.8);
    }
    soft(c, 1350, 700, 700, mix(hex('#8A8884'), L.fog, 0.3), 0.5, 0.25);
    for (const [x, y, r] of RAIN_LAMPS) {
      soft(c, x, y, r, emit(F, hex('#FFD9A0')), 0.55);
      soft(c, x, y, r * 0.45, emit(F, hex('#FFF2D6')), 0.5);
    }
    // her umbrella far down the path, going into the grey
    const u = smooth(clamp((t - 184.74) / 1.9));
    soft(c, lerp(1480, 1420, u), lerp(560, 548, u), lerp(26, 12, u), mix(UMBRELLA, L.fog, 0.35 + 0.6 * u), 0.9 * (1 - u));
  });
  rain(F, {density: 0.7, alpha: 0.6});
  F.layer(1, () => {
    const close = ramp(t, 186.14, 186.5);
    let fc: Face = blendFace(FACES.sad, {...FACES.wistful, low: 0.3}, 0.4);
    fc = blendFace(fc, {...FACES.sad, open: 0, curve: -0.4, browTilt: 1}, close * (1 - ramp(t, 186.8, 187.0) * 0.6));
    const a = person(F, WET, {x: 700, y: 1740, h: 1443, yaw: Math.PI / 2 - 0.32, t, sway: 0.1, wind: -0.1,
      pose: over(idle(t, 3, 0.3), {tilt: 0.16 + 0.08 * close, lean: 0.02}), face: fc, look: [0.6, 0.35]});
    // drops falling from his chin and the tip of his fringe, on their own clocks
    const c = F.ctx;
    for (const [ox, oy, per, ph] of [[0.62, 0.92, 0.9, 0.1], [0.5, -0.55, 1.3, 0.6], [0.78, -0.2, 1.1, 0.35]] as const) {
      const k = (t + ph * per) / per;
      const u = k - Math.floor(k);
      const fall = Math.max(0, u - 0.55) / 0.45;
      const x = a.head[0] + ox * a.R;
      const y = a.head[1] + oy * a.R + 0.5 * 4200 * Math.pow(fall * per * 0.45, 2);
      const r = a.R * 0.045 * (0.6 + 0.4 * Math.min(1, u / 0.5));
      c.fillStyle = css(mix(F.light.key, hex('#FFFFFF'), 0.3), 0.85);
      c.beginPath();
      c.ellipse(x, y, r, r * (1.2 + 1.4 * fall), 0, 0, TAU);
      c.fill();
    }
  });
  rain(F, {density: 0.6, alpha: 0.9, speed: 1.1});
  F.post.vignette = 0.55;
  F.post.sat = 0.82;
  void s;
}

// ---- shot K, 187.05 - 191.46: the job fair; the crowd of dark suits; the rejections stack up ----------
const FAIR: Light = {...mixLight(LIGHTS.indoor, ROOM_LIGHTS.tubes, 0.6), front: 0.7};
const K_HITS = [187.52, 187.94, 188.35, 189.19, 189.75, 190.58];
const K_PANELS = [188.35, 189.19, 189.75, 190.58];
const HORIZON = 455;
const SUITS = ['#22262E', '#2A2E38', '#30343E', '#262A30', '#1E2228', '#34363C', '#2E2A2C'].map(hex);

/** A job seeker in a dark suit (commuter number i, dressed for the fair). */
function seeker(i: number): Spec {
  const s = commuter(i, 11);
  return {...s, outfit: {...s.outfit, top: 'jacket', topCol: SUITS[i % SUITS.length], sleeve: 'long', bottom: 'pants',
    bottomCol: SUITS[(i * 3 + 2) % SUITS.length], neck: null, back: null, shoes: 'shoe', shoeCol: hex('#1E1C1C')}};
}

/** The crowd's surge after each hit: a shove that settles (0 .. about 1). */
function surge(t: number, lag = 0): number {
  let s = 0;
  for (const h of K_HITS) {
    const d = t - h - lag;
    if (d > 0) s += smooth(clamp(d / 0.22)) * Math.exp(-d / 0.5);
  }
  return s;
}

const ME_FAIR: Spec = (() => {
  const s = hero(22, {costume: 'work'});
  return {...s, outfit: {...s.outfit, neck: null, back: null}};
})();

/** The hall: a high wall, the roof truss with its lamps, banners and the booths (abstract marks). */
function hall(F: Frame): void {
  F.screen(() => {
    const c = F.ctx;
    const L = F.light;
    const wall = c.createLinearGradient(0, LB_TOP, 0, HORIZON + 120);
    wall.addColorStop(0, css(F.tone(hex('#B8C0C8'), 1, 0.5)));
    wall.addColorStop(1, css(F.tone(hex('#DCDCD4'), 1, 0.8)));
    c.fillStyle = wall;
    c.fillRect(0, 0, W, HORIZON + 140);
    // the floor: pale hall tiles going grey toward the lens (no grid: a soft sheen under the lamps)
    const floor = c.createLinearGradient(0, HORIZON + 100, 0, H);
    floor.addColorStop(0, css(F.tone(hex('#C8C4BA'), 1, 0.7)));
    floor.addColorStop(1, css(F.tone(hex('#8E8C88'), 1, 0.45)));
    c.fillStyle = floor;
    c.fillRect(0, HORIZON + 100, W, H - HORIZON - 100);
    // the truss: two chords and their diagonals, lamps hung under it
    c.strokeStyle = css(F.tone(hex('#6E747C'), 1, 0.4));
    c.lineWidth = 6;
    c.beginPath();
    for (const y of [150, 196]) {
      c.moveTo(-20, y);
      c.lineTo(W + 20, y + 10);
    }
    for (let i = 0; i < 18; i++) {
      const x = i * 118 - 20;
      c.moveTo(x, 150 + i * 0.5);
      c.lineTo(x + 59, 196 + i * 0.55);
      c.lineTo(x + 118, 150 + i * 0.55);
    }
    c.stroke();
    for (let i = 0; i < 9; i++) {
      const x = 110 + i * 218 + 30 * rsym(i, 3);
      glowAt(c, x, 214, 120, emit(F, hex('#F4FAF8')), 0.35, 0.6);
      c.fillStyle = css(emit(F, hex('#FFFFFF')));
      c.fillRect(x - 34, 206, 68, 10);
    }
    // hanging banners: a colour band and a few bars of marks each
    const cols = ['#2F6AAE', '#C8352B', '#2E8A5C', '#E7B43A', '#5A4A8E', '#2F6AAE'];
    for (let i = 0; i < 6; i++) {
      const x = 90 + i * 320 + 40 * rsym(i, 5);
      const w = 210 + 30 * rnd(i, 6);
      const y = 236 + 20 * rnd(i, 7);
      c.fillStyle = css(F.tone(hex('#F4F2EC'), 1, 0.85));
      c.fillRect(x, y, w, 120);
      c.fillStyle = css(F.tone(hex(cols[i]), 1, 0.85));
      c.fillRect(x, y, w, 40);
      c.fillStyle = css(F.tone(hex('#8A8C94'), 1, 0.7));
      for (let j = 0; j < 3; j++) c.fillRect(x + 18, y + 58 + j * 20, w * (0.35 + 0.4 * rnd(i * 5 + j, 8)), 8);
    }
    // the booths: counters along the back with roll-up stands
    c.fillStyle = css(F.tone(hex('#E8E4DA'), 1, 0.75));
    c.fillRect(0, HORIZON + 40, W, 70);
    for (let i = 0; i < 8; i++) {
      const x = 40 + i * 250 + 30 * rsym(i, 9);
      c.fillStyle = css(F.tone(hex('#F4F2EC'), 1, 0.85));
      c.fillRect(x, HORIZON - 120, 70, 160);
      c.fillStyle = css(F.tone(hex(cols[i % cols.length]), 1, 0.8));
      c.fillRect(x, HORIZON - 120, 70, 34);
    }
    void L;
  });
}

interface Member {x: number; y: number; s: number; i: number; raise: boolean; row: number}

/** The crowd: rows from the booths to the lens, every member facing the booths (from behind). */
function members(): Member[] {
  const out: Member[] = [];
  const rows: Array<[number, number]> = [[70, 16], [100, 13], [140, 10], [200, 8], [290, 5], [430, 3]];
  let i = 0;
  rows.forEach(([s, n], row) => {
    for (let k = 0; k < n; k++) {
      const x = ((k + 0.5) / n) * 2100 - 90 + rsym(i, 31) * (900 / n);
      out.push({x, y: HORIZON + 1.6 * s, s, i, raise: rnd(i, 32) < 0.55, row});
      i++;
    }
  });
  return out;
}
const MEMBERS = members();
const ME_ROW = {x: 760, s: 245};

function crowdAt(F: Frame, t: number, dim = 0): void {
  const L = F.light;
  F.light = {...L, key: mix(L.key, L.shade, dim * 0.5)};
  const drawMe = () => {
    const sh = surge(t, 0.05);
    const x = ME_ROW.x + 70 * sh;
    const y = HORIZON + 1.6 * ME_ROW.s;
    const shove = clamp(sh);
    let fc: Face = blendFace(FACES.tired, {...FACES.surprised, mouth: 0.25}, shove * 0.7);
    fc = blendFace(fc, FACES.determined, ramp(t, 190.2, 190.7) * 0.5);
    const a = person(F, ME_FAIR, {x, y, h: metres(ME_FAIR) * ME_ROW.s, yaw: Math.PI / 2 + 0.55, t,
      pose: over(idle(t, 5, 0.4), {lS: 1.05, lE: 1.9, lA: 0.2, rS: 1.0, rE: 1.95, rA: 0.2, roll: 0.12 * shove,
        lean: 0.05 + 0.08 * shove, turn: -0.35 * shove}),
      face: fc, look: [0.4, -0.1]});
    papers(F, [(a.hands[0][0] + a.hands[1][0]) / 2, (a.hands[0][1] + a.hands[1][1]) / 2 - a.R * 0.4], a.R * 0.9, 0.1, 2);
  };
  let meDone = false;
  for (const m of MEMBERS) {
    if (!meDone && m.s > ME_ROW.s) {
      drawMe();
      meDone = true;
    }
    const spec = seeker(m.i);
    const sh = surge(t, 0.04 * m.row + 0.02 * rnd(m.i, 33));
    const x = m.x + 22 * Math.pow(m.s / 140, 0.6) * sh * (0.8 + 0.4 * rnd(m.i, 34));
    const reach = m.raise ? 0.75 + 0.25 * sh : 0;
    const P: Pose = over(idle(t, m.i, 0.6), m.raise ? {rS: 2.4 + 0.3 * reach, rE: 0.35, rA: 0.2, tilt: -0.12} : {}, 1);
    const a = person(F, spec, {x, y: m.y, h: metres(spec) * m.s, yaw: Math.PI + rsym(m.i, 35) * 0.25, t, pose: P,
      face: FACES.tired});
    if (m.raise) papers(F, [a.hands[1][0], a.hands[1][1] - a.R * 0.6], a.R * 0.85, rsym(m.i, 36) * 0.2, 1);
  }
  if (!meDone) drawMe();
  F.light = L;
}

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
      const mx = r - 92;
      const my = b - 86;
      c.translate(mx, my);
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

export function jobFair(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = FAIR;
  F.cam = Cam.path(t, [[187.05, Cam.at(960, 540, 1.0)], [191.46, Cam.at(930, 548, 1.06)]]).shake(t, 1.2 * surge(t), 5, 0.6);
  hall(F);
  const dim = ramp(t, K_PANELS[0], K_PANELS[0] + 0.5) * 0.6;
  crowdAt(F, t, dim);
  if (dim > 0.01) {
    F.screen(() => {
      F.ctx.fillStyle = css(F.light.shade, 0.35 * dim);
      F.ctx.fillRect(0, 0, W, H);
    });
  }
  panels(F, K_PANELS.map((t0, i): Panel => ({rect: PANEL_RECTS[i], tIn: t0, from: PANEL_FROM[i], tone: 1,
    tilt: PANEL_TILT[i], border: 5, draw: rejection(i + 1)})));
  redMarks(F, t);
  F.post.vignette = 0.45;
  F.post.sat = 0.9;
  void s;
}

// ---- shot L, 191.46 - 196.95: the library at night, emptying in jumps until he is alone ------------------
/** The time-lapse stages: start time, the clock (seconds of the day), who is still there. */
export const L_STAGES: ReadonlyArray<readonly [number, number, readonly number[]]> = [
  [191.46, 21 * 3600 + 40 * 60, [0, 3, 9, 12, 18, 22, 27, 30, 15]],
  [192.8, 22 * 3600 + 35 * 60, [3, 12, 18, 27, 30]],
  [193.63, 23 * 3600 + 15 * 60, [18, 30]],
  [195.02, 23 * 3600 + 57 * 60, []],
];
const L_ME = 5; // his seat: the left table, second row, facing left across it

function undergrad(i: number): Spec {
  const s = student(i + 30, 9);
  const tops = ['#E8E2D2', '#8EB4D8', '#D8826A', '#7E9E7A', '#C8B8E0', '#5A6E8E', '#B8A886'].map(hex);
  return {...s, h: s.h * 1.04, heads: 4.8, outfit: {...s.outfit, top: rnd(i, 72) < 0.5 ? 'sweater' : 'hoodie',
    topCol: tops[Math.floor(rnd(i, 73) * tops.length)], sleeve: 'long', bottom: 'pants', bottomCol: hex('#3E4A63'),
    top2: undefined, bottom2: undefined, back: null}};
}

/** Bent over the table, writing; the hand moves along a line. */
const writing = (t: number, seed: number): Pose => over(sitPose(t, seed), {lean: 0.32, tilt: 0.38,
  rS: 0.95 + 0.05 * Math.sin(t * 3 + seed), rE: 1.25, rA: 0.15, lS: 0.8, lE: 1.5, lA: 0.2});

export function libraryNight(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = ROOM_LIGHTS.lamp;
  let k = 0;
  for (let i = 0; i < L_STAGES.length; i++) if (t >= L_STAGES[i][0]) k = i;
  const [t0, clock, who] = L_STAGES[k];
  const u = smooth(clamp((t - 191.46) / 5.49));
  const cam = {x: 960, y: 560, f: lerp(760, 940, u), eye: [lerp(4.6, 4.15, u), lerp(1.6, 1.42, u), lerp(0.3, 2.3, u)] as const,
    yaw: lerp(0, -0.12, u), pitch: lerp(-0.08, -0.05, u)};
  const lit = new Set<number>([...who.map((i) => Math.floor(i / 2)), Math.floor(L_ME / 2)]);
  library(F, {cam, out: 'city', light: 0, pool: 1.6, clock: clock + (t - t0) * 2, lamps: (i) => (lit.has(i) ? 1 : 0),
    who: (seat, i) => {
    const facing = i % 2 === 0 ? Math.PI / 2 - 0.3 : -Math.PI / 2 + 0.3;
    if (i === L_ME) {
      // writing; then his chin on his hand; alone at the end he sits back and looks up at the window
      let P = writing(t, 1);
      let fc: Face = FACES.tired;
      if (k === 2) {
        P = over(sitPose(t, 1), {lean: 0.22, tilt: 0.1, lS: 1.25, lE: 2.35, lA: 0.15, rS: 0.7, rE: 1.2, roll: 0.08});
        fc = blendFace(FACES.tired, FACES.wistful, 0.4);
      }
      if (k === 3) {
        const up = ramp(t, 195.3, 195.85);
        P = over(over(sitPose(t, 1), {lean: 0.05, lS: 0.6, lE: 1.3, rS: 0.65, rE: 1.25}), {tilt: -0.3, turn: -0.5, lean: -0.05}, up);
        fc = blendFace(FACES.tired, {...FACES.wistful, open: 0.8}, up);
      }
      person(F, hero(21), {x: seat.at[0], y: seat.at[1], h: 1.76 * seat.s, yaw: facing, pose: P, face: fc, t});
      return;
    }
    if (!who.includes(i)) return;
    const spec = undergrad(i);
    person(F, spec, {x: seat.at[0], y: seat.at[1], h: metres(spec) * seat.s, yaw: facing, pose: writing(t + i, i),
      face: FACES.tired, t});
  }});
  F.post.vignette = 0.55 + 0.1 * u;
  F.post.bright = 1.05;
}

// ---- shot M, 196.95 - 198.64: the dorm mirror, his tired face, focus lines ------------------------------
const MIRROR = [520, 170, 1400, 940] as const;
const MIRROR_LIGHT: Light = {...mixLight(ROOM_LIGHTS.tubes, ROOM_LIGHTS.lamp, 0.35), front: 0.7};

export function mirror(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = MIRROR_LIGHT;
  F.cam = Cam.path(t, [[196.95, Cam.at(960, 540, 1.0)], [198.64, Cam.at(930, 470, 1.12)]]);
  const [l, tp, r, b] = MIRROR;
  F.layer(1, () => {
    const c = F.ctx;
    // the wall round the mirror and the shelf under it
    const wall = c.createLinearGradient(0, 0, 0, 1080);
    wall.addColorStop(0, css(F.tone(hex('#D8DCD6'), 1, 0.55)));
    wall.addColorStop(1, css(F.tone(hex('#C4C8C2'), 1, 0.4)));
    c.fillStyle = wall;
    c.fillRect(-200, -200, 2320, 1480);
    c.fillStyle = css(F.tone(hex('#E8E6E0'), 1, 0.8));
    c.fillRect(l - 90, b + 18, r - l + 180, 34);
    c.fillStyle = css(F.tone(hex('#9AA0A6'), 1, 0.4));
    c.fillRect(l - 90, b + 52, r - l + 180, 10);
    // the cup with a toothbrush on the shelf
    c.fillStyle = css(F.tone(hex('#7EA8C8'), 1, 0.75));
    c.fillRect(r + 10, b - 70, 70, 88);
    c.strokeStyle = css(F.tone(hex('#E8E4DA'), 1, 0.8));
    c.lineWidth = 12;
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(r + 40, b - 60);
    c.lineTo(r + 62, b - 190);
    c.stroke();
    // the mirror's frame
    c.fillStyle = css(F.tone(hex('#B8BCC0'), 1, 0.6));
    c.fillRect(l - 16, tp - 16, r - l + 32, b - tp + 32);
  });
  // the reflection: the dark room behind him, his lamp far off, him looking at himself
  F.layer(1, () => {
    const c = F.ctx;
    c.save();
    c.beginPath();
    c.rect(l, tp, r - l, b - tp);
    c.clip();
    const room = c.createLinearGradient(0, tp, 0, b);
    room.addColorStop(0, css(mix(F.light.shade, hex('#1A1C28'), 0.5)));
    room.addColorStop(1, css(mix(F.light.shade, hex('#2A2830'), 0.3)));
    c.fillStyle = room;
    c.fillRect(l, tp, r - l, b - tp);
    c.fillStyle = css(mix(F.light.shade, hex('#101018'), 0.55));
    c.fillRect(l, tp + 60, 240, 260);
    c.fillRect(r - 300, tp + 40, 300, 200);
    glowAt(c, r - 170, tp + 330, 160, emit(F, hex('#FFD9A0')), 0.4, 0.6);
    const blink = ramp(t, 198.08, 198.16) * (1 - ramp(t, 198.2, 198.32));
    const fc: Face = blendFace({...FACES.tired, lid: 0.8, open: 0.55}, {...FACES.tired, open: 0}, blink);
    person(F, ME_FAIR, {x: 905, y: 1620, h: 1300, yaw: 0.05, t, pose: over(idle(t, 4, 0.25), {tilt: 0.06, lS: 0.1, rS: 0.1}),
      face: fc, look: [0.05, 0.05]});
    // the glass: a faint cool sheen across it
    const sheen = c.createLinearGradient(l, tp, r, b);
    sheen.addColorStop(0, css(hex('#FFFFFF'), 0.1));
    sheen.addColorStop(0.35, css(hex('#FFFFFF'), 0));
    sheen.addColorStop(0.7, css(hex('#FFFFFF'), 0.05));
    sheen.addColorStop(1, css(hex('#FFFFFF'), 0));
    c.fillStyle = sheen;
    c.fillRect(l, tp, r - l, b - tp);
    c.restore();
  });
  const amt = 0.35 + 0.25 * ramp(t, 197.52, 197.7) + 0.3 * ramp(t, 198.08, 198.3);
  focusLines(F, amt, 905, 470, 300);
  F.post.vignette = 0.55;
  void s;
}
