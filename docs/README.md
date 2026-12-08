# atelier docs

One page per work in `works/`; each work's design docs live beside its code.
Rules for people and agents, including how to choose a toolchain (Python,
Motion Canvas or Remotion, Three.js, Blender), are in [AGENTS.md](../AGENTS.md).

## Works

| Page | Covers |
| --- | --- |
| [《好想爱这个世界啊》](works/haoxiang.md) | material, versions tried, render commands, public video links |
| [《我离孤单几公里》](works/woligudan.md) | the first films (source outside this repository), public video links |
| [《不重逢》](works/buchongfeng.md) | material, the owner's brief, versions tried, render commands |

## 《好想爱这个世界啊》 film (`hx/`)

| Page | Covers |
| --- | --- |
| [Design](../hx/DESIGN.md) | story, look, hard rules, how it is built, known soft spots |
| [Storyboard](../hx/STORYBOARD.md) | the film beat by beat with times, the rules of the drawing |
| [Chalk kit](../hx/chalk/README.md) | the drawing kit: frame, camera, strokes, sets, the colour ring |
| [Kit parts](../hx/chalk/doc/) | figure, acting (child, pair), people, gloom, weather, sets, things, land, day |
| [Scene guide](../hx/scenes/README.md) | scene modules, the joining rule, checks |
| [Version 3 notes](../hx/_attic/v3_pictures/README.md) · [Version 1-2 kit](../hx/_attic/kit_procedural/README.md) | archived earlier versions |

## 《不重逢》 film (`bo/`; earlier `bx/` and `bc/`)

| Page | Covers |
| --- | --- |
| [bo: design](../bo/DESIGN.md) | version 12, the current film: an album a person opens, made segment by segment; the rules the reviews set, the segments and their clips, the university's shots and its six reviews, how it is built, commands, checks, soft spots |
| [bo: version 9](../bo/_attic/v9_one_take/README.md) | archived: one take along one road in a world drawn wholly by program; not chosen |
| [bo: version 8](../bo/_attic/v8_tableaux/README.md) | archived: oil canvases painted from key frames and held still; why it read as a slide show |
| [bx: storyboard](../bx/STORYBOARD.md) | version 2's story beat by beat, as told by versions 6 to 8 |
| [bx: design](../bx/DESIGN.md) · [how a shot was made](../bx/PRODUCTION.md) · [run](../bx/README.md) | versions 6 and 7 (rejected): codex pictures pasted by code, then key frames with Google Flow's video model between them; their studies and strips are the motifs of versions 8 and 10 |
| [Story](../bc/STORY.md) | version 5 by time: who is who, what it says, the journey section by section |
| [Design](../bc/DESIGN.md) | the ink handscroll: rules of the picture, how a frame is made, the kit, motion rules, checks, render commands, soft spots |
| [Versions 1 and 2](../bc/_attic/v2_motion_canvas/) · [version 3](../bc/_attic/v3_storybook/README.md) · [version 4](../bc/_attic/v4_relief/README.md) | archived: Motion Canvas, the storybook kit, the relief kit, and why each was left |

## Shared code (`mv/`)

| Module | Covers |
| --- | --- |
| `mv/engine/palette.py` | sRGB colours, OKLab mixes, `sk()` for skia |
| `mv/engine/prims.py` | hashing, noise, paints, cached sprites, text with asserted glyph coverage |
| `mv/encode.py` | x264 settings, GOP-aligned chunk planning, container checks (system ffmpeg first) |
