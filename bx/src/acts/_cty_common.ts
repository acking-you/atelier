/**
 * Shared by the city part's helpers (a4_city): the lights of the city that version 2's code effects
 * still use (the towers of lit windows), the Man's size at his desk and two time windows.
 */
import {LIGHTS, Light} from '../kit/light';
import {clamp, hex} from '../kit/core';
import {Spec, hero} from '../kit/people';

/** The Man at 24 at his desk: only his size is used now (the drawings are cty_man_desk). */
export const MAN_DESK: Spec = (() => {
  const m = hero(24);
  return {...m, outfit: {...m.outfit, back: null}};
})();

/** Version 2's child self bareheaded and the light of its underground: kept for src/proofs/cty_*.ts. */
export const BOY_BARE: Spec = hero(8);
export const SUBWAY: Light = {
  ...LIGHTS.indoor, zenith: hex('#9FB2AC'), upper: hex('#BCCCC6'), horizon: hex('#CFDAD4'), glow: hex('#F2FAF4'),
  fog: hex('#A3B6B0'), key: hex('#EEF8F0'), shade: hex('#6C7E82'), rim: hex('#F4FFF8'), line: hex('#18242A'),
  front: 0.72, rimA: 0.25, sat: 0.84, warm: -0.12, expo: 0, sunX: 0.7,
};

/** The office tower at night, the street below, the overpass after rain. */
export const CITY_NIGHT: Light = {...LIGHTS.night, upper: hex('#16203F'), horizon: hex('#33406A'), fog: hex('#232C4C'),
  key: hex('#8FA4D4'), shade: hex('#1A2240'), sat: 0.92};
export const WET_NIGHT: Light = {...LIGHTS.rainNight, horizon: hex('#3A4568'), fog: hex('#2A3352'), key: hex('#9AACD8'),
  rim: hex('#FFD9A0'), rimA: 0.75, sunX: 0.3, sat: 0.95};

/** 0 before a, 1 after b, eased: a time window that blends two states. */
export const win = (t: number, a: number, b: number): number => {
  const u = clamp((t - a) / (b - a));
  return u * u * (3 - 2 * u);
};

/** A decaying gust: 0 before t0, up over rise seconds, then back down with time constant tau. */
export function gust(t: number, t0: number, rise = 0.25, tau = 0.9): number {
  if (t < t0) return 0;
  const u = t - t0;
  return u < rise ? win(u, 0, rise) : Math.exp(-(u - rise) / tau);
}
