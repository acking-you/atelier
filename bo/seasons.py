"""54.19 to 63.08: the village entrance under the great camphor tree, one view four times, a
season every two bars. Each is a page of a book, turned on its bar line (bo/book.py; the film
makes the turns, both pages living while a page turns), and the figures on it are small acts of
their season. Places on the studies are in the studies' own film px (1920 across), times K to
reach the canvas.
"""

from __future__ import annotations

import math

import numpy as np

from mv.engine.palette import to_oklab

from . import dabs, life
from .actor import DOG_PACE, Light, Stroll, X, Y, snow, strip_layer
from .layers import Cut, apart
from .puppet import BOY12, SEAT, puppet
from .scene import Eye, Space, Take
from .stage import WIDE, glow, lerp, motif, seg
from .tableau import BEAT, Scene, kept

BARS = (54.1939, 56.4161, 58.6383, 60.8606, 63.0828)  # the five pages turned
LEAF = [(0.85, 0.55, 0.23), (0.79, 0.39, 0.18), (0.89, 0.69, 0.29), (0.66, 0.31, 0.16)]
PETAL = [(0.98, 0.84, 0.87), (1.0, 0.91, 0.93), (0.96, 0.75, 0.80)]
TAU = 2 * math.pi

STUDY = (("anchor_camphor", 3), ("vil_k_autumn", 4), ("vil_k_winter", 5), ("vil_k_spring", 6))
K = 1.25  # the studies' film px (1920 across) to canvas px


def season_space(k: int) -> Space:
    return kept(("season", k), lambda: _season_space(k), 6)


def _season_space(k: int) -> Space:
    study, seed = STUDY[k]
    ap = apart(
        study,
        (Cut("tree", (0.0, 0.0, 0.66, 0.80), lift=0.05, edge=k != 2),),
        seed=seed,
        sweep=(1.0, 0.06),
    )
    tree = ap.cards[0]
    sp = Space(ap, ref=tree.near, wide=0.92 * WIDE)
    h, w = tree.mask.shape
    yy = np.mgrid[0:h, 0:w][0] / h
    sp.w_tree = life.weight(tree.mask * np.clip((0.56 - yy) / 0.3, 0, 1), sp.size)
    lab = to_oklab(motif(study).astype(np.float32) / 255)
    field = (yy > 0.55) & (yy < 0.78) & ~tree.mask
    field &= (lab[..., 2] > 0.08) if k == 1 else (lab[..., 1] < -0.03)
    sp.w_field = life.weight(field if k != 2 else field & False, sp.size)
    sp.tree_near = tree.near
    if k == 1:  # Grandma and he in the rice, as one drawing that breathes
        rgba, box = strip_layer("vil_k_harvest", 2, 1950.0, 890.0, 312.0, (1.0, 0.96, 0.88))
        sp.add("harvest", rgba, sp.near_at(1950, 890), box)
    return sp


def seasons_eye(t: float) -> Eye:
    """One slow move across all four, so that the pages stay in register."""
    u = seg(t, BARS[0] - 0.5, BARS[4] + 0.5)
    return Eye(lerp(1150, 1250, u), 705.0, lerp(1.0, 1.05, u))


def _season(k: int, t: float, scale: float, amp: float) -> tuple:
    sp = season_space(k)
    T = Take(t, scale)
    eye = seasons_eye(t)
    sp.back(T, eye, bend=life.wind(sp.w_field, amp, 2.6, 900.0))
    sp.card(T, eye, "tree", bend=life.wind(sp.w_tree, amp * 1.2, 3.1, 1100.0, seed=1.0 + k))
    return sp, T, eye


def summer(t: float, scale: float) -> Take:
    sp, T, eye = _season(0, t, scale, 5.0)
    with sp.at(T, eye, 0.08) as c:
        glow(c, X(0.622), Y(0.345), 420, (1.0, 0.86, 0.62), 0.22)
    with sp.at(T, eye, sp.tree_near) as c:
        dabs.strip("vil_dog_sit").draw(c, 950 + 255 * K, 905 * K, 190 * K, 0.0, loop=False)
        a = 0.21 * math.sin(TAU * (t - BARS[0]) / (2 * BEAT))
        b = 0.21 * math.sin(TAU * (t - BARS[0]) / (2 * BEAT) + 2.2)
        nod = 0.012 * math.sin(TAU * t / 3.1)
        puppet(SEAT).free(c, 760 * K, 838 * K, 330 * K, {"shinL": a, "shinR": b, "body": nod})
        u = seg(t, 54.3, 56.9)
        dabs.dragonfly(
            c, lerp(2300, 1250, u), 700 + 30 * math.sin(t * 2.4) + 9 * math.sin(t * 7.1), 26, t, -1
        )
    return T


def autumn(t: float, scale: float) -> Take:
    sp, T, eye = _season(1, t, scale, 6.0)
    sp.card(
        T,
        eye,
        "harvest",
        bend=life.both(
            life.breathe((1790, 590, 1960, 895), 0.010, 2.6, 0.0, sway=0.004),
            life.breathe((1950, 600, 2110, 895), 0.012, 2.2, 1.5),
        ),
    )
    with sp.at(T, eye, sp.tree_near) as c:
        dabs.falling(c, t, (150, 225, 1250, 1125), 18, LEAF, 13.0, fall=4.2, drift=26.0, seed=3)
    return T


def winter(t: float, scale: float) -> Take:
    sp, T, eye = _season(2, t, scale, 1.8)
    bx = 1640 * K - 150.0 * (t - BARS[2])  # a coach on the far road, which does not stop
    with sp.at(T, eye, sp.near_at(1500, 757)) as c:
        dabs.strip("vil_coach").draw(
            c, bx, 606 * K, 40 * K, 0.0, face=-1, loop=False, tint=(0.93, 0.94, 0.98), ground=False
        )
    with sp.at(T, eye, sp.near_at(2012, 1131)) as c:
        look = sum(t >= q for q in (59.5, 60.2))  # his head goes after it
        br = 1.0 + 0.006 * math.sin(TAU * t / 3.0)
        c.save()
        c.translate(1610 * K, 905 * K)
        c.scale(1.0, br)
        dabs.strip("vil_k_winter_boy").draw(
            c, 0, 0, 300 * K, (look + 0.5) / 3, loop=False, tint=(0.96, 0.96, 1.0)
        )
        c.restore()
    snow(sp, T, eye, t, 18, 1.5)
    return T


def spring(t: float, scale: float) -> Take:
    sp, T, eye = _season(3, t, scale, 5.0)
    who = Stroll(BOY12, 1.46, 390 * K, 915 * K, 330.0, BARS[3])
    light = Light(side=1.0, shadow=0.26, lay=0.5)
    dog_x = who.x(BARS[4]) - 150 - DOG_PACE * 150 * K * (BARS[4] - t)  # it catches him up
    with sp.at(T, eye, sp.near_at(dog_x, 948 * K)) as c:
        dabs.strip("vil_dog_trot").draw(c, dog_x, 948 * K, 150 * K, dabs.stepped(t, BARS[3], 2, 8))
    with sp.at(T, eye, sp.near_at(who.x(t), who.y)) as c:  # on the ground he stands on
        who.draw(c, t, light)
    with sp.at(T, eye, sp.tree_near) as c:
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
    return T


SHOTS = [
    Scene(BARS[0], "summer", summer, prep=lambda: season_space(0)),
    Scene(BARS[1], "autumn", autumn, prep=lambda: season_space(1)),
    Scene(BARS[2], "winter", winter, prep=lambda: season_space(2)),
    Scene(BARS[3], "spring", spring, prep=lambda: season_space(3)),
]
