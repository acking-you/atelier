# Changelog

Notable changes to the works and the shared code. Renders are not versioned
here; each work's page says which version was delivered when.

## Unreleased

- **Lean before the push** (2026-12-10, the owner's rule, `AGENTS.md` › Assets and storage): a
  finished work keeps in git only the pictures its cut reads when it renders (found by logging
  a render from an empty cache) and the cast's sheets. For 《不重逢》 2,296 pictures (1,128 MB)
  left git, and at the owner's word the pictures of the versions of 《好想爱这个世界啊》 that were
  not chosen with them (`hx/art/`, `gx/`: 296 pictures, 270 MB), from every commit: the tree
  went from 1,844 MB to 446 MB and the whole history from 1,850 MB to 450 MB (`main` pushed
  with force). Render caches shared by several processes are written aside and moved into place
  (`bo/dabs.py`, `bo/lastyear.py`, `bo/school.py`): a render from an empty cache read one half
  written.
- **《不重逢》, version 12** (`bo/`, [work page](docs/works/buchongfeng.md), [design](bo/DESIGN.md)):
  the album a person opens, made and approved segment by segment (2026-12-04 to 2026-12-08),
  then put together and gone over as a whole. Pass of 2026-12-09: the album's cover is the
  first one again (cloth, one paper label), its label made large enough for the song's name,
  the singer and the song's writers to be read on it, chosen from eleven measured candidates
  (`opening._study`, `_name`); the closing hand lies on the album again; the roadside bus has
  its tyres whole (`layers.Cut.plus`) and the winter bus a long side without joins; the two
  looks up are seen from above the blackboard, with a cut on the first call (`nightask`) and a
  camera that draws back, then comes down, on the held one; at the station he waves with his
  whole arm (`dabs.Rig`) and his grandmother with her forearm (`dabs.Swing`). New: a `changed`
  asset in `bx/strips.py` (an action put together from one cut-out and codex's changed copies
  of it, so that what does not move does not stir), and `python -m bo.check FILE --approved`
  (the whole film beside the clips the owner approved). After the owner's review of that pass
  (the same day): the county station is one canvas, so its bus keeps its tyres; in the library
  he is his own matte's shape and the room is filled in behind him before he is laid; and in
  the two looks up he is painted into the canvas, each drawing a state of it (`acting.acted`,
  `Tab.exact`, `paint.chain`: every px that differs is painted again and no dab leaves what
  changed), his face finished with a fine brush (`acting.finished`), his colours and light
  taken from the frame (`bx/strips.py` `changed`). After a second review (2026-12-10): his
  hair, skin, cloth and dark blue are told apart by colour in codex's drawings and each is
  held, in every drawing, to the colour it has in the frame's own cutout (`_kinds`, `_tone`;
  codex's sheets do not share a palette, and he went pale where the sheet changed); and the
  two looks up are two acts that such a boy would do, not the song's call acted out: in the
  hall a look up over his paper, his mouth shut, one breath held; at night the pen laid down,
  his back against the chair, his eyes on the lamp, then shut (`ask_hall_k2`, `k3` drawn
  again; `ask_night_r2`, `r3`). And three figures that were in two pieces: the grandmother
  at the gate has her legs on the card with the rest of her (`village.GATE_LEGS`); the three
  in the canteen laugh without their heads tearing (`dabs.Bend`, new: a drawing bent over a
  mesh, nothing cut out of it); the boy below the office window is no longer on the plate
  under his own drawings (`meeting.office_motif`).
- **《不重逢》, version 11** (`bo/`, [design](bo/DESIGN.md)): the owner found version 10's whole
  draft dizzying (every camera floated, wind bent canvases, a near view was cut in at each of 37
  changes of pose, the opening cut abruptly, a study had a hand too many) and asked for smooth
  animation, comfortable joins and one take where possible. New: `bo/road.py` (a take along a
  road: a study in level bands that slide whole, a far picture, cards, a ground painted in from
  ahead); `bo/kit.py` (puppets pinned together from pieces the codex CLI drew from the model
  sheets, `bx/art/spec/p6_kits.json`: walkers, the dog on four legs, riders on a bicycle whose
  wheels turn); `bo/journey.py`, `bo/rides.py`, `bo/homeward.py` (the opening, two rides and the
  ending, each one take). The album between them shows one pose a shot under a steady camera,
  with pages turned between places (`film.DROP`, `ONLY`, `PAGES`); float, wind by rule, cloud
  shadows and pose cut-ins are off. `bc/ink/gait.py`: with `arc=True` a run's hips no longer
  drop at each landing. Rendered as `output/buchongfeng-mv-v11-draft.mp4`.
- **《不重逢》, version 10** (`bo/`, [work page](docs/works/buchongfeng.md), [design](bo/DESIGN.md)):
  the owner went back from version 9 to version 8's pictures and named what version 8 lacked
  (scenes change like slides, nothing moves, figures on a low frame rate and apart from the
  scene). A 22 s proof was approved, and the whole film made the same way. Every study has a
  depth map and a map of kinds (`bo/depthmap.py`, `bo/kindmap.py`: two models run once in a tool
  environment; `bx/art/depth`, `bx/art/kinds`). `bo/layers.py` takes a canvas apart into a back
  and cards, each painted by itself (`paint.cut_out`); `bo/scene.py` is a camera in space;
  `bo/life.py` bends layers (wind, water, breath); `bo/tableau.py` gives every view depth, a
  bolder camera that floats, cloud shadows, and a cut to a nearer view with each new pose;
  `bo/puppet.py` cuts one drawing into parts and moves it on version 5's rig at every frame
  (`bc/ink/gait.py` gains `arc=True`, `bc/ink/figure.py` `Look.build`, both off unless asked
  for); `bo/joins.py` and `bo/book.py` are how one shot becomes the next (the camera swings,
  goes in, draws back; a light; something passing; a page turned). `bo/check.py` gains `--sync`,
  `--alive` (what moves by itself once the camera's pan and zoom are taken away), `--same`
  (frames agree across render processes), `--edges` (no frame looks past its canvas) and a
  count of short holds. `requirements.txt`: OpenCV. Version 9 is archived in
  `bo/_attic/v9_one_take`. Rendered whole with placeholder lines as
  `output/buchongfeng-mv-v10-draft.mp4`.
- **《不重逢》, version 9** (`bo/`, [work page](docs/works/buchongfeng.md), [design](bo/DESIGN.md)):
  the film made again as one take along one road, painted live. The owner rejected version 8
  (still canvases with moves over them: a slide show) and left the last rebuild to the maker's
  taste, in Monet's manner. New engine: `bo/brush.py` stamps brush marks by the array (tens of
  thousands a frame); `bo/world.py` is a camera travelling a ground plane in perspective under
  the light of the hour (`bo/light.py`), with things stood on the land (`bo/things.py`,
  `bo/places.py`), wind, cloud shadows, water, and changes painted across the frame from one side
  (seasons, places); `bo/figure.py` paints few-stroke people on version 5's rig and gait
  (`bc/ink`); `bo/score.py` keys the take to the recording; `bo/early.py` and `bo/late.py` are
  who is on the road. Version 8 is archived in `bo/_attic/v8_tableaux`; its canvas cache
  (`bo/_cache`) is no longer used. `AGENTS.md`: a film of still pictures is not made again.
  Rendered whole with placeholder lines as `output/buchongfeng-mv-v9-draft.mp4`.
- **《不重逢》, version 8** (`bo/`, [work page](docs/works/buchongfeng.md), [design](bo/DESIGN.md)):
  the film painted by our own program. The owner stopped version 7 (the video model's picture and
  motion were too crude) and asked for an oil manner drawn by code, painted from pictures, with
  few scenes of fast figure motion. `bo/paint.py` paints a study again as a canvas of dabs, and
  a view's later states only where they differ (`chain`); `bo/dabs.py` paints figures from the
  drawn strips, one drawing a frame, inside the drawing's outline, and moves a canvas's own dabs
  (light on water, wind in grass); `bo/air.py` is weather, fireworks and the small things;
  `bo/tableau.py` is a view with its states, camera and what moves on it; the shots are in
  `opening`, `village`, `seasons`, `school`, `campus`, `city`, `home`; `bo/check.py` reads a
  finished file for jumps the film does not mean. Faults the owner saw on the way and the rules
  they left: never two poses of a figure at once, paint inside the outline, every drawing looked
  at before use (a strip with three arms is mended by name), no figure twice at a join.
  `AGENTS.md`: the final picture of this work is drawn by our own program; Google Flow is retired.
  Rendered whole with placeholder lines as `output/buchongfeng-mv-v8-draft.mp4`.
- **《不重逢》, version 7** (`bx/`, [work page](docs/works/buchongfeng.md); stopped by the owner
  at about 60 takes of 97): version 6's film made to move. The owner rejected version 6's pasted cut-outs ("like a slide show") and approved, on a
  sample, key frames painted by codex at each end of a shot with Google Flow's video model between
  them. `bx/art.py` gains key frames (a repaint of the film's own rough frame, or an edit of
  another key frame that leaves the background stroke for stroke); `bx/flow.py` is new: it asks
  Flow for takes through gflow-cli on the owner's session (one request at a time, minutes apart),
  checks them (jumps, stale chains, drawings held in mid-movement), replaces held drawings by
  in-betweens (RIFE), fetches Flow's 4K of the chosen take and writes one 1080p picture a frame;
  `bx/src/kit/art.ts` draws clips (`clipShot`, `clipCam`) and lets code draw behind what is in
  them (`inSky`: fireworks through a per-frame mask of the open sky). Rules learnt on the way are
  in `bx/PRODUCTION.md`: no painted last frame for a travelling camera, chains of clips, push-ins
  by code. `AGENTS.md`: how this work's picture is made, and how Flow may be used.
- **《不重逢》, version 6** (`bx/`, [work page](docs/works/buchongfeng.md)): version 2's story, cuts
  and devices with a new picture made of pictures. The owner judged version 2 the best telling and
  its figures, motion, vehicles, nature and interactions bad, and asked for every picture to be
  drawn by the codex CLI as a game asset. `bx/art.py` asks codex for plates, model sheets and strips
  of drawings from our own descriptions (`bx/art/spec/`), continues the conversation about a
  picture until it is right, keys and cuts the drawings; `bx/src/kit/art.ts` places them (plates,
  slices of a painting as the layers of a tracking shot, sprites stepped on the beat at their
  measured pace). Hand-drawn 2D animation: cel figures on gouache plates, the look the owner chose.
  The two close-ups the owner faulted now belong to the child self. `AGENTS.md`: which works may
  use generated pictures is the owner's decision per work; the codex CLI is called with
  `gpt-6.2-astra`. Rendered as `output/buchongfeng-mv-v6.mp4`.
- **《不重逢》, version 5** (`bc/`, [work page](docs/works/buchongfeng.md)): the film made again
  from nothing, in Python, as an ink handscroll in one take ([story](bc/STORY.md),
  [design](bc/DESIGN.md)). A river that flows one way: one boy steps into a boat, the same boy
  stays on the shore with a red kite and runs beside it until the land ends; the one in the boat
  grows up past harvest, rain, a water town and a night city, and the kite comes back free at
  sunrise. `bc/ink/` is the brush kit, `bc/film/` the film; `bc.pops` and `bc.checks` scan the
  motion. The lyric line now reads on paper (ink by day, pale at night) and the nearest reeds make
  room for it. Rendered as `output/buchongfeng-mv-v5.mp4`, then as `output/buchongfeng-mv-v5.1.mp4`
  with the first render's soft spots worked on: figures with hands, a profile and a garment; the
  two reaching for each other at the landing; growing up as taking the pole (one stroke to a bar);
  a night city with depth; images in the water that waver (`bc/ink/water.py`); and keyed moves on
  one monotone curve, after `bc.checks --tracks` found the free kite, the camera and six boats
  stopping at their keys. The Motion Canvas project
  (versions 1 and 2) moved to `bc/_attic/v2_motion_canvas/`; the two Python attempts the owner
  rejected on the way (a storybook kit, a relief kit) are in `bc/_attic/v3_*` and
  `bc/_attic/v4_relief/` with the reasons.
- **《不重逢》, version 2** (`bc/`, [work page](docs/works/buchongfeng.md)): the soft spots of
  version 1 fixed. The shoulder ride is posed in body space and reads at every angle; the run back
  changes place on the bar lines behind things passing the lens; the bicycle race is two shots
  (from behind toward the low sun, then side on as the Teen overtakes); the office floor, the
  tower's windows and the rented room are furnished rooms in depth; `pops.mjs` also reports holds,
  and the one real stutter (the Boy's steps back on the overpass) is fixed. A lanyard is now drawn
  under a forearm held in front of the chest. Rendered as `output/buchongfeng-mv-v2.mp4`; version 1
  is kept.
- **《不重逢》, version 1** (`bc/`, [work page](docs/works/buchongfeng.md)): the second work, a
  5:37 music film for 华晨宇's song in Motion Canvas (TypeScript on Canvas 2D). A life on one road
  in five parts (village, school, the train and the campus, the city, the run back and the field),
  manga-style figures on painted sets, the owner's caption in the outro. The recording, its LRC and
  metadata are in `reference/buchongfeng/`; the clock is measured into `bc/data/timeline.json`.
  The parts load independently (`bc/src/film/registry.ts`), so a broken part never stops the others
  and a final render refuses to start while any part has a problem.
- **Toolchain chosen per work.** `AGENTS.md` › Choosing a toolchain compares
  Python, Motion Canvas (and Remotion), Three.js and Blender; the README shows
  one scene made all four ways (`assets/readme/four-toolchains.gif`). The
  "every pixel in skia" rule is now "the picture is made by code in the work's
  toolchain"; the repository-must-stay-private rule is removed.
- **System ffmpeg first.** `mv/encode.py` uses `ffmpeg` from `PATH` and falls
  back to `imageio-ffmpeg`; `gx/gen.py` reuses it.
- **Renders archived in Google Drive** under `atelier/<work>/` through the rclone
  remote `gdrive:` (`AGENTS.md` › Assets and storage): 《好想爱这个世界啊》 in
  `atelier/haoxiang/`, the earlier 《我离孤单几公里》 films in `atelier/woligudan/`.
  All of them are shared publicly (anyone with the link); the links are on the
  work pages, [haoxiang](docs/works/haoxiang.md) and [woligudan](docs/works/woligudan.md).
- **Repository created** with its first work, 《好想爱这个世界啊》: the version 4
  film (`hx/`, code-drawn chalk, one continuous drawing), the anime cut's plan,
  key frames and logs (`gx/`, generated clips not kept), the version 3 pictures
  (`hx/art/`), the earlier versions' code (`hx/_attic/`), the recording, its
  lyrics and metadata (`reference/haoxiangaizhegeshijie/`).
- **Shared code** trimmed to what the films use: `mv/engine/palette.py`,
  `mv/engine/prims.py`, and the encoding helpers as `mv/encode.py` (formerly part
  of the previous project's `mv/render.py`; `_plan_chunks` is now `plan_chunks`).
