"""54.19 to 63.08: the village entrance under the great camphor tree, one view painted four
times, a season every two bars. Each canvas is laid over the one before from the left, like a
page turned (the owner's favourite device of version 2), and the figures on it are small acts
of their season. Places on the studies are in the studies' own film px (1920 across), times
PLATE to reach the canvas.
"""

from __future__ import annotations

import math
from functools import cache

from . import dabs
from .paint import Painting, painted
from .stage import (
    PLATE,
    TALL,
    WIDE,
    Cam,
    Frame,
    Shot,
    canvas_image,
    ease,
    front,
    glow,
    lerp,
    motif,
    seg,
)

K = PLATE
BARS = (54.1939, 56.4161, 58.6383, 60.8606, 63.0828)


def _canvas(name: str, study: str, seed: int) -> Painting:
    return painted(name, motif(study), seed=seed, wide=WIDE, sweep=(1.0, 0.06))


@cache
def summer() -> Painting:
    return _canvas("k_summer", "anchor_camphor", 3)


@cache
def autumn() -> Painting:
    return _canvas("k_autumn", "vil_k_autumn", 4)


@cache
def winter() -> Painting:
    return _canvas("k_winter", "vil_k_winter", 5)


@cache
def spring() -> Painting:
    return _canvas("k_spring", "vil_k_spring", 6)


def _cam(t: float) -> Cam:
    """One slow drift across all four, so that the pages stay in register."""
    return Cam(WIDE / 2, TALL / 2, WIDE).mix(Cam(1250, 682, 2320), ease(seg(t, BARS[0], 63.6)))


SEAT = (760 * K, 838 * K, 330 * K)  # the boy on the stone seat: where his feet hang, his height


def shot_summer(F: Frame) -> tuple:
    """Summer, late afternoon: he sits on the seat swinging his legs, the dog beside it, both
    looking down the road; a dragonfly crosses the field."""
    t = F.t
    p, cam = summer(), _cam(t)
    with F.on(canvas_image(p), cam) as c:
        glow(c, 0.622 * WIDE, 0.345 * TALL, 420, (1.0, 0.86, 0.62), 0.22)
        swing = (0, 1, 2, 1)[int((t - BARS[0]) * 30 / 8) % 4]
        dabs.strip("vil_dog_sit").draw(c, SEAT[0] + 255 * K, 905 * K, 190 * K, 0.0, loop=False)
        dabs.strip("vil_k_seat").draw(
            c, SEAT[0], SEAT[1], SEAT[2], (swing + 0.5) / 3, loop=False, ground=False
        )
        u = seg(t, 54.6, 56.9)
        dabs.dragonfly(
            c,
            lerp(2300, 1250, u),
            700 + 30 * math.sin(t * 2.4) + 9 * math.sin(t * 7.1),
            26,
            t,
            face=-1,
        )
    return p, cam


HARVEST = (1560 * K, 712 * K, 250 * K)
RICE = [(1150 * K, 722 * K), (WIDE, 718 * K), (WIDE, 800 * K), (1150 * K, 800 * K)]
LEAF = [(0.85, 0.55, 0.23), (0.79, 0.39, 0.18), (0.89, 0.69, 0.29), (0.66, 0.31, 0.16)]


def shot_autumn(F: Frame) -> tuple:
    """Autumn: the rice is gold; Grandma cuts it and he carries a sheaf to her, in the field
    beyond the seat (four drawings on the beats); leaves come down from the tree."""
    t = F.t
    p, cam = autumn(), _cam(t)
    img = canvas_image(p)
    with F.on(img, cam) as c:
        pose = sum(t >= x for x in (57.0, 57.55, 58.1))
        dabs.strip("vil_k_harvest").draw(
            c,
            HARVEST[0],
            HARVEST[1],
            HARVEST[2],
            (pose + 0.5) / 4,
            loop=False,
            tint=(1.0, 0.96, 0.88),
            ground=False,
        )
        front(c, img, RICE)  # they stand in the rice
        dabs.falling(
            c,
            t,
            (120 * K, 180 * K, 1000 * K, 900 * K),
            16,
            LEAF,
            13.0,
            fall=4.2,
            drift=26.0,
            seed=3,
        )
    return p, cam


SNOW = [(0.97, 0.97, 1.0), (0.90, 0.92, 0.98), (0.84, 0.87, 0.95)]
# Where a page's figure stands matters at the turn: the pages are laid from the left, so a figure
# must stand to the right of the one on the page before (or come in after the turn), or for a few
# frames the boy would be on the canvas twice. Summer's seat, autumn's rice, then here.
WINTER_X = 1610 * K


def shot_winter(F: Frame) -> tuple:
    """Winter: snow; he stands by the seat in his padded coat, and his head follows a coach that
    goes by on the far road without stopping."""
    t = F.t
    p, cam = winter(), _cam(t)
    with F.on(canvas_image(p), cam) as c:
        # far off, a coach is small and slow: about forty km/h at this distance
        bx = 1640 * K - 150.0 * (t - BARS[2])
        dabs.strip("vil_coach").draw(
            c, bx, 606 * K, 40 * K, 0.0, loop=False, face=-1, tint=(0.93, 0.94, 0.98), ground=False
        )
        look = sum(t >= x for x in (59.5, 60.2))
        dabs.strip("vil_k_winter_boy").draw(
            c, WINTER_X, 905 * K, 300 * K, (look + 0.5) / 3, loop=False, tint=(0.96, 0.96, 1.0)
        )
        dabs.falling(
            c,
            t,
            (0, -40, WIDE, TALL),
            150,
            SNOW,
            9.0,
            fall=6.5,
            drift=-22.0,
            seed=8,
            sway=14.0,
            round_=True,
            alpha=0.9,
        )
    return p, cam


PETAL = [(0.98, 0.84, 0.87), (1.0, 0.91, 0.93), (0.96, 0.75, 0.80)]
WALK_H = 390 * K
# his walk at twelve: a stride pair covers 0.76 of his height, eight drawings of four frames each
WALK_V = 0.76 * WALK_H / (32 / 30)


def shot_spring(F: Frame) -> tuple:
    """Spring: blossom and flooded paddies; at twelve, with a school bag, he walks along the road
    to school, the dog trotting behind him; petals."""
    t = F.t
    p, cam = spring(), _cam(t)
    with F.on(canvas_image(p), cam) as c:
        x = -230 * K + WALK_V * (t - BARS[3])  # he comes in when the page has turned
        dabs.strip("vil_dog_trot").draw(
            c, x - 235 * K, 948 * K, 150 * K, dabs.stepped(t, BARS[3], 3, 8)
        )
        dabs.strip("vil_k_walk12").draw(c, x, 915 * K, WALK_H, dabs.stepped(t, BARS[3], 4, 8))
        dabs.falling(
            c,
            t,
            (150 * K, 240 * K, 1100 * K, 900 * K),
            34,
            PETAL,
            9.0,
            fall=5.0,
            drift=30.0,
            seed=5,
        )
    return p, cam


SHOTS = [
    Shot(BARS[0], "summer", shot_summer, enter=0.75),
    Shot(BARS[1], "autumn", shot_autumn, enter=0.75),
    Shot(BARS[2], "winter", shot_winter, enter=0.75),
    Shot(BARS[3], "spring", shot_spring, enter=0.75),
]
