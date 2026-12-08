"""Part 4c, the city: the overpass after rain (259.05 to 278.083).

  259.05   the band stops: a pedestrian overpass after rain, from the side, a river of car lights
           flowing out from under it; the Man runs in from the right and stops, bent over, out of
           breath; at the other end, in his own light, the Boy is waiting; LRC 55 (261.63) the Man
           straightens and looks at him, and starts to walk
  263.08   on the bridge: the Man walks to him slowly; face to face; the Boy smiles and takes off
           his straw hat (268.2)
  270.56   LRC 56, closer: the Boy holds the hat out; the Man takes it; for a moment both hold it
  274.19   the Boy steps back two paces, smiling; the wind rises (gold leaves, the lights
           blooming) to the hit (278.08)
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from bc.book import world as w
from bc.book.act import Persp, alive, body_pt, breathe_hard, hand_at, steps
from bc.book.canvas import Cam, MOODS
from bc.book.cast import CHILD, him
from bc.book.core import A, BAND_BOT, BAND_TOP, W, clamp, ease, ease_io, ellipse, hexc, lerp, mix, rnd, seg, \
    shade, smooth
from bc.book.figure import HALF_PI, STAND, Pose, _View, build_of, figure, mixp, solve
from bc.book.gait import BEAT_S, gait, speed_keys
from bc.book.pencil import fill, glow, line, loop, shadow, wash
from bc.book.props import held_hat, worn_hat
from bc.story import SEED

from . import _campus as cmp
from . import _city as cty

SPAN = (259.05, 278.083)
CUTS = (263.0828, 270.56, 274.1939)

SM = SEED["man"]
MAN = him(25)
NIGHT = replace(MOODS["night"], tint=hexc("#CBC4CA"))     # the lamps light them
GOLD = hexc("#E9B949")


# ---------------------------------------------------------------------------------------------
# 259.05 the Man arrives
# ---------------------------------------------------------------------------------------------
BOY_X1 = -2.4
STOP_X1 = 2.4
ARRIVE = speed_keys([(259.05, 5.5 * cty.OV_S), (259.9, 5.0 * cty.OV_S), (260.6, 0.0)])
M0_X1 = cty.ov_x(STOP_X1) + ARRIVE(260.5)
BENT = (260.45, 260.85)
STRAIGHT = (261.45, 262.15)
WALK1 = speed_keys([(262.35, 0.0), (262.8, 0.85 * cty.OV_S), (263.1, 0.85 * cty.OV_S)])


def _bent(P: Pose, look, k: float) -> Pose:
    """Bent over with the hands on the knees, by k."""
    if k <= 0:
        return P
    Q = P.but(lean=P["lean"] + 0.55 * k, bend=P["bend"] + 0.2 * k, pu=P["pu"] - 0.05 * k, hp=P["hp"] - 0.35 * k)
    J = solve(look, Q)
    for side in ("l", "r"):
        tgt = J["knee" + side] + np.array([0.035, 0.03, 0.0])
        Q[side + "h"] = tuple(lerp(a_, b_, k) for a_, b_ in zip(P[side + "h"], hand_at(look, Q, side, tgt, J)))
    return Q


def arrive(F) -> None:
    t = F.t
    F.mood = NIGHT
    F.cam = Cam(960.0, 520.0, 1.0 + 0.14 * ease_io(seg(t, 259.05, 263.0828), 2.0))
    hm, hb = 1.75 * cty.OV_S, 1.25 * cty.OV_S

    def people(F):
        # the Boy at the far end, in his own light, waiting
        bx = cty.ov_x(BOY_X1)
        P = alive(STAND.but(yaw=HALF_PI - 0.25, joy=0.35 + 0.4 * smooth(seg(t, 261.8, 262.6)), mouth=0.45), t, 3,
                  0.5)
        cty.pool(F, bx, cty.OV_Y + 3.0, 200.0, hexc("#FFD58E"), 0.45)
        figure(F, bx, cty.OV_Y, hb, P, CHILD, seed=3)
        # the Man: running in, stopping, bent over and out of breath, then up and toward him
        g = gait(t, M0_X1, ARRIVE, MAN, hm, yaw=-HALF_PI, run=1.0, cadence=2.0 / BEAT_S)
        P, x = g.pose, g.x
        if t > BENT[0]:
            P = P.but(lh=(0.05, -0.95, 0.05), rh=(0.03, -0.95, 0.05))
            k = smooth(seg(t, *BENT)) * (1.0 - smooth(seg(t, *STRAIGHT)))
            P = breathe_hard(_bent(mixp(g.pose, P, smooth(seg(t, BENT[0], BENT[0] + 0.3))), MAN, k), t,
                             1.0 - 0.5 * smooth(seg(t, 261.6, 263.0)))
            P = P.but(hy=0.0, eye=1.05, brow=0.3)
        if t > 262.35:
            g2 = gait(t, x, WALK1, MAN, hm, yaw=-HALF_PI)
            P = breathe_hard(g2.pose, t, 0.4).but(brow=0.3)
            x = g2.x
        shadow(F, x, cty.OV_Y, hm * 0.14, hm * 0.025, 0.2)
        figure(F, x, cty.OV_Y, hm, P, MAN, seed=SM)

    with F.layer(1.0):
        cty.overpass_side(F, t, people)


# ---------------------------------------------------------------------------------------------
# 263.08 on the walkway: face to face, the hat
# ---------------------------------------------------------------------------------------------
PRD = Persp(horizon=440.0, cam_h=1.45, f=900.0)        # standing on the walkway, looking across it
PRR = Persp(horizon=440.0, cam_h=7.45, f=900.0)        # the same camera over the road below
D_FIG, D_BACK = 3.2, 4.6
SD = PRD.f / D_FIG
YD = PRD.horizon + PRD.cam_h * SD
HM, HB = 1.75 * SD, 1.25 * SD
BOY_XD = -0.5
MAN_STOP = 0.33
LAMPS_D = (-3.4, 3.6)


def xd(xm: float) -> float:
    return PRD.cx + xm * SD


WALK2 = speed_keys([(263.08, 1.0 * SD), (266.0, 1.0 * SD), (266.9, 0.0)])
M0_XD = xd(MAN_STOP) + WALK2(266.8)
# two paces back: the near foot, the far one past it, the near one beside it again
STEP_BACK = (("r", 274.6, 275.0, -0.35 * SD), ("l", 275.0, 275.5, -0.7 * SD), ("r", 275.6, 275.95, -0.35 * SD))
B0_XD = xd(BOY_XD)


def deck(F, t: float, figures, bloom: float = 0.0, wind: float = 0.0) -> None:
    """The walkway seen across: the back railing, the street canyon and its traffic beyond it, the
    wet floor and the lamps' pools; figures(F) draws the people standing on YD (world units of the
    layer, SD a metre)."""
    w.sky(F, y0=-300.0, y1=PRD.horizon + 10.0, world=True)
    w.stars(F, 50, seed=31, a=0.45, y1=400.0)
    w.moon(F, 1460.0, 140.0, 26.0, a=0.9)
    cmp.skyline(F, PRD.horizon + 2.0, seed=33, lit=0.9, hmax=220.0, col="#2E3656", x0=-400.0, x1=2400.0)
    cty.road(F, PRR, 20.0, 420.0, seed=34)
    cty.traffic(F, PRR, t, 22.0, 140.0, seed=35, bloom=bloom)
    # the walkway's back edge, the railing, the lamps
    l, tp, r, b = F.view(60)
    yb = cty.pp(PRD, 0.0, 0.0, D_BACK + 0.15)[1]
    wash(F, A((l, yb), (r, yb), (r, b), (l, b)), cty.WET, 1.0, seed=36, edge=0.0, grad=0.06, light=(0, 1), inset=0,
         tex=0.6)
    cty.railing_pp(F, PRD, -9.0, 9.0, 0.0, D_BACK, bar=0.18, bar_a=0.6, post=1.6, seed=37)
    s = PRD.f / D_BACK
    for k, x in enumerate(LAMPS_D):
        bx, by = cty.pp(PRD, x, 0.0, D_BACK)
        line(F, A((bx, by), (bx, tp - 100.0)), 0.07 * s, cty.RAIL, 1.0, seed=38 + k, wob=0.1)
        glow(F, bx, tp + 40.0, 520.0 * (1.0 + 0.4 * bloom), hexc("#FFD48A"), 0.25 * (1.0 + 0.6 * bloom))
        cty.pool(F, bx, YD - 40.0, 520.0, hexc("#FFD48A"), 0.3 * (1.0 + bloom))
    # puddles on the walkway with the lights in them
    for k, (x, z, rx) in enumerate(((-2.2, 2.6, 0.6), (1.9, 2.4, 0.45), (0.2, 3.9, 0.5))):
        px, py = cty.pp(PRD, x, 0.0, z)
        sc = PRD.f / z
        E = ellipse(px, py, rx * sc, rx * sc * 0.12, 20)
        wash(F, E, mix(cty.WET, hexc("#8E9AB8"), 0.35), 0.7, seed=40 + k, edge=0.2, tex=0.2)
    figures(F)


def _at(x: float, y: float, h: float, yaw: float, v) -> np.ndarray:
    """World point of body point v of a figure standing at (x, y), h tall, facing yaw."""
    return _View(x, y, h, yaw).pt(np.asarray(v, dtype=np.float64))


HAT_UP = (268.2, 268.6)          # his hand goes up to the brim
HAT_OFF = (268.6, 269.35)        # the hat comes off and down to his chest
OUT = (270.85, 271.55)           # he holds it out
TAKE = (271.45, 272.2)           # the Man's hands come to it
LET_GO = (273.35, 273.85)        # the Boy lets go
CHEST = (273.55, 274.15)         # the Man brings it to his chest


def _scene(F, t: float, wind: float) -> None:
    """The two on the walkway, the hat between them (world units of the deck's layer)."""
    # the Man walking in and stopping; at rest the gait keeps his feet where they landed
    g = gait(t, M0_XD, WALK2, MAN, HM, yaw=-HALF_PI)
    mx = g.x
    PM = g.pose.but(hy=0.0)
    if t < 266.8:
        PM = breathe_hard(PM, t, 0.25 * (1.0 - smooth(seg(t, 264.0, 266.5))))
    rest = smooth(seg(t, 266.4, 267.0))
    PM = PM.but(hp=lerp(0.05, 0.28, rest), lean=PM["lean"] + 0.04 * rest, hy=0.5 * rest, brow=0.35 - 0.15 * smooth(seg(t, 269.5,
                                                                                                         271.0)),
                mouth=lerp(0.1, 0.4, smooth(seg(t, 269.0, 270.2))), eye=0.92, sway=0.6 * wind * math.sin(t * 7.0))
    PM = alive(PM, t, SM, 0.4 * rest)
    # the Boy: standing, smiling up at him; later two paces back
    dxb, PB = steps(t, CHILD, STAND.but(yaw=HALF_PI), STEP_BACK, HB)
    bx = B0_XD + dxb
    PB = PB.but(hp=-0.28, hy=-0.5, joy=0.5 + 0.45 * smooth(seg(t, 266.0, 267.2)), mouth=0.65,
                     sway=1.2 * wind * math.sin(t * 8.0) + 0.6 * wind)
    PB = alive(PB, t, 3, 0.4)
    # the hat: on his head, coming off, at his chest, held out, both holding, the Man's
    hw = worn_hat(CHILD, PB, bx, YD, HB)
    R = hw[5]
    chest_b = _at(bx, YD, HB, PB["yaw"], (0.3, 0.56, 0.0))
    out_p = _at(bx, YD, HB, PB["yaw"], (0.46, 0.62, 0.0))
    chest_m = _at(mx, YD, HM, PM["yaw"], (0.2, 0.6, 0.0))
    held = (HAT_UP[1] <= t)
    if not held:
        hat = None
    else:
        u = ease_io(seg(t, *HAT_OFF), 2.0)
        lift = math.sin(math.pi * u) * 0.35 * HB
        cx = lerp(hw[0], chest_b[0], u)
        cy = lerp(hw[1], chest_b[1], u) - lift
        yaw, pitch, roll = lerp(hw[2], HALF_PI + 0.35, u), lerp(hw[3], 0.55, u), lerp(hw[4], 0.0, u)
        o = ease_io(seg(t, *OUT), 2.0)
        cx, cy = lerp(cx, out_p[0], o), lerp(cy, out_p[1], o)
        c = ease_io(seg(t, *CHEST), 2.0)
        cx, cy = lerp(cx, chest_m[0], c), lerp(cy, chest_m[1], c)
        yaw = lerp(yaw, -HALF_PI - 0.35, c)
        hat = (cx, cy, yaw, pitch, roll)
    if held:
        PB = PB.but(hat=0.0)
    # the hands: the Boy's on the brim from HAT_UP to LET_GO, the Man's from TAKE on
    k_b = smooth(seg(t, *HAT_UP)) * (1.0 - smooth(seg(t, *LET_GO)))
    k_m = smooth(seg(t, *TAKE))
    if k_b > 0:
        if hat is None:
            tgt_r = np.array([hw[0] + 0.6 * R, hw[1] + 0.2 * R])
            tgt_l = tgt_r
        else:
            tgt_r = np.array([hat[0] - 0.9 * R, hat[1] + 0.25 * R])
            tgt_l = np.array([hat[0] - 0.75 * R, hat[1] + 0.15 * R])
        for side, tg, dep in (("r", tgt_r, 0.1), ("l", tgt_l, -0.1)):
            if side == "l" and not held:
                continue
            v = body_pt(tg[0], tg[1], bx, YD, HB, PB["yaw"], depth=dep)
            PB[side + "h"] = tuple(lerp(a_, b_, k_b) for a_, b_ in zip(PB[side + "h"], hand_at(CHILD, PB, side, v)))
    if k_m > 0 and hat is not None:
        for side, dx, dep in (("l", 0.85, 0.1), ("r", 0.75, -0.1)):
            v = body_pt(hat[0] + dx * R, hat[1] + 0.2 * R, mx, YD, HM, PM["yaw"], depth=dep)
            PM[side + "h"] = tuple(lerp(a_, b_, k_m) for a_, b_ in zip(PM[side + "h"], hand_at(MAN, PM, side, v)))
    # the Boy's own light on the wet floor
    cty.pool(F, bx, YD + 4.0, 420.0 * (1.0 + 0.3 * wind), hexc("#FFD58E"), 0.45 * (1.0 + 0.4 * wind))
    shadow(F, mx, YD, HM * 0.13, HM * 0.02, 0.22)
    figure(F, bx, YD, HB, PB, CHILD, seed=3, skip=("arm_r",))
    figure(F, mx, YD, HM, PM, MAN, seed=SM, skip=("arm_l",))
    if hat is not None:
        held_hat(F, hat[0], hat[1], R, hat[2], hat[3], hat[4], seed=3 * 101 + 190)
    figure(F, bx, YD, HB, PB, CHILD, seed=3, parts=("arm_r",))
    figure(F, mx, YD, HM, PM, MAN, seed=SM, parts=("arm_l",))


def _gust(F, t: float, k: float, seed: int = 0) -> None:
    """Gold leaves blown across the picture from the left, more and faster with k (screen units)."""
    if k <= 0.0:
        return
    with F.screen():
        n = int(46 * k)
        for i in range(n):
            v = (700.0 + 900.0 * rnd(seed + i, 1)) * (0.5 + 0.5 * k)
            x = -120.0 + (rnd(seed + i, 2) * 2300.0 + v * t) % 2300.0
            y = BAND_TOP + 20.0 + (BAND_BOT - BAND_TOP - 40.0) * rnd(seed + i, 3) + 40.0 * math.sin(t * 3.0 + i)
            s = 10.0 + 12.0 * rnd(seed + i, 4)
            ang = t * (5.0 + 6.0 * rnd(seed + i, 5)) + i
            fl = 0.35 + 0.65 * abs(math.cos(ang))
            fan = [(0.0, 0.0)] + [(math.cos(g) * s, math.sin(g) * s * fl) for g in np.linspace(-1.1, 1.1, 7)]
            c, sn = math.cos(ang * 0.4), math.sin(ang * 0.4)
            Q = np.array(fan) @ np.array([[c, sn], [-sn, c]]) + (x, y)
            fill(F, Q, mix(GOLD, hexc("#F4D878"), rnd(seed + i, 6)), 0.95)


def face_to_face(F) -> None:
    t = F.t
    F.mood = NIGHT
    if t < 270.56:
        F.cam = Cam(960.0, 540.0, 1.0 + 0.05 * ease_io(seg(t, 263.08, 270.56), 2.0))
    elif t < 274.1939:
        F.cam = Cam(935.0, 525.0, 1.9 + 0.08 * ease_io(seg(t, 270.56, 274.19), 2.0))
    else:
        F.cam = Cam(880.0, 580.0, 1.16 + 0.1 * ease_io(seg(t, 274.19, 278.08), 2.0))
    wind = smooth(seg(t, 275.4, 278.0))
    bloom = 0.8 * smooth(seg(t, 276.0, 278.08))
    with F.layer(1.0):
        deck(F, t, lambda G: _scene(G, t, wind), bloom=bloom, wind=wind)
    _gust(F, t, wind, seed=7)


SHOTS = ((259.05, arrive), (263.0828, face_to_face))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
