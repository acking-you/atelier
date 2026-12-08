# 《不重逢》 v12: handoff (2026-12-09)

For whoever goes on with this film. Read `AGENTS.md` and `bo/DESIGN.md` first; this page is only
what is open and where things stand. The tree is committed locally on `main` and not pushed
(see "The commit").

## Where it stands

- The whole film renders in one piece: `output/buchongfeng-mv-v12-check-1209.mp4` (placeholder
  lyric lines). That file is the state of the code as of this page.
  `output/buchongfeng-mv-v12-check.mp4` is the render the owner watched before this pass and
  is left as it was.
- Checks on that file: 10125 frames, 5:37.50, sound from zero; `bo.check` 56 jumps, all
  meant, no still stretch of 2 s, the two repeated frames at 217.50 as in the approved `seg5h`;
  sound lag 0.00 ms at 20, 150 and 300 s; 20 frames the same in two fresh processes; no shot
  looks past its canvas; `bo.check --approved`: it differs from the approved clips in eleven
  stretches, each one asked for (listed in `bo/DESIGN.md` › The whole film, its last
  paragraph). Not done: loudness, `bx/who.py --holes` on the new cutouts, watching at speed.
- Approved by the owner: every segment (`bo/DESIGN.md` › The film, by segment), and the passes
  over the whole of 2026-12-08. **Not yet seen by the owner:** everything of 2026-12-09
  (`bo/DESIGN.md` › The whole film, its last part), except the cover's still, which was sent
  while the work went on and has not been answered.

## Done on 2026-12-09 (the handoff of the day before, and two things the owner added)

1. The cover is the first one again (cloth, one paper label), its label made larger, the
   song's name, the singer and the song's writers printed on it in dark ink; chosen from eleven
   candidates measured at the film's size (`bo/_review/cover_candidates*.jpg`,
   `cover_label.jpg`). The closing hand lies on the album again, clear of the label.
2. The torn tyres were the bus at the roadside (63.08 to 68.45): mended
   (`bo/_review/bus_tyres_before_after.jpg`). The valley bus and the station bus were looked
   at: whole. The winter bus's long side has no joins any more.
3. Added by the owner: the two looks up (night study, examination hall) made again from above
   the blackboard (`bo/_review/asks_night.jpg`, `asks_hall.jpg`); the station's waving made
   natural.

## Open, in the owner's order

### 1. The owner's review of this pass

Each of these is a decision of mine that the owner has not confirmed:

- The cover: the label is 0.58 by 0.43 of the cover (the first cover's was 0.40 by 0.28). It
  had to grow to carry three lines that can be read; if the owner wants the smaller label
  back, the writers' line has to go somewhere else (in cream on the cloth it measured 2.4:1:
  the owner called dark type on the cloth unreadable, and cream is not much better).
- The winter shot (46.45 to 51.4) keeps the lower, wider framing (eye y 790, zoom 0.90 to
  0.97) instead of the approved one (eye y 690, zoom 1.0): `bo/_review/winter_bus_framing.jpg`
  shows both. To put the approved framing back, change the two numbers in `village.leaving`;
  the card's and the long side's repairs stay either way.
- The night's look up is a hard cut (the only one before the film's end) and adds a shot
  (`nightask`); the hall's picture is a new one for the whole shot, so the approved view of the
  hall from behind (`sch_hall_b`) is no longer in the film (its study and strips are kept).
- The grandmother no longer rises on her toes; `gma_wave16b` is not played.

### 2. The owner's render, its check, the archive

When the owner is content:

```bash
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v12.mp4 --audio --lyrics reference/buchongfeng/buchongfeng.lrc --workers 8
```

The owner runs it (AGENTS.md: agents render with `--lyrics placeholder`). Then: `bo.check`,
`bo.check --sync` and `bo.check --approved` on that file, look at the lyric lines' legibility
(never looked at with the real lines), upload and verify (`AGENTS.md` › Assets and storage),
record the link in `docs/works/buchongfeng.md`. `output/buchongfeng-mv.mp4` is version 1's
render: do not write over it.

### 3. The commit

Decided by the owner on 2026-12-09 and done: everything since version 2 is committed on `main`
in one commit, the two sprite sheets over the 50 MB rule (`bx/art/sprites/fb_act.png`,
`fd_act.png`) with it as named exceptions (`AGENTS.md` › Assets and storage). It is a local
commit: **not pushed**. Push only when the owner says so (about 1.5 GB; GitHub will warn about
the two files and accept them).

## Smaller things I know of

- The examination hall: nobody but he moves, nor the teacher. The night classroom's first two
  seconds: the rest of the class does not breathe (`breath=0.0` on `nightstudy`).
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
repainted training field). Worth a look at full size every time: a codex edit of a whole
picture never keeps its frame (register it: `stage.emptied`); a figure must never change pose
by one whole picture being laid over another; and a strip that carries furniture never matches
the picture's own furniture (cut the figure out of the picture with it, and have codex change
copies: `bx/strips.py` `changed`).

The owner's ways of working that mattered most are in the memory notes
(`~/.claude/projects/-Users-lb7666-rust-pro-atelier/memory/`: `work-in-segments-reviewed.md`,
`seg6-ending-arc.md`, `several-candidates-measured-pick-best.md`).
