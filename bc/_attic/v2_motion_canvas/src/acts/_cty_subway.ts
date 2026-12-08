/**
 * The city part's underground (216.416 to 229.75): helpers of a4_city.
 *
 *   platform  216.416  rush hour, down the platform: the train bursts out of the tunnel on the voice
 *                      (216.96), runs in along the edge in a rush of wind, stops on 219.75; the doors
 *                      open on 220.31. The Man waits at the back of the crowd, eyes on his phone.
 *   boarding  220.86   at one door, side on: the crowd surges in, the Man is pushed into the car,
 *                      turns in the doorway to face out, and sees something.
 *   doorway   223.08   inside, over his shoulder, through the doorway: the Boy stands still on the
 *                      platform in his own light, turns, walks off against the crowd holding his hat;
 *                      the doors close on LRC 48 (226.11); his hand on the glass; the train pulls out
 *                      (227.53); the platform smears past, the Boy a streak of yellow; the tunnel's
 *                      black turns the glass into a mirror.
 */
import {Cam, Frame} from '../kit/frame';
import {clamp, css, hex, lerp, mix, rnd, shade, smooth} from '../kit/core';
import {FACES, Pose, blend, blendFace, commuter, gaitAt, idle, over, person, walkCycle} from '../kit/people';
import {phone} from '../kit/people/props';
import {C, Rect, emit, glowAt, surf} from '../kit/sets/paint';
import {marks} from '../kit/sets/build';
import {subwayDoorXs, subwayDoorZs, subwayPlatformBack, subwayPlatformFront, subwayPlatform3q} from '../kit/sets/subway';
import {subwayTrain} from '../kit/sets/vehicles';
import type {V3} from '../kit/sets/persp';
import type {Clock} from '../film/shots';
import {BOY_HAT, BOY_M, MAN, MAN_M, SUBWAY, gust, win, yawIn} from './_cty_common';

// ---- the platform, down its length -----------------------------------------------------------------
const T_OUT = 216.96; // the cab bursts out of the tunnel
const T_STOP = 219.75; // it stands
const T_OPEN = 220.31; // the doors open
const Z_STOP = -15.4; // where the cab stops (behind the camera)
const Z_T0 = 42; // the tunnel's mouth

/** The cab's z: constant braking from the mouth (at T_OUT) to rest at Z_STOP (at T_STOP); before
 *  T_OUT it runs at the braking's start speed inside the tunnel. */
function trainZ(t: number): {z: number; v: number} {
  const T = T_STOP - T_OUT;
  const D = Z_T0 - Z_STOP;
  const v0 = (2 * D) / T;
  if (t < T_OUT) return {z: Z_T0 + v0 * (T_OUT - t), v: v0};
  if (t >= T_STOP) return {z: Z_STOP, v: 0};
  const u = (T_STOP - t) / T;
  return {z: Z_STOP + D * u * u, v: v0 * u};
}

interface Rider {p: V3; i: number; face: number; phone: boolean}

/** The waiting crowd: lines at the doors of the stopped train (both sides of each door), a few
 *  standing back by the pillars. Seeded, never evenly spaced. */
function waiting(): Rider[] {
  const out: Rider[] = [];
  const doors = subwayDoorZs(Z_STOP, 6);
  let i = 0;
  doors.forEach((dz, k) => {
    if (dz < 3 || dz > 58) return;
    for (const s of [-1, 1]) {
      const n = 2 + Math.floor(rnd(k * 2 + s, 41) * 4);
      let x = 0.55 + 0.1 * rnd(k, 42 + s);
      for (let j = 0; j < n; j++) {
        const z = dz + s * (0.85 + 0.25 * rnd(i, 43)) + 0.25 * (rnd(i, 44) - 0.5);
        out.push({p: [x, 0, z], i: i + 3, face: -Math.PI / 2 + 0.5 * (rnd(i, 45) - 0.5), phone: rnd(i, 46) < 0.45});
        x += 0.5 + 0.25 * rnd(i, 47);
        i++;
      }
    }
  });
  for (let j = 0; j < 9; j++) {
    const z = 8 + j * 5.3 + 2.5 * rnd(j, 48);
    out.push({p: [3.2 + 2.4 * rnd(j, 49), 0, z], i: 60 + j, face: lerp(-2.6, -0.6, rnd(j, 50)), phone: rnd(j, 51) < 0.6});
  }
  return out;
}
const RIDERS = waiting();
const MAN_AT: V3 = [4.5, 0, 3.0];

export function platform(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = SUBWAY;
  F.cam = new Cam();
  F.post.vignette = 0.45;
  F.post.grain = 0.04;
  const tr = trainZ(t);
  const open = win(t, T_OPEN, T_OPEN + 0.55);
  // the camera stands at eye height a step behind the Man and eases a little toward him (he is who
  // we follow); the platform's axis vanishes right of centre, so the train runs in along the left
  const push = smooth(s.u);
  const cam = {eye: [3.5, 1.6, lerp(-0.6, -0.15, push)] as V3, yaw: -0.2 + 0.01 * push, pitch: -0.02, f: lerp(860, 885, push)};
  // the train's wind: it comes as the cab passes and dies away once it stands
  const air = gust(t, 217.9, 0.6, 0.9) * (1 - 0.6 * win(t, T_STOP, T_STOP + 0.8));
  F.layer(1, () => {
    subwayPlatform3q(F, {
      cam, L: Z_T0, train: {zFront: tr.z, v: tr.v, open, lamps: 1}, open, seed: 3,
      fill: (add, P) => {
        for (const r of RIDERS) {
          add(r.p, () => {
            const q = P.pt(r.p);
            const sz = P.s(r.p);
            const spec = commuter(r.i, 4);
            const h = (spec.h / 350) * 1.7 * sz;
            const near = clamp(1 - r.p[0] / 3);
            const yaw = yawIn(P, r.p, Math.sin(r.face), Math.cos(r.face));
            const look = r.phone ? {tilt: 0.3, rS: 0.8, rE: 1.75, rA: 0.12} : {};
            const a = person(F, spec, {x: q[0], y: q[1], h, yaw, pose: over(idle(t, r.i), look), t, face: FACES.tired,
              wind: 0.55 * air * near, sway: 0.5 * air * near});
            if (r.phone && h > 70) phone(F, a.hands[1], a.R, {face: 0, rot: -0.3});
          });
        }
        add(MAN_AT, () => theMan(F, P, t, air));
      },
    });
  });
}

/** The Man at the back of the crowd: eyes on his phone, the headlights lift his eyes, the wind of
 *  the train, a breath out when it stands, a step toward the door as it opens. */
function theMan(F: Frame, P: import('../kit/sets/persp').Persp, t: number, air: number): void {
  const q = P.pt(MAN_AT);
  const h = MAN_M * P.s(MAN_AT);
  const up = win(t, 217.25, 217.85); // the light catches his eyes
  const turn = win(t, 217.45, 218.15) * (1 - 0.6 * win(t, 219.0, 219.9));
  const sigh = win(t, 219.8, 220.25) * (1 - win(t, 220.3, 220.8));
  const step = win(t, 220.35, 220.86);
  const phoneDown = win(t, 218.6, 219.4);
  const yaw = yawIn(P, MAN_AT, -1, 0.12);
  const base = idle(t, 7, 0.8);
  const arms = {rS: lerp(0.85, 0.12, phoneDown), rE: lerp(1.75, 0.5, phoneDown), rA: 0.14};
  const pose = over(base, {...arms, tilt: lerp(0.32, -0.02, up) + 0.04 * sigh, turn: 0.55 * turn,
    breath: base.breath - 1.2 * sigh, lean: 0.03 * step, bob: 0.004 * sigh});
  const face = blendFace(blendFace(FACES.tired, {...FACES.tired, open: 0.85, lid: 0.35, browUp: 0.1}, up),
    {...FACES.tired, lid: 0.85, open: 0.5}, 0.6 * air);
  const a = person(F, MAN, {x: q[0] + 60 * step, y: q[1], h, yaw, pose, face, t, wind: 0.5 * air, sway: 0.45 * air,
    look: [0.3 * turn, -0.1 * (1 - up)]});
  if (phoneDown < 0.98) {
    phone(F, a.hands[1], a.R, {face: 0, rot: -0.35 + 0.4 * phoneDown});
    // the phone's cold light on his face while he reads it
    glowAt(F.ctx, a.head[0], a.head[1] + a.R * 0.4, a.R * 2.2, hex('#BFE0FF'), 0.18 * (1 - up) * (1 - phoneDown));
  }
}

// ---- boarding: side on at one door ------------------------------------------------------------------
const B_YF = 880; // the car's floor (the platform's edge) on the train's plane, world y
const B_XD = 960; // the door's centre
const B_D = 4.2; // metres from the camera to the train's side
const B_EYE = 1.5; // the camera's height
const B_FRONT = B_XD + 1180; // the train's front, so its second door stands at B_XD

/** A floor point D metres from the camera and X metres right of the door, in the train plane's
 *  world units (a pinhole: nearer is lower and larger), and the world units per metre there. */
function floorAt(X: number, D: number): {x: number; y: number; s: number} {
  const k = B_D / D;
  return {x: B_XD + X * 100 * k, y: B_YF - B_EYE * 100 * (1 - k), s: 100 * k};
}

interface Pusher {i: number; X0: number; X1: number; D0: number; D1: number; t0: number; dur: number}
// the crowd at the door: who stands where and when each one squeezes in (D1 > B_D is inside the car);
// the ones nearest the camera stay at the sides and frame the doorway
const PUSHERS: Pusher[] = [
  {i: 11, X0: -0.42, X1: -0.5, D0: 3.7, D1: 4.75, t0: 221.18, dur: 0.6},
  {i: 12, X0: 0.45, X1: 0.5, D0: 3.62, D1: 4.7, t0: 221.3, dur: 0.6},
  {i: 13, X0: -0.62, X1: -0.42, D0: 3.05, D1: 4.3, t0: 221.95, dur: 0.55},
  {i: 14, X0: 0.72, X1: 0.46, D0: 3.1, D1: 4.32, t0: 222.05, dur: 0.55},
  {i: 16, X0: -1.05, X1: -0.95, D0: 2.55, D1: 2.75, t0: 221.7, dur: 0.6},
  {i: 17, X0: 1.15, X1: 1.0, D0: 2.45, D1: 2.6, t0: 221.8, dur: 0.6},
];

export function boarding(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = SUBWAY;
  F.post.vignette = 0.5;
  F.post.grain = 0.04;
  // a squeeze in is a few steps: the gait comes in over the first and goes over the last 15% of the
  // move (switching pose on one frame made the Man and the woman beside him drop a head at 221.37)
  const stepping = (u: number) => win(u, 0, 0.15) * (1 - win(u, 0.85, 1));
  // a medium shot of the doorway; as he turns round the camera pushes in to his face (he sees
  // something on the platform: the cut answers with what)
  const ease = win(t, 221.95, 223.0);
  const faceY = floorAt(0, 4.6).y - MAN_M * floorAt(0, 4.6).s * 0.86;
  F.cam = Cam.lerp(Cam.at(B_XD, B_YF - 128, 3.0), Cam.at(B_XD + 4, faceY + 18, 6.2), ease).shake(t, 1.2, 5, 0.8);
  const doors = subwayDoorXs(B_FRONT, 2);
  // the Man: carried in by the surge, turns round in the doorway, sees something outside
  const inU = win(t, 221.28, 221.95);
  const manD = lerp(3.4, 4.6, inU);
  const manX = lerp(0.02, 0.0, inU);
  const turnU = win(t, 221.98, 222.5);
  const yaw = lerp(Math.PI, 0.18, turnU);
  F.layer(1, () => {
    subwayPlatformBack(F, -600, 2600, B_YF);
    subwayTrain(F, B_FRONT, B_YF, {open: 1, cars: 2, speed: 0, inside: (r, kind) => carInside(F, r, kind, t)});
    // who is already inside the doorway is drawn over the car but only within the door's gap
    const gap = doorGap(B_XD);
    const clipGap = (draw: () => void) => {
      const c = F.ctx;
      c.save();
      c.beginPath();
      c.rect(gap.x, gap.y - 400, gap.w, gap.h + 400);
      c.clip();
      draw();
      c.restore();
    };
    const order: Array<{D: number; draw: () => void}> = [];
    for (const p of PUSHERS) {
      const u = win(t, p.t0, p.t0 + p.dur);
      const D = lerp(p.D0, p.D1, u);
      const g = floorAt(lerp(p.X0, p.X1, u), D);
      const spec = commuter(p.i, 6);
      const h = (spec.h / 350) * 1.7 * g.s;
      const walk = walkCycle(t, 110, h, spec.heads, rnd(p.i, 3), 0, 1).pose;
      const pose = blend(over(idle(t, p.i), {lA: 0.06, rA: 0.06, lean: 0.03}), over(walk, {lean: 0.12}), stepping(u));
      const draw = () => person(F, spec, {x: g.x, y: g.y, h, yaw: Math.PI + 0.25 * (rnd(p.i, 4) - 0.5), pose, t, face: FACES.tired});
      order.push({D, draw: D > B_D - 0.05 ? () => clipGap(draw) : draw});
    }
    order.push({D: manD, draw: () => {
      const g = floorAt(manX, manD);
      const h = MAN_M * g.s;
      const walk = walkCycle(t, 120, h, MAN.heads, 0.3, 0, 1).pose;
      const squeeze = {lA: 0.04, rA: 0.04, lS: 0.12, rS: 0.08, lE: 0.5, rE: 0.45};
      const still = over(idle(t, 7, 0.6), {...squeeze, lean: 0.02, tilt: 0.06 - 0.1 * win(t, 222.55, 222.85)});
      const pose = blend(still, over(walk, {lean: 0.14}), stepping(inU));
      // tired, a long blink as he is turned round, then his eyes open on something outside
      const blinkShut = win(t, 222.1, 222.25) * (1 - win(t, 222.45, 222.62));
      const sees = win(t, 222.6, 222.95);
      const face = blendFace(blendFace(FACES.tired, FACES.asleep, blinkShut * 0.9),
        {...FACES.surprised, open: 1.02, mouth: 0.1, wide: 0.5, browUp: 0.45, shine: 0.3}, sees);
      const draw = () => person(F, MAN, {x: g.x, y: g.y, h, yaw, pose, t, face, blinks: false, look: [-0.15 * sees, 0]});
      if (manD > B_D - 0.05) clipGap(draw);
      else draw();
    }});
    order.sort((a, b) => b.D - a.D);
    // inside the car first (behind the edge doors), then the edge doors, then the platform
    for (const o of order) if (o.D > B_D - 0.3) o.draw();
    subwayPlatformFront(F, -600, 2600, B_YF, {doors, open: 1, half: true, pillars: 0, floor: 3});
    for (const o of order) if (o.D <= B_D - 0.3) o.draw();
  });
  void s;
}

/** The door gap of subwayTrain at a door centre (world rect). */
function doorGap(dc: number): Rect {
  const top = B_YF - 255 + 25;
  return {x: dc - 70, y: top, w: 140, h: B_YF - top};
}

/** What the open doors and the windows show: the packed, lit car; riders' heads and shoulders. */
function carInside(F: Frame, r: Rect, kind: 'window' | 'door', t: number): void {
  const c = F.ctx;
  const g = c.createLinearGradient(0, r.y, 0, r.y + r.h);
  g.addColorStop(0, css(emit(F, C('#F2FAF6'))));
  g.addColorStop(1, css(emit(F, C('#C9D6D2'))));
  c.fillStyle = g;
  c.fillRect(r.x, r.y, r.w, r.h);
  // the far side's dark windows, the riders packed in front of them
  c.fillStyle = css(C('#26303A'));
  c.fillRect(r.x, r.y + r.h * (kind === 'door' ? 0.22 : 0.05), r.w, r.h * (kind === 'door' ? 0.22 : 0.45));
  const n = Math.max(2, Math.round(r.w / 34));
  for (let j = 0; j < n; j++) {
    const i = 30 + j + Math.round(r.x / 10);
    const spec = commuter(i, 9);
    const x = r.x + ((j + 0.5 + 0.5 * (rnd(i, 5) - 0.5)) / n) * r.w;
    const yG = kind === 'door' ? r.y + r.h - 6 : r.y + r.h * 1.9;
    const h = (spec.h / 350) * 1.7 * 78 * (0.92 + 0.12 * rnd(i, 6));
    person(F, spec, {x, y: yG, h, yaw: (rnd(i, 7) - 0.5) * 2.4, pose: idle(t, i, 0.5), t, face: FACES.tired});
  }
  c.fillStyle = 'rgba(255,255,255,0.06)';
  c.fillRect(r.x, r.y, r.w, r.h * 0.1);
}

// ---- the doorway: inside the car, over his shoulder -----------------------------------------------------
// A pinhole from 1.5 m inside the door: the door's plane is parallax 1 (D_M1 world units per metre),
// the platform's things stand at distance D and parallax 1.5 / D. The train's travel pans the
// outside layers (the platform slides left: the Man is carried forward, right); the car stays.
const D_DOOR = 1.5;
const D_F = 665; // px per metre at 1 m
const D_EYE = 1.6;
const D_X0 = 560;
const D_X1 = 1180;
const D_TOP = 540 - (D_F * (2.0 - D_EYE)) / D_DOOR; // the doorway's head (2.0 m)
const WIN_Y0 = 540 - (D_F * (1.9 - D_EYE)) / D_DOOR; // the door windows, 1.0 to 1.9 m
const WIN_Y1 = 540 + (D_F * (D_EYE - 1.0)) / D_DOOR;
const T_CLOSE = 226.11;
const T_GO = 227.53;
const ACC = 9; // m/s^2: the pull-out, heightened
const Z_TUNNEL = 5.9; // where the platform ends ahead of the door: its edge passes the windows on 228.63
/** In a packed car the bag goes to the front: from behind, his shirt and lanyard strap read. */
const MAN_PACKED = {...MAN, outfit: {...MAN.outfit, back: null}};
const pD = (D: number): number => D_DOOR / D;
/** Screen y at rest of a height h (m) at distance D. */
const yAt = (h: number, D: number): number => 540 + (D_F * (D_EYE - h)) / D;
/** World x in the layer of distance D of the platform's position z (m). */
const xAt = (z: number, D: number): number => 960 + (z * D_F) / D;

function travel(t: number): {d: number; v: number} {
  const u = Math.max(0, t - T_GO);
  return {d: 0.5 * ACC * u * u, v: ACC * u};
}

interface Walker {i: number; D: number; z0: number; v: number}
// the crowd along the platform: most go right toward the exit, a few hurry left to the doors
const WALKERS: Walker[] = Array.from({length: 16}, (_, k) => {
  const D = 2.5 + 3.8 * rnd(k, 71);
  const right = rnd(k, 72) < 0.75;
  return {i: 120 + k, D, z0: -7 + 14 * rnd(k, 73), v: (right ? 1 : -1) * (0.72 + 0.3 * rnd(k, 74))};
});
const BOY_D = 3.4;

let BUF: OffscreenCanvas | null = null;
function buffer(w: number, h: number): OffscreenCanvas {
  if (!BUF || BUF.width !== w || BUF.height !== h) BUF = new OffscreenCanvas(w, h);
  return BUF;
}

export function doorway(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = SUBWAY;
  F.post.vignette = 0.55;
  F.post.grain = 0.045;
  const tr = travel(t);
  const close = clamp((t - T_CLOSE) / 0.42);
  const shut = close <= 0 ? 0 : close >= 1 ? 1 : 1 - Math.pow(1 - close, 3) + 0.04 * Math.sin(close * Math.PI);
  const dark = win(tr.d, 5.2, 7.6); // the tunnel takes the windows
  // the car rocks once it runs; the doors' thud jolts it
  const thud = gust(t, T_CLOSE + 0.42, 0.04, 0.12);
  const rock = win(t, T_GO, T_GO + 1) * (Math.sin(t * 5.1) * 1.6 + Math.sin(t * 8.3) * 0.7);
  // a slow push toward the doorway while he watches the Boy (a dolly: the car grows faster than the
  // platform beyond it)
  const push = lerp(1, 1.09, smooth(clamp((t - 223.08) / 3.2)));
  const inCam = new Cam(960 + 0.6 * rock - 12 * (push - 1) / 0.09, 540 - 3 * thud + 0.8 * rock + 10 * (push - 1) / 0.09, push);
  // ---- outside, through a buffer so it can smear when the train runs ----
  const c = F.ctx;
  const dev = c.canvas;
  const off = buffer(dev.width, dev.height);
  const oc = off.getContext('2d') as unknown as CanvasRenderingContext2D;
  oc.setTransform(1, 0, 0, 1, 0, 0);
  oc.clearRect(0, 0, dev.width, dev.height);
  oc.setTransform(F.base);
  const G = new Frame(oc, t, F.frameIndex);
  G.light = F.light;
  G.cam = new Cam(960 + tr.d * D_F / D_DOOR + (inCam.cx - 960), 540 + (inCam.cy - 540), push);
  outside(G, t, shut, tr.d, dark);
  // the window: the doorway while open, the two door windows (and the closing gap) once shut
  const mask = (m: CanvasRenderingContext2D | Path2D) => {
    const lx = D_X0 + (shut * (D_X1 - D_X0)) / 2;
    const rx = D_X1 - (shut * (D_X1 - D_X0)) / 2;
    if (rx - lx > 1) m.rect(lx, D_TOP, rx - lx, 1200);
    for (const w of doorWindows(shut)) m.rect(w.x, w.y, w.w, w.h);
  };
  const smear = tr.v * (D_F / BOY_D) / 11; // px the near platform travels in a long exposure
  F.screen(() => {
    c.save();
    inCam.apply(c);
    c.beginPath();
    mask(c);
    c.clip();
    c.setTransform(1, 0, 0, 1, 0, 0);
    const n = smear > 2 ? Math.min(10, 2 + Math.round(smear / 14)) : 1;
    for (let i = 0; i < n; i++) {
      c.globalAlpha = 1 / (i + 1);
      c.drawImage(off as CanvasImageSource, n > 1 ? (i / (n - 1)) * smear * F.base.a : 0, 0);
    }
    c.restore();
  });
  // ---- inside: the car's wall round the doorway, the doors, the reflection, him -----------------
  F.cam = inCam;
  F.layer(1, () => carWall(F, shut, t));
  F.layer(1, () => reflection(F, t, shut, dark));
  F.layer(1.22, () => theManInside(F, t, shut));
  F.layer(1.6, () => riders(F, t));
  void s;
}

/** The two windows of the door leaves at closure shut (0 open .. 1 closed), screen rects. */
function doorWindows(shut: number): Rect[] {
  const half = (D_X1 - D_X0) / 2;
  const out: Rect[] = [];
  const lx = D_X0 - half + shut * half; // the left leaf's left edge
  const rx = D_X1 - shut * half; // the right leaf's left edge
  for (const x of [lx, rx]) {
    const w = {x: x + 34, y: WIN_Y0, w: half - 68, h: WIN_Y1 - WIN_Y0};
    const a = Math.max(w.x, D_X0);
    const b = Math.min(w.x + w.w, D_X1);
    if (b > a + 1) out.push({x: a, y: w.y, w: b - a, h: w.h});
  }
  return out;
}

/** The platform seen from the car: the back wall, pillars, the crowd, the Boy, the edge doors; the
 *  tunnel's dark wall slides in once the train has run its length. Drawn in G (the buffer). */
function outside(G: Frame, t: number, shut: number, d: number, dark: number): void {
  const c = G.ctx;
  const L = G.light;
  const DW = 8.5;
  const DP = 6.9;
  // the back wall, its band and lit boxes; the strip of ceiling over it; the floor below
  G.layer(pD(DW), () => {
    const [vl, , vr] = G.view(pD(DW), 80);
    const yC = yAt(3.5, DW);
    const yF = yAt(0, DW);
    c.fillStyle = css(mix(surf(G, C('#59625F'), 0.12), L.fog, 0.2));
    c.fillRect(vl, yC - 260, vr - vl, 262);
    c.fillStyle = css(surf(G, C('#C9D3CC'), 0.55));
    c.fillRect(vl, yC, vr - vl, yF - yC);
    c.fillStyle = css(surf(G, C('#2F9E6A'), 0.55));
    c.fillRect(vl, yAt(1.12, DW), vr - vl, yAt(0.95, DW) - yAt(1.12, DW));
    c.fillStyle = css(surf(G, shade(C('#C9D3CC'), -0.12), 0.4));
    c.fillRect(vl, yAt(0.95, DW), vr - vl, yF - yAt(0.95, DW));
    const step = 9.6;
    const z0 = Math.floor(((vl - 960) * DW) / D_F / step) - 1;
    for (let k = z0; k * step * D_F / DW + 960 < vr + 200; k++) {
      const a0 = C(['#E8E4F4', '#F2D27A', '#9FD0E8', '#B8E0B0'][Math.floor(rnd(k + 50, 81) * 4)]);
      const x0 = xAt(k * step + 2.4, DW);
      const x1 = xAt(k * step + 5.0, DW);
      c.fillStyle = css(emit(G, a0));
      c.fillRect(x0, yAt(2.55, DW), x1 - x0, yAt(1.35, DW) - yAt(2.55, DW));
      c.fillStyle = css(emit(G, shade(a0, -0.35)));
      c.fillRect(x0 + (x1 - x0) * 0.12, yAt(1.75, DW), (x1 - x0) * 0.5, 4);
      c.beginPath();
      c.arc(x0 + (x1 - x0) * 0.7, yAt(2.05, DW), (x1 - x0) * 0.13, 0, Math.PI * 2);
      c.fill();
    }
    // the floor: polished stone from the wall to the edge, the ceiling's lights lying in it
    const g = c.createLinearGradient(0, yF, 0, 1300);
    g.addColorStop(0, css(mix(surf(G, C('#BFC1BA'), 0.8), L.fog, 0.15)));
    g.addColorStop(1, css(surf(G, C('#B2B4AD'), 0.75)));
    c.fillStyle = g;
    c.fillRect(vl, yF, vr - vl, 1400 - yF);
    for (const D of [5.83, 2.63]) {
      const y = 540 + (D_F * (D_EYE + 3.45)) / D; // the strip's mirror image
      c.fillStyle = css(emit(G, C('#F2FBF6')), 0.12);
      c.fillRect(vl, y - 3, vr - vl, 6);
    }
  });
  // pillars between the crowd and the wall
  G.layer(pD(DP), () => {
    const [vl, , vr] = G.view(pD(DP), 120);
    const step = 9.6;
    for (let k = Math.floor(((vl - 960) * DP) / D_F / step) - 1; xAt(k * step, DP) < vr + 100; k++) {
      const xc = xAt(k * step + 0.8, DP);
      const w = (0.76 * D_F) / DP;
      const y0 = yAt(3.5, DP);
      const y1 = yAt(0, DP);
      const g = c.createLinearGradient(xc - w / 2, 0, xc + w / 2, 0);
      g.addColorStop(0, css(surf(G, C('#E0E3DE'), 0.3)));
      g.addColorStop(0.4, css(surf(G, C('#E0E3DE'), 0.9)));
      g.addColorStop(1, css(surf(G, C('#E0E3DE'), 0.25)));
      c.fillStyle = g;
      c.fillRect(xc - w / 2, y0 - 200, w, y1 - y0 + 200);
      c.fillStyle = css(surf(G, C('#2F9E6A'), 0.6));
      c.fillRect(xc - w / 2, yAt(1.1, DP), w, yAt(0.95, DP) - yAt(1.1, DP));
    }
  });
  // the crowd and the Boy, far to near
  const who: Array<{D: number; draw: () => void}> = [];
  for (const wk of WALKERS) {
    who.push({D: wk.D, draw: () => G.layer(pD(wk.D), () => {
      const spec = commuter(wk.i, 8);
      const h = ((spec.h / 350) * 1.7 * D_F) / wk.D;
      const sp = (Math.abs(wk.v) * D_F) / wk.D;
      const g = walkCycle(t - 223, sp, h, spec.heads, rnd(wk.i, 75), 0, wk.v > 0 ? 1 : -1);
      person(G, spec, {x: xAt(wk.z0, wk.D) + (wk.v > 0 ? g.x : -g.x), y: yAt(0, wk.D), h, view: 'side',
        facing: wk.v > 0 ? 1 : -1, pose: g.pose, t, face: FACES.tired});
    })});
  }
  who.push({D: BOY_D, draw: () => G.layer(pD(BOY_D), () => theBoyOnPlatform(G, t))});
  who.sort((a, b) => b.D - a.D);
  for (const w of who) w.draw();
  // the edge doors right outside: open with the train's, closing with them
  G.layer(pD(1.68), () => {
    const D = 1.68;
    const top = yAt(1.45, D);
    const [vl, , vr] = G.view(pD(D), 100);
    const half = (0.95 * D_F) / D;
    const glass = mix(L.upper, C('#DDEFF0'), 0.5);
    c.fillStyle = css(glass, 0.14);
    c.fillRect(vl, top, vr - vl, 1300 - top);
    const dc = 960;
    c.fillStyle = css(surf(G, C('#C8CED2'), 0.85));
    c.fillRect(vl, top - 5, dc - half * 2 - vl, 8);
    c.fillRect(dc + half * 2, top - 5, vr - dc - half * 2, 8);
    // the open edge door's leaves, sliding back in as the train's doors close
    for (const sgn of [-1, 1]) {
      const inner = dc + sgn * half * (1 - shut);
      const outer = inner + sgn * half;
      const x0 = Math.min(inner, outer);
      c.beginPath();
      c.rect(x0, top, half, 1300 - top);
      c.fillStyle = css(glass, 0.18);
      c.fill();
      c.strokeStyle = css(G.ink(surf(G, C('#9AA4A8'), 0.7)));
      c.lineWidth = 4;
      c.stroke();
    }
  });
  // the tunnel: a dark wall close to the car, lamps flicking past
  if (d > 2) {
    const DT = 1.9;
    G.layer(pD(DT), () => {
      const [vl, vt, vr, vb] = G.view(pD(DT), 60);
      const edge = xAt(Z_TUNNEL, DT); // the end of the platform, where the tunnel begins
      const x0 = Math.max(vl, edge);
      if (x0 < vr) {
        c.fillStyle = css(mix(C('#0B0E12'), L.line, 0.3));
        c.fillRect(x0, vt, vr - x0, vb - vt);
        c.fillStyle = css(C('#1C2228'));
        for (const h of [0.6, 1.25, 2.4]) c.fillRect(x0, yAt(h, DT) - 3, vr - x0, 6);
        for (let k = 0; k < 40; k++) {
          const x = xAt(Z_TUNNEL + 2.5 + k * 7.5, DT);
          if (x < x0 || x > vr + 50) continue;
          glowAt(c, x, yAt(2.1, DT), 46, C('#FFE2A8'), 0.75);
        }
      }
    });
  }
  void dark;
}

/** The Boy on the platform in his own light: still in the trains' wind, looking at the Man; then he
 *  turns and walks off left against the crowd, holding his hat on. */
function theBoyOnPlatform(G: Frame, t: number): void {
  const D = BOY_D;
  const h = (BOY_M * D_F) / D;
  const x0 = 1010;
  const tTurn = 224.42;
  const tWalk = 224.78;
  const g = gaitAt(t, {t0: tWalk, x0, h, heads: BOY_HAT.heads, dir: -1, onBeat: true, holdHat: true,
    keys: [[tWalk, 0], [tWalk + 0.6, (0.42 * D_F) / D]]});
  const turn = win(t, tTurn, tTurn + 0.38);
  const yaw = lerp(0.12, -Math.PI / 2, turn);
  const still = idle(t, 3);
  const walking = t > tWalk;
  const hold = win(t, tTurn + 0.1, tTurn + 0.45);
  const pose = walking ? g.pose : over(still, {...holdHatKeys(), tilt: 0.02}, hold);
  const wind = 0.35 + 0.15 * Math.sin(t * 2.3);
  const face = blendFace({...FACES.neutral, smile: 0.05, open: 1.05, shine: 0.25}, {...FACES.wistful, smile: 0.12}, win(t, 224.0, 224.5));
  person(G, BOY_HAT, {x: walking ? g.x : x0, y: yAt(0, D), h, yaw, pose, t, face, selfLight: 1, wind, sway: walking ? g.sway : 0.3 * wind,
    look: turn < 0.5 ? [0, -0.25] : [0, 0]});
}

const holdHatKeys = (): Partial<Pose> => ({rS: 2.45, rA: 0.55, rE: 2.0, rF: 0.4});

/** The car's wall round the doorway, the door's head with its indicator, a grab pole, the leaves. */
function carWall(F: Frame, shut: number, t: number): void {
  const c = F.ctx;
  const wall = C('#D9DDDF');
  const lit = (w: number) => css(surf(F, wall, w));
  const g = c.createLinearGradient(0, 0, 0, 1080);
  g.addColorStop(0, lit(1));
  g.addColorStop(1, lit(0.55));
  c.fillStyle = g;
  c.beginPath();
  c.rect(-60, -60, 2040, 1200);
  c.rect(D_X1, D_TOP, D_X0 - D_X1, 1300);
  c.fill('evenodd');
  // the reveal: the doorway's jambs in shade, their rubber edges
  c.fillStyle = css(surf(F, shade(wall, -0.15), 0.3));
  c.fillRect(D_X0 - 26, D_TOP, 26, 1100);
  c.fillRect(D_X1, D_TOP, 26, 1100);
  c.fillRect(D_X0 - 26, D_TOP - 22, D_X1 - D_X0 + 52, 22);
  // the door's head: a dark panel with an indicator (abstract marks, never words)
  c.fillStyle = css(surf(F, C('#2A3036'), 0.3));
  c.fillRect(D_X0 + 120, D_TOP - 112, D_X1 - D_X0 - 240, 60);
  const blinkOn = t > T_CLOSE - 0.9 && t < T_CLOSE + 0.5 && Math.floor(t * 4) % 2 === 0;
  marks(c, D_X0 + 140, D_TOP - 100, D_X1 - D_X0 - 280, 36, css(emit(F, C(blinkOn ? '#FF6040' : '#7FE0A8'))), 7, 4);
  // a grab pole by the left jamb, the ceiling's light along the top
  const pg = c.createLinearGradient(D_X0 - 92, 0, D_X0 - 62, 0);
  pg.addColorStop(0, css(surf(F, C('#C9CED3'), 0.4)));
  pg.addColorStop(0.4, css(mix(surf(F, C('#C9CED3'), 1), [1, 1, 1], 0.3)));
  pg.addColorStop(1, css(surf(F, C('#C9CED3'), 0.3)));
  c.fillStyle = pg;
  c.fillRect(D_X0 - 92, -60, 30, 1200);
  glowAt(c, 960, 60, 900, emit(F, C('#F4FAF8')), 0.25, 0.25);
  // the leaves, sliding out of their pockets (line art: they move)
  const half = (D_X1 - D_X0) / 2;
  c.save();
  c.beginPath();
  c.rect(D_X0, D_TOP, D_X1 - D_X0, 1300);
  c.clip();
  for (const sgn of [-1, 1]) {
    const x = sgn < 0 ? D_X0 - half + shut * half : D_X1 - shut * half;
    if (shut <= 0.001) continue;
    const leaf = C('#C8CDD0');
    c.beginPath();
    c.rect(x, D_TOP + 2, half, 1300);
    for (const w of doorWindows(shut)) if (w.x >= x - 1 && w.x < x + half) c.rect(w.x + w.w, w.y, -w.w, w.h);
    c.fillStyle = css(surf(F, leaf, 0.75));
    c.fill('evenodd');
    c.strokeStyle = css(F.ink(surf(F, leaf, 0.75)));
    c.lineWidth = 5;
    c.stroke();
    // the black rubber where the leaves meet
    c.fillStyle = css(surf(F, C('#22262A'), 0.3));
    c.fillRect(sgn < 0 ? x + half - 10 : x, D_TOP + 2, 10, 1300);
  }
  c.restore();
}

/** In the black of the tunnel the glass gives his face back (mirrored), and the car's light. */
function reflection(F: Frame, t: number, shut: number, dark: number): void {
  if (shut < 0.98 || dark < 0.02) return;
  const c = F.ctx;
  const wins = doorWindows(1);
  c.save();
  c.beginPath();
  for (const w of wins) c.rect(w.x, w.y, w.w, w.h);
  c.clip();
  c.globalAlpha = 0.42 * dark;
  // the car's light strip in the glass
  c.fillStyle = css(emit(F, C('#F4FAF8')), 0.5);
  c.fillRect(D_X0, WIN_Y0 + 24, D_X1 - D_X0, 10);
  // his face, mirrored, a little smaller than his head (the image stands behind the glass), just
  // left of where his head hides the rest of it: tired, eyes on the place the Boy was
  const x = 990;
  c.translate(x, 0);
  c.scale(-1, 1);
  c.translate(-x, 0);
  const h = MAN_M * 340;
  const low = win(t, 229.05, 229.6);
  c.globalAlpha = 0.34 * dark;
  person(F, MAN_PACKED, {x, y: 548 + h * 0.86, h, yaw: -0.5, pose: over(idle(t, 7, 0.4), {tilt: 0.06 + 0.1 * low}), t,
    face: blendFace({...FACES.wistful, lid: 0.35, smile: -0.05}, {...FACES.sad, lid: 0.55, open: 0.7, smile: -0.25}, low), lod: 1,
    look: [0.15, 0.1 + 0.2 * low]});
  c.restore();
}

/** The Man from behind, close: his head and shoulders against the doorway, turned a little toward
 *  the Boy; a lean toward the glass when the doors close, then his left hand flat on it. */
function theManInside(F: Frame, t: number, shut: number): void {
  const h = MAN_M * 640;
  const lean = win(t, T_CLOSE + 0.2, T_CLOSE + 0.9);
  const hand = win(t, 226.55, 227.25);
  const sag = win(t, 228.4, 229.4);
  const pose = over(idle(t, 7, 0.5), {lean: 0.04 + 0.05 * lean - 0.02 * sag, tilt: 0.05 + 0.06 * sag,
    lS: lerp(0.05, 1.05, hand), lE: lerp(0.3, 0.75, hand), lA: lerp(0.08, 0.3, hand), lF: -0.5 * hand, rA: 0.06});
  person(F, MAN_PACKED, {x: 1300 - 30 * lean, y: 540 + h * 0.88, h, yaw: Math.PI + 0.42, pose, t, face: FACES.tired});
  void shut;
}

/** Riders packed round him: dark shapes at the frame's edges, out of the light. */
function riders(F: Frame, t: number): void {
  const a = commuter(140, 8);
  const h = (a.h / 350) * 1.7 * 760;
  person(F, a, {x: 120, y: 520 + h * 0.86, h, yaw: Math.PI + 0.5, pose: over(idle(t, 9, 0.5), {lS: 2.75, lE: 0.35, lA: 0.2}), t,
    face: FACES.tired});
  const b = commuter(141, 8);
  const hb = (b.h / 350) * 1.7 * 700;
  person(F, b, {x: 1880, y: 600 + hb * 0.86, h: hb, yaw: Math.PI - 0.9, pose: idle(t, 11, 0.5), t, face: FACES.tired});
}

