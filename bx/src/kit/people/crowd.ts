/**
 * Crowds: generators of commuters and of uniformed students, each member a small Spec varied by a
 * hash of its index (height, build, hair, skin, coat or shirt, bag), and crowd() to draw many at once
 * with the cheap analytic walk (motion.walkCycle). Below 40 screen px person() draws a silhouette.
 *
 *   crowd(F, {n: 60, kind: 'commuter', y: 900, x0: 0, x1: 1920, h: 300, t: F.t, speed: 120, seed: 3})
 *   const s = commuter(17); person(F, s, {...})          // one member on its own
 *
 * Placement is never a row: members are scattered in clusters through the depth band given by
 * rows * rowGap (each placed by its own hash; further back is smaller, higher and hazier), sorted
 * back to front. Commuters are tired grown-ups: a stoop, heads down, about half looking at a phone
 * (the screen lit), some with a shoulder bag or a laptop backpack; walkers vary in speed.
 */
import type {Frame} from '../frame';
import {Pt, RGB, clamp, css, hex, lerp, mix, rnd} from '../core';
import {FACES} from './face';
import {Spec, person} from './figure';
import {HairStyle} from './head';
import {exercise, idle} from './actions';
import {walkCycle} from './motion';
import {Pose, over} from './rig';
import type {View} from './rig';
import {SKIN} from './cast';

const pick = <T>(a: ReadonlyArray<T>, r: number): T => a[Math.floor(r * a.length) % a.length];
const SKINS = ['#F8DAC2', '#F2CCAA', '#EAC09C', '#F6D4BA', '#E4B48E'].map(hex);
const HAIRS = ['#2E2426', '#3A2C2A', '#4A3630', '#262226', '#5A4232', '#7A7276', '#2A2830'].map(hex);
const COATS = ['#3A3F4C', '#4A4E58', '#2E3440', '#5E5A52', '#6E665A', '#3E4A5A', '#584C4E', '#7A7A7E'].map(hex);
const SHIRTS = ['#E9EDF2', '#C8D6E6', '#D9D2C4', '#B9C6CF', '#EDE6DA', '#9FB3C8', '#C4B9C9', '#D8C9B0'].map(hex);
const TROUSERS = ['#2E3340', '#3A3F4C', '#4A4E58', '#2A2F3A', '#55504A', '#3E3A40'].map(hex);
const BAGS = ['#2E2A2C', '#4A3A30', '#3A4250', '#5A4A3E'].map(hex);

/** Commuter number i: a grown-up in office clothes in greys, blues and browns. */
export function commuter(i: number, seed = 0): Spec {
  const r = (k: number) => rnd(i, seed * 31 + k);
  const woman = r(1) < 0.45;
  const style: HairStyle = woman ? pick(['bob', 'ponytail', 'short', 'bun'] as const, r(2)) :
    pick(['man', 'neat', 'short', 'buzz', 'swept', 'tousled'] as const, r(2));
  const coat = r(3) < 0.6;
  const tall = r(5);
  return {
    name: 'commuter' + i, heads: lerp(5.3, 6.2, r(4)), h: lerp(320, 395, tall) * (woman ? 0.94 : 1),
    build: lerp(0.88, 1.22, r(6)), seed: 100 + i,
    head: {skin: pick(SKINS, r(7)), hair: pick(HAIRS, r(8)), style, eye: 0.68, glasses: r(9) < 0.3 ? hex('#2A2A30') : null,
      lashes: woman, seed: 100 + i, jaw: lerp(0.4, 0.9, r(18))},
    outfit: {top: coat ? (r(17) < 0.3 ? 'coat' : 'jacket') : 'shirt', topCol: coat ? pick(COATS, r(10)) : pick(SHIRTS, r(10)),
      sleeve: coat ? 'long' : r(11) < 0.5 ? 'rolled' : 'long', bottom: woman && r(12) < 0.4 ? 'skirt' : 'pants',
      bottomCol: pick(TROUSERS, r(13)), shoes: 'shoe', shoeCol: hex('#2A2624'),
      back: r(14) < 0.3 ? 'laptop' : null, backCol: pick(BAGS, r(15)), neck: r(16) < 0.18 ? 'lanyard' : null},
  };
}

/** Student number i in the school tracksuit, ages about 13 to 18. */
export function student(i: number, seed = 0): Spec {
  const r = (k: number) => rnd(i, seed * 37 + k);
  const girl = r(1) < 0.5;
  const age = lerp(13, 18, r(2));
  const heads = lerp(3.9, 4.7, (age - 13) / 5);
  const style: HairStyle = girl ? pick(['ponytail', 'bob', 'short'] as const, r(3)) :
    pick(['short', 'buzz', 'boy', 'man', 'tousled'] as const, r(3));
  return {
    name: 'student' + i, heads, h: lerp(300, 360, (age - 13) / 5) * lerp(0.94, 1.06, r(4)), build: lerp(0.9, 1.14, r(5)),
    seed: 200 + i,
    head: {skin: pick(SKINS, r(6)), hair: pick(HAIRS.slice(0, 5), r(7)), style, eye: 0.85, lashes: girl,
      glasses: r(8) < 0.4 ? hex('#26262C') : null, blush: 0.2, seed: 200 + i},
    outfit: {top: 'track', topCol: hex('#F4F5F7'), top2: hex('#2F5FAE'), sleeve: 'long', bottom: 'track',
      bottomCol: hex('#2F5FAE'), bottom2: hex('#F4F5F7'), shoes: 'sneaker', shoeCol: hex('#F2F2EE')},
  };
}

export interface CrowdOpts {
  n: number;
  kind: 'commuter' | 'student';
  y: number; // ground line of the front of the crowd
  x0: number;
  x1: number;
  h?: number; // height of a front figure (they vary around it)
  rows?: number; // the depth band, in rows (further back smaller and higher)
  rowGap?: number; // y step per row (screen up)
  t?: number;
  speed?: number; // 0 stands; + right, - left; members vary around it
  mixDir?: number; // share of members walking the other way 0..1
  view?: View; // standing crowds: 'front' | 'back' ...
  act?: 'stand' | 'walk' | 'exercise';
  seed?: number;
  fade?: RGB; // pull toward this colour with depth (haze), optional
  wrap?: boolean; // walkers wrap round inside [x0, x1]
  /** Exercise blocks keep their grid (students in ranks); default false: scattered. */
  ranks?: boolean;
  /** Share of commuters looking at a phone (default 0.5). */
  phones?: number;
}

interface Member {i: number; x: number; d: number}

/** Where member i stands: a clustered scatter in x and in depth 0..1 (0 front). */
function place(o: CrowdOpts, i: number, seed: number): Member {
  const rows = o.rows ?? 1;
  const span = o.x1 - o.x0;
  if (o.ranks || o.act === 'exercise') {
    const per = Math.ceil(o.n / rows);
    const row = Math.floor(i / per);
    const j = i % per;
    const jit = (rnd(i, seed + 950) - 0.5) * 0.18;
    return {i, x: o.x0 + ((j + 0.5 + jit) / per) * span, d: rows > 1 ? row / (rows - 1) : 0};
  }
  // clusters: a hashed cluster centre, members spread round it; plus loners
  const nc = Math.max(2, Math.round(o.n / 6));
  const cl = Math.floor(rnd(i, seed + 951) * nc);
  const cx = rnd(cl, seed + 952);
  const loner = rnd(i, seed + 953) < 0.3;
  const u = loner ? rnd(i, seed + 954) : clamp(cx + (rnd(i, seed + 955) - 0.5) * 0.16);
  const d = rows > 1 ? Math.pow(rnd(i, seed + 956), 0.8) : 0;
  return {i, x: o.x0 + u * span, d};
}

/** A crowd, back to front. */
export function crowd(F: Frame, o: CrowdOpts): void {
  const t = o.t ?? F.t;
  const seed = o.seed ?? 0;
  const H = o.h ?? 300;
  const rows = o.rows ?? 1;
  const depthY = (rows - 1) * (o.rowGap ?? H * 0.18);
  const gen = o.kind === 'commuter' ? commuter : student;
  const members: Member[] = [];
  for (let i = 0; i < o.n; i++) members.push(place(o, i, seed));
  members.sort((a, b) => b.d - a.d || a.i - b.i);
  const span = o.x1 - o.x0;
  for (const m of members) {
    const i = m.i;
    const s = gen(i, seed);
    const k = 1 - m.d * 0.12 * (rows - 1) / Math.max(1, rows - 1) * Math.min(rows - 1, 4);
    const kk = clamp(k, 0.5, 1);
    const yG = o.y - m.d * depthY;
    const h = s.h * (H / 350) * kk;
    let x = m.x;
    let pose: Pose = idle(t, i);
    let yaw: number | undefined;
    let facing = rnd(i, seed + 901) < 0.5 ? -1 : 1;
    const act = o.act ?? ((o.speed ?? 0) !== 0 ? 'walk' : 'stand');
    const tired = o.kind === 'commuter';
    const onPhone = tired && rnd(i, seed + 906) < (o.phones ?? 0.5);
    if (act === 'walk') {
      const back = rnd(i, seed + 902) < (o.mixDir ?? 0) ? -1 : 1;
      const v = (o.speed ?? 0) * back * lerp(0.75, 1.25, rnd(i, seed + 903)) * (onPhone ? 0.85 : 1);
      facing = v >= 0 ? 1 : -1;
      const g = walkCycle(t, Math.abs(v), h, s.heads, rnd(i, seed + 904), 0, facing);
      x = m.x + g.x;
      if (o.wrap !== false) x = o.x0 + ((((x - o.x0) % span) + span) % span);
      pose = g.pose;
    } else if (act === 'exercise') {
      pose = exercise(t + (rnd(i, seed + 905) - 0.5) * 0.08);
      yaw = o.view === 'back' ? Math.PI : 0;
    } else if (o.view) {
      yaw = o.view === 'front' ? 0 : o.view === 'back' ? Math.PI : undefined;
    }
    if (tired && act !== 'exercise') {
      // a stoop and a lowered head; the phone held up in front of the chest
      pose = over(pose, {lean: pose.lean + 0.05 + 0.06 * rnd(i, seed + 907), tilt: 0.28 + 0.12 * rnd(i, seed + 908)});
      if (onPhone) pose = over(pose, {rS: 0.42, rE: 1.5, rA: 0.1, rF: -0.15, tilt: 0.5});
    }
    const haze = o.fade ? clamp(m.d * 0.45) : 0;
    const spec = haze > 0 ? {...s, outfit: {...s.outfit, topCol: mix(s.outfit.topCol, o.fade!, haze),
      bottomCol: mix(s.outfit.bottomCol, o.fade!, haze)}} : s;
    const a = person(F, spec, {x, y: yG, h, yaw, view: act === 'walk' ? 'side' : o.view ?? 'threeQ', facing, pose, t,
      face: tired ? FACES.tired : FACES.neutral});
    if (onPhone) {
      // the lit screen in the hand, and its cool light on the face below 120 px
      const hp: Pt = a.hands[1];
      const c = F.ctx;
      const w = Math.max(a.R * 0.3, 1.1 / F.px());
      c.fillStyle = css(mix(hex('#D8ECFF'), F.light.key, 0.15));
      c.fillRect(hp[0] - w * 0.8, hp[1] - w * 1.8, w * 1.6, w * 2.2);
      if (h * F.px() < 120) {
        const ga = c.globalAlpha;
        c.globalAlpha = ga * 0.25;
        c.beginPath();
        c.arc(a.head[0], a.head[1] + a.R * 0.3, a.R * 0.8, 0, Math.PI * 2);
        c.fillStyle = css(hex('#CFE6FF'));
        c.fill();
        c.globalAlpha = ga;
      }
    }
  }
}

export {SKIN};
