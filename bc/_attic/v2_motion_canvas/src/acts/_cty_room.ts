/**
 * The rented room at dusk, the second of the city's paper panels (231.97 to 236.4): a helper of
 * _cty_panels. His small room in perspective from just inside the door, the window in the back
 * wall onto the city at dusk (the towers' lights coming on): a narrow bed along the right wall, a
 * desk along the left with the laptop open, an instant-noodle cup with its chopsticks and the lamp
 * lit warm against the cool window, the clothes rack in the corner with his work shirts and his
 * badge hung up, a plant on the deep sill. He sits on the end of the bed by the window and the cat
 * on the sill leans its head into his hand. Joy, colour: the warm lamp, the pink sky.
 *
 * The panel is cover-fitted (the frame's band y 168 .. 912 shows), so the picture is laid out in it.
 */
import {Cam, Frame} from '../kit/frame';
import {Pt, RGB, TAU, clamp, css, hex, lerp, mix, rnd, shade} from '../kit/core';
import {FACES, badge, blendFace, cat, over, person, sitPose} from '../kit/people';
import {ROOM_LIGHTS} from '../kit/sets/interiors';
import {C, SCREEN, WARM, emit, glowAt} from '../kit/sets/paint';
import {Persp, V3} from '../kit/sets/persp';
import {Room} from '../kit/sets/room';
import {MAN, MAN_M, win, yawIn} from './_cty_common';

const T_ROOM = 231.97;
const RW = 3.2;
const RH = 2.6;
const RD = 3.3;
const WIN = {u0: 0.8, u1: 2.25, v0: 0.72, v1: 2.15};
const SILL = 0.3; // the sill's depth into the room (m)
const CAT: V3 = [1.92, WIN.v0, RD - 0.2];
const SEAT: V3 = [2.46, 0.47, RD - 0.5]; // his hip on the end of the bed
const LAMP: V3 = [0.2, 1.16, 1.86]; // the desk lamp's bulb
/** At home: the work shirt, the lanyard off (it hangs on the rack) and no bag. */
const MAN_HOME = {...MAN, outfit: {...MAN.outfit, back: null, neck: null}};

export function roomWithCat(G: Frame): void {
  const t = G.t;
  const c = G.ctx;
  G.light = {...ROOM_LIGHTS.dusk, front: 0.55};
  G.cam = new Cam();
  const P = new Persp({x: 960, y: 548, f: 860, eye: [1.42, 1.22, 0.42], yaw: 0.07, pitch: -0.07});
  const R = new Room(G, P, {w: RW, h: RH, d: RD, key: [0.1, 0.45, 1], lamp: 0.8, fall: 0.12});
  R.shell({floor: C('#A8845E'), wall: C('#E8DCC8'), ceil: C('#EEE6D8'), skirt: C('#8A7058')});
  // the floorboards along the room
  const boards: Array<[V3, V3]> = [];
  for (let x = 0.16; x < RW; x += 0.16) boards.push([[x, 0.001, 0], [x, 0.001, RD]]);
  R.lines(boards, css(shade(R.col(C('#A8845E'), [0, 1, 0]), -0.16), 0.35), Math.max(0.7, 0.006 * R.s([1.5, 0, 2])));
  // on the walls: a calendar over the desk, a postcard from home by the window
  R.poster('left', 2.15, 1.55, 0.36, 0.48, 21, C('#F4F0E4'));
  R.poster('back', 2.62, 1.62, 0.2, 0.14, 7, C('#9CC88A'));
  R.window('back', WIN.u0, WIN.u1, WIN.v0, WIN.v1, {bars: [0.5], rails: [], depth: 0.18, sill: false, frame: C('#ECE8E0'),
    outside: (bb) => duskCity(G, bb, t), curtain: {col: C('#E0C48E'), l: 0.1, r: 0.13}, sun: [0.12, 0.4, 1],
    sunCol: C('#F6A88A'), sunA: 0.16, glass: 0.2});
  // the deep sill, a plant at its left end
  R.box([WIN.u0 - 0.08, WIN.v0 - 0.05, RD - SILL], [WIN.u1 + 0.08, WIN.v0, RD], C('#EFE8DA'), C('#F4EEE2'));
  R.add([WIN.u0 + 0.12, WIN.v0 + 0.1, RD - 0.15], () => plant(G, R, [WIN.u0 + 0.14, WIN.v0, RD - 0.14]));
  rug(R);
  // the cat on the sill, turning to him and leaning its head into his hand; then him
  const reach = win(t, T_ROOM + 0.35, T_ROOM + 0.9);
  const lean = win(t, T_ROOM + 0.8, T_ROOM + 1.5) * (0.85 + 0.15 * Math.sin((t - T_ROOM) * 2.6));
  const head = catHead(R, lean);
  R.add(CAT, () => catLeaning(G, R, t, lean));
  R.add([0.3, 0.75, 2.2], () => desk(G, R, t));
  R.add([0.42, 1.0, RD - 0.2], () => rack(G, R));
  R.add([2.7, 0.4, 2.2], () => {
    bed(G, R);
    const hip = R.pt(SEAT);
    const s = R.s(SEAT);
    const scratch = Math.sin((t - T_ROOM) * 5.2);
    const at: Pt = [head[0] + s * (0.06 + 0.012 * scratch), head[1] + s * (0.05 + 0.012 * scratch)];
    const rest = R.pt([SEAT[0] - 0.12, 0.5, SEAT[2] - 0.15]);
    const hand: Pt = [lerp(rest[0] - s * 0.1, at[0], reach), lerp(rest[1], at[1], reach)];
    const yaw = yawIn(P, SEAT, -0.93, -0.36);
    person(G, MAN_HOME, {x: hip[0], y: hip[1], h: MAN_M * s, yaw, t,
      pose: over(sitPose(t, 4), {lean: 0.2 + 0.12 * reach, tilt: 0.12, turn: -0.05}),
      face: blendFace(FACES.smile, FACES.peaceful, 0.3 + 0.3 * lean), look: [-0.5, 0.25],
      reach: {l: hand, r: rest, w: 1, z: 0.4}});
  });
  R.flush();
  // the lamp's warmth on the desk and the wall, the laptop's cool light
  const lp = R.pt(LAMP);
  const ls = R.s(LAMP);
  glowAt(c, lp[0], lp[1], 0.9 * ls, emit(G, WARM), 0.38);
  glowAt(c, lp[0], lp[1], 2.4 * ls, emit(G, WARM), 0.12);
  const pool = R.pt([0.32, 0.75, 1.95]);
  glowAt(c, pool[0], pool[1], 0.55 * ls, emit(G, WARM), 0.3, 0.45);
}

/** The city at dusk through the glass (the window's bbox bb, clipped): the sky from violet to peach,
 *  the low sun's glow, two ranks of towers and their windows coming on one by one. */
function duskCity(G: Frame, bb: [number, number, number, number], t: number): void {
  const c = G.ctx;
  const [x0, y0, x1, y1] = bb;
  const w = x1 - x0;
  const h = y1 - y0;
  const g = c.createLinearGradient(0, y0, 0, y1);
  g.addColorStop(0, css(hex('#3E3C76')));
  g.addColorStop(0.42, css(hex('#86689C')));
  g.addColorStop(0.78, css(hex('#E49A88')));
  g.addColorStop(1, css(hex('#F4C49A')));
  c.fillStyle = g;
  c.fillRect(x0, y0, w, h);
  glowAt(c, x0 + w * 0.68, y1 - h * 0.1, w * 0.55, hex('#FFC890'), 0.4, 0.55);
  const on = clamp((t - T_ROOM) / 4);
  for (const [k, n, top, bot, col] of [[0, 11, 0.38, 0.72, '#7C6A94'], [1, 7, 0.55, 0.9, '#4A4470']] as const) {
    for (let i = 0; i < n; i++) {
      const bx = x0 + w * ((i + 0.15 * rnd(i, k + 3)) / n) - w * 0.04;
      const bw = (w / n) * (0.7 + 0.35 * rnd(i, k + 4));
      const by = y0 + h * lerp(top, bot, rnd(i, k + 5));
      c.fillStyle = css(hex(col));
      c.fillRect(bx, by, bw, y1 - by);
      if (k === 1 && rnd(i, 9) < 0.3) c.fillRect(bx + bw * 0.4, by - h * 0.06, bw * 0.08, h * 0.06);
      const gw = Math.max(2, w * 0.012);
      const gh = Math.max(2, w * 0.014);
      for (let yy = by + gh * 1.5; yy < y1 - gh; yy += gh * 2.4) {
        for (let xx = bx + gw; xx < bx + bw - gw * 1.5; xx += gw * 2.2) {
          const id = Math.round(xx * 7 + yy * 13);
          const r = rnd(id, k + 6);
          if (r > 0.22 + 0.2 * on) continue;
          c.fillStyle = css(rnd(id, k + 7) < 0.7 ? hex('#FFD9A0') : hex('#DDE8F4'), k === 0 ? 0.6 : 0.85);
          c.fillRect(xx, yy, gw, gh);
        }
      }
    }
  }
}

const CAT_H = 0.4; // the cat's sitting height (m)
const catLean = (lean: number) => 0.13 * lean; // radians it tips toward him about its paws

/** The cat sitting on the sill, facing him: its head turns to him and it leans into his hand (lean
 *  0..1 tips it toward him about its paws). */
function catLeaning(G: Frame, R: Room, t: number, lean: number): void {
  const c = G.ctx;
  const p = R.pt(CAT);
  c.save();
  c.translate(p[0], p[1]);
  c.rotate(catLean(lean));
  c.translate(-p[0], -p[1]);
  cat(G, {x: p[0], y: p[1], h: CAT_H * R.s(CAT), act: 'sit', facing: 1, look: 0.25 + 0.5 * lean, t});
  c.restore();
}

/** Where the top of the leaning cat's head is (the kit's sitting cat has it 80 of 100 units up). */
function catHead(R: Room, lean: number): Pt {
  const p = R.pt(CAT);
  const hy = -0.8 * CAT_H * R.s(CAT);
  const a = catLean(lean);
  return [p[0] - hy * Math.sin(a), p[1] + hy * Math.cos(a)];
}

/** A small plant in a terracotta pot standing at room point b. */
function plant(G: Frame, R: Room, b: V3): void {
  const c = G.ctx;
  const p = R.pt(b);
  const s = R.s(b);
  const pot = R.col(C('#B8643E'), [0, 0, -1], b);
  c.fillStyle = css(pot);
  c.beginPath();
  c.moveTo(p[0] - 0.055 * s, p[1]);
  c.lineTo(p[0] + 0.055 * s, p[1]);
  c.lineTo(p[0] + 0.07 * s, p[1] - 0.11 * s);
  c.lineTo(p[0] - 0.07 * s, p[1] - 0.11 * s);
  c.closePath();
  c.fill();
  c.fillStyle = css(shade(pot, 0.08));
  c.fillRect(p[0] - 0.075 * s, p[1] - 0.13 * s, 0.15 * s, 0.025 * s);
  for (let j = 0; j < 9; j++) {
    const a = -Math.PI / 2 + (j / 8 - 0.5) * 2.4 + 0.15 * (rnd(j, 51) - 0.5);
    const L = (0.13 + 0.09 * rnd(j, 52)) * s;
    c.fillStyle = css(R.col(mix(C('#5E8F4A'), C('#3E6A3A'), rnd(j, 53)), [0, 0, -1], b));
    c.beginPath();
    c.ellipse(p[0] + Math.cos(a) * L * 0.5, p[1] - 0.13 * s + Math.sin(a) * L * 0.5, L * 0.5, L * 0.17, a, 0, TAU);
    c.fill();
  }
}

/** A woven rug between the desk and the bed: an oval with a border. */
function rug(R: Room): void {
  const ring = (rx: number, rz: number): V3[] => {
    const out: V3[] = [];
    for (let k = 0; k < 28; k++) {
      const a = (k / 28) * TAU;
      out.push([1.45 + rx * Math.cos(a), 0.003, 2.05 + rz * Math.sin(a)]);
    }
    return out;
  };
  R.poly(ring(0.78, 0.62), R.S(C('#B05A48'), [0, 1, 0], [1.45, 0, 2.05]));
  R.poly(ring(0.68, 0.52), R.S(C('#E2C89A'), [0, 1, 0], [1.45, 0, 2.05]));
  R.poly(ring(0.5, 0.36), R.S(C('#5E8A8C'), [0, 1, 0], [1.45, 0, 2.05]));
}

/** The desk along the left wall: the laptop open (its screen toward the room), the noodle cup with
 *  its chopsticks across, a mug, books, and the lamp bent over it all. */
function desk(G: Frame, R: Room, t: number): void {
  const c = G.ctx;
  const top = 0.74;
  const wood = C('#C89E6E');
  R.box([0.62, 0, 1.58], [0.66, top - 0.03, 1.62], C('#7A6A5A'));
  R.box([0.62, 0, 2.78], [0.66, top - 0.03, 2.82], C('#7A6A5A'));
  R.box([0.02, top - 0.4, 2.3], [0.6, top - 0.03, 2.8], shade(wood, -0.06));
  R.box([0.0, top - 0.03, 1.55], [0.67, top, 2.85], shade(wood, -0.08), wood);
  // books, a mug
  const books = ['#3E5A8C', '#C8503E', '#E2C060'];
  books.forEach((col, k) => R.box([0.08, top + k * 0.035, 1.62 + 0.01 * k], [0.34 - 0.02 * k, top + (k + 1) * 0.035, 1.84 - 0.01 * k],
    C(col), mix(C(col), C('#F4EEE2'), 0.6)));
  cup(G, R, [0.5, top, 2.62], 0.04, 0.09, C('#ECE8DE'), null);
  // the laptop: its base on the desk, its screen raised toward the wall, the page lit
  const lx0 = 0.12;
  const lx1 = 0.4;
  const lz0 = 2.0;
  const lz1 = 2.36;
  R.box([lx0, top, lz0], [lx1, top + 0.018, lz1], C('#9AA0A8'), C('#B4BAC2'));
  const sc: V3[] = [[lx0, top + 0.018, lz0], [lx0, top + 0.018, lz1], [lx0 - 0.07, top + 0.24, lz1], [lx0 - 0.07, top + 0.24, lz0]];
  R.poly(sc, css(R.col(C('#2A2E36'), [1, 0, 0])));
  const inset = (p: V3, q: V3, k: number): V3 => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k];
  const m0 = inset(sc[0], sc[2], 0.06);
  const m2 = inset(sc[2], sc[0], 0.06);
  const glow = emit(G, mix(SCREEN, C('#E8F0FA'), 0.2));
  R.poly([m0, [m0[0], m0[1], m2[2]], m2, [m2[0], m2[1], m0[2]]], css(glow));
  const doc: Array<[V3, V3]> = [];
  for (let k = 0; k < 5; k++) {
    const u = 0.2 + 0.13 * k;
    const p0 = inset(m2, m0, u);
    doc.push([[p0[0] + 0.002, p0[1], lz0 + 0.05], [p0[0] + 0.002, p0[1], lz0 + 0.05 + (0.12 + 0.14 * rnd(k, 61))]]);
  }
  R.lines(doc, css(C('#6A88AA'), 0.7), Math.max(1, 0.008 * R.s([lx0, top, lz0])));
  const sp = R.pt([lx0 + 0.02, top + 0.14, (lz0 + lz1) / 2]);
  glowAt(c, sp[0], sp[1], 0.5 * R.s([lx0, top, lz0]), emit(G, SCREEN), 0.25);
  // the noodle cup, eaten, the chopsticks across its top
  cup(G, R, [0.47, top, 1.74], 0.055, 0.1, C('#F2EEE4'), C('#C8352B'));
  const a = R.pt([0.35, top + 0.105, 1.68]);
  const b = R.pt([0.62, top + 0.1, 1.82]);
  c.strokeStyle = css(R.col(C('#D8B888'), [0, 1, 0]));
  c.lineCap = 'round';
  c.lineWidth = Math.max(1, 0.008 * R.s([0.47, top, 1.74]));
  c.beginPath();
  c.moveTo(a[0], a[1]);
  c.lineTo(b[0], b[1]);
  c.moveTo(a[0] + 2, a[1] + 3);
  c.lineTo(b[0] + 3, b[1] + 1);
  c.stroke();
  // the lamp: a base, a bent arm, a cone shade bent over the books
  const base = R.pt([0.1, top, 1.9]);
  const elbow = R.pt([0.08, top + 0.36, 1.95]);
  const head = R.pt(LAMP);
  const s = R.s(LAMP);
  c.fillStyle = css(R.col(C('#3E6A5A'), [0, 1, 0]));
  c.beginPath();
  c.ellipse(base[0], base[1], 0.07 * s, 0.022 * s, 0, 0, TAU);
  c.fill();
  c.strokeStyle = css(R.col(C('#3E6A5A'), [1, 0, 0]));
  c.lineWidth = Math.max(1.5, 0.014 * s);
  c.beginPath();
  c.moveTo(base[0], base[1]);
  c.lineTo(elbow[0], elbow[1]);
  c.lineTo(head[0], head[1] - 0.03 * s);
  c.stroke();
  c.fillStyle = css(R.col(C('#3E6A5A'), [1, 0, 0]));
  c.beginPath();
  c.moveTo(head[0] - 0.05 * s, head[1] - 0.06 * s);
  c.lineTo(head[0] + 0.03 * s, head[1] - 0.07 * s);
  c.lineTo(head[0] + 0.1 * s, head[1] + 0.02 * s);
  c.lineTo(head[0] - 0.06 * s, head[1] + 0.04 * s);
  c.closePath();
  c.fill();
  c.fillStyle = css(mix(emit(G, WARM), [1, 1, 1], 0.6));
  c.beginPath();
  c.ellipse(head[0] + 0.02 * s, head[1] + 0.03 * s, 0.075 * s, 0.018 * s, -0.12, 0, TAU);
  c.fill();
  void t;
}

/** A cup standing on room point b (radius r, height hgt), a band of colour round it if given. */
function cup(G: Frame, R: Room, b: V3, r: number, hgt: number, col: RGB, band: RGB | null): void {
  const c = G.ctx;
  const p0 = R.pt(b);
  const p1 = R.pt([b[0], b[1] + hgt, b[2]]);
  const s = R.s(b);
  const rb = r * 0.82 * s;
  const rt = r * s;
  const ey = 0.32;
  c.fillStyle = css(R.col(col, [1, 0, 0], b));
  c.beginPath();
  c.ellipse(p0[0], p0[1], rb, rb * ey, 0, 0, Math.PI);
  c.lineTo(p1[0] - rt, p1[1]);
  c.ellipse(p1[0], p1[1], rt, rt * ey, 0, Math.PI, 0, true);
  c.closePath();
  c.fill();
  if (band) {
    c.fillStyle = css(R.col(band, [1, 0, 0], b));
    const y = lerp(p0[1], p1[1], 0.55);
    const w = lerp(rb, rt, 0.55);
    c.fillRect(p0[0] - w, y - 0.012 * s, 2 * w, 0.03 * s);
  }
  c.fillStyle = css(shade(R.col(col, [0, 1, 0], b), -0.1));
  c.beginPath();
  c.ellipse(p1[0], p1[1], rt, rt * ey, 0, 0, TAU);
  c.fill();
}

/** The clothes rack in the back left corner: two uprights and a rail, his shirts on hangers, the
 *  grey hoodie, and his badge on its lanyard hung over the end. */
function rack(G: Frame, R: Room): void {
  const c = G.ctx;
  const z = RD - 0.2;
  const steel = C('#8A8E96');
  for (const x of [0.1, 0.72]) {
    R.box([x - 0.012, 0, z - 0.012], [x + 0.012, 1.62, z + 0.012], steel);
    R.box([x - 0.012, 0, z - 0.2], [x + 0.012, 0.03, z + 0.2], steel);
  }
  R.box([0.09, 1.6, z - 0.012], [0.73, 1.625, z + 0.012], steel);
  const clothes: Array<[number, string, number]> = [[0.2, '#8E9298', 1], [0.36, '#A9C8E6', 0], [0.5, '#EEEDE6', 0], [0.62, '#A9C8E6', 0]];
  for (const [x, col, hood] of clothes) {
    const top = R.pt([x, 1.6, z]);
    const s = R.s([x, 1.6, z]);
    hanging(G, top, s, R.col(C(col), [0, 0, -1], [x, 1.2, z]), hood > 0);
  }
  const hook = R.pt([0.7, 1.58, z - 0.02]);
  const s = R.s([0.7, 1.58, z]);
  c.strokeStyle = css(R.col(C('#2F6FB0'), [0, 0, -1]));
  c.lineWidth = Math.max(1, 0.01 * s);
  c.beginPath();
  c.moveTo(hook[0] - 0.03 * s, hook[1]);
  c.quadraticCurveTo(hook[0] - 0.02 * s, hook[1] + 0.32 * s, hook[0] + 0.01 * s, hook[1] + 0.36 * s);
  c.quadraticCurveTo(hook[0] + 0.03 * s, hook[1] + 0.3 * s, hook[0] + 0.035 * s, hook[1]);
  c.stroke();
  badge(G, [hook[0] + 0.01 * s, hook[1] + 0.42 * s], 0.13 * s, 0.08);
}

/** A garment on a hanger from the rail point top (s units per metre): a shirt, or a hoodie. */
function hanging(G: Frame, top: Pt, s: number, col: RGB, hoodie: boolean): void {
  const c = G.ctx;
  const [x, y] = top;
  const ink = css(G.ink(col));
  c.strokeStyle = css(mix(col, [0.2, 0.2, 0.25], 0.6));
  c.lineWidth = Math.max(1, 0.008 * s);
  c.beginPath();
  c.arc(x, y + 0.02 * s, 0.02 * s, Math.PI, 0.2 * Math.PI);
  c.stroke();
  const w = (hoodie ? 0.23 : 0.2) * s;
  const L = (hoodie ? 0.62 : 0.7) * s;
  const yt = y + 0.05 * s;
  c.fillStyle = css(col);
  c.strokeStyle = ink;
  c.lineWidth = Math.max(1, 0.006 * s);
  c.beginPath();
  c.moveTo(x - 0.05 * s, yt - 0.01 * s);
  c.lineTo(x - w, yt + 0.06 * s);
  c.lineTo(x - w - 0.03 * s, yt + 0.48 * s);
  c.lineTo(x - w + 0.04 * s, yt + 0.49 * s);
  c.lineTo(x - w * 0.86, yt + 0.2 * s);
  c.lineTo(x - w * 0.88, yt + L);
  c.quadraticCurveTo(x, yt + L + 0.03 * s, x + w * 0.88, yt + L);
  c.lineTo(x + w * 0.86, yt + 0.2 * s);
  c.lineTo(x + w - 0.04 * s, yt + 0.49 * s);
  c.lineTo(x + w + 0.03 * s, yt + 0.48 * s);
  c.lineTo(x + w, yt + 0.06 * s);
  c.lineTo(x + 0.05 * s, yt - 0.01 * s);
  c.closePath();
  c.fill();
  c.stroke();
  // the shade side, the collar or the hood, the placket and its buttons
  c.save();
  c.clip();
  c.fillStyle = css(shade(col, -0.12));
  c.fillRect(x + w * 0.25, yt - 0.05 * s, w, L + 0.1 * s);
  c.restore();
  if (hoodie) {
    c.fillStyle = css(shade(col, -0.06));
    c.beginPath();
    c.ellipse(x, yt + 0.06 * s, 0.09 * s, 0.07 * s, 0, 0, TAU);
    c.fill();
    c.strokeStyle = css(mix(col, [1, 1, 1], 0.5));
    c.beginPath();
    c.moveTo(x - 0.03 * s, yt + 0.12 * s);
    c.lineTo(x - 0.035 * s, yt + 0.26 * s);
    c.moveTo(x + 0.03 * s, yt + 0.12 * s);
    c.lineTo(x + 0.035 * s, yt + 0.26 * s);
    c.stroke();
  } else {
    c.fillStyle = css(mix(col, [1, 1, 1], 0.35));
    c.beginPath();
    c.moveTo(x - 0.06 * s, yt - 0.005 * s);
    c.lineTo(x, yt + 0.06 * s);
    c.lineTo(x + 0.06 * s, yt - 0.005 * s);
    c.lineTo(x, yt + 0.025 * s);
    c.closePath();
    c.fill();
    c.strokeStyle = ink;
    c.beginPath();
    c.moveTo(x, yt + 0.06 * s);
    c.lineTo(x, yt + L);
    c.stroke();
    c.fillStyle = ink;
    for (let k = 0; k < 5; k++) {
      c.beginPath();
      c.arc(x + 0.012 * s, yt + (0.12 + 0.12 * k) * s, 0.006 * s, 0, TAU);
      c.fill();
    }
  }
}

/** A gradient between two room points, from colour a to colour b. */
function P3grad(R: Room, p: V3, q: V3, a: RGB, b: RGB): CanvasGradient {
  return R.P.grad(R.c, p, q, [[0, css(a)], [1, css(b)]]);
}

/** The narrow bed along the right wall, its head under the window: the frame and the headboard, the
 *  mattress, a pillow, the quilt thrown back in soft folds. */
function bed(G: Frame, R: Room): void {
  const c = G.ctx;
  const wood = C('#9A7452');
  const x0 = 2.3;
  const x1 = RW - 0.01;
  const z0 = 1.0;
  const z1 = RD - 0.02;
  R.box([x0, 0.06, z0], [x1, 0.3, z1], wood, shade(wood, 0.06));
  R.box([x0, 0, z0], [x0 + 0.05, 0.06, z0 + 0.05], shade(wood, -0.15));
  R.box([x0, 0.3, z1 - 0.06], [x1, 0.9, z1], wood, shade(wood, 0.1));
  R.box([x0 + 0.02, 0.3, z0 + 0.02], [x1 - 0.01, 0.46, z1 - 0.06], C('#EEE8DC'), C('#F4F0E6'));
  // the pillow: a soft lump
  const pc: V3 = [2.78, 0.5, z1 - 0.22];
  const pts: Pt[] = [];
  for (let k = 0; k < 20; k++) {
    const a = (k / 20) * TAU;
    const p = R.pt([pc[0] + 0.33 * Math.cos(a), pc[1] + 0.05 + 0.05 * Math.sin(a), pc[2] + 0.13 * Math.sin(a)]);
    pts.push(p);
  }
  c.fillStyle = css(R.col(C('#F6F2EA'), [0, 1, -0.4], pc));
  c.beginPath();
  pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])));
  c.closePath();
  c.fill();
  // the quilt from the foot to the middle, thrown back on itself, hanging over the side edge
  const quilt = C('#CFA25E');
  const lip = (z: number) => 0.46 + 0.05 + 0.02 * Math.sin(z * 9);
  const topS: V3[] = [];
  for (let k = 0; k <= 12; k++) {
    const z = lerp(z0 + 0.03, 2.35, k / 12);
    topS.push([x0 - 0.04, lip(z), z]);
  }
  for (let k = 12; k >= 0; k--) {
    const z = lerp(z0 + 0.03, 2.35, k / 12);
    topS.push([x1 - 0.02, lip(z) + 0.01, z]);
  }
  R.poly(topS, P3grad(R, [2.75, 0.5, 1.1], [2.75, 0.5, 2.35], R.col(quilt, [0, 1, 0], [2.7, 0.5, 1.2]),
    R.col(shade(quilt, 0.06), [0, 1, 0], [2.7, 0.5, 2.3])));
  const side: V3[] = [];
  for (let k = 0; k <= 12; k++) {
    const z = lerp(z0 + 0.03, 2.35, k / 12);
    side.push([x0 - 0.04, lip(z), z]);
  }
  for (let k = 12; k >= 0; k--) {
    const z = lerp(z0 + 0.03, 2.35, k / 12);
    side.push([x0 - 0.06, 0.2 + 0.04 * Math.sin(z * 13), z]);
  }
  R.poly(side, R.S(shade(quilt, -0.08), [-1, 0, 0], [x0, 0.35, 1.7]));
  // the turned-back fold, its pale lining up
  const fold: V3[] = [[x0 - 0.04, lip(2.35), 2.35], [x1 - 0.02, lip(2.35) + 0.01, 2.35], [x1 - 0.02, 0.56, 2.08], [x0 - 0.03, 0.57, 2.1]];
  R.poly(fold, R.S(C('#F2E4C4'), [0, 1, 0.3], [2.7, 0.55, 2.2]));
  // soft folds: shallow curves across it, a shade darker
  c.strokeStyle = css(R.col(shade(quilt, -0.12), [0, 1, 0], [2.7, 0.5, 1.7]), 0.7);
  c.lineCap = 'round';
  c.lineWidth = Math.max(1, 0.01 * R.s([2.7, 0.5, 1.7]));
  c.beginPath();
  for (let k = 1; k < 4; k++) {
    const z = lerp(z0 + 0.1, 2.15, k / 4);
    const a = R.pt([x0 + 0.02, lip(z) + 0.003, z]);
    const m = R.pt([(x0 + x1) / 2, lip(z) + 0.01, z + 0.12 * (k % 2 ? 1 : -1)]);
    const b = R.pt([x1 - 0.04, lip(z) + 0.012, z + 0.05]);
    c.moveTo(a[0], a[1]);
    c.quadraticCurveTo(m[0], m[1], b[0], b[1]);
  }
  c.stroke();
}
