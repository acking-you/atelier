# bx: 《不重逢》, version 2's film as drawn animation

A music film for one studio recording (华晨宇, album 《量变临界点》, 5:37.49, 108 BPM, 4/4, bar =
2.222 s), 1920x1080, 30 fps, 10,125 frames; video time 0 = audio time 0. Every frame is a pure
function of the recording's time. Sections, line stamps, beats and measured attacks come from
`bc/data/timeline.json` (`src/kit/timeline.ts`), never from guesses.

`bx/` tells this film's second version again. Version 2 (Motion Canvas, every pixel drawn by
canvas code, archived in `bc/_attic/v2_motion_canvas/`) is the version the owner judged best for its
story, its changes of scene, its meetings with the child self and its towers of lit windows, and
worst for its figures, its motion and its nature. So here the **story, cuts, timing and devices are
version 2's**, and the **picture is new**. It took two tries on 2026-12-02. Version 6 drew every
picture with the codex CLI as the assets of a game (painted plates, strips of drawings) and pasted
them together in code; the owner chose its look (cel figures on gouache) and rejected its motion:
"like a slide show", figures not where they should be, vehicles off their roads. Version 7, the
film as it stands, keeps the look and makes every shot move as one drawing: codex paints the shot's
key frames, Google Flow's video model (Omni 1.2 Flash, on the owner's own subscription) animates
from one to the next, and code joins the shots on the music and draws what falls, drifts and
bursts over them. How a shot is made is in [PRODUCTION.md](PRODUCTION.md); the film beat by beat
in [STORYBOARD.md](STORYBOARD.md).

**Toolchain:** key frames from `python -m bx.art` (codex), takes from `python -m bx.flow` (Google
Flow through gflow-cli; checked for jumps and held drawings, conformed to 30 pictures a second);
the film is TypeScript on Canvas 2D inside the Motion Canvas project version 2 left (the editor
previews it with its soundtrack, `tools/render.mjs` renders it headless through the same code).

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

1. **No lyric text anywhere**: not in code, comments, file names, data, prompts, review images or
   reports. Lines are addressed by 0-based LRC index and time, or paraphrased. Tests use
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
   Pictures are files: a frame is drawn again until it has every picture it asks for, so slices
   and chunks agree. The headless tools draw the canvas in software (`tools/lib.mjs`).
4. **Pictures are made for this film**: by codex from our own descriptions, with the model sheets
   of our own cast and our own pictures that carry the look attached. No prompt names a real
   person, a living artist, a studio or another film, and none carries anything personal.

## The look

- **Format.** 1920x1080 frames, the picture letterboxed to 2.35:1 (bars of 131.5 px, `LB`); the
  lyric line sits in the lower bar. Text and important action stay inside the picture band.
- **A hand-drawn 2D animated film**, the look the owner chose from the worked example on
  2026-12-02. **Backgrounds are painted plates**: gouache on paper, soft brushwork, real light and
  air, no outlines; a tracking shot is layers of them at different parallax. **People, animals and
  the props that move are cel drawings**: a thin dark-brown line, flat colour, one shadow tone,
  simple faces that act (dark oval eyes, a small mouth, blush on the young). Natural storybook
  proportions: four and a half heads at eight, seven at nineteen. One identity mark across all
  ages: the upright tuft of hair (呆毛). Never the soft volumes of a 3D render on a figure.
- **The child self 他** is the 8-year-old in his faded yellow T-shirt and straw hat, and he carries
  his own light: whatever the scene's light, he is lit by his summer afternoon (a warm glow round
  him). That is how he reads in a night subway or an office reflection.
- **Devices kept from version 2, drawn by code**: the stage's joys and pains as panels on paper
  arriving on bar lines, the page-turn wipes of the seasons, the towers as grids of lit windows and
  their turn into rows of identical figures, the flock of test papers, fireworks, weather, speed
  lines in the run. Never sound-effect lettering.
- **Colour script.** Village: misty dawn, saturated summer noon, golden dusk, New Year night,
  grey winter morning, four seasons. School: cool morning, fluorescent classroom, lamp-lit night
  study, orange sunset, white June heat. Campus: late-summer gold through the train window, the
  tunnel's dark, ginkgo gold, blue campus night, grey rain, bright June. City: flat daylight,
  green-white subway light, blue night of lit windows, the wet night of the overpass; then the run
  takes the light backward through the day, night to dawn, and the film ends in the light it began
  with.
- **Motion.** Drawings are held two to four frames and stepped on the beat; where a figure stands
  moves every frame, at the pace of its drawings, so feet do not slide. Walks step on the beat
  (108 BPM is a walking cadence), runs on half beats. Cuts on bar lines or on a line's stamp; the
  hits at 127.52 and 278.08 are the two biggest cuts. Quiet moments hold but nobody is frozen.
  Nothing pops, nothing is faded away, no camera move without a reason.

## How it is built

- `art.py` and `art/`: the pictures. `art/spec/*.json` says what to paint (our descriptions),
  `art/ref/` holds the cast's model sheets, `art/plates/` the key frames (and version 6's
  backgrounds, which the key frames were painted from); `art/raw/` (not in git) keeps what codex
  returned and the thread of each picture's conversation.
- `flow.py` and `art/shots/*.json`: the takes. A shot's script (its key frames, its camera, what
  happens and when) goes to Flow; the take comes back at 720p into `art/raw/takes/`; `check`
  finds jumps, stale chains and held drawings; `pick` fetches Flow's 4K of the chosen take and
  writes `art/clips/ID/` (not in git): one 1080p picture a frame, held drawings replaced by
  in-betweens, a mask of the open sky beside each picture where fireworks need it.
- `src/kit/`: `art.ts` (clips: `clipShot`, `clipCam`, `inSky`; and version 6's plates and sprites
  where a panel still uses one), `core.ts` (numbers,
  hashing, colour, paths), `timeline.ts` (the clock), `frame.ts` (the Frame: camera, parallax
  layers, finish), `light.ts`, `fx.ts` (panels, screentone, speed lines, transitions), and what is
  still used of version 2's `world/` and `sets/` (weather, the window grids).
- `src/film/`: `frame.ts` (drawFrame: part by span, finish, lyric line), `registry.ts` (parts by
  time span; each part loads on its own, so a broken part shows as a placeholder and a reported
  problem while the others still draw, and a final render refuses to start until there are none),
  `story.ts` (the numbers parts must agree on), `shots.ts` (a part as a list of shots and the
  transitions between them), `text.ts` (lyric line, caption, title).
- `src/acts/`: the parts of the film, one time span each, their shot lists as built in each file's
  header: `a1_village` (0 to 71.45), `a2_school` (to 127.527), `a3_travel` (to 147.527), `a3_campus`
  (to 198.64), `a3_grad` (to 216.416), `a4_city` (to 278.083), `a5_run` (to 288.36), `a5_field` (to the
  end). A part's helpers are `_<id>_*.ts` beside it; a leading underscore keeps a module out of the
  registry.
- `tools/`: `still.mjs` (stills and contact sheets), `render.mjs` (the film or a slice, chunked
  over headless Edge pages, x264, the recording muxed, the container checked), `pops.mjs` (jumps in
  an encoded clip that are not declared cuts, stutters in moving picture, stretches where nothing
  moves).

## Checks

Version 6 as rendered on 2026-12-02 (`output/buchongfeng-mv-v6.mp4`):

| Check | Result |
| --- | --- |
| the finished file | 10,125 frames from 0, h264 1920x1080 30 fps, AAC 48 kHz, 367 MB |
| sound against the recording | correlation 1.000 at 0.00 ms lag at 20 s, 150 s and 300 s; level ratio 0.999 |
| `tools/pops.mjs` on the finished file | 119 frame steps stand out; 72 are the declared cuts; the other 47 are changes of drawing of a large figure on a beat (the snack, the exam close-up, the sketchbook, the graduation, the hat), 16 of them looked at as before-and-after pairs: no change of size or place among them |
| stutters | 32 frames listed, in three places: the third panel arriving (81.9), the tunnel's lamps (139 to 146.4, a pulse a beat, by design), the closed doors before the train moves (227.0) |
| dead stretches | one, the black after the last sound (335.2 to the end) |
| every shot | read in five contact sheets of 30 frames (`bx/_review/r1.jpg` to `r5.jpg`) after the second pass; each part's shots also read by the agent that built it (stills at three moments, strips on their sheets, frame strips across changes of strip) |
| lyric line | placeholder only: it sits in the lower bar, clear of the picture |
| types | `npx tsc --noEmit -p .` clean; the modules of version 2's kit that nothing reaches any more are deleted |

Nobody has watched the film at speed but the owner: the checks above stand in for that.

## Soft spots

- **Acting is pose to pose.** An action is three to eight held drawings changed on beats, with
  nothing drawn in between; walks, runs and rides are eight-drawing cycles. That is limited
  animation by choice, but a large figure changing drawing is a visible step (the 47 above).
- **Small differences between strips of one character**: hair a shade darker where the running
  strip gives way to the sparkler strip (40.3); the child self about 0.72 of the Man's height on the
  overpass, taller than his model sheet says; he is warmer after the cut at 274.19 than before it.
- **Repeats**: the job fair's knots of applicants are three strips mirrored and shifted (187 to
  191.5); the far paddies of the run back are one painting repeated (285 to 296); the exercise
  field is regular rows.
- **Vehicles**: the minibus is still in sight at the cut (71.45) and uses a side-view drawing on a
  road that runs diagonally; the coach of the winter morning waits at the cut instead of taking
  the parents in.
- **Stairs**: on the way down into the subway (215.2 to 216.4) his legs are cut by the landing line
  rather than walking on visible treads.
- **Missing in-betweens that show**: the hat going from his chest to above his head (318.0); the
  Man straightening up (297.0, 297.5).
- **The lake** (173.4 to 178.1): the pair is small, and the water mirrors the bank geometrically.
- **Kept from version 2 as they were**: the towers' grids of windows with their small code-drawn
  figures (the owner's favourite device), the panels' borders, weather, fireworks, the flock of
  papers. Two face close-ups of version 2's shot list remain because they are beats of the story,
  not the two the owner faulted: his face in the rain (184.7) and the child's smile on the overpass
  (265.3).
- **The first pictures have no codex session on record** (the records were lost when the first look
  was put back): `fix` on one of them opens a new session on the picture as it stands.
- The real lyric lines have not been seen in the picture by an agent; only their placeholder.

