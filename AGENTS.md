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
  art/                    version 3's generation logs; its pictures (generated, painted pixel art) are
                          on the maker's disk only (ignored)
  _attic/                 earlier versions' code; archived, does not run in place
gx/                       《好想爱这个世界啊》 anime cut: generated shots assembled on the same clock
  frames/ refs/ logs/     generation logs; the key frames and the character and place references are on
                          the maker's disk only (ignored), the clips were never kept
bc/                       《不重逢》 film, version 5: an ink handscroll in one take, drawn in Python
  ink/                    the brush kit (strokes and washes, paper and hours, land, town, water, figures, gait, scroll)
  film/                   the journey's clock, the scenery along the scroll, the people, the inscriptions
  data/timeline.json      the recording's measured clock (bc/analyze.py)
  _attic/                 versions 1 to 4 (Motion Canvas, storybook kit, relief kit); archived, do not run in place
bo/                       《不重逢》 film, version 12: an album a person opens, made segment by segment
  opening.py village.py seasons.py school.py senior.py exam.py leaving.py   approved: 0 to 147.53 s
  campus.py nights.py lastyear.py farewell.py   approved: the university, 147.53 to 216.42 s
  commute.py city.py meeting.py   segment 5, the city, 216.42 to 278.08 s (approved): takes played
                          by drawings, the people cut by their mattes (bx/matte.py) and painted
                          apart from the places; acting.py lays them where they were painted
  home.py memory.py       segment 6, 278.08 to the end (approved): the run back past what he
  runners.py field.py     remembers (memory.py: each lost as the man reaches it; runners.py: the two
  ending.py               running, our arms on codex's bodies); field.py: the painted field, the
                          man looking after the boy and reaching, and after the birds his late
                          wave, the hat, his turn and his walk under the owner's sentence;
                          ending.py: the boy close turning, waving, bursting into birds; the
                          man's face as they go over him; then the album: the man walks out of
                          the picture onto its next page, the city, and a hand shuts the album
  gait.py walker.py       the end's walk: footfalls on the beat, hips, knees and ankles from them
  birds.py lettering.py   (gait.py); codex's body on our legs and arms (walker.py); the painted
                          birds; the sentence written into the picture with a brush
  paint.py dabs.py tableau.py scene.py   the brush; painted drawings, Swing, Rig and Bend; shots from studies
  film.py check.py        the cut and its joins (pages, the same place, on the beat); steps, sync, same frames,
                          the whole beside the approved clips
  road.py kit.py journey.py rides.py homeward.py   version 11's takes and puppets, no longer in the cut
  _attic/                 version 8 (still canvases: a slide show) and version 9 (one take, not chosen)
bx/                       《不重逢》 versions 6 and 7 (rejected): Motion Canvas over codex pictures, then a video model
  art.py, art/            the studies, key frames and strips of drawings the codex CLI paints for bo/ (spec in
                          art/spec/*.json; strips.py, tiles.py, pose.py: joins, cut-outs, changed copies of a
                          cut-out, our pose guides);
                          art/depth and art/kinds: a depth map and a map of what is where, per study;
                          in git: only the pictures version 12 reads when it renders and the cast's
                          sheets (art/ref); every other one is on the maker's disk in art/_spare/ (ignored);
                          matte.py, who.py: the people of a picture (ISNet), and who is who (SAM 2.1),
                          each run in an environment of its own; who.py --holes checks cutouts
  flow.py                 takes from Google Flow's video model (version 7; retired with it)
  src/ tools/             the Motion Canvas film of versions 6 and 7 and its tools
reference/<work>/         source material of a work: the recording, its LRC, metadata
docs/                     index and one page per work (docs/works/)
assets/readme/            images used by the READMEs (four-toolchains.gif: one scene, four toolchains)
```

| Work | Package | Status | Page |
| --- | --- | --- | --- |
| 《好想爱这个世界啊》 (华晨宇) | `hx/`, `gx/` | v4 delivered 2026-11-17 | [docs/works/haoxiang.md](docs/works/haoxiang.md) |
| 《不重逢》 (华晨宇) | `bo/`, `bx/`, `bc/` | v12 (`bo/`, the album opened by a person) every segment approved (the last on 2026-12-08), rendered whole and checked; a pass of 2026-12-09 (the cover a book again, the buses' tyres, the two looks up, the station), reviewed by the owner twice and mended (2026-12-09: the station bus's tyres, his hair in the library, his manner in the looks up; 2026-12-10: his colours held from drawing to drawing, the two looks up two acts that such a boy would do, the grandmother's legs at the gate, the heads in the canteen, the boy's hat below the office) and approved whole by the owner on 2026-12-10; the owner's render with the real lyrics is next; v11, v10, v9, v8, v7, v6 rejected or not chosen, v5.1 (`bc/`) not chosen | [docs/works/buchongfeng.md](docs/works/buchongfeng.md) |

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
  acting on a real rig, with continuity first. For 《好想爱这个世界啊》, generated
  video and generated pictures composited by code were both tried (`gx/`,
  `hx/art/`) and rejected by the owner; their pictures stay on the maker's
  disk as reference, out of git. For 《不重逢》
  both were tried again on 2026-12-02 (`bx/`: codex drawings pasted on plates read as a slide
  show; a video model between key frames gave crude picture and motion) and the owner settled it:
  **the final picture is drawn by our own program** (`bo/`), in an impressionist manner, and a
  video-generation model is not proposed again. A film made of still pictures with moves over
  them was rejected too (version 8, "a slide show"): the scene itself must be alive in every
  frame, and a page is turned only where it belongs. Version 9's world drawn wholly by our own
  program was not chosen either: on 2026-12-03 the owner went back to version 8's canvases
  (painted from the studies) and asked that they move. A first draft that floated every camera, bent canvases with wind and
  cut to a nearer view at every change of pose was found dizzying (2026-12-03): **motion has a
  cause and is calm**, a camera moves only where its shot says so, a near view is rare, and a
  figure that moves is a rig at every frame. Version 11 (`bo/`) is long takes with puppets on a
  road, and between them an album of the canvases, pages turned where place or time changes.
  A new method is proved on a short stretch before the whole film is made with it. Figures have few details and move well:
  on a rig, feet planted, never two poses at once.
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

- In git: source, docs, measured data, reference recordings and LRC files, the
  pictures a work's current cut reads when it renders, the few design references
  a later version would start from (a cast's sheets), and small review images
  used by the docs.
- Not in git: videos and other renders (`output/`, any `*.mp4`), review
  stills, scratch, virtual environments, and every picture the finished cut
  does not read: studies, takes and drawings that were not used, the pieces a
  sheet was cut from, third-party stills. Keep single files under 50 MB. One
  exception, by the owner's decision of 2026-12-09: `bx/art/sprites/fb_act.png`
  (73 MB), a cut-out sheet of 《不重逢》 that cannot be made again from what is in
  git (its pictures are in `bx/art/raw/`, which is ignored).
- **A finished work is pushed lean** (the owner, 2026-12-10: the final work
  keeps as few assets as it can, and only then does it go to the remote).
  Before a work's commits are pushed:
  1. Find what the cut reads by rendering the whole of it from an empty cache
     with every file it opens logged (`sys.addaudithook`, and a wrapper round
     native loaders such as `cv2.imread`); never guess from names.
  2. Move every other picture out of the tracked folders into an ignored
     `_spare/` beside them (for 《不重逢》: `bx/art/_spare/`), or ignore it where
     it lies when a whole folder leaves (`hx/art/*.png`, `gx/**/*.jpg`), and
     take it out of the commits that are not pushed yet, so that the remote
     never receives it.
  3. Render the slimmed tree from an empty cache in a clean folder and compare
     it with the approved film frame by frame.
  4. Then push. History that is already on the remote is rewritten only at the
     owner's word (it needs a forced push; done once, on 2026-12-10, for the
     pictures of `hx/art/` and `gx/`).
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
- When calling the local `codex` CLI, always use the strongest model and reasoning:
  `-m gpt-6.2-astra -c model_reasoning_effort=max` (the owner, 2026-12-06). Codex is a collaborator
  to talk to, not a one-shot generator: keep a picture's session and continue
  it (`codex exec resume`) until the picture is right.
- Google Flow (`python -m bx.flow`, the owner's signed-in session and credits) was version 7's
  tool and is retired with it; it is not run again unless the owner asks.
- Materials first: fetch the recording, its lyrics and the original before
  any analysis, and tie every design decision to the lyrics and the music.

## Workflow and communication

Restate the task, read the work's design docs, plan against concrete files,
change, verify, then hand off what changed (`path:line`), what was checked and
what was not. Reply in the owner's language (Chinese), outcome first, with
decisions taken rather than options offered. Code, comments, docs in this file
and commits (Conventional Commits) are English. Stop and ask before anything
that could lose work.
