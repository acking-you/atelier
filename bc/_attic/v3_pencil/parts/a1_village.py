"""Part 1b, the village: New Year, the parting, the seasons, the growing walk (36.21 to 71.45).

   36.21  departure 2 (LRC 19): New Year's Eve; close on the lit window, the family at the table;
          the boy jumps up with a sparkler and goes
   38.64  the yard: he runs out of the door and draws circles of light; Dad comes out after him
   42.27  fireworks (LRC 20): on Dad's shoulders, Mom and Grandma in the doorway; a bloom on each
          measured hit, its colour on them
   46.45  the last sparks and the smoke (LRC 21); through them to a grey winter dawn on the road:
          red paper on the frost, Mom and Dad with their bags, the bus pulls in, Mom hugs him
   50.97  the bus goes (LRC 22); he runs after it, the dog with him; he stumbles, stops; Grandma's
          hand on his shoulder; he wipes his eyes
   54.19  the camphor tree at the village entrance, a season every two bars, each turned in like
          a page: summer, autumn, winter, spring
   63.08  the growing walk: he walks the road with his bedroll and basin, older each time a pole
          passes in front of him; Grandma waves at the gate; the dog stops at the edge of the
          village; the minibus waits
   69.75  the minibus drives off right into the morning haze, small
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from bc.book import world as w
from bc.book.act import alive, body_pt, bump, hand_at, kneel, sit, slump, turn, wave_arm
from bc.book.canvas import Cam, MOODS, Mood, mix_mood
from bc.book.cast import BOY, DAD, GRANDMA, MOM, him
from bc.book.compose import clip, keep, page_turn, wipe_x
from bc.book.core import A, W, blob, clamp, ease, ease_io, ellipse, hexc, lerp, mix, rnd, seg, shade, smooth
from bc.book.dog import dog, dog_gait, dog_lie, dog_mix, dog_sit, dog_stand
from bc.book.figure import HALF_PI, STAND, build_of, figure, mixp, solve, _View
from bc.book.gait import BEAT_S, gait, speed_keys
from bc.book.pencil import dot, glow, line, loop, shadow, wash
from bc.book.props import bag, basin, sparkler
from bc.story import SEED

from . import _village as vil

SPAN = (36.21, 71.45)
CUTS = (38.6383, 42.27, 46.45, 50.97, 54.1939, 56.4161, 58.6383, 60.8606, 63.0828, 69.7494)

SB, SD, SG, SM, SDA = SEED["boy"], SEED["dog"], SEED["grandma"], SEED["mom"], SEED["dad"]
RUN_CAD = 2.0 / BEAT_S

# the boy in winter: a padded red jacket and long trousers, no hat
BOY_W = replace(BOY, name="boyw", hat=None, top=hexc("#B9483E"), sleeve=1.0, shorts=False,
                bottom=hexc("#3F4B6E"), socks=None, width=1.12)
MOM_W = replace(MOM, top=hexc("#8E5A63"), width=0.98)
DAD_W = replace(DAD, top=hexc("#4E5866"), width=1.08)


def _tinted(m: Mood, col, k: float) -> Mood:
    """The mood with its figures lit by a coloured light of strength k."""
    if k <= 0.001:
        return m
    return replace(m, tint=mix(m.tint, mix(col, (1.0, 1.0, 1.0), 0.25), clamp(k)))


def _onsets(F, t0: float, t1: float, s: float = 0.44):
    return [float(x) for x, st in F.tl.onsets_between(t0, t1, s)]


# ---------------------------------------------------------------------------------------------
# 36.21 the window on New Year's Eve
# ---------------------------------------------------------------------------------------------
WIN = (560.0, 300.0, 1360.0, 800.0)          # the window's opening, world units of the close shot


def _interior(F, t: float) -> None:
    """The room through the window: a warm wall, the round table, the four of them eating."""
    l, tp, r, b = WIN
    wash(F, A((l - 40, tp - 40), (r + 40, tp - 40), (r + 40, b + 40), (l - 40, b + 40)), hexc("#E9C890"), 1.0,
         seed=3, edge=0.0, grad=0.1, light=(0.2, -1.0), inset=0, tex=0.7)
    glow(F, 960.0, 360.0, 520.0, hexc("#FFD99A"), 0.55)
    # a calendar-red paper cut on the wall (a shape, no characters)
    wash(F, A((1180, 360), (1250, 360), (1250, 450), (1180, 450)), hexc("#C8463C"), 0.9, seed=4, edge=0.2)
    ty = 700.0
    hb = 270.0
    up = smooth(seg(t, 37.25, 37.75))
    go = speed_keys([(37.75, 0.0), (38.1, 320.0), (39.0, 320.0)])
    # the family at the table (Grandma left, Dad and Mom behind, the boy right)
    sitters = ((700.0, GRANDMA, 0.5, SG, 340.0), (880.0, DAD_W, 0.0, SDA, 380.0), (1040.0, MOM_W, -0.2, SM, 360.0))
    for x, lk, yaw, sd, h in sitters:
        P = alive(sit(lk, hands="lap").but(yaw=yaw, joy=0.6, mouth=0.5), t, sd, 0.8)
        if lk is GRANDMA or lk is MOM_W:
            P = P.but(hy=P["hy"] + 0.5 * up * (1 if lk is GRANDMA else -0.3))
        figure(F, x, ty + 40.0, h, P, lk, seed=sd)
    bx = 1200.0 + go(t)
    if t < 37.75:
        P = mixp(sit(BOY_W, hands="lap").but(yaw=-0.9), STAND.but(yaw=-0.9, lean=0.05), up)
        P = alive(P, t, SB, 0.8).but(joy=0.9, mopen=0.4 * up, rh=(0.25, 0.55 * up - 0.5 * (1 - up), 0.25))
        J = figure(F, bx, ty + 40.0, hb, P, BOY_W, seed=SB)
        if up > 0.2:
            sparkler(F, *J["handr"], 70.0, ang=-1.3, a=up, seed=5)
    else:
        g = gait(t, 1200.0, go, BOY_W, hb, yaw=HALF_PI, run=1.0, cadence=RUN_CAD)
        J = figure(F, g.x, ty + 40.0, hb, g.pose.but(joy=1.0, mopen=0.5, rh=(0.3, 0.5, 0.2)), BOY_W, seed=SB)
        sparkler(F, *J["handr"], 70.0, ang=-1.3, seed=5)
    # the table in front of them, the hotpot steaming on it
    wash(F, A((560, ty), (1360, ty), (1330, ty + 40), (590, ty + 40)), hexc("#8A5A3E"), 1.0, seed=6, edge=0.2)
    loop(F, A((560, ty), (1360, ty), (1330, ty + 40), (590, ty + 40)), 1.8, seed=6)
    pot = A((880, ty), (870, ty - 60), (1050, ty - 60), (1040, ty))
    wash(F, pot, hexc("#B8B0A4"), 1.0, seed=7, edge=0.2, grad=0.12)
    loop(F, pot, 1.6, seed=7)
    for k in range(4):
        u = (t * 0.35 + k / 4) % 1.0
        wash(F, blob(960 + 30 * math.sin(t + k * 2 + u * 4), ty - 80 - 160 * u, 20 + 30 * u, 16 + 20 * u, k, 0.2),
             hexc("#FFF6EA"), 0.5 * (1 - u), seed=k, edge=0.0, tex=0.2)
    for x in (640, 760, 1150, 1260):
        wash(F, A((x - 30, ty - 4), (x + 30, ty - 4), (x + 22, ty - 22), (x - 22, ty - 22)), hexc("#F2EEE6"), 1.0,
             seed=x, edge=0.1)


def window_eve(F) -> None:
    t = F.t
    F.mood = MOODS["newyear"]
    F.cam = Cam(960.0, 540.0, 1.0 + 0.025 * seg(t, 36.21, 38.64))
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wall = A((l, tp), (r, tp), (r, b), (l, b))
        wash(F, wall, hexc("#5A5266"), 1.0, seed=11, edge=0.0, grad=0.08, inset=0, tex=0.9)
        for i in range(9):
            yy = 140 + i * 110
            line(F, A((l, yy), (r, yy + 4)), 1.2, a=0.18, seed=40 + i, twice=0)
        Wn = A(WIN[:2], (WIN[2], WIN[1]), WIN[2:], (WIN[0], WIN[3]))
        with clip(F, Wn):
            _interior(F, t)
        # the window frame and its bars
        loop(F, Wn, 3.0, seed=12)
        for x in (WIN[0] + (WIN[2] - WIN[0]) / 3, WIN[0] + 2 * (WIN[2] - WIN[0]) / 3):
            line(F, A((x, WIN[1]), (x, WIN[3])), 5.0, hexc("#3A2E36"), 0.9, seed=int(x), twice=0)
        glow(F, 960.0, 560.0, 900.0, hexc("#FFB45E"), 0.18)
        # a red lantern at the eave, swinging
        sw = 6.0 * math.sin(t * 1.4)
        line(F, A((300, 140), (300 + sw, 210)), 1.2, seed=13, twice=0)
        Lp = ellipse(300 + sw, 270, 64, 76, 30)
        glow(F, 300 + sw, 270, 260, hexc("#FF7A4A"), 0.5)
        wash(F, Lp, hexc("#D9473A"), 1.0, seed=14, edge=0.25)
        loop(F, Lp, 1.8, seed=14)
        for k in (-1, 0, 1):
            line(F, A((300 + sw + k * 30, 200), (300 + sw + k * 34, 340)), 1.0, hexc("#8E2A24"), 0.6, seed=15 + k,
                 twice=0)


# ---------------------------------------------------------------------------------------------
# 38.64 the yard
# ---------------------------------------------------------------------------------------------
YY = 860.0                                  # the yard's ground
HOUSE = (560.0, 820.0, 700.0, 380.0)        # x, foot y, width, height
BH, AH = 250.0, 420.0
BRUN = speed_keys([(38.64, 380.0), (39.6, 380.0), (40.3, 0.0)])
DWALK = speed_keys([(39.7, 0.0), (40.2, 200.0), (41.6, 200.0), (42.0, 0.0)])


def _house_night(F, t: float, lit: float = 1.0, smoke_a: float = 0.0) -> dict:
    x, y, ww, hh = HOUSE
    return w.house(F, x, y, ww, hh, seed=5, lit=lit, lantern=1.0, strips=True, chimney=0.75, smoke=smoke_a,
                   wall="#D9CDBA", roof="#4E5260", windows=2)


def _night_sky(F, t: float) -> None:
    w.sky(F)
    with F.layer(0.0):
        w.stars(F, 90, seed=6, y1=640.0)
        w.moon(F, 1560.0, 250.0, 26.0)
    with F.layer(0.15):
        w.hills(F, 690.0, 90.0, col=mix(F.mood.far, F.mood.sky1, 0.2), seed=71, freq=1 / 500.0, line_a=0.25)
    with F.layer(0.4):
        vil.far_village(F, 1350.0, 735.0, seed=72, a=0.8, n=8)
        for i in range(6):
            w.window_lit(F, 1170 + i * 70, 712, 1182 + i * 70, 722, 1.0, i, 0.9)


def yard(F) -> None:
    t = F.t
    F.mood = MOODS["newyear"]
    F.cam = Cam(1000.0, 520.0, 1.0)
    _night_sky(F, t)
    with F.layer(1.0):
        w.ground(F, YY - 50.0, col=hexc("#3A3446"), seed=21)
        H_ = _house_night(F, t)
        dx, dy = H_["door"]
        # Mom and Grandma come to the door to watch
        k = smooth(seg(t, 40.6, 41.6))
        if k > 0:
            figure(F, dx - 34.0, HOUSE[1] + 2.0, 360.0, alive(STAND.but(yaw=0.5, joy=0.6), t, SM), MOM_W, seed=SM,
                   a=k)
        # the boy runs out of the door and makes circles of light
        g = gait(t, dx + 20.0, BRUN, BOY_W, BH, yaw=HALF_PI, run=1.0 - 0.6 * seg(t, 39.6, 40.3), cadence=RUN_CAD)
        twirl = smooth(seg(t, 40.1, 40.6))
        ang = (t - 40.1) * 7.5
        P = g.pose.but(joy=1.0, mopen=0.55)
        if twirl > 0:
            Pt = alive(STAND.but(yaw=0.7, joy=1.0, mopen=0.6), t, SB, 0.6)
            Pt["rh"] = (0.45 + 0.12 * math.cos(ang), 0.55 + 0.18 * math.sin(ang), 0.3 + 0.1 * math.cos(ang))
            P = mixp(P.but(rh=(0.3, 0.5, 0.2)), Pt, twirl)
        else:
            P = P.but(rh=(0.3, 0.5, 0.2))
        bx = g.x
        J = figure(F, bx, YY, BH, P, BOY_W, seed=SB, shadow_a=0.2)
        hx, hy = J["handr"]
        if twirl > 0.5:
            # the ring of light the sparkler leaves as he turns it
            V = _View(bx, YY, BH, Pt["yaw"])
            trail = []
            for k2 in range(16):
                a2 = ang - k2 * 0.2
                Pk = Pt.but(rh=(0.45 + 0.12 * math.cos(a2), 0.55 + 0.18 * math.sin(a2), 0.3 + 0.1 * math.cos(a2)))
                wr = V.pt(solve(BOY_W, Pk)["wrr"], Pk["yaw"] + Pk["twist"])
                g2 = -1.2 + 0.5 * math.sin(a2)
                trail.append(wr + np.array([math.cos(g2), math.sin(g2)]) * 60.0)
            trail = np.array(trail)
            for k2 in range(len(trail) - 1):
                line(F, trail[k2:k2 + 2], 3.0, hexc("#FFE6A8"), 0.8 * (1.0 - k2 / 15.0) * twirl, seed=k2, wob=0.0,
                     twice=0, grain=0.0)
        sparkler(F, hx, hy, 60.0, ang=-1.2 + 0.5 * math.sin(ang), seed=5)
        glow(F, hx, hy, 260.0, hexc("#FFC872"), 0.25)
        # Dad walks out after him and squats down to lift him
        dg = gait(t, dx - 10.0, DWALK, DAD_W, AH, yaw=HALF_PI)
        DP = dg.pose.but(joy=0.6, mouth=0.5)
        if t > 41.5:
            DP = mixp(DP, alive(STAND.but(yaw=HALF_PI, lean=0.25, pu=-0.1, joy=0.7), t, SDA, 0.5),
                      smooth(seg(t, 41.5, 42.1)))
        if t > 39.75:
            figure(F, dg.x, YY - 6.0, AH, DP, DAD_W, seed=SDA, shadow_a=0.2)
    with F.layer(1.3):
        l, tp, r, b = F.view(80)
        wash(F, A((l, 1010), (r, 1000), (r, b + 100), (l, b + 100)), hexc("#2C2838"), 1.0, seed=22, edge=0.1)


# ---------------------------------------------------------------------------------------------
# 42.27 the fireworks
# ---------------------------------------------------------------------------------------------
FW_COLS = ("#FF8A5C", "#FFD26A", "#9FD0FF", "#FF7FA8", "#B8F08A", "#FFB45E")


def _fireworks(F, t: float, t0: float, t1: float):
    """Fireworks on the measured hits between t0 and t1; returns the light they throw (colour, k)."""
    flash, col = 0.0, (1.0, 0.8, 0.6)
    for i, ts in enumerate(_onsets(F, t0, t1)):
        c = FW_COLS[i % len(FW_COLS)]
        x = 380.0 + 1100.0 * rnd(i, 31)
        y = 250.0 + 150.0 * rnd(i, 32)
        u = t - ts
        if -0.45 < u < 0:
            k = 1.0 + u / 0.45
            dot(F, x, 760.0 - (760.0 - y) * k, 3.0, hexc("#FFE6B0"), 0.9)
        w.firework(F, x, y, ts, c, r=170.0 + 110.0 * rnd(i, 33), n=26 + int(12 * rnd(i, 34)), seed=i * 7)
        if u >= 0:
            f = math.exp(-u / 0.55)
            if f > flash:
                flash, col = f, hexc(c)
    return col, flash


def fireworks(F) -> None:
    t = F.t
    base = MOODS["newyear"]
    F.cam = Cam(960.0, 540.0, 1.0 + 0.03 * ease_io(seg(t, 42.27, 46.45), 2.0))
    F.mood = base
    w.sky(F)
    with F.layer(0.0):
        w.stars(F, 80, seed=7, y1=600.0)
        col, fl = _fireworks(F, t, 42.27, 46.45)
        w.smoke(F, 1100.0, 330.0, 43.5, a=0.3, seed=3)
    F.mood = _tinted(base, col, 0.6 * fl)
    with F.layer(0.3):
        vil.far_village(F, 1450.0, 820.0, seed=81, a=0.9, n=12)
    with F.layer(0.6):
        H_ = w.house(F, 330.0, 900.0, 640.0, 400.0, seed=5, lit=1.0, lantern=1.0, strips=True, windows=1,
                     wall="#D9CDBA", roof="#4E5260")
        dx, _dy = H_["door"]
        figure(F, dx - 36.0, 902.0, 380.0, alive(STAND.but(yaw=0.7, hp=-0.45, hy=0.4, joy=0.9, mouth=0.6), t, SM),
               MOM_W, seed=SM, shadow_a=0.15)
        figure(F, dx + 48.0, 904.0, 345.0, alive(STAND.but(yaw=0.6, hp=-0.35, hy=0.3, joy=0.8, mouth=0.5,
                                                            lh=(0.3, -0.5, 0.0), rh=(0.3, -0.5, 0.0)), t, SG),
               GRANDMA, seed=SG, shadow_a=0.15)
    with F.layer(1.0):
        w.ground(F, 1000.0, col=hexc("#3A3446"), seed=23)
        # Dad in profile, the boy on his shoulders: both look up at the sky to the right
        x0, y0, hD, hB = 1020.0, 1040.0, 640.0, 290.0
        yaw = HALF_PI
        PD = alive(STAND.but(yaw=yaw, hp=-0.45, joy=0.7, mouth=0.45), t, SDA, 0.5)
        JD = solve(DAD_W, PD)
        sway = 0.03 * math.sin(t * 2.1)
        wonder = 0.75 + 0.25 * math.sin(t * 1.3)
        hits = _onsets(F, 42.27, 46.45)
        point = max([bump(t, ts - 0.1, ts + 0.15, ts + 0.6, ts + 1.1) for ts in hits[1:3]] + [0.0])
        PB = STAND.but(yaw=yaw, lean=-0.05 + sway, lf=(0.3, 0.4, 0.3), rf=(0.3, 0.4, 0.3), la=0.6, ra=0.6,
                       hp=-0.7, joy=0.2, mopen=0.65 * wonder, eye=1.2)
        PB["rh"] = (0.35 + 0.25 * point, 0.3 + 0.55 * point, 0.25)
        JB = solve(BOY_W, PB)
        kB = hB / hD
        seat = JD["neck"] + np.array([-0.05, 0.015, 0.0])
        VD = _View(x0, y0, hD, yaw)
        seat_w = VD.pt(seat, yaw + PD["twist"])
        pel = _View(0.0, 0.0, hB, yaw).pt(JB["pel"])
        bx, by = seat_w[0] - pel[0], seat_w[1] - pel[1]
        # his far hand on Dad's head; Dad holds his shins against his chest
        head_d = JD["head"] + np.array([-0.01, 0.6 * build_of(DAD_W).R, 0.0])
        PB["lh"] = hand_at(BOY_W, PB, "l", JB["pel"] + (head_d - seat) / kB, JB)
        for k in "lr":
            shin = seat + (JB["ank" + k] + (JB["knee" + k] - JB["ank" + k]) * 0.4 - JB["pel"]) * kB
            PD[k + "h"] = hand_at(DAD_W, PD, k, shin, JD)
        figure(F, bx, by, hB, PB, BOY_W, seed=SB, parts=("leg_l", "arm_l"))
        figure(F, x0, y0, hD, PD, DAD_W, seed=SDA, skip=("head", "arm_r"), shadow_a=0.2)
        figure(F, bx, by, hB, PB, BOY_W, seed=SB, parts=("torso", "neck", "head"))
        figure(F, x0, y0, hD, PD, DAD_W, seed=SDA, parts=("head",))
        figure(F, bx, by, hB, PB, BOY_W, seed=SB, parts=("leg_r",))
        figure(F, x0, y0, hD, PD, DAD_W, seed=SDA, parts=("arm_r",))
        figure(F, bx, by, hB, PB, BOY_W, seed=SB, parts=("arm_r",))
        glow(F, bx + 60.0, by - 0.8 * hB, 420.0, col, 0.25 * fl)


# ---------------------------------------------------------------------------------------------
# 46.45 the smoke, then the winter dawn: the parting
# ---------------------------------------------------------------------------------------------
RY = 860.0                                  # the road's middle; the people stand on its near edge
PY = 892.0                                  # where the people stand
BY = 846.0                                  # the bus's wheels (the far lane)
BUS_IN = speed_keys([(47.4, 900.0), (48.6, 900.0), (50.0, 0.0)])
BUS_STOP = 1270.0
BUS_X0 = BUS_STOP - BUS_IN(60.0)


def _winter_road(F, t: float, cam_x: float = 960.0) -> None:
    F.mood = mix_mood(MOODS["winter"], MOODS["dawn"], 0.35)
    F.cam = Cam(cam_x, 540.0, 1.0)
    w.sky(F)
    with F.layer(0.0):
        w.clouds(F, (200.0, 1100.0, 1700.0), 300.0, 110.0, seed=24, drift=3.0,
                 col=mix(F.mood.sky0, (1, 1, 1), 0.5))
    with F.layer(0.15):
        w.hills(F, 640.0, 100.0, col=mix(F.mood.far, F.mood.sky1, 0.2), seed=91, freq=1 / 500.0, line_a=0.3)
    with F.layer(0.4):
        w.paddies(F, 680.0, 770.0, rows=3, seed=92, col=hexc("#C9C3AE"))
        vil.far_village(F, 400.0, 690.0, seed=93, n=6)
        w.tree(F, 1500.0, 720.0, 200.0, kind="bare", seed=94)
    with F.layer(1.0):
        w.ground(F, 790.0, col=hexc("#CFCBBE"), seed=25)
        vil.frost(F, 800.0, 900.0, seed=26)
        w.road(F, RY - 30.0, RY + 40.0, col=hexc("#C2B9A6"), seed=27)
        vil.red_paper(F, 300.0, 1700.0, RY + 10.0, seed=28, n=46)
        vil.stop_sign(F, 1660.0, PY + 6.0, seed=29)
        w.tree(F, 1760.0, 800.0, 620.0, kind="bare", seed=30)


def _bus_x(t: float) -> float:
    if t < 51.2:
        return BUS_X0 + BUS_IN(t)
    out = speed_keys([(51.2, 0.0), (52.6, 330.0), (54.2, 520.0)])
    return BUS_STOP + out(t)


def _bus(F, t: float, wave: float = 0.0) -> None:
    """The long-distance bus in the far lane; Mom at its back window waving once it leaves."""
    x = _bus_x(t)
    w.bus(F, x, BY, 560.0, col="#E3DDCD", stripe="#5C8F7A", seed=33, wheel=(x - BUS_X0) / 50.0)
    if wave > 0:
        h = 0.36 * 560.0
        l = x - 280.0
        ww = (560.0 - 28.0) / 8 * 0.8
        cx, cy = l + 14.0 + ww * 0.55, BY - h * 0.7
        dot(F, cx, cy, 15.0, MOM_W.skin, wave)
        wash(F, ellipse(cx, cy - 5.0, 16.0, 11.0, 16), MOM_W.hair, wave, seed=3, edge=0.05)
        hx = cx + 26.0 + 8.0 * math.sin(t * 9.0)
        dot(F, hx, cy - 4.0, 7.0, MOM_W.skin, wave)


def parting(F) -> None:
    t = F.t
    if t < 47.53:
        # the last sparks drift down over the roofs and the smoke thickens
        F.mood = MOODS["newyear"]
        F.cam = Cam(960.0, 520.0, 1.0)
        w.sky(F)
        with F.layer(0.0):
            w.stars(F, 80, seed=7, y1=600.0)
            _fireworks(F, t, 44.0, 46.45)
            w.smoke(F, 960.0, 420.0, 43.0, a=0.9, seed=3)
            w.smoke(F, 700.0, 520.0, 44.5, a=0.8, seed=4)
        with F.layer(0.3):
            vil.far_village(F, 900.0, 760.0, seed=81, a=0.9, n=14)
        k = ease(seg(t, 46.85, 47.53))
        if k > 0:
            F.sub(lambda G: _parting_dawn(G, t), alpha=k)
        return
    _parting_dawn(F, t)


def _parting_dawn(F, t: float) -> None:
    _winter_road(F, t)
    with F.layer(1.0):
        _bus(F, t)
        # Dad with the bags; he lifts them in when the bus is there
        load = smooth(seg(t, 50.0, 50.6))
        PD = alive(STAND.but(yaw=-0.6 + 0.9 * load, lean=0.05, rh=(0.05, -0.85, 0.12)), t, SDA, 0.7)
        JD = figure(F, 1420.0 - 80.0 * load, PY - 4.0, 420.0, PD, DAD_W, seed=SDA, shadow_a=0.18)
        if load < 1.0:
            bag(F, JD["handr"][0], JD["handr"][1], 120.0, seed=31, a=1.0 - load)
        bag(F, 1540.0, PY - 112.0, 110.0, col="#C7B996", seed=32, a=1.0 - load)
        # Grandma with the dog, a little apart
        figure(F, 330.0, PY, 380.0, alive(STAND.but(yaw=0.7, mouth=-0.1, lh=(0.2, -0.6, 0.0),
                                                     rh=(0.2, -0.6, 0.0)), t, SG), GRANDMA, seed=SG, shadow_a=0.18)
        dog(F, 470.0, PY + 14.0, 130.0, dog_sit(head=0.1, wag=0.2), 1, seed=SD)
        # Mom kneels and hugs him
        hug = smooth(seg(t, 48.6, 49.3)) * (1.0 - smooth(seg(t, 50.5, 50.95)))
        bxk, mxk = 880.0, 950.0
        PB = alive(STAND.but(yaw=0.25, mouth=-0.2, brow=0.4), t, SB, 0.7)
        PM = alive(STAND.but(yaw=-0.9, mouth=0.1), t, SM, 0.7)
        if hug > 0:
            PMk = kneel(MOM_W, lean=0.2).but(yaw=-0.85, lf=(0.18, 0.0, 0.14), hp=0.1, hy=-0.25, eye=0.0, mouth=0.0,
                                              brow=0.3)
            PBk = STAND.but(yaw=1.95, lean=0.08, hp=0.15, eye=0.1, mouth=-0.2, brow=0.4)
            PM = mixp(PM, PMk, hug)
            PB = mixp(PB, PBk, hug)
            JMs = solve(MOM_W, PM)
            VM = _View(mxk, PY + 4.0, 400.0, PM["yaw"])
            neck = VM.pt(JMs["neck"], PM["yaw"] + PM["twist"])
            back = body_pt(neck[0] + 10.0, neck[1] + 6.0, bxk, PY, BH, PB["yaw"], depth=0.0)
            for k, dz in (("l", 0.06), ("r", -0.06)):
                tgt = hand_at(BOY_W, PB, k, back + np.array([0.0, 0.0, dz]))
                PB[k + "h"] = tuple(lerp(a_, b_, hug) for a_, b_ in zip(PB[k + "h"], tgt))
            JBs = solve(BOY_W, PB)
            VB = _View(bxk, PY, BH, PB["yaw"])
            # her hands on his back (his back is toward us and the left: he faces away to the right)
            for k, (fb, ub) in (("r", (-0.075, 0.6)), ("l", (-0.06, 0.74))):
                pw = VB.pt(np.array([fb, ub, 0.02 if k == "r" else -0.03]), PB["yaw"])
                tgt = body_pt(pw[0], pw[1], mxk, PY + 4.0, 400.0, PM["yaw"], depth=0.12)
                PM[k + "h"] = tuple(lerp(a_, b_, hug) for a_, b_ in zip(PM[k + "h"], hand_at(MOM_W, PM, k, tgt)))
        # his far arm behind her, her body, him, her arms round his back
        figure(F, bxk, PY, BH, PB, BOY_W, seed=SB, parts=("arm_l",))
        figure(F, mxk, PY + 4.0, 400.0, PM, MOM_W, seed=SM, skip=("arm_l", "arm_r"), shadow_a=0.18)
        figure(F, bxk, PY, BH, PB, BOY_W, seed=SB, skip=("arm_l",), shadow_a=0.18)
        figure(F, mxk, PY + 4.0, 400.0, PM, MOM_W, seed=SM, parts=("arm_l", "arm_r"))
    with F.layer(1.25):
        l, tp, r, b = F.view(80)
        wash(F, A((l, 1000), (r, 990), (r, b + 100), (l, b + 100)), hexc("#BDB8A8"), 1.0, seed=34, edge=0.1)


# ---------------------------------------------------------------------------------------------
# 50.97 the bus goes; he runs after it
# ---------------------------------------------------------------------------------------------
CHASE = speed_keys([(51.25, 0.0), (51.5, 400.0), (52.3, 400.0), (52.5, 120.0), (52.75, 0.0)])
CHASE_X0 = 700.0
CHASE_END = CHASE_X0 + CHASE(60.0)
GRAN = speed_keys([(51.1, 0.0), (51.5, 200.0), (53.6, 200.0), (54.0, 0.0)])
GRAN_X0 = CHASE_END - 120.0 - GRAN(60.0)


def chase(F) -> None:
    t = F.t
    bx = CHASE_X0 + CHASE(t)
    _winter_road(F, t, cam_x=960.0 + 0.7 * max(0.0, bx - 760.0))
    with F.layer(1.0):
        _bus(F, t, wave=smooth(seg(t, 51.4, 51.8)))
        bxp = _bus_x(t)
        for k in range(5):
            u = (t - 51.2) * 1.2 - k * 0.2
            if u > 0:
                wash(F, blob(bxp - 300.0 - 60.0 * u, BY - 10.0 - 20.0 * u, 40 + 50 * u, 22 + 26 * u, k, 0.2),
                     hexc("#E2DDD2"), 0.5 * max(0.0, 1.0 - u * 0.6), seed=k, edge=0.0, tex=0.3)
        # Grandma follows him and puts her hand on his shoulder
        gg = gait(t, GRAN_X0, GRAN, GRANDMA, 380.0, yaw=HALF_PI)
        PG = gg.pose.but(mouth=0.1, brow=0.3)
        stum = bump(t, 52.25, 52.45, 52.5, 52.85)
        run = 1.0 - smooth(seg(t, 52.35, 52.75))
        g = gait(t, CHASE_X0, CHASE, BOY_W, BH, yaw=HALF_PI, run=run, cadence=RUN_CAD)
        P = g.pose.but(lean=g.pose["lean"] + 0.35 * stum, mopen=0.5 * run, brow=0.5)
        if stum > 0:
            P = P.but(lh=(0.5, -0.2, 0.3), rh=(0.45, -0.1, 0.3))
        after = smooth(seg(t, 52.75, 53.25))
        if after > 0:
            Ps = alive(slump(STAND.but(yaw=HALF_PI - 0.2), 0.8), t, SB, 0.6)
            wipe = bump(t, 53.6, 53.9, 54.1, 54.4)
            if wipe > 0:
                Ps["rh"] = tuple(lerp(a_, b_, wipe) for a_, b_ in zip(Ps["rh"], (0.36, 0.62, -0.05)))
                Ps["hp"] = Ps["hp"] + 0.1 * wipe
            P = mixp(P, Ps, after)
        if t > 53.5:
            Jb = solve(BOY_W, P)
            Vb = _View(g.x, PY, BH, P["yaw"])
            sh = Vb.pt(Jb["shr"], P["yaw"] + P["twist"])
            tgt = body_pt(sh[0] - 6.0, sh[1] - 4.0, gg.x, PY - 4.0, 380.0, HALF_PI, depth=0.05)
            PG["rh"] = tuple(lerp(a_, b_, smooth(seg(t, 53.5, 53.95))) for a_, b_ in
                             zip(PG["rh"], hand_at(GRANDMA, PG, "r", tgt)))
        figure(F, g.x, PY, BH, P, BOY_W, seed=SB, shadow_a=0.18)
        figure(F, gg.x, PY - 4.0, 380.0, PG, GRANDMA, seed=SG, shadow_a=0.18)
        # the dog runs on after the bus barking, then stands and looks after it
        dgx = speed_keys([(51.25, 0.0), (51.55, 440.0), (52.8, 440.0), (53.2, 0.0)])
        dg = dog_gait(t, CHASE_X0 - 40.0, dgx, 120.0, 1, run=1.0 - smooth(seg(t, 52.8, 53.2)))
        DP = dg.pose
        DP["mouth"] = max(DP["mouth"], 0.8 * bump(t, 51.5, 51.6, 52.6, 52.8) * (0.5 + 0.5 * math.sin(t * 18)))
        if t > 53.2:
            DP = dog_mix(DP, dog_stand(head=0.35, wag=0.1), smooth(seg(t, 53.2, 53.6)))
        dog(F, dg.x, PY + 18.0, 120.0, DP, 1, seed=SD)


# ---------------------------------------------------------------------------------------------
# 54.19 the camphor tree, four seasons
# ---------------------------------------------------------------------------------------------
SEASONS = ("summer", "autumn", "winter", "spring")
SEASON_T = (54.1939, 56.4161, 58.6383, 60.8606, 63.0828)
TURN = 0.75                                   # the turn's length; its edge crosses the middle on the bar
CX_T, CY_T, TH = 760.0, 850.0, 760.0


def _season_mood(s: str) -> Mood:
    return {"summer": MOODS["noon"], "autumn": MOODS["autumn"], "winter": MOODS["winter"],
            "spring": MOODS["spring"]}[s]


def camphor_season(F, s: str) -> None:
    t = F.t
    F.mood = _season_mood(s)
    F.cam = Cam(960.0, 540.0, 1.0)
    w.sky(F)
    m = F.mood
    with F.layer(0.0):
        if s != "winter":
            w.clouds(F, (300.0, 1200.0, 1700.0), 300.0, 100.0, seed=41 + len(s), drift=4.0)
    with F.layer(0.15):
        w.hills(F, 650.0, 100.0, col=mix(m.far, m.sky1, 0.2), seed=101, freq=1 / 500.0, line_a=0.3)
    gold = 1.0 if s == "autumn" else 0.0
    with F.layer(0.5):
        w.paddies(F, 690.0, 800.0, rows=4, seed=102, gold=gold,
                  col=hexc("#E3E5E4") if s == "winter" else None)
        vil.far_village(F, 1500.0, 700.0, seed=103, n=6)
    with F.layer(1.0):
        w.ground(F, 800.0, col=hexc("#EEF0F0") if s == "winter" else None, seed=104)
        w.road(F, 840.0, 900.0, col=hexc("#E3E2DD") if s == "winter" else hexc("#D6C29B"), seed=105)
        vil.camphor(F, CX_T, CY_T - 40.0, TH, season=s, seed=21, snow_k=1.0 if s == "winter" else 0.0)
        sx, sy = vil.seat_top(CX_T, CY_T - 40.0, TH)
        if s == "summer":
            P = alive(sit(BOY, seat=0.5).but(yaw=HALF_PI - 0.3, hy=0.25), t, SB, 0.8)
            hb = 230.0
            gy = sy + (solve(BOY, P)["pel"][1] - build_of(BOY).legw * 0.95) * hb
            figure(F, sx - 20.0, gy, hb, P, BOY, seed=SB)
            dog(F, sx + 190.0, CY_T - 34.0, 110.0, dog_lie(head=0.1), 1, seed=SD)
        elif s == "autumn":
            # Grandma bent over the rice with her sickle; he carries a bundle, taller
            PG = alive(STAND.but(yaw=HALF_PI, lean=0.75, bend=0.3, pu=-0.08, lh=(0.55, -0.55, 0.1),
                                 rh=(0.6, -0.6, 0.0)), t, SG, 0.5)
            figure(F, 1350.0, 815.0, 330.0, PG, GRANDMA, seed=SG, shadow_a=0.15)
            dist = speed_keys([(56.0, 90.0), (58.8, 90.0)])
            g = gait(t, 1250.0, dist, him(10), 255.0, yaw=-HALF_PI)

            def sheaf(J):
                hx, hy = (J["handl"] + J["handr"]) / 2
                for k in range(7):
                    line(F, A((hx + 28 - k * 7, hy + 22), (hx + 10 - k * 4, hy - 10), (hx - 20 - k * 9, hy - 66)),
                         2.6, hexc("#D9B44E"), 0.95, seed=k, wob=0.3, twice=0)
            figure(F, g.x, 830.0, 255.0, g.pose.but(lh=(0.34, -0.3, 0.12), rh=(0.34, -0.3, 0.12), joy=0.6), him(10),
                   seed=SB, shadow_a=0.15, props={"front": sheaf})
        elif s == "winter":
            # a bus passes on the road and does not stop
            u = seg(t, 58.6, 61.2)
            coat = replace(BOY_W, heads=4.5)
            look = smooth(seg(t, 59.3, 59.9)) * (1.0 - 0.6 * smooth(seg(t, 60.6, 61.2)))
            P = alive(STAND.but(yaw=0.6 + 0.9 * look, hy=0.2 * look, mouth=-0.15 * look), t, SB, 0.7)
            figure(F, sx + 40.0, 822.0, 260.0, P, coat, seed=SB, shadow_a=0.15)
            w.bus(F, -700.0 + 3400.0 * u, 888.0, 520.0, col="#E3DDCD", seed=35, wheel=u * 60.0)
        else:
            w.tree(F, 1320.0, 812.0, 330.0, kind="blossom", seed=47)
            spring = replace(him(12), pack=hexc("#3F5C8E"))
            P = alive(STAND.but(yaw=0.5, joy=0.6, mouth=0.5), t, SB, 0.8)
            figure(F, sx + 70.0, 842.0, 285.0, P, spring, seed=SB, shadow_a=0.15)
    if s == "winter":
        w.snow(F, 0.9, n=110)
    if s == "spring":
        with F.screen():
            for i in range(26):
                ph = (F.t * 0.12 + rnd(i, 1)) % 1.0
                x = 300 + 900 * rnd(i, 2) + 120 * math.sin(F.t + i)
                y = 180 + ph * 800
                dot(F, x, y, 4.0, hexc("#F3C5CF"), 0.9)


def seasons(F) -> None:
    t = F.t
    k = 0
    for i in range(1, 4):
        if t >= SEASON_T[i] + TURN / 2:
            k = i
    # the page of season k is up; the next one turns in over the bar line SEASON_T[k + 1]
    camphor_season(F, SEASONS[k])
    if k + 1 < 4:
        u = seg(t, SEASON_T[k + 1] - TURN / 2, SEASON_T[k + 1] + TURN / 2)
        if u > 0:
            nxt = SEASONS[k + 1]
            page_turn(F, u, lambda G: camphor_season(G, nxt), seed=k + 3)


# ---------------------------------------------------------------------------------------------
# 63.08 the growing walk
# ---------------------------------------------------------------------------------------------
GW = speed_keys([(63.4, 0.0), (64.2, 160.0), (69.4, 160.0), (69.75, 0.0)])
GX0 = 520.0
POLES = (900.0, 1350.0, 1800.0)           # world x of the near poles (parallax 1.6)
AGES = (12.0, 12.3, 12.6, 13.0)


def _age_at(F, bx: float) -> float:
    """His age: a step older each time a near pole has passed in front of him on the screen."""
    k = 0
    sx_b = float(F.cam.depth(1.0).to_screen(np.array([[bx, 0.0]]))[0][0])
    for px in POLES:
        sx_p = float(F.cam.depth(1.6).to_screen(np.array([[px, 0.0]]))[0][0])
        if sx_p < sx_b:
            k += 1
    return AGES[min(k, 3)]


def growing(F) -> None:
    t = F.t
    u = seg(t, 63.08, 69.75)
    F.mood = mix_mood(MOODS["dawn"], MOODS["morning"], ease(u))
    bx = GX0 + GW(t)
    F.cam = Cam(960.0 + (bx - GX0) * 0.9, 540.0, 1.0)
    w.sky(F)
    with F.layer(0.0):
        vil.sun_glow(F, 1500.0, 420.0 - 80.0 * u, 30.0)
        w.clouds(F, (300.0, 1200.0), 260.0, 90.0, seed=46, drift=4.0)
    vil.valley(F, 640.0, seed=8, far_to=760.0)
    with F.layer(1.0):
        w.ground(F, 790.0, seed=106)
        w.road(F, 830.0, 890.0, seed=107)
        # the gate where Grandma waves, the village behind it
        w.house(F, 320.0, 790.0, 420.0, 230.0, seed=108, chimney=0.7, smoke=0.8, windows=1)
        PG = alive(STAND.but(yaw=0.7, joy=0.6, mouth=0.4, rh=wave_arm(t, 1.0)), t, SG, 0.6)
        figure(F, 520.0, 836.0, 360.0, PG, GRANDMA, seed=SG, shadow_a=0.16)
        # the minibus waiting at the end of the road
        w.bus(F, 1700.0, 878.0, 400.0, col="#E9E3D2", stripe="#C8553D", seed=36)
        age = _age_at(F, bx)
        lk = replace(him(age), pack=hexc("#E9E2CF"), pack_style="roll")
        h = lerp(285.0, 340.0, (age - 12.0))
        g = gait(t, GX0, GW, lk, h, yaw=HALF_PI)
        figure(F, g.x, 872.0, h, g.pose.but(rh=(0.1, -0.8, 0.3), joy=0.2), lk, seed=SB, shadow_a=0.16,
               props={"hand_r": lambda J: basin(F, J["handr"][0], J["handr"][1] - 8.0, 90.0, seed=37)})
        # the dog runs alongside and stops at the edge of the village
        dd = speed_keys([(63.3, 0.0), (63.8, 175.0), (66.6, 175.0), (67.2, 0.0)])
        dg = dog_gait(t, GX0 - 80.0, dd, 110.0, 1, run=0.0)
        DP = dg.pose
        if t > 67.2:
            DP = dog_mix(DP, dog_stand(head=0.35, wag=0.3), smooth(seg(t, 67.2, 67.8)))
        dog(F, dg.x, 900.0, 110.0, DP, 1, seed=SD)
    with F.layer(1.6):
        for i, px in enumerate(POLES):
            p = w.pole(F, px, 1180.0, 1300.0, seed=50 + i)
        w.wires(F, [(POLES[0] - 600.0, 50.0), (POLES[0], 1180.0 - 1300.0 * 0.93), (POLES[1], 1180.0 - 1209.0),
                    (POLES[2], 1180.0 - 1209.0), (POLES[2] + 600.0, 0.0)], sag=40.0, a=0.5)


def bus_away(F) -> None:
    t = F.t
    u = seg(t, 69.75, 71.45)
    F.mood = MOODS["morning"]
    F.cam = Cam(960.0, 540.0, 1.0)
    w.sky(F)
    with F.layer(0.0):
        vil.sun_glow(F, 1500.0, 330.0, 30.0)
    vil.valley(F, 620.0, seed=8, far_to=760.0, haze=1.0)
    with F.layer(0.6):
        w.road(F, 760.0, 790.0, seed=109)
        x = 700.0 + 900.0 * ease_io(u, 1.6)
        w.bus(F, x, 784.0, 220.0, col="#E9E3D2", stripe="#C8553D", seed=36, wheel=u * 40.0)
        for k in range(4):
            q = x - 140.0 - 40.0 * k
            wash(F, blob(q, 770.0, 30 + 14 * k, 14 + 6 * k, k, 0.2), hexc("#ECE6D8"), 0.4 * (1 - k / 4), seed=k,
                 edge=0.0, tex=0.3)
        w.mist(F, 770.0, 70.0, a=0.6 * u, seed=11)


SHOTS = ((36.21, window_eve), (38.6383, yard), (42.27, fireworks), (46.45, parting), (50.97, chase),
         (54.1939, seasons), (63.0828, growing), (69.7494, bus_away))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
