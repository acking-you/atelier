/**
 * The city's joys and pains as manga panels on paper (229.75 to 236.416): a helper of a4_city. The
 * panels arrive on the bars (version 2's device); their pictures are bx/art/spec/p4_city.json's.
 *
 *   229.75  the video call (clip cty_pan_call): his hand holds his new phone, and on its screen
 *           Grandma, her phone far too close to her face, laughs, talks and waves. Joy, colour.
 *   231.97  the rented room at dusk (clip cty_pan_room): he sits on the foot of the bed by the window
 *           and the cat on the sill leans its head into his hand. Joy, colour.
 *   233.08  the rooftop at dusk (clip cty_pan_roof): he and a colleague at the rail; their cans knock
 *           together on 233.64. Joy, colour.
 *   234.19  overtime: his window at midnight (the tower shot's first picture). Pain, screentone; from
 *           235.30 it grows over the page, its colour coming back, until it is the tower shot's first
 *           frame (236.416), so the cut into the bridge does not show.
 */
import {Cam, Frame} from '../kit/frame';
import {lerp, smoother} from '../kit/core';
import {Panel, Rect, panels} from '../kit/fx';
import {clipShot} from '../kit/art';
import type {Clock} from '../film/shots';
import {overtime} from './_cty_tower';

const T_CALL = 229.75;
const T_ROOM = 231.97;
const T_ROOF = 233.08;
const T_OVER = 234.19;
const T_GROW: [number, number] = [235.3, 236.416];
const R_CALL: Rect = [70, 150, 760, 560];
const R_ROOM: Rect = [790, 150, 1850, 560];
const R_ROOF: Rect = [70, 590, 1130, 930];
const R_OVER: Rect = [1160, 590, 1850, 930];
const FULL: Rect = [0, 0, 1920, 1080]; // exactly the frame: the picture at scale 1, as the tower shot draws it

export function panelsShot(F: Frame, s: Clock): void {
  const t = F.t;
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

// ---- the three pictures of joy: clips that start as their panels arrive ---------------------------------------
const videoCall = clipShot('cty_pan_call');
const roomWithCat = clipShot('cty_pan_room');
const rooftop = clipShot('cty_pan_roof');
