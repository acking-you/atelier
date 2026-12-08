/**
 * Part 3 helpers, the journey (127.527 to 147.527): the county station, the window seat with the
 * child self running the other way in the paddies, and the tunnel's black glass.
 *
 * One staging for the carriage (B and C): the camera in the aisle looking at the window wall, the
 * Student on the right-hand bench facing left, his head turned to the glass (we see his lost
 * profile); in the tunnel the black glass gives back his face, for two beats the Boy's.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {CX, Pt, clamp, css, hex, lerp, mix, rnd, smooth} from '../kit/core';
import {BEAT0, BEAT_S} from '../kit/timeline';
import type {Clock} from '../film/shots';
import {FACES, Face, GRANDMA, Pose, blendFace, gaitAt, hero, holdHat, idle, over, person, sitPose, wave} from '../kit/people';
import {
  birds, clouds, fieldRidge, godRays, grass, groundY, hills, motes, paddies, range, riceRow, sky, tree, village, world,
} from '../kit/world';
import {greenTrain} from '../kit/sets/vehicles';
import {countyPlatform} from '../kit/sets/station';
import {hardSeat, trainWindow} from '../kit/sets/trainview';
import {atOne} from './_cam_common';

export const STUDENT = hero(18);
const BOY = hero(8, {hat: true});

/** Late-summer gold: a clear blue sky over a warm low horizon, the sun lowering behind the train
 *  (backlit: gold rims, long shadows toward the camera). */
export const SUMMER_GOLD: Light = {...LIGHTS.afternoon, zenith: hex('#2E5C9E'), upper: hex('#7FA4CC'),
  horizon: hex('#FFC47E'), glow: hex('#FFB85E'), sun: hex('#FFF4DA'), fog: hex('#EEC898'), key: hex('#FFD596'),
  shade: hex('#7A7090'), rim: hex('#FFC070'), sunX: 0.8, sunAlt: 255, glowA: 0.85, glowR: 1200, front: 0.3,
  rimA: 1, warm: 0.18, sat: 1.06};

// ---- shot A, 127.527 - 131.97: out of the white, the county station, the train pulls out -------------
// Built on two faces: Grandma large in the lower left, three-quarter toward the train, her hand up;
// the Student at an open window of the last car just above and right of her, waving back. The
// train starts on the hit and gathers speed; the low sun is behind it, so the platform lies in the
// train's shadow until the tail passes her (about 130.6) and the gold sweeps over her from the left.
// The camera drifts in on her: the shot ends on Grandma alone, her hand coming down.
const A_M = 240; // world units per metre at the train
const A_RAIL = 1150;
const A_EYE = 1.2; // the eye over the platform, metres
const A_EDGE = A_RAIL - 1.1 * A_M;
const A_V0 = 40; // units/s at the cut: already easing out
const A_ACC = 280; // units/s^2: the tail passes Grandma about 130.6 and leaves the frame about 131.7
const A_CAR = 1; // the last car
const A_WIN = 3;
const A_XF = 1000 + (21 + 2 * (0.9 + 25.5)) * A_M - (2.1 + 3.5 * ((25.5 - 4.2) / 11)) * A_M; // his window centred on x 1000
const A_GX = 632; // Grandma, layer A_GP units: screen x about 520 at the start
const A_GP = 2.4;
const A_DOWN: [number, number] = [130.45, 131.35]; // her hand comes down

/** Late-summer gold in the train's shadow: no rim, the key gone cool. */
const IN_SHADE: Light = {...SUMMER_GOLD, key: hex('#D9B898'), rim: hex('#B89A88'), rimA: 0.15, front: 0.2};

export function station(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = SUMMER_GOLD;
  world(F, {hor: A_EDGE - A_EYE * A_M, g: A_EYE * A_M, season: 0.82, wind: 0.3});
  const dt = Math.max(0, t - 127.527);
  const D = A_V0 * dt + 0.5 * A_ACC * dt * dt;
  const xF = A_XF + D;
  const v = A_V0 + A_ACC * dt;
  F.cam = Cam.path(t, [[127.527, Cam.at(1000, 540, 1.0)], [129.2, Cam.at(985, 543, 1.01)], [131.97, Cam.at(870, 560, 1.06)]])
    .shake(t, 0.5, 3, 0.4);
  F.post.fadeCol = [1, 0.98, 0.95];
  F.post.fade = 1 - smooth(clamp((t - 127.527) / 0.85));
  F.post.sat = 1.08;
  // the tail of the last car on screen, and how much of the sun it uncovers
  const tailX = xF - 21 * A_M - 0.9 * A_M - 2 * (25.5 + 0.9) * A_M + 0.9 * A_M;
  const tailS = F.lcam(1).toScreen(tailX, 0)[0];
  const sunOut = smooth(clamp((tailS - 1300) / 500));
  F.post.warm = 0.08 + 0.1 * sunOut;
  F.post.bright = 1 + 0.06 * sunOut;
  sky(F);
  clouds(F, {p: 0.03, kind: 'cumulus', n: 2, y0: 230, y1: 300, size: 1.7, tower: 0.95, seed: 26});
  clouds(F, {p: 0.05, kind: 'stratus', n: 3, y0: 300, y1: 420, size: 1.2, seed: 27, alpha: 0.6});
  range(F, 0.12, {height: 860, seed: 4, mist: 0.3, scale: 1.4, rim: 0.7});
  range(F, 0.2, {height: 560, seed: 7, mist: 0.28, rough: 0.35, rim: 0.6});
  hills(F, 0.3, {height: 220, seed: 6, trees: 0.8});
  F.layer(0.3, () => birds(F, {from: [700, 230], to: [2600, 60], t0: 127.4, dur: 5.5, n: 7, spread: 220, size: 26,
    seed: 4}));
  godRays(F, {a: 0.06 + 0.3 * sunOut, n: 9, len: 1700, seed: 2});
  let her: Pt = [0, 0];
  F.layer(1, () => {
    const a = greenTrain(F, xF, A_RAIL, {m: A_M, speed: v, dist: xF, cars: 2, passengers: 0.75, seed: 3,
      atWindow: (r, car, i) => {
        if (car !== A_CAR || i !== A_WIN) return;
        const c = F.ctx;
        c.fillStyle = css(F.tone(hex('#5A4636'), 1, 0.3));
        c.fillRect(r.x, r.y, r.w, r.h);
      }});
    // the Student leans to his open window and waves back to her with his whole arm
    const r = a.cars[A_CAR].windows[A_WIN];
    const c = F.ctx;
    c.save();
    c.beginPath();
    c.rect(r.x - 400, r.y - 400, r.w + 800, 400 + r.h);
    c.clip();
    const h = 1.75 * A_M;
    const wv = smooth(clamp((t - 127.7) / 0.35));
    const fc = blendFace(FACES.laugh, {...FACES.smile, tears: 0.35, browTilt: 0.5, low: 0.3}, F.ramp(128.9, 129.7));
    person(F, STUDENT, {x: r.x + r.w * 0.5, y: r.y + r.h + h * 0.4, h, view: 'threeQ', facing: -1, t,
      pose: over(over(idle(t, 1), {lean: 0.12, tilt: 0.06}), wave(t * 0.8, 'big', 'l'), wv), look: [-0.7, 0.35],
      face: fc});
    c.restore();
    countyPlatform(F, -3000, 7000, A_EDGE, A_EDGE + 700, {m: A_M, canopy: false, benches: [2350], lamps: [-900, 3300]});
    const bodies = [{x: xF - 21 * A_M, w: 21 * A_M}, ...a.cars.map((k) => ({x: k.body.x, w: k.body.w}))];
    trainShadow(F, bodies, A_EDGE, A_EDGE + 0.9 * A_M * 1.6);
    her = [r.x + r.w * 0.5, r.y + r.h * 0.4];
  });
  // Grandma: she follows his window with her eyes and her raised hand, then lets it go
  F.layer(A_GP, () => {
    const gh = 1.5 * A_M * A_GP;
    const yG = groundY(F, A_GP);
    const [hs] = F.lcam(1).toScreen(her[0], her[1]);
    const [gs] = F.lcam(A_GP).toScreen(A_GX, yG);
    const follow = clamp((hs - gs) / 900, -0.2, 1); // he goes up and right of her
    const down = smooth(clamp((t - A_DOWN[0]) / (A_DOWN[1] - A_DOWN[0])));
    const wv = smooth(clamp((t - 127.75) / 0.4)) * (1 - down);
    let P: Pose = over(idle(t, 3, 0.4), {turn: 0.05 + 0.15 * follow * (1 - 0.5 * down), tilt: -0.12 * (1 - down) + 0.08 * down,
      lean: 0.04});
    const sw = Math.sin(t * 5.2);
    P = over(P, {lS: 2.45, lA: 0.35 + 0.12 * sw, lE: 0.55, lF: 0.2 * sw, lO: 1}, wv);
    // the hand comes to rest at her chest
    
    const shadeW = 1 - smooth(clamp((tailS - gs + 120) / 380));
    const old = F.light;
    F.light = mixLight(SUMMER_GOLD, IN_SHADE, shadeW);
    const tear = 0.35 + 0.35 * F.ramp(129.4, 131.0);
    const fc: Face = blendFace({...FACES.smile, smile: 0.7, mouth: 0, tears: tear, browTilt: 0.6, low: 0.4, lid: 0.12, shine: 0.6},
      {...FACES.wistful, smile: 0.4, mouth: 0, tears: tear + 0.15, browTilt: 0.7, low: 0.3, shine: 0.8}, down);
    atOne(F, () => person(F, GRANDMA, {x: A_GX, y: yG, h: gh, yaw: 0.62, t, pose: P, face: fc,
      look: [0.6 * (1 - down) + 0.3, -0.45 * (1 - down)], sway: 0.3, wind: 0.2 + 0.3 * sunOut}));
    F.light = old;
  });
  motes(F, {x0: 0, y0: 150, x1: 1920, y1: 900, n: 30 + Math.round(20 * sunOut), col: hex('#FFE2A8')});
  void s;
}

/** The shadow of the train's bodies on the platform from yE (the edge) to y1, slanting left as it
 *  comes toward the camera (the sun behind and to the right); soft at its near edge. */
function trainShadow(F: Frame, bodies: Array<{x: number; w: number}>, yE: number, y1: number): void {
  const c = F.ctx;
  const slant = 0.55;
  const steps = 4;
  for (let k = 0; k < steps; k++) {
    const yb = lerp(y1, yE + (y1 - yE) * 0.6, k / steps);
    c.fillStyle = css(F.light.shade, 0.13);
    c.beginPath();
    for (const b of bodies) {
      const dx = (yb - yE) * slant;
      c.moveTo(b.x + 6, yE);
      c.lineTo(b.x + b.w - 6, yE);
      c.lineTo(b.x + b.w - 6 - dx, yb);
      c.lineTo(b.x + 6 - dx, yb);
      c.closePath();
    }
    c.fill();
  }
}

// ---- shots B and C: the carriage --------------------------------------------------------------------
export const WIN = {x: 250, y: 190, w: 1080, h: 430};
const WM = WIN.h / 0.95; // world units per metre in the carriage
const TABLE_Y = WIN.y + WIN.h + 0.06 * WM;
const FLOOR = TABLE_Y + 0.74 * WM;
const SEAT_BACK = 1640; // the Student's bench: its back's face
const B_V = 300; // the view's pan, units/s at parallax 1
const BOY_P = 0.62;
const BOY_T0 = 132.4;
const BOY_X0 = 2160; // layer units at BOY_P: he enters the glass's right edge about 133.0
const CUT_T = 136.85; // the cutting slope reaches the window: the tunnel at 137.29
const DIST0 = 900;
const distAt = (t: number): number => DIST0 + B_V * (t - 131.97);

function boyRun(t: number) {
  return gaitAt(t, {t0: BOY_T0, x0: BOY_X0, h: BOY.h * BOY_P, heads: 3, dir: -1, speed: 190, onBeat: true, run: 1,
    holdHat: true});
}

/** The view out of the window at distance d: the world kit in deep parallax, the Boy on a ridge. */
function countryside(G: Frame, d: number, boy: boolean): void {
  world(G, {hor: 350, g: 290, season: 0.82, wind: 0.65, windDir: 1});
  G.cam = Cam.at(CX + d, 540);
  sky(G);
  clouds(G, {p: 0.03, kind: 'cumulus', n: 4, y0: 170, y1: 300, size: 0.9, tower: 0.5, seed: 12});
  range(G, 0.08, {height: 130, seed: 9, mist: 0.6});
  hills(G, 0.16, {height: 80, seed: 10, trees: 0.7});
  village(G, 0.3, {x0: 300, x1: 1500, seed: 4, density: 0.9, trees: 0.7, size: 1.3});
  paddies(G, {p0: 0.2, p1: 0.95, seed: 8});
  G.layer(0.4, () => tree(G, 1500, groundY(G, 0.4), {kind: 'camphor', h: 330, seed: 3}));
  G.layer(BOY_P, () => {
    const y = groundY(G, BOY_P) - 6;
    const top = fieldRidge(G, -2000, 9000, y, {seed: 11, path: 0.6, h: 18});
    grass(G, -2000, 9000, top, {h: 22, density: 0.8, seed: 5});
    if (!boy) return;
    const m = boyRun(G.t);
    person(G, BOY, {x: m.x, y: top(m.x), h: BOY.h * BOY_P, view: 'side', facing: -1, pose: over(m.pose, holdHat()),
      t: G.t, sway: m.sway, wind: -0.8, selfLight: 1, face: FACES.laugh});
  });
  riceRow(G, 1.1, {y: groundY(G, 1.1), h: 90, seed: 4});
  G.layer(1.6, () => {
    // poles close to the line flick past
    const c = G.ctx;
    const gap = 1700;
    const [l, , r] = G.view(1.6, 100);
    for (let x = Math.floor(l / gap) * gap; x < r + gap; x += gap) {
      const px = x + rnd(Math.round(x / gap), 4) * 300;
      c.fillStyle = css(G.tone(hex('#6E6458'), 1.6, 0.3));
      c.fillRect(px, -200, 22, 1500);
    }
  });
  // a cutting slope closes the view just before the tunnel
  const u = clamp((G.t - CUT_T) / (137.29 - CUT_T));
  if (u > 0) {
    G.screen(() => {
      const c = G.ctx;
      const x = lerp(1500, -300, Math.pow(u, 0.8));
      c.fillStyle = css(mix(G.tone(hex('#557F3E'), 1.2, 0.5), hex('#16201A'), 0.55 * u));
      c.beginPath();
      c.moveTo(x + 260, -10);
      c.bezierCurveTo(x + 120, 300, x + 60, 600, x, 1100);
      c.lineTo(2000, 1100);
      c.lineTo(2000, -10);
      c.closePath();
      c.fill();
    });
  }
}

/** The carriage light in the tunnel: its own warm lamps. */
const LAMPLIT: Light = {...LIGHTS.lamp, key: hex('#F2D2A0'), shade: hex('#3A3650'), front: 0.6, rimA: 0.5};

interface SeatOpts {turn: number; lean: number; hand: number; handAt: Pt; face: Face; look: Pt; tun?: number}

/** The Student at his seat, his head turned toward the glass by turn; his near hand rests on his
 *  knee, the far one travels from his thigh up to handAt by hand (0..1) in an arc. The bench's
 *  end is drawn over him. */
function seated(F: Frame, t: number, o: SeatOpts): void {
  const h = 1.76 * WM;
  const x = SEAT_BACK - 0.24 * WM;
  const yS = FLOOR - 0.5 * WM;
  const P: Pose = over(sitPose(t, 1), {lean: o.lean, turn: o.turn, tilt: -0.04, lS: 0.2, lE: 0.95, lA: 0.1,
    rS: 0.45, rE: 1.2, rA: 0.15});
  const thigh: Pt = [x - 0.2 * WM, yS - 0.06 * WM];
  const u = smooth(o.hand);
  const far: Pt = [lerp(thigh[0], o.handAt[0], u), lerp(thigh[1], o.handAt[1], u) - Math.sin(Math.PI * u) * 0.12 * WM];
  person(F, STUDENT, {x, y: yS, h, view: 'side', facing: -1, t, pose: P, look: o.look, face: o.face,
    reach: {l: [x - 0.36 * WM, yS - 0.04 * WM], r: far, w: 1, z: 0.2 * WM, lat: 0.25 * WM, open: 1}});
  hardSeat(F, SEAT_BACK, FLOOR, WM, -1, {tunnel: o.tun ?? 0});
}

export function windowSeat(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = SUMMER_GOLD;
  world(F, {hor: 400, g: 300});
  F.cam = Cam.path(t, [[131.97, Cam.at(980, 560, 1)], [133.3, Cam.at(980, 560, 1)], [137.29, Cam.at(1080, 470, 1.22)]]);
  const d = distAt(t);
  F.layer(1, () => {
    trainWindow(F, WIN, {dist: d, sash: 0.3, curtain: -1, jacket: false, outside: (G, dd) => countryside(G, dd, true)});
    hardSeat(F, 150, FLOOR, WM, 1);
    contreJour(F, 1);
    // he sees him, leans in, the hand goes to the glass and stays; the head follows the Boy away
    const seen = smooth(clamp((t - 133.1) / 0.35));
    const hand = smooth(clamp((t - 133.45) / 0.5)) * (1 - 0.25 * smooth(clamp((t - 136.4) / 0.7)));
    const follow = smooth(clamp((t - 133.8) / 2.2));
    const fc = blendFace(blendFace(FACES.tired, FACES.surprised, seen * (1 - F.ramp(134.0, 134.8))),
      FACES.wistful, F.ramp(134.2, 135.4));
    seated(F, t, {turn: 0.12 - 0.08 * follow, lean: 0.06 + 0.1 * hand, hand, handAt: [1160 - 40 * follow, 440],
      face: blendFace(fc, FACES.sad, F.ramp(135.8, 136.8) * 0.5), look: [-1, 0.05 + 0.1 * follow]});
  });
  void s;
}

/** The carriage against the bright window: everything but the glass sinks a little toward a warm
 *  shade, more toward the frame's edges and the floor; the glass's light spills onto the wall. */
function contreJour(F: Frame, k: number): void {
  if (k <= 0.01) return;
  const c = F.ctx;
  const g0 = {x: WIN.x + 0.07 * WM, y: WIN.y + 0.07 * WM, w: WIN.w - 0.14 * WM, h: WIN.h - 0.14 * WM};
  c.save();
  c.beginPath();
  const [l, tp, r, b] = F.view(1, 80);
  c.rect(l, tp, r - l, b - tp);
  c.rect(g0.x + g0.w, g0.y, -g0.w, g0.h);
  c.clip('evenodd');
  c.globalCompositeOperation = 'multiply';
  const cx = g0.x + g0.w / 2;
  const cy = g0.y + g0.h / 2;
  const g = c.createRadialGradient(cx, cy, g0.h * 0.5, cx, cy + 200, 1500);
  g.addColorStop(0, css(hex('#FFF4E4')));
  g.addColorStop(0.45, css(hex('#E8D2BC')));
  g.addColorStop(1, css(hex('#A88E8E')));
  c.globalAlpha = k;
  c.fillStyle = g;
  c.fillRect(l, tp, r - l, b - tp);
  c.restore();
}

// ---- shot C, 137.29 - 147.527: the tunnel, the black glass and the reflection ------------------------
/** Lamps every 12 m pass on the beats: the distance advances 12 m a beat. */
const LAMP_GAP = 1200;
const tunnelDist = (t: number): number => LAMP_GAP * ((t - BEAT0) / BEAT_S) + 600;
const C_BOY0 = 137.538; // the first beat after the line: two beats of the Boy's face
const C_BOY1 = C_BOY0 + 2 * BEAT_S;
const C_OUT = 146.75; // the far end's light begins
const C_HAND = 140.3; // his hand goes to the glass, over his own face (a measured hit)
const C_DOWN = 144.75; // he lowers his head (a measured hit)

export function tunnel(F: Frame, s: Clock): void {
  const t = F.t;
  const dark = smooth(clamp((t - 137.2) / 0.2));
  const out = smooth(clamp((t - C_OUT) / (147.527 - C_OUT)));
  F.light = mixLight(SUMMER_GOLD, LAMPLIT, dark * (1 - out * 0.6));
  world(F, {hor: 400, g: 300});
  F.cam = Cam.path(t, [[137.29, Cam.at(1080, 470, 1.22)], [139.2, Cam.at(1250, 440, 1.6)], [146.5, Cam.at(1235, 440, 1.78)]])
    .shake(t, 1.5, 7, 0.9);
  const beat = (t - BEAT0) / BEAT_S;
  const lampK = Math.exp(-(beat - Math.floor(beat)) * 3.0);
  const boyW = smooth(clamp((t - C_BOY0) / 0.1)) * (1 - smooth(clamp((t - C_BOY1) / 0.14)));
  F.layer(1, () => {
    trainWindow(F, WIN, {dist: tunnelDist(t), speed: LAMP_GAP / BEAT_S, sash: 0.3, curtain: -1, jacket: false,
      tunnel: dark * (1 - out),
      reflect: 0.25, outside: dark > 0.99 ? (G) => {
        G.screen(() => {
          G.ctx.fillStyle = css(mix(hex('#06080C'), hex('#FFFAF2'), out));
          G.ctx.fillRect(0, 0, 1920, 1080);
        });
      } : (G, dd) => countryside(G, dd, false)});
    hardSeat(F, 150, FLOOR, WM, 1, {tunnel: dark});
    contreJour(F, 1 - dark);
    const stun = smooth(clamp((t - C_BOY0) / 0.25)) * (1 - smooth(clamp((t - 139.0) / 1.2)));
    const down = smooth(clamp((t - C_DOWN) / 0.8));
    let fc = blendFace(FACES.wistful, FACES.surprised, stun);
    fc = blendFace(fc, FACES.sad, F.ramp(139.0, 140.2) * 0.6 * (1 - down));
    fc = blendFace(fc, {...FACES.peaceful, smile: 0.05}, down * 0.85);
    const hand = smooth(clamp((t - C_HAND) / 0.7)) * (1 - 0.7 * down);
    seated(F, t, {turn: 0.12, lean: 0.12 + 0.05 * hand + 0.05 * down, hand, handAt: [1250, 420 + 30 * down],
      face: fc, look: [-1, 0.05 + 0.3 * down], tun: dark});
  });
  // his face given back by the black glass; for two beats it is the Boy's
  const refl = dark * (1 - out);
  if (refl > 0.01) {
    const cam = F.lcam(1);
    const [ax, ay] = cam.toScreen(WIN.x + 12, WIN.y + 12);
    const [bx, by] = cam.toScreen(WIN.x + WIN.w - 12, WIN.y + WIN.h - 12);
    const mask = (c: CanvasRenderingContext2D) => c.rect(ax, ay, bx - ax, by - ay);
    // the bust in the glass, level with his own head; its body fades out below the shoulders
    const RX = 1110;
    const RY = 365; // the reflected head's centre
    const fade = (G: Frame, R: number) => G.screen(() => {
      const c = G.ctx;
      const [, hy] = cam.toScreen(RX, RY);
      const k = cam.zoom;
      const g = c.createLinearGradient(0, hy + R * 0.7 * k, 0, hy + R * 2.3 * k);
      g.addColorStop(0, 'rgba(0,0,0,1)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      c.globalCompositeOperation = 'destination-in';
      c.fillStyle = g;
      c.fillRect(0, 0, 1920, 1080);
      c.globalCompositeOperation = 'source-over';
    });
    const hS = 1.76 * WM * 0.88;
    const me = (G: Frame) => {
      G.cam = F.cam;
      G.light = LAMPLIT;
      G.layer(1, () => person(G, STUDENT, {x: RX, y: RY + hS * 0.9, h: hS, view: 'threeQ', facing: 1, t,
        pose: over(idle(t, 1, 0.4), {tilt: 0.04 + 0.2 * smooth(clamp((t - C_DOWN) / 0.8))}), look: [0.6, 0.05],
        face: blendFace(blendFace(FACES.wistful, FACES.sad, F.ramp(138.7, 139.6) * 0.7),
          {...FACES.peaceful, smile: 0.05}, smooth(clamp((t - C_DOWN) / 0.8)) * 0.85)}));
      fade(G, (0.47 * hS) / STUDENT.heads);
    };
    const hB = 0.98 * WM;
    const boy = (G: Frame) => {
      G.cam = F.cam;
      G.light = LIGHTS.afternoon;
      G.layer(1, () => person(G, BOY, {x: RX - 6, y: RY + hB * 0.8, h: hB, view: 'threeQ', facing: 1, t,
        pose: idle(t, 2, 0.4), look: [0.7, 0], face: blendFace(FACES.neutral, FACES.smile, 0.3), selfLight: 1}));
      fade(G, (0.47 * hB) / 3);
    };
    const a = refl * (0.6 - 0.28 * lampK);
    if (boyW < 0.99) F.sub(me, t, {alpha: a * (1 - boyW), mask, mode: 'screen'});
    if (boyW > 0.01) F.sub(boy, t, {alpha: Math.min(1, a * 1.9) * boyW, mask, mode: 'screen'});
  }
  // each lamp's light sweeps over the carriage, right to left, on the beat
  if (dark > 0.01) {
    F.screen(() => {
      const c = F.ctx;
      const u = beat - Math.floor(beat);
      const x = lerp(2300, -500, u);
      const g = c.createLinearGradient(x - 420, 0, x + 420, 0);
      g.addColorStop(0, css(hex('#FFCF86'), 0));
      g.addColorStop(0.5, css(hex('#FFCF86'), 0.16 * dark * (1 - out) * lampK));
      g.addColorStop(1, css(hex('#FFCF86'), 0));
      c.globalCompositeOperation = 'screen';
      c.fillStyle = g;
      c.fillRect(0, 0, 1920, 1080);
      c.globalCompositeOperation = 'source-over';
    });
  }
  // the far end of the tunnel: the light floods in and the frame goes white on the bar
  if (out > 0) {
    F.post.fadeCol = [1, 0.98, 0.95];
    F.post.fade = Math.pow(clamp((t - C_OUT) / (147.527 - C_OUT)), 1.4);
    F.post.bright = 1 + out * 0.5;
  }
  void s;
}
