/**
 * The city's joys and pains as manga panels on paper (229.75 to 236.416): a helper of a4_city.
 *
 *   229.75  the video call: his phone in his hand, Grandma's face on it far too close (she holds her
 *           new phone, bought with his first pay, right up to her nose), laughing; his small face in
 *           the corner. Joy, colour.
 *   231.97  the rented room at dusk: he leans at the window, the cat on the sill; the city's lights
 *           coming on outside. Joy, colour.
 *   233.08  the rooftop: he and a colleague at the rail (a parapet and a rail), the city at dusk; their
 *           cans clink on 233.64. Joy, colour.
 *   234.19  overtime: his window at midnight, the takeaway gone cold. Pain, screentone; from 235.30 it
 *           grows over the page, its colour coming back, until it is the tower shot's first frame
 *           (236.416), so the cut into the bridge does not show.
 */
import {Cam, Frame} from '../kit/frame';
import {LIGHTS} from '../kit/light';
import {Pt, css, hex, lerp, mix, rnd, smooth, smoother} from '../kit/core';
import {FACES, GRANDMA, SKIN, blendFace, cat, commuter, idle, over, person, talkMouth, wave} from '../kit/people';
import {phone} from '../kit/people/props';
import {Pen} from '../kit/people/paint';
import {Panel, Rect, panels} from '../kit/fx';
import {rentedRoom} from '../kit/sets/interiors_city';
import {ROOM_LIGHTS} from '../kit/sets/interiors';
import {glowAt} from '../kit/sets/paint';
import {skyline} from '../kit/sets/city';
import {sky, world} from '../kit/world';
import type {Clock} from '../film/shots';
import {MAN, MAN_DESK, MAN_M, win} from './_cty_common';
import {overtime} from './_cty_tower';

const T_CALL = 229.75;
const T_ROOM = 231.97;
const T_ROOF = 233.08;
const T_CLINK = 233.64;
const T_OVER = 234.19;
const T_GROW: [number, number] = [235.3, 236.416];

const R_CALL: Rect = [70, 150, 760, 560];
const R_ROOM: Rect = [790, 150, 1850, 560];
const R_ROOF: Rect = [70, 590, 1130, 930];
const R_OVER: Rect = [1160, 590, 1850, 930];
const FULL: Rect = [0, 0, 1920, 1080]; // exactly the frame: the picture at scale 1, as the tower shot draws it

export function panelsShot(F: Frame, s: Clock): void {
  const t = F.t;
  F.light = LIGHTS.indoor;
  F.cam = new Cam();
  const g = smoother((t - T_GROW[0]) / (T_GROW[1] - T_GROW[0]));
  // the page settles toward the tower shot's finish as the last panel takes it over
  F.post.vignette = lerp(0.3, 0.5, g);
  F.post.grain = lerp(0.02, 0.04, g);
  const grow: Rect = [lerp(R_OVER[0], FULL[0], g), lerp(R_OVER[1], FULL[1], g), lerp(R_OVER[2], FULL[2], g), lerp(R_OVER[3], FULL[3], g)];
  const list: Panel[] = [
    {rect: R_CALL, tIn: T_CALL, from: 'left', tilt: -0.008, draw: videoCall},
    {rect: R_ROOM, tIn: T_ROOM, from: 'right', tilt: 0.006, draw: roomWithCat},
    {rect: R_ROOF, tIn: T_ROOF, from: 'bottom', tilt: 0.004, draw: rooftop},
    {rect: grow, tIn: T_OVER, from: 'pop', tone: 1 - g, tilt: -0.006 * (1 - g), border: lerp(5, 0.01, g), draw: overtime},
  ];
  panels(F, list, {paper: 1});
  void s;
}

// ---- the video call --------------------------------------------------------------------------------------
function videoCall(G: Frame): void {
  const t = G.t;
  const c = G.ctx;
  G.light = {...ROOM_LIGHTS.dusk, front: 0.6};
  G.cam = new Cam();
  // his room behind, out of focus: warm dusk, the bulb and the city's lights as soft discs
  const bg = c.createLinearGradient(0, 0, 0, 1080);
  bg.addColorStop(0, css(hex('#5A4A66')));
  bg.addColorStop(0.6, css(hex('#A2708A')));
  bg.addColorStop(1, css(hex('#E2A27E')));
  c.fillStyle = bg;
  c.fillRect(0, 0, 1920, 1080);
  for (let i = 0; i < 16; i++) {
    const x = 200 + 1500 * rnd(i, 1);
    const y = 120 + 820 * rnd(i, 2);
    glowAt(c, x, y, 60 + 90 * rnd(i, 3), rnd(i, 4) < 0.6 ? hex('#FFD49A') : hex('#FFB0A0'), 0.35);
  }
  const p: Pt = [990 + 6 * Math.sin(t * 1.3), 600 + 5 * Math.sin(t * 1.7 + 1)];
  const R = 880;
  const rot = -0.1 + 0.015 * Math.sin(t * 0.9);
  const pw = R * 0.32;
  const ph = R * 0.62;
  const pen = new Pen(G, R * 0.8);
  pen.lw = R * 0.006;
  const skin = pen.tones(SKIN);
  const local = (fn: () => void) => {
    c.save();
    c.translate(p[0], p[1]);
    c.rotate(rot);
    fn();
    c.restore();
  };
  // the palm behind the phone
  local(() => pen.shape((cc, dx, dy) => cc.ellipse(-pw * 0.15 + dx, ph * 1.02 + dy, pw * 1.05, ph * 0.42, 0.25, 0, Math.PI * 2), skin, pw));
  phone(G, p, R, {rot, face: 1, glow: 0.2, screen: (cc, w, h) => grandmaOnScreen(G, cc, w, h)});
  // the thumb along the left edge, the fingertips round the right
  local(() => {
    pen.shape((cc, dx, dy) => {
      cc.save();
      cc.translate(-pw * 0.95 + dx, ph * 0.55 + dy);
      cc.rotate(0.32);
      cc.roundRect(-pw * 0.14, -ph * 0.42, pw * 0.28, ph * 0.5, pw * 0.14);
      cc.restore();
    }, skin, pw * 0.2);
    for (const [k, y] of [[0, 0.02], [1, 0.26], [2, 0.5]] as const) {
      pen.shape((cc, dx, dy) => cc.roundRect(pw * 0.86 + dx, ph * y + dy - pw * 0.1, pw * (0.3 - 0.03 * k), pw * 0.2, pw * 0.1), skin, pw * 0.12);
    }
  });
}

/** Grandma on the phone's screen (local coordinates, w x h): her face far too close, laughing and
 *  talking, a hand waving into the picture now and then; her kitchen behind; his face in the corner. */
function grandmaOnScreen(G: Frame, c: CanvasRenderingContext2D, w: number, h: number): void {
  const t = G.t;
  const wall = c.createLinearGradient(0, 0, 0, h);
  wall.addColorStop(0, css(hex('#F2E2C4')));
  wall.addColorStop(1, css(hex('#D8B890')));
  c.fillStyle = wall;
  c.fillRect(0, 0, w, h);
  // her window onto the yard, a red calendar of marks
  c.fillStyle = css(hex('#9CCB8A'));
  c.fillRect(w * 0.04, h * 0.12, w * 0.3, h * 0.2);
  c.fillStyle = css(hex('#C8403A'));
  c.fillRect(w * 0.72, h * 0.1, w * 0.2, h * 0.16);
  c.fillStyle = css(hex('#F6EEE0'));
  c.fillRect(w * 0.74, h * 0.15, w * 0.16, h * 0.09);
  const u = (t - T_CALL) / 2.6;
  const nod = Math.sin(t * 5.2) * 0.04;
  // she talks and laughs by turns, never stops smiling
  const laugh = Math.min(1, win(t, T_CALL + 0.5, T_CALL + 0.8) * (1 - win(t, T_CALL + 1.9, T_CALL + 2.3)) + win(t, T_CALL + 3.1, T_CALL + 3.4));
  const face = {...blendFace({...FACES.smile, smile: 1, low: 0.45}, FACES.laugh, laugh), talk: 0.7 * (1 - laugh)};
  const hG = w * 3.9;
  const waveW = win(t, T_CALL + 1.1, T_CALL + 1.4);
  person(G, GRANDMA, {x: w * (0.56 - 0.04 * u), y: h * 0.36 + hG * 0.88, h: hG, yaw: -0.12, t, face: {...face, mouth: Math.max(face.mouth, 0.5 * talkMouth(t, 3) * (1 - laugh))},
    pose: over(over(idle(t, 2), {tilt: nod, roll: 0.04 * Math.sin(t * 2.1)}), wave(t, 'small', 'l'), waveW), look: [-0.05, 0.1]});
  // his own small picture in the corner, smiling back
  const iw = w * 0.3;
  const ih = h * 0.22;
  const ix = w * 0.66;
  const iy = h * 0.72;
  c.save();
  c.beginPath();
  c.roundRect(ix, iy, iw, ih, w * 0.03);
  c.fillStyle = css(hex('#7A6A86'));
  c.fill();
  c.clip();
  person(G, MAN, {x: ix + iw * 0.5, y: iy + ih * 0.32 + iw * 2.2, h: iw * 2.6, yaw: 0.05, t, face: FACES.smile, pose: idle(t, 3)});
  c.restore();
  c.strokeStyle = 'rgba(255,255,255,0.8)';
  c.lineWidth = w * 0.008;
  c.beginPath();
  c.roundRect(ix, iy, iw, ih, w * 0.03);
  c.stroke();
}

// ---- the rented room with the cat -------------------------------------------------------------------------
/** Side on at the window of his small room: the city at dusk outside, the cat on the sill, he sits
 *  with his arm along the sill and strokes it; the bulb warm on the wall. */
function roomWithCat(G: Frame): void {
  const t = G.t;
  const c = G.ctx;
  G.light = {...LIGHTS.dusk, front: 0.4};
  G.cam = new Cam();
  world(G, {hor: 700});
  // outside: the dusk sky and the towers coming on
  sky(G);
  G.layer(0.2, () => skyline(G, -2400, 4400, 712, {m: 9, seed: 61, floors: 16, lit: 0.4, kind: 'glass', warm: 0.7, gap: 5}));
  G.layer(0.4, () => skyline(G, -1400, 3400, 730, {m: 15, seed: 62, floors: 9, lit: 0.5, kind: 'grid', warm: 0.7, gap: 7}));
  // the wall with the window cut out of it, warm from the bulb on the left
  const room = ROOM_LIGHTS.dusk;
  const W0: [number, number, number, number] = [470, 240, 1280, 800];
  const wallC = mix(hex('#E4D4BC'), room.key, 0.25);
  const wg = c.createLinearGradient(0, 0, 1920, 0);
  wg.addColorStop(0, css(mix(wallC, hex('#FFE2B0'), 0.3)));
  wg.addColorStop(1, css(mix(wallC, hex('#5A4A66'), 0.45)));
  c.fillStyle = wg;
  c.beginPath();
  c.rect(0, 0, 1920, 1080);
  c.rect(W0[0], W0[1], W0[2] - W0[0], W0[3] - W0[1]);
  c.fill('evenodd');
  // the frame, a mullion, curtains gathered at both sides
  const frame = hex('#F0ECE4');
  c.fillStyle = css(mix(frame, hex('#7A6A86'), 0.25));
  c.fillRect(W0[0] - 18, W0[1] - 18, W0[2] - W0[0] + 36, 18);
  c.fillRect(W0[0] - 18, W0[1], 18, W0[3] - W0[1]);
  c.fillRect(W0[2], W0[1], 18, W0[3] - W0[1]);
  c.fillRect((W0[0] + W0[2]) / 2 - 7, W0[1], 14, W0[3] - W0[1]);
  const curtain = hex('#D8C090');
  for (const [x0, x1, s] of [[W0[0] - 120, W0[0] + 70, 1], [W0[2] - 60, W0[2] + 110, -1]] as const) {
    const cg = c.createLinearGradient(x0, 0, x1, 0);
    for (let k = 0; k <= 6; k++) cg.addColorStop(k / 6, css(mix(curtain, hex('#6A5060'), (k % 2 ? 0.35 : 0.1) + (s < 0 ? 0.2 : 0))));
    c.fillStyle = cg;
    c.beginPath();
    c.moveTo(x0, W0[1] - 30);
    c.lineTo(x1, W0[1] - 30);
    c.quadraticCurveTo(x1 - s * 30, (W0[1] + W0[3]) / 2, x1 + s * 10, W0[3] + 40);
    c.lineTo(x0, W0[3] + 40);
    c.closePath();
    c.fill();
  }
  // the sill: a ledge in the light
  const sillY = W0[3];
  c.fillStyle = css(mix(frame, hex('#FFD8A8'), 0.25));
  c.fillRect(W0[0] - 40, sillY, W0[2] - W0[0] + 80, 22);
  c.fillStyle = css(mix(frame, hex('#5A4A66'), 0.45));
  c.fillRect(W0[0] - 40, sillY + 22, W0[2] - W0[0] + 80, 14);
  // the bulb's warmth on the wall (left, out of the picture)
  glowAt(c, 260, 330, 520, hex('#FFC890'), 0.28);
  G.light = {...room, front: 0.55};
  G.layer(1, () => {
    // the cat sits on the sill, turns its head to him, leans into his hand
    const look = 0.35 + 0.55 * win(t, T_ROOM + 0.8, T_ROOM + 1.2);
    cat(G, {x: 840, y: sillY + 2, h: 250, act: 'sit', facing: 1, look, t});
    // he sits by the window, forearm along the sill, stroking the cat's back
    const m = 520;
    const stroke = Math.sin((t - T_ROOM) * 3.2);
    const hand: Pt = [930 + 40 * stroke, sillY - 150 + 12 * Math.abs(stroke)];
    const rest: Pt = [1100, sillY - 8];
    person(G, MAN_DESK, {x: 1360, y: sillY + 0.52 * m, h: MAN_M * m, yaw: -0.95, t, pose: over(idle(t, 4), {sit: 1, hipH: 0, lean: 0.18, tilt: 0.12, turn: -0.15}),
      face: blendFace(FACES.smile, FACES.peaceful, 0.35), look: [-0.4, 0.15], reach: {l: hand, r: rest, w: 1, z: 0.45}});
  });
}

// ---- the rooftop ------------------------------------------------------------------------------------------
const PAL = commuter(17, 2);

function rooftop(G: Frame): void {
  const t = G.t;
  const c = G.ctx;
  G.light = {...LIGHTS.dusk, front: 0.45};
  G.cam = new Cam();
  world(G, {hor: 770});
  sky(G);
  G.layer(0.2, () => skyline(G, -2600, 4600, 790, {m: 6, seed: 51, floors: 9, lit: 0.35, kind: 'glass', warm: 0.6, gap: 5}));
  G.layer(0.35, () => skyline(G, -1600, 3600, 805, {m: 9, seed: 52, floors: 5, lit: 0.45, kind: 'grid', warm: 0.6, gap: 8}));
  G.layer(1, () => {
    // the rail at chest height: posts, a top bar and a middle bar (the parapet wall is below the crop)
    const m = 400;
    const yR = 800;
    const yG = yR + 1.15 * m;
    const steel = G.tone(hex('#5A5C66'), 1, 0.3);
    c.fillStyle = css(steel);
    for (let x = -120 + 30 * rnd(1, 5); x < 2100; x += 520) c.fillRect(x, yR, 16, 1.15 * m);
    c.fillRect(-100, yR - 6, 2200, 22);
    c.fillRect(-100, yR + 0.42 * m, 2200, 14);
    c.fillStyle = css(mix(steel, hex('#FFC890'), 0.5));
    c.fillRect(-100, yR - 6, 2200, 4);
    // the two of them leaning on it, cans in hand; they turn and clink on the beat, laugh
    const lift = win(t, T_CLINK - 0.35, T_CLINK) * (1 - win(t, T_CLINK + 0.45, T_CLINK + 0.9));
    const laugh = win(t, T_CLINK + 0.05, T_CLINK + 0.3);
    const meet: Pt = [985, yR - 0.32 * m - 0.12 * m * lift];
    const drawOne = (spec: typeof MAN_DESK, x: number, side: 1 | -1, seed: number) => {
      const yaw = Math.PI - side * lerp(0.25, 0.75, lift);
      const pose = over(idle(t, seed), {lean: 0.12, lS: 1.2, rS: 1.2, lE: 1.3, rE: 1.3, turn: side * 0.35 * lift, tilt: -0.05});
      const hand: Pt = [lerp(x + side * 0.28 * m, meet[0] - side * 0.05 * m, lift), lerp(yR - 0.06 * m, meet[1], lift)];
      const rest: Pt = [x - side * 0.26 * m, yR - 0.03 * m];
      const a = person(G, spec, {x, y: yG, h: MAN_M * m, yaw, pose, t, face: blendFace(FACES.smile, FACES.laugh, laugh),
        reach: side > 0 ? {r: hand, l: rest, w: 1, z: 0.5} : {l: hand, r: rest, w: 1, z: 0.5}});
      const hp = a.hands[side > 0 ? 1 : 0];
      canAt(G, hp, 0.13 * m, seed === 1 ? hex('#C83A32') : hex('#7FA8C8'));
    };
    drawOne(MAN_DESK, 700, 1, 1);
    drawOne(PAL, 1270, -1, 2);
    if (t > T_CLINK - 0.02 && t < T_CLINK + 0.2) glowAt(c, meet[0], meet[1], 60, hex('#FFF0D0'), 0.6 * (1 - (t - T_CLINK) / 0.2));
  });
}

/** A drinks can held at p (its height ch), the evening on its rim. */
function canAt(G: Frame, p: Pt, ch: number, col: ReturnType<typeof hex>): void {
  const c = G.ctx;
  const w = ch * 0.55;
  const base = G.tone(col, 1, 0.7);
  c.fillStyle = css(base);
  c.strokeStyle = css(G.ink(base));
  c.lineWidth = Math.max(1.5, ch * 0.03);
  c.beginPath();
  c.roundRect(p[0] - w / 2, p[1] - ch * 0.62, w, ch, w * 0.18);
  c.fill();
  c.stroke();
  c.fillStyle = css(mix(base, hex('#FFE0B0'), 0.6));
  c.fillRect(p[0] - w * 0.3, p[1] - ch * 0.55, w * 0.12, ch * 0.8);
  void smooth;
}
