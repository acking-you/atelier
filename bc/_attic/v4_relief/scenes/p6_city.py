"""Part four: the city at night (P36 to P39, bc/STORY_v4.md).

One grid of small lit rooms, twice. First an apartment block like a doll's house, one life in
each room, the rooms lighting up one after another on the accents; in his, the Man unpacks a
parcel from home and the cat steps into the empty box. Then the same grid cooler: an office tower,
a desk and a bent head in every square; the camera moves in on his; the manager passes, the other
squares go dark, his phone lights up with a small house, and in the black window the Boy's
morning appears.
"""

from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.kit import fx, nature, props
from bc.kit.cast import BOY, crowd_look, him
from bc.kit.core import clamp, hexc, lerp, rnd, sk, smooth, smoother
from bc.kit.figure import STAND, alive, figure, hand_at, mixp, sit, solve
from bc.kit.gait import dist_keys, gait, speed_keys
from bc.kit.light import LIGHTS, mix_light
from bc.kit.paint import SCREEN, glow, layer_alpha, lin
from bc.kit.relief import Relief
from bc.kit.stage import Cam
from bc.story import SHOT
from bc.timeline import get_timeline

from . import _city as C
from ._common import left_self
from ._util import shots

SPAN = (236.42, 259.05)
XF = 2.0

MAN = him(26)
# the accents the rooms light up on, one each (239.19 to 243.08)
ACCENTS = tuple(float(x) for x in get_timeline().onsets_between(239.1, 243.2, 0.6)[:, 0])
HC, HR = C.HIS
HX0, HY0 = C.cell_xy(HC, HR)
HFY = C.cell_floor(HC, HR)


def camera(t: float) -> Cam:
    """One slow move for the whole part: up the dusk onto the grid, then in on his square."""
    a = Cam(960.0, 660.0, 1.0)
    b = Cam(HX0 + 152.0, HY0 + 96.0, 2.62)
    return Cam.lerp(a, b, smoother(clamp((t - 235.4) / (257.2 - 235.4))))


def _sky(F, L, office: bool) -> None:
    with F.layer(0.0):
        nature.sky(F, -400.0, 500.0, L)
        nature.stars(F, 90, -200, 2100, -300, 300, a=0.8, seed=36)
        nature.moon(F, 1560.0, 70.0, 26.0, a=0.9)
    with F.layer(0.3):
        F.blit(C.skyline(F, L, office), 960.0, 210.0)


# ---------------------------------------------------------------------------------------------
# P36 · the home block
# ---------------------------------------------------------------------------------------------
def _home_lit(c: int, r: int, t: float) -> float:
    if (c, r) in C.HOME_LIT0:
        return 1.0
    if (c, r) in C.HOME_DARK_ALWAYS:
        return 0.0
    if (c, r) in C.HOME_ORDER:
        i = C.HOME_ORDER.index((c, r))
        if i < len(ACCENTS):
            return smooth((t - ACCENTS[i]) / 0.7)
    return 0.0


def _people(i: int, child: bool = False):
    look = crowd_look(500 + i, tops=C.HOME_TOPS, bottoms=("#4A5468", "#5E5048", "#3E4A5A"))
    if child:

        look = replace(look, heads=3.9, name=f"child{i}")
    return look


def _life(F, kind: str, c: int, r: int, t: float, k: float) -> None:
    """The small life of one home cell, lit by its own lamp (k: how lit the room is)."""
    x0, y0 = C.cell_xy(c, r)
    fy = C.cell_floor(c, r)
    L = mix_light(C.HOME_DARK, C.HOME, k)
    s = c * 13 + r * 7
    h = 124.0
    if k <= 0.01:
        return
    figure = _faded(k)
    if kind == "cook":
        lk = _people(s)
        P = STAND.but(
            yaw=1.25,
            rh=(0.62 + 0.06 * math.sin(t * 3.0), -0.2 + 0.05 * math.cos(t * 3.0), 0.1),
            lh=(0.3, -0.6, 0.1),
            hp=0.3,
        )
        figure(F, x0 + 196, fy, h, alive(P, t, s), lk, light=L, seed=s)
        fx.steam(F, x0 + 242, fy - 84, 22, 60, a=0.25 * k, seed=s)
    elif kind == "tv":
        for j, (dx, yaw) in enumerate(((100.0, 1.2), (142.0, 1.0))):
            lk = _people(s + j)
            P = sit(lk, seat=0.42, base=STAND.but(yaw=yaw, lean=-0.12 + 0.05 * j, hy=0.2 * (1 - j)))
            figure(F, x0 + dx, fy - 8, h, alive(P, t, s + j), lk, light=L, seed=s + j)
        glow(
            F.c,
            x0 + 262,
            fy - 70,
            70,
            (0.6, 0.75, 1.0),
            (0.22 + 0.05 * math.sin(t * 1.1 + s)) * k,
            SCREEN,
        )
    elif kind == "piano":
        kid = _people(s, child=True)
        play = 0.04 * math.sin(t * 9.0)
        P = sit(kid, seat=0.62, base=STAND.but(yaw=2.65, hp=0.1))
        P = P.but(lh=(0.6, -0.2 + play, 0.2), rh=(0.6, -0.2 - play, 0.2))
        figure(F, x0 + 163, fy, 84.0, alive(P, t, s), kid, light=L, seed=s)
        lk = _people(s + 1)
        P2 = STAND.but(yaw=0.9, hp=0.15, rh=(0.3, -0.5, 0.1), lh=(0.3, -0.52, 0.12))
        figure(F, x0 + 78, fy, h, alive(P2, t, s + 1), lk, light=L, seed=s + 1)
    elif kind == "dinner":
        for j, (dx, yaw) in enumerate(((92.0, 1.45), (248.0, -1.45))):
            lk = _people(s + j)
            lift = C.bumpy((t + 1.3 * j) % 3.2, 0.4, 1.6)
            P = sit(lk, seat=0.5, base=STAND.but(yaw=yaw, hp=0.1))
            P = P.but(rh=(0.45 + 0.1 * lift, -0.35 + 0.55 * lift, 0.1))
            figure(F, x0 + dx, fy, h, alive(P, t, s + j), lk, light=L, seed=s + j)
        fx.steam(F, x0 + 170, fy - 62, 16, 40, a=0.2 * k, seed=s)
    elif kind == "read":
        lk = _people(s)
        P = sit(lk, seat=0.95, feet=0.95, lean=-0.18, base=STAND.but(yaw=1.45, hp=0.3))
        P = P.but(lh=(0.5, -0.25, 0.1), rh=(0.5, -0.22, 0.12))
        figure(
            F,
            x0 + 150,
            fy - 14,
            h,
            alive(P, t, s),
            lk,
            light=L,
            seed=s,
            props={
                "front": lambda R, J: props.books(
                    R, J["handr"][0] - 6, J["handr"][1] + 2, 16, 12, s, n=1, z=110
                )
            },
        )
        glow(F.c, x0 + 52, fy - 60, 60, (1.0, 0.82, 0.5), 0.3 * k, SCREEN)
    elif kind == "desk":
        lk = _people(s, child=True)
        wr = 0.03 * math.sin(t * 6.0)
        P = sit(lk, seat=0.62, base=STAND.but(yaw=1.4, hp=0.4, lean=0.25))
        P = P.but(rh=(0.75 + wr, -0.15, 0.12), lh=(0.7, -0.2, 0.18))
        figure(F, x0 + 128, fy, 96.0, alive(P, t, s), lk, light=L, seed=s)
        glow(F.c, x0 + 250, fy - 70, 70, (1.0, 0.85, 0.55), 0.3 * k, SCREEN)
    elif kind == "laundry":
        lk = _people(s)
        up = 0.5 + 0.5 * math.sin(t * 0.9 + s)
        P = STAND.but(yaw=1.3, rh=(0.3, 0.3 + 0.5 * up, 0.1), lh=(0.25, -0.4, 0.1), hp=-0.25)
        figure(F, x0 + 150, fy, h, alive(P, t, s), lk, light=L, seed=s)
    elif kind == "plants":
        lk = _people(s)
        tilt = 0.5 + 0.5 * math.sin(t * 0.8 + s)
        P = STAND.but(yaw=1.4, rh=(0.6, -0.3 + 0.08 * tilt, 0.1), lh=(0.2, -0.7, 0.1), hp=0.3)

        def can(R, J):
            hx, hy = J["handr"]
            with R.part(110.0):
                R.box(hx - 6, hy, hx + 8, hy + 12, hexc("#4E8A9A"), bevel=2.0, rad=2.0)
                R.limb(
                    [(hx + 8, hy + 4), (hx + 20, hy - 2 + 4 * tilt)], [1.4, 1.0], hexc("#4E8A9A")
                )

        figure(F, x0 + 120, fy, h, alive(P, t, s), lk, light=L, seed=s, props={"hand_r": can})
    elif kind == "baby":
        lk = _people(s)
        sway = math.sin(t * 1.6 + s)
        P = STAND.but(
            yaw=0.6 + 0.15 * sway,
            pf=0.03 * sway,
            hp=0.35,
            lh=(0.4, -0.35, 0.05),
            rh=(0.38, -0.3, 0.08),
        )
        figure(
            F,
            x0 + 140,
            fy,
            h,
            alive(P, t, s),
            lk,
            light=L,
            seed=s,
            props={
                "front": lambda R, J: R.ball(
                    *(0.5 * (J["handl"] + J["handr"]) + (0, -4)), 11, 7, col=hexc("#F2E6D2"), rz=7
                )
            },
        )


def _faded(k: float):
    """figure() at the alpha of a room's light (people are seen as their lamp comes on)."""

    def fn(*a, **kw):
        kw["a"] = k
        return figure(*a, **kw)

    return fn


def _his_room(F, t: float) -> None:
    """The Man unpacks the parcel from home: three jars in newspaper onto the table; the cat."""
    L = C.HOME
    x0, fy = HX0, HFY
    h = 128.0
    box_x = x0 + 236.0
    spots = (x0 + 212.0, x0 + 194.0, x0 + 176.0)
    starts = (237.0, 238.55, 240.1)
    x = x0 + 266.0
    yaw = -1.25
    P = STAND.but(yaw=yaw)
    lean, pu, rh = 0.05, 0.0, (0.02, -0.97, 0.06)
    carry = None
    on_table = 0
    sy = math.sin(yaw)
    for i, t0 in enumerate(starts):
        if t >= t0 + 1.2:
            on_table = i + 1
        if t0 <= t < t0 + 1.5:
            u = t - t0
            lean = C.kv(u, [(0.0, 0.05), (0.5, 0.78), (0.85, 0.28), (1.2, 0.32), (1.45, 0.05)])
            pu = C.kv(u, [(0.0, 0.0), (0.5, -0.12), (0.85, 0.0)])
            Pq = P.but(lean=lean, pu=pu)
            down = hand_at(MAN, Pq, "r", (box_x - x) / (h * sy), 0.1)
            place = hand_at(MAN, Pq, "r", (spots[i] - x) / (h * sy), (fy - (fy - 58.0)) / h)
            rh = C.kv(
                u,
                [
                    (0.0, (0.02, -0.97, 0.06)),
                    (0.5, down),
                    (0.85, (0.3, -0.35, 0.1)),
                    (1.2, place),
                    (1.45, (0.02, -0.97, 0.06)),
                ],
            )
            if 0.45 <= u < 1.2:
                carry = i
    if t >= 241.4:
        hp = 0.35 + 0.1 * smooth((t - 242.0) / 0.5)
    else:
        hp = 0.2 + 0.25 * (lean / 0.8)
    P = alive(
        P.but(lean=lean, pu=pu, rh=rh, hp=hp, mouth=0.4 * smooth((t - 242.4) / 0.5)), t, 26, amt=0.6
    )
    for i in range(on_table):
        F.blit(
            props.standing(
                F, f"jar{i}", 30, 30, lambda R, i=i: C.jar(R, 0, 0, 15.0, z=4.0, seed=i), L
            ),
            spots[i],
            fy - 52.0,
        )
    pr = {}
    if carry is not None:
        pr["hand_r"] = lambda R, J: C.jar(
            R, J["handr"][0] - 2, J["handr"][1] + 10, 15.0, seed=carry
        )
    figure(F, x, fy, h, P, MAN, light=L, seed=26, props=pr)
    # the cat: on the floor by the wall, then across to the box and in
    walk_t0, walk_t1, hop = 241.3, 242.15, 242.5
    cx = C.kv(t, [(walk_t0, x0 + 64.0), (walk_t1, box_x - 34.0), (hop, box_x)])
    inside = t >= hop - 0.12
    stand = smooth((t - walk_t0 + 0.2) / 0.25) * (1.0 - smooth((t - hop) / 0.4))
    walk = (t - walk_t0) * 2.2 if walk_t0 < t < walk_t1 + 0.2 else 0.0
    cy = fy - 2.0 - 16.0 * C.bumpy(t, walk_t1, hop + 0.1)
    F.blit(C.cardboard_box(F, L, 44.0), box_x, fy)
    if inside:
        C.cat(F, cx, fy - 10.0, 34.0, t, 0.0, L, face=1, sit_k=1.0)
    F.blit(C.cardboard_box(F, L, 44.0, front=True), box_x, fy)
    if not inside:
        C.cat(F, cx, cy, 34.0, t, walk, L, face=1, sit_k=1.0 - stand)
    glow(F.c, x0 + 176, HY0 + 40, 90, (1.0, 0.82, 0.5), 0.28, SCREEN)


def p36(F) -> None:
    t = F.t
    F.light = C.CITY_GRADE
    F.cam = camera(t)
    _sky(F, C.NIGHT, False)
    with F.layer(1.0):
        F.blit(C.roof(F, C.NIGHT, False), 0.0, 0.0)
        for r in range(C.NROW):
            for c in range(C.NCOL):
                kind = C.HOME_PLAN[r][c]
                x0, y0 = C.cell_xy(c, r)
                k = _home_lit(c, r, t)
                F.blit(C.home_back(F, C.HOME_DARK, kind, c, r, 1.2), x0, y0)
                if k > 0.002:
                    F.blit(C.home_back(F, C.HOME, kind, c, r, 1.2), x0, y0, a=k)
                with C.cell_clip(F, c, r):
                    if kind == "his":
                        _his_room(F, t)
                    elif kind not in ("curtain", "cat"):
                        _life(F, kind, c, r, t, k)
                if kind == "curtain":
                    F.blit(C.curtains(F, C.HOME_DARK, c, r), x0, y0)
                    if k > 0.002:
                        F.blit(C.curtains(F, C.HOME, c, r), x0, y0, a=k)
                        with C.cell_clip(F, c, r):
                            glow(
                                F.c,
                                x0 + 160,
                                y0 + 100,
                                190,
                                (1.0, 0.78, 0.46),
                                0.3 * k,
                                SCREEN,
                                sy=0.8,
                            )
        for r in range(C.NROW):
            for c in range(C.NCOL):
                x0, y0 = C.cell_xy(c, r)
                F.blit(
                    C.frame_tile(
                        F,
                        C.NIGHT,
                        c,
                        r,
                        False,
                        1.2,
                        rail=(c + 2 * r) % 3 == 0,
                        last=c == C.NCOL - 1,
                    ),
                    x0,
                    y0,
                )
                k = _home_lit(c, r, t)
                if k > 0.01:
                    glow(F.c, x0 + 160, y0 + 120, 230, (1.0, 0.78, 0.46), 0.1 * k, SCREEN)
    with F.layer(1.45):
        dark = C.NIGHT.but(key=(0.25, 0.3, 0.45), amb=(0.08, 0.1, 0.18))
        F.blit(nature.tree(F, "round", 520.0, 361, dark), 120.0, 1520.0)
        F.blit(nature.tree(F, "round", 460.0, 362, dark), 1880.0, 1500.0)
    with F.screen():
        fx.motes(F, 30, (0, 0, 1920, 1080), C.NIGHT, a=0.25, seed=36)


# ---------------------------------------------------------------------------------------------
# P37 to P39 · the office tower: the same grid, cooler
# ---------------------------------------------------------------------------------------------
NEAR_OFF = ((4, 1), (2, 0), (4, 2), (3, 0), (2, 2), (4, 0), (3, 2), (2, 1))
NEAR_T = (249.19, 249.75, 250.03, 250.31, 250.58, 250.86, 251.14, 251.41)
LIGHTS_OUT = 258.64
MAN_AT_WORK = him(26, pack=True)
PHONE = 252.24  # the phone lights up
TO_EAR = 253.6
STAND_UP = 256.42


def _off_time(c: int, r: int) -> float:
    if (c, r) == C.HIS:
        return LIGHTS_OUT
    if (c, r) in NEAR_OFF:
        return NEAR_T[NEAR_OFF.index((c, r))]
    d = max(abs(c - HC), abs(r - HR))
    return 247.6 + 0.75 * (4 - d) + 0.5 * rnd(c * 7 + r, 3)


def _office_lit(c: int, r: int, t: float) -> float:
    return 1.0 - smooth((t - _off_time(c, r)) / (0.45 if (c, r) != C.HIS else 0.4))


def _keys_at(look, P, x: float, fy: float, h: float, kx: float, ky: float, t: float, seed: int):
    """Both hands on the keyboard at world (kx, ky), typing."""
    j = 0.012 * math.sin(t * 11.0 + seed)
    rh = hand_at(look, P, "r", (kx - x) / h + j, (fy - ky) / h + abs(j))
    lh = hand_at(look, P, "l", (kx - 10.0 - x) / h - j, (fy - ky) / h + abs(j) * 0.5)
    return P.but(rh=rh, lh=lh)


def _worker(F, c: int, r: int, t: float, k: float) -> None:
    x0, y0 = C.cell_xy(c, r)
    fy = C.cell_floor(c, r)
    s = 700 + c * 7 + r
    look = crowd_look(s, tops=C.OFFICE_TOPS, bottoms=("#3E4350", "#4A4D55", "#353A44"))
    h = 122.0 + 8.0 * rnd(s, 9)
    x = x0 + 166.0
    P = sit(look, seat=0.52 * 124.0 / h, base=STAND.but(yaw=1.45, lean=0.42, hp=0.85, eye=0.5))
    leave = {(4, 1): 248.3, (2, 1): 250.2}.get((c, r))
    a = k
    if leave is not None and t > leave:
        # the neighbours stand, take their bag and go
        face = 1 if c > HC else -1
        g = gait(
            t,
            x + 30.0 * face,
            dist_keys([(leave + 0.5, 0.0), (leave + 2.3, 150.0)]),
            look,
            h,
            face=face,
            hold="r",
            base=STAND.but(rh=(0.06, -0.9, 0.08)),
        )
        w = 1.0 - smooth((t - leave) / 0.45)
        P = mixp(g.pose, P, w)
        P = P.but(lean=P["lean"] + 0.3 * 4 * w * (1 - w))
        x = lerp(g.x, x, w)
        a = 1.0
    else:
        P = _keys_at(look, P, x, fy, h, x0 + 204.0, fy - 67.0, t, s)
    L = mix_light(C.OFFICE_DARK, C.OFFICE, k if leave is None else _office_lit(c, r, t))
    figure(F, x, fy, h, alive(P, t, s, amt=0.5), look, light=L, a=a, seed=s)


def _manager(F, t: float, front: bool) -> None:
    """The manager: behind the desks down the row to him, then on past him along the front."""
    wf = smooth((t - 249.7) / 0.35)  # from behind the desks to the front: a short cross-fade
    share = wf if front else (1.0 if wf < 0.999 else 0.0)
    if not 242.0 < t < 253.4 or share <= 0.002:
        return
    look = crowd_look(777, tops=("#E8E4DA",), bottoms=("#3E4350",), style="parted")
    h = 132.0
    x0 = HX0 - 215.0
    stop = HX0 + 88.0
    # from the next desk along, slowly down the row to his, then on into the dark
    d = dist_keys(
        [(244.3, 0.0), (248.0, stop - x0), (249.75, stop - x0), (253.4, stop - x0 + 290.0)]
    )
    g = gait(t, x0, d, look, h, face=1, hold="l", base=STAND.but(lh=(0.3, -0.45, 0.1)))
    P = g.pose
    show = C.kv(t, [(248.0, 0.0), (248.3, 1.0), (249.55, 1.0), (249.85, 0.0)])
    sheet_at = hand_at(look, P, "l", 0.36, 0.62)
    P = P.but(lh=tuple(lerp(a, b, show) for a, b in zip(P["lh"], sheet_at)))
    tap = C.bumpy(t, 248.45, 248.65) + C.bumpy(t, 248.75, 248.95)
    pat = C.bumpy(t, 249.05, 249.65)
    rest = (0.06, -0.92, 0.07)
    tap_at = hand_at(look, P, "r", 0.36 + 0.02 * tap, 0.6 + 0.03 * tap)
    pat_at = hand_at(
        look, P, "r", (HX0 + 140.0 - g.x) / h, 0.6 - 0.02 * math.sin((t - 249.05) * 12.0)
    )
    w_tap = C.kv(t, [(248.3, 0.0), (248.45, 1.0), (248.95, 1.0), (249.05, 0.0)])
    rh = tuple(lerp(a, b, w_tap) for a, b in zip(rest, tap_at))
    rh = tuple(lerp(a, b, smooth(pat * 1.6)) for a, b in zip(rh, pat_at))
    if t < 249.8:
        P = P.but(rh=rh)
    yawn = C.bumpy(t, 250.3, 251.2)
    if yawn > 0:
        P = P.but(
            lh=tuple(lerp(a, b, yawn) for a, b in zip(P["lh"], hand_at(look, P, "l", 0.12, 0.86))),
            mouth=1.0 * yawn,
            hp=-0.15 * yawn,
            eye=1.0 - 0.6 * yawn,
        )
    P = P.but(hp=P["hp"] + 0.12 * show)
    c = int((g.x - C.GX0) // C.CW)
    L = mix_light(C.OFFICE_DARK, C.OFFICE, _office_lit(c, HR, t))

    def tie(R, J):
        nk, ch = J["neck"], J["chest"]
        with R.part(104.0):
            R.limb([(nk[0] + 2, nk[1] + 3), (ch[0] + 4, ch[1] + 6)], [1.6, 2.4], hexc("#8A3A3A"))
        if show > 0.02:
            hl = J["handl"]
            with R.part(112.0):
                R.box(hl[0] - 2, hl[1] - 22, hl[0] + 16, hl[1] + 2, (0.97, 0.96, 0.92), bevel=0.6)
            for i, bh in enumerate((14, 11, 16, 6, 13)):
                R.c.drawRect(
                    skia.Rect.MakeLTRB(
                        hl[0] + 1 + i * 3, hl[1] - 2 - bh, hl[0] + 3 + i * 3, hl[1] - 2
                    ),
                    skia.Paint(AntiAlias=True, Color=sk(hexc("#3F6E8E"), 0.9)),
                )

    figure(
        F,
        g.x,
        HFY + 10.0 * smooth((t - 249.8) / 0.6),
        h,
        alive(P, t, 777, amt=0.5),
        look,
        light=L,
        seed=777,
        props={"front": tie},
        a=share * (1.0 - smooth((t - 252.6) / 0.8)),
    )


def _ear(look, P) -> tuple:
    """The right hand at the right ear (a phone held to it)."""

    J = solve(look, P)
    hd = J["head"]
    return hand_at(look, P, "r", hd[0] + 0.01, hd[1] - 0.03, 0.16)


def _him_at_work(F, t: float) -> None:
    look, h = MAN_AT_WORK, 128.0
    x = HX0 + 166.0
    fy = HFY
    k_lit = _office_lit(HC, HR, t)
    seated = sit(look, seat=0.52 * 124.0 / h, base=STAND.but(yaw=1.45, lean=0.36, hp=0.75, eye=0.6))
    P = _keys_at(look, seated, x, fy, h, HX0 + 204.0, fy - 67.0, t, 26)
    # the manager's sheet: he looks up at it and nods; then types on
    look_up = C.kv(t, [(248.05, 0.0), (248.35, 1.0), (249.4, 1.0), (249.75, 0.0)])
    nod = C.bumpy(t, 248.95, 249.35)
    P = P.but(
        hp=lerp(P["hp"], 0.05, look_up) + 0.3 * nod, hy=-0.6 * look_up, eye=lerp(0.6, 1.0, look_up)
    )
    # the phone: lights up, he looks, takes it to his ear and says nothing
    phone_k = smooth((t - PHONE) / 0.35)
    look_ph = C.kv(t, [(252.4, 0.0), (252.7, 1.0)])
    P = P.but(hp=lerp(P["hp"], 0.55, look_ph), eye=lerp(P["eye"], 0.8, look_ph))
    rest_typing = P["rh"]
    on_desk = (HX0 + 234.0, fy - 66.0)
    grab = hand_at(look, P, "r", (on_desk[0] - x) / h, (fy - on_desk[1]) / h)
    rh = C.kv(t, [(252.85, rest_typing), (253.15, grab)]) if t > 252.85 else rest_typing
    if t > 252.85:
        lh = C.kv(t, [(252.85, P["lh"]), (253.3, (0.42, -0.42, 0.1))])
        P = P.but(rh=rh, lh=lh, hp=lerp(P["hp"], 0.12, smooth((t - 253.2) / 0.5)))
    held = t >= 253.2
    # the morning in the glass: he turns his head toward it, then slowly stands
    turn = smooth((t - 255.0) / 0.9)
    up = smooth((t - STAND_UP) / 1.4)
    if up > 0:
        Pst = STAND.but(yaw=1.45, lh=(0.1, -0.85, 0.08), rh=P["rh"], hp=0.0)
        P = mixp(P, Pst, up)
        P = P.but(lean=P["lean"] + 0.3 * 4 * up * (1 - up))
    P = P.but(
        hy=P["hy"] + 0.9 * turn * (1.0 - 0.5 * smooth((t - 257.0) / 1.0)),
        yaw=lerp(P["yaw"], 2.55, smooth((t - 257.0) / 1.2)),
    )
    if t > 253.25:
        # up to the ear, whatever the body does meanwhile (it stands up later)
        u_ear = smooth((t - 253.25) / (TO_EAR - 253.25))
        P = P.but(rh=tuple(lerp(a_, b_, u_ear) for a_, b_ in zip(grab, _ear(look, P))))
    xs = x + 0.42 * 0.44 * h * up  # standing up over the feet: they stay where they are
    P = alive(P, t, 26, amt=0.5)
    L = mix_light(C.OFFICE_DARK.but(rim=(1.0, 0.86, 0.6), rim_dir=(-0.8, -0.5)), C.OFFICE, k_lit)
    pr = {}
    if held:
        wp = smooth((t - 253.2) / 0.3)

        def in_hand(R, J):
            hx, hy = J["handr"][0] + 1, J["handr"][1] - 5
            dx, dy = on_desk[0] - xs, on_desk[1] - fy
            C.phone_house(
                R,
                lerp(dx, hx, wp),
                lerp(dy, hy, wp),
                lerp(15.0, 13.0, wp),
                lerp(phone_k, 0.6, wp),
                rot=lerp(math.pi / 2 - 0.25, -0.25, wp),
            )

        pr["hand_r"] = in_hand
    else:

        def ph(R):
            C.phone_house(R, 0.0, -2.0, 15.0, phone_k, rot=math.pi / 2 - 0.25, z=4.0)

        R = Relief(30, 22, F.dev, 15, 14)
        ph(R)
        F.lit(R, on_desk[0], on_desk[1] + 2, L)
        if phone_k > 0:
            glow(F.c, on_desk[0], on_desk[1] - 4, 40, (1.0, 0.88, 0.66), 0.4 * phone_k, SCREEN)
    J = figure(F, xs, fy, h, P, look, light=L, seed=26, props=pr)
    if held:
        hx, hy = J["handr"]
        glow(
            F.c,
            float(hx),
            float(hy) - 4,
            34,
            (1.0, 0.88, 0.66),
            lerp(0.4, 0.22, smooth((t - 253.2) / 0.6)),
            SCREEN,
        )


def _morning(F, t: float, m: float) -> None:
    """The Boy's morning inside his window (screen units), at strength m."""

    l, tp, r, b = C.OFFICE_WIN
    p0 = F.to_screen((HX0 + l, HY0 + tp), 1.0)
    p1 = F.to_screen((HX0 + r, HY0 + b), 1.0)
    W_, H_ = 600.0, 448.0
    k = (p1[0] - p0[0]) / W_
    L = LIGHTS["morning"]
    with F.screen():
        c = F.c
        c.save()

        c.clipRect(skia.Rect.MakeLTRB(float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1])), True)
        with layer_alpha(c, m):
            c.translate(float(p0[0]), float(p0[1]))
            c.scale(k, k * (p1[1] - p0[1]) / (H_ * k))
            F.blit(C.morning_backdrop(F, L, W_, H_, res=max(0.5, k)), 0.0, 0.0)
            glow(c, 70.0, 210.0, 300.0, (1.0, 0.94, 0.76), 0.5, SCREEN)
            nature.clouds(
                F,
                [
                    (380.0, 120.0, 220.0, 90.0, "cumulus", 3),
                    (120.0, 70.0, 160.0, 60.0, "cumulus", 9),
                ],
                L,
                drift=2.0,
            )
            F.blit(
                nature.tree(F, "camphor", 230.0, 4, L),
                92.0,
                H_ * 0.56 + 40.0,
                skew=nature.sway(t, 4, 0.006),
            )
            F.blit(nature.bush(F, 80.0, 34.0, 5, L, flowers="#F0E6C0"), 230.0, H_ * 0.56 + 30.0)
            fx.dragonflies(F, 4, (40.0, 260.0, 560.0, 420.0), a=0.9, seed=39, size=6.0)
            # the Boy runs away along the ridge path, stops, turns right round and looks

            d = speed_keys([(253.9, 0.0), (254.3, 110.0), (254.95, 110.0), (255.45, 0.0)])
            g = gait(t, 0.0, d, BOY, 160.0, face=1, cadence=2.0, run=1.0)
            z = 1.05 + d(t) / 150.0
            hz = H_ * 0.56
            y = hz + (H_ - hz) / z - 6.0
            hh = 230.0 / z
            turn = smooth((t - 255.6) / 0.75)
            P = g.pose.but(
                yaw=lerp(math.pi, 0.0, turn), hy=0.6 * (smooth((t - 255.45) / 0.5) - turn)
            )
            if t > 255.5:
                P = alive(P, t, 8, amt=0.6)
            left_self(F, W_ * 0.52 + 2.0, y, hh, P, BOY, "boy")
        c.restore()


def office(F) -> None:
    t = F.t
    F.light = C.OFFICE_GRADE
    F.cam = camera(t)
    _sky(F, C.NIGHT, True)
    m = smooth((t - 253.6) / 1.2)
    with F.layer(1.0):
        F.blit(C.roof(F, C.NIGHT, True), 0.0, 0.0)
        near = lambda c, r: abs(c - HC) <= 1 and abs(r - HR) <= 1
        ks = {}
        for r in range(C.NROW):
            for c in range(C.NCOL):
                x0, y0 = C.cell_xy(c, r)
                res = 2.8 if near(c, r) else 1.2
                k = ks[(c, r)] = _office_lit(c, r, t)
                his = (c, r) == C.HIS
                if his:
                    with C.cell_clip(F, c, r):

                        l, tp, rr, b = C.OFFICE_WIN
                        lin(
                            F.c,
                            np.array(
                                [
                                    [x0 + l, y0 + tp],
                                    [x0 + rr, y0 + tp],
                                    [x0 + rr, y0 + b],
                                    [x0 + l, y0 + b],
                                ]
                            ),
                            (0, y0 + tp),
                            (0, y0 + b),
                            [hexc("#0C1230"), hexc("#1C2850")],
                            None,
                        )
                F.blit(C.office_back(F, C.OFFICE_DARK, c, r, res, hole=his), x0, y0)
                if k > 0.002:
                    F.blit(C.office_back(F, C.OFFICE, c, r, res, hole=his), x0, y0, a=k)
                    glow(F.c, x0 + 150, y0 + 26, 170, (0.85, 0.93, 1.0), 0.22 * k, SCREEN, sy=0.6)
        if m > 0.002:
            _morning(F, t, m)
        _manager(F, t, False)
        for r in range(C.NROW):
            for c in range(C.NCOL):
                x0, y0 = C.cell_xy(c, r)
                res = 2.8 if near(c, r) else 1.2
                k = ks[(c, r)]
                F.blit(C.office_desk(F, C.OFFICE_DARK, c, r, res), x0, y0)
                if k > 0.002:
                    F.blit(C.office_desk(F, C.OFFICE, c, r, res), x0, y0, a=k)
                with C.cell_clip(F, c, r):
                    if (c, r) == C.HIS:
                        _him_at_work(F, t)
                    elif k > 0.01 or (c, r) in ((4, 1), (2, 1)):
                        _worker(F, c, r, t, k)
        _manager(F, t, True)
        if m > 0.002:
            l, tp, rr, b = C.OFFICE_WIN
            glow(
                F.c,
                HX0 + (l + rr) / 2,
                HY0 + (tp + b) / 2,
                220,
                (1.0, 0.92, 0.72),
                0.28 * m,
                SCREEN,
            )
        for r in range(C.NROW):
            for c in range(C.NCOL):
                x0, y0 = C.cell_xy(c, r)
                res = 2.8 if near(c, r) else 1.2
                F.blit(C.frame_tile(F, C.NIGHT, c, r, True, res, last=c == C.NCOL - 1), x0, y0)
    with F.layer(1.45):
        dark = C.NIGHT.but(key=(0.25, 0.3, 0.45), amb=(0.08, 0.1, 0.18))
        F.blit(nature.tree(F, "round", 520.0, 371, dark), 120.0, 1520.0)
        F.blit(nature.tree(F, "round", 460.0, 372, dark), 1880.0, 1500.0)


def p37(F) -> None:
    office(F)


def draw(F) -> None:
    shots(F, ((SHOT[36], p36, 0.0), (SHOT[37], p37, 2.0)))
