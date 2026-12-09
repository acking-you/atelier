"""The village after the opening, 24.73 to 54.19 (the kite, the grass, the hilltop, New Year's
Eve, the morning the parents leave) and 63.08 to 71.45 (the road to the bus, a year passing
behind a pole; the bus going off into the sunrise). The four seasons between are bo/seasons.py.

The morning the parents leave, the two who stay, and the road to the bus are taken apart into
cards (layers.apart) and staged in space; the yard is a painted place with drawn animation on
it; the other shots are tableaux, each of one study, with what the wind and the night move.
"""

from __future__ import annotations

import json
import math
from functools import cache

import cv2
import numpy as np
import skia

from . import air, dabs, life
from .actor import DOG_PACE, Light, Stroll, X, Y, card_of, keyed, snow
from .layers import Cut, apart
from .paint import Painting, painted
from .puppet import BOY12, BOY13
from .scene import Eye, Space, Take, premul
from .stage import CUBIC, TALL, WIDE, Cam, canvas_image, ease, glow, lerp, motif, seg, wash
from .tableau import (
    BEAT,
    Scene,
    Tab,
    at,
    beat,
    bright,
    glints,
    grass_rule,
    greens,
    kept,
    sway,
    view,
)

TAU = 2 * math.pi
T_GO, T_GONE = 49.75, 51.40  # the bus pulls out; its tail has left the frame

SNOW = [(0.97, 0.97, 1.0), (0.90, 0.92, 0.98), (0.84, 0.87, 0.95)]


F = WIDE / 1920.0  # the studies were measured drawn 1920 wide


def _f(x: float, y: float) -> tuple:
    """A place measured on a study drawn 1920 wide, in canvas px."""
    return x * F, y * F


def _pose(t: float, t0: float, frames: int, n: int) -> int:
    """Which of a loop's n drawings stands at t, each held for so many frames from t0."""
    return int(math.floor((t - t0) * 30 / frames + 1e-6)) % n


# ---- the wind ----------------------------------------------------------------------------------
def _string(c, a: tuple, b: tuple, off: tuple) -> None:
    """A kite's string from a to b, its middle drawn aside by off (it hangs, and sways)."""
    path = skia.Path()
    path.moveTo(*a)
    path.quadTo((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], *b)
    c.drawPath(
        path,
        skia.Paint(
            AntiAlias=True,
            Style=skia.Paint.kStroke_Style,
            StrokeWidth=2.3,
            StrokeCap=skia.Paint.kRound_Cap,
            Color4f=skia.Color4f(0.98, 0.97, 0.92, 0.86),
        ),
    )


def _tufts(c, t: float, places, t0: float, wave: float = 1500.0, tint=(1.0, 1.0, 1.0)) -> None:
    """Clumps of long grass that the gusts go through (bx/art/sprites/grass_wind16: one gust in
    sixteen drawings, two frames each). The wind is from the right: a clump further right is
    further on in its gust. places: (x, y of its roots, how tall), canvas px."""
    st = dabs.strip("grass_wind16")
    for x, y, h in places:
        on = round(32 * ((x / wave) % 1.0)) / 30
        st.draw(c, x, y, h, dabs.stepped(t, t0 - on, 2, 16), tint=tint, ground=False)


def _seeds(c, t: float, top: float, n: int, seed: int) -> None:
    """Grass seed and thistledown going by on the wind, from the right."""
    cols = [(0.98, 0.97, 0.9), (0.95, 0.9, 0.75)]
    dabs.falling(
        c, t, (0, top, WIDE, TALL), n, cols, 7.0, fall=7.0, drift=-430.0, seed=seed, sway=30.0
    )


# ---- 24.73: the kite on the hill ---------------------------------------------------------------
SPOOL = _f(1072, 428)  # the spool in his raised hand
TUFTS = [  # along the near edge of the slope, at the bottom of the picture
    _f(55, 1005) + (300.0,),
    _f(250, 990) + (330.0,),
    _f(455, 1010) + (290.0,),
    _f(665, 996) + (320.0,),
    _f(880, 1012) + (285.0,),
    _f(1560, 1004) + (300.0,),
    _f(1735, 990) + (330.0,),
    _f(1885, 1008) + (295.0,),
]


def kite_motif() -> np.ndarray:
    """The hill study without its kite and string. The study's kite hangs above the picture band
    (the owner never saw it fly), and both are ours now, so that they can: sky and cloud close
    over them."""
    m = motif("vil_d_b").copy()
    k = m.shape[1] / 1920.0
    gone = np.zeros(m.shape[:2], np.uint8)
    body = np.array([(160, 35), (290, 35), (290, 150), (255, 265), (160, 265)]) * k
    cv2.fillPoly(gone, [body.astype(np.int32)], 255)
    cv2.line(gone, (int(225 * k), int(133 * k)), (int(1058 * k), int(423 * k)), 255, round(10 * k))
    return cv2.inpaint(m, gone, 6, cv2.INPAINT_TELEA)


kite_motif.rev = 1


@cache
def _kite_sprite() -> dabs.Held:
    return dabs.Held("kite_fly16", dabs.head_of, soft=True, detail=3)


def _kite_at(t: float) -> tuple:
    """Where the kite hangs in the wind, high at the left, and how it leans: it wanders in a
    slow lying eight and climbs a little."""
    u = t - 24.73
    x = 455 + 52 * math.sin(0.85 * u + 0.4) + 12 * math.sin(2.3 * u)
    y = 372 + 26 * math.sin(1.7 * u + 1.1) - 30 * ease(seg(t, 24.4, 27.4))
    return x, y, -7 + 6 * math.sin(0.85 * u + 1.9)


def _kite(c, t, shot):
    sway(
        c, t, shot, rule=grass_rule(shot, 0.30), n=5200, amp=13.0, period=1.5, wave=520.0,
        lean=(-1.0, 0.16), every=2.7, near=lambda y: np.clip((y - 420.0) / 700.0, 0.3, 1.0),
    )  # fmt: skip
    air.shade(c, lerp(2700, -300, seg(t, 24.0, 31.0)), 1050, 620, 210)
    x, y, lean = _kite_at(t)
    _string(c, SPOOL, (x + 10, y + 34), (0.0, 54 + 16 * math.sin(1.3 * t)))
    _kite_sprite().draw(c, x, y, 560.0, _pose(t, 24.73, 2, 16), turn=lean)
    _tufts(c, t, TUFTS, 24.73)
    _seeds(c, t, 380.0, 16, 11)


# ---- 29.13: on his back in the grass -----------------------------------------------------------
HAND = _f(622, 680)  # the hand the string is tied to


def grass_motif() -> np.ndarray:
    """The study of him on his back without the kite's string (it is ours now: it sways)."""
    m = motif("vil_e_b").copy()
    k = m.shape[1] / 1920.0
    gone = np.zeros(m.shape[:2], np.uint8)
    cv2.line(gone, (int(451 * k), 0), (int(617 * k), int(670 * k)), 255, round(10 * k))
    return cv2.inpaint(m, gone, 6, cv2.INPAINT_TELEA)


grass_motif.rev = 1


def _grass(c, t, shot):
    sway(
        c, t, shot, rule=grass_rule(shot), n=7000, amp=10.0, period=1.7, wave=600.0,
        lean=(-1.0, 0.35), every=2.9,
    )  # fmt: skip
    u = seg(t, 29.7, 32.4)  # the kite's shadow passes over the grass and over him
    if 0 < u < 1:
        kx, ky, r = lerp(2700, -300, u), lerp(380, 1010, u), 150.0
        kite = skia.Path()
        kite.addPoly(
            [skia.Point(kx, ky - r), skia.Point(kx + 0.72 * r, ky - 0.1 * r),
             skia.Point(kx, ky + 1.2 * r), skia.Point(kx - 0.72 * r, ky - 0.1 * r)],
            True,
        )  # fmt: skip
        c.drawPath(
            kite,
            skia.Paint(
                AntiAlias=True,
                Color4f=skia.Color4f(0.05, 0.16, 0.10, 0.20),
                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14.0),
            ),
        )
    top = (_f(451, 0)[0] + 26 * math.sin(1.1 * t), 40.0)
    _string(c, HAND, top, (22 * math.sin(1.6 * t + 0.8), 0.0))
    v = seg(t, 29.3, 33.4)  # a white butterfly crosses above him
    bx, by = lerp(2150, 300, v), 380 + 120 * math.sin(v * 7.0) + 40 * math.sin(t * 5.0)
    flap = abs(math.sin(t * 17.0))
    for sg in (-1, 1):
        dabs.dab(c, bx, by, bx + sg * 15 * flap, by - 13, 11, (0.99, 0.98, 0.93), 3)
    _seeds(c, t, 0.0, 10, 5)


# ---- 33.24: the hilltop --------------------------------------------------------------------------
def _hilltop(c, t, shot):
    sway(
        c, t, shot, rule=grass_rule(shot, 0.48), n=4200, amp=9.0, period=1.9, wave=700.0,
        lean=(-1.0, 0.1), every=3.1, near=lambda y: np.clip((y - 560.0) / 600.0, 0.3, 1.0),
    )  # fmt: skip
    air.shade(c, lerp(2900, -400, seg(t, 31.5, 37.5)), 880, 700, 190, 0.13)
    _seeds(c, t, 420.0, 8, 3)


# ---- 36.21: New Year's Eve ---------------------------------------------------------------------
def _snow(c, t: float, n: int, seed: int) -> None:
    """A few flakes coming down past the eaves."""
    cols = [(0.96, 0.97, 1.0), (0.88, 0.91, 0.98)]
    dabs.falling(
        c, t, (0, 40, WIDE, TALL), n, cols, 8.0, fall=5.5, drift=-55.0, seed=seed, sway=22.0,
        round_=True, alpha=0.85,
    )  # fmt: skip


PANES = (808, 350, 1320, 815)  # the window's glass on the study drawn 1920 wide
BAR_X, BAR_Y = (1056, 1084), (488, 512)  # its upright bar, and its cross bar


def window_motif() -> np.ndarray:
    """The study of the house on New Year's Eve with nobody at the window: the two lower panes
    take the lamplight of the two above them. (The family is drawn animation now: they laugh.)"""
    m = motif("vil_g_a").copy()
    k = m.shape[1] / 1920.0
    y0, y1, y2 = round(354 * k), round(486 * k), round(812 * k)
    for xa, xb in ((812, 1054), (1086, 1316)):
        xa, xb = round(xa * k), round(xb * k)
        low = round(514 * k)
        lamp = cv2.resize(m[y0:y1, xa:xb], (xb - xa, y2 - low), interpolation=cv2.INTER_CUBIC)
        m[low:y2, xa:xb] = cv2.GaussianBlur(lamp, (0, 0), 3.0)
    return m


window_motif.rev = 1


def _window(c, t, shot):
    k = 0.5 + 0.5 * math.sin(t * 2.2) * math.sin(t * 0.7)
    canvas, _p = shot.state(t)
    # the family at their table, laughing (bx/art/sprites/table_laugh16: one loop in sixteen
    # drawings, two frames each), behind the glass: the window's bars are drawn again over them
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(*_f(PANES[0], PANES[1]), *_f(PANES[2], PANES[3])))
    dabs.soft_strip("table_laugh16").draw(
        c, *_f(1064, 814), 344.0, dabs.stepped(t, 36.21, 2, 16), ground=False
    )
    c.restore()
    for box in ((BAR_X[0], PANES[1], BAR_X[1], PANES[3]), (PANES[0], BAR_Y[0], PANES[2], BAR_Y[1])):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(*_f(box[0], box[1]), *_f(box[2], box[3])))
        c.drawImage(canvas, 0, 0, CUBIC)
        c.restore()
    glow(c, *at(0.50, 0.52), 520, (1.0, 0.80, 0.45), 0.10 + 0.05 * k)
    glow(c, *at(0.17, 0.11), 260, (1.0, 0.5, 0.25), 0.10 + 0.06 * math.sin(t * 3.1))  # the lantern
    _snow(c, t, 46, 7)


# ---- 38.31: the yard: he runs out with a sparkler, his father comes after him ------------------
YARD_EYE = 676.0  # how high the eye is over the yard, on the study drawn 1920 wide
T_OUT, T_STOP = 38.45, 40.05  # he runs out past us; he stops in the middle of the yard
T_DAD0, T_DAD = 40.15, 41.35  # his father goes after him; he stands by him
BURSTS = [  # the neighbours' fireworks over the roofs, then the first of their own
    (39.19, 0.22, 0.31, 120, (1.0, 0.62, 0.30), None),
    (40.31, 0.80, 0.27, 150, (0.50, 0.78, 1.0), None),
    (40.86, 0.34, 0.23, 130, (1.0, 0.45, 0.62), None),
    (41.97, 0.70, 0.30, 250, (1.0, 0.78, 0.35), (1.0, 0.4, 0.3)),
]


@cache
def yard_canvas() -> Painting:
    return painted("yard_plate", motif("vil_g_yard"), seed=31, wide=WIDE)


def _on_yard(xw: float, y: float, tall: float) -> tuple:
    """Someone on the yard's floor: xw is how far to the side (in eye heights), y where the feet
    are on the study, tall the height in eye heights. Gives (x, y, height) in canvas px."""
    d = y - YARD_EYE
    return (960 + xw * d) * F, y * F, tall * d * F


def _away_from(t: float, t0: float, t1: float, y0: float, y1: float, x0: float, x1: float):
    """Feet going away over the yard at an even pace from (x0, y0) to (x1, y1) on the study: the
    same step on the ground is a smaller one on the picture the further off it is."""
    u = seg(t, t0, t1)
    d = 1.0 / lerp(1.0 / (y0 - YARD_EYE), 1.0 / (y1 - YARD_EYE), u)
    xw = lerp((x0 - 960) / (y0 - YARD_EYE), (x1 - 960) / (y1 - YARD_EYE), u)
    return xw, YARD_EYE + d


@cache
def _spark_at() -> dict:
    return {
        "run": dabs.tips(dabs.soft_strip("yard_boy_run16"), dabs.reach_of),
        "wave": dabs.tips(dabs.soft_strip("yard_boy_wave16"), dabs.top_of),
    }


def yard(t: float, scale: float = 1.0) -> Take:
    """38.31 to 42.27: the yard on New Year's Eve, seen from the doorway. The boy runs out past
    us with a lit sparkler, stops in the middle of the yard and waves it over his head; his
    father walks out after him and stands by him; fireworks go up over the neighbours' roofs,
    and then the first of their own. Every figure is drawn animation (sixteen drawings to a
    cycle), painted in the film's dabs."""
    cam = Cam(0.5 * WIDE, 0.52 * TALL, 0.90 * WIDE).mix(
        Cam(0.5 * WIDE, 0.485 * TALL, 0.97 * WIDE), ease(seg(t, 38.31, 42.27))
    )
    T = Take(t, scale)
    with T.draw(view(cam)) as c:
        c.drawImage(canvas_image(yard_canvas()), 0, 0, CUBIC)
        air.stars(c, t, (0.07 * WIDE, 0.11 * TALL, 0.93 * WIDE, 0.33 * TALL), 46, seed=3)
        lit = 0.0
        for k, (t0, fx, fy, r, col, inner) in enumerate(BURSTS):
            b = air.burst(c, t, beat(t0), *at(fx, fy), r, col, seed=4 + k, inner=inner)
            lit += b if inner else 0.0  # (the neighbours' are far off: they light nothing here)
        for lx in (0.445, 0.550):
            glow(c, *at(lx, 0.48), 150, (1.0, 0.45, 0.2), 0.16 + 0.05 * math.sin(t * 1.7 + lx * 9))
        _snow(c, t, 30, 9)
        tint = (1.0, 0.96, 0.92)
        figures = []
        # the father: he stands on the step at our right, watching; then he goes after the boy
        # and stops at his right, looking up
        xw, y = _away_from(t, T_DAD0, T_DAD, 1075.0, 945.0, 1420.0, 1090.0)
        dx, dy, dh = _on_yard(xw, y, 1.30)
        if t < T_DAD0:
            figures.append((dy, "yard_dad_look4", dx, dh, 0.3, False))
        else:
            if t < T_DAD:
                figures.append(
                    (dy, "yard_dad_walk16", dx, dh, dabs.stepped(t, T_DAD0, 2, 16), True)
                )
            else:
                figures.append((dy, "yard_dad_look4", dx, dh, seg(t, T_DAD, T_DAD + 0.7), False))
        # the boy
        xw, y = _away_from(t, T_OUT, T_STOP, 1250.0, 900.0, 700.0, 930.0)
        bx, by, bh = _on_yard(xw, y, 0.964)
        if t < T_STOP:
            i = _pose(t, T_OUT, 1, 16)
            figures.append((by, "yard_boy_run16", bx, bh, dabs.stepped(t, T_OUT, 1, 16), True))
            sx, sy = _spark_at()["run"][i]
        else:
            i = _pose(t, T_STOP - 8 / 30, 2, 16)
            figures.append(
                (by, "yard_boy_wave16", bx, bh, dabs.stepped(t, T_STOP - 8 / 30, 2, 16), True)
            )
            sx, sy = _spark_at()["wave"][i]
        for _y, name, x, h, phase, loop in sorted(figures):
            dabs.soft_strip(name).draw(c, x, _y, h, phase, loop=loop, tint=tint)
        px, py = bx + sx * bh, by + sy * bh  # the sparkler burns at the end of its stick
        air.sparks(c, t, px, py, 0.13 * bh, seed=2)
        glow(c, px, py, 0.9 * bh, (1.0, 0.85, 0.55), 0.22)
    if lit > 0:  # what a burst throws on the yard
        with T.draw() as c:
            c.drawPaint(
                skia.Paint(
                    Color4f=skia.Color4f(1.0, 0.9, 0.75, 0.10 * min(1.0, lit)),
                    BlendMode=skia.BlendMode.kScreen,
                )
            )
    return T


def _yard_ready() -> None:
    yard_canvas(), _spark_at()
    for name in ("yard_dad_walk16", "yard_dad_look4"):
        dabs.soft_strip(name)


# the fireworks over the yard: (when, x, y, size, colour, second colour), places as canvas parts
SHOW = [
    (42.53, 0.74, 0.34, 330, (1.0, 0.40, 0.30), (1.0, 0.82, 0.42)),
    (43.08, 0.88, 0.41, 250, (0.36, 0.80, 1.0), None),
    (43.64, 0.64, 0.31, 290, (1.0, 0.78, 0.26), (1.0, 0.42, 0.70)),
    (43.92, 0.80, 0.47, 170, (0.56, 1.0, 0.50), None),
    (44.19, 0.83, 0.31, 360, (1.0, 0.44, 0.74), (0.66, 0.76, 1.0)),
    (44.75, 0.70, 0.40, 270, (0.48, 0.70, 1.0), (1.0, 0.92, 0.7)),
    (45.03, 0.92, 0.35, 190, (1.0, 0.62, 0.24), None),
    (45.31, 0.78, 0.30, 400, (1.0, 0.82, 0.36), (1.0, 0.38, 0.34)),
    (45.86, 0.66, 0.36, 300, (0.80, 0.52, 1.0), (1.0, 0.86, 0.5)),
]


def _show(c, t, shot):
    air.stars(c, t, (0.45 * WIDE, 0.02 * TALL, WIDE, 0.52 * TALL), 40, seed=5)
    lit = [0.0, 0.0, 0.0]
    for k, (t0, fx, fy, r, col, inner) in enumerate(SHOW):
        b = air.burst(c, t, beat(t0), *at(fx, fy), r, col, n=60, seed=k, inner=inner)
        for q in range(3):
            lit[q] += b * col[q]
    shot.glare = lit
    for lx, ly in ((0.135, 0.545), (0.685, 0.60), (0.78, 0.60)):
        glow(c, *at(lx, ly), 130, (1.0, 0.45, 0.2), 0.14)


def _show_light(F, t, shot):
    """What the bursts throw on the yard and the two faces: a breath of their colour."""
    lit = getattr(shot, "glare", (0, 0, 0))
    k = min(1.0, max(lit))
    if k > 0:
        m = max(lit)
        wash(F.c, [v / m for v in lit], 0.13 * k, mode=skia.BlendMode.kScreen)


# ---- 46.45: the grey morning; the bus comes, and goes ------------------------------------------
BUS_TILES = 7  # the stretches of side carried on behind the study's own
BUS_AXLE, BUS_POST = 20, 282  # the rear wheel's middle and the post before the door, canvas px
DOG = (
    (0.428, 0.668),
    (0.442, 0.658),
    (0.456, 0.672),
    (0.478, 0.700),
    (0.480, 0.732),
    (0.464, 0.750),
    (0.468, 0.800),
    (0.470, 0.960),
    (0.396, 0.960),
    (0.378, 0.940),
    (0.374, 0.880),
    (0.392, 0.852),
    (0.412, 0.856),
    (0.424, 0.800),
    (0.430, 0.745),
    (0.424, 0.700),
)
# the bus's two tyres on the study: cut by depth alone their lower halves went with the dark
# ground they stand on, and the bus stood on torn stumps (the owner, 2026-12-08)
WHEELS = ((0.026, 0.805, 0.056, 0.100), (0.355, 0.792, 0.056, 0.100))


def leaving_space() -> Space:
    return kept("leaving", _leaving_space, 6)


def _leaving_space() -> Space:
    ap = apart(
        "vil_i_b",
        (
            Cut(
                "bus",
                (0.0, 0.0, 0.475, 0.97),
                lift=0.05,
                least=0.58,
                minus=("dog",),
                near=0.90,
                hide=(0.0, 0.0, 0.456, 0.935),
                plus=WHEELS,
            ),
            # the dog of the study sits against the bus's wheel: it is cut out and left out
            Cut("dog", (0.36, 0.64, 0.50, 0.98), poly=DOG, near=0.99, edge=False, grow=7),
            Cut(
                "family", (0.47, 0.30, 0.89, 0.97), lift=0.035, minus=("dog",), near=0.905, hide=()
            ),
        ),
        seed=21,
        behind=("vil_i_a", (0.0, 0.0, 0.372, 1.0)),
        sweep=(1.0, 0.06),
    )
    sp = Space(ap, ref=card_of(ap, "family").near, wide=0.8 * WIDE)
    rgba = sp.cards["bus"][0].copy()
    # its front tyre whole: the dog of the study sat against it, and what the dog hid was a
    # smear of the dog's own colours on the tyre and under the bumper: the tyre's hidden half is
    # its other half turned over, and under the body beside it there is nothing of the bus
    h, w = rgba.shape[:2]
    cx, cy, rx, ry = (WHEELS[1][0] * w, WHEELS[1][1] * h, WHEELS[1][2] * w, WHEELS[1][3] * h)
    yy, xx = np.mgrid[:h, :w]
    tyre = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
    half = tyre & (xx > cx)
    rgba[half] = rgba[yy[half], np.clip(np.round(2 * cx - xx[half]).astype(int), 0, w - 1)]
    rgba[(yy > cy + 0.28 * ry) & (xx > cx) & ~tyre] = 0
    # the bus is made long enough to wipe the frame: its side carried on behind what the study
    # shows. The study's left edge goes through its rear wheel. From that wheel's middle the bus
    # is the study's own; behind it the same stretch of side (from the wheel's middle to the
    # plain post before the sliding door: one window) is laid again and again, every other one
    # turned over, so that each join is a picture meeting its own mirror: nothing steps at a
    # join, a window is whole, and the wheel the study cut is whole, its hidden half its other
    # half. (Laid on as it was cut, every join had half a wheel; then every join had a wheel
    # and a sliver of window, and the nearest join stood in the frame while the bus waited.)
    # Only where an axle is wanted do the two halves of a wheel meet: at the study's own rear
    # wheel and once more near the tail; elsewhere the wheel's place is the plain lower panel.
    xw, xp = BUS_AXLE, BUS_POST
    arch = round(cy - 1.36 * ry)  # (above the wheel's housing)
    clear = xw + 172  # (right of it)
    side = rgba[:, xw:xp].copy()
    plain = side.copy()
    span = xp - clear
    for x in range(clear - xw):  # the panel beside the housing, turned back and forth over it
        k = (clear - xw - 1 - x) % (2 * span)
        plain[arch:, x] = side[arch:, clear - xw + (k if k < span else 2 * span - 1 - k)]
    parts = [rgba[:, xw:1240]]
    for k in range(BUS_TILES):  # toward the tail: turned over, as it is, turned over, ...
        tile = side if k in (0, BUS_TILES - 2, BUS_TILES - 1) else plain
        parts.insert(0, tile[:, ::-1] if k % 2 == 0 else tile)
    long = np.concatenate(parts, axis=1).copy()
    ramp = np.clip(np.arange(long.shape[1]) / 26.0, 0, 1) ** 1.5  # its tail end, rounded off
    long = (long * ramp[None, :, None]).astype(np.uint8)
    sp.long = skia.Image.frombytes(
        np.ascontiguousarray(long).tobytes(),
        (long.shape[1], long.shape[0]),
        skia.kRGBA_8888_ColorType,
        skia.kPremul_AlphaType,
    )
    sp.long_x = xw - BUS_TILES * (xp - xw)  # its tail, as the bus stands
    sp.bus_near = card_of(ap, "bus").near
    return sp


def _bus_shift(t: float) -> tuple:
    """Where the bus is from where it stands: it comes in and brakes, settles on its springs,
    waits, and pulls out."""
    if t < T_GO:
        u = seg(t, 46.55, 48.25)
        tau = max(0.0, t - 48.25)
        return -1560.0 * (1.0 - u) ** 2.4, 5.0 * math.exp(-5.0 * tau) * math.sin(20.0 * tau)
    return 1700.0 * (t - T_GO) ** 2, 0.0


def leaving(t: float, scale: float) -> Take:
    sp = leaving_space()
    T = Take(t, scale)
    eye = Eye(
        keyed([(46.45, 1330), (47.8, 1165), (48.7, 1150), (49.9, 1290), (51.4, 1330)], t),
        790.0,  # (lower and a little further off than it was: the frame's lower edge went
        # through the middle of the bus's wheels, and of the four of them at the knee; now the
        # tyres stand on the ground in the picture)
        keyed([(48.6, 0.90), (50.6, 0.97)], t),
    )
    sp.back(T, eye)
    sx, sy = _bus_shift(t)
    m = sp.matrix(eye, sp.bus_near)
    T.rear = (m.mapXY(sp.long_x + sx, 0.0).x()) * scale  # the bus's tail on the screen

    def bus():
        with sp.at(T, eye, sp.bus_near) as c:
            c.drawImage(
                sp.long, sp.long_x + sx, sy, skia.SamplingOptions(skia.CubicResampler.Mitchell())
            )

    if t < T_GO:
        bus()
    sp.card(
        T,
        eye,
        "family",
        bend=life.both(
            life.turn(
                (X(0.535), Y(0.93)),
                330.0,
                lambda q: 0.011 * math.sin(TAU * q / 2.7),
                centre=(X(0.54), Y(0.74)),
            ),
            life.breathe((X(0.60), Y(0.34), X(0.745), Y(0.95)), 0.007, 3.3, 0.4),
            life.breathe((X(0.765), Y(0.43), X(0.875), Y(0.95)), 0.008, 3.9, 2.0, sway=0.004),
            life.turn(
                (X(0.612), Y(0.492)),
                95.0,
                lambda q: 0.075 * max(0.0, math.sin(TAU * (q - 0.305) / BEAT)) ** 2,
                centre=(X(0.578), Y(0.478)),
            ),
        ),
    )
    if t >= T_GO:  # it pulls out between them and the eye, and takes them from sight
        bus()
    snow(sp, T, eye, t, 8)
    return T


def bus_wipe(t: float, scale: float, a, b) -> np.ndarray:
    """The join of the two shots: the bus's own body wipes the frame, and behind its tail is the
    road it took."""
    A = a.take(t, scale)
    img = A.array()
    x = int(min(max(A.rear, 0), img.shape[1]))
    if x > 0:
        img[:, :x] = b.take(t, scale).array()[:, :x]
    return img


# ---- 50.97: the two who stay watch it go --------------------------------------------------------
VANISH = (0.545, 0.485)  # where the road ends


def after_space() -> Space:
    return kept("after", _after_space, 6)


def _after_space() -> Space:
    ap = apart(
        "vil_j_b",
        (Cut("pair", (0.24, 0.36, 0.505, 0.95)), Cut("pole", (0.6, 0.0, 0.70, 0.78), lift=0.03)),
        seed=22,
        sweep=(-1.0, 0.06),
    )
    sp = Space(ap, ref=card_of(ap, "pair").near, wide=0.9 * WIDE)
    bus = apart("vil_j_a", (Cut("bus", (0.462, 0.34, 0.56, 0.585), lift=0.02),), seed=23).cards[0]
    sp.add("bus", premul(bus.paint.canvas, bus.paint.alpha), bus.near, bus.box)
    sp.bus_near = bus.near
    return sp


def after(t: float, scale: float) -> Take:
    sp = after_space()
    T = Take(t, scale)
    u = seg(t, 50.6, 54.7)
    eye = Eye(lerp(1185, 1235, ease(u)), lerp(706, 672, ease(u)), lerp(1.0, 1.13, u))
    sp.back(T, eye)
    grow = 1.0 / (0.50 + 0.66 * max(0.0, t - 50.75))  # it goes away at one speed
    sp.card(
        T,
        eye,
        "bus",
        near=sp.sky + (sp.bus_near - sp.sky) * grow,
        grow=grow,
        about=(X(VANISH[0]), Y(VANISH[1])),
        alpha=1.0 - 0.5 * seg(grow, 0.6, 0.3),
    )
    sp.card(T, eye, "pole")
    sp.card(
        T,
        eye,
        "pair",
        bend=life.both(
            life.breathe((X(0.25), Y(0.38), X(0.385), Y(0.93)), 0.008, 3.8, 0.0, sway=0.003),
            life.breathe((X(0.375), Y(0.50), X(0.50), Y(0.93)), 0.009, 2.9, 1.3),
            life.turn(
                (X(0.365), Y(0.625)),
                85.0,
                lambda q: 0.05 * math.sin(TAU * q / 1.11),
                centre=(X(0.39), Y(0.60)),
            ),
        ),
    )
    snow(sp, T, eye, t, 9, 1.4)
    return T


# ---- 63.08: the road to the bus; behind the pole he is a year older -----------------------------
T_HID = 65.55
ROAD_Y = 0.800
# the minibus's two tyres on the study: by depth alone the card lost their lower thirds to the
# ground they stand on, and its wheels ended in a ragged flat edge (the owner, 2026-12-08: the
# tyres' lower halves are torn away)
ROAD_WHEELS = ((0.686, 0.710, 0.0281, 0.0499), (0.869, 0.707, 0.0281, 0.0499))
# the grandmother in the gateway, from her waist down: by depth alone the house's card took her
# head and her jacket and left her trousers and her shoes in the ground behind it, which moves
# otherwise as the camera goes along: her legs slid out from under her and the card's lower
# edge lay over them (the owner, 2026-12-10: her legs are hidden)
GATE_LEGS = ((0.192, 0.667, 0.0140, 0.024), (0.1936, 0.693, 0.0135, 0.0085))  # trousers, shoes


def road_space() -> Space:
    return kept("road", _road_space, 8)


def _road_space() -> Space:
    ap = apart(
        "vil_l_m",
        (
            Cut("pole", (0.42, 0.0, 0.56, 1.0), lift=0.2),
            Cut("house", (0.0, 0.0, 0.365, 0.73), lift=0.03, hide=(), plus=GATE_LEGS),
            Cut("post", (0.365, 0.24, 0.425, 0.70), lift=0.025, hide=()),
            Cut("post2", (0.89, 0.27, 0.96, 0.72), lift=0.025, hide=()),
            Cut("bus", (0.6, 0.36, 0.95, 0.78), lift=0.04, hide=(), plus=ROAD_WHEELS),
            # the dog of the study is cut out and left out: ours trots after him
            Cut("dog", (0.53, 0.70, 0.63, 0.86), lift=0.015, grow=5),
        ),
        seed=24,
        sweep=(1.0, 0.06),
    )
    ref = float(ap.near[int(ROAD_Y * TALL / 4), int(0.72 * WIDE / 4)])
    sp = Space(ap, ref=ref, wide=0.72 * WIDE)
    pole = card_of(ap, "pole")
    sp.pole_phi = float(sp.phi(pole.near))
    sp.pole_x = (pole.box[0] + pole.box[2]) / 2
    return sp


def road_eye(t: float) -> Eye:
    return Eye(lerp(0.38, 0.63, ease(seg(t, 63.08, 68.9))) * WIDE, 0.53 * TALL, 1.0)


def road(t: float, scale: float) -> Take:
    sp = road_space()
    T = Take(t, scale)
    eye = road_eye(t)
    sp.back(T, eye)
    for name in ("house", "post", "post2"):
        sp.card(T, eye, name)
    sp.card(T, eye, "bus", shift=(0.0, 0.8 * math.sin(TAU * 11.0 * t)))
    # he is behind the pole, as the frame sees them, at T_HID
    e = road_eye(T_HID)
    y = ROAD_Y * TALL
    meet = e.x
    for _ in range(4):  # (he stands at the depth of the ground under him, which is not level)
        phi = float(sp.phi(sp.near_at(meet, y)))
        meet = sp.home[0] + (sp.pole_x - sp.home[0]) - (sp.pole_phi - phi) * (e.x - sp.home[0])
    old = t >= T_HID
    who = Stroll(
        BOY13 if old else BOY12, 1.56 if old else 1.46, 252.0 if old else 232.0, y, meet, T_HID
    )
    light = Light(side=1.0, shadow=0.30, lay=0.9)
    dog_x = meet - 40 + DOG_PACE * 92 * (t - T_HID)  # the dog runs on ahead to the bus
    with sp.at(T, eye, sp.near_at(dog_x, y + 26)) as c:
        dabs.strip("vil_dog_trot").draw(c, dog_x, y + 26, 92, dabs.stepped(t, 63.08, 2, 8))
    with sp.at(T, eye, sp.near_at(who.x(t), y)) as c:  # on the ground he stands on
        who.draw(c, t, light, tint=(1.05, 0.97, 0.90))
    sp.card(T, eye, "pole")
    with sp.at(T, eye, 0.08) as c:
        glow(c, X(0.823), Y(0.30), 420, (1.0, 0.86, 0.6), 0.20)
    return T


# ---- 68.45: the bus goes off into the sunrise ------------------------------------------------
@cache
def _bus_road() -> tuple:
    """The ten places at which codex painted the minibus into the valley (bo/busroad.py), as a
    way to go along at an even pace on the ground: (x, y) of its wheels on the study, how far
    along the way each place is (0..1), and how tall the bus is by how low on the picture it
    stands (one straight rule through the ten heights codex chose, so that it does not swell
    and shrink from drawing to drawing)."""
    meta = json.loads((dabs.STRIPS / "vil_bus_road.json").read_text())
    at = np.array(meta["at"], float)
    pts = at[:, :2]
    grow, base = np.polyfit(pts[:, 1], at[:, 2], 1)
    tall = np.maximum(8.0, grow * pts[:, 1] + base)
    ground = np.hypot(*np.diff(pts, axis=0).T) / ((tall[1:] + tall[:-1]) / 2)
    far = np.concatenate([[0.0], np.cumsum(ground)])
    cells = at[:, 2] * float(meta["px"])  # each drawing's own height on the strip
    return pts, far / far[-1], (grow, base), cells, float(meta["stand"])


def _bus(c, t: float) -> None:
    """The minibus going away down the road. Each of its ten drawings was painted by codex into
    the valley at its own place: on the ground, with its own shadow, as large and as turned as
    that place asks. The drawing nearest to where the bus is stands; the bus goes from place to
    place at an even pace on the ground (so more slowly on the picture the further off it is)."""
    pts, far, (grow, base), cells, stand = _bus_road()
    u = 0.02 + 0.96 * seg(t, 68.2, 72.3)
    k = int(min(np.searchsorted(far, u, side="right") - 1, len(pts) - 2))
    f = (u - far[k]) / (far[k + 1] - far[k])
    x, y = pts[k] + (pts[k + 1] - pts[k]) * f
    which = k if f < 0.5 else k + 1
    tall = max(8.0, grow * y + base) * F * stand / cells[which]
    dabs.strip("vil_bus_road").draw(
        c, x * F, y * F, tall, (which + 0.5) / len(pts), tint=(1.0, 0.98, 0.95), ground=False
    )


def _away(c, t, shot):
    glints(c, t, shot, bright(0.50, 0.95), n=620, bright_=0.70)
    glow(c, *at(0.825, 0.215), 520, (1.0, 0.86, 0.6), 0.26)
    sway(c, t, shot, rule=greens(0.6), n=700, amp=3.0, period=3.0)
    # (version 8 sent a bus of a few dabs along this road and the owner called it a flying
    # saucer; then the valley was left empty, and the owner asked for the bus: a drawn one)
    _bus(c, t)


SHOTS = [
    Tab(
        24.73,
        "kite",
        (kite_motif,),
        cam=((0.5, 0.5, 1.0), (0.485, 0.485, 0.95)),
        over=_kite,
        strokes=True,
    ),
    Tab(
        29.13,
        "grass",
        (grass_motif,),
        cam=((0.5, 0.5, 0.96), (0.52, 0.5, 0.86)),
        sweep=(-1.0, 0.12),
        over=_grass,
        strokes=True,
    ),
    # (LRC 17 is stamped 33.24, but the voice comes in at 33.92: the page is turned on the beat
    # 33.64, so that it is over as the line is sung and lies flat on the bar 34.19; turned by
    # the stamp it was over before anything was heard. par 0: the camera's draw-back shows no
    # depth here: with it the boy's head, so near, was pulled out of shape against the far
    # fields, a second head beside the first. The owner, 2026-12-08.)
    Tab(
        33.638,
        "hilltop",
        ("vil_f_b",),
        cam=((0.56, 0.5, 0.90), (0.5, 0.5, 1.0)),
        over=_hilltop,
        strokes=True,
        sweep=(-1.0, 0.1),
        flat=True,
        par=0.0,
    ),
    Tab(
        36.21,
        "window",
        (window_motif,),
        cam=((0.5, 0.5, 1.0), (0.5, 0.52, 0.88)),
        over=_window,
        flat=True,
    ),
    Scene(38.31, "yard", yard, prep=_yard_ready),
    Tab(
        42.27,
        "shoulders",
        ("vil_h_a", (beat(45.3), "vil_h_b")),
        cam=((0.47, 0.52, 0.86), (0.55, 0.48, 1.0)),
        over=_show,
        lit=_show_light,
    ),
    Tab(
        68.45,
        "away",
        ("vil_m_wide",),
        cam=((0.44, 0.665, 0.66), (0.60, 0.54, 0.80)),
        over=_away,
        strokes=True,
        flat=True,
    ),
    Scene(46.45, "leaving", leaving, prep=leaving_space),
    Scene(50.97, "after", after, prep=after_space),
    Scene(63.0828, "road", road, prep=road_space),
]
