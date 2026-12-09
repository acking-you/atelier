# bo: 《不重逢》, version 12: an album opened by a person, made segment by segment

A music film for one studio recording (华晨宇, album 《量变临界点》, 5:37.49, 108 BPM, 4/4, bar =
2.222 s), 1920x1080, 30 fps, 10,125 frames; video time 0 = audio time 0. Every frame is a pure
function of the recording's time. Beats, bars, line stamps and onsets come from
`bc/data/timeline.json`.

**Toolchain:** Python (skia, numpy, scipy, OpenCV), run from the repository root as
`python -m bo.…`; pictures and drawings by the codex CLI (`python -m bx.art`), painted again by
our own program.

## Why this version

The owner rejected version 11 on 2026-12-03 ("太烂了"): small cut-out puppets in wide takes had
replaced version 8's best pictures, and the rest stood still. Their direction, the same day: the
film begins with a person looking through an album, in Monet's manner, and the camera goes into
it; pages turn without a hand; the manner of the joins changes with the song; whatever moves is
drawn by codex in as many pictures as the motion needs (one, two, dozens), and every final pixel is
painted by our own program. On 2026-12-04 they set the rhythm: one segment at a time, polished,
reviewed, polished again; the film is put together only when every segment is approved.

## Hard rules

These come from the reviews; each is binding.

1. **No lyric text anywhere** an agent writes: lines are addressed by LRC index and time. The
   render reads the LRC; agents render with `--lyrics placeholder`. Words of our own in the
   picture are welcome: banners, signs, screens, a caller's name.
2. **Every final pixel is painted by `bo/paint.py` and `bo/dabs.py`.** Codex pictures are
   material (studies, strips of drawings, cut-outs); no video model; no unpainted overlay.
3. **A scene says what it is**, plainly and at once. Small words in a painted picture are eaten by
   the brush: write them into the study before painting (`stage.written`), or over the paint
   (`stage.lettered`) when they are small or on a screen.
4. **Figures move like bodies.** A figure is a codex strip painted soft with its face finished by a
   fine brush (`dabs.soft_strip(name, up, fine=True)`); never two poses in one frame; walks are
   drawn over our own pose guides (`bx/pose.py`), because codex lifts the same foot in every sheet
   and spaces steps unevenly; joined sheets are tone-matched (codex returns edits brighter, and
   interleaved they flicker); slow motions (a lean, a wave, a laugh, a pedalling leg) are ONE
   drawing whose pieces turn per frame (`dabs.Swing`, `dabs.Rig`), because codex's in-betweens
   do not lie between and its pedal cycles are always its own eight poses.
5. **Motion has a cause and is calm.** A camera moves only where its shot says; nothing floats or
   shakes; a near view is rare.
6. **Cuts on the music.** From 147.53 s on, each shot begins on a bar line or on the strongest hit
   near it, and its join begins `BEAT_LEAD` (0.1 s) earlier so that the first strokes a viewer
   sees land on the beat (`bo/film.py` `ON_BEAT`); actions inside a shot take the hits too.
7. **No clones.** A crowd is many different codex drawings; a face that must repeat sits far from
   its twin and looks the other way.
8. **Keep what the owner praised.** A scene asked back is restored exactly as it was (the session
   transcript keeps the old code) before it is improved.
9. **Approved segments do not change** except where the owner names a fault. A fresh render of an
   approved span is compared with its approved clip frame by frame (encoded alike, same length).
   Shot names are unique: joins, states and checks are looked up by name, and `film.py` refuses a
   name used twice (a second "drill" once changed the approved join at 91.97 s).
10. **Determinism**: nothing is carried from frame to frame; every random number is a hash of
    fixed numbers; canvases and cut shapes are made once and kept.

## The film, by segment

| Segment | Span | Status | Clip (`output/`) | What |
| --- | --- | --- | --- | --- |
| 1 | 0 – 96.12 | approved 2026-12-04 | `buchongfeng-book-proof-3.mp4` | the desk and the album; the ridge and the path; the kite, the grass, the hilltop, the window; the yard and New Year on his father's shoulders; the bus that takes the parents; four seasons as pages; the road; the county town's school, its dormitory, reading and running |
| 2 | 91.97 – 127.53 | approved 2026-12-04 | `buchongfeng-seg2-092-128.mp4` | morning exercises; basketball; the ride home and the race; a glance; the child; the exam (countdown, gate, hall, clock, the papers flung); the sky |
| 3 | 120.86 – 147.53 | approved 2026-12-04 | `buchongfeng-seg3-121-148.mp4` | the first chorus: the station, the train's window, the one who watches it go, the tunnel |
| 4 | 147.53 – 216.42 | approved 2026-12-05, after six rounds | `buchongfeng-seg4g-143-216.mp4` | the university, below |
| 5 | 216.42 – 278.08 | approved 2026-12-05, after seven rounds; legs mended 2026-12-06 | `buchongfeng-seg5h-212-278.mp4` | the second chorus, the bridge, the third chorus: the city, below |
| 6 | 278.08 – 337.49 | approved 2026-12-08 ("这次已经满意了"), after the rounds told below (the last clip `seg6p`) | `buchongfeng-seg6p-274-337.mp4` | the last chorus and the outro: the run back, the field, the album, below |

Each clip starts a few seconds inside the approved one before it, so that the join can be judged.

## The whole film (2026-12-08)

Every segment approved, the film is rendered in one piece: `output/buchongfeng-mv-v12-check.mp4`
(placeholder lines; 10125 frames, 5:37.50, 1920x1080, 30 fps, the recording from zero). What was
checked on that file:

- **It is the approved film.** Decoded beside each approved clip over the clip's own span (480
  px wide, every frame): no frame differs by more than 1.1 levels on average (the encoder's own
  difference between two renders). The first comparison found one shot that was not: the
  military training (157.53 to 160.86) had a paler, softer field than in `seg4g`. Its shot had
  been renamed after the approval, and a shot's name seeds its brush; the seed is now written
  down (`campus.DRILL_SEED`) and the canvas is the approved one again, to the byte of its cache.
- `bo.check`: 55 jumps, all meant; no still stretch of 2 s; two repeated frames at 217.50, where
  the train has come to rest and its doors have not yet opened (as in the approved `seg5h`).
- Sound: lag 0.00 ms at 20, 150 and 300 s; loudness -9.5 LUFS against the recording's -9.4.
- 33 frames made twice in fresh processes are the same; no shot looks past its canvas.
- The real lyric file goes through the same path (three frames made with it in memory, not
  looked at or kept).

After the owner had seen the whole (2026-12-08), four things in the first minute were made again
(`bo/opening.py`, `bo/village.py`, `bo/actor.py`, `bo/dabs.py`; the whole rendered and checked
again, and against the approved clips it differs only where these are):

- **The album does not open on a blank.** Its first page carried a bare primed cloth on which
  the dawn was then painted. Now the picture is there when the cover is lifted, as an old
  picture is: its colours gone pale toward the paper's; they come back as the camera goes down
  into it (4.3 to 9.1). The film ends the same way round: the page he has left goes pale.
- **The dragonfly is painted** (`dabs.darter`): a thin tail, a chest, a dark head, each one
  loaded stroke, and its wings a pale fan that trembles. Codex's drawn one, with its line, was a
  cel laid on the oil.
- **LRC 17's page is turned on the music, and the boy has one head.** The line is stamped 33.24
  but the voice comes in at 33.92 (the strongest onset between 22 and 42 s): the page was
  turned and lying flat before anything was heard. It is turned on the beat 33.64 now, over as
  the line is sung, flat on the bar 34.19. And the hilltop's camera, drawing back, showed the
  canvas's depth: the boy's head, so near, was pulled out of shape against the far fields, a
  second head beside the first, worst at the end of the shot. Its depth is not shown (`par=0`).
- **The walks from 60.86 (the spring page, the road to the bus)** were a puppet on the older
  gait of `bc/`. They are the same drawings' pieces on the walk of the film's end now
  (`actor.Stroll` on `bo/gait.py`): each foot put down on the beat and staying, the hips in an
  arc over it, each arm against the leg of its own side.

Then (2026-12-08, the same day) the school years and the first chorus (`bo/school.py`,
`bo/senior.py`, `bo/exam.py`, `bo/leaving.py`, `bo/campus.py`, `bo/film.py`; drawings in
`bx/art/spec/p17_first.json`). The owner: why is the first line that calls on fate (LRC 30) a
game of basketball; the pictures of the early acts change too often, the eye swims; the train
at the first "no goodbye" (LRC 34) is good but the way he moves in it is very odd; and the walk
in at the university gate with the suitcase is stiff, perhaps because the arm does not swing.

- **Fewer pictures between 77 and 120 s.** Twenty-one shots in the 49 s from 71.45 became
  fifteen (2.4 s each on average, now 3.3): the classroom after the gate, the two boys on their
  bunks, the morning run, the glance back and the examination's clock are gone, and the shot
  before each runs on in its place (the gate all of LRC 25, the dormitory all of LRC 26, the
  morning reading to 91.97, the child on the road all of LRC 32, the examination hall two bars).
  No shot of this stretch was made anew for it but one. Every join after them keeps the manner
  it had (`film.PLACES`: a join's manner came from its shot's number in the film).
- **Fate is a list (96.12, LRC 30).** `ranks`: the corridor at dusk, the examination ranking
  pasted along the wall, sheet after sheet of names taller than he is (`rank_bg`; the rows on
  the sheets are ours, laid after the painting: its brush eats marks so small). Everyone has
  gone. He comes to it alone, seen from behind, looks up, runs his finger down a sheet until it
  stops at his own name, lays his hand flat there, bows his head to the wall, and straightens
  with his fist closed (`rank_him16`). The camera does not move. The basketball is gone.
- **He turns to the window (131.97; and in the tunnel, 140.86).** He was drawn from the side,
  bolt upright, facing along the carriage, and "touched the glass" by holding a flat hand up
  before his face, where no window was. `seat_window16`: seen from behind his shoulder, turned
  to the glass. He sits slumped, looking out; sees the child; leans to the window and lays his
  palm on it (133.85); his head follows the child back along the glass as far as it can; the
  child gone, his fingers close, the hand slides down, he sits with his head bowed. In the
  tunnel the same drawings: he looks up at the face in the black glass, lays his hand on it on
  the bar 143.08, and at 144.19 it comes away and his head goes down.
- **His free arm swings at the university gate (147.53).** Codex drew the arm of `wg_him` again
  (back toward us as its own leg goes forward, forward and half hidden as it goes back). The
  second sheet, whose drawings were laid between those of the first, is left out: its arm was
  not quite the first's, and two arms in turn, a frame each, would flutter; the walk is sixteen
  drawings on twos.

- **The night's study, and the child at the window (100.36 to 109.75; LRC 31, LRC 32).** The
  owner, of what followed the ranking (the two bicycles racing home at sunset, the child waving
  from the road behind): does it mean anything? It meant that he rides on and the child is left;
  but a glad race straight after the ranking says nothing of a line that calls on fate again,
  and the child was a wave in passing. One shot now, in one room (`nightstudy`): the evening's
  study, the whole class under the tube lights, a tower of books on every desk (the classroom
  that was taken out after the gate); on the bar 102.53, painted over it, hours later: the
  others gone, the lights at the back out, the clock at half past eleven, and he alone still
  writing (`sch_study_alone`, codex's edit of the first picture). The words that ask to be
  looked at are sung twice (the voice at 106.5 to 108.5 and at 115.0 to 117.0, measured on the
  recording), and each time it is he who asks: he stops writing, sits up and looks up, above
  the blackboard, the way one looks up to what the lines before call supreme; then he bends to
  the page again. The first time alone in the night's classroom (106.32 to 109.2); the second in
  the examination hall, in the last paper, one lifted head among all the bowed ones (115.25 to
  117.7). He is a strip of twelve drawings of his own in both (`night_asks12`, `hall_asks12`:
  writing, stopping, sitting up, the head tipping back, and down again), on studies that have
  his place empty (`stage.emptied`: codex's picture without him, laid on the first by an affine
  fit and only his place taken from it). For one round the looking up was a second whole
  picture laid over the first stroke by stroke; codex had him larger and further right in it,
  and while the strokes were laid there were two of him (the owner: the new drawings left a
  ghost). A figure that changes its pose is drawn as a figure, never painted over itself. (For one round the child
  stood waving outside the night window at the first of them: the owner: not the child's wave,
  he has only just been seen; and the last paper is where the words should be answered.) The
  next picture after the night is that room's blackboard, counting the days. From 71.45 to 120.86 there are thirteen shots now
  (3.8 s each on average). (Both looks up were made again on 2026-12-09, seen from the front
  and above: below.)

Against the approved clips the whole differs only where these are (78.0 to 92.3, 95.9 to 110.0,
114.3 to 118.9, 132.1 to 137.4, 141.1 to 146.8, and the walker at the gate).

Then the album itself (2026-12-08; `bo/opening.py`, `bo/ending.py`; `book2_*` in
`bx/art/spec/p7_book.json`). The owner: the first picture, cold and growing warm, is a poor
effect and not impressionist; the song's name at the beginning and the end must not stand with
the singer's alone, there are those who wrote its words, its tune and its arrangement; and the
album as a thing is not impressionist enough nor finely enough made: design it from the song.

- **The first picture is painted on, not warmed up.** When the cover is lifted it is there as a
  painter's first lay-in: the whole dawn in a few broad, loose strokes of its own warm colours
  (the painting's first layer, kept). As the camera comes down to it (4.0 to 9.2) the painter
  goes on: five more layers of smaller strokes are laid across it, each finding more of the
  place, until it is the frame the film goes on from.
- **Who made the song.** Stamped in the cover's cloth in dull gold, small, under the song's
  name and the singer's: who wrote the words, the tune and the arrangement, read from the
  head of the recording's own lyric file when the film is made (`opening._credits`), as every
  word of that file is. The same cover closes the film; the hand that shuts it comes to lie
  under the names.
- **The album is a made thing, of this song's country.** New studies of its three leaves: a
  cover of plain faded indigo-green linen, a red silk ribbon (the hat band's red) between its
  pages, and nothing on it but what is stamped in dull gold: the song's name, a short rule, the
  singer, and small near the lower edge the three who wrote it (`book3_cover`; a first cover
  with an oil sketch set into it, a paper label, a gold line and leather corners was, the
  owner said, ugly and too much: make it simple); an endpaper block-printed with ears of rice
  and dragonflies; a deckled cream page. The desk's brush, right for wood and a hat,
  ate all of that: the leaves are painted again with a brush a third as broad
  (`opening.desk`). The pictures on its pages are held by four paper corners
  (`opening.mounted`), at the beginning and at the end.

Then (2026-12-09) what the handoff of the day before left open, and two things the owner named
while it was being done (`bo/opening.py`, `bo/ending.py`, `bo/village.py`, `bo/layers.py`,
`bo/leaving.py`, `bo/senior.py`, `bo/exam.py`, `bo/film.py`; drawings in
`bx/art/spec/p18_asks.json`).

- **The cover is a book again.** The owner: a cover should look like a book's cover; the first
  one (cloth and one paper label) was good and is the base. And, of a first still of it with
  the names in dark type on the cloth: these too must be taken in comfortably, in such colours
  they can hardly be made out; make several, measure them, and choose the best. Eleven covers
  were made on the first cover's study (`book_cover`), and every line of each was measured on
  the frame at the film's own size: how tall a character is on the 1920 screen, and its contrast
  against the ground it lies on. Names in dark type on the cloth: 1.5:1. In cream on the cloth:
  2.4:1 at 12 px. In dark ink on the paper label: 3.5 to 4.4:1. Chosen: nothing is written on
  the cloth. The study's own label is made larger about its middle (0.58 by 0.43 of the cover;
  it was 0.40 by 0.28) and its paper a little paler, and all three lines are printed on it in
  one warm near-black, in a heavy Songti: the song's name (43 px tall, 6.9:1), the singer
  (18 px, 5.1:1) and, in one line, who wrote the words, the tune and the arrangement (15 px,
  4.4:1; what each did a little lighter than who did it; a longer list is set smaller, never
  past the label's border) (`opening._study`, `_name`). No rule, no gold, no picture set in, no
  corners. The endpaper, the deckled page, the leaves' finer brush and the paper corners of the
  mounted pictures stay. The candidates are in `bo/_review/cover_candidates*.jpg`.
- **The hand that shuts the album lies on it again**, where it lay in the approved `seg6p`
  (measured on that clip: its fingertips at 1469, 831 of the desk), under the label and clear
  of it. It draws back toward him as soon as it lets the cover go, so that when the cover has
  come down the hand is already below the label: with the larger label a straight way to its
  rest lay over the names for a third of a second (`ending.LIES`, `_left_hand`).
- **The tyres of the bus he takes to town (63.08 to 68.45).** The owner: their lower halves are
  torn away. The bus at the roadside is a card cut from its study by depth; a dark tyre on dark
  ground cannot be told from the ground by depth, and the card ended in a ragged flat line a
  third of the way up each wheel. Its two tyres are given to it whole
  (`village.ROAD_WHEELS`, `layers.Cut.plus`); the card now stands at the depth of the ground
  under them. The bus going down the valley (68.45: codex's ten drawings) was looked at at
  full size: its wheels are whole. (So, I wrote, were the station's: they were not; see the
  owner's review below.)
- **The winter bus (46.45 to 51.4)** keeps the lower, wider framing of the pass before (its
  tyres stand on the ground in the picture and the family is seen to their feet: no leg is cut
  by the frame's edge), and what that framing showed is mended. The long side that wipes the
  frame had been laid from stretches each with a wheel and a sliver of window, and the nearest
  of their joins stood in the frame while the bus waited. It is now the study's own bus from
  its rear wheel's middle on, and behind it one stretch of its side (one window) laid again and
  again, every other one turned over: each join is a picture meeting its own mirror, so nothing
  steps, every window is whole, the wheel the study cut is whole, and there are wheels only
  where a coach has axles (`village._leaving_space`). The hard upright edge in the wall left of
  the family, where the second study ends behind the bus, is drawn out sideways over a broad
  band (`layers.apart_of`, `behind`).
- **The two looks up (106.40 to 109.75, and 114.19 to 118.64; LRC 32).** The owner: they could
  have more tension, and go better with the music and the story. Both times he was seen from
  behind, far off, and tipped his head back a little: there was no face in it, and nothing at
  stake. The words are two calls on two beats, the second one held (measured on the recording:
  106.42 and 106.97; 115.31 and 115.86). Both times we now see what he looks up at, looking down
  at him: the room from high on its front wall, above the blackboard (`ask_night`, `ask_hall`:
  codex's pictures of the same two rooms from their other end).
  (What he does in each was made again on 2026-12-10, below: he no longer calls out.)
  - The night: on the first call a cut, from behind him to his face, near, coming up
    (`nightask`, `film.MADE`: the one hard cut before the film's end); on the second his mouth
    opens with it, and the camera draws back and up through the held note until he is one small
    lit figure among the rows of empty desks and their towers of books. Nothing answers. His
    mouth shuts, he waits, his eyes fall, he bends to the page; then the blackboard, counting
    the days.
  - The hall: the whole hall from its first frame, every head bowed, the teacher who keeps
    watch at the back, and on the blackboard behind her the last paper's name and its hours
    (ours: `exam.hall_motif`). On the first call his face comes up, one among them all; on the
    second his mouth opens and the camera comes down to him, all the way, through the held
    note; he shuts his mouth, sets his jaw, and writes on until the bell.
  - How he is made. A desk drawn anew with him, as a strip of its own, never had the size or
    the slope of the desks beside it (three sets were drawn, and are not used). So he with his
    desk is cut out of the picture itself (`ask_night_unit`, `ask_hall_unit`); codex changes
    only his head, his shoulders and his hands on copies of that cutout (`ask_*_k1` to `k3`: a
    strip with `keys` and `change`); and the twelve drawings of each room are put together from
    the cutout and the copies (`ask_night_act`, `ask_hall_act`: kind `changed`,
    `bx/strips.py`): each copy is laid on the cutout by its desk's front and legs, brought to
    its tone, and taken only inside an outline round what moves; outside it every drawing is
    the cutout itself. Measured on the render: when a drawing changes, nothing of his desk
    moves (0.02 levels; laid whole, each copy's desk stepped by 7 to 10). The drawings are kept
    half as large again as the picture and the two canvases are 3000 px wide, for the camera
    comes close: painted at the picture's size, his face lost its glasses to the brush. Neither
    camera ever quite stops (a camera that stops dead on a painted room leaves a dead frame).
  - From 71.45 to 120.86 there are fourteen shots now (3.5 s each on average).
- **The station (127.53 to 131.97).** The owner: his waving at the train's window, and his
  grandmother beneath it, do not move naturally. He was one drawing whose forearm ticked from
  side to side at one pace; she was sixteen drawings in a loop, three frames each: the same
  great stretch up onto her toes every second and a half. He now waves with his whole arm
  (`dabs.Rig` on one drawing of him with his arm up: the upper arm from the shoulder, the
  forearm and the hand each a little late, his head leaning with it), a wave to a beat, no two
  quite alike, and he leans further out of the window toward her as the train takes him away.
  She waves as an old woman does (`dabs.Swing` on the one drawing of `gma_rest16` in which she
  stands on her heels): her hand up beside her face, the forearm going from side to side, a
  third of a beat after his, she leaning after the train. When its last carriage has passed
  her the wave grows small and stops, her hand still up (130.3); then the arm comes down, her
  hand to her chest (130.85: the rest of `gma_rest16`). `gma_wave16b` is no longer played.

Rendered whole again as `output/buchongfeng-mv-v12-check-1209.mp4` (placeholder lines; the
render the owner had watched, `buchongfeng-mv-v12-check.mp4`, is left as it was). On that file:
10125 frames, 5:37.50, 1920x1080, 30 fps, the recording from zero; `bo.check`: 56 jumps, all
meant, the two repeated frames at 217.50 as before, no still stretch of 2 s, and no hold of a
third of a second in any shot of this pass; sound lag 0.00 ms at 20, 150 and 300 s; 20 frames
made twice in fresh processes the same; no shot looks past its canvas. Beside the approved
clips (`python -m bo.check FILE --approved`, new: every frame of the film beside the clip
approved for it, 480 px wide, the stretches listed where the picture band differs by more than
2 levels on average) it differs in these stretches, and each is one the owner asked for:
0.30 to 8.97 (the album opened: its cover, its first picture painted on), 46.47 to 51.30 (the
winter bus), 63.07 to 68.93 (the road: the walk, the bus's tyres), 78.03 to 92.37 and 95.87 to
110.03 (the pass of 2026-12-08; the night's look up), 114.03 to 118.90 (the hall), 127.67 to
130.03 (the station), 131.97 to 137.47 and 141.03 to 146.93 (the train's window and the tunnel,
2026-12-08), 326.57 to 335.27 (the album shut). One frame at 120.87 differs by 5 levels: it
does so in the render of 2026-12-08 too (to the bit the same frame as now), at the join into
the sky. Not done on this file: loudness was not measured again (the sound's path is
unchanged), the new cutouts were not put through `bx/who.py --holes` (its environment was not
set up in this session), and nobody has watched it at speed.

Then the owner's review of that render, the same day: three faults, and of the third, that it
shows most where the camera has come close (`bo/school.py`, `bo/lastyear.py`, `bo/exam.py`,
`bo/senior.py`, `bo/acting.py`, `bo/paint.py`, `bo/tableau.py`, `bo/film.py`, `bx/strips.py`).

- **The station's bus (71.45 to 74.19): its tyres are still not whole.** They were not: I had
  looked at the frame and called them whole, and each ended in a flat line a little above the
  ground, as the roadside bus's had (the same cause: a card cut from the study by depth loses
  a dark tyre's foot to the dark ground). The station is one piece now (`flat=True`): the bus
  is painted with the ground it stands on, as the study has it.
- **The library (191.40 to 195.02): his hair is cut out wrongly.** Three things, each found
  only at full size, one behind the other. He is the first study's figure laid on the later
  studies (codex drew him a little differently in each: he must not change while the room
  empties). (1) He was laid inside a hand-made outline, which brought pieces of his
  neighbours and the first study's paler ground with him: he is now his own shape, the
  study's matte (`bx/matte.py`; `lastyear._figure`), parted from the neighbours who touch him
  (`OTHERS`). (2) The later study's own figure of him was filled in only where ours would not
  cover it, so the filling began at that figure's own hair and left a brown haze beside ours,
  which the brush painted as grey lobes on his hair: that figure is now filled whole from the
  room round it, then ours is laid (`lastyear._lib`). (3) The matte takes the lamp on his desk
  with him, and filled with him its shade got a hole: the lamp is the room's (`LAMP`).
- **The hall's look up (114.19 to 118.64), and the night's: his colours, his action and the
  manner he is painted in are not the room's.** He was a strip played over the canvas: painted
  apart with a finer brush than the room's (his drawings are kept half as large again), in a
  model sheet's white shirt among lilac ones, and whiter still where his chest comes up.
  Close, the room is broad dabs and he was a fine drawing on top of it.
  - He is in the canvas now. Each of his twelve drawings is set into the room's motif where it
    was cut from (`acting.acted`), and the twelve are states of one canvas (`Tab.exact`,
    `paint.chain`): the room's own brush paints him, at its own dab and along its own sweep,
    and from one drawing to the next only what differs is painted again (every px that
    differs: his pen as much as his head). No dab of a later state leaves what changed
    (`paint`, `held`): a broad dab begun at the edge lay half outside it, where nothing finer
    came to cover it, and over twelve states pale blobs gathered round his head.
  - A face painted at that size has no eyes. The small dark marks of his face (eyes, brows,
    mouth, the rims of his glasses) are laid over the paint from the drawing that stands, as a
    painter finishes a face with a fine brush (`acting.finished`).
  - His colours (`bx/strips.py`, `changed`). One linear rule takes codex's colours to the
    frame's (fitted on the copy that keeps the cutout's pose, px for px); the light that lies
    on him is read only off what is light enough to show it (his hair gave a chest that came
    up in its place the hair's share of light); and each drawing's cloth, as it stands in the
    frame's colours, is brought to the first drawing's, all of the one to all of the other.
    Measured on the hall's motifs, his shirt against itself bent over the desk (OKLab L and
    a): the call was 0.865 and 0.022 against 0.813 and 0.034; it is 0.84 and 0.030, and the
    drawings on either side of it within 0.01 of the first.
  - `hall` is no longer among the shots that show one state (`film.ONLY`).

The other vehicles of the film were looked at as crops at full size for the first fault (the
winter bus, the roadside and valley buses, the scooter in the street, the taxi, the minibus of
the run home): their wheels are whole. No other shot lays one study's figure on another study
inside a hand-made outline. Rendered whole as `output/buchongfeng-mv-v12-check-1209b.mp4`
(placeholder lines; the two renders before it are left as they were). On that file: 10125
frames, 5:37.50, the recording from zero; `bo.check`: 56 jumps, all meant, the two repeated
frames at 217.50 as before, no still stretch of 2 s, no hold of a third of a second in the
shots of this round; sound lag 0.00 ms at 20, 150 and 300 s; 20 frames made twice in fresh
processes the same; no shot looks past its canvas. Beside the approved clips it differs in the
stretches listed above and in two more, both asked for: 71.27 to 74.57 (the station) and
192.93 to 195.37 (the library; listed in two pieces). Every frame of the two looks up was read
back from the file (105.6 to 109.9 and 114.0 to 118.8, laid out frame by frame): the drawings
follow one another without a blob or a stray dab, and the marks of his face change with the
drawing they belong to. Before and after, from the two files: `bo/_review/station_bus_1209b.jpg`,
`library_1209b.jpg`, `asks_hall_1209b.jpg`, `asks_night_1209b.jpg`. Not done on this file:
loudness, `bx/who.py --holes`, watching at speed.

Then (2026-12-10) the owner's review of that render: in both looks up his colour still goes
white all at once (the manner holds; the colour must not change oddly); the two scenes must
not be the very same look up; and, of what I made next (a call in the hall, a hand put up at
night): what normal person calls out in an examination hall, or lifts his face and puts his
hand up at evening study? (`bx/strips.py`, `bx/art/spec/p18_asks.json`, `bo/exam.py`,
`bo/senior.py`.)

- **His colour.** Measured drawing by drawing on the motifs: codex does not keep its palette
  from sheet to sheet. On the sheet where his head comes up his hair was a lighter, redder
  brown, his shirt whiter and his face paler than on the sheet where he writes; I had held
  only the shirt, and by a measure that changed with how much of it a pose showed. Now
  (`strips.changed`, `_kinds`, `_tone`): what he is made of is told by colour in codex's
  drawing (hair: warm and darker than the room's `dark`; skin: lighter, strongly coloured and
  redder than wood; cloth: lighter and all but grey; the jacket's dark blue), the desk's top
  apart (`desk`: its paper is no cloth, and of its strong colours only the reddest are his
  hands); and each kind, in the frame's colours and light, is held to the colour that kind
  has in the cutout itself, in every drawing (skin read where the light is on it: a face in
  the shade of his own head and hands under the lamp are one skin). The light that is laid
  over him is read broadly and only as much as there is of it: read closely, the shadow his
  bent head threw on his forehead stayed where it was, and a face that came up was a dark
  face. Measured on the motifs, the twelve drawings of each room against one another (OKLab
  L, the widest gap): the hall's shirt 0.006, hair 0.010, skin 0.008; the night's jacket
  front 0.020 (before: the hall's shirt 0.052 apart, the night's jacket front 0.055, the
  night's hair 0.055 lighter on the sheet where his head is up).
- **Two acts, and both what such a boy would do.** The words are a call; I had him call, twice
  the same. Then, told they must differ, I had him put a hand up at night, as a pupil does to
  be seen: mime, both. Now the call is the song's and he does what he would do.
  - The hall (114.19 to 118.64): nobody in an examination makes a sound. He stops, looks up
    over his paper, still leaned on his desk, his mouth shut (the first call, 115.31); draws
    one deep breath and holds it (the second, 115.86: the camera comes down to him); lets it
    go, sets his jaw, and writes on. `ask_hall_k2`, `k3` drawn again (their earlier sheets,
    which showed the call, are no longer their reference).
  - The night (106.40 to 109.75): a pupil worn out by hours of it. He has laid the pen down
    and sits up (the first call, 106.42: the cut to his face, which falls on that drawing:
    begun a drawing earlier, the pen was in his hand for two frames and then lay on the
    book); leans back in his chair, his head
    tipped back, looks up at the lamp and lets a long breath go (the second, 106.97); his
    eyes close while the camera draws back; he opens them, comes forward, takes the pen, and
    bends to the page. `ask_night_r2`, `r3` (new; `ask_night_k2`, `k3` are marked unused).
    His cutout is cut with room above it now (`ask_night_unit`: its box began at his hair's
    tuft, and a head that leans back goes up the picture), the outline round what moves
    reaches up there, and the near frame leaves that room over his head.
  - They differ in everything but the look itself: the hall is quick and held in (the body
    never leaves the desk, the breath is held, a sixth of a second from the pen stopping to
    his eyes on us); the night is slow and let go (the pen is put down, the back meets the
    chair, the eyes close).

Rendered whole as `output/buchongfeng-mv-v12-check-1210.mp4` (placeholder lines; the renders
before it are left as they were). On that file: 10125 frames, 5:37.50, the recording from
zero; `bo.check`: 56 jumps, all meant, the two repeated frames at 217.50 as before, no still
stretch of 2 s, no hold of a third of a second in the two shots; sound lag 0.00 ms at 20, 150
and 300 s; 20 frames made twice in fresh processes the same; no shot looks past its canvas. Beside the approved clips it differs in the same fourteen stretches
as the render before it and in no other. Every frame of the two looks up was read back from
the file (105.6 to 109.9 and 114.0 to 118.8, laid out frame by frame): no drawing is paler
than the one before it, no blob, no stray dab. Before and after, from the last two files:
`bo/_review/asks_hall_1210.jpg`, `asks_night_1210.jpg`. Not done on this file: loudness,
`bx/who.py --holes`, watching at speed.

Then, the same day, three faults the owner found elsewhere in that render, each in a segment
approved before (`bo/village.py`, `bo/campus.py`, `bo/dabs.py`, `bo/meeting.py`). All three
are one fault: a figure in two pieces that do not move as one.

- **The grandmother at the gate (63.08 to 68.45): her legs are hidden.** The road is taken
  apart by depth, and what stands up from the land becomes a card. Of her, the house's card
  took the head and the jacket; her trousers and shoes, close to the ground, stayed in the
  back, which moves otherwise as the camera goes along: her legs slid out from under her and
  the card's lower edge lay across them. Her trousers and her shoes are given to the card
  whatever the depth says (`village.GATE_LEGS`, `layers.Cut.plus`, as the bus's tyres were);
  the card then stands at the depth of the ground under her feet.
- **The canteen (154.19 to 157.53): the heads look torn as they shake.** Each head was cut
  out along an outline and turned as a piece about its neck (`dabs.Rig`); the outlines ran
  through the hair (the middle one left all the tufts at the left of his head on his
  shoulders), so what stayed stood still and the head came away from it. Nothing is cut any
  more: `dabs.Bend` (new) bends the one drawing over a mesh; what lies well inside a part's
  outline turns with it whole, what lies outside stays, and across the outline one goes over
  into the other. The three outlines now go round all of each head with its hair, over the
  bare ground, and cross the figure only at the neck (the small one's at the hand under his
  chin). Seen at three times the film's angles as well: nothing opens.
- **The boy below the office window (251.90 to 259.05): his hat is doubled and out of
  place.** The plate under him (`mid_empty`: the office emptied of the man) still had the
  boy painted on it as he stands before he looks up; from 251.90 the drawing in which he
  looks up lay over that boy, and the first one's hat brim stood out beside the second
  one's face. He is taken out of the plate, the rails and the wet deck carried across behind
  him (`meeting.office_motif`); only his drawings stand there.

Looked for elsewhere: every cut-out figure of the film against the plate it is laid on (a
script over `bx/art/spec`: is the figure still on the plate?): only this boy was; the
people in the train's doorway come near by the measure, and are a whole doorway laid over a
doorway. The other shots taken apart by depth with people in their studies (the kite, the
grass, the winter bus, the two who stay) were looked at as frames: nobody is split. The
other figures moved by `dabs.Rig` were looked at (the riders' heads: their outlines go round
the whole head; the lean on the bench; the wavers, whose pieces overlap by design).

Rendered whole as `output/buchongfeng-mv-v12-check-1210b.mp4` (placeholder lines; the renders
before it are left as they were). On that file: 10125 frames, 5:37.50, the recording from
zero; `bo.check`: 56 jumps, all meant, the two repeated frames at 217.50 as before, no still
stretch of 2 s; sound lag 0.00 ms at 20, 150 and 300 s; 20 frames made twice in fresh
processes the same; no shot looks past its canvas. Beside the approved clips it differs in
the fourteen stretches of the render before it and in one more, asked for: 247.67 to 259.43
(the office: its plate is painted again without the boy; by up to 7.9 levels). The canteen is
not listed (what changed in it is under the measure's 2 levels). One hold the check lists has
grown: 252.23, from 0.57 s to 0.80 s (the office with its camera at rest between two moves:
rain and the city's lights go on in it). Read back from the file, laid out frame by frame:
the road (63.2 to 68.4, five frames a second: her legs are under her in every one), the
canteen (154.3 to 157.5: no head opens), the office (251.7 to 259: one hat). Before and
after, from the last two files: `bo/_review/gate_legs_1210b.jpg`, `canteen_heads_1210b.jpg`,
`office_boy_1210b.jpg`. Not done on this file: loudness, `bx/who.py --holes`, watching at
speed.

The owner, 2026-12-10, of that file: perfect now. The film is approved whole; the tree is
committed, and the owner's render with the real lines is next.

The owner's render, with the real lines, is the one command under "Commands"; it is checked and
archived (AGENTS.md › Assets and storage) when it exists.

## Segment 4: the university (147.53 to 216.42 s)

| Time | Shot | Module | What | What moves |
| --- | --- | --- | --- | --- |
| 147.53 | gate | `campus.py` | moving-in day: our banner over the gate, families carrying things in; he walks in alone with his suitcase | walkers from pose guides, 32 drawings a cycle |
| 151.97 | room | `campus.py` | he stands in the door; the roommates wave | forearms (`Swing`), dapples of sun |
| 154.19 | canteen | `campus.py` | their first dinner, our sign 第一食堂 | heads laugh on the beat (`Rig`), the tall one's hand, steam |
| 157.53 | training | `campus.py` | the military training's evening singing | 33 students, 20 different clappers on the beat; the instructor's arm |
| 160.86 | riders | `campus.py` | LRC 37: the three ride under the ginkgos | legs pedal by two-bone IK over codex's drawings without legs (`Friend`) |
| 167.53 | game | `nights.py` | LRC 38: League of Legends; the win on the hit at 168.36 | the grey-blue victory emblem, VICTORY written over the paint |
| 169.75 | call | `nights.py` | his grandmother calls; he turns the call away | buzz on each beat; the press on the hit at 171.41 |
| 171.97 | lake | `nights.py` | LRC 39: her head comes to rest on his shoulder, settled on the bar at 174.19 | `Rig` (her body and head, his head); their reflection |
| 175.85 | water | `nights.py` | from them down to their reflection; the boy he was is in the water | in on the hit, held to 180.86; his light swells on the hits; the first raindrops from LRC 40 |
| 180.86 | rain | `lastyear.py` | LRC 42: under the trees in the rain | walkers from pose guides |
| 186.96 | fair | `lastyear.py` | LRC 43: the job fair, our banner and booths | |
| 191.40 | library | `lastyear.py` | LRC 44: night in the library; then midnight (195.02) | the clock's hands |
| 196.97 | washroom | `lastyear.py` | LRC 45 | |
| 198.64 | ceremony | `farewell.py` | graduation, our banner; the tassel turned | |
| 203.08 | caps | `farewell.py` | the whole class throws its caps | |
| 206.42 | photo | `farewell.py` | the class photograph, its flash on the beat at 208.64 | |
| 209.75 | parting | `farewell.py` | the taxi takes a friend; he waves after it with the near hand | the car's wheels, his forearm (`Swing`) |
| 212.53 | escalator | `farewell.py` | down into the subway with his suitcase | the escalator's descent |

What each review asked, and what answered it:

1. Content hollow, walks on one foot, eyes that come and go, unreal dorm life, heads cut, a
   graduation of three: words in the pictures, red-shoe walks, fine faces, gaming instead of a
   meal, the whole class.
2. Walks still stuttering, the stairs unchanged, flicker, the bench's lean, the wave's direction,
   an unclear child: pose guides, tone-matched joins, the escalator, the `Rig` lean, the near
   hand, the training instead of the child.
3. A face in the instructor's hand, pedalling like a skipping disc, 王者荣耀 instead of LoL, the
   water's child removed: the instructor isolated by codex, freewheeling (rejected next), LoL's
   PC look, the water back.
4. LoL's victory is grey and blue with VICTORY, the earlier lean and water were better, the crowd
   cloned: the grey-blue emblem, the second cut's water restored with time from the room, twenty
   clappers.
5. The reflection longer and on the music, legs that never stop: the reflection from the hit at
   175.85 to 180.86 in place of the chalk drawing; the IK riders.
6. "做的很好了"; the room and the training long: the canteen between them, every cut on the beat.

## Segment 5: the city (216.42 to 278.08 s)

Third version, 2026-12-05. The first (twenty shots over version 7's pictures, their people cut out
and breathing) was turned down: the squeeze into the train only cut to, a head and a hat cut off,
the hand on the glass out of proportion, a call that did not look like a call, a toast whose arm
split, a boy bobbing under a lamp in a halo, too many cuts at the end, nobody moved by it. Its
towers were the owner's favourite of the city and stay exactly as they were. The second was
designed with codex as co-director (its answer gave the takes, the acting beat by beat and the
drawings each action needs) on the owner's rule: **where an animation can carry a change, the
scene does not change**. Its review (the same day) asked for three things:

1. The view from inside the carriage, out of its windows at a world that keeps moving and changing
   (version 1 had it, with the tunnel's lamps), must be in the first take.
2. LRC 48 (226.11: he watches the one he was go, and they will not meet again) was shown by a
   call home and a happy toast: neither belongs to that line. Both are gone.
3. The footbridge: the acting is right, but a strange colour stayed round the figures, and it
   could be finer. (Version 2 painted each drawing over the one before, on the place itself, only
   where the drawings differed; the cutouts, made by the difference to the empty place, also took
   in what codex had redrawn round the figures. Both left colour round them.)

| Time | Take | Module | What | How it moves |
| --- | --- | --- | --- | --- |
| 216.42 | platform | `commute.py` | the train comes in and stops with its last door in front of us; the commuters squeeze in; he backs in, is stopped by a tote bag, gets his second foot in, turns; the doors close; through the pane he sees the boy and puts his hand to the glass | layers on the empty platform: the car (slides, smeared by its speed), its leaves (panes are glass), 9 boarding drawings, 4 inside, the boy's 2; the camera comes nearer as the doors close and goes a little way with the train as it starts |
| 223.08 | carriage | `commute.py` | on the bar the train starts; a dark column of the platform passes close to the lens (the `post` join) and we are inside, among the passengers. Through the door's two windows the platform slides away with the boy on it: he follows the man with his eyes, the train's wind lifts his brim and he holds it; at 226.11 the door's post takes him. A pier; the tunnel, its lamps rushing past; in the black glass the man's own face; his hand slides down the glass and comes to rest on his bag. At 229.75 the train comes out on a viaduct: roofs, a lit room, masts going by; at 231.97, below the line, the footbridge under its lamp and on it, small, the boy; gone | the empty carriage (`tw_empty`) painted once; in its windows (their outline, less the woman whose head covers the right one) code lays the outside at the train's speed: the platform (`tw_plat`) and the boy's 4 drawings, the pier, the tunnel's wall and lamps, the city (`tw_mid`, `tw_bridge`, laid end to end, melting into each other), the parapet and its masts; his face in the glass (`tw_refl`, only the face); his 11 drawings over all; the camera rocks with the carriage and comes slowly nearer |
| 234.19 | overtime | `commute.py` | his lit window from outside; he types in bursts and reads; painted in from his hands | 12 states (5 drawings); the camera draws back into the towers |
| 236.42 | towers | `city.py` | unchanged | |
| 247.53 | office | `meeting.py` | he types, stops, looks to the window; far below, the boy turns his face up (251.90, LRC 53); he rises, leans to the glass, goes | the empty office painted once; his 10 drawings (cut by their mattes) and the boy's 2 painted apart and laid on it; the camera to the window and on, slowly, down to the boy |
| 259.05 | landing | `meeting.py` | the footbridge after rain: he comes too fast and the boy draws back; he stops, almost speaks, kneels; the boy comes the last half step and gives him the hat (both hold it from 270.56, LRC 56); his thumb smooths the brim as the boy's did on the platform; the boy smiles; he rises; a gust; the boy turns to the stairs | the empty landing painted once (the rail's bright edge broken behind the hand-over); the pair's 27 drawings, cut by their mattes and painted apart with finer dabs; in the wet deck their reflections (each drawing turned over about its feet, darker, bluer, moved by the water, gone within a third of its height) and the dark where a sandal, a shoe or a knee meets it; rain, rings, a ring where his knee comes down, drops off the rail; the camera at the boy's eye height, rising a little with the man when he stands |

The third review (same day): trousers that melt into the train (his dark trousers into the dark
crowd in the doorway as he backs in; the dabs of the platform's figures and train were sized for
figures 600 to 860 px tall, so their edges went), and heads with a piece missing: in the carriage
(passengers cut by the picture's edges, and his own hair cut by the outline that kept his cutout
from the others) and after it (overtime, the office as he rises, the landing when he stands).
Answered in the fourth version:

- the platform's strips painted with dabs sized for 300 to 420 px, and the lit carriage's light
  laid over the crowd inside the doorway, so his legs read against it;
- the carriage drawn again by codex with every passenger whole and well inside the picture, his
  trousers dark against the light door, the camera on the whole carriage (it rocks, it does not
  come nearer: nearer, the edges would cut heads); three windows (the side window too);
- every framing checked against the drawings' heads: overtime near enough for his hands and his
  whole head; the office high enough for his head at the window, back to the whole office before
  he rises; the landing carried on 190 px to the right, so that when he stands the camera draws
  back and holds his head and both their feet;
- the office alive in its holds: rain beyond the glass, the city's lights.

The fourth review (same day) pointed at two frames: the boy on the platform, his dark shorts
gone into the dark track bed behind him (his legs seemed to start below his shirt), and on the
landing's last second pale strokes over both their heads (the next segment's first picture, painted
in from 0.36 s before 278.08). Answered in the fifth version: the track's bed on the platform's
picture is lit as the station's lights light it (a warm grey, `commute._platform_place`), and the
last chorus is painted in from its hit at 278.08, not before (`film.MADE["leap"]`; that join is
designed again with segment 6); the landing is carried on 260 px, so that standing he has room
above his head.

The fifth review was of the fourth file (the owner had the older one open), and it was right
about two things all the same: the doorway's light (fourth version) had washed the legs of
everyone in it grey, and the boy's shorts were still lost. The cause of the second was not the
background at all: his drawings had been cut by their difference to the empty platform, and his
dark shorts differ too little from the dark track behind them, so the cutout left them out and the
track showed where they should be; lighting the track only turned "the shorts" grey. Sixth
version: the boy cut by his matte (his shorts are in his drawing again), the far platform's edge
behind him a warm grey, the doorway's light taken out (its people keep their own darks).

What the owner asked, and what answered it (the second review):

1. The view from inside: the carriage take, one place for eleven seconds, the outside always
   moving (platform, pier, tunnel, viaduct, city) and changing with the train's speed; reached
   from the platform by something passing the lens, not a cut.
2. LRC 48: the line is the man watching the boy go: the platform sliding away with the boy on it,
   the post that takes him, his own face in the black glass, and once more, from the viaduct,
   the boy on the footbridge, which the train does not stop for (and where, at 251.94, the boy
   will look up at him).
3. No colour round the figures: the places are painted once, the figures cut by their mattes and
   painted apart; nothing of one drawing stays when the next comes. Finer: the figures' dabs sized
   for a figure 400 px tall, their reflections and contact in the wet deck, rain where it falls.

The owner approved the segment with the sixth file (2026-12-05) and pointed at one more head with
a piece missing: on the landing's last second the front of the boy's face was cut off by a
straight line. It was his cutout's box (`fb_act`, from x 330 of the picture): running for the
stairs, his face had gone past it. The same check over every cutout of the segment (does the
figure go on past the box, where the plate has nothing) found one more: as he rose in the office,
the top of his hair was cut by `mid_act`'s box (from y 40; his hair reaches y 7), and the camera
stood too low for it too. Both boxes now take the whole picture and the office's camera stands at
the picture's top while he is risen. Approved file: `buchongfeng-seg5g-212-278.mp4`.

Then (2026-12-06) the owner found a leg missing at the segment's start: of the commuter in the
grey jacket waiting at the door, the left leg and his briefcase were gone, and the train's door
showed through. The waiting people (`pl_board`) were cut by their difference to the picture
without them, where the packed doorway stands behind them: dark trousers on dark passengers
differ too little, and the cut dropped them; while the leaves were open the doorway behind
looked the same, but the train comes in and stands shut first. The matte could not help either:
it takes the passengers for people too, and it is unsure of heads in front of other heads.
They are now cut by who they are (`bx/who.py`: Segment Anything 2.1 prompted with a box round
each person and round what each carries; the matte held to those masks), and once the doors are
open the doorway is taken whole, everyone in it as painted (`whole`); the people inside after
the leaves close (`pl_in`) likewise. Run over every cutout of segments 5 and 6, the same model
(`bx/who.py --holes`) found what the eye had not: the small boy seen from the office had no
legs (his box ended at his shirt) and a pale face, the boy running for the stairs had his hair
cut flat by the outline drawn round him to keep the stair rails out (segment 6), and the man walking home had a
see-through far hand (segment 6). All are mended; nothing else in the two clips changed
(compared frame by frame). File: `buchongfeng-seg5h-212-278.mp4`.

## Segment 6: the end (278.08 to 337.49 s)

Arms in step; the birds and the words warm (2026-12-08, `seg6p`; `bo/walker.py`, `bo/gait.py`,
`bo/birds.py`, `bo/field.py`, `bo/lettering.py`). The owner on `seg6o`: why are the birds and the
words purple, is there no colour that suits better; and as he walks his swinging arms do not go
with his legs, which looks very odd: never out of step, and never an arm and a leg of one side
together.

- **The arms were driven by the thighs' angles**, each by the leg of the other side with its
  sign turned: an arm came forward with the leg of its own side, and since a thigh is forward of
  hanging most of a step both arms hung back and jerked when a leg swung. Now an arm is in step
  by the count of the footfalls (`walker._swing`, `Pose.beats`): furthest back as the heel of
  its own side comes down, furthest forward as the other heel does (24 degrees back, 18
  forward), the forearm a little late and bending as it comes forward. Read back from the file
  over four steps: at each heel strike the arm of that side is behind him.
- **The birds are a warm dark** (`birds.SHADE`, burnt umber): what anything is that stands
  before a sunrise. They had the far hills' violet, chosen to keep to the picture's colours: a
  cold colour for what the boy becomes, and no colour a bird against the sun has. The boy's own
  shadow, as the light grows behind him, is warm with them.
- **The sentence is in sepia** (`field.CAPTION_INK`): the brown of ink on an old photograph and
  of writing in an album, of the birds and of the path's earth; its dabs vary toward ochre and
  toward a deeper red-brown; lighter than the man. Against the hills' violet its contrast is about 3.5:1 (worked out from
  the two colours, not measured on the frame).

A walk without hitches; the man's face at the height; the sentence in a running hand
(2026-12-08, `seg6o`; `bo/gait.py`, `bo/ending.py`, `bo/lettering.py`; `fd_man` and `man_watch16`
in `bx/art/spec/p16_end.json`). The owner on `seg6n`: the walk is still not fluid; the height of
the end should strike harder and be felt more; and the words that appear want a colour and a
manner made for them.

- **The walk hitched at every step, and the numbers said where.** Sampled at 30 Hz, the knee of
  the leg that landed went from 4 to 16 degrees in one frame at every heel strike, and the leg
  that left was pulled straight (37 to 7 degrees) in the frames before its toes lifted: the hips
  were held low and only kept within each leg's reach, so the swinging leg was stretched out
  stiff before its heel was down. Now the hips go over each foot in an arc with the knee all but
  straight (8 degrees, 14 as it takes his weight), and from the middle of a step come down to
  where the next leg will take them up (`gait._arc`, `_over`, `_hip_y`); a swinging foot leaves
  the ground already going and lands still going forward as fast as the hips, so the leg reaches
  its furthest as the heel strikes; a foot is in the air 0.49 s of the 0.556 s beat. Measured
  over the whole walk: no knee changes by more than 11.5 degrees a frame (the swing itself),
  the stance knee by under 3; a planted foot still does not move.
- **The burst (308.08).** 44 birds instead of 19. Twelve of them come toward us on the hit: up
  and outward past the picture's edges, growing, one stroke of their wings, gone over our heads
  within 0.9 s; the rest rise in three waves and wheel toward the sun.
- **His face (309.75 to 314.19, two bars).** The film had never shown the man's face in the
  field. On the bar after the hit: the man from his thighs up, from where the boy stood
  (`fd_man`: the same paddies seen the other way, the low sun behind us and on him, the village
  he ran back through far behind him in the haze). Six of the flock go over him, their shadows
  across him (to 310.8). `man_watch16`: his face follows them up, astonished, his lips parted;
  his head comes down as they go into the light; his breath is caught (311.4); on the bar
  311.97 his hand is on his chest and his eyes are full; he bows his head and shuts them
  (312.65), lets the breath go, looks up, and at 313.9 there is the beginning of a smile. The
  light on him grows. Then a cut on the bar 314.19 to the field, where he is seen from behind,
  still looking there, and waves too late (`seg6n`). The paint-back join from the light to the
  field and the swelling sun are gone with the shot they belonged to.
- **The sentence** is written in a running hand (Xingkai: the hand of someone writing on a
  picture of their own; the heavy regular script still read as type), larger (64 px), in the
  far hills' own violet, deepened (sepia from `seg6p`, above): a colour of the picture, and
  lighter than the man, who is the frame's darkest shape. Its dabs are of more than one colour,
  as every stroke of the picture is, and the upper left edge of each
  stroke catches the low sun, as thick paint does. Same words, same time, one character a beat,
  same place.

He looks at the boy; a goodbye too late; the album shut (2026-12-07, `seg6n`; its join from
the light to the field was replaced by a cut in `seg6o`, above; `bo/field.py`,
`bo/ending.py`, `bo/walker.py`; drawings in `bx/art/spec/p16_end.json`). The owner on `seg6m`:
where the grown man looks is plainly wrong, and so are the wave's movement and its eyes; the walk
to the next page wants more in its movement and in how his bearing changes; at the end the album
should be shut; and details should be designed that carry the theme. What was wrong, as seen on
the file: the man stood with his back to us and his head toward the big tree while his arm went
out sideways to the boy on the left (a gesture with no look behind it), and after the light he
faced the tree again while the birds went into the sun on the left; the boy's wave was three
drawings looping three times in a second with a wide laughing mouth; the walking man's head and
trunk were one drawing from the first step to the last; and the film ended on the open album.
Nothing before 297.0 changes (the file agrees with `seg6l` to the bit up to 295.43; from there to
297.0 only the encoder's look-ahead differs, by 0.1 levels on average).

- **He looks where the boy is (297.0).** `man_reach16`, sixteen codex drawings that begin with
  the drawing he stands in (`fd_m7`): his head turns to the boy until we see his face from the
  side (three drawings on threes, from the first frame: the change of sheet lies in a movement);
  his empty hand goes out after him, furthest on the hit inside LRC 59 (297.85), his lips
  parted; it is held as the line ends; his fingers close on nothing (299.6), the arm comes down
  at the pace an arm falls (300.0 to 300.5), and he stands looking after him; at 302.0 his head
  sinks a little. Painted as the field's own drawings are (as large as drawn) and brought to
  their colours garment by garment (`walker.LOOKS["field"]`: hat, band, trousers, shoes, hair,
  shirt), laid on `fd_m7`'s place and size (measured on the two frames either side: 0.1 px,
  1 px); no ground shadow, as the drawings before it have none. Codex's thin rim of sunlight
  down each leg was a row of orange specks that moved from drawing to drawing: it takes the
  colour beside it.
- **The boy's goodbye (305.86).** `boy_farewell16`: the same turn before it, then the arm up on
  twos, two slow wide swings from the shoulder, each resting at its end, and held out; his eyes
  on the man, a gentle smile with the mouth a little open. His hand is one skin
  (`ending._one_skin`: codex's yellow rim on the finger tips, the creases of the palm and the
  lines between the fingers were yellow nails and dark specks on a waving hand).
- **The goodbye he did not say (314.19).** When the field is painted back he is still looking
  where the boy went (`man_wave16`'s first drawing: his face from the side, toward the sun, the
  last of the flock going into it). At 315.0 he lifts his hand and waves: small, slow, twice;
  on the long breath (316.42) it is held up, still; at 317.0 it comes down, and his head turns
  away and bows. Nobody is there to see it. Then the hat, as before (its first drawings begin
  with the hand already leaving his side, so that the change of sheet lies in a movement).
- **The walk has a head of its own.** `man_glance8`: eight codex drawings of his head on the
  walking figure's body (the body's own head is cut off at the chin; the heads are cut at the
  collar, brought to the body's hair and hat, sized to the head it had, and turn about the
  neck). He sets off with his eyes on the ground (the head bowed 13 degrees by his first step),
  lifts it as the sentence ends over him (323.6 to 324.9), and on his last steps in the field
  looks back over his shoulder at it, once, without stopping (325.6, on twos; held a beat and a
  half, a small sad smile); as he comes to the fold he faces the way he goes, his chin up, and
  his foot comes down in the city on the bar 327.53.
- **The page he has left pales** (327.8 to 329.8: half way to grey, a tenth toward the paper):
  a photograph in an album, to be looked at and not gone back to. The city's morning warms.
- **The album is shut (329.75 to 331.97, bar to bar).** The opening's movement, mirrored and by
  the other hand (`ending._cover_at`, `_left_hand`: the same sixteen drawings turned over): a
  left hand comes in from below, takes the cover's edge where it lies open on the left, carries
  it up and over and lets it fall; the field goes over on the inside of the cover; he is still
  walking on his page when the cover comes down over it (the story is not over; it is put
  away). Shut, it shows its name, the song's, as in the film's first frames, the child's straw
  hat beside it on the desk; the hand comes to lie on it. Black from 334.0 to 336.3, as the
  last of the sound dies (the recording is under -60 dB by 335).

Fluid acting, an inscription, no blank (2026-12-07, `seg6m`; `bo/field.py`, `bo/ending.py`,
`bo/walker.py`, `bo/gait.py`, `bo/lettering.py`, `bo/birds.py`; its reach, its wave, the walking
figure's head and its last seconds were made again in `seg6n`, above). The owner on `seg6l`: up to 23 s
of the clip (297 s) it is well done; after that it is still not fluid: the figures' acting is
poorly designed and the walk is not fluid; the typeface and colour of the words that appear do not
go with the picture; and the end must not be a blank sheet, which makes the transition abrupt. A
free hand to make everything after 297 s again. What was wrong, as seen on the file: every action
was a handful of held drawings popping from one to the next (a level, straight "traffic" arm held
5 s; a hat put on in five poses; a turn in one drawing), the wave one drawing whose arm swung
like a metronome, the walk twelve uneven drawings held two frames each with the figure moved on
twos, the sentence a thin near-black printing type laid over the frame, the light a second and a
half of nearly white frames, and the album's next page bare grey cloth, painted only in the
silence after the music. Nothing before 297.0 changes (the file agrees with `seg6l` to the bit up
to 295.43; from there to 297.0 only the encoder's look-ahead differs, by 0.03 levels on average).

Made in two passes, each read frame by frame from the rendered file by independent reviewers
(workflows of Opus agents: two critics of the plan, three reviewers of the first render, two of
the second); what they found is in what follows.

- **A limb that moves is ours at every frame**, as the run's arms already were: cut from one
  drawing at its joints, with the round of each joint (`dabs.Rig`, `dabs.round_of`), a rim of
  the body left under it (`seam`) and only its own colours taken (`only`: not the trousers or
  the hair beside it), and turned.
- **The reach (297.0).** The drawing he stands in when the approved part ends (`fd_m7`) stays:
  nothing of him changes at 297.0 but that his arm begins to move. It comes up in 0.6 s, slowly
  at first, the forearm ahead, to about 30 degrees under level with the elbow bent; his weight
  goes after it (he leans from his feet); it is held as LRC 59 ends, and from the bar 298.64 it
  sinks slowly to his side. The boy does not stop: he runs on down the path, smaller and
  smaller, until the cut.
- **The boy, close (303.08, a cut on the bar).** He stands with his back to us, out of breath.
  On the title words he turns round in eight codex drawings (`boy_turn`: the head first, resting
  a moment in profile, then all of him, his feet stepping round; laid by his hips so that he
  turns where he stands), and looks at the man for a bar. On 305.86 he waves: he leans into it
  over four frames before his drawing changes to `boy_bye`'s waving one, which comes on from
  short of its own lean, so that the change lies inside one movement; the arm comes up from his
  side in most of a beat, the forearm late, and swings: three eager swings, then slower ones,
  each resting at its end, the last held out from 307.72.
- **The light takes him in paint.** (He had turned in three frames into one flat cream shape of
  himself: a blank sheet in small.) From 307.70 short loaded strokes of the light's colour are
  laid over him, all over at once, until on the hit (308.08) he is covered; a glow blooms about
  him; and what he was fades to 308.86 while the birds leave it.
- **The birds** are codex's drawings of one small bird through a wing beat (`bird_fly`), each
  worked over once (`bo/birds.py`: the brush's streaks along it, a laid edge), in the colour of
  the boy's shadow and of the sun's light at the last, no two quite the same shape; nineteen of
  them in three waves on the hit and the two half beats after it, a few near and larger, the
  stroke down quicker than the stroke up, sailing now and then, and far off only sailing (small
  wings that beat twinkle); the last reach the sun as the held words end.
- **No frame is lost in white.** The sun's glow swells at the end of the held words and drifts
  to where the field's sun stands, and the picture stays to be read under it; on the bar 314.19
  the field is painted back over the path from its sun outward (`ending.painted_back`: the
  film's `over` join with softer strokes; the place is painted back without the man and he is
  there, whole, when the paint has come to where he stands: laid stroke by stroke he was a hat
  in the air and legs in bands).
- **The man alone (314.19)**, seen from behind, bare-headed, the hat in his hand as when we left
  him. The last of the flock crosses the sky over the far hills into the sun (to 317.4); a long
  breath on 316.42. On 318.64, with the first characters of the sentence, he puts the boy's hat
  on (`man_hat16`: sixteen codex drawings on twos; his hand rests on its crown a moment). Into
  the bar 320.86 he turns to the way on (`man_turn`: the head first; laid by his hips), and the
  figure that walks takes over as the turn's last drawing (321.17), so that the change of
  drawing lies in the turn and not in a man who stands still.
- **The walk is footfalls** (`bo/gait.py`): each foot is put down at a place and a time, one on
  every beat of the recording (the first on 322.53; 0.38 of his height from footfall to
  footfall, the first two steps shorter and lower), and stays exactly there until it lifts; the
  heel strikes with the toes up, the sole comes down, the heel peels and the toes leave; his
  weight comes down onto each foot as it lands and rises over it (2 percent of his height), the
  trunk leans into the walk and nods; thigh, shin and shoe follow by two-bone geometry. The
  figure (`bo/walker.py`) is codex's profile drawing for head, hat, shirt, belt and the trousers'
  seat (`walk3_man`'s first), the run's arm swinging against the leg of its side with the
  forearm late, and one drawing of a leg alone (`leg_man`) cut at the knee and above the shoe,
  the far leg and arm the same pieces, darker, behind; all painted in the film's dabs and laid
  through smaller copies of themselves (drawn large and shown small, their edges came out in
  steps). Codex gave the same clothes differently from sheet to sheet (a paler hat, greyer
  trousers, redder shoes, a white card): they are brought to one (`walker.Toned`), and the three
  figures (hat, turn, walk) are sized to one another and to the field's drawings
  (`field._sizes`). Measured: a planted ankle moves 0 px while its sole is flat.
- **The sentence is an inscription written into the picture** (`bo/lettering.py`), as a painting
  carries one: a brush's regular script (Kaiti, heavy), each character written once in short
  loaded dabs that run the way its strokes run, its edge a brush's, in the deep violet of the far
  hills' own shadow (contrast 5:1 against the hills; a light colour read 2:1), no two characters
  quite the same size, tilt or spacing; over the far hills between the sun and the big tree;
  each character laid from its upper left to its lower right in 0.4 s, half laid on its beat.
  Same words, same time (318.64), one character a beat. It belongs to the canvas: it stays for
  as long as the picture does and goes with it onto the album's page.
- **The album (325.31, the outro's accent).** The camera draws back in 5 s (slowly at first:
  the sentence is still to be read): the field with its sentence is the left page, and the
  right page is the next picture, whole from the first moment it is seen: the city in the
  morning. The two meet at the fold, as the pages of a spread do, so that he walks from one
  straight into the other (he had crossed bare paper): his foot comes down in the city on the
  bar 327.53, its morning warms a little, and he walks on to the middle of the page. Black
  from 331.97 to 334.3 (the music has died away by 331).

The run goes on, and the next page is the city (2026-12-07, `seg6l`; `bo/home.py`,
`bo/field.py`, `bo/ending.py`). The owner on `seg6k`: from 16 to 28 s of the clip (290 to 302 s)
the field stood too long with almost nothing happening; put new scenes with their transitions
there, as the clip's first 14 s (the run) do so well; and the last walk's next page should be a
city instead of the country, for who he has become. Made so:

- The run goes on three bars further back than the village road, one place a bar, each given way
  to the next by a post as before (codex plates in the run's composition, `rn_seasons`,
  `rn_newyear`, `rn_hill`): 287.53 the road past the camphor trees where the years went by while
  he waited for his parents, the season changing along it from the spring he left to the first
  summer (leaves only from the autumn tree, snow over the winter one with its bench, petals from
  the blossom); 289.75 the lane outside the gate on New Year's Eve, the one night his parents were
  home: they stand in front of the lit gateway (`ny_parents`, her waving arm on a rig), she waves
  him in, his father bends with his arms open to swing him onto his shoulders; the boy runs past
  under his hands on the beat; on the next beat (291.42) the night's biggest firework opens over
  the lane, its light from above washes everything, and when it goes, so have they (the earlier,
  smaller fireworks only light the lane in their colours; their embers come down into it);
  291.97 the hill where his kite flew: the kite of the village (`kite_fly16`) flies over the crest,
  its string caught in the grass; the boy runs past it, on the beat the wind takes the string out
  of the grass and the kite goes up and away, its string out of the man's reach.
- 294.19 the field: the boy turns down the path at once and runs; the man brakes at its mouth
  and bends over; on the hardest hit (296.42) he straightens, and holds his hand out (297.85, the
  end of LRC 59); the boy stops on the bar (298.64), his back to us; the light grows. The still
  stretch that was 13 s is 4.4 s.
- The next page of the album is the city in the morning (`fu_city`, painted as he comes): trees,
  shut shopfronts, towers in a gold haze; he is a little taller on it than its own scale (215 px
  of its 941 for 190) so that its towers are on the page.
- Measured on the file: no unexplained step (the fireworks' light is marked in the place's
  `drawn`); flicker after motion is allowed for, in the new places as in the approved four (17.6
  median, 169 blocks a frame, against 23.9 and 206; the posts and the pan are most of it), the
  field 0.6 and 2.7; the sound in sync at five places.

The end in the film's own paint (2026-12-07, `seg6k`; `bo/field.py`, `bo/ending.py`). The owner
on `seg6j`: the manner must never change; draw the feeling in whatever way is easiest, but in the
film's paint; and at the end the man should walk toward the notebook's next page, for the story is
not over. The flat finale and its four modules are gone. Made so, every picture a canvas painted
like the rest, every camera still but one:

- 296.42, the hardest hit: in the painted field the man straightens and holds his hand out to the
  boy far down the path, and the low sun's light grows (`bo/field.py`).
- 303.08, the last chorus: the boy close, from his own height, on the path under the sun
  (`fd_close`, a plate in the field's manner, painted like every canvas). On the title words he
  turns round, smiles and waves with his whole arm (a rig on one drawing, the body cut 3 px short
  of the arm so that the joint has no seam to see through: `Rig(seam=)`). The light grows behind
  him until he is its shadow; on the hit inside the held words (308.08) he turns to light, all of
  him, and out of it a flock of birds rises and goes into the sun; the light fills everything
  (312.6 to 313.64) and under it the path gives way to the field.
- 314.19, on the bar, the light draws back into the sun: the same field seen from a little further
  left (the cut is made under the light, so no camera moves over the canvas), the man alone. His
  hand comes down, he puts on the hat; the sentence is written in the sky as before; far off a few
  birds go over, below the sentence, into the sun. On the outro's accent (325.31) he turns to the
  right (`fd_m17` as drawn) and walks on (`walk3_man` with the run's arms on a rig, on twos so
  that a planted shoe never slides).
- 327.53: the camera draws back out of the picture (the one move, the opening's into the album
  reversed): it lies on the left page of the album on the opening's desk, the child's hat beside
  it, the hand at rest; on the right page is a primed cloth, as on the first page. He walks out of
  the picture, over the fold, onto the cloth, and the next picture (the road on, `fu_road`) is
  painted where he goes, from the left. At the black (335.31 to 336.42) it is three quarters done:
  the story is not over.
- Measured on the file: no unexplained step; the 23 repeated frames are the walk on twos; flicker
  after motion is allowed for, 0.9 flashing blocks a frame on the close (the arm, the birds) and
  in the field after the light (the birds' wings), 2 to 3 away from the man in the album's move
  (the same with the frame drawn twice as fine, so the measure's own floor); the sound in sync at
  six places; frames identical rendered in either order.

The finale, flat, in one take (2026-12-07, `seg6j`; `bo/finale.py` and the flat world's modules,
removed with `seg6k`). The owner on `seg6i`: no
taste ("你到底有没有审美"); make the end again with all that code can do; then: change suddenly into
a flat animation in one take, the figures simplified smoothly into the album's flat 2D, and end in
the strongest, most tense way I can, on the music's beats. Made so:

- The world: the same field, built in three dimensions (`bo/flatworld.py`: metres, the camera of
  the painting 3.15 m over the path) and drawn in flat colour without texture, so that a moving
  camera never shimmers. What lies far off is the painting's own layout made flat
  (`bo/flatplate.py`: its sky's colours sampled, its clouds, the line of its hills and its big
  tree traced into smooth vector outlines; the willow drawn); the ground (paddies, rice, ridges,
  the path, flowers) is built so that the eye can come down to it. Rice too small to read is not
  drawn, and no line is drawn thinner than 1.6 px (a hairline crawls as the view moves).
- The two of them: codex's drawings printed flat (`bo/flatten.py`: each character's own few
  colours, one palette for all its drawings, lines kept so the face is read), with flat rigs for
  the boy's wave and the man's walking arms.
- 296.42, the hardest hit: from the man's heart a ring runs out and inside it the painting is a
  picture book (0.9 s). 298.08 (kick): the boy runs on down the path; the eye that cannot go where
  it looks goes after him, never moving its place, only turning, zooming and coming down to a
  child's height, until he stands with the sun just over his head (303.64). On the title words he
  turns, smiles, waves; the light grows behind him and he is its shadow; on the hit inside the
  held words (308.08) he is a flock of birds that fly up into the sun (dark against it, into its
  light); the sun fills the world (312.6 to 313.64, ring by ring) and holds it white; behind the
  white the eye is the man's again, and the light draws back into the sun (314.5 to 316.5): he
  stands alone. He puts the hat on (to 318.4); the sentence is written into the sky as before,
  while the clouds drift, three birds pass far off and the eye comes a breath closer; on the
  outro's accent (325.31) he turns and goes on along the ridge, past the path the boy took, the
  eye turning after him. In the silence after the music (331.97) the picture shrinks back onto
  its page of the album on the desk and the album is shut: a small sun on its cover; black.
- Measured: flicker 1.8 flashing blocks a frame while he stands bent over (was 25: the wind in
  the rice was the flicker the owner saw, now gone), 0.0 in the still wide shot, 0.1 while the
  boy stands under the sun; with the camera moving, 12 to 15 a frame after motion is allowed for.

Broken and made whole, then the page turned (2026-12-06, `seg6i`; `bo/field.py`,
`bo/shatter.py`, `bo/future.py`). The owner on `seg6h`: while the man stands bent over, the
place round him still flickers a great deal; and the breaking was bad: it should break, then be
made whole again, and then the album's page turns to a scene of the future.

- The flicker was the wind in the rice: 1,400 of the painting's own green strokes laid again and
  swinging, each turning back every second or so (the full-size measure had flagged it and I
  had taken it for motion). Nothing in the place moves now; the two of them breathe on their
  held drawings. Flashing blocks while he stands bent over: 1.8 a frame (were 25).
- The breaking is a mirror's (破镜重圆): on the hit (296.42) cracks of light run out from the
  man's heart (17 uneven rays crossed by uneven rings, on a bent plane: slender pieces near him,
  broad ones at the edges, ~95 in view), and the pieces part, quickly and then as if time stood
  still, each standing off at its own depth, its upper edge catching the light, each lit a little
  differently as it tilts; between them the dawn's own shadow, deep violet and out of focus (a
  bright ground there read as cracked plaster, black as a smashed screen, and swallowed his dark
  trousers). The boy is drawn on his piece and drifts off with it, turns and waves from it.
- It is made whole from 308.70: the boy's piece first (he runs on whole ground), then the rest
  from the edges in to the man, each seam glowing as it closes and fading; whole by the end of
  the held words, nothing showing where it broke. Quiet: he lowers his hand, puts the hat on.
- On the bar (318.64) the page turns (a page turned, as between the album's pictures) to the next
  picture, the road ahead (`fu_road`, a codex plate in the field's own manner: a road in the
  morning, the low sun ahead): empty at first; he walks into it and on toward the sun, to the
  right (the run back to the past went to the left), his walk the armless drawings with our arms,
  mirrored, on twos; the owner's sentence is written into its sky; the birds of the opening cross
  it. From 331.97 the camera draws back to the desk; he is still walking in the album's picture.

Holds the check reports (bo.check): while he stands bent over and in the quiet after the mend
nothing but the two of them moves, by design; on the road, the walk on twos repeats every other
frame where nothing else moves.

The painting breaks (2026-12-06, `seg6h`). The owner on `seg6g`: the first moments in the field
still flicker; the walk goes with arm and leg of one side together; the boy's face, turning, is a
blur; the breaking could be grander and more moving, answered at the end by the album's page
turning; the sentence cannot be read on the bare canvas. Found and changed:

- Flicker. Measured at full size (the half-size measure averaged it away): while the camera
  slowed and tilted to its frame the whole picture shimmered, and the 420 lights on the water
  came and went all the time. The camera now stands still from the post on, where the run's
  camera is as it passes (the boy reaches the path on LRC 59 as before); behind the post the two
  of them come down to the ridge. No lights on the water; the wind in the rice is gentler.
- The walk. Its arms are ours: the twelve drawings again without arms (`walk3_man`, their
  trousers brought to one brown: `even_rows` in `bx/strips.py`), the arm of the run swinging
  from the shoulder against the leg of its side (`runners.pose`). Its speed is measured on the
  drawings (a planted shoe goes back 29.5 px of 864 a drawing: 0.41 standing heights a cycle,
  not the 0.84 it was given, so the feet skated), and he moves on twos with his drawings, so the
  foot on the ground stays put.
- The boy's face. At his size the rule that keeps dabs above 2.1 px painted him with the loosest
  brush; he is painted with the finest (`detail` in `Strip.draw`). His wave swings the whole
  arm, 24 degrees either way.
- The breaking (`bo/shatter.py`). On the hit (296.42) lines of light burst from under the man's
  feet across the whole picture (the cracks of a Voronoi network on a bent plane, ~280 pieces in
  view), and the pieces about him come away, each lifting off with its shadow under it and
  carried into the sun, turning over once at most (a piece that turns over again and again
  glitters); a piece fades into the light before it is small. When the boy runs into the sun the
  rest breaks after him from near to far, the near paddies going past the lens, large and out of
  focus, the sky and the sun last. The place a piece leaves shows the underdrawing at once: the
  piece itself covers it as it goes.
- The end. On the bar (329.75) the page turns over while he walks on (a page turned, as
  between the album's pictures), and the next page holds a primed cloth with nothing on it yet,
  the cloth the opening's first picture was painted on; the camera draws back to the desk.
- The sentence: dark ink, drawn by the film over the frame (it stays where it is written as the
  page turns under it), the sky under it left light. Same words, time, place and fade.
- The two of them breathe on their held drawings (out of breath after the run, then slowly), so
  that a still frame is never dead.

Its execution remade (2026-12-06, `seg6g`). The owner: keep this design, but the flashing, the
figures and the smoothness were all poor. Measured on the file (a pixel that brightens and
darkens again from frame to frame): the camera's settle from the run's view to a wider one was a
slow zoom out over the painted canvas (the whole frame shimmered); the stripping turned each
stroke's place from paint to drawing in three frames (a mosaic of pops); the strokes flew as
whole pills, ten thousand at the end. Now the camera keeps the run's scale (a pan and a tilt to the
sun, the figures the size the run gave them); each place fades in 0.45 s (the last of it in 0.9);
what flies is a flake or two broken off a stroke, lifting a moment before it goes, a ninth as many
at the end; pieces keep drifting down through the quiet. The boy's wave is his big-wave drawing
with the arm swinging at the shoulder (a rig), not two drawings in turn; the walk is twelve
large drawings of the man in the field's own look (`walk2_man`, joined without colour matching,
which had mottled the shirts), on twos. Flicker on the file: 0.01 to 0.34 a frame in each part, 0.75
while the last of the painting goes (was 1.2 to 6.9).

Fifth version (2026-12-06): the ending told in paint (`bo/field.py`; the run before it is the
third version's). The owner, on the fourth (`seg6e`, codex's storyboard made literal: a fall in
the paddy, close-ups, a hug): the scene was trash; past, present and future should be told more
abstractly, not by that embrace; the people's sizes jumped from shot to shot; the last scene
flickered (measured: the slow zoom over the painted canvas made its strokes shimmer, and the walk
drawn toward us flashed). So: one picture seen from one place, the camera still from 290.6, every
figure at the run's size, and time told in the film's own matter:
- the past is the painting (the field at dawn as the album keeps it, and the boy in it);
- the present is the man, in colour, on what the past leaves when it goes: the painter's
  underdrawing (`fd_sketch`: codex's line drawing of the same picture, its lines made soft warm
  charcoal on bare cream canvas by us);
- the future is that bare canvas, painted only where he walks.
The boy runs a little way down the path and stops, looking into the sun; on the hardest hit
(296.42) the wind takes the painting from round the man outward, stroke by stroke: each of the
two coarse layers' strokes comes off as the very paint it is (the canvas cut in that stroke's
shape) and is carried into the sun, turning, growing small, taking the light's colour; the edge
holds just in front of the boy (301.42). The boy turns and waves on the title words (his face
clear: he stopped near); the man lifts his hand. The boy runs into the sun and becomes the colour
of its light (no one seen through); the rest of the painting goes after him into the sun, the sky
last (313.40). In the quiet a few pieces come down again out of the light, turning like leaves,
to his feet; he puts on the hat; the owner's sentence as always (318.64); the colour comes back
from his feet, stroke by stroke as a brush lays them, and along the ridge behind him as he walks
on to the left past the path (`man_walk_left`, on threes). The album then, as before: the first
page is now the drawing with his colour on it.

Third version (2026-12-06). The owner, on the second: the running arms flash; the way the people
go is badly made (that they go, each with its own meaning, is right; they must not be still
pictures); the joins between the places stutter, the first one most; and a free hand to tell it
anew so that it brings tears. What changed:
- The runners' swinging arms are ours (`bo/runners.py`): codex drew the bodies again without
  them (the boy without either arm or the stub of a sleeve, the man without his free arm), and
  each swinging arm is one drawing of the arm alone, cut at the elbow and turned every frame by
  the pose guide's own swing (back as the leg of its side strikes ahead), at the shoulder found
  in each body drawing by matching its collar. The man runs less wildly (the hat in one hand).
- The joins: the city's camera ran off its picture and stood still under the post for seven
  frames; it no longer does. The posts of the run pass at one speed (`joins.post`, `even`),
  as a post does past a camera that moves at one speed. On the landing the man no longer holds
  his lunge (`fb_r3`) under the post: he runs on, in the run's own drawings (`meeting.py`,
  `T_GO`), leaning into it at first, so the cut is on his running.
- The people are alive, each lost with its own meaning (`bo/memory.py`): his three friends of
  the university ride toward the two of them, pedalling and laughing (the riders of 160.86,
  `campus.friend`); as the boy runs past them the wind takes them a flake at a time, the last
  rider first, the first one's face the last, and the flakes turn to ginkgo leaves and blow on
  after the boy, and the man runs into the leaves. His school friend waits astride his bicycle at
  the roadside, laughing, waving him on (`sch_wait`, his arm on a rig); the place is painted
  back over him in short strokes of its own colours, laid the way its own strokes go, all over
  him at once (no hand left in the air), and the strokes sink into the canvas they came from.
  His grandmother sits on her low stool outside the gate fanning herself (`gran_sit`, the
  forearm and fan on a rig), the dog beside her wagging (`dog_stand`); she waves the fan at the
  boy; the minibus that took him away (its wheels turning, its body on its springs) comes up
  behind the man and goes by between them, his free hand goes out to her (`arm_man_open`), and
  when it has passed there is the stool with her fan on it (`stool_fan`). The city has nobody.

Second version (2026-12-06). The owner: well done; the chase could be smoother and the figures
more detailed (too rough); the ending says that nothing of the past can be met again, sad and
painful, but that is growing up, so the places of the run should be the remembering of different
stages of his life, perhaps with their representative people or buildings, and with a metaphor.
Designed with codex (round 4, `gpt-6.2-astra` at effort max: the owner asked for the strongest):
people, not buildings, and not a recap; each held still in one remembered moment, its gesture
turned to someone who is not there (the roommate smiles back at the empty place where the student
rode; the friend races alone; the grandmother, a hand on the doorjamb, watches the road the boy
took); the boy runs past them while they are there; as the man comes level they are gone, each
differently, so that the loss is felt and not one effect repeated: the city has nobody, a drop off
the rail breaks the lamp's reflection where the hat was given; the roommate comes apart from the
ground up into a dozen ginkgo leaves that fly after the boy; the friend is painted out by the
river's own dabs laid again over him; the minibus that took the boy away comes up behind the man,
hides the grandmother and the dog, and when it has gone by the doorway is empty
(`bo/memory.py`). The first person to turn and look at the man is the boy in the field.
The runs are drawn again, one large picture per pose (the boy 16, the man 24, about 800 px tall,
each over our guide, after one master; laid as painted, codex keeping the head where the guide's
is to a pixel; a lift in the air phases; nudges that share out what is left of the planted foot's
unevenness between foot and body: under 3 px a frame on screen); the man with full strides so that
he only just falls back; the boy at 40% of the frame, the man at 70%. The man in the field is
drawn again large (`fd_hi`: every drawing of `fd_act`, the hat always in his right hand, laid
on the old one by its silhouette or by head and feet), with two drawings of the arm going up and
down; the boy's wave is one sweep, the top held through 308.08, one smaller return; at the end he
goes over the far dike and down behind it, never seen through.

First version, 2026-12-05, designed with codex as co-director (the design thread of segment 5).
The last chorus (LRC 58 from 279.38: he watches the one he was hurry away in the wind; LRC 59 from
288.36: he watches him go, and they will not meet again), its last peak (LRC 60 from 304.04, the
title words, held), and the quiet outro. The film ends where it began: the paddies at dawn of the
album's first page, and the desk with the album and the straw hat.

| Time | Take | Module | What | How it moves |
| --- | --- | --- | --- | --- |
| 278.08 | landing | `meeting.py` | on the hit the boy runs for the stairs and down them; the man goes after him, the hat at his ribs | three more drawings of the landing (`fb_r1` to `fb_r3`), the boy and the man on the stairs cut by their mattes held to who they are (`who`: the man's hat and the hand on it boxed too) |
| 278.64 | run_deck, run_avenue, run_river, run_village | `home.py` | side on, the two run back through his life, a place a bar: the footbridge after rain, the ginkgo avenue of his university, the river road home from school at sunset, the village road at sunrise; the boy always ahead; wind, leaves, rain, light on the water | each place a picture of the film's own (`cty_op_deck`, `cam_ride_bg`; `rn_river` and `vil_run` new), its remembered people laid in it (second version, above) carried on by its edges and passed by a camera that goes with the boy; on each bar something upright passes close to the lens (join `post`) and they run on behind it where they were; their runs are drawings over our pose guides, one large picture a pose, one drawing a frame, at the speed their planted feet go back |
| 287.53 | field | `home.py` | the paddies at dawn (the album's first page, `fd_master`): the camera slows to a stand; on 288.36 the boy turns down the path; the man brakes, bends, out of breath (one breath), straightens, makes to follow and does not; far down the path the boy stops, turns, faces him on 303.08, waves (the top of it held on 308.08), turns away; only then does the man raise his hand; the boy runs into the low sun and is gone by 313.64; on the piano the man lowers his hand, looks at the hat, puts it on; the owner's sentence is written into the sky a character a beat from 318.64; a gust; he turns and walks home along the ridge | the empty field painted once; the man's 21 drawings (edits of the master, each made from it, cut by box mattes) played by a table; the boy as strips: side run, run from behind (on twos, smaller with the path's depth), twelve drawings of the stop, the turn and the wave; the camera slowly nearer for the goodbye (both ends of it in the picture) and back to the sky for the sentence |
| 329.75 | album | `home.py` | the camera draws back out of the picture: it is mounted on the album's first page on the desk of the opening, in the morning light, the straw hat beside it, the hand at rest; black from 335.31 to 336.42 | the field's frame laid in the page's plate as the opening laid the dawn, the opening's camera run backwards |

## How it is built

- `bx/art.py` (with `bx/strips.py`, `bx/tiles.py`, `bx/pose.py`, `bx/where.py`): the codex
  assets of `bx/art/spec/*.json`. Kinds: `picture` and `key` (an `edit` of another picture),
  `plate`, `strip` (with a `guide` of our mannequins, or `keys` to fill or `change`), `join`
  (`order`, `seq` with `phases`, per-part `pick`, `unred` with `from`, `pure`, `box`, `mirror`;
  `steady`, `match`, `trim`, `keep`) and `cutout` (GrabCut from the difference to a plate, with
  `minus` shapes, a `keep` outline it stays within and a `whole` outline it surely fills; `from`
  a list of pictures, one drawing each, each naming its picture; with `match`, colours brought to
  the plate's first). A `key` with `match` has its colours brought to that picture's as soon as
  codex makes it: each edit of an edit is a little bluer, and a chain of twenty went cyan.
  A `cutout` with `matte` takes its figures from the picture's matte instead
  (`bx/art/mattes`, made by `bx/matte.py` in an environment of its own with onnxruntime: anime-seg's
  ISNet, Apache 2.0, which knows a drawn person from the place): `"differs"` keeps only the people
  who differ from the plate (one man in a crowd that stays), `floor` drops what lies below the
  feet (a wet deck's reflection the model takes for the figure), `keep` is an outline per box or
  per picture, `one` keeps the one figure, `stand` sizes the dabs it is painted with; `floor`
  may be given per picture, `differs` may name the pictures where even what the model is sure of
  must differ from the plate (a boy on stairs whose rails it takes for him), `full` firms up a
  small figure the model was unsure of. A small figure in a wide place is matted in a square box
  around it (`bx/matte.py --whole NAME@x0,y0,x1,y1`; a box that is not square is stretched to
  the model's square, and it then misses people); `mattes` names, per picture, such a box matte
  (`NAME@x0_y0_x1_y1`) to read instead of the picture's. Where the people of a cutout stand in
  front of others who stay (commuters at a packed door), `who` names them per picture (boxes
  for `bx/who.py`, Segment Anything 2.1 in an environment of its own with torch): the matte is
  held to their masks, filled inside them, and not asked to differ from the plate; give a box of
  its own to whatever a person carries, which the model leaves out. `whole` is an outline all
  of which is the figure (an open doorway and everyone in it), by picture or `"*"`. Every
  cutout is checked by `bx/who.py --holes`: what the model takes for each of a drawing's
  figures and the drawing leaves out (a leg dropped by a difference, hair cut by a box or an
  outline), with a picture of each case to look at; gaps it shows that are the place (a chair,
  a door's frame round a doorway taken whole) are not holes.
  A `changed` asset puts an action together from one cutout (`unit`) and strips of copies of
  it that codex changed (`of`: strips with `keys` and `change`): each copy is laid on the
  cutout by its lower part (`below`), brought to its tone, and taken only inside the outline
  `within`; outside it every drawing is the cutout itself, so what does not move cannot stir
  when a drawing changes (the boy at his desk who looks up: a desk codex draws anew for a strip
  never has the size or the slope of the desks beside it in the picture).
  A strip drawn over our run guides (`bx/pose.py`: `side_run` with `reach` and `hold`,
  `back_run`) is marked at the chest (`"anchor": "torso"`): codex does not place its figures
  exactly on the guide's, and marked at the feet or the guide's cell the body jumps once a stride.
  A run drawn one large picture per pose (n 1, one guide each) is marked by a fixed point instead
  (`"anchor": [x, y]`, picture px: codex keeps the head where the guide's is) with per-drawing
  `nudge`s, and joined with `"scale": false` (a join otherwise brings every part to one height,
  and a running figure's height changes with its pose).
  Played one drawing a frame, the ground goes by as fast as a planted foot goes back under the
  body, measured on the drawings, and nothing slides.
- `acting.py`: drawings on the places they were painted on: `laid`, `played` (a cutout's
  drawings by a table of times), and the poses of a `Tab` whose states are an action's drawings:
  `drawing` (an edit laid on its picture inside an outline, colours matched), `sequence`,
  `indexed` (a table of pictures as drawings).
  `paint.chain` paints each state over the one before only where they differ, so an action
  switches drawing in one frame, in the painter's own strokes; but what it does not paint over
  stays, and over many drawings that left colour round the figures (segment 5, second version).
  A place where people act is therefore painted once, and the people are a `Strip` laid on it:
  each drawing painted apart on a lattice the same for all, so what does not move does not boil.
- `dabs.py`: `Strip` (painted drawings), `Swing` (a forearm and hand), `Rig` (pieces that turn
  about joints, drawn with or without the rest of their drawing; a piece's shape may be several
  outlines, a limb and the round of its joint: `round_of`).
- `gait.py`: a walk as footfalls (where and when each foot is put down; hips, knees and ankles
  from that); `walker.py`: the man walking side on (codex's body, our legs and arms) and
  `Toned`, a strip of whole drawings with his clothes brought to that figure's; `birds.py`: the
  painted bird of the end; `lettering.py`: words written into a picture with a brush.
- `tableau.py`: a shot from a study (`Tab`: states laid in, a camera, what is drawn over it);
  `scene.py`: a shot drawn by a function (`Scene`, `Take`).
- `film.py`: the cut and the joins (`PAGES`, `SAME`, `MADE`, `ON_BEAT`), the frame.
  `render.py`, `check.py`.
- The shots: `opening.py`, `village.py`, `seasons.py`, `school.py`, `senior.py`, `exam.py`,
  `leaving.py`, `campus.py`, `nights.py`, `lastyear.py`, `farewell.py`, `commute.py`,
  `city.py` (the towers, kept from the older canvases), `meeting.py`, `home.py`.

```bash
.venv/bin/python -m bx.art gen ID [ID ...] -j 4                     # codex draws; then it is cut
.venv/bin/python -m bx.art sheet ID --out bo/_review/x.jpg          # look at a strip
.venv/bin/python -m bo.film --table                                 # the shots and their joins
# $SAM: python3.14 -m venv $SAM && $SAM/bin/pip install torch torchvision transformers scipy pillow
$SAM/bin/python bx/who.py pl_board                                  # who is who (torch env)
$SAM/bin/python bx/who.py --holes pl_board fb_act fd_act            # what the cutouts leave out
.venv/bin/python -m bo.render --out output/buchongfeng-seg6p-274-337.mp4 --audio --t0 274 --t1 337.49 --lyrics placeholder --workers 8
.venv/bin/python -m bo.check output/buchongfeng-seg6p-274-337.mp4 --t0 274  # steps, repeats, holds
.venv/bin/python -m bo.check --same 16                              # frames agree across processes
.venv/bin/python -m bo.check output/FILE.mp4 --approved              # where it is not the approved clips
# the whole film with placeholder lines, to check; and the checks on it
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v12-check.mp4 --audio --lyrics placeholder --workers 8
.venv/bin/python -m bo.check output/buchongfeng-mv-v12-check.mp4 && .venv/bin/python -m bo.check output/buchongfeng-mv-v12-check.mp4 --sync
# the owner's render, with the real lyric lines (about six minutes; output/buchongfeng-mv.mp4 is version 1's, kept):
.venv/bin/python -m bo.render --out output/buchongfeng-mv-v12.mp4 --audio --lyrics reference/buchongfeng/buchongfeng.lrc --workers 8
```

## Checks a segment gets before it is handed over

`bo.check` on the clip (every jump explained, no repeated frame, no still stretch, no hold);
sound against the recording at four times (lag 0 ms); 25 frames made twice in fresh processes;
the container (frame count, zero start, audio); every cutout through `bx/who.py --holes` and
each drawing it flags looked at; the approved part at the clip's start compared with the
approved clip; every changed shot read back frame by frame from the file; where a join
should land on the music, where it visibly begins. The whole film: `bo.check FILE --approved`
(every frame beside the clip approved for it; each stretch it lists must be one the owner
asked to have changed).

## Soft spots

- The two looks up (2026-12-10): nobody else in the hall moves, nor the teacher; he is twelve
  drawings in each room, the held breath one drawing for about a second while the camera comes
  down, his closed eyes at night one drawing for 0.7 s; in the hall his look up is small (he
  stays over his paper: it is his eyes that come up) and reads only once the camera is near;
  at night his lips are parted on the breath for 0.65 s; in the night's picture his chair is
  a dark slab behind him; the paper on the desk before him in the hall shows as two pale
  shapes beside his hair; the small marks of his face are a drawing's lines on a painted face;
  what he is made of is told by colour with two numbers for each room (`dark`, `desk`): a new
  set of drawings wants its masks looked at.
- The library (2026-12-09): where a neighbour has gone the room is painted in again with
  broader dabs than the room round it; a lit desk's edge at his right shoulder reads as a
  light streak.
- The station (2026-12-09): his body and his face at the window are one drawing; her arm comes
  down in codex's drawings, about twelve a second.
- The cover's smallest line is 15 px tall on the 1920 screen and is up for about a second and
  a half at the beginning and two seconds at the end.
- Shots from 147.53 s on start on bar lines and hits, so some come before their lyric line (the
  ride by up to two seconds).
- The canteen's other diners are still (the map of who breathes needs torch, which the film's
  environment does not have).
- The pedalling leg is three rigid pieces; at the top of the stroke its knee is a hinge.
- Of the 33 students at the training, 13 faces appear twice, each far from its twin.
- Segment 6, the run (to 297 s, approved): what is left of a planted foot's unevenness is under
  3 px a frame (one frame of the man's about 5); the man changes in one drawing from his lunge on
  the landing to the run (his hat from his hip to his ribs); the empty stool is small in the
  frame; the riders' wheels do not turn; the boy turns from running side on to running away in
  one drawing; the places of the run pass flat (one picture each, no depth between near and far).
- Segment 6, the end (from 297 s): for 1.7 s after the hit large dark birds cross the whole
  picture (by the flicker measure 100 blocks a frame flash there: it is their passing); the
  man's face is sixteen drawings over 4.4 s, held up to half a second each; some dabs of his
  skin's colour lie in his hair at its left edge; the man's reach, his wave and the hat are codex's drawings
  on twos and threes, held between movements (a held drawing only breathes); the hat strip, the
  turn and the walking figure are three sets of drawings of him, and at 321.13, where the
  walking figure takes over, his hat becomes a little smaller; the head that looks back is
  about 28 px tall in the field and smaller once the camera draws back, so the look is read
  from the turn of the head and the hat, not from his eyes; the hand that shuts the album is
  the opening's right hand turned over; on the album's desk he is about 90 px tall and the
  sentence about 18 px a character.
