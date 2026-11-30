# Changelog

Notable changes to the works and the shared code. Renders are not versioned
here; each work's page says which version was delivered when.

## Unreleased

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
