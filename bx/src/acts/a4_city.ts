/**
 * Part 4, the city (216.416 to 278.083): STORYBOARD.md part 4, made as drawn animation: each shot is
 * one clip or two chained clips (bx/art/shots/p4_city.json) animated between key frames
 * (bx/art/spec/p4_city.json), except the towers of lit windows (236.416 to 247.5), which stay version
 * 2's code with drawn workers in them. The Man (22 to 26, work clothes) in the big city; the Boy, the
 * child self, keeps appearing in his own summer light (painted into every key frame he is in).
 *
 * Shots (seconds of the recording; LRC lines by index) and their clips:
 *   216.416  platform   cty_plat (_a -> _b): rush hour, side on across the track: tired commuters at the
 *                       edge, backs to us; the Man at the right on his phone, looks up (217.3); the
 *                       train bursts out of the tunnel on LRC 47 (216.96), runs in from the left,
 *                       stands on 219.75, doors open 220.31
 *   220.86   boarding   cty_board (_a -> _b): straight on at one door: the crowd surges in, the Man is
 *                       pushed in, turns to face out (221.97) and sees something (222.6)
 *   223.08   doorway    cty_door_1 (cty_door_a -> cty_door_m, to 226.11): inside, over his shoulder,
 *                       through the open door: the Boy still on the platform in his own light while
 *                       the crowd streams past him, turns (224.42) and walks off to the right holding
 *                       his hat on, against the crowd; the doors close on LRC 48 (226.11).
 *                       cty_door_2 (cty_door_m -> cty_door_b): his hand on the door's glass (226.55);
 *                       pull-out 227.53, the Boy carried away in the blur, the platform's end
 *                       (228.63), the tunnel's black, his reflection in the door's windows
 *   229.75   panels     the city's joys and pains on paper, on the bars (code), each panel's picture a
 *                       clip from its arrival: the video call with Grandma (cty_pan_call, 229.75), the
 *                       rented room with the cat (cty_pan_room, 231.97), the rooftop with a colleague
 *                       (cty_pan_roof, 233.08); overtime in screentone (234.19, the tower code), which
 *                       grows into the next shot
 *   236.416  tower      code: the bridge: from the Man at his office window the camera pulls back
 *                       through the glass until the tower is a grid of lit windows, each with a worker
 *                       at a desk, tower after tower (to 242.85)
 *   243.14   grid       code: LRC 51: a wall of windows; the colour drains to screentone (243.62),
 *                       window by window the workers become the same figure, him (from 244.20), the
 *                       facade falls away (245.30: rows of identical copies typing in unison), windows
 *                       again in colour on the hit (246.97)
 *   247.50   office     cty_office (_a -> _b): LRC 52: the floor at midnight in one-point perspective,
 *                       the night shift typing, empty seats, him at his desk in his monitor's glow
 *                       typing; he stops (250.86); a slow push in by code
 *   251.94   glass      cty_glass (_a -> _b, the camera moving): LRC 53: his reflection in the dark
 *                       glass; far below on the wet street under the one lamp the Boy looks up; the
 *                       camera pushes through the reflection, down to him (he smiles at 254.9)
 *   256.42   stands     cty_stands (_a -> _b): his window from outside again: he leans to the glass,
 *                       stands up (257.53), turns away (258.08) and runs off (258.5); his neighbours
 *                       keep typing; a slow push in by code
 *   259.05   arrive     cty_arrive (_a -> _b): the band has stopped: on the footbridge's walkway after
 *                       rain, side on; he comes up the top step, hurries along it and stops in its
 *                       middle, catching his breath (261.2); looks along it on LRC 55 (261.63)
 *   262.40   overpass   cty_over (_a -> _b): from behind him along the walkway: the Boy waits at its
 *                       far end, lit warm; the Man walks to him, a step a beat (262.76)
 *   265.31   smile      cty_smile (_a -> _b): the Boy, close: he smiles (266.0)
 *   267.53   meet       cty_meet (_a -> _b): on the deck, side on: the Man walks the last steps, stops
 *                       a step away (269.5), kneels, face to face; LRC 56 (270.56) the Boy lifts off
 *                       his hat and holds it out; a slow push in by code
 *   271.97   hat        cty_hat (_a -> _b): close: the Man takes it, the small hands let go (273.05),
 *                       drawn to his chest
 *   274.19   wind       cty_wind (_a -> _b): a medium: the Boy steps back two paces on the beats
 *                       (274.47, 275.03), smiling; the Man rises with the hat at his chest; the wind
 *                       rises toward the left (275.86), the lights bloom and speed lines (code), to the
 *                       hit (278.08: a5_run)
 */
import {Frame} from '../kit/frame';
import {Shot, cutsOf, sequence} from '../film/shots';
import {PART} from '../film/story';
import {boarding, doorway, platform} from './_cty_subway';
import {gridShot, standsShot, towerShot} from './_cty_tower';
import {panelsShot} from './_cty_panels';
import {glassShot, officeShot} from './_cty_night';
import {arriveShot, hatShot, meetShot, overpassShot, smileShot, windShot} from './_cty_overpass';

export const SPAN: [number, number] = [PART.city[0], PART.city[1]];

const SHOTS: Shot[] = [
  {t0: 216.416, draw: platform, name: 'platform'},
  {t0: 220.86, draw: boarding, name: 'boarding'},
  {t0: 223.08, draw: doorway, name: 'doorway'},
  {t0: 229.75, draw: panelsShot, name: 'panels'},
  {t0: 236.416, draw: towerShot, name: 'tower'},
  {t0: 243.14, draw: gridShot, name: 'grid'},
  {t0: 247.5, draw: officeShot, name: 'office'},
  {t0: 251.94, draw: glassShot, name: 'glass'},
  {t0: 256.42, draw: standsShot, name: 'stands'},
  {t0: 259.05, draw: arriveShot, name: 'arrive'},
  {t0: 262.4, draw: overpassShot, name: 'overpass'},
  {t0: 265.31, draw: smileShot, name: 'smile'},
  {t0: 267.53, draw: meetShot, name: 'meet'},
  {t0: 271.97, draw: hatShot, name: 'hat'},
  {t0: 274.19, draw: windShot, name: 'wind'},
];

/** The shots' starts, and two snaps inside the grid shot on the bridge's hits: the facade falls away
 *  (245.301) and the windows come back in colour (246.967). */
export const CUTS = [...cutsOf(SHOTS), 245.301, 246.967].sort((a, b) => a - b);

export function draw(F: Frame): void {
  sequence(F, SHOTS, SPAN[1]);
}
