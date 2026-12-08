"""Things that stand on the land, each a heap of brush marks made once from a seed: trees by
kind and season, houses, poles, haystacks, the town's and the city's buildings, lamps.

A thing is arrays in metres (x to the right of its foot, y up): where each mark is, how it lies,
its local colour, how much sun it gets on the thing itself (the lit side of a crown, the shaded
side of a wall), how much it moves in the wind, and for windows and lamps the colour they have
when lit. The world (bo/world.py) puts a thing at a place and a depth under the hour's light.
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

from .brush import DRY, FLAT, TACHE
from .light import lab_of

SUMMER, AUTUMN, WINTER, SPRING = 0, 1, 2, 3


class Build:
    def __init__(self, seed: int):
        self.r = np.random.default_rng(seed)
        self.p: list[tuple] = []

    def add(self, x, y, ang, ln, wd, lab, sun=0.7, sway=0.0, br=TACHE, lit=None, a=1.0) -> None:
        x = np.atleast_1d(np.asarray(x, np.float32))
        n = len(x)

        def full(v):
            return np.broadcast_to(np.asarray(v, np.float32), (n,)).copy()

        lab = np.broadcast_to(np.asarray(lab, np.float32).reshape(-1, 3), (n, 3)).copy()
        on = np.zeros(n, np.float32) if lit is None else np.ones(n, np.float32)
        lit = (
            lab
            if lit is None
            else np.broadcast_to(np.asarray(lit, np.float32).reshape(-1, 3), (n, 3)).copy()
        )
        self.p.append(
            (
                x,
                full(y),
                full(ang),
                full(ln),
                full(wd),
                lab,
                full(sun),
                full(sway),
                full(br),
                lit,
                on,
                full(a),
            )
        )

    def blob(
        self,
        cx,
        cy,
        rx,
        ry,
        n,
        size,
        labs,
        light=(-0.5, 0.8),
        sway=0.0,
        lean=0.0,
        long=2.2,
        br=TACHE,
        holes=0.0,
    ) -> None:
        """A mass of touches in an ellipse: lighter where it faces the light, darker underneath;
        the touches turn with the mass's edge."""
        r = self.r
        u = r.uniform(0, 2 * math.pi, n)
        q = np.sqrt(r.uniform(0, 1, n))
        x, y = np.cos(u) * q, np.sin(u) * q
        keep = r.random(n) >= holes * (q > 0.35)
        x, y, u, q = x[keep], y[keep], u[keep], q[keep]
        m = len(x)
        sun = np.clip(0.55 + 0.6 * (x * light[0] + y * light[1]) + r.normal(0, 0.14, m), 0.05, 1.0)
        labs = np.asarray(labs, np.float32).reshape(-1, 3)
        pick = (
            np.clip((sun * len(labs)).astype(int), 0, len(labs) - 1)
            if len(labs) > 1
            else np.zeros(m, int)
        )
        order = np.argsort(sun + r.normal(0, 0.2, m))
        ang = u + math.pi / 2 + r.normal(0, 0.5, m) + lean
        s = size * r.uniform(0.7, 1.35, m)
        self.add(
            (cx + x * rx)[order],
            (cy + y * ry)[order],
            ang[order],
            (s * long)[order],
            s[order],
            labs[pick][order],
            sun[order],
            sway * (0.4 + 0.6 * np.clip((y[order] + 1) / 2, 0, 1)),
            br,
        )

    def line(self, x0, y0, x1, y1, w, lab, n=None, sun=0.6, sway=0.0, br=TACHE, jit=0.0) -> None:
        """A stroke from one point to another in a few touches (a trunk, a post, a roof's edge)."""
        d = math.hypot(x1 - x0, y1 - y0)
        n = n or max(1, int(d / max(w * 2.4, 1e-3)))
        t = (np.arange(n) + 0.5) / n
        self.add(
            x0 + (x1 - x0) * t + self.r.normal(0, jit, n),
            y0 + (y1 - y0) * t,
            math.atan2(-(y1 - y0), x1 - x0) + self.r.normal(0, 0.08, n),
            d / n * 1.35,
            w * self.r.uniform(0.85, 1.15, n),
            lab,
            sun,
            sway,
            br,
        )

    def rect(
        self, x0, y0, x1, y1, lab, size, sun=0.7, ang=0.0, br=FLAT, lit=None, jit=0.18
    ) -> None:
        """A wall, a roof, a pane: touches of a flat brush in rows."""
        ny = max(1, round((y1 - y0) / (size * 1.5)))  # a few long level strokes, one above another
        nx = max(1, math.ceil((x1 - x0) / ((y1 - y0) / ny * 6.0)))
        gx, gy = np.meshgrid((np.arange(nx) + 0.5) / nx, (np.arange(ny) + 0.5) / ny)
        n = gx.size
        x = x0 + (gx.ravel() + self.r.normal(0, 0.02 * jit / nx, n)) * (x1 - x0)
        y = y0 + (gy.ravel() + self.r.normal(0, 0.25 * jit / ny, n)) * (y1 - y0)
        lab = np.asarray(lab, np.float32).reshape(-1, 3)
        lab = lab[self.r.integers(0, len(lab), n)] + self.r.normal(0, 0.008, (n, 3)).astype(
            np.float32
        )
        self.add(
            x,
            y,
            ang + self.r.normal(0, 0.012, n),
            (x1 - x0) / nx * 1.06,
            (y1 - y0) / ny * 1.2,
            lab,
            sun,
            0.0,
            br,
            lit,
        )

    def done(self) -> dict:
        keys = ("x", "y", "ang", "ln", "wd", "lab", "sun", "sway", "br", "lit", "on", "a")
        return {k: np.concatenate([p[i] for p in self.p]) for i, k in enumerate(keys)}


# ---- colours ---------------------------------------------------------------------------------
BARK = lab_of((0.36, 0.28, 0.30), (0.50, 0.40, 0.36), (0.62, 0.52, 0.44))
LEAF = {  # dark to light, by season
    SUMMER: lab_of((0.12, 0.30, 0.26), (0.20, 0.44, 0.24), (0.34, 0.58, 0.24), (0.58, 0.74, 0.30)),
    AUTUMN: lab_of((0.42, 0.24, 0.20), (0.66, 0.36, 0.16), (0.86, 0.56, 0.18), (0.96, 0.78, 0.30)),
    SPRING: lab_of((0.22, 0.44, 0.28), (0.40, 0.64, 0.30), (0.62, 0.80, 0.36), (0.82, 0.90, 0.52)),
}
WILLOW = {
    SUMMER: lab_of((0.24, 0.44, 0.26), (0.42, 0.62, 0.28), (0.66, 0.78, 0.36)),
    AUTUMN: lab_of((0.50, 0.44, 0.20), (0.74, 0.64, 0.24), (0.90, 0.80, 0.36)),
    SPRING: lab_of((0.40, 0.62, 0.30), (0.62, 0.80, 0.36), (0.84, 0.92, 0.50)),
}
GINKGO = lab_of((0.70, 0.44, 0.12), (0.92, 0.66, 0.14), (0.99, 0.80, 0.22), (1.0, 0.90, 0.42))
BLOSSOM = lab_of((0.92, 0.62, 0.70), (0.98, 0.80, 0.84), (1.0, 0.93, 0.94))
SNOW = lab_of((0.80, 0.83, 0.94), (0.95, 0.96, 1.0))
WALL = lab_of((0.93, 0.90, 0.84), (0.88, 0.85, 0.82), (0.84, 0.80, 0.80))
TILE = lab_of((0.34, 0.33, 0.42), (0.42, 0.40, 0.48), (0.28, 0.28, 0.38))
GLASS = lab_of((0.30, 0.38, 0.52))
WARM = lab_of((1.0, 0.80, 0.42), (1.0, 0.88, 0.56), (0.98, 0.70, 0.34))
COOL = lab_of((0.80, 0.90, 1.0))
STRAW = lab_of((0.62, 0.46, 0.22), (0.86, 0.68, 0.30), (0.98, 0.86, 0.48))
STONE = lab_of((0.56, 0.55, 0.60), (0.72, 0.70, 0.72))
CONCRETE = lab_of((0.70, 0.69, 0.72), (0.80, 0.79, 0.80), (0.62, 0.62, 0.68))
RED = lab_of((0.82, 0.20, 0.16))


def _limbs(b: Build, h: float, spread: float, n: int, lab, sway=0.0) -> list[tuple[float, float]]:
    """A trunk and its boughs; gives back where the boughs end."""
    r = b.r
    fork = h * r.uniform(0.30, 0.42)
    foot = r.normal(0, 0.03 * h)
    b.line(foot, 0, foot * 0.4, fork * 0.5, 0.062 * h, lab[0], sun=0.45)
    b.line(foot * 0.4, fork * 0.5, 0, fork, 0.048 * h, lab[0], sun=0.45)
    b.line(foot - 0.014 * h, 0.02 * h, -0.012 * h, fork, 0.02 * h, lab[2], sun=0.9, br=DRY)
    ends = []
    for k in range(n):
        a = (k + 0.5) / n * 2 - 1 + r.normal(0, 0.12)
        ex, ey = (
            a * spread * r.uniform(0.6, 1.0),
            fork + (h - fork) * r.uniform(0.45, 0.85) * (1 - 0.25 * abs(a)),
        )
        b.line(
            0,
            fork * r.uniform(0.75, 1.0),
            ex,
            ey,
            0.03 * h,
            lab[int(r.integers(0, 2))],
            sun=0.5,
            sway=sway * 0.3,
        )
        ends.append((ex, ey))
    return ends


@lru_cache(maxsize=4096)
def tree(seed: int, kind: str = "broad", season: int = SUMMER, h: float = 9.0) -> dict:
    """broad: a round-headed tree (camphor, the village's great tree); poplar; willow; ginkgo
    (always gold); bare (a winter tree whatever the season)."""
    b = Build(seed)
    r = b.r
    if kind == "ginkgo":
        leaves, season = GINKGO, AUTUMN
    elif kind == "willow":
        leaves = WILLOW.get(season)
    else:
        leaves = LEAF.get(season)
    bare = season == WINTER or kind == "bare"
    if kind == "poplar":
        b.line(0, 0, 0, h * 0.9, 0.035 * h, BARK[0], sun=0.4, sway=0.2)
        if bare:
            for k in range(14):
                y = h * r.uniform(0.25, 0.95)
                b.line(
                    0, y, r.normal(0, 0.05 * h), y + 0.14 * h, 0.012 * h, BARK[1], sway=0.4, br=DRY
                )
        else:
            for k in range(8):
                y = h * (0.24 + 0.1 * k)
                b.blob(
                    r.normal(0, 0.02 * h),
                    y,
                    0.085 * h * (1.2 - 0.1 * k),
                    0.085 * h,
                    46,
                    0.020 * h,
                    leaves,
                    sway=0.7,
                    holes=0.25,
                    long=2.6,
                )
        return b.done()
    spread = h * (0.55 if kind != "willow" else 0.5)
    ends = _limbs(b, h, spread, 5 if h > 5 else 3, BARK, sway=0.3)
    if bare:  # boughs that fork and fork again into twigs
        for ex, ey in ends:
            for k in range(4):
                a = r.uniform(-1.1, 1.1)
                mx, my = ex + math.sin(a) * 0.17 * h, ey + math.cos(a) * 0.17 * h
                b.line(ex, ey, mx, my, 0.014 * h, BARK[1], sway=0.5)
                for q in range(4):
                    a2 = a + r.uniform(-0.9, 0.9)
                    b.line(
                        mx,
                        my,
                        mx + math.sin(a2) * 0.11 * h,
                        my + math.cos(a2) * 0.11 * h,
                        0.007 * h,
                        BARK[1],
                        sway=0.8,
                        br=DRY,
                    )
                if season == WINTER and k % 2 == 0:
                    b.blob(
                        (ex + mx) / 2,
                        (ey + my) / 2 + 0.012 * h,
                        0.07 * h,
                        0.014 * h,
                        5,
                        0.022 * h,
                        SNOW,
                        sway=0.4,
                    )
        return b.done()
    if kind == "willow":
        for ex, ey in ends + [(0.0, h * 0.86)]:
            b.blob(ex, ey + 0.05 * h, 0.2 * h, 0.1 * h, 26, 0.035 * h, leaves, sway=0.5)
            for k in range(60):  # the hanging strands: thin, many, each a string of small touches
                x = ex + r.normal(0, 0.17 * h)
                top = ey + r.uniform(-0.04, 0.12) * h
                ln = h * r.uniform(0.18, 0.5)
                t = np.linspace(0.08, 1, 7)
                b.add(
                    x + 0.025 * h * t * r.normal(),
                    top - ln * t,
                    1.5 + r.normal(0, 0.16, 7),
                    ln / 5.5,
                    0.011 * h * r.uniform(0.7, 1.4, 7),
                    leaves[r.integers(0, len(leaves), 7)],
                    np.clip(0.35 + 0.5 * r.random() + 0.2 * (1 - t), 0, 1),
                    0.5 + 1.3 * t,
                )
        return b.done()
    # a round head: heaps of leaves on the boughs, the largest in the middle, dark ones first
    heaps = [(ex, ey, 0.30 * h * r.uniform(0.8, 1.25)) for ex, ey in ends] + [
        (r.normal(0, 0.05 * h), h * 0.80, 0.38 * h)
    ]
    for hx, hy, rr in heaps:
        b.blob(hx, hy - 0.06 * h, rr, rr * 0.62, 70, 0.045 * h, leaves[:2], sway=0.5, holes=0.12)
    for hx, hy, rr in heaps:
        b.blob(
            hx - 0.03 * h,
            hy + 0.03 * h,
            rr * 0.92,
            rr * 0.56,
            80,
            0.034 * h,
            leaves[1:],
            sway=0.8,
            holes=0.3,
        )
        b.blob(
            hx - 0.08 * h,
            hy + 0.10 * h,
            rr * 0.55,
            rr * 0.3,
            24,
            0.026 * h,
            leaves[3:],
            sway=1.0,
            holes=0.2,
        )
    if season == SPRING and seed % 3 == 0:
        for hx, hy, rr in heaps:
            b.blob(hx, hy, rr * 0.8, rr * 0.5, 26, 0.035 * h, BLOSSOM, sway=0.8, holes=0.3)
    return b.done()


@lru_cache(maxsize=1024)
def grove(seed: int, season: int = SUMMER, wide: float = 60.0, h: float = 9.0) -> dict:
    """A line of trees far off: one long soft mass with a broken top (and a roof or two in it)."""
    b = Build(seed)
    r = b.r
    leaves = (
        LEAF.get(season, LEAF[SUMMER])
        if season != WINTER
        else lab_of((0.42, 0.40, 0.46), (0.56, 0.54, 0.58))
    )
    n = int(wide / (h * 0.55))
    for k in range(n):
        x = (k + r.uniform(0.2, 0.8)) / n * wide - wide / 2
        hh = h * r.uniform(0.55, 1.1)
        b.blob(x, hh * 0.55, hh * 0.42, hh * 0.5, 12, hh * 0.17, leaves[:3], sway=0.3, long=1.6)
    if seed % 2 == 0:  # a few houses among them
        for k in range(1 + seed % 3):
            x = r.uniform(-0.4, 0.4) * wide
            b.rect(x, 0, x + 6, 3.0, WALL, 1.6, sun=0.9)
            b.rect(x - 0.6, 3.0, x + 6.6, 4.4, TILE, 1.4, sun=0.5)
    return b.done()


@lru_cache(maxsize=512)
def house(seed: int, season: int = SUMMER, w: float = 9.0) -> dict:
    """A farmhouse: white walls, a tiled roof with deep eaves, a dark door, windows that are lit
    at night; a courtyard wall beside it."""
    b = Build(seed)
    r = b.r
    hw = 3.3
    b.rect(-w / 2, 0, w / 2, hw, WALL, 0.55, sun=0.85)
    b.rect(-w / 2, 0, -w / 2 + 0.9, hw, WALL[2:], 0.5, sun=0.3)  # the gable end in shade
    roof = SNOW if season == WINTER else TILE
    for k in range(5):  # the roof: rows of tiles rising to the ridge
        y = hw + 0.34 * k
        inset = 0.42 * k
        b.line(
            -w / 2 - 0.7 + inset,
            y,
            w / 2 + 0.7 - inset,
            y + 0.02,
            0.42,
            roof[k % len(roof)],
            sun=0.55 + 0.08 * k,
            br=FLAT,
        )
    b.line(-w / 2 - 0.2 + 1.7, hw + 1.75, w / 2 + 0.2 - 1.7, hw + 1.78, 0.2, TILE[2], sun=0.3)
    door = r.uniform(-0.2, 0.25) * w
    b.rect(door - 0.6, 0, door + 0.6, 2.1, lab_of((0.36, 0.20, 0.18)), 0.5, sun=0.4)
    b.rect(door - 0.95, 0.5, door - 0.72, 1.9, RED, 0.4, sun=0.8)  # the red papers by the door
    b.rect(door + 0.72, 0.5, door + 0.95, 1.9, RED, 0.4, sun=0.8)
    for wx in (-0.33 * w, 0.33 * w):
        b.rect(
            wx - 0.55, 1.2, wx + 0.55, 2.2, GLASS, 0.45, sun=0.4, lit=WARM[int(r.integers(0, 3))]
        )
    b.rect(w / 2, 0, w / 2 + 5.0, 1.7, WALL[1:], 0.6, sun=0.75)  # the yard's wall
    b.line(w / 2, 1.75, w / 2 + 5.0, 1.75, 0.22, roof[0], sun=0.5)
    return b.done()


@lru_cache(maxsize=64)
def pole(seed: int = 0, h: float = 7.5) -> dict:
    b = Build(seed)
    b.line(0, 0, 0.05, h, 0.16, lab_of((0.46, 0.42, 0.44)), sun=0.5, br=DRY)
    b.line(-0.7, h - 0.5, 0.75, h - 0.5, 0.1, lab_of((0.40, 0.36, 0.40)), sun=0.5)
    return b.done()


@lru_cache(maxsize=64)
def haystack(seed: int, season: int = AUTUMN, h: float = 3.2) -> dict:
    """A stack of rice straw in a cut field: a round body under a pointed cap, gold where the
    sun is and violet where it is not."""
    b = Build(seed)
    b.blob(0, h * 0.36, h * 0.52, h * 0.36, 60, 0.085 * h, STRAW, light=(-0.7, 0.5), long=2.6)
    for k in range(5):
        y = h * (0.62 + 0.085 * k)
        b.line(
            -h * 0.5 * (1 - 0.2 * k),
            y,
            h * 0.5 * (1 - 0.2 * k),
            y,
            0.09 * h,
            STRAW[1 + (k % 2)],
            sun=0.5 + 0.1 * k,
        )
    if season == WINTER:
        b.blob(0, h * 0.95, h * 0.3, h * 0.1, 14, 0.07 * h, SNOW)
    return b.done()


@lru_cache(maxsize=8)
def seat(season: int = SUMMER) -> dict:
    """The stone seat under the great tree."""
    b = Build(3)
    b.rect(-1.25, 0.42, 1.25, 0.60, STONE[1:], 0.2, sun=0.85)
    b.rect(-1.05, 0, -0.75, 0.42, STONE[:1], 0.2, sun=0.4)
    b.rect(0.75, 0, 1.05, 0.42, STONE[:1], 0.2, sun=0.4)
    if season == WINTER:
        b.rect(-1.3, 0.60, 1.3, 0.72, SNOW[1:], 0.16, sun=0.95)
    return b.done()


@lru_cache(maxsize=256)
def tuft(seed: int, season: int = SUMMER, h: float = 0.9) -> dict:
    """Tall grass and a flower or two at the roadside, close to us."""
    b = Build(seed)
    r = b.r
    grass = {
        SUMMER: lab_of((0.24, 0.48, 0.22), (0.44, 0.66, 0.26), (0.70, 0.80, 0.36)),
        AUTUMN: lab_of((0.50, 0.42, 0.20), (0.76, 0.64, 0.28), (0.92, 0.82, 0.44)),
        WINTER: lab_of((0.50, 0.46, 0.42), (0.70, 0.64, 0.54), (0.90, 0.90, 0.94)),
        SPRING: lab_of((0.30, 0.56, 0.26), (0.52, 0.74, 0.30), (0.78, 0.88, 0.44)),
    }[season]
    n = 16
    x = r.normal(0, 0.28 * h, n)
    lean = r.normal(0, 0.3, n)
    hh = h * r.uniform(0.5, 1.0, n)
    for k in range(3):  # each blade in three touches, bending over
        f = (k + 0.5) / 3
        b.add(
            x + np.sin(lean) * hh * f * (0.6 + 0.6 * f),
            hh * f,
            -1.57 + lean * (0.5 + f),
            hh / 2.6,
            0.035 * h,
            grass[r.integers(0, 3, n)],
            0.4 + 0.5 * f,
            0.6 + 1.6 * f,
        )
    if season != WINTER and seed % 2 == 0:
        k = int(r.integers(1, 4))
        col = lab_of(
            (0.90, 0.24, 0.20), (0.98, 0.84, 0.28), (0.97, 0.95, 0.92), (0.74, 0.48, 0.86)
        )[seed % 4]
        b.add(
            r.normal(0, 0.25 * h, k),
            h * r.uniform(0.6, 1.0, k),
            r.uniform(0, 3, k),
            0.075 * h,
            0.055 * h,
            col,
            0.95,
            2.0,
        )
    return b.done()


# ---- the town and the city ---------------------------------------------------------------------
PASTEL = lab_of(
    (0.93, 0.88, 0.78),
    (0.92, 0.80, 0.76),
    (0.80, 0.88, 0.84),
    (0.88, 0.86, 0.92),
    (0.95, 0.92, 0.84),
)
AWNING = lab_of((0.80, 0.26, 0.22), (0.22, 0.52, 0.42), (0.90, 0.70, 0.22), (0.30, 0.42, 0.72))
DARKGLASS = lab_of((0.16, 0.20, 0.36))
TOWER = lab_of((0.50, 0.54, 0.68), (0.58, 0.60, 0.72), (0.44, 0.48, 0.64))
SILH = lab_of((0.20, 0.16, 0.24))


@lru_cache(maxsize=512)
def block(
    seed: int, style: str = "shop", w: float = 10.0, floors: int = 3, lit: float = 0.6
) -> dict:
    """A building, front on. shop: a town house with an awning; school: a long white block with
    bands of windows; tower: a tall block whose windows are a grid, some of them lit at night,
    each lit one with someone at a desk (with lit = 1 every window is lit)."""
    b = Build(seed)
    r = b.r
    fh = 3.2 if style != "tower" else 3.4
    hgt = floors * fh
    wall = {
        "shop": PASTEL[seed % 5 : seed % 5 + 1],
        "school": WALL,
        "tower": TOWER[seed % 3 : seed % 3 + 1],
    }[style]
    size = 0.7 if style != "tower" else 1.5
    b.rect(-w / 2, 0, w / 2, hgt, wall, size, sun=0.8)
    b.rect(-w / 2, 0, -w / 2 + 0.10 * w, hgt, wall, size, sun=0.4)  # the side in shade
    if style == "school":
        b.line(-w / 2, hgt + 0.2, w / 2, hgt + 0.2, 0.5, lab_of((0.74, 0.34, 0.28)), sun=0.7)
    elif style == "shop":
        b.line(-w / 2 - 0.2, hgt + 0.15, w / 2 + 0.2, hgt + 0.15, 0.4, TILE[seed % 3], sun=0.5)
        b.rect(
            -w / 2 + 0.3,
            fh * 0.72,
            w / 2 - 0.3,
            fh * 0.98,
            AWNING[seed % 4 : seed % 4 + 1],
            0.5,
            sun=0.9,
        )
    cols = max(2, int(w / (2.6 if style != "tower" else 2.9)))
    for f in range(floors):
        for k in range(cols):
            if style == "shop" and f == 0:
                continue
            x = -w / 2 + (k + 0.5) / cols * w
            y = f * fh + fh * 0.36
            ww, wh = (1.5, 1.35) if style != "tower" else (2.0, 1.9)
            on = r.random() < lit
            warm = WARM[int(r.integers(0, 3))] if r.random() < 0.72 else COOL[0]
            b.rect(
                x - ww / 2,
                y,
                x + ww / 2,
                y + wh,
                GLASS if style != "tower" else DARKGLASS,
                ww * 0.6,
                sun=0.5,
                lit=warm if on else DARKGLASS[0],
                jit=0.05,
            )
            if on and style == "tower":  # someone at a desk, seen only when the window is lit
                b.add(
                    [x - 0.3, x - 0.3],
                    [y + 0.5, y + 1.15],
                    [1.57, 0.0],
                    [0.9, 0.5],
                    [0.55, 0.5],
                    DARKGLASS[0],
                    0.5,
                    0.0,
                    TACHE,
                    SILH,
                )
                b.add(
                    [x + 0.45],
                    [y + 0.75],
                    [0.0],
                    [0.5],
                    [0.42],
                    DARKGLASS[0],
                    0.5,
                    0.0,
                    TACHE,
                    lab_of((0.86, 0.93, 1.0)),
                )
    if style == "shop":  # the shop's open front
        b.rect(-w / 2 + 0.5, 0.2, w / 2 - 0.5, fh * 0.7, GLASS, 1.0, sun=0.4, lit=WARM[seed % 3])
    return b.done()


@lru_cache(maxsize=64)
def lamp(seed: int = 0, h: float = 5.6) -> dict:
    b = Build(seed)
    b.line(0, 0, 0, h, 0.11, lab_of((0.30, 0.30, 0.38)), sun=0.5)
    b.line(0, h, 0.7, h + 0.1, 0.09, lab_of((0.30, 0.30, 0.38)), sun=0.5)
    b.add(
        [0.7],
        [h],
        [0.0],
        [0.5],
        [0.22],
        lab_of((0.80, 0.80, 0.84)),
        0.9,
        0.0,
        TACHE,
        lab_of((1.0, 0.90, 0.62)),
    )
    return b.done()


@lru_cache(maxsize=16)
def railing(w: float = 12.0, h: float = 1.15) -> dict:
    b = Build(1)
    steel = lab_of((0.52, 0.56, 0.68), (0.70, 0.74, 0.84))
    b.line(-w / 2, h, w / 2, h, 0.07, steel[1], sun=0.9, n=int(w / 0.8))
    b.line(-w / 2, 0.14, w / 2, 0.14, 0.05, steel[0], sun=0.5, n=int(w / 0.8))
    for k in range(int(w / 1.5) + 1):
        b.line(-w / 2 + k * 1.5, 0, -w / 2 + k * 1.5, h, 0.05, steel[0], sun=0.6, n=2)
    return b.done()


@lru_cache(maxsize=16)
def trunk(seed: int = 0, w: float = 0.95, h: float = 7.0) -> dict:
    """A great trunk close to us at the roadside (its head is above the frame): what the walker
    passes behind."""
    b = Build(seed)
    r = b.r
    n = 46
    y = r.uniform(0, h, n)
    x = r.normal(0, w * 0.2, n)
    sun = np.clip(0.5 - x / w * 1.3 + r.normal(0, 0.12, n), 0.1, 1)
    order = np.argsort(sun)
    b.add(
        x[order],
        y[order],
        1.57 + r.normal(0, 0.1, n),
        0.9,
        w * 0.42,
        BARK[np.clip((sun * 3).astype(int), 0, 2)][order],
        sun[order],
    )
    b.line(-w * 0.5, 0, w * 0.5, 0.05, 0.3, BARK[0], sun=0.3)
    return b.done()


@lru_cache(maxsize=8)
def bus(seed: int = 0) -> dict:
    """The small white country bus with a blue stripe, bundles on its roof; it faces right."""
    b = Build(seed + 40)
    r = b.r
    L, H0, H1 = 6.6, 0.55, 2.75
    white = lab_of((0.95, 0.94, 0.90), (0.88, 0.88, 0.90))
    b.rect(-L / 2, H0, L / 2, H1, white, 0.42, sun=0.85)
    b.line(-L / 2, 1.18, L / 2, 1.18, 0.2, lab_of((0.26, 0.42, 0.74)), sun=0.8, n=9, br=FLAT)
    for k in range(5):
        x = -L / 2 + 0.55 + k * 1.08
        b.rect(x, 1.55, x + 0.86, 2.35, GLASS, 0.36, sun=0.5, lit=WARM[1], jit=0.05)
    b.rect(
        L / 2 - 1.05, 1.5, L / 2 - 0.1, 2.38, GLASS, 0.36, sun=0.6, lit=WARM[1], jit=0.05
    )  # the windscreen
    b.rect(
        L / 2 - 2.2, 0.62, L / 2 - 1.35, 2.42, lab_of((0.20, 0.22, 0.32)), 0.4, sun=0.4
    )  # the open door
    for wx in (-L / 2 + 1.25, L / 2 - 1.25):
        b.add(
            [wx, wx],
            [0.45, 0.45],
            [0.0, 0.0],
            [0.95, 0.4],
            [0.9, 0.36],
            lab_of((0.16, 0.15, 0.20), (0.60, 0.60, 0.64)),
            0.4,
        )
    for k in range(7):  # what is tied on the roof
        b.add(
            [r.uniform(-L / 2 + 0.6, L / 2 - 1.6)],
            [H1 + r.uniform(0.15, 0.4)],
            [r.normal(0, 0.2)],
            [0.9],
            [0.5],
            lab_of((0.70, 0.36, 0.26), (0.36, 0.46, 0.66), (0.80, 0.70, 0.40), (0.42, 0.56, 0.40))[
                k % 4
            ],
            0.7,
        )
    return b.done()


@lru_cache(maxsize=8)
def taxi() -> dict:
    b = Build(6)
    y = lab_of((0.96, 0.78, 0.18), (0.90, 0.68, 0.14))
    b.rect(-2.1, 0.35, 2.1, 1.0, y, 0.3, sun=0.85)
    b.rect(-1.1, 1.0, 0.9, 1.5, y, 0.26, sun=0.9)
    b.rect(-0.95, 1.02, 0.75, 1.42, GLASS, 0.3, sun=0.5, lit=WARM[0], jit=0.05)
    for wx in (-1.3, 1.3):
        b.add([wx], [0.32], [0.0], [0.66], [0.62], lab_of((0.16, 0.15, 0.20)), 0.4)
    return b.done()


@lru_cache(maxsize=8)
def carriage(style: str = "green", L: float = 21.0) -> dict:
    """A railway carriage side on, its wheels on rails at its foot. green: the old slow train,
    dark green with a yellow line and small windows; metro: silver with a green band, long windows
    and doors, its inside lit and full of standing people."""
    b = Build(9 if style == "green" else 10)
    r = b.r
    y0, y1 = 0.95, 3.75
    if style == "green":
        body = lab_of((0.16, 0.36, 0.26), (0.20, 0.42, 0.30), (0.14, 0.30, 0.24))
        b.rect(-L / 2, y0, L / 2, y1, body, 0.95, sun=0.75)
        b.line(-L / 2, 1.55, L / 2, 1.55, 0.14, lab_of((0.92, 0.80, 0.30)), sun=0.9, n=24, br=FLAT)
        b.line(
            -L / 2,
            y1 + 0.12,
            L / 2,
            y1 + 0.12,
            0.34,
            lab_of((0.50, 0.52, 0.56)),
            sun=0.7,
            n=20,
            br=FLAT,
        )
        for k in range(9):
            x = -L / 2 + 1.6 + k * 2.1
            b.rect(
                x,
                1.95,
                x + 1.3,
                3.1,
                lab_of((0.62, 0.72, 0.84)),
                0.8,
                sun=0.9,
                lit=WARM[k % 3],
                jit=0.05,
            )
    else:
        body = lab_of((0.80, 0.82, 0.86), (0.72, 0.75, 0.80))
        b.rect(-L / 2, y0, L / 2, y1, body, 0.5, sun=0.8)
        b.line(-L / 2, 1.6, L / 2, 1.6, 0.26, lab_of((0.14, 0.52, 0.36)), sun=0.85, n=24, br=FLAT)
        for k in range(4):
            x = -L / 2 + 1.0 + k * 5.2
            b.rect(
                x, 1.95, x + 2.6, 3.2, GLASS, 0.6, sun=0.5, lit=lab_of((0.94, 0.97, 0.90)), jit=0.05
            )
            for q in range(4):  # people standing inside
                px = x + 0.35 + q * 0.62 + r.normal(0, 0.06)
                b.add(
                    [px, px],
                    [2.35, 2.95],
                    [1.57, 0.0],
                    [0.8, 0.3],
                    [0.42, 0.3],
                    GLASS[0],
                    0.5,
                    0.0,
                    TACHE,
                    SILH,
                )
            b.rect(
                x + 3.2, y0 + 0.1, x + 4.5, 3.3, lab_of((0.62, 0.66, 0.72)), 0.6, sun=0.6
            )  # a door
            b.rect(
                x + 3.4,
                2.0,
                x + 4.3,
                3.1,
                GLASS,
                0.45,
                sun=0.5,
                lit=lab_of((0.94, 0.97, 0.90)),
                jit=0.05,
            )
    for k in range(4):
        wx = (-L / 2 + 2.2, -L / 2 + 4.0, L / 2 - 4.0, L / 2 - 2.2)[k]
        b.add([wx], [0.5], [0.0], [0.95], [0.9], lab_of((0.14, 0.13, 0.18)), 0.35)
    b.line(-L / 2 + 1.2, 0.85, L / 2 - 1.2, 0.85, 0.3, lab_of((0.18, 0.17, 0.22)), sun=0.3, n=14)
    return b.done()


@lru_cache(maxsize=8)
def shelter(w: float = 14.0) -> dict:
    """A platform's roof on posts."""
    b = Build(12)
    b.line(-w / 2, 3.6, w / 2, 3.75, 0.3, lab_of((0.52, 0.42, 0.40)), sun=0.6, n=12)
    b.line(-w / 2, 3.4, w / 2, 3.55, 0.12, lab_of((0.36, 0.30, 0.32)), sun=0.3, n=12)
    for k in range(4):
        x = -w / 2 + 1 + k * (w - 2) / 3
        b.line(x, 0, x, 3.5, 0.14, lab_of((0.40, 0.44, 0.50)), sun=0.5)
    return b.done()
