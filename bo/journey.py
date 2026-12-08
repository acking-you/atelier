"""The first take, 0 to 36.21 s: the dawn painted on bare cloth; the camera comes down to the
paddies; a boy of eight with a kite on his back and his yellow dog; a red dragonfly; he runs
after it along the ridge, leaps the ditch on 14.19, and it leaves him over the fields; he walks
on, the country opens into the road out of the village, he takes the kite off his back, runs it
up into the sunrise, and stands under it.

One take (bo/road.py): the camera travels with him and never cuts. He and the dog are puppets
from their kits (bo/kit.py), a new pose at every frame.
"""

from __future__ import annotations

import math

import numpy as np
import skia

from bc.ink.figure import Pose, mixp

from . import dabs
from .actor import Light, cast
from .kit import BOY, Mover, dog, figure, keyed
from .layers import Cut
from .opening import title
from .road import Band, Cam, Far, Ground, Placed, World
from .scene import Take
from .stage import ease, motif, seg, stack
from .tableau import Scene, kept

T0, T1 = 0.0, 36.2161
BEAT = 0.5555556
TAU = 2 * math.pi
H_BOY = 1.22
T_LEAP = (14.19, 14.75)  # off the ground over the ditch
DITCH = 15.0  # where it is, m along the road
RIDGE = dict(P=125.0, yh=749.0, yr=965.0)  # the ridge study: px a metre, horizon, footpath
ROAD = dict(P=193.0, yh=648.0, yr=1134.0)  # the road out of the village
VEIL = (22.4, 25.6)  # the road is painted in ahead of him


# ---- the pictures ------------------------------------------------------------------------------
def _flat(m: np.ndarray) -> np.ndarray:
    return np.zeros(m.shape[:2], np.float32)


def ridge_ditch() -> tuple:
    m = motif("vil_ridge_mid")
    return m, _flat(m)


def ridge_plain() -> tuple:
    """The ridge study with its ditch filled in from the ridge beside it."""
    m = motif("vil_ridge_mid").copy()
    h, w = m.shape[:2]
    y0 = int(0.655 * h)
    a, b, wd = int(0.40 * w), int(0.20 * w), int(0.20 * w)
    k = np.clip(np.minimum(np.arange(wd), wd - 1 - np.arange(wd)) / (0.05 * w), 0, 1)
    k = (k * k * (3 - 2 * k))[None, :, None]
    m[y0:, a : a + wd] = (m[y0:, a : a + wd] * (1 - k) + m[y0:, b : b + wd] * k).astype(np.uint8)
    return m, _flat(m)


def dawn_sky() -> tuple:
    """The far picture of the whole take: the sky before sunrise above the ridge study's sky,
    hills and far fields, for a camera that comes down from it."""
    m = stack(motif("road_dawn_a"), motif("vil_ridge_mid"))
    return m, _flat(m)


def road_study() -> tuple:
    from .layers import depth

    return motif("anchor_road"), depth("anchor_road")


ROAD_CUTS = (
    Cut("pole", (0.245, 0.0, 0.305, 0.76), lift=0.03, hide=()),
    Cut("pole2", (0.83, 0.0, 0.885, 0.77), lift=0.03, hide=()),
)
SKY_H = 2 * 1350 - 215  # the tall canvas of the far picture


def far_dawn(x0: float = 22.0) -> Far:
    return Far("dawn", dawn_sky, RIDGE["P"], SKY_H - 1350 + RIDGE["yh"], x0=x0, size=(2400, SKY_H))


def ground_ridge(x0: float = 0.0) -> Ground:
    return Ground(
        "ridge", ridge_plain, **RIDGE, x0=x0, sweep=(0.12, 1.0), seed=4,
        bands=(Band(790, 0.30, 8, 2.0), Band(884, 0.62, 8, 4.0), Band(940, 1.0, 12),
               Band(1084, 1.2, 14, 5.0)),
    )  # fmt: skip


def ground_road(x0: float = 34.0) -> Ground:
    return Ground(
        "road", road_study, **ROAD, x0=x0, cuts=ROAD_CUTS, seed=5, span=(0.0, 0.86),
        bands=(Band(672, 0.14, 8), Band(763, 0.33, 8, 2.0), Band(864, 0.58, 8, 3.0),
               Band(990, 1.0, 12), Band(1236, 1.14, 14, 5.0)),
    )  # fmt: skip


def world() -> World:
    def make():
        ridge = ground_ridge()
        still = tuple(Band(b.top, b.pace, b.soft) for b in ridge.bands)
        ditch = Ground("ditch", ridge_ditch, **RIDGE, x0=DITCH, bands=still, seed=3)
        placed = [
            # the ditch, laid into the bank and into the paddy before it
            Placed("ditch", (0.38, 0.692, 0.62, 0.803), DITCH, 0.999, on="ridge"),
            Placed("ditch", (0.38, 0.803, 0.62, 1.0), DITCH, 1.2, on="ridge"),
        ]
        for k, x in enumerate((31.0, 43.5, 56.0)):  # a pole every dozen metres along the road
            placed.append(Placed("road", "pole", x + 2.8, 0.60, flip=k % 2 == 1))
        return World(far_dawn(), [ridge, ditch, ground_road()], placed)

    return kept("journey1", make, 4)


# ---- who goes ------------------------------------------------------------------------------------
HERO = Mover(
    BOY,
    H_BOY,
    DITCH - 0.45,
    T_LEAP[0],
    [
        (0.0, 0.0), (9.75, 0.0), (10.5, 2.5), (16.42, 2.5), (17.5, 0.0), (18.7, 0.0), (19.5, 1.0),
        (26.9, 1.0), (27.6, 2.3), (30.3, 2.3), (31.3, 1.0), (33.4, 1.0), (34.5, 0.0),
    ],
    run=((0.0, 0.0), (9.75, 0.0), (10.3, 1.0), (16.6, 1.0), (17.3, 0.0), (26.9, 0.0), (27.5, 1.0),
         (30.3, 1.0), (31.1, 0.0)),
    cadence=1.5,
)  # fmt: skip


def dog_x(t: float) -> float:
    """The dog: behind him, past him after the ditch, waiting where he stops, then about him."""
    k = keyed([(0, -1.3), (9.9, -1.3), (11.0, -1.9), (14.6, -1.7), (17.2, 1.9), (19.5, 1.9),
               (22.0, 1.3), (27.0, 1.2), (28.2, -1.6), (31.5, -1.5), (34.8, 1.1)], t)  # fmt: skip
    return HERO.x(t) + k


def cam_at(t: float) -> Cam:
    follow = sum(HERO.x(t + d) for d in np.linspace(-0.45, 0.45, 7)) / 7
    lead = keyed([(0.0, 1.6), (9.75, 2.8), (17.6, -0.6), (24.0, 0.8), (30.0, -0.3), (36.2, 0.5)], t)
    m = keyed([(0.0, 165.0), (21.8, 165.0), (27.2, 226.0)], t)
    feet = keyed([(1.6, 2060.0), (9.4, 806.0), (21.8, 806.0), (27.2, 862.0)], t)
    return Cam(follow + lead, m, feet)


# ---- the kite ------------------------------------------------------------------------------------
def kite(c: skia.Canvas, x: float, y: float, s: float, turn: float, t: float) -> None:
    """A diamond kite s px long with a tail of ribbons, its nose turned by turn."""
    c.save()
    c.translate(x, y)
    c.rotate(math.degrees(turn))
    red, gold, blue, pale = (
        (0.86, 0.22, 0.18),
        (0.98, 0.80, 0.26),
        (0.30, 0.52, 0.82),
        (1, 0.95, 0.8),
    )
    top, bot, lf, rt = (0, -0.55 * s), (0, 0.45 * s), (-0.36 * s, -0.12 * s), (0.36 * s, -0.12 * s)
    for k, (a, b, col) in enumerate(
        ((top, lf, red), (top, rt, gold), (lf, bot, gold), (rt, bot, blue))
    ):
        path = skia.Path()
        path.moveTo(0, -0.12 * s)
        path.lineTo(*a)
        path.lineTo(*b)
        path.close()
        c.drawPath(path, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*col, 0.96)))
        mx, my = (a[0] + b[0]) / 3, (a[1] + b[1] - 0.12 * s) / 3
        dabs.dab(c, mx - 0.07 * s, my, mx + 0.07 * s, my + 0.02 * s, 0.10 * s, col, 31 + k, 0.7)
    pen = skia.Paint(
        AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(1.2, 0.02 * s),
        Color4f=skia.Color4f(0.36, 0.26, 0.2, 0.9),
    )  # fmt: skip
    c.drawLine(*top, *bot, pen)
    c.drawLine(*lf, *rt, pen)
    px, py = bot  # the tail: three ribbons on a line that swings
    for k in range(1, 9):
        nx = bot[0] + 0.10 * s * math.sin(t * 3.1 + k * 0.9) * k / 3
        ny = bot[1] + 0.13 * s * k
        if k % 3 == 0:
            dabs.dab(c, nx - 0.09 * s, ny, nx + 0.09 * s, ny + 0.03 * s, 0.07 * s, pale, 40 + k)
        c.drawLine(px, py, nx, ny, pen)
        px, py = nx, ny
    c.restore()


LEAP = Pose(lf=(0.80, 0.30), rf=(-0.72, 0.42), la=0.25, ra=-0.9, lean=0.22, pu=-0.02,
            lh=(-0.75, -0.25, 0.0), rh=(0.85, 0.15, 0.0))  # fmt: skip
T_TAKE, T_UP = 25.9, 27.5  # he takes the kite off his back; it leaves his hand


def kite_at(t: float, J: dict, px: float) -> tuple:
    """Where the kite is from his ground point, in his own px (x to his front, y down), how
    large, and how it is turned."""
    if t < T_TAKE:  # on his back
        bx, by = J["chest"]
        return bx - 0.13 * px, by + 0.02 * px, 0.34 * px, 0.25
    hx, hy = J["wrr"]
    if t < T_UP:  # in his hand, held up
        return hx + 0.02 * px, hy - 0.16 * px, 0.34 * px, 0.18
    u = seg(t, T_UP, 31.5)
    e = 1 - (1 - u) ** 2.2
    sway = 0.10 * math.sin(t * 1.3) + 0.05 * math.sin(t * 2.9)
    return (
        hx - (1.3 + 1.9 * e + 0.5 * sway) * px,
        hy - (0.4 + 1.75 * e + 0.12 * math.sin(t * 0.9)) * px,
        (0.34 + 0.10 * e) * px,
        -0.35 + 0.5 * sway,
    )


# ---- the take ------------------------------------------------------------------------------------
def _one(t: float, scale: float) -> Take:
    w = world()
    cam = cam_at(t)
    here = "ridge" if t < VEIL[1] else "road"
    veil = None
    if VEIL[0] < t < VEIL[1]:
        veil = ("road", ease(seg(t, *VEIL)))
    laid = seg(t, 0.35, 8.2) ** 0.85
    st = here
    light = Light(side=1.0, shadow=0.26, lay=0.9)
    shown = ease(seg(laid, 0.93, 1.0))
    tint = (1.0, 0.95, 0.88)
    things = []
    # he: his row is the ridge's footpath, then the road
    hx, hy, hm = w.spot(cam, HERO.x(t), 1.0, st)
    px = H_BOY * hm
    hop = 0.0
    if T_LEAP[0] <= t < T_LEAP[1]:
        hop = 0.42 * math.sin(math.pi * seg(t, *T_LEAP))
    look_up = ease(seg(t, 31.4, 33.0))  # he watches the kite
    pose = HERO.pose(t)
    if hop > 0:  # over the ditch: the legs flung apart, the arms out
        k = math.sin(math.pi * seg(t, *T_LEAP)) ** 0.7
        pose = mixp(pose, LEAP.but(face=1.0), 0.85 * k)
    if T_TAKE - 0.5 <= t:  # the near hand reaches back for the kite, then holds its line up
        k = ease(seg(t, T_TAKE - 0.5, T_TAKE)) * (1 - 0.35 * ease(seg(t, T_UP, T_UP + 1.0)))
        pose = HERO.pose(t, hold="r").but(rh=(0.25 * k, -0.97 + 1.62 * k, 0.0))
        pose = pose.but(face=1.0)
    pose = pose.but(hp=pose["hp"] - 0.5 * look_up)

    def hero(c):
        if shown <= 0:
            return
        cast(c, hx, hy, px, light)

        def back(cc, J, p):
            if t < T_TAKE:
                kx, ky, ks, kt = kite_at(t, J, p)
                kite(cc, kx, ky, ks, kt, t)

        def hold(cc, J, p):
            if T_TAKE <= t < T_UP:
                kx, ky, ks, kt = kite_at(t, J, p)
                kite(cc, kx, ky, ks, kt, t)

        J = figure(BOY).draw(
            c, hx, hy - hop * hm, px, pose, head="head_hat", tint=tint, alpha=shown, behind=back,
            hold=hold,
        )  # fmt: skip
        if t >= T_UP:  # the kite on its line
            jx, jy = J["wrr"]
            rel = {k: ((v[0] - hx), (v[1] - (hy - hop * hm))) for k, v in J.items()}
            kx, ky, ks, kt = kite_at(t, rel, px)
            kx, ky = hx + kx, hy + ky
            line = skia.Path()
            line.moveTo(jx, jy)
            line.quadTo((jx + kx) / 2, (jy + ky) / 2 + 0.25 * abs(kx - jx), kx, ky)
            c.drawPath(
                line,
                skia.Paint(
                    AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.6,
                    Color4f=skia.Color4f(0.95, 0.93, 0.86, 0.75),
                ),
            )  # fmt: skip
            kite(c, kx, ky, ks, kt, t)

    things.append((1.0, hero))
    # the dog, a little nearer the eye than he is
    dx, dy, dm = w.spot(cam, dog_x(t), 1.04, st)
    dpx = 0.46 * dm
    d_run = keyed([(0, 0), (9.9, 0), (10.6, 1), (17.0, 1), (17.6, 0), (27.2, 0), (27.8, 1),
                   (31.0, 1), (31.8, 0)], t)  # fmt: skip
    sit = keyed([(0, 1.0), (8.6, 1.0), (9.3, 0.0), (17.6, 0.0), (18.2, 1.0), (19.2, 1.0),
                 (19.7, 0.0), (34.6, 0.0), (35.4, 1.0)], t)  # fmt: skip
    d_hop = 0.0
    if abs(dog_x(t) - DITCH) < 0.9 and 12.0 < t < 18.0:
        d_hop = 0.45 * math.sin(math.pi * (dog_x(t) - DITCH + 0.9) / 1.8)

    def hound(c):
        if shown <= 0:
            return
        cast(c, dx - 0.3 * dpx, dy, dpx * 0.9, light, wide=0.7)
        face = -1.0 if 17.6 < t < 19.4 or t > 34.9 else 1.0  # it looks back at him
        dog().draw(
            c, dx, dy, dpx, t, dist=lambda q: dog_x(q) / 0.46, sit=sit, face=face, tint=tint,
            step=0.2778 * (1 - 0.45 * d_run), hop=d_hop, alpha=shown,
        )  # fmt: skip

    things.append((1.04, hound))
    # the dragonfly: by him, then ahead of him and above, and away over the field
    if 6.5 < t < 19.2:
        away = ease(seg(t, 16.6, 18.9))
        near = ease(seg(t, 6.5, 8.0))
        fx = HERO.x(t) + 0.9 + 1.4 * ease(seg(t, 9.2, 10.2)) + 6.0 * away
        fx += 0.14 * math.sin(t * 5.1) + 0.08 * math.sin(t * 1.7)
        fy = (
            1.25
            + 0.5 * (1 - near)
            + 3.0 * away
            + 0.13 * math.sin(t * 2.3)
            + 0.05 * math.sin(t * 7.7)
        )
        sx, sy, sm = w.spot(cam, fx, 1.0, st)

        def fly(c):
            dabs.dragonfly(c, sx, sy - fy * sm, 0.27 * sm, t)

        things.append((1.02, fly))
    speed = (cam_at(t + 1 / 60).x - cam_at(t - 1 / 60).x) * 30
    T = w.take(t, scale, cam, here, things, veil=veil, laid=laid, speed=speed)
    with T.draw() as c:
        title(c, ease(seg(t, 3.08, 4.4)) * (1 - ease(seg(t, 8.0, 9.0))))
        fade = 1 - ease(seg(t, 0.0, 1.1))
        if fade > 0:
            c.drawPaint(skia.Paint(Color4f=skia.Color4f(0, 0, 0, fade)))
    return T


def take(t: float, scale: float = 1.0) -> Take:
    return _one(t, scale)


def ready() -> None:
    w = world()
    w.far.back()
    for g in w.grounds:
        g.back()
    figure(BOY)
    dog()


SHOTS = [Scene(T0, "journey1", take, prep=ready)]
