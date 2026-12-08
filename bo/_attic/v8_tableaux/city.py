"""Graduation and the city, 198.64 to 278.08: the photograph and the caps, the parting, the
subway and the child on the platform, three pictures of what the city gave him, the towers of
lit windows, the office at midnight, the child under the street lamp, and the footbridge where
the child gives him the straw hat.
"""

from __future__ import annotations

import math

import numpy as np
import skia

from mv.engine.prims import hash01

from . import air, dabs
from .stage import TALL, WIDE, Cam, clamp, ease, glow, lerp, seg, wash
from .tableau import BEAT, BEAT0, Tab, Wall, at, beat, bright, glints

SCREEN = skia.BlendMode.kScreen


# ---- 198.64: graduation ------------------------------------------------------------------------
def _flash(F, t, shot):
    """The photograph is taken on a beat: one white flash."""
    a = 1 - seg(t, beat(200.86), beat(200.86) + 0.30)
    if t >= beat(200.86) and a > 0:
        wash(F.c, (1.0, 1.0, 1.0), 0.85 * a * a, mode=SCREEN)


def _caps(c, t, shot):
    air.sheets(
        c,
        t,
        202.75,
        [at(0.30, 0.25), at(0.5, 0.2), at(0.68, 0.25)],
        n=9,
        up=820.0,
        drift=60.0,
        size=58.0,
        seed=4,
        col=(0.16, 0.14, 0.22),
    )


# ---- 216.42: the subway -------------------------------------------------------------------------
def _child(fx, fy, r, until=1e9, a=0.22):
    def over(c, t, shot):
        if t < until:
            glow(c, *at(fx, fy), r, (1.0, 0.86, 0.52), a + 0.07 * math.sin(t * 2.6))

    return over


# ---- 236.42: the towers -------------------------------------------------------------------------
COLS, ROWS = 34, 21  # windows across the canvas, and down it
PITCH = (WIDE / COLS, TALL / ROWS)
HIS = (17, 10)  # his window
BIG = 2  # the towers' canvas is painted twice the usual size


def _cells():
    ids = np.arange(COLS * ROWS)
    lit = hash01(ids, 11) < 0.56
    warm = hash01(ids, 12) < 0.72
    lit[HIS[1] * COLS + HIS[0]] = warm[HIS[1] * COLS + HIS[0]] = True
    gap = np.isin(ids % COLS, (8, 26))  # the sky between two towers
    return lit & ~gap, warm, gap


def _desk(c, x, y, w, h, dark):
    """A window's worker, side on: the chair's back, a body bent a little toward the desk, the
    head, an arm out to the keys, the desk, and the bright screen he faces."""
    p = skia.Paint(AntiAlias=True, Color=dark)
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.17, y + h * 0.48, x + w * 0.21, y + h), p)
    body = skia.Path()
    body.addPoly(
        [
            skia.Point(x + w * 0.24, y + h),
            skia.Point(x + w * 0.26, y + h * 0.52),
            skia.Point(x + w * 0.40, y + h * 0.46),
            skia.Point(x + w * 0.46, y + h),
        ],
        True,
    )
    c.drawPath(body, p)
    c.drawCircle(x + w * 0.385, y + h * 0.30, h * 0.135, p)
    arm = skia.Paint(
        AntiAlias=True,
        Color=dark,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=h * 0.085,
        StrokeCap=skia.Paint.kRound_Cap,
    )
    c.drawLine(x + w * 0.40, y + h * 0.58, x + w * 0.60, y + h * 0.70, arm)
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.52, y + h * 0.74, x + w * 0.98, y + h * 0.80), p)
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.76, y + h * 0.58, x + w * 0.79, y + h * 0.76), p)
    c.drawRect(
        skia.Rect.MakeLTRB(x + w * 0.70, y + h * 0.30, x + w * 0.86, y + h * 0.60),
        skia.Paint(AntiAlias=True, Color=skia.Color(214, 232, 255)),
    )


def _draw_towers(figures: bool) -> np.ndarray:
    s = BIG
    surf = skia.Surface(WIDE * s, TALL * s)
    c = surf.getCanvas()
    c.scale(s, s)
    lit, warm, gap = _cells()
    if figures:
        c.clear(skia.Color(196, 202, 222))
    else:
        c.clear(skia.Color(22, 28, 66))
        for k, (a, b, col) in enumerate(
            ((0, 11, (38, 44, 92)), (13, 34, (44, 48, 100)), (35, 46, (34, 40, 86)))
        ):
            c.drawRect(
                skia.Rect.MakeLTRB(a * PITCH[0], 0, b * PITCH[0], TALL),
                skia.Paint(Color=skia.Color(*col)),
            )
    for j in range(ROWS):
        for i in range(COLS):
            k = j * COLS + i
            x, y = i * PITCH[0] + 9, j * PITCH[1] + 10
            w, h = PITCH[0] - 18, PITCH[1] - 19
            if figures:  # the same worker in every place, the walls gone
                if not gap[k]:
                    _desk(c, x, y, w, h, skia.Color(44, 50, 96))
                    c.drawRect(
                        skia.Rect.MakeLTRB(x, y + h, x + w, y + h + 3),
                        skia.Paint(Color=skia.Color(120, 128, 168)),
                    )
                continue
            if gap[k]:
                continue
            if not lit[k]:
                c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(Color=skia.Color(18, 24, 58)))
                continue
            col = skia.Color(255, 214, 122) if warm[k] else skia.Color(206, 226, 255)
            c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(Color=col))
            _desk(c, x, y, w, h, skia.Color(60, 44, 60) if warm[k] else skia.Color(40, 50, 90))
    return np.asarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[
        ..., :3
    ].copy()


def towers_motif() -> np.ndarray:
    return _draw_towers(False)


def rows_motif() -> np.ndarray:
    return _draw_towers(True)


towers_motif.rev = rows_motif.rev = 3


def _towers_cam(t, shot, w, h):
    """From his window out to the whole grid; at the end back toward his window."""
    cx, cy = (HIS[0] + 0.5) * PITCH[0] * BIG, (HIS[1] + 0.5) * PITCH[1] * BIG
    near, whole = Cam(cx, cy, 0.14 * w), Cam(w / 2, h / 2, w)
    out = near.mix(whole, ease(seg(t, 236.4161, 242.6)) ** 0.85)
    # among the rows the camera goes in until the marks are people, and on toward his window
    rows = Cam(lerp(w / 2, cx, 0.7), lerp(h / 2, cy, 0.7), 0.40 * w)
    back = Cam(cx, cy, 0.26 * w)
    return out.mix(rows, ease(seg(t, 243.0, 245.4))).mix(back, ease(seg(t, 246.2, 247.9)) ** 1.4)


def _towers(c, t, shot):
    """Windows go dark and others light up, a few on every beat."""
    if not (t < 243.14 or t > 246.4 + 0.8):
        return
    lit, warm, gap = _cells()
    n = math.floor((t - BEAT0) / BEAT)
    age = (t - BEAT0) / BEAT - n
    for back in range(0, 14):
        beat_n = n - back
        if beat_n * BEAT + BEAT0 < 236.4161:
            break
        for q in range(6):
            k = int(hash01(beat_n * 31 + q, 7) * COLS * ROWS)
            i, j = k % COLS, k // COLS
            if gap[k] or (
                abs(i - HIS[0]) < 7 and abs(j - HIS[1]) < 5
            ):  # never beside his own window
                continue
            a = clamp((back + age) / 0.5) if back == 0 else 1.0
            x, y = (i * PITCH[0] + 9) * BIG, (j * PITCH[1] + 10) * BIG
            w, h = (PITCH[0] - 18) * BIG, (PITCH[1] - 19) * BIG
            on = not lit[k]
            col = ((1.0, 0.84, 0.48) if q % 3 else (0.80, 0.89, 1.0)) if on else (0.08, 0.10, 0.24)
            for r in range(3):
                yy = y + h * (0.2 + 0.3 * r)
                dabs.dab(c, x + 6, yy, x + w - 6, yy + 2, h * 0.42, col, k + r, a)
            if on:  # and the worker in it: body, head, desk, screen
                ink = (0.22, 0.17, 0.26)
                dabs.dab(
                    c, x + w * 0.33, y + h * 0.56, x + w * 0.35, y + h * 0.96, h * 0.30, ink, k, a
                )
                dabs.dab(
                    c,
                    x + w * 0.38,
                    y + h * 0.30,
                    x + w * 0.39,
                    y + h * 0.31,
                    h * 0.27,
                    ink,
                    k + 1,
                    a,
                )
                dabs.dab(
                    c,
                    x + w * 0.52,
                    y + h * 0.77,
                    x + w * 0.96,
                    y + h * 0.77,
                    h * 0.08,
                    ink,
                    k + 2,
                    a,
                )
                dabs.dab(
                    c,
                    x + w * 0.78,
                    y + h * 0.36,
                    x + w * 0.78,
                    y + h * 0.54,
                    h * 0.16,
                    (0.86, 0.92, 1.0),
                    k + 3,
                    a,
                )


# ---- 247.5: the office, the street below ---------------------------------------------------------
def _office(c, t, shot):
    glow(
        c,
        *at(0.515, 0.615),
        260,
        (0.75, 0.88, 1.0),
        0.13 + 0.03 * math.sin(t * 6.0) * math.sin(t * 1.3),
    )


def _wet(n=110, drops=18, y0=0.62, slant=0.16, wind=None):
    """Light rain on the footbridge and rings on its wet deck; wind(t) 0..1 blows it sideways."""

    def over(c, t, shot):
        w = wind(t) if wind else 0.0
        air.ripples(c, t, (0, y0 * TALL, WIDE, TALL), drops, seed=3, col=(1.0, 0.92, 0.75))
        air.rain(
            c,
            t,
            (-500, -100, WIDE + 500, TALL + 100),
            n + int(160 * w),
            seed=2,
            slant=slant + 1.5 * w,
            length=52.0 + 60 * w,
            alpha=0.34 + 0.2 * w,
        )

    return over


def _lamp_child(c, t, shot):
    _wet(90, 22, 0.40)(c, t, shot)
    glow(c, *at(0.515, 0.36), 240, (1.0, 0.86, 0.5), 0.20 + 0.06 * math.sin(t * 2.4))


def _below(c, t, shot):
    _wet(90, 26, 0.45)(c, t, shot)
    glow(c, *at(0.51, 0.42), 330, (1.0, 0.86, 0.5), 0.20 + 0.06 * math.sin(t * 2.4))


def _bridge(c, t, shot):
    glints(c, t, shot, bright(0.66, 1.0), n=420, bright_=0.55, gain=0.8)
    _wet(100, 20, 0.70)(c, t, shot)


def _far(c, t, shot):
    glints(c, t, shot, bright(0.58, 1.0), n=420, bright_=0.55, gain=0.8)
    _wet(100, 20, 0.60)(c, t, shot)
    glow(c, *at(0.327, 0.50), 190, (1.0, 0.86, 0.5), 0.26 + 0.08 * math.sin(t * 2.4))


def _gust(t):
    return ease(seg(t, 275.86, 277.9))


def _wind(c, t, shot):
    g = _gust(t)
    glints(c, t, shot, bright(0.80, 1.0), n=300, bright_=0.55, gain=0.8 + g)
    _wet(100, 18, 0.82, wind=_gust)(c, t, shot)
    glow(c, *at(0.30, 0.60), 260 + 500 * g, (1.0, 0.88, 0.55), 0.22 + 0.30 * g)
    dabs.falling(
        c,
        t,
        (0, 0, WIDE, TALL),
        int(26 * g),
        [(0.98, 0.82, 0.3), (1.0, 0.9, 0.6)],
        15.0,
        fall=2.4,
        drift=-900.0,
        seed=7,
        sway=12.0,
        turn=4.0,
        alpha=g,
    )


def _wind_light(F, t, shot):
    """The light gathers toward the hit at 278.08."""
    g = ease(seg(t, 276.6, 278.08))
    wash(F.c, (1.0, 0.92, 0.70), 0.55 * g * g, mode=SCREEN)


SHOTS = [
    Tab(
        198.6383,
        "photo",
        ("cty_photo_a", (beat(199.75), "cty_photo_b")),
        cam=((0.5, 0.5, 1.0), (0.5, 0.48, 0.86)),
        enter=0.7,
        lit=_flash,
    ),
    Tab(
        203.0828,
        "caps",
        ("cty_caps_a", (beat(204.2), "cty_caps_b")),
        cam=((0.5, 0.52, 0.92), (0.5, 0.46, 1.0)),
        over=_caps,
    ),
    Tab(
        206.42,
        "huddle",
        ("cty_huddle_a", (beat(207.53), "cty_huddle_b")),
        cam=((0.5, 0.5, 0.92), (0.5, 0.5, 1.0)),
    ),
    Tab(
        209.75,
        "parting",
        ("cty_part_a", (210.6, "cty_part_b", 1.2)),
        cam=((0.5, 0.5, 1.0), (0.56, 0.5, 0.88)),
        enter=0.6,
    ),
    Tab(211.97, "wave", ("cty_wave_a",), cam=((0.5, 0.5, 1.0), (0.48, 0.5, 0.94))),
    Tab(
        213.08, "sunset", ("cty_sunset_a",), cam=((0.56, 0.52, 0.86), (0.6, 0.54, 0.74)), enter=0.5
    ),
    Tab(
        214.19,
        "steps",
        ("cty_steps_a", (beat(215.3), "cty_steps_b")),
        cam=((0.5, 0.46, 0.92), (0.5, 0.56, 0.92)),
        enter=0.5,
        sweep=(0.05, 1.0),
    ),
    Tab(
        216.4161,
        "platform",
        ("cty_plat_a", (216.96, "cty_plat_b", 0.7)),
        cam=((0.5, 0.5, 1.0), (0.56, 0.52, 0.86)),
    ),
    Tab(
        220.86,
        "boarding",
        ("cty_board_a", (beat(221.97), "cty_board_b")),
        cam=((0.52, 0.5, 0.92), (0.56, 0.47, 0.78)),
    ),
    Tab(
        223.08,
        "door",
        ("cty_door_a", (beat(225.6), "cty_door_m"), (227.53, "cty_door_b", 1.0)),
        cam=((0.56, 0.5, 0.92), (0.5, 0.5, 1.0)),
        over=_child(0.728, 0.50, 190, until=225.3),
    ),
    Wall(
        229.75,
        "joys",
        (
            ("cty_pan_call_a", (0.30, 0.0, 0.88, 1.0), (0.045, 0.20, 0.505, 0.80), 229.80, 0.7),
            ("cty_pan_room_a", (0.0, 0.12, 1.0, 0.90), (0.540, 0.165, 0.955, 0.490), 231.97, 0.6),
            ("cty_pan_roof_a", (0.0, 0.10, 1.0, 0.88), (0.540, 0.520, 0.955, 0.845), 233.08, 0.6),
        ),
        enter=0.5,
    ),
    Tab(
        236.4161,
        "towers",
        (towers_motif, (243.14, rows_motif, 0.9), (246.4, towers_motif, 0.8)),
        cam=_towers_cam,
        enter=0.6,
        over=_towers,
        wide=WIDE * BIG,
        tall=TALL * BIG,
    ),
    Tab(
        247.5,
        "office",
        ("cty_office_a", (beat(250.86), "cty_office_b")),
        cam=((0.5, 0.52, 1.0), (0.56, 0.52, 0.80)),
        over=_office,
    ),
    Tab(
        251.94,
        "glass",
        ("cty_glass_a",),
        cam=((0.5, 0.5, 1.0), (0.5, 0.40, 0.52)),
        over=_lamp_child,
        even=False,
    ),
    Tab(
        254.2,
        "below",
        ("cty_glass_b",),
        cam=((0.5, 0.5, 1.0), (0.5, 0.46, 0.80)),
        enter=0.7,
        sweep=(0.3, 1.0),
        over=_below,
    ),
    Tab(
        256.42,
        "stands",
        ("cty_stands_a", (beat(258.08), "cty_stands_b")),
        cam=((0.44, 0.5, 0.8), (0.5, 0.5, 1.0)),
    ),
    Tab(
        259.05,
        "bridge",
        ("cty_arrive_a", (beat(261.2), "cty_arrive_b")),
        cam=((0.56, 0.5, 1.0), (0.5, 0.5, 0.9)),
        over=_bridge,
        strokes=True,
    ),
    Tab(
        262.4,
        "far",
        ("cty_over_a",),
        cam=((0.56, 0.5, 1.0), (0.40, 0.48, 0.60)),
        enter=0.6,
        over=_far,
        strokes=True,
    ),
    Tab(
        265.31,
        "smile",
        ("cty_smile_a", (beat(266.0), "cty_smile_b")),
        cam=((0.5, 0.5, 1.0), (0.5, 0.48, 0.92)),
        over=_wet(60, 0, 0.9),
    ),
    Tab(
        267.53,
        "meet",
        ("cty_meet_a", (beat(269.8), "cty_meet_b")),
        cam=((0.5, 0.5, 1.0), (0.44, 0.52, 0.84)),
        over=_wet(100, 18, 0.80),
    ),
    Tab(
        271.97,
        "hat",
        ("cty_hat_a", (beat(273.05), "cty_hat_b")),
        cam=((0.5, 0.5, 0.94), (0.5, 0.5, 1.0)),
        over=_wet(60, 0, 0.9),
    ),
    Tab(
        274.19,
        "wind",
        ("cty_wind_a", (beat(275.4), "cty_wind_b")),
        cam=((0.5, 0.5, 1.0), (0.42, 0.5, 0.88)),
        over=_wind,
        lit=_wind_light,
        strokes=True,
    ),
]
