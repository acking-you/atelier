# 《不重逢》 version 4: design

How the film is made. The story and its 48 shots are in [STORY_v4.md](STORY_v4.md); the kit is
described in [kit/README.md](kit/README.md) and the way a scene module is written in
[scenes/README.md](scenes/README.md).

## The look

The owner's model is Rubzem's *Getting There* (`reference/style-getting-there/`, a style reference
only: nothing of it is copied or composited): a warm storybook game seen from the side, small
round figures in big glowing places, five depths of parallax. Earlier attempts at this look in
`bc/` (a pencil kit, then a kit of gradient-filled shapes) were rejected by the owner on
2026-12-01 as ugly and are archived in `_attic/`; nothing of their pictures is used.

Version 4 gets the look by **painting every solid thing as a relief and lighting it**
(`bc/kit/relief.py`): a painter lays down a form's colours and, at the same time, its height
toward the viewer (a ball is a dome, a limb a tube, a wall a plate with a rounded edge, a leaf a
bump on a bump). From the heights the kit takes the surface's normal at every pixel and lights it
with the place's `Light`: a key light with a painted terminator, sky light from above and ground
light from below, occlusion in creases, the shadow one form throws on another, a rim of back
light, then a painter's smoothing (a Kuwahara filter) and, at the end of the frame, a grade, a
bloom at three sizes and a vignette. Because people, trees, houses, buses and furniture all go
through the same lighting, a frame of many small things reads as one place at one hour.

- Static things are sprites painted once per light and kept; a frame is mostly compositing
  (about 0.5 to 1.5 s at 1920x1080 on one core once its sprites exist).
- Figures are lit live every frame, with whatever they hold.
- A place changes light only across a dissolve (sprites are per light); a light that "arrives"
  (the sun at 127.52 and at 278.08) is a short dissolve between the same action in two lights.

## Motion

The owner's first complaints about version 2 were stiff figures, sliding feet and arms swinging
with the leg on their own side (顺拐). The rules, each with a check (`python -m bc.checks`):

| Rule | How (`bc/kit/gait.py`, `figure.py`) | Check |
| --- | --- | --- |
| Feet that stand do not move | The walk is built from where the feet stand: step k lands on its beat with the ankle where the pelvis will be in mid-stance; the point a foot stands on (its heel at the landing, its toe before it leaves) is fixed in the world, and the knee takes up the difference | the standing point moves under 1 px between frames of a stance |
| Arms against legs | Each arm's swing is driven by the opposite leg's place; an arm that carries something is posed and only the free one swings | the correlation of each arm with the opposite leg is near +1 |
| On the beat | A walk lands one step a beat (108 BPM), the hurried walk three steps to two beats, a run two a beat with a flight | heel strikes within a frame of the grid |
| The camera follows distance | A tracking camera follows the walker's travelled distance, never the bobbing pelvis | by eye on strips; `bc.pops` |
| Nothing snaps | Poses are blended over at least 8 frames; turns pass through the front or back view (the figure is modelled in the round); sitting and rising pass through a crouch; a still figure breathes | `bc.pops` over every part |
| Determinism | Every pose is a function of the recording's time | any slice renders the same in any order |

## Layout

```
bc/STORY_v4.md        the story, the storyboard, the words in the picture
bc/story.py           shot times, part spans, the title and the five lines of the theme
bc/kit/               the painting kit (README.md)
bc/scenes/            one module per part (README.md); _village.py, _school.py ... are their sets
bc/proofs/            pages that show the kit: look, kit, cast, walk, village
bc/frame.py           a frame of the film at a time; text.py, lyrics.py lay the words over it
bc/still.py           stills, sheets and strips; pops.py finds jumps; checks.py measures the walks
bc/render.py          the render: chunks in parallel, x264, the recording muxed untouched
bc/_attic/            versions 2 and 3 (they do not run in place)
```

## Checks

| What a viewer would notice | Check |
| --- | --- |
| feet sliding, 顺拐, steps off the music | `python -m bc.checks` |
| pops | `python -m bc.pops t0 t1` over each part; what it lists is looked at |
| text | no lyric text in code, data, docs or frames (agents render with `--lyrics placeholder`); the picture's own text is the title and the five lines in `bc/story.py` |
| sync and container | 10,125 frames from 0, 1920x1080, 30 fps, the recording muxed from audio time 0 (`bc.render` checks its own container) |
| the look | full-size stills of every shot read by eye; a contact sheet of the whole film |

## Render

```bash
.venv/bin/python -m bc.render --out output/buchongfeng-mv-v4.mp4 --audio                      # no lyric line
.venv/bin/python -m bc.render --out output/buchongfeng-mv-v4-lyrics.mp4 --audio --lyrics reference/buchongfeng/buchongfeng.lrc
.venv/bin/python -m bc.render --out output/bc-draft.mp4 --audio --draft --t0 0 --t1 78    # a draft with sound
```

The render with the real lyric line is run by the owner (agents never handle lyric text).
