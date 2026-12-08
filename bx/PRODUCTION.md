# bx: how a shot is made

`bx/` is the film of `bc` version 2 (story, cuts, timing and devices) with a new picture. Every
shot is drawn animation: codex paints the shot's **key frames** (finished pictures of the film),
Google Flow's video model animates from the first key frame to the last, and code joins the shots
on the music: cuts on bar lines, dissolves, the page-turn wipes, and everything that falls, drifts
or bursts in the air. [DESIGN.md](DESIGN.md) has the idea and the rules of the film,
[STORYBOARD.md](STORYBOARD.md) the film beat by beat, the header of each file in `src/acts/` the
shot list as built. This page is the craft.

## How we got here (the owner's verdicts)

- **Version 2** (code-drawn figures): the story, the changes of scene, the page-turn wipes of the
  seasons, every meeting with the child self and the towers of lit windows are **good and stay**.
  Bad: figures and animals and how they move; vehicles that vanish; two face close-ups that said
  nothing (LRC 32 at 106.32, LRC 45 at 196.95: both now belong to the child self, see
  STORYBOARD.md); grass, trees, fields; every interaction between people; stiff crowds.
- **Version 6** (2026-12-02: sprites pasted on plates): the look was chosen (cel figures with a
  thin line on gouache plates; the still `bx/_review/cam_example_012.00.jpg`), the motion rejected:
  "like a slide show", figures not where they should be (a waving boy not in the train's window, a
  boy not sitting on the seat he sits on, two right hands), vehicles off their road and out of
  tempo, cut-outs at the wrong size, figures walking into depth without getting smaller.
- Drawing every frame with codex boiled (each drawing is a new drawing). A first video test from
  one picture alone drifted off model over eleven seconds.
- **What the owner approved** (`output/bx-v7-sample.mp4`): key frames by codex at both ends of a
  short shot, Omni 1.2 Flash in Flow between them, 1080p, joined by code with the page turns on
  the bar lines. "The point now is how the pieces join, and the page turns on the rhythm: none of
  those details may be missing."

## The look

- A hand-drawn 2D animated film: **cel figures** (thin dark-brown line, flat colour, one shadow
  tone, simple faces) on **gouache backgrounds** (soft brushwork, real light, no outlines). Never
  the soft volumes of a 3D render on a figure. The style sentences live in `bx/art.py` and
  `bx/flow.py` and are added to every prompt: prompts only say what is in the picture and what
  happens.
- **One cast.** The model sheets in `art/ref/` (`art/spec/cast.json`) are the only source of what a
  character looks like; a key frame names its people in `who`, which attaches their sheets. The
  hero is one person at 8 (`boy`, `boy_winter`), 12 (`boy12`), 13 (`teen`), 17 (`teen_g`, glasses),
  19 (`student`), 25 (`man`): the upright tuft of hair is his mark. The child self that returns
  is always `boy`: yellow T-shirt, straw hat, and a warm glow of his own in dark places (say so
  in the key frame's prompt).
- **Recurring places** have anchor plates in `art/spec/common.json` (`anchor_field`, `anchor_road`,
  `anchor_camphor`, `anchor_school`, `anchor_ginkgo`, `anchor_overpass`) and the plates of version
  6 in `art/plates/`; a key frame of such a place lists the plate in `refs`.
- 1920x1080, letterboxed to 2.35:1 by the film (bars of 131.5 px; the lyric line sits in the lower
  bar). Key frames are whole 16:9 pictures without bars; what matters lies in the middle three
  quarters of the height.
- No lyric text and no readable words anywhere: signs, books, screens and paper carry abstract
  marks. The only words are the title and the owner's caption, drawn by code.

## A shot, step by step

1. **Read** the shot's row in STORYBOARD.md, its entry in the header of its file, and its code: the
   times (bar lines, line stamps, measured hits), the staging, the camera, and what code draws on
   top (fireworks, snow, papers, panels). Render its rough frames to see what version 6 had:
   `cd bx && node tools/still.mjs --times T0,T1 --scale 0.5 --clean --out _review/x`.
2. **Decide its clips.** One clip per shot when the shot is at most about 7 seconds; a longer shot
   is two or three clips that share key frames (the last frame of one is the first of the next), cut
   where the action naturally turns. Flow gives at most 10 seconds of take with a last frame and
   15 without, and a take runs a quarter faster in the film (24 pictures shown at 30 a second):
   **a clip covers at most 7.5 s of film with a last frame, 11.5 s without.**
3. **Paint its key frames** (`art/spec/`, kind `key`; `python -m bx.art gen ID ...`, a minute each):
   - the **first** frame is the picture at the shot's first instant; give `"composite": T` (the
     film's own rough frame at time T is attached and repainted into one coherent picture) and say
     in the prompt everything that must be right: who is where, how large, touching what, facing
     where. The rough frame is right about the place, the camera and the light, and often wrong
     about the figures: correct it in words.
   - the **last** frame is the picture at the clip's last instant (the end of the shot plus its
     tail). When the camera does not move, make it `"edit": FIRST_ID`: codex edits the first frame
     and changes only the figures, so the background stays stroke for stroke and nothing swims.
     **When the camera travels** (a tracking shot beside runners, a camera that follows someone
     and comes to rest) **the clip has no last frame**: the take grows from the first frame and
     the script. Two paintings of a landscape never match field for field, and the model gets
     from one to the other by making the ground jump in the last second (the owner saw exactly
     that on the ridge run). The next clip of the chain then starts from the picture the first
     one really ends on: `"first": "@ID"`. Only a plain tilt between sky and land has kept its
     painted last frame without a jump (the dawn, the school's sky); `bx.flow check` decides.
     **A push in or a slow drift is made by
     code, not by the model**: the take is locked off (last frame an edit of the first) and the
     shot draws it with `clipCam(F, id, Cam...)`, with `"res": 2208` in its script so that it
     stays sharp. Two separately painted frames of a room never match seat for seat, and the
     model bridges what does not match with a dissolve (the first exam-room take did).
   - a **quiet shot** of a few seconds (a figure sitting, a far view) can do without a last frame;
     but **anyone standing in view gets one** (an edit of the first with the same stance): without
     it the model lets feet and legs shuffle and change shape from frame to frame, which reads as
     jitter. The owner saw exactly that in the first winter take.
   - **Nothing is painted in the air.** No snowflakes, petals, leaves, sparks or papers in a key
     frame: code draws those over the clip, and flakes in a key frame come back as flicker.
   Look at every key frame (`python -m bx.art sheet ID ... --out bx/_review/x.jpg`) like a
   supervisor (list below) and correct it in conversation: `python -m bx.art fix ID "what is wrong,
   what to keep"`. Three rounds are normal.
4. **Write its script** in `art/shots/` (below): the camera in one sentence, then what happens, in
   order, with the moments that fall on the music given as `<T>`.
5. **Wire it** in the part's file: the shot's draw function becomes `clipShot('ID')` (or
   `clipShot('ID_1', 'ID_2')` for chained clips) and whatever code drew over the old picture is drawn
   over the clip. The shot list keeps its times and its `enter` transitions.
6. **Takes** come from the queue (`python -m bx.flow gen ID`; see Flow below), go into the film
   as drafts (`bx.flow draft`: the take as it is, no request to Flow), are looked at
   (`bx.flow board PREFIX`, `bx.flow sheet ID`, `bx.flow seq ID TAKE --at S`, a draft render with
   sound), and the one that is right is put into the
   film: `python -m bx.flow pick ID TAKE` (Flow's own 4K of it brought down to 1080p, one picture
   per frame; its plain 1080p was too soft for the owner, and local upscalers softer still), or
   `python -m bx.flow final` for every draft in the film, in order.

`art/spec/p1_village.json` and `art/shots/p1_village.json` hold the worked example: the coach
leaving (`vil_j`: first frame, last frame as an edit of it) and the four seasons (`vil_k_*`: one
key frame each); `src/acts/_vil_newyear.ts` wires them (`entranceAutumn`: a clip with leaves drawn
over it) and `a1_village.ts` keeps the four page turns.

## Key frames (`art/spec/*.json`)

```json
{"assets": {
  "vil_j_a": {"kind": "key", "composite": 50.97, "who": ["boy_winter", "grandma"],
              "prompt": "A grey winter morning on the road out of the village ...: a small white coach drives away down the road; a little boy in a red padded jacket runs after it, away from us ...; his grandmother, seen from behind, comes after him from the bottom left."},
  "vil_j_b": {"kind": "key", "edit": "vil_j_a", "who": ["boy_winter", "grandma"],
              "prompt": "A few seconds later: the coach is gone (the road is empty). The boy stands still in the middle of the road, a little further away, his arms hanging and his head low; the grandmother stands beside him at his left, her right hand on his left shoulder."}
}}
```

| Field | Meaning |
| --- | --- |
| `kind` | `key` for a key frame (saved as `art/plates/ID.jpg`). The other kinds (`plate`, `sheet`, `prop` ...) are version 6's and the cast's |
| `prompt` | what is in the picture, nothing about style: place, hour, light; every figure with where it is, how large (as a part of the picture's height), its pose, what it touches, where it looks |
| `composite` | a time of the film: its rough frame then is attached and repainted (kept in `art/raw/_composite/`, so it survives the shot being rewired) |
| `edit` | the id of another key frame of the same shot: this one is that picture edited, the background untouched |
| `who` | cast names (`cast.json`): attaches their model sheets. Always, for anyone from the cast |
| `refs` | other pictures to attach: `"id"` or `{"id": ..., "as": "what it is and what to keep"}`: the place's plate, the key frame of the shot before (same people, same light) |

Ids start with the part's prefix (`vil_`, `sch_`, `cam_`, `cty_`, `road_`), then the shot, then `_a`
(first), `_b` (last), `_m` (a shared middle).

**Looking at a key frame like a supervisor.** Reject, and `fix`: a face or costume that is not the
character's; the wrong age of the hero; anyone with three arms or the wrong hands; a figure not in
contact with what it sits, stands or leans on; a figure inside a vehicle or a window that is not
framed by it; a size that does not fit the distance (measure against doors, seats, the other
figures); a vehicle not on its road; a look that points nowhere; black bars or a border; anything
that reads as words; more than the shot needs (extra people, a second sun); and, on the bridge
at night or anywhere high, anyone alone bent over or leaning at a railing: he stands upright in
the middle of the walkway (the film's care with hard subjects, and Flow's content filter refused
exactly that picture). For a last frame also:
the background must be the first frame's, and everyone must have got there in the clip's time (do
not ask for the impossible: a boy cannot cross a field in two seconds).

## Shot scripts (`art/shots/*.json`)

```json
{"shots": {
  "vil_j": {"t0": 50.97, "t1": 54.19, "tail": 0.8, "first": "vil_j_a", "last": "vil_j_b",
            "camera": "The camera is locked off and does not move.",
            "say": "A grey winter morning. The small white coach drives steadily away down the road and by <53.4>s it has disappeared behind the bare trees at the far bend. The little boy runs after it, away from the camera; at <52.5>s he stumbles and slows, and by <53.2>s he stands still, his arms hanging. The grandmother walks up from the foreground, stops beside him at <53.4>s and lays her hand on his shoulder; they stand like that."}
}}
```

| Field | Meaning |
| --- | --- |
| `t0`, `t1` | the clip's span in seconds of the recording (a shot's, or a part of a shot's) |
| `tail` | seconds the clip still runs after `t1`: the length of the next shot's `enter` transition plus 0.1 (a hard cut: 0.1; the page-turn wipes: 0.8; the last clip of a chain within a shot only) |
| `first`, `last` | key frames. `last` only when the camera does not move (it is the first frame edited); none when the camera travels. `first` may be `"@ID"`: the picture the clip ID shows at its end, from its take in the film (a chain; retake this clip whenever ID's take changes: `bx.flow check` says STALE) |
| `in` | a run-up: seconds of take before the clip's first picture. Give 0.8 to a clip without a last frame whose action must fall on the music (a leap on a bar line), look where the action fell in the take, and slide it onto its beat with `pick --in S` |
| `res` | the width the clip is kept at (1920): 2208 for a shot that code pushes in on |
| `sky`, `sky_tol` | the outline of the open sky (film px) for `inSky`, and how far a pixel's colour may lie from its row's sky colour (0.09) |
| `camera` | one sentence. "The camera is locked off and does not move." or the move: "The camera tracks to the right beside him at his pace.", "The camera pushes in slowly on the two of them." |
| `say` | what happens, in order, in plain sentences; `<T>` is a time of the recording (it becomes the take's own second). Name each figure the same way every time ("the boy in the red padded jacket"). Only what the clip's time can hold; say what does NOT happen when it matters ("she does not turn round") |

`python -m bx.flow prompt ID` prints the script as it will be sent and the seconds of take.

**Writing a script that works.** Flow moves what the script names and fills any silence with
inventions (a test with too much time and too little to do sent a coach across a field), and it
lets whatever is not held still wander (a standing boy's feet). So: say who does NOT move ("he
does not move from the spot; only his head turns"); give
every second something to do, and no more than it can do; state the camera; state where vehicles
drive ("along the road", "out of the frame at the right"); state who stays where; put the beat on
its second (`<T>`) for anything that must fall on the music (a leap, a burst, a door, a look).

## Joins

- **Cuts and transitions are the shot lists'** (`enter` in each part's file): hard cuts on bar lines
  and line stamps, dissolves, wipes. The page turns of the four seasons (54.19 to 63.08: a wipe from
  the left with a soft edge, one on each bar line) and the wipes of the run back (280.86, 283.08,
  285.31, each behind something passing the lens) are the owner's favourite thing in the film:
  their times and their code stay exactly.
- **A transition needs both pictures moving.** The outgoing clip runs on through the transition:
  that is its `tail`. A clip without it freezes under the wipe.
- **Chained clips share a key frame**: the last frame of one is the first of the next, the same
  file, so place and pose are continuous. Put the join where the motion rests or turns (a foot
  down, a look, the top of a jump), never in mid-stride, and give both scripts the same speed
  and direction there.
- **Across a cut inside one place** the two shots' key frames show the same people in the same
  clothes and light: put the earlier shot's key frame into the later one's `refs`.
- **Hand-offs between parts** are in STORYBOARD.md (Hand-offs): the white frame at 127.52, the
  match cut at 288.36 (the same picture on both sides: one shared key frame), and the others.

## What code still draws

Over a clip, in the shot's function: fireworks on their measured hits and their light on the
scene (`fireworks`, `fireLight`), drawn through the clip's sky masks with `inSky(F, id, ...)` so
that they burst behind roofs, trees and raised arms on every frame (the shot's script gives
`"sky"`: the outline in film px of where sky shows past what stands still; `pick` keys the rest
by colour and writes a mask beside each picture); snow, rain, falling leaves and petals (`snow`, `rain`, `leaves`); the
flock of test papers (`papers`); the caps in the air; the flash frames of the photograph; speed
lines; lamps and glows; the gold bloom that takes the child (`goldBloom`); panels on paper and their
borders (a panel's picture may itself be a clip: `clip(F, id, t, {x, y, w})` inside the panel's
rectangle); the towers as grids of lit windows and their turn into rows of figures (236.416 to
247.5: version 2's code, untouched); the title, the caption, the lyric line, the letterbox. Ask
Flow for none of these: a script says "snow falls softly" only when the key frame already has
flakes in it.

## Flow

Takes are made in Google Flow on the owner's own subscription (Omni 1.2 Flash at 720p, the most
it offers; then Flow's 4K of the take that is picked, brought down to 1080p), through gflow-cli, an unofficial tool that drives the owner's
signed-in session. That is the owner's decision and their account; treat it with care:

- only through `python -m bx.flow`, and only ONE such process at a time: one request, then a
  pause of eight to twelve minutes (`FLOW_PAUSE`), a credit cap on each. Flow's bot check counts
  cadence over hours: on 2026-12-02 ninety requests a few seconds apart (several queues at once)
  got one refused as "unusual activity", and 45 minutes later five requests three minutes apart
  got the sixth refused. The tool's own evidence is that three requests spread over half an hour
  pass. Its ways round the check (a patched browser engine, a second profile) are not ours to
  use: they raise the risk to the owner's account, and that is the owner's decision alone;
- a refusal by Flow (unusual activity, quota) stops the queue. Never work round it and never
  retry it: tell the owner, and wait at least 30 to 60 minutes before the next request;
- three credits a second of take (about 15 a shot) and 50 for the 4K of a take that is picked:
  look at a take at its own size first and pick only what is right. The whole film has to fit
  into about 9,000 credits;
- never open the tool's own Chrome window or profile by hand, and never run two queues.

Setting up on a new machine (Google Chrome, `pip install gflow-cli` into its own environment, the
owner's sign-in, telemetry off) is in [README.md](README.md).

**Looking at a take.** First `python -m bx.flow check PREFIX`: it names the picture where a take
breaks (the camera's travel changing at a stroke, a dissolve or a cut inside the take), chains
that are out of date, and drawings held in mid-movement. Look at every picture it names
(`bx.flow seq ID TAKE --at S`) and retake what is broken. Held drawings are the model animating
"on twos or threes", which reads as a low frame rate: `pick` and `draft` replace each held copy
by an in-between of the drawings on either side (RIFE; the tool is fetched once, see README), so
that every picture of a movement is a new one. Then reject by eye: anyone off model at any moment; a limb that appears or melts; an
action the script did not ask for; a camera that moves when it should not; a vehicle off its road
or sliding; feet that skate; a background that swims; text. Then either change the script (say
the thing that went wrong must not happen) or the key frames, and ask again.

## Checks before a part is called done

- [ ] Every key frame looked at on a sheet at 1400 px; the hero the right age in every shot.
- [ ] `python -m bx.flow prompt ID` for every clip: the seconds are right, nothing is left to chance.
- [ ] `npx tsc --noEmit -p .` is clean; the shot list's times and transitions are unchanged.
- [ ] Once takes are picked: a draft with sound of the whole part
      (`node tools/render.mjs --out ../output/bx-pN-draft.mp4 --draft --audio --t0 A --t1 B`) and
      `node tools/pops.mjs` on it: no jump outside the declared cuts, no hold in moving picture, no
      dead stretch that is not meant; stills across every join.

## Who owns what

The parts are built side by side. Each owns its files in `src/acts/`, one file in `art/spec/` and one
in `art/shots/`; nobody edits another part's files, `src/kit/`, `src/film/`, `tools/`, `bx/art.py`,
`bx/flow.py`, `cast.json` or `common.json` (a real bug there: the smallest fix, and say so).

| Part | Span | Files | Spec and shots |
| --- | --- | --- | --- |
| village | 9.75 to 71.45 | `a1_village.ts`, `_vil_ridge.ts`, `_vil_kit.ts`, `_vil_newyear.ts`, `_vil_sets.ts` | `p1_village.json` |
| school | 71.45 to 127.527 | `a2_school.ts`, `_sch_*.ts` | `p2_school.json` |
| campus | 147.527 to 198.64 | `a3_campus.ts`, `_cam_campus.ts`, `_cam_night.ts`, `_cam_late.ts`, `_cam_common.ts` | `p3_campus.json` |
| city | 198.64 to 278.083 | `a3_grad.ts`, `_cam_grad.ts`, `a4_city.ts`, `_cty_subway.ts`, `_cty_tower.ts`, `_cty_panels.ts`, `_cty_night.ts`, `_cty_overpass.ts`, `_cty_cell.ts`, `_cty_room.ts`, `_cty_common.ts` | `p4_city.json` |
| road | 0 to 9.75, 127.527 to 147.527, 278.083 to the end | `_vil_dawn.ts`, `a3_travel.ts`, `_cam_travel.ts`, `a5_run.ts`, `_cty_run*.ts`, `a5_field.ts` | `p5_road.json` |
