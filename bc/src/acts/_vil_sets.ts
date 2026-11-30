/**
 * The village's recurring places as compositions (worker vil), built from the world kit and
 * sets/village: the village road (the bus, the growing walk, the ending's road), the village
 * entrance under the camphor tree (the four seasons) and the house's yard on New Year's night.
 * Each draws the whole background for its time; the shot adds people and moving things.
 *
 * Every composition takes k, the scale the people are drawn at on the road plane (p = 1): sets
 * beside them take setM(k) world units per metre, so a door is a door's height to a person.
 */
import type {Frame} from '../kit/frame';
import {clamp, hex, lerp} from '../kit/core';
import {
  SeasonV, clouds, grass, ground, groundY, hills, mist, paddies, range, riceRow, sky, smoke, tree, village,
} from '../kit/world';
import {courtyardGate, firecrackerPaper, roadPoles, stoneSeat, villageHouse, villageRoad} from '../kit/sets/village';
import type {GateAnchors, HouseAnchors} from '../kit/sets/village';
import {setM} from './_vil_kit';

export interface RoadOpts {
  k?: number; // people scale (default 0.62)
  season?: SeasonV;
  frost?: number;
  paper?: number; // red firecracker paper on the road (the morning after New Year)
  gate?: number | null; // x (layer 1) of Grandma's gate, or null
  smoke?: number; // chimney smoke from the far village and the gate's house
  cloud?: 'fair' | 'grey' | 'clear';
  mist?: number;
  /** Depth of the row of houses behind the road (default 0.5; further back leaves more sky). */
  rowP?: number;
  /** Extra things in the far field (layer 0.5 houses' plane), drawn before the near ground. */
  mid?: () => void;
}

/** House positions of the road's mid row (layer 0.5 units) and their seeds: irregular gaps. */
const ROW: ReadonlyArray<readonly [number, number, 1 | 2]> = [
  [-2350, 5, 2], [-1500, 8, 2], [-980, 2, 1], [-120, 11, 2], [1100, 14, 2], [1720, 3, 1], [2600, 6, 2],
  [3300, 9, 2], [4500, 12, 1], [5200, 7, 2], [6400, 4, 2], [7100, 13, 1], [8200, 10, 2],
];

/** The village road, side view: sky, far hills, the village beyond the paddies, a row of houses
 *  and trees behind the road, poles and wires, the packed-earth road. Returns the road line
 *  (layer 1 y where feet go) and Grandma's gate when asked for. world() first (hor ~500, g ~360). */
export function roadSet(F: Frame, o: RoadOpts = {}): {yRoad: number; gate: GateAnchors | null; chimney: [number, number] | null} {
  const k = o.k ?? 0.62;
  const cl = o.cloud ?? 'fair';
  sky(F);
  if (cl !== 'clear') {
    clouds(F, {p: 0.04, kind: 'cumulus', n: 4, y0: 120, y1: 330, size: 0.9, tower: cl === 'grey' ? 0.1 : 0.3, seed: 12,
      dark: cl === 'grey' ? 0.35 : 0});
    clouds(F, {p: 0.06, kind: 'stratus', n: 4, y0: 360, y1: 440, seed: 13, alpha: 0.8});
  }
  range(F, 0.09, {height: 210, seed: 6, mist: 0.7});
  hills(F, 0.2, {height: 90, seed: 7, trees: 0.7});
  const far = village(F, 0.28, {seed: 3, x0: -3000, x1: 9000, density: 0.55, trees: 0.8});
  if ((o.smoke ?? 0) > 0) {
    F.layer(0.28, () => far.slice(0, 6).forEach(([x, y], i) => i % 2 === 0 &&
      smoke(F, x, y, {h: 90, w: 4, alpha: 0.3 * (o.smoke ?? 0), seed: i})));
  }
  const pm = o.rowP ?? 0.5;
  paddies(F, {p0: 0.28, p1: pm + 0.02, seed: 9, frost: o.frost ?? 0, mist: o.mist ?? 0.3});
  if ((o.mist ?? 0.3) > 0) mist(F, 0.32, {h: 50, alpha: 0.45 * (o.mist ?? 0.3), seed: 6});
  const mm = setM(k) * pm;
  const yM = groundY(F, pm);
  F.layer(pm, () => {
    const [l, , r] = F.view(pm, 400);
    const s = pm / 0.5;
    ROW.forEach(([x, sd, fl], i) => {
      const X = x * s;
      if (X > r || X + 1400 * s < l) return;
      if (i % 3 === 1) tree(F, X - 160 * s, yM + 6, {kind: i % 2 ? 'camphor' : 'broadleaf', h: (330 + 60 * (i % 2)) * s,
        seed: sd, lit: 0.8});
      villageHouse(F, X, yM, {m: mm, seed: sd, floors: fl});
    });
    o.mid?.();
  });
  ground(F, pm, 1.4, {col: (p) => lerp3(p, hex('#8E9A62'), hex('#A39272'))});
  F.layer(0.72, () => {
    const y = groundY(F, 0.72);
    grass(F, -6000, 20000, y + 2, {h: 26, density: 0.7, seed: 3, frost: o.frost});
  });
  riceRow(F, 0.8, {y: groundY(F, 0.8) + 4, h: 34, seed: 5});
  F.layer(0.88, () => roadPoles(F, -6000, 20000, groundY(F, 0.88), {m: setM(k) * 0.88, seed: 4, gap: 26}));
  let gate: GateAnchors | null = null;
  let chimney: [number, number] | null = null;
  const yR = groundY(F, 1);
  F.layer(1, () => {
    if (o.gate !== undefined && o.gate !== null) {
      const m = setM(k);
      const h: HouseAnchors = villageHouse(F, o.gate - 7.2 * m, yR - 0.75 * m, {m: m * 0.98, seed: 21, floors: 2, bays: 3,
        roof: 'tile', depth: 0});
      chimney = [h.rect.x + h.rect.w * 0.78, h.roofY];
      gate = courtyardGate(F, o.gate, yR - 0.1 * m, {m, wallL: 3.4, seed: 5});
    }
    villageRoad(F, -6000, 20000, yR - 18, yR + 420, {seed: 3, wet: 0.15, m: setM(k)});
    if ((o.paper ?? 0) > 0) firecrackerPaper(F, F.ctx, -800, 2600, yR - 8, 120, {m: setM(k), seed: 2, density: o.paper});
  });
  return {yRoad: yR + 26, gate, chimney};
}

function lerp3(p: number, a: readonly [number, number, number], b: readonly [number, number, number]) {
  const w = clamp((p - 0.5) / 0.5);
  return [lerp(a[0], b[0], w), lerp(a[1], b[1], w), lerp(a[2], b[2], w)] as const;
}

// ---- the village entrance under the camphor ------------------------------------------------------------
export interface EntranceOpts {
  season: SeasonV;
  snow?: number;
  k?: number;
}

/** The entrance's layout (layer 1 x): the camphor's trunk, the stone seat; the far road's depth and
 *  the scale of things on it (m, units per metre: as small as the far village, not to the people). */
export const ENTRANCE = {tree: 360, seat: 600, farP: 0.32, farM: 11, k: 1.05};

/** The village entrance, close: the great camphor's trunk at the left with its crown over the top
 *  of the frame, the stone seat at its foot, the village road in front, and past the paddies a far
 *  road (where the coach goes by), the village and the hills. world() first (hor ~520, g ~270).
 *  `mid` draws things in the field (layers between farP and 1) before the near road and the tree.
 *  Returns the seat line, the near road's foot line and the far road's (layer farP). */
export function entranceSet(F: Frame, o: EntranceOpts & {mid?: () => void}): {
  seat: [[number, number], [number, number]]; yRoad: number; yFar: number} {
  const k = o.k ?? ENTRANCE.k;
  const snow = o.snow ?? 0;
  sky(F);
  clouds(F, {p: 0.05, kind: 'cumulus', n: 3, y0: 180, y1: 330, size: 0.9, tower: snow > 0 ? 0.1 : 0.5, seed: 5,
    dark: snow > 0 ? 0.35 : 0});
  range(F, 0.12, {height: 170, seed: 4, mist: 0.5});
  hills(F, 0.25, {height: 110, seed: 6});
  village(F, 0.3, {seed: 8, x0: 1100, x1: 2600, density: 0.5, trees: 0.8});
  paddies(F, {p0: 0.3, p1: 0.97, seed: 3, frost: snow * 0.9});
  // the far road across the fields: a pale line with tiny poles
  const pf = ENTRANCE.farP;
  const yF = groundY(F, pf);
  F.layer(pf, () => {
    villageRoad(F, -4000, 8000, yF - 4, yF + 6, {seed: 9, wet: 0.05, m: ENTRANCE.farM});
    roadPoles(F, 1250, 8000, yF - 3, {m: ENTRANCE.farM, seed: 11, gap: 30});
  });
  o.mid?.();
  const yR = groundY(F, 1);
  F.layer(1, () => {
    villageRoad(F, -2000, 5000, yR - 10, yR + 420, {seed: 6, wet: 0.1, m: setM(k)});
    tree(F, ENTRANCE.tree, yR + 6, {kind: 'camphor', h: 1050, seed: 3, snow, season: o.season});
  });
  let seat: [[number, number], [number, number]] = [[0, 0], [0, 0]];
  F.layer(1, () => {
    seat = stoneSeat(F, ENTRANCE.seat, yR + 30, {m: setM(k), len: 2.2, seed: 2}).seat as [[number, number],
      [number, number]];
  });
  return {seat, yRoad: yR + 30, yFar: yF};
}
