# bo: 《不重逢》, version 9: one take along one road, painted live

A music film for one studio recording (华晨宇, album 《量变临界点》, 5:37.49, 108 BPM, 4/4, bar =
2.222 s), 1920x1080, 30 fps, 10,125 frames; video time 0 = audio time 0. Every frame is a pure
function of the recording's time. Beats, bars and line stamps come from `bc/data/timeline.json`.

**Toolchain:** Python (skia, numpy), run from the repository root as `python -m bo.…`. Nothing is
painted from a picture: every frame is laid mark by mark from the world's own numbers.

## Why this version

Version 8 (archived in `_attic/v8_tableaux`) painted each shot as an oil canvas from a key frame
and held it under a slow camera. The owner watched the whole film on 2026-12-02 and rejected it:
the scenes stand still, and what moves reads as a slide show; a page turned in the right place
is fine, a film made of turned pages is not. They named two directions and left the choice and
everything else to the maker's taste: each chapter seen whole and then a page turned, or **one
take with a walker who passes through it all, the surroundings changing round him at the right
moments, back to the present at the end, and then a slow look ahead; few details in the figures,
the changes of scene and the figures' motion as good as they can be**; Monet's manner either way.
This is the second.

## The idea

A life is one road, walked to the right, and the film is one take along it. A boy of eight sets
out from his house at dawn after a dragonfly. The camera travels with him for the whole film and
never cuts. He grows as he goes (each time he passes behind a great trunk at the roadside he
comes out older); the hour and the seasons turn over him; the land changes from paddies to a
county town, a river road, a railway, an avenue of ginkgos, a lake, a city of lit windows.
Whoever walks a stretch with him leaves at a fork: the yellow dog, his parents on a winter bus,
his grandmother at a station, a school friend, two roommates, a girl under one umbrella. That is
the owner's reading of the song: every stage has its sweet and its bitter, a life is one farewell
after another.

The song's 他 is the child he was, and its 我 the man. Once the walker has grown, the child of
eight stays eight, in his straw hat and in his own summer light, and is seen again at every
stage, a little further off: far back down a street at night, at the roadside as two bicycles
pass, running after the train that takes the walker away and losing it, a small light across a
lake, across a road in a gap of a crowd, alone on an emptied platform. On a footbridge in the
rain he waits, turns his head, gives the man his hat, steps back, and runs on. The man runs
after him, and the road they came by is painted in ahead of them, place by place, the light
running back through the day, until they are on the first road at sunrise and the man can run
no more. The child goes in along a bank between the paddies toward the sun, turns, waves with
his whole arm, and the light takes him. The man puts the hat on; the owner's line
长大是一件无人生还的事情 is written into the sky; and he walks on to the right, where the canvas
is not painted yet: the marks appear as he comes to them.

## Hard rules

1. **No lyric text anywhere**: lines are addressed by LRC index and time; the render reads the
   file. The only words in the picture are the title and artist (`reference/…/meta.json`) and the
   owner's own line (`bo/troupe.py`).
2. **One take.** There is no cut. A place changes by travel, or it is painted over from one side
   of the frame on a bar line (the four seasons under the great tree; the school giving way to the
   station as the birds go up; four places while he hardly moves between 180 and 210 s; the three
   places of the last run, painted in from ahead). Someone who belongs to the place painted out
   is painted out with it, mark by mark; nobody is ever in the frame twice.
3. **Everything is alive in every frame**: each mark is laid again from its own place in the
   world, so the camera's travel gives true parallax (the ground is a plane in perspective: rows
   of rice open and close like a fan), wind goes through grass, rice and leaves in waves, cloud
   shadows cross the land, water gives the sky back and glitters under the sun, the hour changes.
4. **Figures are few-stroke and on a rig**: a touch for the head, one or two for the body, thin
   ones for the limbs, no faces. They walk on version 5's rig and gait (`bc/ink/figure.py`,
   `bc/ink/gait.py`): feet stay where they stand, a step to the beat (a child three steps to two
   beats, a run two to a beat). A change of age or of mount happens behind a trunk at the
   roadside, never in sight.
5. **Gentle**: nobody is a villain; the footbridge has rails and both stay on its walkway; the
   end is warm and open.
6. **Determinism**: nothing is carried from frame to frame; every random number is a hash of
   fixed numbers.

## The look

Monet's manner, done with a brush made by code (`bo/brush.py`): four kinds of mark (a loaded
touch, a dry drag, a soft touch, a flat stroke) stamped by the tens of thousands a frame, each
with its place, direction, size and colour. Colour is broken (neighbouring marks lean warm and
cool, light and dark of what they stand for, with accents), nothing is black, the air takes the
distance, shadows are blue and violet. The light of the hour is a mood (`bo/light.py`: predawn,
sunrise, morning, noon, gold, sunset, dusk, night, grey, rain) that every colour passes through,
and moods are keyed in time so the whole canvas changes together. The cloth shows at the start
(the picture is laid in over the first eight seconds, the sky before the land) and at the end
(ahead of him it is bare).

## The film

| Time | Music | What |
| --- | --- | --- |
| 0 – 9.6 | intro | the bare cloth; the dawn sky and the paddies are laid in as the camera comes down; the title; a boy and his dog by the house |
| 9.6 – 18.5 | intro | he runs after a red dragonfly, leaps the ditch on 14.19, slows; it leaves him over the field |
| 18.5 – 36.2 | LRC 14–17 | he sets out along the road; the sun comes out; a kite goes up on its line; wide, open country; he stops: far off a bus is coming to the village |
| 36.2 – 46.4 | LRC 19–20 | he runs to the house where his parents wait; dusk, night, they walk together; New Year's fireworks over the paddies, mirrored in the water |
| 46.4 – 54.2 | LRC 21–22 | winter is painted over the night; the bus; they get in; he runs after it and stops; his grandmother comes for him; he sits down on the stone seat under the great tree |
| 54.2 – 63.1 | interlude | four seasons painted over each other on the bar lines while he waits on the seat: summer, the harvest, snow and a coach that does not stop, blossom; in spring he is twelve, gets up and goes |
| 63.1 – 77 | interlude, LRC 24 | behind the great trunk he turns thirteen; his grandmother and the dog see him to the bus; the camera goes with the bus into the county town |
| 77 – 89.7 | LRC 25–27 | he gets down among pupils going both ways; dusk and night; he stops and looks back: far down the street the child he was stands in his own light |
| 89.7 – 107.5 | LRC 29–32 | morning exercises: the whole school in rows, on the beat; a friend catches him up; behind a tree they are on bicycles; the river road at sunset, he stands on the pedals and passes; the child at the roadside turns his head after them |
| 107.5 – 127.5 | lift | the school on the last day; on the bar every window throws its papers, which turn into birds; the camera goes up with them, the station is painted over the school; his grandmother; the green train |
| 127.5 – 148.6 | chorus 1 | the train pulls out with him at a window; the child runs after it along a bank, loses his hat, loses the train; evening, outskirts, night |
| 148.6 – 173.4 | interlude, LRC 37–38 | he gets down; morning; autumn is painted in; the ginkgo avenue, two roommates, three bicycles in falling leaves; they ride on and he walks alone |
| 173.4 – 187 | LRC 39–42 | night by the lake, a girl walks with him; across the water a small warm light; rain is painted in; one umbrella; she stops, and goes back the way they came |
| 187 – 198.6 | LRC 43–45 | the city: a crowd going his way faster than he can; across the road the child stands and looks at him |
| 198.6 – 216.4 | lift | June on the lawn, caps in the air; his friends go off by taxi and on foot; sunset; the city's platform |
| 216.4 – 243.1 | chorus 2 | the metro comes in, the crowd gets on; on the emptied platform the child; the doors, his hand on the glass; the train runs out among towers of lit windows, someone at a desk in every one |
| 243.1 – 259 | bridge | he gets down among rows of people all in step; rain; on the footbridge the child waits under a lamp and turns his head |
| 259 – 278.1 | chorus 3 | they stand; he walks to him and goes down on one knee; the hat is held out and taken; two steps back; the wind rises |
| 278.1 – 296.4 | chorus 4 | the child runs on and the man after him; the avenue, the school, the first road are painted in from ahead; he can run no more |
| 296.4 – 314.3 | last line | the child goes in along the bank toward the sun, turns, waves, and the light takes him |
| 314.3 – 337.5 | outro | the hat; the owner's line; he walks on toward canvas that is not painted yet; the sky; the paint lets go of the cloth |

## How it is built

- `brush.py`: the marks and how arrays of them are laid in one call.
- `light.py`: the moods of the hour, the sky's colours, broken colour, light on local colour.
- `world.py`: the camera and its projection, the sky, clouds, far hills, the ground plane
  (paddies, grass, road, water), things stood on the land, lamps, fronts (`Env.side`), the frame.
- `things.py`: trees by kind and season, houses, haystacks, buildings, lamps, bus, train, taxi.
- `places.py`: for each kind of stretch of the road, its ground and what stands on it.
- `figure.py`: who people are, how one is painted on the rig, actors with a road to walk, the dog.
- `troupe.py`: the walker at every age, riders, what is carried, crowds, the title and caption.
- `air.py`: leaves, petals, snow, rain, the kite, the dragonfly, birds, fireworks, papers, car lights.
- `score.py`: the take against the clock: speeds, camera, hours, wind, seasons, places, fronts.
- `early.py`, `late.py`: who is on the road and what happens, by stretch.
- `film.py`, `render.py`, `sheet.py`, `check.py`: a frame; the film with the recording under it;
  contact sheets; sudden steps, repeated frames and dead stretches of a finished file.

```bash
.venv/bin/python -m bo.sheet --t0 0.6 --t1 127 --n 48 --out bo/_review/early.jpg
.venv/bin/python -m bo.render --still 14.45 --out bo/_review/x.jpg --scale 0.5
.venv/bin/python -m bo.render --out output/slice.mp4 --audio --t0 255 --t1 300 --lyrics placeholder
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v9-draft.mp4 --audio --lyrics placeholder
.venv/bin/python -m bo.check output/buchongfeng-mv-v9-draft.mp4
# the owner's render, with the real lyric lines:
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v9.mp4 --audio --lyrics reference/buchongfeng/buchongfeng.lrc
```

A frame takes about 0.4 s; the whole film about ten minutes with eight workers.

## Checks

The whole film as rendered on 2026-12-02 (`output/buchongfeng-mv-v9-draft.mp4`, placeholder lines):

| Check | Result |
| --- | --- |
| the finished file | 10,125 frames from 0, h264 1920x1080 30 fps, AAC 48 kHz, about 930 MB |
| sound against the recording | lag 0.00 ms at 20 s, 150 s and 300 s (correlation 0.998 to 0.999) |
| `python -m bo.check` | 4 sudden steps, all of them the fireworks; none unexplained; no frame repeated in moving picture; no stretch of 2 s where nothing moves. The first render had nine pops (things switched on or off by a time while in view); each was found by this check and removed |
| every stretch | read on contact sheets while it was built and on a sheet of 72 frames read back from the finished file; the opening, the seasons, the train, the meeting, the hat, the run, the farewell and the ending also at half size |
| lyric line | placeholder only: it sits in the lower bar, clear of the picture |

Nobody has watched the film at speed but the owner. The figures' gait is version 5's, which was
measured then (feet that stand do not slide); it has not been measured again here.

## Soft spots

- **Buildings and vehicles are plainer than the land**: a few flat strokes each. The bus, the
  trains and the towers read, but they are the least painterly things in the film.
- **The dog** is a handful of strokes and trots stiffly.
- **Acting at small size**: the hat changing hands (269 to 276 s) and the wave on the bank (306 to
  310 s) are figures of 50 to 170 px; they read in stills, and nobody has judged them at speed.
- **Getting on and off** a bus or a train is a walk across to its door and a fade at it.
- **Riders' and passengers' faces, hands on glass** and the like are marks, by design.
- The real lyric lines have not been seen in the picture by an agent; only their placeholder.
