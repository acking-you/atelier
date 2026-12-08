# Scenes of 《不重逢》 version 4

The film shot by shot is [../STORY_v4.md](../STORY_v4.md) (48 shots, P01 to P48); the numbers are
in `bc/story.py`; the kit is [../kit/README.md](../kit/README.md). This page is how a scene module
is written.

## Modules

| Module | Span (s) | Shots |
| --- | --- | --- |
| `p1_village.py` | 0 to 77.77 | P01 to P13 |
| `p2_school.py` | 77.77 to 127.53 | P14 to P21 |
| `p3_station.py` | 127.53 to 147.53 | P22, P23 |
| `p3_train.py` | 147.53 to 160.86 | P24 |
| `p4_campus.py` | 160.86 to 180.86 and 203.08 to 236.42 | P25 to P28, P32 to P35 |
| `p5_jobs.py` | 180.86 to 203.08 | P29 to P31 |
| `p6_city.py` | 236.42 to 259.05 | P36 to P39 |
| `p7_roadend.py` | 259.05 to 337.5 | P40 to P48 |

A module defines `SPAN = (t0, t1)` (or `SPANS = [(t0, t1), ...]`), `XF` (seconds of dissolve from
the module before, centred on its start; every module here uses 1.5 or 2.0), and `draw(F)`. Because
of the dissolves **a module must draw correctly from 1 s before its span to 1 s after it.** Inside
a module, shots are functions `shot(F)` joined with `shots(F, ((t0, fn, xf), ...))` from `_util.py`
(xf 0 means the camera and action carry over: the two functions must then agree at t0). Sets and
helpers of a part live in its own `_<part>.py`.

## Rules

- **The story page is the contract**: times, who is in the shot, what they do, the camera, the
  light. Shot boundaries are bar lines or line stamps; take them from `bc.story.SHOT`.
- **Look**: the reference frames (`reference/style-getting-there/frames/`) and the proofs in
  `bc/_review/v4_look_*.jpg`, `v4_kit*.jpg`. Five depths where the place allows: sky, far, middle,
  the ground people stand on, a dark fringe or object in front of the lens. Warm light, glow,
  small life (motes, leaves, birds, steam). Rich but calm: nothing flashes, the camera never
  shakes or snaps, and a hit in the music is met by light, wind or leaves, never by a cut.
- **Sizes**: people are small in big places. Heights are `bc.kit.cast.HEIGHT` (the Boy 172, adults
  about 240 world units); nearer shots at most twice that. Outdoors feet stand at y = 884
  (`_common.FEET_Y`); keep everything that must be read above y = 930 (the lyric line is laid
  over the bottom of the picture).
- **Motion** (the owner's first complaint was stiff, sliding, same-side walks):
  walks come from `gait()` only; the camera follows the DISTANCE (`g.d`), never the bobbing
  pelvis; steps land on beats (cadence 1), the hurried walk is cadence 1.5, a run cadence 2 with
  run=1; a figure carrying something passes `hold="r"` and poses that arm in `base`; nobody
  snaps: blend poses with `mixp` over at least 8 frames (0.27 s), turn with the head first, sit
  and rise through a crouch; a still figure breathes (`alive()`). Run `python -m bc.checks`.
- **Left selves** (P13, P23, P35 and the end): paint them with `_common.left_self(...)`, in their
  own light with a soft glow.
- **No text**: boards, papers, screens, signs, calendars carry abstract marks. The title and the
  five lines of the theme are drawn by `bc/text.py`, never by a scene. **No lyric text anywhere**
  (code, comments, names): a line is its 0-based LRC index.
- **Determinism**: a frame is a function of `F.t` alone.
- **Care**: nobody is drawn as a villain or as a joke; no distress played for effect.

## Checking a shot

```bash
.venv/bin/python -m bc.still --t 101.5 --scale 1 --out bc/_review/p2_101.jpg            # one frame, full size
.venv/bin/python -m bc.still --sheet 77.77:127.53 --n 16 --out bc/_review/p2_sheet.jpg   # a contact sheet
.venv/bin/python -m bc.still --strip 84.0 --n 8 --step 3 --out bc/_review/p2_strip.jpg   # consecutive frames
.venv/bin/python -m bc.still --t 101.5 --lyrics placeholder --out bc/_review/x.jpg       # with the lyric line's place
.venv/bin/python -m bc.render --out output/p2-draft.mp4 --audio --draft --t0 77 --t1 128 # a draft with sound
.venv/bin/python -m bc.pops 77.77 127.53                                                 # where the picture jumps
```

Look at every still you render (read the image), fix what is wrong, and render again: a shot is
done when its sheet reads as the story page says, nothing pops, and the walks pass the checks.
