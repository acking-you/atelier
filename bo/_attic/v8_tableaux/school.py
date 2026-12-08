"""The county-town school, 71.45 to 127.53: the bus station, the street up to the gate, three
pictures of what school asked of him, the glasses, the dormitory nights, morning exercises,
basketball and bicycles at sunset, the exam, and the papers thrown out of the windows.
"""

from __future__ import annotations

import math

import numpy as np
import skia

from mv.engine.prims import hash01

from . import air, dabs
from .stage import TALL, WIDE, Cam, ease, glow, lerp, motif, seg, stack
from .tableau import Tab, Wall, at, away, beat, bright, glints, greens, sway

TINT_EVE = (1.0, 0.90, 0.82)  # figures in the sunset


# ---- 74.19: up the street to the gate --------------------------------------------------------
def _walkup(c, t, shot):
    go = seg(t, 73.9, 78.6)
    x, y, k = away(at(0.565, 0.97), at(0.597, 0.585), go, 3.1)
    dabs.strip("sch_walk_back").draw(c, x, y, 420 * k, dabs.stepped(t, 74.19, 4, 8))
    sway(c, t, shot, rule=greens(0.0, 0.62), n=500, amp=3.0, period=3.2)


# ---- 82.59: the dormitory -----------------------------------------------------------------
def _moon(fx, fy, r=300):
    def over(c, t, shot):
        glow(c, *at(fx, fy), r, (0.75, 0.84, 1.0), 0.13 + 0.03 * math.sin(t * 0.9))

    return over


# ---- 89.8: morning exercises ---------------------------------------------------------------
def _drill(c, t, shot):
    air.shade(c, lerp(-500, 2900, seg(t, 90.5, 97.5)), 900, 760, 240, 0.15)


# ---- 96.12: the court at sunset --------------------------------------------------------------
def _hoops(c, t, shot):
    # the school building's shadow creeps over the court
    u = seg(t, 96.12, 100.4)
    edge = lerp(0.30, 0.50, u) * WIDE
    sh = skia.GradientShader.MakeLinear(
        [skia.Point(edge - 120, 0), skia.Point(edge + 160, 0)],
        [skia.Color(70, 60, 120, 60), skia.Color(70, 60, 120, 0)],
    )
    c.drawRect(
        skia.Rect.MakeLTRB(0, 0.66 * TALL, edge + 160, TALL),
        skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kMultiply),
    )
    glow(c, *at(0.60, 0.42), 520, (1.0, 0.72, 0.42), 0.15)


# ---- 100.36: two bicycles down the river road ---------------------------------------------
def _ride(c, t, shot):
    glints(c, t, shot, bright(0.50, 0.66, 0.0, 0.45), n=380, bright_=0.68)
    glow(c, *at(0.275, 0.415), 480, (1.0, 0.78, 0.45), 0.24)
    go = seg(t, 99.6, 104.4)
    lead = 0.10 * ease(seg(t, 101.3, 102.6))  # the friend pulls ahead
    turn = (t - 100.36) * 30 / 3
    for who, side, ahead, tint in (
        ("sch_ride_back_t", 0.085, 0.0, TINT_EVE),
        ("sch_ride_back_p", -0.085, lead, TINT_EVE),
    ):
        x, y, k = away(at(0.555, 0.985), at(0.493, 0.505), min(1.0, go + ahead), 3.3)
        pose = int(turn) % 4
        if who.endswith("_p") and 101.8 <= t < 102.5:  # he looks back over his shoulder
            pose = 4 + int(turn) % 2
        dabs.strip(who).draw(
            c, x + side * WIDE * k, y, 560 * k, (pose + 0.5) / 6, loop=False, tint=tint
        )
    sway(c, t, shot, rule=greens(0.5), n=600, amp=3.5, period=2.6)


# ---- 103.08: the race, side on -------------------------------------------------------------
def race_motif() -> np.ndarray:
    """The river at sunset with the road along its bank in front of it, side on: the river study,
    and below it a verge of grass and the road's dusk-coloured surface (taken from the study of
    the same road seen from behind)."""
    m = motif("sch_river_far").copy()
    h, w = m.shape[:2]
    road = motif("sch_river_back")[
        int(0.70 * h) : int(0.86 * h), int(0.42 * w) : int(0.70 * w)
    ].reshape(-1, 3)
    rng = np.random.default_rng(11)
    y0 = int(0.715 * h)
    rows = np.linspace(0, 1, h - y0)[:, None, None]
    base = np.median(road, 0)[None, None, :] * (0.94 + 0.12 * rows)
    m[y0:] = np.clip(base + rng.normal(0, 5, (h - y0, w, 3)), 0, 255).astype(np.uint8)
    # the verge between the water and the road: tufts of dusk-coloured grass, uneven, some tall
    from scipy import ndimage

    lump = (
        ndimage.gaussian_filter1d(rng.normal(0, 1, w), 22) * 40
        + ndimage.gaussian_filter1d(rng.normal(0, 1, w), 3) * 9
    )
    tall = (rng.random(w) < 0.02) * rng.uniform(10, 34, w)
    top = (y0 - 12 - np.clip(lump, -8, 30) - ndimage.maximum_filter1d(tall, 5)).astype(int)[None, :]
    yy = np.arange(h)[:, None]
    verge = (yy >= top) & (yy < y0 + 4)
    depth = np.clip((yy - top) / 30.0, 0, 1)[..., None]
    grass = (
        np.array([112, 118, 84]) * (1 - depth)
        + np.array([70, 80, 86]) * depth
        + rng.normal(0, 12, (h, w, 1))
        + rng.normal(0, 6, (h, w, 3))
    )
    m[verge] = np.clip(grass, 0, 255).astype(np.uint8)[verge]
    return m


race_motif.rev = 3


def _streaks(c, t, y0, y1, n, speed, cols, seed, length=150.0, width=9.0, alpha=0.8):
    """What is close to a camera that travels: strokes that stream past to the left."""
    span = WIDE + 2 * length
    for i in range(n):
        h = hash01(np.arange(4) + i * 17 + seed * 911)
        sp = speed * (0.7 + 0.6 * h[1])
        x = span - (h[0] * span + t * sp) % span - length
        y = lerp(y0, y1, h[2])
        ln = length * (0.5 + h[3]) * sp / speed
        dabs.dab(
            c,
            x,
            y,
            x + ln,
            y - 3 + 6 * h[1],
            width * (0.6 + 0.8 * h[2]),
            cols[i % len(cols)],
            i + seed,
            alpha,
        )


def _race(c, t, shot):
    glints(c, t, shot, bright(0.56, 0.69), n=420, bright_=0.70, gain=0.6)
    glow(c, *at(0.845, 0.49), 520, (1.0, 0.76, 0.42), 0.26)
    _streaks(
        c,
        t,
        0.74 * TALL,
        0.86 * TALL,
        26,
        2300.0,
        [(0.74, 0.60, 0.70), (0.86, 0.70, 0.72), (0.62, 0.52, 0.68)],
        3,
        width=7.0,
        alpha=0.55,
    )
    turn = int((t - 103.08) * 30 / 2)
    fx = 0.60 + 0.02 * math.sin(t * 1.3)
    dabs.strip("sch_ride_side_p").draw(
        c, fx * WIDE, 0.795 * TALL, 380, (turn % 6 + 0.5) / 6, loop=False, tint=TINT_EVE
    )
    hx = lerp(0.24, 0.79, ease(seg(t, 103.5, 105.9)))  # he stands on the pedals and passes
    dabs.strip("sch_ride_side_t").draw(
        c, hx * WIDE, 0.855 * TALL, 440, ((turn + 2) % 6 + 0.5) / 6, loop=False, tint=TINT_EVE
    )
    _streaks(
        c,
        t,
        0.865 * TALL,
        0.93 * TALL,
        30,
        3300.0,
        [(0.30, 0.42, 0.30), (0.42, 0.52, 0.34), (0.88, 0.80, 0.66)],
        5,
        length=230.0,
        width=16.0,
        alpha=0.9,
    )


# ---- 106.32: he looks back; the child stands on the road ---------------------------------------
def _glance(c, t, shot):
    k = 0.5 + 0.5 * math.sin((t - 106.32) * 2.4)
    glow(c, *at(0.357, 0.455), 150, (1.0, 0.88, 0.55), 0.30 + 0.14 * k)
    glints(c, t, shot, bright(0.44, 0.62, 0.36, 0.8), n=260, bright_=0.68)
    dabs.falling(
        c,
        t,
        (0.0, 0.0, 0.5 * WIDE, 0.7 * TALL),
        7,
        [(0.83, 0.62, 0.25), (0.75, 0.66, 0.3)],
        11.0,
        fall=5.0,
        drift=40.0,
        seed=4,
    )


# ---- 107.53: the exam ---------------------------------------------------------------------
def _hall(c, t, shot):
    air.motes(c, t, (0.02 * WIDE, 0.2 * TALL, 0.5 * WIDE, 0.8 * TALL), 46, seed=2, size=4.5)
    air.motes(c, t, (0.62 * WIDE, 0.2 * TALL, 0.98 * WIDE, 0.75 * TALL), 30, seed=5, size=4.0)


def _face(c, t, shot):
    glow(c, *at(0.82, 0.40), 420, (1.0, 0.95, 0.78), 0.10 + 0.04 * math.sin(t * 3.1))
    air.motes(c, t, (0.60 * WIDE, 0.15 * TALL, WIDE, 0.75 * TALL), 22, seed=7, size=4.0)


CLOCK = (0.497, 0.420, 372.0)  # the clock's middle on its canvas, and its face's radius


def _tick(c, t, shot):
    """The clock in the last bar of the exam: the hands are ours. The second hand steps once a
    beat and stands on twelve when the bell goes (116.42); a ceiling fan's shadow turns over
    the sunlit wall."""
    cx, cy = at(CLOCK[0], CLOCK[1])
    r = CLOCK[2]
    # the fan's shadow: three soft blades turning
    spin = t * 2.4
    blade = skia.Paint(
        AntiAlias=True, Color=skia.Color(90, 80, 130, 30), BlendMode=skia.BlendMode.kMultiply
    )
    blade.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))
    fx, fy = at(0.80, 0.30)
    for q in range(3):
        a = spin + q * 2.094
        path = skia.Path()
        path.moveTo(fx, fy)
        path.lineTo(fx + math.cos(a - 0.2) * 700, fy + math.sin(a - 0.2) * 520)
        path.lineTo(fx + math.cos(a + 0.2) * 700, fy + math.sin(a + 0.2) * 520)
        path.close()
        c.drawPath(path, blade)
    left = max(0, round((116.42 - t) / 0.5555556 + 0.499))  # beats still to go to the bell
    sec = -left / 60.0
    minute = sec / 60.0
    for turn, ln, wd, col in (
        (4.985 / 12, 0.50, 17.0, (0.20, 0.18, 0.24)),
        (minute, 0.76, 11.0, (0.20, 0.18, 0.24)),
        (sec, 0.84, 5.0, (0.78, 0.22, 0.18)),
    ):
        a = turn * 2 * math.pi - math.pi / 2
        dabs.dab(
            c,
            cx - math.cos(a) * r * 0.10,
            cy - math.sin(a) * r * 0.10,
            cx + math.cos(a) * r * ln,
            cy + math.sin(a) * r * ln,
            wd,
            col,
            int(wd),
        )
    dabs.dab(c, cx - 1, cy, cx + 1, cy, 26.0, (0.20, 0.18, 0.24), 2)


# ---- 118.64: the papers ---------------------------------------------------------------------
HANDS = [
    (fx, 0.50)
    for fx in (0.14, 0.20, 0.245, 0.30, 0.42, 0.475, 0.525, 0.58, 0.70, 0.76, 0.805, 0.86)
]


def _fling(c, t, shot):
    air.sheets(
        c,
        t,
        beat(119.1) - 0.05,
        [at(*h) for h in HANDS],
        n=120,
        up=1500.0,
        drift=120.0,
        size=46.0,
        seed=3,
    )


def sky_motif() -> np.ndarray:
    return stack(motif("sch_sky_b"), motif("sch_sky_a"))


sky_motif.rev = 1
SKY_TALL = 2 * TALL - round(150 * WIDE / 1672) + 0  # set from the canvas when it is drawn


def _sky_cam(t, shot, w, h):
    u = ease(seg(t, 121.3, 126.9))
    return Cam(w / 2, lerp(h - 0.52 * TALL, 0.44 * TALL, u), lerp(0.80, 1.0, u) * w)


def _sky(c, t, shot):
    w, h = shot.size()
    top = h - TALL  # where the building's own study begins
    mouths = [
        (fx * WIDE, top + fy * TALL)
        for fy in (0.435, 0.50, 0.565)
        for fx in np.linspace(0.15, 0.85, 12)
    ]
    air.sheets(c, t, 120.2, mouths, n=380, up=1150.0, drift=150.0, size=17.0, seed=9, wings=2.5)
    air.sheets(c, t, 121.6, mouths, n=200, up=1500.0, drift=-110.0, size=15.0, seed=12, wings=2.2)


SHOTS = [
    Tab(
        71.45,
        "station",
        ("sch_arrive_a", (72.3, "sch_arrive_b", 0.7)),
        cam=((0.47, 0.5, 0.94), (0.52, 0.5, 1.0)),
        enter=0.7,
    ),
    Tab(
        74.19,
        "walkup",
        ("sch_street",),
        cam=((0.56, 0.52, 1.0), (0.585, 0.50, 0.80)),
        enter=0.7,
        over=_walkup,
        strokes=True,
    ),
    Wall(
        77.77,
        "pains",
        (
            ("sch_pan_rank", (0.0, 0.10, 1.0, 0.93), (0.085, 0.165, 0.325, 0.835), 77.82, 0.6),
            ("sch_pan_eye", (0.02, 0.0, 0.42, 1.0), (0.380, 0.165, 0.620, 0.835), beat(78.75), 0.6),
            (
                "sch_pan_bldg",
                (0.0, 0.10, 1.0, 0.93),
                (0.675, 0.165, 0.915, 0.835),
                beat(79.75),
                0.6,
            ),
        ),
        grey=True,
        enter=0.5,
    ),
    Tab(
        80.61,
        "eyetest",
        ("sch_eyetest_a", (beat(81.2), "sch_eyetest_b")),
        cam=((0.55, 0.5, 0.92), (0.6, 0.48, 0.84)),
        enter=0.5,
    ),
    Tab(
        82.59,
        "dorm",
        ("sch_dormwide_a", (beat(84.5), "sch_dormwide_b")),
        cam=((0.5, 0.5, 1.0), (0.42, 0.5, 0.86)),
        enter=0.7,
        over=_moon(0.615, 0.40),
        sweep=(-1.0, 0.06),
    ),
    Tab(
        85.31,
        "bunks",
        ("sch_bunks_a", (beat(85.9), "sch_bunks_b")),
        cam=((0.5, 0.5, 0.94), (0.5, 0.5, 1.0)),
        over=_moon(0.55, 0.36, 260),
    ),
    Tab(
        87.02,
        "study",
        ("sch_study_a", (beat(88.1), "sch_study_b"), (beat(89.4), "sch_study_a")),
        cam=((0.5, 0.5, 1.0), (0.56, 0.52, 0.86)),
        enter=0.6,
    ),
    Tab(
        89.8,
        "drill_near",
        ("sch_drill_a",),
        cam=((0.5, 0.52, 0.74), (0.5, 0.5, 1.0)),
        enter=0.6,
        sweep=(0.1, -1.0),
    ),
    Tab(
        91.97,
        "drill_far",
        ("sch_drill_b",),
        cam=((0.5, 0.56, 0.78), (0.5, 0.5, 1.0)),
        enter=0.9,
        sweep=(0.1, -1.0),
        over=_drill,
    ),
    Tab(
        96.12,
        "hoops",
        ("sch_hoops_a", (beat(98.2), "sch_hoops_b")),
        cam=((0.5, 0.5, 1.0), (0.58, 0.52, 0.88)),
        enter=0.7,
        over=_hoops,
    ),
    Tab(
        100.36,
        "ride",
        ("sch_river_back",),
        cam=((0.52, 0.52, 1.0), (0.49, 0.5, 0.86)),
        enter=0.7,
        over=_ride,
        strokes=True,
    ),
    Tab(
        103.0828,
        "race",
        ("sch_river_far",),
        cam=((0.47, 0.50, 0.92), (0.53, 0.50, 0.92)),
        over=_race,
        strokes=True,
        src=race_motif,
    ),
    Tab(
        106.32,
        "glance",
        ("sch_glance_a",),
        cam=((0.5, 0.5, 1.0), (0.44, 0.48, 0.80)),
        enter=0.5,
        over=_glance,
        strokes=True,
    ),
    Tab(
        107.5272,
        "hall",
        ("sch_hall_a", (beat(109.75), "sch_hall_b"), (beat(111.0), "sch_hall_a")),
        cam=((0.5, 0.5, 1.0), (0.5, 0.46, 0.86)),
        enter=0.8,
        over=_hall,
    ),
    Tab(
        111.97,
        "face",
        ("sch_face_a", (beat(113.6), "sch_face_b")),
        cam=((0.5, 0.5, 1.0), (0.52, 0.48, 0.92)),
        over=_face,
    ),
    Tab(114.1939, "tick", ("sch_tick_a",), cam=((0.5, 0.47, 1.0), (0.5, 0.45, 0.86)), over=_tick),
    Tab(
        116.4161,
        "bell",
        ("sch_face_b", (beat(116.9), "sch_bell_b")),
        cam=((0.52, 0.48, 0.92), (0.5, 0.5, 1.0)),
        over=_face,
    ),
    Tab(
        118.64,
        "fling",
        ("sch_fling_a", (beat(119.1), "sch_fling_b")),
        cam=((0.5, 0.56, 0.84), (0.5, 0.46, 1.0)),
        enter=0.5,
        over=_fling,
    ),
    Tab(
        120.86,
        "sky",
        ("sch_sky_a",),
        cam=_sky_cam,
        enter=0.6,
        over=_sky,
        src=sky_motif,
        tall=2 * 1350 - 215,
        sweep=(0.05, -1.0),
    ),
]
