# 《不重逢》 storyboard (v3, the hand-painted storybook)

The whole film shot by shot, for the plan in [PLAN.md](PLAN.md): what happens, the frame, the
camera and light, the motion, the joins, and the two prompts each shot needs. Times are seconds
of the recording (`bc/data/timeline.json`: 108 BPM, a beat 0.5556 s from 0.305, bars from the
JSON's `bars` list). Every shot starts on a bar line, an LRC line stamp or a named moment from
`bc/story.py`. Lyric lines are named by their 0-based LRC index only.

How to read a shot:

- **Key frame** is the picture prompt for its reference image: `STYLE`, `LIGHT.<key>`,
  `SET.<key>` and `NEGATIVE` are the blocks in [PLAN.md › The prompt system](PLAN.md#the-prompt-system),
  `BOY`, `MAN` and the other capitals are character blocks, `refs:` names the pictures given with
  it (part painting, character sheets, `PREV`), each with its REF_ROLE line.
- **Build** is the short prompt in the build session that turns the shot into code.
- **Match** is the reference game frame (`reference/style-getting-there/frames/`) whose composition
  and figure size the shot follows. The `s_###` stills are about 2 s apart in the 86 s video.
- Sizes are figure heights at 1080p; feet y is the ground line as a fraction of the frame height.
- Dissolves are 1.5 s unless written otherwise and are centred on the shot boundary.

| Part | Times | Shots | Part painting |
| --- | --- | --- | --- |
| 1 village | 0 to 71.45 | S01 to S14 | `bc/refs/part1.png` |
| 2 county school | 71.45 to 127.527 | S15 to S27 | `bc/refs/part2.png` |
| 3 leaving and the university | 127.527 to 216.416 | S28 to S45 | `bc/refs/part3.png` |
| 4 the city | 216.416 to 278.083 | S46 to S59 | `bc/refs/part4.png` |
| 5 the run back | 278.083 to 288.36 | S60 to S63 | `bc/refs/part5.png` |
| 6 the field | 288.36 to 337.49 | S64 to S70 | `bc/refs/part6.png` |

---

## Part 1, the village (0 to 71.45)

Feeling: a summer childhood that is complete in itself, then the first absences. Warm, green,
wide. The dog is always near the Boy.

**Part painting prompt** (about four tries; the owner picks one at Gate 1):

> STYLE. A wide side-on panorama of terraced rice paddies in a green valley in southern China at
> early morning, a big camphor tree on a low earth ridge, white farmhouses with grey tile roofs,
> soft layered blue hills behind, mist in the low fields, a small boy in a straw hat and a ginger
> dog walking along the ridge path, very small in the frame. LIGHT.dawn. NEGATIVE.

### S01 · 0 to 9.749 · intro · before the lyrics

- **Action:** Black opens on a predawn sky with the last stars; mist moves in the valley below the
  frame. The title and artist fade in 3.08 to 4.6 and out 7.6 to 9.0, small, upper middle.
- **Frame:** sky only, the tops of the hills in the bottom fifth; no figure.
- **Camera / light:** still; predawn, warming one step toward dawn across the shot.
- **Motion:** stars fade one by one; one bird crosses left to right at 6 s.
- **Joins:** in from black over 2.2 s; out by a slow tilt down (continuous camera into S02).
- **Match:** s_006 (the night sky over the dunes, its stars and soft clouds).
- **Key frame:** STYLE + LIGHT.predawn + "a vast calm predawn sky over unseen hills, the last stars,
  soft lit clouds low on the horizon, the tops of blue hills at the bottom edge" + NEGATIVE.
  refs: part1.
- **Build:** "S01: the sky layer for part 1 with the predawn-to-dawn ramp, fading stars and one
  bird; the title from meta.json; then the camera tilts down over the last bar into S02."

### S02 · 9.749 to 18.48 · intro

- **Action:** The camera comes down to the ridge path by the camphor tree. The Boy sits on its root,
  the dog asleep against his leg. The sun clears the hills on the left.
- **Frame:** five layers: sky, far hills (0.05), paddies with water reflections (0.2), the ridge
  and tree (0.5), dark grass fringe (1.4). The Boy 150 px, feet y 0.80, at x 0.38; the tree fills
  the left third.
- **Camera / light:** tilt down ending at 13.5, then a slow drift right (20 px/s); dawn, rim light
  from the left.
- **Motion:** the Boy breathes, swings one foot, scratches the dog's ear at 15.5; rice moves in a
  wind that travels left to right.
- **Joins:** continuous from S01; continuous into S03.
- **Match:** s_041 (sunset field with the tree and the pagoda: small figures, low wide ground).
- **Key frame:** STYLE + LIGHT.dawn + SET.PADDIES + "BOY sits on the root of the camphor tree on the
  ridge path, DOG asleep against his leg, the sun rising behind the hills on the left, mist lifting
  off the water fields" + NEGATIVE. refs: part1, cast_boy, cast_dog.
- **Build:** "S02: the village set's five layers and the camphor tree; the Boy seated on the root
  (seated pose of the rig), the dog asleep; continue the camera from S01."

### S03 · 18.48 to 24.73 · v1a · LRC 14 (departure 1, age 8)

- **Action:** On LRC 14 the Boy stands (crouch, rise, one step to turn right) and walks right along
  the ridge path; the dog wakes, stretches, trots after him and draws level. A dragonfly flies
  alongside from 21.
- **Frame:** the Boy 150 px, feet y 0.80, held at x 0.42 once walking; the dog at his heels.
- **Camera / light:** tracks the Boy's travelled distance; dawn turning to morning.
- **Motion:** the rig's walk proof: heel strikes on beats from 19.75, step 0.42 h = 63 px, ground
  speed 113 px/s; arms against legs; the dog's trot at two footfalls per beat.
- **Joins:** continuous from S02; dissolve into S04 at 24.73.
- **Match:** s_028 (walking with the dog past the pines: the side-on walk, figure size).
- **Key frame:** STYLE + LIGHT.morning + SET.PADDIES + "BOY walks to the right along the earth
  ridge path between the water fields, DOG trotting beside him, a dragonfly by his hat, left arm
  forward with the right foot" + NEGATIVE. refs: part1, cast_boy, cast_dog, PREV(S02).
- **Build:** "S03 is the kit's proof: stand up, turn and walk right on the beats with planted feet,
  the dog's trot, the tracking camera. Render a 10 s draft with sound for the owner before any
  other shot."

### S04 · 24.73 to 29.13 · v1a · LRC 15

- **Action:** Noon on the hill. The Boy runs right, paying out a paper kite on a string; it climbs
  into the clouds. The dog runs with him.
- **Frame:** the hill's crest across the lower quarter; the village and paddies far below on the
  left; towering cumulus. The Boy 140 px, feet y 0.82; the kite rises to y 0.2.
- **Camera / light:** pans right with the run then slows; noon, cloud shadows moving over the
  valley.
- **Motion:** the run: steps on half beats, the arm with the string held up and back, the free arm
  against the legs; the kite's string a soft curve.
- **Joins:** dissolve in from S03; continuous into S05.
- **Match:** s_009 (the kite over the dunes: the kite and string over small walkers).
- **Key frame:** STYLE + LIGHT.noon + SET.HILL + "BOY runs to the right across the grassy crest
  letting out the string of a paper kite that climbs into towering white clouds, DOG running beside
  him, the village small in the valley below" + NEGATIVE. refs: part1, cast_boy, cast_dog.
- **Build:** "S04: the hill set from s02_hill.py, the run and the kite on its string; the camera
  pans with him and settles by 28."

### S05 · 29.13 to 33.24 · v1b · LRC 16

- **Action:** He lies on his back in the grass, the string round a finger; the dog lies down by him.
  Cloud shadows pass over them.
- **Frame:** closer: the Boy lying 260 px long across the lower middle, feet y 0.84; sky above
  60 % of the frame with the kite small in it.
- **Camera / light:** still; noon, a cloud shadow crossing them 30.5 to 32.
- **Motion:** breathing; the kite string sways; grass in the wind.
- **Joins:** continuous from S04 (the camera settles, he lies down at 29.13 through a sit);
  continuous into S06.
- **Match:** s_029 (the waterfall shot: one big held composition with the figures low).
- **Key frame:** STYLE + LIGHT.noon + SET.HILL + "BOY lies on his back in the long grass with a kite
  string looped round one finger, DOG lying beside him, a big summer sky with the kite tiny in it,
  a cloud shadow passing" + NEGATIVE. refs: part1, cast_boy, cast_dog, PREV(S04).
- **Build:** "S05: sit and lie down through the rig's crouch; hold with breathing; one cloud
  shadow as a soft moving mask."

### S06 · 33.24 to 36.21 · v1b · LRC 17

- **Action:** He sits up. Far below, a bus raises a line of dust on the road out of the valley; he
  watches it go. The dog nudges his hand.
- **Frame:** the Boy seated from behind at three-quarter, 150 px, at x 0.3; the valley road and the
  tiny bus at x 0.6 to 0.8 on the far layer (0.3).
- **Camera / light:** still; noon, a little haze rising.
- **Motion:** his head follows the bus; the dog's nudge at 35.
- **Joins:** dissolve into S07 at 36.21, the noon sky going to night.
- **Match:** s_004 (figures small against a big view, a held look).
- **Key frame:** STYLE + LIGHT.noon + SET.HILL + "BOY sits in the grass seen from behind, looking
  down into the valley where a tiny bus raises a thin line of dust on the road out, DOG pushing its
  nose under his hand" + NEGATIVE. refs: part1, cast_boy, cast_dog, PREV(S05).
- **Build:** "S06: the seated look; the far bus on layer 0.3 with its dust trail; the dog's nudge."

### S07 · 36.21 to 40.861 · v1b · LRC 19 (departure 2)

- **Action:** New Year's Eve in the farmhouse yard: lanterns, the family at the lit window. The Boy
  runs out with a sparkler and draws circles of light.
- **Frame:** the house front across the back (0.5), the yard as ground, a dark tree fringe; the Boy
  150 px, feet y 0.80; Mom, Dad and Grandma small in the window.
- **Camera / light:** still; newyear, the lanterns and window warm.
- **Motion:** a run of eight steps then a stop; the sparkler's trail drawn as a fading ribbon of
  the last 0.4 s of its tip.
- **Joins:** dissolve in from S06; continuous into S08.
- **Match:** s_013 (the water city: a lit facade across the back, small figures in front).
- **Key frame:** STYLE + LIGHT.newyear + SET.YARD + "BOY in a padded winter jacket runs into the
  yard drawing circles of light with a sparkler, his family small and warm in the lit window
  behind, red lanterns" + NEGATIVE. refs: part1, cast_boy, cast_mom, cast_dad, cast_grandma.
- **Build:** "S07: the yard set; the Boy's winter variant; the sparkler trail as a pure function of
  time (the tip's last 0.4 s)."

### S08 · 40.861 to 46.45 · v1b · LRC 20 (42.27)

- **Action:** Dad comes out and lifts him onto his shoulders. Fireworks open over the roofs on the
  measured hits (42.643, 43.102, 43.822, 44.24, 45.273). Mom and Grandma stand in the doorway.
- **Frame:** Dad 240 px with the Boy on his shoulders, at x 0.45, feet y 0.82; the sky takes the
  upper half.
- **Camera / light:** a slow tilt up of 80 px across the fireworks; their light falls warm on the
  faces.
- **Motion:** the lift: Dad crouches, the Boy is lifted under the arms, swung up, legs over the
  shoulders, over 1.5 s ending at 42.2; then both look up; the Boy points.
- **Joins:** continuous from S07; dissolve into S09, the fireworks' smoke becoming winter mist.
- **Match:** s_011 (shooting stars over the oasis: sky events over small still figures).
- **Key frame:** STYLE + LIGHT.newyear + SET.YARD + "DAD stands in the yard with BOY on his
  shoulders, both looking up at soft golden fireworks opening over the grey tile roofs, MOM and
  GRANDMA in the lit doorway" + NEGATIVE. refs: part1, cast_dad, cast_boy, PREV(S07).
- **Build:** "S08 is the second rig proof: the shoulder ride in body space, readable side-on. The
  fireworks bloom on the five onsets with soft sparks, no flash."

### S09 · 46.45 to 50.97 · v1b · LRC 21

- **Action:** A grey winter dawn on the village road, red paper on the frost. Mom and Dad with
  their bags. The bus pulls in from the left and stops; Mom kneels and holds him; they get on.
- **Frame:** the road side-on, the bus stop, poles; the family 150 to 240 px at feet y 0.80;
  Grandma a step behind.
- **Camera / light:** still; winter, breath visible.
- **Motion:** the bus decelerates over 1.5 s (wheels turn with the distance); the kneel and hug
  hold for two bars' breath; Mom looks back once from the step.
- **Joins:** dissolve in from S08; continuous into S10.
- **Match:** s_019 (the canal street: a row of buildings, small figures standing in a row).
- **Key frame:** STYLE + LIGHT.winter + SET.ROAD + "on a frosty village road at dawn MOM kneels and
  hugs BOY in his winter jacket, DAD holds two travel bags, a small country bus waits with its
  door open, GRANDMA stands behind" + NEGATIVE. refs: part1, cast_mom, cast_dad, cast_boy,
  cast_grandma.
- **Build:** "S09: the road set in winter light; the bus (bc/kit/vehicle.py) arriving with wheels
  driven by distance; the kneeling hug."

### S10 · 50.97 to 54.194 · v1b · LRC 22

- **Action:** The bus goes right. He runs after it with the dog and stops; the bus is gone round
  the bend. Grandma comes and puts her hand on his shoulder.
- **Frame:** the camera holds while the bus leaves frame right; the Boy runs into the middle and
  stops at x 0.6; Grandma enters from the left.
- **Camera / light:** still; winter.
- **Motion:** the run's last two steps slow him; he stands; Grandma's walk with a stoop, short steps
  on the beats.
- **Joins:** dissolve into S11, the road's frost going to summer leaves.
- **Match:** s_024 (the mill: a held set, figures crossing it).
- **Key frame:** STYLE + LIGHT.winter + SET.ROAD + "BOY stands still in the frosty road looking
  after a bus that has gone, DOG beside him, GRANDMA coming up behind him to put her hand on his
  shoulder" + NEGATIVE. refs: part1, cast_boy, cast_grandma, cast_dog, PREV(S09).
- **Build:** "S10: the bus leaves; run and stop with the deceleration over two steps; Grandma's
  walk and her hand placed on his shoulder by IK."

### S11 · 54.194 to 58.638 · inter1

- **Action:** The camphor tree at the village entrance, still: summer, then autumn, a bar each. He
  sits on its root, the dog by him.
- **Frame:** a held composition: the tree at x 0.55, the Boy 150 px on the root, feet y 0.80.
- **Camera / light:** locked; summer morning, then autumn golden.
- **Motion:** at each bar the season dissolves over 1.2 s; he is slightly taller each time; leaves
  fall in autumn.
- **Joins:** dissolve in from S10; continuous into S12.
- **Match:** s_025 (the autumn pines: one place held with drifting leaves).
- **Key frame:** STYLE + LIGHT.golden + SET.PADDIES + "the big camphor tree at the village entrance
  in autumn, BOY sitting alone on its root with DOG, leaves drifting down, the road leading away"
  + NEGATIVE. refs: part1, cast_boy, cast_dog.
- **Build:** "S11 and S12: one locked camera, four seasons, a bar each, 1.2 s dissolves; scale the
  Boy by age 8.0, 9.0, 10.5, 12."

### S12 · 58.638 to 63.083 · inter1

- **Action:** The same tree in winter, then spring. He is older on the root each time; in spring he
  stands up.
- **Frame, camera, light:** as S11; winter, then a spring morning with blossom.
- **Motion:** the stand in spring at 62 leads into the walk of S13.
- **Joins:** continuous from S11; dissolve into S13.
- **Match:** s_025.
- **Key frame:** STYLE + LIGHT.morning + SET.PADDIES + "the camphor tree at the village entrance in
  spring with fresh leaves and blossom, a twelve-year-old boy standing up from its root" + NEGATIVE.
  refs: part1, cast_boy (REF_ROLE.grow), PREV(S11).
- **Build:** "S12: as S11."

### S13 · 63.083 to 67.527 · inter1

- **Action:** Summer morning, the road out of the village, tracking right. He walks with his bedroll
  and basin; each time a concrete pole passes close in front (64.4, 65.6, 66.8) he is older: 10, 12,
  13. Grandma waves at her gate behind; the dog stops at the last house.
- **Frame:** a long walk: the Boy 150 to 190 px, feet y 0.80; the poles on the foreground layer
  (1.4) fill the frame's height as they pass.
- **Camera / light:** tracks distance; morning.
- **Motion:** one walk cycle without a break across the age changes (the change happens behind the
  pole); the basin arm does not swing, the free arm swings against the legs.
- **Joins:** dissolve in from S12; continuous into S14.
- **Match:** s_020 (the street walk: side-on track past things in front).
- **Key frame:** STYLE + LIGHT.morning + SET.ROAD + "TEEN13 walks right along the village road with a
  bedroll on his back and an enamel basin in one hand, a concrete pole close in the foreground,
  GRANDMA small at her gate waving, DOG sitting at the last house" + NEGATIVE.
  refs: part1, cast_teen13, cast_grandma, cast_dog.
- **Build:** "S13: one continuous walk; ages swap behind the foreground poles; the dog stops and
  sits at the last house."

### S14 · 67.527 to 71.45 · inter1

- **Action:** The minibus waits at the junction; he gets on; it drives off right into the haze
  (69.75).
- **Frame:** the minibus at x 0.6, the Teen 190 px; the road narrowing into haze on the right.
- **Camera / light:** still, then a slow pan right after the bus; morning haze.
- **Motion:** two steps up into the bus; the bus pulls away over 2 s.
- **Joins:** dissolve into S15 at 71.45 (the haze becomes the town's morning).
- **Match:** s_017 (the lagoon with the domes: something going off into a lit haze).
- **Key frame:** STYLE + LIGHT.morning + SET.ROAD + "a small white minibus driving away to the right
  along a country road into the morning haze, the paddies on both sides, no one left on the road"
  + NEGATIVE. refs: part1, PREV(S13).
- **Build:** "S14: the minibus, the boarding steps, the drive into haze; end part 1."

---

## Part 2, the county school (71.45 to 127.527)

Feeling: the first time away from home; a big place, many people, effort, one friend. Colour
cooler and more ordered than the village, warmed by sunsets.

**Part painting prompt:**

> STYLE. A side-on panorama of a small Chinese county town in the morning: two- and three-storey
> shops with awnings and blank signboards, bicycles, and at the end of the street a large white
> six-storey school building with rows of windows and a running track in front; a thin teenage boy
> in a blue tracksuit carrying a bedroll, very small. LIGHT.morning. NEGATIVE.

### S15 · 71.45 to 77.77 · v2 · LRC 24 (departure 3, age 13)

- **Action:** The county town's street in the morning. He stands with bedroll and basin as the
  minibus pulls away behind him, then walks right past the shops to the school gate.
- **Frame:** the shops across the back (0.5), townsfolk in small loops (a seller, a cyclist, two
  pupils); the Teen 190 px, feet y 0.80.
- **Camera / light:** tracks distance; morning.
- **Motion:** a stand of two bars, then the walk from 75.2.
- **Joins:** dissolve in from S14; continuous into S16.
- **Match:** s_019 (the street with townsfolk).
- **Key frame:** STYLE + LIGHT.morning + SET.TOWN + "TEEN13 walks right along the town street past
  the shops toward the school gate, townspeople going about their morning, a cyclist passing" +
  NEGATIVE. refs: part2, cast_teen13.
- **Build:** "S15: the town set with background people in looped walks; the Teen's walk with the
  basin."

### S16 · 77.77 to 82.59 · v2 · LRC 25

- **Action:** The teaching block, huge; he stands small at its foot. The ranking board on the wall
  carries rows of abstract marks. The camera rises up the building.
- **Frame:** the building fills the frame; the Teen 120 px at the bottom, x 0.4.
- **Camera / light:** a slow rise of 600 px over the shot, eased; morning.
- **Motion:** he looks up as the camera rises; pupils pass.
- **Joins:** continuous from S15; dissolve into S17 from the top of the building into the dark.
- **Match:** s_014 (the tall facades over the canal).
- **Key frame:** STYLE + LIGHT.morning + SET.SCHOOL + "a huge white teaching block with rows of
  windows towering over a small boy in a blue tracksuit at its foot, a red board of blank rows on
  the wall" + NEGATIVE. refs: part2, cast_teen13.
- **Build:** "S16: the teaching block as a tall layer; a vertical camera rise; the board with
  abstract marks only."

### S17 · 82.59 to 87.02 · v2 · LRC 26

- **Action:** The dorm at night, bunks. On a top bunk he looks at his phone (no call) and turns to
  the wall. The Pal holds out a bag of snacks across the gap; he turns back and takes one.
- **Frame:** a cut-away of the room side-on like a doll's house; the Teen lying, 200 px long, at y
  0.45; the Pal on the next bunk.
- **Camera / light:** still; night, the phone's cool glow then the warm desk lamp.
- **Motion:** the turn to the wall, the reach across, both eased.
- **Joins:** dissolve in; dissolve into S18.
- **Match:** s_040 (the lit shrine at sunset: a warm interior seen into from outside).
- **Key frame:** STYLE + LIGHT.night + SET.DORM + "TEEN lies on a top bunk looking at a dark phone,
  PAL on the next bunk holding out a bag of snacks to him across the gap, the moon in the window"
  + NEGATIVE. refs: part2, cast_teen, cast_pal.
- **Build:** "S17: the dorm cut-away; the turn and the reach."

### S18 · 87.02 to 89.749 · v2 · LRC 27

- **Action:** Evening study: the lit classroom seen from the yard, heads bent over stacks of books,
  the moon above.
- **Frame:** the classroom windows as a lit band across the middle; figures 60 px inside; the moon
  upper right.
- **Camera / light:** a slow drift left; night with warm windows.
- **Motion:** pages turn; one pupil stretches.
- **Joins:** dissolve into S19, the night going to morning.
- **Match:** s_016 (lit windows along a facade).
- **Key frame:** STYLE + LIGHT.night + SET.CLASS + "seen from the dark yard, a row of lit classroom
  windows, pupils bent over tall stacks of books, the moon over the school" + NEGATIVE. refs: part2.
- **Build:** "S18: the lit window band with small looped figures."

### S19 · 89.749 to 96.12 · pre1 · LRC 29

- **Action:** Morning exercises: rows of tracksuits moving together on the beat; the camera draws
  back until he is one of hundreds.
- **Frame:** starts with the Teen 220 px in a row; ends with him 40 px among the rows, the building
  behind.
- **Camera / light:** a slow pull back, eased over the whole shot; morning.
- **Motion:** one exercise (arms up, out, down) on the beats for everyone, with small timing
  offsets per pupil so it is not mechanical.
- **Joins:** dissolve in from S18; dissolve into S20.
- **Match:** s_037 (many small figures across a wide lit ground).
- **Key frame:** STYLE + LIGHT.morning + SET.SCHOOL + "hundreds of pupils in blue tracksuits doing
  morning exercises in rows on the school yard, arms raised together, the white teaching block
  behind" + NEGATIVE. refs: part2, cast_teen.
- **Build:** "S19: rows of figures from one rig with per-pupil offsets; the pull back."

### S20 · 96.12 to 100.36 · pre1 · LRC 30

- **Action:** Sunset, the empty yard. The building's shadow sweeps across the ground to the two of
  them sitting on the steps.
- **Frame:** the Teen and the Pal 180 px on the steps at x 0.65; the long shadow moves from the left.
- **Camera / light:** still; sunset.
- **Motion:** the shadow's edge moves at constant speed; they share a drink.
- **Joins:** dissolve into S21.
- **Match:** s_039 (sunset light across a wide ground).
- **Key frame:** STYLE + LIGHT.sunset + SET.SCHOOL + "TEEN and PAL sit on the steps of the empty
  school yard at sunset, the long shadow of the building creeping across the ground toward them"
  + NEGATIVE. refs: part2, cast_teen, cast_pal.
- **Build:** "S20: the shadow as a moving mask over the yard."

### S21 · 100.36 to 103.083 · pre1 · LRC 31

- **Action:** The river road at sunset, side on: the two on bicycles, the Pal ahead.
- **Frame:** the embankment as ground, poplars, the river shining below; riders 190 px.
- **Camera / light:** tracks; sunset.
- **Motion:** pedals at one turn per two beats; wheels driven by distance.
- **Joins:** dissolve in; continuous into S22.
- **Match:** s_022 (the mill pond: a lit band of water behind the walkers).
- **Key frame:** STYLE + LIGHT.sunset + SET.RIVER + "TEEN and PAL ride bicycles side by side along a
  river embankment at sunset, poplars, the river shining below" + NEGATIVE.
  refs: part2, cast_teen, cast_pal.
- **Build:** "S21: the bicycle rig (pedals, feet on pedals by IK, wheels by distance)."

### S22 · 103.083 to 107.527 · pre1 · LRC 32 (106.32)

- **Action:** He stands on the pedals and passes the Pal. On LRC 32 he brakes and looks back.
- **Frame, camera, light:** as S21; the camera slows with him.
- **Motion:** the stand-up pedalling, a lean; the brake over 1 s, the head turn.
- **Joins:** continuous from S21; dissolve into S23.
- **Match:** s_022.
- **Key frame:** STYLE + LIGHT.sunset + SET.RIVER + "TEEN has stopped his bicycle on the embankment
  and looks back over his shoulder at PAL catching up, the low sun behind" + NEGATIVE.
  refs: part2, cast_teen, cast_pal, PREV(S21).
- **Build:** "S22: the overtaking, braking and the look back."

### S23 · 107.527 to 111.972 · lift1

- **Action:** The exam in June light: rows of desks, everyone writing.
- **Frame:** the hall side-on, tall windows on the left; the Teen 170 px seated at x 0.5.
- **Camera / light:** a slow push in; june, light pouring through the windows.
- **Motion:** writing hands; dust motes in the beams.
- **Joins:** dissolve in; dissolve into S24.
- **Match:** s_032 (the bamboo: tall vertical light).
- **Key frame:** STYLE + LIGHT.june + SET.EXAM + "an exam hall in June, rows of pupils writing at
  single desks, beams of sunlight through tall windows full of floating dust, TEEN in the middle
  row" + NEGATIVE. refs: part2, cast_teen.
- **Build:** "S23: the exam hall; motes in the beams."

### S24 · 111.972 to 116.42 · lift1

- **Action:** Closer: his hand and pen; the clock's second hand ticks on the beats; the light
  whitens.
- **Frame:** the Teen half-figure 500 px; the clock upper left.
- **Camera / light:** still; june brightening 20 %.
- **Motion:** the pen moves; the clock hand on beats.
- **Joins:** dissolve in; continuous into S25.
- **Match:** kid_62 (the close crop of the kid: the largest the figures get).
- **Key frame:** STYLE + LIGHT.june + SET.EXAM + "close on TEEN writing at his desk, glasses, the
  paper covered in abstract marks, a wall clock behind him, warm white light" + NEGATIVE.
  refs: part2, cast_teen.
- **Build:** "S24: a closer variant of the figure (still storybook, no fine features)."

### S25 · 116.42 to 118.638 · lift1 (exam bell 116.42)

- **Action:** The bell; pens down; he leans back and breathes out.
- **Frame, camera, light:** as S24.
- **Motion:** the pen laid down; the lean back over 1 s.
- **Joins:** dissolve into S26.
- **Match:** kid_62.
- **Key frame:** STYLE + LIGHT.june + SET.EXAM + "TEEN puts his pen down and leans back with his eyes
  closed, sunlight on his face" + NEGATIVE. refs: part2, cast_teen, PREV(S24).
- **Build:** "S25: the lean back."

### S26 · 118.638 to 123.083 · lift1

- **Action:** The teaching block at noon. A beat of stillness, then the windows open and from every
  window papers are thrown.
- **Frame:** the building front fills the frame; pupils small at the windows.
- **Camera / light:** still; noon.
- **Motion:** windows open in a wave left to right on beats; sheets drift and turn.
- **Joins:** dissolve in; continuous into S27.
- **Match:** s_014.
- **Key frame:** STYLE + LIGHT.noon + SET.SCHOOL + "from every window of the white teaching block
  pupils throw sheets of paper into the bright sky, the sheets drifting and turning" + NEGATIVE.
  refs: part2.
- **Build:** "S26: the window wave; paper as a particle field driven only by time."

### S27 · 123.083 to 127.527 · lift1 (HIT_CH1 127.52)

- **Action:** The sky fills with sheets; one comes at us and the picture whitens on the hit.
- **Frame:** the camera tilted up to the sky full of paper.
- **Camera / light:** a slow tilt up; noon whitening over the last bar to a warm white
  (`#FFF6DE`), never pure white.
- **Motion:** one sheet grows to fill the frame by 127.52.
- **Joins:** continuous into S28 out of the white.
- **Match:** s_011.
- **Key frame:** STYLE + LIGHT.noon + "a bright sky full of drifting sheets of paper, one sheet close
  to the viewer, glowing white sunlight" + NEGATIVE. refs: part2, PREV(S26).
- **Build:** "S27: the whitening built over one bar; mean luma steps under 8 % a frame."

---

## Part 3, leaving and the university (127.527 to 216.416)

Feeling: freedom, friends, love, then the slow loss of them; the child self appears for the first
time. Golden autumn first, then night, rain and June.

**Part painting prompt:**

> STYLE. A side-on panorama of a university avenue of tall ginkgo trees in autumn at golden hour,
> golden leaves falling, red brick buildings behind, a few students on bicycles, a young man in an
> olive hoodie walking alone toward the light, very small. LIGHT.golden. NEGATIVE.

### S28 · 127.527 to 131.972 · ch1

- **Action:** Out of the white: the county station in late-summer gold, the green train. Grandma on
  the platform waves; the Student waves from a window.
- **Frame:** the train across the middle; Grandma 220 px on the platform at x 0.3.
- **Camera / light:** still; golden.
- **Motion:** waving arms with a soft follow-through.
- **Joins:** from the white of S27 over 1.5 s; continuous into S29.
- **Match:** s_013.
- **Key frame:** STYLE + LIGHT.golden + SET.STATION + "GRANDMA on the low platform waves at a green
  train, in one window STUDENT waves back" + NEGATIVE. refs: part3, cast_grandma, cast_student.
- **Build:** "S28: the station set and the green train."

### S29 · 131.972 to 137.29 · ch1

- **Action:** The train pulls out right and the camera goes with it, through the paddies. Along the
  ridge path beside the train the Child runs, holding his hat on; the Student puts his hand on the
  glass.
- **Frame:** the train window large (Student 300 px half-figure); the Child 150 px outside,
  feet y 0.82, in his own June light.
- **Camera / light:** tracks the train; golden; the Child carries the june key.
- **Motion:** the Child's run on half beats keeping level with the window; the paddies slide by at
  the train's speed per layer.
- **Joins:** continuous from S28; dissolve into S30 at 137.29 (the tunnel mouth).
- **Match:** s_028.
- **Key frame:** STYLE + LIGHT.golden + SET.CARRIAGE + "STUDENT seen through the window of a moving
  green train puts his hand on the glass; outside on the ridge path between the rice fields CHILD
  runs alongside holding his straw hat on" + NEGATIVE. refs: part3, cast_student, cast_boy.
- **Build:** "S29: the train from outside, the window, the Child's run in his own light."

### S30 · 137.29 to 143.083 · ch1 · LRC 35

- **Action:** Inside the carriage in the tunnel: the lamps pass on the beats; his reflection in the
  black glass.
- **Frame:** the Student seated at x 0.35, 320 px; the window at x 0.65 with his reflection.
- **Camera / light:** still; tubes, a soft lamp pulse on every beat.
- **Motion:** a sway with the train; the lamp light sweeps across him.
- **Joins:** dissolve in; continuous into S31.
- **Match:** s_034 (the torii corridor: repeating posts and a light at the end).
- **Key frame:** STYLE + LIGHT.tubes + SET.CARRIAGE + "STUDENT sits by the window in a dark tunnel,
  his reflection faint in the black glass, warm lamp light passing over him" + NEGATIVE.
  refs: part3, cast_student.
- **Build:** "S30: the lamp sweeps on beats; the reflection layer."

### S31 · 143.083 to 147.527 · ch1 (the child's face 143.08)

- **Action:** For two beats (143.08 to 144.19) the reflection is the Child's face; then his own.
  Light opens at the tunnel's end.
- **Frame, camera, light:** as S30; the light at the end grows from 145.3.
- **Motion:** the reflection dissolves over 8 frames each way.
- **Joins:** into S32 through the tunnel's light.
- **Match:** s_034.
- **Key frame:** STYLE + LIGHT.tubes + SET.CARRIAGE + "in the black train window the reflection is
  CHILD's face in warm light, looking back at STUDENT" + NEGATIVE.
  refs: part3, cast_student, cast_boy, PREV(S30).
- **Build:** "S31: the two-beat reflection swap; the tunnel light opening."

### S32 · 147.527 to 154.194 · inter2

- **Action:** The university in the morning: through the gate with his suitcase among the new
  students.
- **Frame:** the gate at x 0.5; the Student 220 px walking right, pulling the suitcase; others in
  loops.
- **Camera / light:** tracks; morning.
- **Motion:** the suitcase arm does not swing; wheels by distance.
- **Joins:** from the tunnel light; dissolve into S33.
- **Match:** s_019.
- **Key frame:** STYLE + LIGHT.morning + SET.GATE + "STUDENT pulls a grey suitcase through a wide
  university gate among other new students, ginkgo trees beyond" + NEGATIVE.
  refs: part3, cast_student.
- **Build:** "S32: the gate set; the suitcase walk."

### S33 · 154.194 to 162.79 · inter2

- **Action:** The ginkgo avenue in autumn: the three of them on bicycles, talking, the leaves coming
  down gold.
- **Frame:** riders 210 px; the trunks on the foreground layer pass in front.
- **Camera / light:** tracks; golden.
- **Motion:** pedalling, a hand off the bars to point; leaves falling with time-pure paths.
- **Joins:** dissolve in; dissolve into S34.
- **Match:** s_021 (autumn trees, a walk side-on).
- **Key frame:** STYLE + LIGHT.golden + SET.GINKGO + "STUDENT, ROOMA and ROOMB ride bicycles together
  down a ginkgo avenue, golden leaves falling around them" + NEGATIVE.
  refs: part3, cast_student, cast_rooma, cast_roomb.
- **Build:** "S33: three riders, the trunks passing close, the leaves."

### S34 · 162.79 to 168.61 · v3 · LRC 37 (departure 4, age 19)

- **Action:** The avenue at golden hour, empty now; he stands, then walks away right into the
  light, alone.
- **Frame:** the Student 220 px at x 0.4, the sun low on the right through the trees.
- **Camera / light:** still while he walks out of the middle; golden with god rays.
- **Motion:** a stand of one bar then the walk.
- **Joins:** dissolve in; dissolve into S35.
- **Match:** s_034 (walking toward the light at the end of a corridor).
- **Key frame:** STYLE + LIGHT.golden + SET.GINKGO + "STUDENT walks alone away to the right along the
  empty ginkgo avenue into low golden light with god rays through the trees" + NEGATIVE.
  refs: part3, cast_student.
- **Build:** "S34: god rays and the walk out."

### S35 · 168.61 to 173.37 · v3 · LRC 38

- **Action:** The dorm at night: the hotpot's steam, the guitar. His phone lights up with Grandma's
  call; he looks, silences it with a small smile and turns back to them; the screen goes dark.
- **Frame:** a cut-away room; the three 180 px round the table.
- **Camera / light:** still; lamp with the steam glowing.
- **Motion:** steam rising; the guitar strumming on beats; the phone face down.
- **Joins:** dissolve in; dissolve into S36.
- **Match:** s_040.
- **Key frame:** STYLE + LIGHT.lamp + SET.UNIDORM + "STUDENT, ROOMA with a guitar and ROOMB sit round
  a steaming hotpot in a dorm at night, a phone on the table glowing with an incoming call" +
  NEGATIVE. refs: part3, cast_student, cast_rooma, cast_roomb.
- **Build:** "S35: the dorm, the steam, the phone glow (no text on the screen)."

### S36 · 173.37 to 178.09 · v3 · LRC 39

- **Action:** The lake at night. He and the Girl on a bench sharing earphones. In the water, beside
  their reflections, the reflection of the Child sitting at the edge where nobody sits.
- **Frame:** the bench at x 0.45 on the shore band; the water's mirror takes the lower third.
- **Camera / light:** still; night with lamp reflections.
- **Motion:** ripples; the Girl's head on his shoulder.
- **Joins:** dissolve in; continuous into S37.
- **Match:** s_011 (the oasis at night with its mirror water).
- **Key frame:** STYLE + LIGHT.night + SET.LAKE + "STUDENT and GIRL sit on a bench at the lake's edge
  sharing earphones; in the still water their reflections, and beside them the reflection of CHILD
  sitting where nobody sits" + NEGATIVE. refs: part3, cast_student, cast_girl, cast_boy.
- **Build:** "S36: the mirror layer with the extra reflection."

### S37 · 178.09 to 180.861 · v3 · LRC 40

- **Action:** The Child's reflection gets up and is gone in the ripples.
- **Frame, camera, light:** as S36.
- **Motion:** a rise and a ripple ring that breaks the reflection.
- **Joins:** dissolve into S38, the lake going to rain.
- **Match:** s_011.
- **Key frame:** STYLE + LIGHT.night + SET.LAKE + "a ring of ripples spreads in the dark lake beside
  the couple's reflections where a reflection has just gone" + NEGATIVE. refs: part3, PREV(S36).
- **Build:** "S37: the reflection's rise and the ripple."

### S38 · 180.861 to 187.05 · pre2 · LRC 42

- **Action:** Rain under the lamps. The Girl walks away left under her umbrella; he stands in the
  rain without one.
- **Frame:** the Student 220 px at x 0.6; the Girl leaving frame left.
- **Camera / light:** still; rain.
- **Motion:** fine rain on three depths; her walk with the umbrella arm still.
- **Joins:** dissolve in; dissolve into S39.
- **Match:** s_018 (the street at evening, lamps, reflections in the wet stone).
- **Key frame:** STYLE + LIGHT.rain + SET.LAKE + "GIRL walks away to the left under a pale umbrella
  along a wet lamp-lit path, STUDENT stands still in the soft rain without one" + NEGATIVE.
  refs: part3, cast_student, cast_girl.
- **Build:** "S38: rain layers, wet ground reflections."

### S39 · 187.05 to 191.46 · pre2 · LRC 43

- **Action:** The job fair: a hall of dark suits and raised papers; he is carried along in it.
- **Frame:** a crowd band at the middle; the Student 200 px in a jacket, drifting right.
- **Camera / light:** tracks slowly; tubes.
- **Motion:** the crowd moves at one speed; he steps to keep up.
- **Joins:** dissolve in; dissolve into S40.
- **Match:** s_037.
- **Key frame:** STYLE + LIGHT.tubes + SET.FAIR + "STUDENT in a borrowed dark jacket carried along in
  a crowd of job seekers holding up blank papers in a large hall" + NEGATIVE.
  refs: part3, cast_student.
- **Build:** "S39: crowd from looped figures; papers blank."

### S40 · 191.46 to 198.638 · pre2 · LRC 44, LRC 45 (196.95)

- **Action:** The library at night, alone at the long table under the lamps. On LRC 45 he looks up
  into the dark window at his tired reflection.
- **Frame:** the table across the frame; the Student 200 px seated at x 0.4; the window right.
- **Camera / light:** a slow push in from 194; lamp.
- **Motion:** pages, the look up.
- **Joins:** dissolve in; dissolve into S41, the dark window to June sky.
- **Match:** s_029.
- **Key frame:** STYLE + LIGHT.lamp + SET.LIBRARY + "STUDENT alone at a long library table under
  green lamps at night, looking up at his tired reflection in the tall dark window" + NEGATIVE.
  refs: part3, cast_student.
- **Build:** "S40: the library and the look up."

### S41 · 198.638 to 203.083 · lift2

- **Action:** The square in June, gowns everywhere; the three together.
- **Frame:** the clock tower behind; graduates 200 px.
- **Camera / light:** a slow drift right; june.
- **Motion:** small loops (adjusting caps, laughing).
- **Joins:** dissolve in; continuous into S42.
- **Match:** s_037.
- **Key frame:** STYLE + LIGHT.june + SET.SQUARE + "STUDENT, ROOMA and ROOMB in black graduation gowns
  on a sunny square in front of a red brick clock tower" + NEGATIVE.
  refs: part3, cast_student, cast_rooma, cast_roomb.
- **Build:** "S41: the square set."

### S42 · 203.083 to 205.305 · lift2 (caps 203.08)

- **Action:** The caps go up.
- **Frame:** the camera tilts with the caps into the sky.
- **Camera / light:** a tilt up; june.
- **Motion:** arms thrown up on the bar; caps spin up and fall.
- **Joins:** continuous into S43.
- **Match:** s_009.
- **Key frame:** STYLE + LIGHT.june + "graduation caps thrown high into a bright June sky" +
  NEGATIVE. refs: part3, PREV(S41).
- **Build:** "S42: caps as time-pure projectiles."

### S43 · 205.305 to 209.749 · lift2 (photo 205.31)

- **Action:** The photo: the three pose arm in arm; a soft warm brightening on the bars
  (205.31, 207.53), like a shutter, not a flash.
- **Frame:** the three 300 px, front-on, centred.
- **Camera / light:** still; june, +10 % warm on each bar for 0.3 s.
- **Motion:** a breath before the photo, a smile.
- **Joins:** dissolve into S44.
- **Match:** kid_46.
- **Key frame:** STYLE + LIGHT.june + SET.SQUARE + "STUDENT, ROOMA and ROOMB arm in arm in gowns
  posing for a photo, warm sunlight" + NEGATIVE. refs: part3, cast_student, cast_rooma, cast_roomb.
- **Build:** "S43: the photo pose; the brightening under the flash limit."

### S44 · 209.749 to 214.194 · lift2

- **Action:** The roommates go off with their suitcases, one left and one right; he waves.
- **Frame:** the Student 220 px stays at x 0.5; the two walk out each side.
- **Camera / light:** still; sunset.
- **Motion:** two suitcase walks; his wave.
- **Joins:** dissolve in; continuous into S45.
- **Match:** s_041.
- **Key frame:** STYLE + LIGHT.sunset + SET.SQUARE + "ROOMA walks away left and ROOMB walks away
  right pulling suitcases, STUDENT stays in the middle waving" + NEGATIVE.
  refs: part3, cast_student, cast_rooma, cast_roomb.
- **Build:** "S44: two exits."

### S45 · 214.194 to 216.416 · lift2

- **Action:** Alone at sunset he pulls his suitcase down the steps of the subway entrance.
- **Frame:** the steps at x 0.6; the Student 220 px going down out of sight.
- **Camera / light:** still; sunset.
- **Motion:** steps down on beats, the suitcase bumping one step at a time.
- **Joins:** dissolve into S46, the sunset into the station's light.
- **Match:** s_015 (the bridge steps).
- **Key frame:** STYLE + LIGHT.sunset + SET.STEPS + "STUDENT pulls his suitcase down the steps into a
  subway entrance at sunset, towers behind" + NEGATIVE. refs: part3, cast_student.
- **Build:** "S45: walking down steps with feet planted on each tread."

---

## Part 4, the city (216.416 to 278.083)

Feeling: work and tiredness, many people and few connections; the Child keeps appearing in his
own warm light until the Man goes back to him. Cool greens and blues; the Child is the warmest
thing in every frame.

**Part painting prompt:**

> STYLE. A side-on panorama of a big Chinese city at night after rain: glass office towers with
> hundreds of lit windows, a pedestrian overpass with a wet shining deck, rivers of car lights
> below, and at the far end of the overpass a small boy in a straw hat glowing in his own warm
> summer light. LIGHT.night. NEGATIVE.

### S46 · 216.416 to 220.861 · ch2 · LRC 47 (216.96)

- **Action:** Rush hour on the platform; the train comes in from the left.
- **Frame:** the platform across the lower third; queues of commuters 230 px.
- **Camera / light:** still; metro, the train's windows warm.
- **Motion:** the train decelerates; commuters shift weight.
- **Joins:** dissolve in; continuous into S47.
- **Match:** s_019.
- **Key frame:** STYLE + LIGHT.metro + SET.PLATFORM + "a long subway train with lit windows slides
  into a crowded platform at rush hour, queues of commuters" + NEGATIVE. refs: part4.
- **Build:** "S46: the platform and train."

### S47 · 220.861 to 226.11 · ch2

- **Action:** The Man waits in the queue. At the platform's edge, in his own light, the Boy stands
  holding his hat. The doors open and the Man is carried in.
- **Frame:** the Man 240 px at x 0.45; the Child 150 px at x 0.7, warm.
- **Camera / light:** still; metro, the Child in june light.
- **Motion:** the queue steps forward on beats; the Man looks at the Child as he is carried in.
- **Joins:** continuous into S48.
- **Match:** s_020.
- **Key frame:** STYLE + LIGHT.metro + SET.PLATFORM + "MAN waits in a queue of commuters at the open
  train doors; at the platform's edge CHILD stands holding his straw hat, glowing warm in the
  green-grey station" + NEGATIVE. refs: part4, cast_man, cast_boy.
- **Build:** "S47: the Child's own light as a separate lighting pass."

### S48 · 226.11 to 229.749 · ch2 · LRC 48

- **Action:** The doors close between them; the Boy waves a little; the train pulls out right and
  he slides away.
- **Frame:** from inside: the Man 300 px behind the door glass; the Child outside.
- **Camera / light:** moves with the train; metro.
- **Motion:** the small wave; the platform slides left.
- **Joins:** dissolve into S49.
- **Match:** s_013.
- **Key frame:** STYLE + LIGHT.metro + SET.PLATFORM + "through the closed train door glass MAN looks
  out at CHILD on the platform giving a small wave as the train starts to move" + NEGATIVE.
  refs: part4, cast_man, cast_boy.
- **Build:** "S48: the door glass, the slide."

### S49 · 229.749 to 236.416 · ch2

- **Action:** The rented room at dusk, the towers outside. A video call with Grandma on the bed; the
  cat on the sill leans into his hand.
- **Frame:** a cut-away room; the Man 220 px seated on the bed's end; the phone's warm glow.
- **Camera / light:** still; dusk.
- **Motion:** the cat's lean, his laugh at the phone.
- **Joins:** dissolve in; dissolve into S50.
- **Match:** s_040.
- **Key frame:** STYLE + LIGHT.dusk + SET.ROOM + "MAN sits on the end of a narrow bed in a small
  rented room smiling at a video call with GRANDMA on his phone, a grey tabby on the sill leaning
  into his other hand, towers with lit windows outside" + NEGATIVE.
  refs: part4, cast_man, cast_grandma, cast_cat.
- **Build:** "S49: the room set; Grandma small on the screen."

### S50 · 236.416 to 243.14 · bridge · LRC 50 (237.92)

- **Action:** The Man at his office window at night, his hand on the glass; the camera draws back
  through the glass.
- **Frame:** starts on the Man 400 px half-figure; ends with his window one of a floor.
- **Camera / light:** a slow pull back; night.
- **Motion:** hand on glass, breath fogging it a little.
- **Joins:** dissolve in; continuous into S51.
- **Match:** s_016.
- **Key frame:** STYLE + LIGHT.night + SET.TOWER + "MAN stands at a tall office window at night with
  his hand on the glass, the city's lights below" + NEGATIVE. refs: part4, cast_man.
- **Build:** "S50: pull back through the curtain wall."

### S51 · 243.14 to 247.50 · bridge · LRC 51

- **Action:** His window is one of hundreds.
- **Frame:** the tower fills the frame; his window marked only by his shape.
- **Camera / light:** the pull back finishes, eased; night.
- **Motion:** some windows go dark one by one.
- **Joins:** continuous; dissolve into S52.
- **Match:** s_014.
- **Key frame:** STYLE + LIGHT.night + SET.TOWER + "a glass office tower at night seen whole, hundreds
  of lit windows, in one of them a tiny figure with his hand on the glass" + NEGATIVE.
  refs: part4, PREV(S50).
- **Build:** "S51: window grid with irregular lights, not a ruled pattern."

### S52 · 247.50 to 251.94 · bridge · LRC 52

- **Action:** The office at midnight: rows of desks, backs bent to the screens; he at the nearest.
- **Frame:** the Man 260 px seated at x 0.3; rows recede.
- **Camera / light:** still; tubes with monitors' glow.
- **Motion:** typing; a colleague leaves.
- **Joins:** dissolve in; dissolve into S53.
- **Match:** s_037.
- **Key frame:** STYLE + LIGHT.tubes + SET.OFFICE + "an open-plan office at midnight, rows of desks
  with glowing blank monitors, most seats empty, MAN at the nearest desk bent toward his screen"
  + NEGATIVE. refs: part4, cast_man.
- **Build:** "S52: the office set."

### S53 · 251.94 to 256.42 · bridge · LRC 53

- **Action:** The tower at night and the empty street below: under the one lit lamp the Boy looks
  up at the Man's window; the camera comes down to him.
- **Frame:** ends with the Child 150 px under the lamp, feet y 0.82; the tower above.
- **Camera / light:** a tilt down; night, the lamp and the Child warm.
- **Motion:** the Child holds his hat, looking up.
- **Joins:** dissolve in; continuous into S54.
- **Match:** s_018.
- **Key frame:** STYLE + LIGHT.night + SET.LAMPST + "CHILD stands alone under the one street lamp on
  an empty night street looking up at the lit windows of the office tower" + NEGATIVE.
  refs: part4, cast_boy.
- **Build:** "S53: the tilt down to the lamp."

### S54 · 256.42 to 259.05 · bridge (window dark 256.42)

- **Action:** The Man's window goes dark: he has left his desk. The Child waits.
- **Frame, camera, light:** as S53, held.
- **Motion:** the one window's light fades over 10 frames; the Child lowers his head and smiles.
- **Joins:** dissolve into S55 on the drop (259.05).
- **Match:** s_018.
- **Key frame:** STYLE + LIGHT.night + SET.LAMPST + "CHILD under the street lamp, above him one
  window in the tower has just gone dark" + NEGATIVE. refs: part4, cast_boy, PREV(S53).
- **Build:** "S54: one window fades."

### S55 · 259.05 to 261.63 · ch3 (DROP 259.05)

- **Action:** The band stops. The overpass after rain, car lights flowing beneath. The Man runs in
  from the right and stops, out of breath; at the far end the Boy waits.
- **Frame:** the deck across the lower third; the Man 240 px at x 0.75; the Child 150 px at x 0.2.
- **Camera / light:** still; night after rain.
- **Motion:** the run's deceleration over three steps; breathing hard.
- **Joins:** dissolve in; continuous into S56.
- **Match:** s_015 (the bridge over the canal).
- **Key frame:** STYLE + LIGHT.night + SET.OVERPASS + "MAN has run onto a wet pedestrian overpass and
  stops out of breath; at the far end CHILD waits in his own warm light; car lights flow below"
  + NEGATIVE. refs: part4, cast_man, cast_boy.
- **Build:** "S55: the overpass set and the run-stop."

### S56 · 261.63 to 268.2 · ch3 · LRC 55

- **Action:** The Man walks to him slowly; the Boy smiles.
- **Frame:** the two closing to 0.5 m apart at x 0.45 and 0.55.
- **Camera / light:** a slow drift left with the Man.
- **Motion:** a slow walk, steps on every other beat; no sliding.
- **Joins:** continuous into S57.
- **Match:** s_028.
- **Key frame:** STYLE + LIGHT.night + SET.OVERPASS + "MAN walks slowly along the wet overpass toward
  CHILD who stands waiting and smiling" + NEGATIVE. refs: part4, cast_man, cast_boy, PREV(S55).
- **Build:** "S56: the slow walk at half cadence; step length shortened to match."

### S57 · 268.2 to 270.56 · ch3 (the hat 268.2)

- **Action:** The Boy takes off his straw hat.
- **Frame:** closer: both half-figure, the Man kneeling to the Boy's height.
- **Camera / light:** still; the Child's warm light falling on the Man's face.
- **Motion:** the hat lifted with both hands.
- **Joins:** continuous into S58.
- **Match:** kid_76.
- **Key frame:** STYLE + LIGHT.night + SET.OVERPASS + "MAN kneels on the overpass in front of CHILD,
  who takes off his straw hat with both hands, his warm light on the man's face" + NEGATIVE.
  refs: part4, cast_man, cast_boy.
- **Build:** "S57: the kneel; the hat as a prop held by both hands' IK."

### S58 · 270.56 to 274.194 · ch3 · LRC 56

- **Action:** He holds it out; the Man takes it; for a moment both hold it.
- **Frame, camera, light:** as S57.
- **Motion:** the hand-over across 1 s; a held moment of a bar.
- **Joins:** continuous into S59.
- **Match:** kid_76.
- **Key frame:** STYLE + LIGHT.night + SET.OVERPASS + "MAN and CHILD both holding the straw hat
  between them for a moment" + NEGATIVE. refs: part4, cast_man, cast_boy, PREV(S57).
- **Build:** "S58: the shared hold."

### S59 · 274.194 to 278.083 · ch3 (HIT_CH4 278.08)

- **Action:** The Boy steps back two paces; the wind rises, gold leaves, the lights blooming, to the
  hit.
- **Frame:** back to the wider frame; the Man stands with the hat.
- **Camera / light:** still; bloom rising over the last bar.
- **Motion:** two steps back on the beats (each foot planted); leaves swirl in from the left.
- **Joins:** continuous into S60 on the hit.
- **Match:** s_022.
- **Key frame:** STYLE + LIGHT.night + SET.OVERPASS + "CHILD steps back from MAN, who holds the straw
  hat to his chest, as a warm wind lifts gold leaves around them and the city lights bloom" +
  NEGATIVE. refs: part4, cast_man, cast_boy.
- **Build:** "S59: the wind field and bloom to the hit."

---

## Part 5, the run back (278.083 to 288.36)

Feeling: joy, chasing his own childhood back through the day. One continuous run to the left;
the places change behind things passing close in front, each edge crossing the frame's middle on
the bar line. The day runs backwards.

**Part painting prompt:**

> STYLE. A side-on panorama that turns from a night city on the right through a dusk ginkgo avenue
> and a school in the afternoon to a village road in the morning on the left, a small boy in a
> straw hat running left laughing and a young man running after him holding the hat to his chest.
> Light from night on the right to morning on the left. NEGATIVE.

### S60 · 278.083 to 280.861 · ch4

- **Action:** The Boy turns and runs off left, laughing; the Man runs after him with the hat held to
  his chest.
- **Frame:** both at x 0.4 to 0.55; the Child ahead.
- **Camera / light:** runs with them; night bloom easing.
- **Motion:** runs on half beats; the hat arm held, the free arm against the legs.
- **Joins:** continuous from S59; a ginkgo trunk wipes into S61.
- **Match:** s_028 (mirrored).
- **Key frame:** STYLE + LIGHT.night + SET.OVERPASS + "CHILD runs off to the left laughing and MAN
  runs after him holding the straw hat to his chest" + NEGATIVE. refs: part5, cast_man, cast_boy.
- **Build:** "S60: the run to the left; the runs' phases locked to the half beats."

### S61 · 280.861 to 283.083 · ch4 (wipe 280.86)

- **Action:** The campus ginkgo avenue at dusk.
- **Frame, camera:** as S60; the trunk's edge crosses the middle at 280.86.
- **Light:** dusk.
- **Joins:** a green train wipes into S62.
- **Match:** s_021.
- **Key frame:** STYLE + LIGHT.dusk + SET.GINKGO + "CHILD and MAN run left down the ginkgo avenue at
  dusk, golden leaves flying" + NEGATIVE. refs: part5, cast_man, cast_boy.
- **Build:** "S61: the avenue at run speed with three parallax depths."

### S62 · 283.083 to 285.305 · ch4 (wipe 283.08)

- **Action:** The school in the afternoon; the papers fly back into its windows.
- **Light:** afternoon (golden).
- **Joins:** a concrete pole wipes into S63.
- **Match:** s_014.
- **Key frame:** STYLE + LIGHT.golden + SET.SCHOOL + "CHILD and MAN run left past the school while
  sheets of paper fly back up into its windows" + NEGATIVE. refs: part5, cast_man, cast_boy.
- **Build:** "S62: S26's paper run backwards in time."

### S63 · 285.305 to 288.36 · ch4 (wipe 285.31)

- **Action:** The village road in the morning.
- **Light:** morning.
- **Joins:** match cut on the stride into S64.
- **Match:** s_020.
- **Key frame:** STYLE + LIGHT.morning + SET.ROAD + "CHILD and MAN run left along the village road in
  the morning past electricity poles" + NEGATIVE. refs: part5, cast_man, cast_boy.
- **Build:** "S63: the road from S13 seen at run speed; the stride continues into S64."

---

## Part 6, the field (288.36 to 337.49)

Feeling: letting him go, gratefully. The opening's place at sunrise. Warm, open, quiet.

**Part painting prompt:**

> STYLE. A side-on panorama of terraced rice paddies at sunrise, the sun rising on the left, a long
> earth ridge path running into the light, the rice moving in the wind, a thin line of chimney
> smoke from a farmhouse far off, a young man standing on the near ridge holding a straw hat.
> LIGHT.dawn. NEGATIVE.

### S64 · 288.36 to 296.416 · last · LRC 59

- **Action:** On the village road the Man slows and stops, out of breath, the hat at his chest. The
  Boy runs on along the ridge path into the paddies.
- **Frame:** the Man 240 px stops at x 0.6; the Child runs left and gets smaller on the receding
  path.
- **Camera / light:** slows with the Man and stops; morning toward dawn gold.
- **Motion:** the Man's run slows over four steps to a stand; breathing.
- **Joins:** match cut from S63; continuous into S65.
- **Match:** s_041.
- **Key frame:** STYLE + LIGHT.morning + SET.FIELD + "MAN has stopped on the road holding the straw hat
  to his chest, out of breath, watching CHILD run away along the ridge path into the paddies" +
  NEGATIVE. refs: part6, cast_man, cast_boy.
- **Build:** "S64: the stop and the Child receding along a path that goes into depth."

### S65 · 296.416 to 303.083 · last

- **Action:** The Boy smaller and smaller toward the rising sun; the Man's back in the foreground.
- **Frame:** the Man from behind at x 0.7, 300 px; the Child 60 to 30 px.
- **Camera / light:** still; dawn, the sun on the left.
- **Motion:** wind in the rice and the Man's shirt.
- **Joins:** dissolve into S66.
- **Match:** s_043.
- **Key frame:** STYLE + LIGHT.dawn + SET.FIELD + "MAN seen from behind on the near ridge watching a
  tiny CHILD run along the far ridge path toward the rising sun" + NEGATIVE.
  refs: part6, cast_man, cast_boy.
- **Build:** "S65: the held back view."

### S66 · 303.083 to 310.35 · outro · LRC 60 (the wave 305 to 308.6)

- **Action:** The field at sunrise, the opening's picture. On the far ridge the Boy stops, turns and
  waves with his whole arm.
- **Frame:** the wide field of S02 without the tree's shade; the Child 90 px on the far ridge.
- **Camera / light:** still; dawn.
- **Motion:** the turn in three steps; the whole-arm wave 305 to 308.6.
- **Joins:** dissolve in; continuous into S67.
- **Match:** s_041.
- **Key frame:** STYLE + LIGHT.dawn + SET.FIELD + "on the far ridge path among the rice fields CHILD
  has turned and waves with his whole arm, the sun rising behind him" + NEGATIVE.
  refs: part6, cast_boy, PREV(S02).
- **Build:** "S66: the turn and the wave."

### S67 · 310.35 to 314.3 · outro (the light takes him 310.35)

- **Action:** He runs on into the sun and the light takes him; dragonflies lift where he was.
- **Frame, camera:** as S66.
- **Light:** a gold bloom built over one bar, then easing.
- **Motion:** the run into the sun; he dissolves into the bloom.
- **Joins:** continuous into S68.
- **Match:** s_043.
- **Key frame:** STYLE + LIGHT.dawn + SET.FIELD + "a soft gold bloom of sunrise on the far ridge
  where a child has just run into the light, dragonflies rising" + NEGATIVE. refs: part6, PREV(S66).
- **Build:** "S67: the bloom under the flash limit."

### S68 · 314.3 to 323.083 · outro (BAND_END 314.3, the hat 317.6 to 319.4, the caption 318.64)

- **Action:** The band ends. The Man alone on the near ridge, the wind in the rice. He looks at the
  hat and puts it on. The owner's caption begins to write itself into the sky.
- **Frame:** the Man 260 px at x 0.4, feet y 0.82; the caption upper right, in the sky.
- **Camera / light:** still; golden.
- **Motion:** the hat raised with both hands and settled; then stillness and breath.
- **Joins:** continuous into S69.
- **Match:** kid_46.
- **Key frame:** STYLE + LIGHT.golden + SET.FIELD + "MAN alone on the ridge path puts the straw hat on
  his head, the rice moving in the wind, an empty golden sky above" + NEGATIVE.
  refs: part6, cast_man.
- **Build:** "S68: putting on the hat; the caption from bc/story.py written stroke by stroke."

### S69 · 323.083 to 329.749 · outro

- **Action:** He turns and walks back right, toward his life. Far off, smoke rises from Grandma's
  chimney.
- **Frame:** the Man walks right from x 0.4; the chimney smoke at x 0.85 on the far layer.
- **Camera / light:** tracks gently then lets him go; golden to morning.
- **Motion:** the turn in two steps; a calm walk on the beats.
- **Joins:** continuous into S70.
- **Match:** s_028.
- **Key frame:** STYLE + LIGHT.golden + SET.FIELD + "MAN in the straw hat walks away to the right along
  the ridge path, far off a thin line of smoke rises from a farmhouse chimney" + NEGATIVE.
  refs: part6, cast_man.
- **Build:** "S69: the walk right; the smoke column."

### S70 · 329.749 to 337.49 · outro (the caption fades 329.75 to 331.97, black by 335.3)

- **Action:** The camera rises to the sky, as at the opening. The caption fades; black by the last
  sound.
- **Frame:** sky; the field leaves the bottom edge by 333.
- **Camera / light:** a slow tilt up mirroring S01; morning sky fading to black 332 to 335.3.
- **Motion:** one bird crosses.
- **Joins:** black to the end.
- **Match:** s_006.
- **Key frame:** STYLE + LIGHT.morning + "a vast calm morning sky over unseen fields, soft lit clouds,
  one bird" + NEGATIVE. refs: part6, PREV(S01).
- **Build:** "S70: the tilt up and the fade to black."
