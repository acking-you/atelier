"""Part 2, the county school (71.45 to 127.527).

   71.45  departure 3 (LRC 24): the county town's street from behind him (13): he stands with his
          bedroll and basin, looks round, and walks toward the school gate at its end
   77.77  LRC 25: three panels laid on the page: the ranking board (his row near the bottom), the
          eye chart and his first glasses (on a blink), the huge building and him small at its foot
   82.59  LRC 26: the dorm at night: on a top bunk he looks at his phone (no call), turns to the
          wall; from the next bunk the Pal holds out a bag of snacks; he hesitates, smiles, takes one
   87.02  LRC 27: evening study, heads bent over stacks of books under the tubes, the moon outside
   89.80  LRC 29: morning exercises, everyone the same moves on the beat; the camera rises and
          draws back until he is one of hundreds
   96.12  LRC 30: sunset; the building's shadow sweeps across the playground to the two of them
  100.36  LRC 31: from behind, they ride away down the river road out of the shadow (100.86)
  103.08  side on: he stands on the pedals and passes the Pal (about 104.1)
  106.32  LRC 32: he brakes and looks back straight at us
  107.53  the exam: the room, the clock ticking on the beats, the pen, the sweat and the light
          whitening; the bell (116.42)
  118.64  papers: from the windows, he and the Pal throw theirs; the building; the sky full of
          sheets; one flies into the lens and the page is white on 127.52
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.book import vista as v
from bc.book import world as w
from bc.book.act import Persp, alive, body_pt, bump, hand_at, persp_walk, sit_ground, slump
from bc.book.bike import WHEEL_R, crank_angle, cyclist, rider_back
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.cast import PAL, him
from bc.book.compose import clip, keep, panel
from bc.book.core import A, H, W, blob, clamp, ease, ease_io, ellipse, hexc, lerp, mix, rnd, seg, shade, smooth, spline
from bc.book.figure import HALF_PI, STAND, Pose, build_of, figure, mixp, solve, _View
from bc.book.gait import BEAT0, BEAT_S, const_speed, gait, speed_keys
from bc.book.mini import mini, stick
from bc.book.pencil import dot, glow, line, loop, shadow, wash
from bc.book.props import basin, paper, phone, snack_bag
from bc.story import SEED

from . import _school as sch

SPAN = (71.45, 127.527)
CUTS = (77.77, 82.59, 87.02, 89.8, 96.12, 100.36, 103.0828, 106.32, 107.5272, 109.7494, 111.9717, 114.1939,
        116.4161, 118.6383, 121.9717, 125.305)

SB, SP = SEED["teen"], SEED["pal"]
TEEN13 = replace(him(13), pack=hexc("#E9E2CF"), pack_style="roll")
TEEN15 = him(15)
TEEN18 = him(18)
NIGHT_ROOM = replace(MOODS["indoor"], sky0=hexc("#1E2645"), sky1=hexc("#3A4672"), tint=hexc("#F4F2F8"))


def _beat(t: float) -> tuple:
    x = (t - BEAT0) / BEAT_S
    k = math.floor(x)
    return k, x - k


# ---------------------------------------------------------------------------------------------
# 71.45 departure 3: the county town's street
# ---------------------------------------------------------------------------------------------
PR3 = Persp(horizon=455.0, cam_h=1.25, f=1250.0)
WALK3 = speed_keys([(73.3, 0.0), (74.0, 1.15), (77.8, 1.15)])
M = v.M
BLOCKS = []
for _side in (-1, 1):
    _z = 4.0
    _i = 0
    while _z < 54.0:
        _L = 5.0 + 4.0 * rnd(_i * 7 + (_side > 0), 11)
        BLOCKS.append((_side, _z, min(54.0, _z + _L), 6.0 + 7.0 * rnd(_i * 13 + (_side > 0), 12), _i))
        _z += _L
        _i += 1
BLOCKS.sort(key=lambda b: -b[1])
FACADES = ("#E8DCC8", "#D9C7AA", "#E3E0D8", "#CFC4B2", "#E6D3C0", "#D2D6D2")
SIGNS = ("#C8463C", "#3E6E9E", "#D9A23E", "#5C8F7A", "#B85A8A", "#C8463C")


def street(F) -> None:
    t = F.t
    u = seg(t, 71.45, 77.77)
    F.mood = MOODS["morning"]
    F.cam = Cam(960.0, 540.0, 1.0).tilt(30.0 * ease_io(u, 2.0))
    m = F.mood
    pr = PR3
    hz = pr.horizon
    w.sky(F, y0=-300.0, y1=hz + 10.0, world=True)
    with F.layer(0.0):
        w.sun(F, 1430.0, 240.0, 30.0)
        w.clouds(F, (300.0, 900.0, 1560.0), 200.0, 70.0, seed=5, drift=4.0)
    with F.layer(0.1):
        w.hills(F, hz - 4.0, 70.0, col=mix(m.far, m.sky1, 0.4), seed=3, line_a=0.25)
    v.ground(F, pr, mix(m.far, hexc("#C9C2B4"), 0.6), hexc("#BDB5A6"))
    with v.place(F, pr, 0.0, 70.0):
        sch.building(F, -15 * M, 0.0, 15 * M, -14 * M, floors=5, cols=12, seed=7)
    sch.gate(F, pr, 56.0)
    v.path(F, pr, 3.4, hexc("#A29E98"), z0=0.6, z1=56.0, seed=4, edge_a=0.35)
    for x0 in (-4.6, 4.6):
        v.path(F, pr, 1.1, hexc("#D3CABA"), x0=x0, z0=0.6, z1=56.0, seed=6 + int(x0), edge_a=0.3)
    # far to near: the shop fronts, the trees, the people and the motorbikes
    things = []
    for side, z0, z1, hm, i in BLOCKS:
        things.append((z0 + 0.01, "block", (side, z0, z1, hm, i)))
    for k in range(6):
        things.append((7.0 + 8.5 * k, "tree", (-1 if k % 2 else 1, k)))
    for k, (zz, vx, x0, col) in enumerate(((18.0, 2.2, -9.0, "#C8553D"), (31.0, -2.6, 9.0, "#3E6E9E"),
                                            (12.0, -3.0, 11.0, "#5C8F7A"))):
        things.append((zz, "moto", (vx, x0, col, k)))
    for k in range(7):
        things.append((9.0 + 5.5 * k + 2.0 * rnd(k, 3), "walker", (k,)))
    things.sort(key=lambda q: -q[0])
    for z, kind, d in things:
        if kind == "block":
            side, z0, z1, hm, i = d
            sg = SIGNS[(i * 3 + (side > 0)) % len(SIGNS)] if rnd(i, 5 + (side > 0)) < 0.8 else None
            v.facade(F, pr, side * 5.8, z0, z1, hm, hexc(FACADES[(i * 5 + (side > 0)) % len(FACADES)]),
                     seed=i * 17 + (side > 0), windows=2, sign=sg,
                     awning=("#D9D2C2" if rnd(i, 9) < 0.4 else None))
        elif kind == "tree":
            side, k = d
            with v.place(F, pr, side * 4.9, z):
                w.tree(F, 0.0, 0.0, 7.5 * M, kind="poplar", seed=60 + k)
        elif kind == "moto":
            vx, x0, col, k = d
            x = x0 + vx * (t - 71.45)
            with v.place(F, pr, x, z):
                sch.motorbike(F, 0.0, 0.0, 1.9 * M, facing=1 if vx > 0 else -1, rider=sch.student(90 + k, 30.0),
                              seed=70 + k, col=col)
        else:
            (k,) = d
            side = -1 if k % 2 else 1
            away = k % 3 != 0
            vz = 1.2 * (1 if away else -1)
            zz = z + vz * (t - 71.45)
            lk = sch.student(120 + k, 30.0) if k % 2 else replace(sch.student(120 + k, 30.0), top=hexc("#C9A07A"),
                                                               bottom=hexc("#4A4D55"), stripe=None)
            g = gait(t, 0.0, const_speed(1.2 * M, 71.45), lk, 1.65 * M, yaw=math.pi if away else 0.0,
                     phase=0.3 * k)
            with v.place(F, pr, side * 4.5, zz):
                mini(F, 0.0, 0.0, 1.65 * M, g.pose, lk, seed=k)
    # him, from behind
    x, y, h, P, z = persp_walk(t, pr, 0.35, 3.1, WALK3, TEEN13, 1.55)
    y += F.cam.ty
    if t < 73.6:
        k = 1.0 - smooth(seg(t, 73.0, 73.6))
        look = 0.75 * math.sin((t - 71.45) * 1.5) * k
        P = alive(P, t, SB, 0.7 * k).but(hy=P["hy"] + look, hp=P["hp"] - 0.12 * k)
    with F.screen():
        figure(F, x, y, h, P.but(rh=(0.08, -0.8, 0.28)), TEEN13, seed=SB, shadow_a=0.16,
               props={"hand_r": lambda J: basin(F, J["handr"][0], J["handr"][1] - 0.02 * h, 0.3 * h, seed=37)})


# ---------------------------------------------------------------------------------------------
# 77.77 three panels on the page
# ---------------------------------------------------------------------------------------------
def _board(G) -> None:
    t = G.t
    G.mood = MOODS["morning"]
    G.cam = Cam(960.0, 540.0, 1.0 + 0.04 * seg(t, 77.85, 82.59))
    with G.layer(1.0):
        l, tp, r, b = G.view(60)
        wash(G, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#E6DFD0"), 1.0, seed=1, edge=0.0, inset=0, tex=0.8)
        B = A((640, 120), (1280, 120), (1280, 900), (640, 900))
        wash(G, B, hexc("#C8463C"), 1.0, seed=2, edge=0.2)
        loop(G, B, 2.2, seed=2)
        inner = A((670, 150), (1250, 150), (1250, 870), (670, 870))
        wash(G, inner, hexc("#F6F1E4"), 1.0, seed=3, edge=0.1)
        n = 26
        mine = 22
        for i in range(n):
            y = 175 + i * 26.5
            k = 0.55 + 0.4 * rnd(i, 3)
            col = hexc("#9A9AA8")
            if i == mine:
                wash(G, A((684, y - 10), (1236, y - 10), (1236, y + 10), (684, y + 10)), hexc("#F2D36A"), 0.9, seed=4,
                     edge=0.1)
            line(G, A((700, y), (720, y)), 4.0, col, 0.8, seed=i, wob=0.2, twice=0)
            line(G, A((740, y), (740 + 420 * k, y)), 2.0, col, 0.7, seed=i + 40, wob=0.3, twice=0)
            line(G, A((1180, y), (1220, y)), 3.0, col, 0.7, seed=i + 80, wob=0.2, twice=0)
        # heads from behind, looking up at it; his (the cowlick) in the middle drops a little
        drop = smooth(seg(t, 79.4, 80.2))
        for k, x in enumerate((700, 830, 1100, 1230)):
            lk = sch.student(200 + k)
            mini(G, x, 1420.0, 900.0, STAND.but(yaw=math.pi + 0.2 * (k - 1.5), hp=-0.35), lk, seed=k)
        P = STAND.but(yaw=math.pi, hp=-0.35 + 0.45 * drop)
        figure(G, 965.0, 1440.0, 900.0, alive(P, t, SB, 0.5), TEEN13, seed=SB)


def _eyes(G) -> None:
    t = G.t
    G.mood = MOODS["indoor"]
    G.cam = Cam(960.0, 540.0, 1.0)
    on = t >= 80.2
    with G.layer(1.0):
        l, tp, r, b = G.view(60)
        wash(G, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#E7E4DA"), 1.0, seed=5, edge=0.0, inset=0, tex=0.8)
        # the chart on the wall: rings with a gap, smaller row by row
        C = A((560, 120), (860, 120), (860, 980), (560, 980))
        wash(G, C, hexc("#FBFAF5"), 1.0, seed=6, edge=0.1)
        loop(G, C, 1.8, seed=6)
        rr = 44.0
        y = 200.0
        for row in range(7):
            n = 1 + row
            for j in range(n):
                x = 710 + (j - (n - 1) / 2) * rr * 2.6
                g = rnd(row * 7 + j, 2) * 6.28
                Q = ellipse(x, y, rr, rr, 30, a0=g + 0.5)[:26]
                line(G, Q, max(1.2, rr * 0.35), hexc("#3B3330"), 0.9, seed=row * 7 + j, wob=0.1, twice=0, taper=1.0)
            y += rr * 2.6
            rr *= 0.72
        lk = TEEN15 if on else replace(TEEN15, glasses=False)
        sq = 0.0 if on else 0.55
        bl = bump(t, 80.05, 80.15, 80.2, 80.35)
        P = alive(STAND.but(yaw=-0.75, hy=-0.15, eye=1.0 - sq, blink=bl, brow=(0.5 if not on else -0.2),
                            mouth=(-0.15 if not on else 0.35), joy=0.0), t, SB, 0.4, blinks=False)
        figure(G, 1260.0, 3700.0, 3600.0, P, lk, seed=SB)


def _tall(G) -> None:
    t = G.t
    G.mood = MOODS["noon"]
    G.cam = Cam(960.0, 540.0, 1.0 + 0.06 * ease_io(seg(t, 80.86, 82.59), 2.0)).tilt(40.0 * seg(t, 80.86, 82.59))
    w.sky(G)
    with G.layer(0.0):
        w.clouds(G, (500.0, 1400.0), 170.0, 60.0, seed=8, drift=3.0)
    with G.layer(1.0):
        w.ground(G, 960.0, col=hexc("#CBBFA6"), seed=9)
        sch.building(G, 500.0, 960.0, 1420.0, 90.0, floors=6, cols=8, seed=10)
        sch.flag(G, 1500.0, 960.0, 520.0, seed=11)
        look = smooth(seg(t, 81.6, 82.2))
        figure(G, 960.0, 1012.0, 110.0, alive(STAND.but(yaw=math.pi, hp=-0.5 * look), t, SB, 0.5), TEEN13,
               seed=SB, shadow_a=0.2)


def panels(F) -> None:
    t = F.t
    F.mood = MOODS["indoor"]
    F.cam = Cam()
    panel(F, (70.0, 172.0, 640.0, 906.0), _board, k=seg(t, 77.85, 78.3), seed=1, rot=-0.012)
    panel(F, (676.0, 172.0, 1246.0, 906.0), _eyes, k=seg(t, 78.64, 79.1), seed=2, rot=0.008)
    panel(F, (1282.0, 172.0, 1852.0, 906.0), _tall, k=seg(t, 80.86, 81.3), seed=3, rot=-0.006)


# ---------------------------------------------------------------------------------------------
# 82.59 the dorm at night
# ---------------------------------------------------------------------------------------------
DH = 300.0


def dorm(F) -> None:
    t = F.t
    F.mood = MOODS["night"]
    F.cam = Cam(960.0, 470.0, 1.45 + 0.06 * seg(t, 82.59, 87.02))
    m = F.mood
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, tp), (r, tp), (r, 980), (l, 980)), hexc("#2E3554"), 1.0, seed=1, edge=0.0, inset=0, tex=0.9)
        wash(F, A((l, 980), (r, 980), (r, b), (l, b)), hexc("#262B44"), 1.0, seed=2, edge=0.0, inset=0, tex=0.9)
        # the window high on the wall, the moon, and its light falling in
        Wn = A((880, 150), (1060, 150), (1060, 330), (880, 330))
        wash(F, Wn, hexc("#3E4C7A"), 1.0, seed=3, edge=0.1)
        w.moon(F, 1010.0, 200.0, 18.0)
        loop(F, Wn, 1.8, seed=3)
        line(F, A((970, 150), (970, 330)), 2.0, a=0.7, seed=4, twice=0)
        shaft = A((880, 330), (1060, 330), (1240, 980), (760, 980))
        wash(F, shaft, hexc("#9FB0D8"), 0.12, seed=5, edge=0.0, grad=0.0, inset=0, tex=0.0)
        # the two bunks (and the ends of two more)
        for x, sl in ((-40.0, (True, True)), (1960.0, (True, False))):
            sch.bunk(F, x, 980.0, 560.0, 620.0, sleeper=sl, seed=int(x) % 97)
        _yl, yu = sch.bunk(F, 600.0, 980.0, 560.0, 620.0, sleeper=(True, False), seed=11)
        _yl2, yu2 = sch.bunk(F, 1320.0, 980.0, 560.0, 620.0, sleeper=(True, False), seed=12)
        # him, sitting on the top bunk, the phone in his hands
        down = smooth(seg(t, 83.7, 84.2))
        away = smooth(seg(t, 83.9, 84.5)) * (1.0 - smooth(seg(t, 85.3, 85.9)))
        back = smooth(seg(t, 85.3, 85.9))
        reach = smooth(seg(t, 85.95, 86.35)) * (1.0 - 0.4 * smooth(seg(t, 86.4, 86.9)))
        smile = smooth(seg(t, 86.2, 86.6))
        P = sit_ground(TEEN15, knees=0.75, hands="knees").but(yaw=0.95)
        J = solve(TEEN15, P)
        ph = J["chest"] + np.array([0.13, -0.07, 0.0])
        hold = 1.0 - down
        for k, dz in (("l", 0.035), ("r", -0.035)):
            tgt = hand_at(TEEN15, P, k, ph + np.array([0.0, 0.0, dz]), J)
            P[k + "h"] = tuple(lerp(a_, b_, hold) for a_, b_ in zip(P[k + "h"], tgt))
        P = alive(P, t, SB, 0.6).but(hp=0.35 * hold + 0.1, twist=-0.55 * away + 0.2 * back,
                                    hy=-0.9 * away + 0.25 * back, mouth=lerp(-0.1, 0.55, smile), joy=0.6 * smile,
                                    brow=0.45 * back * (1 - smile))
        sx, sy = 790.0, yu
        # the Pal sits up on his bunk and holds out the bag
        offer = smooth(seg(t, 84.4, 85.0))
        PP = sit_ground(PAL, knees=0.6, hands="knees").but(yaw=-HALF_PI + 0.35)
        if offer > 0:
            Jp = solve(PAL, PP)
            tgt = Jp["shl"] + np.array([0.3, -0.02, 0.06])
            PP["lh"] = tuple(lerp(a_, b_, offer) for a_, b_ in zip(PP["lh"], hand_at(PAL, PP, "l", tgt, Jp)))
            PP["lean"] = PP["lean"] + 0.2 * offer
        PP = alive(PP, t, SP, 0.6).but(joy=0.6, mouth=0.6, blush=0.2)
        px, py = 1130.0, yu2
        Jpal = figure(F, px, py, DH * 0.96, PP, PAL, seed=SP, props={
            "hand_l": lambda Jq: snack_bag(F, Jq["handl"][0] - 30.0, Jq["handl"][1] - 26.0, 64.0, seed=7)
            if offer > 0.05 else None})
        if reach > 0:
            bag_pt = Jpal["handl"] + np.array([-6.0, -10.0])
            tgt = body_pt(bag_pt[0], bag_pt[1], sx, sy, DH, P["yaw"] + P["twist"], depth=-0.05)
            P["rh"] = tuple(lerp(a_, b_, reach) for a_, b_ in zip(P["rh"], hand_at(TEEN15, P, "r", tgt)))
        lit = 1.0 - smooth(seg(t, 83.8, 84.3))

        def phone_prop(Jq):
            if hold > 0.05:
                c = (Jq["handl"] + Jq["handr"]) / 2
                phone(F, c[0], c[1] - 10.0, 46.0, ang=0.25, lit=lit, a=1.0, seed=8)
        figure(F, sx, sy, DH, P, TEEN15, seed=SB, props={"front": phone_prop})
        if lit > 0 and hold > 0.05:
            hd = solve(TEEN15, P)["head"]
            hp_ = _View(sx, sy, DH, P["yaw"]).pt(hd, P["yaw"] + P["twist"])
            glow(F, hp_[0] + 10.0, hp_[1] + 20.0, 120.0, hexc("#CFE0FF"), 0.35 * lit * hold)


# ---------------------------------------------------------------------------------------------
# 87.02 evening study
# ---------------------------------------------------------------------------------------------
PRC = Persp(horizon=420.0, cam_h=1.25, f=1300.0)


def study(F) -> None:
    t = F.t
    F.mood = NIGHT_ROOM
    F.cam = Cam(960.0, 540.0, 1.0)

    def pose_of(i, j):
        return sch.seated(sch.student(i * 37 + j * 11), write=0.6, t=t, bent=0.75, seed=i * 5 + j)

    def draw_him(x, y, hpx, desk_y, s):
        P = sch.seated(TEEN15, write=1.0, t=t * 1.3, bent=0.7, seed=3)
        figure(F, x, y, hpx, alive(P, t, SB, 0.3), TEEN15, seed=SB)

    sch.classroom(F, PRC, t, 5, 6, pose_of, z0=3.4, him_at=(0, 2), draw_him=draw_him, moon=True, seed=3)


# ---------------------------------------------------------------------------------------------
# 89.80 morning exercises
# ---------------------------------------------------------------------------------------------
ROWS, COLS = 14, 17


def drill(t: float, seed: int = 0) -> Pose:
    """The radio exercise everyone does on the beat: arms up, out, forward, down, two beats each."""
    k, f = _beat(t)
    blk = (k // 2) % 4
    u = smooth(clamp(((k % 2) + f) / 0.45))
    poses = (((0.05, 0.95, 0.2), (0.05, 0.95, 0.2), 0.0), ((0.02, 0.05, 0.95), (0.02, 0.05, 0.95), 0.12),
             ((0.92, 0.08, 0.12), (0.92, 0.08, 0.12), 0.0), ((0.05, -0.95, 0.12), (0.05, -0.95, 0.12), -0.08))
    a, b = poses[(blk - 1) % 4], poses[blk]
    lh = tuple(lerp(p, q, u) for p, q in zip(a[0], b[0]))
    rh = tuple(lerp(p, q, u) for p, q in zip(a[1], b[1]))
    sq = lerp(a[2], b[2], u)
    return STAND.but(yaw=0.0, lh=lh, rh=rh, pu=min(0.0, sq) * 0.6, lf=(0.0, 0.0, 0.04 + max(0.0, sq)),
                     rf=(0.0, 0.0, 0.04 + max(0.0, sq)), mouth=0.1)


def exercises(F) -> None:
    t = F.t
    u = ease_io(seg(t, 90.4, 95.8), 2.2)
    F.mood = MOODS["morning"]
    back = 44.0 * u
    pr = Persp(horizon=lerp(440.0, 330.0, u), cam_h=lerp(1.7, 12.0, u), f=1300.0)
    hz = pr.horizon
    w.sky(F, y0=-200.0, y1=hz + 10.0, world=True)
    with F.layer(0.0):
        w.sun(F, 1500.0, 220.0, 30.0)
    v.ground(F, pr, hexc("#C9BBA2"), hexc("#C4B296"))
    with v.place(F, pr, 0.0, 62.0 + back):
        sch.building(F, -26 * M, 0.0, 26 * M, -15 * M, floors=5, cols=18, seed=21)
    dr = drill(t)
    with F.screen():
        for i in reversed(range(ROWS)):
            z = 4.2 + i * 1.35 + back
            s_ = pr.scale(z)
            for j in range(COLS):
                x = (j - COLS // 2) * 1.1 + 0.18 * (rnd(i * 31 + j, 4) - 0.5)
                if abs(pr.cx + x * s_ - 960.0) > 1150.0:
                    continue
                gx, gy = v.pt(F, pr, x, z)
                h = 1.62 * s_
                if i == 0 and j == COLS // 2:
                    figure(F, gx, gy, h, alive(dr, t, SB, 0.3).but(mouth=0.1), TEEN15, seed=SB, shadow_a=0.12)
                    continue
                lk = sch.student(i * 41 + j)
                late = 0.07 * (rnd(i * 41 + j, 6) - 0.5)
                P = drill(t - late)
                if h > 75:
                    mini(F, gx, gy, h, P, lk, seed=i * 41 + j, face=h > 140)
                else:
                    stick(F, gx, gy, h, P, lk)


# ---------------------------------------------------------------------------------------------
# 96.12 the building's shadow at sunset
# ---------------------------------------------------------------------------------------------
CY = 900.0


def court(F) -> None:
    t = F.t
    F.mood = mix_mood(MOODS["golden"], MOODS["dusk"], 0.35)
    F.cam = Cam(960.0, 540.0, 1.0)
    m = F.mood
    w.sky(F)
    with F.layer(0.0):
        glow(F, 120.0, 520.0, 700.0, m.light, 0.5)
    with F.layer(0.3):
        w.hills(F, 760.0, 60.0, col=mix(m.far, m.sky1, 0.3), seed=31, line_a=0.25)
    with F.layer(0.85):
        # the school building at the left, dark against the low sun, its shadow ahead of it
        sch.building(F, -900.0, 820.0, 420.0, -400.0, floors=7, cols=8, seed=37, col=hexc("#9C93A6"), door=False)
    with F.layer(1.0):
        w.ground(F, 800.0, col=hexc("#C99A6E"), seed=32)
        for k in range(4):
            yy = 820.0 + k * 40.0
            line(F, A((-100, yy), (2100, yy)), 2.0, hexc("#F1E6D2"), 0.55, seed=33 + k, twice=0)
        sch.hoop(F, 1720.0, 820.0, 420.0, facing=-1, seed=34)
        # the edge of the building's shadow, sweeping right across the court
        edge = lerp(380.0, 1900.0, ease_io(seg(t, 96.12, 100.2), 1.6))
        sh = A((-200.0, 790.0), (edge - 40.0, 790.0), (edge + 40.0, 1100.0), (-200.0, 1100.0))
        wash(F, sh, mix(m.shade, hexc("#3A3350"), 0.4), 0.55, seed=35, edge=0.0, grad=0.0, inset=0, tex=0.3)
        # the two of them on the edge of the court, on the low step
        step = A((1050.0, 905.0), (1560.0, 905.0), (1560.0, 935.0), (1050.0, 935.0))
        wash(F, step, hexc("#D9D1C2"), 1.0, seed=36, edge=0.15)
        loop(F, step, 1.4, a=0.6, seed=36)
        for x, lk, sd, yaw in ((1220.0, TEEN15, SB, -0.5), (1390.0, PAL, SP, -0.7)):
            cov = smooth(clamp((edge - x + 60.0) / 140.0))
            mood0 = F.mood
            F.mood = replace(mood0, tint=mix(mood0.tint, hexc("#8D86A8"), 0.6 * cov))
            P = alive(sit_ground(lk, knees=0.7, hands="knees").but(yaw=yaw), t, sd, 0.7)
            P = P.but(hy=P["hy"] - 0.6 * smooth(seg(t, 98.4, 99.2)), hp=-0.15)
            figure(F, x, 905.0, 300.0 if lk is TEEN15 else 290.0, P, lk, seed=sd, shadow_a=0.15)
            F.mood = mood0


# ---------------------------------------------------------------------------------------------
# 100.36 from behind: the river road; 103.08 side on: the race; 106.32 the look back
# ---------------------------------------------------------------------------------------------
PRR = Persp(horizon=450.0, cam_h=0.9, f=1300.0)
EDGE_Z = 6.1


def _rz(t: float, who: str) -> float:
    if who == "teen":
        return 3.6 + 4.2 * (t - 100.36)
    return 3.9 + 4.2 * (t - 100.36) + 1.6 * smooth(seg(t, 101.2, 102.4)) * 1.8


def ride_away(F) -> None:
    t = F.t
    F.mood = MOODS["golden"]
    m = F.mood
    pr = PRR
    hz = pr.horizon
    F.cam = Cam(960.0, 540.0, 1.0)
    w.sky(F, y0=-200.0, y1=hz + 10.0, world=True)
    with F.layer(0.0):
        w.sun(F, 1120.0, hz - 46.0, 44.0)
    with F.layer(0.1):
        w.hills(F, hz - 2.0, 50.0, col=mix(m.far, m.sky1, 0.45), seed=41, line_a=0.2)
    v.ground(F, pr, mix(m.mid, m.sky1, 0.5), m.near)
    with F.screen():
        # the river on the right with the sun's path on it
        R = np.array([v.pt(F, pr, 2.2, 0.7), v.pt(F, pr, 2.6, 300.0), v.pt(F, pr, 60.0, 300.0), v.pt(F, pr, 60.0, 0.7)])
        wash(F, R, mix(hexc("#7FA6C2"), m.light, 0.22), 1.0, seed=42, edge=0.1, grad=0.08, inset=0, tex=0.5)
        line(F, np.array([v.pt(F, pr, 2.2, z) for z in (0.7, 3.0, 12.0, 60.0, 300.0)]), 1.6, a=0.5, seed=48,
             wob=0.3, twice=0)
    v.glints(F, pr, 1120.0, z0=2.0, z1=200.0, n=120, seed=43, keep=lambda x, z: x > 2.6, spread=0.06)
    v.path(F, pr, 1.6, hexc("#BFA98A"), x0=-0.4, z0=0.6, z1=300.0, seed=44)
    v.tufts(F, pr, 1.0, 30.0, shade(m.near, -0.2), x0=-30.0, x1=-2.2, gap=0.5, hgt=0.25, seed=45, a=0.6)
    with F.screen():
        # the building's shadow over the near road; they ride out of it on 100.86
        Sd = np.array([v.pt(F, pr, -40.0, 0.6), v.pt(F, pr, -40.0, EDGE_Z), v.pt(F, pr, 2.2, EDGE_Z),
                       v.pt(F, pr, 2.2, 0.6)])
        wash(F, Sd, mix(m.shade, hexc("#3A3350"), 0.4), 0.5, seed=46, edge=0.0, grad=0.0, inset=0, tex=0.3)
        riders = sorted([(_rz(t, "teen"), "teen"), (_rz(t, "pal"), "pal")], reverse=True)
        for z, who in riders:
            x = -0.85 if who == "teen" else 0.15
            s = pr.scale(z)
            # its long shadow stretches back to us
            Q = np.array([v.pt(F, pr, x - 0.2, z), v.pt(F, pr, x + 0.2, z), v.pt(F, pr, x + 0.5, max(0.65, z - 7.0)),
                          v.pt(F, pr, x - 0.5, max(0.65, z - 7.0))])
            wash(F, Q, m.shade, 0.35, seed=47, edge=0.0, grad=0.0, inset=0, tex=0.0)
            gx, gy = v.pt(F, pr, x, z)
            cov = smooth(clamp((EDGE_Z - z) / 0.6))
            mood0 = F.mood
            F.mood = replace(mood0, tint=mix(mood0.tint, hexc("#8D86A8"), 0.55 * cov))
            lk, sd, col = (TEEN15, SB, "#3E6E8E") if who == "teen" else (PAL, SP, "#B5523E")
            lb = smooth(seg(t, 101.9, 102.3)) * (1.0 - smooth(seg(t, 102.7, 103.0))) if who == "pal" else 0.0
            base = STAND.but(joy=0.9 * lb, mopen=0.5 * lb)
            rider_back(F, gx, gy, 1.6 * s, lk, crank_angle(t, 1.15, 0.0 if who == "teen" else 0.37), seed=sd,
                       col=col, base=base, look_back=lb, shadow_a=0.0)
            F.mood = mood0


RACE_T = speed_keys([(103.08, 400.0), (103.7, 620.0), (106.0, 620.0), (106.32, 520.0)])
PAL_V = 430.0
PASS_T = 104.1
PAL_X0 = RACE_T(PASS_T) - PAL_V * (PASS_T - 103.08)


def race(F) -> None:
    t = F.t
    F.mood = MOODS["golden"]
    m = F.mood
    xt = 400.0 + RACE_T(t)
    xp = 400.0 + PAL_X0 + PAL_V * (t - 103.08)
    z = 1.0 + 0.22 * ease_io(seg(t, 103.08, 104.6), 2.0)
    F.cam = Cam.at(xt + 80.0, 760.0, z, sx=880.0, sy=640.0)
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1500.0, 560.0, 46.0)
    with F.layer(0.25):
        w.hills(F, 690.0, 50.0, col=mix(m.far, m.sky1, 0.4), seed=51, line_a=0.2)
        l, tp, r, b = F.view(60)
        for j in range(int(l // 260) - 1, int(r // 260) + 2):
            w.tree(F, j * 260.0 + 90.0 * rnd(j, 2), 712.0, 150.0 + 40.0 * rnd(j, 3), kind="poplar", seed=j)
    with F.layer(0.6):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 712), (r, 712), (r, 800), (l, 800)), mix(hexc("#9FB8C4"), m.light, 0.4), 1.0, seed=52,
             edge=0.0, grad=0.1, inset=0, tex=0.5)
        for i in range(40):
            x = l + (r - l) * rnd(i, 7)
            y = 720.0 + 70.0 * rnd(i, 8)
            tw = 0.5 + 0.5 * math.sin(t * 5.0 + i)
            line(F, A((x, y), (x + 30, y)), 2.0, hexc("#FFF6DA"), 0.7 * tw, seed=i, wob=0.0, twice=0)
    with F.layer(1.0):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 800), (r, 800), (r, 940), (l, 940)), hexc("#C2AC8C"), 1.0, seed=53, edge=0.0, grad=0.05,
             inset=0, tex=0.8)
        line(F, A((l, 800), (r, 800)), 1.4, a=0.5, seed=54)
        stand = smooth(seg(t, 103.08, 103.35))
        cyclist(F, xp, 862.0, 280.0, PAL, crank_angle(t, 1.25, 0.4), (xp - 400.0) / (WHEEL_R * 280.0), 1,
                col="#B5523E", seed=SP, base=STAND.but(joy=0.7 * (1 - seg(t, 104.0, 104.5)), mouth=0.5))
        cad = 1.25 + 0.7 * stand
        cyclist(F, xt, 905.0, 300.0, TEEN15, crank_angle(t, cad), (xt - 400.0) / (WHEEL_R * 300.0), 1,
                stand=stand, col="#3E6E8E", seed=SB, base=STAND.but(joy=0.8 * smooth(seg(t, 104.0, 104.5)),
                                                                       mouth=0.5, brow=0.2))
    with F.layer(1.7):
        l, tp, r, b = F.view(0)
        for j in range(int(l // 120) - 1, int(r // 120) + 2):
            x = j * 120.0 + 60.0 * rnd(j, 5)
            w.grass(F, 1120.0, x, x + 70.0, h=200.0, gap=18.0, col=shade(m.near, -0.3), seed=j, a=0.8, wind=0.4)


def look_back(F) -> None:
    t = F.t
    F.mood = MOODS["golden"]
    m = F.mood
    slow = speed_keys([(106.32, 300.0), (107.0, 0.0)])
    xt = 400.0 + slow(t)
    F.cam = Cam.at(xt + 40.0, 640.0, 2.1, sx=980.0, sy=520.0)
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1650.0, 600.0, 46.0)
    with F.layer(0.6):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 712), (r, 712), (r, 800), (l, 800)), mix(hexc("#9FB8C4"), m.light, 0.4), 1.0, seed=52,
             edge=0.0, grad=0.1, inset=0, tex=0.5)
    with F.layer(1.0):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 800), (r, 800), (r, 940), (l, 940)), hexc("#C2AC8C"), 1.0, seed=53, edge=0.0, inset=0,
             tex=0.8)
        k = smooth(seg(t, 106.4, 106.8))
        base = STAND.but(lean=-0.12 * k, twist=-0.45 * k, hy=-1.15 * k, joy=0.5 * k, mouth=0.5, gaze=(0.0, 0.0))
        J = cyclist(F, xt, 905.0, 300.0, TEEN15, 1.3, (xt - 400.0) / (WHEEL_R * 300.0), 1, col="#3E6E8E", seed=SB,
                    base=base)
    hx, hy = F.cam.to_screen(np.array([J["head"]]))[0]
    w.focus_lines(F, float(hx), float(hy), 260.0, 1300.0, n=70, seed=6, a=0.4 * k)


# ---------------------------------------------------------------------------------------------
# 107.53 the exam
# ---------------------------------------------------------------------------------------------
JUNE = replace(MOODS["indoor"], sky0=hexc("#9CC8EC"), sky1=hexc("#E8F2F4"), light=hexc("#FFF4D6"))
TEEN18_S = replace(TEEN18, top=hexc("#F2F2EE"), sleeve=0.0, stripe=None)          # a white summer shirt
BELL = 116.4161


def _exam_room(F, heads_up: float = 0.0) -> None:
    t = F.t
    F.mood = JUNE
    F.cam = Cam(960.0, 540.0, 1.0)
    whiten = ease(seg(t, 113.5, BELL)) * (1.0 - ease(seg(t, BELL, BELL + 0.9)))

    def pose_of(i, j):
        lk = sch.student(i * 37 + j * 11, 18.0)
        P = sch.seated(lk, write=1.0 - heads_up, t=t, bent=lerp(0.75, 0.0, heads_up), seed=i * 5 + j)
        if heads_up > 0:
            st = heads_up * (0.5 + 0.5 * rnd(i * 7 + j, 3))
            if rnd(i * 7 + j, 4) < 0.4:
                P = P.but(lh=(0.1, 0.9 * st - 0.38 * (1 - st), 0.3), rh=(0.1, 0.9 * st - 0.36 * (1 - st), 0.3))
            P = P.but(joy=0.6 * st, mouth=0.4 * st)
        return P

    def draw_him(x, y, hpx, desk_y, s):
        P = sch.seated(TEEN18_S, write=1.0 - heads_up, t=t * 1.2, bent=lerp(0.7, -0.1, heads_up), seed=3)
        P = alive(P, t, SB, 0.3).but(joy=0.8 * heads_up, mouth=lerp(0.0, 0.6, heads_up), lean=P["lean"] - 0.2 * heads_up)
        figure(F, x, y, hpx, P, TEEN18_S, seed=SB)

    sch.classroom(F, PRC, t, 5, 6, pose_of, z0=3.4, him_at=(0, 2), draw_him=draw_him, sun=1.0, seed=5,
                  light=0.55 * whiten, wall="#E8E0CC")
    sch.fan(F, 1250.0, 140.0, 150.0, t * 5.0, seed=9)


def exam_room(F) -> None:
    _exam_room(F, 0.0)


def exam_clock(F) -> None:
    t = F.t
    F.mood = JUNE
    F.cam = Cam(960.0, 540.0, 1.0 + 0.05 * seg(t, 109.75, 111.97))
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#E8E0CC"), 1.0, seed=61, edge=0.0, inset=0, tex=0.8)
        glow(F, 300.0, 300.0, 900.0, JUNE.light, 0.35)
        sch.clock(F, 960.0, 540.0, 300.0, t, BEAT0, BEAT_S, seed=62, minute=0.93)


def exam_pen(F) -> None:
    t = F.t
    F.mood = JUNE
    F.cam = Cam(960.0, 540.0, 1.0)
    u = t - 111.97
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#C9A77A"), 1.0, seed=71, edge=0.0, inset=0, tex=0.8)
        Pp = A((260.0, 150.0), (1660.0, 120.0), (1720.0, 1100.0), (220.0, 1130.0))
        wash(F, Pp, hexc("#FBF8F0"), 1.0, seed=72, edge=0.08, tex=0.3)
        loop(F, Pp, 1.4, a=0.5, seed=72)
        # the lines already written, and the one the pen is writing now (abstract marks); at the
        # end of a line the hand lifts and carries the pen back to the start of the next
        L, x0, v, back = 1150.0, 360.0, 520.0, 0.32
        per = L / v + back
        s_ = 0.6 * L / v + u
        row, q = 2 + int(s_ // per), s_ % per
        part = min(L, v * q)

        def wavy(k, n):
            xs = np.linspace(x0, x0 + n, max(2, int(n / 14)))
            return xs, 260.0 + 72.0 * k + 6.0 * np.sin(xs * 0.09 + k) * (0.6 + 0.4 * np.sin(xs * 0.021))
        for k in range(row + 1):
            n = L if k < row else part
            if n < 4.0:
                continue
            xs, ys = wavy(k, n)
            line(F, np.stack([xs, ys], 1), 2.2, hexc("#3E4A6E"), 0.85, seed=80 + k, wob=0.4, twice=0)
        xs, ys = wavy(row, max(part, 1.0))
        tip = np.array([float(xs[-1]), float(ys[-1])])
        if q > L / v:
            e = ease_io((q - L / v) / back, 2.0)
            xs1, ys1 = wavy(row + 1, 1.0)
            tip = tip + (np.array([float(xs1[0]), float(ys1[0])]) - tip) * e - (0.0, 26.0 * math.sin(math.pi * e))
        _writing_hand(F, tip)


def _writing_hand(F, tip) -> None:
    """His right hand writing, seen from above: the pen from its tip at the line up to the right,
    the index finger along it, the thumb on its near side, the curled fingers under it, the back of
    the hand and the forearm going off the lower right of the frame."""
    from bc.book.figure import _tube
    skin = TEEN18_S.skin
    a_ = 0.62
    d = np.array([math.cos(a_), math.sin(a_)])            # from the tip back along the pen
    n = np.array([-d[1], d[0]])                           # its left (toward the lower left)
    def tube(p0, p1, w0, w1, col, seed, pts=None):
        Q, opn = _tube(np.array(pts if pts is not None else [p0, p1]), w0, w1, 12)
        wash(F, Q, col, 1.0, seed=seed, edge=0.15, grad=0.08, inset=0.3)
        loop(F, Q, 2.4, seed=seed, boil=0.8)
    # the forearm and the back of the hand
    tube(None, None, 230.0, 200.0, shade(skin, -0.02), 92, pts=[tip + d * 1000 - n * 40, tip + d * 520 - n * 30,
                                                               tip + d * 300 - n * 10])
    tube(None, None, 205.0, 150.0, skin, 93, pts=[tip + d * 360 - n * 6, tip + d * 250 + n * 10,
                                                  tip + d * 170 + n * 26])
    # the curled fingers under the pen
    for k in range(3):
        c0 = tip + d * (190 + 18 * k) + n * (70 + 34 * k)
        c1 = tip + d * (130 + 22 * k) + n * (62 + 30 * k)
        tube(c0, c1, 62.0, 52.0, shade(skin, -0.03), 94 + k)
    # the pen
    line(F, np.array([tip, tip + d * 340.0]), 15.0, hexc("#3A5C8E"), 1.0, seed=90, wob=0.1, twice=0, taper=0.9)
    line(F, np.array([tip, tip + d * 26.0]), 6.0, hexc("#2B2A33"), 1.0, seed=91, wob=0.0, twice=0, taper=0.6)
    # the index finger along the top of the pen and the thumb at its near side
    tube(tip + d * 230 - n * 22, tip + d * 52 - n * 6, 60.0, 46.0, skin, 97)
    tube(tip + d * 220 + n * 44, tip + d * 92 + n * 26, 66.0, 54.0, skin, 98)
    # a nail on each fingertip
    for p, s_ in ((tip + d * 62 - n * 8, 98), (tip + d * 102 + n * 28, 99)):
        E = ellipse(p[0], p[1], 15.0, 10.0, 14, rot=a_)
        wash(F, E, mix(skin, hexc("#FFFFFF"), 0.4), 1.0, seed=s_, edge=0.05, tex=0.0)
        loop(F, E, 1.4, a=0.6, seed=s_)


def exam_face(F) -> None:
    t = F.t
    F.mood = JUNE
    F.cam = Cam(960.0, 540.0, 1.0)
    with F.layer(1.0):
        l, tp, r, b = F.view(80)
        wash(F, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#E8E0CC"), 1.0, seed=61, edge=0.0, inset=0, tex=0.8)
        glow(F, 200.0, 200.0, 1100.0, JUNE.light, 0.5)
        P = alive(STAND.but(yaw=0.55, hp=0.35, brow=0.45, mouth=-0.1), t, SB, 0.35)
        h = 3600.0
        J = figure(F, 1000.0, 330.0 + 0.92 * h, h, P, TEEN18_S, seed=SB)
        hc, R = J["head"], J["R"]
        u = seg(t, 114.6, 116.0)
        sx, sy = hc[0] - 0.8 * R, hc[1] + 0.05 * R + 0.45 * R * ease(u)
        drop = np.array([[sx, sy - 22.0], [sx + 11.0, sy + 6.0], [sx, sy + 16.0], [sx - 11.0, sy + 6.0]])
        Sd = spline(drop, 18, closed=True)
        wash(F, Sd, hexc("#E6F2FA"), 0.9, seed=95, edge=0.1)
        loop(F, Sd, 1.6, a=0.7, seed=95)
    F.post.blank = 0.7 * ease(seg(t, 114.9, BELL))


def exam_bell(F) -> None:
    t = F.t
    _exam_room(F, smooth(seg(t, BELL + 0.2, BELL + 1.0)))
    ring = math.exp(-max(0.0, t - BELL) / 0.9)
    with F.screen():
        x, y = 1600.0, 230.0
        wash(F, ellipse(x, y, 34.0, 26.0, 20), hexc("#C8A84A"), 1.0, seed=96, edge=0.2)
        loop(F, ellipse(x, y, 34.0, 26.0, 20), 1.6, seed=96)
        for k in range(3):
            rr = 50.0 + 18.0 * k + 6.0 * math.sin(t * 40.0)
            for side in (-1.0, 1.0):
                Q = ellipse(x, y, rr, rr * 0.8, 10, a0=math.pi / 2 - side * 0.5)[:4]
                line(F, Q * np.array([1.0, 1.0]), 2.0, a=0.6 * ring, seed=97 + k, wob=0.2, twice=0)


# ---------------------------------------------------------------------------------------------
# 118.64 the papers
# ---------------------------------------------------------------------------------------------
def _thrower(F, x: float, sill: float, h: float, look, seed: int, t: float, phase: float, face: float = 0.0,
             laugh: float = 1.0) -> None:
    """Someone leaning out of a window over its sill at sill y, throwing papers on the beats."""
    k, f = _beat(t + phase)
    throw = math.sin(math.pi * clamp(f / 0.6)) if k % 2 == 0 else 0.0
    P = STAND.but(yaw=face, lean=0.25, hp=-0.2 - 0.2 * throw, joy=laugh, mopen=0.55 * laugh,
                  rh=(0.3 + 0.4 * throw, 0.3 + 0.55 * throw, 0.35), lh=(0.25, -0.1 + 0.6 * throw, 0.2))
    F.c.save()
    D = F.S(np.array([[0.0, sill]]))[0]
    F.c.clipRect(skia.Rect.MakeLTRB(-10000, -10000, 10000, float(D[1])))
    figure(F, x, sill + 0.5 * h, h, alive(P, t, seed, 0.5), look, seed=seed)
    F.c.restore()


FLOORS, COLS_B = 5, 10


def _open_t(i: int, j: int) -> float:
    """When window (i, j) of the wide shot flies open."""
    return 121.97 + 1.5 * rnd(i * 31 + j, 7)


def window_throw(F) -> None:
    t = F.t
    F.mood = MOODS["noon"]
    F.cam = Cam(960.0, 540.0, 1.0)
    w.sky(F)
    with F.layer(1.0):
        # the third floor: their window in the middle, two more either side
        wall = A((-100, -100), (2020, -100), (2020, 1200), (-100, 1200))
        wash(F, wall, sch.TILE, 1.0, seed=101, edge=0.0, inset=0, tex=0.8)
        for k in range(5):
            line(F, A((-100, 150 + k * 210), (2020, 150 + k * 210)), 1.0, a=0.25, seed=102 + k, twice=0)
        wins = ((-260.0, 0), (310.0, 1), (880.0, 2), (1450.0, 3), (2020.0, 4))
        for wx, k in wins:
            l, r, tp, sill = wx - 230.0, wx + 230.0, 230.0, 760.0
            Wp = A((l, tp), (r, tp), (r, sill), (l, sill))
            wash(F, Wp, hexc("#4A4A52"), 1.0, seed=110 + k, edge=0.05)
            if k == 2:
                _thrower(F, wx - 90.0, sill, 620.0, TEEN18_S, SB, t, 0.0, face=0.35)
                _thrower(F, wx + 110.0, sill, 600.0, replace(PAL, top=hexc("#F2F2EE"), sleeve=0.0, stripe=None), SP,
                         t, 0.27, face=-0.3)
            else:
                _thrower(F, wx, sill, 600.0, replace(sch.student(300 + k, 18.0), top=hexc("#F2F2EE"), sleeve=0.0,
                                                      stripe=None), 300 + k, t, 0.13 * k, face=0.4 * (k - 2))
            for side, x0 in ((-1, l), (1, r)):
                ex = x0 + side * 120.0
                Q = A((x0, tp), (ex, tp - 16), (ex, sill + 16), (x0, sill))
                wash(F, Q, mix(sch.GLASS, hexc("#FFFFFF"), 0.3), 1.0, seed=120 + k + side, edge=0.1)
                loop(F, Q, 1.6, a=0.7, seed=121 + k + side)
            line(F, A((l - 20, sill), (r + 20, sill)), 10.0, hexc("#D2CABA"), 1.0, seed=130 + k, wob=0.2, twice=0)
            loop(F, Wp, 2.0, a=0.8, seed=131 + k)
    for k in range(5):
        w.papers(F, 118.9 + 0.13 * k, n=26, seed=140 + k, origin=(-260.0 + 570.0 * k, 560.0), spread=380.0,
                 up=900.0, size=1.4)


def building_papers(F) -> None:
    t = F.t
    u = seg(t, 121.97, 125.31)
    F.mood = MOODS["noon"]
    F.cam = Cam(960.0, 560.0, 1.0).tilt(120.0 * ease_in_(u))
    w.sky(F)
    with F.layer(0.0):
        w.clouds(F, (300.0, 1500.0), 220.0, 80.0, seed=150, drift=4.0)
    with F.layer(1.0):
        w.ground(F, 980.0, col=hexc("#CBBFA6"), seed=151)

        def opened(i, j):
            return smooth(seg(t, _open_t(i, j), _open_t(i, j) + 0.3))

        def inside(i, j, rect):
            l, tp, r, b = rect
            lk = sch.student(i * 13 + j * 7, 18.0)
            P = STAND.but(yaw=0.3 * (rnd(i * 13 + j, 2) - 0.5), joy=0.8, mopen=0.4,
                          rh=(0.3, 0.5 + 0.3 * math.sin(t * 6 + i + j), 0.3))
            mini(F, (l + r) / 2, b + (b - tp) * 1.4, (b - tp) * 2.2, P, lk, seed=i * 13 + j)

        sch.building(F, 260.0, 980.0, 1660.0, 230.0, floors=FLOORS, cols=COLS_B, seed=152, opened=opened,
                     inside=inside)
        sch.flag(F, 1780.0, 980.0, 600.0, seed=153)
    for k in range(12):
        i, j = k % FLOORS, (k * 3) % COLS_B
        x = 260.0 + (1400.0 / COLS_B) * (j + 0.5)
        y = 230.0 + 750.0 / (FLOORS + 0.35) * (i + 0.5)
        w.papers(F, _open_t(i, j) + 0.2, n=22, seed=160 + k, origin=(x, y + 120.0 * ease_in_(u)), spread=200.0,
                 up=700.0, size=0.9)


def ease_in_(u: float) -> float:
    return u * u


def sky_papers(F) -> None:
    t = F.t
    u = seg(t, 125.31, 127.527)
    F.mood = MOODS["noon"]
    F.cam = Cam(960.0, 560.0, 1.0).tilt(120.0 + 900.0 * ease_io(u, 1.8))
    w.sky(F, y0=-1200.0, y1=980.0, world=True)
    with F.layer(0.0):
        w.clouds(F, (300.0, 1500.0), 220.0, 80.0, seed=150, drift=4.0)
        w.clouds(F, (700.0, 1300.0), -420.0, 110.0, seed=154, drift=4.0)
    with F.layer(1.0):
        sch.building(F, 260.0, 980.0, 1660.0, 230.0, floors=FLOORS, cols=COLS_B, seed=152,
                     opened=lambda i, j: 1.0, inside=None)
    # the sky full of sheets, rising past us
    for k in range(9):
        w.papers(F, 120.0 + 0.3 * k, n=40, seed=170 + k, origin=(160.0 + 200.0 * k, 1300.0 - 400.0 * u), spread=500.0,
                 up=1800.0, size=1.1)
    # one sheet flies at the lens and fills the page
    k = ease_in_(seg(t, 126.3, 127.52))
    if k > 0:
        s = lerp(40.0, 2600.0, k)
        ang = 0.4 * (1.0 - k)
        with F.screen():
            paper(F, lerp(1300.0, 960.0, k), lerp(700.0, 540.0, k), s, ang=ang, seed=180, lines=k < 0.6)
    F.post.blank = smooth(seg(t, 127.35, 127.52))


SHOTS = ((71.45, street), (77.77, panels), (82.59, dorm), (87.02, study), (89.8, exercises), (96.12, court),
         (100.36, ride_away), (103.0828, race), (106.32, look_back), (107.5272, exam_room), (109.7494, exam_clock),
         (111.9717, exam_pen), (114.1939, exam_face), (BELL, exam_bell), (118.6383, window_throw),
         (121.9717, building_papers), (125.305, sky_papers))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
