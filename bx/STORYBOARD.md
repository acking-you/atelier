# 《不重逢》 storyboard

Times are seconds of the recording, measured (`data/timeline.json`); bar lines fall at
0.8606 + 2.2222 m. Lyric lines are named by their 0-based LRC index and stamp, and paraphrased
only. Five parts (`src/acts/`), one time span each; a part may cut inside its span on bar lines or
line stamps. Each part ends on the picture the next one starts from (the hand-offs at the end).
This is the plan the film was built from; the shot list as built, with its exact times and the
places where a row was split or simplified, is the header of each part's file.

Changed from version 2 at the owner's word (2026-12-02): the two moments that were close-ups of a
face looking into the lens (LRC 32 at 106.32, LRC 45 at 196.95) now belong to the child self; and
every vehicle leaves by driving (out of the frame, or down its road until something hides it),
never by fading or shrinking on the spot.

Cast (designs in `src/kit/people/cast.ts`): **Boy** (the narrator at 8 to 12; also 他, the child
self, who keeps his own summer light), **Teen** (13 to 18; glasses from 15), **Student** (18 to 22),
**Man** (22 to 26), **Grandma**, **Mom**, **Dad**, **Dog** (大黄, a yellow village dog), **Pal**
(the school friend), **Roommates** (two), **Girl** (first love), commuters and crowds.

## Part 1, the village (0.000 to 71.45): `a1_village`

| Time | Music | Picture |
| --- | --- | --- |
| 0.00 - 9.75 | intro | Black fades up (to 2.5) on a dawn sky, clouds lit pink from below, a few birds; the camera tilts down to misty paddies and far mountains, reaching the horizon at 9.75. The title and artist (from meta.json) fade in at 3.08, out by 9.0, in the sky. |
| 9.75 - 18.48 | intro | The field ridge, side view, the camera tracking right. The Boy (yellow tee, navy shorts, straw hat) runs in from the left after a dragonfly, the Dog bounding beside him; he leaps the irrigation ditch on 14.19 (lands about 14.75), laughing; slows on 16.42, stops where the ridge meets the long village road (17.5). |
| 18.48 - 24.73 | LRC 14, sets out | **Departure motif 1**: from behind and low, the Boy at the head of a ridge path that runs into the shining fields; he sets off down it, the Dog trotting after (steps on the beat), small in a big morning. |
| 24.73 - 29.13 | LRC 15, a sunny world | Wide, noon, towering cumulus: the Boy runs up the hill above the paddies paying out a kite (red and yellow diamond, long tail); it climbs on the wind. |
| 29.13 - 33.24 | LRC 16, no walls | Close: the Boy on his back in the hilltop grass, arms spread, the kite string round a finger, eyes closed, smiling; grass swaying; cloud shadows sliding over him; the Dog flops down beside him. |
| 33.24 - 36.21 | LRC 17, nowhere to go | He sits up; past his shoulder the village road runs away to the hills; a long-distance bus, tiny, raises dust far off; his face goes quiet; the Dog nudges his hand. |
| 36.21 - 42.27 | LRC 19, sets out | **Departure motif 2**: New Year's Eve, a cold clear night. The house: red lanterns, red door strips (no characters), a warm window with Mom, Dad, Grandma and the Boy at the table; the Boy bursts out into the yard with a sparkler, Dad following. |
| 42.27 - 46.45 | LRC 20, fireworks | The Boy on Dad's shoulders, Mom and Grandma in the doorway; fireworks bloom over the roofs on the measured hits, colour on their faces; the Boy's open-mouthed wonder. |
| 46.45 - 50.97 | LRC 21, collapse in calm | The last sparks drift down and go out; through the smoke to the next morning: grey winter dawn at the village road, red firecracker paper on frosty ground; Mom and Dad with big woven bags; the bus pulls up; Mom crouches and hugs the Boy; the Dog sits by. |
| 50.97 - 54.19 | LRC 22, giving up | The bus leaves to the right; the Boy runs after it, the Dog barking alongside; he stumbles, stops; the bus shrinks; his shoulders drop; Grandma's hand on his shoulder; he wipes his eyes. |
| 54.19 - 63.08 | inter1 | The village entrance under the great camphor tree, one composition, a season every two bars, each wiping in from the left like a turned page: summer (the Boy and the Dog on the stone seat watching the road), autumn (gold paddies, Grandma harvesting, the Boy helping, taller), winter (bare tree, snow, a padded coat, a bus that passes without stopping), spring (blossom, the Boy at 12 with a school bag). |
| 63.08 - 71.45 | inter1 | **The growing walk**: sunrise; he walks right along the village road with a bedroll and a red washbasin, a little older each time he passes behind a utility pole (12 to 13); Grandma waves at the gate; the Dog runs alongside and stops at the village edge; the minibus waits; he climbs in; it drives off right into the haze. |

## Part 2, the school (71.45 to 127.527): `a2_school`

| Time | Music | Picture |
| --- | --- | --- |
| 71.45 - 77.77 | LRC 24, sets out | **Departure motif 3**: the county-town bus station; the Teen (13, blue-and-white tracksuit, backpack, bedroll) steps down and, from behind, faces the town: shop signs (abstract), motorbikes, the school gate at the end of the street; he walks toward it. |
| 77.77 - 82.59 | LRC 25, the wrong stop | Three manga panels on paper, arriving on 78.64, 80.86 and 81.7: the ranking board (a long column of bars, his near the bottom, screentone grey); the eye chart and his first glasses going on (a blink); the huge school building with the tiny Teen at its foot. |
| 82.59 - 87.02 | LRC 26, can't go back | The dorm at night, eight bunks, moonlight; the Teen on a top bunk looks at his phone (no call), turns to the wall; from the next bunk the Pal (round face, buzz cut) holds out a bag of snacks; the Teen hesitates, smiles, takes one. |
| 87.02 - 89.80 | LRC 27 | Evening self-study: rows of bent heads under fluorescent tubes, test books stacked like city blocks on every desk; the Teen's pen; the moon in the window. |
| 89.80 - 96.12 | LRC 29, everyone like this? | Morning exercises: hundreds of students in the same tracksuit doing the same moves on the beat; the camera pulls back from the Teen until he is one dot among many. |
| 96.12 - 100.36 | LRC 30, fate | Sunset: the school building's shadow sweeps across the playground toward the Teen and the Pal at the edge of the basketball court; the building looms like a mountain of paper. |
| 100.36 - 106.32 | LRC 31, fate | Two shots, cut on the bar 103.08. From behind and low: the two ride away down the river road toward the low sun, out of the school building's shadow on the bar 100.86, the river's glitter path beside them, their long shadows stretching back to the lens; the Pal pulls ahead and looks back laughing. Side on, tracking with the race: the near verge streams past out of focus, the Pal on the far lane; the Teen stands on the pedals on 103.08, the camera closes in and he passes the Pal at about 104.1, backlit, long shadows trailing. |
| 106.32 - 107.53 | LRC 32, look at me | The Teen has braked at the bend of the river road and looks back the way they came, seen from behind his shoulder: far back on the empty road, small in the long light, the Boy stands watching him go, in his own summer light. The road and the child are the picture; the Teen is its near edge. Held for the two words. |
| 107.53 - 118.64 | lift1 | The exam (18, glasses): June heat; the wall clock ticks on the beats; the pen; sweat; the fan; the light whitening; the final bell on 116.42. |
| 118.64 - 127.527 | lift1 | The school building, wide: windows fly open, students throw their test papers out; hundreds of white sheets flood the blue sky like a flock of birds; the Teen and the Pal at a window, laughing; the camera rises with the papers; a sheet flies into the lens and the frame is white on 127.52. |

## Part 3, leaving and the campus (127.527 to 216.416): `a3_campus`

| Time | Music | Picture |
| --- | --- | --- |
| 127.527 - 137.29 | ch1, LRC 34 | Out of the white: the county station in late-summer gold; the green train; Grandma on the platform waving; the Student (18) waves from a window; the train pulls out right. Inside, side view: he sits at the window; his childhood slides past in deep parallax (paddies, the camphor tree, the village roofs); out in the rice, running the other way along a ridge against the wind, holding his straw hat on, is the Boy (他, in his own light). The Student sees him, puts a hand on the glass, does not call out; the Boy runs on and is gone. |
| 137.29 - 147.527 | LRC 35, never meet again | The train dives into a tunnel; dark; tunnel lamps pass on the beats; in the black window his reflection; for two beats the reflection is the Boy's face; then only his own. |
| 147.527 - 162.79 | inter2 | Out into a big city morning; the university gate; the ginkgo avenue in autumn, leaves falling gold on the beats; the Student (olive hoodie) cycles down it with two Roommates (tall one with a guitar, one with round glasses), laughing. |
| 162.79 - 168.61 | LRC 37, sets out | **Departure motif 4**: the ginkgo avenue at golden hour from behind; he walks away down it into the light. |
| 168.61 - 173.37 | LRC 38, the price of freedom | The dorm at night: hotpot, the guitar, the Roommates laughing; his phone lights up with Grandma's call (her face as the caller picture); he silences it with a smile and turns back; the camera stays on the dark screen. |
| 173.37 - 178.09 | LRC 39, a luxurious wish | The campus lake at night; the Student and the Girl (short bob, cream cardigan) on a bench sharing earphones; in the water below, beside their reflections, the reflection of the Boy sitting at the water's edge (nobody sits there). |
| 178.09 - 180.93 | LRC 40, the erased fairy tale | Close: his old sketchbook (crayon drawings: the Dog, the kite, the fields); he closes it, puts it in a box, slides the box under the bed into the dark. |
| 180.93 - 187.05 | LRC 42, did I do wrong? | Rain on campus; the Girl walks away under her umbrella down the wet path; he stands without one. |
| 187.05 - 191.46 | LRC 43, fate | The job fair: a hall packed with dark suits and raised CVs; he is pushed by the crowd; panels of rejections (grey screens, a red mark each) stack up. |
| 191.46 - 196.95 | LRC 44, fate | The library at night, alone at a long table; the clock; the window grid. |
| 196.95 - 198.64 | LRC 45, look at me | The dorm washstand at night, from behind him: he leans on the basin, head down, the tap running. In the mirror, past his shoulder, the Boy stands in the doorway behind him in his own light, looking at him; the doorway in the room itself is empty. He does not look up. |
| 198.64 - 209.75 | lift2 | Graduation, bright June: caps thrown up on 203.08; the Student and the Roommates in gowns, arms round each other for a photo (a flash on a beat); laughter. |
| 209.75 - 216.416 | lift2 | The parting: the Roommates go off in different directions with suitcases (a taxi, a bus, the station); he waves; alone on the empty campus at sunset he turns and pulls his suitcase down the steps of the subway entrance. |

## Part 4, the city (216.416 to 278.083): `a4_city`

| Time | Music | Picture |
| --- | --- | --- |
| 216.416 - 226.11 | ch2, LRC 47 | Rush hour underground: the platform, tired faceless commuters, the train arriving in a rush of wind; the Man (light-blue shirt, lanyard) is pushed into a car; through the glass, on the platform, the Boy stands still in the trains' wind, the only warm light in the station; he turns and walks off along the platform against the crowd, holding his hat on. |
| 226.11 - 230.0 | LRC 48, never meet again | The doors close between them; the Man's hand on the glass; the train pulls out; the Boy is a smear of yellow in the blur, then the tunnel's black. |
| 230.0 - 236.416 | LRC 48 | The city's joys and pains as panels arriving on the bars: the first pay (a new phone for Grandma, her smiling face on a video call); a small rented room at dusk, in perspective (a narrow bed, the desk with the laptop, the noodle cup and the lamp lit warm, his work shirts and badge on a rack), where he sits on the end of the bed and the cat on the sill leans its head into his hand, the towers' lights coming on outside; overtime with cold takeaway at the desk; a rooftop (with a parapet and rail) and canned drinks with a colleague under the evening sky. |
| 236.416 - 243.14 | bridge, LRC 50, lights in grids | Night: from the Man at his office window the camera pulls back through the glass until the tower is a grid of hundreds of lit windows, each with a figure at a desk; the grid spreads across the frame, tower after tower the same. Close to the glass the floor behind it has depth: rows of desks with their partitions and lit screens, people facing the window over them and others with their backs to it, the ceiling's grid and its light panels, the back wall (doors, whiteboards, cabinets, a clock at ten to twelve), one room seen through all the windows of a storey; the curtain wall's caps stand out from the glass. |
| 243.14 - 247.50 | LRC 51, stop asking | The windows become rows of identical little figures, then windows again (a screentone moment). |
| 247.50 - 251.94 | LRC 52, useful or useless | The office at midnight: rows of desks, everyone typing in time with the beat, each on an office chair, keyboards and mice, papers, mugs, binders, notes pinned to the partitions, here and there a plant or a desk lamp; the empty seats with their chairs pushed back and their screens dark; the ceiling's grid; his monitor's glow; his reflection in the dark window. |
| 251.94 - 259.05 | LRC 53, then what am I? | In the dark glass, beyond his reflection, far down on the empty street under one lamp, the Boy looks up at him in his own light; the camera pushes past the reflection toward the Boy; the Man stands up; on the drop (259.05) the music stops and he runs. |
| 259.05 - 270.56 | ch3 soft, LRC 55 | After rain: a pedestrian overpass (railings) above a river of car lights; the Man arrives breathless at one end; the Boy waits at the other, lit warm; they look at each other; the Boy smiles; the Man walks to him slowly; face to face; the Boy takes off his straw hat. |
| 270.56 - 278.083 | LRC 56 | The Boy holds out the hat; the Man takes it; their hands; the Boy steps back two paces, smiling; the wind rises (hair, T-shirt, the lights blooming), building to the hit. |

## Part 5, the run back and the field (278.083 to 337.49): `a5_run` (to 288.36), `a5_field`

| Time | Music | Picture |
| --- | --- | --- |
| 278.083 - 288.36 | ch4 hit, LRC 58 | The Boy turns and runs LEFT, the first long move that way in the film; the Man runs after him with the hat, down the overpass stairs to the wet street, the camera pushing in; then the road runs backward on the bar lines, each place wiped in behind something passing close to the lens, its edge crossing the middle of the frame on the bar: the campus ginkgo avenue at dusk going gold (a ginkgo trunk, 280.86), the school in the afternoon with the exam papers flying back up into its windows (the green train sweeps across the foreground and leaves it behind, 283.08), the village road in the morning (a concrete pole, 285.31); far, middle and near layers in every place; the light runs back through the day; speed lines; the Boy laughs, free; the Man cannot close the gap; over the last bar both ease into a5_field's opening. |
| 288.36 - 303.08 | LRC 59, never meet again | The village road; the Man slows, stops, breathing hard, the hat in his hand; the Boy runs on along a ridge into the paddies toward the rising sun. |
| 303.08 - 314.30 | LRC 60 (304.04) | The field at sunrise, the opening's composition: on the far ridge the Boy stops, turns, waves with his whole arm and a huge smile, then runs into the sun; the light takes him (a gold bloom); dragonflies lift where he was; the band ends on 314.30. |
| 314.30 - 337.49 | outro | The Man alone on the near ridge; the wind combs the rice; he looks at the hat, puts it on; the caption writes itself into the sky, one character a beat from 318.64, and holds; he turns and walks back right, toward his life; far off, smoke rises from Grandma's chimney; the camera rises to the sky as at the opening; the caption fades by 331.97; black on the last sound (335.3). |

## Hand-offs

| At | From | To |
| --- | --- | --- |
| 71.45 | the minibus driving off right into the morning haze (wide, small) | cut on the voice to the county-town bus station |
| 127.527 | a full white frame (a test paper in the lens) | the white clears onto the county station |
| 216.416 | the Student going down the subway steps at sunset | cut on the bar to the rush-hour platform |
| 278.083 | the overpass at night, medium: the Boy two paces back from the Man, the Man holding the hat at his chest, wind rising | cut on the hit to a wide side view of the overpass: the Man on the right, the Boy on the left launching into his run |
| 288.36 | the end of the run: the village road in early morning light, side view, both running left, the Boy well ahead, the Man behind with the hat in his hand | a match cut on the line stamp: a5_field's village road with the same camera, light, scale, speeds and finish; the Man starts slowing |
