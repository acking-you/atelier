# bc.kit: the painting kit of 《不重逢》 version 4

The look is the reference's (`reference/style-getting-there/`): a storybook game seen from the
side, small round figures in big warm places. The kit gets there by painting every solid thing as
a **relief** (its colours and its height toward the viewer) and lighting it with the place's
`Light`, so that people, trees, houses and furniture are all lit by the same sun, throw soft
shadows on one another and bloom where the light is strong. `bc/_review/v4_look_*.jpg` and
`v4_kit*.jpg` (render them with the proofs below) show what it gives.

| Module | What |
| --- | --- |
| `core.py` | frame constants, easing, hashes and noise (`rnd`, `vn`, `fbm2`), geometry, colour (`hexc`, `mix`, `shade`) |
| `light.py` | `Light` and the named `LIGHTS` (predawn, dawn, morning, noon, golden, sunset, dusk, night, newyear, mist, winter, tubes, june, lamp); `mix_light`, `light_path`, `L.but(...)` |
| `relief.py` | `Relief`: `ball`, `limb`, `box`, `slab`, `dab`, `line`, `field`, `ramp`, `part(z)`, the colour canvas `R.c`, the emissive canvas `R.e`, `shade(L, ...)` |
| `stage.py` | `Frame` (camera, parallax layers, `sprite`, `relief`, `lit`, `blit`, the finish), `Cam`, `band` (wide strips in seamless chunks) |
| `figure.py` | `Look`, `Pose`, `figure()`, acting (`sit`, `crouch`, `wave`, `look_toward`, `alive`, `hand_at`, `mixp`, `bump`) |
| `gait.py` | `gait()` (walk, hurried walk, run), `speed_keys`, `dist_keys`, `const_speed` |
| `cast.py` | the film's people: `BOY`, `him(age)`, `GRANDMA`, `GRANDMA_OLD`, `PAL`, `PAL17`, `GIRL`, `ROOM_A`, `ROOM_B`, `crowd_look(i)`, `HEIGHT`, `height_of(age)` |
| `nature.py` | `sky`, `sun`, `moon`, `stars`, `cloud(s)`, `mountains`, `hills`, `tree`, `bush`, `ground`, `paddies`, `fringe`, `mist`, `grass_tufts` |
| `build.py` | `house`, `block` (any plastered building), `window`, `tiles`, `wall_texture`, `bus_stop`, `boulder`, `stool`, `lamp_post` |
| `room.py` | `shell` (a room like a doll's house), `through` (paint what a window shows), furniture (`bunk`, `desk`, `chair`, `table`, `bench`, `shelf`, `door`, `bed`, `board`, `clock`), `tube_light`, `lamp_glow`, `sun_patch` |
| `props.py` | things held: `egg`, `stick`, `suitcase`, `phone`, `lantern`, `basin`, `folder`, `paper`, `net`, `guitar`, `earphones`, `books`, `fan`, `marker`, `bag`; `standing()` |
| `vehicle.py` | `bus`, `wheel` |
| `fx.py` | `rays`, `motes`, `fireflies`, `falling`, `snowfall`, `birds`, `dragonflies`, `steam`, `lens_glow` |
| `paint.py` | plain skia helpers: `fill`, `lin`, `rad`, `stroke`, `glow`, `oval`, `clip_to`, `layer_alpha` |

## How a picture is made

```python
def shot(F):
    L = LIGHTS["golden"]
    F.light = L                                  # the finish (grade, bloom) uses it
    F.cam = Cam(960.0, 540.0, 1.0)               # world point at the frame's centre, zoom
    with F.layer(0.0):                           # parallax 0: the sky does not pan
        nature.sky(F, -200, 660, L); nature.sun(F, 1620, 540, 26, L)
    with F.layer(0.5):                           # a middle distance
        band(F, "fields", -2000, 6000, 712, 880, nature.paddies(L, 722, 868, 4), relief=True, paint=0.8)
    with F.layer(1.0):                           # the plane people walk on
        band(F, "ground", -2000, 6000, 820, 1100, nature.ground(L, 868, 46, 6), relief=True, paint=0.7)
        F.blit(build.house(F, 380, 230, L, seed=7), 420, 866)
        g = gait(F.t, 300.0, speed_keys([(10.0, 0.0), (11.5, 80.0)]), BOY, 172.0)
        figure(F, g.x, 884.0, 172.0, g.pose, BOY)
    with F.layer(1.35):                          # dark growth in front of the lens
        band(F, "fringe", -2000, 6000, 880, 1300, nature.fringe(L, 1110, 200, 7), relief=True, rim=1.6)
    with F.screen():                             # 1080p screen units
        fx.rays(F, 1620, 540, L); fx.motes(F, 80, (0, 300, 1920, 1000), L)
```

- **World units** are the pixels of the 1920x1080 frame at zoom 1 on layer 1. y grows DOWN.
- **Static things are sprites.** `F.relief(key, w, h, build, L, ox, oy, **shade)` paints a relief
  once per key and light and keeps it; every kit painter that returns a Sprite does this. Its key
  must name everything the picture depends on. Never rebuild a big relief every frame: a frame
  should cost well under 1.5 s once its sprites exist.
- **Figures are lit live** (`figure()` builds a small relief every frame), and so are things held
  in a hand (pass `props={"hand_r": lambda R, J: ...}`; `pad` gives the relief more room).
- **A new set piece** is a function that paints into a `Relief`: big flat forms with `box`/`slab`
  (give them a `bevel`), round ones with `ball`, long ones with `limb`, things set INTO a wall in a
  `part` of lower `z`, things standing proud in a `part` of higher `z` (the difference is what throws
  the shadow), small relief with `dab`/`line`, flat paint straight on `R.c`, light on `R.e`. A
  ground seen from above gets `R.ramp(1.3, y0)` so that it faces the sky. `paint=0.6..1.5` in the
  shade arguments gives the brushed look; `fog` sends a far thing into the air.
- **Sprites are per light.** `band()` and the sprite painters key their pictures by the light they
  are given (`F.light` if none is passed). A light that changes a little every frame would repaint
  every sprite every frame: change the light of a place across a dissolve (`scenes/_util.relight`),
  or pass the painters one fixed `L` and vary only the frame's finish.
- **Light.** Pick a `LIGHTS` entry or vary one with `.but()`. `dir` points toward the key light
  (x right, y down, z to the viewer); the sun rises on the LEFT of the picture and sets on the
  RIGHT. Lamps and windows are emissive (`R.e`) plus a `glow` laid in the scene.
- **Determinism.** Everything is a function of `F.t`. No state between frames, no wall clock, no
  unseeded randomness: use `rnd(seed, i)` and the fx functions.

## Proofs and checks

```bash
.venv/bin/python -m bc.still --proof look --t 0 --scale 1 --out bc/_review/v4_look_dawn.jpg   # t 0..7: lights
.venv/bin/python -m bc.still --proof kit --t 1 --scale 1 --out bc/_review/v4_kit1.jpg        # rooms, props, bus
.venv/bin/python -m bc.still --proof cast --t 0.0 --scale 1 --out bc/_review/v4_cast0.jpg    # t 0..4 pages
.venv/bin/python -m bc.still --proof walk --strip 2.0 --n 8 --step 2 --out bc/_review/walk.jpg
.venv/bin/python -m bc.checks          # feet that do not slide, arms against legs, steps on the beat
```
