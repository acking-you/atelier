/**
 * The cast: character specs (proportions, head, outfit) for person(). The main character is one
 * function of a continuous age, 8 to 26: proportions change smoothly (3 heads at 8, 4 at 14, 4.8
 * at 20, 5.2 at 26) and the costume is picked per stage, or forced by the scene.
 *
 *   person(F, hero(8), {...})                         // the Boy in summer clothes
 *   person(F, hero(8, {hat: true}), {..., selfLight: 1})   // the child self in his own light
 *   person(F, hero(16), {...})                        // the Teen with glasses, school tracksuit
 *   person(F, hero(20, {costume: 'gown'}), {...})     // graduation
 */
import {RGB, clamp, hex, lerp, mix} from '../core';
import type {Outfit, Spec} from './figure';
import type {HeadSpec} from './head';

export const SKIN = hex('#FADCC4');
export const SKIN_TAN = hex('#F5CDAA');
export const HAIR = hex('#4A3430');

export type Costume = 'summer' | 'winter' | 'school' | 'campus' | 'gown' | 'work';

export interface HeroOpts {
  costume?: Costume;
  hat?: boolean; // the straw hat on (the Boy) or the graduation cap (gown)
  backpack?: boolean;
  glasses?: boolean;
  headphones?: boolean;
}

const tab = (x: number, k: ReadonlyArray<readonly [number, number]>): number => {
  if (x <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) {
    if (x <= k[i][0]) return lerp(k[i - 1][1], k[i][1], (x - k[i - 1][0]) / (k[i][0] - k[i - 1][0]));
  }
  return k[k.length - 1][1];
};

/** The stage's costume at an age. */
export function costumeAt(age: number): Costume {
  return age < 12.5 ? 'summer' : age < 18 ? 'school' : age < 22 ? 'campus' : 'work';
}

export const HEIGHT_AT = (age: number): number =>
  tab(age, [[8, 128], [10, 140], [12, 152], [14, 163], [16, 171], [18, 175], [26, 176]]) * 2.1;

const OUTFITS: Record<Costume, Outfit> = {
  summer: {top: 'tee', topCol: hex('#F2D58A'), sleeve: 'short', bottom: 'shorts', bottomCol: hex('#2E3F6B'),
    shoes: 'sandal', shoeCol: hex('#6B4A3A')},
  winter: {top: 'coat', topCol: hex('#C8483E'), sleeve: 'long', bottom: 'pants', bottomCol: hex('#3B3F57'),
    shoes: 'cloth', shoeCol: hex('#33302F'), neck: 'scarf'},
  school: {top: 'track', topCol: hex('#F4F5F7'), top2: hex('#2F5FAE'), sleeve: 'long', bottom: 'track',
    bottomCol: hex('#2F5FAE'), bottom2: hex('#F4F5F7'), shoes: 'sneaker', shoeCol: hex('#F2F2EE'),
    back: 'backpack', backCol: hex('#3B4E7A')},
  campus: {top: 'hoodie', topCol: hex('#7A8450'), sleeve: 'long', bottom: 'pants', bottomCol: hex('#9EB6D2'),
    shoes: 'sneaker', shoeCol: hex('#ECEBE6'), neck: 'headphones'},
  gown: {top: 'gown', topCol: hex('#2A2E3E'), sleeve: 'wide', bottom: 'pants', bottomCol: hex('#3A3F4E'),
    shoes: 'shoe', shoeCol: hex('#2A2624'), hat: 'cap'},
  work: {top: 'shirt', topCol: hex('#A9C8E6'), sleeve: 'rolled', bottom: 'pants', bottomCol: hex('#4A4E57'),
    shoes: 'shoe', shoeCol: hex('#3A302C'), neck: 'lanyard', back: 'laptop', backCol: hex('#30343C')},
};

/** The main character at `age` (8..26). */
export function hero(age: number, o: HeroOpts = {}): Spec {
  age = clamp(age, 8, 26);
  const heads = tab(age, [[8, 3], [14, 4], [20, 4.8], [26, 5.2]]);
  const costume = o.costume ?? costumeAt(age);
  const fit: Outfit = {...OUTFITS[costume]};
  if (costume === 'summer' && o.hat) fit.hat = 'straw';
  if (costume === 'gown' && o.hat === false) fit.hat = null;
  if (o.backpack === true && !fit.back) {
    fit.back = 'backpack';
    fit.backCol = hex('#3B4E7A');
  }
  if (o.backpack === false) fit.back = null;
  if (o.headphones === false && fit.neck === 'headphones') fit.neck = null;
  const glasses = o.glasses ?? age >= 15;
  const head: HeadSpec = {
    skin: age < 13 ? SKIN_TAN : SKIN, hair: HAIR,
    style: age < 13 ? 'boy' : age < 18 ? 'short' : 'man', cowlick: true,
    eye: tab(age, [[8, 1], [14, 0.88], [20, 0.78], [26, 0.74]]),
    blush: tab(age, [[8, 0.75], [13, 0.4], [18, 0.12], [22, 0]]),
    glasses: glasses ? hex('#22222A') : null, seed: 1,
    jaw: tab(age, [[8, 0], [13, 0.15], [18, 0.5], [26, 0.75]]),
  };
  return {name: `hero${age.toFixed(1)}`, heads, h: HEIGHT_AT(age),
    build: tab(age, [[8, 1.05], [14, 0.95], [20, 1], [26, 1.04]]), head, outfit: fit, seed: 1};
}

export const BOY = hero(8, {hat: true});

// -------------------------------------------------------------------------------------------------
// the family and friends
// -------------------------------------------------------------------------------------------------
export const GRANDMA: Spec = {name: 'grandma', heads: 4.2, h: 150 * 2.1, build: 1.08,
  head: {skin: hex('#F6D3B6'), hair: hex('#C9C4C6'), style: 'bun', eye: 0.66, crinkle: true, blush: 0.25, seed: 2},
  outfit: {top: 'blouse', topCol: hex('#9DC0DE'), sleeve: 'long', bottom: 'pants', bottomCol: hex('#3D4152'),
    shoes: 'cloth', shoeCol: hex('#2C2A2C')}, seed: 2};

export const MOM: Spec = {name: 'mom', heads: 5, h: 160 * 2.1, build: 0.95,
  head: {skin: hex('#F8D8BE'), hair: hex('#3E2C2E'), style: 'ponytail', eye: 0.76, lashes: true, blush: 0.15, seed: 3, jaw: 0.45},
  outfit: {top: 'jacket', topCol: hex('#8E3442'), sleeve: 'long', bottom: 'pants', bottomCol: hex('#33384A'),
    shoes: 'shoe', shoeCol: hex('#2C2828')}, seed: 3};

export const DAD: Spec = {name: 'dad', heads: 5.3, h: 172 * 2.1, build: 1.12,
  head: {skin: hex('#F0C29C'), hair: hex('#3A2C2A'), style: 'swept', eye: 0.7, seed: 4, jaw: 0.85},
  outfit: {top: 'jacket', topCol: hex('#6F737C'), sleeve: 'long', bottom: 'pants', bottomCol: hex('#3B3A40'),
    shoes: 'shoe', shoeCol: hex('#2A2624')}, seed: 4};

/** The school friend: round face, buzz cut, the same tracksuit. */
export function pal(age = 15): Spec {
  const s = hero(age, {glasses: false});
  return {...s, name: 'pal', build: (s.build ?? 1) * 1.12, seed: 5,
    head: {...s.head, style: 'buzz', cowlick: false, round: 1, glasses: null, hair: hex('#3A302E'), seed: 5,
      skin: hex('#F4CBA6')}};
}

export const ROOMMATE_TALL: Spec = {name: 'tall', heads: 5.1, h: 186 * 2.1, build: 0.92,
  head: {skin: hex('#F6D3B6'), hair: hex('#3C2C2E'), style: 'tousled', eye: 0.74, seed: 6, jaw: 0.7},
  outfit: {top: 'sweater', topCol: hex('#C97A4A'), sleeve: 'long', bottom: 'pants', bottomCol: hex('#3D4A63'),
    shoes: 'sneaker', shoeCol: hex('#E8E4DC')}, seed: 6};

export const ROOMMATE_GLASSES: Spec = {name: 'glasses', heads: 4.7, h: 170 * 2.1, build: 1.08,
  head: {skin: hex('#F8DAC0'), hair: hex('#5A3E30'), style: 'curly', eye: 0.8, glasses: hex('#7A4E2C'),
    roundGlasses: true, seed: 7, blush: 0.15, jaw: 0.35},
  outfit: {top: 'tee', topCol: hex('#5E8F8A'), sleeve: 'short', bottom: 'pants', bottomCol: hex('#C9B48E'),
    shoes: 'sneaker', shoeCol: hex('#55525A')}, seed: 7};

export const GIRL: Spec = {name: 'girl', heads: 4.8, h: 163 * 2.1, build: 0.9,
  head: {skin: hex('#FADDC6'), hair: hex('#4A3230'), style: 'bob', eye: 0.86, lashes: true, blush: 0.35, seed: 8, jaw: 0.3},
  outfit: {top: 'cardigan', topCol: hex('#EFE3C8'), top2: hex('#FFFFFF'), sleeve: 'long', bottom: 'skirt',
    bottomCol: hex('#6D7FA6'), shoes: 'shoe', shoeCol: hex('#6A4A3C')}, seed: 8};

export const CAST = {GRANDMA, MOM, DAD, ROOMMATE_TALL, ROOMMATE_GLASSES, GIRL};

/** A colour helper for generators: a muted version of c. */
export const muted = (c: RGB, k = 0.35): RGB => mix(c, hex('#8C8E96'), k);
