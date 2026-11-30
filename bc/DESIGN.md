# bc: 《不重逢》, story, look and how the film is made

A music film for one studio recording (华晨宇, album 《量变临界点》, 5:37.49, 108 BPM, 4/4, bar =
2.222 s), 1920x1080, 30 fps, 10,125 frames; video time 0 = audio time 0. Every frame is a pure
function of the recording's time. Sections, line stamps, beats and measured attacks come from
`data/timeline.json` (`src/kit/timeline.ts`), never from guesses.

**Toolchain: Motion Canvas (TypeScript) on Canvas 2D**, the owner's choice for its clean shapes
and smooth motion. Every pixel is drawn by our own canvas code; the Motion Canvas editor previews
the film with its soundtrack (`npm start`), and `tools/render.mjs` renders it headless through the
same code. Python is used once, to measure the recording (`python -m bc.analyze`).

## The idea

A life told as one road, left to right: the rice fields of a village, a county-town school, the
green train, a university, a big city. The song's 他 is the narrator's own child self, the boy he
was at eight, and the song's 我 is the grown man who never said goodbye to him. At every stage of
growing up the boy is left a little further behind: through a train window, across a subway
platform, in the reflection of an office window at night. On a night overpass the boy finally
waits for him, hands him his straw hat, and runs back down the whole road of their life, through
every place in reverse, into the sunrise over the field where the film began. The man stays,
with the hat. The owner's line 长大是一件无人生还的事情 is the one caption of the film, in the
outro, when the music has gone.

Each stage carries its own joy and its own pain (STORYBOARD.md has them beat by beat):

| Stage | Age | Joy | Pain |
| --- | --- | --- | --- |
| Village | 8 to 12 | the yellow dog, dragonflies, a kite over the fields, New Year with his parents home, fireworks on Dad's shoulders | his parents leave after New Year; waiting under the village tree, season after season |
| School | 13 to 18 | a best friend, snacks passed between bunks, racing bicycles at sunset, exam papers thrown out of the windows like a flock of birds | his name low on the ranking board, new glasses, homesick nights in the dorm, the exam hall |
| Campus | 18 to 22 | the ginkgo avenue, roommates and a guitar, first love by the lake, caps in the air | a missed call from Grandma, the sketchbook put away, a breakup in the rain, the job-fair crowd, friends leaving in every direction |
| City | 22 to 26 | the first pay (a new phone for Grandma, her face on video), a small room with a cat, the sky from a rooftop | the rush-hour subway, overtime, a tower of identical lit windows |

## Hard rules

1. **No lyric text anywhere**: not in code, comments, file names, data, review images or reports.
   Lines are addressed by 0-based LRC index and time, or paraphrased. Tests use
   `--lyrics placeholder`; the render with the real lyric file is run by the owner. Signs, books,
   screens and paper in the picture carry abstract marks (strokes, bars, dots), never words. The
   only words in the picture are the title and artist read from `reference/buchongfeng/meta.json`,
   and the owner's caption (`src/film/story.ts`).
2. **Gentle**: growing up hurts here, but nobody is a villain (parents leave to work, not to abandon;
   the city's crowds are tired, not cruel). The picture shows no danger: no roof edges, no railway
   tracks or water as a menace; the overpass has railings and the man stays back from them.
   Grandma is still there at the end: the last picture has smoke rising from her chimney. The end
   is warm and open: the man keeps the hat and walks on.
3. **Determinism**: a frame is a pure function of t. No `Math.random`, no wall clock, no state
   carried between frames; randomness is `rnd(i, salt)`; caches are pure functions of their keys.
   The headless tools draw the canvas in software (`tools/lib.mjs`): there a frame comes out bit
   for bit the same whatever the page drew before it, which the GPU canvas did not do.
4. **Craft over effects**: one clear key light per shot, the protagonist the clearest shape, no
   uniform sizes or even spacing in anything natural, no outlines on backgrounds.

## The look (art bible)

- **Format.** 1920x1080 frames, the picture letterboxed to 2.35:1 (bars of 131.5 px, `LB`); the
  lyric line sits in the lower bar. Text and important action stay inside the picture band.
- **Backgrounds are painted, not outlined.** Flat colour with soft gradients, layered by parallax
  (sky 0, far mountains 0.1 to 0.2, hills 0.3 to 0.5, the road 1, foreground grass 1.2 to 1.6),
  pulled toward the horizon colour by distance (`F.tone`, `F.fogw`). Shapes are hand-drawn: no
  ruled lines on anything natural, no repeated spacing. Built things (houses, the school, towers)
  may be straight but have a soft painted edge and a light/shade side.
- **People are simplified manga figures** (小人): big head, small body, round friendly shapes,
  coloured line art (each fill's line is the fill darkened toward the light's ink, `F.ink`),
  tapered pen lines (thicker outer contour, thin inner lines), cel shading with one shadow tone on
  the side away from the key light and a thin rim on the sun side when backlit. Faces are simple:
  black oval eyes with one highlight, short brows, a small mouth, blush on the young ones. The
  eyes act: blinks, smiles (arcs), tears, a tired lid on the grown man. Proportions: 3 heads at 8,
  4 at 14, 4.8 at 20, 5.2 at 26. One identity mark across all ages: the cowlick (呆毛).
- **The child self 他** is the 8-year-old in his faded yellow T-shirt and straw hat, and he carries
  his own light: whatever the scene's light, he is lit by his summer afternoon (warm key, golden
  rim, a soft glow). That is how he reads in a night subway or an office reflection.
- **Props that move have lines** (the bus, the train, bicycles, the kite, the hat, papers); the
  set does not.
- **Manga devices, sparingly**: a stage's joys and pains as animated panels on paper (ink borders,
  gutters, panels arriving on bar lines; pain panels in screentone grey, joy panels in colour),
  speed lines in runs, focus lines in the two "look at me" close-ups, sweat drops and sparkles
  only where a manga would use them. Never sound-effect lettering.
- **Colour script.** Village: misty dawn, saturated summer noon, golden dusk, New Year night,
  grey winter morning, four seasons. School: cool morning, fluorescent classroom, lamp-lit night
  study, orange sunset, white June heat. Campus: late-summer gold through the train window, the
  tunnel's dark, ginkgo gold, blue campus night, grey rain, bright June. City: flat daylight,
  green-white subway light, blue night of lit windows, the wet night of the overpass; then the run
  takes the light backward through the day, night to dawn, and the film ends in the light it began
  with.
- **Motion.** Walks step on the beat (108 BPM is a natural walking cadence), runs on half beats.
  Cuts on bar lines or on a line's stamp; the hits at 127.52 and 278.08 are the two biggest cuts.
  Quiet moments hold. Nothing pops, nothing flickers, no camera move without a reason.

## How it is built

- `src/kit/`: the drawing kit. `core.ts` (numbers, hashing, noise, OKLab colour, paths, pens),
  `timeline.ts` (the clock), `light.ts` (Light presets and mixing), `frame.ts` (the Frame: camera,
  parallax layers, tone, finish), `people/` (the figures: rig, faces, cast, motion), `world/`
  (sky, land, water, trees, weather, creatures), `sets/` (the places of each stage), `fx.ts`
  (panels, screentone, speed and focus lines, transitions). Each has its doc in its header.
- `src/film/`: `frame.ts` (drawFrame: part by span, finish, lyric line), `registry.ts` (parts by
  time span; each part loads on its own, so a broken part shows as a placeholder and a reported
  problem while the others still draw, and a final render refuses to start until there are none),
  `story.ts` (the numbers parts must agree on), `shots.ts` (a part as a list of shots and the
  transitions between them), `text.ts` (lyric line, caption, title).
- `src/acts/`: the parts of the film, one time span each, their shot lists as built in each file's
  header: `a1_village` (0 to 71.45), `a2_school` (to 127.527), `a3_campus` (to 216.416),
  `a4_city` (to 278.083), `a5_run` (the run back, to 288.36) and `a5_field` (to the end). A part's
  helpers are `_<id>_*.ts` beside it (`_vil_`, `_sch_`, `_cam_`, `_cty_`); a leading underscore keeps
  a module out of the registry.
- `src/proofs/`: one kit piece or one problem drawn on its own (`--proof NAME`), kept as regression
  checks for the kit.
- `src/mc/`: the Motion Canvas scene (one Stage node whose draw() is the film's frame function).
- `tools/`: `still.mjs` (stills and contact sheets), `render.mjs` (the film or a slice, chunked
  over headless Edge pages, x264, the recording muxed, the container checked), `pops.mjs` (jumps in
  an encoded clip that are not declared cuts, and holds: frames that hardly change while the
  picture around them moves, a stutter in the motion).
