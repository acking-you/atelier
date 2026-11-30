# bc: 《不重逢》

A music film for 华晨宇's 《不重逢》, drawn on canvas in TypeScript with Motion Canvas. The story,
the look and the rules are in [DESIGN.md](DESIGN.md); the film beat by beat in
[STORYBOARD.md](STORYBOARD.md).

## Run

```bash
cd bc
npm ci                                   # once (Node 22+; Microsoft Edge or Chrome for headless work)
npm start                                # the Motion Canvas editor at http://localhost:9000, with the soundtrack
npx tsc --noEmit -p .                    # type check

node tools/still.mjs --t 61.2 --scale 0.5 --out _review/x.png               # one frame
node tools/still.mjs --sheet 0:72 --n 24 --cols 6 --out _review/act1.jpg    # a contact sheet
node tools/still.mjs --proof people_sheet --t 1 --scale 1 --out _review/p.png   # a kit proof (src/proofs/)
node tools/render.mjs --out ../output/bc-draft.mp4 --draft --audio --t0 60 --t1 80   # a draft slice with sound
node tools/pops.mjs ../output/bc-draft.mp4 --t0 60                          # jumps outside declared cuts, holds
node tools/render.mjs --out ../output/buchongfeng-mv.mp4 --audio            # the whole film, final quality
```

`--lyrics placeholder` lays out counting numerals where the lyric line goes; the owner renders the
real lines with `--lyrics ../reference/buchongfeng/buchongfeng.lrc`. The recording is measured once
into `data/timeline.json` with `python -m bc.analyze` from the repository root (librosa; the only
Python in this work).

## How a frame is made

`src/film/frame.ts` finds the part whose span holds the time (`src/acts/`, registered by
`src/film/registry.ts`), lets it draw the picture with the kit (`src/kit/`), adds the title and the
caption (`src/film/text.ts`, timed in `src/film/story.ts`), finishes the frame (grade, vignette,
grain, letterbox) and draws the lyric line in the lower bar. Frame n is time n / 30, the editor's
convention, so the editor and a render agree frame for frame. `tools/render.mjs` runs that code in
headless Edge pages, one GOP-aligned chunk each, pipes raw frames into x264, joins the chunks with a
stream copy, muxes the recording from its first sample and checks the container.

The pages draw the 2D canvas in software (`tools/lib.mjs`): on the GPU a frame came out slightly
different depending on what the page had drawn before it, so chunks did not match a straight run.
The frames reach Node through a SharedWorker (`src/relay.ts`), because Playwright copies every
WebSocket message a page sends back to Node over CDP, which once kept a finished render busy for
six more minutes.

The parts load independently: a part that fails to load (or overlaps another's span) is reported as
`[parts] ...` by every tool and drawn as a placeholder, while the rest of the film still draws, so
parts can be worked on side by side. A final render of the whole film refuses to start while any
part has a problem. `pops.mjs --t0` takes the same `--t0` the slice was rendered with.
