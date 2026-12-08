"""What is painted along the scroll, zone by zone, in the order the river reaches it
(bc/STORY.md has the journey). Everything is put on its layer once, when this module is loaded;
the tiles are painted as the camera gets there.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from bc.ink import land, things, town
from bc.ink.brush import (GAMBOGE, GRASS, INDIGO, INK, OCHRE, PAPER, PINK, STONE_GREEN, WHITE, hair,
                          stroke, wash)
from bc.ink.core import clamp, lerp, mix, rnd, smooth
from bc.ink.figure import FOLK, figure, sit
from bc.ink.gait import BEAT0, BEAT_S

from .journey import (BANK, BANK2, BP, CITY, END, FAR, FAR2, HILL, MID, NEAR, SHORE_Y, SKYLINE,
                      WATER, X, abeam)

G = SHORE_Y


def put(layer, x: float, w: float, fn) -> None:
    layer.add(x - w, x + w, fn)


def strip(layer, x0: float, x1: float, fn) -> None:
    """A stretch of something continuous (a range, the shore): fn(c, xa, xb) paints a little past
    both ends and is clipped to exactly x0..x1, so stretches join without a seam or a doubling."""
    def paint(c):
        c.clipRect(skia.Rect.MakeLTRB(x0, -5000.0, x1, 5000.0))
        fn(c, x0 - 90.0, x1 + 90.0)
    layer.add(x0, x1, paint)


# ---------------------------------------------------------------------------------------------
# the mountains behind everything
# ---------------------------------------------------------------------------------------------
def _ranges() -> None:
    far_col = mix(INDIGO, PAPER, 0.3)

    def far_env(x):
        return smooth(clamp((2300.0 - x) / 700.0))
    for i, x0 in enumerate(range(-600, 2200, 700)):
        strip(FAR, x0, min(x0 + 700, 2300), lambda c, xa, xb: land.mountain(c, xa, xb, 604, 370,
                seed=3, col=far_col, a=0.32, wl=900, cun=0.12,
                                                                 edge=0.35, env=far_env))
    mid_col = mix(INDIGO, STONE_GREEN, 0.38)
    gorge_x = MID.x_at(X(96.0), 1700)
    mid_end = MID.x_at(X(128.0), 1500.0)

    def mid_env(x):
        return smooth(clamp((mid_end - x) / 600.0))
    for i, x0 in enumerate(range(-600, int(mid_end), 640)):
        hgt = 250.0 if x0 < gorge_x - 700 else 340.0
        strip(MID, x0, min(x0 + 640, mid_end), lambda c, xa, xb, hgt=hgt: land.mountain(c, xa, xb,
                622, hgt, seed=5, col=mid_col, a=0.5, wl=520,
                                                                         cun=0.6, pines=0.22,
                                                                         env=mid_env))
    # low green hills between the mountains and the shore, while the valley is narrow
    hill_col = mix(GRASS, STONE_GREEN, 0.45)
    hx1 = HILL.x_at(X(86.0), 1900)

    def hill_env(x):
        return smooth(clamp((hx1 - x) / 500.0))
    for x0 in range(-500, int(hx1), 620):
        strip(HILL, x0, min(x0 + 620, hx1), lambda c, xa, xb: land.mountain(c, xa, xb, 634, 120,
                seed=11, col=hill_col, a=0.36, wl=430,
                                                                  sharp=0.12, cun=0.0, edge=0.3,
                                                                  lo=0.2, env=hill_env))


# ---------------------------------------------------------------------------------------------
# the far shore
# ---------------------------------------------------------------------------------------------
def _shore(x0: float, x1: float, seed: int, **kw) -> None:
    x = x0
    i = 0
    while x < x1:
        xb = min(x + 640.0, x1)
        strip(BANK, x, xb, lambda c, xa, xb_: land.shore(c, xa, xb_, G, seed=seed, **kw))
        x = xb
        i += 1


def _village() -> None:
    put(BANK, 300, 130, lambda c: land.willow(c, 300, G + 2, 250, seed=4))
    put(BANK, 430, 100, lambda c: land.bamboo(c, 430, G, 120, seed=11))
    put(BANK, 560, 120, lambda c: land.house(c, 560, G, 150, 96, seed=6))
    put(BANK, 690, 90, lambda c: land.house(c, 690, G - 4, 110, 74, seed=7, door=False))
    put(BANK, 800, 110, lambda c: land.blossom(c, 800, G, 150, seed=5))
    BANK.add(900, 1120, lambda c: land.pier(c, 930, 1090, G + 8, seed=10))
    put(BANK, 160, 80, lambda c: land.stones(c, 160, G + 6, 90, seed=12))
    put(BANK, 1500, 150, lambda c: land.pine(c, 1500, G, 230, seed=8))
    put(BANK, 1680, 120, lambda c: land.leafy(c, 1680, G, 170, seed=9))
    HILL.add(-200, 900, lambda c: land.terraces(c, -100, 760, 628, 64, seed=3))
    HILL.add(1000, 2100, lambda c: land.terraces(c, 1100, 2000, 630, 56, seed=13))


def _scatter(t0: float, t1: float, kinds, every: float, seed: int, skip=()) -> None:
    """Between the things abeam at t0 and at t1, put one of `kinds` about every `every` px.
    kinds: [(weight, w, fn(c, x, seed))]; skip: spans of x to leave empty."""
    x = abeam(BANK, t0)
    x1 = abeam(BANK, t1)
    tot = sum(k[0] for k in kinds)
    i = 0
    while x < x1:
        x += every * (0.55 + 0.9 * rnd(seed, i))
        if x >= x1:
            break
        if not any(a <= x <= b for a, b in skip):
            r = rnd(seed, 1000 + i) * tot
            for wgt, w, fn in kinds:
                r -= wgt
                if r <= 0:
                    put(BANK, x, w, lambda c, x=x, fn=fn, s=seed * 97 + i: fn(c, x, s))
                    break
        i += 1


def _willow(c, x, s):
    land.willow(c, x, G + 2, 190 + 90 * rnd(s, 1), seed=s)


def _blossom(c, x, s):
    land.blossom(c, x, G, 120 + 60 * rnd(s, 1), seed=s)


def _leafy(c, x, s):
    land.leafy(c, x, G, 130 + 70 * rnd(s, 1), seed=s)


def _pine(c, x, s):
    land.pine(c, x, G, 170 + 90 * rnd(s, 1), seed=s)


def _bamboo(c, x, s):
    land.bamboo(c, x, G, 100 + 50 * rnd(s, 1), seed=s)


def _stones(c, x, s):
    land.stones(c, x, G + 6, 60 + 50 * rnd(s, 1), seed=s)


def _reeds(c, x, s):
    land.reeds(c, x, G + 4, 70 + 60 * rnd(s, 1), 60 + 40 * rnd(s, 2), seed=s,
               col=mix(GRASS, INK, 0.45), plume=mix(GRASS, WHITE, 0.5))


def signpost(c, x: float, y: float, h: float = 74.0, seed: int = 0) -> None:
    """A post where paths part, its arms bare."""
    stroke(c, [(x, y + 2), (x + 1.5, y - h)], 4.0, INK, a=0.85, seed=seed, dry=0.4, lift=0.2,
           tip=0.7)
    stroke(c, [(x - 4, y - h * 0.86), (x + 34, y - h * 0.92)], 5.0, INK, a=0.8, seed=seed + 1,
           dry=0.5, lift=0.3, tip=0.3)
    stroke(c, [(x + 4, y - h * 0.68), (x - 30, y - h * 0.63)], 4.6, INK, a=0.75, seed=seed + 2,
           dry=0.5, lift=0.3, tip=0.3)


def footbridge(c, x: float, y: float, w: float = 150.0, rise: float = 26.0, seed: int = 0) -> None:
    """A small arched bridge over a creek that runs into the river."""
    P = [(x - w / 2, y), (x - w / 4, y - rise * 0.8), (x, y - rise), (x + w / 4, y - rise * 0.8),
         (x + w / 2, y)]
    stroke(c, P, 4.4, INK, a=0.85, seed=seed, dry=0.5, press=0.06, lift=0.1, tip=0.7)
    Q = [(x - w * 0.36, y + 8), (x, y - rise * 0.55), (x + w * 0.36, y + 8)]
    stroke(c, Q, 2.6, INK, a=0.6, seed=seed + 1, dry=0.6)
    for i in range(5):
        q = (i + 0.5) / 5
        px = x - w / 2 + w * q
        py = y - rise * math.sin(math.pi * q)
        hair(c, [(px, py), (px, py - 13)], 1.3, INK, 0.7)
    hair(c, [(P[0][0], P[0][1] - 13), (P[1][0], P[1][1] - 13), (P[2][0], P[2][1] - 13),
             (P[3][0], P[3][1] - 13), (P[4][0], P[4][1] - 13)], 1.2,
         INK, 0.7, curve=True)


# places the people of the film act at (bank x), fixed here so that the scenery and the acting agree
SIGN_X = abeam(BANK, 33.24, 1400.0)
SNAG_X = abeam(BANK, 42.27, 1440.0)            # the blossom tree that catches the kite
SNAG_H = 178.0
CREEK_X = abeam(BANK, 63.4, 1380.0)


def _spring() -> None:
    kinds = [(3, 110, _blossom), (3, 130, _willow), (2, 110, _leafy), (1, 90, _bamboo),
             (2, 70, _stones), (1, 120, _pine)]
    _scatter(21.0, 33.0, kinds, 420.0, 21, skip=[(SIGN_X - 160, SIGN_X + 160)])
    put(BANK, SIGN_X, 50, lambda c: signpost(c, SIGN_X, G, seed=3))
    # the blossom grove of the second verse, and the one tree that catches the kite
    _scatter(34.5, 52.0, [(5, 110, _blossom), (1, 130, _willow), (1, 70, _stones)], 300.0, 23,
             skip=[(SNAG_X - 230, SNAG_X + 230)])
    put(BANK, SNAG_X, 140, lambda c: land.blossom(c, SNAG_X, G, SNAG_H, seed=31, full=1.25))
    _scatter(53.0, 71.5, kinds + [(2, 100, _reeds)], 380.0, 25, skip=[(CREEK_X - 220,
            CREEK_X + 220)])
    put(BANK, CREEK_X, 100, lambda c: footbridge(c, CREEK_X, G, seed=5))
    hx = HILL.x_at(X(67.0), 1500)
    HILL.add(hx - 200, hx + 300, lambda c: (land.house(c, hx, 630, 84, 54, seed=41, a=0.6,
                                                       wall=0.35),
                                                       land.house(c, hx + 90, 628, 70, 46, seed=42,
                                                           a=0.6, wall=0.35, door=False),
                                            land.leafy(c, hx - 80, 630, 90, seed=43, a=0.6)))
    for i, tt in enumerate((27.0, 39.0, 57.0)):
        tx = HILL.x_at(X(tt), 1400)
        HILL.add(tx - 500, tx + 500, lambda c, tx=tx, i=i: land.terraces(c, tx - 420, tx + 420, 630,
                60, seed=50 + i))


# ---------------------------------------------------------------------------------------------
# the water, and what passes close to the lens
# ---------------------------------------------------------------------------------------------
def _water() -> None:
    col = mix(INDIGO, INK, 0.4)
    x_end = X(END) + 2600.0
    k = 0
    x = -600.0
    while x < x_end:
        def fn(c, x=x, k=k):
            for i in range(7):
                yy = 700.0 + 350.0 * rnd(k * 13 + 5, i) ** 1.15
                xx = x + 760.0 * rnd(k * 13 + 6, i)
                ln = (100.0 + 300.0 * rnd(k * 13 + 7, i)) * (0.6 + 0.6 * (yy - 700.0) / 350.0)
                stroke(c, [(xx, yy), (xx + ln * 0.3, yy + 5.0 * (rnd(k * 13 + 10, i) - 0.5)),
                           (xx + ln * 0.65, yy + 4.0 * (rnd(k * 13 + 11, i) - 0.5)),
                           (xx + ln, yy + 1)], 1.3 + 2.2 * rnd(k * 13 + 8, i), col,
                           a=0.12 + 0.2 * rnd(k * 13 + 9, i), seed=k * 13 + i,
                       dry=0.85, press=0.25, lift=0.6, tip=0.05)
        WATER.add(x - 20, x + 760 + 420, fn)
        x += 760.0
        k += 1


def near_reeds(c, x: float, w: float, h: float, seed: int) -> None:
    """Grasses at the bottom edge of the picture, close to the lens: dark, a little thick."""
    dark = mix(INK, INDIGO, 0.25)
    n = int(w / 9.0)
    for i in range(n):
        bx = x + (rnd(seed, i) - 0.5) * w
        hh = h * (0.4 + 0.7 * rnd(seed, 100 + i))
        ln = 0.22 + (rnd(seed, 200 + i) - 0.5) * 0.7
        stroke(c, [(bx, 1100.0), (bx + ln * hh * 0.3, 1100.0 - hh * 0.55),
                   (bx + ln * hh, 1100.0 - hh)], 3.2 + 2.0 * rnd(seed, 300 + i), dark,
               a=0.7 + 0.25 * rnd(seed, 400 + i), seed=seed * 7 + i, press=0.05, lift=0.8, tip=0.05,
               soft=0.9)


def _near() -> None:
    dark = mix(INK, INDIGO, 0.25)
    for i, tt in enumerate((31.0, 61.0)):
        nx = NEAR.x_at(X(tt), 1000.0)
        NEAR.add(nx - 300, nx + 300, lambda c, nx=nx, i=i: near_reeds(c, nx, 380 + 120 * rnd(70, i),
                130 + 40 * rnd(71, i), 60 + i))




# ---------------------------------------------------------------------------------------------
# the landing, the path up, the gorge, the headland (second verse to the first chorus)
# ---------------------------------------------------------------------------------------------
# where he stands at the water's edge as the boat passes close
LAND_X = abeam(BANK, 77.77, 930.0)
RISE_X0 = LAND_X + 330.0                       # the foot of the path up
RISE_X1 = abeam(BANK, 102.0, 1000.0)           # the top of the cliffs
TOP_END = abeam(BANK, 123.4, 1180.0)           # where the top begins to fall to the headland
TIP_X = abeam(BANK, 126.9, 1270.0)             # the last rock
TOP_Y = 292.0


def path_y(x: float) -> float:
    """The ground he runs on from the landing to the headland (bank layer)."""
    if x <= RISE_X0:
        return G
    if x < RISE_X1:
        u = (x - RISE_X0) / (RISE_X1 - RISE_X0)
        e = u * u * (3.0 - 2.0 * u)
        return lerp(G, TOP_Y, e) + 10.0 * math.sin(x / 90.0) * math.sin(math.pi * u)
    if x <= TOP_END:
        k = smooth(clamp((x - RISE_X1) / 200.0)) * smooth(clamp((TOP_END - x) / 200.0))
        return TOP_Y + k * (16.0 * math.sin(x / 170.0) + 8.0 * math.sin(x / 61.0))
    if x < TIP_X:
        u = (x - TOP_END) / (TIP_X - TOP_END)
        return lerp(TOP_Y, G - 16.0, u * u * (3.0 - 2.0 * u))
    return G - 16.0


def _gorge() -> None:
    put(BANK, LAND_X - 60.0, 240, lambda c: town.landing(c, LAND_X - 60.0, G + 6, 300.0, seed=7))
    _scatter(72.0, 76.4, [(2, 130, _willow), (2, 110, _leafy), (1, 70, _stones)], 400.0, 27,
             skip=[(LAND_X - 260, LAND_X + 160)])
    put(BANK, LAND_X + 220, 110, lambda c: land.pine(c, LAND_X + 220, G, 200, seed=71))
    x = RISE_X0 + 8.0
    k = 0
    while x < TIP_X + 80.0:
        xb = min(x + 520.0, TIP_X + 80.0)

        def fn(c, xa, xb_, k=k):
            xs = np.arange(xa, xb_ + 9.0, 8.0)
            tops = np.array([path_y(float(q)) + (0.0 if q < TIP_X + 20 else (q - TIP_X - 20) * 0.6)
                             for q in xs])
            fall = None
            for fx_ in (abeam(BANK, 114.0, 1250.0),):
                if xa + 90 < fx_ < xb_ - 90:
                    fall = fx_
            town.cliff(c, xs, tops, G + 22.0, seed=200, fall=fall)
            # grass and small pines along the top, where the path runs
            for i in range(int(math.floor(xa / 46.0)), int(math.ceil(xb_ / 46.0))):
                gx = (i + rnd(210, i)) * 46.0
                if RISE_X0 + 40 < gx < TIP_X - 10:
                    gy = path_y(gx)
                    land.grass(c, gx - 12, gx + 12, gy, 300 + i, per=0.12, hgt=10.0)
                    if rnd(211, i) < 0.1 and gy < G - 120:
                        land.pine(c, gx, gy + 2, 70 + 60 * rnd(212, i), seed=400 + i, a=0.85)
        strip(BANK, x, xb, fn)
        x = xb
        k += 1
    put(BANK, TIP_X + 36, 80, lambda c: land.stones(c, TIP_X + 40, G + 12, 90, seed=77))
    dark = mix(INK, INDIGO, 0.3)
    for i, tt in enumerate((108.5, 114.5, 120.5)):
        nx = NEAR.x_at(X(tt), 300.0 + 700.0 * (i % 2))
        NEAR.add(nx - 300, nx + 300, lambda c, nx=nx, i=i: near_reeds(c, nx, 320, 150, 90 + i))


# ---------------------------------------------------------------------------------------------
# the wide river, the autumn plain, the wall (first chorus to the second lift)
# ---------------------------------------------------------------------------------------------
AUT_X0 = abeam(BANK, 155.5, 2000.0)
WALL_X0 = abeam(BANK, 184.5, 2000.0)
WALL_X1 = abeam(BANK, 199.6, 1700.0)
HARVEST = [abeam(BANK, 167.0 + 3.0 * i, 1280.0 + 50.0 * (i % 2)) for i in range(4)]
SPECK = (FAR.x_at(X(140.0), 610.0), 392.0)       # where the red kite still shows, far behind
BARS = [WATER.x_at(X(tt), 800.0) for tt in (156.42, 158.07, 159.46)]


def _aut_leafy(c, x, s):
    land.leafy(c, x, G, 120 + 70 * rnd(s, 1), seed=s, col=mix(GAMBOGE, OCHRE,
                                                              0.35 + 0.4 * rnd(s, 2)),
                                                              dark=mix(OCHRE, INK, 0.4))


def _bare(c, x, s):
    land.bare(c, x, G, 130 + 70 * rnd(s, 1), seed=s)


def _hay(c, x, s):
    land.haystack(c, x, G + 2, 54 + 26 * rnd(s, 1), seed=s)
    if rnd(s, 2) > 0.4:
        land.haystack(c, x + 60, G + 3, 44 + 20 * rnd(s, 3), seed=s + 1)


def _aut_reeds(c, x, s):
    land.reeds(c, x, G + 4, 90 + 80 * rnd(s, 1), 70 + 40 * rnd(s, 2), seed=s, wind=-0.2)


def _plain() -> None:
    # a far shore across the wide water: a low line, trees as dots, a pagoda
    fx0, fx1 = HILL.x_at(X(137.0), 2000.0), HILL.x_at(X(182.0), 2000.0)
    col = mix(INDIGO, OCHRE, 0.3)

    def taper(q):
        return smooth(clamp((q - fx0) / 500.0)) * smooth(clamp((fx1 - q) / 500.0))

    def far_shore(c, xa, xb_):
        land.mountain(c, xa, xb_, 636.0, 44.0, seed=17, col=col, a=0.4, wl=600, sharp=0.05, cun=0.0,
                      pines=0.5, edge=0.5, lo=0.3, env=taper)
    x = fx0
    while x < fx1:
        xb = min(x + 620.0, fx1)
        strip(HILL, x, xb, far_shore)
        x = xb
    px = HILL.x_at(X(152.0), 1500.0)
    put(HILL, px, 60, lambda c: town.pagoda(c, px, 624.0, 92.0, seed=3))
    for i, bx in enumerate(BARS):
        put(WATER, bx, 150, lambda c, bx=bx, i=i: town.sandbar(c, bx, 752.0 + 8.0 * (i % 2),
                                                               150.0 + 30.0 * i, seed=30 + i))
    # the autumn plain
    _shore(AUT_X0, WALL_X0 + 40.0, 110, tint=mix(OCHRE, GAMBOGE, 0.3))
    _scatter(157.5, 183.0, [(3, 110, _aut_leafy), (2, 120, _bare), (3, 80, _hay),
                            (3, 110, _aut_reeds), (1, 70, _stones)], 300.0, 41,
             skip=[(h - 90, h + 90) for h in HARVEST])
    hx = HILL.x_at(X(170.0), 1500.0)
    HILL.add(hx - 600, hx + 600, lambda c: land.terraces(c, hx - 500, hx + 500, 632, 40, seed=61,
                                                         col=mix(GAMBOGE, OCHRE, 0.4), rows=3))
    # the city's wall
    x = WALL_X0
    while x < WALL_X1:
        xb = min(x + 560.0, WALL_X1)
        strip(BANK, x, xb, lambda c, xa, xb_: town.wall(c, max(xa, WALL_X0), min(xb_, WALL_X1),
                                                        G + 4, 118.0, seed=120))
        x = xb
    for i, tx in enumerate((WALL_X0 + 30.0, (WALL_X0 + WALL_X1) / 2, WALL_X1 - 40.0)):
        lit = []
        put(BANK, tx, 150, lambda c, tx=tx, i=i: town.tower(c, tx, G - 112.0, 150.0, 150.0,
                                                            seed=130 + i, tiers=2 if i != 1 else 1))
        for q in (-0.52, 0.52):
            LIGHTS.append(("bank", tx + q * 150.0, G - 112.0 - 46.0, "lantern", 15.0,
                           188.6 + 2.22 * i + (0.55 if q > 0 else 0.0), 262.0))


# ---------------------------------------------------------------------------------------------
# the water town and the city (second lift to the bridge)
# ---------------------------------------------------------------------------------------------
LIGHTS: list = []                 # (layer, x, y, kind, size, t_on, t_off)
TOWN_X0 = WALL_X1 + 60.0
TOWN_X1 = abeam(BANK, 238.0, 2000.0)
CITY_X1 = abeam(BANK, 261.0, 2400.0)
BR1_X = abeam(BANK, 219.6, 1240.0)       # the friends
BR2_X = abeam(BANK, 229.8, 1240.0)       # the girl with the umbrella
BR3_X = abeam(BANK, 254.6, 1200.0)       # where he stands, in the city
RISE = 78.0
MOORED: list = []                 # boats lying along the city's quay: (x, y) in the bank layer


def t_enter(layer, x: float, sx: float = 1900.0) -> float:
    """The time the layer's x comes into the frame at screen x sx."""
    target = (x - sx) / layer.p
    lo, hi = 0.0, END
    for _ in range(40):
        mid = (lo + hi) / 2
        if X(mid) < target:
            lo = mid
        else:
            hi = mid
    return hi


def _beat_after(t: float, div: float = 1.0) -> float:
    k = math.ceil((t - BEAT0) / (BEAT_S * div))
    return BEAT0 + k * BEAT_S * div


def _town() -> None:
    bridges = (BR1_X, BR2_X, BR3_X)
    x = TOWN_X0
    i = 0
    seg0 = x
    while x < CITY_X1:
        city = x > TOWN_X1 - 200.0
        nb = min((b for b in bridges if b > x), default=None)
        w = 108.0 + 86.0 * rnd(300, i)
        if nb is not None and x + w > nb - 135.0:
            # the quay up to the canal, the bridge over it, and on
            xa, xb = seg0, nb - 118.0
            if xb > xa:
                strip(BANK, xa, xb, lambda c, a_, b_, xa=xa, xb=xb: town.quay(c, max(a_, xa),
                        min(b_, xb), G + 2, seed=140))
            put(BANK, nb, 150, lambda c, nb=nb: town.arch_bridge(c, nb, G + 2, 236.0, RISE,
                    seed=150))
            t_on = _beat_after(max(200.86, t_enter(BANK, nb) + 0.8))
            LIGHTS.append(("bank", nb - 122.0, G - 44.0, "lantern", 13.0, t_on, 262.0))
            LIGHTS.append(("bank", nb + 122.0, G - 44.0, "lantern", 13.0, t_on + BEAT_S, 262.0))
            x = nb + 122.0
            seg0 = nb + 118.0
            i += 1
            continue
        h = (84.0 + 86.0 * rnd(301, i) ** 1.3) * (0.82 if city else 1.0)
        cx = x + w / 2
        gable = rnd(302, i) > 0.62

        def fn(c, cx=cx, w=w, h=h, i=i, gable=gable):
            town.town_house(c, cx, G + 2, w, h, seed=310 + i, gable=gable)
        put(BANK, cx, w / 2 + 30, fn)
        # its lights: computed from the same painter, on a scratch canvas
        wins, lans = town.town_house(_scratch(), cx, G + 2, w, h, seed=310 + i, gable=gable)
        te = t_enter(BANK, cx)
        t_on = _beat_after(max(200.86, te + 0.6) + 0.5 * rnd(303, i), 0.5)
        if rnd(304, i) > 0.3:
            for lx, ly in lans:
                LIGHTS.append(("bank", lx, ly, "lantern", 12.0, t_on, 262.0))
        for j, wn in enumerate(wins):
            if rnd(305, i * 9 + j) > (0.45 if not city else 0.25):
                LIGHTS.append(("bank", wn[0], wn[1], "window", (wn[2], wn[3]),
                               t_on + 0.6 + 2.0 * rnd(306, i * 9 + j),
                               259.3 + 1.6 * rnd(307, i * 9 + j)))
        if not city and rnd(308, i) > 0.72:
            wx = x + w + 30.0
            put(BANK, wx, 120, lambda c, wx=wx, i=i: land.willow(c, wx, G + 2,
                    170 + 50 * rnd(309, i), seed=330 + i, wind=-0.06))
            x += 60.0
        if city:
            # a boat lying at the quay under every house: the same boat, the same lamp
            bx = cx
            MOORED.append((bx, G + 34.0))
            LIGHTS.append(("bank", bx + 0.4 * 120.0, G + 34.0 - 0.3 * 120.0 - 10.0, "lantern", 9.0,
                           _beat_after(max(237.3, t_enter(BANK, bx) + 0.5) + 2.5 * rnd(311, i),
                                       0.5), 259.3 + 1.2 * rnd(312, i)))
        x += w + 3.0 + 9.0 * rnd(313, i)
        i += 1
    strip(BANK, seg0, CITY_X1, lambda c, a_, b_: town.quay(c, max(a_, seg0), min(b_, CITY_X1),
                                                           G + 2, seed=140))
    for bx, by in MOORED:
        def boat_fn(c, bx=bx, by=by):
            things.boat(c, bx, by, 120.0, seed=5, a=0.85)
            figure(c, bx - 4, by - 7, 70.0, sit(FOLK, seat=0.3, feet=0.5, lean=0.28).but(face=1,
                    hp=0.5), FOLK, seed=7)
        put(BANK, bx, 90, boat_fn)
    # the city behind the old roofs: tall blocks, their windows in rows, lit block after block on
    # the bridge's accents, floor by floor; each throws a column of light on the water
    hx = CITY.x_at(X(238.0), 180.0)
    hx1 = CITY.x_at(X(261.0), 2500.0)
    accents = (239.19, 240.02, 240.58, 241.69, 242.24, 242.80, 243.08, 245.30, 246.97, 247.53,
               249.19, 251.41)
    j = 0
    while hx < hx1:
        w = 96.0 + 150.0 * rnd(400, j) ** 1.2
        h = 210.0 + 330.0 * rnd(401, j) ** 0.8
        cols, rows = max(3, int(w / 27.0)), max(6, int(h / 31.0))
        cx = hx + w / 2

        def near_block(c, cx=cx, w=w, h=h, j=j, cols=cols, rows=rows):
            town.block(c, cx, 640.0, w, h, seed=410 + j, cols=cols, rows=rows)
        put(CITY, cx, w / 2 + 10, near_block)
        wins = town.block(_scratch(), cx, 640.0, w, h, seed=410 + j, cols=cols, rows=rows)
        t0 = max(accents[(j * 5) % len(accents)], t_enter(CITY, cx) + 0.4)
        top = min(wn[1] for wn in wins)
        for q, wn in enumerate(wins):
            if rnd(420 + j, q) > 0.42:
                LIGHTS.append(("city", wn[0], wn[1], "window", (wn[2], wn[3]),
                               t0 + 1.4 * (640.0 - wn[1]) / (640.0 - top) + 0.25 * rnd(430 + j, q),
                               259.05 + 1.3 * rnd(440 + j, q)))
        LIGHTS.append(("city", cx, 0.0, "shine", w, t0 + 1.0, 259.3))
        hx += w + 6.0 + 70.0 * rnd(402, j) ** 2
        j += 1
    # and the skyline behind them: paler, taller, a few windows awake
    sx_ = SKYLINE.x_at(X(238.0), 60.0)
    sx1 = SKYLINE.x_at(X(261.0), 2500.0)
    j = 0
    while sx_ < sx1:
        w = 70.0 + 90.0 * rnd(450, j)
        h = 330.0 + 250.0 * rnd(451, j)
        cols, rows = max(3, int(w / 22.0)), max(8, int(h / 26.0))
        cx = sx_ + w / 2
        put(SKYLINE, cx, w / 2 + 10, lambda c, cx=cx, w=w, h=h, j=j, cols=cols,
            rows=rows: town.block(
            c, cx, 640.0, w, h, seed=460 + j, a=0.26, cols=cols, rows=rows, far=True))
        wins = town.block(_scratch(), cx, 640.0, w, h, seed=460 + j, a=0.26, cols=cols, rows=rows,
                          far=True)
        t0 = max(accents[(j * 7 + 3) % len(accents)] + 0.6, t_enter(SKYLINE, cx) + 0.4)
        for q, wn in enumerate(wins):
            if rnd(470 + j, q) > 0.8:
                LIGHTS.append(("skyline", wn[0], wn[1], "window", (wn[2] * 0.8, wn[3] * 0.8),
                               t0 + 3.0 * rnd(480 + j, q), 259.05 + 1.3 * rnd(490 + j, q)))
        sx_ += w + 30.0 + 150.0 * rnd(452, j)
        j += 1


_SCRATCH = skia.Surface(4, 4)


def _scratch() -> skia.Canvas:
    """A canvas that keeps nothing: for asking a painter where it puts its windows."""
    return _SCRATCH.getCanvas()


# ---------------------------------------------------------------------------------------------
# the marsh and the sea (third chorus to the end)
# ---------------------------------------------------------------------------------------------
MARSH_X0 = BANK2.x_at(X(256.0), -400.0)
MARSH_X1 = BANK2.x_at(X(291.0), 1900.0)
HERON_X = BANK2.x_at(X(268.0), 1280.0)


def _marsh() -> None:
    x = MARSH_X0
    k = 0
    while x < MARSH_X1:
        xb = min(x + 600.0, MARSH_X1)
        thin = clamp((x - (MARSH_X1 - 1500.0)) / 1500.0)
        strip(BANK2, x, xb, lambda c, xa, xb_, thin=thin: land.shore(c, xa, xb_, G, seed=160,
                a=0.6 * (1.0 - 0.8 * thin), wash_a=0.1 * (1.0 - thin) ** 2,
                tufts=0.4 * (1.0 - thin), gaps=3.0))
        x = xb
        k += 1
    i = 0
    x = MARSH_X0 + 60.0
    while x < MARSH_X1 - 100.0:
        thin = clamp((x - (MARSH_X1 - 1700.0)) / 1700.0)
        if rnd(170, i) > thin * 0.9 and abs(x - HERON_X) > 110.0:
            put(BANK2, x, 140, lambda c, x=x, i=i: land.reeds(c, x, G + 5, 150 + 110 * rnd(171, i),
                                                              80 + 60 * rnd(172, i), seed=180 + i,
                                                              wind=0.18,
                                                             a=0.8))
        x += 120.0 + 170.0 * rnd(173, i)
        i += 1
    fcol = mix(INDIGO, PAPER, 0.2)
    fx0, fx1 = FAR2.x_at(X(259.0), -300.0), FAR2.x_at(X(259.0), 1250.0)

    def taper(q):
        return smooth(clamp((q - fx0) / 400.0)) * smooth(clamp((fx1 - q) / 500.0))

    def far_hills(c, xa, xb_):
        land.mountain(c, xa, xb_, 618.0, 150.0, seed=23, col=fcol, a=0.3, wl=700, sharp=0.3,
                      cun=0.1, edge=0.4, env=taper)
    x = fx0
    while x < fx1:
        xb = min(x + 640.0, fx1)
        strip(FAR2, x, xb, far_hills)
        x = xb
    dark = mix(INK, INDIGO, 0.3)
    for i, tt in enumerate((262.0, 270.0, 276.0)):
        nx = NEAR.x_at(X(tt), 250.0 + 1300.0 * (i % 2))
        NEAR.add(nx - 320, nx + 320, lambda c, nx=nx, i=i: near_reeds(c, nx, 420, 190, 190 + i))


_ranges()
_shore(-700.0, RISE_X0 + 30.0, 100)
_village()
_spring()
_gorge()
_plain()
_town()
_marsh()
_water()
_near()
