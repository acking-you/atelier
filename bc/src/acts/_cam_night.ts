/**
 * Part 3 helpers, the campus nights (168.61 to 180.93): the dorm hotpot and Grandma's call, the lake
 * with the Boy's reflection, the crayon sketchbook closed and boxed under the bed.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS, Light, mixLight} from '../kit/light';
import {Pt, RGB, TAU, clamp, css, fract, hex, lerp, mix, ramp, rnd, rsym, smooth} from '../kit/core';
import {pulse} from '../kit/timeline';
import type {Clock} from '../film/shots';
import {
  BOY, FACES, Face, GIRL, PersonOpts, Pose, ROOMMATE_GLASSES, ROOMMATE_TALL, Spec, blendFace, bodyOf, guitar, hero, idle,
  over, person, withReach,
  sitGround, sitPose,
} from '../kit/people';
import {dormBlock} from '../kit/sets/campus';
import {streetLamp} from '../kit/sets/build';
import {ROOM_LIGHTS} from '../kit/sets/interiors';
import {uniDorm} from '../kit/sets/interiors_campus';
import type {PerspOpts, V3} from '../kit/sets/persp';
import type {Room} from '../kit/sets/room';
import {emit, glowAt} from '../kit/sets/paint';
import {grove, groundY, moon, range, sky, smoke, water, world} from '../kit/world';
import {ROOMIE4} from './_cam_common';

const STUDENT19 = hero(19);
const metres = (s: Spec): number => s.h / 210;
const tone = (F: Frame, h: string, lit = 0.8): RGB => F.tone(hex(h), 1, lit);

// ---- shot G, 168.61 - 173.37: the dorm hotpot, Grandma's call, the dark screen ---------------------
// From the near side of the low table: the phone lies face up in the foreground (its top toward
// him, so her picture is upright for us), the hotpot steams beyond it, he sits across facing us with
// a roommate either side and the fourth a dark shape at the right edge. The phone lights (169.10);
// an insert of its screen, her face (169.74 - 170.58); back across the table he looks at it, a small
// smile, his hand goes over and silences it on the hit (171.41), he turns back to his friends
// laughing, and the camera goes down to the dark screen.
const G_RING = 169.10; // the phone lights (an onset)
export const G_INSERT = [169.74, 170.58] as const; // the insert of the ringing screen (onset to onset)
const G_SEE = [169.3, 169.65] as const; // he looks down at it, the laugh going
const G_SMILE = [170.75, 171.1] as const; // a small smile
const G_REACH = [170.9, 171.36] as const; // his hand goes over to it
const G_OFF = 171.41; // he silences it (an onset)
const G_BACK = [171.5, 172.05] as const; // the hand back, he turns to his friends laughing
const G_PUSH = [171.97, 173.33] as const; // the camera goes down to the dark screen (from the bar)
const PHONE_AT: V3 = [1.84, 0.425, 3.33]; // the phone's centre on the table top, in front of him
const ME_AT: V3 = [1.95, 0.3, 3.7]; // his stool across the table
const PHONE_W = 0.075;
const PHONE_L = 0.15;

/** Grandma's face as the caller picture (w x h, the picture's top at y 0): grey hair in a bun, a
 *  round smiling face, her dark-red cardigan; under it the green and red dots, wordless. */
function grandmaCall(F: Frame, glow: number) {
  return (c: CanvasRenderingContext2D, w: number, h: number): void => {
    if (glow < 0.02) return;
    const e = (s: string, a = 1) => css(mix(hex('#1B2030'), emit(F, hex(s)), glow), a);
    const bg = c.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, e('#F8E2B8'));
    bg.addColorStop(1, e('#E8B888'));
    c.fillStyle = bg;
    c.fillRect(0, 0, w, h);
    const x = w / 2;
    const y = h * 0.4;
    const r = w * 0.26;
    // shoulders in the cardigan
    c.fillStyle = e('#9A3A34');
    c.beginPath();
    c.ellipse(x, y + r * 1.75, r * 1.55, r * 0.95, 0, Math.PI, TAU);
    c.fill();
    c.fillStyle = e('#B8B4B0');
    c.beginPath();
    c.arc(x, y - r * 1.05, r * 0.42, 0, TAU);
    c.ellipse(x, y - r * 0.2, r * 1.12, r * 1.08, 0, Math.PI, TAU);
    c.fill();
    c.fillStyle = e('#F2CCA8');
    c.beginPath();
    c.ellipse(x, y + r * 0.08, r * 0.95, r * 0.9, 0, 0, TAU);
    c.fill();
    c.fillStyle = e('#EE9A88', 0.45);
    for (const s of [-1, 1]) {
      c.beginPath();
      c.ellipse(x + s * r * 0.55, y + r * 0.3, r * 0.2, r * 0.13, 0, 0, TAU);
      c.fill();
    }
    c.strokeStyle = e('#5A3A2A');
    c.lineWidth = Math.max(0.6, r * 0.1);
    c.lineCap = 'round';
    for (const s of [-1, 1]) {
      c.beginPath();
      c.arc(x + s * r * 0.36, y, r * 0.14, Math.PI * 1.1, Math.PI * 1.9);
      c.stroke();
    }
    c.beginPath();
    c.arc(x, y + r * 0.3, r * 0.3, 0.2 * Math.PI, 0.8 * Math.PI);
    c.stroke();
    c.lineWidth = Math.max(0.4, r * 0.05);
    c.strokeStyle = e('#9A7A66', 0.7);
    for (const s of [-1, 1]) {
      c.beginPath();
      c.arc(x + s * r * 0.62, y - r * 0.02, r * 0.12, s > 0 ? -0.6 : Math.PI - 0.2, s > 0 ? 0.2 : Math.PI + 0.6);
      c.stroke();
    }
    // the green answer dot and the red one, wordless
    for (const [s, col] of [[-1, '#3EB86A'], [1, '#E0503E']] as const) {
      c.fillStyle = e(col);
      c.beginPath();
      c.arc(x + s * w * 0.24, h * 0.84, w * 0.11, 0, TAU);
      c.fill();
    }
  };
}

/** The dorm camera: wide on the four round the hotpot, then down and in to the phone on the table. */
function dormCam(t: number): PerspOpts {
  const u = smooth(clamp((t - G_PUSH[0]) / (G_PUSH[1] - G_PUSH[0])));
  const drift = smooth(clamp((t - 168.61) / 2.8));
  return {x: 960, y: 560, f: lerp(780 + 30 * drift, 1150, u),
    eye: [lerp(2.08 - 0.03 * drift, 1.86, u), lerp(1.12, 0.84, u), lerp(2.15 + 0.12 * drift, 2.93, u)],
    yaw: lerp(-0.02, -0.03, u), pitch: lerp(-0.24, -0.87, u)};
}

/** The phone lying on the table: its body, and the screen (her picture while it rings) mapped onto
 *  the top face; it buzzes while it rings. */
function tablePhone(F: Frame, R: Room, t: number, glow: number): void {
  const buzz = glow > 0.05 ? rsym(Math.floor(t * 30), 7) * 0.0025 : 0;
  const [x, y, z] = PHONE_AT;
  const a = 0.12; // turned a little on the table
  const at = (u: number, v: number, h = 0): V3 => {
    const dx = (u - 0.5) * PHONE_W;
    const dz = (v - 0.5) * PHONE_L;
    return [x + buzz + dx * Math.cos(a) + dz * Math.sin(a), y + h, z + dz * Math.cos(a) - dx * Math.sin(a)];
  };
  const top = [at(0, 0, 0.009), at(1, 0, 0.009), at(1, 1, 0.009), at(0, 1, 0.009)];
  // its shadow, the body's edge, the top
  R.poly([at(-0.08, -0.06), at(1.12, -0.06), at(1.12, 1.08), at(-0.08, 1.08)], css(F.light.shade, 0.35));
  R.poly([at(0, 0), at(1, 0), at(1, 0, 0.009), at(0, 0, 0.009)], R.S(hex('#3A3C44'), [0, 0, -1], PHONE_AT));
  R.poly(top, R.S(hex('#2A2C33'), [0, 1, 0], PHONE_AT));
  const scr = [at(0.08, 0.06, 0.0095), at(0.92, 0.06, 0.0095), at(0.92, 0.94, 0.0095), at(0.08, 0.94, 0.0095)];
  const S = scr.map((p) => R.pt(p));
  const c = F.ctx;
  c.save();
  c.beginPath();
  c.moveTo(S[0][0], S[0][1]);
  for (const p of S.slice(1)) c.lineTo(p[0], p[1]);
  c.closePath();
  c.fillStyle = css(mix(hex('#141722'), hex('#CFE6FF'), glow));
  c.fill();
  c.clip();
  if (glow > 0.02) {
    // the far edge (v 1) is the picture's top: map the unit screen onto the quad (an affine fit)
    const w = 100;
    const h = 200;
    const [o, ex, ey] = [S[3], S[2], S[0]];
    c.transform((ex[0] - o[0]) / w, (ex[1] - o[1]) / w, (ey[0] - o[0]) / h, (ey[1] - o[1]) / h, o[0], o[1]);
    grandmaCall(F, glow)(c, w, h);
  } else {
    // the dark glass: the lamp's streak across it
    const g = c.createLinearGradient(S[3][0], S[3][1], S[1][0], S[1][1]);
    g.addColorStop(0.3, css(emit(F, hex('#FFD9A0')), 0));
    g.addColorStop(0.45, css(emit(F, hex('#FFD9A0')), 0.22));
    g.addColorStop(0.55, css(emit(F, hex('#FFD9A0')), 0.08));
    g.addColorStop(0.7, css(emit(F, hex('#FFD9A0')), 0));
    c.fillStyle = g;
    c.fillRect(Math.min(...S.map((p) => p[0])) - 4, Math.min(...S.map((p) => p[1])) - 4, 2000, 2000);
  }
  c.restore();
  if (glow > 0.02) {
    const m = R.pt(PHONE_AT);
    glowAt(c, m[0], m[1], 0.35 * R.s(PHONE_AT), emit(F, hex('#CFE6FF')), 0.3 * glow, 0.6);
  }
}

function hotpot(F: Frame, R: Room, t: number): void {
  const at = R.pt([2.25, 0.425, 3.15]);
  const s = R.s([2.25, 0.425, 3.15]);
  const c = F.ctx;
  const rx = 0.2 * s;
  const ry = 0.075 * s;
  c.fillStyle = css(tone(F, '#9AA0A8', 0.6));
  c.beginPath();
  c.ellipse(at[0], at[1] - 0.02 * s, rx * 1.05, ry * 1.2, 0, 0, Math.PI);
  c.lineTo(at[0] - rx * 1.05, at[1] - 0.1 * s);
  c.ellipse(at[0], at[1] - 0.1 * s, rx * 1.05, ry, 0, Math.PI, 0, true);
  c.fill();
  c.fillStyle = css(tone(F, '#C8CCD2', 0.9));
  c.beginPath();
  c.ellipse(at[0], at[1] - 0.1 * s, rx * 1.05, ry, 0, 0, TAU);
  c.fill();
  c.fillStyle = css(mix(tone(F, '#C83A22', 1), emit(F, hex('#FF8A4A')), 0.25));
  c.beginPath();
  c.ellipse(at[0], at[1] - 0.1 * s, rx * 0.92, ry * 0.85, 0, 0, TAU);
  c.fill();
  for (let i = 0; i < 9; i++) {
    const a = i * 2.3 + 0.4 * Math.sin(t * 0.8 + i);
    const d = 0.25 + 0.55 * rnd(i, 81);
    c.fillStyle = css(tone(F, ['#F2E8C8', '#6E9A4A', '#E8B04A', '#F4F0E0'][i % 4], 0.9));
    c.beginPath();
    c.ellipse(at[0] + Math.cos(a) * rx * 0.8 * d, at[1] - 0.1 * s + Math.sin(a) * ry * 0.7 * d, 0.03 * s, 0.014 * s, a, 0, TAU);
    c.fill();
  }
  // bowls round it
  for (const [bx, bz] of [[2.48, 2.92], [1.74, 2.9], [2.5, 3.36], [2.05, 3.38]] as const) {
    const p = R.pt([bx, 0.425, bz]);
    const bs = R.s([bx, 0.425, bz]);
    c.fillStyle = css(tone(F, '#F2EEE6', 0.9));
    c.beginPath();
    c.ellipse(p[0], p[1], 0.06 * bs, 0.022 * bs, 0, 0, TAU);
    c.fill();
  }
  smoke(F, at[0], at[1] - 0.12 * s, {h: 0.62 * s, w: 0.07 * s, alpha: 0.26, seed: 3,
    col: mix(F.light.fog, hex('#FFF4E4'), 0.6)});
}

/** 169.74 - 170.58, the insert: straight down on the ringing phone on the table, her face on the
 *  screen, buzzing; the hotpot's rim and steam at the top of the frame, a bowl, chopsticks. */
export function dormInsert(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = mixLight(ROOM_LIGHTS.lamp, ROOM_LIGHTS.dusk, 0.15);
  F.cam = Cam.path(t, [[G_INSERT[0], Cam.at(960, 560, 1.0)], [G_INSERT[1], Cam.at(960, 556, 1.05)]]);
  F.layer(1, () => {
    const c = F.ctx;
    c.fillStyle = css(tone(F, '#C8A070', 0.62));
    c.fillRect(-200, -200, 2320, 1480);
    for (let i = 0; i < 14; i++) {
      c.fillStyle = css(tone(F, '#A07A50', 0.45), 0.3);
      c.fillRect(-200, -60 + i * 95 + 40 * rnd(i, 13), 2320, 3 + 4 * rnd(i, 14));
    }
    glowAt(c, 760, 300, 900, emit(F, hex('#FFD9A0')), 0.3, 0.7);
    // the hotpot's rim at the top, the red broth, steam drifting across
    c.fillStyle = css(tone(F, '#C8CCD2', 0.85));
    c.beginPath();
    c.ellipse(1260, -40, 520, 300, 0, 0, TAU);
    c.fill();
    c.fillStyle = css(mix(tone(F, '#C83A22', 1), emit(F, hex('#FF8A4A')), 0.25));
    c.beginPath();
    c.ellipse(1260, -50, 470, 262, 0, 0, TAU);
    c.fill();
    for (let i = 0; i < 7; i++) {
      const a = i * 0.9 + 0.2 * Math.sin(t + i);
      c.fillStyle = css(tone(F, ['#F2E8C8', '#6E9A4A', '#E8B04A', '#F4F0E0'][i % 4], 0.9));
      c.beginPath();
      c.ellipse(1260 + Math.cos(a) * 300, 40 + Math.sin(a) * 60, 46, 20, a, 0, TAU);
      c.fill();
    }
    // a bowl and a pair of chopsticks resting on it
    c.fillStyle = css(tone(F, '#F2EEE6', 0.9));
    c.beginPath();
    c.arc(420, 380, 120, 0, TAU);
    c.fill();
    c.fillStyle = css(tone(F, '#E2D8C8', 0.6));
    c.beginPath();
    c.arc(420, 380, 92, 0, TAU);
    c.fill();
    c.strokeStyle = css(tone(F, '#8A5A3A', 0.7));
    c.lineWidth = 12;
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(290, 470);
    c.lineTo(640, 250);
    c.moveTo(300, 500);
    c.lineTo(660, 290);
    c.stroke();
    // the phone, buzzing in little jumps
    const k = Math.floor(t * 15);
    const bx = 960 + rsym(k, 5) * 4;
    const by = 600 + rsym(k, 6) * 3;
    const rot = 0.12 + rsym(k, 7) * 0.012;
    const w = 270;
    const h = 540;
    c.save();
    c.translate(bx, by);
    c.rotate(rot);
    c.fillStyle = css(F.light.shade, 0.35);
    c.beginPath();
    c.roundRect(-w / 2 + 14, -h / 2 + 20, w, h, 34);
    c.fill();
    c.fillStyle = css(tone(F, '#2A2C33', 0.6));
    c.strokeStyle = css(F.ink(tone(F, '#2A2C33', 0.6), 0.4));
    c.lineWidth = 4;
    c.beginPath();
    c.roundRect(-w / 2, -h / 2, w, h, 34);
    c.fill();
    c.stroke();
    c.beginPath();
    c.roundRect(-w / 2 + 14, -h / 2 + 16, w - 28, h - 32, 20);
    c.save();
    c.clip();
    c.translate(-w / 2 + 14, -h / 2 + 16);
    grandmaCall(F, 1)(c, w - 28, h - 32);
    c.restore();
    c.restore();
    glowAt(c, bx, by, 380, emit(F, hex('#FFE8C8')), 0.22, 0.8);
    // vibration marks either side, on twos
    const on = k % 2 === 0;
    c.strokeStyle = css(F.ink(tone(F, '#5A4A3A', 0.6), 0.3), 0.8);
    c.lineWidth = 6;
    for (const sd of [-1, 1]) {
      for (let j = 0; j < 2; j++) {
        const rr = 190 + 34 * j + (on ? 8 : 0);
        c.beginPath();
        c.arc(bx, by, rr, sd > 0 ? -0.35 : Math.PI - 0.35, sd > 0 ? 0.35 : Math.PI + 0.35);
        c.stroke();
      }
    }
    smoke(F, 1180, 120, {h: 520, w: 70, alpha: 0.2, seed: 9, col: mix(F.light.fog, hex('#FFF4E4'), 0.6)});
  });
  F.post.vignette = 0.55;
  F.post.bright = 1.08;
  F.post.warm = 0.08;
  void s;
}

/** 179.98 - 180.93, at floor level: under the bed the lamp-lit floor runs into the dark; his hand
 *  pushes the box in (it slides on, shrinking and going dark), lets go and goes back to the light. */
const VP: Pt = [820, 430]; // where the floor's lines meet, under the bed's far side

export function underBed(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = ROOM_LIGHTS.lamp;
  F.cam = Cam.path(t, [[179.98, Cam.at(960, 540, 1.0)], [180.93, Cam.at(930, 530, 1.04)]]);
  const push = smooth(clamp((t - 180.0) / 0.62));
  const glide = 1 - Math.exp(-Math.max(0, t - 180.0) / 0.32);
  const u = lerp(push, glide, 0.35);
  const back = ramp(t, 180.5, 180.93);
  const dark = mix(F.light.shade, hex('#000000'), 0.62);
  F.layer(1, () => {
    const c = F.ctx;
    // the floor: lit by the room's lamp near the lens, into the dark toward the wall
    const fl = c.createLinearGradient(0, 1000, 0, VP[1]);
    fl.addColorStop(0, css(tone(F, '#C8B49A', 0.75)));
    fl.addColorStop(0.45, css(mix(tone(F, '#8A7A68', 0.4), dark, 0.3)));
    fl.addColorStop(1, css(dark));
    c.fillStyle = fl;
    c.fillRect(-100, VP[1], 2120, 760);
    // floorboards running in, their joints faint
    c.strokeStyle = css(mix(tone(F, '#6E5E4E', 0.4), dark, 0.4), 0.5);
    c.lineWidth = 2;
    for (let i = -6; i <= 9; i++) {
      c.beginPath();
      c.moveTo(VP[0] + i * 34, VP[1]);
      c.lineTo(VP[0] + i * 34 * 9, VP[1] + 9 * 70);
      c.stroke();
    }
    // the wall at the back and the bed's underside over everything
    c.fillStyle = css(mix(dark, hex('#000000'), 0.25));
    c.fillRect(-100, -100, 2120, VP[1] + 102);
    c.fillStyle = css(mix(tone(F, '#5E6E86', 0.3), dark, 0.4));
    c.beginPath();
    c.moveTo(-100, 120);
    c.lineTo(2020, 120);
    c.lineTo(2020, 250);
    c.lineTo(-100, 250);
    c.fill();
    for (let i = 0; i < 8; i++) {
      const x = -60 + i * 290;
      c.fillStyle = css(mix(tone(F, '#4A5466', 0.25), dark, 0.5));
      c.beginPath();
      c.moveTo(x, 250);
      c.lineTo(x + 40, 250);
      c.lineTo(VP[0] + (x + 40 - VP[0]) * 0.45, 345);
      c.lineTo(VP[0] + (x - VP[0]) * 0.45, 345);
      c.fill();
    }
    // the rail's lit edge, the bed's leg on the right
    c.fillStyle = css(tone(F, '#C8CCD0', 0.6));
    c.fillRect(-100, 244, 2120, 7);
    c.fillStyle = css(tone(F, '#B8BCC2', 0.5));
    c.fillRect(1850, 120, 44, 880);
    // old things already in the dark: a pair of sneakers, a bag
    c.fillStyle = css(mix(tone(F, '#E8E4DC', 0.3), dark, 0.55));
    for (const [x, y, r] of [[470, 520, 64], [560, 532, 60]] as const) {
      c.beginPath();
      c.ellipse(x, y, r, r * 0.34, -0.1, 0, TAU);
      c.fill();
    }
    c.fillStyle = css(mix(tone(F, '#3E4A5E', 0.3), dark, 0.6));
    c.beginPath();
    c.ellipse(1080, 470, 130, 46, 0, Math.PI, TAU);
    c.lineTo(1210, 488);
    c.lineTo(950, 488);
    c.fill();
    // the box: its front and its side toward the vanishing point, sliding in and going dark
    const k = lerp(0, 0.42, u); // how far in toward the vanishing point
    const sc = 1 - k;
    const near: Pt = [lerp(1360, VP[0], k), lerp(960, VP[1], k)];
    const bw = 560 * sc;
    const bh = 300 * sc;
    const deep = 0.18; // the box's depth as a share of the way to the vanishing point
    const shadeK = 0.15 + 0.6 * u;
    const card = mix(tone(F, '#C8A070', 0.8), dark, shadeK);
    const fx0 = near[0] - bw / 2;
    const fx1 = near[0] + bw / 2;
    const fy0 = near[1] - bh;
    const fy1 = near[1];
    const toV = (p: Pt): Pt => [p[0] + (VP[0] - p[0]) * deep, p[1] + (VP[1] - p[1]) * deep];
    const side = [[fx0, fy0], [fx0, fy1], toV([fx0, fy1]), toV([fx0, fy0])] as const;
    c.fillStyle = css(mix(card, dark, 0.35));
    c.beginPath();
    side.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
    c.fill();
    // its shadow on the floor, then the front with the flaps' seam and the tape
    c.fillStyle = css(hex('#000000'), 0.3);
    c.beginPath();
    c.ellipse(near[0], fy1 + 6 * sc, bw * 0.55, 20 * sc, 0, 0, TAU);
    c.fill();
    c.fillStyle = css(card);
    c.fillRect(fx0, fy0, bw, bh);
    c.strokeStyle = css(F.ink(card), 0.6);
    c.lineWidth = Math.max(1.5, 3 * sc);
    c.strokeRect(fx0, fy0, bw, bh);
    c.fillStyle = css(mix(tone(F, '#D8C8A0', 0.75), dark, shadeK), 0.85);
    c.fillRect(near[0] - 34 * sc, fy0, 68 * sc, bh * 0.4);
    // the light from the room catches its near edge
    c.fillStyle = css(emit(F, hex('#FFD9A0')), 0.3 * (1 - u));
    c.fillRect(fx1 - 10 * sc, fy0, 10 * sc, bh);
    // his hand on the box's right end, pushing; then let go and drawn back to the light
    const hand: Pt = [lerp(fx1 + 30 * sc, 2060, back), lerp(fy0 + bh * 0.45, 760, back)];
    handTop(F, hand, [2400, 780], 100);
    // dust in the lamp light coming in from the room
    for (let i = 0; i < 18; i++) {
      const x = 1250 + 650 * rnd(i, 7) + 30 * Math.sin(t * 0.7 + i);
      const y = 300 + 600 * fract(rnd(i, 8) - 0.02 * t);
      c.fillStyle = css(emit(F, hex('#FFE2B0')), 0.22 * rnd(i, 9));
      c.beginPath();
      c.arc(x, y, 2 + 2 * rnd(i, 10), 0, TAU);
      c.fill();
    }
  });
  F.post.vignette = 0.65;
  void s;
}
export function dormNight(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = mixLight(ROOM_LIGHTS.lamp, ROOM_LIGHTS.dusk, 0.15);
  const cam = dormCam(t);
  const glow = ramp(t, G_RING - 0.04, G_RING + 0.06) * (1 - ramp(t, G_OFF - 0.03, G_OFF + 0.03));
  const beatLaugh = (k: number) => 0.5 + 0.5 * pulse(t + 0.13 * k, 1, 0.3);
  uniDorm(F, {cam, out: 'city', light: 0.15, lamps: () => 1, seed: 4, items: (R) => {
    const big = (p: V3) => R.s(p) > 2600 || R.s(p) <= 0;
    // the low table, the hotpot, the phone
    R.add([2.1, 0.2, 3.08], () => {
      R.box([1.62, 0.38, 2.72], [2.58, 0.425, 3.44], hex('#C8A070'), hex('#E2BC8A'));
      for (const [lx, lz] of [[1.66, 2.76], [2.5, 2.76], [1.66, 3.36], [2.5, 3.36]] as const) {
        R.box([lx, 0, lz], [lx + 0.04, 0.38, lz + 0.04], hex('#8A6A4A'));
      }
      hotpot(F, R, t);
      tablePhone(F, R, t, glow);
    });
    /** Someone on a stool at room point p; more(at, sc, R) adds person options (reaches, a prop
     *  between the torso and the near arm) from the seat's world point, units per metre and the
     *  head radius the figure will have. */
    const sit = (spec: Spec, p: V3, yaw: number, P: Pose, face: Face,
      more?: (at: Pt, sc: number, hr: number) => Partial<PersonOpts>) => {
      R.add(p, () => {
        if (big(p)) return;
        const at = R.pt(p);
        const sc = R.s(p);
        const h = metres(spec) * sc;
        R.box([p[0] - 0.17, 0, p[2] - 0.17], [p[0] + 0.17, p[1], p[2] + 0.17], hex('#4E6E8E'), hex('#6E8EAE'));
        person(F, spec, {x: at[0], y: at[1], h, yaw, pose: P, face, t, sway: 0.2,
          ...(more ? more(at, sc, (0.47 * h) / spec.heads) : {})});
      });
    };
    // the tall roommate with the guitar on his lap: the near hand strums on the beat, the far hand
    // on the neck
    const strum = pulse(t, 1, 0.16);
    const NECK = -0.42;
    sit(ROOMMATE_TALL, [1.28, 0.36, 3.3], Math.PI / 2 - 0.6, over(sitPose(t, 2), {tilt: 0.16 - 0.05 * strum, lean: 0.14}),
      blendFace(FACES.smile, FACES.laugh, 0.6 * beatLaugh(0)), (at, sc, hr) => {
        const gR = 0.9 * hr;
        const g: Pt = [at[0] + 0.35 * hr, at[1] - 0.55 * hr];
        const fret: Pt = [g[0] + Math.cos(NECK) * 2.0 * gR, g[1] + Math.sin(NECK) * 2.0 * gR];
        const hole: Pt = [g[0] + 0.05 * gR, g[1] - 0.35 * gR + 0.4 * gR * strum];
        return {reach: {r: hole, l: fret, w: 1, z: 0.12 * sc}, between: () => guitar(F, g, gR, NECK, strum)};
      });
    sit(ROOMMATE_GLASSES, [2.95, 0.36, 3.45], -Math.PI / 2 + 0.55,
      over(sitPose(t, 3), {lean: 0.05 + 0.08 * beatLaugh(1), rS: 0.9, rE: 1.6, tilt: -0.1 * beatLaugh(1)}),
      blendFace(FACES.smile, FACES.laugh, beatLaugh(1)));
    sit(ROOMIE4, [3.08, 0.36, 2.66], Math.PI + 0.7, over(sitPose(t, 4), {lS: 0.6, lE: 1.5, lean: 0.12}),
      blendFace(FACES.smile, FACES.laugh, 0.7 * beatLaugh(2)));
    // the Student across the table: laughing; the phone lights; he looks down at it, the laugh goes,
    // a small smile; his hand goes over and silences it; he turns back to his friends laughing
    const see = ramp(t, G_SEE[0], G_SEE[1]) * (1 - ramp(t, G_BACK[0], G_BACK[1]));
    const back = ramp(t, G_BACK[0], G_BACK[1]);
    const reachW = ramp(t, G_REACH[0], G_REACH[1]) * (1 - ramp(t, G_OFF + 0.05, G_BACK[1] - 0.1));
    let fc: Face = blendFace(FACES.smile, FACES.laugh, 0.8 * beatLaugh(3));
    fc = blendFace(fc, {...FACES.wistful, low: 0.35}, see);
    fc = blendFace(fc, {...FACES.smile, low: 0.55, smile: 0.4}, see * ramp(t, G_SMILE[0], G_SMILE[1]));
    fc = blendFace(fc, FACES.laugh, back * (0.4 + 0.5 * beatLaugh(3)));
    const P0 = over(sitPose(t, 1), {lean: 0.12 + 0.22 * reachW, tilt: 0.36 * see - 0.06 * back,
      turn: 0.25 * (1 - see) * (1 - back) - 0.55 * back});
    // his right hand to the phone's side button, his left resting on the table's edge (screen points:
    // the rig draws the arm flat, so the targets lie close in front of him)
    const press = R.pt([PHONE_AT[0] - 0.035, PHONE_AT[1] + 0.015, PHONE_AT[2]]);
    const rest = R.pt([2.16, 0.44, 3.43]);
    sit(STUDENT19, ME_AT, 0.1, P0, fc, (at, sc) => {
      const B = bodyOf(STUDENT19.heads, metres(STUDENT19) * sc, STUDENT19.build ?? 1, STUDENT19.headScale ?? 1);
      const pose = reachW > 0.01 ? withReach(B, P0, at[0], at[1], 0.1, 'r', press[0], press[1], reachW,
        0.3 * sc) : P0;
      return {pose, reach: {l: rest, w: 1, z: 0.22 * sc, open: 1}};
    });
  }});
  F.post.vignette = 0.5 + 0.25 * ramp(t, G_PUSH[0], G_PUSH[1]);
  F.post.bright = 1.08;
  F.post.warm = 0.08;
  void s;
}

// ---- shot H, 173.37 - 178.09: the lake at night, the earphones, the Boy in the reflection ------------
const H_M = 200; // px per metre at the bench
const H_BANK = 650; // the bank's waterline (layer y at depth 1)
const H_LAMP = 735; // beside the bench: its warm pool holds the couple
const H_LAMP_H = 2.5; // metres: its head inside the frame at the start
const H_LEAN = [175.85, 176.6] as const; // she leans her head toward his shoulder (an onset)

const LAKE: Light = {...mixLight(LIGHTS.night, ROOM_LIGHTS.lamp, 0.3), front: 0.6, zenith: hex('#1C2848'),
  upper: hex('#2E4470'), horizon: hex('#5A6E98'), expo: 0.3};

/** A park bench seen from the front: two iron ends, slatted seat and back. */
function bench(F: Frame, x: number, yG: number): void {
  const c = F.ctx;
  const m = H_M;
  const w = 1.9 * m;
  const wood = F.tone(hex('#8A5E3E'), 1, 0.75);
  const iron = F.tone(hex('#2E3036'), 1, 0.5);
  c.fillStyle = css(iron);
  for (const s of [-1, 1]) c.fillRect(x + s * w * 0.44 - 0.03 * m, yG - 0.85 * m, 0.06 * m, 0.85 * m);
  for (let i = 0; i < 3; i++) {
    c.fillStyle = css(mix(wood, F.light.shade, 0.15 * i));
    c.fillRect(x - w / 2, yG - 0.85 * m + i * 0.12 * m, w, 0.08 * m);
  }
  c.fillStyle = css(mix(wood, F.light.key, 0.12));
  c.fillRect(x - w / 2 - 0.03 * m, yG - 0.47 * m, w + 0.06 * m, 0.06 * m);
  c.fillStyle = css(mix(wood, F.light.shade, 0.3));
  c.fillRect(x - w / 2 - 0.03 * m, yG - 0.41 * m, w + 0.06 * m, 0.04 * m);
}

function lakeShore(G: Frame, boy: boolean): void {
  const t = G.t;
  sky(G, {stars: 0.7});
  G.layer(0.04, () => moon(G, 520, 250, {r: 24}));
  range(G, 0.12, {height: 90, seed: 31, mist: 0.3});
  G.layer(0.2, () => {
    const y = groundY(G, 0.2);
    for (const [x, sd, fl] of [[-1400, 3, 9], [2100, 5, 11], [3300, 7, 8]] as const) {
      dormBlock(G, x, y, {m: 0.2 * H_M * 0.55, seed: sd, floors: fl, bays: 9, lit: (i, j) => (rnd(i * 31 + j, sd) < 0.45 ? 1 : 0)});
    }
  });
  grove(G, 0.4, {p1: 0.62, kinds: ['willow', 'broadleaf', 'camphor'], h: [360, 700], density: 0.8, seed: 12,
    season: 'autumn', lit: 0.2});
  G.layer(1, () => {
    const c = G.ctx;
    // the bank: a grass lip over the stone edge
    c.fillStyle = css(G.tone(hex('#3E5A3E'), 1, 0.4));
    c.fillRect(-400, H_BANK - 70, 2720, 60);
    c.fillStyle = css(G.tone(hex('#8A8478'), 1, 0.5));
    c.fillRect(-400, H_BANK - 14, 2720, 16);
    streetLamp(G, c, H_LAMP, H_BANK - 14, {m: H_M, h: H_LAMP_H, kind: 'post', on: 1});
    // the lamp's warm pool on the path and the bench
    glowAt(c, H_LAMP + 140, H_BANK - 40, 2.6 * H_M, hex('#FFC873'), 0.38, 0.5);
    bench(G, 960, H_BANK - 14);
    const yS = H_BANK - 14 - 0.45 * H_M;
    const lean = ramp(t, H_LEAN[0], H_LEAN[1]);
    const a = person(G, STUDENT19, {x: 885, y: yS, h: metres(STUDENT19) * H_M, yaw: 0.35,
      pose: over(sitPose(t, 1), {turn: 0.12 + 0.1 * lean, tilt: 0.05, lS: 0.5, rS: 0.45, rE: 1.2}),
      face: blendFace(FACES.peaceful, FACES.smile, 0.4 + 0.4 * lean), t});
    const b = person(G, GIRL, {x: 1040, y: yS, h: metres(GIRL) * H_M, yaw: -0.4,
      pose: over(sitPose(t, 2), {roll: -0.12 * lean, turn: -0.15, tilt: 0.12 * lean, lean: 0.12}),
      face: blendFace(FACES.smile, {...FACES.peaceful, blush: 0.6}, lean), t});
    // the shared earphones: one wire from each ear joining over the bench, down to his hand
    const ea: Pt = [a.head[0] + a.R * 0.55, a.head[1] + a.R * 0.25];
    const eb: Pt = [b.head[0] - b.R * 0.55, b.head[1] + b.R * 0.25];
    const j: Pt = [(ea[0] + eb[0]) / 2, Math.max(ea[1], eb[1]) + a.R * 1.6];
    c.strokeStyle = css(G.ink(G.tone(hex('#F4F2EE'), 1, 0.9), 0.15));
    c.lineWidth = 2;
    c.lineCap = 'round';
    c.beginPath();
    c.moveTo(ea[0], ea[1]);
    c.quadraticCurveTo(ea[0] + 6, j[1] - a.R * 0.4, j[0], j[1]);
    c.moveTo(eb[0], eb[1]);
    c.quadraticCurveTo(eb[0] - 6, j[1] - a.R * 0.4, j[0], j[1]);
    c.moveTo(j[0], j[1]);
    c.quadraticCurveTo(j[0] - 8, j[1] + a.R * 0.6, a.hands[1][0], a.hands[1][1]);
    c.stroke();
    if (boy) {
      // where nobody sits: the Boy at the water's edge, arms round his knees, in his own summer light
      person(G, BOY, {x: 1225, y: H_BANK - 10, h: metres(BOY) * H_M, yaw: -0.3, pose: over(sitGround(0), idle(t, 8, 0.4), 0.2),
        face: FACES.peaceful, t, selfLight: 1});
    }
  });
}

export function lake(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = LAKE;
  world(F, {hor: 520, g: H_BANK - 520, season: 'autumn', wind: 0.1});
  F.cam = Cam.path(t, [[173.37, Cam.at(960, 500, 1.02)], [174.19, Cam.at(960, 500, 1.02)], [177.24, Cam.at(1050, 668, 1.12)],
    [178.09, Cam.at(1062, 678, 1.13)]]);
  lakeShore(F, false);
  const yw = F.lcam(1).toScreen(960, H_BANK + 2)[1];
  const mx = F.lcam(0.04).toScreen(520, 250);
  const lh = F.lcam(1).toScreen(H_LAMP, H_BANK - 14 - H_LAMP_H * H_M);
  water(F, {y: yw, reflect: (G) => lakeShore(G, true), ripple: 0.16, clarity: 0.1, seed: 5,
    glint: {x: mx[0], y: mx[1], col: hex('#E4ECFF'), a: 0.95, w: 18},
    lamps: [{x: lh[0], y: lh[1], col: hex('#FFC873'), a: 0.85, w: 12}]});
  F.post.vignette = 0.5;
  F.post.bright = 1.06;
  void s;
}

// ---- shot I, 178.09 - 179.98: the crayon sketchbook, closed; 179.98 - 180.93 boxed under the bed ------
const I_CLOSE = [179.25, 179.98] as const; // the cover comes over (lands on the onset)

/** A waxy crayon stroke: a few offset passes of a jittered line. */
function crayon(F: Frame, P: ReadonlyArray<Pt>, col: string, w: number, seed: number): void {
  const c = F.ctx;
  const base = tone(F, col, 0.95);
  c.lineCap = 'round';
  c.lineJoin = 'round';
  for (let k = 0; k < 3; k++) {
    c.strokeStyle = css(mix(base, hex('#FFFFFF'), 0.05 * k), 0.55 - 0.12 * k);
    c.lineWidth = w * (1 - 0.2 * k);
    c.beginPath();
    P.forEach((p, i) => {
      const jx = rsym(i * 7 + k, seed) * w * 0.35;
      const jy = rsym(i * 7 + k, seed + 1) * w * 0.35;
      if (i === 0) c.moveTo(p[0] + jx, p[1] + jy);
      else c.lineTo(p[0] + jx, p[1] + jy);
    });
    c.stroke();
  }
}

/** A crayon fill: hatching strokes across an ellipse. */
function crayonFill(F: Frame, cx: number, cy: number, rx: number, ry: number, col: string, seed: number, ang = -0.5): void {
  const n = Math.max(4, Math.round(ry / 4));
  for (let i = 0; i < n; i++) {
    const v = ((i + 0.5) / n) * 2 - 1;
    const half = rx * Math.sqrt(Math.max(0, 1 - v * v)) * (0.85 + 0.15 * rnd(i, seed));
    const y = cy + v * ry;
    const dx = Math.cos(ang) * half;
    const dy = Math.sin(ang) * half * 0.3;
    crayon(F, [[cx - dx, y - dy], [cx + dx, y + dy]], col, 6, seed + i);
  }
}

function leftPage(F: Frame, x0: number, y0: number, w: number, h: number): void {
  // the dog: a brown body, a round head, floppy ears, a tail, four stubby legs
  const dx = x0 + w * 0.36;
  const dy = y0 + h * 0.66;
  crayonFill(F, dx, dy, 90, 42, '#9A6A3E', 11, 0);
  crayonFill(F, dx + 95, dy - 45, 40, 36, '#9A6A3E', 12, 0);
  crayon(F, [[dx + 70, dy - 75], [dx + 58, dy - 30]], '#5A3A22', 12, 13);
  crayon(F, [[dx + 118, dy - 75], [dx + 130, dy - 32]], '#5A3A22', 12, 14);
  for (const lx of [-60, -25, 30, 62]) crayon(F, [[dx + lx, dy + 30], [dx + lx, dy + 70]], '#7A4E2A', 10, 15 + lx);
  crayon(F, [[dx - 88, dy - 10], [dx - 120, dy - 40], [dx - 110, dy - 70]], '#7A4E2A', 9, 16);
  crayon(F, [[dx + 85, dy - 50], [dx + 86, dy - 49]], '#222226', 9, 17);
  crayon(F, [[dx + 112, dy - 50], [dx + 113, dy - 49]], '#222226', 9, 18);
  // the kite above, its tail of bows, the string down to the page's corner
  const kx = x0 + w * 0.64;
  const ky = y0 + h * 0.24;
  crayonFill(F, kx, ky, 46, 58, '#D8402E', 21, 0.9);
  crayon(F, [[kx, ky - 62], [kx + 50, ky], [kx, ky + 62], [kx - 50, ky], [kx, ky - 62]], '#B8301E', 6, 22);
  crayon(F, [[kx, ky + 62], [kx - 20, ky + 110], [kx + 10, ky + 150], [kx - 15, ky + 190]], '#3E5E8E', 4, 23);
  for (const k of [0.35, 0.7]) crayon(F, [[kx - 12 - 10 * k, ky + 62 + 120 * k], [kx + 12 - 10 * k, ky + 70 + 120 * k]], '#E8B43A', 8, 24);
  crayon(F, [[kx, ky], [x0 + w * 0.12, y0 + h * 0.94]], '#5A5A62', 2.5, 25);
}

function rightPage(F: Frame, x0: number, y0: number, w: number, h: number): void {
  // the fields: bands of green and gold, a red sun with rays, a tiny house with a roof
  const sx = x0 + w * 0.74;
  const sy = y0 + h * 0.22;
  crayonFill(F, sx, sy, 44, 44, '#E8603A', 31, 0);
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * TAU;
    crayon(F, [[sx + Math.cos(a) * 60, sy + Math.sin(a) * 60], [sx + Math.cos(a) * 85, sy + Math.sin(a) * 85]], '#E8A03A', 6, 32 + i);
  }
  const bands = ['#6EA04A', '#D8B84A', '#4E8A3E', '#C8A040'];
  for (let b = 0; b < 4; b++) {
    const y = y0 + h * (0.5 + b * 0.12);
    for (let k = 0; k < 5; k++) {
      crayon(F, [[x0 + w * 0.06, y + k * 9], [x0 + w * 0.5, y - 10 + k * 9 + 8 * Math.sin(b)], [x0 + w * 0.94, y + 5 + k * 9]],
        bands[b], 8, 40 + b * 10 + k);
    }
  }
  const hx = x0 + w * 0.28;
  const hy = y0 + h * 0.5;
  crayonFill(F, hx, hy - 30, 46, 30, '#F2E8D0', 51, 0);
  crayon(F, [[hx - 62, hy - 58], [hx, hy - 110], [hx + 62, hy - 58], [hx - 62, hy - 58]], '#9A3A2E', 9, 52);
  crayon(F, [[hx + 8, hy - 10], [hx + 8, hy - 42], [hx + 28, hy - 42], [hx + 28, hy - 10]], '#5A3A22', 5, 53);
}

/** A hand and forearm seen from above, fingertips at p, the sleeve running back to the shoulder
 *  (a point off the frame, so the arm always leaves the picture). */
function handTop(F: Frame, p: Pt, shoulder: Pt, R: number): void {
  const c = F.ctx;
  const skin = tone(F, '#FADCC4', 0.9);
  const sleeve = tone(F, '#7A8450', 0.75);
  const ang = Math.atan2(shoulder[1] - p[1], shoulder[0] - p[0]);
  const len = Math.max(R * 3.2, Math.hypot(shoulder[0] - p[0], shoulder[1] - p[1]));
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(ang);
  c.lineWidth = Math.max(1.5, R * 0.035);
  c.strokeStyle = css(F.ink(sleeve));
  c.fillStyle = css(sleeve);
  c.beginPath();
  c.moveTo(R * 0.9, -R * 0.42);
  c.lineTo(len, -R * 0.62);
  c.lineTo(len, R * 0.62);
  c.lineTo(R * 0.9, R * 0.42);
  c.quadraticCurveTo(R * 0.75, 0, R * 0.9, -R * 0.42);
  c.fill();
  c.stroke();
  c.strokeStyle = css(F.ink(skin));
  c.fillStyle = css(skin);
  c.beginPath();
  c.moveTo(R * 1.0, -R * 0.32);
  c.quadraticCurveTo(R * 0.4, -R * 0.42, 0, -R * 0.2);
  c.quadraticCurveTo(-R * 0.12, 0, 0, R * 0.2);
  c.quadraticCurveTo(R * 0.4, R * 0.42, R * 1.0, R * 0.32);
  c.closePath();
  c.fill();
  c.stroke();
  c.beginPath();
  for (const v of [-0.1, 0.06]) {
    c.moveTo(R * 0.05, R * v);
    c.lineTo(R * 0.45, R * v * 1.2);
  }
  c.stroke();
  c.restore();
}

export function sketchbook(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = ROOM_LIGHTS.lamp;
  F.cam = Cam.path(t, [[178.09, Cam.at(960, 560, 1.0)], [179.98, Cam.at(960, 552, 1.06)]]);
  F.layer(1, () => {
    const c = F.ctx;
    // the desk under the lamp, its pool of light
    c.fillStyle = css(tone(F, '#8A6040', 0.5));
    c.fillRect(-200, -200, 2320, 1480);
    for (let i = 0; i < 9; i++) {
      c.fillStyle = css(tone(F, '#6E4A30', 0.4), 0.35);
      c.fillRect(-200, 80 + i * 120 + 30 * rnd(i, 3), 2320, 4 + 3 * rnd(i, 4));
    }
    glowAt(c, 1180, 420, 900, emit(F, hex('#FFD9A0')), 0.4, 0.7);
    const x0 = 430;
    const x1 = 1490;
    const y0 = 300;
    const y1 = 800;
    const cx = 960;
    // the cover under the pages
    c.fillStyle = css(F.ink(tone(F, '#3E5E8E', 0.7), 0.25));
    c.fillRect(x0 - 14, y0 - 12, x1 - x0 + 28, y1 - y0 + 26);
    c.fillStyle = css(tone(F, '#3E5E8E', 0.7));
    c.fillRect(x0 - 14, y0 - 14, x1 - x0 + 28, y1 - y0 + 24);
    const paper = tone(F, '#F6F0E0', 0.95);
    // the right page, always lying flat
    c.fillStyle = css(paper);
    c.fillRect(cx, y0, x1 - cx, y1 - y0);
    rightPage(F, cx, y0, x1 - cx, y1 - y0);
    // the left page and cover turning over the spine: its width goes cos(th)
    const u = smooth(clamp((t - I_CLOSE[0]) / (I_CLOSE[1] - I_CLOSE[0])));
    const th = Math.PI * Math.pow(u, 1.3);
    const k = Math.cos(th);
    const lift = Math.sin(th) * 40;
    c.save();
    c.translate(cx, 0);
    c.scale(k, 1);
    if (k > 0) {
      c.fillStyle = css(paper);
      c.fillRect(-(cx - x0), y0 - lift * 0.3, cx - x0, y1 - y0);
      c.translate(-cx, -lift * 0.3);
      leftPage(F, x0, y0, cx - x0, y1 - y0);
      c.fillStyle = css(F.light.shade, 0.35 * (1 - k));
      c.fillRect(x0, y0, cx - x0, y1 - y0);
    } else {
      c.fillStyle = css(tone(F, '#3E5E8E', 0.55 + 0.3 * -k));
      c.fillRect(-(cx - x0) - 14, y0 - 14 - lift * 0.3, cx - x0 + 14, y1 - y0 + 24);
    }
    c.restore();
    // the shade of the spine
    const g = c.createLinearGradient(cx - 40, 0, cx + 40, 0);
    g.addColorStop(0, css(F.light.shade, 0));
    g.addColorStop(0.5, css(F.light.shade, 0.25 * (1 - u)));
    g.addColorStop(1, css(F.light.shade, 0));
    c.fillStyle = g;
    c.fillRect(cx - 40, y0, 80, y1 - y0);
    // his hand: in from the lower right, to the left page's edge, then carrying it over
    const hx = u < 0.5 ? lerp(x0 + 40, cx, u * 2) : lerp(cx, x1 - 60, (u - 0.5) * 2);
    const reach = ramp(t, 178.7, I_CLOSE[0]);
    const hand: Pt = [lerp(1480, hx, reach), lerp(860, 560 - 60 * Math.sin(th), reach)];
    handTop(F, [hand[0] + 30 * ramp(t, 180.0, 180.4), hand[1]], [1650, 1300], 110);
  });
  F.post.vignette = 0.6;
  void s;
}

