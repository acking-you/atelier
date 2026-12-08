"""The last take, 278.08 s (the hit) to the end: the child runs off the footbridge and the man
after him, back along the road of his life (the ginkgo avenue, the school wall, the road out of
the village, each painted in ahead of them while they run) until they are on the ridge between
the paddies at sunrise and the man can run no more. The child goes on a little way, turns,
waves with his whole arm, runs into the light and is gone. The man looks at the hat in his
hand and puts it on; the owner's line is written into the sky; he walks on, and the camera goes
up to the sky the film began with.

One take (bo/road.py), the two of them puppets from their kits (bo/kit.py). It takes the place of
version 8's eight shots of the same events, whose figures were drawings played three or four
frames each and whose hat went on in a change of picture.
"""

from __future__ import annotations

import math

import skia

from . import air, dabs
from .actor import Light, cast
from .field import CAPTION_T0, caption
from .journey import far_dawn, ground_ridge, ground_road
from .kit import BOY, MAN, Mover, figure, keyed
from .road import Band, Cam, Ground, Placed, World
from .scene import Take
from .stage import W, ease, glow, seg
from .tableau import Scene, kept

T0, END = 278.0828, 337.49  # from the hit: the child runs off the footbridge
BEAT = 0.5555556
TAU = 2 * math.pi
H_BOY, H_MAN = 1.22, 1.76
SIDE = dict(P=187.0, yh=760.0, yr=1161.0)  # the avenue and the school wall, seen side on
BRIDGE = dict(P=130.0, yh=540.0, yr=902.0)  # the footbridge at night
VEILS = (
    ("ginkgo", 280.56, 0.6),
    ("school", 282.80, 0.6),
    ("road", 285.02, 0.6),
    ("ridge", 287.3, 1.4),
)
T_BACK, T_ON = 291.2, 297.0  # the child looks back at him; and goes on
RUN = 2.8  # m/s: as fast as a child of eight runs with his feet under him
T_TURN, T_WAVE, T_OFF, T_GONE = 304.75, 306.4161, 310.3, 312.0
T_HAT = CAPTION_T0  # the hat is on as the line begins


def _side(study: str):
    def make():
        from .layers import depth
        from .stage import motif

        return motif(study), depth(study)

    make.__qualname__ = f"side_{study}"
    return make


def world() -> World:
    def make():
        whole = (Band(0, 1.0, 0),)
        bridge = Ground("bridge", _side("anchor_overpass"), **BRIDGE, x0=5.0, seed=8, bands=whole)
        ginkgo = Ground(
            "ginkgo", _side("road_ginkgo_side"), **SIDE, seed=6,
            bands=(Band(0, 0.80, 0), Band(950, 1.0, 12)), span=GINKGO_SPAN,
        )  # fmt: skip
        school = Ground(
            "school", _side("road_school_side"), **SIDE, seed=7,
            bands=(Band(0, 0.84, 0), Band(955, 1.0, 10)), span=(0.22, 0.84),
        )  # fmt: skip
        placed = [Placed("road", "pole", x, 0.60, flip=k % 2 == 1) for k, x in enumerate((24, 34))]
        grounds = [bridge, ginkgo, school, ground_road(22.0), ground_ridge(30.0)]
        return World(far_dawn(44.0), grounds, placed)

    return kept("journey2", make, 4)


# ---- who goes ------------------------------------------------------------------------------------
CHILD = Mover(
    BOY, H_BOY, 0.0, T0,
    [(T0, 0.0), (T0 + 0.5, RUN), (287.4, RUN), (288.4, 1.8), (289.6, 1.0), (290.6, 0.0),
     (T_ON + 0.3, 0.0), (T_ON + 1.0, 1.0), (298.8, 1.0), (299.8, 0.0), (T_OFF + 0.2, 0.0),
     (T_OFF + 0.9, RUN), (313.0, RUN)],
    run=((T0, 1.0), (288.0, 1.0), (289.0, 0.0), (T_OFF + 0.2, 0.0), (T_OFF + 0.7, 1.0)),
    cadence=1.5,
)  # fmt: skip
MANM = Mover(
    MAN, H_MAN, -2.6, T0,
    [(T0, 0.0), (T0 + 0.35, 0.0), (T0 + 1.0, RUN), (286.6, RUN), (288.0, 1.4), (289.4, 0.0),
     (296.8, 0.0), (297.4, 0.8), (298.6, 0.8), (299.3, 0.0), (325.3, 0.0), (326.2, 0.9),
     (END, 0.9)],
    run=((T0, 1.0), (286.8, 1.0), (288.0, 0.0)),
    phase=0.5,
)  # fmt: skip


def cam_at(t: float) -> Cam:
    c, m = CHILD.x(t), MANM.x(t)
    mid = (c + m) / 2
    # with the two of them as they run; between them; toward the child as he waves; back to the
    # man for the hat; on with him; and up
    spots = [(c + m) / 2 + 1.2, mid + 0.3, c - 0.46 * (c - m), m + 0.9, m + 1.2]
    keys = [(T0, 0.0), (287.6, 0.0), (291.5, 1.0), (303.5, 1.0), (308.0, 2.0), (313.2, 2.0),
            (317.6, 3.0), (325.3, 3.0), (328.5, 4.0)]  # fmt: skip
    u = keyed(keys, t)
    k = min(int(u), len(spots) - 2)
    px = spots[k] + (spots[k + 1] - spots[k]) * (u - k)
    near = min(185.0, 1380.0 / max(1.0, CHILD.x(308.0) - MANM.x(308.0)))  # both stay in frame
    zoom = keyed([(T0, 132.0), (287.6, 132.0), (291.5, 148.0), (308.0, near), (313.2, near),
                  (317.6, 200.0), (330.0, 160.0)], t)  # fmt: skip
    zoom *= 1.0 + 0.05 * seg(t, 317.6, 325.3)  # slowly nearer while the line is written
    zoom *= 1.0 + 0.05 * seg(t, 308.0, 313.2)  # and while he waves
    feet = keyed([(T0, 842.0), (329.5, 842.0), (334.8, 2080.0)], t)
    return Cam(px, zoom, feet)


def ground_at(t: float) -> tuple:
    """The ground they are on, and the one being painted in ahead of them (with how far)."""
    here, veil = "bridge", None
    for name, t0, d in VEILS:
        if t >= t0 + d:
            here = name
        elif t > t0:
            veil = (name, ease(seg(t, t0, t0 + d)))
    return here, veil


def _turned(t: float, flips: tuple, d: float = 0.17) -> float:
    """Which way someone faces (+1 right), turning on the spot at each of the times."""
    f = 1.0
    for k, tf in enumerate(flips):
        to = -1.0 if k % 2 == 0 else 1.0
        f = f + (to - f) * seg(t, tf, tf + d)
    return f


TINT = {"bridge": (0.86, 0.90, 1.08), "ginkgo": (1.0, 0.90, 0.78), "school": (1.0, 0.99, 0.97),
        "road": (1.0, 0.95, 0.88), "ridge": (1.0, 0.95, 0.88)}  # fmt: skip
GINKGO_SPAN = (0.13, 0.84)  # between two trunks at either end
GINKGO = [(0.98, 0.80, 0.22), (0.95, 0.70, 0.18), (1.0, 0.86, 0.35), (0.90, 0.62, 0.16)]


def _man_pose(t: float):
    """Running with the hat in his hand; spent, hands on his knees; upright; the hat looked at,
    lifted, put on."""
    base = MANM.pose(t, hold="r")
    spent = ease(seg(t, 289.2, 290.4)) * (1 - ease(seg(t, 294.6, 296.2)))
    pant = math.sin(TAU * (t - 289.0) / (2 * BEAT))  # a breath to two beats
    look = ease(seg(t, 314.3, 315.6)) * (1 - ease(seg(t, T_HAT - 0.2, T_HAT + 0.8)))
    lift = ease(seg(t, T_HAT - 0.75, T_HAT)) * (1 - ease(seg(t, T_HAT + 0.1, T_HAT + 1.0)))
    # the hat hand: by his side as he runs, on his knee when spent, before his chest, at his head
    hand = (0.10, -0.90)
    hand = _mix(hand, (0.42, -0.62), spent)
    hand = _mix(hand, (0.55, -0.30), look)
    hand = _mix(hand, (0.20, 0.52), lift)
    pose = base.but(
        rh=(hand[0], hand[1], 0.0),
        lean=base["lean"] + spent * (0.50 + 0.03 * pant),
        pu=base["pu"] - 0.10 * spent,
        hp=base["hp"] + 0.35 * spent + 0.30 * look,
    )
    if spent > 0:
        lh = base["lh"]
        pose = pose.but(lh=_mix((lh[0], lh[1]), (0.34, -0.60), spent) + (0.0,))
    if t > T_GONE + 0.6:
        pose = pose.but(face=1.0)
    return pose, lift


def _mix(a, b, k):
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def take(t: float, scale: float = 1.0) -> Take:
    w = world()
    cam = cam_at(t)
    here, veil = ground_at(t)
    tint = TINT[veil[0] if veil and veil[1] > 0.5 else here]
    light = Light(side=1.0, shadow=0.26, lay=0.9)
    things = []
    # the child
    cx, cy, cm = w.spot(cam, CHILD.x(t), 1.0, here)
    cpx = H_BOY * cm
    gone = ease(seg(t, 311.2, T_GONE))
    face = _turned(t, (T_BACK, T_ON, T_TURN, T_OFF))  # he looks back at the man, twice
    wave = ease(seg(t, T_WAVE - 0.3, T_WAVE)) * (1 - ease(seg(t, T_OFF - 0.35, T_OFF)))
    cpose = CHILD.pose(t, hold="r" if wave > 0 else "", face=face)
    if wave > 0:  # his whole arm, over his head, side to side on the beat
        s = math.sin(TAU * (t - T_WAVE) / BEAT)
        cpose = cpose.but(rh=(0.10 * wave + 0.48 * s * wave, -0.97 + 1.90 * wave, 0.0))

    # he waves with all of him: up on his toes and off the ground on every beat
    hop = 0.07 * cm * wave * abs(math.sin(math.pi * (t - T_WAVE) / BEAT))

    def child(c):
        if gone >= 1:
            return
        cast(c, cx, cy, cpx, light)
        figure(BOY).draw(c, cx, cy - hop, cpx, cpose, head="head", tint=tint, alpha=1 - gone)

    things.append((1.0, child))
    # the man, a little nearer the eye
    mx, my, mm = w.spot(cam, MANM.x(t), 1.03, here)
    mpx = H_MAN * mm
    mpose, lift = _man_pose(t)
    hatted = t >= T_HAT

    def man(c):
        cast(c, mx, my, mpx, light)
        f = figure(MAN)

        def hold(cc, J, p):
            if hatted:
                return
            hx, hy = J["wrr"]
            k = 0.21 * p / f.parts["hat"][1]["w"]  # the hat is a child's: small in his hand
            f._lay(cc, "hat", (hx - 0.02 * p, hy - 0.05 * p), (hx - 0.02 * p, hy + 0.05 * p),
                   skia.Paint(AntiAlias=True), fixed=k)  # fmt: skip

        f.draw(c, mx, my, mpx, mpose, head="head_hat" if hatted else "head", tint=tint, hold=hold)

    things.append((1.03, man))
    speed = (cam_at(t + 1 / 60).x - cam_at(t - 1 / 60).x) * 30
    T = w.take(t, scale, cam, here, things, veil=veil, speed=speed)
    with T.draw() as c:
        if t < 281.3:  # the rain of the night he comes from, left behind with the bridge
            a = 1.0 - ease(seg(t, 280.56, 281.2))
            air.rain(c, t, (-300, -100, W + 300, 1180), 120, seed=2, slant=-0.5, alpha=0.32 * a)
            hit = 1 - ease(seg(t, T0, T0 + 0.8))  # the hit: the gathered light lets go
            if hit > 0:
                c.drawPaint(skia.Paint(Color4f=skia.Color4f(1.0, 0.92, 0.70, 0.28 * hit * hit),
                                       BlendMode=skia.BlendMode.kScreen))  # fmt: skip
        if here == "ginkgo":  # leaves come down in the avenue, and are left behind
            a = 1.0 - (veil[1] if veil else 0.0)
            dabs.falling(c, t, (-200, 60, W + 200, 900), 26, GINKGO, 20.0, fall=3.4, drift=-420.0,
                         seed=9, sway=20.0, turn=3.0, alpha=a)  # fmt: skip
        # the light takes him: a bloom where he was, and dragonflies rise from it
        b = ease(seg(t, T_OFF + 0.5, T_GONE)) * (1 - 0.8 * ease(seg(t, T_GONE, 314.3)))
        if b > 0:
            glow(c, cx, cy - 0.6 * cpx, 160 + 620 * b, (1.0, 0.90, 0.60), 0.22 + 0.55 * b)
        for q in range(3):
            u = seg(t, T_GONE + 0.25 * q, T_GONE + 3.4 + 0.3 * q)
            if 0 < u < 1:
                dabs.dragonfly(c, cx + (q - 1) * 70 + 50 * math.sin(u * 5 + q), cy - 60 - 380 * u,
                               26, t, face=1 if q % 2 else -1)  # fmt: skip
        for k in range(3):  # the birds of the opening cross the sky again
            s = seg(t, 329.8 + 0.5 * k, 337.2 + 0.3 * k)
            if 0 < s < 1:
                dabs.bird(c, W + 80 - (W + 160) * s - 60 * k,
                          330 - 120 * s + 70 * k + 26 * math.sin(s * 9 + k), 34 - 4 * k,
                          t * 2.6 + 0.3 * k)  # fmt: skip
        caption(_Lit(c), t)
        fade = ease(seg(t, 334.7, 336.0))
        if fade > 0:
            c.drawPaint(skia.Paint(Color4f=skia.Color4f(0, 0, 0, fade)))
    return T


class _Lit:
    def __init__(self, c):
        self.c = c


def ready() -> None:
    w = world()
    w.far.back()
    for g in w.grounds:
        g.back()
    figure(BOY)
    figure(MAN)


SHOTS = [Scene(T0, "homeward", take, prep=ready)]
