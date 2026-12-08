"""P25 to P28 and P32 to P35 (bc/STORY_v4.md): the university.

P25 the gate and the ginkgo avenue in gold: he walks in at the refrain. P26 New Year's Eve on the
dorm roof with the roommates, fireworks over the campus; it dissolves to Grandma at the road end
(bc/scenes/_village.newyear_wait). P27, P28 the avenue at night: he walks the Girl to her dorm in
step, their hands meet; she waves from the lit doorway, he walks back and the lamps go out behind
him. P32, P33 the dorm room in June, emptying; the tracksuit's back. P34, P35 the avenue in June:
the two walk to the gate with their suitcases, part, look back at the wrong moments; the camera
stays at the gate with the Student under the gold ginkgo, and the street lamps come on."""
from __future__ import annotations

import math
from dataclasses import replace

from bc.kit import fx, nature
from bc.kit.cast import GIRL, ROOM_A, ROOM_B, him
from bc.kit.core import clamp, hexc, smooth
from bc.kit.figure import HALF_PI, STAND, Pose, alive, figure, mixp
from bc.kit.gait import gait, speed_keys
from bc.kit.light import LIGHTS, mix_light
from bc.kit import props
from bc.kit.stage import Cam

import numpy as np

from bc.kit import build
from bc.kit.core import rnd
from bc.kit.figure import bump, crouch, sit, solve
from bc.kit.gait import BEAT_S, dist_keys
from bc.kit.figure import build_of
from bc.kit import room
from bc.kit.paint import fill, glow, lin

import skia

from bc.kit.core import sk
from bc.kit.figure import look_toward, wave

from ._campus import (SUBWAY, CASE_X, DESK_X, DOOR_X, GREEN, ROOM_FEET, ROOM_FY, ROOM_WIN, WARDROBE_X, broom, case_live,
                      case_pulled, jacket_back, room_bits, wardrobe, DORM_X, FIREWORK_COLS, GATE2, GOLD, GROUND_Y, LAMPS, STREET_LAMPS, avenue_back,
                      avenue_front, bough, crate, firework, kf, reach, roof_set)
from ._village import newyear_wait
from ._common import FEET_Y, left_self
from ._util import shots

SPANS = [(160.86, 180.86), (203.08, 236.42)]
XF = 1.5

STU = him(20, pack=True)
HIM20 = him(20)
ROOM_B_W = replace(ROOM_B, name="roomB_winter", top=hexc("#4E6E9A"), scarf=hexc("#E9D9B0"))
H_STU = 240.0
H_GIRL = 226.0


# ---------------------------------------------------------------------------------------------
# P25: the gate and the avenue in gold
# ---------------------------------------------------------------------------------------------
L25 = LIGHTS["morning"].but(key=(1.38, 1.2, 0.88), warm=0.06, bloom=0.7)
X25 = 700.0
D25 = speed_keys([(162.7, 0.0), (163.5, 122.0), (175.0, 122.0)])
CASE_R = (-0.12, -0.92, 0.14)


def p25(F) -> None:
    t = F.t
    L = L25
    F.light = L
    d = D25(t)
    cx = max(1000.0, X25 + d + 300.0)
    F.cam = Cam(cx, 510.0, 0.92)
    avenue_back(F, L, "gold", t, bikes=True, sun=(260.0, 190.0))
    with F.layer(1.0):
        g = gait(t, X25, D25, STU, H_STU, face=1, hold="r", base=Pose(rh=CASE_R))
        P = alive(g.pose, t, seed=20, amt=clamp(1.0 - abs(g.v) / 60.0))
        figure(F, g.x, FEET_Y, H_STU, P, STU, seed=20, pad=0.2,
               props={"hand_r": lambda R, J: props.suitcase(R, J["handr"], 0.0, 84.0, facing=1)})
        fx.falling(F, 140, (-200.0, 80.0, 3400.0, 900.0), seed=25, speed=40.0, size=6.0, wind=20.0)
    avenue_front(F, L, "gold", t)
    with F.layer(1.3):
        fx.falling(F, 16, (-200.0, -100.0, 3600.0, 1100.0), seed=26, speed=60.0, size=13.0, wind=26.0)
    with F.screen():
        F.blit(bough(F, L, GOLD, seed=3, w=820.0), -30.0 + 6.0 * math.sin(t * 0.7), -30.0,
               skew=nature.sway(t, 3, 0.01))
        fx.rays(F, 260.0, 190.0, L, n=9, a=0.12)
        fx.motes(F, 70, (0, 200, 1920, 1000), L, a=0.5, seed=25)


# ---------------------------------------------------------------------------------------------
# P26: New Year's Eve on the dorm roof, then Grandma at the road end
# ---------------------------------------------------------------------------------------------
L26 = LIGHTS["newyear"].but(bloom=1.0)
ROOF_X = 950.0
# (burst time, x, y, radius, colour): slow blooms over the campus, on and between the beats
BURSTS = ((166.9, 1500.0, 260.0, 150.0, 0), (167.75, 1150.0, 180.0, 120.0, 3), (168.5, 1700.0, 330.0, 170.0, 1),
          (169.06, 1320.0, 210.0, 190.0, 2), (169.62, 1820.0, 170.0, 130.0, 3), (170.17, 1000.0, 300.0, 150.0, 4),
          (170.73, 1550.0, 140.0, 200.0, 0), (171.29, 1250.0, 330.0, 140.0, 5), (171.84, 1750.0, 230.0, 170.0, 1))


def p26(F) -> None:
    t = F.t
    L = L26
    F.light = L
    push = smooth((t - 167.8) / 5.0)
    F.cam = Cam(960.0 + 30.0 * push, 540.0 - 10.0 * push, 1.0 + 0.04 * push)
    lit = []
    with F.layer(0.0):
        nature.sky(F, -200.0, 760.0, L)
        nature.stars(F, 160, -200.0, 2200.0, -200.0, 600.0, a=0.8, seed=26)
    with F.layer(0.06):
        for i, (tb, x, y, r, ci) in enumerate(BURSTS):
            k = firework(F, x, y, tb, r, FIREWORK_COLS[ci], seed=i)
            if k > 0:
                lit.append((k, FIREWORK_COLS[ci], x))
    with F.layer(0.12):
        for i in range(22):
            x = -400.0 + i * 140.0 + 60.0 * rnd(91, i)
            hh = 100.0 + 200.0 * rnd(92, i) ** 1.5
            F.blit(build.block(F, 60.0 + 50.0 * rnd(93, i), hh, L, floors=max(4, int(hh / 22)), bays=3, seed=100 + i,
                               fog=0.35, wall="#8E8AA0", lit=0.55, door=None, stains=0.0), x, 720.0)
        nature.mist(F, 700.0, 50.0, a=0.35, seed=27)
    with F.layer(0.35):
        for i, (x, w, hh, sd) in enumerate(((150.0, 520.0, 300.0, 110), (820.0, 640.0, 340.0, 111),
                                            (1500.0, 560.0, 280.0, 112), (2150.0, 600.0, 320.0, 113))):
            F.blit(build.block(F, w, hh, L, floors=5, bays=8, seed=sd, wall="#B8B0A8", lit=0.45, door=None,
                               roof="tile", roof_col="#3A3848", corridor=i % 2 == 0, fog=0.2), x, 930.0)
        for i in range(10):
            x = -200.0 + i * 280.0 + 80.0 * rnd(94, i)
            F.blit(nature.tree(F, "ginkgo", 220.0 + 60.0 * rnd(95, i), 120 + i % 6, L, bare=True, fog=0.15), x, 940.0)
    # the light the fireworks throw on the roof and on faces
    glowk = sum(k for k, _c, _x in lit)
    col = (1.0, 0.85, 0.7)
    if lit:
        wsum = sum(k for k, _c, _x in lit)
        col = tuple(sum(k * c[j] for k, c, _x in lit) / wsum for j in range(3))
    gk = clamp(glowk * 0.8)
    Lf = L.but(dir=(0.5, -0.7, 0.55), key=tuple(L.key[j] * 0.6 + col[j] * 1.2 * gk for j in range(3)),
               rim=tuple(L.rim[j] * 0.6 + col[j] * 0.8 * gk for j in range(3)))
    with F.layer(1.0):
        F.blit(roof_set(F, L), ROOF_X, FEET_Y)
        dx0 = ROOF_X - 750.0
        k_door = 0.85
        fill(F.c, np.array([[dx0, FEET_Y - 230], [dx0 + 130, FEET_Y - 230], [dx0 + 130, FEET_Y], [dx0, FEET_Y]]),
             hexc("#FFCF8A"), k_door)
        glow(F.c, dx0 + 65, FEET_Y - 110, 220.0, hexc("#FFCF8A"), 0.4)
        glow(F.c, dx0 + 65, FEET_Y + 10, 260.0, hexc("#FFCF8A"), 0.25, sy=0.25)
        roof_people(F, t, Lf)
        # a string of small warm bulbs along the parapet, breathing slowly
        for i in range(30):
            bx = -100.0 + i * 70.0 + 10.0 * rnd(96, i)
            by = FEET_Y + 52.0 + 10.0 * math.sin(i * 1.3) ** 2
            kb = 0.6 + 0.25 * math.sin(t * 1.3 + i * 2.1)
            glow(F.c, bx, by, 16.0, hexc("#FFC86A"), 0.7 * kb)
            glow(F.c, bx, by, 4.0, (1.0, 0.95, 0.8), 0.9 * kb)
    with F.screen():
        lin(F.c, np.array([[0, 900], [1920, 900], [1920, 1080], [0, 1080]]), (0, 900), (0, 1080),
            [(0.05, 0.04, 0.1), (0.05, 0.04, 0.1)], [0.0, 1.0], [0.0, 0.55])
        if gk > 0:
            glow(F.c, 1400.0, 260.0, 1300.0, col, 0.12 * gk)


def roof_people(F, t: float, Lf) -> None:
    """The two roommates and he, watching: A on a crate with the guitar, he on a low step,
    B standing, pointing once."""
    F.blit(crate(F, F.light, 78.0), 1080.0, FEET_Y)
    # A: sitting on the crate, strumming on the beat
    A = sit(ROOM_A, seat=0.66, feet=0.5, hands="lap").but(yaw=0.95, hy=0.25, hp=-0.25)
    strum = 0.5 - 0.5 * math.cos(2.0 * math.pi * (t - 0.305) / 0.5556)
    A = A.but(rh=(0.55, -0.42 + 0.06 * strum, 0.2), lh=(0.62, -0.18, -0.1))
    A = alive(A, t, seed=31, amt=0.7)

    def guitar_fn(R, J):
        props.guitar(R, (float(J["pel"][0]) + 30.0, float(J["pel"][1]) - 22.0),
                     (float(J["pel"][0]) + 150.0, float(J["pel"][1]) - 60.0), s=118.0)
    figure(F, 1080.0, FEET_Y, 246.0, A, ROOM_A, light=Lf, seed=31, pad=0.2, props={"front": guitar_fn})
    # he: sitting on a low step, his face up to the sky
    F.blit(crate(F, F.light, 44.0), 1290.0, FEET_Y)
    P = sit(HIM20, seat=0.4, feet=0.55, hands="knees").but(yaw=0.9, hy=0.35, hp=-0.45, lean=-0.04)
    P = alive(P, t, seed=20, amt=0.7)
    figure(F, 1290.0, FEET_Y, H_STU, P, HIM20, light=Lf, seed=20)
    # B: standing, hands in his pockets, then pointing up at a bloom with his left hand (169.7 to 170.9)
    k = bump(t, 169.55, 169.95, 170.6, 171.0)
    B = STAND.but(yaw=0.7, hy=0.3, hp=-0.4, lh=(0.12, -0.78, 0.2), rh=(0.12, -0.78, 0.2))
    B = B.but(lh=tuple(a + (b - a) * k for a, b in zip(B["lh"], (0.35, 0.72, 0.45))))
    B = alive(B, t, seed=32, amt=1.0)
    figure(F, 1470.0, FEET_Y, 236.0, B, ROOM_B_W, light=Lf, seed=32)


# ---------------------------------------------------------------------------------------------
# P27, P28: the avenue at night; he walks the Girl to her dorm
# ---------------------------------------------------------------------------------------------
L27 = LIGHTS["night"].but(key=(0.34, 0.4, 0.66), amb=(0.15, 0.17, 0.32), bounce=(0.1, 0.1, 0.18), bloom=1.0,
                          warm=0.02)
D27 = speed_keys([(170.0, 118.0), (177.1, 118.0), (178.1, 0.0)])
X27 = DORM_X - 170.0 - D27(178.2)          # where they are at 0 s of D27, so that they stop by the door
T_HANDS = 176.42
T_BACK = 179.76                            # he turns for home on a beat
GIRL_W = replace(GIRL, name="girl_winter", top=hexc("#B8574A"), scarf=hexc("#F1E3C4"))
HIM_W = replace(him(20), name="student_winter", scarf=hexc("#C8463A"))
D27B = speed_keys([(T_BACK - 0.3, 0.0), (T_BACK + 0.8, 118.0), (184.0, 118.0)])


def lamps27(t: float):
    """The avenue's lamps at time t: lit, and after he turns back the ones behind him going out
    one by one (each over a third of a second: no flash). Returns lamp(i, x) -> 0..1."""
    order = sorted((xx for xx in LAMPS if xx > DORM_X - 600.0), reverse=True)

    def k(i: int, x: float) -> float:
        if x not in order:
            return 1.0
        t_out = T_BACK + 0.15 + 0.32 * order.index(x)
        return 1.0 - smooth((t - t_out) / 0.35)
    return k


def lamp_shadow(F, x: float, h: float, t: float, lamps_x, lamp_k) -> None:
    """The figure's shadows on the ground from the lamps near it: each a long soft dark tongue
    from the feet pointing away from its lamp, longer the farther the lamp is."""
    c = F.c
    for i, lx in enumerate(lamps_x):
        k = lamp_k(i, lx)
        dx = x - lx
        if k <= 0.01 or abs(dx) > 700.0:
            continue
        ln = clamp(abs(dx) * 1.1, 40.0, 420.0)
        a = 0.7 * k * clamp(1.0 - abs(dx) / 700.0) ** 0.6
        s = 1.0 if dx >= 0 else -1.0
        p = skia.Paint(AntiAlias=True, Color=sk((0.04, 0.03, 0.08), a))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6.0))
        pa = skia.Path()
        y = FEET_Y + 3.0
        pa.moveTo(x - 0.05 * h * s, y - 4.0)
        pa.quadTo(x + s * ln * 0.5, y - 10.0, x + s * ln, y - 2.0 + 0.02 * ln)
        pa.quadTo(x + s * ln * 0.5, y + 10.0, x - 0.05 * h * s, y + 6.0)
        pa.close()
        c.drawPath(pa, p)


def couple_poses(t: float):
    """(his x, his pose, her x, her pose, her y) on the avenue and at her door."""
    gh = gait(t, X27, D27, HIM_W, H_STU, face=1)
    gg = gait(t, X27 + 46.0, D27, GIRL_W, H_GIRL, face=1, phase=1.0)
    Ph, Pg = gh.pose, gg.pose
    # hands meet: his left and her right come to one point between them, low and a little ahead
    w = smooth((t - (T_HANDS - 0.3)) / 0.3) * (1.0 - smooth((t - 177.75) / 0.35))
    if w > 0:
        jx = (gh.x + gg.x) * 0.5 + 0.1 * H_STU
        jy = FEET_Y - 0.43 * H_STU
        th = reach(HIM_W, Ph, "l", ((jx - gh.x) / H_STU, (FEET_Y - jy) / H_STU), 0.14)
        tg = reach(GIRL_W, Pg, "r", ((jx - gg.x) / H_GIRL, (FEET_Y - 8.0 - jy) / H_GIRL), 0.14)
        Ph = Ph.but(lh=tuple(a + (b - a) * w for a, b in zip(Ph["lh"], th)))
        Pg = Pg.but(rh=tuple(a + (b - a) * w for a, b in zip(Pg["rh"], tg)))
    # at the door: she steps up into it, turns round in the light and waves
    xg, yg = gg.x, FEET_Y - 8.0
    if t > 177.95:
        u = smooth((t - 177.95) / 0.65)
        xg = gg.x + (DORM_X - gg.x) * u
        yg = FEET_Y - 8.0 - (FEET_Y - 8.0 - GROUND_Y + 6.0) * u
        yaw = kf(t, [(177.95, HALF_PI), (178.45, 2.6), (178.6, 2.6), (179.05, 0.15)])
        step = (0.05 * math.sin(math.pi * clamp((t - 178.0) / 0.33))
                + 0.05 * math.sin(math.pi * clamp((t - 178.3) / 0.33)))
        Pg = mixp(Pg, STAND, smooth((t - 177.95) / 0.4)).but(yaw=yaw, lf=(0.02, step), rf=(-0.02, 0.0))
        wk = smooth((t - 178.85) / 0.35)
        Pg = Pg.but(rh=wave(t, wk, rate=0.7 * wk), hp=-0.05, hy=0.1)
        Pg = alive(Pg, t, seed=40, amt=0.6 * u)
    # he stops, watches her go in, waves back easily, and turns for home
    xh = gh.x
    if t > 178.0:
        u = smooth((t - 178.0) / 0.4)
        Ph = mixp(Ph, STAND.but(yaw=HALF_PI), u)
        Ph = look_toward(Ph, 2.2, k=u)
        wk = bump(t, 179.05, 179.3, 179.4, 179.7)
        Ph = Ph.but(rh=wave(t, wk, rate=0.6 * wk))
        Ph = alive(Ph, t, seed=20, amt=0.6 * u)
    if t > T_BACK - 0.45:
        gb = gait(t, gh.x, D27B, HIM_W, H_STU, face=-1)
        turn = smooth((t - (T_BACK - 0.45)) / 0.5)
        Ph = mixp(Ph, gb.pose, smooth((t - (T_BACK - 0.45)) / 0.4))
        Ph = Ph.but(yaw=HALF_PI - math.pi * turn)
        xh = gb.x
    return xh, Ph, xg, Pg, yg


def p27(F) -> None:
    t = F.t
    L = L27
    F.light = L
    d = D27(t)
    db = D27B(t) if t > T_BACK - 0.3 else 0.0
    cx = X27 + d + 140.0 - 0.5 * db
    F.cam = Cam(cx, 510.0, 0.92)
    lamps = lamps27(t)
    avenue_back(F, L, "winter", t, lamps=lamps, dorm_lit=0.35, door_lit=0.85, clouds=False)
    xh, Ph, xg, Pg, yg = couple_poses(t)
    with F.layer(1.0):
        lamps_x = LAMPS + STREET_LAMPS
        lamp_shadow(F, xh, H_STU, t, lamps_x, lamps)
        if yg > FEET_Y - 4.0:
            lamp_shadow(F, xg, H_GIRL, t, lamps_x, lamps)
        warm = L.but(key=(1.05, 0.82, 0.58), dir=(0.1, -0.6, 0.8), amb=(0.22, 0.22, 0.36), rim=(0.9, 0.7, 0.45))
        figure(F, xg, yg, H_GIRL * (1.0 - 0.03 * (FEET_Y - yg) / 22.0), Pg, GIRL_W, light=warm, seed=40, shadow=0.2)
        figure(F, xh, FEET_Y, H_STU, Ph, HIM_W, light=warm, seed=20, shadow=0.2)
    avenue_front(F, L, "winter", t)
    with F.screen():
        fx.motes(F, 40, (0, 200, 1920, 900), L, a=0.35, seed=27, col=(1.0, 0.85, 0.6))


# ---------------------------------------------------------------------------------------------
# P32, P33: the dorm room in June, emptying
# ---------------------------------------------------------------------------------------------
L32 = LIGHTS["june"].but(dir=(0.72, -0.45, 0.53), rim_dir=(0.9, -0.4), key=(1.12, 1.04, 0.88),
                         amb=(0.5, 0.52, 0.6), bloom=0.45, vignette=0.5)
RS = 1.2                                   # people a little nearer in the room
H_IN = H_STU * RS


def walker(t: float, x0: float, moves, look, h: float, **kw):
    """A figure that walks from x0 through moves [(t0, t1, x_to), ...] (each a walk that starts
    and ends at rest, steps on the beat) and stands between them. Returns (x, pose, face)."""
    x, face = x0, kw.pop("face0", 1)
    for (t0, t1, xb) in moves:
        if t < t0:
            break
        f = 1 if xb >= x else -1
        dist = dist_keys([(t0, 0.0), (t1, abs(xb - x))])
        # short quick moves take quicker steps, so that no stride is longer than the legs
        peak = 1.5 * abs(xb - x) / (t1 - t0)
        cad = 1.0
        for cad in (1.0, 1.5, 2.0):
            if peak * BEAT_S / cad <= 0.85 * build_of(look).leg * h:
                break
        g = gait(t, x, dist, look, h, face=f, **({"cadence": cad} | kw))
        if t < t1 + 0.6:
            return g.x, g.pose, f
        x, face = xb, f
    g = gait(t, x, lambda _t: 0.0, look, h, face=face, **kw)
    return x, g.pose, face


def into_door(t: float, t0: float, x: float, P, x_door: float):
    """Stepping into the doorway from t0: moving to it and back into it (up the picture, a little
    smaller), turning the back to us, fading into the dark corridor. (x, y, scale, alpha, pose)."""
    u = smooth((t - t0) / 0.55)
    xx = x + (x_door - x) * u
    y = ROOM_FEET - (ROOM_FEET - ROOM_FY - 6.0) * u
    yaw = P["yaw"] + (math.pi - P["yaw"]) * smooth((t - t0) / 0.4)
    a = 1.0 - smooth((t - t0 - 0.45) / 0.25)
    return xx, y, 1.0 - 0.05 * u, a, P.but(yaw=yaw)


def dim(L, a: float):
    """The room's light on someone stepping into the dark doorway (a: 1 in the room ... 0 gone)."""
    k = 0.35 + 0.65 * a
    return L.but(key=tuple(v * k for v in L.key), amb=tuple(v * k for v in L.amb), rim=tuple(v * k for v in L.rim))


def sa_k(y: float) -> float:
    """1 standing in the room ... 0 inside the doorway (from how far up the picture he is)."""
    return clamp((y - ROOM_FY - 6.0) / (ROOM_FEET - ROOM_FY - 6.0))


def door_k(t: float) -> float:
    return smooth((t - 206.6) / 0.4) * (1.0 - smooth((t - 216.9) / 0.4))


def p32(F) -> None:
    t = F.t
    L = L32
    F.light = L
    F.cam = Cam(1060.0, 640.0, 1.22)
    with F.layer(1.0):
        l, tp, r, b = ROOM_WIN
        with room.through(F, l, tp, r, b):
            nature.sky(F, tp - 200.0, b + 40.0, L)
            nature.clouds(F, [(1420.0, 470.0, 260.0, 80.0, "cumulus", 61)], L, drift=1.5)
            F.blit(build.block(F, 300.0, 200.0, L, floors=4, bays=5, seed=62, wall="#E9DDC8", door=None, fog=0.2),
                   1500.0, 640.0)
            F.blit(nature.tree(F, "ginkgo", 380.0, 63, L, leaf=GREEN), 1380.0, 720.0, skew=nature.sway(t, 63, 0.01))
        F.blit(room.shell(F, "dorm32", 1920.0, 1080.0, L, wall="#DCCDB2", floor="#A9805C", floor_h=1080.0 - ROOM_FY,
                          holes=[ROOM_WIN], wainscot="#86A494"), 0.0, 0.0)
        F.blit(room_bits(F, L), 0.0, 0.0)
        for i, x in enumerate((560.0, 920.0)):
            F.blit(room.bunk(F, 330.0, 340.0, L, seed=70 + i, bare=True), x, ROOM_FY + 28.0)
        F.blit(room.desk(F, 200.0, 100.0, L, seed=72), DESK_X, ROOM_FY + 28.0)
        F.blit(room.door(F, 130.0, 300.0, L, open_k=round(door_k(t) * 20) / 20 * 0.85), DOOR_X, ROOM_FY + 22.0)
        F.blit(wardrobe(F, L, smooth((t - 210.95) / 0.3), t < 211.45), WARDROBE_X, ROOM_FY + 28.0)
        if 210.55 <= t:
            F.blit(props.standing(F, "broom_lean", 120.0, 260.0,
                                  lambda R: broom(R, (40.0, -230.0), (30.0, -150.0), 0.0, z=10.0), L),
                   1060.0, ROOM_FEET - 6.0)
        if t > 215.05:
            c = F.c
            p = skia.Paint(AntiAlias=True, Color=sk(hexc("#D9B45A")), StrokeWidth=2.2)
            p.setStyle(skia.Paint.kStroke_Style)
            c.drawCircle(DESK_X - 30.0, ROOM_FY - 50.0, 4.0, p)
            c.drawLine(DESK_X - 26.0, ROOM_FY - 50.0, DESK_X - 12.0, ROOM_FY - 50.0, p)
        room_people(F, t, L)
    with F.screen():
        warm = (1.0, 0.93, 0.74)
        fill(F.c, np.array([[1120.0, 922.0], [1420.0, 922.0], [1330.0, 1040.0], [1000.0, 1040.0]]), warm, 0.22,
             blur=16.0)
        lin(F.c, np.array([[1340.0, 380.0], [1600.0, 380.0], [1420.0, 1000.0], [1000.0, 1000.0]]), (1500.0, 400.0),
            (1100.0, 1000.0), [warm, warm], [0.0, 1.0], [0.12, 0.0], blur=20.0)
        fx.motes(F, 50, (900, 380, 1650, 1000), L, a=0.55, seed=32)


T_GO, T_CASE, T_OUT = 208.1, 214.8, 216.9      # he leaves the door side; takes the case's handle; steps out


def room_people(F, t: float, L) -> None:
    # ---- roommate A: the guitar on his back, a rough hug, out of the door
    ax, PA, fa = walker(t, 1580.0, [(204.75, 205.3, 1470.0), (206.05, 207.25, 1700.0)], ROOM_A, 295.0, face0=-1)
    hug = bump(t, 205.1, 205.4, 205.85, 206.15)
    if hug > 0:
        pat = 0.06 * max(0.0, math.sin((t - 205.45) * 2 * math.pi * 3.0)) if 205.45 < t < 205.85 else 0.0
        PA = mixp(PA, PA.but(lh=(0.62, -0.02 + pat, 0.25), rh=(0.6, 0.02, -0.2), hp=0.2, lean=0.08), hug)
    ya, sa, aa = ROOM_FEET, 1.0, 1.0
    if t > 207.1:
        ax, ya, sa, aa, PA = into_door(t, 207.1, ax, PA, DOOR_X)

    def guitar_back(R, J):
        ch = J["chest"]
        fwd = 1 if PA["yaw"] < 0 else -1
        props.guitar(R, (float(ch[0]) - fwd * 8.0, float(ch[1]) + 36.0), (float(ch[0]) - fwd * 40.0, float(ch[1]) - 120.0),
                     s=140.0, z=50.0)
    # ---- roommate B: a duffel bag, a clap on the shoulder, out
    bx_, PB, fb = walker(t, 980.0, [(205.2, 207.3, 1290.0), (207.85, 209.85, 1700.0)], ROOM_B, 283.0, face0=1,
                         hold="l", base=Pose(lh=(0.05, -0.9, 0.16)))
    clap = bump(t, 207.3, 207.5, 207.62, 207.85)
    yb, sb, ab = ROOM_FEET, 1.0, 1.0
    # ---- he
    # to the broom's place; the wardrobe; the suitcase; past it to take its handle; out by the desk
    moves = [(T_GO, 209.55, 1150.0), (210.45, 211.0, 1210.0), (212.1, 212.5, 1270.0), (214.3, T_CASE, 1350.0),
             (T_CASE + 0.1, T_OUT, 1700.0)]
    hx, PH, fh = walker(t, 1385.0, moves, HIM20, H_IN, face0=-1, hold="r" if t > T_CASE else "",
                        base=Pose(rh=(-0.12, -0.92, 0.14)))
    if t < T_GO:
        # facing the door side: toward A, then B
        PH = PH.but(yaw=HALF_PI)
        PH = look_toward(PH, -HALF_PI, k=smooth((t - 207.2) / 0.3) * (1.0 - smooth((t - 207.75) / 0.3)))
    if clap > 0:
        J = solve(HIM20, PH)
        sh = J["shl"] if True else None
        # B's right hand to his near shoulder
        tgt = ((hx - bx_) / 283.0 + 0.0, (sh[1] * H_IN) / 283.0)
        PB = PB.but(rh=tuple(a + (b - a) * clap for a, b in zip(PB["rh"], reach(ROOM_B, PB, "r", tgt, 0.2))))
    if t > 209.85:
        bx_, yb, sb, ab, PB = into_door(t, 209.85, bx_, PB, DOOR_X)
    # sweeping: a stroke every two beats, the broom in both hands
    sweep = bump(t, 209.55, 209.8, 210.3, 210.55)
    sw = math.sin((t - 209.75) / (2 * 0.5556) * 2 * math.pi) if sweep > 0 else 0.0
    if sweep > 0:
        Ps = PH.but(lean=0.22, rh=(0.5 + 0.12 * sw, -0.55, 0.1), lh=(0.42 + 0.12 * sw, -0.2, -0.05), hp=0.25)
        PH = mixp(PH, Ps, sweep)
    # the wardrobe: turn to it, crouch, come up with the jacket, hold it to the window
    k_turn = bump(t, 210.8, 211.05, 211.45, 211.75)
    if k_turn > 0:
        PH = PH.but(yaw=HALF_PI + (math.pi - HALF_PI) * k_turn)
    k_crouch = bump(t, 211.0, 211.28, 211.4, 211.68) + bump(t, 212.5, 212.75, 213.95, 214.3)
    if k_crouch > 0:
        PH = mixp(PH, crouch(HIM20, 0.85, base=PH), k_crouch)
    up = bump(t, 211.65, 211.97, 212.45, 212.65)
    if up > 0:
        PH = mixp(PH, PH.but(rh=(0.62, 0.42, 0.25), lh=(0.62, 0.42, -0.25), hp=-0.22), up)
    k_key = bump(t, 215.25, 215.5, 215.62, 215.9)          # the key laid on the desk in passing
    if k_key > 0:
        PH = mixp(PH, PH.but(lh=(0.62, -0.42, 0.12), lean=PH["lean"] + 0.06), k_key)
    PH = alive(PH, t, seed=20, amt=0.5 * (1.0 - bump(t, 210.8, 211.0, 211.7, 211.9)))
    yh, shh, ah = ROOM_FEET, 1.0, 1.0
    if t > T_OUT:
        hx, yh, shh, ah, PH = into_door(t, T_OUT, hx, PH, DOOR_X)
    has_suit = 211.45 <= t < 213.4
    fold = smooth((t - 212.7) / 0.5)

    def held(R, J):
        if has_suit:
            a, b = J["handl"], J["handr"]
            cx_ = float(a[0] + b[0]) / 2
            cy_ = float(min(a[1], b[1])) - 6.0
            if fold > 0:
                cy_ += 40.0 * smooth((t - 213.0) / 0.4)
            jacket_back(R, cx_ + 18.0, cy_, 96.0, fold)
        if sweep > 0.3:
            broom(R, J["handr"], J["handl"], 0.0)
        if t > T_CASE:
            props.suitcase(R, J["handr"], 0.0, 96.0, facing=1)
    # the suitcase on the floor: open, shut, stood up; then pulled out
    if t <= T_CASE:
        lid = 1.0 - smooth((t - 213.45) / 0.4)
        stand = smooth((t - 213.9) / 0.35)
        case_live(F, CASE_X, ROOM_FEET + 4.0, L, lid, stand)
    # the order of drawing: who is nearer the doorway goes first once they step into it
    figs = [
        (0 if aa < 1.0 else 1, lambda: figure(F, ax, ya, 295.0 * sa, PA, ROOM_A, seed=31, a=aa, light=dim(L, sa_k(ya)),
                                               props={"behind": guitar_back}, shadow=0.3 * aa)),
        (0 if ab < 1.0 else 1, lambda: figure(F, bx_, yb, 283.0 * sb, PB, ROOM_B, seed=32, a=ab, shadow=0.3 * ab,
                                               light=dim(L, sa_k(yb)),
                                               props={"hand_l": lambda R, J: props.bag(R, float(J["handl"][0]),
                                                                                         float(J["handl"][1]) + 4.0, 70.0)})),
        (2 if ah >= 1.0 else 0, lambda: figure(F, hx, yh, H_IN * shh, PH, HIM20, seed=20, a=ah, pad=0.3,
                                                light=dim(L, sa_k(yh)),
                                                props={"front": held}, shadow=0.3 * ah)),
    ]
    for _k, fn in sorted(figs, key=lambda q: q[0]):
        fn()


# ---------------------------------------------------------------------------------------------
# P34, P35: the avenue in June; two walk to the gate and part; the camera stays
# ---------------------------------------------------------------------------------------------
L34 = LIGHTS["golden"].but(bloom=0.8)
L35 = mix_light(LIGHTS["golden"], LIGHTS["dusk"], 0.55)
T_STOP = 223.08                       # they stop by the gate (a bar line)
X_STOP = 4470.0
D34 = speed_keys([(213.0, 118.0), (222.1, 118.0), (T_STOP, 0.0)])
X34 = X_STOP - D34(T_STOP + 0.2)
T_PART = 225.31                       # each goes their way (a bar line)
HIS = [(T_PART, 231.6, X_STOP + 660.0)]
T_HURRY = 232.86                      # down the steps, three steps to two beats
HER = speed_keys([(T_PART - 0.1, 0.0), (T_PART + 1.0, 84.0), (240.0, 84.0)])
CAM35 = 4580.0


def her_phase(t: float) -> float:
    """In step with him (her feet mirroring his) until two bars before the gate, then a half
    beat out, eased over most of a bar."""
    return 1.0 + 0.5 * smooth((t - 218.64) / 1.6)


def dusk(t: float) -> float:
    return smooth((t - 225.0) / 11.0)


def lamps35(t: float):
    order = [5020.0, 4380.0, 5640.0, 3860.0, 3340.0, 2820.0]

    def k(i: int, x: float) -> float:
        if x not in order:
            return 0.0
        t_on = 234.2 + 0.28 * order.index(x)
        return smooth((t - t_on) / 0.5)
    return k


def step_y(x: float) -> float:
    """The ground under someone at x: the street, or down the subway's steps."""
    a, b = SUBWAY
    if x <= a:
        return FEET_Y
    return FEET_Y + 8.0 + 300.0 * clamp((x - a) / (b - a))


def his35(t: float):
    """His x, y, pose from P34 to the end: the walk in, the stop, the collar, his walk to the
    steps, the look back, the hurried walk down."""
    base = Pose(rh=CASE_R)
    if t < T_PART:
        g = gait(t, X34, D34, STU, H_STU, face=1, hold="r", base=base)
        P = g.pose
        P = alive(P, t, seed=20, amt=smooth((t - T_STOP + 0.2) / 0.4) * 0.7)
        if t > T_STOP - 0.2:
            k = bump(t, 223.3, 223.6, 224.5, 224.9)
            P = P.but(hp=P["hp"] + 0.12 * k, hy=P["hy"] + 0.1 * k)
        return g.x, FEET_Y, P
    x, P, _f = walker(t, X_STOP, HIS, STU, H_STU, face0=1, hold="r", base=base)
    if t > 231.0 and t < T_HURRY + 0.2:
        k = bump(t, 231.75, 232.1, 232.55, 232.85)
        P = look_toward(P, -HALF_PI * 1.1, k=k, limit=1.5)
        P = alive(P, t, seed=20, amt=0.6 * smooth((t - 231.7) / 0.3))
    if t >= T_HURRY:
        x0 = HIS[-1][2]
        dist = dist_keys([(T_HURRY, 0.0), (235.2, SUBWAY[1] - 10.0 - x0)])
        g = gait(t, x0, dist, STU, H_STU, face=1, cadence=1.5, hold="r", base=base)
        x, P = g.x, g.pose
    return x, step_y(x), P


def hers35(t: float):
    """Her x, pose: beside him to the gate, out of step, the collar, then her walk away to the left
    with one look back."""
    base = Pose(lh=(0.05, -0.92, 0.14))
    if t < T_PART:
        g = gait(t, X34 + 46.0, D34, GIRL, H_GIRL, face=1, phase=her_phase(t), hold="l", base=base)
        P = g.pose
        u = smooth((t - T_STOP) / 0.5)
        P = alive(P, t, seed=40, amt=0.7 * u)
        if t > T_STOP - 0.2:
            P = mixp(P, P.but(yaw=-1.2), u)
            k = bump(t, 223.45, 223.8, 224.45, 224.85)
            tug = 0.03 * math.sin((t - 223.8) * 2 * math.pi * 1.6) if 223.8 < t < 224.45 else 0.0
            P = P.but(rh=tuple(a + (b - a) * k for a, b in zip(P["rh"], (0.78, 0.38 + tug, 0.1))), hp=-0.15 * k)
            tt = smooth((t - 224.75) / 0.55)
            P = P.but(yaw=P["yaw"] + (-HALF_PI - P["yaw"]) * tt)
        return g.x, P
    x0 = X34 + 46.0 + D34(T_PART)
    g = gait(t, x0, HER, GIRL, H_GIRL, face=-1, hold="l", base=base)
    P = g.pose
    k = bump(t, 228.3, 228.7, 229.3, 229.8)
    P = look_toward(P, HALF_PI * 0.9, k=k, limit=1.5)
    return g.x, P


def p34(F) -> None:
    t = F.t
    w = dusk(t)
    Ls = L34                                   # the sprites keep the golden light
    Ll = mix_light(L34, L35, w)                # the sky and the people change with the hour
    F.light = Ls                               # (band() lights its chunks with F.light)
    xh, yh, Ph = his35(t)
    xg, Pg = hers35(t)
    follow_x = (X34 + D34(t)) + 260.0
    cx = min(CAM35, follow_x) if t < 226.0 else CAM35
    z = 0.92 - 0.04 * smooth((t - 221.0) / 3.0)
    F.cam = Cam(cx, 500.0, z)
    gold = smooth((t - 230.5) / 3.0)
    avenue_back(F, Ls, "june", t, lamps=lamps35(t), gold_tree=gold, sun=(1660.0, 470.0), sky_light=Ll)
    with F.layer(1.0):
        lw = Ll.but(rim=(1.0, 0.72, 0.4))
        sk_ = 0.0 if t < 231.5 else smooth((t - 231.8) / 1.6)
        if sk_ > 0:
            P = alive(STAND.but(yaw=0.9, hy=0.35, hp=0.05), t, seed=22)
            left_self(F, GATE2 - 230.0, FEET_Y - 6.0, H_STU, P, him(20), "student", a=sk_)
        figure(F, xg, FEET_Y - 8.0, H_GIRL, Pg, GIRL, light=lw, seed=40, pad=0.2,
               props={"hand_l": lambda R, J: case_pulled(R, J["handl"], 0.0, 80.0, col="#B8574A",
                                                         facing=kf(t, [(T_PART - 0.3, 1.0), (T_PART + 0.5, -1.0)]))})
        if yh < FEET_Y + 300.0:
            figure(F, xh, yh, H_STU, Ph, STU, light=lw, seed=20, pad=0.2,
                   props={"hand_r": lambda R, J: props.suitcase(R, J["handr"], 0.0, 84.0, facing=1)})
    avenue_front(F, Ls, "june", t)
    F.light = Ll
    with F.screen():
        if w > 0:
            F.c.drawRect(skia.Rect.MakeLTRB(0, 0, 1920, 1080),
                         skia.Paint(Color=sk((0.42, 0.36, 0.6), 0.3 * w), BlendMode=skia.BlendMode.kMultiply))
        fx.rays(F, 1660.0, 470.0, Ll, n=8, a=0.1 * (1.0 - w))
        fx.motes(F, 60, (0, 250, 1920, 1000), Ll, a=0.45, seed=34)
        fx.falling(F, 10, (0.0, -50.0, 1920.0, 1000.0), col=("#8FB05A", "#79A24A"), seed=35, speed=30.0, size=6.0,
                   wind=40.0)


def draw(F) -> None:
    shots(F, ((160.86, p25, 0.0), (168.61, p26, 1.5), (171.0, newyear_wait, 1.5), (173.37, p27, 1.5),
              (202.0, p32, 0.0), (216.42, p34, 1.5)))
