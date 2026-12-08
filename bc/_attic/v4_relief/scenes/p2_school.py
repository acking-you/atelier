"""Part two of 《不重逢》 version 4: the county school, P14 to P21 (bc/STORY_v4.md).

The town street and the wrong stop; the first night in the dorm and half an egg; the dorm block
awake, then the roof four years on; the classroom at night and the calendar; the exam hall in June
with the dragonfly and the boy in the field; the signing in the yard; "see you" at the gate.
"""
from __future__ import annotations

import math

import numpy as np

from bc.kit import build, fx, nature, props, room, vehicle
from bc.kit.cast import BOY, HEIGHT, PAL, PAL17
from bc.kit.core import TAU, clamp, hexc, keys, lerp, mix, rnd, shade, smooth
from bc.kit.figure import STAND, Pose, alive, bump, crouch, figure, hand_at, mixp, sit, wave
from bc.kit.gait import gait, speed_keys
from bc.kit.light import LIGHTS, mix_light
from bc.kit.paint import ADD, SCREEN, glow
from bc.kit.stage import Cam, band
from bc.story import SHOT

from . import _school as S
from ._common import left_self
from ._util import shots

SPAN = (SHOT[14], SHOT[22])
XF = 1.5

TOWN = mix_light(LIGHTS["morning"], LIGHTS["golden"], 0.62).but(dir=(0.72, -0.5, 0.48), bloom=0.55,
                                                                 amb=(0.42, 0.44, 0.62), contrast=1.06)
MOON = LIGHTS["night"].but(dir=(0.6, -0.55, 0.58), key=(0.42, 0.5, 0.82), amb=(0.12, 0.13, 0.24),
                            bounce=(0.09, 0.08, 0.14), bloom=0.85, vignette=0.6)


def _soft(x: float, k: float) -> float:
    """A soft max(0, x) with a knee k wide (a camera that starts to follow without a jolt)."""
    return k * math.log1p(math.exp(x / k)) if x < 40 * k else x


# ---------------------------------------------------------------------------------------------
# P14: the town street, the wrong stop (77.77 to 82.59)
# ---------------------------------------------------------------------------------------------
BUS_W, BUS_X, ROAD_Y = 640.0, 700.0, 846.0
WALK0 = 80.75                                     # he starts down the street


def _bus(F, L, t):
    """The bus at the stop, its door closing at 78.9, pulling away to the right from 79.1."""
    d = speed_keys([(79.1, 0.0), (79.9, 200.0), (80.6, 480.0), (82.0, 900.0)])(t) if t > 79.1 else 0.0
    x = BUS_X + d
    wr = BUS_W * 0.062
    for u in (0.2, 0.78):
        vehicle.wheel(F, x - BUS_W / 2 + BUS_W * u, ROAD_Y, wr, d / wr, L)
    k = smooth((t - 78.75) / 0.35)
    bob = 1.5 * math.sin(t * 9.0) * smooth((t - 79.1) / 0.5)
    if k < 0.999:
        F.blit(vehicle.bus_body(F, BUS_W, L, "#EDE4CE", "#3F78B8", 0.0, 1.0, 3, 0.6, 1), x, ROAD_Y + bob)
    if k > 0.001:
        F.blit(vehicle.bus_body(F, BUS_W, L, "#EDE4CE", "#3F78B8", 0.0, 0.0, 3, 0.6, 1), x, ROAD_Y + bob, a=k)
    return x - BUS_W / 2 + BUS_W * 0.07 + BUS_W * 0.86 * 0.86


def _street_world(F, L):
    t = F.t
    with F.layer(0.0):
        nature.sky(F, -260.0, 700.0, L)
        nature.sun(F, 1560.0, 210.0, 22.0, L, a=0.85)
        nature.clouds(F, [(380, 260, 560, 150, "cumulus", 31), (1180, 190, 640, 170, "cumulus", 33),
                          (1840, 330, 420, 80, "bank", 35), (-120, 380, 420, 90, "bank", 37)], L, drift=3.0)
    with F.layer(0.07):
        band(F, "p14m", -1500, 3500, 420, 720, nature.mountains(L, 700.0, 170.0, 41, shade(mix(L.sky[1], L.haze, 0.5), -0.04),
                                                               wl=800.0), relief=True, fog=0.45, paint=2.0, ao=0.3,
             shadow=0.3, rim=0.6)
    with F.layer(0.16):
        band(F, "p14h", -1500, 3500, 600, 760, nature.hills(L, 726.0, 70.0, 42, hexc("#6E8A58"), wood=hexc("#5E8650")),
             relief=True, fog=0.3, paint=1.2)
    with F.layer(0.3):
        for i, (x, w, hh, fl, roof) in enumerate(((-160, 300, 190, 4, "flat"), (170, 260, 150, 3, "tile"),
                                                  (470, 340, 220, 5, "flat"), (900, 240, 140, 3, "tile"),
                                                  (1180, 300, 170, 4, "flat"), (2300, 300, 180, 4, "flat"))):
            F.blit(build.block(F, w, hh, L, floors=fl, bays=max(3, int(w / 70)), seed=60 + i, roof=roof, fog=0.3,
                               wall=("#E4D6C0", "#DCCDB6", "#E9DFCE")[i % 3], door=None), x, 742.0)
        # the school, a long way down the street: a long white block with open galleries
        F.blit(build.block(F, 560, 210, L, floors=4, bays=10, seed=71, wall="#F4F1EA", corridor=True, fog=0.2,
                           door=0.5), 1680.0, 660.0)
        for i, x in enumerate((1330.0, 1370.0, 1990.0, 2040.0, 2090.0)):
            F.blit(nature.tree(F, "poplar", 150.0 + 30 * rnd(72, i), 72 + i, L, fog=0.25), x, 664.0)
    with F.layer(0.58):
        from bc.kit.paint import fill
        fill(F.c, np.array([[-2000, 780], [4000, 780], [4000, 830], [-2000, 830]]), shade(hexc("#C9B89C"), 0.0))
        shops = ((-420, 400, "#E9D2B0", "#C8553D", 3), (0, 380, "#EFE3CC", "#3F78B8", 2), (380, 330, "#E3CDB8", "#5E8A5A", 3),
                 (930, 420, "#DCC9A8", "#C8553D", 2), (1350, 300, "#EAD9BE", "#D9A040", 2),
                 (1900, 420, "#E6D2B6", "#3F78B8", 3), (2320, 400, "#E9D2B0", "#5E8A5A", 2))
        for i, (x, w, wall, aw, fl) in enumerate(shops):
            F.blit(build.block(F, w, 120 + 85 * fl, L, floors=fl, bays=max(3, int(w / 100)), seed=80 + i, roof="tile",
                               shop=aw, wall=wall, door=None, fog=0.1), x + w / 2, 798.0)
    with F.layer(0.76):
        for i, x in enumerate((-260.0, 330.0, 1150.0, 1760.0, 2480.0)):
            F.blit(nature.tree(F, "plane", 380.0 + 50 * rnd(90, i), 90 + i, L), x, 806.0, skew=nature.sway(t, 90 + i, 0.006))
    with F.layer(1.0):
        band(F, "p14st", -1500, 3600, 796.0, 1120.0, S.street(796.0, 872.0, 1120.0, 5, pave="#A89478"), relief=True,
             paint=0.7, ao=0.4)


def p14_street(F):
    L = TOWN
    F.light = L
    t = F.t
    look, h = S.T13, S.H13
    door = BUS_X - BUS_W / 2 + BUS_W * 0.07 + BUS_W * 0.86 * 0.86
    x_land, y_land = door + 26.0, 900.0
    # the walk down the street (the hurried walk with a load)
    dist = speed_keys([(WALK0, 0.0), (81.35, 118.0), (90.0, 118.0)])
    hold = Pose(rh=(0.14, -0.8, 0.26))
    g = gait(t, x_land, dist, look, h, face=1, cadence=1.5, hold="r", base=hold, lean=0.04)
    cx = 960.0 + 0.62 * _soft(g.d - 70.0, 50.0)
    F.cam = Cam(cx, 575.0, 1.1)
    _street_world(F, L)
    with F.layer(1.0):
        F.blit(build.bus_stop(F, 250.0, L, seed=2), 1290.0, 880.0)
        _bus(F, L, t)
        # down the step (77.9 .. 78.55), then looking about, then the walk
        u = smooth((t - 77.95) / 0.6)
        stand = Pose(yaw=0.35, rh=(0.14, -0.8, 0.26))
        drop = bump(t, 77.95, 78.2, 78.3, 78.7)
        hy = keys(t, [(79.3, 0.0), (79.75, -1.1), (80.15, -1.0), (80.5, 0.95), (80.9, 0.4), (81.3, 0.0)])
        hp = keys(t, [(79.3, 0.0), (79.75, -0.05), (80.5, -0.08), (81.2, 0.0)])
        shift = bump(t, 80.25, 80.45, 80.5, 80.75)
        stand = stand.but(hy=hy, hp=hp, pu=-0.12 * drop - 0.05 * shift, lean=0.12 * drop + 0.1 * shift,
                          brow=0.3 * bump(t, 79.6, 79.9, 80.6, 81.0))
        stand = alive(stand, t, 14, 0.6)
        w = smooth((t - (WALK0 - 0.15)) / 0.45)
        P = mixp(stand, g.pose.but(hy=g.pose["hy"] + 0.4 * hy * (1 - w)), w)
        x = lerp(door + 4.0, x_land, u) if t < WALK0 else g.x
        y = lerp(ROAD_Y - BUS_W * 0.062 * 1.45, y_land, u)

        def basin(R, J):
            hx, hy_ = J["handr"]
            props.basin(R, float(hx) + 4.0, float(hy_) + 2.0, 50.0)
        figure(F, x, y, h, P, look, seed=14, props={"hand_r": basin}, pad=0.1)
    with F.layer(1.3):
        band(F, "p14fr", -2000, 4000, 900.0, 1300.0, S.hedge(1095.0, 97, col="#3E6A3A"), relief=True, paint=1.2, rim=1.4)
    with F.layer(1.32):
        F.blit(nature.bush(F, 360.0, 150.0, 95, L, leaf="#3E6A3A"), 80.0, 1170.0, blur=2.5)
        F.blit(build.lamp_post(F, 640.0, L, col="#3A4048"), 1990.0, 1200.0, blur=2.0)
        F.blit(nature.bush(F, 300.0, 120.0, 96, L, leaf="#466E3E"), 2140.0, 1180.0, blur=2.5)
    with F.screen():
        fx.rays(F, 1560.0 - (cx - 960.0) * 0.0, 210.0, L, n=8, a=0.09)
        fx.motes(F, 50, (0, 200, 1920, 900), L, a=0.45, seed=14)
        fx.birds(F, 3, (200, 120, 1700, 260), a=0.5, seed=14, size=6.0, speed=30.0)


# ---------------------------------------------------------------------------------------------
# P15: the dorm at night (82.59 to 89.75)
# ---------------------------------------------------------------------------------------------
FLOOR = 975.0
BUNK_X, BUNK_W, BUNK_H = 960.0, 290.0, 300.0
WIN15 = (1170.0, 300.0, 1390.0, 620.0)
DOOR15 = 1800.0


def _dorm(F, L, t):
    """The room, the other bunks and their sleepers, the window and the moonlight, the corridor's
    warm light at the door."""
    wl, wt, wr, wb = WIN15
    with F.layer(1.0):
        with room.through(F, wl, wt, wr, wb):
            nature.sky(F, 200.0, 700.0, L)
            nature.stars(F, 30, wl, wr, wt, wb - 120, a=0.8, seed=15)
            nature.moon(F, wr - 62.0, wt + 70.0, 20.0)
            F.blit(build.block(F, 320, 170, L, floors=3, bays=5, seed=151, lit=0.2, fog=0.35, door=None), wl + 70.0, wb + 40.0)
            F.blit(nature.tree(F, "round", 230.0, 152, L, fog=0.25), wr - 10.0, wb + 70.0)
        F.blit(room.shell(F, "dorm15", 2350.0, 1010.0, L, wall="#CFC9B8", floor="#8E765C", floor_h=190.0,
                          wainscot="#6E8E80", holes=[(wl + 200.0, wt - 140.0, wr + 200.0, wb - 140.0)], seed=15), -200.0, 140.0)
        F.blit(room.door(F, 120.0, 260.0, L, col="#7A6A58", glass=True), DOOR15, FLOOR - 12.0)
        # the corridor's light: through the door's pane and under it
        glow(F.c, DOOR15, FLOOR - 196.0, 90.0, (1.0, 0.78, 0.48), 0.35, ADD, 2.0, sy=1.3)
        glow(F.c, DOOR15, FLOOR - 12.0, 260.0, (1.0, 0.74, 0.44), 0.3, SCREEN, 1.8, sy=0.18)
        F.blit(S.wall_things(F, L), 0.0, 0.0)
        # moonlight through the window: down the wall and across the floor
        room.sun_patch(F, [(wl, wb + 10), (wr, wb + 10), (wr - 150, FLOOR - 30), (wl - 150, FLOOR - 30)],
                       col=(0.6, 0.72, 1.0), a=0.2, blur=12.0)
        room.sun_patch(F, [(wl - 160, FLOOR - 20), (wr - 160, FLOOR - 20), (wr - 420, 1130), (wl - 420, 1130)],
                       col=(0.6, 0.72, 1.0), a=0.3, blur=16.0)
        glow(F.c, (wl + wr) / 2, (wt + wb) / 2, 420.0, (0.55, 0.68, 1.0), 0.22, SCREEN, 1.8)
        for i, (bx, seed) in enumerate(((170.0, 1), (520.0, 2), (1520.0, 3))):
            F.blit(room.bunk(F, 290.0, 330.0, L, seed=seed, sheet="#6F8CB0", blanket="#B8986C"), bx, FLOOR)
            for j, top in enumerate((-119.0, -271.0)):
                if (i + j) % 3 != 2:
                    F.blit(S.head_on_pillow(F, L, hair="#2B2321", skin=("#F0CFAE", "#EBC7A8", "#F2D2B6")[(i + j) % 3]),
                           bx - 145.0 + 0.19 * 290.0, FLOOR + top - 32.0)
            F.blit(props.standing(F, f"basin{i % 2}", 70, 40, lambda R, i=i: props.basin(R, 0, -16, 46,
                                                                                         col="#E6E1D6" if i % 2 else "#D9D6CE")),
                   bx + 64.0, FLOOR + 8.0)


def _dorm_front(F, L, t):
    """Dark things nearer than the bunks: a stool with a thermos at the left, a chair with a
    jacket over it at the right (out of focus)."""
    with F.layer(1.25):
        F.blit(S.front_things(F, L), 0.0, 0.0, blur=2.5)


def _lie_pose(t: float) -> Pose:
    """Lying awake on his back, the egg turning in his fingers."""
    a = math.sin(t * 1.3)
    return Pose(yaw=math.pi / 2, lh=(0.36 + 0.03 * a, -0.4, 0.02), rh=(0.42 - 0.02 * a, -0.36 + 0.02 * math.cos(t * 1.1), 0.02),
                lf=(0.0, 0.0), rf=(0.0, 0.0), hp=0.0)


def p15_dorm(F):
    L = MOON
    F.light = L
    t = F.t
    look, h = S.T13N, S.H13
    F.cam = Cam.path(t, [(SHOT[15] - 1.0, Cam(960.0, 640.0, 1.1)), (83.2, Cam(960.0, 640.0, 1.1)),
                         (89.2, Cam(935.0, 760.0, 1.7))]).drift(t, 1.5, 15)
    _dorm(F, L, t)
    spr, up_y, lo_y, lad = S.hero_bunk(F, BUNK_W, BUNK_H, L)
    up_y += FLOOR
    lo_y += FLOOR
    lad += BUNK_X
    l = BUNK_X - BUNK_W / 2
    with F.layer(1.0):
        F.blit(spr, BUNK_X, FLOOR)
        # the friend below, under his quilt, awake too
        shake = bump(t, 84.4, 84.8, 87.6, 88.4)
        pal_P = alive(Pose(yaw=math.pi / 2, lh=(0.1, -0.9, 0.05), rh=(0.1, -0.9, 0.05)), t, 31, 0.5)
        pal_P = pal_P.but(hy=-1.0 * smooth((t - 88.3) / 0.5), eye=0.9, hp=0.0)
        S.turned(F, l + 34.0 + (HEIGHT["pal13"] - 72.0), lo_y - 21.0, HEIGHT["pal13"], pal_P, PAL, -math.pi / 2, seed=31)
        q = S.quilt(F, 214.0, L, "#B8986C", 2, key="q_pal", thick=1.5)
        F.blit(q, l + 180.0, lo_y + 4.0, sy=1.0 + 0.03 * shake * math.sin(t * 17.0), rot=0.004 * shake * math.sin(t * 13.0))
        _him_in_bunk(F, L, t, look, h, l, up_y, lo_y, lad)
    _dorm_front(F, L, t)


def _him_in_bunk(F, L, t, look, h, l, up_y, lo_y, lad):
    """Lying awake, sitting up, down the ladder, onto the edge of the bunk below, the egg halved."""
    from bc.kit.figure import build_of
    B = build_of(look)
    leg = B.leg * h
    td = B.td * h
    pel_lie = (l + 26.0 + (h - leg), up_y - td)
    lie = _lie_pose(t)
    lie = lie.but(hy=-0.8 * bump(t, 84.9, 85.3, 85.9, 86.2), blink=alive(lie, t, 21)["blink"],
                  breath=alive(lie, t, 21)["breath"])
    longsit = Pose(yaw=math.pi / 2, pu=-0.9, lf=(0.95, 0.0), rf=(0.92, 0.0), lean=0.12, la=0.3, ra=0.3,
                   lh=(0.5, -0.45, 0.04), rh=(0.55, -0.4, 0.04))
    edge = sit(look, seat=1.25, feet=0.3, lean=0.06, base=Pose(yaw=0.35)).but(lh=(0.42, -0.5, 0.04), rh=(0.48, -0.46, 0.04))
    hang = Pose(yaw=math.pi, lf=(0.05, 0.3), rf=(-0.02, 0.0), lh=(0.12, 0.62, 0.06), rh=(0.12, 0.78, 0.06), lean=0.05)
    seat = (FLOOR - lo_y) / leg - 0.09
    sitlow = sit(look, seat=seat, feet=0.34, lean=0.12, base=Pose(yaw=TAU - 1.0))
    ang = -math.pi / 2 * (1.0 - smooth((t - 85.75) / 0.7))
    # where the pelvis is and the pose, key by key
    pel_long = (pel_lie[0], up_y - 0.1 * leg)
    pel_edge = (l + 68.0, up_y - 0.12 * leg)
    pel_hang = (lad + 2.0, up_y - 10.0)
    pel_floor = (lad + 6.0, FLOOR - leg)
    pel_sit = (l + 150.0, lo_y)
    if t < 86.45:
        w = smooth((t - 85.75) / 0.7)
        P = mixp(lie, longsit, w)
        px, py = lerp(pel_lie[0], pel_long[0], w), lerp(pel_lie[1], pel_long[1], w)
    elif t < 87.0:
        w = smooth((t - 86.45) / 0.55)
        P = mixp(longsit, edge, w)
        px, py = lerp(pel_long[0], pel_edge[0], w), lerp(pel_long[1], pel_edge[1], w)
    elif t < 87.35:
        w = smooth((t - 87.0) / 0.35)
        P = mixp(edge, hang, w)
        px, py = lerp(pel_edge[0], pel_hang[0], w), lerp(pel_edge[1], pel_hang[1], w) + 30.0 * math.sin(math.pi * w)
    elif t < 87.85:
        w = (t - 87.35) / 0.5
        st = math.sin(w * math.pi * 3.0)
        P = hang.but(lf=(0.05, 0.3 * (0.5 + 0.5 * st) * (1 - w)), rf=(-0.02, 0.3 * (0.5 - 0.5 * st) * (1 - w)),
                     lh=(0.12, 0.62 - 0.2 * w + 0.08 * st, 0.06), rh=(0.12, 0.78 - 0.3 * w - 0.08 * st, 0.06))
        px, py = lerp(pel_hang[0], pel_floor[0], smooth(w)), lerp(pel_hang[1], pel_floor[1], smooth(w))
    else:
        w = smooth((t - 87.85) / 0.4)
        end = Pose(hang).but(lf=(0.05, 0.0), rf=(-0.02, 0.0), lh=(0.12, 0.24, 0.06), rh=(0.12, 0.18, 0.06))
        cr = crouch(look, 0.35, base=Pose(yaw=TAU - 0.4))
        if w < 1.0:
            P = mixp(end, cr, w)
            px, py = lerp(pel_floor[0], pel_sit[0], w), pel_floor[1] + 18.0 * math.sin(math.pi * w)
        else:
            w2 = smooth((t - 88.25) / 0.25)
            P = mixp(cr, sitlow, w2)
            px = pel_sit[0]
            py = lerp(pel_floor[1] + 0.0, pel_sit[1], w2)
        # the egg: tapped on the rail at 88.08, halved, half held out to the friend
        tap = bump(t, 87.95, 88.06, 88.08, 88.2)
        if t > 88.25:
            hold_out = smooth((t - 88.45) / 0.55)
            P = P.but(lh=(0.36, -0.42, 0.05), rh=(lerp(0.38, 0.86, hold_out), lerp(-0.4, -0.12, hold_out), 0.06),
                      hy=-0.25 * hold_out, hp=0.1)
        else:
            P = P.but(rh=(0.4, -0.38 - 0.25 * tap, 0.05), lh=(0.38, -0.42, 0.05))
        P = alive(P, t, 22, 0.5)
    whole = t < 88.15

    def held(R, J):
        hx, hy_ = J["handr"]
        if whole:
            S.egg_at(R, float(hx) + 2.0, float(hy_) - 3.0, 12.0, rot=t * 0.9)
        else:
            S.half_egg(R, float(hx) + 3.0, float(hy_) - 3.0, 12.0)

    def held_l(R, J):
        if not whole:
            hx, hy_ = J["handl"]
            S.half_egg(R, float(hx) + 2.0, float(hy_) - 3.0, 12.0)
    S.turned(F, px, py, h, P, look, ang, seed=21, props={"hand_r": held, "hand_l": held_l}, pad=0.1)
    # his quilt: over his legs while he lies, pushed back once he sits on the edge
    k = smooth((t - 86.5) / 0.4)
    q1 = S.quilt(F, 175.0, L, "#6F8CB0", 5, key="q_him", thick=1.25)
    q2 = S.quilt(F, 120.0, L, "#6F8CB0", 6, key="q_him2")
    if k < 1.0:
        F.blit(q1, pel_lie[0] + 70.0, up_y + 4.0, a=1.0 - k)
    if k > 0.0:
        F.blit(q2, l + BUNK_W - 70.0, up_y + 6.0, a=k, sy=0.8)


# ---------------------------------------------------------------------------------------------
# P16: the dorm block awake at night (89.75), then the roof four years on (93.07 to 96.12)
# ---------------------------------------------------------------------------------------------
NIGHT = LIGHTS["night"].but(key=(0.38, 0.46, 0.8), amb=(0.15, 0.18, 0.34), bloom=0.95, vignette=0.55)
ROOF = LIGHTS["sunset"].but(dir=(0.86, -0.22, 0.45), bloom=0.9)
BLOCK = (960.0, 1010.0, 1440.0, 780.0, 5, 11)        # x, foot y, w, h, floors, bays


def p16_block(F):
    L = NIGHT
    F.light = L
    t = F.t
    F.cam = Cam.path(t, [(88.7, Cam(960.0, 660.0, 0.9)), (89.9, Cam(960.0, 660.0, 0.9)),
                         (94.2, Cam(960.0, 380.0, 0.9))]).drift(t, 1.2, 16)
    bx, by, bw, bh, fl, bays = BLOCK
    with F.layer(0.0):
        nature.sky(F, -500.0, 760.0, L)
        nature.stars(F, 160, -300, 2200, -500, 560, a=0.9, seed=16)
        nature.moon(F, 300.0, 120.0, 24.0)
    with F.layer(0.1):
        band(F, "p16m", -2000, 4000, 440, 800, nature.mountains(L, 780.0, 150.0, 161, hexc("#1E2A52"), wl=700.0),
             relief=True, fog=0.4, paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
    with F.layer(0.5):
        for i, x in enumerate((-300.0, 160.0, 1720.0, 2180.0)):
            F.blit(build.block(F, 380, 300 + 60 * (i % 2), L, floors=4, bays=5, seed=162 + i, lit=0.35, fog=0.2,
                               door=None, roof="tile" if i % 2 else "flat"), x, 960.0)
        for i, x in enumerate((-60.0, 420.0, 1480.0, 1990.0)):
            F.blit(nature.tree(F, "round", 300.0, 166 + i, L, fog=0.15), x, 968.0)
    with F.layer(1.0):
        band(F, "p16y", -2000, 4000, 990.0, 1400.0, S.yard(996.0, 1400.0, 16, col="#5E5A62", grass="#2E4A3A"),
             relief=True, paint=0.8)
        F.blit(build.block(F, bw, bh, L, floors=fl, bays=bays, seed=16, wall="#DCD4C2", corridor=True, door=0.5), bx, by)
        S.window_glows(F, bx, by, bw, bh, fl, bays, t, 89.85, 92.7, seed=16, share=0.88)
        glow(F.c, bx, by - 80.0, 120.0, (1.0, 0.8, 0.5), 0.4, ADD, 2.0)
    with F.layer(1.3):
        F.blit(nature.tree(F, "plane", 900.0, 168, L, leaf="#1E3A30"), -260.0, 1500.0, blur=3.0,
               skew=nature.sway(t, 168, 0.004))
        F.blit(nature.tree(F, "plane", 820.0, 169, L, leaf="#1E3A30"), 2260.0, 1500.0, blur=3.0,
               skew=nature.sway(t, 169, 0.004))
    with F.screen():
        fx.fireflies(F, 6, (0, 820, 1920, 1060), a=0.5, seed=16)


def p16_roof(F):
    """Four years on: the two on the roof's edge at sunset, one pair of earphones between them."""
    L = ROOF
    F.light = L
    t = F.t
    F.cam = Cam.path(t, [(92.0, Cam(960.0, 660.0, 1.0)), (95.6, Cam(960.0, 540.0, 1.0))]).drift(t, 1.0, 17)
    with F.layer(0.0):
        nature.sky(F, -400.0, 700.0, L)
        nature.sun(F, 1640.0, 610.0, 30.0, L)
        nature.clouds(F, [(420, 300, 700, 110, "bank", 171), (1300, 220, 820, 120, "bank", 172),
                          (1820, 470, 500, 70, "bank", 173), (60, 470, 400, 60, "bank", 174)], L, drift=2.5)
    with F.layer(0.06):
        band(F, "p16rm", -2000, 4000, 420, 720, nature.mountains(L, 700.0, 150.0, 175, shade(mix(L.sky[1], L.haze, 0.5), -0.05),
                                                                wl=900.0), relief=True, fog=0.5, paint=2.0, ao=0.3,
             shadow=0.3, rim=0.8)
    with F.layer(0.16):
        band(F, "p16rh", -2000, 4000, 620, 760, nature.hills(L, 730.0, 60.0, 176, hexc("#7A6E78"), wood=hexc("#6E6474")),
             relief=True, fog=0.4, paint=1.4)
        nature.mist(F, 730.0, 20.0, a=0.4, seed=17)
    with F.layer(0.3):
        for i in range(10):
            x = 300.0 + i * 260.0 + 90.0 * rnd(177, i)
            F.blit(build.block(F, 200 + 70 * rnd(178, i), 110 + 60 * rnd(179, i), L, floors=3, bays=4, seed=180 + i,
                               roof="tile" if i % 3 else "flat", lit=0.12 + 0.3 * smooth((t - 93.5) / 2.0), fog=0.3,
                               door=None), x, 760.0)
    with F.layer(0.5):
        for i in range(8):
            x = 500.0 + i * 330.0 + 120.0 * rnd(190, i)
            F.blit(build.block(F, 280 + 90 * rnd(191, i), 170 + 60 * rnd(192, i), L, floors=3, bays=4, seed=193 + i,
                               roof="tile", lit=0.1 + 0.25 * smooth((t - 94.0) / 2.0), fog=0.15, door=None,
                               wall=("#E9D2B0", "#E3CDB8", "#EFE3CC")[i % 3]), x, 900.0)
            F.blit(nature.tree(F, "round", 170.0, 200 + i, L, fog=0.12), x + 200.0, 905.0)
    with F.layer(0.72):
        for i in range(6):
            x = 900.0 + i * 420.0 + 140.0 * rnd(210, i)
            F.blit(build.block(F, 360 + 80 * rnd(211, i), 220 + 50 * rnd(212, i), L, floors=3, bays=4, seed=213 + i,
                               roof="tile", lit=0.2 * smooth((t - 94.5) / 2.0), fog=0.05, door=None,
                               wall=("#EFE3CC", "#E9D2B0", "#E3CDB8")[i % 3]), x, 1110.0)
            F.blit(nature.tree(F, "plane", 300.0, 220 + i, L), x + 250.0, 1120.0)
    with F.layer(1.0):
        F.blit(S.roof_edge(F, L), 0.0, 0.0)
        _two_on_the_roof(F, L, t)
    with F.screen():
        fx.rays(F, 1640.0, 610.0 - (F.cam.cy - 540.0) * 0.0, L, n=8, a=0.12)
        fx.birds(F, 5, (300, 260, 1500, 420), a=0.55, seed=17, size=7.0, speed=26.0, vee=True)
        fx.motes(F, 40, (0, 300, 1920, 1000), L, a=0.4, seed=17)


EDGE_Y = 694.0


def _two_on_the_roof(F, L, t):
    """Him and the friend at seventeen, legs over the edge, the earphones' cord between them."""
    look, h = S.T17, S.H17
    P = sit(look, seat=1.45, feet=0.62, lean=0.08, base=Pose(yaw=1.15), hands="knees")
    P = alive(P.but(hy=0.15, hp=-0.05), t, 41, 0.8)
    Q = sit(PAL17, seat=1.45, feet=0.6, lean=-0.06, base=Pose(yaw=1.05), hands="knees")
    Q = Q.but(lh=(-0.35, -0.8, 0.3), rh=(-0.3, -0.82, 0.32))
    Q = alive(Q.but(hy=0.25 + 0.2 * math.sin(t * 0.7), hp=-0.08), t, 42, 0.9)
    # their legs swing a little, out of time with each other
    sw = 0.06 * math.sin(t * 1.9)
    P = P.but(lf=(P["lf"][0] + sw, P["lf"][1]), rf=(P["rf"][0] - sw, P["rf"][1]))
    sw2 = 0.06 * math.sin(t * 1.6 + 1.0)
    Q = Q.but(lf=(Q["lf"][0] - sw2, Q["lf"][1]), rf=(Q["rf"][0] + sw2, Q["rf"][1]))
    K = S.turned(F, 1000.0, EDGE_Y - 4.0, HEIGHT["pal17"], Q, PAL17, 0.0, seed=42)
    J = S.turned(F, 1085.0, EDGE_Y - 4.0, h, P, look, 0.0, seed=41)
    a = J["head"] + np.array([-0.15 * J["R"], 0.4 * J["R"]])
    b = K["head"] + np.array([0.3 * K["R"], 0.4 * K["R"]])
    import skia
    from bc.kit.core import sk
    pa = skia.Path()
    mid = (a + b) / 2
    pa.moveTo(*a)
    pa.cubicTo(a[0] - 4, a[1] + 50, mid[0] + 8, mid[1] + 70, mid[0], mid[1] + 72)
    pa.cubicTo(mid[0] - 8, mid[1] + 70, b[0] + 4, b[1] + 50, b[0], b[1])
    p = skia.Paint(AntiAlias=True, Color=sk((0.96, 0.95, 0.92), 0.95), StrokeWidth=1.8)
    p.setStyle(skia.Paint.kStroke_Style)
    F.c.drawPath(pa, p)
    for q in (a, b):
        F.c.drawCircle(float(q[0]), float(q[1]), 3.2, skia.Paint(AntiAlias=True, Color=sk((0.98, 0.98, 0.96))))


# ---------------------------------------------------------------------------------------------
# P17: the classroom at night, the calendar (96.12 to 100.36)
# ---------------------------------------------------------------------------------------------
TUBES = LIGHTS["tubes"].but(key=(1.0, 1.04, 1.06), amb=(0.42, 0.46, 0.56), warm=0.0, bloom=0.6)
CAL = (1590.0, 470.0)


def p17_class(F):
    L = TUBES
    F.light = L
    t = F.t
    F.cam = Cam.path(t, [(95.0, Cam(1010.0, 640.0, 1.08)), (101.5, Cam(1090.0, 630.0, 1.14))]).drift(t, 1.0, 18)
    with F.layer(1.0):
        for (wl, wr) in ((560.0, 820.0), (980.0, 1240.0)):
            with room.through(F, wl, 300.0, wr, 640.0):
                nature.sky(F, 200.0, 700.0, LIGHTS["night"])
                nature.stars(F, 14, wl, wr, 300, 520, a=0.6, seed=int(wl))
                F.blit(build.block(F, 300, 200, LIGHTS["night"], floors=3, bays=5, seed=int(wl) + 1, lit=0.4, fog=0.3,
                                   door=None), (wl + wr) / 2, 720.0)
        F.blit(room.shell(F, "class17", 2400.0, 1010.0, L, wall="#E2DED0", floor="#A08262", floor_h=190.0,
                          wainscot="#76998A", holes=[(760.0, 180.0, 1020.0, 520.0), (1180.0, 180.0, 1440.0, 520.0)],
                          seed=17), -200.0, 120.0)
        F.blit(room.board(F, 560.0, 220.0, L, seed=17, marks=1.2), 220.0, 720.0)
        F.blit(room.door(F, 130.0, 280.0, L, col="#8A6A4E"), 1760.0, 945.0)
        left = 6 if t < 96.82 else 5
        F.blit(S.calendar(F, L, left), *CAL)
        for x0, x1 in ((180.0, 620.0), (840.0, 1280.0), (1500.0, 1940.0)):
            room.tube_light(F, x0, x1, 196.0, a=1.0)
        # the back row at their desks, walled in by books, all bent the same way
        for i, x in enumerate((420.0, 700.0, 980.0, 1260.0)):
            _student(F, L, t, x, 950.0, i, stack=0.9 + 0.5 * rnd(170, i))
        _tear(F, L, t)
    with F.layer(1.16):
        for i, x in enumerate((120.0, 520.0, 920.0, 1320.0, 1720.0)):
            F.blit(room.desk(F, 150.0, 104.0, L, seed=175 + i, stack=1.1 + 0.6 * rnd(176, i), col="#9A7452"), x, 1100.0,
                   blur=2.5)


def _student(F, L, t, x, y, i, stack=1.0, facing=-1, desk_w=130.0, look=None, writing=1.0, head_down=1.0):
    """A pupil at a desk side on, bent over it (head_down 0 sits up), writing."""
    look = look or S.classmate(i)
    h = HEIGHT["teen17"] - 6.0 * rnd(i, 3)
    F.blit(room.chair(F, 104.0, L, facing=facing), x - facing * 6.0, y)
    F.blit(room.desk(F, desk_w, 100.0, L, seed=170 + i, stack=stack, col="#A87E56"), x + facing * 92.0, y)
    base = Pose(yaw=facing * math.pi / 2)
    P = sit(look, seat=0.56, feet=0.5, lean=0.1, base=base)
    down = head_down
    wr = writing * (0.03 * math.sin(t * 7.0 + i) + 0.015 * math.sin(t * 11.3 + 2 * i))
    P = P.but(lean=lerp(0.08, 0.42, down), hp=lerp(-0.05, 0.55, down), rh=(0.62 + wr, -0.12 + 0.5 * wr, 0.12),
              lh=(0.55, -0.2, 0.08))
    P = alive(P, t, 60 + i, 0.6)
    return figure(F, x, y, h, P, look, seed=60 + i)


def _tear(F, L, t):
    """His hand at the calendar: on the accent (96.82) it tears the top page and brings it down."""
    look, h = S.T17, S.H17
    x, y = 1500.0, 946.0
    k = smooth((t - 96.8) / 0.28)
    P = Pose(yaw=2.05, lean=0.02)
    P = alive(P, t, 43, 0.6)
    top = np.array([CAL[0] + 2.0, CAL[1] + 34.0])
    down = np.array([1520.0, 760.0])
    tgt = top + (down - top) * k + np.array([0.0, -12.0]) * math.sin(math.pi * k)
    look_k = smooth((t - 97.3) / 0.8)
    P = S.reach(look, P.but(hy=0.25 - 0.55 * look_k, hp=-0.25 + 0.5 * look_k), "r", h, x, y, tgt)

    def page(R, J):
        if t >= 96.82:
            hx, hy_ = J["handr"]
            props.paper(R, float(hx) + 4.0, float(hy_) + 18.0, 54.0, rot=0.35 * (1.0 - k) - 0.2, marks=3, seed=4)
    figure(F, x, y, h, P, look, seed=43, props={"hand_r": page}, pad=0.15)


# ---------------------------------------------------------------------------------------------
# P18, P19 and the bell of P20: the exam hall in June (100.36 to 118.64)
# ---------------------------------------------------------------------------------------------
JUNE = LIGHTS["june"].but(bloom=0.45, contrast=1.1, amb=(0.5, 0.52, 0.66), sat=1.12)
FLIP = 100.88                                   # every paper turned over
DRAGON = SHOT[19]                               # the first phrase: the dragonfly at the glass
BOY_IN = 111.7                                  # the second phrase: the boy in the field
HEAD_DOWN = 114.19                              # he lowers his head and writes
BELL = SHOT[20]
HALL_WIN = ((120.0, 400.0), (840.0, 1120.0), (1560.0, 1840.0))
WIN_T, WIN_B = 300.0, 800.0
ME = (1630.0, 905.0)                            # his seat: the back row, by the window


def _field(F, L, t):
    """What the tall windows show: the hot, empty sports field (layer 0.6)."""
    with F.layer(0.0):
        nature.sky(F, -300.0, 640.0, L)
        nature.clouds(F, [(600, 300, 700, 160, "cumulus", 301), (1700, 240, 800, 190, "cumulus", 302)], L, drift=2.0)
    with F.layer(0.6):
        band(F, "p18pop", -1000, 3200, 420, 640, _poplars(L), relief=True, paint=1.0, fog=0.25)
        band(F, "p18fld", -1000, 3200, 600, 1000, S.field_band(612.0, 1000.0, 18), relief=True, paint=0.8)
        F.blit(S.goal(F, L), 1180.0, 700.0)
        # the boy of eight, in his own morning, looking in (BOY_IN .. a little after HEAD_DOWN)
        a = smooth((t - (BOY_IN - 0.6)) / 1.2) * (1.0 - smooth((t - (HEAD_DOWN + 0.6)) / 1.4))
        if a > 0.01:
            P = alive(STAND.but(yaw=-0.35, rh=(0.25, -0.45, 0.2), hp=-0.06), t, 81, 0.7)

            def net(R, J):
                props.net(R, J["handr"], 70.0, -1.25)
            left_self(F, 1490.0, 700.0, 72.0, P, BOY, "boy", a=a, props={"hand_r": net}, pad=0.4)


def _poplars(L):
    def painter(R, xa, xb):
        from bc.kit.nature import grass_tufts
        k0 = int(math.floor(xa / 46.0)) - 2
        for k in range(k0, k0 + int((xb - xa) / 46.0) + 5):
            x = k * 46.0 + 20.0 * rnd(305, k)
            hgt = 120.0 + 70.0 * rnd(306, k)
            with R.part(4.0 + 2.0 * rnd(307, k)):
                R.ball(x, 612.0 - hgt * 0.55, 22.0 + 8.0 * rnd(308, k), hgt * 0.5, mix(hexc("#5E8E4E"), hexc("#7AA25A"), rnd(309, k)),
                       rz=16.0)
            for j in range(6):
                R.dab(x + 14 * (rnd(310 + j, k) - 0.5), 612.0 - hgt * (0.2 + 0.7 * rnd(320 + j, k)), 10, 14, 0.0, 2.5)
        grass_tufts(R, xa, xb, 614.0, 311, "#6E9A4A", hgt=10.0, per=0.2)
    return painter


def _desk_pose(look, h, t, i, down, write, bell, turn=0.0, look_w=0.0, seen=0.0):
    """Sitting at a single desk facing right, the hands on its top (98 high, its near edge 0.25 h
    ahead); down bends the back and the head over the paper, write moves the pen."""
    P = sit(look, seat=0.55, feet=0.5, lean=0.1, base=Pose(yaw=math.pi / 2))
    P = P.but(lean=lerp(0.1, 0.5, down * (1 - look_w)) + 0.04 * look_w,
              hp=lerp(0.1, 0.75, down) * (1 - look_w) - 0.15 * bell - 0.28 * look_w,
              hy=1.15 * look_w, tw=0.18 * look_w, brow=0.5 * seen, eye=1.0 + 0.1 * seen)
    wr = write * (0.012 * math.sin(t * 6.3 + i) + 0.006 * math.sin(t * 10.7 + 2 * i))
    top = 100.0 / h
    P["rh"] = hand_at(look, P, "r", 0.36 + wr, top + 0.01 + 0.5 * wr + 0.08 * turn, 0.1)
    P["lh"] = hand_at(look, P, "l", 0.3, top + 0.01, 0.06)
    return alive(P, t, 80 + i, 0.6)


def _pupil(F, L, t, x, y, h, i, flip_t, look=None, head=None, bell=0.0):
    """One of the many at a single desk, facing the front (right): the paper turned over at
    flip_t, then the head goes down and the pen moves; at the bell (bell 0..1) they sit up."""
    look = look or S.classmate(i)
    l, _t, r, _b = F.view(120.0)
    if x + 200 < l or x - 200 > r:
        return None
    F.blit(room.chair(F, 100.0, L, facing=1), x - 6.0, y)
    F.blit(room.desk(F, 118.0, 98.0, L, seed=300 + i % 4, col="#B88C60"), x + 90.0, y)
    fl = smooth((t - flip_t) / 0.32)
    S.sheet(F, x + 56.0, y - 101.0, 62.0, 12.0, fl, L)
    down = smooth((t - flip_t - 0.25) / 0.45) if head is None else head
    down *= 1.0 - bell
    write = smooth((t - flip_t - 0.7) / 0.5) * (1.0 - bell)
    P = _desk_pose(look, h, t, i, down, write, bell, bump(t, flip_t - 0.1, flip_t + 0.05, flip_t + 0.2, flip_t + 0.45))

    def pen(R, J):
        hx, hy_ = J["handr"]
        props.marker(R, float(hx) + 3.0, float(hy_) - 2.0, 15.0, rot=-1.1, col="#2A3448")
    return figure(F, x, y, h, P, look, seed=80 + i, props={"hand_r": pen})


def _hall(F, L, t):
    _field(F, L, t)
    with F.layer(1.0):
        F.blit(room.shell(F, "hall18", 2700.0, 1100.0, L, wall="#E4DAC6", floor="#B89470", floor_h=250.0,
                          wainscot="#9DB8A8", holes=[(wl + 300.0, WIN_T - 40.0, wr + 300.0, WIN_B - 40.0)
                                                     for wl, wr in HALL_WIN], bars=(2, 3), seed=18), -300.0, 40.0)
        room.clock(F, 1340.0, 420.0, 34.0, t, L, rate=0.25)
        for wl, wr in HALL_WIN:
            room.sun_patch(F, [(wl, WIN_B + 4), (wr, WIN_B + 4), (wr + 150, 960), (wl + 150, 960)],
                           col=(1.0, 0.94, 0.78), a=0.22, blur=10.0)
            glow(F.c, (wl + wr) / 2, (WIN_T + WIN_B) / 2, 330.0, (1.0, 0.97, 0.88), 0.12, SCREEN, 1.6)
        # the proctor at the back, hands behind her back
        Pp = alive(STAND.but(yaw=0.9, lh=(-0.25, -0.85, 0.12), rh=(-0.25, -0.85, 0.12)), t, 90, 0.7)
        figure(F, 60.0, 905.0, HEIGHT["adult"] - 10.0, Pp, PROCTOR, seed=90)


def p18_exam(F):
    """P18 wide and still, the slow push of P19 to his desk by the window, the bell of P20."""
    L = JUNE
    F.light = L
    t = F.t
    F.cam = Cam.path(t, [(99.0, Cam(1000.0, 600.0, 0.98)), (101.6, Cam(1000.0, 600.0, 0.98)),
                         (107.6, Cam(1610.0, 650.0, 1.85))]).drift(t, 1.2, 18)
    _hall(F, L, t)
    bell = smooth((t - BELL) / 0.5)
    rows = ((905.0, 226.0, 0.0, (250.0, 560.0, 850.0, 1170.0, 1360.0)),
            (965.0, 234.0, 150.0, (400.0, 700.0, 1010.0, 1300.0, 1890.0)),
            (1030.0, 242.0, 40.0, (180.0, 540.0, 860.0, 1220.0, 1560.0)))
    with F.layer(1.0):
        k = 0
        for r, (y, h, _off, xs) in enumerate(rows):
            for j, x in enumerate(xs):
                x2 = x + 30.0 * (rnd(400 + r, j) - 0.5)
                ft = FLIP + 0.42 * (x2 - 200.0) / 1700.0 + 0.04 * r
                bl = smooth((t - BELL - 0.08 * j - 0.05 * r) / 0.45)
                _pupil(F, L, t, x2, y, h - 8.0 * rnd(410 + r, j), k, ft, bell=bl)
                k += 1
            if r == 0:
                _me_at_exam(F, L, t)
        # the dragonfly at the glass by him (the first phrase), gone up and away before the bell
        a = smooth((t - DRAGON + 0.3) / 0.5) * (1.0 - smooth((t - 115.2) / 0.6))
        if a > 0.01:
            u = smooth((t - DRAGON + 0.3) / 0.8)
            dx = 1572.0 + 300.0 * (1.0 - u) + 8.0 * math.sin(t * 1.7) - 260.0 * smooth((t - 115.0) / 0.8)
            dy = 606.0 - 70.0 * (1.0 - u) + 6.0 * math.sin(t * 2.3) - 180.0 * smooth((t - 115.0) / 0.8)
            S.dragonfly(F, dx, dy, 26.0, t, face=-1, a=a)
    with F.screen():
        fx.motes(F, 70, (0, 120, 1920, 900), L, a=0.5, seed=18, speed=4.0)


PROCTOR = S.crowd_teacher()


def _me_at_exam(F, L, t):
    """Him by the window: writing; the pen stops at the dragonfly and he looks at the glass; he
    sees the boy; at HEAD_DOWN he bends back to the paper; at the bell he looks up at once."""
    look, h = S.T17, S.H17
    x, y = ME
    look_w = smooth((t - (DRAGON + 0.25)) / 0.6) * (1.0 - smooth((t - HEAD_DOWN) / 0.55))
    look_w = max(look_w, smooth((t - (BELL + 0.05)) / 0.4))
    write = smooth((t - FLIP - 0.7) / 0.5) * (1.0 - smooth((t - DRAGON) / 0.25)) + smooth((t - HEAD_DOWN - 0.4) / 0.5)
    write = clamp(write) * (1.0 - smooth((t - BELL) / 0.2))
    seen = smooth((t - BOY_IN) / 0.6) * (1.0 - smooth((t - HEAD_DOWN) / 0.5))
    F.blit(room.chair(F, 100.0, L, facing=1), x - 6.0, y)
    F.blit(room.desk(F, 118.0, 98.0, L, seed=303, col="#B88C60"), x + 90.0, y)
    fl = smooth((t - (FLIP + 0.4)) / 0.32)
    S.sheet(F, x + 56.0, y - 101.0, 62.0, 12.0, fl, L)
    down = smooth((t - FLIP - 0.6) / 0.45)
    bell = smooth((t - BELL) / 0.4)
    P = _desk_pose(look, h, t, 5, down * (1 - bell), write, bell, look_w=look_w, seen=seen)

    def pen(R, J):
        hx, hy_ = J["handr"]
        props.marker(R, float(hx) + 3.0, float(hy_) - 2.0, 15.0, rot=-1.1, col="#2A3448")
    figure(F, x, y, h, P, look, seed=85, props={"hand_r": pen})


# ---------------------------------------------------------------------------------------------
# P20 (after the bell): the yard under the plane trees, signing the tracksuits (118.64 to 123.08)
# ---------------------------------------------------------------------------------------------
GOLD = LIGHTS["golden"].but(dir=(0.82, -0.36, 0.45), bloom=0.8)


def _yard_world(F, L, t):
    with F.layer(0.0):
        nature.sky(F, -300.0, 720.0, L)
        nature.sun(F, 1760.0, 470.0, 26.0, L, a=0.9)
        nature.clouds(F, [(300, 330, 640, 90, "bank", 501), (1250, 260, 760, 100, "bank", 502)], L, drift=1.5, a=0.8)
    with F.layer(0.35):
        F.blit(build.block(F, 2000, 470, L, floors=4, bays=16, seed=503, wall="#F1ECE2", corridor=True, door=0.45), 900.0, 830.0)
    with F.layer(0.62):
        band(F, "p20hedge", -1500, 3500, 760, 880, S.hedge(842.0, 506), relief=True, paint=1.0)
        for i, (x, kind, hh) in enumerate(((-80.0, "plane", 600.0), (470.0, "round", 430.0), (820.0, "plane", 640.0),
                                           (1460.0, "plane", 560.0), (1780.0, "round", 400.0), (2240.0, "plane", 620.0))):
            F.blit(nature.tree(F, kind, hh, 508 + i, L), x, 852.0, skew=nature.sway(t, 508 + i, 0.005))
        F.blit(room.bench(F, 200.0, 50.0, L), 1120.0, 856.0)
        F.blit(props.standing(F, "bags20", 200, 60, lambda R: (props.bag(R, -60, -60, 40, col="#3E5E8A"),
                                                            props.bag(R, 10, -62, 36, col="#8A4A3E"),
                                                            props.books(R, 50, -50, 40, 18, 3))), 1120.0, 806.0)
    with F.layer(1.0):
        band(F, "p20yard", -1500, 3500, 860.0, 1150.0, S.yard(866.0, 1150.0, 509), relief=True, paint=0.8)
        from bc.kit.paint import oval
        for i, x in enumerate((-160.0, 420.0, 700.0, 1380.0, 1720.0, 2150.0)):
            oval(F.c, x, 905.0 + 30.0 * rnd(513, i), 260.0 + 80.0 * rnd(514, i), 34.0, shade(L.haze, -0.5, 0.7), a=0.22,
                 blur=18.0)


def _pairs(F, L, t):
    """Classmates signing one another's tracksuits in the gold, as small loops (layer 0.85)."""
    with F.layer(0.84):
        for k, (x, y) in enumerate(((330.0, 880.0), (610.0, 888.0), (1330.0, 884.0), (1600.0, 880.0))):
            h = HEIGHT["teen17"] * 0.92
            a_look, b_look = S.classmate(20 + 2 * k), S.classmate(21 + 2 * k)
            A = alive(STAND.but(yaw=-1.35 if k % 2 else 1.35, hy=0.9 * (1 if k % 2 else -1)), t, 520 + k, 0.8)
            fb = -1 if k % 2 else 1
            B = alive(STAND.but(yaw=fb * -1.5 + (math.pi if fb > 0 else 0.0)), t, 530 + k, 0.8)
            ox = 70.0 * fb
            wob = (0.04 * math.sin(t * 3.0 + k), 0.03 * math.sin(t * 4.1 + k))
            B = S.reach(b_look, B, "r", h, x + ox, y, (x + 10.0 * fb + wob[0] * 200, y - h * 0.55 + wob[1] * 200))
            figure(F, x, y, h, A, a_look, seed=520 + k)

            def mk(R, J):
                hx, hy_ = J["handr"]
                props.marker(R, float(hx), float(hy_) - 3.0, 14.0, rot=-0.9)
            figure(F, x + ox, y, h, B, b_look, seed=530 + k, props={"hand_r": mk})


def p20_yard(F):
    L = GOLD
    F.light = L
    t = F.t
    F.cam = Cam.path(t, [(117.5, Cam(950.0, 610.0, 1.3)), (124.0, Cam(985.0, 610.0, 1.36))]).drift(t, 1.0, 20)
    _yard_world(F, L, t)
    _pairs(F, L, t)
    with F.layer(1.0):
        _signing(F, L, t)
    with F.layer(1.3):
        F.blit(nature.bush(F, 420.0, 170.0, 511, L, leaf="#3E6A3A"), 60.0, 1190.0, blur=2.5)
        F.blit(nature.bush(F, 380.0, 150.0, 512, L, leaf="#466E3E"), 1960.0, 1200.0, blur=2.5)
    with F.screen():
        fx.rays(F, 1760.0, 470.0, L, n=9, a=0.13)
        fx.motes(F, 70, (0, 380, 1920, 1000), L, a=0.55, seed=20)


def _signing(F, L, t):
    """The friend draws on his back, he cranes and cannot see; he turns and signs the friend's
    sleeve."""
    look, h = S.T17, S.H17
    x, y = 900.0, 912.0
    fx_, fh = 1020.0, HEIGHT["pal17"]
    turn = smooth((t - 121.0) / 0.6)
    yaw = -math.pi / 2 + math.pi * turn
    crane = bump(t, 119.3, 119.7, 120.1, 120.4) - bump(t, 120.35, 120.65, 120.9, 121.1)
    P = Pose(yaw=yaw, hy=1.25 * crane, tw=0.35 * crane, hp=0.1 * abs(crane), lean=-0.04 * abs(crane),
             lf=(0.03 + 0.08 * bump(t, 121.0, 121.2, 121.25, 121.5), 0.05 * bump(t, 121.0, 121.15, 121.2, 121.4)),
             rf=(-0.03 - 0.05 * bump(t, 121.2, 121.4, 121.45, 121.7), 0.04 * bump(t, 121.25, 121.4, 121.45, 121.6)))
    P = alive(P, t, 44, 0.8)
    draw_k = smooth((t - 118.7) / 0.4) * (1.0 - smooth((t - 120.8) / 0.4))
    sleeve = smooth((t - 121.4) / 0.4)
    Q = alive(STAND.but(yaw=-math.pi / 2, hy=-0.1 + 0.3 * sleeve, hp=0.25 * draw_k), t, 45, 0.8)
    # the friend's marker on his back: slow loops over his shoulder blades
    back = np.array([x + 0.1 * h, y - 0.62 * h])
    loop = np.array([16.0 * math.sin(t * 2.6), 12.0 * math.sin(t * 3.7)])
    if draw_k > 0.01:
        Q = S.reach(PAL17, Q, "r", fh, fx_, y, back + loop)
        Q = mixp(alive(STAND.but(yaw=-math.pi / 2), t, 45, 0.8), Q, draw_k)
    if sleeve > 0.01:
        Q = Q.but(lh=(lerp(0.02, 0.72, sleeve), lerp(-0.97, -0.32, sleeve), 0.12))
    sign_k = smooth((t - 121.75) / 0.4)
    if sign_k > 0.01:
        wrist = S.joint(fx_, y, fh, Q, PAL17, "wrl")
        elb = S.joint(fx_, y, fh, Q, PAL17, "elbl")
        tgt = (wrist + elb) / 2 + np.array([10.0 * math.sin(t * 5.0), 6.0 * math.sin(t * 7.3) - 6.0])
        P = mixp(P, S.reach(look, P, "r", h, x, y, tgt), sign_k)
    n_marks = int(clamp((t - 118.8) / 2.0) * 9)

    def marks(R, J):
        if n_marks <= 0 or yaw > 0.4:
            return
        ch = J["chest"]
        import skia
        from bc.kit.core import sk
        pm = skia.Paint(AntiAlias=True, Color=sk((0.12, 0.12, 0.16), 0.8), StrokeWidth=1.8)
        pm.setStyle(skia.Paint.kStroke_Style)
        pm.setStrokeCap(skia.Paint.kRound_Cap)
        for i in range(n_marks):
            cx = float(ch[0]) + 0.06 * h + 10.0 * (rnd(46, i) - 0.5)
            cy = float(ch[1]) - 4.0 + 22.0 * (rnd(47, i) - 0.3)
            pa = skia.Path()
            pa.addArc(skia.Rect.MakeLTRB(cx - 5, cy - 4, cx + 5, cy + 4), 360 * rnd(48, i), 200 + 120 * rnd(49, i))
            R.c.drawPath(pa, pm)

    def pen(R, J):
        hx, hy_ = J["handr"]
        props.marker(R, float(hx), float(hy_) - 3.0, 15.0, rot=-0.9)
    figure(F, fx_, y, fh, Q, PAL17, seed=45, props={"hand_r": pen})
    figure(F, x, y, h, P, look, seed=44, props={"front": marks, "hand_r": pen if sign_k > 0.01 else (lambda R, J: None)})


# ---------------------------------------------------------------------------------------------
# P21: the school gate at golden hour, "see you" (123.08 to 127.53)
# ---------------------------------------------------------------------------------------------
LOW = LIGHTS["golden"].but(dir=(0.9, -0.2, 0.4), key=(1.46, 1.06, 0.7), bloom=0.85)
HOLD = 125.31                                    # the held breath


def p21_gate(F):
    L = LOW
    F.light = L
    t = F.t
    F.cam = Cam(980.0, 560.0, 1.0).drift(t, 1.0, 21)
    with F.layer(0.0):
        nature.sky(F, -300.0, 700.0, L)
        nature.sun(F, 1700.0, 560.0, 28.0, L)
        nature.clouds(F, [(260, 360, 700, 90, "bank", 601), (1300, 300, 900, 110, "bank", 602),
                          (1850, 500, 400, 60, "bank", 603)], L, drift=1.5, a=0.85)
    with F.layer(0.1):
        band(F, "p21h", -1500, 3500, 600, 760, nature.hills(L, 736.0, 60.0, 604, hexc("#8E8070"), wood=hexc("#7E7466")),
             relief=True, fog=0.45, paint=1.4)
    with F.layer(0.4):
        F.blit(build.block(F, 1500, 420, L, floors=4, bays=12, seed=605, wall="#F1ECE2", corridor=True, door=0.5), 520.0, 800.0)
        for i, x in enumerate((1500.0, 1800.0, 2100.0)):
            F.blit(build.block(F, 300, 180 + 40 * (i % 2), L, floors=3, bays=4, seed=606 + i, roof="tile", fog=0.15, door=None,
                               lit=0.2), x, 800.0)
    with F.layer(0.7):
        for i, x in enumerate((-100.0, 420.0, 1500.0, 2000.0)):
            F.blit(nature.tree(F, "plane", 520.0, 610 + i, L), x, 840.0, skew=nature.sway(t, 610 + i, 0.006))
    with F.layer(1.0):
        band(F, "p21st", -1500, 3600, 836.0, 1150.0, S.street(836.0, 856.0, 1150.0, 21, pave="#B09A7E"), relief=True,
             paint=0.7, ao=0.4)
        F.blit(S.school_gate(F, L), 0.0, 0.0)
        _see_you(F, L, t)
    with F.layer(1.3):
        band(F, "p21fr", -2000, 4000, 900.0, 1300.0, nature.fringe(L, 1160.0, 130.0, 615, col="#3E6038", ferns=0.6),
             relief=True, paint=1.0, rim=1.6)
    with F.screen():
        fx.rays(F, 1700.0, 560.0, L, n=10, a=0.15)
        fx.motes(F, 60, (0, 300, 1920, 1000), L, a=0.55, seed=21)
        wind = smooth((t - HOLD) / 0.5) * (1.0 - smooth((t - 126.7) / 0.8))
        if wind > 0.01:
            fx.falling(F, 7, (0, 600, 1920, 1000), a=0.8 * wind, seed=21, speed=30.0, size=6.0, wind=-160.0,
                       col=("#9AB04A", "#C8B04A", "#7E9A3E"))


def _see_you(F, L, t):
    """The friend goes left pushing his bicycle and lifts one hand without turning; he goes right,
    stops alone in the held breath, does not look back, walks on."""
    # the friend
    fh = HEIGHT["pal17"]
    fd = speed_keys([(123.0, 0.0), (123.7, 70.0), (130.0, 70.0)])
    g = gait(t, 900.0, fd, PAL17, fh, face=-1, hold="lr", base=Pose(lh=(0.45, -0.45, 0.1), rh=(0.45, -0.45, 0.1)))
    r = 46.0
    bx = g.x - 70.0
    roll = -fd(t) / r
    geo = S.bike_geom(bx, 905.0, r, roll, -1)
    Q = g.pose.but(yaw=-math.pi / 2)
    Q = S.reach(PAL17, Q, "l", fh, g.x, 905.0, geo["bar"])
    Q = S.reach(PAL17, Q, "r", fh, g.x, 905.0, (geo["seat"][0] - 4.0, geo["seat"][1] + 4.0))
    lift = bump(t, 124.3, 124.75, 125.0, 125.6)
    if lift > 0.0:
        Q = mixp(Q, Q.but(rh=wave(t, 1.0, rate=0.0)), lift)
    figure(F, g.x, 905.0, fh, Q, PAL17, seed=45)
    S.bicycle(F, bx, 905.0 + 8.0, r, roll, -1, L=L)
    # him
    look, h = S.T17, S.H17
    d = speed_keys([(123.1, 0.0), (123.6, 128.0), (124.95, 128.0), (125.4, 0.0), (126.55, 0.0), (127.25, 110.0),
                    (130.0, 110.0)])
    gm = gait(t, 1030.0, d, look, h, face=1, cadence=1.0)
    P = gm.pose
    still = smooth((t - 125.25) / 0.4) * (1.0 - smooth((t - 126.5) / 0.35))
    if still > 0.0:
        P = mixp(P, alive(P.but(hp=0.12, hy=-0.05), t, 46, 1.0), still)
    hem = smooth((t - HOLD) / 0.6) * (1.0 - smooth((t - 126.7) / 0.7))

    def flap(R, J):
        if hem < 0.01:
            return
        pel, wa = J["pel"], J["waist"]
        bx_, by_ = float(pel[0]) - 0.1 * h, float(pel[1]) - 0.02 * h
        lift_ = hem * (0.7 + 0.3 * math.sin(t * 9.0))
        with R.part(84.0):
            R.slab([(bx_ + 0.09 * h, by_ - 0.1 * h), (bx_ - 0.02 * h, by_ - 0.09 * h),
                    (bx_ - 0.09 * h * lift_, by_ - 0.03 * h - 0.06 * h * lift_),
                    (bx_ - 0.05 * h * lift_, by_ + 0.0 * h), (bx_ + 0.05 * h, by_ + 0.02 * h)],
                   look.top, bevel=0.012 * h, lift=0.01 * h)
    figure(F, gm.x, 912.0, h, P, look, seed=46, props={"behind": flap})


def draw(F) -> None:
    shots(F, ((SHOT[14], p14_street, 0.0), (SHOT[15], p15_dorm, 1.5), (SHOT[16], p16_block, 1.5),
              (93.07, p16_roof, 1.6), (SHOT[17], p17_class, 1.5), (SHOT[18], p18_exam, 1.5), (118.64, p20_yard, 1.5),
              (SHOT[21], p21_gate, 1.5)))
