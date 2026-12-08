"""Part five of the story, the road end (259.05 to 337.5): P40 to P48 of bc/STORY_v4.md.

The Man comes back to the village in a grey dawn; the house is shut. The morning he left so many
times plays once more in its own light: the boy, the egg, the walk to the road end. He stands in
her place and raises his hand; she walks home and he waves to her back. Then an ordinary morning,
the bus, the look back, and the whole road in one picture.
"""
from __future__ import annotations

import math
from dataclasses import replace

import skia

from bc.kit import build, fx, nature, props
from bc.kit.cast import BOY, GRANDMA, HEIGHT, PAL17, him
from bc.kit.core import clamp, ease, hexc, lerp, mix, shade, sk, smooth
from bc.kit.dog import dog, dog_gait, dog_lie, dog_mix, dog_sit
from bc.kit.figure import HALF_PI, STAND, Pose, alive, bump, crouch, figure, look_toward, mixp, sit, wave
from bc.kit.gait import const_speed, dist_keys, gait, speed_keys
from bc.kit.light import LIGHTS
from bc.kit.paint import ADD, SCREEN, glow, lin
from bc.kit.stage import Cam, band
from bc.kit.vehicle import bus

from ._common import FEET_Y, GLOW, OWN, left_self
from ._util import fade, relight, shots
from ._village import DOOR_X, GRANDMA_X, HOUSE_X, PATH_Y, POLE_X, RE_CAM, Valley, grandma_pose, road_end_cam
from .p1_village import HB, HG, L_, NET_HAND, R_, SD, _net, _reach, _yaw, dog_turn

SPAN = (259.05, 337.5)
XF = 1.5

MAN = him(26)
HM = HEIGHT["man"]
def _mem(F, x, y, h, P, look, a=1.0, **kw):
    """Someone in the morning that plays again: in the Boy's own summer light."""
    return left_self(F, x, y, h, P, look, "boy", a=a, **kw)


def _yard_things(F, L, fan_rot: float = 0.0) -> None:
    """Her stool with the fan on it and her stick against the wall."""
    sx = DOOR_X + 96.0
    F.blit(build.stool(F, 56.0, L), sx, FEET_Y - 2.0)
    F.blit(props.standing(F, ("fan", round(fan_rot, 2)), 90, 60, lambda R: props.fan(R, -18.0, -6.0, 42.0, -0.25 + fan_rot), L), sx, FEET_Y - 36.0)
    F.blit(props.standing(F, "stick", 60, 150, lambda R: props.stick(R, (-10.0, -112.0), 0.0, lean=0.16), L), DOOR_X - 62.0, FEET_Y - 2.0)


# ---------------------------------------------------------------------------------------------
# P40, P41: the grey dawn; the walk to the shut house
# ---------------------------------------------------------------------------------------------
_TO_HOUSE = dist_keys([(261.9, 0.0), (268.4, GRANDMA_X - (DOOR_X + 150.0))])
MAN_SIT_X = DOOR_X + 28.0
SIT = sit(MAN, seat=0.16, feet=0.62, lean=0.16)
C0 = DOOR_X - 42.0                      # the camera on the yard


def _sitting(t: float, look_k: float = 0.0):
    return alive(look_toward(SIT.but(yaw=R_ * 0.35), R_, look_k * 0.8), t, 9, 0.5)


def p40_41(F) -> None:
    t = F.t
    L = LIGHTS["mist"]
    v = Valley(L, "summer")
    g = gait(t, GRANDMA_X, _TO_HOUSE, MAN, HM, face=-1)
    xm = g.x
    cam_to = xm - 192.0 if t < 268.4 else C0
    F.cam = Cam(lerp(RE_CAM, cam_to, ease(clamp((t - 261.63) / 2.4))), 540.0, 1.0)
    v.back(F, sun_a=0.3, mist=1.6)
    with F.layer(1.0):
        v.ground(F, lock=True)
        fan = 0.12 * math.sin((t - 269.98) * 5.0) * bump(t, 269.9, 270.05, 270.5, 271.4)
        _yard_things(F, L, round(fan * 40.0) / 40.0)
        # the bus that brought him pulls away
        bx = POLE_X + 150.0 + speed_keys([(258.6, 60.0), (260.4, 380.0)], 258.6)(t)
        bus(F, bx, FEET_Y + 6.0, 460.0, L, dist=bx, facing=1, people=0.2, seed=6)
        st = alive(STAND.but(yaw=_yaw(t, 261.2, 261.9, R_, L_) if t < 262.5 else L_), t, 9, 0.5)
        P = mixp(st, g.pose, smooth(clamp((t - 261.9) / 0.4))) if t < 268.0 else mixp(g.pose, st, smooth(clamp((t - 268.1) / 0.4)))
        # he sits down on the doorstep, beside her stool
        k = smooth(clamp((t - 269.1) / 1.0))
        if k > 0:
            half = crouch(MAN, 0.7).but(yaw=L_)
            P = mixp(st, half, clamp(k * 2.0)) if k < 0.5 else mixp(half, _sitting(t), clamp(k * 2.0 - 1.0))
            P = P.but(yaw=_yaw(t, 269.1, 270.0, L_, R_ * 0.35))
            xm = lerp(DOOR_X + 150.0, MAN_SIT_X, k)
        figure(F, xm, FEET_Y, HM, P, MAN, seed=9)
    v.front(F, rays=0.0, motes=0.2)


# ---------------------------------------------------------------------------------------------
# P42 (first part): the morning begins to play at the door
# ---------------------------------------------------------------------------------------------
_M_BOY = dist_keys([(271.1, 0.0), (272.3, 150.0)])
_M_G = dist_keys([(271.9, 0.0), (273.0, 78.0)])
G0X = DOOR_X + 76.0                     # where she stands when the egg is given
WALK_T0 = 274.6


def _door_light(F, a: float) -> None:
    """The door behind him, open and warm."""
    if a <= 0.003:
        return
    dw, dh = 380.0 * 0.11, 230.0 * 0.56 * 0.74
    F.c.drawRect(skia.Rect.MakeLTRB(DOOR_X - dw / 2 + 1, FEET_Y - 16.0 - dh, DOOR_X + dw / 2 - 1, FEET_Y - 16.0),
                 skia.Paint(AntiAlias=True, Color=sk(hexc("#FFD9A0"), 0.92 * a)))
    glow(F.c, DOOR_X, FEET_Y - 70.0, 190.0, hexc("#FFD08A"), 0.45 * a, SCREEN, 1.7)


def p42(F) -> None:
    t = F.t
    L = LIGHTS["mist"]
    v = Valley(L, "summer")
    F.cam = Cam(C0, 540.0, 1.0)
    m = smooth(clamp((t - 270.56) / 1.2))
    v.back(F, sun_a=0.3, mist=1.6)
    with F.layer(1.0):
        v.ground(F, lock=True)
        _yard_things(F, L)
        _door_light(F, m)
        # the dog, the boy with his net, grandma with the egg: as on every morning
        dw_ = smooth(clamp((t - 271.3) / 0.9))
        dog_turn(F, DOOR_X + 250.0, FEET_Y + 2.0, SD, dog_mix(dog_lie(), dog_sit(), dw_) if t < 273.6 else
                 dog_mix(dog_sit(), dog_gait(t, DOOR_X + 250.0, lambda q: 0.0, SD).pose, smooth(clamp((t - 273.6) / 0.6))),
                 -1, 1, t, 273.8, L=OWN["boy"], a=m)
        g1 = gait(t, DOOR_X + 4.0, _M_BOY, BOY, HB, face=1, hold="r", base=Pose(rh=NET_HAND), cadence=1.5)
        yaw = _yaw(t, 272.2, 272.7, R_, L_) if t < 273.9 else _yaw(t, 274.0, 274.5, L_, R_)
        st = alive(STAND.but(yaw=yaw, rh=NET_HAND), t, 3, 0.5)
        Pb, xb = (mixp(g1.pose, st, smooth(clamp((t - 272.0) / 0.3))), g1.x) if t < 272.3 else (st, DOOR_X + 154.0)
        gg = gait(t, DOOR_X - 2.0, _M_G, GRANDMA, HG, face=1, high=0.5)
        sg = alive(STAND.but(yaw=R_), t, 5, 0.5)
        Pg, xg = (mixp(gg.pose, sg, smooth(clamp((t - 272.7) / 0.3))), gg.x) if t < 273.0 else (sg, G0X)
        k = bump(t, 272.9, 273.4, 273.9, 274.3)
        if k > 0:
            Pg = mixp(Pg, Pg.but(rh=_reach(GRANDMA, Pg, "r", xg, HG, xb - 0.085 * HB, FEET_Y - 0.5 * HB), lean=Pg["lean"] + 0.1), k)
        figure(F, MAN_SIT_X, FEET_Y, HM, _sitting(t, smooth(clamp((t - 271.4) / 0.8))), MAN, seed=9)
        egg_on = t < 273.4
        _mem(F, xg, FEET_Y, HG, Pg, GRANDMA, a=m * smooth(clamp((t - 271.85) / 0.35)), seed=5,
             props={"hand_r": (lambda R, J: props.egg(R, J["handr"][0] + 5, J["handr"][1], 12.0)) if egg_on else (lambda R, J: None)})
        _mem(F, xb, FEET_Y, HB, Pb, BOY, a=m * smooth(clamp((t - 271.05) / 0.35)), seed=3, pad=0.4, props={"hand_r": _net})
    v.front(F, rays=0.0, motes=0.3)


# ---------------------------------------------------------------------------------------------
# P42 (the walk) to P46: the path to the road end; sunrise; he stands in her place; she walks home
# ---------------------------------------------------------------------------------------------
D_G = GRANDMA_X - G0X
_S_G = dist_keys([(WALK_T0, 0.0), (284.6, D_G - 12.0), (285.31, D_G)])


def _s_boy_d(t: float) -> float:
    s = smooth(clamp((t - 274.7) / 2.5))
    return _S_G(t) + 78.0 + s * (40.0 + 28.0 * math.sin(1.2 * (min(t, 284.2) - 278.0)))


_S_BOY_STOP = G0X + _s_boy_d(286.0)
_S_RUN = speed_keys([(286.0, 40.0), (286.9, 215.0)], 286.0)
M0X = MAN_SIT_X + 20.0
_MAN_TOT = GRANDMA_X - 86.0 - M0X
_S_MAN = dist_keys([(277.3, 0.0), (286.2, _MAN_TOT - 74.0), (288.6, _MAN_TOT - 74.0), (290.6, _MAN_TOT)])
_S_HOME = speed_keys([(300.4, 0.0), (301.2, 48.0)], 300.4)


def _sunrise(F, L) -> None:
    t = F.t
    dawn = L is LIGHTS["dawn"]
    v = Valley(L, "summer", sun=(330.0, 600.0 - 60.0 * smooth(clamp((t - 277.0) / 12.0))))
    # the camera goes with her to the road end, stays there, then goes back along the path with her
    pan = ease(clamp((t - 298.64) / 6.6))
    F.cam = Cam(C0 + (RE_CAM - C0) * (_S_G(t) / D_G) - 620.0 * pan, 540.0, 1.0)
    v.back(F, sun_a=1.0 if dawn else 0.3, cloud_drift=3.0, mist=1.0 if dawn else 1.6)
    with F.layer(1.0):
        v.ground(F, lock=True)
        _yard_things(F, L)
        _door_light(F, 1.0 - smooth(clamp((t - 275.5) / 2.0)))
        # the mist along the path, lit, that takes her at the end
        gl = smooth(clamp((t - 300.0) / 8.0))
        if gl > 0:
            glow(F.c, 2050.0, FEET_Y - 150.0, 520.0, hexc("#FFE6B8"), 0.55 * gl, SCREEN, 1.5, sy=0.75)
            glow(F.c, 2050.0, FEET_Y - 110.0, 260.0, hexc("#FFF4DC"), 0.5 * gl, SCREEN, 1.6, sy=0.8)
        # grandma: the walk, the stop, the hand, and home
        gg = gait(t, G0X, _S_G, GRANDMA, HG, face=1, high=0.5)
        hand = bump(t, 287.53, 288.6, 298.64, 299.7)
        sg = grandma_pose(t, hand, GRANDMA, yaw=_yaw(t, 299.7, 300.4, R_, L_))
        gh = gait(t, GRANDMA_X, _S_HOME, GRANDMA, HG, face=-1, high=0.5)
        Pg = mixp(alive(STAND.but(yaw=R_), t, 5, 0.5), gg.pose, smooth(clamp((t - WALK_T0) / 0.35)))
        Pg = mixp(Pg, sg, smooth(clamp((t - 285.2) / 0.4)))
        Pg = mixp(Pg, gh.pose, smooth(clamp((t - 300.4) / 0.4)))
        xg = gg.x if t < 300.4 else gh.x
        ag = 1.0 if t < 300.4 else 1.0 - smooth(clamp((2330.0 - xg) / 190.0))
        # the boy: round her on the path, then off down the road without a look back
        stb = alive(STAND.but(yaw=R_, rh=NET_HAND), t, 3, 0.5)
        if t < 286.0:
            gb = gait(t, G0X, _s_boy_d, BOY, HB, face=1, hold="r", base=Pose(rh=NET_HAND))
            Pb, xb = mixp(stb, gb.pose, smooth(clamp((t - WALK_T0 - 0.1) / 0.35))), gb.x
            dd = dog_gait(t, G0X + 96.0, _s_boy_d, SD, face=1)
        else:
            gw = gait(t, G0X, _s_boy_d, BOY, HB, face=1, hold="r", base=Pose(rh=NET_HAND))
            gr = gait(t, _S_BOY_STOP, _S_RUN, BOY, HB, face=1, cadence=2.0, run=1.0, hold="r", base=Pose(rh=NET_HAND))
            Pb, xb = mixp(gw.pose, gr.pose, smooth(clamp((t - 286.0) / 0.4))), gr.x
            dd = dog_gait(t, _S_BOY_STOP + 96.0, _S_RUN, SD, face=1, cadence=2.0)
        # the man: on the step; up and after them at her pace; then beside her, his arm up; then
        # turned to watch her go, and the wave to her back
        gm = gait(t, M0X, _S_MAN, MAN, HM, face=1)
        if t < 277.3:
            rise = smooth(clamp((t - 276.42) / 0.88))
            Pm = _sitting(t, 1.0)
            if rise > 0:
                half = crouch(MAN, 0.6).but(yaw=R_)
                up = alive(STAND.but(yaw=R_), t, 9, 0.5)
                Pm = mixp(Pm, half, clamp(rise * 2.0)) if rise < 0.5 else mixp(half, up, clamp(rise * 2.0 - 1.0))
            xm = lerp(MAN_SIT_X, M0X, rise)
        else:
            arm = bump(t, 291.97, 294.19, 299.2, 300.4)
            back = smooth(clamp((t - 299.9) / 1.0))
            sm = alive(STAND.but(yaw=lerp(R_, L_ - 0.55, back)), t, 9, 0.5)
            sm = sm.but(rh=wave(t, arm, rate=0.0))
            wv = bump(t, 304.3, 305.6, 312.4, 314.1)
            if wv > 0:
                hx, hy, ho = wave(t, 1.0, big=True, rate=0.42)
                sm = mixp(sm, sm.but(lh=(-hx * 0.6, hy, ho), hp=-0.06), wv)
            Pm = mixp(alive(STAND.but(yaw=R_), t, 9, 0.5), gm.pose, smooth(clamp((t - 277.3) / 0.35)))
            if t > 286.0:
                still = smooth(clamp((t - 286.1) / 0.4)) * (1.0 - smooth(clamp((t - 288.5) / 0.3)))
                Pm = mixp(Pm, alive(STAND.but(yaw=R_), t, 9, 0.5), still)
                Pm = mixp(Pm, sm, smooth(clamp((t - 290.5) / 0.4)))
            xm = gm.x
        figure(F, xm, FEET_Y, HM, Pm, MAN, seed=9)
        if ag > 0.01:
            _mem(F, xg, FEET_Y, HG, Pg, GRANDMA, a=ag, seed=5)
        dog(F, dd.x, FEET_Y + 2.0, SD, dd.pose, face=1, L=OWN["boy"])
        _mem(F, xb, FEET_Y, HB, Pb, BOY, seed=3, pad=0.4, props={"hand_r": _net})
    with F.screen():
        if dawn:
            fx.falling(F, 16, (0, 300, 1920, 950), col=("#F4EFE0", "#FFE9B0"), a=0.7, seed=4, speed=14.0, size=3.0, wind=90.0, kind="petal")
    v.front(F, rays=0.22 if dawn else 0.0, motes=0.6 if dawn else 0.3)


def p43_46(F) -> None:
    # the sun clears the hills on the hit (278.08): the same walk in two lights, one over the other
    relight(F, _sunrise, LIGHTS["mist"], LIGHTS["dawn"], clamp((F.t - 277.45) / 1.3))


# ---------------------------------------------------------------------------------------------
# P47: an ordinary morning; the bus; the look back
# ---------------------------------------------------------------------------------------------
MAN_END_X = GRANDMA_X - 86.0
_B_IN = dist_keys([(314.6, 0.0), (317.5, 900.0)])
_B_OUT = speed_keys([(320.9, 0.0), (323.0, 330.0)], 320.9)
BUS_STOP_X = MAN_END_X + 60.0 - 143.0


def p47(F) -> None:
    t = F.t
    L = LIGHTS["morning"]
    v = Valley(L, "summer")
    F.cam = road_end_cam(dx=-620.0 + 620.0 * ease(clamp((t - 313.6) / 4.0)))
    v.back(F)
    with F.layer(1.0):
        v.ground(F, lock=True)
        bx = BUS_STOP_X - 900.0 + _B_IN(t) + _B_OUT(t)
        door = round(bump(t, 317.6, 318.2, 320.1, 320.7) * 16.0) / 16.0
        b = bus(F, bx, FEET_Y + 6.0, 460.0, L, dist=_B_IN(t) + _B_OUT(t), facing=1, door=door, people=0.3, seed=9)
        # he in the rear window, turned round, a hand on the glass
        if t > 320.2:
            w = 460.0
            wl, wr = bx - w / 2 + w * 0.07 + w * 0.012, bx - w / 2 + w * 0.07 + w * 0.86 / 6.0 - w * 0.012
            wt, wb = FEET_Y + 6.0 - w * 0.42 * 0.9, FEET_Y + 6.0 - w * 0.42 * 0.58
            c = F.c
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(wl, wt, wr, wb), skia.ClipOp.kIntersect, True)
            c.drawRect(skia.Rect.MakeLTRB(wl, wt, wr, wb), skia.Paint(Color=sk((0.32, 0.36, 0.42), 0.9)))
            Pw = alive(STAND.but(yaw=L_ + 0.5, lh=(0.5, 0.0, 0.3)), t, 9, 0.4)
            figure(F, (wl + wr) / 2 + 6.0, wb + 150.0, 205.0, Pw, MAN, seed=9, shadow=0.0, a=smooth(clamp((t - 320.3) / 0.5)))
            c.restore()
        to_door = dist_keys([(318.3, 0.0), (319.25, max(10.0, b["door"][0] - MAN_END_X + 6.0))])
        gm = gait(t, MAN_END_X, to_door, MAN, HM, face=1)
        st = alive(STAND.but(yaw=_yaw(t, 314.3, 315.4, L_ - 0.55, R_)), t, 9, 0.5)
        Pm = mixp(st, gm.pose, smooth(clamp((t - 318.3) / 0.3)))
        step = b["step"] + 12.0
        up = step * (smooth(clamp((t - 319.19) / 0.3)) + smooth(clamp((t - 319.75) / 0.3)))
        am = 1.0 - smooth(clamp((t - 319.95) / 0.35))
        if am > 0.01:
            figure(F, gm.x, FEET_Y - up, HM, Pm, MAN, seed=9, a=am)
    v.front(F, motes=0.4)


# ---------------------------------------------------------------------------------------------
# P48: the whole road in one picture
# ---------------------------------------------------------------------------------------------
PAN_W = 3200.0
PAN_GY = 1150.0
_STAGES = (("morning", 420.0), ("sunset", 1250.0), ("golden", 2050.0), ("night", 2850.0))
_EDGES = (-700.0, 840.0, 1650.0, 2450.0, PAN_W + 700.0)


def _pan_sky(F):
    """The four hours' skies side by side, melting into one another."""
    import numpy as np

    def paint(c):
        w, h = 480, 170
        xs = np.linspace(-700.0, PAN_W + 700.0, w)[None, :]
        v = np.linspace(0.0, 1.0, h)[:, None]
        tot = np.zeros((h, w, 1))
        out = np.zeros((h, w, 3))
        for key, cx in _STAGES:
            wgt = np.exp(-((xs - cx) / 430.0) ** 2)[..., None] * np.ones((h, 1, 1))
            sky = np.asarray(LIGHTS[key].sky, dtype=np.float64)
            col = np.stack([np.interp(v[:, 0], [0.0, 0.38, 0.74, 1.0], sky[:, i]) for i in range(3)], -1)[:, None, :]
            out += wgt * col
            tot += wgt
        img = np.concatenate([out / tot, np.ones((h, w, 1))], -1)
        im = skia.Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), colorType=skia.kRGBA_8888_ColorType)
        c.drawImageRect(im, skia.Rect.MakeXYWH(0, 0, PAN_W + 1400.0, 1500.0), skia.SamplingOptions(skia.CubicResampler.Mitchell()))
    return F.sprite("pan_sky", PAN_W + 1400.0, 1500.0, paint, res=0.5)


def _soft(F, x0: float, x1: float, draw, soft: float = 170.0) -> None:
    """Draw between x0 and x1 with edges that melt into what is beside them."""
    c = F.c
    c.saveLayer()
    draw()
    span = x1 - x0 + 2 * soft
    sh = skia.GradientShader.MakeLinear([skia.Point(x0 - soft, 0), skia.Point(x1 + soft, 0)],
                                        [sk((0, 0, 0), 0.0), sk((0, 0, 0), 1.0), sk((0, 0, 0), 1.0), sk((0, 0, 0), 0.0)],
                                        [0.0, 2 * soft / span, 1.0 - 2 * soft / span, 1.0])
    p = skia.Paint(Shader=sh)
    p.setBlendMode(skia.BlendMode.kDstIn)
    c.drawRect(skia.Rect.MakeLTRB(-9000, -3000, 12000, 4000), p)
    c.restore()


def p48(F) -> None:
    t = F.t
    LM, LS, LG, LN = (LIGHTS[k] for k, _x in _STAGES)
    F.light = LIGHTS["golden"].but(bloom=0.75, vignette=0.5, warm=0.03)
    u = clamp((t - 322.0) / 15.5)
    F.cam = Cam(PAN_W / 2 - 50.0 + 100.0 * u, 735.0, 0.62)
    gy = PAN_GY
    from bc.kit.cast import GIRL, ROOM_A
    with F.layer(1.0):
        F.blit(_pan_sky(F), -700.0, -160.0)
        nature.stars(F, 110, 2520, PAN_W + 500, -100, 760, a=0.9, seed=5)
        nature.sun(F, 60.0, 900.0, 26.0, LM, a=0.9)
        nature.sun(F, 1640.0, 960.0, 30.0, LS, a=0.9)
        nature.moon(F, 3080.0, 330.0, 34.0)
        for (x, y, w, h, kind, seed, Lc) in ((300, 480, 720, 210, "cumulus", 3, LM), (1080, 430, 800, 230, "cumulus", 5, LS),
                                             (1980, 400, 760, 210, "cumulus", 8, LG), (2700, 520, 700, 110, "bank", 13, LN),
                                             (760, 700, 520, 90, "bank", 21, LM), (2380, 690, 560, 90, "bank", 23, LG),
                                             (3250, 760, 520, 90, "bank", 27, LN), (-250, 620, 520, 150, "cumulus", 29, LM)):
            F.blit(nature.cloud(F, w, h, seed, Lc, kind), x + 4.0 * (t - 323.0), y)
        # far ranges, hills and the road, each stretch in the light of its own hour
        for i, (key, _cx) in enumerate(_STAGES):
            Lc = LIGHTS[key]
            far = shade(mix(Lc.sky[1], Lc.haze, 0.45), -0.05)

            def strip(Lc=Lc, key=key, far=far):
                band(F, ("pm", key), -1200, 4600, 700, 1120, nature.mountains(Lc, 1066.0, 290.0, 21, far, wl=900.0), relief=True, L=Lc,
                     fog=0.5, paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
                band(F, ("ph", key), -1200, 4600, 980, 1170, nature.hills(Lc, 1130.0, 80.0, 23, hexc("#4E7A4A"), wood=hexc("#41744A")),
                     relief=True, L=Lc, fog=0.25, paint=1.2)
                band(F, ("pg", key), -1200, 4600, 1100, 1760, nature.ground(Lc, gy, 44.0, 26, kind="road", stones=0.1, below=560.0),
                     relief=True, L=Lc, paint=0.7)
            _soft(F, _EDGES[i], _EDGES[i + 1], strip)
        # the village in its morning: two small figures and a dog on the path
        F.blit(build.house(F, 300.0, 184.0, LM, seed=7), 250.0, gy + 2.0)
        F.blit(nature.tree(F, "camphor", 460.0, 4, LM), 520.0, gy + 4.0, skew=nature.sway(t, 4, 0.006))
        F.blit(build.bus_stop(F, 190.0, LM), 790.0, gy + 12.0)
        walk = lambda q: 26.0 * (q - 318.0)                                      # noqa: E731
        gg = gait(t, 150.0, walk, GRANDMA, 160.0, face=1, high=0.5)
        gb = gait(t, 230.0, lambda q: 26.0 * (q - 318.0) + 18.0 * math.sin(1.1 * q), BOY, 132.0, face=1)
        figure(F, gg.x, gy + 16.0, 160.0, gg.pose, GRANDMA, light=OWN["boy"], seed=5)
        figure(F, gb.x, gy + 16.0, 132.0, gb.pose, BOY, light=OWN["boy"], seed=3)
        dgo = dog_gait(t, 300.0, walk, 36.0, face=1)
        dog(F, dgo.x, gy + 17.0, 36.0, dgo.pose, face=1, L=OWN["boy"])
        # the county school at its sunset: two on the roof
        F.blit(nature.tree(F, "plane", 300.0, 31, LS), 960.0, gy + 4.0, skew=nature.sway(t, 31, 0.006))
        F.blit(build.block(F, 520.0, 330.0, LS, floors=4, bays=7, seed=2, corridor=True, lit=0.15), 1250.0, gy + 2.0)
        F.blit(nature.tree(F, "plane", 270.0, 32, LS), 1560.0, gy + 4.0, skew=nature.sway(t, 32, 0.006))
        roof = gy + 2.0 - 330.0
        figure(F, 1200.0, roof + 70.0, 150.0, alive(sit(him(17), seat=0.5, feet=0.3, lean=0.05).but(yaw=R_), t, 3, 0.5), him(17),
               light=OWN["teen"], seed=3, shadow=0.0)
        figure(F, 1272.0, roof + 68.0, 146.0, alive(sit(PAL17, seat=0.5, feet=0.3, lean=0.05).but(yaw=L_), t, 19, 0.5), PAL17,
               light=OWN["teen"], seed=19, shadow=0.0)
        # the campus in its gold: three on the lawn with a guitar, two under the lamps
        F.blit(build.block(F, 400.0, 250.0, LG, floors=3, bays=6, seed=5, wall="#C98A6A", roof="tile"), 2080.0, gy)
        for i, x in enumerate((1760.0, 1900.0, 2230.0, 2360.0)):
            F.blit(nature.tree(F, "ginkgo", 330.0 + 40.0 * (i % 2), 40 + i, LG), x, gy + 4.0, skew=nature.sway(t, 40 + i, 0.008))
        F.blit(build.lamp_post(F, 200.0, LG), 2290.0, gy + 10.0)
        figure(F, 1830.0, gy + 16.0, 160.0, alive(sit(him(20), seat=0.12, feet=0.6, lean=0.1).but(yaw=R_), t, 3, 0.5), him(20), light=OWN["student"], seed=3)
        figure(F, 1900.0, gy + 16.0, 164.0, alive(sit(ROOM_A, seat=0.12, feet=0.6, lean=0.1).but(yaw=L_, rh=(0.4, -0.3, 0.1)), t, 31, 0.5), ROOM_A,
               light=OWN["student"], seed=31, pad=0.3, props={"hand_r": lambda R, J: props.guitar(R, J["handr"], (J["handr"][0] - 50, J["handr"][1] - 40), 80.0)})
        figure(F, 2250.0, gy + 16.0, 160.0, alive(STAND.but(yaw=R_), t, 4, 0.5), him(20), light=OWN["student"], seed=4)
        figure(F, 2300.0, gy + 16.0, 152.0, alive(STAND.but(yaw=L_), t, 23, 0.5), GIRL, light=OWN["student"], seed=23)
        fx.falling(F, 22, (1650, 700, 2480, 1150), a=0.9, seed=6, speed=30.0, size=5.0, wind=14.0)
        # the city in its night: lit windows, one of them his, with a cat on the sill
        F.blit(build.block(F, 300.0, 560.0, LN, floors=9, bays=5, seed=11, wall="#8A93A6", lit=0.6, cool=0.4, door=None), 2610.0, gy)
        F.blit(build.block(F, 340.0, 430.0, LN, floors=5, bays=4, seed=12, wall="#B8A99A", lit=0.55, door=None, win=(0.6, 0.6)), 2930.0, gy + 2.0)
        F.blit(build.block(F, 260.0, 640.0, LN, floors=11, bays=4, seed=13, wall="#7A8498", lit=0.5, cool=0.7, door=None), 3240.0, gy)
        wx, wy = 2930.0 - 170.0 + 85.0 * 2.5, gy - 430.0 * 0.9 / 5.0 * 2.62
        c = F.c
        c.drawRect(skia.Rect.MakeLTRB(wx - 25, wy - 25, wx + 25, wy + 25), skia.Paint(Color=sk(hexc("#FFD08A"))))
        c.drawCircle(wx - 6, wy - 2, 9.0, skia.Paint(AntiAlias=True, Color=sk((0.2, 0.18, 0.2))))
        c.drawRoundRect(skia.Rect.MakeLTRB(wx - 17, wy + 6, wx + 5, wy + 25), 5, 5, skia.Paint(AntiAlias=True, Color=sk((0.3, 0.42, 0.6))))
        c.drawOval(skia.Rect.MakeLTRB(wx + 9, wy + 12, wx + 21, wy + 25), skia.Paint(AntiAlias=True, Color=sk((0.3, 0.3, 0.32))))
        c.drawCircle(wx + 15, wy + 9, 4.5, skia.Paint(AntiAlias=True, Color=sk((0.3, 0.3, 0.32))))
        glow(c, wx, wy, 90.0, hexc("#FFD08A"), 0.5, SCREEN, 1.8)
        glow(c, 2930.0, gy - 260.0, 560.0, hexc("#FFC878"), 0.18, SCREEN, 1.6)
        # the bus on the road between them, going on to the right
        bxp = 900.0 + 150.0 * (t - 322.0)
        bus(F, bxp, gy + 24.0, 170.0, LIGHTS["golden"], dist=bxp, facing=1, people=0.4, seed=9,
            lights=round(0.8 * smooth(clamp((bxp - 2350.0) / 300.0)) * 6.0) / 6.0)
    with F.layer(1.12):
        band(F, "pf", -1400, 5200, 1280, 1900, nature.fringe(LIGHTS["golden"].but(key=(0.9, 0.8, 0.7)), 1640.0, 330.0, 27), relief=True,
             L=LIGHTS["golden"].but(key=(0.9, 0.8, 0.7)), paint=1.0, rim=1.3)
    with F.screen():
        fx.dragonflies(F, 1, (240, 880, 420, 960), a=smooth(clamp((t - 328.5) / 2.0)), seed=3, size=18.0)
        fx.motes(F, 60, (0, 300, 1920, 1000), LIGHTS["golden"], a=0.4, seed=3)
    fade(F, None, None, 332.2, 335.2)


def draw(F) -> None:
    shots(F, ((259.05, p40_41, 0.0), (270.56, p42, 0.0), (WALK_T0, p43_46, 0.0), (314.30, p47, 2.0), (323.08, p48, 2.2)))
