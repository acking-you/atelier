"""Leaving and the university, 127.53 to 198.64: the station and the green train, the country
through its window with the child running beside it, the tunnel; the gate, the ginkgo avenue,
the dormitory and a call not taken, the lake, the sketchbook put away, the rain, the job fair,
the library emptying, the washroom mirror.
"""

from __future__ import annotations

import math

import numpy as np
import skia

from . import air, dabs
from .paint import Painting, painted
from .stage import (
    CUBIC,
    TALL,
    WIDE,
    Cam,
    canvas_image,
    ease,
    front,
    glow,
    lerp,
    motif,
    seg,
    wash,
    wider,
)
from .tableau import BEAT, BEAT0, Tab, at, away, beat, bright, glints, greens, sway

GINKGO = [(0.98, 0.80, 0.22), (0.95, 0.70, 0.18), (1.0, 0.86, 0.35), (0.90, 0.62, 0.16)]
SCREEN = skia.BlendMode.kScreen


def poly(pts) -> list:
    return [(fx * WIDE, fy * TALL) for fx, fy in pts]


# ---- 131.97: the country through the train's window ------------------------------------------
def country_motif() -> np.ndarray:
    return wider(motif("road_country"), 0.9, 0.9)


country_motif.rev = 1


def country() -> Painting:
    """The country the train crosses, carried on to both sides, for the window to slide over."""
    return painted(
        "country",
        country_motif,
        wide=round(WIDE * 2.8),
        tall=TALL,
        dab=1.0,
        sweep=(1.0, 0.1),
        seed=4,
    )


# the window's glass on the carriage's canvas, cut round the flask on the table (the curtain that
# hangs over its left end is painted again on top)
GLASS = [
    (0.142, 0.158),
    (0.686, 0.158),
    (0.690, 0.520),
    (0.449, 0.520),
    (0.449, 0.462),
    (0.412, 0.462),
    (0.412, 0.520),
    (0.142, 0.520),
]
CURTAIN = [
    (0.08, 0.08),
    (0.183, 0.08),
    (0.184, 0.158),
    (0.172, 0.20),
    (0.150, 0.30),
    (0.136, 0.365),
    (0.147, 0.42),
    (0.157, 0.50),
    (0.160, 0.56),
    (0.08, 0.56),
]
BARS = [
    [(0.14, 0.322), (0.70, 0.322), (0.70, 0.340), (0.14, 0.340)],
    [(0.402, 0.15), (0.417, 0.15), (0.417, 0.33), (0.402, 0.33)],
]
SEAM = 0.615  # on the country study: where the near field begins


def _window(c, t, shot):
    land = canvas_image(country())
    x0, y0, x1, y1 = 0.14 * WIDE, 0.150 * TALL, 0.70 * WIDE, 0.525 * TALL
    s = (y1 - y0) / (0.72 * TALL)  # the study's rows 0.14 to 0.86 fill the glass
    top = y0 - 0.14 * TALL * s
    seam = top + SEAM * TALL * s
    glass = skia.Path()
    glass.addPoly([skia.Point(x, y) for x, y in poly(GLASS)], True)
    c.save()
    c.clipPath(glass, skia.ClipOp.kIntersect, True)
    for clip, speed in (((x0, y0, x1, seam), 70.0), ((x0, seam, x1, y1), 470.0)):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(*clip))
        c.translate(x0 - 300 - speed * (t - 131.97), top)
        c.scale(s, s)
        c.drawImage(land, 0, 0, CUBIC)
        c.restore()
    # a ridge between two paddies, and on it the child he was, running after the train
    ry = seam + 0.30 * (y1 - seam)
    dabs.dab(c, x0, ry + 3, x1, ry + 1, 9.0, (0.60, 0.52, 0.36), 4, 0.9)
    bx = lerp(x1 + 60, x0 + 40, seg(t, 132.5, 137.2))
    dabs.strip("boy_run").draw(
        c, bx, ry, 124.0, dabs.stepped(t, 131.97, 2, 8), tint=(1.0, 0.97, 0.9)
    )
    sheen = skia.GradientShader.MakeLinear(
        [skia.Point(x0, y0), skia.Point(x1, y1)],
        [
            skia.Color(255, 250, 235, 46),
            skia.Color(255, 250, 235, 0),
            skia.Color(255, 250, 235, 24),
        ],
        [0.0, 0.45, 1.0],
    )
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), skia.Paint(Shader=sheen, BlendMode=SCREEN))
    c.restore()
    img = canvas_image(shot.state(t)[1])
    for bar in BARS + [CURTAIN]:
        front(c, img, poly(bar))


# ---- 137.29: the tunnel -------------------------------------------------------------------------
DARK = [(0.065, 0.135), (0.662, 0.135), (0.668, 0.615), (0.065, 0.615)]


def _tunnel(c, t, shot):
    """A lamp of the tunnel goes by on every beat: a bar of warm light across the black glass
    and a breath of it in the carriage. (The reflection changes under one of them.)"""
    k = (t - BEAT0) / BEAT
    u = k - math.floor(k)
    if u < 0.5:
        x = lerp(0.70, 0.02, u / 0.5) * WIDE
        a = math.sin(math.pi * u / 0.5)
        glass = skia.Path()
        glass.addPoly([skia.Point(px, py) for px, py in poly(DARK)], True)
        c.save()
        c.clipPath(glass, skia.ClipOp.kIntersect, True)
        sh = skia.GradientShader.MakeLinear(
            [skia.Point(x - 190, 0), skia.Point(x + 190, 0)],
            [
                skia.Color(255, 200, 120, 0),
                skia.Color(255, 214, 140, int(150 * a)),
                skia.Color(255, 200, 120, 0),
            ],
        )
        c.drawRect(
            skia.Rect.MakeLTRB(x - 190, 0, x + 190, TALL), skia.Paint(Shader=sh, BlendMode=SCREEN)
        )
        c.restore()
        glow(c, x, 0.62 * TALL, 620, (1.0, 0.78, 0.45), 0.10 * a)


def _tunnel_light(F, t, shot):
    wash(F.c, (1.0, 0.98, 0.93), 0.97 * ease(seg(t, 146.25, 147.45)), mode=SCREEN)


# ---- 147.53: the gate ---------------------------------------------------------------------------
def _gate_cam(t, shot, w, h):
    u = ease(seg(t, 147.9, 151.6))
    return Cam(0.5 * w, lerp(0.30, 0.66, u) * h, lerp(0.80, 0.76, u) * w)


def _gate(c, t, shot):
    sway(c, t, shot, rule=greens(0.25, 0.62), n=700, amp=3.0, period=3.0)


def _gate_light(F, t, shot):
    wash(F.c, (1.0, 0.98, 0.93), 0.97 * (1 - ease(seg(t, 147.5272, 148.5))), mode=SCREEN)


# ---- 151.97: three bicycles under the ginkgos ---------------------------------------------------
def _leaves(n=26, seed=3, drift=36.0, size=17.0, fall=5.5):
    def over(c, t, shot):
        dabs.falling(
            c,
            t,
            (0, -30, WIDE, TALL),
            n,
            GINKGO,
            size,
            fall=fall,
            drift=drift,
            seed=seed,
            sway=34.0,
        )

    return over


def _avenue(c, t, shot):
    turn = int((t - 151.97) * 30 / 3)
    for who, lag, h in (
        ("cam_ride_tall", 0.0, 372),
        ("cam_ride_me", 0.21, 366),
        ("cam_ride_glasses", 0.42, 350),
    ):
        x = (0.20 - lag) * WIDE + 640.0 * (t - 151.97)
        dabs.strip(who).draw(
            c,
            x,
            0.845 * TALL,
            h,
            ((turn + int(lag * 20)) % 4 + 0.5) / 8,
            loop=False,
            tint=(1.0, 0.95, 0.86),
        )
    _leaves(30, 3)(c, t, shot)


def _riders(c, t, shot):
    # the air they ride through: leaves streaming back past them
    dabs.falling(
        c,
        t,
        (0, 0, WIDE, TALL),
        34,
        GINKGO,
        19.0,
        fall=3.6,
        drift=-520.0,
        seed=6,
        sway=20.0,
        turn=3.0,
    )


# ---- 162.79: down the avenue into the low sun ---------------------------------------------------
def _gold(c, t, shot):
    glow(c, *at(0.505, 0.50), 560, (1.0, 0.86, 0.55), 0.26)
    go = seg(t, 162.2, 169.4)
    x, y, k = away(at(0.50, 0.985), at(0.503, 0.505), go, 4.2)
    dabs.strip("cam_walk_back").draw(
        c, x, y, 560 * k, dabs.stepped(t, 162.79, 4, 8), tint=(1.0, 0.93, 0.80)
    )
    _leaves(36, 8, drift=22.0)(c, t, shot)


# ---- 168.61: the dormitory, the call ----------------------------------------------------------
def _hotpot(c, t, shot):
    air.smoke(
        c,
        t,
        *at(0.497, 0.675),
        n=8,
        rise=230.0,
        spread=60.0,
        size=34.0,
        col=(1.0, 0.95, 0.88),
        period=2.6,
        alpha=0.22,
        seed=2,
    )
    glow(c, *at(0.497, 0.66), 300, (1.0, 0.70, 0.40), 0.10 + 0.03 * math.sin(t * 5.0))


def _buzz_cam(t, shot, w, h):
    """The telephone rings: the picture trembles with it, in short bursts."""
    on = ((t - 169.74) % 0.5556) < 0.30
    j = (2.5 if int(t * 30) % 2 else -2.5) if on else 0.0
    return Cam(0.52 * w + j, 0.5 * h - 0.4 * j, lerp(0.86, 0.80, seg(t, 169.74, 170.58)) * w)


def _shadows(c, t, shot):
    """Their shadows go over the table as they laugh, the telephone dark in the middle."""
    for q, (fx, fy) in enumerate(((0.2, 0.3), (0.75, 0.25), (0.5, 0.9))):
        x = fx * WIDE + 160 * math.sin(t * 2.2 + q * 2.0)
        air.shade(c, x, fy * TALL + 60 * math.cos(t * 1.7 + q), 520, 300, 0.20, (0.30, 0.20, 0.30))


# ---- 173.37: the lake ---------------------------------------------------------------------------
def _lake(c, t, shot):
    glints(c, t, shot, bright(0.60, 1.0), n=520, bright_=0.50, gain=0.9)
    glow(c, *at(0.345, 0.26), 330, (1.0, 0.80, 0.50), 0.14 + 0.02 * math.sin(t * 1.3))
    air.motes(
        c,
        t,
        (0.0, 0.05 * TALL, WIDE, 0.5 * TALL),
        14,
        col=(1.0, 0.9, 0.5),
        seed=3,
        size=5.0,
        alpha=0.7,
    )


def _water(c, t, shot):
    glints(c, t, shot, bright(0.30, 1.0), n=620, bright_=0.50, gain=0.9)
    glow(c, *at(0.665, 0.60), 210, (1.0, 0.85, 0.5), 0.16 + 0.08 * math.sin((t - 175.86) * 2.6))


# ---- 180.93: the rain ----------------------------------------------------------------------------
def _rain(n=260, drops=24, y0=0.60):
    def over(c, t, shot):
        air.ripples(c, t, (0, y0 * TALL, WIDE, TALL), drops, seed=3)
        air.rain(c, t, (-200, -100, WIDE + 200, TALL + 100), n, seed=2)

    return over


def _rainface(c, t, shot):
    air.rain(
        c, t, (-200, -100, WIDE + 200, TALL + 100), 150, seed=5, length=70.0, width=3.2, alpha=0.36
    )


# ---- 191.46: the library ------------------------------------------------------------------------
def _lamp(fx, fy, r=300, a=0.12):
    def over(c, t, shot):
        glow(c, *at(fx, fy), r, (1.0, 0.82, 0.5), a + 0.02 * math.sin(t * 2.1))

    return over


# ---- 196.95: the washroom ------------------------------------------------------------------------
def _wash(c, t, shot):
    x, y = at(0.118, 0.66)
    for i in range(7):  # the tap runs
        k = (t * 3.1 + i / 7) % 1.0
        dabs.dab(
            c,
            x + 1.5 * math.sin(i * 2.4),
            y + 150 * k,
            x,
            y + 150 * k + 26,
            4.5,
            (0.86, 0.93, 0.96),
            i,
            0.75,
        )
    flick = 0.04 * (math.sin(t * 37.0) > 0.92)
    glow(c, *at(0.50, 0.11), 700, (0.86, 1.0, 0.92), 0.07 + flick)


SHOTS = [
    Tab(
        127.5272,
        "station2",
        ("road_sta_a", (129.75, "road_sta_b", 1.1)),
        cam=((0.52, 0.5, 0.94), (0.47, 0.5, 1.0)),
    ),
    Tab(
        131.97,
        "trainwin",
        ("road_win_a", (beat(135.3), "road_win_b")),
        cam=((0.47, 0.44, 0.90), (0.44, 0.42, 0.80)),
        enter=0.6,
        over=_window,
        also=country,
    ),
    Tab(
        137.29,
        "tunnel",
        ("road_tun_a", (beat(138.65), "road_tun_m")),
        cam=((0.47, 0.47, 0.92), (0.52, 0.47, 0.84)),
        enter=0.45,
        sweep=(-1.0, 0.05),
        over=_tunnel,
        lit=_tunnel_light,
    ),
    Tab(147.5272, "gate", ("cam_d_b",), cam=_gate_cam, over=_gate, lit=_gate_light, strokes=True),
    Tab(
        151.97,
        "avenue",
        ("cam_ride_bg",),
        cam=((0.47, 0.52, 0.92), (0.53, 0.52, 0.92)),
        enter=0.7,
        over=_avenue,
        sweep=(-1.0, 0.06),
    ),
    Tab(
        156.42,
        "riders",
        ("cam_e2_a", (158.0, "cam_e2_b", 0.7)),
        cam=((0.48, 0.5, 0.94), (0.52, 0.5, 0.94)),
        over=_riders,
    ),
    Tab(
        162.79,
        "gold",
        ("anchor_ginkgo",),
        cam=((0.5, 0.56, 1.0), (0.5, 0.52, 0.84)),
        enter=0.8,
        over=_gold,
    ),
    Tab(
        168.61,
        "hotpot",
        ("cam_g_a",),
        cam=((0.5, 0.52, 0.9), (0.5, 0.52, 0.86)),
        enter=0.5,
        over=_hotpot,
    ),
    Tab(169.74, "ringing", ("cam_g2_a",), cam=_buzz_cam),
    Tab(
        170.58,
        "silenced",
        ("cam_g_b", (beat(171.41), "cam_g3_b")),
        cam=((0.5, 0.54, 0.80), (0.5, 0.54, 0.76)),
        over=_hotpot,
    ),
    Tab(
        172.526,
        "darkphone",
        ("cam_g4_a",),
        cam=((0.55, 0.5, 0.84), (0.57, 0.5, 0.78)),
        over=_shadows,
    ),
    Tab(
        173.37,
        "lake",
        ("cam_h_a",),
        cam=((0.56, 0.42, 0.80), (0.56, 0.5, 0.96)),
        enter=0.7,
        over=_lake,
        strokes=True,
    ),
    Tab(
        175.86,
        "water",
        ("cam_h_b",),
        cam=((0.5, 0.46, 1.0), (0.56, 0.56, 0.84)),
        enter=0.8,
        sweep=(0.05, 1.0),
        over=_water,
        strokes=True,
    ),
    Tab(
        178.09,
        "sketch",
        ("cam_i_a", (beat(179.1), "cam_i_b")),
        cam=((0.44, 0.5, 0.86), (0.46, 0.5, 0.94)),
        enter=0.5,
    ),
    Tab(
        179.98,
        "box",
        ("cam_i2_a", (beat(180.3), "cam_i2_b", 0.4)),
        cam=((0.56, 0.52, 0.9), (0.5, 0.5, 1.0)),
        sweep=(-1.0, 0.1),
    ),
    Tab(
        180.8606,
        "rain",
        ("cam_j_a",),
        cam=((0.5, 0.5, 1.0), (0.54, 0.5, 0.86)),
        enter=0.6,
        over=_rain(),
    ),
    Tab(
        184.74,
        "rainface",
        ("cam_j2_a", (beat(186.2), "cam_j2_b")),
        cam=((0.5, 0.5, 1.0), (0.47, 0.5, 0.92)),
        over=_rainface,
    ),
    Tab(
        187.05,
        "fair",
        ("cam_k_a", (beat(189.4), "cam_k_b")),
        cam=((0.44, 0.52, 0.78), (0.5, 0.5, 1.0)),
    ),
    Tab(
        191.46,
        "library",
        ("cam_l1_a", (192.8, "cam_l2_a", 0.45), (193.63, "cam_l3_a", 0.45)),
        cam=((0.5, 0.5, 1.0), (0.46, 0.52, 0.92)),
        enter=0.6,
        over=_lamp(0.32, 0.62),
        sweep=(-1.0, 0.06),
    ),
    Tab(
        195.02,
        "midnight",
        ("cam_l4_a", (beat(195.5), "cam_l4_b")),
        cam=((0.46, 0.52, 0.92), (0.40, 0.55, 0.78)),
        enter=0.7,
        over=_lamp(0.24, 0.66, 340, 0.14),
    ),
    Tab(
        196.95,
        "washroom",
        ("cam_m_a", (197.5, "cam_m_b", 0.45)),
        cam=((0.5, 0.5, 1.0), (0.55, 0.47, 0.86)),
        over=_wash,
    ),
]
