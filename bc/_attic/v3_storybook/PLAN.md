# 《不重逢》 version 3 plan: the hand-painted storybook

This page is the plan for making the whole film in the look of the owner's reference
(`reference/style-getting-there/`, Rubzem's *Getting There*), following the method that post
describes. The shots themselves, with times and prompts, are in [STORYBOARD.md](STORYBOARD.md).
The story is version 2's, which the owner kept; the figures, sets and motion are new.

## Why version 3

The owner's notes on version 2 (Motion Canvas, manga figures):

| Note | Answer in version 3 |
| --- | --- |
| Stiff figures; walks drift and slide; arms swing with the same-side leg (顺拐) | One walk and run rig for everyone, feet locked to the ground, arms always against the legs, steps on the beat; the checks in [Checks](#checks) measure all three |
| Figures too detailed and only funny (只有喜感) | Small storybook figures (13 to 20 % of the frame height) in big lit places; gentle faces with small features and no grins; feeling carried by posture, distance and light |
| The story is good | Kept take for take; the 32 takes become 70 shots |
| Rabbits are the wrong stand-in | People, drawn as storybook figures; the dog stays as the Boy's companion, as the shiba does in the reference |
| The look: *Getting There*, low cortisol | Side-on parallax storybook, warm glow, slow cameras, long takes, dissolves, nothing flashes |

## The reference and its method

The post (https://x.com/Rubzem/status/2125304202587234481, 2026-11-24, an 86 s video at 1080p)
shows a small 2D game about a kid and a dog on a long way home. The author's own account, from the
post and his replies, paraphrased (he has not published his prompts; the details are in
`reference/style-getting-there/meta.json`):

1. He asked a coding agent in plain words for a beautiful, low-cortisol, hand-painted storybook
   game, and says he cannot draw.
2. Before building he made many reference pictures with GPT image generation to pin the look down,
   by trial and error; those pictures appear in the game as the loading screens between chapters.
3. The first chapter took about four hours in one agent session, most of it building the
   session's context; four more chapters took about one hour in the same session. He names the
   context as the hard part.
4. Everything in the game itself, pictures and sound, is procedural: drawn by code.

Version 3 follows the same four steps, with the song in place of the player:

| Step | In *Getting There* | In 《不重逢》 |
| --- | --- | --- |
| Look | GPT pictures until the look is right | Six part paintings, one per part, until the owner signs off ([Gate 1](#production)) |
| References | the same pictures as loading screens | Character sheets and one key frame per shot; **references only, never in the picture** |
| Context | one long session, four hours on the first chapter | One session loaded with this page, the storyboard, the clock and the references; part 1 first |
| Build | procedural game assets in code | The film drawn by code in Python (skia + numpy, `mv/`), frame by frame on the recording's clock |

The generated pictures stay references because AGENTS.md records that generated pictures composited
into the film were tried and rejected. Using the key-frame prompts for image-to-video or as
painted plates would reverse that rule; that is the owner's decision, not this plan's.

## The look

What the reference does, measured from its frames (`reference/style-getting-there/frames/`):

| Element | In the reference | In 《不重逢》 |
| --- | --- | --- |
| View | side-on, the camera tracks with the walker, slowly and evenly | the same; vertical moves only at the opening, the tower (78 s, 236 s) and the close |
| Depth | sky, far ranges, a mid set, a ground strip, a dark foreground fringe (ferns, grass, a branch from the top) | five layers with parallax 0.05, 0.2, 0.5, 1.0 and 1.4 |
| Ground | the walkers' feet at 77 to 84 % of the frame height | feet at 80 % in walks; up to 86 % when the sky carries the shot |
| Figure size | the kid about 140 px tall at 1080p | the Boy 150 px, the Teen 190, the Student 220, adults 230 to 250 in wide shots; closer shots at most twice that |
| Light | warm glow, bloom, soft god rays, lit painted clouds, water reflections | the same, the light palette changing by time of day ([colour script](#colour-script)) |
| Life | motes, falling leaves, birds, townsfolk in small loops | dragonflies, rice in the wind, ginkgo leaves, rain, steam, commuters in loops |
| Surfaces | soft painted volumes, brush texture, no outlines, a rim light on figures | the same; brush texture from stamped strokes, not noise |
| Pace | each chapter 10 to 15 s of steady walking | most shots 4 to 9 s, dissolves 1.2 to 2 s |

Low cortisol, as rules: long takes; the camera never shakes, snaps or zooms fast; no white or
black flashes (the two whitenings at 127.52 and 310.35 build over a bar); hits in the music are met
by light, wind or leaves, not by cuts; saturation stays soft; nothing shown is frightening.

Directions: right is forward in his life, left is back toward childhood. In the field at the end
the rising sun is on the left, the way the Boy runs.

Text in the picture: only the title and artist (3.08 to 9.0, from `reference/buchongfeng/meta.json`)
and the owner's caption (`bc/story.py` `CAPTION`, from 318.64, fading 329.75 to 331.97). Lyric
lines are never drawn or written down; signs, boards, papers and screens carry abstract marks.

## The cast

Storybook proportions, not cartoon ones: the Boy 4.5 heads tall, the Teen 5.5 to 6, adults 6.5 to 7.
Faces are small: dot eyes with a soft highlight, a short brow, the mouth usually a single soft
stroke or not drawn; no open grins, no sweat drops, no comic marks. Hands are mittens with a
thumb at these sizes. Every figure has a soft key shade and a warm rim light on the side of the
light; the protagonist is the darkest, clearest shape in each shot.

| Figure | Age | Look (hex from `bc/kit/cast.py`) | Signature |
| --- | --- | --- | --- |
| Boy | 8 | yellow short-sleeved shirt `#EEC970`, navy shorts `#4A5A86`, white socks `#F4F0E6`, brown shoes `#6A4A3E`, skin `#F5D9BF`, black hair `#2F2725` | the straw hat `#E5C46E` and a cowlick |
| Teen | 13 to 18 | blue school tracksuit `#5D7DB8` with a white stripe `#F3F1EA`; glasses from 15 | bedroll and enamel basin at 13 |
| Student | 19 to 22 | olive hoodie `#88905E`, blue-grey trousers `#506282` | a grey suitcase |
| Man | 25 | light blue shirt `#AFC9E2`, dark trousers `#3D4352`, blue lanyard `#3E66A8`, glasses | the hat in his hand from 270.56 |
| Child self | 8 | the Boy exactly, in his own warm summer light whatever the scene's light | seen only by the Man and by us |
| Grandma | | dark rose top `#9A5E57`, blue apron `#6E86A8`, grey bun `#C9C6C2`, a stoop | a hand raised to wave |
| Mom | | coral top `#D48B78`, a travel bag | |
| Dad | | olive work jacket `#6F7C63` | carries the Boy on his shoulders |
| Pal | 13 to 18 | buzz cut, the same tracksuit, rounder | a bag of snacks |
| Girl | 20 | dark bob, cream top `#F0E4C8`, sage skirt `#7F9183` | a pale umbrella |
| Roommate A | 20 | curly hair, rust top `#C46E4E` | a guitar |
| Roommate B | 20 | side parting, glasses, beige top `#DCCB9C` | |
| Dog | | ginger village dog, cream belly `#F1DDB4`, darker ears `#A8743C`, curled tail; shoulder 0.27 of the Boy's height | trots beside him, sits when he sits |
| Cat | | a grey tabby in the rented room | leans into his hand |

## Motion rules

These are the rules the owner's notes call for; each one has a check.

| Rule | How |
| --- | --- |
| Arms against legs | One gait cycle drives both: the left arm's swing phase is the right leg's phase. A figure carrying something (basin, suitcase, hat) swings only the free arm, still against its leg |
| Feet planted | A foot in stance keeps its world position to the pixel; the hip is placed from the feet (two-bone leg IK), never the feet from the hip |
| Speed from the stride | ground speed = step length × steps per second. Walks: one step per beat (1.8 steps/s at 108 BPM), step 0.42 × height for the Boy and 0.38 × height for adults. Runs: one step per half beat, step 0.8 × height, with a flight phase |
| Camera follows distance | The camera tracks the figure's travelled distance, smoothed over a bar, so the body bobs in frame and the ground never slides under the feet |
| On the beat | Heel strikes fall on beats (`bc/data/timeline.json` `beats`), runs on half beats; starts and stops take one full step to speed up or slow down |
| No snapping | Every pose change is eased over at least 8 frames; turns step the feet round in two or three steps; sitting and rising pass through a crouch |
| Held figures breathe | A still figure moves 1 to 2 px on a 3 to 4 s breath; hair and clothes follow the wind a little behind |
| Determinism | Every pose is a function of the recording's time; no state between frames |

## Colour script

Sky top, middle, horizon, from `bc/kit/light.py`. A part's light changes only across a dissolve.

| Part | Times | Lights in order |
| --- | --- | --- |
| 1 village | 0 to 71.45 | predawn `#141C3E` `#2E3B6E` `#7C6E9A` → dawn `#5E6FA8` `#E7A9A6` `#FFD6A0` → noon `#3E86D6` `#86BCEA` `#E4F1F6` → newyear `#0B0E26` `#1C1F4C` `#3A2F5E` → winter `#7D8DB0` `#B9C3D6` `#EADFD8` → four seasons → morning `#5F9AD8` `#A9CDEB` `#F3E7C8` |
| 2 school | 71.45 to 127.53 | morning → night `#0C1330` `#1D2B5C` `#3B4E86` → morning → sunset `#4B4F92` `#D9839A` `#FFB077` → june `#7FB6E6` `#CFE6F2` `#FFF6DE` → noon, whitening to the hit |
| 3 campus | 127.53 to 216.42 | golden `#6E86C0` `#E8B98E` `#FFD58E` → tubes `#1A2238` `#2A3654` `#44547A` → morning → golden → lamp `#141224` `#241E38` `#3A2E48` → night → rain `#5E6E80` `#8C9AA8` `#B6C0C6` → june → sunset |
| 4 city | 216.42 to 278.08 | metro `#2C3438` `#46524F` `#6D7A72` → dusk `#232C5E` `#5E5E96` `#C48E9A` → night → night after rain |
| 5 run back | 278.08 to 288.36 | night → dusk → afternoon → morning (the day running backwards) |
| 6 field | 288.36 to 337.49 | morning → dawn sunrise → golden, then up into the morning sky; black by 335.3 |

The Child self always carries the June light (`#FFF6DE` key, `#FFD58E` rim), so he reads as warmer
than any place he stands in. The city's cold lights never touch him.

## The prompt system

Prompts are built from blocks, in the structure `gx/plan.py` uses: one style block, one light
block, character blocks, set blocks, a line saying what each reference picture is for, and a
line asking to keep the previous shot. All prompts are in English and describe our own pictures;
none contains lyric text. A shot's key-frame prompt in the storyboard is written as
`STYLE + LIGHT.x + SET.y + the shot's line + NEGATIVE`, with the character blocks named in it.

### STYLE

> Hand-painted 2D storybook illustration in the style of a calm, low-cortisol side-scrolling
> adventure game. Soft painterly brushwork with visible brush texture, warm glowing light with
> gentle bloom and soft god rays, lit painted clouds, rich but soft colour. Small stylised
> storybook figures with soft rounded volumes, a warm rim light and no outlines. Layered parallax
> depth seen from the side: sky, far hills, a mid set, a ground strip along the lower fifth, and a
> dark soft foreground fringe of grass and leaves at the bottom edge. Wide 16:9 frame, peaceful,
> quiet, tender.

### NEGATIVE

> No text, no letters, no numbers, no writing on signs or paper, no watermark, no logo, no user
> interface, no frame border. Not photorealistic, not anime cel shading, not a cartoon with big
> heads or goofy faces, no black outlines, no harsh contrast, no motion blur, nothing scary.

### LIGHT

| Key | Block |
| --- | --- |
| predawn | Deep blue predawn sky (#141C3E to #7C6E9A at the horizon), the last stars, mist lying in the low fields, everything quiet and cool. |
| dawn | Dawn: soft periwinkle sky warming to rose and peach at the horizon (#5E6FA8, #E7A9A6, #FFD6A0), the sun just rising, long gentle shadows, mist lifting. |
| morning | Clear summer morning, fresh blue sky (#5F9AD8) to warm cream at the horizon (#F3E7C8), soft low sunlight from the left, dew. |
| noon | Bright summer noon, deep blue sky (#3E86D6) with towering white cumulus lit warm on top, short soft shadows, cloud shadows moving over the land. |
| golden | Golden hour, warm amber light (#FFD58E) low from the side, long soft shadows, glowing edges on every leaf. |
| sunset | Sunset, violet sky (#4B4F92) to pink (#D9839A) to orange at the horizon (#FFB077), the sun low, warm light on one side of everything. |
| dusk | Dusk, deep indigo sky (#232C5E) with a mauve horizon (#C48E9A), the first lit windows warm against it. |
| night | Calm night, deep blue (#0C1330 to #3B4E86), moonlight, warm lamp-lit windows. |
| newyear | New Year's Eve night, very dark blue-violet sky (#0B0E26 to #3A2F5E), red lanterns glowing, soft smoke from fireworks. |
| winter | Grey winter dawn, pale blue-grey sky (#7D8DB0 to #EADFD8), frost on the ground, breath visible, gentle and still. |
| rain | Soft rain, grey-blue light (#5E6E80 to #B6C0C6), wet ground reflecting the lamps, fine slanting rain. |
| june | Bright June light, pale airy sky (#7FB6E6 to #FFF6DE), sun pouring through windows, warm and hazy. |
| tubes | Indoor night under fluorescent light, cool blue-grey (#1A2238 to #44547A), a few warm accents. |
| lamp | Dark room or hall at night lit by warm desk lamps (#3A2E48 surrounding dark, warm pools of light). |
| metro | Underground station, green-grey light (#2C3438 to #6D7A72), soft overhead strips, a warm glow from the train. |

### CHARACTER

| Key | Block |
| --- | --- |
| BOY | an eight-year-old village boy, small and slight, about four and a half heads tall, short black hair with a cowlick, a wide straw sun hat, a plain yellow short-sleeved shirt, navy shorts, white socks and brown shoes, a gentle quiet face with small dot eyes |
| CHILD | BOY, glowing softly in his own warm June sunlight as if lit by another summer, a faint golden rim around him |
| TEEN13 | a thirteen-year-old boy, slim, short black hair with a cowlick, a blue school tracksuit with a white stripe down the sleeves, carrying a rolled bedroll and an enamel basin |
| TEEN | the same boy at sixteen, taller and thin, glasses, the blue tracksuit with the white stripe |
| STUDENT | the same young man at twenty, glasses, short black hair with a cowlick, an olive hoodie and blue-grey trousers |
| MAN | the same man at twenty-five, glasses, a light blue shirt with the sleeves rolled, dark trousers, a blue lanyard, a little tired in the shoulders |
| GRANDMA | a small village grandmother with a stoop, grey hair in a bun, a dark rose top and a blue apron, a kind face |
| MOM | a young mother, a coral top, hair tied back, a travel bag over her shoulder |
| DAD | a young father, an olive work jacket, strong and quiet |
| PAL | a round-faced boy with a buzz cut in the same blue tracksuit, cheerful |
| GIRL | a young woman with a dark bob, a cream top and a sage skirt |
| ROOMA | a young man with curly hair in a rust top, carrying a guitar |
| ROOMB | a young man with a side parting and glasses in a beige top |
| DOG | a small ginger village dog with a cream belly, darker ears and a curled tail |
| CAT | a grey tabby cat |

Character-sheet prompt, once per key (about three tries each):

> Character turnaround sheet on a plain warm paper background: {CHARACTER}, full body four times
> side by side in the same relaxed standing pose: front, three-quarter, side profile, back; below
> them, the same figure in profile in the eight poses of one walk cycle (contact, down, passing, up,
> twice), the arms swinging opposite to the legs. {STYLE} {NEGATIVE}

The aged sheets (TEEN13, TEEN, STUDENT, MAN) each get BOY's sheet as a reference with
REF_ROLE.grow.

### SET

| Key | Block |
| --- | --- |
| PADDIES | terraced rice paddies in a green valley in southern China, earth ridge paths between the water fields, a big camphor tree on a low ridge, a few white farmhouses with grey tile roofs far off, layered blue hills |
| HILL | a grassy hilltop above the valley, the village and its paddies far below, a dirt road winding out of the valley |
| YARD | a farmhouse yard at night, a white two-storey house with a grey tile roof, red paper couplets with abstract marks on the door, red lanterns, a warm lit window |
| ROAD | the village road of packed earth (#8C7560) between farmhouses and paddies, concrete electricity poles, a bus stop |
| TOWN | a small county-town street, two- and three-storey shops with awnings and blank signboards, bicycles, a school gate at the end |
| SCHOOL | a large county high school: a six-storey white teaching block with rows of windows, a running track and a yard in front |
| DORM | a school dormitory at night, metal bunk beds, towels and basins, a window with the moon |
| CLASS | a classroom at night, rows of desks stacked with books, fluorescent light, a dark window |
| RIVER | a river road on an embankment at sunset, poplar trees, the river shining below |
| EXAM | an exam hall in June, rows of single desks, tall windows full of light, a clock on the wall |
| STATION | a small county railway station in late summer, a low platform, a green passenger train |
| CARRIAGE | inside an old green train carriage, seats facing, a window; outside, paddies or a tunnel |
| GATE | a university gate in the morning, a wide avenue lined with ginkgo trees |
| GINKGO | a campus avenue of tall ginkgo trees in autumn, golden leaves falling, red brick buildings behind |
| UNIDORM | a university dorm room at night, four bunks over desks, a small hotpot steaming on a table |
| LAKE | a campus lake at night, a willow, a bench at the water's edge, still water reflecting lamps |
| FAIR | a big job-fair hall, long rows of booths with blank boards, a crowd in dark suits |
| LIBRARY | a library reading room at night, a long wooden table, green desk lamps, tall dark windows |
| SQUARE | a university square in June, a clock tower and red brick buildings, graduates in black gowns |
| STEPS | the entrance of a subway station at sunset, steps going down, tall buildings behind |
| PLATFORM | a big-city subway platform at rush hour, a long train with lit windows, queues of commuters |
| ROOM | a small rented room at dusk, a narrow bed, a desk, a window full of towers with lit windows, a cat on the sill |
| TOWER | a glass office tower at night, hundreds of windows, rows of lit desks inside |
| OFFICE | an open-plan office at midnight, rows of desks with monitors, chairs, plants, most seats empty |
| LAMPST | an empty city street at night at the foot of the office tower, one street lamp |
| OVERPASS | a pedestrian overpass after rain, its deck wet and shining, rivers of car lights below, towers behind |
| FIELD | the same rice paddies as the opening at sunrise, a long ridge path into the light, the rice moving in the wind, a farmhouse chimney far off |

### Reference roles and continuity

| Key | Line given with the reference picture |
| --- | --- |
| REF_ROLE.part | the part painting (keep its palette, its brushwork, its layers and its light exactly) |
| REF_ROLE.boy | BOY's character sheet (keep his face, his hat, his clothes and his child proportions exactly; he is eight, never older) |
| REF_ROLE.grow | BOY's character sheet (the same person grown older: keep the face shape, the cowlick and the colouring) |
| REF_ROLE.cast | the character sheet of {CHARACTER} (keep the face, the hair and the clothes exactly) |
| REF_ROLE.ref | the reference game's frame (match its composition, its figure size and its depth, not its place) |
| PREV | the previous shot of this same scene (keep the same place, the same light and the same things in it) |

### The session prompts

The build happens in one agent session, as in the post. Its opening prompt (the master context):

> We are making the 337.5 s music film for 《不重逢》 in `bc/`, drawn entirely by Python code
> (skia + numpy) as a hand-painted, low-cortisol 2D storybook seen from the side, in the look of
> the six part paintings and the reference frames in `reference/style-getting-there/frames/`.
> Read `AGENTS.md`, `bc/PLAN.md`, `bc/STORYBOARD.md` and `bc/data/timeline.json` first. Every frame
> is a pure function of the recording's time. Figures follow the motion rules in PLAN.md: arms
> against legs, planted feet, speed from the stride, steps on the beats. Never write lyric text.
> Build the kit first (paint strokes, parallax layers, light and bloom, the figure rig with its
> gait, the dog), prove it on shot S03, then build part 1 shot by shot. After each shot render a
> still, compare it with its key frame and fix what differs before going on.

Each part then starts with a short prompt:

> Part {n}, {name}, {t0} to {t1}: build shots {S..} from STORYBOARD.md on the same kit, with
> the part painting `bc/refs/part{n}.png` and the key frames `bc/refs/S??.png` as the targets.
> Reuse the sets and figures we already have; add only {new sets and figures}.

Phrases for iteration, used the way the post's author describes (look, then say what is off):

| Problem seen | Phrase |
| --- | --- |
| busy, tense | Lower the cortisol: fewer moving things, softer contrast, slower camera, longer holds. |
| cold, flat | Warmer light: raise the bloom on the lit side, add a warm rim to the figures, lift the haze between layers. |
| figure reads as comic | Make him smaller in frame and quieter: smaller eyes, no mouth, the feeling in the posture. |
| same-side swing | His arms must swing opposite to his legs: left arm forward with the right foot. |
| sliding | A planted foot must not move at all against the ground; set the walk speed from the stride. |
| stiff | Ease every pose change over at least eight frames; let the head and hair follow the body late. |
| sudden | Replace the cut with a 1.5 s dissolve and meet the hit with light, not motion. |

## Production

| Step | What | Output | Gate |
| --- | --- | --- | --- |
| 1 look | Six part paintings, one per part, from the part prompts in STORYBOARD.md, about four tries each | `bc/refs/part1.png` to `part6.png` | **Gate 1**: the owner picks the look |
| 2 cast | Fifteen character sheets with walk cycles, about three tries each | `bc/refs/cast_*.png` | **Gate 2**: the owner signs off the figures |
| 3 key frames | One key frame per shot (70), from its prompt with the references named in it, about 1.5 tries each | `bc/refs/S01.png` ... | **Gate 3**: the owner reads a contact sheet of all 70 |
| 4 kit | In the session: painted strokes, layers, light and bloom, the figure rig and gait, the dog; proved on S03 (a walk) and S08 (the shoulder ride) | `bc/kit/`, `bc/proofs/` | a 10 s draft with sound of S03 for the owner |
| 5 parts | Parts 1 to 6 in order, each shot built, compared to its key frame, then the part's draft with sound | `bc/scenes/` | the owner sees each part's draft |
| 6 film | Joins between parts, the whole draft, the checks, the final render | `output/buchongfeng-mv-v3.mp4` | the owner runs the lyric render |

Cost before starting: about 24 + 45 + 105 ≈ 175 image generations for steps 1 to 3. Step 4 is
expected to take the longest, as the post's first chapter did. The pictures in `bc/refs/` are
references; they stay out of the rendered frames.

The code from the paused pencil attempt stays: `bc/kit/` (cast colours, lights, the dog, vehicles,
fireworks), `bc/scenes/s01_dawn.py` and `s02_hill.py`. Its sets and timing carry over; its
figures are replaced by the new rig.

## Checks

| What a viewer would notice | Check |
| --- | --- |
| feet sliding | for every walking figure, the world position of each stance foot varies by under 1 px across its stance |
| 顺拐 | for every gait, the arm swing's phase is the opposite leg's phase (measured from the rig every frame) |
| steps off the music | heel strikes within one frame of a beat (walks) or half beat (runs) |
| pops and holds | `python -m bc.pops` over each part; every jump is a declared dissolve or wipe |
| flashes | mean luma never changes by more than 8 % in one frame outside the two declared whitenings |
| text | no lyric line text in code, data, docs or frames; the picture's only text is the title and the caption |
| sync and container | 10,125 frames from 0, 1920x1080, 30 fps, the recording muxed untouched |
| the look | each shot's still beside its key frame; a 70-tile contact sheet of the whole film |
