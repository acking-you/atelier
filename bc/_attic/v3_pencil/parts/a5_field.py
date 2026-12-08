"""Part 5b, the field (288.36 to the end).

  288.36   LRC 59: the village road goes on from the run without a cut: the Man slows and stops,
           out of breath, the hat at his chest; the Boy runs on, out of the picture to the left
  291.97   from behind the Man: the ridge path through the paddies to the rising sun; the Boy runs
           away along it, smaller and smaller, into the light; the hat hangs from the Man's hand
  303.08   the field at sunrise, the opening's picture: on the far ridge the Boy stops, turns to us
           and waves with his whole arm, smiling; then he runs on into the sun, the light takes him
           (a gold bloom) and dragonflies lift where he was; the band ends (314.3)
  314.3    the Man alone on the near ridge, the wind in the rice: he looks at the hat, looks up,
           puts it on; the caption writes itself into the sky (318.64, bc/text.py); he turns and
           walks back right, toward his life; far off, smoke rises from Grandma's chimney; the
           camera rises to the sky as at the opening; black on the last sound (335.3)

The sun is on the left in all of it: the way the Boy went.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from bc.book import vista as v
from bc.book import world as w
from bc.book.act import Persp, alive, body_pt, breathe_hard, bump, hand_at, persp_walk, turn, wave_arm
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.cast import CHILD
from bc.book.core import A, clamp, ease, ease_io, hexc, lerp, mix, rnd, seg, shade, smooth
from bc.book.figure import HALF_PI, STAND, _View, build_of, figure, mixp
from bc.book.gait import gait, speed_keys
from bc.book.head import _HAT_E, _Head
from bc.book.pencil import glow, shadow
from bc.book.props import held_hat, worn_hat
from bc.story import LAST_SOUND

from . import _run as run
from . import _village as vil

SPAN = (288.36, 337.5)
CUTS = (291.9717, 303.0828, 314.3)

SM = run.SM
MAN = run.MAN
MAN_HAT = replace(MAN, name="man_hat", hat="straw")
HAT_SEED = 3 * 101 + 190


def _at(x: float, y: float, h: float, yaw: float, vb) -> np.ndarray:
    """World point of body point vb of a figure standing at (x, y), h tall, facing yaw."""
    return _View(x, y, h, yaw).pt(np.asarray(vb, dtype=np.float64))


# ---------------------------------------------------------------------------------------------
# 288.36 the road: he stops
# ---------------------------------------------------------------------------------------------
def _man_stopping(t: float):
    P = run.man_pose(t, run_k=1.0 - 0.75 * seg(t, 288.36, 290.4))
    k = smooth(seg(t, 290.1, 290.7))
    if k > 0:
        rest = breathe_hard(STAND.but(yaw=-HALF_PI, lean=0.06), t, 1.0 - 0.4 * seg(t, 290.7, 292.0))
        rest["lh"] = P["lh"]
        rest = rest.but(hy=0.25 + 0.1 * smooth(seg(t, 290.8, 291.6)), hp=-0.05, brow=0.35)
        P = mixp(P, rest, k)
    return P


def road(F) -> None:
    t = F.t
    run.village(F, t, runners_fn=lambda G: run.runners(G, t, run.X1, run.RUN_Y, run.K,
                                                       man_pose_fn=_man_stopping))


# ---------------------------------------------------------------------------------------------
# 291.97 from behind him: the Boy runs away into the sun
# ---------------------------------------------------------------------------------------------
PRB = Persp(horizon=470.0, cam_h=1.1, f=1300.0)
SUN_B = (905.0, 452.0)
BOY_B = speed_keys([(291.9717, 3.25), (303.1, 3.25)])
MAN_B = (0.48, 3.2)


def _keep(x: float, z: float) -> bool:
    return abs(x + 0.45) > 0.55


def behind(F) -> None:
    t = F.t
    F.mood = mix_mood(run.MORNING, MOODS["golden"], 0.35)
    F.cam = Cam()
    pr = PRB
    m = F.mood
    hz = pr.horizon
    w.sky(F, y0=-200.0, y1=hz + 10.0, world=True)
    with F.layer(0.0):
        vil.sun_glow(F, SUN_B[0], SUN_B[1] - 8.0 * seg(t, 291.97, 303.08), 30.0)
        w.clouds(F, (-560.0, 640.0), 220.0, 70.0, seed=101, drift=3.0, a=0.7)
    with F.layer(0.1):
        w.hills(F, hz - 2.0, 110.0, col=mix(m.far, m.sky1, 0.4), seed=102, freq=1 / 650.0, line_a=0.3)
    with F.layer(0.2):
        w.hills(F, hz + 2.0, 36.0, col=mix(m.far, m.mid, 0.5), seed=103, freq=1 / 300.0, line_a=0.3)
    water = mix(mix(vil.WATER, m.sky1, 0.5), m.mid, 0.35)
    v.ground(F, pr, mix(water, m.sky1, 0.55), mix(m.mid, water, 0.3))
    zs = [2.0 * 1.42 ** k for k in range(14)]
    v.ridges(F, pr, zs, mix(vil.EARTH, m.mid, 0.35), depth=0.3, seed=104)
    v.glints(F, pr, SUN_B[0], z0=2.0, z1=150.0, n=120, seed=105, keep=_keep)
    v.tufts(F, pr, 3.0, 40.0, mix(hexc("#6E9A58"), m.mid, 0.35), gap=0.55, hgt=0.2, seed=106, keep=_keep,
            a=0.55)
    v.path(F, pr, 0.36, vil.EARTH, z0=0.6, z1=400.0, seed=107, x0=-0.45)
    v.mist_band(F, hz + 6.0, 26.0, mix(m.sky1, (1, 1, 1), 0.5), a=0.6)
    with F.screen():
        # the Boy, running away along the path into the light
        x, y, h, P, z = persp_walk(t, pr, -0.45, 5.5, BOY_B, CHILD, run.H_BOY, run=1.0, cadence=run.RUN_CAD)
        k = smooth(seg(t, 299.0, 303.0))
        glow(F, SUN_B[0], SUN_B[1] + 10.0, 260.0 + 200.0 * k, hexc("#FFE2A0"), 0.25 + 0.3 * k)
        figure(F, x, y + F.cam.ty, h, P.but(joy=1.0, mopen=0.4), CHILD, seed=3, shadow_a=0.12)
        # the Man in front of us, from behind; the hat hangs from his right hand
        mx, my = pr.pt(*MAN_B)
        mh = 1.75 * pr.scale(MAN_B[1])
        PM = breathe_hard(STAND.but(yaw=math.pi - 0.08), t, 0.6 * (1.0 - smooth(seg(t, 292.0, 296.5))))
        PM = alive(PM, t, SM, 0.5).but(hp=0.05 - 0.12 * smooth(seg(t, 297.0, 299.0)), hy=0.12)
        PM["rh"] = (0.0, -0.92, 0.16)
        R = run.HAT_R * pr.scale(MAN_B[1])

        def hat(J):
            hx, hy = J["handr"]
            held_hat(F, hx + 0.5 * R, hy + 0.85 * R, R, 0.2, 0.25, 1.35, seed=HAT_SEED)
        figure(F, mx, my, mh, PM, MAN, seed=SM, shadow_a=0.12, props={"hand_r": hat})


# ---------------------------------------------------------------------------------------------
# 303.08 the field at sunrise: he waves, and the light takes him
# ---------------------------------------------------------------------------------------------
HZ = 600.0
SUN_C = (560.0, 575.0)
RIDGE_C = 792.0
HB_C = 150.0
PXM_C = HB_C / run.H_BOY
IN_C = speed_keys([(303.0828, 3.25 * PXM_C), (303.7, 3.25 * PXM_C), (304.35, 0.0)])
OUT_C = speed_keys([(309.0, 0.0), (309.45, 3.25 * PXM_C), (313.0, 3.25 * PXM_C)])
X_IN = 1300.0
X_STOP = X_IN - IN_C(305.0)
TAKEN = 310.35
BLOOM = (309.75, 310.45, 310.9, 312.5)


def _boy_c(t: float):
    """The Boy on the far ridge: (x, pose) or None once the light has him."""
    if t < 304.4:
        g = gait(t, X_IN, IN_C, CHILD, HB_C, yaw=-HALF_PI, run=1.0 - 0.75 * seg(t, 303.7, 304.35),
                 cadence=run.RUN_CAD)
        return g.x, g.pose.but(joy=1.0, mopen=0.4)
    if t < 309.0:
        P = turn(t, 304.4, 305.0, -HALF_PI, 0.1, CHILD, base=STAND.but(yaw=-HALF_PI))
        wv = smooth(seg(t, 305.0, 305.35)) * (1.0 - smooth(seg(t, 308.2, 308.6)))
        P = alive(P, t, 3, 0.5).but(joy=1.0, mouth=0.85, mopen=0.45 * wv, rh=wave_arm(t, wv, big=True))
        if t > 308.5:
            P = turn(t, 308.5, 309.0, 0.1, -HALF_PI, CHILD, base=P)
        return X_STOP, P
    if t >= TAKEN:
        return None
    g = gait(t, X_STOP, OUT_C, CHILD, HB_C, yaw=-HALF_PI, run=1.0, cadence=run.RUN_CAD)
    return g.x, g.pose.but(joy=1.0, mopen=0.5)


def sunrise(F) -> None:
    t = F.t
    F.mood = mix_mood(MOODS["dawn"], MOODS["golden"], 0.3)
    F.cam = Cam(960.0, 540.0, 1.0 + 0.03 * ease_io(seg(t, 303.08, 314.3), 2.0))
    with F.layer(0.0):
        w.sky(F, y0=-950.0, y1=HZ + 10.0, world=True)
        vil.sun_glow(F, SUN_C[0], SUN_C[1] - 25.0 * seg(t, 303.08, 314.3), 30.0, a=0.95)
        for i, (cx, cy, s) in enumerate(((1500, 230, 110), (1050, 330, 80), (260, 260, 90), (1750, 420, 70))):
            vil.dawn_cloud(F, cx + 4.0 * (t - 303.0), cy, s, seed=31 + i * 7)
        w.birds(F, 1700.0 - 60.0 * (t - 303.0), 300.0, n=3, s=0.9, a=0.6, seed=4)
    vil.valley(F, HZ, seed=3, haze=0.8, roofs=0.0, far_to=HZ + 170.0)
    with F.layer(0.7):
        vil.rice_band(F, HZ + 150.0, RIDGE_C - 10.0, seed=12, water=0.45)
        w.mist(F, HZ + 160.0, 70.0, a=0.45, seed=9, drift=6.0)
        vil.ridge_path(F, RIDGE_C, -900.0, 2900.0, depth=18.0, seed=13, grass_a=0.6)
        b = _boy_c(t)
        if b is not None:
            x, P = b
            figure(F, x, RIDGE_C - 4.0, HB_C, P, CHILD, seed=3, shadow_a=0.12)
        # dragonflies lift from the ridge where he was
        for k in range(6):
            u = t - TAKEN - 0.25 * k
            if u <= 0.0:
                continue
            x0 = lerp(SUN_C[0] + 40.0, X_STOP, rnd(k, 1))
            w.dragonfly(F, x0 + 30.0 * math.sin(u * 1.7 + k) + 20.0 * u,
                        RIDGE_C - 30.0 - 70.0 * u - 12.0 * math.sin(u * 3.0 + k), 0.8, a=clamp(u * 2.0),
                        seed=50 + k)
        vil.rice_band(F, RIDGE_C + 4.0, 860.0, seed=15, water=0.4, rows=2)
    with F.layer(1.0):
        vil.rice_band(F, 860.0, 1060.0, seed=14, rows=2, water=0.4)
    # the light takes him
    k = bump(t, *BLOOM)
    if k > 0:
        with F.layer(0.7):
            glow(F, SUN_C[0] + 60.0, RIDGE_C - 60.0, 600.0 + 900.0 * k, hexc("#FFE8B0"), 0.6 * k)
        F.post.fade = 0.88 * k
        F.post.fade_col = hexc("#FFF0CC")


# ---------------------------------------------------------------------------------------------
# 314.3 the Man alone: the hat
# ---------------------------------------------------------------------------------------------
RIDGE_D = 846.0
MX_D, HM_D = 720.0, 420.0
YAW0 = -HALF_PI + 0.55
LOOK_UP = (316.2, 317.4)
PUT_ON = (317.6, 319.4)
ARMS_DOWN = (319.55, 320.5)
TURN_D = (321.0, 322.2)
WALK_D = speed_keys([(322.2, 0.0), (322.9, 0.9 * HM_D / 1.75), (340.0, 0.9 * HM_D / 1.75)])
TILT = (326.0, 335.0)
FADE = (333.9, LAST_SOUND)
GRANNY = (1660.0, 664.0)


def _hat_frame(P, x: float, y: float, h: float, t: float) -> tuple:
    """The hat in his hands, then going up and onto his head: (x, y, yaw, pitch, roll, R) of its
    brim's centre, and how far it is on (0 in his hands ... 1 on his head)."""
    R = build_of(MAN).R * h
    hold = _at(x, y, h, P["yaw"], (0.27, 0.53, 0.0))
    o = (hold[0], hold[1], P["yaw"] + 0.2, 0.6, 0.0, R)
    u = ease_io(seg(t, *PUT_ON), 2.0)
    if u <= 0.0:
        return o, 0.0
    on = worn_hat(MAN_HAT, P, x, y, h)
    lift = 0.22 * h * math.sin(math.pi * u)
    hat = (lerp(o[0], on[0], u), lerp(o[1], on[1], u) - lift, lerp(o[2], on[2], u), lerp(o[3], on[3], u),
           lerp(o[4], on[4], u), R)
    return hat, u


def _brim_side(hat: tuple, side: float) -> np.ndarray:
    """The point of the brim at the hat's left (side +1) or right (-1)."""
    x, y, yaw, pitch, roll, R = hat
    Hd = _Head(0.0, 0.0, R, yaw, pitch, roll)
    bx, by, _d = Hd.proj(0.0, 0.36, 0.0, _HAT_E)
    sx, sy, _d = Hd.proj(0.0, 0.36, side * 1.5, _HAT_E)
    return np.array([x + float(sx - bx), y + float(sy - by)])


def _drop(a, b, k: float) -> tuple:
    """A hand on its way (k 0 ... 1) from a, on the brim, down to b, hanging: past the chin and
    the chest in front of the body, never near the shoulder (where the arm would fold through
    itself). Returned with how far its elbow points down (P["le"]): all the while the hands are on
    the hat, so that the elbows stay low and out, and back to the usual once the arm hangs."""
    keys = (a, (0.36, 0.14, 0.0), (0.4, -0.42, 0.05), b)
    u = clamp(k) * 3.0
    i = min(int(u), 2)
    f = u - i
    p0, p1, p2, p3 = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, 3)]
    hand = tuple(0.5 * (2 * q1 + (q2 - q0) * f + (2 * q0 - 5 * q1 + 4 * q2 - q3) * f * f
                        + (3 * q1 - q0 - 3 * q2 + q3) * f ** 3)
                 for q0, q1, q2, q3 in zip(p0, p1, p2, p3))
    return hand, 1.0 - smooth(seg(k, 0.75, 1.0))


def _man_d(t: float):
    """(x, pose, look, hat or None) of the Man on the near ridge."""
    x = MX_D
    if t < TURN_D[0]:
        up = smooth(seg(t, *LOOK_UP))
        P = alive(STAND.but(yaw=YAW0), t, SM, 0.6).but(hp=lerp(0.42, -0.06, up), hy=-0.25 * up,
                                                        mouth=lerp(0.1, 0.45, up), joy=0.25 * up,
                                                        brow=0.2 * (1 - up))
        hat, u = _hat_frame(P, x, RIDGE_D, HM_D, t)
        grip = 1.0 - ease_io(seg(t, *ARMS_DOWN), 1.6)
        if grip > 0:
            for k, side, dep in (("l", 1.0, 0.06), ("r", -1.0, -0.06)):
                tgt = _brim_side(hat, side)
                vb = body_pt(tgt[0], tgt[1], x, RIDGE_D, HM_D, P["yaw"], depth=dep)
                P[k + "h"], P[k + "e"] = _drop(hand_at(MAN, P, k, vb), P[k + "h"], 1.0 - grip)
        if u >= 1.0:
            return x, P.but(hat=1.0), MAN_HAT, None
        return x, P.but(hat=0.0), MAN, hat
    P = alive(STAND.but(yaw=YAW0), t, SM, 0.6).but(hp=-0.06, hy=-0.25, mouth=0.45, joy=0.25)
    if t < TURN_D[1]:
        return x, turn(t, TURN_D[0], TURN_D[1], YAW0, HALF_PI, MAN_HAT, base=P.but(hy=0.0)), MAN_HAT, None
    g = gait(t, x, WALK_D, MAN_HAT, HM_D, yaw=HALF_PI)
    return g.x, g.pose.but(mouth=0.4, joy=0.2, hp=0.02), MAN_HAT, None


def alone(F) -> None:
    t = F.t
    F.mood = mix_mood(run.MORNING, MOODS["morning"], 0.4)
    pan = 380.0 * ease_io(seg(t, 322.4, 331.0), 2.0)
    F.cam = Cam(960.0 + pan, 540.0, 1.0).tilt(820.0 * ease_io(seg(t, *TILT), 2.2))
    F.post.page_fade = ease(seg(t, *FADE))
    m = F.mood
    with F.layer(0.0):
        w.sky(F, y0=-1000.0, y1=622.0, world=True)
        vil.sun_glow(F, 330.0, 520.0 - 10.0 * seg(t, 314.3, 335.0), 30.0)
        for i, (cx, cy, s) in enumerate(((1350, -620, 150), (520, -470, 120), (1720, -260, 130),
                                          (980, -60, 110), (300, 140, 90), (1550, 250, 80))):
            vil.dawn_cloud(F, cx + 3.0 * (t - 314.0), cy, s, seed=61 + i * 7)
        w.birds(F, 1500.0 - 40.0 * (t - 318.0), 230.0 + 6.0 * math.sin(t), n=3, s=0.9, a=0.55, seed=6)
    vil.valley(F, 612.0, seed=63, haze=0.7, roofs=1.0, roofs_x=1900.0, far_to=700.0)
    with F.layer(0.45):
        # the village entrance far off: the camphor and Grandma's house, her chimney smoking
        vil.camphor(F, GRANNY[0] - 170.0, GRANNY[1] + 4.0, 150.0, seat=False)
        w.house(F, GRANNY[0], GRANNY[1], 120.0, 66.0, seed=67, chimney=0.75, smoke=1.0)
        w.house(F, GRANNY[0] + 150.0, GRANNY[1] + 2.0, 100.0, 58.0, seed=68)
    with F.layer(0.75):
        vil.rice_band(F, 700.0, 812.0, seed=64, rows=3, water=0.35)
    with F.layer(1.0):
        vil.ridge_path(F, RIDGE_D + 10.0, -2000.0, 4600.0, depth=34.0, seed=69)
        x, P, lk, hat = _man_d(t)
        P = P.but(sway=0.5 * math.sin(t * 2.3))
        shadow(F, x, RIDGE_D, HM_D * 0.14, HM_D * 0.025, 0.16)
        if hat is None:
            figure(F, x, RIDGE_D, HM_D, P, lk, seed=SM)
        else:
            figure(F, x, RIDGE_D, HM_D, P, lk, seed=SM, skip=("arm_l", "arm_r"))
            held_hat(F, hat[0], hat[1], hat[5], hat[2], hat[3], hat[4], seed=HAT_SEED)
            figure(F, x, RIDGE_D, HM_D, P, lk, seed=SM, parts=("arm_l", "arm_r"))
    with F.layer(1.3):
        vil.rice_band(F, 890.0, 1080.0, seed=70, rows=2, water=0.3)
        l, tp, r, b = F.view(60)
        w.grass(F, 890.0, l, r, h=36.0, gap=14.0, col=shade(m.near, -0.2), seed=71, a=0.6, wind=1.8)


SHOTS = ((288.36, road), (291.9717, behind), (303.0828, sunrise), (314.3, alone))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
