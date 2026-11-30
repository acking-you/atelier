# 《不重逢》 music film

The song by 华晨宇 (album 《量变临界点》, studio recording, 5:37.49, 108 BPM, 4/4, bar 2.222 s),
told as a life on one road: a village childhood, a county-town school, the train, a university and
a big city, and the child self the narrator never said goodbye to. The film's own rules are in
[bc/DESIGN.md](../../bc/DESIGN.md), the film beat by beat in [bc/STORYBOARD.md](../../bc/STORYBOARD.md).

**Toolchain:** Motion Canvas (TypeScript) on Canvas 2D, chosen by the owner for its clean shapes and
smooth motion; manga-style figures on painted backgrounds
([AGENTS.md › Choosing a toolchain](../../AGENTS.md#choosing-a-toolchain)).

**Status:** version 2 rendered 2026-11-30 (`output/buchongfeng-mv-v2.mp4`, without the lyric line,
389 MB); version 1 (`output/buchongfeng-mv.mp4`) is kept beside it. Neither is archived in Drive
yet, because rclone is not set up on this machine.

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

## Version 2

Version 2 fixes the soft spots listed for version 1:

| Version 1 | Version 2 |
| --- | --- |
| The shoulder ride (41.5 to 47) was right only near the angle the film uses | Posed in body space (`rig.ts`: `bodyPoints`, `armTo`, `legTo`): the Boy sits behind his father's neck, knees over the shoulders, shins held low; drawn in layers so it reads at every yaw (`proofs/vil_ride.ts` shows six) |
| The run back (278.08 to 288.36) changed place every 1.25 s, off the musical grid | Four places on the bar lines: the overpass and the wet street, the campus ginkgo avenue at dusk, the school with the papers flying back into its windows, the village road. Each comes in behind something passing the lens (a trunk, the green train, a pole), its edge crossing the middle of the frame on the bar; three depths of parallax in each; a match cut into the field |
| The school's bicycle race (100.36 to 106.32) was the flattest outdoor shot | Two shots cut on the bar 103.08: from behind and low, riding out of the building's shadow toward the low sun with their long shadows reaching back to the lens; then side on, tracking, the Teen standing on the pedals and passing the Pal |
| The city's interiors were boxy | The office floor (247.5): chairs, keyboards and mice, papers, mugs, binders, notes, plants, a few desk lamps, monitors with a body, the ceiling's grid, empty seats with their chairs pushed back. The tower's windows (236.4 and 256.4): one storey seen in depth through all its windows (rows of desks with people facing and backing the glass, the back wall, the light panels) and the curtain wall's caps standing out from the glass. The rented room (231.97): a room in perspective, the Man on the end of the bed and the cat leaning its head into his hand |
| Motion was judged only from frame sheets | `pops.mjs` also finds holds (a frame that hardly changes while the picture around it moves). One was a real stutter (the Boy's steps back at 274.77) and is fixed. The others are deliberate: the blank page before the first panel (78.4), the counts of the morning exercises (90.9, 95.9), the stillness before the windows fly open (118.8), the top of the throw's wind-up (119.6) |

Version 2's checks: the type check; stills and drafts with sound of each changed span, with their
jumps and holds; a 48-tile sheet of the final render; its container (10,125 frames from 0, h264
1920x1080 30 fps, AAC 48 kHz 320k, 337.5 s); the whole film's pops: 57 jumps outside declared cuts
against 58 in version 1, all at times version 1 already had (firework bursts, wipe edges, panel
arrivals, the tunnel wall, the window grid), and the holds above; the hand-off frames, the caption
at 322, 326 and 330, the black at 335.5; loudness -9.5 LUFS integrated, as the recording.

Still soft: motion is checked by frame strips and `pops.mjs`, not by eye at speed; in the run back
the campus is clear of wipes for only about 0.9 s and the night street is the overpass seen from
below; at the 288.36 match the Man's stride is about a fifth of a cycle off; from behind, the
bicycles show mostly as rear wheels, tail lights and handlebar ends.

## Render

```bash
cd bc && npm ci
node tools/render.mjs --out ../output/buchongfeng-mv-v2.mp4 --audio
node tools/render.mjs --out ../output/buchongfeng-mv-v2-lyrics.mp4 --audio --lyrics ../reference/buchongfeng/buchongfeng.lrc
```

1920x1080 (picture 2.35:1, lyric line in the lower bar), 30 fps, 10,125 frames.
The whole film takes about five minutes on an Apple M6 with eight pages (324 s for version 1,
274 s for version 2), x264 at CRF 16 with the recording as AAC 320k.
