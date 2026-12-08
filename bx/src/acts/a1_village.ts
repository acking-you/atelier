/**
 * Part 1, the village (0.00 to 71.45): STORYBOARD.md part 1, made of pictures (PRODUCTION.md). Shot
 * list as built, on the measured clock (bars at 0.8606 + 2.2222 m; LRC stamps 14@18.48 15@24.73
 * 16@29.13 17@33.24 19@36.21 20@42.27 21@46.45 22@50.97). Pictures: art/spec/p1_village.json.
 *
 *   A  0.00 -  9.75  dawn (_vil_dawn.ts, the road part's)
 *   B  9.75 - 18.48  the ridge run (_vil_ridge.ts), side view tracking right: clips vil_b1 (key frames
 *                    vil_b_a -> vil_b_m, to the landing after the leap at 14.75) and vil_b2 (vil_b_m ->
 *                    vil_b_b): he runs right with the Dog, leaps the ditch on 14.19, slows on 16.42, stops
 *                    at 17.5 where the ridge meets the road and waves after the dragonfly (drawn by code)
 *   C 18.48 - 24.73  departure 1 (LRC 14), clip vil_c (vil_c_a -> vil_c_b, an edit) under a slight push
 *                    in: low from behind, hand to the hat 18.75, sets off on 19.3 and walks away on the
 *                    beat, smaller down the path; the Dog gets up (20.2) and trots after him
 *   D 24.73 - 29.13  noon (LRC 15), clip vil_d (vil_d_a -> vil_d_b, an edit) under a pan up the hill: he
 *                    runs up the footpath paying out the kite, slows 26.9, turns round (27.35) and stands
 *                    facing back to it (27.75), shading his eyes; the kite climbs on the wind
 *   E 29.13 - 33.24  close from straight above (LRC 16), clip vil_e (vil_e_a -> vil_e_b, an edit) under a
 *                    slow push in, code's cloud shadows over it: on his back, arms spread, eyes closed;
 *                    the Dog pads in (29.4), lies down (30.95), flops onto its side (31.4); he smiles
 *                    (31.9) and opens his eyes (32.8)
 *                    touch: on the bar lines 29.75 and 31.97 a gust lets a handful of dandelion seeds go
 *                    from the clocks at the left edge; they rise toward us and drift right, low in the
 *                    picture, never over his face (code, dandelionSeeds)
 *   F 33.24 - 36.21  (LRC 17) clip vil_f (vil_f_a -> vil_f_b, an edit): sitting on the hilltop with the
 *                    Dog, the minibus going away up the road over the far rise (by 35.3); the Dog turns
 *                    to him (34.5), nudges his hand (35.3), his hand on its head (35.75)
 *                    touch: the same two handfuls on the same wind across the cut (the 31.97 one is in
 *                    mid-air at the cut, at the screen x it had in E), the next on the bar line 34.19;
 *                    they come in from the left above his head and float off after the minibus, smaller
 *   G 36.21 - 38.31  New Year's Eve (LRC 19, _vil_newyear.ts), clip vil_g (vil_g_a -> vil_g_b, an edit)
 *                    under a push in on the window, code's lantern glow: the four at the table; the Boy
 *                    slips down (37.45) and the others turn after him, laughing
 *     38.31 - 42.27  departure 2, clip vil_g2 (vil_g2_a -> vil_g2_b, an edit), from inside the doorway:
 *                    he runs out with his sparkler, stops (40.3) and holds it up; Dad follows (39.25);
 *                    code's fireworks on 38.31, 39.93 and the beats 73, 74, in the sky only
 *   H 42.27 - 46.45  fireworks (LRC 20), clip vil_h (vil_h_a -> vil_h_b, an edit; tail 1.5 for the
 *                    dissolve): the Boy on Dad's shoulders flinging up his arms on the bursts (the
 *                    beats 76 to 82, code's fireworks and their light), hugging Dad's head from 46.3;
 *                    Mom and Grandma in the lit doorway
 *   I 46.45 - 50.97  (LRC 21) through the smoke to the grey winter morning, clip vil_i (vil_i_a ->
 *                    vil_i_b, an edit) under a slow push in: the minibus drives in from the left and
 *                    stops (48.6), its door opens (49.0); Mom crouches (48.35) and hugs him, Dad's hand on
 *                    his head (48.9); Grandma at her gate, a hand to her chest; the Dog sits by
 *                    touch: the first snow begins as the minibus stops (48.6), a few flakes, then more,
 *                    falling on across the cut into J (_vil_newyear.ts, firstSnow)
 *   J 50.97 - 54.19  (LRC 22) plate vil_j_road: the coach drives away down the road, smaller, to the
 *                    far bend, where it turns off behind the trees of the wood (about 53.6); he runs after it, the Dog with him; he stumbles
 *                    (52.05) and stops; the Dog barks after it; Grandma walks up (52.3) and puts her
 *                    hand on his shoulder (53.45, one strip of the two); he wipes his eyes. Now clip vil_j
 *                    (afterCoachShot), the first snow falling on over it, thicker, toward the winter page
 *   K 54.19 - 63.08  the village entrance under the camphor (anchor_camphor and its seasons), one bar
 *                    each, each wiping in from the left on its bar line: summer (on the stone seat,
 *                    the Dog beside it), autumn (the rice harvest with Grandma, handing her a sheaf),
 *                    winter (in the snow by the seat; a coach goes by on the far road without
 *                    stopping), spring (twelve, walking to school with the Dog trotting beside him)
 *                    touches: summer, the ridge run's dragonfly once more, small, over the field in his
 *                    line of sight, darting in on the beats 55.30 and 55.86; spring, a pair of swallows
 *                    home over the paddies, the bottom of their swoop on beat 61.97 (_vil_newyear.ts)
 *   L 63.08 - 69.75  the growing walk (_vil_newyear.ts), side view, three chained clips: vil_l1 (vil_l_a ->
 *                    vil_l_m) he walks right at twelve, the Dog beside him, Grandma waving in her
 *                    gateway, until the near pole hides him (65.6); vil_l2 (vil_l_m -> vil_l_door) he
 *                    steps out from behind it at thirteen, the Dog sits at the village edge (66.9), the
 *                    waiting minibus's door opens (67.98), his foot on its step (68.45); vil_l3
 *                    (vil_l_door -> vil_l_b) he climbs in, looks back from the window (68.85), the door
 *                    shuts, the minibus pulls away right (69.45); Grandma waves again
 *   M 69.75 - 71.45  wide, clip vil_m (vil_m_a -> vil_m_b, an edit): the minibus drives off along the road
 *                    across the paddies, a little smaller and paler in the morning haze (the hand-off)
 */
import {Cam, Frame} from '../kit/frame';
import {TAU, W, clamp, lerp, rnd, smooth} from '../kit/core';
import {cloudShadows} from '../kit/world';
import {clipCam, clipShot} from '../kit/art';
import {cutsOf, sequence, Shot} from '../film/shots';
import {PART} from '../film/story';
import {dawn} from './_vil_dawn';
import {ridgeRun} from './_vil_ridge';
import {
  afterCoachShot, bagsShot, doorwayShot, entranceAutumn, entranceSpring, entranceSummer, entranceWinter, fireworksShot, leavingShot,
  wideBusShot, windowShot,
} from './_vil_newyear';

export const SPAN: [number, number] = [PART.village[0], PART.village[1]];

// ---- A, 0.00 - 9.75: dawn (_vil_dawn.ts) ------------------------------------------------------------

// ---- B, 9.75 - 18.48: the ridge run (_vil_ridge.ts) ---------------------------------------------------

// ---- C, 18.48 - 24.73: departure 1 (vil_c), the camera pushing in a little --------------------------
function departure(F: Frame): void {
  clipCam(F, 'vil_c', Cam.lerp(Cam.at(960, 540, 1), Cam.at(990, 560, 1.05), smooth(F.seg(18.48, 24.73))));
  F.post.vignette = 0.3;
}

// ---- D, 24.73 - 29.13: the kite over the hill (vil_d), the camera panning up the hill with him ----------
function kiteShot(F: Frame): void {
  clipCam(F, 'vil_d', Cam.lerp(Cam.at(900, 560, 1.1), Cam.at(1040, 500, 1.1), smooth(F.seg(24.73, 28.3))));
  F.post.vignette = 0.25;
}

// ---- E, 29.13 - 33.24: on his back in the grass, seen from above (vil_e), a slow push in -----------------
function grassShot(F: Frame): void {
  clipCam(F, 'vil_e', Cam.at(960, 540, 1.02 + 0.07 * smooth(F.seg(29.13, 33.24))));
  cloudShadows(F, {y0: 0, y1: 1080, a: 0.28, scale: 1.4, seed: 2});
  // from the clocks at the left edge of the take (x 40 to 180, y 560 to 920), under the push in
  F.layer(1, () => dandelionSeeds(F, {from: [40, 560, 180, 920], grow: 1.3, top: true, size: 10}));
}

// ---- F, 33.24 - 36.21: the road out of the village (vil_f) ------------------------------------------------
function roadShot(F: Frame): void {
  clipShot('vil_f')(F);
  // in from the left edge in the band of the blue hills (y 430 to 500: white on the clouds is lost), above
  // his head (the top of his hair is at y 545), over the tree and away toward the far road
  F.screen(() => dandelionSeeds(F, {from: [-70, 440, -20, 490], grow: -0.42, top: false, v: [250, 2], size: 15}));
}

// ---- the dandelion seeds of E and F ------------------------------------------------------------------------
/** The bar lines on which a gust lets a handful go (the second is still in the air at the cut to F, the third
 *  is F's own). */
const SEED_BARS = [29.75, 31.97, 34.19];
interface SeedOpts {
  from: readonly [number, number, number, number]; // where they let go
  grow: number; // change of size over four seconds (rising toward the lens +, going away into the land -)
  top: boolean; // seen from above (a round head) or from the side (an open fan over the stalk)
  v?: readonly [number, number]; // the breeze, px/s; the gust doubles it at the release and dies in a second
  size: number; // radius of a seed's head at its release, px
}

/** A handful of dandelion seeds on each of SEED_BARS, carried right on the wind, swaying; in the current
 *  layer's units. Five a handful, a few tenths apart; the same seed index makes the same seed in E and F, so
 *  that a handful crosses the cut at the screen x it had. */
function dandelionSeeds(F: Frame, o: SeedOpts): void {
  const c = F.ctx;
  const [vx, vy] = o.v ?? [210, 16];
  SEED_BARS.forEach((bt, bi) => {
    for (let j = 0; j < 5; j++) {
      const q = bi * 131 + j * 17 + 7;
      const age = F.t - bt - 0.45 * rnd(q, 1);
      if (age <= 0 || age > 9) continue;
      const k = 0.8 + 0.4 * rnd(q, 2);
      const run = (age + 0.9 * (1 - Math.exp(-age / 0.9))) * k;
      const x = lerp(o.from[0], o.from[2], rnd(q, 3)) + vx * run + 16 * Math.sin(age * 1.3 + q);
      const y = lerp(o.from[1], o.from[3], rnd(q, 4)) + vy * run + 11 * Math.sin(age * 0.9 + q * 0.7);
      if (x < -60 || x > W + 60) continue;
      const s = o.size * (0.8 + 0.4 * rnd(q, 5)) * Math.max(0.3, 1 + (o.grow * age) / 4);
      pappus(c, x, y, s, 0.35 * Math.sin(age * 1.1 + q), clamp(age / 0.5) * 0.85, o.top);
    }
  });
}

/** One seed: a soft white puff of fine hairs (round seen from above, an open fan over its stalk seen from the
 *  side) with the brown seed at its foot; a little out of focus, as a thing close to the lens is. */
function pappus(c: CanvasRenderingContext2D, x: number, y: number, s: number, rot: number, a: number,
  top: boolean): void {
  const cy = top ? 0 : -s * 0.5;
  const hub = top ? 0 : -s * 0.12;
  c.save();
  c.translate(x, y);
  c.rotate(rot);
  c.globalAlpha *= a;
  c.filter = 'blur(0.6px)';
  const g = c.createRadialGradient(0, cy, 0, 0, cy, s);
  g.addColorStop(0, 'rgba(255,253,244,0.42)');
  g.addColorStop(0.6, 'rgba(255,253,244,0.2)');
  g.addColorStop(1, 'rgba(255,253,244,0)');
  c.fillStyle = g;
  c.beginPath();
  c.arc(0, cy, s, 0, TAU);
  c.fill();
  c.strokeStyle = 'rgba(255,252,240,0.55)';
  c.lineWidth = Math.max(0.5, s * 0.04);
  c.lineCap = 'round';
  c.beginPath();
  const n = top ? 18 : 11;
  for (let i = 0; i < n; i++) {
    const ang = top ? ((i + 0.4 * rnd(i, 2)) / n) * TAU : -Math.PI / 2 + (i - (n - 1) / 2) * 0.27;
    const r = s * (0.7 + 0.35 * rnd(i, 3));
    c.moveTo(0, hub);
    c.lineTo(Math.cos(ang) * r, hub + Math.sin(ang) * r * (top ? 1 : 0.7));
  }
  c.stroke();
  if (!top) {
    c.strokeStyle = 'rgba(236,228,208,0.7)';
    c.beginPath();
    c.moveTo(0, hub);
    c.lineTo(0, s * 0.45);
    c.stroke();
  }
  c.fillStyle = 'rgba(118,92,58,0.8)';
  c.beginPath();
  c.ellipse(0, top ? 0 : s * 0.5, s * (top ? 0.08 : 0.06), s * (top ? 0.08 : 0.13), 0, 0, TAU);
  c.fill();
  c.restore();
}

const SHOTS: Shot[] = [
  {t0: 0, draw: dawn, name: 'dawn'},
  {t0: 9.75, draw: ridgeRun, name: 'ridge run', enter: {kind: 'dissolve', dur: 0.9}},
  {t0: 18.48, draw: departure, name: 'departure 1'},
  {t0: 24.73, draw: kiteShot, name: 'kite'},
  {t0: 29.13, draw: grassShot, name: 'grass'},
  {t0: 33.24, draw: roadShot, name: 'the road'},
  {t0: 36.21, draw: windowShot, name: 'new year window'},
  {t0: 38.31, draw: doorwayShot, name: 'departure 2'},
  {t0: 42.27, draw: fireworksShot, name: 'fireworks'},
  {t0: 46.45, draw: bagsShot, name: 'the coach', enter: {kind: 'dissolve', dur: 1.4}},
  {t0: 50.97, draw: afterCoachShot, name: 'after the coach'},
  {t0: 54.19, draw: entranceSummer, name: 'summer', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 56.42, draw: entranceAutumn, name: 'autumn', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 58.64, draw: entranceWinter, name: 'winter', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 60.86, draw: entranceSpring, name: 'spring', enter: {kind: 'wipe', dur: 0.7, dir: 1, soft: 120}},
  {t0: 63.08, draw: leavingShot, name: 'leaving', enter: {kind: 'dissolve', dur: 0.8}},
  {t0: 69.75, draw: wideBusShot, name: 'minibus away'},
];

export const CUTS = cutsOf(SHOTS);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
