"""The world and how a frame sees it.

One road runs from left to right through the whole film, and the camera travels along it,
looking across it at the land. The ground is a real plane seen in perspective: every mark on it
belongs to a place on the plane, so what is near slides past quickly and what is far hardly
moves, and rows of rice planted away from the road open and close like a fan as we pass. Things
that stand on the ground (trees, houses, people) stand at a place and a depth. Nothing is a
picture: every frame is laid mark by mark from the world's own numbers.

Units: metres. X along the road, Z away from the camera (the road's middle is at ZR), Y up.
A frame is first set out in "base" pixels (the view at zoom 1 with a level camera) and then
zoomed and tilted as the film asks.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np
import skia

from . import brush
from .light import broken, lab_of, lit, sky
from .places import PROFILES, SCATTER

W, H, FPS = 1920, 1080, 30
BAR = 131.5  # the letterbox: the picture is 2.35:1
CX, CY = W / 2, H / 2
YH, YR = 560.0, 800.0  # base y of the horizon and of the middle of the road
SCALE = 100.0  # px a metre at the road
ZR = 12.0  # the road's depth
F = SCALE * ZR
HC = (YR - YH) / SCALE  # the camera's height
SKY = YH - BAR  # the sky's height in the level frame
GROUND = (0.80, 0.755, 0.67)  # the canvas's toned ground
TAU = 2 * math.pi
SUMMER, AUTUMN, WINTER, SPRING = 0, 1, 2, 3
ROAD, VERGE, PADDY, RIDGE, MEADOW, WATER, PAVE, FIELD, BALLAST, FAR = range(10)


def h01(i, salt: int = 0):
    """A hash of whole numbers to 0..1, the same every time."""
    x = ((np.asarray(i).astype(np.int64) + salt * 0x9E3779B1) & 0xFFFFFFFF).astype(np.uint64)
    x ^= x >> np.uint64(16)
    x = (x * np.uint64(0x7FEB352D)) & np.uint64(0xFFFFFFFF)
    x ^= x >> np.uint64(15)
    x = (x * np.uint64(0x846CA68B)) & np.uint64(0xFFFFFFFF)
    x ^= x >> np.uint64(16)
    return x.astype(np.float64) / 4294967296.0


def noise1(x, seed: int = 0):
    x = np.asarray(x, np.float64)
    i = np.floor(x)
    f = x - i
    f = f * f * (3 - 2 * f)
    return h01(i, seed) * (1 - f) + h01(i + 1, seed) * f


def noise2(x, y, seed: int = 0):
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64)
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def g(a, b):
        return h01(a.astype(np.int64) * 7919 + b.astype(np.int64) * 104729, seed)

    top = g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx
    bot = g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx
    return top * (1 - fy) + bot * fy


def smooth(u):
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3 - 2 * u)


@dataclass
class View:
    """Where the camera is: the world x the frame is centred on, how close it is, and how far
    the frame is raised (base px; the opening comes down from the sky, the end rises to it)."""

    x: float
    zoom: float = 1.0
    tilt: float = 0.0

    def bx(self, X, Z):
        return CX + F * (np.asarray(X) - self.x) / Z

    def by(self, Y, Z):
        return YH + F * (HC - np.asarray(Y)) / Z

    def sx(self, bx):
        return CX + (np.asarray(bx) - CX) * self.zoom

    def sy(self, by):
        return CY + (np.asarray(by) - CY + self.tilt) * self.zoom

    def edges(self) -> tuple[float, float, float, float]:
        """The picture band in base px: left, top, right, bottom."""
        hw, hh = CX / self.zoom, (CY - BAR) / self.zoom
        return CX - hw, CY - self.tilt - hh, CX + hw, CY - self.tilt + hh

    def span(self, Z: float, margin: float = 0.0) -> tuple[float, float]:
        """The world x seen at depth Z (margin in metres)."""
        half = (CX / self.zoom) * Z / F + margin
        return self.x - half, self.x + half


class Marks:
    """The marks of a frame, in the order they are laid (base px)."""

    def __init__(self):
        self.parts: list[tuple] = []

    def add(self, x, y, ang, ln, wd, rgb, a=1.0, kind=brush.TACHE, ids=None, mode=None) -> None:
        x = np.atleast_1d(np.asarray(x, np.float32))
        n = len(x)
        if n == 0:
            return

        def full(v, dt=np.float32):
            return np.broadcast_to(np.asarray(v, dt), (n,))

        ids = np.arange(n) + 7 * len(self.parts) if ids is None else np.asarray(ids)
        rgb = np.broadcast_to(np.asarray(rgb, np.float32), (n, 3))
        self.parts.append(
            (
                x,
                full(y),
                full(ang),
                full(ln),
                full(wd),
                rgb,
                full(a),
                full(kind, np.int32),
                full(ids, np.int64),
                mode,
            )
        )

    def lay(self, c: skia.Canvas, v: View) -> int:
        n, run, mode = 0, [], None

        def flush():
            nonlocal n
            if not run:
                return
            cols = [np.concatenate([p[k] for p in run]) for k in range(9)]
            keep = (cols[6] > 0.004) & (cols[3] > 0.2)
            x, y, ang, ln, wd, rgb, a, kind, ids = (q[keep] for q in cols)
            n += brush.lay(
                c,
                v.sx(x),
                v.sy(y),
                ang,
                ln * v.zoom,
                wd * v.zoom,
                rgb,
                a,
                kind,
                ids,
                mode or skia.BlendMode.kSrcOver,
            )
            run.clear()

        for p in self.parts:
            if p[9] != mode:
                flush()
                mode = p[9]
            run.append(p)
        flush()
        return n


@dataclass
class Env:
    """The state of the world in one frame: the hour's light, the wind, the season, and what
    the film has put in it."""

    t: float
    mood: dict
    wind: float = 0.35  # 0 still ... 1 a gale (to the right: +, the way of the road)
    season: int = SUMMER
    season2: int | None = None  # a second season being painted in ...
    front: float = -1e9  # ... on the left of this screen x
    front_dir: float = 1.0  # (or, with -1, on the right of it: the paint comes from ahead)
    shift: float = 0.0  # the place painted here is the place this far along the road
    shift2: float | None = None  # and on the left of the front, this one
    wet: float = 0.0  # 0 dry ... 1 the ground shines
    cloud: float | None = None  # how much of the land is under cloud (the mood's own if None)
    reveal: object = None  # fn(sx, size, hash) -> alpha: the canvas being painted in
    zones: list = field(default_factory=list)  # [(x from, profile name)] in order
    cross: list = field(
        default_factory=list
    )  # [(x from, x to, kind)]: what cuts across the road (a ditch)
    lamps: list = field(default_factory=list)  # [(x, z, y, strength)] warm lights at night

    def side(self, sx, h):
        """True where a mark at screen x is already in the second state (the front is ragged)."""
        q = np.asarray(sx) + (np.asarray(h) - 0.5) * 260.0
        return q < self.front if self.front_dir > 0 else q > self.front

    def season_of(self, sx, h):
        if self.season2 is None:
            return np.full(np.shape(sx), self.season, np.int64)
        return np.where(self.side(sx, h), self.season2, self.season)

    def place(self, X, sx, h):
        """The place painted at world x (the run back paints old places over the city)."""
        if self.shift2 is None:
            return np.asarray(X) + self.shift
        return np.asarray(X) + np.where(self.side(sx, h), self.shift2, self.shift)

    def shown(self, sx, size, h):
        return (
            1.0
            if self.reveal is None
            else self.reveal(np.asarray(sx), np.asarray(size), np.asarray(h))
        )


# ---- the sky ----------------------------------------------------------------------------------
def sun_at(m: dict) -> tuple[float, float]:
    return float(m["sun"][0]) * W, YH - float(m["sun"][1]) * SKY


def paint_under(
    c: skia.Canvas, v: View, env: Env, alpha: float = 1.0, edge: float | None = None
) -> None:
    """The first thin wash over the cloth: the sky's colours and the land's, so that where the
    marks leave gaps it is the picture's own tone that shows. edge: the screen x beyond which
    the cloth is still bare."""
    m = env.mood
    yh = float(v.sy(YH))
    top = float(v.sy(YH - 2.4 * SKY))
    g = np.array(GROUND, np.float32)

    def col(rgb, a=1.0):
        q = np.clip(np.asarray(rgb) * 0.8 + g * 0.2, 0, 1)
        return skia.Color4f(float(q[0]), float(q[1]), float(q[2]), a * alpha).toColor()

    land = np.clip(
        (m["haze"] * 0.5 + np.array([0.52, 0.56, 0.42]) * 0.5)
        * (m["shade"] * 0.5 + m["key"] * 0.5),
        0,
        1,
    )
    for y0, y1, cols, pos in (
        (
            top,
            yh,
            [col(m["zen"]), col(sky(m, 0.9)), col(sky(m, 0.3)), col(m["low"])],
            [0.0, 0.62, 0.86, 1.0],
        ),
        (yh, H, [col(m["haze"] * 0.6 + land * 0.4), col(land), col(land * 0.9)], [0.0, 0.35, 1.0]),
    ):
        sh = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], cols, pos)
        p = skia.Paint(Shader=sh)
        if edge is not None:  # fade to the bare cloth toward the edge
            fade = skia.GradientShader.MakeLinear(
                [skia.Point(edge - 420, 0), skia.Point(edge + 60, 0)], [0xFFFFFFFF, 0x00FFFFFF]
            )
            p.setShader(skia.Shaders.Blend(skia.BlendMode.kDstIn, sh, fade))
        c.drawRect(skia.Rect.MakeLTRB(0, min(y0, 0) if y0 == top else y0, W, y1), p)


def paint_sky(M: Marks, v: View, env: Env) -> None:
    """The sky in three goes: a soft wash, loaded touches that follow a slow drift of the air,
    and a few dry accents; warmer round the sun."""
    m, t = env.mood, env.t
    x0, y0, x1, _y1 = v.edges()
    sx_, sy_ = sun_at(m)
    glow = float(m["glow"])
    for layer, (step, dy, ln, wd, a0, kind, amt, keep) in enumerate(
        (
            (110.0, 44.0, 250.0, 120.0, 0.90, brush.SOFT, 0.35, 1.0),
            (50.0, 19.0, 78.0, 21.0, 0.74, brush.TACHE, 0.75, 1.0),
            (64.0, 24.0, 54.0, 11.0, 0.55, brush.DRY, 1.1, 0.4),
        )
    ):
        j = np.arange(math.floor((YH + 10 - (y0 - 60)) / dy) + 1)
        i = np.arange(math.floor((x0 - 140) / step), math.ceil((x1 + 140) / step) + 1)
        gi, gj = np.meshgrid(i, j)
        gi, gj = gi.ravel(), gj.ravel()
        ids = gi * 131 + gj * 7919 + layer * 31
        hx, hy, h1, h2, h3, h4 = (h01(ids, s) for s in (1, 2, 3, 4, 5, 6))
        ok = h4 < keep
        x = (gi + hx) * step
        yy = YH + 10 - (gj + hy) * dy
        alt = np.clip((YH - yy) / SKY, 0, 2.5)
        col = sky(m, alt)
        d2 = ((x - sx_) / (SKY * 1.5)) ** 2 + ((yy - sy_) / (SKY * 0.85)) ** 2
        g = glow * np.exp(-d2 * 3.0)
        col = col * (1 - g[:, None]) + m["sunc"] * g[:, None]
        lab = broken(lab_of(*col), h1, h2, h3, amt)
        if layer == 2:  # the accents lean to rose and gold low down, to clear blue high up
            lab[:, 0] += 0.035
            lab[:, 1] += 0.012 * (1 - alt)
        flow = (noise2(x / 520.0, yy / 240.0 + t * 0.012, 5) - 0.5) * 0.7 * np.clip(
            alt * 2.2, 0.15, 1
        ) - 0.05
        size = 0.7 + 0.8 * h4
        al = a0 * env.shown(v.sx(x), ln, h1) * ok
        M.add(x, yy, flow, ln * size, wd * size, np.clip(_rgb(lab), 0, 1), al, kind, ids)
    # the sun: a soft light, and a disc of a few loaded touches
    if float(m["night"]) < 0.8 and glow > 0.05 and sy_ < YH + 30:
        k = np.arange(7)
        M.add(
            sx_ + 0 * k,
            sy_ + 0 * k,
            0.4 * k,
            [420, 300, 200, 130, 80, 60, 50],
            [330, 240, 160, 110, 70, 50, 44],
            m["sunc"] * 0.3 + 0.7,
            0.10 + 0.05 * k * glow,
            brush.SOFT,
            k + 900,
        )
        j = np.arange(9)
        hj = h01(j, 77)
        M.add(
            sx_ + (hj - 0.5) * 20,
            sy_ + (h01(j, 78) - 0.5) * 18,
            (hj - 0.5) * 1.2,
            30.0,
            15.0,
            np.clip(m["sunc"] * 0.55 + 0.5, 0, 1),
            0.95,
            brush.TACHE,
            j + 950,
        )
    night = float(m["night"])
    if night > 0.35:  # stars, each winking in its own time
        k = np.arange(150)
        hx, hy, hp = h01(k, 31), h01(k, 32), h01(k, 33)
        x = x0 - 100 + hx * (x1 - x0 + 200)
        yy = YH - SKY * (0.25 + 2.0 * hy)
        tw = 0.35 + 0.65 * np.maximum(0, np.sin(t * (0.8 + 2.0 * hp) + TAU * hy)) ** 2
        M.add(
            x,
            yy,
            0.0,
            5.0 + 4 * hp,
            4.0 + 3 * hp,
            (1.0, 0.96, 0.84),
            (night - 0.35) / 0.65 * tw * 0.9,
            brush.SOFT,
            k,
        )


def _rgb(lab):
    from mv.engine.palette import from_oklab

    return from_oklab(lab).astype(np.float32)


def paint_clouds(M: Marks, v: View, env: Env) -> None:
    """Clouds: each a heap of touches, lit above and shaded below, drifting on the wind; long
    bars low in the sky at the ends of the day."""
    m, t = env.mood, env.t
    cover = float(m["cover"]) if env.cloud is None else env.cloud
    x0, y0, x1, _ = v.edges()
    drift = v.x * 1.6 - t * (5.0 + 14.0 * env.wind)
    cell = 520.0
    for band, (alt0, alt1, big) in enumerate(
        ((0.16, 0.42, 0.7), (0.42, 1.0, 1.0), (1.0, 2.2, 1.25))
    ):
        off = drift * (0.6 + 0.25 * band)
        for ci in range(math.floor((x0 + off) / cell) - 1, math.ceil((x1 + off) / cell) + 1):
            key = ci * 613 + band * 97
            if h01(key, 1) > cover * 0.9 + 0.06:
                continue
            cx = (ci + 0.15 + 0.7 * h01(key, 2)) * cell - off
            alt = alt0 + (alt1 - alt0) * h01(key, 3)
            cy = YH - alt * SKY
            if cy < y0 - 260:
                continue
            wide = (170 + 300 * h01(key, 4)) * big
            tall = wide * (0.20 + 0.20 * h01(key, 5)) * (0.55 if alt < 0.42 else 1.0)
            n = int(46 * big + 30)
            k = np.arange(n) + key * 1000
            u, w_, hh = h01(k, 6), h01(k, 7), h01(k, 8)
            px = cx + (u - 0.5) * wide
            dome = np.sqrt(np.clip(1 - ((u - 0.5) * 2) ** 2, 0, 1)) * (
                0.45 + 0.55 * noise1(u * 5 + key, 9)
            )
            up = w_ * dome
            py = cy - up * tall
            shade = np.clip(1.25 - up / np.maximum(dome, 0.05) * 1.1 + (hh - 0.5) * 0.5, 0, 1)
            col = m["cl"] * (1 - shade[:, None]) + m["cd"] * shade[:, None]
            air = np.clip(1 - alt * 1.4, 0, 1) * 0.35  # low clouds take the horizon's colour
            col = col * (1 - air) + sky(m, alt) * air
            order = np.argsort(-up)
            ang = (hh - 0.5) * 0.5
            a = (0.80 - 0.30 * shade) * env.shown(v.sx(px), 70.0, hh)
            M.add(
                px[order],
                py[order],
                ang[order],
                (60 + 60 * w_[order]) * big,
                (26 + 22 * hh[order]) * big,
                np.clip(col[order], 0, 1),
                a[order] if np.ndim(a) else a,
                np.where(hh[order] < 0.4, brush.SOFT, brush.TACHE),
                k[order],
            )


# ---- the far hills ---------------------------------------------------------------------------
RANGES = (
    (7200.0, 560.0, 2600.0, (0.50, 0.55, 0.78), 11),
    (2700.0, 170.0, 900.0, (0.40, 0.56, 0.52), 12),
)


def ridge(X, amp: float, scale: float, seed: int):
    X = np.asarray(X, np.float64)
    return amp * (
        0.18
        + 0.62 * noise1(X / scale, seed)
        + 0.2 * noise1(X / (scale * 0.31), seed + 1)
        + 0.06 * noise1(X / (scale * 0.09), seed + 2)
    )


def paint_hills(M: Marks, v: View, env: Env, ranges=RANGES) -> None:
    m = env.mood
    x0, _y0, x1, _ = v.edges()
    sunx = sun_at(m)[0]
    for Z, amp, scale, base, seed in ranges:
        per = Z / F  # metres a base px
        dx = 11.0 * per
        i = np.arange(
            math.floor((v.x + (x0 - CX - 30) * per) / dx),
            math.ceil((v.x + (x1 - CX + 30) * per) / dx) + 1,
        )
        X = (i + 0.5) * dx
        Xc = env.place(X, v.sx(v.bx(X, Z)), h01(i, 3))
        top = ridge(Xc, amp, scale, seed)
        slope = (ridge(Xc + dx, amp, scale, seed) - ridge(Xc - dx, amp, scale, seed)) / (2 * dx)
        rows = int(amp / per / 9.0) + 2
        for r in range(rows):
            ids = i * 53 + r * 977 + seed * 11
            h1, h2, h3, hy = (h01(ids, s) for s in (1, 2, 3, 4))
            Y = top - (r + 0.6 * hy) * 9.0 * per
            ok = Y > -4 * per
            bx, by = v.bx(X, Z), v.by(np.maximum(Y, 0), Z)
            toward = np.sign(sunx - bx) * np.sign(slope) < 0  # the side that faces the sun
            lab = broken(np.repeat(lab_of(base), len(X), 0), h1, h2, h3, 0.7)
            lab[:, 0] += np.where(toward, 0.05, -0.03) - 0.02 * r / rows
            season = env.season_of(v.sx(bx), h1)
            snow = (season == WINTER) & (r < rows * 0.6)
            lab[snow] = lab[snow] * [0.5, 0.4, 0.4] + [0.47, 0.0, -0.01]
            lab[:, 0] += 0.03 * (noise2(Xc / (scale * 0.07), r * 0.6, seed) - 0.5)
            rgb = lit(
                lab, m, np.where(toward, 0.9, 0.35), np.full(len(X), Z * (0.35 + 0.6 * r / rows))
            )
            a = np.where(ok, 0.95, 0.0) * env.shown(v.sx(bx), 30.0, h1)
            M.add(
                bx,
                by,
                np.arctan(-slope * 0.9) + (h2 - 0.5) * 0.4,
                30.0,
                11.0,
                rgb,
                a,
                brush.TACHE,
                ids,
            )


# ---- the ground ---------------------------------------------------------------------------------
def _rows(limit: float = 1500.0) -> list[tuple[float, float]]:
    out, y = [], YH + 1.5
    while y < limit:
        dy = 1.7 + 0.064 * (y - YH)
        out.append((y + dy / 2, dy))
        y += dy
    return out


ROWS = _rows()
LAT = 0.15  # marks stand on lines across the road this far apart (and on every 2nd, 4th ...)
RIDGE_EVERY = 24.0
# local colours by kind and season (summer, autumn, winter, spring)
_PAL = {
    ROAD: [(0.80, 0.67, 0.53), (0.78, 0.66, 0.50), (0.90, 0.90, 0.95), (0.79, 0.66, 0.54)],
    VERGE: [(0.40, 0.63, 0.27), (0.68, 0.62, 0.30), (0.93, 0.94, 0.98), (0.52, 0.75, 0.34)],
    RIDGE: [(0.44, 0.64, 0.28), (0.66, 0.58, 0.30), (0.92, 0.93, 0.98), (0.54, 0.74, 0.36)],
    MEADOW: [(0.42, 0.66, 0.30), (0.72, 0.64, 0.32), (0.93, 0.94, 0.98), (0.54, 0.76, 0.36)],
    PADDY: [(0.30, 0.62, 0.26), (0.88, 0.72, 0.26), (0.72, 0.66, 0.56), (0.56, 0.80, 0.42)],
    WATER: [(0.36, 0.52, 0.66)] * 4,
    PAVE: [(0.58, 0.56, 0.64), (0.58, 0.56, 0.62), (0.86, 0.87, 0.93), (0.58, 0.56, 0.64)],
    FIELD: [(0.93, 0.82, 0.24), (0.66, 0.52, 0.36), (0.92, 0.93, 0.98), (0.95, 0.86, 0.26)],
    BALLAST: [(0.56, 0.50, 0.50)] * 4,
    FAR: [(0.44, 0.62, 0.40), (0.70, 0.62, 0.36), (0.90, 0.91, 0.96), (0.52, 0.72, 0.44)],
}
PAL = np.stack([lab_of(*_PAL[k]) for k in range(10)])  # (kind, season, 3)
RICE = np.array([0.80, 1.0, 0.30, 0.42])  # how much of a paddy's water the rice covers, by season
FLOWER = lab_of((0.90, 0.24, 0.20), (0.98, 0.86, 0.30), (0.98, 0.96, 0.92), (0.80, 0.50, 0.86))


def zone_of(env: Env, X) -> np.ndarray:
    """Which stretch of the road a place belongs to (index into env.zones)."""
    xs = np.array([z[0] for z in env.zones])
    return np.clip(np.searchsorted(xs, X, side="right") - 1, 0, len(xs) - 1)


def cloud_shadow(env: Env, X, Z):
    """How much sun reaches a place on the land: the shadows of clouds cross it with the wind."""
    cover = float(env.mood["cover"]) if env.cloud is None else env.cloud
    n = noise2((np.asarray(X) - env.t * (3.0 + 9.0 * env.wind)) / 95.0, np.asarray(Z) / 70.0, 21)
    return 1.0 - 0.85 * smooth((n - (0.78 - 0.5 * cover)) / 0.16)


def gust(env: Env, X, Z=0.0):
    """Wind going over the land in waves, 0..1."""
    w = np.sin((np.asarray(X) * 0.21 + np.asarray(Z) * 0.07) - env.t * (1.6 + 2.2 * env.wind))
    w2 = noise2((np.asarray(X) - env.t * 6.0) / 37.0, np.asarray(Z) / 50.0, 8)
    return np.clip(0.5 + 0.5 * w * (0.4 + 0.6 * w2), 0, 1) * (0.25 + 0.75 * env.wind)


def paint_ground(M: Marks, v: View, env: Env) -> None:
    m, t = env.mood, env.t
    x0, _y0, x1, y1 = v.edges()
    sunx, suny = sun_at(m)
    glit = float(m["glow"]) * (1 - float(m["night"])) * (1.0 if suny < YH + 20 else 0.0)
    profiles = [PROFILES[name] for _x, name in env.zones]
    for by, dy in ROWS:
        if by - dy > y1 + 30:
            break
        p = (by - YH) / (YR - YH)
        Z = ZR / p
        per = 1.0 / (SCALE * p)  # metres a base px on this row
        sp = 1.2 * dy + 3.5
        dx = LAT * 2.0 ** round(math.log2(max(sp * per, 1e-6) / LAT))
        i = np.arange(
            math.floor((v.x + (x0 - CX - 40) * per) / dx),
            math.ceil((v.x + (x1 - CX + 40) * per) / dx) + 1,
        )
        kinds_z = np.array([next(k for zl, k in prof if Z <= zl) for prof in profiles])
        for layer in range(2):
            ids = i * 2 + layer + int(round(by * 37)) * 100003
            hx, hy, h1, h2, h3, h4 = (h01(ids, s) for s in (1, 2, 3, 4, 5, 6))
            X = (i + 0.5 * layer + (hx - 0.5) * 0.5) * dx
            bx = v.bx(X, Z)
            sx = v.sx(bx)
            Xp = env.place(X, sx, h4)
            season = env.season_of(sx, h4)
            zi = zone_of(env, Xp)
            kind = kinds_z[zi]
            if Z < 17:  # the road's edges wander
                wob = 1.0 + 0.05 * (noise1(Xp / 2.3, 14) - 0.5) + 0.03 * (h4 - 0.5)
                kind = np.array(
                    [
                        [next(k for zl, k in prof if Z * w_ <= zl) for prof in profiles][q]
                        for w_, q in zip(wob, zi)
                    ]
                )
            for xa, xb, kc in env.cross:
                if Z < 15.4:
                    kind = np.where((Xp > xa) & (Xp < xb), kc, kind)
            if Z > 14:  # banks across the paddies, running away from the road
                cross = np.abs(((Xp + 5.0) % RIDGE_EVERY) - 1.0) < max(0.5, 0.8 * dx)
                kind = np.where((kind == PADDY) & cross, RIDGE, kind)
            yy = by + (hy - 0.5) * dy * 0.9
            lab = PAL[kind, season].copy()
            plot = (
                np.floor((Xp + 5.0) / RIDGE_EVERY) * 7 + (Z > 65) + (Z > 152)
            )  # each field its own tint
            lab[:, 0] += 0.05 * (h01(plot, 41) - 0.5) + 0.04 * (
                noise2(Xp / 9.0, math.log(Z) * 4.0, 17) - 0.5
            )
            lab[:, 2] += 0.035 * (h01(plot, 42) - 0.5)
            sun = cloud_shadow(env, Xp, Z)
            g = gust(env, Xp, Z)
            ang = (h2 - 0.5) * 0.24
            ln = np.full(len(X), sp * (3.0 if layer == 0 else 2.3))
            wd = np.full(len(X), dy * (2.0 if layer == 0 else 1.5))
            br = np.full(len(X), brush.TACHE)
            alpha = np.full(len(X), 0.96)
            # ---- a paddy: water that holds the sky, and rice in rows
            pad = (kind == PADDY) | (kind == WATER)
            glass = np.zeros(len(X), bool)
            if pad.any():
                wet_ = (pad & ((layer == 0) | (h3 > RICE[season])) & (season != AUTUMN)) | (
                    kind == WATER
                )
                rice = pad & ~wet_
                alt = (yy - YH) / SKY * 0.9
                mirror = sky(m, alt) * 0.93 + np.array([0.0, 0.02, 0.03], np.float32)
                wl = lab_of(*np.clip(mirror[wet_], 0, 1))
                wl[:, 0] -= 0.02 + 0.03 * h1[wet_]
                lab[wet_] = wl
                glass = wet_ & (season != WINTER)
                ln[wet_] *= 1.2
                wd[wet_] *= 0.62
                winter_ = wet_ & (season == WINTER)
                lab[winter_] = PAL[VERGE, WINTER]
                lab[rice, 0] += 0.07 * g[rice] - 0.02
                fan = np.arctan2(yy - YH, bx - CX)
                if p > 0.16:  # near enough to see the rows: strokes along them
                    ang = np.where(
                        rice, fan + (h2 - 0.5) * 0.3 + 0.25 * (g - 0.3) * (season != WINTER), ang
                    )
                    ln = np.where(rice, dy * 2.3, ln)
                    wd = np.where(rice, np.maximum(2.2, dy * 0.52), wd)
                # the sun's road on the water
                if glit > 0.05 and layer == 1:
                    w_ = 60.0 + 0.55 * (yy - YH)
                    near = np.exp(-(((bx - sunx) / w_) ** 2))
                    tw = np.sin(t * (2.0 + 4.0 * h1) + TAU * h2) > 0.2
                    on = wet_ & (h3 < 0.75 * near * glit + 0.03 * glit) & tw
                    lab[on] = lab_of(tuple(np.clip(m["sunc"] * 0.5 + 0.55, 0, 1)))
                    sun = np.where(on, 1.0, sun)
                    wd = np.where(on, wd * 0.8, wd)
            # ---- grass: near the camera its blades stand up and lean with the wind
            grass = (kind == VERGE) | (kind == RIDGE) | (kind == MEADOW)
            if grass.any():
                # sun and shade in the grass: yellow-green lights, blue-green and violet darks
                patch = noise2(Xp / 4.5, Z * 1.3, 23) + 0.5 * (h3 - 0.5)
                warm = grass & (patch > 0.62) & (season != WINTER)
                cool = grass & (patch < 0.36) & (season != WINTER)
                lab[warm] += np.array([0.07, 0.012, 0.035], np.float32)
                lab[cool] += np.array([-0.06, 0.012, -0.045], np.float32)
                lab[grass, 0] += 0.06 * g[grass] - 0.02
                if p > 0.55 and layer == 1:
                    blade = grass & (season != WINTER)
                    ang = np.where(blade, -1.57 + 0.5 * (h2 - 0.5) + 0.55 * (g - 0.2), ang)
                    ln = np.where(blade, dy * (1.5 + 1.2 * h1), ln)
                    wd = np.where(blade, np.maximum(2.5, dy * 0.34), wd)
                    yy = np.where(blade, yy - dy * 0.5, yy)
                fl = grass & (h3 > 0.955) & (season != WINTER) & (layer == 1) & (p > 0.3)
                if fl.any():
                    lab[fl] = FLOWER[(ids[fl] // 7) % (2 if season[fl][0] == AUTUMN else 4)]
                    ln = np.where(fl, dy * 0.75, ln)
                    wd = np.where(fl, dy * 0.6, wd)
            road = (kind == ROAD) | (kind == PAVE)
            if road.any():
                lab[road, 0] += 0.03 * (noise2(Xp[road] / 1.7, Z * 3.0, 4) - 0.5)
                ln[road] *= 1.25
                br = np.where(road & (h1 > 0.6), brush.DRY, br)
            lab = broken(lab, h1, h2, h3, 0.75)
            rgb = lit(lab, m, sun, np.full(len(X), Z))
            if glass.any():  # water gives the sky back as it is: the hour's light is already in it
                rgb[glass] = np.clip(_rgb(lab[glass]), 0, 1) * 0.94
            alpha = alpha * (0.88 if layer else 1.0) * env.shown(sx, sp, h1)
            M.add(bx, yy, ang, ln, wd, rgb, alpha, br, ids)


# ---- things on the land ------------------------------------------------------------------------
def put(
    M: Marks,
    v: View,
    env: Env,
    th: dict,
    X: float,
    Z: float,
    s: float = 1.0,
    flip: float = 1.0,
    state: int = 0,
    alpha: float = 1.0,
    key: int = 0,
    up: float = 0.0,
) -> None:
    """Stand a thing (bo/things.py) at a place and a depth, under the hour's light, in the
    wind. state 1 or 2: it belongs to the first or the second state of a change being painted
    across the frame, and only its marks on that side of the front are laid."""
    m = env.mood
    k = F / Z
    n = len(th["x"])
    ids = np.arange(n) + key * 100003
    hh = h01(ids, 9)
    lx = th["x"] * s * flip
    g = gust(env, X + lx, Z)
    sway = th["sway"] * (g - 0.22) * 0.34 * s
    bx = v.bx(X + lx + sway, Z)
    by = v.by(th["y"] * s + up, Z) + th["sway"] * np.abs(g - 0.22) * 0.05 * s * k
    sx = v.sx(bx)
    a = th["a"] * alpha * env.shown(sx, th["ln"] * s * k, hh)
    if state:
        a = a * (env.side(sx, hh) == (state == 2))
    rgb = lit(th["lab"], m, th["sun"] * cloud_shadow(env, X, Z), np.full(n, Z))
    night = float(smooth((float(m["night"]) - 0.25) / 0.45))
    if night > 0 and th["on"].any():
        on = (th["on"] * night)[:, None]
        rgb = rgb * (1 - on) + np.clip(_rgb(th["lit"]), 0, 1) * on
    ang = th["ang"] if flip > 0 else math.pi - th["ang"]
    M.add(
        bx,
        by,
        ang - sway * 0.25,
        th["ln"] * s * k,
        th["wd"] * s * k,
        rgb,
        a,
        th["br"].astype(np.int32),
        ids,
    )


def lamp_light(
    M: Marks,
    v: View,
    env: Env,
    X: float,
    Z: float,
    Y: float = 5.5,
    power: float = 1.0,
    col=(1.0, 0.84, 0.52),
    key: int = 0,
) -> None:
    """What a lamp gives at night: a halo, a pool of light on the ground, and on wet ground its
    long reflection."""
    night = float(smooth((float(env.mood["night"]) - 0.3) / 0.4)) * power
    if night <= 0.01:
        return
    k = F / Z
    bx, by, gy = float(v.bx(X, Z)), float(v.by(Y, Z)), float(v.by(0.0, Z))
    plus = skia.BlendMode.kPlus
    M.add(
        [bx, bx, bx],
        [by, by, gy + 0.2 * k],
        0.0,
        [3.4 * k, 1.3 * k, 4.6 * k],
        [3.0 * k, 1.2 * k, 0.9 * k],
        col,
        np.array([0.16, 0.42, 0.18]) * night,
        brush.SOFT,
        [key * 5 + 1, key * 5 + 2, key * 5 + 3],
        mode=plus,
    )
    if env.wet > 0.05:
        j = np.arange(7)
        hj = h01(j + key * 11, 3)
        tw = 0.6 + 0.4 * np.sin(env.t * (2.0 + 3.0 * hj) + 6 * hj)
        M.add(
            bx + (hj - 0.5) * 0.5 * k,
            gy + (0.15 + 0.22 * j) * k,
            0.0,
            (0.9 - 0.08 * j) * k,
            0.07 * k,
            col,
            0.5 * env.wet * night * tw,
            brush.DRY,
            j + key * 5 + 10,
            mode=plus,
        )


def scenery(v: View, env: Env) -> list[tuple[float, object]]:
    """Everything that stands along the road within sight: [(depth, fn(M))], unsorted."""
    out = []
    states = [(0, env.shift, env.season)]
    if env.season2 is not None or env.shift2 is not None:
        states = [
            (1, env.shift, env.season),
            (
                2,
                env.shift if env.shift2 is None else env.shift2,
                env.season if env.season2 is None else env.season2,
            ),
        ]
    names = [name for _x, name in env.zones]
    xs = np.array([z[0] for z in env.zones])
    for state, shift, season in states:
        for name in dict.fromkeys(names):
            for gen, z0, z1, pitch, prob, salt, *flag in SCATTER.get(name, ()):
                a, b = v.span(z1, 30.0)
                k = np.arange(math.floor((a + shift) / pitch), math.ceil((b + shift) / pitch) + 1)
                ids = k * 977 + salt * 31337
                hp, hx, hz, hu = (h01(ids, s) for s in (1, 2, 3, 4))
                Xc = (k + 0.15 + 0.7 * hx) * pitch
                zone = np.clip(np.searchsorted(xs, Xc, side="right") - 1, 0, len(xs) - 1)
                for q in np.flatnonzero((hp < prob) & (np.array(names)[zone] == name)):
                    Z = z0 + (z1 - z0) * float(hz[q])
                    X = float(Xc[q]) - shift
                    if abs(X - v.x) * F / Z > CX / v.zoom + 30 * F / Z:
                        continue
                    th = gen(int(ids[q] % 100000), season, float(hu[q]))
                    if th is None:
                        continue
                    f = 1.0 if (hu[q] > 0.5 or flag) else -1.0
                    out.append(
                        (
                            Z,
                            lambda M, th=th, X=X, Z=Z, key=int(ids[q]), state=state, f=f: put(
                                M, v, env, th, X, Z, flip=f, state=state, key=key
                            ),
                        )
                    )
                    if flag and state != 2:
                        out.append(
                            (
                                Z - 0.01,
                                lambda M, X=X, Z=Z, key=int(ids[q]): lamp_light(
                                    M, v, env, X + 0.7, Z, key=key
                                ),
                            )
                        )
    return out


def paint(
    c: skia.Canvas, v: View, env: Env, cast=(), under: float = 1.0, edge: float | None = None
) -> int:
    """The whole picture of one frame. cast: [(depth, fn(M))] that the film adds (people,
    vehicles, set pieces, what is in the air)."""
    paint_under(c, v, env, under, edge)
    M = Marks()
    paint_sky(M, v, env)
    paint_clouds(M, v, env)
    paint_hills(M, v, env)
    paint_ground(M, v, env)
    for _z, fn in sorted(scenery(v, env) + list(cast), key=lambda q: -q[0]):
        fn(M)
    return M.lay(c, v)


# ---- the frame ------------------------------------------------------------------------------
_WEAVE = None


def weave() -> skia.Image:
    """The cloth under the paint: it shows where the marks leave the ground bare, and a little
    everywhere."""
    global _WEAVE
    if _WEAVE is None:
        rng = np.random.default_rng(7)
        yy, xx = np.mgrid[0:H, 0:W]
        g = 0.5 * np.sin(xx * 2.2) * np.sin(yy * 2.2) + 0.55 * rng.normal(0, 1, (H, W))
        g = np.clip(232 + 9.0 * g, 0, 255).astype(np.uint8)
        _WEAVE = skia.Image.fromarray(
            np.ascontiguousarray(np.dstack([g, g, g, np.full_like(g, 255)]))
        )
    return _WEAVE


def new_canvas() -> tuple[skia.Surface, skia.Canvas]:
    s = skia.Surface(W, H)
    c = s.getCanvas()
    c.clear(skia.Color4f(*GROUND, 1.0))
    return s, c


def finish(s: skia.Surface, scale: float = 1.0, after=None) -> np.ndarray:
    """The cloth's weave over the paint, the two black bars, what goes on the bars (after: the
    lyric line), and the frame as (h, w, 3)."""
    c = s.getCanvas()
    c.drawImage(
        weave(), 0, 0, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kMultiply)
    )
    black = skia.Paint(Color=skia.ColorBLACK)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, BAR), black)
    c.drawRect(skia.Rect.MakeXYWH(0, H - BAR, W, BAR), black)
    if after is not None:
        after(c)
    img = s.makeImageSnapshot()
    if scale != 1.0:
        small = skia.Surface(round(W * scale), round(H * scale))
        small.getCanvas().scale(scale, scale)
        small.getCanvas().drawImage(img, 0, 0, brush.LINEAR)
        img = small.makeImageSnapshot()
    return np.asarray(img.toarray(colorType=skia.kRGBA_8888_ColorType))[..., :3].copy()
