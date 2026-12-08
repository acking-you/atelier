/**
 * Part 4, the city (216.416 to 278.083): STORYBOARD.md part 4. The Man (22 to 26, work clothes) in
 * the big city; the Boy, the child self, keeps appearing in his own summer light.
 *
 * Shots (seconds of the recording; LRC lines by index):
 *   216.416  platform   rush hour down the platform; the train bursts out of the tunnel on LRC 47
 *                       (216.96) and runs in on a rush of wind, stands on 219.75, doors open 220.31
 *   220.86   boarding   side on at one door: the crowd surges, the Man is pushed in, turns to face out
 *   223.08   doorway    inside over his shoulder: the Boy still on the platform, turns and walks off
 *                       against the crowd holding his hat; doors close on LRC 48 (226.11), hand on the
 *                       glass, pull-out 227.53, a smear of yellow, the tunnel's black and his reflection
 *   229.75   panels     the city's joys and pains on paper, on the bars: the video call with Grandma on
 *                       her new phone (229.75), the rented room with the cat (231.97), the rooftop with a
 *                       colleague (233.08), overtime in screentone (234.19), which grows into the next shot
 *   236.416  tower      the bridge: from the Man at his office window (he stops typing, sits back and
 *                       looks out) the camera pulls back through the glass until the tower is a grid of
 *                       lit windows, each with a figure at a desk, tower after tower (to 242.85)
 *   243.14   grid       LRC 51: a wall of windows; the colour drains to screentone (243.62), window by
 *                       window the workers become the same figure (from 244.20), the facade falls away
 *                       (245.30: rows of identical copies typing in unison), windows again in colour on
 *                       the hit (246.97)
 *   247.50   office     LRC 52: the floor at midnight in one-point perspective, everyone typing on the
 *                       beat, the seat opposite him empty, his monitor's glow; a slow push in on him
 *   251.94   glass      LRC 53: his reflection in the dark glass; far below on the wet street under the
 *                       one lit lamp the Boy looks up; the camera pushes through the reflection, down
 *                       to him (he smiles a little at 254.9)
 *   256.42   stands     his window from outside again: he has seen the Boy; stands up (257.53), the chair
 *                       rolls back, he turns and runs off (258.5); his neighbours keep typing
 *   259.05   arrive     the band has stopped: he runs up the overpass's stairs after rain, stops at the
 *                       top bent over, breathing hard; looks up on LRC 55 (261.63)
 *   262.40   overpass   wide: the bridge over the river of car lights; the Boy waits at the left end,
 *                       lit warm; the Man straightens and walks to him (262.76)
 *   265.31   smile      the Boy, close: he smiles
 *   267.53   walk       the two of them: the Man walks the last steps slowly and kneels, face to face
 *   270.56   hat        LRC 56: the Boy takes off his straw hat and holds it out in both hands
 *   271.97   hands      close: the Man takes it, the small hands let go (273.05), drawn to his chest
 *   274.19   wind       the Boy steps back two paces, smiling; the Man rises with the hat at his chest;
 *                       the wind rises toward the left, the lights bloom, to the hit (278.08: a5_run)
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
