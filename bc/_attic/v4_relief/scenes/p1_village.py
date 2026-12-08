"""Part one, the village (0 to 77.77): P01 to P13 of bc/STORY_v4.md.

The house at dawn and the egg; the walk to the road end, where he runs off and she stays with her
hand raised; the summer valley and the hilltop; New Year's Eve at the bus stop; the same morning
through three seasons; the bus to the county school, and the boy of eight who stays beside her.
"""
from __future__ import annotations

import math
from dataclasses import replace

from bc.kit import fx, props
from bc.kit.cast import BOY, GRANDMA, GRANDMA_OLD, HEIGHT, crowd_look, height_of, him
from bc.kit.core import clamp, ease, hexc, lerp, mix, smooth
from bc.kit.dog import dog, dog_gait, dog_lie, dog_mix, dog_sit, dog_stand
from bc.kit.figure import HALF_PI, STAND, Pose, alive, bump, crouch, figure, hand_at, look_toward, mixp, wave
from bc.kit.gait import BEAT_S, const_speed, dist_keys, gait, speed_keys
from bc.kit.light import LIGHTS
from bc.kit.paint import ADD, SCREEN, glow
from bc.kit.stage import Cam
from bc.kit.vehicle import bus

from ._common import FEET_Y, left_self
from ._util import fade, shots
from ._village import (DOOR_X, GRANDMA_X, HILL_X, HOUSE_X, POLE_X, STONE_X, Hilltop, Valley, grandma_pose, hill_y,
                       road_end_cam, water_fireworks)

SPAN = (0.0, 77.77)

HB, HG, SD = HEIGHT["boy"], HEIGHT["grandma"], 46.0
R_, L_ = HALF_PI, -HALF_PI
BOY_NET = BOY
BOY_NY = replace(BOY, name="boy_ny", top=hexc("#C8503C"), sleeve=1.0, shorts=False, bottom=hexc("#3F4868"), hat=None,
                 scarf=hexc("#E9C56A"))
TEEN = him(13, pack=True)
NET_HAND = (0.3, -0.62, 0.1)


def _net(R, J):
    props.net(R, J["handr"], 96.0, -1.25)


def dog_turn(F, x, y, s, P, face0: int, face1: int, t: float, t0: float, dur: float = 0.3, **kw) -> None:
    """The dog turning round at t0: one facing melts into the other over `dur` (it has no front view)."""
    w = smooth(clamp((t - t0) / dur))
    a = kw.pop("a", 1.0)
    if w < 1.0:
        dog(F, x, y, s, P, face=face0, a=a * (1.0 - w), **kw)
    if w > 0.0:
        dog(F, x, y, s, P, face=face1, a=a * w, shadow=0.0 if w < 1.0 else 0.4, **kw)


def _yaw(t: float, t0: float, t1: float, a: float, b: float) -> float:
    return lerp(a, b, ease(clamp((t - t0) / (t1 - t0))))


def _reach(look, P: Pose, k: str, x_self: float, h_self: float, tx: float, ty: float, face: int = 1) -> tuple:
    """The hand value that puts wrist k of a figure standing at x_self (facing `face`) on the world
    point (tx, ty)."""
    return hand_at(look, P, k, face * (tx - x_self) / h_self, (FEET_Y - ty) / h_self)


# ---------------------------------------------------------------------------------------------
# P01, P02 (first half): the house at dawn, the egg
# ---------------------------------------------------------------------------------------------
def _smoke(F, a: float = 0.4) -> None:
    fx.steam(F, HOUSE_X - 190.0 + 380.0 * 0.78, FEET_Y - 16.0 - 248.0, 30.0, 170.0, a=a, seed=3, col=(0.92, 0.9, 0.94))


def p01(F) -> None:
    t = F.t
    L = LIGHTS["predawn"]
    v = Valley(L, "summer", sun=(330.0, 640.0))
    F.cam = Cam(HOUSE_X - 260.0, 540.0, lerp(1.0, 1.05, ease(clamp(t / 9.75))))
    v.back(F, sun_a=0.5)
    with F.layer(1.0):
        v.ground(F, house_lit=1.0, stool=True)
        _smoke(F, 0.35)
        dog(F, DOOR_X + 250.0, FEET_Y + 2.0, SD, dog_lie(), face=-1)
        glow(F.c, HOUSE_X - 190.0 + 380.0 * 0.16, FEET_Y - 100.0, 120.0, hexc("#FFC878"), 0.3, SCREEN, 1.8)
    v.front(F, rays=0.0, motes=0.2)
    fade(F, 0.0, 4.6)


def p02a(F) -> None:
    t = F.t
    L = LIGHTS["dawn"]
    v = Valley(L, "summer")
    F.cam = Cam(HOUSE_X - 260.0 + 26.0 * max(0.0, t - 9.75), 540.0, 1.05)
    door = round(smooth(clamp((t - 9.9) / 0.9)) * 24.0) / 24.0
    v.back(F)
    with F.layer(1.0):
        v.ground(F, house_lit=0.5, door_open=door, stool=True)
        _smoke(F, 0.3)
        # the dog wakes and gets up
        dw = smooth(clamp((t - 10.4) / 0.9))
        d2 = dog_gait(t, DOOR_X + 250.0, speed_keys([(13.5, 0.0), (14.3, 70.0)], 13.5), SD, face=1)
        dog_turn(F, d2.x, FEET_Y + 2.0, SD, dog_mix(dog_lie(), d2.pose, dw), -1, 1, t, 12.5)
        # the boy comes out with his net, stops, turns to her, then away again
        d1 = dist_keys([(10.2, 0.0), (11.6, 150.0)])
        g1 = gait(t, DOOR_X + 4.0, d1, BOY_NET, HB, face=1, hold="r", base=Pose(rh=NET_HAND))
        d2b = speed_keys([(13.5, 0.0), (14.3, 62.0)], 13.5)
        g2 = gait(t, DOOR_X + 154.0, d2b, BOY_NET, HB, face=1, hold="r", base=Pose(rh=NET_HAND))
        yaw = _yaw(t, 11.5, 12.0, R_, L_) if t < 12.6 else _yaw(t, 12.9, 13.4, L_, R_)
        st = alive(STAND.but(yaw=yaw, rh=NET_HAND), t, 3, 0.5)
        if t < 11.6:
            Pb, xb = mixp(g1.pose, st, smooth(clamp((t - 11.3) / 0.3))), g1.x
        elif t < 13.5:
            Pb, xb = st, DOOR_X + 154.0
        else:
            Pb, xb = mixp(st, g2.pose, smooth(clamp((t - 13.5) / 0.3))), g2.x
        ab = smooth(clamp((t - 10.15) / 0.35))
        # grandma follows, the egg in her hand, and tucks it into his shirt pocket
        dg = dist_keys([(10.8, 0.0), (12.0, 78.0)])
        gg = gait(t, DOOR_X - 2.0, dg, GRANDMA, HG, face=1, high=0.5)
        d2g = speed_keys([(13.4, 0.0), (14.2, 52.0)], 13.4)
        gg2 = gait(t, DOOR_X + 76.0, d2g, GRANDMA, HG, face=1, high=0.5)
        sg = alive(STAND.but(yaw=R_), t, 5, 0.5)
        if t < 12.0:
            Pg, xg = mixp(gg.pose, sg, smooth(clamp((t - 11.7) / 0.3))), gg.x
        elif t < 13.4:
            Pg, xg = sg, DOOR_X + 76.0
        else:
            Pg, xg = mixp(sg, gg2.pose, smooth(clamp((t - 13.4) / 0.3))), gg2.x
        k = bump(t, 11.45, 11.97, 12.5, 12.95)
        pocket = (xb - 0.085 * HB, FEET_Y - 0.5 * HB + 3.0 * math.sin(max(0.0, t - 12.0) * 14.0) * bump(t, 12.0, 12.1, 12.35, 12.5))
        if k > 0:
            tgt = _reach(GRANDMA, Pg, "r", xg, HG, pocket[0], pocket[1])
            Pg = mixp(Pg, Pg.but(rh=tgt, lean=Pg["lean"] + 0.1), k)
        ag = smooth(clamp((t - 10.75) / 0.35))
        egg_on = t < 11.97
        figure(F, xg, FEET_Y, HG, Pg, GRANDMA, seed=5, a=ag,
               props={"hand_r": (lambda R, J: props.egg(R, J["handr"][0] + 5, J["handr"][1], 12.0)) if egg_on else (lambda R, J: None)})
        figure(F, xb, FEET_Y, HB, Pb, BOY_NET, seed=3, a=ab, pad=0.4, props={"hand_r": _net})
    v.front(F, motes=0.4)


# ---------------------------------------------------------------------------------------------
# P02 (second half), P03: the ridge path into the road end; he runs off, she stays
# ---------------------------------------------------------------------------------------------
_DG = dist_keys([(12.4, 0.0), (17.5, 226.0), (18.3, 236.0)])
_X0 = GRANDMA_X - 236.0


def _boy_walk_d(t: float) -> float:
    return _DG(t) + 118.0 + 28.0 * math.sin(1.2 * (min(t, 17.2) - 14.0))


_BOY_18 = _X0 + _boy_walk_d(18.48)
_RUN = speed_keys([(18.48, 55.0), (19.3, 250.0)], 18.48)


def p02b_03(F) -> None:
    t = F.t
    L = LIGHTS["dawn"]
    v = Valley(L, "summer")
    gg = gait(t, _X0, _DG, GRANDMA, HG, face=1, high=0.5)
    F.cam = road_end_cam(dx=(_X0 + _DG(t)) - GRANDMA_X)
    v.back(F)
    with F.layer(1.0):
        v.ground(F)
        if t < 18.48:
            gb = gait(t, _X0, _boy_walk_d, BOY_NET, HB, face=1, hold="r", base=Pose(rh=NET_HAND))
            Pb, xb = gb.pose, gb.x
        else:
            gw = gait(t, _X0, _boy_walk_d, BOY_NET, HB, face=1, hold="r", base=Pose(rh=NET_HAND))
            gr = gait(t, _BOY_18, _RUN, BOY_NET, HB, face=1, cadence=2.0, run=1.0, hold="r", base=Pose(rh=NET_HAND))
            Pb, xb = mixp(gw.pose, gr.pose, smooth(clamp((t - 18.48) / 0.4))), gr.x
        dgo = dog_gait(t, xb + 78.0 - (gb.d if t < 18.48 else gr.d), (lambda u: (_boy_walk_d(u) if u < 18.48 else _boy_walk_d(18.48) + _RUN(u))),
                       SD, face=1, cadence=1.0 if t < 18.6 else 2.0)
        hand = smooth(clamp((t - 20.5) / 1.2))
        Pg = gg.pose if t < 18.3 else mixp(gg.pose, grandma_pose(t, hand), smooth(clamp((t - 18.3) / 0.4)))
        figure(F, gg.x, FEET_Y, HG, Pg, GRANDMA, seed=5)
        dog(F, dgo.x, FEET_Y + 2.0, SD, dgo.pose, face=1)
        figure(F, xb, FEET_Y, HB, Pb, BOY_NET, seed=3, pad=0.4, props={"hand_r": _net})
    v.front(F, motes=0.45)


# ---------------------------------------------------------------------------------------------
# P04: the summer valley
# ---------------------------------------------------------------------------------------------
_W4 = const_speed(84.0, 24.0)


def p04(F) -> None:
    t = F.t
    L = LIGHTS["morning"]
    v = Valley(L, "summer")
    x0 = 4150.0
    swish = bump(t, 26.3, 26.8, 27.0, 27.6)
    hand = tuple(lerp(a, b, swish) for a, b in zip(NET_HAND, (0.62, 0.2, 0.1)))
    g = gait(t, x0, _W4, BOY_NET, HB, face=1, hold="r", base=Pose(rh=hand, hp=-0.15))
    F.cam = Cam(x0 + _W4(t) + 190.0, 540.0, 1.0)
    v.back(F, cloud_drift=5.0)
    with F.layer(1.0):
        v.ground(F)
        dg = dog_gait(t, x0 + 150.0, _W4, SD, face=1, base=dict(head=0.25))
        dog(F, dg.x, FEET_Y + 2.0, SD, dg.pose, face=1)
        figure(F, g.x, FEET_Y, HB, g.pose, BOY_NET, seed=3, pad=0.5,
               props={"hand_r": lambda R, J: props.net(R, J["handr"], 96.0, lerp(-1.25, -0.5, swish))})
    with F.screen():
        fx.dragonflies(F, 7, (760, 420, 1660, 820), a=0.95, seed=5, size=11.0)
    v.front(F, motes=0.4)


# ---------------------------------------------------------------------------------------------
# P05, P06: the hilltop
# ---------------------------------------------------------------------------------------------
_CLIMB = dist_keys([(28.0, 0.0), (31.2, 360.0)])
ARMS_OUT = dict(lh=(0.0, -0.08, 1.0), rh=(0.0, -0.08, 1.0))


def p05_06(F) -> None:
    t = F.t
    L = LIGHTS["noon"]
    Hl = Hilltop(L)
    u = ease(clamp((t - 28.4) / 4.6))
    F.cam = Cam(HILL_X + 20.0, lerp(640.0, 520.0, u), lerp(1.22, 0.95, u))
    Hl.back(F)
    look = replace(BOY, hat="straw")
    with F.layer(1.0):
        Hl.ground(F)
        dog(F, HILL_X + 96.0, hill_y(HILL_X + 96.0) + 6.0, SD, dog_sit(tail=math.sin(t * 5.0) * 0.5), face=-1)
        g = gait(t, HILL_X - 360.0, _CLIMB, look, HB, face=1, cadence=1.5)
        x = g.x
        spin = ease(clamp((t - 31.5) / 1.7))
        arms = bump(t, 31.1, 31.6, 33.0, 33.5)
        st = STAND.but(yaw=R_ + 2.0 * math.pi * spin)
        st = mixp(st, st.but(**ARMS_OUT, hp=-0.25), arms)
        # P06: he looks one way and the other, then sits down by the dog
        lk = bump(t, 33.5, 33.9, 34.2, 34.6) * -1.0 + bump(t, 34.6, 35.0, 35.3, 35.6) * 0.4
        st = look_toward(st, R_ + lk * 2.4, abs(lk)) if abs(lk) > 0.01 else st
        sitk = smooth(clamp((t - 35.2) / 0.9))
        sit_p = STAND.but(yaw=R_, pu=-0.72, lean=-0.12, lf=(0.72, 0.0), rf=(0.62, 0.0), lh=(0.42, -0.5, 0.08), rh=(0.38, -0.5, 0.08))
        half = crouch(look, 0.8)
        if sitk > 0:
            st = mixp(st, half, clamp(sitk * 2.0)) if sitk < 0.5 else mixp(half, sit_p, clamp(sitk * 2.0 - 1.0))
        P = mixp(g.pose, alive(st, t, 3, 0.4), smooth(clamp((t - 31.0) / 0.35)))
        figure(F, x, hill_y(x) + 5.0, HB, P, look, seed=3)
        # the wind over the hilltop at 34.99: a band of light running through the grass
        wk = bump(t, 34.6, 34.99, 35.3, 36.4)
        if wk > 0:
            wx = HILL_X - 700.0 + (t - 34.6) * 950.0
            glow(F.c, wx, hill_y(wx) + 40.0, 420.0, (1.0, 1.0, 0.86), 0.22 * wk, SCREEN, 1.5, sy=0.35)
    with F.screen():
        wk = bump(t, 34.7, 35.0, 35.6, 36.6)
        if wk > 0:
            fx.falling(F, 34, (-200, 300, 2100, 900), col=("#F4EFE0", "#F2C94C", "#9CCB6A"), a=wk, seed=4, speed=30.0, size=5.0, wind=520.0,
                       kind="petal")
        fx.dragonflies(F, 5, (500, 300, 1500, 720), a=0.9, seed=8, size=10.0)
    Hl.front(F)


# ---------------------------------------------------------------------------------------------
# P07 to P10: New Year's Eve at the bus stop
# ---------------------------------------------------------------------------------------------
_NY_RUN = dist_keys([(36.3, 0.0), (39.9, 880.0)])
_NY_G = dist_keys([(37.5, 0.0), (50.4, 800.0)])
_NY_BUS = dist_keys([(40.6, 0.0), (43.0, 900.0)])
_HOME = speed_keys([(52.1, 0.0), (52.9, 50.0)], 52.1)
BOY_STOP = 2080.0 + 880.0
LANTERN_UP, LANTERN_DOWN = (0.52, -0.22, 0.1), (0.3, -0.72, 0.1)
NEIGH_A, NEIGH_B = crowd_look(3, style="short"), crowd_look(8, style="bob")
NEIGH_KID = replace(BOY, name="kid", top=hexc("#4E8A6E"), sleeve=1.0, shorts=False, bottom=hexc("#5A4A48"), hat=None, cowlick=False,
                    style="buzz", scarf=hexc("#D8503C"))


def _lantern(R, J):
    props.lantern(R, J["handr"], 34.0)


def newyear(F) -> None:
    t = F.t
    L = LIGHTS["newyear"]
    v = Valley(L, "winter", sun=None, clouds=[(700, 300, 700, 120, "bank", 31), (1500, 420, 600, 90, "bank", 33)])
    F.cam = road_end_cam()
    v.back(F, sun_a=0.0, mist=0.6)
    with F.layer(0.5):
        blooms = water_fireworks(F, t, 44.6, seed=7)
    tint = [1.0, 1.0, 1.0]
    for col, e in blooms:
        for i in range(3):
            tint[i] += 0.3 * e * col[i]
    Lf = L.but(key=tuple(k * q for k, q in zip(L.key, tint)), amb=tuple(a + 0.1 for a in L.amb))
    with F.layer(1.0):
        v.ground(F)
        # the last bus: it comes in from the right, lets its people down, and its lights go out
        bx = 4230.0 - _NY_BUS(t)
        lights = round((1.0 - smooth(clamp((t - 45.6) / 1.6))) * 40.0) / 40.0
        door = round(bump(t, 43.1, 43.7, 44.8, 45.4) * 16.0) / 16.0
        b = bus(F, bx, FEET_Y + 6.0, 460.0, L, dist=-_NY_BUS(t), facing=-1, lights=max(lights, 0.0), door=door, people=0.25, seed=4)
        # the neighbours: two step down, their child runs to them, and they go off along the road
        dxn = b["door"][0]
        kid_d = dist_keys([(43.2, 0.0), (44.5, 190.0)])
        off = speed_keys([(45.3, 0.0), (45.9, 96.0)], 45.3)
        fa = 1.0 - smooth(clamp((t - 47.2) / 1.6))
        if t > 43.5 and fa > 0.01:
            for i, (lk, x0, tt, hh) in enumerate(((NEIGH_A, dxn + 30.0, 43.6, 242.0), (NEIGH_B, dxn - 20.0, 44.0, 228.0))):
                a = smooth(clamp((t - tt) / 0.4))
                up = 26.0 * (1.0 - smooth(clamp((t - tt - 0.1) / 0.5)))
                gw = gait(t, x0, off, lk, hh, face=1, phase=0.5 * i)
                kneel = bump(t, 44.3, 44.7, 45.1, 45.4) if i == 1 else 0.0
                P = alive(STAND.but(yaw=L_ if t < 45.2 else _yaw(t, 45.2, 45.5, L_, R_)), t, 20 + i, 0.4)
                P = mixp(P, crouch(lk, 0.55).but(yaw=L_, lh=(0.6, -0.35, 0.2), rh=(0.6, -0.35, 0.2)), kneel)
                P = mixp(P, gw.pose, smooth(clamp((t - 45.4) / 0.35)))
                figure(F, gw.x, FEET_Y - up, hh, P, lk, seed=20 + i, a=a * fa, light=Lf)
            gk = gait(t, dxn - 250.0, kid_d, NEIGH_KID, 160.0, face=1, cadence=2.0, run=1.0)
            gk2 = gait(t, dxn - 60.0, off, NEIGH_KID, 160.0, face=1, phase=0.25)
            Pk = mixp(gk.pose, STAND.but(yaw=R_, lh=(0.5, -0.1, 0.2), rh=(0.5, -0.1, 0.2)), smooth(clamp((t - 44.4) / 0.3)))
            Pk = mixp(Pk, gk2.pose, smooth(clamp((t - 45.4) / 0.35)))
            figure(F, gk.x if t < 45.4 else gk2.x, FEET_Y, 160.0, Pk, NEIGH_KID, seed=23, a=fa * smooth(clamp((t - 43.2) / 0.3)), light=Lf)
        # grandma, coming slowly behind, reaches him, lays a hand on his head and takes him home
        gg = gait(t, 2090.0, _NY_G, GRANDMA, HG, face=1, high=0.5)
        gh = gait(t, 2090.0 + 800.0, _HOME, GRANDMA, HG, face=-1, high=0.5)
        on_head = bump(t, 50.8, 51.3, 51.9, 52.3)
        sg = alive(STAND.but(yaw=R_ if t < 52.0 else _yaw(t, 52.0, 52.5, R_, L_)), t, 5, 0.5)
        if on_head > 0:
            sg = mixp(sg, sg.but(rh=_reach(GRANDMA, sg, "r", 2890.0, HG, BOY_STOP - 6.0, FEET_Y - HB * 0.97), lean=0.08), on_head)
        Pg = mixp(gg.pose, sg, smooth(clamp((t - 50.3) / 0.4)))
        Pg = mixp(Pg, gh.pose, smooth(clamp((t - 52.4) / 0.4)))
        figure(F, gg.x if t < 52.1 else gh.x, FEET_Y, HG, Pg, GRANDMA, seed=5, light=Lf, a=smooth(clamp((t - 37.4) / 0.5)))
        # the boy runs to the stop with his lantern, waits, and lets it sink
        gr = gait(t, 2080.0, _NY_RUN, BOY_NY, HB, face=1, cadence=2.0, run=1.0, hold="r", base=Pose(rh=LANTERN_UP))
        sink = smooth(clamp((t - 46.45) / 4.0))
        hand = tuple(lerp(a, b, sink) for a, b in zip(LANTERN_UP, LANTERN_DOWN))
        st = alive(STAND.but(yaw=R_ if t < 52.0 else _yaw(t, 52.05, 52.5, R_, L_), rh=hand, hp=-0.12 + 0.3 * sink), t, 3, 0.5)
        gbh = gait(t, BOY_STOP, _HOME, BOY_NY, HB, face=-1, hold="r", base=Pose(rh=LANTERN_DOWN), phase=0.5)
        Pb = mixp(gr.pose, st, smooth(clamp((t - 39.7) / 0.4)))
        Pb = mixp(Pb, gbh.pose, smooth(clamp((t - 52.45) / 0.4)))
        back = bump(t, 52.76, 53.1, 53.5, 53.9)
        if back > 0:
            Pb = look_toward(Pb, R_, back)
        xb = gr.x if t < 52.1 else gbh.x
        dgo = dog_gait(t, 2010.0, _NY_RUN, SD, face=1, cadence=2.0)
        dgh = dog_gait(t, 2890.0, _HOME, SD, face=-1)
        dp = dog_mix(dgo.pose, dog_sit(), smooth(clamp((t - 40.0) / 0.6)))
        dp = dog_mix(dp, dgh.pose, smooth(clamp((t - 52.5) / 0.5)))
        dog_turn(F, dgo.x if t < 52.1 else dgh.x, FEET_Y + 2.0, SD, dp, 1, -1, t, 52.1, L=Lf)
        J = figure(F, xb, FEET_Y, HB, Pb, BOY_NY, seed=3, light=Lf, pad=0.45, props={"hand_r": _lantern})
        lx, ly = J["handr"][0] + (30.0 if t < 52.2 else -30.0) * (1.0 if Pb["yaw"] > 0 else -1.0), J["handr"][1] + 20.0
        glow(F.c, lx, ly, 180.0, hexc("#FFB060"), 0.5, SCREEN, 1.8)
        glow(F.c, lx, FEET_Y + 6.0, 150.0, hexc("#FF9A50"), 0.28, SCREEN, 1.8, sy=0.25)
    v.front(F, rays=0.0, motes=0.2)


# ---------------------------------------------------------------------------------------------
# P11: the same morning at the road end, through three seasons
# ---------------------------------------------------------------------------------------------
def _morning(t0: float, light: str, season: str, age: float, stick: bool):
    look_b = him(age)
    if season != "spring":
        look_b = replace(look_b, sleeve=1.0, shorts=False, top=hexc("#C8703C") if season == "autumn" else hexc("#5A6E9A"),
                         scarf=hexc("#D8503C") if season == "winter" else None)
    look_g = GRANDMA_OLD if stick else GRANDMA
    hb = height_of(age)
    stop = 2.1 if stick else 1.5
    dg = dist_keys([(-2.6, 0.0), (stop - 0.6, 150.0), (stop, 160.0)])
    run = speed_keys([(stop + 0.8, 0.0), (stop + 1.5, 250.0)], stop + 0.8)

    def shot(F) -> None:
        t = F.t
        u = t - t0
        L = LIGHTS[light]
        v = Valley(L, season)
        F.cam = road_end_cam()
        v.back(F)
        with F.layer(1.0):
            v.ground(F)
            hold = dict(hold="l", base=Pose(lh=(0.32, -0.55, 0.1))) if stick else {}
            gg = gait(u, GRANDMA_X - 160.0, dg, look_g, HG, face=1, high=0.3 if stick else 0.5, **hold)
            pat = bump(u, stop, stop + 0.35, stop + 0.6, stop + 0.95)
            hand = smooth(clamp((u - stop - 1.4) / 1.0))
            bx0 = GRANDMA_X + 84.0
            sg = grandma_pose(t, hand, look_g, stick=stick)
            if pat > 0:
                sg = mixp(sg, sg.but(rh=_reach(look_g, sg, "r", GRANDMA_X, HG, bx0 - 0.09 * hb, FEET_Y - 0.62 * hb), lean=0.1), pat)
            Pg = mixp(gg.pose, sg, smooth(clamp((u - stop + 0.1) / 0.4)))
            pr = {"hand_l": lambda R, J: props.stick(R, J["handl"], 0.0)} if stick else None
            figure(F, gg.x, FEET_Y, HG, Pg, look_g, seed=5, props=pr)
            # the boy: beside her (or, in winter, waiting for her at the stone), then off without a look back
            if stick:
                st = alive(STAND.but(yaw=L_ if u < stop + 0.3 else _yaw(u, stop + 0.3, stop + 0.8, L_, R_)), t, 3, 0.5)
                Pb0, xb0 = st, bx0
            else:
                gb = gait(u, GRANDMA_X - 160.0 + 84.0, dg, look_b, hb, face=1, phase=0.5)
                Pb0, xb0 = mixp(gb.pose, alive(STAND.but(yaw=R_), t, 3, 0.5), smooth(clamp((u - stop + 0.1) / 0.4))), gb.x
            gr = gait(u, bx0, run, look_b, hb, face=1, cadence=2.0, run=1.0)
            Pb = mixp(Pb0, gr.pose, smooth(clamp((u - stop - 0.8) / 0.4)))
            xb = xb0 if u < stop + 0.8 else gr.x
            dd = dog_gait(u, bx0 + 90.0, run, SD, face=1, cadence=2.0)
            dog(F, dd.x, FEET_Y + 2.0, SD, dog_mix(dog_sit(), dd.pose, smooth(clamp((u - stop - 0.7) / 0.5))), face=1)
            figure(F, xb, FEET_Y, hb, Pb, look_b, seed=3)
        with F.screen():
            if season == "spring":
                fx.falling(F, 26, (0, 200, 1920, 900), col=("#F6C9D2", "#FBE3E8"), seed=6, speed=30.0, size=4.5, kind="petal")
            if season == "autumn":
                fx.falling(F, 18, (0, 200, 1920, 900), col=("#C98F3C", "#E8B93C", "#B5673A"), seed=7, speed=40.0, size=6.0)
        v.front(F, motes=0.35, rays=0.12 if season != "winter" else 0.0)
    return shot


_SPRING = _morning(54.19, "morning", "spring", 9.0, False)
_AUTUMN = _morning(58.64, "golden", "autumn", 10.0, False)
_WINTER = _morning(63.08, "mist", "winter", 11.0, True)


# ---------------------------------------------------------------------------------------------
# P12, P13: the bus to the county school; the boy of eight stays
# ---------------------------------------------------------------------------------------------
BUS_X0 = GRANDMA_X + 84.0 - 143.0             # the bus stands with its door just right of her
_BUS = speed_keys([(73.5, 0.0), (75.2, 430.0)], 73.5)
_BACK = speed_keys([(77.0, 0.0), (77.8, 50.0)], 77.0)
BASIN_HAND = (0.2, -0.78, 0.12)


def leaving(F) -> None:
    t = F.t
    L = LIGHTS["morning"]
    v = Valley(L, "summer")
    F.cam = road_end_cam()
    v.back(F)
    with F.layer(1.0):
        v.ground(F)
        bx = BUS_X0 + _BUS(t)
        door = round((1.0 - smooth(clamp((t - 72.9) / 0.6))) * 16.0) / 16.0
        b = bus(F, bx, FEET_Y + 6.0, 460.0, L, dist=_BUS(t), facing=1, door=door, people=0.5, seed=2, bob=math.sin(t * 9.0) * 0.4)
        dxn, dy = b["door"]
        # the left-behind boy and the dog, in their own summer light
        la = smooth(clamp((t - 73.4) / 1.2))
        turn = _yaw(t, 76.42, 77.0, R_, L_)
        gbb = gait(t, GRANDMA_X - 74.0, _BACK, BOY, HB, face=-1, phase=0.5)
        dgb = dog_gait(t, GRANDMA_X - 170.0, _BACK, SD, face=-1)
        if la > 0:
            Pc = alive(STAND.but(yaw=turn, rh=(0.3, -0.42, 0.12)), t, 3, 0.5)
            Pc = mixp(Pc, gbb.pose, smooth(clamp((t - 77.0) / 0.4)))
            dog_turn(F, dgb.x, FEET_Y + 2.0, SD, dog_mix(dog_sit(), dgb.pose, smooth(clamp((t - 76.9) / 0.5))), 1, -1, t, 76.5, a=la)
            left_self(F, gbb.x, FEET_Y, HB, Pc, BOY, "boy", a=la, seed=3)
        # grandma: the bedroll's string, the egg, the raised hand, and home
        teen_x = GRANDMA_X + 84.0
        fuss = bump(t, 67.2, 67.7, 69.5, 70.0)
        tuck = bump(t, 70.0, 70.3, 70.75, 71.1)
        hand = bump(t, 73.8, 74.9, 76.3, 76.9)
        sg = grandma_pose(t, hand, GRANDMA, yaw=turn)
        if fuss > 0:
            wig = 3.0 * math.sin(t * 6.0)
            back_pt = (teen_x - 0.13 * HEIGHT["teen13"], FEET_Y - 0.66 * HEIGHT["teen13"] + wig)
            f2 = sg.but(rh=_reach(GRANDMA, sg, "r", GRANDMA_X, HG, *back_pt), lh=_reach(GRANDMA, sg, "l", GRANDMA_X, HG, back_pt[0], back_pt[1] + 14), lean=0.1)
            sg = mixp(sg, f2, fuss)
        if tuck > 0:
            sg = mixp(sg, sg.but(rh=_reach(GRANDMA, sg, "r", GRANDMA_X, HG, teen_x - 0.09 * HEIGHT["teen13"], FEET_Y - 0.56 * HEIGHT["teen13"]), lean=0.1), tuck)
        ggh = gait(t, GRANDMA_X, _BACK, GRANDMA, HG, face=-1, high=0.5)
        Pg = mixp(sg, ggh.pose, smooth(clamp((t - 77.0) / 0.4)))
        egg_on = 69.9 < t < 70.5
        figure(F, ggh.x, FEET_Y, HG, Pg, GRANDMA, seed=5,
               props={"hand_r": (lambda R, J: props.egg(R, J["handr"][0] + 5, J["handr"][1], 12.0)) if egg_on else (lambda R, J: None)})
        # he: facing the door, turns to her for the egg, then up the two steps and in
        ht = HEIGHT["teen13"]
        yaw = R_ if t < 69.9 else (_yaw(t, 69.9, 70.2, R_, L_) if t < 70.9 else _yaw(t, 71.0, 71.4, L_, R_))
        st = alive(STAND.but(yaw=yaw, lh=BASIN_HAND), t, 4, 0.5)
        to_door = dist_keys([(71.45, 0.0), (72.6, max(10.0, dxn - teen_x + 6.0))])
        gt = gait(t, teen_x, to_door, TEEN, ht, face=1, hold="l", base=Pose(lh=BASIN_HAND))
        Pt = mixp(st, gt.pose, smooth(clamp((t - 71.45) / 0.3)))
        step = b["step"] + 12.0
        up = step * (smooth(clamp((t - 71.97) / 0.3)) + smooth(clamp((t - 72.53) / 0.3)))
        at = 1.0 - smooth(clamp((t - 72.75) / 0.35))
        if at > 0.01:
            figure(F, gt.x, FEET_Y - up, ht, Pt, TEEN, seed=3, a=at, pad=0.3,
                   props={"hand_l": lambda R, J: props.basin(R, J["handl"][0], J["handl"][1] + 4, 44.0)})
    v.front(F, motes=0.4)


def draw(F) -> None:
    shots(F, ((0.0, p01, 0.0), (9.75, p02a, 2.4), (14.19, p02b_03, 1.5), (24.73, p04, 1.5), (29.13, p05_06, 1.5),
              (36.21, newyear, 2.0), (54.19, _SPRING, 1.8), (58.64, _AUTUMN, 1.5), (63.08, _WINTER, 1.5), (67.53, leaving, 1.5)))
