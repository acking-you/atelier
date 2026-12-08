"""The people of the film and what they do, moment by moment (bc/STORY.md).

Two of them are one person. The boy on the shore with the red kite ("he") is drawn on the far
shore's layer; the one in the boat ("I") is drawn in the boat's own frame, which is given in
screen units at zoom 1 (the boat keeps its place in the picture while the scroll passes).
Things that keep their own colour whatever the hour (the kite, a figure seen in white) are not
drawn here but put on the `light` list, which the film draws after the hour is laid.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from bc.ink import air, things
from bc.ink.brush import (GAMBOGE, INDIGO, INK, OCHRE, PAPER, PINK, STONE_GREEN, VERMILION, WHITE,
                          hair, stroke)
from bc.ink.core import clamp, ease, lerp, mix, rnd, sk, smooth
from bc.ink.figure import (BOY, CHILD, ELDER, FOLK, GIRL, MAN, STAND, YOUTH, Look, Pose, alive,
                           bump, crouch, figure, hand_at, mixp, sit, wave)
from bc.ink.gait import BEAT0, BEAT_S, dist_keys, gait
from bc.ink.water import reflect

from .journey import BANK, BOAT_L, BOAT_X, BOAT_Y, BP, SHORE_Y, WATER_Y, X, keys, speed, track
from .scenery import (BR1_X, BR2_X, BR3_X, CREEK_X, HARVEST, HERON_X, LAND_X, RISE, RISE_X0, SIGN_X,
                      SNAG_H, SNAG_X, TIP_X, TOP_END, path_y)

G = SHORE_Y
H_BOY = 72.0              # the boy on the far shore
H_GRAN = 92.0
H_ADULT = 108.0           # a grown-up on the far shore
PIER_Y = G + 8.0
PIER_END = 1076.0
MOOR_X = 1178.0           # where the boat lies at the pier (bank x), and its waterline there
MOOR_Y = G + 30.0
HOLD = (0.42, 0.42, 0.0)  # the hand that holds the kite's string
HAT = Look("hat", heads=6.0, robe=0.6, tone=0.7, top="hat")


def _bx(t: float, sx: float) -> float:
    return sx + BP * X(t)


def wind(t: float) -> float:
    """Which way the wind blows the kite: +1 downstream (to the right), -1 back over the land.
    It turns at the first chorus's hit."""
    return 1.0 - 2.0 * smooth(clamp((t - 127.6) / 2.6))


# ---------------------------------------------------------------------------------------------
# he: the boy on the shore
# ---------------------------------------------------------------------------------------------
_HE = dist_keys([
    (9.9, 640.0), (14.4, PIER_END), (20.7, PIER_END), (22.8, _bx(22.8, 1190.0)),
    (26.0, _bx(26.0, 1290.0)), (30.0, _bx(30.0, 1330.0)),
    (33.24, SIGN_X - 52.0), (35.7, SIGN_X - 52.0), (38.6, _bx(38.6, 1290.0)),
    (42.2, SNAG_X - 200.0), (46.7, SNAG_X - 200.0),
    (51.0, SNAG_X - 90.0), (54.2, SNAG_X - 10.0), (58.6, _bx(58.6, 1240.0)),
    (62.6, _bx(62.6, 1340.0)), (65.4, _bx(65.4, 1425.0)),
    (67.3, _bx(65.4, 1425.0)), (71.6, _bx(71.6, 1150.0)), (77.6, LAND_X), (83.4, LAND_X),
    (88.0, RISE_X0), (95.0, _bx(95.0, 760.0)),
    (102.0, _bx(102.0, 960.0)), (106.3, _bx(106.3, 1100.0)), (112.0, _bx(112.0, 1150.0)),
    (118.0, _bx(118.0, 1150.0)), (123.4, TOP_END), (126.9, TIP_X - 6.0), (160.0, TIP_X - 6.0),
])


def he_x(t: float) -> float:
    return _HE(t)


def ground_y(x: float) -> float:
    """The far shore's ground under bank x: the pier, the little bridge, the path up the cliffs."""
    if x > LAND_X + 100.0:
        return path_y(x)
    y = G
    if x < 1140.0:
        y = lerp(PIER_Y, G, smooth(clamp((x - 1092.0) / 40.0))) if x > 925.0 else lerp(G, PIER_Y,
                smooth(clamp((x - 900.0) / 26.0)))
    d = abs(x - CREEK_X)
    if d < 75.0:
        y = G - 26.0 * math.sin(math.pi * (0.5 + 0.5 * (x - CREEK_X) / 75.0))
    return y


def kite_at(t: float, hand, seed: float = 0.0) -> tuple:
    """Where a kite is (the hand's layer units) and its turn, for the hand that holds its string."""
    hx, hy = float(hand[0]), float(hand[1])
    w = wind(t)
    climb = smooth(clamp((t - 10.0) / 4.5))
    out = lerp(40.0, 195.0, climb) + 26.0 * math.sin(t * 0.7 + seed)
    fx = hx + w * (out + 9.0 * math.sin(t * 1.9 + 1.0 + seed))
    up = hy + lerp(-70.0, -285.0, climb) + 20.0 * math.sin(t * 1.1 + 1.0 + seed)
    fy = up + 7.0 * math.sin(t * 2.3 + seed) - 60.0 * (1.0 - w * w)
    rot = w * (0.42 + 0.14 * math.sin(t * 0.9 + seed) + 0.05 * math.sin(t * 2.7))
    return fx, fy, rot


def _snag(t: float, fx: float, fy: float, rot: float) -> tuple:
    """The still air of the second verse: his kite sinks into the blossom tree, is caught, and
    comes free."""
    k = smooth(clamp((t - 40.3) / 1.9)) * (1.0 - smooth(clamp((t - 46.3) / 2.2)))
    if k <= 0:
        return fx, fy, rot
    jerk = sum(math.exp(-((t - tt) / 0.16) ** 2) for tt in (43.5, 44.6, 45.7))
    return lerp(fx, SNAG_X + 12.0 - 5.0 * jerk, k), lerp(fy, G - SNAG_H - 4.0 + 4.0 * jerk,
                                                         k), lerp(rot, 1.1 + 0.2 * jerk, k)


def _on_slope(c, x: float, fn) -> None:
    """Draw a figure standing at bank x so that its feet follow the ground's slope there."""
    s = (ground_y(x + 7.0) - ground_y(x - 7.0)) / 14.0
    if abs(s) < 0.03:
        fn(ground_y(x))
        return
    y = ground_y(x)
    c.save()
    c.translate(x, y)
    c.skew(0.0, s)
    c.translate(-x, -y)
    fn(y)
    c.restore()


def _meet(t: float) -> float:
    """The landing: the two of them reach for each other while the boat goes by (0..1)."""
    return bump(t, 76.9, 77.9, 80.9, 82.2)


def _child_at(t: float) -> tuple:
    """About where the head of the one in the boat is, in the far shore's own picture (the shore's
    x less its travel; y as drawn while the camera is level)."""
    sx, sy, s = boat_frame(t)
    return sx - 8.0 * s, sy - 0.056 * BOAT_L * s - 0.7 * _age(t)[1] * s


def he(F, c, t: float, light: list) -> None:
    """The boy with the kite on the far shore (c carries the bank layer)."""
    if t < 9.75 or t > 150.0:
        return
    x = he_x(t)
    run = 0.7 if t < 84.0 else 1.0
    g = gait(t, 0.0, _HE, BOY, H_BOY, face=1, cadence=2.0, run=run, hold="r",
             base=Pose(rh=HOLD, hp=-0.12))
    P = g.pose
    still = clamp(1.0 - abs(g.v) / 12.0)
    if still > 0:
        P = mixp(P, alive(Pose(P, hp=-0.3), t, 3, 0.6), still)
    tug = sum(math.exp(-((t - tt) / 0.2) ** 2) for tt in (43.5, 44.6, 45.7))
    if tug > 0.01:
        P = P.but(rh=(HOLD[0] - 0.25 * tug, HOLD[1] - 0.2 * tug, 0.0), lean=P["lean"] - 0.12 * tug)
    # he jumps and waves at the boat
    hop = bump(t, 65.9, 66.1, 66.2, 66.45) + bump(t, 66.55, 66.75, 66.85, 67.1)
    hop += bump(t, 133.4, 133.6, 133.7, 133.95) + bump(t, 135.1, 135.3, 135.4, 135.65) + bump(t,
            137.3, 137.5, 137.6, 137.85)
    for a0, a1 in ((65.4, 67.4), (106.3, 108.4), (111.6, 113.8)):
        k = bump(t, a0, a0 + 0.4, a1 - 0.4, a1)
        if k > 0:
            P = mixp(P, P.but(lh=wave(t, 1.0, big=True, rate=1.6)), k)
    # at the water's edge of the landing he turns to the boat and reaches down for it, following it
    # as it goes by under him; at the headland he waves with both arms, and then his arms come down
    meet = _meet(t)
    if meet > 0:
        cx_, cy_ = _child_at(t)
        # where the one in the boat is from him: + to his right
        dx = cx_ - (x - BP * X(t))
        # he turns a moment before the other does
        fc = clamp((dx + 10.0) / 9.0, -1.0, 1.0)
        # from his shoulder to the other's hand (+ is below him)
        tx, ty = abs(dx) + 6.0, cy_ - (G - 0.5 * H_BOY)
        n = math.hypot(tx, ty) or 1.0
        Pm = STAND.but(face=fc if abs(fc) > 0.06 else 0.06, lh=(0.97 * tx / n, -0.97 * ty / n, 0.0),
                       rh=(-0.25, 0.55, 0.0), lean=0.34,
                       pu=-0.22, hp=0.3, lf=(0.12, 0.0), rf=(-0.1, 0.0))
        P = mixp(P, Pm, meet)
    both = bump(t, 131.5, 132.6, 139.5, 144.5)
    if both > 0:
        P = mixp(P, P.but(lh=wave(t, 1.0, big=True, rate=1.25), hp=-0.25), both)
    droop = smooth(clamp((t - 140.5) / 4.5))
    if droop > 0:
        P = mixp(P, P.but(rh=(0.1, -0.5, 0.0), hp=0.35, lean=P["lean"] + 0.05), droop)
    # he turns to face the way the boat has gone
    a = smooth(clamp((t - 9.8) / 0.5))
    J = {}

    def paint(y):
        J.update(figure(c, x, y - 9.0 * hop, H_BOY, P, BOY, seed=2, a=a))
    _on_slope(c, x, paint)
    # the string is in his right hand, whichever way he faces
    kx, ky, rot = _snag(t, *kite_at(t, J["wrr"]))
    ky += 120.0 * droop                                       # the kite sinks as his arm comes down
    light.append(("kite", BP, kx, ky, 44.0, rot, J["wrr"], a, VERMILION, wind(t)))


OTHERS = ((150.0, mix(GAMBOGE, WHITE, 0.25), 1.3), (-125.0, mix(STONE_GREEN, WHITE, 0.4), 2.9),
          (292.0, WHITE, 4.4), (-262.0, mix(INDIGO, WHITE, 0.5), 5.8),
          (420.0, mix(GAMBOGE, WHITE, 0.55), 7.1))


def others(F, c, t: float, light: list) -> None:
    """Is everyone like this: other children with their own kites along the same path."""
    if t < 88.0 or t > 150.0:
        return
    for i, (off, col, ph) in enumerate(OTHERS):
        a = smooth(clamp((t - 88.5 - 1.3 * i) / 1.6))
        if a <= 0.01:
            continue
        stop = TIP_X - 52.0 - 46.0 * i

        def d(u, off=off, stop=stop):
            return min(he_x(u) + off, stop)
        g = gait(t, 0.0, d, CHILD, H_BOY * (0.92 + 0.12 * rnd(31, i)), face=1, cadence=2.0, run=1.0,
                 hold="r", base=Pose(rh=HOLD, hp=-0.12), phase=0.5 * rnd(32, i))
        J = {}

        def paint(y, g=g, i=i, a=a):
            J.update(figure(c, g.x, y, H_BOY * (0.92 + 0.12 * rnd(31, i)), g.pose, CHILD,
                            seed=20 + i, a=a))
        _on_slope(c, g.x, paint)
        kx, ky, rot = kite_at(t, J["hand"], seed=ph)
        light.append(("kite", BP, kx, ky - 30.0 * rnd(33, i), 34.0, rot, J["hand"], a * 0.92, col,
                      wind(t)))


def petals(c, t: float) -> None:
    """The tree lets go of its blossom when the kite is caught in it, and again when it comes
    free."""
    for t0, n, sd in ((42.27, 120, 5), (46.3, 60, 9)):
        if t0 < t < t0 + 13.0:
            air.petals(c, t, (0, 0, 1, 1), n, seed=sd, col=mix(PINK, WHITE, 0.2),
                       born=(SNAG_X, G - SNAG_H * 0.7, t0, 210.0), speed=30.0,
                       wind=-14.0, floor=WATER_Y + 10.0, size=3.0)


def grandmother(c, t: float) -> None:
    """She walks him to the pier, and her hand goes up when the boat leaves."""
    if t < 10.2 or t > 60.0:
        return
    d = dist_keys([(10.4, 0.0), (17.4, 300.0)])
    g = gait(t, 706.0, d, ELDER, H_GRAN, face=1, high=0.45)
    hand = bump(t, 19.0, 20.2, 31.0, 33.0)
    P = mixp(g.pose, alive(STAND.but(face=1, rh=wave(t, hand, rate=0.0)), t, 5, 0.5),
             smooth(clamp((t - 17.3) / 0.5)))
    figure(c, g.x, ground_y(g.x), H_GRAN, P, ELDER, seed=1, a=smooth(clamp((t - 10.3) / 0.5)))


def harvesters(c, t: float) -> None:
    """The autumn plain: people cutting the rice, bending and rising on the beat."""
    if not 158.0 < t < 190.0:
        return
    lk = Look("reaper", heads=6.0, tone=0.8, top="hat")
    for i, hx in enumerate(HARVEST):
        # down to cut on one beat, half up to lay the sheaf on the next
        k = 0.5 - 0.5 * math.cos(math.pi * ((t - BEAT0) / BEAT_S + i * 0.5))
        k = k * k * (3.0 - 2.0 * k)
        face = 1 if i % 2 else -1
        up = STAND.but(face=face, lean=0.38, pu=-0.06, rh=(0.45, -0.62, 0.0), lh=(0.3, -0.8, 0.0),
                       lf=(0.16, 0.0), rf=(-0.14, 0.0))
        dn = up.but(lean=0.95, pu=-0.2, rh=(0.8, -0.55, 0.0), lh=(0.62, -0.72, 0.0), hp=0.25)
        figure(c, hx, G, 88.0 * (0.95 + 0.1 * rnd(41, i)), mixp(up, dn, k), lk, seed=40 + i)


def _deck_y(x: float, bx: float) -> float:
    u = clamp((x - (bx - 118.0)) / 236.0)
    return G + 2.0 - RISE * math.sin(math.pi * u) ** 0.9


def on_bridges(F, c, t: float) -> None:
    """The water town: friends who wave from one bridge, a girl under an umbrella on the next. Each
    turns to keep the boat in sight as it goes by, and is left behind."""
    if 205.0 < t < 240.0:
        for i, dx in enumerate((-26.0, 22.0)):
            x = BR1_X + dx
            face = clamp((F.wx(BOAT_X, BP) - x) / 70.0, -1.0, 1.0)
            k = bump(t, 214.5 + 0.4 * i, 216.0 + 0.4 * i, 226.0, 228.5)
            P = alive(STAND.but(face=face if abs(face) > 0.05 else 0.05,
                                lh=wave(t + 0.3 * i, k, big=True, rate=1.1 + 0.2 * i),
                                lf=(0.09, 0.0), rf=(-0.07, 0.0)), t, 50 + i, 0.5)
            hop = 5.0 * k * max(0.0, math.sin((t + 0.35 * i) * math.pi / BEAT_S)) ** 2
            figure(c, x, _deck_y(x, BR1_X) - hop, H_ADULT * (0.97 + 0.05 * i), P, YOUTH,
                   seed=50 + i)
    if 215.0 < t < 250.0:
        x = BR2_X + 6.0
        face = clamp((F.wx(BOAT_X, BP) - x) / 70.0, -1.0, 1.0)
        # her free hand lifts a little, and no more
        k = bump(t, 229.4, 230.8, 232.4, 234.6)
        P = alive(STAND.but(face=face if abs(face) > 0.05 else 0.05, rh=(0.2, 0.3, 0.0),
                            lh=(0.1 + 0.22 * k, -0.9 + 0.55 * k, 0.0)), t, 60, 0.4)

        def umbrella(cc, J):
            hx, hy = float(J["hand"][0]), float(J["hand"][1])
            hair(cc, [(hx, hy + 2), (hx + 2, hy - 44)], 1.4, INK, 0.85)
            pa = skia.Path()
            pa.moveTo(hx - 40, hy - 40)
            pa.quadTo(hx + 2, hy - 78, hx + 44, hy - 40)
            pa.quadTo(hx + 2, hy - 50, hx - 40, hy - 40)
            cc.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(mix(GAMBOGE, PAPER, 0.45), 0.95)))
            for q in (-0.5, 0.0, 0.5):
                hair(cc, [(hx + 2, hy - 62), (hx + 2 + q * 80, hy - 41)], 0.9, INK, 0.45)
        figure(c, x, _deck_y(x, BR2_X), H_ADULT * 0.95, P, GIRL, seed=60, held=umbrella)


def apparition(F, t: float, light: list) -> None:
    """The bridge of the song: on a bridge in the city he stands, as he was, the kite held to his
    chest, turned toward the boat. Drawn in white, after the night is laid."""
    a = smooth(clamp((t - 248.6) / 2.6)) * (1.0 - smooth(clamp((t - 259.0) / 1.4)))
    if a > 0.01:
        light.append(("ghost", BP, BR3_X, _deck_y(BR3_X, BR3_X), H_BOY, 0.0, None, a, WHITE, 0.0))


# ---------------------------------------------------------------------------------------------
# I: the one in the boat, and the boat
# ---------------------------------------------------------------------------------------------
def boat_frame(t: float) -> tuple:
    """The boat's waterline midpoint and scale, in screen units at zoom 1."""
    e = ease(clamp((t - 20.3) / 7.4))
    sx = lerp(MOOR_X - BP * X(t), BOAT_X, e)
    sy = lerp(MOOR_Y, BOAT_Y, e)
    s = lerp(BP, 1.0, e)
    # it swings in close to the landing, and out again
    k = bump(t, 73.5, 77.6, 80.4, 86.5)
    sx += 34.0 * k
    sy -= 112.0 * k
    s *= 1.0 - 0.14 * k
    return sx, sy + 2.2 * math.sin(t * 1.25) * (0.4 + 0.6 * e), s


def pole_k(t: float) -> float:
    """How far the pole is in his hands: 0 laid over the stern, 1 he is poling the boat."""
    return bump(t, 152.6, 153.9, 178.2, 179.4)


def _bar_phase(t: float) -> float:
    """Where t is in its bar (0..1): bars start on the beats k = 1 (mod 4)."""
    return ((t - BEAT0 - BEAT_S) / (4.0 * BEAT_S)) % 1.0


def poling(look: Look, hh: float, t: float, face: float) -> tuple:
    """He stands and poles the boat, one stroke to a bar: the pole is set in the riverbed ahead of
    him on the bar's first beat, he leans on it while the boat goes past it for two beats, then
    lifts it and carries it forward for two. Returns (pose, the pole's foot (forward, up) in his
    heights from his feet, how far it is out of the water 0..1)."""
    ph = _bar_phase(t)
    bar = 4.0 * BEAT_S
    # the foot of the pole stays where it was set
    if ph < 0.5:
        back = (X(t) - X(t - ph * bar)) / max(1.0, hh)
        foot_f, out, lean = 0.5 - back, 0.0, 0.07 + 0.2 * smooth(ph / 0.5)
        end_f = foot_f
    else:
        u = (ph - 0.5) / 0.5
        end_f = 0.5 - (X(t - (ph - 0.5) * bar) - X(t - ph * bar)) / max(1.0, hh)
        foot_f, out, lean = lerp(end_f, 0.5,
                                 smooth(u)), math.sin(math.pi * u), 0.27 - 0.2 * smooth(u)
    P = STAND.but(face=face, lean=lean, pf=-0.1 * lean, pu=-0.06 - 0.1 * lean, lf=(0.16, 0.0),
                  rf=(-0.14, 0.0), hp=-0.1)
    foot = (foot_f, -0.1 + 0.2 * out)
    grip = (0.19 + 0.35 * lean, 0.8 - 0.1 * lean)             # the upper hand, on the pole
    dx, dy = grip[0] - foot[0], grip[1] - foot[1]
    d = math.hypot(dx, dy) or 1.0
    low = (grip[0] - dx / d * 0.24, grip[1] - dy / d * 0.24)
    P = P.but(rh=hand_at(look, P, "r", *grip))
    P = P.but(lh=hand_at(look, P, "l", *low))
    return P, foot, out


def _age(t: float) -> tuple:
    heads = keys(t, [(147.5, 4.0), (156.0, 5.4), (163.0, 6.3)])
    hh = keys(t, [(147.5, 104.0), (156.0, 138.0), (163.0, 158.0)])
    return round(heads, 2), hh


FACE = [(0.0, 1.0), (128.3, 1.0), (129.5, -1.0), (145.3, -1.0), (146.4, 1.0), (196.9, 1.0),
        (197.6, -1.0), (198.7, -1.0), (199.4, 1.0),
        (201.9, 1.0), (202.5, -1.0), (203.3, -1.0), (204.0, 1.0), (232.8, 1.0), (233.8, -1.0),
        (235.2, -1.0), (236.2, 1.0), (265.3, 1.0),
        (266.5, -1.0), (276.9, -1.0), (277.9, 1.0), (281.0, 1.0), (282.0, -1.0), (285.6, -1.0),
        (286.6, 1.0)]


def passenger(t: float) -> tuple:
    """(look, height at boat scale 1, pose) of the one in the boat."""
    heads, hh = _age(t)
    look = Look("i", heads=heads, tone=0.9)
    face = keys(t, FACE)
    meet = _meet(t)
    bsx, bsy, bs = boat_frame(t)
    # at the landing: where he is from the boat (+ ahead of it)
    mx = he_x(t) - BP * X(t) - (bsx - 8.0 * bs)
    if meet > 0:
        # the one in the boat keeps his eyes on him
        face = lerp(face, clamp((mx + 10.0) / 9.0, -1.0, 1.0), meet)
    face = face if abs(face) > 0.06 else (0.06 if face >= 0 else -0.06)
    seat = sit(look, seat=0.34 if heads < 5 else 0.26, feet=0.52, lean=0.05).but(face=face)
    P = alive(seat, t, 4, 0.5)
    # he has just stepped down into the boat
    if t < 20.8:
        P = mixp(crouch(CHILD, 0.5).but(face=1), P, smooth(clamp((t - 19.9) / 0.8)))
    # when he is on his feet in the boat
    up = max(bump(t, 58.4, 59.3, 62.2, 63.2), bump(t, 150.6, 152.2, 178.6, 180.0),
             bump(t, 227.2, 228.2, 234.8, 236.0),
             bump(t, 252.6, 253.8, 259.8, 261.4), bump(t, 280.0, 281.1, 315.4, 317.0))
    kneel = bump(t, 77.0, 77.9, 80.4, 81.6)                    # half up, reaching for the shore
    st = alive(STAND.but(face=face, lf=(0.09, 0.0), rf=(-0.08, 0.0)), t, 4, 0.4)
    pk = pole_k(t)
    # growing up: he takes the pole and works the boat himself
    if pk > 0:
        reach = bump(t, 152.3, 153.0, 153.2, 153.9) + bump(t, 178.2, 178.8, 178.9, 179.4)
        st = mixp(st, crouch(look, 0.5).but(face=face), 0.7 * reach)
        st = mixp(st, poling(look, hh, t, face)[0], pk)
    arm = bump(t, 59.2, 59.8, 61.8, 62.4)
    if arm > 0:
        st = st.but(lh=wave(t, arm, big=True, rate=1.2))
    # the last chorus: he looks up at the kite, reaches as its string goes over, and then waves
    look_up = bump(t, 281.0, 282.0, 300.0, 304.0)
    st = st.but(hp=st["hp"] - 0.45 * look_up)
    reach = bump(t, 284.2, 285.2, 286.2, 287.6)
    if reach > 0:
        st = mixp(st, st.but(lh=(0.1, 0.98, 0.0)), reach)
    bye = bump(t, 288.36, 289.6, 298.0, 302.6)
    if bye > 0:
        st = mixp(st, st.but(lh=wave(t, 1.0, big=True, rate=0.42)), bye)
    if up > 0:
        half = crouch(look, 0.6).but(face=face)
        P = mixp(P, half, clamp(up * 2.0)) if up < 0.5 else mixp(half, st, clamp(up * 2.0 - 1.0))
    if kneel > 0:
        # to his hand: + is above
        tx, ty = abs(mx) + 6.0, (bsy - 0.056 * BOAT_L * bs - 0.5 * hh * bs) - (G - 0.3 * H_BOY)
        n = math.hypot(tx, ty) or 1.0
        P = mixp(P, crouch(look, 0.45).but(face=face, lh=(0.97 * tx / n, 0.97 * ty / n, 0.0),
                                           lean=0.26, hp=-0.25), kneel)
    # the hand that goes up and does not wave: at the first parting, to the friends, in the marsh
    half_wave = bump(t, 138.4, 140.0, 141.6, 143.6)
    if half_wave > 0:
        P = mixp(P, P.but(lh=(0.38, -0.25, 0.0)), half_wave)
    hi = bump(t, 218.4, 219.4, 221.6, 223.0)
    if hi > 0:
        P = mixp(P, P.but(lh=wave(t, 1.0, rate=0.9)), hi)
    hold = bump(t, 268.4, 271.2, 274.4, 276.6)
    if hold > 0:
        P = mixp(P, P.but(lh=wave(t, 1.0, rate=0.0)), hold)
    return look, hh, P


def _hat(t: float) -> float:
    """How far the straw hat and cape are on (the rain)."""
    return smooth(clamp((t - 179.3) / 0.9)) * (1.0 - smooth(clamp((t - 203.2) / 0.9)))


def _pole(c, J, t: float, px: float, py: float, h: float, hh: float, sx: float, sy: float, L: float,
          pk: float, a: float) -> None:
    """The long pole: laid over the stern (pk 0, where the boat draws its stub) or through his two
    hands down to the riverbed (pk 1), and the ring where it enters the water. h: his height as
    drawn; hh: at boat scale 1."""
    _P, foot, out = poling(MAN, hh, t, 1.0)
    hi, lo = J["wrr"], J["wrl"]                               # the upper and the lower hand
    d = hi - lo
    d = d / (float(np.hypot(*d)) or 1.0)
    top = hi + d * 0.34 * h
    end = np.array([px + foot[0] * h, py - foot[1] * h])
    wy = sy + 2.0
    if end[1] > wy and abs(d[1]) > 1e-6:                      # under the water it is not seen
        end = hi + d * ((wy - hi[1]) / d[1])
    laid_a, laid_b = np.array([sx - 0.62 * L, sy + 0.012 * L]), np.array([sx - 0.3 * L,
            sy - 0.105 * L])
    w = smooth(pk)
    A, B = laid_a + (end - laid_a) * w, laid_b + (top - laid_b) * w
    hair(c, [A, B], max(1.2, 0.0085 * L), INK, 0.85 * a)
    if w > 0.98:
        for q in (hi, lo):                                    # his hands close over it
            c.drawCircle(float(q[0]), float(q[1]), max(1.0, 0.021 * h),
                         skia.Paint(AntiAlias=True, Color=sk(mix(PAPER, OCHRE, 0.2), a)))
        if out < 0.05:
            ring = skia.Paint(AntiAlias=True, Color=sk(mix(INDIGO, INK, 0.4), 0.4 * a),
                              StrokeWidth=1.0)
            ring.setStyle(skia.Paint.kStroke_Style)
            rr = 5.0 + 9.0 * _bar_phase(t) * 2.0
            c.drawOval(skia.Rect.MakeLTRB(end[0] - rr, wy - rr * 0.26, end[0] + rr, wy + rr * 0.26),
                       ring)


def boat(F, c, t: float, rough: float = 1.0) -> None:
    """The boat with whoever is in it, its image in the water and its wake (c: screen units at
    zoom 1, already zoomed about the frame's centre). rough: how broken the water is."""
    sx, sy, s = boat_frame(t)
    L = BOAT_L * s
    tilt = 0.012 * math.sin(t * 1.25 + 1.0) + 0.05 * math.exp(-((t - 19.75) / 0.35) ** 2)
    look, hh, P = passenger(t)
    aboard = t >= 19.9
    px, py = sx - 8.0 * s, sy - 0.056 * L
    hat = _hat(t)

    pk = pole_k(t)

    def paint(cc, a=1.0):
        things.boat(cc, sx, sy, L, seed=3, tilt=tilt, a=0.9 * a, oar=pk <= 0.0)
        J = None
        if aboard:
            if hat < 0.99:
                J = figure(cc, px, py, hh * s, P, look, seed=4, a=a)
            if hat > 0.01:
                J = figure(cc, px, py, hh * s, P, Look("ih", heads=look.heads, tone=0.9, top="hat",
                                                       cape=True), seed=4, a=a * hat)
        if pk > 0.0 and J is not None:
            _pole(cc, J, t, px, py, hh * s, hh, sx, sy, L, pk, a)
    reflect(c, paint, sx - 0.75 * L, sx + 0.75 * L, sy + 3.0, 1.05 * L, t, a=0.24, squash=0.6,
            rough=rough * s, seed=3.0)
    air.wake(c, t, sx, sy, L, speed(t) * s)
    paint(c)


def boat_lamp(t: float) -> tuple:
    """Where the lantern at the boat's bow hangs (screen units at zoom 1) and how bright it is."""
    sx, sy, s = boat_frame(t)
    L = BOAT_L * s
    lit = smooth(clamp((t - 200.86) / 0.8)) * (1.0 - smooth(clamp((t - 259.2) / 1.2)))
    return sx + 0.405 * L, sy - 0.3 * L - 4.0, lit


def boarding(c, t: float) -> None:
    """18.64: one boy steps down from the pier into the boat, and the same boy stays on the pier
    with the kite (c carries the bank layer)."""
    if not 18.5 < t < 19.9:
        return
    d = dist_keys([(18.64, 0.0), (19.85, MOOR_X - 8.0 * BP - PIER_END)])
    g = gait(t, PIER_END, d, CHILD, H_BOY, face=1, cadence=1.5)
    y = lerp(PIER_Y, MOOR_Y - 0.056 * BOAT_L * BP, smooth(clamp((t - 19.2) / 0.6)))
    P = mixp(g.pose, crouch(CHILD, 0.5).but(face=1), smooth(clamp((t - 19.45) / 0.45)))
    figure(c, g.x, y, H_BOY, P, CHILD, seed=4, a=smooth(clamp((t - 18.64) / 0.3)))


# other boats on the same river: (seed, rider, [(t, x, y, scale, alpha), ...]) in screen units at
# zoom 1
FLEET = (
    (11, "child", [(88.0, 1560.0, 742.0, 0.6, 0.0), (92.0, 1440.0, 760.0, 0.7, 1.0),
                   (127.0, 1380.0, 790.0, 0.8, 1.0), (136.0, 1640.0, 768.0, 0.7, 1.0),
                   (147.0, 1960.0, 756.0, 0.64, 0.0)]),
    (12, "child", [(90.0, 250.0, 722.0, 0.55, 0.0), (94.0, 350.0, 736.0, 0.6, 1.0),
                   (127.0, 420.0, 746.0, 0.62, 1.0), (140.0, 210.0, 730.0, 0.55, 1.0),
                   (149.0, -120.0, 724.0, 0.5, 0.0)]),
    (13, "child", [(92.0, 1180.0, 716.0, 0.5, 0.0), (96.0, 1130.0, 726.0, 0.55, 1.0),
                   (127.0, 1060.0, 736.0, 0.58, 1.0), (141.0, 1190.0, 704.0, 0.5, 0.9),
                   (151.0, 1330.0, 690.0, 0.45, 0.0)]),
    (14, "child", [(95.0, 1700.0, 800.0, 0.8, 0.0), (99.0, 1650.0, 812.0, 0.82, 1.0),
                   (127.0, 1700.0, 826.0, 0.86, 1.0), (136.0, 1880.0, 850.0, 0.9, 1.0),
                   (142.0, 2100.0, 860.0, 0.92, 0.0)]),
    (21, "hat", [(183.0, 1260.0, BOAT_Y, 1.0, 0.0), (186.5, 1190.0, BOAT_Y, 1.0, 1.0),
                 (200.0, 1190.0, BOAT_Y, 1.0, 1.0), (206.0, 1330.0, 800.0, 0.9, 1.0),
                 (212.0, 1520.0, 742.0, 0.75, 0.0)]),
    (22, "hat", [(184.0, 1660.0, BOAT_Y, 1.0, 0.0), (187.5, 1580.0, BOAT_Y, 1.0, 1.0),
                 (200.0, 1580.0, BOAT_Y, 1.0, 1.0), (205.0, 1720.0, 790.0, 0.85, 1.0),
                 (210.0, 1930.0, 742.0, 0.7, 0.0)]),
    (23, "hat", [(185.0, 330.0, BOAT_Y, 1.0, 0.0), (189.0, 410.0, BOAT_Y, 1.0, 1.0),
                 (200.0, 410.0, BOAT_Y, 1.0, 1.0), (207.0, 300.0, 884.0, 1.1, 1.0),
                 (213.0, 40.0, 904.0, 1.15, 0.0)]),
)


def fleet_at(k, t: float) -> tuple:
    """(x, y, scale, alpha) of one of the other boats, from its keys."""
    return track(t, k)


def fleet(c, t: float, rough: float = 1.0) -> None:
    """Everyone else on the river, each in a boat of their own."""
    for seed, rider, k in FLEET:
        if not k[0][0] < t < k[-1][0]:
            continue
        x, y, s, a = fleet_at(k, t)
        if a <= 0.01:
            continue
        y += 2.0 * math.sin(t * 1.2 + seed)
        L = BOAT_L * s * 0.92

        def paint(cc, x=x, y=y, s=s, L=L, seed=seed, rider=rider):
            things.boat(cc, x, y, L, seed=seed, tilt=0.012 * math.sin(t * 1.2 + seed), a=0.88,
                        post=rider == "hat")
            if rider == "child":
                figure(cc, x - 6.0 * s, y - 0.056 * L, 100.0 * s, alive(sit(CHILD, seat=0.34,
                        feet=0.52).but(face=1), t, seed, 0.5),
                       CHILD, seed=seed)
            else:
                lk = Look("f", heads=6.2, tone=0.86, top="hat", cape=True)
                figure(cc, x - 6.0 * s, y - 0.056 * L, 150.0 * s,
                       alive(sit(lk, seat=0.26, feet=0.52, lean=0.1).but(face=1), t, seed, 0.5), lk,
                       seed=seed)
        c.saveLayer(skia.Rect.MakeLTRB(x - L, y - L, x + L, y + L * 0.8),
                    skia.Paint(Alphaf=float(a)))
        reflect(c, paint, x - 0.7 * L, x + 0.7 * L, y + 3.0 * s, 0.9 * L, t, a=0.22, squash=0.6,
                rough=rough * s, seed=float(seed))
        paint(c)
        c.restore()
