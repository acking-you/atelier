/**
 * One Light per frame decides every colour: the sky, the sun, the haze that pulls far layers toward
 * the horizon colour, the key and shade tints of surfaces, the rim on people and ridges, and the
 * line colour. Mix two lights with mixLight (OKLab per colour field, linear per number).
 */
import {RGB, clamp, hex, lerp, mix} from './core';

export interface Light {
  zenith: RGB; // the sky at the top of the frame (horizon at its rest height)
  upper: RGB; // half way down the sky
  horizon: RGB; // at the horizon
  glow: RGB; // the sun's halo
  sun: RGB; // the sun's disc
  fog: RGB; // what far layers fade toward
  key: RGB; // tint of sunlit surfaces
  shade: RGB; // tint of surfaces turned away
  rim: RGB; // rim light on silhouettes and ridge tops
  line: RGB; // the darkest ink of the frame (line art is mixed from the fill toward it)
  sunX: number; // the sun across the frame, 0..1
  sunAlt: number; // sun height above the horizon in px (negative: below it)
  sunR: number;
  sunA: number; // 0 hides the disc
  glowR: number;
  glowA: number;
  fogK: number; // how fast the haze closes in with distance
  fogMax: number; // the farthest layer keeps 1 - fogMax of its own colour
  front: number; // 0 backlit ... 1 lit from behind the camera
  rimA: number;
  night: number; // 0 day ... 1 night: windows, lamps, stars, headlights
  stars: number;
  sat: number; // finish: saturation
  warm: number; // finish: -1 cold ... 1 warm
  expo: number; // finish: exposure in stops
}

type Cols = [string, string, string, string, string, string, string, string, string, string];

function L(c: Cols, n: Partial<Light>): Light {
  const [zenith, upper, horizon, glow, sun, fog, key, shade, rim, line] = c.map(hex);
  return {
    zenith, upper, horizon, glow, sun, fog, key, shade, rim, line,
    sunX: 0.62, sunAlt: 120, sunR: 46, sunA: 1, glowR: 900, glowA: 0.55, fogK: 0.9, fogMax: 0.82,
    front: 0.5, rimA: 0.6, night: 0, stars: 0, sat: 1, warm: 0, expo: 0, ...n,
  };
}

export const LIGHTS = {
  predawn: L(['#1B2447', '#3E4777', '#B98A92', '#E7A98A', '#FFE2C0', '#8C7C98', '#B7A6B8', '#3A3D63', '#E9B49C', '#1A1730'],
    {sunAlt: -40, sunA: 0, glowA: 0.45, night: 0.35, stars: 0.25, sat: 0.9, warm: -0.1, front: 0.2}),
  dawn: L(['#2E3F6E', '#7381AA', '#F4B88E', '#FFD39B', '#FFF3DC', '#E0AD94', '#FFDDB6', '#5B5C86', '#FFCF9A', '#2A2238'],
    {sunAlt: 36, sunR: 50, glowA: 0.75, glowR: 1100, fogK: 1.0, warm: 0.15, front: 0.25}),
  sunrise: L(['#3A5592', '#9EA6CC', '#FFC48C', '#FFD08A', '#FFF7E4', '#F6C7A2', '#FFE2B4', '#6A6A96', '#FFD597', '#2B2236'],
    {sunAlt: 90, sunR: 52, glowA: 0.85, glowR: 1250, fogK: 0.95, warm: 0.2, front: 0.3}),
  morning: L(['#3D7CC9', '#86B6E6', '#E3EFF4', '#FFF1D2', '#FFFDF5', '#C7DCEA', '#FFF4E2', '#7B8CAA', '#FFF0D0', '#2A2A3A'],
    {sunAlt: 260, sunR: 44, glowA: 0.5, fogK: 0.85, front: 0.6}),
  noon: L(['#2F6FC0', '#71ABE4', '#D6E9F6', '#FFF6E2', '#FFFFFF', '#C9DEEE', '#FFFDF6', '#7E90AC', '#FFFFFF', '#262A36'],
    {sunAlt: 420, sunR: 42, glowA: 0.35, fogK: 0.8, rimA: 0.3, front: 0.75}),
  afternoon: L(['#3A6FB8', '#8FB6DE', '#F2E5CB', '#FFE7B6', '#FFF7E2', '#E3D7C2', '#FFEDCC', '#7A7F9E', '#FFE3B2', '#2B2632'],
    {sunAlt: 190, sunR: 46, glowA: 0.6, fogK: 0.9, warm: 0.08, front: 0.55}),
  golden: L(['#4A5F9E', '#BC9DAA', '#FFC47C', '#FFB868', '#FFE8BA', '#EEB58C', '#FFCF98', '#6E5E8A', '#FFB972', '#33222E'],
    {sunAlt: 70, sunR: 54, glowA: 0.9, glowR: 1300, fogK: 1.0, warm: 0.25, front: 0.3, rimA: 0.85}),
  dusk: L(['#22284F', '#5C507F', '#EA906F', '#F49C6C', '#FFD0A0', '#9E768A', '#D9AFB2', '#4A4268', '#F1A282', '#1E1830'],
    {sunAlt: -20, sunA: 0, glowA: 0.6, fogK: 1.05, night: 0.35, stars: 0.1, warm: 0.1, front: 0.25}),
  blue: L(['#121C3D', '#25396C', '#6079A8', '#7C8FC0', '#DDE6FF', '#3F4F79', '#8FA3CC', '#2A3358', '#A0B6EA', '#0E1226'],
    {sunAlt: -60, sunA: 0, glowA: 0.25, fogK: 1.1, night: 0.75, stars: 0.35, warm: -0.15, front: 0.4}),
  night: L(['#060A17', '#0E1530', '#283659', '#3A4A78', '#E8EEFF', '#1D2543', '#56679A', '#18203C', '#829DD8', '#070A16'],
    {sunAlt: -200, sunA: 0, glowA: 0, fogK: 1.1, night: 1, stars: 0.4, warm: -0.1, front: 0.4}),
  overcast: L(['#8E9AA8', '#AAB4BF', '#CBD0D5', '#E4E6E8', '#F2F2F2', '#BAC1C8', '#DADEE2', '#8A93A0', '#E2E6EA', '#2E3440'],
    {sunAlt: 300, sunA: 0, glowA: 0.15, fogK: 1.15, rimA: 0.15, sat: 0.8, warm: -0.08, front: 0.6}),
  rain: L(['#5D6977', '#7E8895', '#A4ABB3', '#C2C7CC', '#E8E8E8', '#8E97A2', '#B4BCC5', '#69737F', '#C8D1DB', '#232A33'],
    {sunAlt: 300, sunA: 0, glowA: 0.1, fogK: 1.3, rimA: 0.2, sat: 0.72, warm: -0.12, front: 0.55}),
  rainNight: L(['#0A0F1C', '#151E34', '#2D3651', '#3C4868', '#DDE6FF', '#232C46', '#4A5A80', '#141B30', '#8BA7D9', '#05070E'],
    {sunAlt: -200, sunA: 0, glowA: 0, fogK: 1.25, night: 1, sat: 0.88, warm: -0.15, front: 0.4}),
  autumn: L(['#4E78B8', '#9FB9D8', '#F6DDB0', '#FFD58E', '#FFF2D6', '#E9D2AE', '#FFE4AE', '#7C7294', '#FFD38C', '#2E2428'],
    {sunAlt: 150, sunR: 48, glowA: 0.7, fogK: 0.95, warm: 0.22, front: 0.5}),
  winter: L(['#8DA2BF', '#B8C6D7', '#E6ECF1', '#F4F1EA', '#FFFFFF', '#D8E0E9', '#F3F6F9', '#93A0B6', '#FFFFFF', '#2E3444'],
    {sunAlt: 160, sunR: 40, glowA: 0.3, fogK: 1.1, rimA: 0.4, sat: 0.88, warm: -0.1, front: 0.6}),
  spring: L(['#5B93D6', '#9DC3EA', '#EAF1EC', '#FFF3DE', '#FFFDF4', '#D5E3E4', '#FFF6E8', '#7C89A6', '#FFF2DC', '#2A2C3A'],
    {sunAlt: 230, sunR: 44, glowA: 0.5, fogK: 0.85, front: 0.6}),
  indoor: L(['#C9C2B4', '#D8D1C2', '#E9E2D2', '#FFF1D6', '#FFFFFF', '#D9D2C4', '#FFF4E0', '#9A92A0', '#FFF0D6', '#2E2A30'],
    {sunAlt: 300, sunA: 0, glowA: 0, fogK: 0.6, rimA: 0.15, front: 0.7}),
  lamp: L(['#151826', '#1E2234', '#2B2E40', '#FFC77A', '#FFE7C0', '#3A3648', '#FFD9A0', '#2E2C44', '#FFC27A', '#0D0C14'],
    {sunAlt: -200, sunA: 0, glowA: 0, fogK: 0.8, night: 1, warm: 0.15, front: 0.5, rimA: 0.7}),
} satisfies Record<string, Light>;

export type LightName = keyof typeof LIGHTS;

export function light(name: LightName): Light {
  return LIGHTS[name];
}

export function mixLight(a: Light, b: Light, w: number): Light {
  w = clamp(w);
  if (w <= 0) return a;
  if (w >= 1) return b;
  const out: Record<string, unknown> = {};
  for (const k of Object.keys(a) as (keyof Light)[]) {
    const x = a[k];
    const y = b[k];
    out[k] = Array.isArray(x) ? mix(x as RGB, y as RGB, w) : lerp(x as number, y as number, w);
  }
  return out as unknown as Light;
}

/** A light that runs through keyframes [(t, light), ...] (OKLab-eased between each pair). */
export function lightPath(t: number, keys: ReadonlyArray<readonly [number, Light]>): Light {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t < keys[i][0]) {
      const [t0, a] = keys[i - 1];
      const [t1, b] = keys[i];
      const u = (t - t0) / (t1 - t0);
      return mixLight(a, b, u * u * (3 - 2 * u));
    }
  }
  return keys[keys.length - 1][1];
}
