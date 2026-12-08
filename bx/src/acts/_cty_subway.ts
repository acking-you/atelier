/**
 * The city part's underground (216.416 to 229.75): helpers of a4_city. Every shot is a clip
 * (bx/art/shots/p4_city.json, key frames in bx/art/spec/p4_city.json).
 *
 *   platform  216.416  cty_plat: rush hour, side on across the track: tired commuters wait at the edge
 *                      with their backs to us; the Man at the right on his phone. The train bursts out of
 *                      the tunnel on the voice (216.96), runs in from the left and stands on 219.75; its
 *                      doors open on 220.31. He looks up as its light comes (217.3).
 *   boarding  220.86   cty_board: at one door, straight on: the crowd surges in, the Man is pushed into
 *                      the car, turns in the doorway to face out (221.97), and sees something (222.6).
 *   doorway   223.08   cty_door_1: inside, over his shoulder, through the open doorway: the Boy stands
 *                      still on the platform in his own light while the crowd hurries past, turns
 *                      (224.42) and walks off along it to the right holding his hat on; the doors close
 *                      on LRC 48 (226.11). cty_door_2: his hand comes up onto the door's glass (226.55);
 *                      the train pulls out (227.53), the platform slides away faster and faster, the
 *                      Boy a smear of yellow; the platform's end passes (228.63) and the tunnel's black
 *                      turns the windows into a mirror: his face, his hand on it.
 */
import {clipShot} from '../kit/art';

export const platform = clipShot('cty_plat');
export const boarding = clipShot('cty_board');
export const doorway = clipShot('cty_door_1', 'cty_door_2');
