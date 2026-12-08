"""Who is on the road and what happens, from the first frame to the departure of the train
(0 to 127.53): the village, the four seasons of waiting, the county-town school.

Each stretch is a function that adds to the frame's cast: [(depth, fn(M))]. Places are fixed
by the moment the walker reaches them (S(t): where he is at t).
"""

from __future__ import annotations

import math

import numpy as np

from . import air, brush
from . import things as T
from .figure import (
    DAD,
    FRIEND,
    GRANNY,
    MUM,
    STAND,
    TEEN,
    Actor,
    crouch,
    dog,
    ease,
    keyed,
    mixp,
    person,
    sit,
    wave,
)
from .score import BEAT, BEAT0, END, SUBJ, SWEEP, S, beat
from .troupe import SELF, T_AGE, Crowd, hero, hero_kind, hero_x, into, rider, thing
from .world import AUTUMN, CX, SKY, SPRING, SUMMER, WATER, WINTER, YH, ZR, F, lamp_light, put

SNOW = [(0.97, 0.97, 1.0), (0.90, 0.92, 0.98), (0.84, 0.87, 0.95)]
PETAL = [(0.98, 0.84, 0.87), (1.0, 0.91, 0.93), (0.96, 0.75, 0.80)]
LEAF = [(0.85, 0.55, 0.23), (0.79, 0.39, 0.18), (0.89, 0.69, 0.29)]


def seasonal(out, v, env, make, X, Z, key, **kw):
    """Something that stands through the seasons: while one is being painted over another it
    is both, each on its side of the front."""
    if env.season2 is None:
        out.append((Z, lambda M: put(M, v, env, make(env.season), X, Z, key=key, **kw)))
    else:
        out.append((Z, lambda M: put(M, v, env, make(env.season), X, Z, key=key, state=1, **kw)))
        out.append((Z, lambda M: put(M, v, env, make(env.season2), X, Z, key=key, state=2, **kw)))


def of_state(env, t, t_from=None, t_to=None):
    """For someone who belongs to the world before a turn (t_to) or after one (t_from): whether
    they are in the frame at all, and on which side of the front."""
    if t_from is not None and t < t_from:
        return None
    if t_to is not None and t >= t_to + SWEEP:
        return None
    if t_from is not None and t < t_from + SWEEP:
        return 2
    if t_to is not None and t >= t_to:
        return 1
    return 0


def follow(kind, off, t0, t1, key, z=ZR, phase=0.3, wait=None):
    """Someone who walks the walker's own road beside him from t0 to t1 (and stands before and
    after); wait: where they stand before t0 (else off from where he will be)."""
    keys = [(0.0, 0.0), (t0, 0.0)] + [k for k in SUBJ if t0 < k[0] < t1] + [(t1, 0.0), (END, 0.0)]
    a = Actor(kind, 0.0, keys, z=z, phase=phase, key=key)
    return a.pin(t0, (S(t0) + off) if wait is None else wait)


# ---- places --------------------------------------------------------------------------------------
X_DITCH = S(14.47)
X_HOME2 = S(38.5) + 12.0  # the house where they are home for New Year
X_BUS1 = S(49.1) - 0.2  # where the bus waits on the winter morning
X_SEAT = S(54.3)
X_TREE = X_SEAT + 2.4
X_TRUNK = hero_x(T_AGE) + 0.117 * 3.0
X_BUS2 = S(68.5) + 3.4
X_STOP = S(76.8) + 3.4  # the bus stop in the town
X_RACK = hero_x(96.3) + 0.117 * 3.5  # the tree they pass behind, and come out riding
X_SELF1 = hero_x(107.0) + 0.5
X_OFF = hero_x(111.6) + 0.117 * 3.0  # and the one where they get down
X_SCHOOL = S(118.5) + 5.0
Z_SCHOOL = 30.0
X_TRAIN = S(127.53) + 1.2  # the window he will sit at
BUS1 = Actor(TEEN, 0.0, [(0, 0), (50.3, 0), (52.0, 6.0), (56, 13.0), (END, 13.0)]).pin(50.3, X_BUS1)
BUS3 = Actor(TEEN, 0.0, [(0, 0), (78.0, 0), (80.0, 6.0), (84, 11.0), (END, 11.0)]).pin(78.0, X_STOP)
FARBUS = Actor(TEEN, 0.0, [(0, 9.0), (END, 9.0)]).pin(35.6, S(35.6) + 4.0)
DADS = follow(DAD, 1.25, 38.5, 49.5, 31, z=12.3, phase=0.0)
MUMS = follow(MUM, -1.15, 38.5, 49.6, 32, z=11.7, phase=0.5)
GRAN = Actor(
    GRANNY,
    0.0,
    [
        (0, 0),
        (51.8, 0),
        (52.3, 1.0),
        (55.0, 1.0),
        (55.5, 0),
        (61.6, 0),
        (62.4, 1.3),
        (67.6, 1.3),
        (68.2, 0),
        (END, 0),
    ],
    z=12.5,
    phase=0.5,
    key=33,
).pin(56.0, X_SEAT - 1.5)
GRAN2 = Actor(GRANNY, 0.0, [(0, 0), (END, 0)], z=12.6, key=34).pin(0, S(125.7) + 1.4)
PAL = Actor(
    FRIEND,
    0.0,
    [(0, 0), (90.6, 0), (91.0, 3.2), (92.2, 3.2), (92.8, 1.3)]
    + [k for k in SUBJ if 92.8 < k[0] < 122.0]
    + [(122.0, 1.3), (122.5, 0), (END, 0)],
    z=12.5,
    phase=0.5,
    key=35,
    run=[(90.6, 0), (91.0, 1), (92.2, 1), (92.8, 0)],
)
PAL.pin(92.8, S(92.8) - 0.95)
PAL.speed = None
PAL_OFF = [
    (96.0, 0.0),
    (101.3, -0.4),
    (102.6, 3.2),
    (103.5, 3.4),
    (105.9, -2.2),
    (111.0, -0.4),
    (112.0, 0.0),
]
PUPILS = Crowd(
    [TEEN, FRIEND],
    7,
    80.0,
    S(80.0) + 6.0,
    16.0,
    speed=(1.0, 1.4),
    z=(12.6, 13.6),
    seed=2,
    sign=-1.0,
)
PUPILS2 = Crowd(
    [TEEN, FRIEND], 5, 80.0, S(80.0) - 4.0, 14.0, speed=(1.5, 1.8), z=(11.0, 11.6), seed=3
)


def crossings(t: float) -> list:
    """What cuts across the road near where the film is."""
    return [(X_DITCH - 0.55, X_DITCH + 0.55, WATER)] if t < 40 or t > 280 else []


def dog_path(t: float) -> float:
    return S(t)


# ---- 0 to 54: the village ---------------------------------------------------------------------
def village(t, v, env, out):
    thing(out, v, env, T.house(3, 0, 9.0), -7.5, 19.0, 901)
    thing(out, v, env, T.tree(5, "broad", 0, 11.0), -14.5, 21.0, 902)
    if t < 54.19:  # the yellow dog: it sits by him, runs behind him, trots after him
        dx = keyed(
            [
                (9.6, -0.9),
                (11.0, -1.5),
                (17.5, -1.3),
                (33.0, -1.3),
                (36.0, 1.0),
                (37.5, -1.5),
                (46.0, -1.9),
                (52.9, -1.9),
                (54.19, 1.3),
            ],
            t,
        )
        sit_k = keyed(
            [
                (9.4, 1.0),
                (9.9, 0.0),
                (34.6, 0.0),
                (35.3, 1.0),
                (36.2, 1.0),
                (36.6, 0.0),
                (42.6, 0.0),
                (43.3, 1.0),
                (46.4, 1.0),
                (46.9, 0.0),
                (48.8, 0.0),
                (49.4, 1.0),
                (50.9, 1.0),
                (51.2, 0.0),
                (53.8, 0.0),
                (54.19, 1.0),
            ],
            t,
        )
        out.append((11.5, lambda M: dog(M, v, env, hero_x(t) + dx, 11.5, dog_path, t, sit_k=sit_k)))
    if t < 46.45 + SWEEP:
        hop = 0.0
        if 14.19 <= t < 14.75:  # he leaps the ditch
            hop = 0.5 * math.sin(math.pi * (t - 14.19) / 0.56)
        base = hold = None
        grip = ""
        up = keyed([(24.7, 0.0), (27.6, 1.0), (33.6, 1.0), (36.0, 0.0)], t)
        if 24.5 < t < 36.4:  # the kite: its line in his raised hand
            base = STAND.but(rh=wave(t, 0.8 * min(1.0, up * 3 + 0.3), rate=0.0))
            grip = "r"

            def hold(M, J, px):
                air.kite(M, v, env, tuple(J["wrr"]), t, up, key=7)

        hero(out, v, env, t, base, hold, grip, up=hop)
    # the red dragonfly he runs after; it leaves him over the field
    if 8.6 < t < 19.5:
        away = ease((t - 16.3) / 2.6)
        fx = (
            hero_x(t)
            + keyed([(8.6, 5.0), (9.7, 1.4), (11.0, 2.3)], t)
            + 5.0 * away
            + 0.16 * math.sin(t * 5.1)
        )
        fy = 1.35 + 2.6 * away + 0.14 * math.sin(t * 2.3) + 0.05 * math.sin(t * 7.7)
        out.append((ZR - 0.3, lambda M: air.dragonfly(M, v, fx, ZR - 0.3 + 3 * away, fy, t)))
    for k in range(3):  # three birds cross the dawn as it is painted
        s = (t - 2.6 - 0.5 * k) / 7.6
        if 0 < s < 1:
            out.append(
                (
                    900.0,
                    lambda M, s=s, k=k: air.birds(
                        M,
                        v,
                        env,
                        [-80 + 2080 * s + 60 * k],
                        [air.sky_y(0.62 - 0.3 * s) + 70 * k + 26 * math.sin(s * 9 + k)],
                        [34 - 4 * k],
                        [t * 2.6 + 0.3 * k],
                    ),
                )
            )
    if 31.0 < t < 41.0:  # far off, a bus on the road to the village: they are coming home
        out.append((62.0, lambda M: put(M, v, env, T.bus(), FARBUS.x(t), 62.0, key=905)))
    # home at New Year: the house, its lanterns, mother and father
    if 14.0 < t < 75.0:
        seasonal(out, v, env, lambda s: T.house(5, s, 10.0), X_HOME2, 18.5, 903)
        for lx in (-1.6, 1.6):
            out.append(
                (
                    18.0,
                    lambda M, lx=lx: lamp_light(
                        M,
                        v,
                        env,
                        X_HOME2 + lx,
                        18.2,
                        2.6,
                        0.7,
                        (1.0, 0.42, 0.22),
                        key=910 + int(lx),
                    ),
                )
            )
    if 35.5 < t < 50.6:
        for who, face0 in ((DADS, -1.0), (MUMS, -1.0)):
            z, a = into(t, 49.3, 50.3, who.z, 13.4)
            face = face0 if t < 38.3 else None
            arm = (
                STAND.but(
                    lh=wave(
                        t, keyed([(36.6, 0.0), (37.0, 1.0), (38.0, 1.0), (38.4, 0.0)], t), big=True
                    )
                )
                if t < 38.5
                else None
            )
            # they look up at the fireworks with him
            out.append(
                (
                    z,
                    lambda M, who=who, z=z, a=a, face=face, arm=arm: who.paint(
                        M, v, env, t, arm, face=face, z=z, alpha=a
                    ),
                )
            )
    if 42.0 < t < 47.5:  # the fireworks, and their light on the paddies
        for k, (t0, fx, alt, r, col, inner) in enumerate(SHOW):
            out.append(
                (
                    800.0,
                    lambda M, k=k, t0=t0, fx=fx, alt=alt, r=r, col=col, inner=inner: air.firework(
                        M,
                        t,
                        beat(t0),
                        CX + (fx - 0.5) * 1900,
                        air.sky_y(alt),
                        r,
                        col,
                        inner,
                        seed=k,
                        water=YH + 6,
                    ),
                )
            )
    if 46.45 <= t < 56.0:  # the winter morning: the bus that takes them away
        st = of_state(env, t, 46.45, 54.1939)
        if st is not None:
            out.append(
                (13.9, lambda M: put(M, v, env, T.bus(), BUS1.x(t), 13.9, key=906, state=st))
            )
            out.append(
                (
                    0.5,
                    lambda M: air.falling(
                        M,
                        v,
                        env,
                        70,
                        SNOW,
                        9.0,
                        fall=7.0,
                        sway=14.0,
                        seed=8,
                        round_=True,
                        alpha=0.85
                        * keyed([(46.45, 0.0), (47.6, 1.0), (54.19, 1.0), (55.0, 0.0)], t),
                    ),
                )
            )


SHOW = [
    (42.53, 0.50, 0.62, 250, (1.0, 0.40, 0.30), (1.0, 0.82, 0.42)),
    (43.08, 0.72, 0.50, 200, (0.36, 0.80, 1.0), None),
    (43.64, 0.30, 0.70, 230, (1.0, 0.78, 0.26), (1.0, 0.42, 0.70)),
    (43.92, 0.60, 0.40, 140, (0.56, 1.0, 0.50), None),
    (44.19, 0.82, 0.74, 280, (1.0, 0.44, 0.74), (0.66, 0.76, 1.0)),
    (44.75, 0.42, 0.52, 220, (0.48, 0.70, 1.0), (1.0, 0.92, 0.7)),
    (45.03, 0.90, 0.44, 150, (1.0, 0.62, 0.24), None),
    (45.31, 0.60, 0.80, 320, (1.0, 0.82, 0.36), (1.0, 0.38, 0.34)),
    (45.86, 0.22, 0.56, 240, (0.80, 0.52, 1.0), (1.0, 0.86, 0.5)),
]


# ---- 46 to 71: he runs after the bus, waits four seasons, and leaves ----------------------------
def waiting(t, v, env, out):
    seasonal(out, v, env, lambda s: T.tree(7, "broad", s, 13.0), X_TREE, 15.6, 911)
    seasonal(out, v, env, T.seat, X_SEAT + 0.1, 12.35, 912)
    k = keyed([(54.0, 0.0), (54.5, 1.0), (61.0, 1.0), (61.5, 0.0)], t)  # how far he is sat down
    kind = hero_kind(t)
    swing = 0.10 * math.sin((t - 54.2) * math.pi / (2 * BEAT)) * (54.2 < t < 58.6)
    cold = keyed([(58.64, 0.0), (59.3, 1.0), (60.8, 1.0), (61.2, 0.0)], t)
    base = None
    if k > 0:
        s = sit(kind.look, seat=0.56, feet=0.42)
        s = s.but(
            lf=(s["lf"][0] + swing, s["lf"][1] + 0.10),
            rf=(s["rf"][0] - swing, s["rf"][1] + 0.10),
            lean=s["lean"] + 0.14 * cold,
            hp=0.25 * cold,
        )
        base = mixp(STAND, s, k)
    if 46.45 + SWEEP <= t < 63.0 and k >= 1.0:
        out.append(
            (
                ZR,
                lambda M: person(
                    M,
                    v,
                    env,
                    hero_x(t),
                    ZR,
                    _season_kind(t, v, env),
                    base.but(face=1.0),
                    1,
                    hat=True,
                ),
            )
        )
    elif 46.45 + SWEEP <= t < T_AGE + 4:
        hero(out, v, env, t, base)
    if 51.0 < t < 76.0:  # grandmother comes for him, waits beside him, and walks him to the bus
        g_wave = (
            STAND.but(rh=wave(t, keyed([(69.2, 0.0), (69.8, 1.0), (72.5, 1.0)], t), rate=1.2))
            if t > 69.0
            else None
        )
        gone = AUTUMN in (env.season, env.season2) or WINTER in (env.season, env.season2) and t > 56
        if not (56.4161 + SWEEP <= t < 60.8606) and not (gone and 56.5 < t < 60.8):
            st = (
                1
                if 56.4161 <= t < 56.4161 + SWEEP
                else (2 if 60.8606 <= t < 60.8606 + SWEEP else 0)
            )
            out.append((GRAN.z, lambda M: GRAN.paint(M, v, env, t, g_wave, state=st)))
    if 54.19 <= t < 76.0:
        sit_k = keyed([(54.2, 1.0), (61.4, 1.0), (62.0, 0.0), (68.3, 0.0), (68.9, 1.0)], t)
        dxx = keyed([(54.2, 1.3), (61.5, 1.3), (62.6, -1.2), (68.0, -1.3), (68.6, -2.4)], t)
        dx0 = hero_x(min(t, 68.6))
        out.append(
            (
                11.5,
                lambda M: dog(
                    M, v, env, dx0 + dxx, 11.5, (lambda q: S(min(q, 68.6))), t, sit_k=sit_k
                ),
            )
        )
    # autumn: grandmother cuts the rice in the field behind him; summer: a dragonfly over it
    st = of_state(env, t, 56.4161, 58.6383)
    if st is not None:
        cut = crouch(GRANNY.look, 0.55 + 0.1 * math.sin(t * 5.0)).but(face=-1.0)
        out.append(
            (19.0, lambda M: person(M, v, env, X_SEAT + 6.0, 19.0, GRANNY, cut, 36, state=st))
        )
        out.append(
            (
                0.6,
                lambda M: air.falling(
                    M,
                    v,
                    env,
                    14,
                    LEAF,
                    13.0,
                    fall=4.5,
                    seed=3,
                    alpha=keyed([(56.42, 0.0), (57.2, 1.0), (58.64, 1.0), (59.4, 0.0)], t),
                ),
            )
        )
    if of_state(env, t, 54.1939, 56.4161) is not None:
        u = (t - 54.3) / 2.8
        out.append(
            (
                16.0,
                lambda M: air.dragonfly(
                    M, v, X_SEAT + 9 - 11 * u, 16.0, 1.4 + 0.2 * math.sin(t * 2.4), t, -1.0, 2
                ),
            )
        )
    st = of_state(env, t, 58.6383, 60.8606)
    if st is not None:  # winter: snow, and far off a coach that does not stop
        out.append(
            (
                70.0,
                lambda M: put(
                    M,
                    v,
                    env,
                    T.bus(),
                    X_SEAT + 26 - 9.0 * (t - 58.6),
                    70.0,
                    key=907,
                    flip=-1.0,
                    state=st,
                ),
            )
        )
        out.append(
            (
                0.5,
                lambda M: air.falling(
                    M,
                    v,
                    env,
                    110,
                    SNOW,
                    9.0,
                    fall=6.5,
                    sway=14.0,
                    seed=8,
                    round_=True,
                    alpha=0.9 * keyed([(58.64, 0.0), (59.4, 1.0), (60.86, 1.0), (61.6, 0.0)], t),
                ),
            )
        )
    if of_state(env, t, 60.8606, 72.2) is not None:
        out.append(
            (
                0.6,
                lambda M: air.falling(
                    M,
                    v,
                    env,
                    26,
                    PETAL,
                    9.0,
                    fall=5.0,
                    seed=5,
                    alpha=keyed([(60.9, 0.0), (61.6, 1.0), (70.0, 1.0), (72.0, 0.0)], t),
                ),
            )
        )
    if 54.0 < t < 76.0:  # the great trunk he passes behind, a year older when he comes out; the bus
        thing(out, v, env, T.trunk(1, 1.0, 9.0), X_TRUNK, 10.6, 913)
        bx_ = X_BUS2 + (S(t) - S(69.5)) * (t > 69.5)
        sb = of_state(env, t, 60.8606)
        if sb is not None:
            out.append((13.9, lambda M: put(M, v, env, T.bus(), bx_, 13.9, key=908, state=sb)))


def _season_kind(t, v, env):
    """Who the waiting boy is as the season's paint reaches him."""
    from .troupe import _AGES
    from .troupe import SWEEP as SW

    t0 = max(q[0] for q in _AGES if q[0] <= t)
    if (
        env.season2 is not None
        and t - t0 < SW
        and not bool(env.side(float(v.sx(v.bx(hero_x(t), ZR))), 0.5))
    ):
        return hero_kind(t0 - 0.01)
    return hero_kind(t)


# ---- 68 to 127.5: the bus, the town, the school -----------------------------------------------
def school(t, v, env, out):
    if 68.2 <= t < 69.0:  # he gets into the bus
        z, a = into(t, 68.3, 69.0, ZR, 13.4)
        hero(out, v, env, t, z=z, alpha=a)
    if 71.0 < t < 86.0:
        bx_ = (X_STOP + S(t) - S(76.8)) if t < 78.0 else BUS3.x(t)
        out.append((13.9, lambda M: put(M, v, env, T.bus(), bx_, 13.9, key=908)))
    if 77.0 <= t < 96.4:  # he gets down in the town; he walks; he looks back
        z, a = into(77.9 - (t - 77.0), 77.0, 77.9, ZR, 13.4) if t < 77.9 else (ZR, 1.0)
        face = (
            keyed([(84.5, 1.0), (85.0, -1.0), (85.9, -1.0), (86.3, 1.0)], t)
            if 84.4 < t < 86.4
            else None
        )
        look = keyed([(77.9, 1.0), (78.2, -0.6), (78.5, 1.0)], t) if 77.9 <= t < 78.5 else face
        hero(out, v, env, t, face=look, z=z, alpha=a)
        PUPILS.add(out, v, env, t)
        PUPILS2.add(out, v, env, t)
    a = keyed([(83.0, 0.0), (83.8, 1.0), (87.4, 1.0), (88.4, 0.0)], t)
    if a > 0:  # far back down the street, the child he was, looking after him
        out.append(
            (
                12.4,
                lambda M: person(
                    M, v, env, hero_x(85.0) - 7.6, 12.4, SELF, STAND.but(face=1.0), 41, alpha=a
                ),
            )
        )
    if 89.5 < t < 97.5:  # morning exercises: the whole school in rows, all the same, on the beat
        out.append((40.0, lambda M: drill(M, v, env, t)))
    old = of_state(
        env, t, None, 123.0828
    )  # the school and his friend are painted out as the birds go up
    if (90.6 <= t < 96.4 or 111.6 <= t) and old is not None:  # his friend
        base = (
            STAND.but(
                lh=wave(t, keyed([(122.3, 0.0), (122.8, 1.0), (125.5, 1.0)], t), big=True, rate=1.4)
            )
            if t > 122.2
            else None
        )
        if 119.0 < t < 120.4:
            base = _arms_up()
        out.append((PAL.z, lambda M: PAL.paint(M, v, env, t, base, state=old)))
    for X, a, b in ((X_RACK, 89.0, 100.5), (X_OFF, 107.5, 119.0)):
        if a < t < b:
            thing(out, v, env, T.trunk(2, 1.05, 9.0), X, 10.6, 914)
            thing(out, v, env, T.trunk(3, 1.0, 9.0), X - 1.25, 10.9, 915)
    if 96.4 <= t < 111.6:  # two bicycles down the river road at sunset; he passes his friend
        off = keyed(PAL_OFF, t)
        stand = keyed([(103.3, 0.0), (103.8, 1.0), (105.6, 1.0), (106.2, 0.0)], t)
        back = keyed([(107.0, 0.0), (107.4, 1.0), (107.9, 1.0), (108.4, 0.0)], t)
        pal_back = keyed([(101.7, 0.0), (102.0, 1.0), (102.5, 1.0), (102.8, 0.0)], t)
        out.append(
            (
                12.5,
                lambda M: rider(
                    M,
                    v,
                    env,
                    S(t) + 1.4 + off,
                    12.5,
                    FRIEND,
                    (lambda q: S(q) + keyed(PAL_OFF, q)),
                    t,
                    6,
                    frame=(0.70, 0.22, 0.20),
                    look_back=pal_back,
                ),
            )
        )
        out.append(
            (
                11.7,
                lambda M: rider(M, v, env, S(t), 11.7, TEEN, S, t, 5, stand=stand, look_back=back),
            )
        )
    if 111.6 <= t < 127.4 and t >= 96.4:
        base = None
        if 119.0 < t < 120.4:
            base = _arms_up()
        elif 123.2 < t < 124.6:
            base = STAND.but(rh=wave(t, 1.0, rate=1.4))
        z, a = into(t, 126.4, 127.3, ZR, 16.6) if t > 126.4 else (ZR, 1.0)
        hero(out, v, env, t, base, z=z, alpha=a)
    a = keyed([(104.8, 0.0), (105.3, 1.0), (109.5, 1.0), (110.2, 0.0)], t)
    if a > 0:  # the child at the roadside as they ride by; his head turns after them
        face = keyed([(106.6, -1.0), (107.3, 1.0)], t)
        out.append(
            (
                13.9,
                lambda M: person(M, v, env, X_SELF1, 13.9, SELF, STAND.but(face=face), 42, alpha=a),
            )
        )
    if (
        110.0 < t and old is not None
    ):  # the school on the last day: every window open, and then the papers
        thing(out, v, env, T.block(3, "school", 44.0, 4, 0.0), X_SCHOOL, Z_SCHOOL, 916, state=old)
        if old == 0:
            out.append((Z_SCHOOL - 0.1, lambda M: windows(M, v, env, t)))
    if 118.0 < t < 127.6:
        k = F / Z_SCHOOL
        mouths = [
            (
                float(v.bx(X_SCHOOL - 22 + (c + 0.5) / 16 * 44, Z_SCHOOL)),
                float(v.by(f * 3.2 + 2.2, Z_SCHOOL)),
            )
            for f in range(1, 4)
            for c in range(16)
        ]
        out.append(
            (
                1.0,
                lambda M: air.sheets(
                    M, v, env, beat(119.1) - 0.1, mouths, n=300, up=300.0, seed=9, wings=2.2
                ),
            )
        )
        _ = k
    new = of_state(env, t, 123.0828)
    if new is not None and t < 133.0:  # grandmother at the station, come to see him off
        g_wave = STAND.but(
            rh=wave(t, keyed([(127.6, 0.0), (128.2, 1.0)], t), big=True, rate=1.2), face=1.0
        )
        out.append((GRAN2.z, lambda M: GRAN2.paint(M, v, env, t, g_wave, face=1.0, state=new)))


def _arms_up():
    return STAND.but(lh=wave(0.0, 1.0, big=True, rate=0.0), rh=(0.3, 0.95, 0.0), lean=-0.05)


def drill(M, v, env, t):
    """Rows of pupils on the field doing the same exercise in time: arms out, up, out, down."""
    n = math.floor((t - BEAT0) / BEAT)
    u = ease(((t - BEAT0) / BEAT - n) / 0.3)
    angs = (0.0, 1.45, 0.0, -1.35)
    a = angs[(n - 1) % 4] + (angs[n % 4] - angs[(n - 1) % 4]) * u
    x0, x1 = S(89.6) - 4, S(96.0) + 8
    cols = lab_cols = np.array(
        [(0.93, 0.94, 0.97), (0.22, 0.28, 0.54), (0.20, 0.15, 0.14), (0.93, 0.76, 0.62)]
    )
    from .light import lab_of, lit

    for r, Z in enumerate(np.arange(60.0, 19.0, -5.0)):
        k = F / Z
        X = np.arange(x0, x1, 2.4) + 1.2 * (r % 2)
        bx, by = v.bx(X, Z), v.by(0.0, Z)
        rgb = lit(lab_of(*cols), env.mood, np.full(4, 0.9), np.full(4, Z))
        ids = np.arange(len(X)) + r * 1000
        M.add(bx, by - 0.38 * k, 1.57, 0.8 * k, 0.26 * k, rgb[1], 1.0, brush.TACHE, ids)
        M.add(bx, by - 1.05 * k, 1.57, 0.7 * k, 0.34 * k, rgb[0], 1.0, brush.TACHE, ids + 300)
        M.add(bx, by - 1.52 * k, 0.0, 0.26 * k, 0.24 * k, rgb[3], 1.0, brush.TACHE, ids + 600)
        M.add(bx, by - 1.62 * k, 0.0, 0.28 * k, 0.14 * k, rgb[2], 1.0, brush.TACHE, ids + 900)
        for sg in (-1, 1):
            M.add(
                bx + sg * 0.34 * k * math.cos(a),
                by - 1.30 * k - 0.34 * k * math.sin(a),
                -sg * a,
                0.62 * k,
                0.11 * k,
                rgb[0],
                1.0,
                brush.TACHE,
                ids + 1200 + sg,
            )
    _ = lab_cols


def windows(M, v, env, t):
    """Pupils at every window of the school, their arms flung up when the papers go."""
    up = ease((t - beat(119.1) + 0.1) / 0.25) * (1 - ease((t - 124.0) / 2.0))
    Z = Z_SCHOOL
    k = F / Z
    c, f = np.meshgrid(np.arange(16), np.arange(1, 4))
    X = X_SCHOOL - 22 + (c.ravel() + 0.5) / 16 * 44
    Y = f.ravel() * 3.2 + 1.25
    bx, by = v.bx(X, Z), v.by(Y, Z)
    ids = np.arange(len(X))
    M.add(bx, by - 0.3 * k, 0.0, 0.5 * k, 0.6 * k, (0.95, 0.96, 0.98), 1.0, brush.TACHE, ids)
    M.add(
        bx, by - 0.75 * k, 0.0, 0.3 * k, 0.28 * k, (0.90, 0.72, 0.60), 1.0, brush.TACHE, ids + 100
    )
    M.add(bx, by - 0.9 * k, 0.0, 0.3 * k, 0.14 * k, (0.2, 0.16, 0.16), 1.0, brush.TACHE, ids + 200)
    for sg in (-1, 1):
        M.add(
            bx + sg * 0.3 * k,
            by - (0.5 + 0.55 * up) * k,
            sg * (0.5 - 1.6 * up),
            0.5 * k,
            0.1 * k,
            (0.95, 0.96, 0.98),
            1.0,
            brush.TACHE,
            ids + 300 + sg,
        )


def cast(t, v, env, out):
    if t < 76.0:
        village(t, v, env, out)
    if 46.0 < t < 73.0:
        waiting(t, v, env, out)
    if 68.0 < t < 134.0:
        school(t, v, env, out)
    _ = (SKY, SPRING, SUMMER)
