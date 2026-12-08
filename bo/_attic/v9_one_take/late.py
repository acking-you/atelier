"""Who is on the road and what happens from the departure of the train to the end (127.53 on):
the train and the child running after it, the avenue, the lake, the rain, the city, the metro
and the towers of lit windows, the footbridge where the child gives him the hat, the run on
through every place he came by, the farewell in the paddies, and the walk on into canvas that
is not painted yet.
"""

from __future__ import annotations

import math

import numpy as np

from . import air, brush
from . import things as T
from .early import LEAF, of_state
from .figure import (
    GIRL,
    MAN,
    MATE_A,
    MATE_B,
    STAND,
    SUIT,
    YOUTH,
    Actor,
    Kind,
    crouch,
    ease,
    keyed,
    mixp,
    person,
    wave,
)
from .score import END, HERO_X, RIDGE_AHEAD, STOP, SUBJ, S
from .troupe import SELF, Crowd, hat_in_hand, hero, hero_x, into, rider, thing, umbrella, window_man
from .world import ZR, F, put

GINKGO = [(0.98, 0.80, 0.22), (0.95, 0.70, 0.18), (1.0, 0.86, 0.35), (0.90, 0.62, 0.16)]
GREY = Kind(SUIT.look, 1.70, (0.36, 0.38, 0.46), (0.22, 0.23, 0.30))
NAVY = Kind(SUIT.look, 1.76, (0.16, 0.20, 0.36), (0.16, 0.17, 0.26))
GOWN = Kind(SUIT.look, 1.70, (0.30, 0.15, 0.20), (0.26, 0.13, 0.18))
Z_RAIL = 17.3


def follow(kind, off, t0, t1, key, z=ZR, phase=0.3):
    """Someone who stands where the walker will find them at t0 and walks his road with him
    until t1."""
    keys = [(0.0, 0.0), (t0, 0.0)] + [k for k in SUBJ if t0 < k[0] < t1] + [(t1, 0.0), (END, 0.0)]
    return Actor(kind, 0.0, keys, z=z, phase=phase, key=key).pin(t0, S(t0) + off)


# ---- the two trains ----------------------------------------------------------------------------
XW0 = S(127.53) + 1.2


def train_x(t: float) -> float:
    """Where his window of the green train is."""
    gone = 0.9 * max(0.0, t - 150.4) ** 2  # it has let him off, and goes on
    return XW0 + (S(min(t, 148.6)) - S(127.53)) * (t > 127.53) + gone


MET = S(216.2) + 2.65  # where his window of the metro is when it stands at the city's platform


def metro_x(t: float) -> float | None:
    if t < 216.42:
        return None
    if t < 219.5:
        return MET - 75.0 * (1 - (t - 216.42) / 3.08) ** 2
    gone = 1.3 * max(0.0, t - 245.2) ** 2  # it has let him off, and goes on
    return MET + (S(min(t, 243.1)) - S(227.53)) * (t > 227.53) + gone


def cars(out, v, env, style, x, n0, n1, key, state=0):
    for k in range(n0, n1):
        xc = x + k * 21.6
        if abs(xc - v.x) < 13 + CX_M / v.zoom * 1.5:
            out.append(
                (
                    Z_RAIL,
                    lambda M, xc=xc, k=k: put(
                        M, v, env, T.carriage(style), xc, Z_RAIL, key=key + k, state=state
                    ),
                )
            )


CX_M = 960 * Z_RAIL / F
CHASER = Actor(
    SELF,
    0.0,
    [
        (0, 0),
        (128.2, 0),
        (129.2, 3.3),
        (131.5, 4.6),
        (134.0, 4.0),
        (136.2, 1.5),
        (137.0, 0),
        (END, 0),
    ],
    z=10.1,
    run=[(128.2, 0), (128.8, 1), (135.6, 1), (136.6, 0)],
    key=43,
).pin(128.2, S(127.53) - 2.2)
MA = follow(MATE_A, 1.35, 152.4, 156.9, 51, z=12.4)
MB = follow(MATE_B, -1.25, 153.0, 156.9, 52, z=11.6, phase=0.5)
X_UP = hero_x(156.9) + 0.117 * 3.5
X_DOWN = hero_x(163.3) + 0.117 * 3.0
MB_OFF = [(156.9, -2.6), (159.0, -2.4), (161.0, 2.2), (163.0, 2.6)]
GIRLS = Actor(
    GIRL,
    0.0,
    [(0, 0), (173.6, 0)]
    + [k for k in SUBJ if 173.6 < k[0] < 182.6]
    + [(182.6, 0.9), (182.9, 0), (184.3, 0), (184.9, -1.1), (END, -1.1)],
    z=12.5,
    phase=0.5,
    key=53,
).pin(173.6, S(173.6) + 0.8)
SUITS = Crowd(
    [SUIT, GREY, NAVY], 16, 192.0, S(192.0) + 0.5, 13.0, speed=(1.5, 1.95), z=(11.0, 13.7), seed=5
)
GRADS = [(S(199.7) - 4.0 + 1.5 * i + 0.6 * (i % 3), 14.6 + 0.9 * (i % 4)) for i in range(10)]
MA2 = follow(MATE_A, 1.1, 204.4, 209.6, 54, z=12.4)
MB2 = follow(MATE_B, -1.1, 204.4, 209.6, 55, z=11.7, phase=0.5)
MB_LEAVES = Actor(
    MATE_B, 0.0, [(0, 0), (210.3, 0), (210.9, -1.2), (END, -1.2)], z=11.7, key=55
).pin(210.0, MB2.x(210.0))
X_TAXI = MA2.x(210.0) + 2.2
TAXI = Actor(MAN, 0.0, [(0, 0), (211.4, 0), (213.0, 7.0), (END, 9.0)]).pin(211.4, X_TAXI)
WAITERS = [
    Actor(
        (SUIT, GREY, NAVY)[i % 3], 0.0, [(0, 0), (END, 0)], z=14.5 + 0.35 * (i % 4), key=120 + i
    ).pin(0, S(216.2) + (-7.5, -5.8, -4.1, -2.4, 1.4, 2.9, 4.6, 6.2, 7.9, 9.5)[i])
    for i in range(10)
]
SELF3 = Actor(
    SELF,
    0.0,
    [(0, 0), (227.9, 0), (228.5, 1.5), (233.0, 1.5), (233.8, 0), (END, 0)],
    z=15.2,
    key=44,
).pin(0, S(216.2) - 3.4)
ROWS = [
    Actor(
        SUIT if (i + j) % 2 else NAVY,
        0.0,
        [(0, 1.3), (END, 1.3)],
        z=(11.2, 13.2)[j],
        phase=0.0,
        key=140 + i * 2 + j,
    ).pin(246.0, S(246.0) - 6.5 + 1.75 * i + 0.4 * j)
    for i in range(8)
    for j in range(2)
]
X_MEET = HERO_X(270.0) + 1.15
X_RIDGE = STOP + RIDGE_AHEAD
_RUNKEYS = [
    (0, 0),
    (274.3, 0),
    (274.5, 0.9),
    (275.2, 0.9),
    (275.4, 0),
    (278.08, 0),
    (278.5, 1.0),
    (288.2, 1.0),
    (289.4, 0),
    (END, 0),
]


def _child_end() -> Actor:
    """The child's last run: he runs off as fast as it takes to be at the foot of the path into
    the paddies when the man can run no more."""
    probe = Actor(
        SELF,
        0.0,
        [(t, vv * (1.0 if 274.4 < t < 275.3 else 100.0) if vv else 0) for t, vv in _RUNKEYS],
    )
    step = Actor(SELF, 0.0, [(t, vv if t < 276 else 0) for t, vv in _RUNKEYS]).dist(277.0)
    scale = (X_RIDGE - X_MEET - step) / ((probe.dist(300.0) - probe.dist(277.0)) / 100.0)
    keys = [(t, vv * (scale if t > 276 else 1.0)) for t, vv in _RUNKEYS]
    return Actor(SELF, 0.0, keys, key=45, run=[(278.1, 0), (278.5, 1), (288.4, 1), (289.4, 0)]).pin(
        270.0, X_MEET
    )


LAST = _child_end()
DEPTH = Actor(
    SELF,
    0.0,
    [
        (0, 0),
        (296.4, 0),
        (296.9, 2.7),
        (303.0, 2.7),
        (304.7, 0),
        (310.3, 0),
        (310.7, 6.0),
        (END, 6.0),
    ],
    run=[(296.4, 0), (296.9, 1), (303.2, 1), (304.6, 0), (310.3, 0), (310.6, 1)],
    key=45,
)
Z_CHILD = [(296.42, 12.0), (303.0, 25.0), (304.75, 26.0), (310.3, 26.0), (312.2, 190.0)]


# ---- 127.5 to 149: the green train --------------------------------------------------------------
def train(t, v, env, out):
    st = of_state(env, t, 123.0828)
    if st is None or t > 175.0:
        return
    x = train_x(t)
    cars(out, v, env, "green", x - 0.1, -4, 5, 600, st)
    if 127.3 <= t < 149.0:
        hand = keyed([(130.6, 0.0), (131.4, 1.0), (146.0, 1.0), (147.5, 0.0)], t)
        out.append(
            (
                Z_RAIL - 0.05,
                lambda M: window_man(M, v, env, x + 0.65, Z_RAIL - 0.05, 2.5, YOUTH, hand),
            )
        )
    if 127.9 < t < 139.0:  # the child he was runs after the train, and loses it
        off = t > 131.2
        out.append((CHASER.z, lambda M: CHASER.paint(M, v, env, t, hat=not off)))
        if off:  # his hat is blown off and left behind
            u = min(1.0, (t - 131.2) / 1.1)
            hx = CHASER.x(131.2) - 1.6 * u
            hy = 1.25 + 0.9 * math.sin(math.pi * u) - 1.2 * u
            out.append(
                (
                    10.0,
                    lambda M: hat_in_hand(
                        M,
                        None,
                        F / 10.0 * 1.22,
                        at=(float(v.bx(hx, 10.0)), float(v.by(max(hy, 0.05), 10.0))),
                    ),
                )
            )


# ---- 148.6 to 198.6: the avenue, the lake, the rain ----------------------------------------------
def campus(t, v, env, out):
    if 149.0 <= t < 156.9 or 163.3 <= t < 198.7:
        z, a = into(149.0 + 149.9 - t, 149.0, 149.9, ZR, 16.6) if t < 149.9 else (ZR, 1.0)
        base = face = None
        if 183.7 < t < 187.2:  # he turns to look after her
            face = keyed([(183.8, 1.0), (184.4, -1.0), (186.6, -1.0), (187.1, 1.0)], t)
        if 185.0 < t < 196.0:
            base = STAND.but(
                hp=0.35 * keyed([(185.0, 0), (186.5, 1), (194.0, 1), (196.0, 0)], t), lean=0.04
            )
        hero(out, v, env, t, base, face=face, z=z, alpha=a)
    if 150.6 < t < 173.6:
        out.append((0.6, lambda M: air.falling(M, v, env, 30, GINKGO, 15.0, fall=5.0, seed=6)))
    for X, a, b in ((X_UP, 150.0, 163.5), (X_DOWN, 158.5, 171.0)):
        if a < t < b:
            thing(out, v, env, T.trunk(4, 1.05, 9.0), X, 10.6, 917)
            thing(out, v, env, T.trunk(5, 1.0, 9.0), X - 1.2, 10.9, 918)
    if 151.0 < t < 156.9:  # two friends under the ginkgos
        for who in (MA, MB):
            out.append((who.z, lambda M, who=who: who.paint(M, v, env, t)))
    if 156.9 <= t < 170.0:  # three bicycles; then the two ride on ahead
        on = S(min(t, 163.3)) + 5.0 * max(0.0, t - 163.3)

        def d_on(q):
            return S(min(q, 163.3)) + 5.0 * max(0.0, q - 163.3)

        out.append(
            (
                12.5,
                lambda M: rider(
                    M, v, env, on + 2.7, 12.5, MATE_A, d_on, t, 7, frame=(0.20, 0.20, 0.24)
                ),
            )
        )
        mb = keyed(MB_OFF, t)
        out.append(
            (
                11.5,
                lambda M: rider(
                    M,
                    v,
                    env,
                    on + mb,
                    11.5,
                    MATE_B,
                    (lambda q: d_on(q) + keyed(MB_OFF, q)),
                    t,
                    8,
                    frame=(0.62, 0.18, 0.20),
                    stand=keyed([(159.0, 0), (159.5, 1), (161.0, 1), (161.6, 0)], t),
                ),
            )
        )
        if t < 163.3:
            out.append((12.0, lambda M: rider(M, v, env, S(t), 12.0, YOUTH, S, t, 5)))
    # the lake at night: she walks with him; across the water the child's own small light
    if 171.0 < t < 196.0:
        up = keyed([(180.3, 0.0), (181.0, 1.0)], t)
        base = STAND.but(rh=(0.22, 0.55 * up - 0.97 * (1 - up), 0.0)) if up > 0 else None
        out.append(
            (
                GIRLS.z,
                lambda M: GIRLS.paint(
                    M,
                    v,
                    env,
                    t,
                    base,
                    umbrella(reach=-0.12) if up > 0.5 else None,
                    "r" if up > 0 else "",
                ),
            )
        )
    st = of_state(env, t, None, 180.8606)
    if st is not None and t > 176.6:
        a = keyed([(176.6, 0.0), (177.6, 1.0)], t)
        X, Z = S(178.6) + 4.0, 127.0
        out.append(
            (
                Z,
                lambda M: (
                    air.glow(M, v, X, Z, 1.2, 16.0, (1.0, 0.84, 0.46), 0.55 * a, 61),
                    _streak(M, v, env, X, Z, a),
                ),
            )
        )
    if env.wet > 0.02:
        gust = keyed([(275.86, 0.0), (277.9, 1.0), (279.0, 0.4), (281.0, 0.0)], t)
        out.append(
            (
                0.4,
                lambda M: air.rain(
                    M,
                    v,
                    env,
                    int(240 + 200 * gust),
                    slant=0.18 + 1.3 * gust,
                    alpha=(0.38 + 0.2 * gust) * env.wet,
                ),
            )
        )
    st = of_state(env, t, 187.05, 198.6383)
    if st is not None:  # the fair: everyone going the same way, faster than he can
        SUITS.add(out, v, env, t, state=st)
        a = keyed([(195.6, 0.0), (196.3, 1.0)], t)
        if a > 0:  # across the road, in a gap of the crowd, the child stands and looks at him
            face = keyed([(196.9, -1.0), (198.2, 1.0)], t)
            out.append(
                (
                    14.2,
                    lambda M: person(
                        M,
                        v,
                        env,
                        hero_x(197.5) + 0.8,
                        14.2,
                        SELF,
                        STAND.but(face=face),
                        46,
                        alpha=a,
                        state=st,
                    ),
                )
            )


def _streak(M, v, env, X, Z, a):
    """A far light's long reflection in still water."""
    k = np.arange(9)
    bx, by = float(v.bx(X, Z)), float(v.by(0.0, Z))
    tw = 0.6 + 0.4 * np.sin(env.t * (1.5 + k * 0.4) + k)
    M.add(
        bx + 3 * np.sin(env.t * 1.3 + k),
        by + 5 + 9.0 * k,
        0.0,
        26 - 1.5 * k,
        3.5,
        (1.0, 0.84, 0.46),
        0.5 * a * tw,
        brush.DRY,
        k + 6100,
        mode=__import__("skia").BlendMode.kPlus,
    )


# ---- 198.6 to 243: graduation, the parting, the metro ------------------------------------------
def city(t, v, env, out):
    if 198.6 <= t < 221.8 or 243.3 <= t:
        late_hero(t, v, env, out)
    st = of_state(env, t, 198.6383, 209.75)
    if st is not None:  # the lawn in June: caps in the air on the bar
        up = keyed([(203.0, 0.0), (203.2, 1.0), (204.3, 1.0), (204.9, 0.0)], t)
        for i, (x, z) in enumerate(GRADS):
            pose = mixp(
                STAND, STAND.but(lh=wave(0, 1, big=True, rate=0), rh=(0.3, 0.95, 0.0)), up
            ).but(face=1.0 if i % 2 else -1.0)
            out.append(
                (
                    z,
                    lambda M, x=x, z=z, pose=pose, i=i: person(
                        M, v, env, x, z, GOWN, pose, 160 + i, state=st
                    ),
                )
            )
            u = (t - 203.08 - 0.05 * (i % 3)) / 1.5
            if 0 < u < 1:
                cy = 1.9 + 5.2 * u - 5.4 * u * u
                out.append(
                    (
                        z,
                        lambda M, x=x, z=z, cy=cy, i=i, u=u: M.add(
                            [float(v.bx(x + 0.5 * math.sin(i) * u, z))],
                            [float(v.by(cy, z))],
                            [3.0 * u + i],
                            0.36 * F / z,
                            0.2 * F / z,
                            (0.16, 0.12, 0.18),
                            1.0,
                            brush.FLAT,
                            [7000 + i],
                        ),
                    )
                )
    if 198.6383 <= t < 214.0:  # his two friends: the photograph, the walk, the taxi, the wave
        if t < 210.3:
            for who in (MA2, MB2):
                out.append(
                    (
                        who.z,
                        lambda M, who=who: who.paint(
                            M, v, env, t, state=2 if t < 198.6383 + 0.85 else 0
                        ),
                    )
                )
        else:
            z, a = into(t, 210.4, 211.3, MA2.z, 13.5)
            if a > 0:
                out.append((z, lambda M: MA2.paint(M, v, env, t, z=z, alpha=a)))
            back = STAND.but(
                rh=wave(t, keyed([(211.2, 0.0), (211.7, 1.0), (213.0, 1.0)], t), big=True, rate=1.3)
            )
            out.append((MB_LEAVES.z, lambda M: MB_LEAVES.paint(M, v, env, t, back)))
    st = of_state(env, t, 209.75)
    if st is not None and t < 216.0:
        out.append((13.9, lambda M: put(M, v, env, T.taxi(), TAXI.x(t), 13.9, key=920, state=st)))
    # the city's platform at the rush hour: the train comes in, they crowd on, the doors close
    mx = metro_x(t)
    if mx is not None and t < 252.0:
        cars(out, v, env, "metro", mx - 2.2, -4, 5, 620)
        if 221.8 <= t < 243.4:
            hand = keyed([(226.2, 0.0), (226.9, 1.0), (241.0, 1.0), (242.5, 0.0)], t)
            out.append(
                (Z_RAIL - 0.05, lambda M: window_man(M, v, env, mx, Z_RAIL - 0.05, 2.7, MAN, hand))
            )
    if 212.0 < t < 223.5 and st is not None:
        for i, w in enumerate(WAITERS):
            tb = 219.8 + 0.17 * i
            z, a = into(t, tb, tb + 0.9, w.z, 16.6)
            if a > 0:
                out.append(
                    (
                        z,
                        lambda M, w=w, z=z, a=a: w.paint(
                            M, v, env, t, z=z, alpha=a, face=1.0 if w.key % 2 else -1.0
                        ),
                    )
                )
    a = keyed([(222.2, 0.0), (222.8, 1.0)], t)
    if (
        a > 0 and t < 240.0
    ):  # on the emptied platform the child stands and looks at him; then walks after the train
        out.append((SELF3.z, lambda M: SELF3.paint(M, v, env, t, alpha=a, face=1.0)))


def late_hero(t, v, env, out):
    """The man from graduation on: what he does with his hands, his head, the hat."""
    base = hold = face = None
    z, a = ZR, 1.0
    grip = ""
    if 220.8 <= t < 221.8:
        z, a = into(t, 220.8, 221.8, ZR, 16.6)
    elif 243.3 <= t < 244.2:
        z, a = into(243.3 + 244.2 - t, 243.3, 244.2, ZR, 16.6)
    if 211.0 < t < 212.9:
        base = STAND.but(
            rh=wave(t, keyed([(211.0, 0.0), (211.5, 1.0), (212.4, 1.0), (212.9, 0.0)], t), rate=1.3)
        )
    down = keyed([(269.8, 0.0), (270.5, 0.85), (274.2, 0.85), (275.6, 0.0)], t)
    if 269.7 < t < 275.7:  # he goes down on one knee, and takes the hat
        reach = keyed([(272.3, 0.0), (273.0, 1.0), (273.4, 1.0), (274.2, 0.0)], t)
        k = crouch(MAN.look, down)
        h0, h1 = (0.30, 0.05, 0.0), (0.82, 0.12, 0.0)
        hand = tuple(a_ + (b_ - a_) * reach for a_, b_ in zip(h0, h1))
        base = k.but(lh=hand, rh=hand) if t > 272.3 else k
    if t >= 273.05 and t < 318.64:  # the hat is his now
        both = t < 276.0 or 314.3 < t
        if both and not (269.7 < t < 275.7):
            lift = keyed([(318.1, 0.0), (318.64, 1.0)], t)
            look = keyed([(314.3, 0.0), (315.4, 1.0), (317.8, 1.0), (318.4, 0.0)], t)
            hand = (0.30 + 0.0 * lift, 0.05 + 0.85 * lift, 0.0)
            base = STAND.but(lh=hand, rh=hand, hp=0.4 * look)
            grip = "lr"

        def hold(M, J, px, both=both):
            hat_in_hand(M, J, px, at=None if both else J["wrr"] + np.array([0.0, 0.03 * px]))

    if 290.2 < t < 295.2:  # spent: his hands on his knees
        bend = keyed([(290.2, 0.0), (291.0, 1.0), (293.85, 1.0), (295.2, 0.0)], t)
        base = mixp(
            STAND,
            STAND.but(lean=0.85, pu=-0.08, lh=(0.55, -0.62, 0.0), rh=(0.5, -0.62, 0.0), hp=0.3),
            bend,
        )
        grip = "lr"
    if 296.0 < t < 323.6 and base is None:
        face = 1.0
    hero(out, v, env, t, base, hold, grip, face, z=z, alpha=a)


# ---- 243 to 278: the night street, the footbridge ------------------------------------------------
def bridge(t, v, env, out):
    if 243.6 < t < 264.0:  # rows of them, all in step
        a0, a1 = v.span(ZR, 2.0)
        for w in ROWS:
            if a0 < w.x(t) < a1:
                out.append((w.z, lambda M, w=w: w.paint(M, v, env, t)))
    if 244.0 < t < 281.8:  # below and beyond the rail, a river of car lights
        st = of_state(env, t, None, 280.8606)
        if st is not None:
            for Z, sp in ((46.0, 15.0), (95.0, 12.0)):
                out.append(
                    (
                        Z,
                        lambda M, Z=Z, sp=sp: air.headlights(
                            M, v, env, Z, 0.0, seed=int(Z), speed=sp
                        ),
                    )
                )
    if (
        249.0 < t < 296.42
    ):  # the child, waiting under a lamp; the hat; the two steps back; and he runs
        x, pose = LAST.walk(t)
        face = (
            keyed([(252.0, 1.0), (253.3, -1.0)], t) if t < 274.0 else (-1.0 if t < 278.08 else None)
        )
        if 289.6 < t:
            face = keyed([(289.6, 1.0), (290.3, -1.0), (295.6, -1.0), (296.3, 0.35)], t)
        lift = keyed(
            [(270.56, 0.0), (270.95, 1.0), (271.3, 1.0), (271.9, 2.0), (273.05, 2.0), (273.6, 0.0)],
            t,
        )
        hold = None
        if 0 < lift:  # both hands to the hat; then the hat held out to him
            up, out_ = (0.12, 0.74, 0.0), (0.78, 0.22, 0.0)
            w_ = min(lift, 1.0)
            hand = tuple(-0.97 * (1 - w_) * (i == 1) + q * w_ for i, q in enumerate(up))
            if lift > 1:
                hand = tuple(a_ + (b_ - a_) * (lift - 1) for a_, b_ in zip(up, out_))
            pose = pose.but(lh=hand, rh=hand)
            if 270.9 <= t < 273.05:

                def hold(M, J, px):
                    hat_in_hand(M, J, px)

        if face is not None:
            pose = pose.but(face=face)
        bloom = keyed([(275.86, 0.0), (278.0, 1.0), (279.2, 0.0)], t)
        if bloom > 0:
            out.append(
                (
                    ZR + 0.2,
                    lambda M: air.glow(
                        M, v, x, ZR, 0.8, 3.0 + 9.0 * bloom, (1.0, 0.88, 0.56), 0.5 * bloom, 62
                    ),
                )
            )
        out.append(
            (
                ZR + 0.05,
                lambda M: person(M, v, env, x, ZR + 0.05, SELF, pose, 45, hold=hold, hat=t < 270.9),
            )
        )


# ---- 278 to the end ---------------------------------------------------------------------------
def ending(t, v, env, out):
    if (
        280.8606 <= t < 288.0
    ):  # the avenue's leaves and the school's birds, as the road is painted back
        st = of_state(env, t, 280.8606, 283.0828)
        if st is not None:
            out.append((0.6, lambda M: air.falling(M, v, env, 30, GINKGO, 16.0, fall=3.6, seed=6)))
    if 296.42 <= t < 312.3:  # he runs in along the bank between the paddies, toward the sun
        z = keyed(Z_CHILD, t)
        _x, pose = DEPTH.walk(t)
        face = keyed(
            [(296.42, 0.35), (304.8, 0.35), (305.86, -0.4), (310.2, -0.4), (310.5, 0.35)], t
        )
        if 306.3 < t < 310.3:  # his whole arm, and then both
            both = keyed([(308.5, 0.0), (308.8, 1.0)], t)
            pose = pose.but(
                rh=wave(t, 1.0, big=True, rate=1.5),
                lh=mixp(STAND, STAND.but(lh=(0.25, 0.95, 0.0)), both)["lh"],
            )
        a = 1.0 - keyed([(311.0, 0.0), (312.2, 1.0)], t)
        out.append(
            (
                z,
                lambda M: person(
                    M, v, env, X_RIDGE, z, SELF, pose.but(face=face), 45, hat=False, alpha=a
                ),
            )
        )
    if 309.5 < t < 318.0:  # the light takes him; dragonflies lift where he stood
        b = keyed([(310.3, 0.0), (312.0, 1.0), (314.3, 0.35), (318.0, 0.0)], t)
        out.append(
            (
                300.0,
                lambda M: air.glow(
                    M, v, X_RIDGE, 300.0, 2.0, 60.0 + 260.0 * b, (1.0, 0.90, 0.60), 0.55 * b, 63
                ),
            )
        )
        for q in range(3):
            u = (t - 312.2 - 0.3 * q) / 3.4
            if 0 < u < 1:
                out.append(
                    (
                        30.0,
                        lambda M, q=q, u=u: air.dragonfly(
                            M,
                            v,
                            X_RIDGE + (q - 1) * 1.6 + math.sin(u * 5 + q),
                            30.0,
                            0.8 + 5.0 * u,
                            t,
                            1.0 if q % 2 else -1.0,
                            20 + q,
                        ),
                    )
                )
    for k in range(3):  # the birds of the opening cross the sky again
        s = (t - 328.6 - 0.5 * k) / 8.0
        if 0 < s < 1:
            out.append(
                (
                    900.0,
                    lambda M, s=s, k=k: air.birds(
                        M,
                        v,
                        env,
                        [-80 + 2080 * s + 60 * k],
                        [air.sky_y(1.4 - 0.5 * s) + 70 * k + 26 * math.sin(s * 9 + k)],
                        [34 - 4 * k],
                        [t * 2.6 + 0.3 * k],
                    ),
                )
            )


def cast(t, v, env, out):
    if 122.5 < t < 175.0:
        train(t, v, env, out)
    if 148.5 < t < 199.5:
        campus(t, v, env, out)
    elif env.wet > 0.02:
        gust = keyed([(275.86, 0.0), (277.9, 1.0), (279.0, 0.4), (281.0, 0.0)], t)
        out.append(
            (
                0.4,
                lambda M: air.rain(
                    M,
                    v,
                    env,
                    int(240 + 200 * gust),
                    slant=0.18 + 1.3 * gust,
                    alpha=(0.38 + 0.2 * gust) * env.wet,
                ),
            )
        )
    if t >= 198.6:
        city(t, v, env, out)
    if 243.0 < t < 297.0:
        bridge(t, v, env, out)
    if t > 278.0:
        ending(t, v, env, out)
    _ = (LEAF, ease)
