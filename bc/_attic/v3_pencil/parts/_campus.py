"""Sets of the university (part 3) and the city's edge: the gate, the ginkgo avenue and its
falling leaves, the skyline, the lake at night, the job fair's booths, the subway entrance."""
from __future__ import annotations

import math

import numpy as np

from bc.book import world as w
from bc.book.core import A, BAND_BOT, BAND_TOP, TAU, W, clamp, ellipse, hexc, lerp, mix, rnd, rrect_pts, shade
from bc.book.pencil import dot, fill, glow, line, loop, shadow, wash

GOLD = hexc("#E9B93C")
GOLD_DARK = hexc("#C9922E")
PAVE = hexc("#D9D0C0")


def leaf_shape(x: float, y: float, s: float, ang: float, open_: float = 1.0) -> np.ndarray:
    """A ginkgo leaf: a small fan on a stem, s across, turned by ang."""
    g = np.linspace(-0.75 * open_, 0.75 * open_, 9)
    P = [(0.0, 0.0)] + [(math.sin(q) * s * 0.55, -math.cos(q) * s * 0.55 - s * 0.35) for q in g]
    P = np.array(P)
    c, sn = math.cos(ang), math.sin(ang)
    return P @ np.array([[c, sn], [-sn, c]]) + (x, y)


def leaves(F, t: float, n: int = 60, seed: int = 0, x0: float = -60.0, x1: float = W + 60.0,
           y0: float = BAND_TOP - 40.0, y1: float = BAND_BOT + 40.0, gusts=(), col=GOLD, a: float = 1.0,
           size: float = 14.0, wind: float = 40.0) -> None:
    """Ginkgo leaves falling through the picture (screen units), each on its own slow cycle,
    swaying as it falls; on each gust time a few more let go together and the wind pushes them."""
    with F.screen():
        for i in range(n):
            per = 5.0 + 4.0 * rnd(seed + i, 1)
            u = ((t / per) + rnd(seed + i, 2)) % 1.0
            x = x0 + (x1 - x0) * rnd(seed + i, 3) + wind * u * per * 0.3 + 30.0 * math.sin(t * 1.3 + i)
            y = y0 + (y1 - y0) * u
            ang = 0.9 * math.sin(t * (1.1 + rnd(i, 4)) + i * 2.0)
            s = size * (0.7 + 0.6 * rnd(seed + i, 5))
            fill(F, leaf_shape(x, y, s, ang, 0.7 + 0.3 * abs(math.cos(t * 2 + i))),
                 mix(col, GOLD_DARK, rnd(seed + i, 6) * 0.6), a * 0.95)
        for gi, tg in enumerate(gusts):
            u = t - tg
            if u < 0.0 or u > 3.5:
                continue
            for i in range(14):
                sd = seed * 7 + gi * 31 + i
                x = x0 + (x1 - x0) * rnd(sd, 7) + 160.0 * u + 40.0 * math.sin(u * 3 + i)
                y = y0 + 40.0 + 120.0 * u + 60.0 * u * u * rnd(sd, 8)
                ang = u * (3.0 + 2.0 * rnd(sd, 9)) + i
                fill(F, leaf_shape(x, y, size * (0.8 + 0.5 * rnd(sd, 10)), ang), mix(col, GOLD_DARK, rnd(sd, 11) * 0.5),
                     a * clamp(3.5 - u))


def leaf_carpet(F, y0: float, y1: float, seed: int = 0, n: int = 140, a: float = 0.9) -> None:
    """Fallen leaves lying on the ground between y0 and y1 of the current layer (fixed in it)."""
    l, t, r, b = F.view(40)
    span = 2400.0
    k0 = math.floor(l / span)
    for k in range(k0, int(r // span) + 1):
        for i in range(n):
            sd = seed + k * 1009 + i
            x = k * span + span * rnd(sd, 1)
            if x < l or x > r:
                continue
            y = y0 + (y1 - y0) * rnd(sd, 2)
            s = 9.0 + 6.0 * rnd(sd, 3)
            P = leaf_shape(x, y, s, rnd(sd, 4) * TAU)
            P[:, 1] = y + (P[:, 1] - y) * 0.45
            fill(F, P, mix(GOLD, GOLD_DARK, rnd(sd, 5) * 0.7), a)


def skyline(F, y: float, seed: int = 0, lit: float = 0.0, n: int = 16, x0: float = -200.0, x1: float = 2200.0,
            col="#A7AFBA", hmax: float = 420.0, figures: float = 0.0) -> None:
    """A row of city towers standing on y."""
    x = x0
    i = 0
    while x < x1:
        wd = 120.0 + 120.0 * rnd(seed + i, 1)
        hh = hmax * (0.35 + 0.65 * rnd(seed + i, 2))
        cc = shade(hexc(col), 0.05 * (rnd(seed + i, 3) - 0.5))
        w.tower(F, x + wd / 2, y, wd, hh, col=cc, lit=lit, seed=seed + i, figures=figures, line_a=0.4)
        x += wd + 20.0 * rnd(seed + i, 4)
        i += 1


def uni_gate(F, x: float, y: float, wd: float, h: float, seed: int = 0, a: float = 1.0) -> None:
    """The university's gate: two broad pillars, the lintel and its board of pale blocks."""
    pw = wd * 0.14
    for side in (-1.0, 1.0):
        cx = x + side * (wd / 2 - pw / 2)
        P = A((cx - pw / 2, y), (cx - pw / 2, y - h), (cx + pw / 2, y - h), (cx + pw / 2, y))
        wash(F, P, hexc("#E6DFD2"), a, seed=seed + int(side), edge=0.2, grad=0.08)
        loop(F, P, 2.0, a=0.8 * a, seed=seed + int(side) + 3)
    L = A((x - wd / 2 - 20, y - h), (x - wd / 2 - 20, y - h - h * 0.22), (x + wd / 2 + 20, y - h - h * 0.22),
          (x + wd / 2 + 20, y - h))
    wash(F, L, hexc("#D8D0C2"), a, seed=seed + 5, edge=0.2, grad=0.08)
    loop(F, L, 2.0, a=0.8 * a, seed=seed + 5)
    for k in range(5):
        bx = x - wd * 0.3 + k * wd * 0.15
        B = A((bx - wd * 0.05, y - h - h * 0.05), (bx + wd * 0.05, y - h - h * 0.05), (bx + wd * 0.05, y - h - h * 0.17),
              (bx - wd * 0.05, y - h - h * 0.17))
        wash(F, B, hexc("#B8483E"), a, seed=seed + 10 + k, edge=0.1)


def bench(F, x: float, y: float, wd: float, h: float, seed: int = 0, a: float = 1.0, col="#8A6A50") -> float:
    """A park bench side on (its foot centred at (x, y)); returns the seat's top y."""
    top = y - h * 0.45
    col = hexc(col)
    for k in range(2):
        yy = top + k * 10.0
        line(F, A((x - wd / 2, yy), (x + wd / 2, yy)), 9.0, shade(col, 0.05 * k), a, seed=seed + k, wob=0.2,
             twice=0)
    for k in range(2):
        yy = y - h * (0.72 + 0.18 * k)
        line(F, A((x - wd / 2, yy), (x + wd / 2, yy)), 8.0, col, a, seed=seed + 4 + k, wob=0.2, twice=0)
    for lx in (x - wd * 0.42, x + wd * 0.42):
        line(F, A((lx, y), (lx, top)), 5.0, hexc("#3E3A3A"), a, seed=seed + 8, wob=0.1, twice=0)
        line(F, A((lx, top), (lx, y - h * 0.95)), 4.0, hexc("#3E3A3A"), a, seed=seed + 9, wob=0.1, twice=0)
    return top


def water(F, y0: float, y1: float, col, seed: int = 0, a: float = 1.0, ripples: int = 26,
          body: bool = True) -> None:
    """Still water from y0 down to y1 (current layer), with a few drawn ripples.

    body=False draws the ripples alone, to lay them over a reflection.
    """
    l, t, r, b = F.view(60)
    if body:
        wash(F, A((l, y0), (r, y0), (r, y1), (l, y1)), col, a, seed=seed, edge=0.0, grad=0.08, light=(0, -1), inset=0,
             tex=0.5)
    for i in range(ripples):
        x = l + (r - l) * rnd(seed + i, 1)
        yy = y0 + 20.0 + (y1 - y0 - 20.0) * rnd(seed + i, 2) ** 0.8
        L = 30.0 + 80.0 * rnd(seed + i, 3)
        x += 10.0 * math.sin(F.t * 0.8 + i)
        line(F, A((x - L / 2, yy), (x + L / 2, yy)), 1.2, mix(col, hexc("#FFFFFF"), 0.35), 0.5 * a, seed=seed + i,
             wob=0.3, twice=0)


def booth(F, x: float, y: float, wd: float, h: float, col, seed: int = 0, a: float = 1.0) -> None:
    """A job fair booth: a back board with a coloured banner of pale blocks, a table in front."""
    col = hexc(col) if isinstance(col, str) else col
    B = A((x - wd / 2, y), (x - wd / 2, y - h), (x + wd / 2, y - h), (x + wd / 2, y))
    wash(F, B, hexc("#E8E4DC"), a, seed=seed, edge=0.15)
    loop(F, B, 1.6, a=0.7 * a, seed=seed)
    bn = A((x - wd / 2, y - h), (x + wd / 2, y - h), (x + wd / 2, y - h * 0.78), (x - wd / 2, y - h * 0.78))
    wash(F, bn, col, a, seed=seed + 1, edge=0.15)
    for k in range(3):
        bx = x - wd * 0.3 + k * wd * 0.22
        wash(F, A((bx, y - h * 0.95), (bx + wd * 0.16, y - h * 0.95), (bx + wd * 0.16, y - h * 0.83), (bx, y - h * 0.83)),
             hexc("#F6F0E2"), a * 0.9, seed=seed + 2 + k, edge=0.05)
    T = A((x - wd * 0.45, y - h * 0.32), (x + wd * 0.45, y - h * 0.32), (x + wd * 0.45, y), (x - wd * 0.45, y))
    wash(F, T, shade(col, -0.25), a, seed=seed + 6, edge=0.15)
    loop(F, T, 1.4, a=0.7 * a, seed=seed + 6)


def subway_entrance(F, x: float, y: float, wd: float = 420.0, seed: int = 0, a: float = 1.0) -> tuple:
    """A subway entrance seen side on: the glass canopy on its posts over the stair going down from
    x (its top step) to the right. Returns (x of the top step, the slope of the stair)."""
    h = 330.0
    l, r = x - 40.0, x + wd
    can = A((l - 30, y - h), (r + 30, y - h - 12), (r + 30, y - h + 18), (l - 30, y - h + 26))
    wash(F, can, hexc("#7D8C98"), a, seed=seed, edge=0.2)
    loop(F, can, 1.8, a=0.85 * a, seed=seed)
    gl = A((l, y - h + 24), (r, y - h + 18), (r, y - 40), (l, y - 40))
    wash(F, gl, hexc("#BFD0DA"), 0.35 * a, seed=seed + 1, edge=0.0, tex=0.0)
    for px in (l, r):
        line(F, A((px, y), (px, y - h + 20)), 4.0, hexc("#5E6670"), a, seed=seed + 2, wob=0.1)
    # the green sign on the canopy: a ring and a bar (no letters)
    sx = (l + r) / 2
    wash(F, ellipse(sx, y - h - 40, 26, 26, 22), hexc("#3E8E6A"), a, seed=seed + 3, edge=0.15)
    loop(F, ellipse(sx, y - h - 40, 26, 26, 22), 1.4, a=0.8 * a, seed=seed + 3)
    wash(F, ellipse(sx, y - h - 40, 11, 11, 16), hexc("#F2EFE6"), a, seed=seed + 4, edge=0.05)
    w.railing(F, l, r, y, h=80.0, gap=40.0, a=a, seed=seed + 5)
    return x, 0.55
