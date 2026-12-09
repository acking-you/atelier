# 《不重逢》 v12: handoff (2026-12-10)

For whoever goes on with this film. Read `AGENTS.md` and `bo/DESIGN.md` first; this page is only
what is open and where things stand.

## Where it stands

- The whole film renders in one piece: `output/buchongfeng-mv-v12-check-1210b.mp4`
  (placeholder lyric lines). That file is the state of the code as of this page. The renders
  the owner reviewed before it are left as they were: `...-check-1210.mp4` (2026-12-10: three
  figures in two pieces), `...-check-1209b.mp4` (2026-12-10: the looks up still went white,
  and were one act twice), `...-check-1209.mp4` (2026-12-09: three faults), `...-check.mp4`
  (before that).
- Checks on that file: 10125 frames, 5:37.50, sound from zero; `bo.check` 56 jumps, all
  meant, no still stretch of 2 s, the two repeated frames at 217.50 as in the approved `seg5h`;
  sound lag 0.00 ms at 20, 150 and 300 s; 20 frames the same in two fresh processes; no shot
  looks past its canvas; `bo.check --approved`: it differs from the approved clips in fifteen
  stretches, each one asked for (listed in `bo/DESIGN.md` › The whole film; the newest is
  247.67 to 259.43, the office). The stretches mended in the last round were read back from
  the file frame by frame. Not done: loudness, `bx/who.py --holes` on the new cutouts,
  watching at speed.
- **Approved by the owner on 2026-12-10**, of `...-check-1210b.mp4`, after four rounds of
  review: "perfect now". With that word the owner asked for the tree to be committed and for
  the command of their own render (below).
- The tree: committed on `main` and pushed on 2026-12-10, lean: git holds only the pictures
  the film reads when it renders and the cast's sheets (The push, below).

## Done on 2026-12-09

First round (the handoff of the day before, and two things the owner added):

1. The cover is the first one again (cloth, one paper label), its label made larger, the
   song's name, the singer and the song's writers printed on it in dark ink; chosen from eleven
   candidates measured at the film's size (`bo/_review/cover_candidates*.jpg`,
   `cover_label.jpg`). The closing hand lies on the album again, clear of the label.
2. The torn tyres of the bus at the roadside (63.08 to 68.45) mended
   (`bo/_review/bus_tyres_before_after.jpg`); the winter bus's long side has no joins any more.
3. Added by the owner: the two looks up (night study, examination hall) made again from above
   the blackboard; the station's waving made natural.

Second round (the owner's review of `...-check-1209.mp4`: three faults):

1. The county station's bus (71.45 to 74.19): its tyres were still cut (I had called them
   whole). The station is one piece now (`school.py`, `flat=True`).
2. The library (191.40 to 195.02): his hair. He is his own shape now (his matte), the later
   studies' own figure of him is filled whole from the room before ours is laid, and the desk
   lamp is the room's (`lastyear._figure`, `_lib`, `LAMP`).
3. The hall's look up, and the night's: his colours, action and manner were not the room's,
   most of all close. He is painted into the canvas by the room's own brush, as states of it
   (`acting.acted`, `Tab.exact`, `paint.chain`, `paint` `held`), his face finished with a fine
   brush (`acting.finished`), his colours and light the frame's (`bx/strips.py` `changed`).
   Review stills: `bo/_review/asks_hall_1209b.jpg`, `asks_night_1209b.jpg`,
   `library_1209b.jpg`, `station_bus_1209b.jpg`.

Third round (2026-12-10, the owner's review of `...-check-1209b.mp4`):

1. In both looks up his colour went white all at once. Codex's sheets do not share a palette
   (lighter hair, whiter shirt, paler face where his head is up): every drawing's hair, skin,
   cloth and dark blue is now held to the cutout's own (`bx/strips.py` `changed`, `_kinds`,
   `_tone`; `desk` and `dark` in the spec).
2. The two looks up were one act twice, and then two acts nobody would do (a call in the
   hall; a hand put up at night: the owner's words on both are in the memory note
   `acting-what-a-normal-person-would-do.md`). Now: in the hall he looks up over his paper,
   his mouth shut, holds one breath, sets his jaw (`ask_hall_k2`, `k3` drawn again); at night
   he lays the pen down, leans back, looks at the lamp, lets a breath go, his eyes close
   (`ask_night_r2`, `r3`, new; `ask_night_k2`, `k3` unused). Stills:
   `bo/_review/asks_hall_1210.jpg`, `asks_night_1210.jpg`.

Fourth round (2026-12-10, the owner's review of `...-check-1210.mp4`): three figures that
were in two pieces which did not move as one.

1. The grandmother at the gate (63.08 to 68.45): her legs were in the ground's layer and
   slid under the house's card. They are on the card (`village.GATE_LEGS`).
2. The canteen (154.19 to 157.53): heads cut out along outlines that ran through their hair
   tore as they turned. The drawings are bent now, nothing cut (`dabs.Bend`, new).
3. The boy below the office window (251.90 to 259.05): the plate under him still had him on
   it in his first pose, and its hat showed beside his. He is taken out of the plate
   (`meeting.office_motif`). Stills: `bo/_review/gate_legs_1210b.jpg`,
   `canteen_heads_1210b.jpg`, `office_boy_1210b.jpg`.

The other vehicles of the film were looked at at full size for the first fault (the winter
bus, the roadside and valley buses, the scooter in the street, the taxi, the minibus of the
run home): whole. No other shot lays one study's figure on another study by a hand-made
outline.

## Open, in the owner's order

### 1. The owner's render, its check, the archive

The owner runs it (AGENTS.md: agents render with `--lyrics placeholder`); the command was
handed over on 2026-12-10:

```bash
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v12.mp4 --audio --lyrics reference/buchongfeng/buchongfeng.lrc --workers 8
```

The owner ran it on 2026-12-10: `output/buchongfeng-mv-v12.mp4`. Checked the same day: 10125
frames, 5:37.50, 1920x1080, sound from zero; `bo.check` 55 jumps, all meant, no still stretch
of 2 s; sound lag 0.00 ms at 20, 150 and 300 s; `bo.check --approved`: the same fifteen
stretches as the approved render; its picture band against the approved render's, frame by
frame: 61.6 dB on average, never under 38 dB (the towers' many small windows, 241 to 243 s:
the encoder's, 1.4 levels a px). The lyric lines, measured on the file without a picture
or a word of them being kept: all 37 lines are there, each in rows 974 to 1012 of the lower
bar (the picture ends at 950), 38 to 39 px tall, 16.7:1 or better against the bar, the
widest 891 px, none nearer than 513 px to a side. Not done: nobody but the owner has read
the lines, loudness was not measured (the recording is muxed as it is).

Still to do: upload and verify (`AGENTS.md` › Assets and storage), record the link in
`docs/works/buchongfeng.md`. The owner asked for it on 2026-12-10 and it did not get done:
this machine had no rclone (now installed with Homebrew, 1.76.0) and no `gdrive:` remote;
the remote's entry is made (`rclone config create gdrive drive scope=drive.file`), but its
sign-in in the browser was stopped by Google's limit on sign-ins, so it has no token yet.
The owner set it aside. To go on: the owner runs that command again and signs in; then
`rclone lsf gdrive:atelier/` (with `drive.file` a new sign-in may not see the folder an
earlier one made), and only `buchongfeng-mv-v12.mp4` is copied, checked and linked (not the
check renders beside it in `output/`). Its md5 is `6e916deb7708aaa66a8fdb9baaddfdff`,
517,783,825 bytes. `output/buchongfeng-mv.mp4` is version 1's render: do not write over it.

### 2. The push

Done on 2026-12-10, lean, as the owner asked ("the final work keeps as few assets as it can,
and only then is it pushed"; the rule is in `AGENTS.md` › Assets and storage):

- What the film reads was found by rendering it whole from an empty cache with every file it
  opens logged: 437 of the 2,682 files in the picture folders of `bx/art/` (379 MB of 1,514 MB).
  The cast's sheets in `bx/art/ref/` stay with them as the design a later version would start
  from (15 files, 21 MB).
- Everything else left git, in every commit, so the remote never received it: 2,231 files of `bx/art/` (1,115 MB: studies, takes and
  drawings that were not used, the pieces the sheets were cut from, `fd_act.png` of the first
  field) and the 65 stills of the style model in `reference/style-getting-there/frames/`
  (13 MB, another maker's work). They are on the maker's disk: `bx/art/_spare/`, laid out as
  `bx/art/` is, and the stills where they were (both ignored). To make a sheet again with
  `python -m bx.art`, move its pieces back from `_spare/` first.
- The slimmed tree was rendered whole from an empty cache in a clean folder (19 minutes) and
  compared with the render of the full tree: the two files are the same byte for byte (10,125
  frames, placeholder lines). For the other film a sheet of 24 frames over 0 to 258 s, rendered
  from a clean export that holds no picture at all, is the same file as from the full tree.
- One file over the 50 MB rule is left as a named exception: `bx/art/sprites/fb_act.png`.
- At the owner's word of the same day ("take them out and force the push") the pictures of the
  other film's versions that were not chosen left git too, from every commit: `hx/art/`
  (122 PNG, 217 MB) and `gx/` (174 JPG, 54 MB). They lie where they were, ignored. Neither
  film reads them. All nine commits of `main` were made again (authors, dates and messages as
  they were) and `main` was pushed with force; the history weighs 450 MB instead of 1,850 MB.
- The history as it was is kept in this machine's repository under `refs/backup/pre-lean`
  until the owner drops it (`git update-ref -d refs/backup/pre-lean`, then
  `git reflog expire --expire=now --all && git gc --prune=now`).

### Decisions of mine in the approved film that were never spoken of

The owner approved the film whole; these are in it and were not named in any review:

- The cover's label is 0.58 by 0.43 of the cover (the first cover's was 0.40 by 0.28), to
  carry three lines that can be read.
- The winter shot (46.45 to 51.4) keeps the lower, wider framing (eye y 790, zoom 0.90 to
  0.97) instead of the one approved on 2026-12-08 (eye y 690, zoom 1.0).
- The night's look up is a hard cut (the only one before the film's end) and a shot of its
  own (`nightask`); the view of the hall from behind (`sch_hall_b`) is no longer in the film.
- The grandmother at the station no longer rises on her toes; `gma_wave16b` is not played.
- The county station is one flat canvas.

## Smaller things I know of

- The examination hall: nobody but he moves, nor the teacher. The night classroom's first two
  seconds: the rest of the class does not breathe (`breath=0.0` on `nightstudy`). In those
  two seconds he is still a strip played over the canvas (seen from behind, far off), as in
  every approved shot whose people are painted apart from their places; only the two looks up
  paint him into the canvas.
- A canvas with `exact` states is painted again whenever a drawing of its action changes
  (the hall and `nightask`: twelve states of a 3000 px canvas, two to four minutes each).
- `bx/strips.py` `changed` tells hair, skin and cloth apart by colour, with two things given
  per room in the spec (`dark`, `desk`). After new drawings, look at the twelve of them side
  by side (hair, face against hands, cloth) before painting: codex's sheets never share a
  palette, and once it painted a lifted face in the shade of the bent one.
- The ranking wall (96.12): sixteen drawings over 4.2 s on a still camera; `bo.check` lists
  holds of 0.3 to 0.5 s there.
- 24 to 54 s was not thinned when 71 to 121 s was (two shots there are a little over 2 s).
- Other shots with a near figure and a moving camera were not searched for the doubled head
  that the hilltop had (`par=0` there).
- No linter is installed in `.venv`; long lines and unused names were checked by a small
  script. Five lines over 100 columns are left in files this pass did not touch
  (`commute.py`, `farewell.py`, `field.py`, `home.py`, `nights.py`).
- Three sets of drawings made on the way to the looks up are not used (`night_up16`,
  `hall_up16`, `night_up_a/b`, `hall_up_a/b`: marked `unused` in `bx/art/spec/p18_asks.json`);
  the copies were drawn after them, so they are kept. The three covers the owner turned down
  (`book2_cover`, `book3_cover`, `book4_cover`) are kept as studies and are not in the code.

## How to check a change

```bash
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v12-check-MMDD.mp4 --audio --lyrics placeholder --workers 8   # about 6 minutes; a new name each round
.venv/bin/python -m bo.check output/FILE.mp4             # jumps, repeats, holds
.venv/bin/python -m bo.check output/FILE.mp4 --sync      # sound against the recording
.venv/bin/python -m bo.check output/FILE.mp4 --approved  # every frame beside the approved clips
.venv/bin/python -m bo.check --same 12                   # frames agree across processes
```

`--approved` lists the stretches in which the film is not the approved clip; each must be one
of those named in `bo/DESIGN.md` › The whole film, or it is a regression (it found the
repainted training field). Worth a look at full size every time (a crop of the very thing, never
the frame made small: the station's tyres passed for whole that way): a codex edit of a whole
picture never keeps its frame (register it: `stage.emptied`); a figure must never change pose
by one whole picture being laid over another; a strip that carries furniture never matches
the picture's own furniture (cut the figure out of the picture with it, and have codex change
copies: `bx/strips.py` `changed`); a vehicle in a shot taken apart by depth loses the foot of
its dark tyres, and a person their legs (`layers.Cut.plus`, or `flat=True`); a figure the
camera comes close to is painted into the canvas (`Tab.exact`), not played over it; a part
that turns is not cut out along an outline that runs through hair or cloth (`dabs.Bend`); a
plate under a figure's drawings must not have the figure on it; and before any action is
drawn, say what a real person would do in that place (nobody calls out in an examination).

The owner's ways of working that mattered most are in the memory notes
(`~/.claude/projects/-Users-lb7666-rust-pro-atelier/memory/`: `work-in-segments-reviewed.md`,
`seg6-ending-arc.md`, `several-candidates-measured-pick-best.md`).
