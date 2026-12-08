"""P24 (147.53 to 160.86, inter2): the window seat. The carriage side on like a doll's house; he
sits at the big window, the land passing behind him (paddies, then the plain, then a long river
bridge whose girders' shadows cross the carriage like slow pages on the accents, then the first
tall buildings in the haze). He takes the egg from his pocket, peels it slowly and eats it,
looking out. W3 is written in the window's sky (bc/text.py), so that sky is kept calm."""
from __future__ import annotations

import math

import numpy as np
import skia

from bc.kit import build, nature
from bc.kit.cast import crowd_look
from bc.kit.core import hexc, mix, rnd, shade, sk, smooth
from bc.kit.figure import HALF_PI, alive, figure, sit, solve
from bc.kit.light import LIGHTS
from bc.kit.paint import fill, lin
from bc.kit.stage import Cam, band

from ._campus import (FLOOR_Y, HIM18, WIN, carriage, crop_fields, egg_held, floor_things, girder, kf, reach,
                      reeds, train_dist, train_seat, train_table, water, wrist)

SPAN = (147.53, 160.86)
XF = 1.5

L_OUT = LIGHTS["morning"]
L_IN = LIGHTS["morning"].but(dir=(-0.55, -0.55, 0.62), key=(1.22, 1.1, 0.9), amb=(0.6, 0.6, 0.68),
                             bounce=(0.46, 0.4, 0.34), bloom=0.6)
D = train_dist()
T_PLAIN = 150.6                            # when the plain's edge enters at the window's right side
T_RIVER = {0.3: 154.0, 0.55: 153.0}        # the river's near bank, a little oblique
POSTS = (154.9, 156.4, 158.07, 159.46, 160.9, 162.3)   # the truss's posts pass the window's middle
H_HIM = 330.0
X_HIM = 790.0


def edge(p: float, te: float, sx: float = 1500.0) -> float:
    """World x in a layer of parallax p of a thing at screen x sx at time te."""
    return sx + p * D(te)


# ---------------------------------------------------------------------------------------------
# the land in the window
# ---------------------------------------------------------------------------------------------
def land(F, t: float) -> None:
    L = L_OUT
    F.light = L
    d = D(t)
    F.cam = Cam(960.0 + d, 540.0)
    with F.layer(0.0):
        nature.sky(F, 120.0, 486.0, L)
        nature.sun(F, 150.0, 210.0, 24.0, L)
    with F.layer(0.015):
        nature.clouds(F, [(300.0, 452.0, 420.0, 70.0, "bank", 3), (1700.0, 446.0, 520.0, 80.0, "bank", 5),
                          (2500.0, 450.0, 380.0, 60.0, "bank", 7), (60.0, 190.0, 260.0, 90.0, "cumulus", 9),
                          (1650.0, 200.0, 300.0, 110.0, "cumulus", 11)], L, drift=-2.0)
    far = shade(mix(L.sky[1], L.haze, 0.5), -0.04)
    with F.layer(0.04):
        band(F, "tr_m", -1000, 2600, 330, 500, nature.mountains(L, 482.0, 104.0, 31, far, wl=640.0), relief=True,
             fog=0.3, paint=1.6, ao=0.3, shadow=0.3, rim=0.6)
    with F.layer(0.1):
        band(F, "tr_h", -1000, 3000, 420, 520, nature.hills(L, 490.0, 34.0, 33, hexc("#6E9A62"), wood=hexc("#4E8452"),
                                                           wood_r=8.0), relief=True, fog=0.3, paint=1.0)
        # the first tall buildings on the far bank, coming out of the haze past the bridge
        k = smooth((t - 158.7) / 1.6)
        if k > 0:
            for i, (sx, w, hh) in enumerate(((1180.0, 40.0, 70.0), (1236.0, 46.0, 96.0), (1300.0, 36.0, 120.0),
                                             (1352.0, 52.0, 140.0), (1420.0, 40.0, 108.0), (1478.0, 58.0, 146.0),
                                             (1560.0, 44.0, 124.0), (1640.0, 60.0, 150.0), (1730.0, 40.0, 100.0))):
                spr = build.block(F, w, hh, L, floors=max(4, int(hh / 16)), bays=max(2, int(w / 16)), seed=60 + i,
                                  fog=0.6, wall="#D2DAE4", win=(0.5, 0.5), door=None, stains=0.0)
                F.blit(spr, sx + 0.1 * D(159.6), 490.0, a=k * (0.75 + 0.25 * rnd(61, i)))
    with F.layer(0.18):
        band(F, "tr_f", -1000, 3000, 480, 500, nature.paddies(L, 484.0, 496.0, 35, rows=3), relief=True, fog=0.25,
             paint=0.6)
        for i in range(14):
            x = 300.0 + i * 120.0 + 70.0 * rnd(41, i)
            if x < edge(0.18, T_PLAIN):
                if rnd(42, i) < 0.5:
                    F.blit(build.house(F, 96.0, 58.0, L, seed=70 + i, fog=0.22, chimney=None), x, 494.0)
                F.blit(nature.tree(F, "round", 64.0 + 20.0 * rnd(43, i), 80 + i, L, fog=0.22), x + 52.0, 495.0)
            else:
                for j in range(4):
                    F.blit(nature.tree(F, "poplar", 70.0 + 10.0 * rnd(44, i * 4 + j), 90 + (i * 4 + j) % 7, L,
                                       fog=0.22), x + j * 22.0, 495.0)
    for p, top, bot, sd in ((0.3, 490.0, 570.0, 4), (0.55, 566.0, 700.0, 6)):
        with F.layer(p):
            e1, e2 = edge(p, T_PLAIN), edge(p, T_RIVER[p])
            band(F, f"tr_p{p}", -1000, e1, top - 8, bot + 10, nature.paddies(L, top, bot, sd, rows=5 if p < 0.5 else 4),
                 relief=True, paint=0.7, fog=0.12 if p < 0.5 else 0.0)
            band(F, f"tr_c{p}", e1, e2, top - 8, bot + 10, crop_fields(L, top, bot, sd + 1), relief=True, paint=0.7,
                 fog=0.12 if p < 0.5 else 0.0)
            l, _t, r, _b = F.view(60.0)
            water(F, max(e2 - 6.0, l), r, top - 4.0 if p < 0.5 else top + 6.0, bot + 12.0, L)
            F.blit(reeds(F, f"tr{p}", L, 220.0 * p * 2, 40.0 * p * 2, seed=int(p * 10)), e2, top + (bot - top) * 0.5)
            for j in range(3):
                F.blit(nature.tree(F, "round", (90.0 + 30.0 * j) * p * 2, 50 + j + int(p * 10), L, fog=0.1 if p < 0.5 else 0.0),
                       e1 - 70.0 * p * 2 + j * 60.0 * p * 2, top + (bot - top) * (0.25 + 0.1 * j))
    # the truss of the bridge, very near: posts on the accents and diagonals between them
    with F.screen():
        for sx0, y0, sx1, y1, w in members(t):
            girder(F.c, sx0, y0, sx1, y1, w, hexc("#4C5A58"), L)


def members(t: float):
    """The truss members now, in screen units: (x0, y0, x1, y1, width)."""
    d = D(t)
    xs = [960.0 + D(tp) - d for tp in POSTS]
    out = []
    if t < POSTS[0] - 1.6:
        return out
    # a half-through truss: its top chord runs along the middle of the window, so the sky above
    # it (where W3 is written) stays open
    for k, x in enumerate(xs):
        out.append((x, 376.0, x, 760.0, 40.0))
        if k + 1 < len(xs):
            xa, xb = (x, xs[k + 1])
            if k % 2 == 0:
                out.append((xa + 10.0, 392.0, xb - 10.0, 720.0, 28.0))
            else:
                out.append((xa + 10.0, 720.0, xb - 10.0, 392.0, 28.0))
    if xs[0] < 2100:
        out.append((max(xs[0] - 20.0, -100.0), 384.0, 2100.0, 384.0, 24.0))
    return [m for m in out if max(m[0], m[2]) > -100 and min(m[0], m[2]) < 2100]


# ---------------------------------------------------------------------------------------------
# the carriage and its people
# ---------------------------------------------------------------------------------------------
SUN_V = (230.0, 330.0)        # how the sun's light runs through the carriage from the window


def shafts(F, t: float) -> None:
    """Morning light from the window running down through the air to the floor, and the girders'
    shadows crossing it (screen units)."""
    c = F.c
    l, tp, r, b = WIN
    vx, vy = SUN_V
    lay = skia.Paint()
    lay.setBlendMode(skia.BlendMode.kScreen)
    c.saveLayer(None, lay)
    warm = (1.0, 0.86, 0.6)
    P = np.array([[l, b - 120], [r, b - 120], [r + vx, b + vy], [l + vx, b + vy]])
    lin(c, P, (0.0, b - 120), (0.0, b + vy), [warm, warm, warm], [0.0, 0.5, 1.0], [0.0, 0.16, 0.07], blur=14.0)
    pat = np.array([[l + vx * 0.82, FLOOR_Y - 24], [r + vx * 0.82, FLOOR_Y - 24], [r + vx * 1.05, 1000.0],
                    [l + vx * 1.05, 1000.0]])
    fill(c, pat, warm, 0.34, blur=10.0)
    seat = np.array([[700.0, 796.0], [980.0, 796.0], [1000.0, 830.0], [700.0, 830.0]])
    fill(c, seat, warm, 0.2, blur=8.0)
    cut = skia.Paint(AntiAlias=True, Color=sk((0, 0, 0), 0.9))
    cut.setBlendMode(skia.BlendMode.kDstOut)
    cut.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 12.0))
    for x0, y0, x1, y1, w in members(t):
        if y0 == y1:
            continue
        # the member's part inside the window, swept along the light down to the floor
        ya, yb = max(min(y0, y1), tp), min(max(y0, y1), b)
        if yb <= ya:
            continue
        xa = x0 + (x1 - x0) * (ya - y0) / (y1 - y0)
        xb = x0 + (x1 - x0) * (yb - y0) / (y1 - y0)
        k = 1.25
        Q = skia.Path()
        Q.addPoly([skia.Point(xa - w * 0.5, ya), skia.Point(xa + w * 0.5, ya),
                   skia.Point(xb + w * 0.5 + vx * k, yb + vy * k), skia.Point(xb - w * 0.5 + vx * k, yb + vy * k)], True)
        Q2 = skia.Path()
        Q2.addPoly([skia.Point(xa - w * 0.5, ya), skia.Point(xb - w * 0.5, yb),
                    skia.Point(xb - w * 0.5 + vx * k, yb + vy * k), skia.Point(xa - w * 0.5 + vx * k, ya + vy * k),
                    skia.Point(xa + w * 0.5 + vx * k, ya + vy * k), skia.Point(xb + w * 0.5 + vx * k, yb + vy * k),
                    skia.Point(xb + w * 0.5, yb), skia.Point(xa + w * 0.5, ya)], True)
        c.drawPath(Q, cut)
    c.restore()


def his_pose(t: float):
    """Sitting at the window: the egg out of the pocket, peeled, eaten, the look out."""
    look = HIM18
    P0 = sit(look, seat=0.55, feet=0.46, hands="lap").but(yaw=HALF_PI)
    J = solve(look, P0)
    ch, hd, wa = J["chest"], J["head"], J["waist"]
    lapR, lapL = wrist(look, P0, "r"), wrist(look, P0, "l")
    pocket = (wa[0] + 0.07, wa[1] - 0.04)
    peelR = (ch[0] + 0.16, ch[1] - 0.1)
    peelL = (ch[0] + 0.2, ch[1] - 0.07)
    eatR = (ch[0] + 0.14, ch[1] - 0.15)
    mouth = (hd[0] + 0.05, hd[1] - 0.075)
    rt = kf(t, [(147.0, lapR), (149.15, lapR), (149.6, pocket), (149.95, pocket), (150.5, peelR), (154.45, peelR),
                (154.9, mouth), (155.15, mouth), (155.55, eatR), (156.35, eatR), (156.75, mouth), (157.0, mouth),
                (157.4, eatR), (157.65, eatR), (158.0, mouth), (158.25, mouth), (158.7, eatR), (159.3, lapR)])
    lt = kf(t, [(147.0, lapL), (150.2, lapL), (150.6, peelL), (154.3, peelL), (154.8, lapL)])
    k_peel = smooth((t - 150.55) / 0.3) * (1.0 - smooth((t - 154.15) / 0.3))
    ph = (t - 150.6) / (2 * 0.5556) * 2 * math.pi
    lt = (lt[0] + k_peel * 0.018 * math.sin(ph), lt[1] - k_peel * 0.022 * (0.5 - 0.5 * math.cos(ph)))
    hy = kf(t, [(147.0, 0.95), (149.0, 0.95), (149.5, 0.2), (152.3, 0.2), (152.8, 0.95), (153.5, 0.95),
                (154.0, 0.25), (154.4, 0.25), (154.9, 0.95)])
    hp = kf(t, [(147.0, 0.02), (149.0, 0.02), (149.5, 0.32), (152.3, 0.32), (152.8, 0.04), (153.5, 0.04),
                (154.0, 0.3), (154.4, 0.3), (154.9, 0.04)])
    lean = 0.06 + 0.07 * smooth((t - 150.3) / 0.6) * (1.0 - smooth((t - 154.3) / 0.6))
    chew = 0.0
    for tb in (155.1, 156.7, 158.05):
        u = t - tb
        if 0.1 < u < 1.4:
            chew = max(chew, 0.25 * abs(math.sin(u * 7.0)) * (1.0 - u / 1.4))
    P = P0.but(lean=lean, hy=hy, hp=hp, mouth=chew)
    P = P.but(rh=reach(look, P, "r", rt, 0.08), lh=reach(look, P, "l", lt, 0.1))
    P = alive(P, t, seed=18, amt=0.6)
    shell = kf(t, [(150.6, 1.0), (154.3, 0.0)], fn=lambda u: max(0.0, min(1.0, u)))
    left = kf(t, [(154.95, 1.0), (155.1, 0.66), (156.65, 0.66), (156.8, 0.34), (157.95, 0.34), (158.1, 0.0)])
    seen = 149.86 <= t
    return P, shell, left, seen


def him_seated(F, t: float) -> None:
    P, shell, left, seen = his_pose(t)

    def egg_fn(R, J):
        if seen:
            hx, hy = J["handr"]
            egg_held(R, float(hx) + 2.0, float(hy) - 9.0, 17.0, shell, left, seed=3)
    figure(F, X_HIM, FLOOR_Y, H_HIM, P, HIM18, seed=18, props={"hand_r": egg_fn}, shadow=0.25)


def passenger(F, t: float) -> None:
    """A stranger asleep in the next bay, his head against the window frame."""
    look = crowd_look(4, heads=5.0)
    P = sit(look, seat=0.55, feet=0.4, hands="lap").but(yaw=-HALF_PI, lean=0.1, hp=0.34, blink=1.0)
    P = alive(P, t, seed=4, amt=0.5).but(blink=1.0)
    figure(F, 420.0, FLOOR_Y, 320.0, P, look, seed=4, shadow=0.25)


def interior(F, t: float) -> None:
    L = L_IN
    F.light = L
    sway = 1.2 * math.sin(t * 2.1) + 0.6 * math.sin(t * 3.3 + 1.0)
    F.cam = Cam(960.0, 540.0 + sway * 0.6)
    with F.layer(1.0):
        F.blit(carriage(F, L), 0.0, 0.0)
        F.blit(train_seat(F, L, facing=-1, cushion=250.0), 600.0, FLOOR_Y)
        passenger(F, t)
        F.blit(train_table(F, L), 1110.0, 690.0)
        F.blit(train_seat(F, L, facing=-1, cushion=270.0), 1470.0, FLOOR_Y)
        F.blit(train_seat(F, L, facing=1, cushion=270.0), 690.0, FLOOR_Y)
        F.blit(train_seat(F, L, facing=1, cushion=270.0), 1590.0, FLOOR_Y)
        F.blit(floor_things(F, L), 0.0, FLOOR_Y)
        him_seated(F, t)
    with F.screen():
        shafts(F, t)


def draw(F) -> None:
    t = F.t
    land(F, t)
    interior(F, t)
    F.light = L_IN
