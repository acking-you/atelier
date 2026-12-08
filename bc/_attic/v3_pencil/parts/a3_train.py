"""Part 3a, leaving (127.527 to 147.527).

  127.527  out of the white page: the county station in late-summer gold, the green train; Grandma
           on the platform waving; he (19) waves from a window; the train pulls out to the right
  131.97   inside, side on: he sits at the window and his childhood slides past (paddies, the
           camphor tree, the roofs); in the rice, running the other way along a ridge and holding
           his straw hat on, is the child he was, in his own light; he puts his hand on the glass
  137.29   LRC 35, the tunnel: the lamps pass on the beats; in the black glass his reflection; for
           two beats (143.08) it is the child's face looking back at him; then his own again
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from bc.book import world as w
from bc.book.act import alive, body_pt, bump, hand_at, sit, wave_arm
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.cast import CHILD, GRANDMA, him
from bc.book.compose import alpha_layer, clip
from bc.book.core import A, W, clamp, ease, ease_io, ellipse, hexc, lerp, mix, rnd, rrect_pts, seg, shade, smooth
from bc.book.figure import HALF_PI, STAND, build_of, figure, solve
from bc.book.gait import BEAT0, BEAT_S, gait, speed_keys
from bc.book.pencil import glow, line, loop, shadow, wash
from bc.story import SEED

from . import _village as vil

SPAN = (127.527, 147.527)
CUTS = (131.9717, 137.29)

SB, SG = SEED["student"], SEED["grandma"]
STUDENT = him(19)
TRAIN_G = hexc("#4F7D5C")
LATE_SUMMER = replace(MOODS["golden"], sky0=hexc("#9EC0DE"), sky1=hexc("#F6DDB0"), far=hexc("#C3B7AE"),
                      tint=hexc("#FFF2DE"))


# ---------------------------------------------------------------------------------------------
# 127.527 the station
# ---------------------------------------------------------------------------------------------
GO = 129.75
CAR = 900.0
TX0 = 1560.0
MY_WIN = 2                                 # the window of the first car he waves from


def _train_x(t: float) -> float:
    u = max(0.0, t - GO)
    return TX0 + 0.5 * 240.0 * u * u


def station(F) -> None:
    t = F.t
    F.mood = LATE_SUMMER
    F.cam = Cam(960.0, 540.0, 1.0)
    F.post.blank = 1.0 - ease(seg(t, 127.527, 128.75))
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1640.0, 300.0, 38.0)
        w.clouds(F, (260.0, 1100.0), 230.0, 90.0, seed=3, drift=3.0)
    with F.layer(0.15):
        w.hills(F, 600.0, 80.0, col=mix(m.far, m.sky1, 0.35), seed=4, line_a=0.25)
    with F.layer(0.4):
        vil.far_village(F, 700.0, 640.0, seed=5, n=9)
    with F.layer(1.0):
        w.ground(F, 660.0, col=hexc("#B9AD96"), seed=6)
        for yy in (770.0, 784.0):
            line(F, A((-200, yy), (2200, yy)), 2.4, hexc("#6E6660"), 0.8, seed=int(yy), twice=0)
        x = _train_x(t)
        wave = 1.0 - smooth(seg(t, 131.0, 131.9))

        def cb(idx, wl, wt, wr, wb):
            if idx != MY_WIN:
                return
            with clip(F, A((wl, wt), (wr, wt), (wr, wb), (wl, wb))):
                h = 300.0
                P = alive(STAND.but(yaw=0.35, lh=wave_arm(t, wave), joy=0.6, mouth=0.4), t, SB, 0.6)
                figure(F, (wl + wr) / 2, wb + 0.62 * h, h, P, STUDENT, seed=SB)

        w.train(F, x, 778.0, n=3, car=CAR, col="#4F7D5C", seed=7, windows_cb=cb)
        # the platform in front
        wash(F, A((-200, 800), (2200, 800), (2200, 1200), (-200, 1200)), hexc("#D2C7B2"), 1.0, seed=8, edge=0.0,
             grad=0.05, inset=0, tex=0.9)
        line(F, A((-200, 800), (2200, 800)), 2.0, a=0.6, seed=9)
        line(F, A((-200, 818), (2200, 818)), 7.0, hexc("#E3C45A"), 0.8, seed=10, twice=0)
        for px in (240.0, 1700.0):
            P = A((px - 22, 1200), (px - 22, 130), (px + 22, 130), (px + 22, 1200))
            wash(F, P, hexc("#9A958C"), 1.0, seed=int(px), edge=0.2, grad=0.1)
            loop(F, P, 1.8, a=0.8, seed=int(px))
        # Grandma on the platform, waving at his window, a step after the train as it goes
        gw = speed_keys([(130.1, 0.0), (130.4, 70.0), (131.2, 70.0), (131.5, 0.0)])
        g = gait(t, 820.0, gw, GRANDMA, 400.0, yaw=HALF_PI)
        P = g.pose if gw(t) > 0.0 and t < 131.6 else STAND
        P = alive(P.but(yaw=2.2, rh=wave_arm(t, 1.0, side_on=True), mouth=0.3, joy=0.3), t, SG, 0.6)
        figure(F, g.x, 1000.0, 400.0, P, GRANDMA, seed=SG, shadow_a=0.18)


# ---------------------------------------------------------------------------------------------
# 131.97 the window: his childhood slides past
# ---------------------------------------------------------------------------------------------
WIN = (250.0, 190.0, 1670.0, 740.0)
V = 620.0                                   # the train's speed (world units a second at parallax 1)
T1 = 131.9717
RUN = speed_keys([(132.0, 190.0), (137.3, 190.0)])
BX0 = 2000.0                                # the child's start (world x of layer 0.45): in the window
SEAT = (560.0, 1000.0)


def _outside(F, t: float) -> None:
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 560.0, 330.0, 36.0)
        w.clouds(F, (300.0, 1100.0, 1700.0), 260.0, 80.0, seed=12, drift=2.0)
    with F.layer(0.08):
        w.hills(F, 560.0, 90.0, col=mix(m.far, m.sky1, 0.35), seed=13, line_a=0.25)
    with F.layer(0.2):
        w.hills(F, 600.0, 40.0, col=mix(m.far, m.mid, 0.5), seed=14, line_a=0.3)
        vil.far_village(F, 900.0, 600.0, seed=15, n=10)
        vil.far_village(F, 3200.0, 600.0, seed=16, n=6)
    with F.layer(0.3):
        vil.camphor(F, 1700.0, 640.0, 230.0, seed=21, seat=False)
        w.paddies(F, 620.0, 700.0, rows=3, seed=17)
    with F.layer(0.45):
        vil.rice_band(F, 690.0, 760.0, seed=18, rows=2)
        vil.ridge_path(F, 708.0, -4000.0, 9000.0, depth=16.0, seed=19, grass_a=0.6)
        g = gait(t, BX0, RUN, CHILD, 190.0, yaw=-HALF_PI, run=1.0, cadence=2.0 / BEAT_S)
        P = g.pose.but(joy=1.0, mopen=0.5, lh=(0.12, 0.82, 0.2), hy=0.25)
        figure(F, g.x, 708.0, 190.0, P, CHILD, seed=3)
        w.dragonfly(F, g.x - 90.0, 610.0 + 10.0 * math.sin(t * 2.0), 0.7, seed=4)
    with F.layer(0.7):
        vil.rice_band(F, 750.0, 900.0, seed=20, rows=2, water=0.25)
    with F.layer(1.5):
        l, tp, r, b = F.view(0)
        for j in range(int(l // 1500) - 1, int(r // 1500) + 2):
            w.pole(F, j * 1500.0 + 400.0, 1300.0, 1400.0, seed=j)


def window_ride(F) -> None:
    t = F.t
    F.mood = mix_mood(MOODS["golden"], MOODS["noon"], 0.4)
    F.cam = Cam(960.0 + V * (t - T1), 540.0, 1.0)
    l, tp, r, b = WIN
    Wp = rrect_pts(l, tp, r, b, 40.0, 6)
    with F.screen():
        with clip(F, Wp):
            with keep_cam(F):
                _outside(F, t)
        wall = hexc("#7F9A86")
        l0, t0, r0, b0 = -60.0, -60.0, W + 60.0, 1160.0
        frame = np.vstack([A((l0, t0), (r0, t0), (r0, b0), (l0, b0), (l0, t0)), Wp[::-1]])
        wash(F, A((l0, t0), (r0, t0), (r0, tp - 4), (l0, tp - 4)), wall, 1.0, seed=30, edge=0.0, inset=0, tex=0.7)
        wash(F, A((l0, b + 4), (r0, b + 4), (r0, b0), (l0, b0)), shade(wall, -0.05), 1.0, seed=31, edge=0.0, inset=0,
             tex=0.7)
        wash(F, A((l0, tp - 8), (l + 30, tp - 8), (l + 30, b + 8), (l0, b + 8)), wall, 1.0, seed=32, edge=0.0, inset=0,
             tex=0.7)
        wash(F, A((r - 30, tp - 8), (r0, tp - 8), (r0, b + 8), (r - 30, b + 8)), wall, 1.0, seed=33, edge=0.0, inset=0,
             tex=0.7)
        loop(F, Wp, 3.0, seed=34)
        loop(F, rrect_pts(l - 18, tp - 18, r + 18, b + 18, 52.0, 6), 1.6, a=0.5, seed=35)
        _ = frame
        # his seat: he sits facing the way the train goes; the child runs toward him outside and
        # passes behind him (about 135.1); he turns to follow and lays his far hand on the glass
        back = A((300.0, 1100.0), (320.0, 560.0), (440.0, 550.0), (450.0, 1100.0))
        wash(F, back, hexc("#3E6E7E"), 1.0, seed=37, edge=0.2, grad=0.1)
        loop(F, back, 1.8, seed=37)
        h = 600.0
        sees = smooth(seg(t, 132.8, 133.4))
        follow = smooth(seg(t, 134.6, 135.9))
        reach = smooth(seg(t, 134.9, 135.6))
        P = sit(STUDENT, seat=0.52, feet=0.42, lean=0.05, hands="lap").but(yaw=HALF_PI)
        P = alive(P, t, SB, 0.5).but(hy=0.3 * sees + 0.95 * follow, twist=0.2 * follow, hp=-0.04,
                                     mouth=lerp(0.25, -0.05, sees), brow=0.3 * sees, eye=1.0 + 0.15 * sees)
        if reach > 0:
            J = solve(STUDENT, P)
            tgt = J["head"] + np.array([-0.14, 0.0, 0.26])
            P["lh"] = tuple(lerp(a_, b_, reach) for a_, b_ in zip(P["lh"], hand_at(STUDENT, P, "l", tgt, J)))
        J = figure(F, SEAT[0], SEAT[1], h, P, STUDENT, seed=SB)
        if reach > 0.3:
            hx, hy = J["handl"]
            glow(F, hx + 30.0, hy, 110.0, hexc("#F4F8FA"), 0.22 * reach)


class keep_cam:
    """Keep the camera across a block (the window's outside pans; the inside does not)."""

    def __init__(self, F):
        self.F = F

    def __enter__(self):
        self.cam, self.p = self.F.cam, self.F.p
        self.F.p = 1.0
        return self.F

    def __exit__(self, *exc):
        self.F.cam, self.F.p = self.cam, self.p
        return False


# ---------------------------------------------------------------------------------------------
# 137.29 the tunnel
# ---------------------------------------------------------------------------------------------
CHILD_FACE = (143.0828, 144.1939)


def tunnel(F) -> None:
    t = F.t
    dark = replace(MOODS["night"], tint=hexc("#A9B2CC"))
    F.mood = dark
    F.cam = Cam()
    into = ease(seg(t, 137.29, 137.75))                     # the dark comes in at the tunnel mouth
    l, tp, r, b = 300.0, 150.0, 1620.0, 900.0
    Wp = rrect_pts(l, tp, r, b, 44.0, 6)
    with F.screen():
        wall = shade(hexc("#7F9A86"), -0.35)
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, 1160), (-60, 1160)), wall, 1.0, seed=40, edge=0.0, inset=0,
             tex=0.8)
        glass = mix(hexc("#2A3550"), hexc("#0E1220"), into)
        wash(F, Wp, glass, 1.0, seed=41, edge=0.1, grad=0.08)
        with clip(F, Wp):
            # the lamps of the tunnel passing on each beat, the wall's ribs between them
            k0 = math.floor((t - BEAT0) / BEAT_S)
            for k in range(k0 - 1, k0 + 2):
                tb = BEAT0 + k * BEAT_S
                x = 1700.0 - (t - tb) * 5200.0
                if -400.0 < x < 2200.0 and tb >= 137.6:
                    glow(F, x, 330.0, 260.0, hexc("#FFD9A0"), 0.55)
                    line(F, A((x - 70, 330), (x + 70, 330)), 12.0, hexc("#FFF2D0"), 0.95, seed=k, wob=0.0, twice=0)
            # his reflection in the black glass (or, for two beats, the child's)
            cw = bump(t, CHILD_FACE[0] - 0.15, CHILD_FACE[0] + 0.1, CHILD_FACE[1] - 0.1, CHILD_FACE[1] + 0.15)
            with alpha_layer(F, 0.42 * into):
                if cw < 0.999:
                    P = alive(STAND.but(yaw=-0.1, hp=0.05, mouth=0.0, eye=0.8), t, SB, 0.4)
                    with alpha_layer(F, 1.0 - cw):
                        figure(F, 960.0, 560.0 + 0.92 * 1500.0, 1500.0, P, STUDENT, seed=SB)
                if cw > 0.001:
                    P = STAND.but(yaw=-0.05, joy=0.6, mouth=0.6, hat=1.0)
                    with alpha_layer(F, cw):
                        hc = 1500.0 * build_of(STUDENT).R / build_of(CHILD).R
                        figure(F, 960.0, 560.0 + 0.9 * hc, hc, P, CHILD, seed=3)
        loop(F, Wp, 3.0, seed=42)
        # the lamps' light sweeping over the carriage wall on each beat
        _k, f = divmod((t - BEAT0) / BEAT_S, 1.0)
        sweep = math.exp(-f / 0.12) if t > 137.6 else 0.0
        glow(F, 1700.0 - 1500.0 * f, 520.0, 700.0, hexc("#FFD9A0"), 0.16 * sweep)


SHOTS = ((127.527, station), (T1, window_ride), (137.29, tunnel))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
