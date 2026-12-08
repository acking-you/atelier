"""The village after the opening, 24.73 to 54.19 (the kite, the grass, the hilltop, New Year's
Eve, the morning the parents leave) and 63.08 to 71.45 (the road to the bus, a year passing
behind a pole; the bus going off into the sunrise). The four seasons between are bo/seasons.py.
"""

from __future__ import annotations

import math

import numpy as np
import skia

from . import air, dabs
from .stage import TALL, WIDE, Cam, canvas_image, ease, front, glow, lerp, motif, seg, wash
from .tableau import Tab, along, at, beat, bright, glints, greens, sway

SNOW = [(0.97, 0.97, 1.0), (0.90, 0.92, 0.98), (0.84, 0.87, 0.95)]


# ---- 24.73: the kite on the hill ---------------------------------------------------------------
def _kite(c, t, shot):
    sway(c, t, shot, rule=greens(0.35), amp=7.0, period=1.9, wave=700.0, gust=0.4)
    air.shade(c, lerp(-300, 2700, seg(t, 24.0, 31.0)), 1050, 620, 210)
    dabs.falling(
        c,
        t,
        (0, 500, WIDE, TALL),
        9,
        [(0.98, 0.97, 0.9), (0.95, 0.9, 0.75)],
        7.0,
        fall=7.0,
        drift=260.0,
        seed=11,
        sway=30.0,
    )


# ---- 29.13: on his back in the grass -----------------------------------------------------------
def _grass(c, t, shot):
    sway(c, t, shot, amp=4.5, period=2.8, wave=1000.0)
    u = seg(t, 29.3, 33.4)  # a white butterfly crosses above him
    bx, by = lerp(2150, 300, u), 380 + 120 * math.sin(u * 7.0) + 40 * math.sin(t * 5.0)
    flap = abs(math.sin(t * 17.0))
    for sg in (-1, 1):
        dabs.dab(c, bx, by, bx + sg * 15 * flap, by - 13, 11, (0.99, 0.98, 0.93), 3)


# ---- 33.24: the hilltop, the bus going -------------------------------------------------------
def hilltop_motif() -> np.ndarray:
    """The hilltop study without the bus that is painted on its road (the bus is ours, so that
    it can drive away): its patch of road is filled from the road just before it."""
    m = motif("vil_f_a").copy()
    h, w = m.shape[:2]
    x0, x1, y0, y1 = int(0.655 * w), int(0.705 * w), int(0.515 * h), int(0.572 * h)
    m[y0:y1, x0:x1] = m[y0 + (y1 - y0) : y1 + (y1 - y0), x0 - 6 : x1 - 6]
    return m


hilltop_motif.rev = 1
BUS_ROAD = [
    (0.683, 0.565),
    (0.700, 0.535),
    (0.745, 0.507),
    (0.800, 0.480),
    (0.850, 0.450),
    (0.880, 0.415),
]


def _hilltop(c, t, shot):
    sway(c, t, shot, rule=greens(0.48), amp=5.0, period=2.4, wave=850.0)
    u = seg(t, 33.0, 35.25)
    if u < 1:
        x, y = along(BUS_ROAD, u)
        air.far_bus(c, x, y, lerp(34.0, 15.0, u), face=1.0, t=t)
    air.shade(c, lerp(2900, -400, seg(t, 31.5, 37.5)), 880, 700, 190, 0.13)


# ---- 36.21: New Year's Eve ---------------------------------------------------------------------
def _window(c, t, shot):
    k = 0.5 + 0.5 * math.sin(t * 2.2) * math.sin(t * 0.7)
    glow(c, *at(0.50, 0.52), 520, (1.0, 0.80, 0.45), 0.10 + 0.05 * k)


def _yard(c, t, shot):
    air.stars(c, t, (0.07 * WIDE, 0.11 * TALL, 0.93 * WIDE, 0.33 * TALL), 46, seed=3)
    up = t >= beat(40.3)
    x, y = at(0.520, 0.555) if up else at(0.590, 0.685)
    air.sparks(c, t, x, y, 44 if up else 34, seed=2)
    glow(c, x, y, 260, (1.0, 0.85, 0.55), 0.20)
    for lx in (0.445, 0.550):
        glow(c, *at(lx, 0.48), 150, (1.0, 0.45, 0.2), 0.16 + 0.05 * math.sin(t * 1.7 + lx * 9))
    air.burst(
        c, t, beat(41.97), *at(0.70, 0.30), 250, (1.0, 0.78, 0.35), seed=4, inner=(1.0, 0.4, 0.3)
    )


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


# ---- 46.45: the grey morning ---------------------------------------------------------------
def _snow(n=40, seed=8):
    def over(c, t, shot):
        dabs.falling(
            c,
            t,
            (0, -40, WIDE, TALL),
            n,
            SNOW,
            8.0,
            fall=7.5,
            drift=-18.0,
            seed=seed,
            sway=14.0,
            round_=True,
            alpha=0.85,
        )

    return over


# ---- 63.08: the road to the bus ----------------------------------------------------------------
POLE = [(0.440, 0.0), (0.516, 0.0), (0.530, 1.0), (0.431, 1.0)]
ROAD_Y = 0.800
H12, H13 = 232.0, 252.0
V12 = 0.76 * H12 / (32 / 30)  # the walk at twelve: eight drawings of four frames each
V13 = 0.76 * H13 / (24 / 30)  # at thirteen he strides: three frames each
T_HID = 65.55  # the middle of the pole


def _road(c, t, shot):
    glints(c, t, shot, bright(0.56, 0.70), n=260, bright_=0.72)
    x_mid = 0.4835 * WIDE
    if t < T_HID:
        x = x_mid - V12 * (T_HID - t)
        dabs.strip("vil_l_walk12").draw(c, x, ROAD_Y * TALL, H12, dabs.stepped(t, 63.08, 4, 8))
    else:
        x = x_mid + V13 * (t - T_HID)
        dabs.strip("vil_l_walk13").draw(c, x, ROAD_Y * TALL, H13, dabs.stepped(t, T_HID, 3, 8))
    front(c, canvas_image(shot.states()[0]), [(fx * WIDE, fy * TALL) for fx, fy in POLE])
    glow(c, *at(0.823, 0.30), 420, (1.0, 0.86, 0.6), 0.20)


def _road_cam(t, shot, w, h):
    u = ease(seg(t, 63.08, 68.9))
    return Cam(lerp(0.38, 0.63, u) * w, 0.53 * h, 0.72 * w)


# ---- 68.45: the bus goes off into the sunrise ------------------------------------------------
AWAY = [
    (0.335, 0.735),
    (0.400, 0.655),
    (0.470, 0.600),
    (0.560, 0.575),
    (0.660, 0.555),
    (0.745, 0.525),
    (0.775, 0.495),
    (0.800, 0.470),
    (0.855, 0.440),
]


def _away(c, t, shot):
    glints(c, t, shot, bright(0.50, 0.95), n=620, bright_=0.70)
    u = seg(t, 68.2, 72.6) ** 0.8
    x, y = along(AWAY, u)
    air.far_bus(c, x, y, lerp(58.0, 13.0, u**0.7), face=1.0, t=t, dust=0.8)
    glow(c, *at(0.825, 0.215), 520, (1.0, 0.86, 0.6), 0.26)
    sway(c, t, shot, rule=greens(0.6), n=700, amp=3.0, period=3.0)


SHOTS = [
    Tab(
        24.73,
        "kite",
        ("vil_d_a", (beat(27.35), "vil_d_b")),
        cam=((0.5, 0.5, 1.0), (0.53, 0.47, 0.94)),
        enter=0.7,
        over=_kite,
        strokes=True,
    ),
    Tab(
        29.13,
        "grass",
        ("vil_e_a", (beat(30.95), "vil_e_b", 0.5)),
        cam=((0.5, 0.5, 0.96), (0.52, 0.5, 0.86)),
        enter=0.7,
        sweep=(-1.0, 0.12),
        over=_grass,
        strokes=True,
    ),
    Tab(
        33.24,
        "hilltop",
        ("vil_f_a", (beat(35.3), "vil_f_b")),
        cam=((0.56, 0.5, 0.90), (0.5, 0.5, 1.0)),
        enter=0.7,
        over=_hilltop,
        strokes=True,
        src=hilltop_motif,
        sweep=(-1.0, 0.1),
    ),
    Tab(
        36.21,
        "window",
        ("vil_g_a", (beat(37.45), "vil_g_b")),
        cam=((0.5, 0.5, 1.0), (0.5, 0.52, 0.88)),
        enter=0.6,
        over=_window,
    ),
    Tab(
        38.31,
        "yard",
        ("vil_g2_a", (beat(40.3), "vil_g2_b")),
        cam=((0.5, 0.52, 0.86), (0.52, 0.47, 0.96)),
        enter=0.5,
        over=_yard,
    ),
    Tab(
        42.27,
        "shoulders",
        ("vil_h_a", (beat(45.3), "vil_h_b")),
        cam=((0.47, 0.52, 0.86), (0.55, 0.48, 1.0)),
        over=_show,
        lit=_show_light,
    ),
    Tab(
        46.45,
        "leaving",
        ("vil_i_a", (47.75, "vil_i_b", 0.9)),
        cam=((0.5, 0.5, 0.95), (0.47, 0.5, 1.0)),
        enter=0.8,
        over=_snow(34, 8),
    ),
    Tab(
        50.97,
        "after",
        ("vil_j_a", (beat(53.2), "vil_j_b")),
        cam=((0.5, 0.5, 1.0), (0.5, 0.47, 0.9)),
        enter=0.7,
        over=_snow(60, 9),
        sweep=(-1.0, 0.06),
    ),
    Tab(63.08, "road", ("vil_l_m",), cam=_road_cam, enter=0.75, over=_road, strokes=True),
    Tab(
        68.45,
        "away",
        ("vil_m_wide",),
        cam=((0.5, 0.5, 1.0), (0.6, 0.47, 0.84)),
        enter=0.7,
        over=_away,
        strokes=True,
    ),
]
