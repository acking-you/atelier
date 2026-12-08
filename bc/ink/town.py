"""bc.ink.town: rock and what people build beside the river: cliffs, a landing, a city's wall, the
white houses and arched bridges of a water town, the tall blocks of a city at night.

Painters that carry lights return where they are (windows, lanterns), so that the film can light
them when the hour comes.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .brush import (GAMBOGE, GRASS, INDIGO, INK, OCHRE, PAPER, STONE_GREEN, WHITE, blur, dab, hair,
                    path_of, stroke, wash)
from .core import clamp, lerp, mix, rnd, sk, vn
from . import land

__all__ = ["cliff", "landing", "wall", "tower", "town_house", "arch_bridge", "quay", "block",
           "pagoda", "sandbar"]


def cliff(c: skia.Canvas, xs, tops, base: float, seed: int, col=None, a: float = 0.7,
          fall=None) -> None:
    """Rock standing out of the water: its top the line (xs, tops), its foot at base, lost in
    mist. A firm line along its top, a few long cracks down its faces, ledges. fall: x of a
    waterfall."""
    col = mix(INDIGO, INK, 0.5) if col is None else col
    xs = np.asarray(xs, dtype=np.float64)
    tops = np.asarray(tops, dtype=np.float64)
    P = np.vstack([np.stack([xs, tops], 1), [[xs[-1], base + 6.0], [xs[0], base + 6.0]]])
    # rock hides what is behind it
    c.drawPath(path_of(P, True), skia.Paint(AntiAlias=True, Color=sk(PAPER, 1.0)))
    wash(c, P, col, a=a, a1=a * 0.3, y0=min(float(tops.min()), base - 340.0), y1=base, soft=1.0,
         grain=0.3, seed=seed, mid=0.5)
    g0, g1 = int(math.floor(xs[0] / 64.0)), int(math.ceil(xs[-1] / 64.0))
    for i in range(g0, g1):
        x = (i + 0.15 + 0.7 * rnd(seed, 100 + i)) * 64.0
        if not xs[0] < x < xs[-1]:
            continue
        top = float(np.interp(x, xs, tops))
        hgt = base - top
        if hgt < 50.0:
            continue
        # a crack: a long thin stroke that wanders down the face and gives out
        ln = hgt * (0.35 + 0.5 * rnd(seed, 300 + i))
        dx = (rnd(seed, 400 + i) - 0.5) * ln * 0.25
        stroke(c, [(x, top + 3.0), (x + dx * 0.2, top + ln * 0.3), (x + dx * 0.9, top + ln * 0.65),
                   (x + dx, top + ln)],
               2.0 + 5.0 * rnd(seed, 500 + i) ** 2, col, a=a * (0.55 + 0.3 * rnd(seed, 600 + i)),
               seed=seed * 17 + i, dry=0.6, press=0.05, lift=0.7, tip=0.05, soft=0.5, pool=0.0)
        # the face beside it a tone darker, as if turned from the light
        if rnd(seed, 700 + i) < 0.5:
            wd = 30.0 + 50.0 * rnd(seed, 800 + i)
            Q = [(x, top + 2), (x + wd, float(np.interp(x + wd, xs, tops)) + 2),
                 (x + wd * 0.8 + dx, top + ln * 0.9), (x + dx, top + ln)]
            wash(c, Q, col, a=a * 0.3, a1=0.0, soft=4.0, grain=0.3, seed=seed + i)
        if rnd(seed, 900 + i) < 0.3:
            ly = top + hgt * (0.3 + 0.4 * rnd(seed, 1000 + i))
            stroke(c, [(x - 30, ly), (x, ly + 2), (x + 36, ly - 1)], 2.4, col, a=a * 0.7,
                   seed=seed + i, dry=0.7)
    stroke(c, np.stack([xs, tops], 1), 3.2, mix(col, INK, 0.5), a=min(0.95, a * 1.25),
           seed=seed + 1, dry=0.4, press=0.02, lift=0.04, tip=0.7, curve=False)
    if fall is not None:
        top = float(np.interp(fall, xs, tops))
        w = 7.0
        F_ = [(fall - w * 0.5, top + 6), (fall + w * 0.5, top + 6), (fall + w * 1.3, base),
              (fall - w * 1.3, base)]
        c.drawPath(path_of(F_, True), skia.Paint(AntiAlias=True, Color=sk(PAPER, 0.85),
                                                 MaskFilter=blur(2.2)))
        for k in range(3):
            q = (k + 0.5) / 3 - 0.5
            hair(c, [(fall + q * w * 0.5, top + 12), (fall + q * w * 1.6, base - 14)], 0.8, col,
                 0.25)
        c.drawOval(skia.Rect.MakeLTRB(fall - 46, base - 20, fall + 46, base + 10),
                   skia.Paint(AntiAlias=True, Color=sk(PAPER, 0.75), MaskFilter=blur(8.0)))


def landing(c: skia.Canvas, x: float, y: float, w: float = 300.0, seed: int = 0) -> None:
    """A ferry landing: stone laid along the shore, steps to the water, mooring posts, a board on
    a pole, a roofed shed to wait under."""
    col = mix(INDIGO, INK, 0.5)
    wash(c, [(x - w / 2, y - 7), (x + w / 2, y - 7), (x + w / 2 + 8, y + 16),
             (x - w / 2 - 8, y + 16)], col, a=0.4, a1=0.25, soft=0.8, grain=0.5,
         seed=seed)
    stroke(c, [(x - w / 2 - 4, y - 7), (x, y - 8), (x + w / 2 + 4, y - 7)], 3.6, INK, a=0.85,
           seed=seed, dry=0.5, press=0.05, lift=0.1, tip=0.6)
    for i in range(int(w / 34.0)):
        px = x - w / 2 + 20 + i * 34.0
        hair(c, [(px, y - 5), (px + 1, y + 13)], 1.0, INK, 0.4)
    for k in range(3):
        stroke(c, [(x + w * 0.22 - k * 2, y + 16 + k * 7), (x + w * 0.46 + k * 4, y + 16 + k * 7)],
               2.6, INK, a=0.6, seed=seed + k, dry=0.6)
    for px in (x - w * 0.32, x + w * 0.1):
        stroke(c, [(px, y - 6), (px, y - 30)], 4.4, INK, a=0.85, seed=seed + 5, dry=0.3)
    sx_ = x - w * 0.12
    stroke(c, [(sx_, y - 6), (sx_ + 1, y - 92)], 3.4, INK, a=0.85, seed=seed + 6, dry=0.4)
    wash(c, [(sx_ - 22, y - 94), (sx_ + 24, y - 96), (sx_ + 24, y - 68), (sx_ - 22, y - 66)], OCHRE,
         a=0.55, soft=0.6, grain=0.3, seed=seed + 7)
    for k in range(3):
        hair(c, [(sx_ - 14, y - 88 + k * 7), (sx_ + 16 - 6 * rnd(seed, k), y - 88 + k * 7)], 1.3,
             INK, 0.5)
    hx = x - w * 0.36
    land.house(c, hx, y - 6, 96, 78, seed=seed + 9, wall=0.0, door=False)


def wall(c: skia.Canvas, x0: float, x1: float, y: float, h: float, seed: int,
         a: float = 0.7) -> None:
    """A city's wall along the shore: a long grey wash, courses of brick hinted, its top notched."""
    col = mix(INDIGO, INK, 0.55)
    c.drawRect(skia.Rect.MakeLTRB(x0, y - h, x1, y + 4), skia.Paint(Color=sk(PAPER, 1.0)))
    wash(c, [(x0, y - h), (x1, y - h), (x1, y + 4), (x0, y + 4)], col, a=a * 0.62, a1=a * 0.42,
         soft=0.8, grain=0.9, seed=seed)
    k0, k1 = int(math.floor(x0 / 26.0)), int(math.ceil(x1 / 26.0))
    for k in range(k0, k1):
        if k % 2 == 0:
            xa = k * 26.0
            c.drawRect(skia.Rect.MakeLTRB(max(x0, xa), y - h - 12, min(x1, xa + 26), y - h + 1),
                       skia.Paint(AntiAlias=True, Color=sk(col, a * 0.66)))
    stroke(c, [(x0, y - h + 1), ((x0 + x1) / 2, y - h + 2), (x1, y - h + 1)], 2.4, INK, a=a * 0.7,
           seed=seed, dry=0.6, press=0.03, lift=0.1, tip=0.6)
    g0, g1 = int(math.floor(x0 / 46.0)), int(math.ceil(x1 / 46.0))
    for i in range(g0, g1):
        for row in range(1, 5):
            if rnd(seed, i * 7 + row) < 0.6:
                continue
            xx = i * 46.0 + 46.0 * rnd(seed, 500 + i * 7 + row)
            yy = y - h + h * row / 5.0
            hair(c, [(xx, yy), (xx + 20 + 24 * rnd(seed, 900 + i * 7 + row), yy + 1)], 1.0, INK,
                 a * 0.3)
    stroke(c, [(x0, y + 3), ((x0 + x1) / 2, y + 4), (x1, y + 3)], 3.0, INK, a=a * 0.8,
           seed=seed + 1, dry=0.6, press=0.03, lift=0.1, tip=0.6)


def tower(c: skia.Canvas, x: float, y: float, w: float, h: float, seed: int = 0, a: float = 0.8,
          tiers: int = 2) -> list:
    """A gate tower on the wall: timber storeys under sweeping roofs. Returns its lantern points."""
    col = mix(INDIGO, INK, 0.55)
    lights = []
    yy = y
    ww = w
    for k in range(tiers):
        hh = h / tiers * (1.0 - 0.12 * k)
        wash(c, [(x - ww * 0.4, yy - hh * 0.62), (x + ww * 0.4, yy - hh * 0.62), (x + ww * 0.4, yy),
                 (x - ww * 0.4, yy)], col, a=a * 0.6, soft=0.7,
             grain=0.5, seed=seed + k)
        for q in (-0.3, -0.1, 0.1, 0.3):
            hair(c, [(x + q * ww, yy - hh * 0.6), (x + q * ww, yy)], 1.6, INK, a * 0.6)
        ry = yy - hh * 0.62
        R = [(x - ww * 0.62, ry + 6), (x - ww * 0.3, ry - hh * 0.3), (x + ww * 0.3, ry - hh * 0.3),
             (x + ww * 0.62, ry + 6)]
        wash(c, R, INK, a=a * 0.75, a1=a * 0.62, soft=0.7, grain=0.4, seed=seed + 3 + k)
        stroke(c, [(x - ww * 0.7, ry + 2), (x - ww * 0.4, ry + 7), (x + ww * 0.4, ry + 7),
                   (x + ww * 0.7, ry + 2)], 3.6, INK, a=a, seed=seed + 5 + k,
               dry=0.4, press=0.1, lift=0.15, tip=0.4)
        lights += [(x - ww * 0.52, ry + 10), (x + ww * 0.52, ry + 10)]
        yy = ry - hh * 0.3
        ww *= 0.74
    return lights


def town_house(c: skia.Canvas, x: float, y: float, w: float, h: float, seed: int = 0,
               a: float = 0.9, gable: bool = False) -> tuple:
    """A house of the water town: a white wall, a dark tiled roof, small dark windows, a door.
    Returns (windows, lantern points) for lighting: windows as (x, y, w, h)."""
    l, r = x - w / 2, x + w / 2
    top = y - h
    wash(c, [(l, top), (r, top), (r, y), (l, y)], WHITE, a=0.92 * a, a1=0.86 * a, soft=0.6,
         grain=0.25, seed=seed)
    # rain marks down the wall, the damp at its foot
    for i in range(int(w / 22.0)):
        xx = l + w * rnd(seed, 10 + i)
        hair(c, [(xx, top + 4), (xx + 1.5 * (rnd(seed, 30 + i) - 0.5),
                                 top + h * (0.2 + 0.4 * rnd(seed, 50 + i)))], 1.2,
                                 mix(INDIGO, INK, 0.4),
             0.14 * a)
    wash(c, [(l, y - h * 0.16), (r, y - h * 0.16), (r, y), (l, y)], mix(INDIGO, INK, 0.4), a=0.0,
         a1=0.22 * a, soft=1.5, grain=0.3, seed=seed + 1)
    for sx_ in (l, r):
        hair(c, [(sx_, top + 2), (sx_, y)], 1.2, INK, 0.45 * a)
    # the roof: one dark stroke with its eaves turned up, a second line for the ridge
    if gable:
        steps = 3
        for k in range(steps):
            q = k / steps
            xa, xb = l - 4 + w * 0.5 * q, r + 4 - w * 0.5 * q
            yy = top - 12.0 * k
            stroke(c, [(xa, yy + 2), ((xa + xb) / 2, yy - 2), (xb, yy + 2)], 5.0, INK, a=a,
                   seed=seed + 60 + k, dry=0.4, press=0.1, lift=0.15, tip=0.5)
            if k:
                wash(c, [(xa + 3, yy), (xb - 3, yy), (xb + w * 0.08, yy + 12),
                         (xa - w * 0.08, yy + 12)], WHITE, a=0.9 * a, soft=0.5, grain=0.0)
    else:
        R = [(l - 9, top + 3), (l + w * 0.08, top - h * 0.2 - 8), (r - w * 0.08, top - h * 0.2 - 8),
             (r + 9, top + 3)]
        wash(c, R, INK, a=0.74 * a, a1=0.6 * a, soft=0.7, grain=0.4, seed=seed + 3)
        stroke(c, [(l + w * 0.06, top - h * 0.2 - 7), (x, top - h * 0.2 - 10),
                   (r - w * 0.06, top - h * 0.2 - 7)], 3.8, INK, a=a, seed=seed + 4,
               dry=0.35, press=0.1, lift=0.15, tip=0.6)
    stroke(c, [(l - 13, top + 1), (l - 4, top + 5), (x, top + 4), (r + 4, top + 5),
               (r + 13, top + 1)], 3.4, INK, a=a, seed=seed + 5, dry=0.5,
           press=0.08, lift=0.15, tip=0.4)
    wins = []
    wood = mix(OCHRE, INK, 0.62)
    storeys = max(1, int(h / 70.0))
    cols_ = max(1, int(w / 58.0))
    for s in range(storeys):
        for k in range(cols_):
            if storeys == 1 and k == 0:
                continue
            wx = l + w * (k + 0.5) / cols_
            wy = y - h * (s + 0.62) / storeys - (8 if s else 0)
            ww, wh = 15.0, 19.0
            c.drawRect(skia.Rect.MakeXYWH(wx - ww / 2, wy - wh / 2, ww, wh),
                       skia.Paint(AntiAlias=True, Color=sk(wood, 0.8 * a)))
            wins.append((wx - ww / 2 + 2, wy - wh / 2 + 2, ww - 4, wh - 4))
    dx = l + w * (0.5 / cols_)
    c.drawRect(skia.Rect.MakeLTRB(dx - 9, y - 36, dx + 9, y), skia.Paint(AntiAlias=True,
            Color=sk(wood, 0.85 * a)))
    return wins, [(dx + 16, y - 50)]


def quay(c: skia.Canvas, x0: float, x1: float, y: float, seed: int, a: float = 0.8,
         drop: float = 20.0) -> None:
    """The stone edge of a canal: its lip a firm line, blocks under it, the water's stain."""
    col = mix(INDIGO, INK, 0.5)
    wash(c, [(x0, y), (x1, y), (x1, y + drop), (x0, y + drop)], col, a=0.42 * a, a1=0.3 * a,
         soft=0.6, grain=0.6, seed=seed)
    stroke(c, [(x0, y), ((x0 + x1) / 2, y + 0.6), (x1, y)], 3.2, INK, a=a, seed=seed, dry=0.5,
           press=0.03, lift=0.08, tip=0.7)
    g0, g1 = int(math.floor(x0 / 44.0)), int(math.ceil(x1 / 44.0))
    for i in range(g0, g1):
        xx = i * 44.0 + 12.0 * rnd(seed, i)
        if x0 < xx < x1:
            hair(c, [(xx, y + 2), (xx, y + drop * (0.5 + 0.5 * rnd(seed, 100 + i)))], 1.0, INK,
                 0.35 * a)
    stroke(c, [(x0, y + drop), ((x0 + x1) / 2, y + drop + 1), (x1, y + drop)], 2.0, INK, a=a * 0.5,
           seed=seed + 1, dry=0.75, press=0.03, lift=0.1, tip=0.6)


def arch_bridge(c: skia.Canvas, x: float, y: float, w: float = 230.0, rise: float = 78.0,
                seed: int = 0, a: float = 0.85) -> tuple:
    """A stone bridge of one arch seen from the side, over a canal that opens into the river.
    Returns (the deck's (x, y) points for people to stand on, its lantern points)."""
    col = mix(INDIGO, INK, 0.5)
    n = 24
    deck = [(x - w / 2 + w * i / n,
             y - rise * math.sin(math.pi * i / n) ** 0.9) for i in range(n + 1)]
    ar = w * 0.3
    arch = [(x + ar * math.cos(math.pi * i / 16.0),
             y + 22 - (rise * 0.82 + 22) * math.sin(math.pi * i / 16.0)) for i in range(17)]
    body = deck + arch
    wash(c, body, col, a=0.5 * a, a1=0.36 * a, soft=0.8, grain=0.7, seed=seed)
    stroke(c, deck, 3.6, INK, a=a, seed=seed, dry=0.45, press=0.05, lift=0.1, tip=0.6, curve=False)
    stroke(c, arch[::-1], 3.0, INK, a=a * 0.9, seed=seed + 1, dry=0.5, press=0.08, lift=0.12,
           tip=0.6, curve=False)
    for i in range(1, 9):                                    # the arch's stones
        q = math.pi * i / 9.0
        px, py = x + ar * math.cos(q), y + 22 - (rise * 0.82 + 22) * math.sin(q)
        hair(c, [(px, py), (px + 9 * math.cos(q), py - 9 * math.sin(q))], 1.0, INK, 0.4 * a)
    rail = [(px, py - 15) for px, py in deck[2:-2]]
    hair(c, rail, 1.3, INK, 0.7 * a, curve=True)
    for px, py in deck[3:-2:3]:
        hair(c, [(px, py), (px, py - 15)], 1.3, INK, 0.7 * a)
    return deck, [(x, y - rise - 30.0)]


def block(c: skia.Canvas, x: float, y: float, w: float, h: float, seed: int = 0, a: float = 0.5,
          cols: int = 6, rows: int = 12, far: bool = False) -> list:
    """A tall block of the city behind the old roofs, standing on y, w wide and h tall: a slab
    with a tank on its roof, a tower stepped back near its top, or a slender one with a crown and
    a mast, by its seed; its windows squares, ribbons or tall slits. far: a paler one of the
    skyline behind, without panes. Returns the windows (x, y, w, h)."""
    col = mix(INDIGO, INK, 0.35)
    kind = int(rnd(seed, 1) * 3) % 3
    l, r_ = x - w / 2, x + w / 2
    # (left, top, right, bottom), from the ground up
    boxes = [(l, y - h, r_, y)]
    # small things on the roof: boxes without windows
    extras = []
    if kind == 1:
        hs = h * (0.6 + 0.16 * rnd(seed, 2))
        inset = w * (0.16 + 0.12 * rnd(seed, 3))
        sl, sr = ((1.0, 1.0), (1.8, 0.0), (0.0, 1.8))[int(rnd(seed, 4) * 3) % 3]
        boxes = [(l, y - hs, r_, y), (l + inset * sl, y - h, r_ - inset * sr, y - hs)]
    elif kind == 2:
        cw_ = w * (0.36 + 0.2 * rnd(seed, 2))
        cx_ = l + (w - cw_) * rnd(seed, 3)
        ch_ = 16.0 + 20.0 * rnd(seed, 4)
        extras.append((cx_, y - h - ch_, cx_ + cw_, y - h))
        if not far:
            mx_ = cx_ + cw_ * (0.3 + 0.4 * rnd(seed, 5))
            hair(c, [(mx_, y - h - ch_), (mx_ + 0.6, y - h - ch_ - 26.0 - 30.0 * rnd(seed, 6))],
                 1.0, col, a * 0.8)
    else:
        tw_ = 15.0 + 12.0 * rnd(seed, 2)
        tx_ = l + 8.0 + (w - tw_ - 16.0) * rnd(seed, 3)
        extras.append((tx_, y - h - 9.0 - 6.0 * rnd(seed, 4), tx_ + tw_, y - h))
    for bl, bt, br, bb in boxes + extras:
        c.drawRect(skia.Rect.MakeLTRB(bl, bt, br, bb), skia.Paint(Color=sk(PAPER, 1.0)))
        wash(c, [(bl, bt), (br, bt), (br, bb), (bl, bb)], col, a=a, a1=a * 0.5, y0=y - h, y1=y,
             soft=1.0, grain=0.4, seed=seed,
             edge=[(bl, bb), (bl, bt), (br, bt), (br, bb)], edge_a=a * 0.5, edge_w=1.4)
    style = int(rnd(seed, 7) * 3) % 3                         # 0 squares, 1 ribbons, 2 tall slits
    wins = []
    cw, rh = w / cols, (h - 14.0) / rows
    for bl, bt, br, bb in boxes:
        nr = max(1, int(round((bb - bt - 10.0) / rh)))
        nc = max(1, int(round((br - bl) / cw)))
        if style == 1:
            nc = max(1, nc // 2)
        bw, bh = (br - bl) / nc, (bb - bt - 10.0) / nr
        ww, wh = ((0.52, 0.56), (0.76, 0.42), (0.36, 0.74))[style]
        for r_i in range(nr):
            # a floor line now and then gives the height its measure
            if not far and r_i and r_i % 4 == 0:
                hair(c, [(bl + 3.0, bt + 7.0 + bh * r_i), (br - 3.0, bt + 7.0 + bh * r_i + 0.6)],
                     0.8, col, a * 0.22)
            for k in range(nc):
                wx, wy = bl + bw * (k + 0.5 - ww / 2), bt + 9.0 + bh * (r_i + 0.5 - wh / 2)
                if not far:
                    c.drawRect(skia.Rect.MakeXYWH(wx, wy, bw * ww, bh * wh),
                               skia.Paint(AntiAlias=True, Color=sk(mix(col, INK, 0.5),
                                   0.3 * a + 0.1)))
                wins.append((wx, wy, bw * ww, bh * wh))
    return wins


def pagoda(c: skia.Canvas, x: float, y: float, h: float, seed: int = 0, a: float = 0.6,
           tiers: int = 5) -> None:
    """A pagoda far off: a few roofs one above another."""
    col = mix(INDIGO, INK, 0.5)
    for k in range(tiers):
        q = k / tiers
        yy = y - h * q
        ww = h * 0.24 * (1.0 - 0.6 * q)
        stroke(c, [(x - ww, yy + 1), (x, yy - 2), (x + ww, yy + 1)], max(1.6, h * 0.03), col, a=a,
               seed=seed + k, press=0.2, lift=0.2, tip=0.3)
        hair(c, [(x - ww * 0.5, yy), (x - ww * 0.42, yy - h / tiers)], 1.0, col, a * 0.7)
        hair(c, [(x + ww * 0.5, yy), (x + ww * 0.42, yy - h / tiers)], 1.0, col, a * 0.7)
    hair(c, [(x, y - h), (x, y - h * 1.14)], 1.3, col, a)


def sandbar(c: skia.Canvas, x: float, y: float, w: float, seed: int = 0, a: float = 0.7,
            autumn: bool = True) -> None:
    """A bar of sand in the river with reeds on it."""
    wash(c, [(x - w / 2, y), (x - w * 0.2, y - 5), (x + w * 0.25, y - 6), (x + w / 2, y),
             (x + w * 0.3, y + 7), (x - w * 0.3, y + 7)],
         mix(OCHRE, INK, 0.3), a=0.3 * a, a1=0.12 * a, soft=1.5, grain=0.4, seed=seed)
    stroke(c, [(x - w * 0.46, y + 1), (x, y - 2), (x + w * 0.46, y + 1)], 2.6, INK, a=a * 0.8,
           seed=seed, dry=0.7, press=0.1, lift=0.3)
    land.reeds(c, x, y, w * 0.8, 64 + 30 * rnd(seed, 3), seed=seed + 1, a=a, wind=-0.2,
               col=mix(OCHRE, INK, 0.5) if autumn else mix(GRASS, INK, 0.45),
               plume=mix(OCHRE, WHITE, 0.55) if autumn else mix(GRASS, WHITE, 0.5))
