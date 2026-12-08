/**
 * The head: a round skull with ears, manga hair and the face. Every feature sits on the head's
 * sphere at a longitude (0 = the nose) and a height (R units, down positive), projected by the
 * head's yaw, so a turn from front to side to back is continuous: eyes slide to the profile and
 * vanish behind it, the fringe and the side locks wrap round, the nape locks come into view.
 *
 * Hair is one inked shape: a cap over the skull plus locks (a fringe of 3 to 5 pointed or rounded
 * locks of different sizes, side locks, nape locks) and a few tufts on the silhouette, each style its
 * own outline. It is shaded with a blue-violet shadow and carries a broken highlight band (天使环).
 * Skin stays bright and clean: flat lit colour, a light warm pink shadow only under the fringe (and
 * under the chin, on the neck, drawn by figure.ts), blush on young cheeks.
 *
 * Eyes: tall ovals for the young, narrower for adults; a coloured iris, a dark pupil, a big and a
 * small highlight, an upper lid line thicker than the lower. The cowlick (呆毛) is the main
 * character's mark: drawCowlick() lets it poke out above a hat.
 *
 * A backlit or self-lit head gets its rim only on its outer silhouette (Pen.outerRim): a thin warm
 * edge along the hair mass and the face on the light's side, fading round the curve; none along the
 * fringe's locks over the forehead, the nape's tufts over the neck or the hair's dark side.
 *
 * Drawn in head-local coordinates (origin the skull centre, R the skull radius), already rotated by
 * the head's roll by the caller.
 */
import {Pt, RGB, clamp, css, hex, lerp, mix, mul} from '../core';
import type {Face} from './face';
import {Pen, Tones, cached, ell} from './paint';

export type HairStyle = 'boy' | 'buzz' | 'man' | 'neat' | 'bun' | 'ponytail' | 'bob' | 'short' | 'tousled' | 'swept'
  | 'curly';

export interface HeadSpec {
  skin: RGB;
  hair: RGB;
  style: HairStyle;
  cowlick?: boolean;
  /** Eye size: 1 a child's big eyes ... 0.7 an adult's. */
  eye?: number;
  /** Base cheek colour 0..1 (the young ones). */
  blush?: number;
  glasses?: RGB | null;
  roundGlasses?: boolean;
  /** Grandma's kind crinkles at the eye corners. */
  crinkle?: boolean;
  /** Lashes on the upper lid (the girl, Mom). */
  lashes?: boolean;
  /** A wider, rounder face (the Pal). */
  round?: number;
  /** Iris colour (default a warm brown). */
  iris?: RGB;
  /** 0 a child's round face ... 1 a grown-up's longer jaw and narrower chin. */
  jaw?: number;
  seed?: number;
}

export interface HeadPose {
  yaw: number;
  R: number;
  face: Face;
  look: Pt; // -1..1 eye direction (x screen, y down)
  sway: number; // hair follow-through, radians (positive leans back)
  ponyAng: number; // ponytail swing from hanging, radians
  lod: number; // 0 tiny .. 1 full detail
  t: number;
  jaw?: number; // copied from the spec by drawHead
  /** The head's pitch (+ bowed forward): seen from behind a bowed head shows more of the neck. */
  nod?: number;
  /** The neck base's y in head-local units (where the collar is), so the neck stops there. */
  neckY?: number;
  /** Drawn between the neck and the hair in back views (the collar, the hood: in front of the neck,
   *  under the nape's tufts). Head-local coordinates are in effect; the callback undoes them. */
  under?: () => void;
  /** The roll the caller rotated the canvas by for the head (radians): the light keeps the scene's
   *  direction on a tilted or lying head. */
  rot?: number;
}

const EYE = hex('#2A1C22');
const IRIS = hex('#7A4A34');
const MOUTH = hex('#8A3438');
const TONGUE = hex('#EE8A8E');
const CHEEK = hex('#FF8C8C');
const TEAR = hex('#A8DCFF');

// ---------------------------------------------------------------------------------------------
// tones
// ---------------------------------------------------------------------------------------------
const skinCache = new Map<string, Tones>();
const hairCache = new Map<string, Tones & {shine: string}>();

/** Bright, clean skin: the lit tone, a light warm pink shadow, a soft line. */
export function skinTones(pen: Pen, base: RGB, k = 1): Tones {
  const key = pen.lk + '|' + base.join(',') + '|' + k + '|' + pen.p;
  return cached(skinCache, key, () => {
    const T = pen.tones(base, k);
    // skin keeps its own colour under the key: only a little of the scene's shade gets in
    const day = clamp(1 - pen.L.night * 0.7);
    const lit = mix(mix(T.lit, mul(base, pen.L.key), 0.65 * day), base, 0.45 * day);
    const shd = mix(lit, mul(lit, [0.94, 0.8, 0.8]), 0.85);
    const ink = mix(lit, pen.L.line, 0.5);
    return {lit, shd, ink, litS: css(lit), shdS: css(shd), inkS: css(ink)};
  });
}

/** Hair: the base in the light, a blue-violet shadow, a shine colour for the highlight band. */
export function hairTones(pen: Pen, base: RGB): Tones & {shine: string} {
  const key = pen.lk + '|' + base.join(',') + '|' + pen.p;
  return cached(hairCache, key, () => {
    const T = pen.tones(base);
    const lit = mix(T.lit, mul(base, pen.L.key), 0.5);
    const shd = mix(lit, mul(lit, [0.62, 0.62, 0.95]), 0.75);
    const ink = mix(shd, pen.L.line, 0.5);
    const shine = mix(lit, mul(hex('#E2D8F6'), pen.L.key), 0.55);
    return {lit, shd, ink, litS: css(lit), shdS: css(shd), inkS: css(ink), shine: css(shine)};
  });
}

const flatOf = (T: Tones): Tones => ({...T, shd: T.lit, shdS: T.litS});

// ---------------------------------------------------------------------------------------------
// hair styles
// ---------------------------------------------------------------------------------------------
/** A lock: longitude a, base width w (rad), length len (R), curl (rad toward + longitude). */
type Lock = readonly [number, number, number, number];
/** A tuft on the silhouette: screen angle from up, base width, length (R share), bend. */
type Spike = readonly [number, number, number, number];

interface Style {
  f: number; // hairline height at the front (R, up negative)
  s: number; // at the temples
  b: number; // at the nape (the back of the head is hair down to here)
  vol: number; // the cap's radius (R)
  up: number; // the cap's centre above the skull's (R)
  fringe: ReadonlyArray<Lock>;
  side: number; // side lock length (R), 0 none
  sideW: number;
  nape: ReadonlyArray<Lock>; // tufts over the neck: longitude from the back, base width, length (R), curl
  spikes: ReadonlyArray<Spike>;
  round?: boolean; // rounded lock tips (bob, bun)
  part?: number; // a parting line at this longitude
  notch?: number; // how far the hairline rises at the middle of the nape, over the neck (R)
}

const STYLES: Record<HairStyle, Style> = {
  boy: {f: -0.5, s: 0.05, b: 0.9, vol: 1.08, up: 0.06, side: 0.2, sideW: 0.4,
    nape: [[-0.44, 0.42, 0.15, -0.3], [-0.02, 0.48, 0.22, 0.12], [0.42, 0.4, 0.14, 0.3]],
    fringe: [[-0.82, 0.36, 0.3, -0.14], [-0.42, 0.44, 0.47, -0.06], [0.02, 0.4, 0.36, 0.05], [0.4, 0.42, 0.5, 0.1],
      [0.8, 0.34, 0.28, 0.16]],
    spikes: [[-1.25, 0.4, 0.13, -0.3], [1.15, 0.36, 0.11, 0.3]]},
  short: {f: -0.48, s: 0.12, b: 0.92, vol: 1.07, up: 0.05, side: 0.26, sideW: 0.42,
    nape: [[-0.38, 0.44, 0.12, -0.2], [0.06, 0.5, 0.16, 0.1], [0.46, 0.38, 0.1, 0.25]],
    fringe: [[-0.7, 0.5, 0.42, 0.22], [-0.26, 0.5, 0.54, 0.28], [0.2, 0.46, 0.46, 0.3], [0.62, 0.42, 0.34, 0.3]],
    spikes: [[1.2, 0.36, 0.11, 0.3], [-1.18, 0.32, 0.07, -0.2]]},
  man: {f: -0.52, s: 0.02, b: 0.9, vol: 1.06, up: 0.07, side: 0.18, sideW: 0.4,
    nape: [[-0.38, 0.4, 0.07, -0.15], [0.02, 0.44, 0.11, 0.05], [0.4, 0.38, 0.06, 0.15]],
    fringe: [[-0.6, 0.62, 0.36, 0.34], [-0.04, 0.56, 0.44, 0.36], [0.5, 0.46, 0.3, 0.32]],
    spikes: [[1.22, 0.3, 0.12, 0.3], [0.7, 0.24, 0.06, 0.2]]},
  neat: {f: -0.6, s: -0.02, b: 0.86, vol: 1.05, up: 0.05, side: 0.16, sideW: 0.28, nape: [],
    fringe: [[-0.4, 0.74, 0.2, 0.32], [0.32, 0.62, 0.17, 0.26]], spikes: [[1.05, 0.34, 0.06, 0.2]], part: -0.55},
  buzz: {f: -0.62, s: -0.18, b: 0.8, vol: 1.025, up: 0.0, side: 0, sideW: 0, nape: [], fringe: [],
    spikes: [[-1.1, 0.2, 0.035, 0], [-0.6, 0.2, 0.035, 0], [-0.1, 0.2, 0.035, 0], [0.4, 0.2, 0.035, 0],
      [0.9, 0.2, 0.035, 0], [1.3, 0.2, 0.03, 0]]},
  bun: {f: -0.55, s: 0.0, b: 0.8, vol: 1.04, up: 0.02, side: 0.18, sideW: 0.3, nape: [], round: true,
    fringe: [[-0.4, 0.74, 0.18, -0.34], [0.4, 0.74, 0.18, 0.34]], spikes: [], part: 0},
  ponytail: {f: -0.46, s: 0.12, b: 0.82, vol: 1.05, up: 0.03, side: 0.62, sideW: 0.22, nape: [],
    fringe: [[-0.52, 0.5, 0.3, -0.2], [-0.02, 0.4, 0.36, 0.04], [0.44, 0.5, 0.3, 0.22]], spikes: []},
  tousled: {f: -0.46, s: 0.1, b: 0.95, vol: 1.12, up: 0.1, side: 0.3, sideW: 0.36,
    nape: [[-0.5, 0.42, 0.18, -0.3], [-0.08, 0.46, 0.25, 0], [0.38, 0.42, 0.2, 0.3]],
    fringe: [[-0.75, 0.42, 0.34, -0.3], [-0.3, 0.4, 0.5, -0.25], [0.12, 0.44, 0.44, 0.2], [0.58, 0.4, 0.38, 0.3]],
    spikes: [[-0.95, 0.42, 0.2, -0.35], [-0.3, 0.4, 0.17, -0.1], [0.35, 0.4, 0.19, 0.15], [1.0, 0.4, 0.16, 0.35]]},
  swept: {f: -0.62, s: 0.0, b: 0.86, vol: 1.07, up: 0.09, side: 0.12, sideW: 0.3, nape: [[0, 0.8, 0.05, 0]],
    fringe: [[0.05, 0.9, 0.16, 0.55]], spikes: [[-0.35, 0.7, 0.12, 0.45], [0.55, 0.5, 0.1, 0.5]], part: -0.6},
  curly: {f: -0.5, s: 0.1, b: 0.92, vol: 1.12, up: 0.06, side: 0.22, sideW: 0.4, round: true,
    nape: [[-0.42, 0.42, 0.1, 0], [0, 0.44, 0.12, 0], [0.42, 0.42, 0.1, 0]],
    fringe: [[-0.7, 0.42, 0.24, 0], [-0.25, 0.44, 0.3, 0], [0.22, 0.44, 0.28, 0], [0.68, 0.42, 0.24, 0]],
    spikes: [[-1.2, 0.5, 0.1, 0], [-0.6, 0.5, 0.11, 0], [0, 0.5, 0.12, 0], [0.6, 0.5, 0.11, 0], [1.2, 0.5, 0.1, 0]]},
  bob: {f: -0.34, s: 0.5, b: 0.9, vol: 1.1, up: 0.05, side: 0.95, sideW: 0.4, nape: [], round: true, notch: 0,
    fringe: [[-0.84, 0.42, 0.4, -0.06], [-0.42, 0.44, 0.47, -0.02], [0.0, 0.44, 0.5, 0], [0.42, 0.44, 0.47, 0.02],
      [0.84, 0.42, 0.4, 0.06]], spikes: []},
};

const smoothx = (x: number): number => x * x * (3 - 2 * x);

/** The hairline height (in R, down positive) at longitude a (0 front, +-PI back): from the fringe over
 *  the temples to the top of the ear, then just behind the ear steeply down to the nape, so from
 *  behind the hair covers the whole back of the head. */
function hairline(S: Style, a: number): number {
  const x = Math.abs(a) / Math.PI;
  if (x < 0.5) return S.f + (S.s - S.f) * smoothx(x / 0.5);
  const u = clamp((x - 0.54) / 0.2);
  return S.s + (S.b - S.s) * u * (2 - u);
}

/** The hairline at longitude a drawn at screen angle th (0 the middle of the view): at the back the
 *  nape's middle rises a little over the neck, only within the neck's width on screen (so from the
 *  three-quarter back no skin shows beside the neck). */
function hairlineAt(S: Style, a: number, th: number): number {
  const y = hairline(S, a);
  const N = S.notch ?? 0.1;
  if (N <= 0) return y;
  const q = 2.6 * Math.sin(th);
  if (q * q >= 1) return y;
  const bump = (1 - q * q) * (1 - q * q);
  return y - N * bump * clamp((Math.abs(a) / Math.PI - 0.62) / 0.14);
}

const wrap = (a: number): number => {
  const t = (a + Math.PI) % (2 * Math.PI);
  return (t < 0 ? t + 2 * Math.PI : t) - Math.PI;
};

/** Project a point of the sphere (longitude a, height y in R) for yaw: [x, y, depth]. */
function onSphere(R: number, a: number, y: number, yaw: number, k = 1): [number, number, number] {
  const yy = clamp(y, -0.995, 0.995);
  const r = Math.sqrt(1 - yy * yy) * R * k;
  return [r * Math.sin(a + yaw), yy * R * k, Math.cos(a + yaw)];
}

/** A face feature at longitude a (0 the nose) and height y: the features sit on a flatter front plane
 *  than the skull, so a three-quarter turn moves them less and keeps both eyes on the face; in profile
 *  (|yaw| toward PI/2) they reach the skull's edge as the sphere would put them. [x, y, facing 0..1]. */
function facePt(R: number, a: number, y: number, yaw: number, k = 1): [number, number, number] {
  const yy = clamp(y, -0.995, 0.995);
  const r = Math.sqrt(1 - yy * yy) * R * k;
  const s = Math.sin(yaw);
  const turn = Math.abs(s);
  // the face centre slides with the head's turn (a little less than a sphere point would)
  const cx = r * s * lerp(0.85, 1, turn * turn);
  // across the face, features spread by cos(yaw) like a flat plate, the near side kept a bit wider
  const dx = r * Math.sin(a) * Math.max(0.06, Math.cos(yaw)) * (1 + 0.18 * Math.sign(a) * s);
  return [cx + dx, yy * R * k, Math.cos(a * 0.6 + yaw)];
}

/** The whole hair outline (cap, locks, tufts) as subpaths, moved by dx, dy. */
function hairPath(c: CanvasRenderingContext2D, S: Style, R: number, yaw: number, dx: number, dy: number, n: number,
  locks: boolean): void {
  const Rv = R * S.vol;
  const cy = -S.up * R;
  // the cap: the front half of the cap sphere above the hairline
  const pts: Pt[] = [];
  for (let i = 0; i <= n; i++) {
    const th = -Math.PI / 2 + (Math.PI * i) / n;
    const a = wrap(th - yaw);
    const yl = clamp((hairlineAt(S, a, th) * R - cy) / Rv, -0.97, 0.97);
    pts.push([Math.sqrt(1 - yl * yl) * Rv * Math.sin(th), cy + yl * Rv]);
  }
  c.moveTo(pts[0][0] + dx, pts[0][1] + dy);
  for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0] + dx, pts[i][1] + dy);
  const aR = Math.atan2(pts[n][1] - cy, pts[n][0]);
  const aL = Math.atan2(pts[0][1] - cy, pts[0][0]);
  c.arc(dx, cy + dy, Rv, aR, aL, true);
  c.closePath();
  if (!locks) return;
  const capPt = (a: number, yR: number): Pt => {
    const yy = clamp((yR * R - cy) / Rv, -0.97, 0.97);
    const r = Math.sqrt(1 - yy * yy) * Rv;
    return [r * Math.sin(a + yaw) + dx, cy + yy * Rv + dy];
  };
  const skull = (a: number, yR: number, k: number): Pt => {
    const p = onSphere(R, a, yR, yaw, k);
    return [p[0] + dx, p[1] + dy];
  };
  const lock = (a: number, yb: number, yt: number, w: number, curl: number, round: boolean, k = 1.04) => {
    const bL = capPt(a - w / 2, yb);
    const bR = capPt(a + w / 2, yb);
    const tip = skull(a + curl, yt, k);
    const ym = (yb + yt) / 2;
    const cL = skull(a - w * 0.38 + curl * 0.35, ym, k + 0.01);
    const cR = skull(a + w * 0.3 + curl * 0.75, ym, k + 0.01);
    c.moveTo(bL[0], bL[1]);
    if (round) {
      const lx = (bR[0] - bL[0]) * 0.22;
      const ly = (bR[1] - bL[1]) * 0.22;
      c.quadraticCurveTo(cL[0], cL[1], tip[0] - lx, tip[1] - ly);
      c.quadraticCurveTo(tip[0], tip[1] + R * 0.07, tip[0] + lx, tip[1] + ly);
    } else {
      c.quadraticCurveTo(cL[0], cL[1], tip[0], tip[1]);
    }
    c.quadraticCurveTo(cR[0], cR[1], bR[0], bR[1]);
    c.closePath();
  };
  // fringe: on the forehead, so it shortens as the face turns away past the profile and is gone
  // from behind (no locks hanging over the back of the head)
  const fk = clamp((Math.cos(yaw) + 0.32) / 0.28);
  if (fk > 0.02) {
    for (const [a, w, len, curl] of S.fringe) {
      if (Math.cos(a + curl * 0.5 + yaw) < 0.06) continue;
      lock(a, S.f - 0.14, S.f - 0.14 + (len + 0.14) * fk, w, curl, !!S.round);
    }
  }
  // side locks (framing the face) and their mirror
  if (S.side > 0) {
    for (const sgn of [1, -1]) {
      const a = sgn * (Math.PI / 2 - 0.22);
      if (Math.cos(a + yaw) < -0.18) continue;
      lock(a, S.s - 0.2, S.s + S.side, S.sideW, sgn * 0.12, !!S.round, 1.05);
    }
  }
  // the nape: a few short tufts hanging over the neck, seen from behind and the three-quarter back
  for (const [off, w, len, curl] of S.nape) {
    const a = Math.PI + off;
    const vis = Math.cos(a + yaw);
    if (vis < 0.12) continue;
    const k = clamp((vis - 0.12) / 0.3);
    const bL = capPt(a - w / 2, S.b - 0.12);
    const bR = capPt(a + w / 2, S.b - 0.12);
    const mx = (bL[0] + bR[0]) / 2;
    const tip: Pt = [mx + curl * R * 0.3 * vis, (S.b + len * k) * R + dy];
    const cL: Pt = [lerp(bL[0], tip[0], 0.3) - 0.03 * R, lerp(bL[1], tip[1], 0.7)];
    const cR: Pt = [lerp(bR[0], tip[0], 0.3) + 0.03 * R, lerp(bR[1], tip[1], 0.7)];
    c.moveTo(bL[0], bL[1]);
    if (S.round) {
      const lx = (bR[0] - bL[0]) * 0.22;
      c.quadraticCurveTo(cL[0], cL[1], tip[0] - lx, tip[1] - 0.02 * R);
      c.quadraticCurveTo(tip[0], tip[1] + 0.05 * R, tip[0] + lx, tip[1] - 0.02 * R);
    } else {
      c.quadraticCurveTo(cL[0], cL[1], tip[0], tip[1]);
    }
    c.quadraticCurveTo(cR[0], cR[1], bR[0], bR[1]);
    c.closePath();
  }
  // tufts on the silhouette: they trail a little against the facing; from behind they all sweep one
  // way round the crown's whorl and stand lower (a symmetric pair would read as a cat's ears)
  const sy = Math.sin(yaw);
  const bk = clamp(-Math.cos(yaw) * 1.5 - 0.2);
  for (const [th0, w, len, bend0] of S.spikes) {
    const th = th0 - 0.35 * sy;
    const bend = lerp(bend0, 0.5 * Math.abs(bend0) + 0.2, bk) - 0.25 * sy;
    const P = (ang: number, r: number): Pt => [Math.sin(ang) * r + dx, cy - Math.cos(ang) * r + dy];
    const b1 = P(th - w / 2, Rv * 0.96);
    const b2 = P(th + w / 2, Rv * 0.96);
    const ln = len * (1 - 0.3 * bk);
    const tip = P(th + bend, Rv * (1 + ln));
    const ctl = P(th - w * 0.15 + bend * 0.5, Rv * (1 + ln * 0.55));
    // wound like the cap (a tuft wound the other way would leave a hole where it overlaps the cap)
    c.moveTo(b2[0], b2[1]);
    c.lineTo(tip[0], tip[1]);
    c.quadraticCurveTo(ctl[0], ctl[1], b1[0], b1[1]);
    c.closePath();
  }
}

/** Hair that hangs below the skull behind it (bob) and the bun / ponytail. */
function backHair(pen: Pen, h: HeadSpec, P: HeadPose, T: Tones): void {
  const R = P.R;
  const s = Math.sin(P.yaw);
  const back = Math.cos(P.yaw);
  if (h.style === 'bob') {
    const bx = -s * 0.12 * R;
    pen.shape((c, dx, dy) => {
      c.moveTo(bx - 1.1 * R + dx, -0.1 * R + dy);
      c.quadraticCurveTo(bx - 1.2 * R + dx, 0.72 * R + dy, bx - 0.82 * R + dx, 0.95 * R + dy);
      c.quadraticCurveTo(bx - 0.6 * R + dx, 0.82 * R + dy, bx - 0.3 * R + dx, 0.93 * R + dy);
      c.lineTo(bx + 0.3 * R + dx, 0.93 * R + dy);
      c.quadraticCurveTo(bx + 0.6 * R + dx, 0.82 * R + dy, bx + 0.82 * R + dx, 0.95 * R + dy);
      c.quadraticCurveTo(bx + 1.2 * R + dx, 0.72 * R + dy, bx + 1.1 * R + dx, -0.1 * R + dy);
      c.closePath();
    }, T, R);
  }
  if (h.style === 'bun' && back > -0.2) bun(pen, P, T);
  if (h.style === 'ponytail' && back > -0.4) pony(pen, P, T);
}

function bun(pen: Pen, P: HeadPose, T: Tones): void {
  const R = P.R;
  const [x, y] = onSphere(R, Math.PI, -0.62, P.yaw, 1.05);
  pen.shape((c, dx, dy) => ell(c, x * 0.9 + dx, y - 0.14 * R + dy, 0.4 * R, 0.36 * R), T, 0.4 * R);
  pen.stroke([[x * 0.9 - 0.25 * R, y - 0.2 * R], [x * 0.9, y - 0.3 * R], [x * 0.9 + 0.22 * R, y - 0.12 * R]],
    pen.lw * 1.1, T.inkS, 0.3, 0.3, 0.2);
}

function pony(pen: Pen, P: HeadPose, T: Tones): void {
  const R = P.R;
  const [x, y] = onSphere(R, Math.PI, -0.35, P.yaw, 1.05);
  const sgn = Math.sin(P.yaw) >= 0 ? -1 : 1;
  const a = P.ponyAng;
  // from behind it hangs past the nape onto the back (in front views it hides behind the head)
  const len = R * (1.1 + 0.5 * clamp(-Math.cos(P.yaw) * 2 - 0.6));
  const pts: Pt[] = [];
  for (let i = 0; i <= 6; i++) {
    const u = i / 6;
    const ang = sgn * (0.5 + a * u) * Math.min(1, Math.abs(Math.sin(P.yaw)) + 0.25);
    pts.push([x + Math.sin(ang) * len * u, y + Math.cos(ang) * len * u * 0.95]);
  }
  pen.stroke(pts, 0.52 * R + 2 * pen.lw, T.inkS, 0.02, 0.85, 0.08);
  pen.stroke(pts, 0.52 * R, T.shdS, 0.02, 0.85, 0.06);
  pen.stroke(pts.map(([px, py]) => [px + pen.lx * 0.06 * R, py + pen.ly * 0.06 * R] as Pt), 0.3 * R, T.litS,
    0.05, 0.8, 0.1);
  pen.shape((c, dx, dy) => ell(c, x + dx, y + dy, 0.12 * R, 0.1 * R), pen.tones(hex('#C0392B')), 0.1 * R, 0.6);
}

/** The cowlick: one curl of hair standing up from the crown, leaning back, swaying. lift raises its
 *  root (R units) so it can grow from under a hat and poke out above it. */
export function drawCowlick(pen: Pen, h: HeadSpec, P: HeadPose, lift = 0): void {
  const S = STYLES[h.style];
  const T = hairTones(pen, h.hair);
  const R = P.R;
  const s = Math.sin(P.yaw);
  const dir = Math.abs(s) < 0.15 ? 0.6 : Math.sign(s) * Math.min(1, 0.6 + Math.abs(s));
  const bx = 0.08 * R * s;
  const by = -S.up * R - S.vol * R * 0.95 - lift * R;
  const k = 1 + lift * 0.35;
  const ang = -dir * (0.2 + P.sway);
  const cs = Math.cos(ang);
  const sn = Math.sin(ang);
  const rot = (px: number, py: number): Pt => {
    const x = px * dir * k;
    const y = py * k;
    return [bx + x * cs - y * sn, by + x * sn + y * cs];
  };
  const C: Pt[] = [rot(0.05 * R, 0.12 * R), rot(-0.05 * R, -0.22 * R), rot(-0.03 * R, -0.48 * R),
    rot(0.17 * R, -0.6 * R), rot(0.28 * R, -0.47 * R)];
  pen.stroke(C, 0.22 * R + 2.2 * pen.lw, T.inkS, 0.04, 0.75, 0.16);
  pen.stroke(C, 0.22 * R, T.litS, 0.04, 0.75, 0.07);
}

export interface HeadOut {
  top: Pt; // the crown (local)
  hat: Pt; // where a hat sits (local)
}

/** How much of the nape (the back of the neck under the hair) the head shows at this yaw: 0 up to
 *  just past the profile, 1 from about two-thirds round to the back. */
export const napeShows = (yaw: number): number => clamp((-0.08 - Math.cos(yaw)) / 0.3);

/** A style with its nape raised by a bowed head (seen from behind) or lowered by a raised one. */
function nodded(S: Style, yaw: number, nod: number): Style {
  const k = clamp(-Math.cos(yaw) * 1.4 - 0.2) * clamp(nod, -0.4, 0.8);
  return Math.abs(k) < 1e-3 ? S : {...S, b: S.b - 0.3 * k};
}

/** Everything above the neck. Local coordinates; returns the hat point. */
export function drawHead(pen: Pen, h: HeadSpec, P: HeadPose): HeadOut {
  const c = pen.c;
  const unturn = pen.turnLight(-(P.rot ?? 0));
  const R = P.R;
  const yaw = P.yaw;
  const S = nodded(STYLES[h.style], yaw, P.nod ?? 0);
  const skinT = skinTones(pen, h.skin);
  const skin = flatOf(skinT);
  const hair = hairTones(pen, h.hair);
  const round = h.round ?? 0;
  const rx = R * (1 + 0.06 * round);
  const ry = R * (0.97 - 0.02 * round);
  const n = P.lod > 0.3 ? 56 : 18;
  const locks = P.lod > 0.15;
  // from behind the ears stand out of the hair at the silhouette
  const back = clamp(-Math.cos(yaw) * 1.6 - 0.3);

  backHair(pen, h, P, hair);
  const ears = (near: boolean) => {
    if (h.style === 'bob') return;
    for (const side of [1, -1]) {
      const a = side * Math.PI / 2;
      const dep = Math.cos(a + yaw);
      if (near !== dep >= 0 || dep < -0.7) continue;
      const [ex, ey] = onSphere(R, a, 0.14, yaw, 0.95 + 0.08 * back);
      const wx = 0.08 * R + (0.06 + 0.02 * back) * R * Math.abs(Math.sin(a + yaw));
      pen.shape((cc, dx, dy) => ell(cc, ex * (rx / R) + dx, ey + dy, wx, 0.15 * R), skin, 0.14 * R, 0.7);
      if (P.lod > 0.5 && Math.abs(dep) > 0.3) {
        pen.stroke([[ex * (rx / R) - 0.02 * R, ey - 0.06 * R], [ex * (rx / R) + 0.02 * R, ey + 0.05 * R]], pen.lw * 0.9,
          skinT.shdS, 0.3, 0.3, 0.3);
      }
    }
  };
  ears(false);
  const jaw = h.jaw ?? 0;
  const skullPath = (cc: CanvasRenderingContext2D, dx: number, dy: number) => skull(cc, R, rx, ry, yaw, dx, dy, jaw);
  const face = {...skin, inkS: skinT.inkS};
  pen.shape(skullPath, face, R, 1, 0);
  pen.outerRim(skullPath, face, R, [0, 0], R);
  ears(true);
  // seen from behind the neck comes out from under the hair: skin over the skull's lower outline
  // (no chin line under the back of the head), down to the collar
  const nape = napeShows(yaw);
  const nw = 0.205 * R;
  const nTop = 0.4 * R;
  const nBot = Math.min(ry * (1 + 0.16 * jaw) + 0.05 * R, (P.neckY ?? 2 * R) + 0.03 * R);
  const neckPath = (cc: CanvasRenderingContext2D, dx: number, dy: number) => {
    cc.moveTo(-nw * 1.1 + dx, nTop + dy);
    cc.lineTo(nw * 1.1 + dx, nTop + dy);
    cc.lineTo(nw + dx, nBot + dy);
    cc.lineTo(-nw + dx, nBot + dy);
    cc.closePath();
  };
  if (nape > 0.01 && P.lod > 0.1) {
    const ga = c.globalAlpha;
    c.globalAlpha = ga * nape;
    pen.shape(neckPath, skin, nw, 0);
    // the neck's edges; on the face's side the jaw hides it once the cheek turns into view
    const fs = Math.sin(yaw) >= 0 ? 1 : -1;
    const faceK = clamp(1 - (Math.abs(Math.sin(yaw)) - 0.25) / 0.25);
    for (const sg of [-1, 1]) {
      const k = sg === fs ? faceK : 1;
      if (k < 0.02) continue;
      c.globalAlpha = ga * nape * k;
      pen.line([[sg * nw * 1.06, nTop + 0.25 * R], [sg * nw, nBot]], 2 * pen.lw * 0.8, skinT.inkS);
    }
    c.globalAlpha = ga;
  }
  // the fringe's soft shadow on the forehead (the hair outline moved down), inside the skull
  P = {...P, jaw};
  if (P.lod > 0.3) {
    c.save();
    c.beginPath();
    skull(c, R, rx, ry, yaw, 0, 0, jaw);
    if (nape > 0.01) neckPath(c, 0, 0);
    c.clip();
    c.beginPath();
    hairPath(c, S, R, yaw, 0, 0.06 * R, n, locks);
    c.fillStyle = skinT.shdS;
    c.fill();
    c.restore();
    c.save();
    c.beginPath();
    skullPath(c, 0, 0);
    c.clip();
    features(pen, h, P, rx, skinT);
    c.restore();
  }
  if (nape > 0.01) P.under?.();
  // hair; its rim only on the head's silhouette (none over the face or the neck)
  const hairB = (cc: CanvasRenderingContext2D, dx: number, dy: number) => hairPath(cc, S, R, yaw, dx, dy, n, locks);
  pen.shape(hairB, hair, R * 0.55, 1, 0);
  const onSkin = [(cc: CanvasRenderingContext2D) => skullPath(cc, 0, 0)];
  if (nape > 0.01 && P.lod > 0.1) onSkin.push((cc) => neckPath(cc, 0, 0));
  pen.outerRim(hairB, hair, R * 0.55, [0, -S.up * R], R * S.vol, onSkin);
  if (P.lod > 0.4) shine(pen, S, P, hair);
  if (P.lod > 0.5 && S.part !== undefined) {
    const p0 = onSphere(R * S.vol, S.part, -0.9, yaw);
    const p1 = onSphere(R * S.vol, S.part * 0.8, -0.45, yaw);
    if (p0[2] > 0.1 && p1[2] > 0.1) pen.stroke([[p0[0], p0[1] - S.up * R], [p1[0], p1[1] - S.up * R]], pen.lw * 1.1,
      hair.inkS, 0.2, 0.5, 0.2);
  }
  if (h.style === 'bun' && Math.cos(yaw) <= -0.2) bun(pen, P, hair);
  if (h.style === 'ponytail' && Math.cos(yaw) <= -0.4) pony(pen, P, hair);
  if (h.cowlick) drawCowlick(pen, h, P);
  if (P.lod > 0.3) {
    brows(pen, h, P, rx, hair);
    if (h.glasses) glasses(pen, h, P, rx);
  }
  const top: Pt = [0, -S.up * R - S.vol * R];
  unturn();
  return {top, hat: [0.04 * R * Math.sin(yaw), -S.up * R - S.vol * R * 0.55]};
}

/** The skull outline: an ellipse whose lower face side swells a little into a cheek and a soft chin
 *  as the head turns (the profile reads as a face, not a ball). */
function skull(c: CanvasRenderingContext2D, R: number, rx: number, ry: number, yaw: number, dx: number, dy: number,
  jaw = 0): void {
  const sn = Math.sin(yaw);
  const k = Math.abs(sn);
  if (k < 0.08 && jaw < 0.02) {
    ell(c, dx, dy, rx, ry);
    return;
  }
  const n = 44;
  const side = Math.sign(sn) || 1;
  for (let i = 0; i <= n; i++) {
    const a = (i / n) * Math.PI * 2;
    let x = Math.cos(a) * rx;
    let y = Math.sin(a) * ry;
    const low = Math.sin(a);
    if (low > 0) {
      // a grown-up's jaw: the lower half longer, the chin narrower
      const lw = Math.pow(low, 2);
      y += jaw * 0.16 * R * lw;
      x *= 1 - jaw * 0.16 * lw * Math.abs(Math.cos(a)) * 0 - jaw * 0.1 * Math.pow(low, 3);
      // the face side's lower quarter: cheek forward and the chin down a touch in turned views
      const fx = side * Math.cos(a);
      if (fx > 0) {
        const w = Math.pow(fx * low * 2, 1.4) * k;
        x += side * (0.07 + 0.04 * jaw) * R * w;
        y += 0.05 * R * w;
      }
    }
    if (i === 0) c.moveTo(x + dx, y + dy);
    else c.lineTo(x + dx, y + dy);
  }
  c.closePath();
}

/** The highlight band (天使环): a few jagged dashes across the crown, on the light's side. */
function shine(pen: Pen, S: Style, P: HeadPose, T: Tones & {shine: string}): void {
  const c = pen.c;
  const R = P.R;
  const Rv = R * S.vol;
  const cy = -S.up * R;
  const side = pen.lx >= 0 ? 1 : -1;
  const r = Rv * 0.74;
  c.save();
  c.beginPath();
  hairPath(c, S, R, P.yaw, 0, 0, 40, false);
  c.clip();
  const pt = (ang: number, rr: number): Pt => [Math.sin(ang) * rr, cy - Math.cos(ang) * rr];
  const seg = (a0: number, a1: number, w: number) => {
    const Q: Pt[] = [];
    for (let i = 0; i <= 6; i++) {
      const a = a0 + ((a1 - a0) * i) / 6;
      Q.push(pt(a, r + (i % 2 ? -0.025 : 0.02) * R));
    }
    pen.stroke(Q, w, T.shine, 0.3, 0.3, 0.1);
  };
  seg(side * -0.3, side * 0.25, 0.085 * R);
  seg(side * 0.38, side * 0.62, 0.065 * R);
  c.restore();
}

interface EyeAt {x: number; y: number; k: number; side: number}

/** The screen x direction from an eye toward its outer corner. Head-local x grows with the figure's
 *  left in the front view (the eye at longitude +sep is drawn at +x), so outward is +side there; in
 *  a turned view the near eye's outer corner is toward the cheek. */
function outward(e: EyeAt, P: HeadPose): number {
  // away from the nose's screen x
  const nose = facePt(P.R, 0, 0.3, P.yaw, 1)[0];
  return e.x >= nose ? 1 : -1;
}

function eyesAt(h: HeadSpec, P: HeadPose, rx: number): EyeAt[] {
  const out: EyeAt[] = [];
  const ek = h.eye ?? 1;
  const sep = 0.4 - 0.04 * (1 - ek);
  const ey = 0.06 + 0.08 * clamp((ek - 0.7) / 0.3);
  for (const side of [1, -1]) {
    const a = side * sep;
    const dep = Math.cos(a + P.yaw);
    if (dep < 0.12) continue;
    const [x, y] = facePt(P.R, a, ey, P.yaw, 0.97);
    out.push({x: x * (rx / P.R) + P.look[0] * 0.05 * P.R * dep, y: y + P.look[1] * 0.04 * P.R,
      k: clamp((dep - 0.12) / 0.5) * (0.55 + 0.45 * dep), side});
  }
  return out;
}

function features(pen: Pen, h: HeadSpec, P: HeadPose, rx: number, skin: Tones): void {
  const c = pen.c;
  const ga = c.globalAlpha;
  const R = P.R;
  const fc = P.face;
  const ek = h.eye ?? 1;
  const dark = css(mix(EYE, pen.L.line, 0.25));
  const irisT = pen.tones(h.iris ?? IRIS);
  const irisLo = css(mix(irisT.lit, [1, 0.9, 0.75], 0.28));
  const lx = pen.lx >= 0 ? 1 : -1;
  // cheeks
  const blush = clamp((h.blush ?? 0) + fc.blush * 0.7);
  if (blush > 0.02) {
    for (const side of [1, -1]) {
      const a = side * 0.7;
      const dep = Math.cos(a + P.yaw);
      if (dep < 0.1) continue;
      const [x0, y] = facePt(R, a, 0.38, P.yaw, 0.96);
      const x = x0 * (rx / R);
      const w = 0.17 * R * (0.4 + 0.6 * dep);
      c.globalAlpha = ga * blush * 0.45 * clamp(dep * 2);
      c.fillStyle = css(mix(CHEEK, pen.L.key, 0.2));
      c.beginPath();
      ell(c, x, y, w, 0.09 * R);
      c.fill();
      c.globalAlpha = ga;
      if (blush > 0.3 && P.lod > 0.7) {
        const hc = css(mix(CHEEK, pen.L.line, 0.3), 0.55 * blush);
        for (let i = -1; i <= 1; i++) {
          pen.stroke([[x + i * w * 0.4 + 0.02 * R, y - 0.04 * R], [x + i * w * 0.4 - 0.03 * R, y + 0.04 * R]],
            pen.lw * 0.9, hc, 0.3, 0.3, 0.3);
        }
      }
    }
  }
  // nose: a small hint in the turned views
  if (P.lod > 0.55 && Math.cos(P.yaw) > 0.2) {
    const [nx0, ny] = facePt(R, 0, 0.3, P.yaw, 1);
    const nx = nx0 * (rx / R);
    const sgn = Math.sin(P.yaw) >= 0 ? 1 : -1;
    pen.stroke([[nx, ny - 0.02 * R], [nx + sgn * 0.025 * R, ny + 0.035 * R]], pen.lw * 1.1, skin.inkS, 0.3, 0.3, 0.4);
  }
  // eyes
  const hh = 0.27 * R * (0.42 + 0.58 * Math.pow(ek, 2.4));
  const ww = 0.16 * R * (0.62 + 0.38 * ek);
  for (const e of eyesAt(h, P, rx)) {
    const w = ww * e.k;
    const out = outward(e, P);
    if (fc.open < 0.22) {
      const bend = fc.curve * 0.12 * R * ek;
      const yy = e.y + 0.02 * R;
      pen.stroke([[e.x - w * 1.25, yy + bend * 0.45], [e.x, yy - bend * 0.6], [e.x + w * 1.25, yy + bend * 0.45]],
        Math.max(pen.lw * 2.2, 0.06 * R * ek), dark, 0.3, 0.3, 0.3);
      if (fc.tears > 0.3) bead(pen, e.x + out * w * 1.05, yy + 0.06 * R, R, fc.tears);
      continue;
    }
    const H = hh * Math.min(1.25, fc.open);
    const top = e.y - H + 2 * H * fc.lid * 0.55;
    const bot = e.y + H - 2 * H * fc.low * 0.4;
    c.save();
    c.beginPath();
    c.rect(e.x - w * 2, top, w * 4, Math.max(0.01, bot - top));
    c.clip();
    c.beginPath();
    ell(c, e.x, e.y, w, H);
    c.fillStyle = dark;
    c.fill();
    if (P.lod > 0.45) {
      const ix = e.x + P.look[0] * 0.1 * w;
      const iy = e.y + 0.12 * H;
      c.fillStyle = irisT.litS;
      c.beginPath();
      ell(c, ix, iy, w * 0.78, H * 0.8);
      c.fill();
      c.fillStyle = irisLo;
      c.beginPath();
      ell(c, ix, iy + H * 0.38, w * 0.58, H * 0.32);
      c.fill();
      c.fillStyle = dark;
      c.beginPath();
      ell(c, ix, iy - H * 0.02, w * 0.4, H * 0.46);
      c.fill();
      const sh = 1 + 0.3 * fc.shine;
      c.fillStyle = 'rgba(255,255,255,0.97)';
      c.beginPath();
      ell(c, e.x + lx * w * 0.3, e.y - H * 0.36, w * 0.34 * sh, w * 0.4 * sh);
      c.fill();
      c.beginPath();
      ell(c, e.x - lx * w * 0.32, e.y + H * 0.42, w * 0.15 * sh, w * 0.15 * sh);
      c.fill();
      if (fc.tears > 0.05) {
        c.globalAlpha = ga * clamp(fc.tears * 1.4) * 0.75;
        c.fillStyle = css(mix(TEAR, [1, 1, 1], 0.4));
        c.beginPath();
        ell(c, e.x, e.y + H * 0.7, w * 0.85, H * 0.18);
        c.fill();
        c.globalAlpha = ga;
      }
    }
    c.restore();
    // the lids: the upper line thick, tapering in; the lower one thin and short
    const yIn = Math.max(top, e.y - H * 0.3);
    const yMid = Math.max(top, e.y - H) - H * 0.04;
    const yOut = Math.max(top, e.y - H * 0.5);
    pen.stroke([[e.x - out * w * 1.0, yIn], [e.x, yMid], [e.x + out * w * 1.05, yOut], [e.x + out * w * 1.35, yOut + H * 0.12]],
      Math.max(pen.lw * 2, 0.07 * R * ek), dark, 0.45, 0.2, 0.25);
    if (P.lod > 0.5) {
      pen.stroke([[e.x - out * w * 0.3, bot + H * 0.04], [e.x + out * w * 0.6, bot - H * 0.04]], pen.lw * 1.1,
        css(mix(EYE, pen.L.line, 0.25), 0.7), 0.3, 0.3, 0.3);
    }
    if (fc.lid > 0.2) {
      pen.stroke([[e.x - out * w * 0.8, top - H * 0.12], [e.x + out * w * 0.9, top - H * 0.18]], pen.lw * 1.1,
        skin.inkS, 0.3, 0.3, 0.3);
    }
    if (h.lashes) {
      pen.stroke([[e.x + out * w * 1.05, yOut], [e.x + out * w * 1.5, yOut - H * 0.3]], pen.lw * 1.5, dark, 0.1, 0.8, 0.2);
    }
    if (h.crinkle) {
      const ox = e.x + out * w * 1.55;
      for (const k of [-1, 1]) {
        pen.stroke([[ox, e.y + k * 0.03 * R], [ox + out * w * 0.55, e.y + k * 0.08 * R]], pen.lw, skin.inkS);
      }
    }
    if (fc.tears > 0.05) bead(pen, e.x + out * w * 0.75, bot + H * 0.08, R, fc.tears);
    if (fc.tears > 0.55) {
      const s = clamp((fc.tears - 0.55) / 0.45);
      const tx = e.x + out * w * 0.75;
      const y0 = bot + H * 0.1;
      const len = 0.38 * R * s;
      pen.stroke([[tx, y0], [tx + out * 0.01 * R, y0 + len * 0.5], [tx, y0 + len]], 0.05 * R * s,
        css(mix(TEAR, pen.L.key, 0.15), 0.85), 0.1, 0.4, 0.4);
      const u = (P.t * 0.9 + (e.side > 0 ? 0 : 0.5)) % 1;
      bead(pen, tx, y0 + len + u * 0.25 * R, R, 1 - u);
    }
  }
  mouth(pen, P, rx);
}

/** A small tear bead with its highlight. */
function bead(pen: Pen, x: number, y: number, R: number, a: number): void {
  const c = pen.c;
  const ga = c.globalAlpha;
  c.globalAlpha = ga * clamp(a);
  c.fillStyle = css(mix(TEAR, pen.L.key, 0.1));
  c.beginPath();
  c.moveTo(x, y - 0.07 * R);
  c.quadraticCurveTo(x + 0.05 * R, y, x, y + 0.04 * R);
  c.quadraticCurveTo(x - 0.05 * R, y, x, y - 0.07 * R);
  c.fill();
  c.fillStyle = 'rgba(255,255,255,0.9)';
  c.beginPath();
  ell(c, x - 0.012 * R, y - 0.005 * R, 0.012 * R, 0.014 * R);
  c.fill();
  c.globalAlpha = ga;
}

function mouth(pen: Pen, P: HeadPose, rx: number): void {
  const c = pen.c;
  const R = P.R;
  const fc = P.face;
  const dep = Math.cos(P.yaw);
  if (dep < -0.15) return;
  const [x0, y0] = facePt(R, 0, 0.5 + 0.06 * (P.jaw ?? 0), P.yaw, 0.97);
  const x = x0 * (rx / R) * 0.96;
  const fore = clamp(0.35 + 0.65 * dep);
  const w = 0.14 * R * fc.wide * fore * (1 - 0.25 * Math.abs(Math.sin(P.yaw)));
  const sm = fc.smile * 0.075 * R;
  const open = fc.mouth;
  const lineCol = css(mix(MOUTH, pen.L.line, 0.35));
  if (open < 0.08) {
    pen.stroke([[x - w, y0 - sm * 0.6], [x, y0 + sm * 0.5], [x + w, y0 - sm * 0.6]],
      Math.max(pen.lw * 1.4, 0.035 * R), lineCol, 0.3, 0.3, 0.35);
    return;
  }
  const d = 0.24 * R * open;
  const top = y0 - sm * 0.6 - d * 0.15;
  c.beginPath();
  c.moveTo(x - w, top);
  c.quadraticCurveTo(x, top + sm * 0.2 - d * 0.1 * (fc.smile < 0 ? -1 : 0.2), x + w, top);
  c.quadraticCurveTo(x + w * 0.95, top + d * 1.1 + sm * 0.4, x, top + d + sm * 0.5);
  c.quadraticCurveTo(x - w * 0.95, top + d * 1.1 + sm * 0.4, x - w, top);
  c.closePath();
  c.fillStyle = css(mix(MOUTH, pen.L.line, 0.15));
  c.fill();
  c.save();
  c.clip();
  c.fillStyle = css(mix(TONGUE, pen.L.key, 0.15));
  c.beginPath();
  ell(c, x, top + d + sm * 0.5, w * 0.7, d * 0.45);
  c.fill();
  c.restore();
  c.lineWidth = pen.lw * 1.2;
  c.strokeStyle = lineCol;
  c.lineJoin = 'round';
  c.stroke();
}

function brows(pen: Pen, h: HeadSpec, P: HeadPose, rx: number, hair: Tones): void {
  const R = P.R;
  const fc = P.face;
  const ek = h.eye ?? 1;
  const skin = skinTones(pen, h.skin);
  for (const e of eyesAt(h, P, rx)) {
    // close over the eye, so the brow sits under the fringe's tips; it rises and tilts with the face
    const by = e.y - (0.2 + 0.07 * ek) * R - fc.browUp * 0.07 * R;
    // screen direction from the eye toward its outer corner (away from the nose)
    const out = outward(e, P);
    const w = 0.12 * R * e.k + 0.02 * R;
    const tilt = fc.browTilt * 0.075 * R; // + raises the inner end (worry), - lowers it (resolve)
    const B: Pt[] = [[e.x - out * w, by - tilt], [e.x + out * w * 0.1, by - 0.025 * R - tilt * 0.3],
      [e.x + out * w, by + tilt * 0.45]];
    const bw = Math.max(pen.lw * 1.8, 0.06 * R);
    // a skin halo keeps the brow readable over the fringe (the manga way of drawing brows over hair)
    pen.stroke(B, bw + 2.2 * pen.lw, skin.litS, 0.25, 0.45, 0.5);
    pen.stroke(B, bw, hair.inkS, 0.25, 0.45, 0.3);
  }
}

function glasses(pen: Pen, h: HeadSpec, P: HeadPose, rx: number): void {
  const R = P.R;
  const col = css(mix(mix(h.glasses!, hex('#5A4A48'), 0.3), pen.L.line, 0.15));
  const ek = h.eye ?? 1;
  const E = eyesAt(h, P, rx);
  const c = pen.c;
  const lw = Math.max(pen.lw * 1.1, 0.032 * R);
  const gw = (e: EyeAt) => 0.2 * R * (0.5 + 0.5 * ek) * (0.45 + 0.55 * e.k) + 0.03 * R;
  c.lineWidth = lw;
  c.strokeStyle = col;
  for (const e of E) {
    const w = gw(e);
    const hh = 0.15 * R * (0.5 + 0.5 * ek) + 0.05 * R;
    c.beginPath();
    if (h.roundGlasses) ell(c, e.x, e.y, w, hh * 1.05);
    else c.roundRect(e.x - w, e.y - hh * 0.85, 2 * w, hh * 1.8, hh * 0.55);
    c.fillStyle = 'rgba(255,255,255,0.06)';
    c.fill();
    c.lineWidth = lw;
    c.strokeStyle = col;
    c.stroke();
    if (P.lod > 0.6) pen.line([[e.x + w * 0.45, e.y - hh * 0.35], [e.x + w * 0.7, e.y - hh * 0.6]], lw * 0.7,
      'rgba(255,255,255,0.45)');
  }
  if (E.length === 2) {
    const a = E[0].x < E[1].x ? E[0] : E[1];
    const b = E[0].x < E[1].x ? E[1] : E[0];
    pen.line([[a.x + gw(a), a.y - 0.02 * R], [b.x - gw(b), b.y - 0.02 * R]], lw * 0.8, col);
  }
  const s = Math.sin(P.yaw);
  if (Math.abs(s) > 0.3 && E.length) {
    const e = s > 0 ? E.reduce((m, q) => (q.x < m.x ? q : m)) : E.reduce((m, q) => (q.x > m.x ? q : m));
    const [ex, ey] = onSphere(R, -Math.sign(s) * Math.PI / 2, 0.05, P.yaw, 1);
    pen.line([[e.x - Math.sign(s) * gw(e), e.y - 0.05 * R], [ex * (rx / R), ey]], lw * 0.8, col);
  }
}
