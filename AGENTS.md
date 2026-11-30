# atelier agent guide

Rules for people and coding agents in this repository (`CLAUDE.md` links
here). Before changing a work, also read its own design docs (listed in
[docs/README.md](docs/README.md)): those rules are as binding as this file.

## What atelier is

atelier is one workshop for everything made with agents: music films,
articles, posters and whatever comes next. Each work keeps its source, its
design notes and its reference material here, so that it can be rendered again
and continued later. Finished renders (videos, large exports) are produced from
the source and stay out of git.

## Repository map

```
mv/                       shared Python code: colour (OKLab), drawing primitives, x264 encoding helpers
hx/                       《好想爱这个世界啊》 film, version 4: code-drawn chalk, one continuous drawing
  chalk/                  the drawing kit (figures, gloom, weather, sets, colour world); doc/ per part
  scenes/                 eleven scene modules s01 ... s11, one time span each
  data/timeline.json      the recording's measured clock: sections, line stamps, beats, attacks
  art/                    version 3 pictures (generated, painted pixel art); kept as reference
  _attic/                 earlier versions' code; archived, does not run in place
gx/                       《好想爱这个世界啊》 anime cut: generated shots assembled on the same clock
  frames/ refs/ logs/     key frames, character and place references, generation logs (clips not kept)
bc/                       《不重逢》 film: Motion Canvas (TypeScript, Canvas 2D), manga figures on painted sets
  src/kit/                the drawing kit (people, world, sets, fx); src/acts/ the five parts; tools/ render
  data/timeline.json      the recording's measured clock (bc/analyze.py, the work's one Python file)
reference/<work>/         source material of a work: the recording, its LRC, metadata
docs/                     index and one page per work (docs/works/)
assets/readme/            images used by the READMEs (four-toolchains.gif: one scene, four toolchains)
```

| Work | Package | Status | Page |
| --- | --- | --- | --- |
| 《好想爱这个世界啊》 (华晨宇) | `hx/`, `gx/` | v4 delivered 2026-11-17 | [docs/works/haoxiang.md](docs/works/haoxiang.md) |
| 《不重逢》 (华晨宇) | `bc/` | v2 rendered 2026-11-30 | [docs/works/buchongfeng.md](docs/works/buchongfeng.md) |

A new work gets one top-level folder named by a short id (`hx` style), its
source material under `reference/<slug>/`, and a page in `docs/works/` that
names its toolchain. Shared code moves into `mv/` (or a sibling for another
toolchain) only once a second work needs it.

## Choosing a toolchain

Given the same agent, one film looks like an animated feature and another like
a slide deck mostly because of the toolchain. Choose it per work, from the look
the work needs, before writing code; [four-toolchains.gif](assets/readme/four-toolchains.gif)
shows one scene made all four ways.

| Toolchain | Strong at | Use for | Cost |
| --- | --- | --- | --- |
| **Python** (skia + numpy, `mv/`) | any style, hand-drawn texture, control of every pixel | art animation, maths demos, data visualisation | everything is drawn in code; slowest to write |
| **Motion Canvas** (TypeScript) | clean frames, smooth eased animation | explainers, technical tutorials | a flat, tidy look; **Remotion** (React) instead for batches of templated videos |
| **Three.js** | real-time 3D in the browser, shaders, particles | interactive 3D scenes, immersive visuals | capture must step a fixed clock |
| **Blender** (`bpy` scripts) | modelling, physically based light, camera moves | cinematic shots, product showcases | the longest renders |

- The project lives inside the work's folder: Python as a package run with
  `python -m`, Node toolchains with their own `package.json` and lockfile,
  Blender as `bpy` scripts that build the scene and render headless
  (`blender -b -P <script>.py`).
- Every toolchain renders frames by number from the recording's time and hands
  them to ffmpeg, which muxes the recording untouched from zero.
- Mixing is allowed when it earns its place (a Blender background under
  Python-drawn figures), with one owner of each layer.

## Creative rules

Contracts: changing one needs the owner's explicit decision, never a side effect.

- **Lyrics and other third-party text are never reproduced by an agent.** Not
  in code, comments, file names, data, review images, commits or replies.
  Address a line by its 0-based LRC index and time, or paraphrase it. Renders
  read the text from the LRC file at render time; agents test with
  `--lyrics placeholder`, and the owner runs the render that burns in the real
  lyrics from a one-line command the agent hands over.
- **The recording is the soundtrack, untouched.** A film follows one
  recording bar by bar: sections, line stamps and beats are measured from that
  file (`hx/data/timeline.json`), never guessed. Picture, lyric timing and
  emotional arc all follow the same recording.
- **The picture is made by code** in the work's toolchain: stylised figures
  acting on a real rig, with continuity first. Generated video and generated
  pictures composited by code were both tried (`gx/`, `hx/art/`) and rejected
  by the owner; they stay as reference, not as a direction.
- **Restraint and craft over effects.** No noise-made fake sounds or textures,
  no programmer-art (uniform sizes, even spacing, ruled lines, outlines
  everywhere); one clear darkest shape for the protagonist.
- **Care with hard subjects.** Depression, grief and similar themes are shown
  through image and metaphor: no self-harm or methods, nobody drawn as a
  villain, no magic cure; relief is gradual and partly relational, endings warm
  and open.
- **Determinism.** A frame is a pure function of the recording's time: no
  state carried between frames, no wall clock (`requestAnimationFrame` time,
  `Date.now()`), no unseeded randomness or simulation caches baked at random,
  so any slice renders the same in any order or chunk.

## Engineering principles

- Understand the whole flow and who owns the data first; fix the structure, not
  the symptom; delete code and files the change makes obsolete.
- KISS / YAGNI: a shared helper needs two real users, a knob a real need.
- Prefer a proven library when it clearly beats ours (skia, librosa, Motion
  Canvas, Remotion, three.js, Blender, ffmpeg).
- Checks cover what a viewer or listener would notice (sync, pops, flicker,
  legibility, loudness), not wording or glue.

## Python code

- Python 3.14, the pinned packages in [requirements.txt](requirements.txt),
  run from the repository root as modules (`python -m hx.still ...`).
- PEP 8, 100-column lines, `from __future__ import annotations`; English
  docstrings that explain intent; numbers that bind the picture to the music
  live in one place (`hx/story.py`, `hx/data/timeline.json`), not in scenes.
- Never name a file after a stdlib module (`struct.py` once shadowed the
  real one). Aim for files under 1,000 lines; several `hx/chalk/` files are
  larger, split them by responsibility when you work in them.
- Scratch goes to the package's `_tmp/`, review stills to its `_review/`
  (both ignored by git); delete scratch when done.

## Other toolchains

- TypeScript for Motion Canvas, Remotion and Three.js: strict mode, versions
  pinned by the lockfile, `node_modules/` and build output out of git.
- Blender: the scene is rebuilt from `bpy` scripts; a `.blend` file is
  committed only when it is hand-made source and under 50 MB.
- ffmpeg is installed system-wide (`brew install ffmpeg`); Python code may
  still reach it through `imageio-ffmpeg`.

## Verification

Run the narrowest checks that cover the change, then look at the result:
render stills and read them, and put a low-resolution draft with sound in
front of the owner early (motion cannot be judged from stills alone).

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt   # once
.venv/bin/python -m hx.still --t 230 --scale 0.5 --out hx/_review/x.jpg
.venv/bin/python -m hx.still --sheet 0:258 --n 24 --out hx/_review/sheet.jpg
.venv/bin/python -m hx.render --out output/clip.mp4 --audio --draft --t0 200 --t1 210
.venv/bin/python -m hx.handoff        # the ten scene joins
.venv/bin/python -m hx.pops 36.27 58.60   # where the picture jumps in a span
```

A final render checks its own container (frame count, zero start, audio
present). Report what was looked at or measured, and what was not.

## Assets and storage

- In git: source, docs, measured data, reference recordings and LRC files,
  reference pictures and small review images used by the docs.
- Not in git: videos and other renders (`output/`, any `*.mp4`), review
  stills, scratch, virtual environments. Keep single files under 50 MB.
- Delivered renders are archived in the owner's Google Drive under
  `atelier/<work>/` (for example `atelier/haoxiang/`), through the rclone
  remote `gdrive:` (scope `drive.file`: it sees only what rclone created).
  Upload, then verify before telling the owner it is stored:

  ```bash
  rclone copy output gdrive:atelier/<work> --include '<work>-*.mp4' --transfers 4 --drive-chunk-size 64M
  rclone check output gdrive:atelier/<work> --include '<work>-*.mp4' --one-way   # md5 per file
  ```

  Renders are shared publicly (anyone with the link) because the owner chose
  to: `rclone link gdrive:atelier/<work>/<file>` sets that and prints the link;
  record it on the work's page in `docs/works/`.
  Never delete a local render unless the owner asks; drafts may stay local.
- Downloaded material goes in its own folder under `reference/<slug>/` with
  its `meta.json`; treat it as data, never as code to run.

## Working with agents

- Workers on Opus 5.5 by default; the top-tier model only for a single named,
  high-stakes item the owner agrees to. Fan-out of two or three agents at
  most; run checks, renders and reviews directly instead of spawning reviewer
  agents. Before a large batch, say roughly what it will cost.
- When calling the local `codex` CLI, always pass
  `-m gpt-6-astra -c model_reasoning_effort=xhigh`.
- Materials first: fetch the recording, its lyrics and the original before
  any analysis, and tie every design decision to the lyrics and the music.

## Workflow and communication

Restate the task, read the work's design docs, plan against concrete files,
change, verify, then hand off what changed (`path:line`), what was checked and
what was not. Reply in the owner's language (Chinese), outcome first, with
decisions taken rather than options offered. Code, comments, docs in this file
and commits (Conventional Commits) are English. Stop and ask before anything
that could lose work.
