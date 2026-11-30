# 《不重逢》 music film

The song by 华晨宇 (album 《量变临界点》, studio recording, 5:37.49, 108 BPM, 4/4, bar 2.222 s),
told as a life on one road: a village childhood, a county-town school, the train, a university and
a big city, and the child self the narrator never said goodbye to. The film's own rules are in
[bc/DESIGN.md](../../bc/DESIGN.md), the film beat by beat in [bc/STORYBOARD.md](../../bc/STORYBOARD.md).

**Toolchain:** Motion Canvas (TypeScript) on Canvas 2D, chosen by the owner for its clean shapes and
smooth motion; manga-style figures on painted backgrounds
([AGENTS.md › Choosing a toolchain](../../AGENTS.md#choosing-a-toolchain)).

**Status:** version 1 rendered 2026-11-30 (`output/buchongfeng-mv.mp4`, without the lyric line,
395 MB); not archived in Drive yet, because rclone is not set up on this machine.

## Material

| File | What |
| --- | --- |
| `reference/buchongfeng/buchongfeng.mp3` | the soundtrack, muxed untouched (48 kHz, 320 kbps), from the owner's site (`netease-2662183062`) |
| `reference/buchongfeng/buchongfeng.lrc` | time-stamped lyrics of the same recording (61 lines: 14 credits, 37 sung) |
| `reference/buchongfeng/meta.json` | source metadata |
| `bc/data/timeline.json` | the measured clock: sections, cues, beats, bars, onsets, curves (`python -m bc.analyze` rebuilds it) |

## How it was made

The owner's direction after the first look test set the look: simplified manga figures (no
black silhouettes), drawn on canvas rather than in Python, each stage with its own joys and pains,
and his line 长大是一件无人生还的事情 in the picture where it belongs (the outro). The film was
then built in two rounds by parallel agents with disjoint files:

| Round | What | Where |
| --- | --- | --- |
| kits | the figures (four rounds: hair, faces, hands that reach, backs of heads, lying, the shoulder ride, the dog, the rim light), the nature kit (fields, trees, water, weather, creatures, light effects), the places (village, town, school, stations, train, campus, city) | `bc/src/kit/people/`, `world/`, `sets/` |
| parts | the five parts on the measured clock, each with one polish round on light, composition and acting | `bc/src/acts/` |

Checks on the whole film: a 48-tile contact sheet, the type check, a whole-film draft with sound
and the final render (`pops.mjs`: every jump outside a declared cut was looked at; those left are
firework bursts, wipe edges, panel arrivals, the tunnel wall and the window grid's changes; one
real pop, the Man and a commuter switching pose on one frame as they board, was fixed), the
hand-off frames between parts, the caption and the closing black, and the final container check.

Known soft spots of version 1: motion was judged from dense frame sheets and the pops tool, not by
eye at speed; the run back's places change every 1.25 s; the city's office and rented room interiors
are simpler than the rest; the shoulder ride is right only near the angle the film uses; the
school's bicycle race is the flattest outdoor shot (side on, everything parallel to the frame).

## Render

```bash
cd bc && npm ci
node tools/render.mjs --out ../output/buchongfeng-mv.mp4 --audio
node tools/render.mjs --out ../output/buchongfeng-mv-lyrics.mp4 --audio --lyrics ../reference/buchongfeng/buchongfeng.lrc
```

1920x1080 (picture 2.35:1, lyric line in the lower bar), 30 fps, 10,125 frames.
The whole film takes about five and a half minutes on an Apple M6 with eight pages (324 s for
version 1), x264 at CRF 16 with the recording as AAC 320k.
