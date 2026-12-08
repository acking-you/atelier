# bo: 《不重逢》, version 8: the film painted by code, dab by dab

A music film for one studio recording (华晨宇, album 《量变临界点》, 5:37.49, 108 BPM, 4/4, bar =
2.222 s), 1920x1080, 30 fps, 10,125 frames; video time 0 = audio time 0. Every frame is a pure
function of the recording's time. Beats, bars and line stamps come from `bc/data/timeline.json`.

**Toolchain:** Python (skia, numpy, scipy), run from the repository root as `python -m bo.…`.

## Why this version

The story, the cuts and the devices are version 2's (a life told as one road, the child self left
further behind at every stage, the hat handed over on a night footbridge, the run back into the
sunrise; see [the work's page](../docs/works/buchongfeng.md)). Versions 6 and 7 tried to get the
picture from outside: drawings pasted together read as a slide show, and a video model between
key frames gave picture and motion the owner called crude. On 2026-12-02 the owner set the rule
this version is built on:

- the final picture is drawn by our own program, in an impressionist oil manner (Monet), and it
  may be painted from pictures;
- scenes that need figures moving at a high frame rate are few; the shots are restaged around
  what a program controls well;
- everything tried before may be used as material, but nothing of it reaches the screen unpainted.

## The picture

- **Every shot is a canvas.** `bo/paint.py` paints a motif again on a toned ground in six layers
  of short loaded strokes, large ones first: strokes follow the forms (structure tensor), colour
  is broken (neighbouring dabs lean warm and cool), nothing is black (shadows go blue-violet),
  fine dabs go only where the canvas is still wrong. The motifs are the studies and key frames in
  `bx/art/plates` (painted by the codex CLI from our own descriptions for versions 6 and 7), or
  pictures drawn by code (the towers of lit windows, a bare wall). A canvas is about 80,000 dabs
  and ten seconds of work; it is kept in `bo/_cache` (not in git).
- **Format.** The picture is letterboxed to 2.35:1 (bars of 131.5 px); the lyric line sits in the
  lower bar. A canvas is 2400 px wide for a frame that shows it whole.
- **What moves** is, in this order of preference: the paint itself (a canvas laid over the one
  before, a state laid in), the camera (slow, at one speed through a shot), light (washes, glows,
  a flash), weather and small things as dabs (`bo/air.py`, `bo/dabs.py`: leaves, petals, snow,
  rain and its rings, smoke, sparks, fireworks, dust in a sunbeam, sheets of paper, stars), the
  canvas's own dabs (light winking on water, wind going through grass in waves), and only then
  figures.
- **Figures.** Large figures are part of their canvas and hold a pose; a new pose is a new state
  of the same canvas, painted only where the two motifs differ (`paint.chain`), and it takes over
  in one frame, on a beat. Small figures that walk, run or ride are painted from strips of
  drawings (`bx/art/sprites`, `dabs.Strip`): each drawing once, in dabs kept inside its outline;
  exactly one drawing a frame, each held a whole number of frames, the body's travel continuous at
  the pace of the drawings.

## Rules learnt here (each was a fault the owner saw)

1. **Never two poses of one figure in a frame.** No cross-fade between drawings, no dabs that
   travel from one pose to the next. Smoother limbs need more drawings, not in-betweens.
2. **Paint stays inside the drawing's outline.** Dabs wider than a limb spill and read as a
   second, fatter limb behind it. A figure drawn small gets the large dabs only.
3. **Look at every drawing before it is used.** The strip of the boy on the seat had a strip of
   shirt behind his arm that read as a third arm; `dabs.MEND` takes such a shape out, by name.
4. **A join must not show a figure twice.** A canvas laid from the left reaches the old shot's
   figure and the new shot's figure at different moments: the new figure must stand on the side
   the paint reaches later (or the sweep is turned round, or the join is a cut). The four seasons
   are staged for it (`bo/seasons.py`).
5. **No lyric text anywhere**: lines are addressed by LRC index and time; the render reads the
   file. The only words in the picture are the title and artist (from `reference/…/meta.json`)
   and the owner's own line in the sky at the end (`bo/home.py`).
6. **Gentle**: nobody is a villain; no edge, track or water as a threat (the footbridge has
   railings and the man stays on the walkway); the end is warm and open, with smoke from
   Grandma's chimney.
7. **Determinism**: nothing is carried from frame to frame; every random number is a hash of
   fixed numbers; canvases are painted from seeds.

## The film

| Span | Module | What |
| --- | --- | --- |
| 0 – 24.73 | `opening.py` | the bare canvas and the dawn laid on it; the ridge run after a dragonfly; the path into the fields |
| 24.73 – 54.19 | `village.py` | the kite, the grass and the dog, the hilltop and the bus going; New Year's Eve: the lit window, the sparkler, fireworks from Dad's shoulders; the grey morning the parents leave |
| 54.19 – 63.08 | `seasons.py` | one view four times, a season every two bars, each laid over the last from the left like a page turned |
| 63.08 – 71.45 | `village.py` | the road to the bus: he passes behind a pole and comes out a year older; the bus into the sunrise |
| 71.45 – 127.53 | `school.py` | the station, the street to the gate, three grey studies of what school asked, the glasses, the dormitory, exercises, basketball, two bicycles at sunset and the race, the child on the road behind, the exam and its clock (the second hand reaches twelve on the bell), the papers out of the windows becoming birds |
| 127.53 – 198.64 | `campus.py` | the station and the train; the country sliding past the window with the child running after the train; the tunnel's lamps on the beat; the gate, the ginkgo avenue, the dormitory and a call not taken, the lake and the child in the water, the sketchbook, the rain, the job fair, the library emptying, the washroom mirror |
| 198.64 – 278.08 | `city.py` | graduation; the parting; the subway and the child on the platform; three pictures of what the city gave; the towers of lit windows that become rows of the same worker; the office; the child under the street lamp; the footbridge and the hat; the wind |
| 278.08 – 337.49 | `home.py` | the run back through the avenue, the school and the village road, each laid over the last while they run; the man spent; the child down the ridge path, his wave, the light that takes him; the hat; the owner's line; the walk home; the sky of the opening |

Joins: a shot with an `enter` time is laid over the one before, dab by dab, in the direction its
canvas was painted (from the left as the road goes on; from the right on the way back); the
others cut, on bar lines or line stamps. The two biggest cuts are the hits at 127.53 and 278.08.

## How it is built

- `paint.py`: the brush (`paint`), states of one view (`chain`, `changed`), the store (`kept`).
- `dabs.py`: one dab; `Strip` (figures from drawings) and `stepped`; `Glints` and `Sway` (a
  canvas's own dabs moving); leaves, petals and snow (`falling`); a bird, a dragonfly.
- `air.py`: rain, rings, smoke, sparks, fireworks (`burst`), dust, stars, sheets, a far bus,
  a cloud's shadow.
- `stage.py`: the frame, the camera, light (`wash`, `glow`), `front` (a part of the canvas
  painted again over a figure), `stack` and `wider` (motifs for a camera that tilts or travels).
- `tableau.py`: `Tab` (a view, its states, its camera, what moves on it), `Wall` (small canvases
  arriving on a wall), helpers for places and paths.
- `film.py`: the shots in order, the joins, the lyric line (`bc/lyrics.py`).
- `render.py`, `sheet.py`, `check.py`: the film or a slice with the recording under it; contact
  sheets; jumps, stutters and dead stretches of a finished file read against what the film means.

```bash
.venv/bin/python -m bo.render --out - --prepare                      # paint every canvas (about 5 minutes)
.venv/bin/python -m bo.sheet --t0 198 --t1 278 --n 48 --out bo/_review/city.jpg
.venv/bin/python -m bo.render --still 44.45 --out bo/_review/x.jpg --scale 0.5
.venv/bin/python -m bo.render --out output/slice.mp4 --audio --t0 40 --t1 47 --lyrics placeholder
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v8-draft.mp4 --audio --lyrics placeholder
.venv/bin/python -m bo.check output/buchongfeng-mv-v8-draft.mp4
# the owner's render, with the real lyric lines:
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v8.mp4 --audio --lyrics reference/buchongfeng/buchongfeng.lrc
```

## Checks

The whole film as rendered on 2026-12-02 (`output/buchongfeng-mv-v8-draft.mp4`, placeholder lines):

| Check | Result |
| --- | --- |
| the finished file | 10,125 frames from 0, h264 1920x1080 30 fps, AAC 48 kHz, 470 MB; 252 s to render with 8 workers once the canvases are painted |
| sound against the recording | lag 0.00 ms at 20 s, 150 s and 300 s (correlation 0.998 to 0.999, level ratio 1.00) |
| `python -m bo.check` | 77 frame steps stand out, all of them meant: 32 cuts, 25 changes of pose on a beat, the rest inside a canvas or a state being laid in, the fireworks and the tunnel's lamps; none unexplained; no stretch of 2 s where nothing moves |
| every shot | read on contact sheets while it was built (one per stretch of the film, `bo/_review/s_*.jpg`) and on one sheet of 72 frames read back from the finished file |
| figures | every strip of drawings used was looked at drawing by drawing before use; moving figures looked at full size in the frame (the ridge run, the seat, the page turns, the bicycles, the run back, the walk away) |
| the code after formatting | nine frames drawn again and compared with the file: 1.4 to 2.3 levels apart, the encoder's own loss |
| lyric line | placeholder only: it sits in the lower bar, clear of the picture |

Nobody has watched the film at speed but the owner: the checks above stand in for that.

## Soft spots

- **Large figures do not move between their poses.** A running boy holds his stride for two
  seconds while the grass and the camera move; a new pose arrives in one frame on a beat. That is
  the manner chosen (a painting that changes), but it is the first thing to judge at speed.
- **Strips are drawn animation on twos to fours**: eight drawings a cycle. Smoother limbs need
  sixteen drawings a cycle, drawn as models; they are never interpolated.
- **Mirrored canvases**: the three places of the run back are each one study carried on by its
  own mirror image; the join is hidden by speed, not absent.
- **The far bus** is a few dabs, by design; near vehicles never move (a bus or train that arrives
  is laid in with the paint).
- **Studies with their own small faults** are painted as they are; only what has been seen and
  named is mended (`dabs.MEND`, the two mended motifs in `village.py` and `home.py`).
- The real lyric lines have not been seen in the picture by an agent; only their placeholder.
