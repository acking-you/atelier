"""Part 1a, the village morning (0 to 36.21).

    0.00   the dawn page: the picture washes in, the title in the sky, the camera tilts down
    9.75   the ridge, side on, tracking right: the boy runs after a dragonfly, the dog bounding;
           he leaps the ditch (14.19 to 14.75), slows (16.42), stops where the ridge meets the road
   18.48   departure 1 (LRC 14): from behind and low, he sets off down the ridge path into the
           shining fields; the dog trots after him
   24.73   noon on the hill (LRC 15): he runs across the hilltop paying out his kite, it climbs
   29.13   close (LRC 16): on his back in the grass, the string round a finger, eyes shut; cloud
           shadows slide over him; the dog comes and lies down beside him
   33.24   over his shoulder (LRC 17): the road out of the valley, a bus raising dust far off; he
           goes quiet; the dog nudges his hand
"""
from __future__ import annotations

import math

import numpy as np

from bc.book import vista as v
from bc.book import world as w
from bc.book.act import Persp, alive, breathe_hard, bump, hand_at, body_pt, leap, lie_back, persp_walk, sit_ground
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.cast import BOY
from bc.book.core import A, blob, clamp, ease, ease_io, hexc, lerp, mix, rnd, seg, shade, smooth, spline, vn
from bc.book.dog import dog, dog_back, dog_gait, dog_lie, dog_mix, dog_sit, dog_stand
from bc.book.figure import HALF_PI, STAND, build_of, figure, mixp
from bc.book.gait import BEAT_S, gait, speed_keys
from bc.book.pencil import glow, line, shadow, wash
from bc.book.props import held_hat
from bc.story import SEED

from . import _village as vil

SPAN = (0.0, 36.21)
CUTS = (9.7494, 18.48, 24.73, 29.13, 33.24)

SB, SD = SEED["boy"], SEED["dog"]
RUN_CAD = 2.0 / BEAT_S


def _softplus(u: float, k: float) -> float:
    return u if u / k > 30 else k * math.log1p(math.exp(u / k))


def _solve_t(f, target: float, a: float, b: float) -> float:
    """The time in [a, b] where the rising function f reaches target."""
    for _ in range(50):
        m = 0.5 * (a + b)
        if f(m) < target:
            a = m
        else:
            b = m
    return 0.5 * (a + b)


# ---------------------------------------------------------------------------------------------
# 0.00 the dawn page
# ---------------------------------------------------------------------------------------------
HZ0 = 600.0


def dawn(F) -> None:
    t = F.t
    F.mood = MOODS["dawn"]
    F.post.page_fade = 1.0 - ease(seg(t, 0.0, 1.3))
    F.post.blank = 1.0 - ease(seg(t, 0.6, 3.2))
    e = ease_io(seg(t, 4.4, 9.7494), 2.6)
    F.cam = Cam(960.0, 540.0 + 110.0 * (1.0 - e), 1.0).tilt(780.0 * (1.0 - e))
    with F.layer(0.0):
        w.sky(F, y0=-950.0, y1=HZ0 + 10.0, world=True)
        sy = HZ0 - 8.0 - 40.0 * seg(t, 0.0, 9.75)
        vil.sun_glow(F, 1390.0, sy, 30.0, a=0.95)
        for i, (cx, cy, s) in enumerate(((330, -560, 150), (1100, -690, 120), (1620, -420, 170), (700, -250, 130),
                                          (1480, -80, 110), (250, 120, 90), (980, 260, 70))):
            vil.dawn_cloud(F, cx + 4.0 * t, cy, s, seed=31 + i * 7)
        if t < 9.0:
            w.birds(F, -150.0 + 150.0 * t, -330.0 + 12.0 * math.sin(t), n=4, s=1.1, a=0.7, seed=4)
    vil.valley(F, HZ0, seed=3, haze=0.8, roofs=0.0, far_to=HZ0 + 170.0)
    with F.layer(0.7):
        vil.rice_band(F, HZ0 + 150.0, HZ0 + 250.0, seed=12, water=0.45)
        w.mist(F, HZ0 + 160.0, 70.0, a=0.45, seed=9, drift=6.0)
    with F.layer(1.0):
        vil.rice_band(F, 860.0, 1060.0, seed=14, rows=2, water=0.4)


# ---------------------------------------------------------------------------------------------
# 9.75 the ridge run
# ---------------------------------------------------------------------------------------------
YB = 800.0
BH, DS = 262.0, 112.0
RUN = speed_keys([(9.7494, 470.0), (16.42, 470.0), (17.5, 0.0)])
RUN_X0 = -330.0
LEAP = (14.1939, 14.7494)
DITCH_X = RUN_X0 + RUN(0.5 * (LEAP[0] + LEAP[1])) + 10.0
DOG_RUN = speed_keys([(9.7494, 470.0), (16.75, 470.0), (17.9, 0.0)])
DOG_X0 = RUN_X0 - 300.0
DOG_LEAP_T = _solve_t(lambda u: DOG_X0 + DOG_RUN(u), DITCH_X - 40.0, 9.75, 17.0)
STOP_X = RUN_X0 + RUN(18.0)
JUNCTION_X = STOP_X + 330.0


def _road_from(F, x0: float, y0: float, y1: float, seed: int) -> None:
    l, t, r, b = F.view(60)
    if r < x0:
        return
    xs = np.linspace(max(l, x0), r, 30)
    top = np.stack([xs, y0 + 3 * (vn(xs / 80.0, seed) - 0.5)], 1)
    P = np.vstack([top, [[r, y1], [max(l, x0) - 40.0, y1]]])
    col = hexc("#D6C29B")
    wash(F, P, col, 1.0, seed=seed, edge=0.12, grad=0.05, light=(0, -1), tex=0.9)
    line(F, top, 1.5, mix(F.mood.ink, col, 0.35), 0.55, seed=seed, boil=0.3)


def ridge_run(F) -> None:
    t = F.t
    F.mood = MOODS["morning"]
    bx = RUN_X0 + RUN(t)
    F.cam = Cam(960.0 + _softplus(bx - 840.0, 170.0), 540.0, 1.0)
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1520.0, 250.0, 34.0)
        w.clouds(F, (180.0, 860.0, 1600.0), 300.0, 78.0, seed=4, drift=5.0)
    vil.valley(F, 612.0, seed=7, roofs=1.0, roofs_x=2600.0, far_to=700.0)
    with F.layer(0.75):
        vil.rice_band(F, 690.0, 796.0, seed=11, rows=3)
    with F.layer(1.0):
        vil.ridge_path(F, YB + 8.0, -3000.0, JUNCTION_X + 40.0, gaps=((DITCH_X, 44.0),), seed=5)
        _road_from(F, JUNCTION_X - 60.0, YB - 14.0, YB + 46.0, seed=8)
        p0 = w.pole(F, JUNCTION_X + 520.0, YB - 10.0, 420.0, seed=6)
        w.wires(F, [p0, (JUNCTION_X + 2400.0, p0[1] + 10.0)], a=0.45)
        # the dragonfly he chases: just ahead of him, then away along the road
        away = ease(seg(t, 16.2, 18.4))
        fx = bx + 210.0 + 50.0 * math.sin(t * 1.3) + 900.0 * away
        fy = YB - 245.0 + 36.0 * math.sin(t * 2.2) - 160.0 * away
        w.dragonfly(F, fx, fy, 1.3, a=1.0 - 0.6 * away, seed=3)
        # the boy
        run = 1.0 - 0.75 * seg(t, 16.42, 17.5)
        g = gait(t, RUN_X0, RUN, BOY, BH, yaw=HALF_PI, run=run, cadence=RUN_CAD)
        P = g.pose.but(joy=0.9, mopen=0.45, mouth=0.6)
        reach = bump(t, 11.5, 11.9, 13.0, 13.5)
        if reach > 0:
            P = P.but(rh=tuple(lerp(a_, b_, reach) for a_, b_ in zip(P["rh"], (0.52, 0.55, 0.16))))
        dy, P = leap(t, LEAP[0], LEAP[1], BOY, BH, P, height=0.2)
        if t > 17.2:
            k = smooth(seg(t, 17.2, 17.8))
            P = mixp(P, alive(breathe_hard(P, t, 0.7 * (1.0 - seg(t, 17.8, 18.5))), t, SB, 0.6), k)
            P = P.but(hy=P["hy"] - 0.35 * k, hp=P["hp"] - 0.25 * k, mopen=0.3)
        shadow(F, g.x, YB + 2.0, BH * 0.2 * (1.0 + dy / BH), BH * 0.028, 0.2)
        figure(F, g.x, YB + dy, BH, P, BOY, seed=SB)
        # the dog, bounding beside him on the near side
        dg = dog_gait(t, DOG_X0, DOG_RUN, DS, 1, run=1.0 - 0.8 * seg(t, 16.75, 17.9))
        ddy = -0.42 * DS * 4.0 * seg(t, DOG_LEAP_T, DOG_LEAP_T + 0.5) * (1.0 - seg(t, DOG_LEAP_T, DOG_LEAP_T + 0.5))
        DP = dg.pose
        if t > 17.9:
            DP = dog_mix(DP, dog_sit(head=0.3, wag=0.7), smooth(seg(t, 17.9, 18.4)))
        shadow(F, dg.x, YB + 16.0, DS * 0.6, DS * 0.06, 0.18)
        dog(F, dg.x, YB + 14.0 + ddy, DS, DP, 1, seed=SD, shadow_a=0.0)
    with F.layer(1.28):
        vil.rice_band(F, 846.0, 1040.0, seed=13, rows=2, water=0.35)
    with F.layer(1.6):
        l, tt, r, b = F.view(0)
        for j in range(int(l // 700) - 1, int(r // 700) + 2):
            x = j * 700.0 + 300.0 * rnd(j, 5)
            w.grass(F, 990.0, x, x + 120.0, h=150.0, gap=16.0, col=shade(F.mood.near, -0.25), seed=j, a=0.85)


# ---------------------------------------------------------------------------------------------
# 18.48 departure 1: down the ridge path, from behind
# ---------------------------------------------------------------------------------------------
PR1 = Persp(horizon=458.0, cam_h=0.55, f=1350.0)
WALK1 = speed_keys([(19.55, 0.0), (20.25, 1.05), (24.73, 1.05)])
DOGW1 = speed_keys([(20.15, 0.0), (20.6, 1.25), (22.2, 1.25), (22.9, 1.05), (24.73, 1.05)])


def _keep_field(x: float, z: float) -> bool:
    return abs(x) > 0.55


def depart(F) -> None:
    t = F.t
    u = seg(t, 18.48, 24.73)
    F.mood = MOODS["morning"]
    F.cam = Cam(960.0, 540.0, 1.0).tilt(70.0 * ease_io(u, 2.0))
    hz = PR1.horizon
    w.sky(F, y0=-300.0, y1=hz + 10.0, world=True)
    with F.layer(0.0):
        w.sun(F, 1190.0, 300.0, 34.0)
        w.clouds(F, (260.0, 800.0, 1560.0), 230.0, 70.0, seed=9, drift=4.0)
        w.birds(F, 600.0 + 40.0 * t - 740.0, 250.0, n=3, s=0.8, a=0.6, seed=8)
    with F.layer(0.1):
        w.hills(F, hz - 4.0, 120.0, col=mix(F.mood.far, F.mood.sky1, 0.35), seed=21, freq=1 / 650.0, line_a=0.3)
    with F.layer(0.2):
        w.hills(F, hz + 2.0, 40.0, col=mix(F.mood.far, F.mood.mid, 0.5), seed=22, freq=1 / 300.0, line_a=0.3)
    m = F.mood
    water = mix(mix(vil.WATER, m.sky1, 0.5), m.mid, 0.35)
    v.ground(F, PR1, mix(water, m.sky1, 0.5), mix(m.mid, water, 0.3))
    zs = [2.0 * 1.42 ** k for k in range(14)]
    v.ridges(F, PR1, zs, mix(vil.EARTH, m.mid, 0.35), depth=0.3, seed=4)
    with F.screen():
        for side in (-1.0, 1.0):
            for k in range(1, 7):
                x = side * (0.38 + 5.5 * k)
                Q = np.array([v.pt(F, PR1, x, z) for z in (0.8, 3.0, 12.0, 60.0, 300.0)])
                line(F, Q, 1.4, mix(m.ink, vil.EARTH, 0.4), 0.35, seed=40 + k + int(side * 10), wob=0.2, twice=0)
    v.glints(F, PR1, 1190.0, z0=2.0, z1=150.0, n=110, seed=5, keep=_keep_field)
    v.tufts(F, PR1, 3.4, 40.0, mix(hexc("#6E9A58"), m.mid, 0.35), gap=0.55, hgt=0.2, seed=6, keep=_keep_field,
            a=0.55)
    v.path(F, PR1, 0.36, vil.EARTH, z0=0.6, z1=400.0, seed=11)
    v.tufts(F, PR1, 2.4, 18.0, shade(F.mood.near, -0.2), x0=-0.55, x1=0.55, gap=0.6, hgt=0.08, seed=7,
            keep=lambda x, z: abs(x) > 0.3, a=0.45)
    v.mist_band(F, hz + 6.0, 26.0, mix(m.sky1, (1, 1, 1), 0.5), a=0.6)
    # the boy and the dog
    bxm, bz0 = 0.0, 4.25
    x, y, h, P, z = persp_walk(t, PR1, bxm, bz0, WALK1, BOY, 1.28)
    y += F.cam.ty
    if t < 20.3:
        k = 1.0 - smooth(seg(t, 19.6, 20.2))
        look = 0.45 * math.sin((t - 18.48) * 1.4) * k
        P = alive(P, t, SB, 0.6 * k).but(hy=P["hy"] + look, hp=P["hp"] - 0.15 * k)
    dz0 = 4.05
    dz = dz0 + DOGW1(t)
    dxm = lerp(0.42, 0.3, seg(t, 20.2, 23.0))
    trot = clamp(DOGW1.v(t) / 1.0)
    order = sorted([(z, "boy"), (dz, "dog")], reverse=True)
    with F.screen():
        for _z, who in order:
            if who == "boy":
                figure(F, x, y, h, P, BOY, seed=SB, shadow_a=0.16)
            else:
                p = v.pt(F, PR1, dxm, dz)
                if trot < 0.05 and t < 20.2:
                    _dog_sitting_back(F, p[0], p[1], 0.52 * PR1.scale(dz), t)
                else:
                    dog_back(F, p[0], p[1], 0.52 * PR1.scale(dz), t, trot=trot, seed=SD)
        w.dragonfly(F, 760.0 + 120.0 * math.sin(t * 0.9), 560.0 + 30.0 * math.sin(t * 1.7) + F.cam.ty, 0.9, seed=5)


def _dog_sitting_back(F, x, y, s, t) -> None:
    """The dog sitting, seen from behind: it is dog_back standing, lower."""
    dog_back(F, x, y + 0.18 * s, s * 0.86, t, trot=0.0, seed=SD)


# ---------------------------------------------------------------------------------------------
# 24.73 the kite on the hill
# ---------------------------------------------------------------------------------------------
KH = 215.0
KRUN = speed_keys([(24.73, 330.0), (28.5, 330.0), (29.2, 180.0)])
KX0 = 260.0
KDOG = speed_keys([(24.73, 330.0), (28.5, 330.0), (29.2, 180.0)])


def _hill_y(x: float) -> float:
    return 770.0 + 0.000045 * (x - 1100.0) ** 2


def kite_hill(F) -> None:
    t = F.t
    F.mood = MOODS["noon"]
    bx = KX0 + KRUN(t)
    F.cam = Cam(900.0 + 0.35 * (bx - 900.0), 520.0, 0.94)
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1660.0, 230.0, 30.0)
        w.clouds(F, (380.0, 1180.0), 330.0, 150.0, seed=15, drift=3.0)
        w.clouds(F, (300.0, 1240.0), 470.0, 230.0, seed=14, drift=3.0)
        w.clouds(F, (820.0, 1750.0), 520.0, 110.0, seed=16, drift=3.0)
    with F.layer(0.12):
        w.hills(F, 690.0, 110.0, col=mix(F.mood.far, F.mood.sky1, 0.3), seed=31, freq=1 / 600.0, line_a=0.3)
    with F.layer(0.3):
        w.hills(F, 720.0, 50.0, col=mix(F.mood.far, F.mood.mid, 0.5), seed=32, freq=1 / 300.0, line_a=0.3)
        w.paddies(F, 735.0, 820.0, rows=3, seed=33)
    with F.layer(1.0):
        l, tt, r, b = F.view(80)
        xs = np.linspace(l, r, 60)
        top = np.stack([xs, [_hill_y(x) for x in xs]], 1)
        hill = np.vstack([top, [[r, b + 300], [l, b + 300]]])
        wash(F, hill, F.mood.near, 1.0, seed=41, edge=0.15, grad=0.06, light=(0, -1), tex=0.8)
        line(F, top, 1.7, mix(F.mood.ink, F.mood.near, 0.3), 0.6, seed=41, boil=0.3)
        for j in range(int(l // 90), int(r // 90) + 1):
            x = j * 90.0 + 50 * rnd(j, 3)
            w.grass(F, _hill_y(x) + 6.0, x, x + 60.0, h=22.0, gap=12.0, seed=j, a=0.6)
        # the boy, the kite trailing behind him on its string and climbing
        g = gait(t, KX0, KRUN, BOY, KH, yaw=HALF_PI, run=1.0, cadence=RUN_CAD)
        gy = _hill_y(g.x)
        P = g.pose.but(joy=1.0, mopen=0.5, rh=(-0.25, 0.62, 0.22), hy=-0.25)
        e = ease_io(seg(t, 24.8, 28.8), 2.0)
        kx = bx - 160.0 - 420.0 * e + 30.0 * math.sin(t * 1.1)
        ky = gy - 300.0 - 330.0 * e + 20.0 * math.sin(t * 1.7)
        dg = dog_gait(t, KX0 - 250.0, KDOG, 92.0, 1, run=1.0)
        dog(F, dg.x, _hill_y(dg.x) - 4.0, 92.0, dg.pose, 1, seed=SD, shadow_a=0.15)
        J = figure(F, g.x, gy, KH, P, BOY, seed=SB, shadow_a=0.18)
        hx, hy = J["handr"]
        w.kite(F, kx, ky, 1.1, hx, hy, seed=7)


# ---------------------------------------------------------------------------------------------
# 29.13 lying in the grass
# ---------------------------------------------------------------------------------------------
LH = 540.0
LX, LY = 980.0, 772.0
LDOG = speed_keys([(29.8, 0.0), (30.1, 230.0), (30.85, 230.0), (31.25, 0.0)])
LDOG_X0 = 1290.0 + LDOG(32.0)


def grass_lie(F) -> None:
    t = F.t
    u = seg(t, 29.13, 33.24)
    F.mood = mix_mood(MOODS["noon"], MOODS["morning"], 0.3)
    F.cam = Cam.at(960.0, 600.0, 1.0 + 0.06 * ease_io(u, 2.0))
    w.sky(F)
    with F.layer(0.0):
        w.clouds(F, (200.0, 900.0, 1500.0), 320.0, 120.0, seed=18, drift=9.0)
    with F.layer(0.15):
        w.hills(F, 640.0, 60.0, col=mix(F.mood.far, F.mood.sky1, 0.35), seed=51, freq=1 / 500.0, line_a=0.3)
    with F.layer(0.6):
        w.hills(F, 690.0, 30.0, col=mix(F.mood.mid, F.mood.near, 0.5), seed=52, freq=1 / 260.0, line_a=0.35)
        w.grass(F, 700.0, -200.0, 2200.0, h=18.0, gap=16.0, seed=53, a=0.4)
    with F.layer(1.0):
        w.ground(F, LY - 6.0, seed=54)
        w.grass(F, LY - 4.0, -200.0, 2200.0, h=30.0, gap=13.0, seed=55, a=0.55, wind=1.4)
        # cloud shadows sliding over the hill and over him
        for i in range(3):
            sx = -700.0 + ((t - 29.13) * 95.0 + i * 1150.0) % 3300.0
            shadow(F, sx, LY + 30.0, 520.0, 120.0, 0.22, col=mix(F.mood.shade, F.mood.near, 0.3))
        held_hat(F, LX - 0.62 * LH, LY - 10.0, build_of(BOY).R * LH, yaw=0.5, pitch=0.25, seed=SB * 101 + 180)
        P = lie_back(BOY, reach=0.88).but(eye=0.0, joy=0.55, mouth=0.6)
        P = alive(P, t, SB, 0.45, blinks=False)
        J = figure(F, LX, LY, LH, P, BOY, seed=SB, shadow_a=0.12)
        hx, hy = J["handr"]
        w.kite(F, 1560.0 + 24.0 * math.sin(t * 0.8), 250.0 + 16.0 * math.sin(t * 1.3), 0.6, hx, hy, seed=7)
        # the dog comes in and flops down beside him
        dg = dog_gait(t, LDOG_X0, LDOG, 150.0, -1, run=0.0)
        DP = dg.pose
        k = smooth(seg(t, 31.2, 31.9))
        if k > 0:
            DP = dog_mix(DP, dog_lie(head=-0.15 - 0.2 * smooth(seg(t, 32.3, 33.0)), wag=0.25), k)
        dog(F, dg.x, LY + 22.0, 150.0, DP, -1, seed=SD, shadow_a=0.16)
    with F.layer(1.35):
        w.grass(F, 1000.0, -400.0, 2600.0, h=110.0, gap=22.0, col=shade(F.mood.near, -0.25), seed=56, a=0.8, wind=1.6)


# ---------------------------------------------------------------------------------------------
# 33.24 the road out of the valley, over his shoulder
# ---------------------------------------------------------------------------------------------
SX, SY, SH = 600.0, 938.0, 590.0
SYAW = 2.45


def _road_poly(F, u0: float = 0.0, u1: float = 1.0):
    """The village road winding away up the valley: its centre line from near (bottom right) to the
    pass in the far hills, with its width at each point (world units of layer 0.35)."""
    C = spline(np.array([[1560.0, 1010.0], [1420.0, 800.0], [1330.0, 660.0], [1365.0, 560.0], [1318.0, 492.0],
                         [1335.0, 462.0]]), 60)
    wd = 4.0 + 190.0 * np.clip((C[:, 1] - 455.0) / (1010.0 - 455.0), 0.0, 1.0) ** 1.15
    i0, i1 = int(u0 * (len(C) - 1)), int(u1 * (len(C) - 1))
    return C[i0:i1 + 1], wd[i0:i1 + 1]


def road_look(F) -> None:
    t = F.t
    u = seg(t, 33.24, 36.21)
    F.mood = mix_mood(MOODS["noon"], MOODS["golden"], 0.25)
    F.cam = Cam.at(960.0, 560.0, 1.0 + 0.04 * ease_io(u, 2.0))
    w.sky(F)
    m = F.mood
    with F.layer(0.0):
        w.clouds(F, (400.0, 1300.0), 250.0, 90.0, seed=19, drift=6.0)
    with F.layer(0.08):
        w.hills(F, 450.0, 120.0, col=mix(m.far, m.sky1, 0.3), seed=61, freq=1 / 600.0, line_a=0.3)
    with F.layer(0.2):
        w.hills(F, 470.0, 50.0, col=mix(m.far, m.mid, 0.4), seed=62, freq=1 / 300.0, line_a=0.3)
    with F.layer(0.35):
        w.paddies(F, 470.0, 1000.0, rows=7, seed=63)
        vil.far_village(F, 820.0, 610.0, seed=64, n=7)
        C, wd = _road_poly(F)
        nrm = np.gradient(C, axis=0)
        nrm = np.stack([-nrm[:, 1], nrm[:, 0]], 1) / (np.hypot(nrm[:, 0], nrm[:, 1])[:, None] + 1e-9)
        Pr = np.vstack([C + nrm * wd[:, None] * 0.5, (C - nrm * wd[:, None] * 0.5)[::-1]])
        wash(F, Pr, hexc("#DCCBA6"), 1.0, seed=65, edge=0.15, grad=0.04, tex=0.8)
        line(F, C + nrm * wd[:, None] * 0.5, 1.2, mix(m.ink, hexc("#DCCBA6"), 0.4), 0.5, seed=66, twice=0)
        line(F, C - nrm * wd[:, None] * 0.5, 1.2, mix(m.ink, hexc("#DCCBA6"), 0.4), 0.5, seed=67, twice=0)
        # the long-distance bus, tiny, going away with its dust
        k = 0.42 + 0.3 * u
        i = int(k * (len(C) - 1))
        bxp, byp = C[i]
        s = wd[i] / 150.0
        for j in range(7):
            q = C[max(0, i - 3 - j * 2)]
            wash(F, blob(q[0], q[1] - 6 * s, (14 + 6 * j) * s * 2.2, (8 + 4 * j) * s * 2.2, 70 + j, 0.2),
                 hexc("#E8DDC6"), 0.5 * (1 - j / 7), seed=70 + j, edge=0.0, tex=0.3)
        wash(F, np.array([[bxp - 28 * s, byp], [bxp - 28 * s, byp - 22 * s], [bxp + 28 * s, byp - 22 * s],
                          [bxp + 28 * s, byp]]), hexc("#E6E0D0"), 1.0, seed=72, edge=0.2)
        line(F, np.array([[bxp - 26 * s, byp - 12 * s], [bxp + 26 * s, byp - 12 * s]]), 2.0 * s, hexc("#5C8F7A"),
             0.9, seed=73, twice=0)
    with F.layer(1.0):
        l, tt, r, b = F.view(80)
        xs = np.linspace(l, r, 40)
        top = np.stack([xs, 840.0 + 40.0 * np.sin(xs / 700.0)], 1)
        wash(F, np.vstack([top, [[r, b + 200], [l, b + 200]]]), m.near, 1.0, seed=74, edge=0.15, grad=0.06,
             light=(0, -1), tex=0.8)
        line(F, top, 1.7, mix(m.ink, m.near, 0.3), 0.55, seed=74, boil=0.3)
        w.grass(F, 846.0, l, r, h=34.0, gap=14.0, seed=75, a=0.6, wind=1.2)
        # the boy sitting, from behind his right shoulder; the dog sitting at his right
        P = sit_ground(BOY, knees=0.62, hands="knees").but(yaw=SYAW)
        tgt = body_pt(SX + 175.0, SY - 6.0, SX, SY, SH, SYAW, depth=0.12)
        P["rh"] = hand_at(BOY, P, "r", tgt)
        quiet = smooth(seg(t, 34.3, 35.2))
        turn_ = smooth(seg(t, 35.0, 35.8))
        P = alive(P, t, SB, 0.5).but(mouth=lerp(0.2, -0.1, quiet), hp=0.2 * quiet - 0.1, hy=-0.55 * turn_,
                                     brow=0.3 * quiet)
        nudge = bump(t, 34.6, 35.0, 35.6, 36.1)
        DP = dog_sit(head=0.25 - 0.55 * nudge, nod=0.6 * nudge, wag=0.4 + 0.4 * nudge)
        dog(F, SX + 370.0, SY + 14.0, 205.0, DP, -1, seed=SD, shadow_a=0.15)
        figure(F, SX, SY, SH, P, BOY, seed=SB, shadow_a=0.15)


SHOTS = ((0.0, dawn), (9.7494, ridge_run), (18.48, depart), (24.73, kite_hill), (29.13, grass_lie),
         (33.24, road_look))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
