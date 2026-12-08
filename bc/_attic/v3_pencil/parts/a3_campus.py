"""Part 3b, the university (147.527 to 216.416).

  147.527  out of the tunnel into a big city morning: the university gate; he walks in pulling his
           suitcase among the new students
  151.97   the ginkgo avenue in autumn: he and his two roommates cycle down it, laughing; the
           leaves come down gold on the beats; 156.42 closer
  162.79   departure 4 (LRC 37): the avenue at golden hour from behind; he walks away into the light
  168.61   LRC 38: the dorm at night, hotpot and the guitar; his phone lights up with Grandma's call;
           he silences it with a smile and turns back to them; the camera stays on the dark screen
  173.37   LRC 39: the lake at night: he and the girl on a bench sharing earphones; in the water
           beside their reflections, the reflection of the child sitting at the edge (nobody sits there)
  178.09   LRC 40: his old sketchbook (crayon drawings: the dog, the kite, the fields); he closes it,
           puts it in a box and slides the box under the bed into the dark
  180.93   LRC 42: rain; the girl walks away under her umbrella; he stands in the rain without one
  187.05   LRC 43: the job fair: a hall of dark suits and raised papers; he is pushed about; small
           panels of rejections (a grey screen, a red mark) land on the beats
  191.46   LRC 44: the library at night, alone at the long table; the clock
  196.95   LRC 45: the mirror: his tired face looks back; focus lines
  198.64   graduation: the square in June; 203.08 the caps go up; 205.31 the photo, a flash on the bars
  209.75   the roommates go off with their suitcases, left and right; he waves; 211.97 alone at
           sunset he pulls his suitcase down the steps of the subway entrance
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.book import vista as v
from bc.book import world as w
from bc.book.act import (Persp, alive, body_pt, bump, hand_at, persp_walk, sit, sit_ground, slump, turn,
                         wave_arm)
from bc.book.bike import WHEEL_R, crank_angle, cyclist
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.cast import CHILD, GIRL, GRANDMA, ROOM_A, ROOM_B, crowd_look, him
from bc.book.compose import alpha_layer, clip, mirror, panel
from bc.book.core import (A, BAND_BOT, BAND_TOP, H, W, clamp, ease, ease_io, ellipse, hexc, lerp, mix, rnd,
                          rrect_pts, seg, shade, smooth, spline)
from bc.book.figure import ELEV, HALF_PI, STAND, build_of, figure, mixp, solve, _View
from bc.book.gait import BEAT0, BEAT_S, const_speed, gait, speed_keys
from bc.book.mini import mini, stick
from bc.book.pencil import dot, fill, glow, line, loop, shadow, wash
from bc.book.props import guitar, phone, suitcase, umbrella
from bc.story import SEED

from . import _campus as cmp
from . import _school as sch
from . import _village as vil

SPAN = (147.527, 216.416)
CUTS = (151.9717, 156.4161, 162.79, 168.61, 173.37, 178.09, 180.93, 187.05, 191.46, 196.95, 198.6383,
        203.0828, 205.305, 209.7494, 211.9717)

SB, SA, SR, SGI, SG = SEED["student"], SEED["roomA"], SEED["roomB"], SEED["girl"], SEED["grandma"]
STU = him(20)
SUIT = replace(him(25), name="suit", top=hexc("#3A3F4C"), lanyard=None)
GOWN_C = hexc("#2B2A33")


def gown(lk):
    return replace(lk, name=lk.name + "_gown", top=GOWN_C, sleeve=1.0, bottom=GOWN_C, skirt=True, hem=1.72,
                   under=lk.bottom, hat="grad", pack=None, stripe=None)


def _beats(t0: float, t1: float) -> list:
    k0 = math.ceil((t0 - BEAT0) / BEAT_S)
    out = []
    while BEAT0 + k0 * BEAT_S < t1:
        out.append(BEAT0 + k0 * BEAT_S)
        k0 += 1
    return out


# ---------------------------------------------------------------------------------------------
# 147.527 the gate
# ---------------------------------------------------------------------------------------------
GATE_WALK = speed_keys([(147.6, 140.0), (151.97, 140.0)])


def gate(F) -> None:
    t = F.t
    F.mood = mix_mood(MOODS["morning"], MOODS["city"], 0.3)
    F.cam = Cam(960.0, 540.0, 1.0 + 0.03 * seg(t, 147.527, 151.97))
    F.post.blank = 0.85 * (1.0 - ease(seg(t, 147.527, 148.4)))
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1500.0, 230.0, 30.0)
        w.clouds(F, (300.0, 1200.0), 220.0, 70.0, seed=3, drift=4.0)
    with F.layer(0.25):
        cmp.skyline(F, 720.0, seed=4, hmax=380.0, col="#B7BEC8")
    with F.layer(0.55):
        for k in range(8):
            w.tree(F, -100.0 + 300.0 * k, 790.0, 240.0, kind="ginkgo", seed=10 + k)
    with F.layer(1.0):
        w.ground(F, 820.0, col=hexc("#CFC6B6"), seed=5)
        cmp.uni_gate(F, 1000.0, 860.0, 980.0, 470.0, seed=6)
        for k in range(6):
            lk = crowd_look(40 + k, tops=("#C46E4E", "#7B8698", "#DCCB9C", "#88905E", "#B85A8A"),
                            bottoms=("#3E4350", "#506282"), heads=6.2)
            g = gait(t, 100.0 + 260.0 * k, const_speed(120.0 + 20.0 * (k % 3), 147.0), lk, 330.0, phase=0.3 * k)
            mini(F, g.x, 880.0 + 10.0 * (k % 2), 330.0, g.pose, lk, seed=k, face=True)
        g = gait(t, 360.0, GATE_WALK, STU, 360.0)
        P = g.pose.but(rh=(-0.42, -0.72, 0.18), hy=-0.25 + 0.5 * smooth(seg(t, 149.0, 150.0)), joy=0.4, mouth=0.4)
        figure(F, g.x, 905.0, 360.0, P, STU, seed=SB, shadow_a=0.18,
               props={"hand_r": lambda J: suitcase(F, J["handr"][0], J["handr"][1], 905.0, 150.0, back=-1, seed=7)})


# ---------------------------------------------------------------------------------------------
# 151.97 the ginkgo avenue
# ---------------------------------------------------------------------------------------------
V_RIDE = 330.0
RIDERS = ((ROOM_B, SR, "#B5523E", 845.0, 280.0, 0.15, 80.0),
          (ROOM_A, SA, "#5C8F7A", 880.0, 310.0, 0.55, -160.0),
          (STU, SB, "#3E6E8E", 915.0, 300.0, 0.0, 0.0))


def _rider_x(t: float, k: int, off: float) -> float:
    return 600.0 + V_RIDE * (t - 151.97) + off + 60.0 * math.sin((t - 151.97) * 0.5 + k * 2.0)


def _avenue(F, t: float) -> None:
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1650.0, 300.0, 30.0)
    with F.layer(0.3):
        sch.building(F, 400.0, 760.0, 1400.0, 380.0, floors=4, cols=10, seed=20, col=hexc("#E2D6C2"), door=False,
                     line_a=0.5)
        sch.building(F, 1700.0, 760.0, 2600.0, 430.0, floors=5, cols=9, seed=21, col=hexc("#D8CCBA"), door=False,
                     line_a=0.5)
    with F.layer(0.65):
        l, tp, r, b = F.view(60)
        for j in range(int(l // 360) - 1, int(r // 360) + 2):
            w.tree(F, j * 360.0 + 60.0 * rnd(j, 3), 800.0, 420.0 + 60.0 * rnd(j, 4), kind="ginkgo", seed=30 + j % 9)
    with F.layer(1.0):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 800), (r, 800), (r, 960), (l, 960)), cmp.PAVE, 1.0, seed=31, edge=0.0, grad=0.05, inset=0,
             tex=0.8)
        line(F, A((l, 800), (r, 800)), 1.4, a=0.5, seed=32)
        cmp.leaf_carpet(F, 805.0, 955.0, seed=33)
    _ = m


def avenue_ride(F) -> None:
    t = F.t
    close = t >= 156.4161
    F.mood = MOODS["autumn"]
    xs = _rider_x(t, 2, 0.0)
    if close:
        F.cam = Cam.at(xs + 60.0, 760.0, 1.55, sx=980.0, sy=600.0)
    else:
        F.cam = Cam(xs + 360.0, 540.0, 1.0)
    _avenue(F, t)
    with F.layer(1.0):
        for k, (lk, sd, col, y, h, ph, off) in enumerate(RIDERS):
            x = _rider_x(t, k, off)
            laugh = 0.6 + 0.4 * math.sin(t * 2.3 + k)
            base = STAND.but(joy=laugh, mopen=0.35 * laugh, mouth=0.6)
            if lk is STU and close:
                base = base.but(hy=-0.6 * bump(t, 157.6, 158.0, 159.5, 160.0) + 0.5 * bump(t, 160.6, 161.0, 162.0, 162.5))
            cyclist(F, x, y, h, lk, crank_angle(t, 1.1, ph), (x - 600.0) / (WHEEL_R * h), 1, col=col, seed=sd, base=base)
    with F.layer(1.5):
        l, tp, r, b = F.view(0)
        for j in range(int(l // 900) - 1, int(r // 900) + 2):
            x = j * 900.0 + 200.0 * rnd(j, 5)
            P = A((x - 40, 1300), (x - 30, 120), (x + 30, 120), (x + 40, 1300))
            wash(F, P, hexc("#6B5244"), 1.0, seed=j, edge=0.2, grad=0.12)
            loop(F, P, 2.4, a=0.8, seed=j)
    cmp.leaves(F, t, n=50, seed=7, gusts=_beats(151.97, 162.8)[::4], size=16.0)


# ---------------------------------------------------------------------------------------------
# 162.79 departure 4: the avenue at golden hour, from behind
# ---------------------------------------------------------------------------------------------
PR4 = Persp(horizon=470.0, cam_h=1.35, f=1300.0)
WALK4 = speed_keys([(163.7, 0.0), (164.4, 1.2), (168.7, 1.2)])
TREES4 = [(side * 4.4, 3.0 + 5.0 * k, k * 2 + (side > 0)) for k in range(16) for side in (-1, 1)]


def depart4(F) -> None:
    t = F.t
    F.mood = replace(MOODS["golden"], near=hexc("#D9B864"))
    F.cam = Cam(960.0, 540.0, 1.0).tilt(20.0 * ease_io(seg(t, 162.79, 168.61), 2.0))
    m = F.mood
    pr = PR4
    hz = pr.horizon
    w.sky(F, y0=-200.0, y1=hz + 10.0, world=True)
    with F.layer(0.0):
        vil.sun_glow(F, 960.0, hz - 30.0, 46.0)
    v.ground(F, pr, mix(m.mid, m.light, 0.4), hexc("#D9B864"))
    v.path(F, pr, 2.2, mix(cmp.PAVE, m.light, 0.25), z0=0.6, z1=300.0, seed=41, edge_a=0.35)
    x, y, h, P, z = persp_walk(t, pr, 0.0, 3.2, WALK4, STU, 1.72)
    y += F.cam.ty
    if t < 164.4:
        k = 1.0 - smooth(seg(t, 163.6, 164.4))
        P = alive(P, t, SB, 0.7 * k).but(hp=P["hp"] - 0.2 * k)
    things = [(tz, "tree", (tx, sd)) for tx, tz, sd in TREES4] + [(z, "him", None)]
    things.sort(key=lambda q: -q[0])
    for tz, kind, d in things:
        if kind == "tree":
            tx, sd = d
            with v.place(F, pr, tx, tz):
                w.tree(F, 0.0, 0.0, 9.0 * v.M, kind="ginkgo", seed=50 + sd % 11)
        else:
            with F.screen():
                shadow(F, x, y, h * 0.2, h * 0.03, 0.2)
                figure(F, x, y, h, P, STU, seed=SB)
    cmp.leaves(F, t, n=45, seed=9, gusts=_beats(162.79, 168.6)[::4], size=12.0)


# ---------------------------------------------------------------------------------------------
# 168.61 the dorm at night: the call
# ---------------------------------------------------------------------------------------------
PHONE = (1020.0, 800.0)
RING = 169.7494
SILENT = 171.25


def dorm_call(F) -> None:
    t = F.t
    F.mood = MOODS["lamp"]
    push = ease_io(seg(t, 172.0, 173.37), 2.0)
    F.cam = Cam.lerp(Cam(960.0, 540.0, 1.0), Cam.at(PHONE[0], PHONE[1] - 10.0, 3.2), push)
    m = F.mood
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#6E5A58"), 1.0, seed=1, edge=0.0, inset=0, tex=0.9)
        # the window: the city's lit windows far off
        Wn = A((1260, 200), (1700, 200), (1700, 560), (1260, 560))
        wash(F, Wn, hexc("#22283E"), 1.0, seed=2, edge=0.1)
        with clip(F, Wn):
            for i in range(40):
                wx, wy = 1270 + 430 * rnd(i, 1), 330 + 220 * rnd(i, 2)
                w.window_lit(F, wx, wy, wx + 8, wy + 10, 1.0 if rnd(i, 3) < 0.7 else 0.0, i)
        loop(F, Wn, 2.2, seed=2)
        line(F, A((1480, 200), (1480, 560)), 3.0, a=0.8, seed=3, twice=0)
        glow(F, 960.0, 520.0, 900.0, m.light, 0.3)
        # the bunk at the left, a poster
        sch.bunk(F, 140.0, 1000.0, 520.0, 720.0, sleeper=(False, False), seed=4, col="#6E6460")
        P_ = A((620, 230), (800, 230), (800, 420), (620, 420))
        wash(F, P_, hexc("#C8A06A"), 1.0, seed=5, edge=0.15)
        wash(F, ellipse(710, 320, 50, 50, 24), hexc("#D9553F"), 1.0, seed=6, edge=0.1)
        loop(F, P_, 1.6, seed=5)
        # the friends and him round the low table
        hits = _beats(168.61, 173.4)
        k_, f_ = divmod((t - BEAT0) / BEAT_S, 1.0)
        strum = math.exp(-f_ / 0.15)
        PA = alive(sit(ROOM_A, seat=0.38, feet=0.5, hands=None).but(yaw=0.85, joy=0.7, mouth=0.6), t, SA, 0.7)
        PA["lh"] = (0.5, 0.1, 0.25)
        PA["rh"] = (0.42, -0.42 + 0.06 * strum, 0.05)

        def guitar_prop(J):
            body = (J["handr"][0] - 10.0, J["handr"][1] + 18.0)
            guitar(F, body, (J["handl"][0] + 20.0, J["handl"][1] - 50.0), 330.0, seed=7)
        figure(F, 600.0, 900.0, 420.0, PA, ROOM_A, seed=SA, shadow_a=0.15, props={"front": guitar_prop})
        lau = 0.6 + 0.4 * math.sin(t * 3.1)
        PB = alive(sit(ROOM_B, seat=0.38, feet=0.5, hands="knees").but(yaw=-0.85, joy=lau, mopen=0.4 * lau,
                                                                    mouth=0.6), t, SR, 0.7)
        figure(F, 1380.0, 905.0, 400.0, PB, ROOM_B, seed=SR, shadow_a=0.15)
        # him behind the table, facing us
        look_down = smooth(seg(t, RING + 0.2, RING + 0.6)) * (1.0 - smooth(seg(t, SILENT + 0.3, SILENT + 0.8)))
        reach = bump(t, SILENT - 0.55, SILENT - 0.15, SILENT + 0.05, SILENT + 0.45)
        back = smooth(seg(t, SILENT + 0.3, SILENT + 0.9))
        friends = math.sin(t * 0.9)
        P = alive(sit(STU, seat=0.38, feet=0.42, hands="knees").but(yaw=0.1), t, SB, 0.6)
        P = P.but(hy=lerp(0.55 * friends, 0.0, look_down) - 0.55 * back * (1.0 - look_down), hp=0.55 * look_down,
                  joy=0.6 * (1.0 - look_down) + 0.5 * smooth(seg(t, RING + 0.7, RING + 1.2)),
                  mouth=0.55, mopen=0.3 * back)
        hx0, hy0 = 960.0, 905.0
        if reach > 0:
            tgt = body_pt(PHONE[0], PHONE[1], hx0, hy0, 390.0, P["yaw"], depth=0.3)
            P["lh"] = tuple(lerp(a_, b_, reach) for a_, b_ in zip(P["lh"], hand_at(STU, P, "l", tgt)))
        figure(F, hx0, hy0, 390.0, P, STU, seed=SB)
        # the table, the hotpot and the phone on it
        Tb = A((720, 790), (1240, 790), (1270, 840), (690, 840))
        wash(F, Tb, hexc("#A87A54"), 1.0, seed=8, edge=0.2)
        loop(F, Tb, 1.8, seed=8)
        wash(F, A((700, 840), (1260, 840), (1260, 862), (700, 862)), hexc("#7E5A3E"), 1.0, seed=9, edge=0.1)
        pot = A((830, 795), (820, 745), (960, 745), (950, 795))
        wash(F, pot, hexc("#B8B0A4"), 1.0, seed=10, edge=0.2, grad=0.12)
        loop(F, pot, 1.6, seed=10)
        for k in range(4):
            u = (t * 0.35 + k / 4) % 1.0
            wash(F, ellipse(890 + 25 * math.sin(t + k * 2 + u * 4), 720 - 150 * u, 18 + 26 * u, 14 + 16 * u, 18),
                 hexc("#FFF6EA"), 0.45 * (1 - u), seed=k, edge=0.0, tex=0.2)
        lit = smooth(seg(t, RING, RING + 0.1)) * (1.0 - smooth(seg(t, SILENT, SILENT + 0.08)))
        buzz = 3.0 * math.sin(t * 70.0) * lit * (1.0 if (t - RING) % 1.1 < 0.6 else 0.0)
        phone(F, PHONE[0] + buzz, PHONE[1], 70.0, ang=-0.15, lit=lit, seed=11,
              screen=vil.grandma_screen if lit > 0.3 else None)
        _ = hits


# ---------------------------------------------------------------------------------------------
# 173.37 the lake at night
# ---------------------------------------------------------------------------------------------
BANK = 700.0


def _lake_people(F, t: float, reflect: bool) -> None:
    top = cmp.bench(F, 860.0, BANK, 420.0, 230.0, seed=21)
    hs, hg = 370.0, 350.0
    lean = smooth(seg(t, 175.2, 176.6))
    # the seat as high as the bench's, so the feet stand on the promenade
    ks, kg = (BANK - top) / (build_of(STU).leg * hs), (BANK - top) / (build_of(GIRL).leg * hg)
    P = alive(sit(STU, seat=ks, feet=0.45, hands="lap").but(yaw=-0.25, hr=-0.08 * lean, hy=-0.15), t, SB, 0.5)
    PG = alive(sit(GIRL, seat=kg, feet=0.45, hands="lap").but(yaw=0.3, hr=0.1 * lean, hy=0.15, eye=0.3 + 0.7 * (1 - lean),
                                                              joy=0.5, mouth=0.5), t, SGI, 0.5)
    for x, lk, Pp, h, sd in ((950.0, STU, P, hs, SB), (770.0, GIRL, PG, hg, SGI)):
        gy = top + (solve(lk, Pp)["pel"][1] - build_of(lk).legw * 0.95) * h
        J = figure(F, x, gy, h, Pp, lk, seed=sd)
        if lk is STU:
            js = J
        else:
            jg = J
    # the earphone wire from her ear to his, down to the phone in his lap
    a_ = jg["head"] + (jg["R"] * 0.85, jg["R"] * 0.25)
    b_ = js["head"] + (-js["R"] * 0.85, js["R"] * 0.25)
    lap = (js["handl"] + js["handr"]) / 2
    mid = (a_ + b_) / 2 + (0.0, 90.0)
    line(F, spline(np.array([a_, mid, b_]), 16), 1.4, hexc("#F2F0EA"), 0.85, seed=22, wob=0.1, twice=0)
    line(F, spline(np.array([mid, (mid + lap) / 2 + (8.0, 0.0), lap]), 10), 1.4, hexc("#F2F0EA"), 0.85, seed=23, wob=0.1,
         twice=0)
    if reflect:
        # the child at the water's edge beside them: only in the water
        PC = alive(sit_ground(CHILD, knees=0.8, hands="knees").but(yaw=-0.45, hy=-0.2, joy=0.6, mouth=0.5), t,
                   3, 0.5)
        figure(F, 1290.0, BANK + 4.0, 250.0, PC, CHILD, seed=3)


def lake(F) -> None:
    t = F.t
    F.mood = MOODS["night"]
    F.cam = Cam(960.0, 560.0, 1.0 + 0.05 * ease_io(seg(t, 173.37, 178.09), 2.0))
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        w.stars(F, 70, seed=8, y1=560.0)
        w.moon(F, 1550.0, 250.0, 24.0)
    with F.layer(0.3):
        cmp.skyline(F, 640.0, seed=12, lit=0.8, hmax=260.0, col="#2E3858")
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, 600), (r, 600), (r, BANK + 6), (l, BANK + 6)), hexc("#2A3550"), 1.0, seed=13, edge=0.0, inset=0,
             tex=0.8)
        w.lamp(F, 400.0, BANK, 360.0, seed=14)
        w.tree(F, 1650.0, BANK, 420.0, kind="night", seed=15)
        cmp.water(F, BANK + 6.0, b + 20.0, hexc("#1E2848"), seed=16, ripples=0)
        glow(F, 1550.0, 2 * BANK - 250.0 + 20.0, 120.0, hexc("#F4EED8"), 0.25)
        with clip(F, A((l, BANK + 6), (r, BANK + 6), (r, b + 20), (l, b + 20))), mirror(F, BANK + 6.0), \
                alpha_layer(F, 0.4):
            _lake_people(F, t, True)
            w.lamp(F, 400.0, BANK, 360.0, seed=14)
        cmp.water(F, BANK + 6.0, b + 20.0, hexc("#1E2848"), seed=17, ripples=30, body=False)
        line(F, A((l, BANK + 4), (r, BANK + 4)), 2.0, a=0.6, seed=18)
        _lake_people(F, t, False)


# ---------------------------------------------------------------------------------------------
# 178.09 the sketchbook
# ---------------------------------------------------------------------------------------------
def _crayon(F, P, col, wd: float = 7.0, seed: int = 0, a: float = 0.95) -> None:
    line(F, P, wd, hexc(col), a, seed=seed, wob=1.2, taper=0.7, grain=0.95, var=0.4, twice=0.6)


def _page_left(F, l, tp, r, b) -> None:
    cx, cy = (l + r) / 2, (tp + b) / 2
    # the dog: a yellow body, four legs, a tail up, the sun in the corner
    _crayon(F, ellipse(cx - 20, cy + 40, 130, 70, 24), "#E2A23E", 8.0, 1)
    _crayon(F, ellipse(cx + 120, cy - 10, 55, 50, 20), "#E2A23E", 8.0, 2)
    for k in range(4):
        x = cx - 110 + k * 60
        _crayon(F, A((x, cy + 95), (x - 6, cy + 170)), "#C9822E", 8.0, 3 + k)
    _crayon(F, A((cx - 150, cy + 20), (cx - 200, cy - 60)), "#C9822E", 8.0, 8)
    dot(F, cx + 135, cy - 20, 7.0, hexc("#3B3330"))
    _crayon(F, ellipse(l + 90, tp + 90, 50, 50, 20), "#E8553F", 9.0, 9)
    for k in range(8):
        g = k / 8 * 6.283
        _crayon(F, A((l + 90 + 70 * math.cos(g), tp + 90 + 70 * math.sin(g)),
                     (l + 90 + 100 * math.cos(g), tp + 90 + 100 * math.sin(g))), "#E8553F", 6.0, 10 + k)
    for k in range(5):
        yy = b - 60 - 18 * k
        _crayon(F, A((l + 40, yy), (r - 40, yy - 10)), "#6EA24E", 6.0, 20 + k)


def _page_right(F, l, tp, r, b) -> None:
    cx, cy = (l + r) / 2, (tp + b) / 2
    D = A((cx + 40, tp + 80), (cx + 120, tp + 190), (cx + 40, tp + 320), (cx - 40, tp + 190))
    _crayon(F, np.vstack([D, D[:1]]), "#D9473A", 9.0, 30)
    _crayon(F, A((cx + 40, tp + 80), (cx + 40, tp + 320)), "#EFC04E", 7.0, 31)
    _crayon(F, A((cx - 40, tp + 190), (cx + 120, tp + 190)), "#EFC04E", 7.0, 32)
    _crayon(F, spline(A((cx + 40, tp + 320), (cx - 10, tp + 380), (cx + 30, tp + 430), (cx - 30, tp + 480)), 16),
            "#3B3330", 4.0, 33)
    # a small boy with a hat holding the string, the fields
    _crayon(F, ellipse(cx - 120, b - 200, 28, 28, 16), "#E9C9A6", 7.0, 34)
    _crayon(F, A((cx - 165, b - 230), (cx - 75, b - 230)), "#E2B24E", 9.0, 35)
    _crayon(F, A((cx - 120, b - 170), (cx - 120, b - 100)), "#EEC970", 12.0, 36)
    _crayon(F, A((cx - 120, b - 100), (cx - 140, b - 50)), "#4A5A86", 7.0, 37)
    _crayon(F, A((cx - 120, b - 100), (cx - 100, b - 50)), "#4A5A86", 7.0, 38)
    _crayon(F, A((cx - 120, b - 150), (cx - 40, tp + 480)), "#3B3330", 3.0, 39)
    for k in range(4):
        yy = b - 30 - 14 * k
        _crayon(F, A((l + 40, yy), (r - 40, yy + 8)), "#6EA24E", 6.0, 40 + k)


def sketchbook(F) -> None:
    t = F.t
    F.mood = MOODS["lamp"]
    F.cam = Cam()
    shut = ease(seg(t, 179.35, 179.85))
    drop = ease(seg(t, 179.85, 180.25))
    slide = ease_io(seg(t, 180.3, 180.93), 2.0)
    with F.screen():
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, 1160), (-60, 1160)), hexc("#8E6E52"), 1.0, seed=1, edge=0.0,
             inset=0, tex=0.9)
        for k in range(7):
            line(F, A((-60, 180 + 150 * k), (W + 60, 170 + 150 * k)), 1.4, hexc("#6E523E"), 0.5, seed=2 + k, twice=0)
        # the dark under the bed at the right
        dark = A((1500, -60), (W + 60, -60), (W + 60, 1160), (1500, 1160))
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(1350 * F.scale, 0), skia.Point(1800 * F.scale, 0)],
                                                   [0x00000000, 0xF0181418], [0.0, 1.0]))
        F.c.drawPath(F.path(dark, True), p)
        ox = 1250.0 * slide
        if drop > 0:
            # the cardboard box
            bx0, by0 = 520.0 + ox, 230.0
            Bx = A((bx0, by0), (bx0 + 880, by0), (bx0 + 880, by0 + 640), (bx0, by0 + 640))
            wash(F, Bx, hexc("#C9A878"), 1.0, seed=3, edge=0.25, grad=0.1)
            loop(F, Bx, 2.6, seed=3)
            inner = A((bx0 + 30, by0 + 30), (bx0 + 850, by0 + 30), (bx0 + 850, by0 + 610), (bx0 + 30, by0 + 610))
            wash(F, inner, hexc("#8E7250"), 1.0, seed=4, edge=0.2)
        # the book: open, then its right half turns over onto the left, then it drops into the box
        l, tp, r, b = 560.0 + ox, 290.0 + 40.0 * drop, 1360.0 + ox, 830.0 - 20.0 * drop
        sp = (l + r) / 2
        sc = 1.0 - 0.12 * drop
        def S(x, y):
            return (sp + (x - sp) * sc, (tp + b) / 2 + (y - (tp + b) / 2) * sc)
        Lp = A(S(l, tp), S(sp, tp), S(sp, b), S(l, b))
        wash(F, Lp if shut < 1.0 else Lp, hexc("#FBF6E8") if shut < 1.0 else hexc("#4E7AA8"), 1.0, seed=5, edge=0.1)
        if shut < 1.0:
            with clip(F, Lp):
                _page_left(F, l, tp, sp, b)
        loop(F, Lp, 2.0, seed=5)
        ww = (r - sp) * math.cos(math.pi * shut)
        if shut < 0.5:
            Rp = A(S(sp, tp), S(sp + ww, tp - 30 * math.sin(math.pi * shut)), S(sp + ww, b + 30 * math.sin(math.pi * shut)),
                   S(sp, b))
            wash(F, Rp, hexc("#FBF6E8"), 1.0, seed=6, edge=0.1)
            with clip(F, Rp):
                _page_right(F, sp, tp, r, b)
            loop(F, Rp, 2.0, seed=6)
        elif shut < 1.0:
            Rp = A(S(sp, tp), S(sp + ww, tp - 30 * math.sin(math.pi * shut)), S(sp + ww, b + 30 * math.sin(math.pi * shut)),
                   S(sp, b))
            wash(F, Rp, hexc("#4E7AA8"), 1.0, seed=7, edge=0.2)
            loop(F, Rp, 2.0, seed=7)
        if shut >= 1.0:
            # the cover: a sticker of a sun (no words)
            c = S(l + (sp - l) / 2, (tp + b) / 2)
            wash(F, ellipse(c[0], c[1], 60, 60, 24), hexc("#EFC04E"), 1.0, seed=8, edge=0.15)
        # his hands at the edges, closing it; they draw back as the book drops into the box
        for side, hx in ((-1.0, l - 30.0), (1.0, sp + ww + 20.0 * (1 if shut < 0.5 else -1))):
            if drop > 0.98:
                continue
            cy = (tp + b) / 2 + 60.0 + 700.0 * ease(seg(drop, 0.0, 1.0))
            ang = -0.35 if side < 0 else math.pi + 0.35
            if side > 0 and shut >= 0.5:
                ang = -0.35
            _hand_top(F, hx, cy, ang, 95.0, side, seed=9 + int(side))


def _hand_top(F, x: float, y: float, ang: float, s: float, side: float, seed: int = 0) -> None:
    """His hand seen from above resting at (x, y), the fingers pointing along ang, the sleeve coming
    in from behind the wrist: a mitten of a palm with three finger lines and a thumb."""
    ca, sa = math.cos(ang), math.sin(ang)

    def R(P):
        P = np.asarray(P, dtype=np.float64)
        return np.stack([x + P[:, 0] * ca - P[:, 1] * sa, y + P[:, 0] * sa + P[:, 1] * ca], 1)

    ink = F.mood.ink
    # the forearm in its sleeve, from well outside the frame to the wrist
    arm = R([(-s * 9.0, s * 0.15), (-s * 0.85, 0.0)])
    line(F, arm, s * 1.32, ink, 0.9, seed=seed, wob=0.2, taper=1.0, twice=0)
    line(F, arm, s * 1.22, STU.top, 1.0, seed=seed + 1, wob=0.2, taper=1.0, twice=0)
    cuff = R([(-s * 1.0, -s * 0.62), (-s * 1.0, s * 0.62)])
    line(F, cuff, s * 0.06, ink, 0.6, seed=seed + 2, wob=0.3, twice=0)
    # the thumb on the inner side, then the palm and fingers over it
    th = -side if abs(ang) < HALF_PI else side
    T = R([(-s * 0.35, th * s * 0.35), (s * 0.05, th * s * 0.62), (s * 0.4, th * s * 0.66)])
    line(F, T, s * 0.34, ink, 0.9, seed=seed + 3, wob=0.2, taper=0.9, twice=0)
    line(F, T, s * 0.26, STU.skin, 1.0, seed=seed + 4, wob=0.2, taper=0.9, twice=0)
    M = [(-s * 0.95, -s * 0.46), (-s * 0.1, -s * 0.52), (s * 0.55, -s * 0.5), (s * 0.95, -s * 0.36),
         (s * 1.1, 0.0), (s * 0.95, s * 0.36), (s * 0.55, s * 0.5), (-s * 0.1, s * 0.52), (-s * 0.95, s * 0.46)]
    Mw = R(spline(np.array(M), 30, closed=True))
    wash(F, Mw, STU.skin, 1.0, seed=seed + 5, edge=0.15, grad=0.06)
    loop(F, Mw, 2.2, seed=seed + 5)
    for k, c in enumerate((-0.22, 0.0, 0.22)):
        line(F, R([(s * 0.55, c * s), (s * (1.02 - 0.12 * abs(c) / 0.22), c * s * 1.1)]), 1.6, a=0.55,
             seed=seed + 6 + k, wob=0.3, twice=0)


# ---------------------------------------------------------------------------------------------
# 180.93 rain
# ---------------------------------------------------------------------------------------------
PR5 = Persp(horizon=470.0, cam_h=1.4, f=1300.0)
GIRL_WALK = speed_keys([(181.6, 0.0), (182.2, 1.05), (187.1, 1.05)])


def rain_part(F) -> None:
    t = F.t
    F.mood = MOODS["rain"]
    F.cam = Cam(960.0, 540.0, 1.0)
    m = F.mood
    pr = PR5
    hz = pr.horizon
    w.sky(F, y0=-200.0, y1=hz + 10.0, world=True)
    with F.layer(0.2):
        cmp.skyline(F, hz + 4.0, seed=22, hmax=200.0, col="#9AA2AC")
    v.ground(F, pr, mix(m.far, m.near, 0.5), m.near)
    v.path(F, pr, 1.6, hexc("#8C949A"), z0=0.6, z1=300.0, seed=51, edge_a=0.4)
    with F.screen():
        for k in range(10):
            z = 3.0 + 6.0 * k
            p0 = v.pt(F, pr, -1.0 + 2.0 * rnd(k, 3), z)
            line(F, np.array([p0 - (20.0, 0.0), p0 + (20.0, 0.0)]), 1.2, hexc("#C9D2D8"), 0.6, seed=k, twice=0)
    for k in range(8):
        z = 4.0 + 8.0 * k
        for side in (-1, 1):
            with v.place(F, pr, side * 3.6, z):
                if k % 2 == 0:
                    w.lamp(F, 0.0, 0.0, 3.6 * v.M, on=0.6, seed=k + (side > 0))
                else:
                    w.tree(F, 0.0, 0.0, 6.0 * v.M, kind="camphor", seed=60 + k)
    x, y, h, P, z = persp_walk(t, pr, 0.4, 4.2, GIRL_WALK, GIRL, 1.62)
    with F.screen():
        P = P.but(rh=(0.22, 0.42, 0.12))
        if t < 182.2:
            P = P.but(hy=P["hy"] - 0.6 * (1.0 - smooth(seg(t, 181.3, 181.9))))
        J = figure(F, x, y, h, P, GIRL, seed=SGI)
        hx, hy = J["handr"]
        umbrella(F, hx, hy, h * 0.38, tilt=-0.32, col="#E9DFD0", seed=24, shaft=h * 0.2)
        # him in the foreground from behind, wet
        wet = replace(STU, hair=shade(STU.hair, -0.1), top=shade(STU.top, -0.12))
        P2 = alive(slump(STAND.but(yaw=math.pi + 0.15), 0.6), t, SB, 0.4)
        figure(F, 1420.0, 1240.0, 1000.0, P2, wet, seed=SB)
    w.rain(F, 0.9, n=200)


# ---------------------------------------------------------------------------------------------
# 187.05 the job fair
# ---------------------------------------------------------------------------------------------
SUITS = ("#3A3F4C", "#2F3440", "#444852", "#353A44")


def _reject(G) -> None:
    G.mood = MOODS["indoor"]
    G.cam = Cam()
    with G.screen():
        wash(G, A((0, 0), (W, 0), (W, H), (0, H)), hexc("#9AA0A6"), 1.0, seed=1, edge=0.0, inset=0, tex=0.6)
        for k in range(4):
            line(G, A((300, 360 + 110 * k), (300 + 900 * (0.6 + 0.4 * rnd(k, 2)), 360 + 110 * k)), 18.0,
                 hexc("#C4C8CC"), 0.9, seed=k, twice=0)
        line(G, A((1300, 300), (1700, 780)), 60.0, hexc("#D9473A"), 0.95, seed=8, wob=1.0, twice=0)
        line(G, A((1700, 300), (1300, 780)), 60.0, hexc("#D9473A"), 0.95, seed=9, wob=1.0, twice=0)


def job_fair(F) -> None:
    t = F.t
    F.mood = MOODS["city"]
    F.cam = Cam(960.0, 540.0, 1.0)
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, tp), (r, tp), (r, 620), (l, 620)), hexc("#D7D6D0"), 1.0, seed=1, edge=0.0, inset=0, tex=0.8)
        wash(F, A((l, 620), (r, 620), (r, b), (l, b)), hexc("#B9B4AA"), 1.0, seed=2, edge=0.0, inset=0, tex=0.8)
        for k in range(6):
            sch_tube(F, 160.0 + 330.0 * k, 160.0)
        for k, col in enumerate(("#3E6E9E", "#C8463C", "#5C8F7A", "#D9A23E", "#7A6A9E")):
            cmp.booth(F, 200.0 + 390.0 * k, 640.0, 330.0, 330.0, col, seed=10 + k)
        # the crowd, far to near, backs to us, papers held up
        rows = ((700.0, 190.0, 12), (780.0, 250.0, 10), (880.0, 320.0, 8))
        for ri, (y, h, n) in enumerate(rows):
            for j in range(n):
                i = ri * 31 + j
                x = -60.0 + (2040.0 / n) * (j + 0.5 * rnd(i, 1)) + 24.0 * math.sin(t * 1.3 + i)
                lk = crowd_look(i, tops=SUITS, bottoms=("#2E323C",))
                up = rnd(i, 2) < 0.4
                P = STAND.but(yaw=math.pi + 0.4 * (rnd(i, 3) - 0.5), rh=(0.2, 0.95, 0.2) if up else (0.05, -0.9, 0.1))
                out = mini(F, x, y, h, P, lk, seed=i)
                if up:
                    hx, hy = out["handr"]
                    wash(F, A((hx - h * 0.05, hy - h * 0.14), (hx + h * 0.06, hy - h * 0.14), (hx + h * 0.06, hy),
                              (hx - h * 0.05, hy)), hexc("#FBF8F0"), 1.0, seed=i, edge=0.05, tex=0.0)
            if ri == 1:
                # him among them, jostled
                sw = 40.0 * math.sin(t * 2.2) + 25.0 * math.sin(t * 3.7)
                P = alive(STAND.but(yaw=math.pi - 0.5 + 0.2 * math.sin(t * 2.0), lean=0.05 * math.sin(t * 2.2),
                                    rh=(0.3, 0.2, 0.15)), t, SB, 0.6)
                J = figure(F, 980.0 + sw, 840.0, 330.0, P, SUIT, seed=SB)
                hx, hy = J["handr"]
                wash(F, A((hx - 16, hy - 46), (hx + 20, hy - 46), (hx + 20, hy + 2), (hx - 16, hy + 2)), hexc("#FBF8F0"),
                     1.0, seed=99, edge=0.05, tex=0.0)
    for k, tb in enumerate(_beats(189.0, 191.46)[:4]):
        rect = (1150.0 + (k % 2) * 380.0, 190.0 + (k // 2) * 260.0)
        panel(F, (rect[0], rect[1], rect[0] + 340.0, rect[1] + 220.0), _reject, k=seg(F.t, tb, tb + 0.25), seed=k,
              rot=0.03 * (k - 1.5))


def sch_tube(F, x: float, y: float) -> None:
    glow(F, x, y + 10.0, 220.0, hexc("#F4FAFF"), 0.2)
    wash(F, rrect_pts(x - 120, y - 5, x + 120, y + 6, 5, 3), hexc("#F6FAFC"), 1.0, seed=int(x), edge=0.05, tex=0.0)


# ---------------------------------------------------------------------------------------------
# 191.46 the library at night
# ---------------------------------------------------------------------------------------------
def library(F) -> None:
    t = F.t
    F.mood = replace(MOODS["lamp"], tint=hexc("#D9CDBF"))
    F.cam = Cam.lerp(Cam.at(1300.0, 640.0, 1.3), Cam(960.0, 540.0, 1.0), ease_io(seg(t, 191.46, 196.95), 1.8))
    with F.layer(1.0):
        l, tp, r, b = F.view(120)
        wash(F, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#4A4250"), 1.0, seed=1, edge=0.0, inset=0, tex=0.9)
        for k in range(5):
            x0 = 120.0 + 360.0 * k
            Wn = A((x0, 150), (x0 + 260, 150), (x0 + 260, 620), (x0, 620))
            wash(F, Wn, hexc("#1E2645"), 1.0, seed=2 + k, edge=0.1)
            with clip(F, Wn):
                for i in range(18):
                    wx, wy = x0 + 260 * rnd(i + k * 31, 1), 420 + 200 * rnd(i + k * 31, 2)
                    w.window_lit(F, wx, wy, wx + 7, wy + 9, 1.0 if rnd(i, 3) < 0.5 else 0.0, i)
            loop(F, Wn, 2.0, seed=2 + k)
            for u in (1 / 3, 2 / 3):
                line(F, A((x0 + 260 * u, 150), (x0 + 260 * u, 620)), 2.4, a=0.7, seed=10 + k, twice=0)
                line(F, A((x0, 150 + 470 * u), (x0 + 260, 150 + 470 * u)), 2.4, a=0.7, seed=20 + k, twice=0)
        sch.clock(F, 1830.0, 260.0, 70.0, t, BEAT0, BEAT_S, seed=30, minute=0.55)
        # the long table and its empty chairs
        for k in range(7):
            x = 160.0 + 240.0 * k
            if k == 6:
                continue
            line(F, A((x, 960), (x, 780), (x + 70, 770)), 6.0, hexc("#6E5A4A"), 1.0, seed=40 + k, wob=0.2, twice=0)
            line(F, A((x - 10, 860), (x + 80, 860)), 8.0, hexc("#6E5A4A"), 1.0, seed=50 + k, wob=0.2, twice=0)
        T = A((80, 820), (1840, 820), (1840, 850), (80, 850))
        wash(F, T, hexc("#9A7454"), 1.0, seed=60, edge=0.2)
        loop(F, T, 1.8, seed=60)
        for x in (200.0, 1800.0):
            line(F, A((x, 850), (x, 1000)), 8.0, hexc("#6E5A4A"), 1.0, seed=61, wob=0.2, twice=0)
        # him at the far right end with the lamp on
        glow(F, 1600.0, 760.0, 420.0, hexc("#FFD48A"), 0.5)
        P = alive(sch.seated(STU, write=0.4, t=t, bent=0.55, seed=4).but(yaw=-HALF_PI + 0.2), t, SB, 0.4)
        hb = 400.0
        gy = 860.0 + (solve(STU, P)["pel"][1] - build_of(STU).legw * 0.95) * hb
        figure(F, 1720.0, gy + 60.0, hb, P, STU, seed=SB)
        line(F, A((1520, 820), (1540, 690), (1600, 660)), 4.0, hexc("#3E4A3E"), 1.0, seed=62, wob=0.2, twice=0)
        wash(F, ellipse(1610, 670, 46, 20, 18), hexc("#4E6A4E"), 1.0, seed=63, edge=0.2)
        for k in range(3):
            wash(F, A((1380, 818 - 14 * k), (1500, 818 - 14 * k), (1500, 806 - 14 * k), (1380, 806 - 14 * k)),
                 hexc(("#D7D0C0", "#9DB0C8", "#C7A0A0")[k]), 1.0, seed=64 + k, edge=0.05)


# ---------------------------------------------------------------------------------------------
# 196.95 the mirror
# ---------------------------------------------------------------------------------------------
def mirror_face(F) -> None:
    t = F.t
    F.mood = MOODS["indoor"]
    F.cam = Cam(960.0, 540.0, 1.0 + 0.04 * seg(t, 196.95, 198.64))
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#DCE3E2"), 1.0, seed=1, edge=0.0, inset=0, tex=0.6)
        for k in range(12):
            line(F, A((l, 100 * k), (r, 100 * k)), 1.2, a=0.3, seed=2 + k, twice=0)
            line(F, A((160 * k, tp), (160 * k, b)), 1.2, a=0.3, seed=20 + k, twice=0)
        Mf = rrect_pts(520, 150, 1400, 960, 20, 5)
        wash(F, Mf, hexc("#8E9AA2"), 1.0, seed=3, edge=0.2)
        Mi = rrect_pts(545, 175, 1375, 935, 14, 5)
        wash(F, Mi, hexc("#B9C6CC"), 1.0, seed=4, edge=0.1, grad=0.12)
        with clip(F, Mi):
            P = alive(STAND.but(yaw=0.0, eye=0.62, brow=0.5, mouth=-0.15, hp=0.05), t, SB, 0.3, blinks=True)
            h = 3000.0
            figure(F, 960.0, 300.0 + 0.92 * h, h, P, STU, seed=SB)
            line(F, A((620, 260), (760, 200)), 10.0, hexc("#FFFFFF"), 0.35, seed=5, twice=0)
        loop(F, Mf, 2.4, seed=3)
    k = smooth(seg(t, 197.25, 197.6))
    w.focus_lines(F, 960.0, 560.0, 380.0, 1300.0, n=70, seed=5, a=0.38 * k)


# ---------------------------------------------------------------------------------------------
# 198.64 graduation
# ---------------------------------------------------------------------------------------------
PRG = Persp(horizon=440.0, cam_h=1.6, f=1300.0)
CAPS_T = 203.0828
G_STU, G_A, G_B = gown(him(21)), gown(ROOM_A), gown(ROOM_B)


def _grads(F, pr, t: float, caps: bool, arms: float) -> None:
    people = []
    for i in range(46):
        x = -9.0 + 18.0 * rnd(i, 1)
        z = 5.0 + 22.0 * rnd(i, 2)
        people.append((z, x, i))
    people.sort(reverse=True)
    with F.screen():
        for z, x, i in people:
            gx, gy = v.pt(F, pr, x, z)
            lk = gown(crowd_look(i, tops=("#C46E4E",), bottoms=("#3E4350", "#506282"), heads=6.3))
            up = arms * (0.6 + 0.4 * rnd(i, 3))
            P = STAND.but(yaw=0.3 * (rnd(i, 4) - 0.5), hat=1.0 if caps else 0.0, joy=0.8, mouth=0.6,
                          lh=(lerp(0.05, 0.1, up), lerp(-0.9, 0.95, up), lerp(0.08, 0.3, up)),
                          rh=(lerp(0.05, 0.1, up), lerp(-0.9, 0.95, up), lerp(0.08, 0.3, up)))
            h = 1.7 * pr.scale(z)
            if h > 80:
                mini(F, gx, gy, h, P, lk, seed=i, face=True)
            else:
                stick(F, gx, gy, h, P, lk)


def graduation(F) -> None:
    t = F.t
    F.mood = MOODS["noon"]
    F.cam = Cam(960.0, 540.0, 1.0)
    pr = PRG
    w.sky(F, y0=-200.0, y1=pr.horizon + 10.0, world=True)
    with F.layer(0.0):
        w.clouds(F, (300.0, 1300.0), 200.0, 80.0, seed=8, drift=4.0)
    v.ground(F, pr, hexc("#D2CDC0"), hexc("#CFC6B4"))
    with v.place(F, pr, 0.0, 40.0):
        sch.building(F, -20 * v.M, 0.0, 20 * v.M, -13 * v.M, floors=4, cols=14, seed=70, col=hexc("#E6DCCB"))
    for side in (-1, 1):
        for k in range(4):
            with v.place(F, pr, side * 8.5, 8.0 + 8.0 * k):
                w.tree(F, 0.0, 0.0, 7.0 * v.M, kind="camphor", seed=80 + k)
    wind = smooth(seg(t, 202.4, 203.0))
    _grads(F, pr, t, True, 0.0)
    with F.screen():
        wk = speed_keys([(198.9, 0.0), (199.4, 140.0), (201.4, 140.0), (201.9, 0.0)])
        for k, (lk, sd, x0) in enumerate(((G_A, SA, 180.0), (G_STU, SB, 330.0), (G_B, SR, 480.0))):
            g = gait(t, x0, wk, lk, 500.0, phase=0.25 * k)
            P = g.pose.but(joy=0.8, mouth=0.6)
            if t > 201.9:
                P = mixp(P, alive(STAND.but(yaw=0.3, joy=0.9, mouth=0.6, pu=-0.06 * wind, lh=(0.2, -0.5 + 0.2 * wind, 0.2),
                                            rh=(0.2, -0.5 + 0.2 * wind, 0.2)), t, sd, 0.6), smooth(seg(t, 201.9, 202.3)))
            figure(F, g.x, 890.0 + 12.0 * k, 500.0, P, lk, seed=sd, shadow_a=0.15)


def caps(F) -> None:
    t = F.t
    F.mood = MOODS["noon"]
    F.cam = Cam(960.0, 540.0, 1.0).tilt(80.0 * ease_io(seg(t, CAPS_T, 205.305), 2.0))
    w.sky(F, y0=-300.0, y1=1100.0, world=True)
    with F.layer(0.0):
        w.clouds(F, (300.0, 1300.0), 260.0, 100.0, seed=8, drift=4.0)
        vil.sun_glow(F, 1450.0, 250.0, 34.0)
    u = t - CAPS_T
    with F.screen():
        for i in range(70):
            x0 = 960.0 + (rnd(i, 1) - 0.5) * 2200.0
            vy = 900.0 + 500.0 * rnd(i, 2)
            y = 1150.0 - vy * u + 0.5 * 700.0 * u * u + F.cam.ty
            x = x0 + (rnd(i, 3) - 0.5) * 200.0 * u
            s = 24.0 + 30.0 * rnd(i, 4)
            ang = u * (3.0 + 4.0 * rnd(i, 5)) + i
            fl = abs(math.cos(ang))
            Q = np.array([[-s, 0.0], [0.0, -s * 0.35 * fl - 4], [s, 0.0], [0.0, s * 0.35 * fl + 4]])
            c, sn = math.cos(ang * 0.3), math.sin(ang * 0.3)
            Q = Q @ np.array([[c, sn], [-sn, c]]) + (x, y)
            wash(F, Q, GOWN_C, 1.0, seed=i, edge=0.1, tex=0.2)
            line(F, A((x, y), (x + 10 * math.sin(ang), y + s * 0.8)), 2.0, hexc("#E2B84A"), 0.9, seed=i, wob=0.2,
                 twice=0)
        # hands thrown up along the bottom
        for k in range(9):
            x = 100.0 + 220.0 * k
            hy = 1000.0 + F.cam.ty * 0.2
            line(F, A((x, BAND_BOT + 60), (x + 20 * math.sin(t * 3 + k), hy - 40.0)), 60.0, GOWN_C, 1.0, seed=k, twice=0)
            dot(F, x + 20 * math.sin(t * 3 + k), hy - 70.0, 26.0, hexc("#F2D3B6"), 1.0)


def photo(F) -> None:
    t = F.t
    F.mood = MOODS["noon"]
    F.cam = Cam(960.0, 540.0, 1.0)
    pr = PRG
    w.sky(F, y0=-200.0, y1=pr.horizon + 10.0, world=True)
    v.ground(F, pr, hexc("#D2CDC0"), hexc("#CFC6B4"))
    with v.place(F, pr, 0.0, 40.0):
        sch.building(F, -20 * v.M, 0.0, 20 * v.M, -13 * v.M, floors=4, cols=14, seed=70, col=hexc("#E6DCCB"))
    with F.layer(1.0):
        hh = 820.0
        y0 = 1240.0
        xs = {"a": 650.0, "s": 960.0, "b": 1270.0}
        laugh = 0.6 + 0.4 * math.sin(t * 2.6)
        PS = alive(STAND.but(yaw=0.0, joy=laugh, mouth=0.7, mopen=0.3 * laugh), t, SB, 0.5)
        PA_ = alive(STAND.but(yaw=0.35, joy=laugh, mouth=0.6, mopen=0.25), t, SA, 0.5)
        PB_ = alive(STAND.but(yaw=-0.35, joy=laugh, mouth=0.6, mopen=0.25), t, SR, 0.5)
        # hands on each other's near shoulders
        JA, JS, JB = solve(G_A, PA_), solve(G_STU, PS), solve(G_B, PB_)
        VA, VS, VB = (_View(xs["a"], y0, hh * 1.04, PA_["yaw"]), _View(xs["s"], y0, hh, PS["yaw"]),
                      _View(xs["b"], y0, hh * 0.96, PB_["yaw"]))
        sh_a = VA.pt(JA["shl"], PA_["yaw"])
        sh_b = VB.pt(JB["shr"], PB_["yaw"])
        sh_sl, sh_sr = VS.pt(JS["shl"], 0.0), VS.pt(JS["shr"], 0.0)
        PS["rh"] = hand_at(G_STU, PS, "r", body_pt(sh_a[0] + 10.0, sh_a[1] - 8.0, xs["s"], y0, hh, 0.0, depth=0.05))
        PS["lh"] = hand_at(G_STU, PS, "l", body_pt(sh_b[0] - 10.0, sh_b[1] - 8.0, xs["s"], y0, hh, 0.0, depth=0.05))
        PA_["lh"] = hand_at(G_A, PA_, "l", body_pt(sh_sr[0] - 6.0, sh_sr[1] - 6.0, xs["a"], y0, hh * 1.04, PA_["yaw"],
                                                   depth=0.02))
        PB_["rh"] = hand_at(G_B, PB_, "r", body_pt(sh_sl[0] + 6.0, sh_sl[1] - 6.0, xs["b"], y0, hh * 0.96, PB_["yaw"],
                                                   depth=0.02))
        figure(F, xs["a"], y0, hh * 1.04, PA_, G_A, seed=SA, skip=("arm_l",))
        figure(F, xs["b"], y0, hh * 0.96, PB_, G_B, seed=SR, skip=("arm_r",))
        figure(F, xs["s"], y0, hh, PS, G_STU, seed=SB, skip=("arm_l", "arm_r"))
        figure(F, xs["a"], y0, hh * 1.04, PA_, G_A, seed=SA, parts=("arm_l",))
        figure(F, xs["b"], y0, hh * 0.96, PB_, G_B, seed=SR, parts=("arm_r",))
        figure(F, xs["s"], y0, hh, PS, G_STU, seed=SB, parts=("arm_l", "arm_r"))
    fl = 0.0
    for tb in (205.305, 207.5272):
        if t >= tb:
            fl = max(fl, math.exp(-(t - tb) / 0.18))
    F.post.blank = 0.85 * fl


# ---------------------------------------------------------------------------------------------
# 209.75 the parting; 211.97 the subway steps
# ---------------------------------------------------------------------------------------------
def _sunset_campus(F) -> None:
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        vil.sun_glow(F, 1500.0, 560.0, 40.0)
    with F.layer(0.3):
        cmp.skyline(F, 700.0, seed=30, hmax=300.0, col="#A08EA6", lit=0.3)
    with F.layer(0.6):
        l, tp, r, b = F.view(60)
        for j in range(int(l // 380) - 1, int(r // 380) + 2):
            w.tree(F, j * 380.0 + 60.0 * rnd(j, 3), 760.0, 300.0, kind="ginkgo", seed=40 + j % 7)
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, 760), (r, 760), (r, b), (l, b)), mix(cmp.PAVE, m.light, 0.25), 1.0, seed=31, edge=0.0, inset=0,
             tex=0.8)
        line(F, A((l, 760), (r, 760)), 1.4, a=0.5, seed=32)


def parting(F) -> None:
    t = F.t
    F.mood = MOODS["dusk"]
    F.cam = Cam(960.0, 540.0, 1.0)
    _sunset_campus(F)
    with F.layer(1.0):
        wa = speed_keys([(209.9, 0.0), (210.3, 150.0), (212.0, 150.0)])
        ga = gait(t, 760.0, wa, ROOM_A, 380.0, yaw=-HALF_PI)
        figure(F, ga.x, 900.0, 380.0, ga.pose.but(rh=(-0.42, -0.72, 0.18)), ROOM_A, seed=SA, shadow_a=0.16,
               props={"hand_r": lambda J: suitcase(F, J["handr"][0], J["handr"][1], 900.0, 150.0, back=1, seed=8)})
        gb = gait(t, 1160.0, wa, ROOM_B, 360.0, yaw=HALF_PI, phase=0.5)
        figure(F, gb.x, 905.0, 360.0, gb.pose.but(rh=(-0.42, -0.72, 0.18)), ROOM_B, seed=SR, shadow_a=0.16,
               props={"hand_r": lambda J: suitcase(F, J["handr"][0], J["handr"][1], 905.0, 140.0, back=-1, seed=9)})
        k = smooth(seg(t, 210.1, 210.5))
        side = -1.0 if t < 211.0 else 1.0
        P = alive(STAND.but(yaw=0.0 + 0.6 * side * k, joy=0.4, mouth=0.4,
                            rh=wave_arm(t, k if side < 0 else 0.0), lh=wave_arm(t, k if side > 0 else 0.0)), t, SB, 0.6)
        figure(F, 960.0, 930.0, 390.0, P, STU, seed=SB, shadow_a=0.16)
        suitcase(F, 1060.0, 790.0, 930.0, 150.0, back=1, seed=10)


STEP_X = 1260.0
DOWN = speed_keys([(212.6, 0.0), (213.1, 130.0), (216.5, 130.0)])


def steps(F) -> None:
    t = F.t
    F.mood = MOODS["dusk"]
    F.cam = Cam(960.0, 540.0, 1.0)
    _sunset_campus(F)
    with F.layer(1.0):
        x0, slope = cmp.subway_entrance(F, STEP_X, 900.0, seed=50)
        P0 = turn(t, 211.97, 212.7, -0.4, HALF_PI, STU)
        g = gait(t, 990.0, DOWN, STU, 390.0, yaw=HALF_PI)
        P = g.pose if t >= 212.7 else P0
        x = g.x
        y = 930.0 + max(0.0, x - STEP_X) * slope
        hand = {"hand_r": lambda J: suitcase(F, J["handr"][0], J["handr"][1],
                                             930.0 + max(0.0, J["handr"][0] - 60.0 - STEP_X) * slope, 150.0, back=-1,
                                             seed=11)}
        F.c.save()
        D = F.S(np.array([[0.0, 930.0 + 4.0]]))[0]
        F.c.clipRect(skia.Rect.MakeLTRB(-10000, -10000, 10000, float(D[1])))
        figure(F, x, y, 390.0, P.but(rh=(-0.42, -0.72, 0.18)), STU, seed=SB, shadow_a=0.16 if x < STEP_X else 0.0,
               props=hand)
        F.c.restore()
        wash(F, A((STEP_X - 30, 932), (STEP_X + 430, 932), (STEP_X + 430, 1100), (STEP_X - 30, 1100)),
             mix(cmp.PAVE, F.mood.light, 0.25), 1.0, seed=52, edge=0.0, inset=0, tex=0.8)
        line(F, A((STEP_X - 30, 932), (STEP_X + 430, 932)), 1.6, a=0.6, seed=53)


SHOTS = ((147.527, gate), (151.9717, avenue_ride), (162.79, depart4), (168.61, dorm_call), (173.37, lake),
         (178.09, sketchbook), (180.93, rain_part), (187.05, job_fair), (191.46, library), (196.95, mirror_face),
         (198.6383, graduation), (CAPS_T, caps), (205.305, photo), (209.7494, parting), (211.9717, steps))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
