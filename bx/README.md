# bx: 《不重逢》, the film made of pictures

A music film for 华晨宇's 《不重逢》: version 2's story, cuts and devices
(`bc/_attic/v2_motion_canvas/`) as drawn animation. For every shot the codex CLI paints key frames
(finished pictures of the film), Google Flow's video model animates between them, and TypeScript
on a canvas joins the shots on the music and draws what falls, drifts and bursts. The idea and the
rules are in
[DESIGN.md](DESIGN.md), the film beat by beat in [STORYBOARD.md](STORYBOARD.md), and how a shot is
made, from a prompt to a checked clip, in [PRODUCTION.md](PRODUCTION.md).

## Run

```bash
# key frames (from the repository root; the codex CLI must be logged in)
.venv/bin/python -m bx.art ls vil_                    # what is specified, what exists
.venv/bin/python -m bx.art gen vil_d_a vil_d_b        # ask codex for pictures
.venv/bin/python -m bx.art fix vil_d_b "the kite's string must reach his hand"   # the same codex session
.venv/bin/python -m bx.art sheet vil_d_a vil_d_b --out bx/_review/s.jpg   # look at them

# takes (Google Flow on the owner's session, one request at a time: Setting up, below)
.venv/bin/python -m bx.flow prompt vil_d              # what would be sent, and the seconds of take
.venv/bin/python -m bx.flow gen vil_d                 # one take (gen --missing: every shot without one)
.venv/bin/python -m bx.flow draft                     # newest takes into the film as they are
.venv/bin/python -m bx.flow check vil_                # jumps, held drawings, stale chains
.venv/bin/python -m bx.flow board vil_                # six pictures of every clip in the film
.venv/bin/python -m bx.flow pick vil_d 1              # Flow's 4K of the take, at 1080p, into the film

# the film (in bx/; Node 22+, Microsoft Edge or Chrome for headless work)
npm ci                                   # once
npm start                                # the Motion Canvas editor at http://localhost:9000, with the soundtrack
npx tsc --noEmit -p .                    # type check
node tools/still.mjs --t 14.33 --scale 0.5 --out _review/x.jpg              # one frame
node tools/still.mjs --sheet 0:72 --n 24 --cols 6 --out _review/act1.jpg    # a contact sheet
node tools/render.mjs --out ../output/bx-draft.mp4 --draft --audio --t0 9 --t1 19   # a draft slice with sound
node tools/pops.mjs ../output/bx-draft.mp4 --t0 9                           # jumps, stutters, dead stretches
node tools/render.mjs --out ../output/buchongfeng-mv-v7.mp4 --audio         # the whole film, final quality
```

`--lyrics placeholder` lays out counting numerals where the lyric line goes; the owner renders the
real lines with `--lyrics ../reference/buchongfeng/buchongfeng.lrc`. The recording's clock is
`bc/data/timeline.json` (`python -m bc.analyze`).

## Setting up

- **codex CLI**, logged in (`bx/art.py` calls it with `-m gpt-6.2-astra -c model_reasoning_effort=xhigh`).
- **Google Flow** through [gflow-cli](https://github.com/ffroliva/gflow-cli), an unofficial tool that
  drives the owner's own signed-in Flow session and spends that account's credits; using it is the
  owner's decision. It needs Google Chrome. Installed in an environment of its own, with a wrapper
  that turns its usage telemetry off and sends browser and tool through one proxy if the machine
  uses one:

  ```bash
  python -m venv ~/.local/share/gflow-venv && ~/.local/share/gflow-venv/bin/pip install gflow-cli==0.111.0
  printf '#!/bin/sh\nexport GFLOW_CLI_TELEMETRY=0 DO_NOT_TRACK=1\nexec "$HOME/.local/share/gflow-venv/bin/gflow" "$@"\n' \
    > ~/.local/share/gflow-venv/bin/gf && chmod +x ~/.local/share/gflow-venv/bin/gf
  ~/.local/share/gflow-venv/bin/gf auth login --browser chrome --profile main   # the owner signs in
  ~/.local/share/gflow-venv/bin/gf project list --json                          # an id for bx/art/raw/flow_project
  ```

  The first upload stops at Flow's "rights to use this image" dialog: the owner accepts it once by
  uploading any picture by hand on flow.google.com. `bx/flow.py` finds the wrapper at that path
  (`GFLOW` overrides it).
- **RIFE** (frame interpolation, for drawings the video model holds for two or three pictures):
  the macOS build of rife-ncnn-vulkan, release 20221029, unpacked into
  `bx/_tools/rife/rife-ncnn-vulkan-20221029-macos/` (not in git). Without it `pick` leaves held
  drawings as they are.

## How a frame is made

`src/film/frame.ts` finds the part whose span holds the time (`src/acts/`, registered by
`src/film/registry.ts`) and lets it draw: the shot's clip (`art/clips/ID/NNNN.jpg`, one picture a frame, made by `bx/flow.py pick`)
drawn with `clipShot` or `clipCam` of `src/kit/art.ts` on the layers of the Frame
(`src/kit/frame.ts`), and over it version 2's code for weather, fireworks, papers, panels, window
grids and transitions. Then the title and the caption
(`src/film/text.ts`), the finish (grade, vignette, letterbox) and the lyric line in the lower bar.
Frame n is time n / 30.

Pictures load when a frame first asks for them. The headless page draws a frame again until it has
them all, so a frame is the same in any order and any chunk; an id that `art/` does not have is
drawn as a hatched box and reported as `[art] ...`, and a final render refuses to finish with one
missing. `tools/render.mjs` runs the page in headless Edge, one GOP-aligned chunk each, pipes raw
frames into x264, joins the chunks with a stream copy, muxes the recording from its first sample
and checks the container. The pages draw the 2D canvas in software (`tools/lib.mjs`), which makes
a frame bit for bit the same whatever the page drew before it.

The parts load independently: a part that fails to load is reported as `[parts] ...` and drawn as a
placeholder while the rest of the film still draws, so parts can be worked on side by side.
