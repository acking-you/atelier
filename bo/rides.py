"""Two rides, each one take along its road (bo/road.py), the riders on the rig (bo/kit.py: hips
on the saddle, hands on the grips, feet going round with the pedals, wheels turning with the
road), in place of version 8's strips of four to six drawings.

100.36 to 106.32: the river road at sunset. Two schoolboys ride home; the friend is ahead; he
stands on the pedals and passes him.

151.97 to 168.61: the ginkgo avenue. Three ride under the falling leaves; the two roommates
pull ahead and are gone; he rides on alone, and the camera draws back.
"""

from __future__ import annotations

import numpy as np
import skia

from . import dabs
from .actor import Light, cast
from .homeward import GINKGO, GINKGO_SPAN, SIDE, _side
from .kit import MATE_A, MATE_B, PAL, STUDENT, TEEN, bike, figure, keyed, riding
from .road import Band, Cam, Far, Ground, World
from .scene import Take
from .school import race_motif
from .stage import W, seg
from .tableau import Scene, kept

RIVER = dict(P=190.0, yh=742.0, yr=1085.0)


def _river() -> tuple:
    m = race_motif()
    return m, np.zeros(m.shape[:2], np.float32)


def _none() -> tuple:
    m = np.zeros((90, 160, 3), np.uint8)
    return m, np.zeros((90, 160), np.float32)


def worlds() -> dict:
    def make():
        far = Far("blank", _none, 100.0, 600.0, size=(320, 180))  # (hidden by the grounds)
        river = Ground(
            "river", _river, **RIVER, seed=9, bands=(Band(0, 0.05, 0), Band(948, 1.0, 14, 2.0))
        )
        ginkgo = Ground(
            "ginkgo", _side("road_ginkgo_side"), **SIDE, seed=6,
            bands=(Band(0, 0.80, 0), Band(950, 1.0, 12)), span=GINKGO_SPAN,
        )  # fmt: skip
        return {"river": World(far, [river]), "ginkgo": World(far, [ginkgo])}

    return kept("rides", make, 2)


def _rider(things, w, cam, at, spec, h, x, dist, z, tint, up=0.0, t=0.0, head="head"):
    sx, sy, sm = w.spot(cam, x, z, at)
    pose = riding(spec, h, dist, up, t)
    light = Light(side=-1.0 if at == "river" else 1.0, shadow=0.24, lay=0.7)

    def draw(c):
        cast(c, sx + 0.1 * sm, sy, 1.5 * sm, light, wide=0.9)
        paint = skia.Paint(AntiAlias=True)
        q = tint
        m = [q[0], 0, 0, 0, 0, 0, q[1], 0, 0, 0, 0, 0, q[2], 0, 0, 0, 0, 0, 1, 0]
        paint.setColorFilter(skia.ColorFilters.Matrix(m))

        def behind(cc, J, p):
            bike().draw(cc, sm, dist, paint)

        figure(spec).draw(
            c, sx, sy, h * sm, pose, head=head, tint=tint, behind=behind,
            pack="pack" if "pack" in spec.pieces else None,
        )  # fmt: skip

    things.append((z, draw))


# ---- 100.36: the river road ---------------------------------------------------------------------
R0, R1 = 100.36, 106.32
V = 5.0  # m/s


def _pal_x(t: float) -> float:
    return V * (t - R0)


def _teen_x(t: float) -> float:
    """Behind the friend, then past him: he stands on the pedals from 102.6 to 105.2."""
    return _pal_x(t) + keyed([(R0, -3.2), (102.4, -3.0), (105.4, 2.4), (R1, 2.7)], t)


def river(t: float, scale: float = 1.0) -> Take:
    w = worlds()["river"]
    mid = (_pal_x(t) + _teen_x(t)) / 2
    cam = Cam(mid + 0.6, keyed([(R0, 188.0), (R1, 204.0)], t), 880.0)
    tint = (1.0, 0.90, 0.82)  # the sunset on them
    things = []
    up = keyed([(102.3, 0.0), (102.9, 1.0), (104.9, 1.0), (105.5, 0.0)], t)
    _rider(things, w, cam, "river", PAL, 1.60, _pal_x(t), _pal_x(t), 1.0, tint, t=t)
    _rider(things, w, cam, "river", TEEN, 1.60, _teen_x(t), _teen_x(t), 1.06, tint, up, t, "head")
    return w.take(t, scale, cam, "river", things, speed=V)


# ---- 151.97: the ginkgo avenue ------------------------------------------------------------------
A0, A1 = 151.97, 168.61
T_PART = 158.6  # the two pull ahead


def _me(t: float) -> float:
    return (
        4.2 * (t - A0)
        - 0.35 * 4.2 * seg(t, T_PART, 162.0) * (t - T_PART) * 0.5
        - (0.9 * max(0.0, t - 162.0))
    )


def _mates(t: float) -> float:
    return 4.2 * (t - A0) + 1.3 * max(0.0, t - T_PART) ** 1.35


def avenue(t: float, scale: float = 1.0) -> Take:
    w = worlds()["ginkgo"]
    me = _me(t)
    lead = keyed([(A0, 0.9), (T_PART, 0.9), (162.5, 0.0)], t)
    cam = Cam(
        me + lead, keyed([(A0, 176.0), (T_PART, 176.0), (164.5, 138.0), (A1, 128.0)], t), 842.0
    )
    tint = (1.0, 0.93, 0.82)
    things = []
    _rider(things, w, cam, "ginkgo", MATE_A, 1.82, _mates(t) + 2.3, _mates(t), 0.97, tint, t=t)
    _rider(things, w, cam, "ginkgo", STUDENT, 1.74, me, me, 1.0, tint, t=t)
    _rider(
        things, w, cam, "ginkgo", MATE_B, 1.66, _mates(t) - 2.2, _mates(t) + 0.4, 1.04, tint, t=t
    )
    speed = (_me(t + 1 / 60) - _me(t - 1 / 60)) * 30
    T = w.take(t, scale, cam, "ginkgo", things, speed=speed)
    with T.draw() as c:  # the leaves come down, and are left behind
        dabs.falling(c, t, (-200, 60, W + 200, 900), 30, GINKGO, 19.0, fall=3.2,
                     drift=-70.0 * speed, seed=6, sway=22.0, turn=3.0)  # fmt: skip
    return T


def ready() -> None:
    for w in worlds().values():
        for g in w.grounds:
            g.back()
    for s in (TEEN, PAL, STUDENT, MATE_A, MATE_B):
        figure(s)
    bike()


SHOTS = [
    Scene(R0, "riverride", river, prep=ready),
    Scene(A0, "avenueride", avenue, prep=ready),
]
