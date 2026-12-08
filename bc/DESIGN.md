# 《不重逢》 version 5: design

An ink-wash handscroll (水墨长卷) painted by code, in one take. The story is in
[STORY.md](STORY.md); this page is how the picture is made and what it must not become.

## Why this look

Versions 3 and 4 tried to imitate a hand-painted storybook game and were rejected by the owner:
the first as ugly, the second (a lit relief, "clay" figures) for its texture and taste, with the
modelled figures as the weakest part. The owner then asked for a free film in the maker's own
manner, 写意 rather than exact, and named what the maker is good at (scenes, story, continuity)
and bad at (precise figures). An ink scroll is built from exactly that: most of the frame is bare
paper, a place is a few washes and strokes, and people are 点景人物, a few strokes each, read by
posture. One continuous scroll also makes continuity the form itself: nothing ever cuts.

## Rules of the picture

1. **Paper first.** Most of every frame is bare paper; mist is paper; the scroll's left and right
   ends fade into the sheet (`paper.veil`).
2. **Few values of ink, thin colour.** Colour only where a season needs it (blossom pink, stone
   green, autumn ochre). Vermilion belongs to the kite, the sun and the seals, and to nothing else.
3. **Texture is made of strokes**: dry-brush streaks inside a stroke, hemp-fibre strokes on
   mountains, dabs for foliage, a wet edge on a wash. No noise images.
4. **No outlines round shapes, no ruled lines, no even spacing.** Sizes and gaps come from hashed
   world grids; long lines are broken and uneven.
5. **Figures are small and plain**: a dark tunic with a waist and a hem, sleeves that open at the
   cuff, a hand as one pale touch, a pale face with a cap of hair, the nose a bump and the eye one
   stroke (rounder on a child). No mouths, no expressions: posture carries the feeling. The one
   in the boat is the darkest shape of the frame.
6. **One take.** Places change by scrolling, hours and weather by grading through. The one
   dissolve (the city into mist, 259.2 to 262.4) is mist.
7. **Light comes after the hour.** The hour is a multiply gradient over the whole painting; what
   gives light or keeps its own colour (sun, moon, lanterns, windows, the kite, the figure in
   white) is drawn after it.
8. **Care.** Partings are shown by distance and by a hand that goes up; nobody is at fault and
   nothing is cured ([AGENTS.md](../AGENTS.md) › Creative rules).

## How a frame is made

`bc.frame.Renderer.render(t)` calls `bc.film.draw(F)`, a pure function of the recording's time:

1. the sheet (`ink/paper.py`, drawn once per output size);
2. the far layers (`FAR`, `MID`, `HILL`; at night `SKYLINE` and `CITY`) with mist between them;
3. the far shore (`BANK`) with the people who stand on it, and its image in the water
   (`ink/water.py`: upside down, squashed, cut into thin bands that slide sideways; nearly a
   mirror on slow water, broken where the river runs or it rains);
4. the water (`WATER`), then in screen space the sea line, ripples, the other boats, the boat
   with its passenger, each with its own image in the water, birds, rain rings;
5. the nearest reeds (`NEAR`), then rain;
6. the soft margins and the colour of the hour (`paper.veil`, `paper.grade`);
7. the light pass (a light on a far layer is cut out by the layers standing in front of it), the
   inscriptions (`film/words.py`), the last fade to the sheet;
8. the lyric line (`bc/lyrics.py`), only when asked for.

### The scroll

`film/journey.py` owns the clock. `SPEED` gives the river's speed at times of the recording
(slow in the verses, fastest through the gorge of the first lift, almost still in the silence of
the third chorus); `X(t)` is its integral. A layer of parallax `p` has slid `p * X(t)`, so
`abeam(layer, t, sx)` is the layer's x that will be at screen x `sx` at time `t`: everything
in `film/scenery.py` is placed by the moment the boat passes it, never by a guessed distance.
`ZOOM`, `TILT` and `HOURS_T` are keyed the same way.

A layer (`ink/scroll.py`) is a list of features `(x0, x1, painter)`, painted on demand into
tiles 768 world px wide and kept in a small cache, so a frame costs a few image draws.
Continuous stretches are added through `scenery.strip`, which clips each chunk so chunks join
without seams; scattered things take their places from hashed world-grid cells.

### The kit (`bc/ink/`)

| Module | What it holds |
| --- | --- |
| `core.py` | frame size and rate, hashing (`rnd`), easing, colour helpers |
| `brush.py` | the palette; `stroke` (width profile, pooled ink, dry streaks), `hair`, `wash` (graded, granulated, wet-edged), `dab` |
| `paper.py` | the sheet; the hours as gradients (`Hour`, `HOURS`, `grade`); the margins (`veil`) |
| `land.py` | ranges and mountains, shore, trees, reeds, bamboo, houses, pier, terraces, haystacks |
| `town.py` | cliffs and waterfall, landing, city wall and gate tower, town houses, quays, arched bridges, the city's blocks (slab, stepped, crowned; three kinds of window), pagoda |
| `figure.py` | the rig (`Pose`, `solve`, `figure`), the looks, sitting, crouching, waving, breathing |
| `gait.py` | walking and running along a distance curve |
| `things.py` | boat, kite and string, sun, moon, lantern, seal, bird |
| `air.py` | mist, petals, rain and rings, smoke, geese, swallows, wake, stars, ripples |
| `water.py` | the image of things in the water (`reflect`) |
| `stage.py`, `scroll.py` | one frame's camera and spaces; a layer and its tiles |

`bc/film/` is the film itself: `journey.py` (clock, camera, hours, layers), `scenery.py` (what
stands along the scroll), `acts.py` (the people, the boat, the kites), `words.py` (title and
inscriptions), `__init__.py` (the order of painting).

## Motion rules

- **A frame is a function of time.** No state between frames; every random value is a hash of
  an index; particles are closed-form (a start, a drift, a life).
- **Feet are planted.** `gait` walks a figure along a distance curve with each stance foot fixed
  to the ground, arms swinging against the legs, and heel strikes on the beat grid
  (`BEAT0` 0.305 s, 108 BPM): cadence 1 for a walk, 1.5 hurried, 2 for a run.
- **Profile only.** A figure faces left or right; a turn passes through the narrow view
  (`face` from +1 to -1 over about a second).
- **Poses blend, eased** (`mixp`), and a still figure breathes (`alive`).
- **A keyed move never stops on the way.** `journey.keys` and `journey.track` run one monotone
  cubic through all their keys: at rest at a hold, at a turn and at both ends, and nowhere else.
  (Easing each pair of keys separately made the free kite, the camera and the other boats stop at
  every key; stills and the pop scan cannot show that, `bc.checks --tracks` does.)
- **Work is on the bar.** He poles one stroke to a bar (`acts.poling`): the pole's foot stays
  where it was set in the riverbed while the boat goes by it, at the river's own speed.
- **Two who look at each other turn with each other.** At the landing each faces where the other
  is and reaches along that line (`acts._meet`).
- **The boat stays, the world moves.** The boat is drawn in screen units; speed changes are eased
  keys, so the scroll never jerks.

## Text

- The title and the artist's name are read from `reference/buchongfeng/meta.json` at render time.
- The three inscriptions are the owner's own sentences (`film/words.py`).
- Lyric lines are never stored: `bc/lyrics.py` reads the LRC at render time, and only when
  `--lyrics` names it. The line is set low over the water, ink by day and pale at night, and the
  nearest reeds make room for it. Agents test with `--lyrics placeholder` (counting numerals).

## Checks

```bash
.venv/bin/python -m bc.still --t 113.5 --scale 0.5 --out bc/_review/x.jpg
.venv/bin/python -m bc.still --sheet 0:337.4 --n 60 --cols 10 --tile 384 --out bc/_review/sheet.jpg
.venv/bin/python -m bc.still --strip 18.6 --n 12 --step 3 --out bc/_review/strip.jpg
.venv/bin/python -m bc.pops 0 337.4 --workers 10        # frame steps that stand out
.venv/bin/python -m bc.checks                           # the walks: slide, arms, beat
.venv/bin/python -m bc.checks --fine 0 337.4            # small jumps, and hitches (the picture all but stops)
.venv/bin/python -m bc.checks --tracks                  # keyed moves that stop and go on
```

Motion cannot be watched by its maker, so it is measured three ways: jumps (a frame step that
stands out), hitches (a step under a third of the motion round it) and stop-and-go (a keyed move
whose speed falls under 30 percent between two stretches going the same way). A time slice (one
row of the picture through 20 s, time downward) shows the rest: smooth motion draws smooth curves.

Version 5.1 as rendered on 2026-12-01:

| Check | Result |
| --- | --- |
| `bc.pops`, whole film (10,122 frames) | 0 steps stand out |
| `bc.checks --fine`, whole film | 0 jumps, 0 hitches |
| `bc.checks --tracks`, 15 keyed moves | all pass. Before the fix: the free kite stopped at 5 keys (243 px/s down to 13), the zoom at 128.5 and 156.0, six of the other boats once each |
| `bc.checks`, six walks and runs | foot slide 0.000 px, arms against legs +0.92 to +0.97, heel strikes 0.48 frame from the beat |
| time slices | the shore through the push-in (70 to 90), the kite's flight (279 to 299), the poling (150 to 170): smooth curves, an even stroke |
| stills, strips and a 60-tile sheet | read at full size for every section and every change; 18 frames taken back out of the finished file |
| the finished file | 10,125 frames from 0, h264 1920x1080 30 fps, AAC 48 kHz; no scene change above 0.06 (ffmpeg `scene`); 8 frames against the code: 41 to 48 dB |
| sound against the recording | correlation 1.000 at 0.00 ms lag at 20 s, 150 s and 300 s; level ratio 0.999 |
| lyric line | placeholder only: legible by day, at dusk and at night; clear of the reeds |
| code | no line over 100 columns in `bc/`; wrapping it left 22 test frames identical to the bit |

## Render

```bash
.venv/bin/python -m bc.render --out output/buchongfeng-mv-v5.1-draft.mp4 --audio --draft   # 960x540, 15 fps, half a minute
.venv/bin/python -m bc.render --out output/buchongfeng-mv-v5.1.mp4 --audio                 # final, about four minutes
.venv/bin/python -m bc.render --out output/buchongfeng-mv-v5.1-lyrics.mp4 --audio --lyrics reference/buchongfeng/buchongfeng.lrc
```

The last command burns in the real lyric lines and is run by the owner
([AGENTS.md](../AGENTS.md) › Creative rules). The render ends with its own container check.

## Soft spots

What version 5 listed, and what version 5.1 did about it:

| Version 5 | Version 5.1 |
| --- | --- |
| Figures had no faces; close acting was out of reach | A nose, an eye, hands, a garment with a waist and sleeves; the camera goes to 1.3 at the landing, where the two track and reach for each other. Still no mouths or expressions, and nothing closer than that |
| Growing up was one smooth change of proportions | He stands, takes the pole and poles the boat, a stroke to a bar, and grows as he works |
| The night city's blocks were flat shapes and window grids | Three kinds of block and of window, a skyline behind, warm and cold lights that go out and come on, light on the water, lights hidden by what stands in front |
| Reflections were flipped copies that did not move | They waver and break with the water (`ink/water.py`) |
| Motion was judged from strips and the jump scan only | Three more measures (hitches, stop-and-go, time slices); stop-and-go found and fixed in the kite, the camera and six boats |
| About 9 percent of the code's lines were over 100 columns | None |

Still soft:

- Nobody has watched it at speed but the owner; the measures above stand in for the maker's eye.
- The figures are still a few strokes: feeling is in posture, distance and the kite.
- When two figures turn at the same moment (the landing, about 79.8) both are narrow for a
  fraction of a second; the turns are set 0.4 s apart to soften it.
- The real lyric lines have not been seen in the picture by an agent; only their placeholder.
