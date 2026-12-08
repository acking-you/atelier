"""Part two's end, the first chorus: the county station, P22 and P23 (bc/STORY_v4.md).

On the hit the sun comes out under the cloud bank along the platform and the green train. Grandma
reaches the egg up to his window; the train starts; he turns in to lift his case to the rack, and
when he looks out the roof posts are passing. Then the camera stays on the platform: the last
carriage goes, the friend arrives a minute late, the schoolboy stands between them in his own
gold, and Grandma lowers her hand and walks home to the left, one short step a beat.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.kit import build, fx, nature, props, room, vehicle
from bc.kit.cast import GRANDMA_OLD, HEIGHT, PAL17
from bc.kit.core import TAU, clamp, ease, hexc, lerp, mix, rnd, shade, sk, smooth
from bc.kit.figure import STAND, Pose, alive, figure, mixp, wave
from bc.kit.gait import dist_keys, gait, speed_keys
from bc.kit.light import LIGHTS, mix_light
from bc.kit.relief import Relief
from bc.kit.stage import Cam, band
from bc.story import HIT_CH1, SHOT

from . import _school as S
from ._common import left_self
from ._util import mix_draw

SPAN = (SHOT[22], SHOT[24])
XF = 1.5

SUN = LIGHTS["golden"].but(dir=(0.9, -0.2, 0.4), key=(1.5, 1.1, 0.72), rim=(1.0, 0.7, 0.36), bloom=0.7, warm=0.07,
                           haze=hexc("#D9B89A"), contrast=1.08)
GREY = mix_light(SUN, LIGHTS["mist"], 0.5).but(dir=(0.5, -0.6, 0.6), key=(0.86, 0.8, 0.74), rim=(0.4, 0.36, 0.34),
                                               bloom=0.35, warm=0.02)
GRAN = replace(GRANDMA_OLD, name="grandma_best", top=hexc("#5E5A8E"), apron=None)

GIVE = 131.97                        # the egg passes from her hand to his
START = 133.0                        # the train starts
DOWN = 143.08                        # she lowers her hand and walks home
CAR_W, GAP, CAR0, NCAR = 820.0, 14.0, 380.0, 4
BODY_Y, RAIL_Y = 790.0, 842.0
WIN_N, WIN_W, WIN_T, WIN_B = 9, 58.0, 555.0, 665.0
MY_CAR, MY_WIN = 1, 2
GX, GY = 1098.0, 900.0               # Grandma on the platform
POSTS = (140.0, 560.0, 980.0, 1300.0)

train_d = speed_keys([(START, 0.0), (135.0, 120.0), (137.0, 320.0), (140.0, 620.0), (150.0, 700.0)])


def _td(t: float) -> float:
    return train_d(t) if t > START else 0.0


def _car_x(i: int, t: float) -> float:
    return CAR0 + i * (CAR_W + GAP) + _td(t)


def _win_x(i: int, k: int, t: float) -> float:
    pitch = (CAR_W - 160.0) / WIN_N
    return _car_x(i, t) - CAR_W / 2 + 80.0 + pitch * (k + 0.5)


# ---------------------------------------------------------------------------------------------
# the set
# ---------------------------------------------------------------------------------------------
def _carriage(F, L, tail: bool):
    """A green carriage side on, its anchor the middle of its body's foot: an arched grey roof,
    a yellow line, nine windows (the third of the second carriage open, the rest glazed), a door
    at each end; the holes show the interior painted under it."""
    def build_(R: Relief):
        l, r = -CAR_W / 2, CAR_W / 2
        green, dark = hexc("#3E6E52"), hexc("#2E5440")
        with R.part(6.0):
            R.box(l, -300, r, 0, green, bevel=8.0, rad=10.0)
        with R.part(10.0):
            R.slab([(l + 6, -298), (l + 30, -326), (r - 30, -326), (r - 6, -298)], hexc("#8E9094"), bevel=10.0)
        with R.part(8.0):
            R.box(l + 2, -60, r - 2, -50, hexc("#E8C860"), bevel=2.0)
            R.box(l + 2, -286, r - 2, -278, hexc("#E8C860"), bevel=2.0)
            R.box(l, -14, r, 0, dark, bevel=3.0)
        c = R.c
        pitch = (CAR_W - 160.0) / WIN_N
        for k in range(WIN_N):
            cx = l + 80.0 + pitch * (k + 0.5)
            a, b = cx - WIN_W / 2, cx + WIN_W / 2
            with R.part(12.0):
                R.box(a - 6, WIN_T - BODY_Y - 6, b + 6, WIN_T - BODY_Y, hexc("#E9E2CE"), bevel=2.5)
                R.box(a - 6, WIN_B - BODY_Y, b + 6, WIN_B - BODY_Y + 8, hexc("#E9E2CE"), bevel=2.5)
                R.box(a - 6, WIN_T - BODY_Y, a, WIN_B - BODY_Y, hexc("#E9E2CE"), bevel=2.0)
                R.box(b, WIN_T - BODY_Y, b + 6, WIN_B - BODY_Y, hexc("#E9E2CE"), bevel=2.0)
            pe = skia.Paint(Color=skia.ColorTRANSPARENT)
            pe.setBlendMode(skia.BlendMode.kClear)
            c.drawRect(skia.Rect.MakeLTRB(a, WIN_T - BODY_Y, b, WIN_B - BODY_Y), pe)
            if not (not tail and k == MY_WIN):
                sh = skia.GradientShader.MakeLinear([skia.Point(a, WIN_T - BODY_Y), skia.Point(b, WIN_B - BODY_Y)],
                                                    [sk((0.85, 0.9, 0.95), 0.32), sk((0.6, 0.7, 0.8), 0.12),
                                                     sk((0.95, 0.95, 1.0), 0.3)], [0.0, 0.55, 1.0])
                c.drawRect(skia.Rect.MakeLTRB(a, WIN_T - BODY_Y + (WIN_B - WIN_T) * 0.45, b, WIN_B - BODY_Y),
                           skia.Paint(Shader=sh))
                with R.part(12.0):
                    R.box(a, WIN_T - BODY_Y + (WIN_B - WIN_T) * 0.45 - 3, b, WIN_T - BODY_Y + (WIN_B - WIN_T) * 0.45 + 3,
                          hexc("#E9E2CE"), bevel=1.5)
            else:
                with R.part(12.0):
                    R.box(a, WIN_B - BODY_Y - 14, b, WIN_B - BODY_Y - 8, hexc("#E9E2CE"), bevel=1.5)
        for x in (l + 34, r - 34):
            with R.part(9.0):
                R.box(x - 22, -250, x + 22, -16, shade(green, -0.04), bevel=3.0, rad=3.0)
                R.box(x - 14, -230, x + 14, -170, hexc("#4A5E6E"), bevel=2.0, rad=2.0)
            R.line([(x + 14, -140), (x + 14, -110)], 2.0, dz=2.0)
        if tail:
            with R.part(14.0):
                R.ball(l + 12, -40, 7, col=hexc("#C8362E"))
            R.e.drawCircle(l + 12, -40, 5, skia.Paint(AntiAlias=True, Color=sk(hexc("#FF6A50"), 0.8)))
    return F.relief(("carriage", tail), CAR_W + 60, 380, build_, L, ox=CAR_W / 2 + 30, oy=346, paint=0.7)


def _interior(F, L):
    """What the windows show of a carriage: a warm dim inside, the rack, seat backs, the far side's
    windows bright with the field beyond, a few heads. Anchor as the carriage's."""
    def build_(R: Relief):
        l, r = -CAR_W / 2, CAR_W / 2
        with R.part(0.0):
            R.box(l, -300, r, 0, hexc("#6E5A4A"), bevel=0.0)
        pitch = (CAR_W - 160.0) / WIN_N
        for k in range(WIN_N):
            cx = l + 80.0 + pitch * (k + 0.5)
            R.e.drawRect(skia.Rect.MakeLTRB(cx - 22, -232, cx + 22, -152), skia.Paint(Color=sk(hexc("#F2DCA8"), 0.42)))
        with R.part(6.0):
            R.limb([(l, -246), (r, -246)], [3.0, 3.0], hexc("#B8B0A0"))
            for k in range(WIN_N):
                cx = l + 80.0 + pitch * (k + 0.5)
                R.box(cx - 30, -150, cx - 4, -100, hexc("#4F6E8E"), bevel=5.0, rad=5.0)
                R.box(cx + 4, -150, cx + 30, -100, hexc("#4F6E8E"), bevel=5.0, rad=5.0)
        for k in range(WIN_N):
            if rnd(77, k) < 0.45 and k != MY_WIN:
                cx = l + 80.0 + pitch * (k + 0.5) + 10 * (rnd(78, k) - 0.5)
                with R.part(10.0):
                    R.ball(cx, -170, 15, 16, hexc("#3A2E2A"))
                    R.box(cx - 20, -156, cx + 20, -120, hexc(("#8E6E5A", "#5E6E8A", "#7A7A6A")[k % 3]), bevel=6.0, rad=8.0)
        for k in range(3):
            cx = l + 150 + 230 * k
            with R.part(8.0):
                R.box(cx, -262, cx + 50, -248, hexc(("#8A5A4A", "#4A6A5A", "#7A6A9A")[k]), bevel=3.0, rad=3.0)
    return F.relief(("interior", 1), CAR_W, 300, build_, L, ox=CAR_W / 2, oy=300, paint=0.6, shadow=0.4)


def _canopy(F, L):
    """The platform's roof: a long fascia over the platform (to x 1360) on iron posts with
    brackets, lamps hanging under it. World coordinates."""
    def build_(R: Relief):
        iron, cream = hexc("#355448"), hexc("#E8DFC8")
        with R.part(4.0):
            R.box(-600, 330, 1370, 372, hexc("#7A6E62"), bevel=3.0)
        with R.part(10.0):
            R.box(-600, 300, 1380, 336, cream, bevel=4.0)
            R.box(-600, 296, 1384, 304, iron, bevel=2.0)
        for i in range(int(1980 / 34)):
            x = -600 + i * 34.0
            R.line([(x, 300), (x, 336)], 1.4, dz=-0.8)
        for x in POSTS:
            with R.part(14.0):
                R.limb([(x, 874), (x, 372)], [6.0, 5.0], iron)
                R.box(x - 11, 860, x + 11, 876, iron, bevel=3.0)
                R.limb([(x - 70, 372), (x - 20, 392), (x, 440)], [2.6, 2.4, 2.4], iron)
                R.limb([(x + 70, 372), (x + 20, 392), (x, 440)], [2.6, 2.4, 2.4], iron)
        for x in (350.0, 770.0, 1140.0):
            with R.part(8.0):
                R.limb([(x, 372), (x, 410)], [1.4, 1.4], iron)
                R.ball(x, 418, 12, 9, hexc("#E6D8B8"), rz=8)
        # a board hanging under the roof: marks only
        with R.part(9.0):
            R.limb([(700, 372), (700, 404)], [1.4, 1.4], iron)
            R.limb([(860, 372), (860, 404)], [1.4, 1.4], iron)
            R.box(660, 404, 900, 444, hexc("#2E4A6E"), bevel=3.0, rad=2.0)
        pm = skia.Paint(AntiAlias=True, Color=sk((0.95, 0.95, 0.9), 0.85), StrokeWidth=4.0)
        pm.setStrokeCap(skia.Paint.kRound_Cap)
        for i, (a, b) in enumerate(((690, 740), (756, 790), (806, 870))):
            R.c.drawLine(a, 424, b, 424, pm)
    return F.relief(("canopy", 1), 2100, 620, build_, L, ox=620, oy=-280, paint=0.7)


def _platform(top: float, bottom: float, seed: int = 0):
    """A band painter (relief=True): the ballast and the rails behind the platform, the
    platform's concrete lip with a yellow line, its worn tiles toward us."""
    def painter(R: Relief, xa: float, xb: float):
        bal = hexc("#7A7068")
        with R.part(0.0):
            R.box(xa, top, xb, 864, bal, bevel=0.0)
        for i in range(int((xb - xa) / 7)):
            gx = math.floor(xa / 7) * 7 + i * 7
            sd = int(gx) * 5 + seed
            R.dab(gx + 7 * rnd(sd, 1), top + (864 - top) * rnd(sd, 2), 4, 3, 0.0, 1.2)
        k0 = int(math.floor(xa / 38.0)) - 1
        for k in range(k0, k0 + int((xb - xa) / 38.0) + 3):
            with R.part(2.0):
                R.box(k * 38.0, 840, k * 38.0 + 18, 852, hexc("#6A5040"), bevel=1.5)
        with R.part(4.0):
            R.box(xa, RAIL_Y - 8, xb, RAIL_Y, hexc("#9A9CA2"), bevel=2.0)
            R.box(xa, RAIL_Y - 2, xb, RAIL_Y + 3, hexc("#5A5650"), bevel=1.0)
        with R.part(10.0):
            R.box(xa, 862, xb, 878, hexc("#D8D2C4"), bevel=3.0)
            R.box(xa, 880, xb, 888, hexc("#E2C44E"), bevel=1.0)
            R.box(xa, 888, xb, bottom, hexc("#A2927A"), bevel=0.0)
        X, Y = R.grid()
        R.field(np.where(Y > 888, (Y - 888) * 0.8, 0.0).astype(np.float32))
        row, y0 = 0, 890.0
        c = R.c
        while y0 < bottom:
            rh = 18.0 + row * 10.0
            R.line([(xa, y0 + rh), (xb, y0 + rh)], 1.4 + 0.4 * row, dz=-0.9, blur=0.5)
            pitch = 80.0 + row * 30.0
            q0 = int(math.floor(xa / pitch)) - 1
            for q in range(q0, q0 + int((xb - xa) / pitch) + 3):
                xx = q * pitch + pitch * 0.5 * (row % 2)
                R.line([(xx, y0 + 1), (xx, y0 + rh - 1)], 1.2 + 0.3 * row, dz=-0.9)
                c.drawRect(skia.Rect.MakeLTRB(xx + 1, y0 + 1, xx + pitch - 1, y0 + rh - 1),
                           skia.Paint(Color=sk(shade(hexc("#A2927A"), 0.06 * (rnd(seed + row, q) - 0.5)), 0.6)))
            y0 += rh
            row += 1
    return painter


def _world(F, L, sun: float, t: float):
    with F.layer(0.0):
        nature.sky(F, -300.0, 700.0, L)
        if sun > 0.01:
            nature.sun(F, 1690.0, 418.0, 26.0, L, a=sun)
        nature.clouds(F, [(1000, 350, 2400, 150, "bank", 701), (250, 220, 900, 110, "bank", 702),
                          (1550, 190, 900, 100, "bank", 703)], L, drift=2.0)
    with F.layer(0.07):
        band(F, "p22m", -2000, 4000, 440, 720, nature.mountains(L, 700.0, 150.0, 704, shade(mix(L.sky[1], L.haze, 0.5), -0.05),
                                                               wl=900.0), relief=True, fog=0.5, paint=2.0, ao=0.3,
             shadow=0.3, rim=0.7)
    with F.layer(0.18):
        band(F, "p22h", -2000, 4000, 600, 760, nature.hills(L, 736.0, 70.0, 705, hexc("#7A8A5E"), wood=hexc("#6A7E52")),
             relief=True, fog=0.35, paint=1.4)
        for i, x in enumerate((-200.0, 160.0, 1500.0, 1850.0)):
            F.blit(build.block(F, 260, 140 + 30 * (i % 2), L, floors=3, bays=4, seed=706 + i, roof="tile", fog=0.3,
                               door=None), x, 750.0)
    with F.layer(0.32):
        band(F, "p22pad", -2000, 4000, 720, 800, nature.paddies(L, 740.0, 800.0, 721, gold=0.25, rows=5), relief=True,
             paint=0.9, fog=0.12)
        for i, x in enumerate((-120.0, 330.0, 760.0, 1240.0, 1680.0, 2100.0)):
            F.blit(build.house(F, 190.0, 120.0, L, seed=722 + i, fog=0.12, windows=(0.25, 0.75)), x, 742.0)
            F.blit(nature.tree(F, "round", 150.0 + 40 * rnd(728, i), 728 + i, L, fog=0.1), x + 120.0, 745.0)
    with F.layer(0.55):
        for i in range(9):
            x = -300.0 + i * 300.0 + 90.0 * rnd(710, i)
            F.blit(nature.tree(F, "poplar", 240.0 + 60.0 * rnd(711, i), 712 + i, L, fog=0.05), x, 810.0,
                   skew=nature.sway(t, 712 + i, 0.008))
    with F.layer(0.8):
        band(F, "p22hed", -2000, 4000, 740, 830, S.hedge(826.0, 730, col="#5E7E46"), relief=True, paint=1.0)
        for x in (-200.0, 420.0, 1060.0, 1700.0):
            F.blit(build.lamp_post(F, 330.0, L, col="#4A4E54"), x, 828.0)


def _train(F, L, t):
    """The carriages and their interiors; him at his window (clipped to it); the wheels."""
    inter = _interior(F, L)
    for i in range(NCAR):
        cx = _car_x(i, t)
        if cx + CAR_W / 2 < -200 or cx - CAR_W / 2 > 2200:
            continue
        F.blit(inter, cx, BODY_Y)
        if i == MY_CAR:
            _him(F, L, t)
        F.blit(_carriage(F, L, i == 0), cx, BODY_Y)
        # the vestibule between carriages
        if i < NCAR - 1:
            F.c.drawRect(skia.Rect.MakeLTRB(cx + CAR_W / 2 - 2, 520, cx + CAR_W / 2 + GAP + 2, 780),
                         skia.Paint(AntiAlias=True, Color=sk(shade(hexc("#2A2A2E"), 0.0))))
        for u in (-0.33, 0.33):
            bx = cx + u * CAR_W
            F.c.drawRoundRect(skia.Rect.MakeLTRB(bx - 60, 786, bx + 60, 814), 6, 6,
                              skia.Paint(AntiAlias=True, Color=sk(shade(hexc("#2E2E32"), 0.04 * L.key[0]))))
            for dx in (-34.0, 34.0):
                vehicle.wheel(F, bx + dx, RAIL_Y, 21.0, _td(t) / 21.0, L, hub="#8A8E94")


def _him(F, L, t):
    """At the open window: looking down at her, the egg taken at GIVE; then he turns in to lift the
    case to the rack, and looks out again as the posts go by."""
    look, h = S.T18, S.H18
    wx = _win_x(MY_CAR, MY_WIN, t)
    x, y = wx - 6.0, BODY_Y - 12.0
    turn_in = smooth((t - 133.35) / 0.6) * (1.0 - smooth((t - 135.7) / 0.6))
    lift = smooth((t - 133.9) / 1.4)
    P = Pose(yaw=0.55, lean=0.22, pu=-0.1, hy=-0.35, hp=0.35)
    P = alive(P, t, 51, 0.7)
    gran_hand = S.joint(GX, GY, HEIGHT["grandma"], _gran_pose(t), GRAN, "wrl")
    reach_k = smooth((t - 131.05) / 0.75) * (1.0 - smooth((t - 132.15) / 0.6))
    if reach_k > 0.0:
        tgt = gran_hand + np.array([2.0, -6.0])
        R_ = S.reach(look, P.but(lean=0.42, pu=-0.16, hp=0.5), "r", h, x, y, tgt)
        P = mixp(P, R_, reach_k)
    keep = smooth((t - 132.2) / 0.5) * (1.0 - turn_in)
    if keep > 0.0:
        P = mixp(P, P.but(rh=(0.38, -0.32, 0.12), hy=-0.25), keep)
    if turn_in > 0.0:
        up = np.array([x - 10.0, lerp(BODY_Y - 20.0, BODY_Y - 300.0, lift)])
        Q = Pose(yaw=2.7, lean=0.02 - 0.06 * lift, hp=-0.25 * lift)
        Q = S.reach(look, Q, "r", h, x, y, up + np.array([14.0, 0.0]))
        Q = S.reach(look, Q, "l", h, x, y, up + np.array([-14.0, 0.0]))
        P = mixp(P, Q, turn_in)
    back = smooth((t - 135.9) / 0.6)
    if back > 0.0:
        P = P.but(hy=P["hy"] - 0.5 * back, hp=P["hp"] - 0.2 * back)
    hold = t >= GIVE

    def egg(R, J):
        if hold and turn_in < 0.3:
            hx, hy_ = J["handr"]
            S.egg_at(R, float(hx) + 2.0, float(hy_) - 4.0, 13.0)

    def case(R, J):
        if 0.05 < turn_in and t > 133.5:
            a, b = J["handr"], J["handl"]
            cx, cy = float(a[0] + b[0]) / 2, float(a[1] + b[1]) / 2
            with R.part(100.0):
                R.box(cx - 46, cy - 6, cx + 46, cy + 52, hexc("#7A5A44"), bevel=8.0, rad=7.0)
                R.box(cx - 12, cy - 12, cx + 12, cy - 4, hexc("#3A3030"), bevel=2.0)
    gh = S.joint(x, y, h, P, look, "wrr")
    c = F.c
    c.save()
    clip = skia.Path()
    clip.addRect(skia.Rect.MakeLTRB(wx - WIN_W / 2, WIN_T, wx + WIN_W / 2, WIN_B - 8))
    if reach_k > 0.02:
        clip.addRect(skia.Rect.MakeLTRB(float(gh[0]) - 24.0, WIN_B - 20.0, float(gh[0]) + 26.0, float(gh[1]) + 26.0))
    c.clipPath(clip, skia.ClipOp.kIntersect, True)
    figure(F, x, y, h, P, look, seed=51, props={"hand_r": egg, "front": case}, shadow=0.0, pad=0.3)
    c.restore()
    if reach_k > 0.02:
        # the arm that comes out of the window is drawn over the sill
        c.save()
        arm = skia.Path()
        arm.addRect(skia.Rect.MakeLTRB(float(gh[0]) - 24.0, WIN_B - 8.0, float(gh[0]) + 26.0, float(gh[1]) + 26.0))
        c.clipPath(arm, skia.ClipOp.kIntersect, True)
        figure(F, x, y, h, P, look, seed=51, props={"hand_r": egg}, shadow=0.0, pad=0.3)
        c.restore()


def _gran_pose(t: float) -> Pose:
    """Grandma by the window: the egg reached up (GIVE), then her hand up as the train goes, held
    until DOWN."""
    P = Pose(yaw=2.35, hy=-0.35, hp=-0.35, rh=(0.3, -0.62, 0.12), lh=(0.25, -0.55, 0.1))
    P = alive(P, t, 52, 0.7)
    up = smooth((t - 130.3) / 1.2) * (1.0 - smooth((t - 132.1) / 0.6))
    if up > 0.0:
        P = mixp(P, P.but(lh=(0.18, 0.92, 0.12), hp=-0.55, lean=-0.06), up)
    wave_k = smooth((t - 133.3) / 1.2) * (1.0 - smooth((t - DOWN) / 0.8))
    if wave_k > 0.0:
        hand = wave(t, 1.0, big=True, rate=0.0)
        P = mixp(P, P.but(lh=(hand[0], hand[1], hand[2]), yaw=lerp(2.35, 2.5, smooth((t - 134.5) / 2.5)),
                          hy=lerp(-0.35, -0.6, smooth((t - 134.5) / 2.5)), hp=-0.15), wave_k)
    return P


def _grandma(F, L, t):
    h = HEIGHT["grandma"]
    P = _gran_pose(t)
    x = GX
    walk = smooth((t - (DOWN + 0.5)) / 0.7)
    if t > DOWN + 0.3:
        d = speed_keys([(DOWN + 0.5, 0.0), (DOWN + 1.6, 30.0), (160.0, 30.0)])
        base = Pose(rh=(0.3, -0.62, 0.12), lean=0.05)
        g = gait(t, GX, d, GRAN, h, face=-1, cadence=1.0, high=0.4, hold="r", base=base)
        G = g.pose.but(yaw=TAU - math.pi / 2)
        P = mixp(P, G, walk)
        x = g.x
    hold_egg = t < GIVE

    def egg(R, J):
        if hold_egg:
            hx, hy_ = J["handl"]
            S.egg_at(R, float(hx) - 2.0, float(hy_) - 5.0, 12.0)

    def stick(R, J):
        props.stick(R, J["handr"], 0.0, lean=0.08)
    figure(F, x, GY, h, P, GRAN, seed=52, props={"hand_l": egg, "hand_r": stick})


def _friend(F, L, t):
    """A minute late, on his bicycle from the right; a foot down; an arm up at nothing."""
    if t < 139.9:
        return
    fh = HEIGHT["pal17"]
    r = 46.0
    d = dist_keys([(140.2, 0.0), (141.2, 400.0), (142.1, 520.0)])(t)
    bx = -110.0 + d
    roll = d / r
    y = 918.0
    geo = S.bike_geom(bx, y, r, roll, 1)
    down = smooth((t - 141.9) / 0.4)
    P = S.ride_pose(PAL17, fh, bx - 4.0, y, geo, face=1, lean=0.3 - 0.15 * down, foot_down=down)
    P = alive(P, t, 53, 0.6 + 1.2 * down).but(breath=P["breath"] * (1.0 + 1.5 * down))
    arm = smooth((t - 142.5) / 0.9)
    if arm > 0.0:
        P = mixp(P, P.but(rh=wave(t, 1.0, big=True, rate=0.0), hy=-0.2, hp=-0.2, tw=-0.1), arm)
    S.bicycle(F, bx, y + 4.0, r, roll, 1, L=L)
    figure(F, bx - 4.0, y, fh, P, PAL17, seed=53)


def _schoolboy(F, L, t):
    """The schoolboy who stays: in the signed tracksuit, earphones round his neck, in his own
    gold, watching the train go."""
    a = smooth((t - 139.3) / 1.6)
    if a < 0.01:
        return
    look, h = S.T17, S.H17
    P = alive(STAND.but(yaw=1.25, hy=0.2, hp=-0.04), t, 54, 0.8)

    def cord(R, J):
        nk, ch = J["neck"], J["chest"]
        p = skia.Paint(AntiAlias=True, Color=sk((0.96, 0.95, 0.92), 0.95), StrokeWidth=1.6)
        p.setStyle(skia.Paint.kStroke_Style)
        pa = skia.Path()
        pa.moveTo(float(nk[0]) - 12, float(nk[1]) + 2)
        pa.quadTo(float(ch[0]) + 2, float(ch[1]) + 10, float(nk[0]) + 14, float(nk[1]) + 2)
        R.c.drawPath(pa, p)
        for dx in (-6.0, 7.0):
            R.c.drawCircle(float(ch[0]) + dx, float(ch[1]) + 6, 2.6, skia.Paint(AntiAlias=True, Color=sk((0.98, 0.98, 0.96))))
    left_self(F, 770.0, 910.0, h, P, look, "teen", a=a, props={"front": cord})


def scene(F, L, sun: float) -> None:
    F.light = L
    t = F.t
    F.cam = Cam(960.0, 530.0, 1.05).drift(t, 0.8, 22)
    _world(F, L, sun, t)
    with F.layer(1.0):
        band(F, "p22pl", -2000, 4000, 780.0, 1150.0, _platform(780.0, 1150.0, 22), relief=True, paint=0.7, ao=0.5)
        _train(F, L, t)
        F.blit(_canopy(F, L), 0.0, 0.0)
        room.clock(F, 760.0, 480.0, 26.0, t, L, rate=0.2)
        F.c.drawLine(760.0, 372.0, 760.0, 456.0, skia.Paint(AntiAlias=True, Color=sk((0.2, 0.3, 0.26)), StrokeWidth=2.0))
        _grandma(F, L, t)
        _schoolboy(F, L, t)
        _friend(F, L, t)
    with F.layer(1.3):
        band(F, "p22fr", -2000, 4000, 900.0, 1300.0, nature.fringe(L, 1170.0, 120.0, 720, col="#3E5E38", ferns=0.5),
             relief=True, paint=1.0, rim=1.6)
    with F.screen():
        if sun > 0.01:
            fx.rays(F, 1690.0, 418.0, L, n=11, a=0.17 * sun, aim=math.pi * 0.93)
            fx.lens_glow(F, 1690.0, 418.0, 700.0, L.sun, a=0.06 * sun)
        fx.motes(F, 60, (0, 380, 1920, 1000), L, a=0.5 * (0.4 + 0.6 * sun), seed=22)
        wind = smooth((t - 139.6) / 0.6) * (1.0 - smooth((t - 142.5) / 1.5))
        if wind > 0.01:
            fx.falling(F, 9, (0, 700, 1920, 1000), a=0.85 * wind, seed=23, speed=24.0, size=6.0, wind=260.0,
                       col=("#B8A060", "#E8DCC0", "#9AAE5A"))


def draw(F) -> None:
    t = F.t
    w = ease(clamp((t - HIT_CH1) / 1.0))
    mix_draw(F, lambda G: scene(G, GREY, 0.0), lambda G: scene(G, SUN, 1.0), w)
