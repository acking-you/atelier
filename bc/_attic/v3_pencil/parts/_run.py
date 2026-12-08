"""The run back (278.083 to 294.19): the runners' rig, and the village road the run ends on.

Both run left on one clock in metres: the Boy ahead, laughing; the Man behind with the hat held
to his chest. The camera follows the point between them; a place drawn on layer 1 at K world
units a metre (y RUN_Y their feet) keeps their feet planted on its ground. a5_run draws the places
they pass through; a5_field carries the last one (the village road) on without a cut.
"""
from __future__ import annotations

import math

import numpy as np

from bc.book import world as w
from bc.book.act import bump, hand_at, turn
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.cast import CHILD, him
from bc.book.core import A, hexc, mix, rnd, seg, shade, smooth
from bc.book.figure import HALF_PI, STAND, build_of, figure, mixp
from bc.book.gait import BEAT_S, gait, speed_keys
from bc.book.pencil import line, shadow, wash
from bc.book.props import held_hat
from bc.story import SEED

from . import _village as vil

SM = SEED["man"]
MAN = him(25)
K = 130.0                                 # world units (px at zoom 1) a metre
RUN_Y = 840.0                             # their feet
H_MAN, H_BOY = 1.75, 1.25
RUN_CAD = 2.0 / BEAT_S
HAT_R = build_of(CHILD).R * H_BOY         # the hat's size (m): the Boy's head
GO = 278.083
XB0, XM0 = -0.75, 0.75                    # where they stand at the hit (m)
BOY_D = speed_keys([(278.3, 0.0), (278.8, 3.25), (300.0, 3.25)])
MAN_D = speed_keys([(278.62, 0.0), (279.15, 3.0), (288.36, 3.0), (290.4, 0.0)])
CAM_D = speed_keys([(278.4, 0.0), (279.4, 3.125), (288.36, 3.125), (290.8, 0.0)])


def xb(t: float) -> float:
    return XB0 - BOY_D(t)


def xm(t: float) -> float:
    return XM0 - MAN_D(t)


def cam(t: float) -> float:
    """The camera's x (m)."""
    return -CAM_D(t)


def cam_x(t: float) -> float:
    """The camera's world x on layer 1 (world x = 960 + K x)."""
    return 960.0 + K * cam(t)


def boy_pose(t: float):
    """The Boy: he turns from the Man (facing right) and runs off left, laughing, glancing back."""
    g = gait(t, 0.0, BOY_D, CHILD, H_BOY, yaw=-HALF_PI, run=1.0, cadence=RUN_CAD)
    P = g.pose
    if t < 278.6:
        T = turn(t, GO, 278.45, HALF_PI, -HALF_PI, CHILD, base=STAND.but(yaw=HALF_PI))
        P = mixp(T, P, smooth(seg(t, 278.3, 278.6)))
    back = bump(t, 283.45, 283.7, 284.15, 284.45) + bump(t, 286.25, 286.5, 286.95, 287.25)
    return P.but(joy=1.0, mopen=0.55, mouth=0.7, hy=P["hy"] + 0.45 + 0.85 * back)


def man_pose(t: float, run_k: float = 1.0):
    """The Man: a beat of surprise with the hat at his chest, then after him, the hat held to his
    chest by the near hand while the far arm swings against his legs."""
    g = gait(t, 0.0, MAN_D, MAN, H_MAN, yaw=-HALF_PI, run=run_k, cadence=RUN_CAD, phase=0.5)
    P = g.pose
    still = STAND.but(yaw=-HALF_PI)
    P = mixp(still, P, smooth(seg(t, 278.55, 278.85)))
    P = P.but(brow=0.35, mopen=0.3 * smooth(seg(t, 278.6, 279.2)), hy=P["hy"] + 0.25)
    P["lh"] = hand_at(MAN, P, "l", np.array([0.2, 0.62, 0.03]))
    if t < 278.85:
        both = 1.0 - smooth(seg(t, 278.55, 278.85))
        hr = hand_at(MAN, P, "r", np.array([0.22, 0.6, -0.06]))
        P["rh"] = tuple(a_ + (b_ - a_) * both for a_, b_ in zip(P["rh"], hr))
    return P


def hat_at_hand(F, hx: float, hy: float, s: float) -> None:
    """The straw hat held by its brim at the Man's near hand (s units a metre), crown out."""
    R = HAT_R * s
    held_hat(F, hx - 1.05 * R, hy - 0.2 * R, R, -HALF_PI - 0.35, 0.55, 0.0, seed=3 * 101 + 190)


def runners(F, t: float, X, y: float, s: float, man_pose_fn=man_pose, boy_on: bool = True,
            man_on: bool = True, shadow_a: float = 0.2) -> None:
    """Draw the two at their places: X(x_m) the world x of a point x metres along the run, y the
    ground, s world units a metre."""
    if man_on:
        P = man_pose_fn(t)
        x = X(xm(t))
        h = H_MAN * s
        shadow(F, x, y, h * 0.15, h * 0.025, shadow_a)
        figure(F, x, y, h, P, MAN, seed=SM, props={"hand_l": lambda J: hat_at_hand(F, *J["handl"], s)})
    if boy_on:
        x = X(xb(t))
        h = H_BOY * s
        shadow(F, x, y, h * 0.15, h * 0.025, shadow_a)
        figure(F, x, y, h, boy_pose(t), CHILD, seed=3)


def X1(x_m: float) -> float:
    """World x on layer 1 of a point x metres along the run."""
    return 960.0 + K * x_m


# ---------------------------------------------------------------------------------------------
# the village road in the morning, side on
# ---------------------------------------------------------------------------------------------
MORNING = mix_mood(MOODS["morning"], MOODS["dawn"], 0.35)
ROAD = hexc("#D6C29B")
SUN = (330.0, 575.0)


def village(F, t: float, cx: float | None = None, zoom: float = 1.0, runners_fn=None) -> None:
    """The village road in the early morning seen side on: the valley and its mountains, the
    paddies, the road with its poles and wires, the morning sun low on the left; runners_fn(F)
    draws the people on the road (layer 1)."""
    F.mood = MORNING
    F.cam = Cam(cam_x(t) if cx is None else cx, 540.0, zoom)
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        vil.sun_glow(F, SUN[0], SUN[1], 30.0)
        w.clouds(F, (700.0, 1350.0, 1900.0), 240.0, 70.0, seed=61, drift=3.0, a=0.8)
        w.birds(F, 1400.0 - 30.0 * (t - 285.0), 300.0, n=3, s=0.8, a=0.5, seed=62)
    vil.valley(F, 612.0, seed=63, haze=0.7, roofs=1.0, roofs_x=1500.0, far_to=700.0)
    with F.layer(0.75):
        vil.rice_band(F, 696.0, 806.0, seed=64, rows=3, water=0.4)
    with F.layer(1.0):
        l, tp, r, b = F.view(60)
        P = A((l, 806), (r, 806), (r, 878), (l, 878))
        wash(F, P, ROAD, 1.0, seed=65, edge=0.0, grad=0.05, light=(0, -1), inset=0, tex=0.9)
        line(F, A((l, 806), (r, 806)), 1.5, mix(m.ink, ROAD, 0.35), 0.55, seed=66, boil=0.3)
        line(F, A((l, 878), (r, 878)), 1.5, mix(m.ink, ROAD, 0.35), 0.5, seed=67, boil=0.3)
        for k in range(int(l // 160) - 1, int(r // 160) + 2):
            x = 160.0 * k + 90.0 * rnd(k, 68)
            yy = 820.0 + 50.0 * rnd(k, 69)
            line(F, A((x, yy), (x + 26.0 + 30.0 * rnd(k, 70), yy)), 1.2, shade(ROAD, -0.18), 0.5, seed=k, wob=0.3,
                 twice=0)
        w.grass(F, 808.0, l, r, h=20.0, gap=13.0, col=shade(m.near, -0.18), seed=71, a=0.6)
        pts = []
        for k in range(int(l // 1100) - 1, int(r // 1100) + 2):
            pts.append(w.pole(F, 1100.0 * k + 300.0, 806.0, 430.0, seed=72 + k % 5))
        if len(pts) > 1:
            w.wires(F, pts, a=0.4)
        fx = F.cam.cx - 500.0 + 60.0 * math.sin(t * 1.1)
        w.dragonfly(F, fx, 700.0 + 25.0 * math.sin(t * 2.3), 0.9, seed=73)
        if runners_fn is not None:
            runners_fn(F)
    with F.layer(1.3):
        vil.rice_band(F, 884.0, 1070.0, seed=74, rows=2, water=0.35)
