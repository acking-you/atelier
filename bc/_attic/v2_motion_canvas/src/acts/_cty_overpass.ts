/**
 * The overpass after rain (259.05 to 278.083), the soft chorus: helpers of a4_city, and the world the
 * run back (a5_run) starts from.
 *
 * One staging on one clock: the deck spans the frame side on, 6 m above a wet road that runs away
 * under it (the river of car lights, white coming on the left, red going on the right); the towers
 * behind. The Boy waits at the left end in his own warm light; the Man comes up the right stairs. Every
 * shot is a camera on this world (the wide is taken from off the bridge, so only it shows the near
 * parapet; the others stand on the deck).
 *
 *   arrive   259.05  the top of the right stairs: the band has stopped; he runs up into the picture,
 *                    stops, bent over, breathing hard; looks up on LRC 55 (261.63), at something left
 *   overpass 262.40  wide: the whole bridge over the river of lights; the Boy waits at the far end in
 *                    his own light; the Man straightens and starts to walk to him (262.76)
 *   smile    265.31  the Boy, close: his eyes on the Man coming, he smiles
 *   walk     267.53  the two of them: the Man walks the last steps slowly and kneels, face to face
 *   hat      270.56  LRC 56: the Boy takes off his straw hat and holds it out in both hands
 *   hands    271.97  close on the hat between their hands: the Man takes it, the small hands let go
 *   wind     274.19  the Boy steps back two paces, smiling; the Man rises with the hat at his chest;
 *                    the wind rises toward the left, hair and shirts, the lights blooming, to the hit
 */
import {Cam, Frame} from '../kit/frame';
import {CX, Pt, clamp, css, hex, lerp, mix, rnd, shade, smooth, smoother} from '../kit/core';
import {FACES, Face, Pose, blendFace, gaitAt, idle, kneel, legIK, lookUp, over, person, take} from '../kit/people';
import {bodyOf} from '../kit/people';
import {WARM, emit, glowAt} from '../kit/sets/paint';
import {lightRiver, overpass, skyline} from '../kit/sets/city';
import {sky, world} from '../kit/world';
import {speedLines} from '../kit/fx';
import type {Clock} from '../film/shots';
import {BOY_BARE, BOY_HAT, BOY_M, MAN_DESK, MAN_M, WET_NIGHT, hatAt, win} from './_cty_common';

/** He ran out of the office without his bag. */
const MAN = MAN_DESK;

const M = 100;
export const DECK_Y = 700;
export const OP_X0 = -700;
export const OP_X1 = 700;
const ROAD_Y = DECK_Y + 620;
export const BOY_X = -560;
const KNEEL_X = BOY_X + 74;

// ---- the Man's clock --------------------------------------------------------------------------------
const T_RUN = 259.05;
const T_STOP = 261.2;
const T_LOOK = 261.63; // LRC 55
const T_WALK = 262.76;
const T_KNEEL0 = 269.55;
const T_KNEEL1 = 270.3;
export const T_TAKE: [number, number] = [271.97, 273.6];
const T_RISE: [number, number] = [274.75, 275.9];
const STAIR_X = 1250; // where he is on the right stairs when the shot opens

const runOpts = {t0: T_RUN, x0: STAIR_X, h: MAN_M * M, heads: MAN.heads, dir: -1, onBeat: true,
  keys: [[T_RUN, 330], [260.45, 330], [T_STOP, 0]] as Array<[number, number]>};
const RUN_END = gaitAt(T_STOP, runOpts).x;
const WALK_KEYS: Array<[number, number]> = [[T_WALK, 0], [263.4, 150], [266.4, 215], [268.2, 140], [269.15, 60], [T_KNEEL0, 0]];
const WALK_K = (RUN_END - KNEEL_X) / gaitAt(T_KNEEL0, {t0: T_WALK, x0: 0, h: MAN_M * M, heads: MAN.heads, dir: -1, onBeat: true, keys: WALK_KEYS}).d;
const walkOpts = {t0: T_WALK, x0: RUN_END, h: MAN_M * M, heads: MAN.heads, dir: -1, onBeat: true,
  keys: WALK_KEYS.map(([t, v]) => [t, v * WALK_K] as [number, number])};

/** The deck's walking line at x (the right stairs climb from the street). */
const groundAt = (x: number): number => (x <= OP_X1 ? DECK_Y : DECK_Y + Math.min(6 * M, ((x - OP_X1) / (9 * M)) * 6 * M));

export interface ManNow {x: number; y: number; yaw: number; pose: Pose; face: Face; sway: number; hat: number; warm: number}

/** Where the Man is and what he does at t (hat: 0 none, 1 held out to him / in his hands). */
export function manAt(t: number): ManNow {
  const toward = -Math.PI / 2 + 0.42; // facing the Boy, cheated toward the camera
  if (t < T_STOP) {
    const g = gaitAt(t, runOpts);
    return {x: g.x, y: groundAt(g.x), yaw: toward, pose: over(g.pose, {lean: g.pose.lean + 0.08}, 1), face: {...FACES.determined, mouth: 0.4},
      sway: g.sway, hat: 0, warm: 0};
  }
  if (t < T_WALK) {
    // bent over, hands on his knees, heaving; the head comes up on the line, he straightens
    const up = win(t, 262.15, T_WALK);
    const look = win(t, T_LOOK - 0.1, T_LOOK + 0.35);
    const settle = win(t, T_STOP, T_STOP + 0.35);
    const heave = Math.sin((t - T_STOP) * 8.5) * (1 - 0.6 * up);
    const bent: Partial<Pose> = {lean: 0.62 + 0.04 * heave, tilt: -0.15 - 0.45 * look, lS: 0.62, rS: 0.58, lE: 0.12, rE: 0.15, lA: 0.12, rA: 0.12,
      lH: 0.32, lK: 0.4, rH: 0.26, rK: 0.36, breath: heave};
    const stand = idle(t, 3, 1);
    const p = over(over(stand, bent, settle), {breath: heave}, 1 - up);
    const pose = up > 0 ? over(p, {lean: lerp(p.lean, 0.02, up), tilt: lerp(p.tilt, -0.05, up)}, up) : p;
    return {x: RUN_END, y: DECK_Y, yaw: toward, pose, face: blendFace({...FACES.tired, mouth: 0.45, open: 0.8}, {...FACES.wistful, open: 1.05}, look),
      sway: 0, hat: 0, warm: 0};
  }
  if (t < T_KNEEL0) {
    const g = gaitAt(t, walkOpts);
    const f = blendFace({...FACES.wistful, open: 1.05}, {...FACES.wistful, smile: 0.4, low: 0.3, tears: 0.25}, win(t, 267.5, 269));
    // the nearer he comes, the more of the Boy's warm light is on him
    return {x: g.x, y: DECK_Y, yaw: toward, pose: over(g.pose, {tilt: g.pose.tilt + 0.05}, 1), face: f, sway: g.sway, hat: 0,
      warm: 0.3 * clamp(1 - (g.x - KNEEL_X) / 500)};
  }
  // kneeling face to face; taking the hat; rising with it at his chest
  const k = win(t, T_KNEEL0, T_KNEEL1) * (1 - win(t, T_RISE[0], T_RISE[1]));
  let pose = over(idle(t, 3, 0.5), kneel(k), 1);
  const tk = clamp((t - T_TAKE[0]) / (T_TAKE[1] - T_TAKE[0]));
  if (t >= T_TAKE[0]) pose = over(pose, take(Math.min(tk, 0.62)), 1);
  const chest = win(t, T_TAKE[1] - 0.4, T_RISE[0] + 0.2);
  if (chest > 0) pose = over(pose, {rS: 0.75, rE: 1.95, rA: 0.12, rF: -0.6, lS: 0.6, lE: 1.9, lA: 0.15}, chest);
  const face = blendFace({...FACES.wistful, smile: 0.4, low: 0.3, tears: 0.25}, {...FACES.smile, tears: 0.35, low: 0.4}, win(t, 272.6, 273.6));
  return {x: KNEEL_X, y: DECK_Y, yaw: toward, pose, face, sway: 0, hat: t >= T_TAKE[0] + 0.5 ? 1 : 0, warm: 0.3 + 0.25 * win(t, T_TAKE[0], T_TAKE[1])};
}

// ---- the Boy's clock --------------------------------------------------------------------------------
export const T_SMILE: [number, number] = [265.6, 266.3];
const T_HAT_UP: [number, number] = [270.56, 271.0];
const T_HAT_OFF = 271.0;
const T_HOLD: [number, number] = [271.0, 271.75];
const T_LET_GO = 273.05;
const T_BACK: [number, number] = [274.19, 275.31]; // two steps back, on the beats

export interface BoyNow {x: number; y: number; yaw: number; pose: Pose; face: Face; hatOn: boolean; hands: number; sway: number}

/** The Boy at t: hands 0..1 how far the hat is held out in both hands. */
export function boyAt(t: number): BoyNow {
  const yaw = Math.PI / 2 - 0.5;
  const smile = win(t, T_SMILE[0], T_SMILE[1]);
  let face = blendFace({...FACES.wistful, open: 1.05}, {...FACES.smile, smile: 0.95}, smile);
  let pose = idle(t, 8, 0.7);
  // the right hand up to the brim, the hat lifted off and brought down in front, held out in both hands
  const up = win(t, T_HAT_UP[0], T_HAT_UP[1]);
  const hold = win(t, T_HOLD[0], T_HOLD[1]);
  const release = win(t, T_LET_GO, T_LET_GO + 0.4);
  if (t >= T_HAT_UP[0]) {
    pose = over(pose, {rS: 2.5, rA: 0.45, rE: 1.6, rF: 0.3}, up * (1 - hold));
    pose = over(pose, {lS: 1.05, rS: 1.1, lE: 0.55, rE: 0.5, lA: 0.08, rA: 0.08, lF: -0.3, rF: -0.3, lean: 0.06, tilt: -0.08}, hold * (1 - release));
    face = blendFace(face, {...FACES.smile, smile: 1, low: 0.4, browUp: 0.3}, hold);
  }
  // two steps back on the beats, then the wind
  let x = BOY_X;
  const L = bodyOf(BOY_HAT.heads, BOY_M * M, BOY_HAT.build ?? 1).L;
  if (t >= T_BACK[0]) {
    const s = stepsBack(t, L);
    x = BOY_X - s.dx;
    pose = over(pose, s.legs, 1);
  }
  const wind = win(t, 274.6, 278.08);
  if (wind > 0) face = blendFace(face, {...FACES.laugh, mouth: 0.4}, 0.45 * wind);
  return {x, y: DECK_Y, yaw, pose, face, hatOn: t < T_HAT_OFF, hands: hold * (1 - release), sway: 0.25 * wind};
}

/** Two steps backward (the far foot, then the near one), each 0.42 m, the feet planted, the hip
 *  following: legs by IK in the figure's own forward frame (he faces right, moves left). Each foot
 *  lands on its beat; the hip moves on one ease through both steps, so the body does not stop dead
 *  between them (the feet's own eases both rest at the middle beat). */
function stepsBack(t: number, L: number): {dx: number; legs: Partial<Pose>} {
  const step = 0.42 * M;
  const dur = (T_BACK[1] - T_BACK[0]) / 2;
  const u1 = smoother(clamp((t - T_BACK[0]) / dur));
  const u2 = smoother(clamp((t - T_BACK[0] - dur) / dur));
  // feet in world x (relative to the start): left (far) steps first
  const lf = -step * u1 * 2 + 0.06 * M;
  const rf = -step * u2 * 2 - 0.04 * M;
  // the feet's middle at the start, the middle beat and the end, through one smooth ease
  const hip = -2 * step * smooth(clamp((t - T_BACK[0]) / (2 * dur))) + 0.02 * M;
  const lift = (u: number) => 0.12 * L * Math.sin(Math.PI * u);
  const hh = 0.97 - 0.03 * (Math.sin(Math.PI * u1) + Math.sin(Math.PI * u2));
  const [lH, lK] = legIK((lf - hip) / L, hh - lift(u1) / L);
  const [rH, rK] = legIK((rf - hip) / L, hh - lift(u2) / L);
  return {dx: -hip, legs: {lH, lK, rH, rK, hipH: hh}};
}

// ---- the world ----------------------------------------------------------------------------------------
/** The bridge lamps: cool, unevenly spaced, none near the Boy (his is the only warm light). */
const LAMPS = [-330, 140, 590];
const LAMP_COOL = hex('#CFE0FF');
const BOY_WARM = hex('#FFD9A0');

export interface OverpassView {
  near: boolean; bokeh: number; wind: number; glow: number;
  /** the deck's wet walking surface seen from a little above (the shots on the deck) */
  deck?: boolean;
  /** the city's glow behind the Man (his silhouette at the top of the stairs) */
  halo?: number;
}

/** The whole picture for the current F.cam (set by the caller). */
export function overpassWorld(F: Frame, t: number, v: OverpassView, cast = true): void {
  const c = F.ctx;
  F.light = WET_NIGHT;
  world(F, {hor: DECK_Y, wind: 0.2 + 0.8 * v.wind, windDir: -1});
  sky(F, {stars: 0.05});
  if (v.bokeh < 1) {
    // the towers far behind, in focus (the wide)
    F.layer(0.1, () => skyline(F, -9000, 9000, DECK_Y + 30, {m: 4.5, seed: 71, floors: 38, lit: 0.22, kind: 'glass', warm: 0.25, gap: 4, fig: 0, dim: 0.6}));
    F.layer(0.25, () => skyline(F, -6000, 6000, DECK_Y + 60, {m: 8, seed: 72, floors: 28, lit: 0.2, kind: 'grid', warm: 0.3, gap: 6, fig: 0, dim: 0.6}));
    F.layer(0.45, () => skyline(F, -4000, 4000, DECK_Y + 110, {m: 14, seed: 73, floors: 14, lit: 0.18, kind: 'band', warm: 0.35, gap: 12, fig: 0, dim: 0.6}));
  }
  if (v.bokeh > 0) {
    softCity(F, t, v.bokeh, v.glow, v.wind);
    farTraffic(F, t, v.bokeh, v.wind);
  }
  if (v.halo && cast) {
    const m = manAt(t);
    const [sx, sy] = F.cam.toScreen(m.x - 0.2 * M, m.y - 0.9 * M);
    F.screen(() => glowAt(c, sx, sy, 520, mix(WET_NIGHT.horizon, hex('#B8C8F0'), 0.5), 0.35 * (v.halo ?? 0), 0.8, 'screen'));
  }
  F.layer(1, () => {
    // the road under the bridge, running away to the horizon (behind the deck)
    lightRiver(F, {vx: 90, vy: DECK_Y - 20, yNear: ROAD_Y + 900, xl: 90 - 2600, xr: 90 + 2600, yTop: DECK_Y + 40, t, seed: 3, density: 0.8});
    c.save();
    c.beginPath();
    c.rect(-1e5, -1e5, 2e5, 1e5 + ROAD_Y);
    c.clip();
    overpass(F, OP_X0, OP_X1, DECK_Y, {m: M, wet: 0.8, part: 'back', glow: v.glow, lamps: LAMPS, lampCol: LAMP_COOL});
    c.restore();
    // a breath of mist in the lamps' light
    for (const x of LAMPS) glowAt(c, x, DECK_Y - 3.2 * M, 2.6 * M * v.glow, emit(F, LAMP_COOL), 0.07 + 0.05 * v.wind);
    if (v.deck) wetDeck(F, t, cast);
  });
  if (cast) F.layer(1, () => drawCast(F, t, v.wind));
  if (v.near) F.layer(1, () => overpass(F, OP_X0, OP_X1, DECK_Y, {m: M, wet: 0.8, part: 'front', lamps: LAMPS, lampCol: LAMP_COOL}));
  if (v.wind > 0.02) speedLines(F, 0.22 * v.wind, -1, 11, mix(WET_NIGHT.key, [1, 1, 1], 0.5));
}

/** A soft light stretched along x by s (out-of-focus lights streaming in the wind). */
function streak(c: CanvasRenderingContext2D, x: number, y: number, r: number, col: ReturnType<typeof hex>, a: number, s: number): void {
  if (s < 1.02) {
    glowAt(c, x, y, r, col, a);
    return;
  }
  c.save();
  c.translate(x, y);
  c.scale(s, 1);
  glowAt(c, 0, 0, r, col, a / Math.sqrt(s));
  c.restore();
}

/** The towers behind, out of focus (the shots on the deck): soft dark masses against the glowing
 *  haze, their lit windows soft discs, warm and cool, in loose grids; the wind streams them. */
function softCity(F: Frame, t: number, a: number, glow: number, wind: number): void {
  F.layer(0.3, () => {
    const c = F.ctx;
    const L = F.light;
    const [l, tp, r, b] = F.view(0.3, 200);
    c.fillStyle = css(L.fog, 0.3 * a);
    c.fillRect(l, tp, r - l, b - tp);
    // the glow of the city low over the rooftops
    const hz = c.createLinearGradient(0, DECK_Y - 700, 0, DECK_Y);
    hz.addColorStop(0, css(L.horizon, 0));
    hz.addColorStop(1, css(mix(L.horizon, hex('#8C98C8'), 0.35), 0.55 * a));
    c.fillStyle = hz;
    c.fillRect(l, DECK_Y - 700, r - l, 700 + 200);
    const s = 1 + 3.2 * wind * wind;
    const drift = -40 * wind * (t - 274.2);
    const warm = emit(F, WARM);
    const cool = emit(F, hex('#BFD8F0'));
    const pale = emit(F, hex('#E8F0FF'));
    const body = mix(L.shade, L.horizon, 0.45);
    for (let i = 0; i < 30; i++) {
      const w = 80 + 170 * rnd(i, 101);
      const x = -2800 + 5600 * rnd(i, 102);
      const top = DECK_Y - 240 - 560 * Math.pow(rnd(i, 103), 0.8);
      if (x + w < l - 100 || x > r + 100) continue;
      const g = c.createLinearGradient(x, 0, x + w, 0);
      const ba = (0.45 + 0.3 * rnd(i, 104)) * a;
      g.addColorStop(0, css(body, 0));
      g.addColorStop(0.12, css(body, ba));
      g.addColorStop(0.88, css(body, ba));
      g.addColorStop(1, css(body, 0));
      c.fillStyle = g;
      c.fillRect(x, top, w, DECK_Y + 200 - top);
      const cols = Math.max(2, Math.round(w / (30 + 14 * rnd(i, 106))));
      const rowH = 26 + 10 * rnd(i, 107);
      const rows = Math.floor((DECK_Y + 60 - top) / rowH);
      const share = 0.16 + 0.22 * rnd(i, 108);
      const warmShare = 0.2 + 0.5 * rnd(i, 109);
      for (let j = 0; j < rows; j++) {
        for (let k = 0; k < cols; k++) {
          const q = i * 997 + j * 31 + k;
          if (rnd(q, 105) > share) continue;
          const wx = x + ((k + 0.5) * w) / cols + 4 * (rnd(q, 110) - 0.5) + drift * (0.6 + 0.4 * rnd(i, 111));
          const wy = top + 16 + j * rowH;
          const col = rnd(q, 112) < warmShare ? warm : rnd(q, 113) < 0.7 ? cool : pale;
          const rad = (8 + 8 * rnd(q, 114)) * (1 + 0.5 * (glow - 1));
          streak(c, wx, wy, rad, col, (0.28 + 0.32 * rnd(q, 115)) * a, s);
        }
      }
    }
    // a few big lights nearer (street lamps down on the road, signs)
    for (let i = 0; i < 26; i++) {
      const x = -3000 + 6000 * rnd(i, 81) + drift * 1.5;
      const y = DECK_Y - 300 + 360 * rnd(i, 82);
      const col = rnd(i, 83) < 0.4 ? warm : rnd(i, 84) < 0.6 ? cool : emit(F, hex('#FF8A6A'));
      streak(c, x, y, (26 + 30 * rnd(i, 85)) * (1 + 0.7 * (glow - 1)), col, (0.18 + 0.22 * rnd(i, 86)) * a, s);
    }
  });
}

/** Cars on a far avenue, out of focus, seen through the glass of the parapet: white coming, red going. */
function farTraffic(F: Frame, t: number, a: number, wind: number): void {
  F.layer(0.55, () => {
    const c = F.ctx;
    const deckS = F.cam.toScreen(0, DECK_Y)[1];
    const railS = F.cam.toScreen(0, DECK_Y - 1.2 * M)[1];
    const Lc = F.lcam(0.55);
    const y0 = Lc.toWorld(CX, lerp(railS, deckS, 0.55))[1];
    const dy = (deckS - railS) * 0.16 / Lc.zoom;
    const [l, , r] = F.view(0.55, 200);
    const span = 4200;
    const white = emit(F, hex('#FFF1DC'));
    const red = emit(F, hex('#FF5A44'));
    const s = 4 + 3 * wind;
    for (let i = 0; i < 46; i++) {
      const lane = i % 3;
      const toward = lane !== 1;
      const v = 160 + 90 * rnd(i, 121);
      const x0 = -span / 2 + span * (((rnd(i, 122) + (toward ? -1 : 1) * (v * t) / span) % 1 + 1) % 1);
      if (x0 < l - 200 || x0 > r + 200) continue;
      const y = y0 + (lane - 1) * dy;
      streak(c, x0, y, 9 + 6 * rnd(i, 123), toward ? white : red, (0.35 + 0.3 * rnd(i, 124)) * a, s);
    }
  });
}

/** The deck's walking surface, wet, seen from a little above: it holds the sky, the cool lamps as
 *  long streaks, and the Boy's warm pool and its reflection reaching toward the Man. */
function wetDeck(F: Frame, t: number, cast: boolean): void {
  const c = F.ctx;
  const L = F.light;
  const y0 = DECK_Y - 0.07 * M;
  const y1 = DECK_Y + 0.34 * M;
  const conc = F.tone(hex('#3C4458'), 1, 0.3);
  const g = c.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, css(mix(conc, L.horizon, 0.55)));
  g.addColorStop(0.5, css(mix(conc, L.upper, 0.3)));
  g.addColorStop(1, css(shade(conc, -0.25)));
  c.fillStyle = g;
  c.fillRect(OP_X0, y0, OP_X1 - OP_X0, y1 - y0);
  // the near edge catching a little light
  c.fillStyle = css(mix(conc, LAMP_COOL, 0.35), 0.7);
  c.fillRect(OP_X0, y1 - 0.015 * M, OP_X1 - OP_X0, 0.02 * M);
  c.save();
  c.beginPath();
  c.rect(OP_X0, y0, OP_X1 - OP_X0, y1 - y0);
  c.clip();
  // the city's lights as faint smears in the wet
  for (let i = 0; i < 24; i++) {
    const x = OP_X0 + (OP_X1 - OP_X0) * rnd(i, 131);
    const col = rnd(i, 132) < 0.35 ? emit(F, WARM) : emit(F, hex('#BFD8F0'));
    c.save();
    c.translate(x, y0 + 0.08 * M);
    c.scale(0.25, 1);
    glowAt(c, 0, 0.1 * M, 0.35 * M, col, 0.14 + 0.1 * rnd(i, 133));
    c.restore();
  }
  for (const x of LAMPS) {
    c.save();
    c.translate(x, y0);
    c.scale(0.16, 1);
    glowAt(c, 0, 0.18 * M, 1.1 * M, emit(F, LAMP_COOL), 0.4);
    c.restore();
  }
  if (cast) {
    const b = boyAt(t);
    const m = manAt(t);
    // the warm pool round his feet, stretched toward the Man, and his light's long reflection
    glowAt(c, b.x + 0.2 * M, DECK_Y + 0.06 * M, 2.8 * M, BOY_WARM, 0.5, 0.11);
    glowAt(c, b.x, DECK_Y + 0.04 * M, 1.2 * M, BOY_WARM, 0.45, 0.14);
    c.save();
    c.translate(b.x, DECK_Y);
    c.scale(0.3, 1);
    glowAt(c, 0, 0.12 * M, 0.75 * M, BOY_WARM, 0.55);
    c.restore();
    if (m.x < b.x + 4 * M) {
      // where the Man stands in it, a darker break in the warm sheen
      c.fillStyle = css(shade(conc, -0.3), 0.35 * clamp(1 - (m.x - b.x) / (4 * M)));
      c.beginPath();
      c.ellipse(m.x, DECK_Y + 0.05 * M, 0.32 * M, 0.04 * M, 0, 0, 2 * Math.PI);
      c.fill();
    }
  }
  c.restore();
}

/** The two of them (and the hat), at t. */
function drawCast(F: Frame, t: number, wind: number): void {
  const c = F.ctx;
  const b = boyAt(t);
  const m = manAt(t);
  // the Boy's own warm light round him, on the deck and the rail behind
  glowAt(c, b.x, b.y - 0.6 * M, 1.7 * M, emit(F, BOY_WARM), 0.4);
  glowAt(c, b.x + 0.3 * M, b.y - 1.1 * M, 2.6 * M, emit(F, BOY_WARM), 0.12);
  glowAt(c, b.x, b.y, 1.3 * M, emit(F, BOY_WARM), 0.3, 0.25);
  const w = -0.6 * wind;
  const ba = person(F, b.hatOn ? BOY_HAT : BOY_BARE, {x: b.x, y: b.y, h: BOY_M * M, yaw: b.yaw, pose: b.pose, t, face: b.face,
    selfLight: 1, sway: b.sway + 0.4 * wind, wind: w, look: [0.4, -0.05]});
  const ma = person(F, MAN, {x: m.x, y: m.y, h: MAN_M * M, yaw: m.yaw, pose: m.pose, t, face: m.face, sway: m.sway + 0.3 * wind, wind: w,
    look: [-0.4, 0.1], selfLight: m.warm});
  // the hat: in the Boy's right hand off his head, held out in both, in the Man's hands, at his chest
  if (!b.hatOn) {
    const offU = win(t, T_HAT_OFF, T_HOLD[1]);
    const head = ba.hat;
    const inHands: Pt = [(ba.hands[0][0] + ba.hands[1][0]) / 2, (ba.hands[0][1] + ba.hands[1][1]) / 2 - ba.R * 0.2];
    let at: Pt = [lerp(head[0], inHands[0], offU), lerp(head[1] - ba.R * 0.4 * Math.sin(Math.PI * offU), inHands[1], offU)];
    let tip = lerp(0, 1.15, offU);
    let rot = lerp(ba.headRot, 0, offU);
    let self = 1;
    const owner = m.hat > 0 ? ma : ba;
    if (t >= T_LET_GO) {
      // his hands have it: drawn in to his chest
      const u = win(t, T_LET_GO, T_TAKE[1] + 0.3);
      const mh = ma.hands[1];
      const ch: Pt = [ma.chest[0] - 0.05 * M, ma.chest[1] + 0.12 * M];
      at = [lerp(at[0], lerp(mh[0], ch[0], u), win(t, T_LET_GO - 0.3, T_LET_GO + 0.2)), lerp(at[1], lerp(mh[1], ch[1], u), win(t, T_LET_GO - 0.3, T_LET_GO + 0.2))];
      tip = lerp(1.15, 1.35, u);
      rot = lerp(0, -0.15, u);
      self = lerp(1, 0.55, u);
    }
    hatAt(F, ba, at, rot, owner.yaw, tip, self);
    // the hat still carries a little of his summer
    glowAt(c, at[0], at[1], ba.R * 2.2, emit(F, BOY_WARM), 0.16 * self);
  }
  // his warm light falls on the Man's near side as he comes close
  const near = clamp(1 - (m.x - b.x) / (4.5 * M));
  if (near > 0) glowAt(c, lerp(b.x, m.x, 0.55), m.y - 0.75 * M, 1.4 * M, BOY_WARM, 0.16 * near, 1.2, 'screen');
}

// ---- the shots ------------------------------------------------------------------------------------------
export function arriveShot(F: Frame, s: Clock): void {
  const t = F.t;
  // medium-wide on the top of the stairs, the Man in the right third; the deck leads left to the
  // warm glow at the far end (the Boy at the left edge)
  const cam = Cam.path(t, [
    [259.05, Cam.at(860, DECK_Y + 90, 1.12, 1560, 600)],
    [261.2, Cam.at(664, DECK_Y - 80, 1.2, 1560, 600)],
    [262.4, Cam.at(650, DECK_Y - 84, 1.24, 1560, 600)],
  ]);
  F.cam = cam.shake(t, 1.3, 20);
  F.post.vignette = 0.6;
  F.post.grain = 0.05;
  overpassWorld(F, t, {near: false, bokeh: 0.85, wind: 0, glow: 1, deck: true, halo: 1});
  void s;
}

export function overpassShot(F: Frame, s: Clock): void {
  const t = F.t;
  const u = smoother(clamp((t - 262.4) / 2.9));
  // wide, from off the bridge: the deck high, the river of lights under it
  F.cam = Cam.at(lerp(150, 70, u), DECK_Y + 70, lerp(0.56, 0.6, u)).shake(t, 1.5, 21);
  F.post.vignette = 0.55;
  F.post.grain = 0.05;
  overpassWorld(F, t, {near: true, bokeh: 0, wind: 0, glow: 1});
  void s;
}

export function smileShot(F: Frame, s: Clock): void {
  const t = F.t;
  const u = smoother(clamp((t - 265.31) / 2.22));
  // waist up on the Boy, room to the right where the Man is coming; a slow push
  F.cam = Cam.at(BOY_X + lerp(44, 38, u), DECK_Y - 94, lerp(6.6, 7.2, u)).shake(t, 1.1, 22);
  F.post.vignette = 0.6;
  F.post.grain = 0.05;
  overpassWorld(F, t, {near: false, bokeh: 1, wind: 0, glow: 1, deck: true});
  void s;
}

export function meetShot(F: Frame, s: Clock): void {
  const t = F.t;
  // the two-shot, low and level: the Man walks the last steps in from the right and kneels (the
  // camera settles in on them as he does); the Boy lifts off the hat (270.56)
  F.cam = Cam.path(t, [
    [267.53, Cam.at(-420, DECK_Y - 92, 2.7)],
    [270.3, Cam.at(-522, DECK_Y - 78, 4.1)],
    [271.97, Cam.at(-523, DECK_Y - 80, 4.3)],
  ]).shake(t, 1.1, 23);
  F.post.vignette = 0.58;
  F.post.grain = 0.05;
  overpassWorld(F, t, {near: false, bokeh: 1, wind: 0, glow: 1, deck: true});
  void s;
}

export function hatShot(F: Frame, s: Clock): void {
  const t = F.t;
  const u = smoother(clamp((t - 271.97) / 2.22));
  // closer, the hat at the centre between their faces: he takes it, holds it to his chest
  F.cam = Cam.at((BOY_X + KNEEL_X) / 2 + 2, DECK_Y - 80 - 4 * u, lerp(4.4, 4.75, u)).shake(t, 0.8, 24);
  F.post.vignette = 0.62;
  F.post.grain = 0.05;
  overpassWorld(F, t, {near: false, bokeh: 1, wind: 0, glow: 1, deck: true});
  void s;
}

export function windShot(F: Frame, s: Clock): void {
  const t = F.t;
  const u = smoother(clamp((t - 274.19) / 3.89));
  const wind = smoother(clamp((t - 274.4) / 3.68));
  // he stands; the Boy steps back; a slow pull back as the wind rises to the hit
  F.cam = Cam.at(lerp(-540, -562, u), DECK_Y - lerp(92, 100, u), lerp(3.6, 3.15, u)).shake(t, 1 + 2 * wind, 26, 0.8 + wind);
  F.post.vignette = 0.55;
  F.post.grain = 0.05;
  overpassWorld(F, t, {near: false, bokeh: 1, wind, glow: 1 + 0.9 * wind, deck: true});
  void s;
}
