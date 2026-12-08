"""What is put into a scene beside its canvas: someone who walks on the rig, a drawing stood in
it as a card, snow at three depths, and the light of the scene on them (a shadow on the ground).

Everything is drawn in canvas px on a skia canvas that already carries the camera.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import skia

from bc.ink.figure import build_of
from bc.ink.gait import BEAT0

from . import dabs
from .gait import Walk, swing
from .puppet import Model, puppet
from .scene import Eye, Space, Take
from .stage import TALL, WIDE

RGB = tuple
SNOW = [(0.97, 0.97, 1.0), (0.90, 0.92, 0.98), (0.84, 0.87, 0.95)]
DOG_PACE = 2.78  # the trotting dog's own speed, in its heights a second, two frames a drawing


def X(v: float) -> float:
    return v * WIDE


def Y(v: float) -> float:
    return v * TALL


def card_of(ap, name):
    return next(c for c in ap.cards if c.name == name)


@dataclass(frozen=True)
class Light:
    """The light of a scene on what stands in it."""

    side: float = 1.0  # +1: the light comes from screen right; -1 from the left
    shadow: float = 0.30  # how dark the shadow on the ground is
    lay: float = 0.55  # how far it lies to the side, in heights
    tint: RGB = (0.26, 0.26, 0.46)  # the shadow's colour


def keyed(keys, t: float) -> float:
    """A number keyed in time [(t, value), ...], eased between keys, held outside them."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            u = (t - ta) / (tb - ta)
            return a + (b - a) * u * u * (3 - 2 * u)
    return keys[-1][1]


def cast(c: skia.Canvas, x: float, y: float, px: float, light: Light, wide: float = 0.34) -> None:
    """The shadow of something px tall that stands at (x, y): soft, cool, lying away from the
    light."""
    if light.shadow <= 0:
        return
    p = skia.Paint(
        AntiAlias=True,
        Color4f=skia.Color4f(*light.tint, light.shadow),
        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.0, 0.035 * px)),
    )
    ln = light.lay * px
    c.save()
    c.translate(x - light.side * ln * 0.5, y + 0.012 * px)
    c.drawOval(
        skia.Rect.MakeLTRB(
            -ln * 0.5 - wide * px * 0.5, -0.04 * px, ln * 0.5 + wide * px * 0.5, 0.045 * px
        ),
        p,
    )
    c.restore()


def strip_layer(
    name: str, idx: int, x: float, y: float, h: float, tint=(1.0, 1.0, 1.0), size=(WIDE, TALL)
) -> tuple:
    """A drawing of a strip painted where it stands, as a picture the size of the canvas (its
    colour times its cover), and the box it fills: a card for Space.add."""
    s = skia.Surface(*size)
    c = s.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    st = dabs.strip(name)
    st.draw(c, x, y, h, (idx + 0.5) / st.n, loop=False, tint=tint, ground=False)
    arr = np.asarray(
        s.makeImageSnapshot().toarray(
            colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType
        )
    ).copy()
    ys, xs = np.nonzero(arr[..., 3] > 8)
    return arr, (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)


def snow(sp: Space, T: Take, eye: Eye, t: float, seed: int, heavy: float = 1.0) -> None:
    """Snow at three depths: small and slow far off, large and fast before the eye."""
    w, h = sp.size
    box = (-300, -200, w + 300, h + 200)
    for k, (near, n, size, fall) in enumerate(
        ((0.14, 80, 4.5, 9.5), (sp.ref, 50, 8.0, 7.2), (min(0.98, sp.ref * 1.45), 16, 14.0, 5.0))
    ):
        with sp.at(T, eye, near) as c:
            dabs.falling(
                c,
                t,
                box,
                int(n * heavy),
                SNOW,
                size,
                fall=fall,
                drift=-18.0 - 10 * k,
                seed=seed + 7 * k,
                sway=14.0,
                round_=True,
                alpha=0.86,
            )


@dataclass
class Stroll:
    """Someone who walks along a line of the ground, a footfall on every beat (bo/gait.py: the
    walk of the film's end, the owner's word for this one, 2026-12-08: learn from it; each foot
    is put down and stays, the hips go over it in an arc, each arm swings against the leg of its
    own side), the pieces of the drawing laid on its joints (bo/puppet.py)."""

    model: Model
    h: float  # metres
    px: float  # canvas px tall
    y: float  # the ground, canvas px
    x_at: float  # where they are (canvas px) at the time t_at
    t_at: float
    speed: float = (
        0.85  # m/s: a step his own leg can reach, so that the leg in front lands straight
    )
    face: float = 1.0  # +1 toward screen right

    def _walk(self) -> Walk:
        """The walk, long under way when the shot comes to it: its footfalls on the beat."""
        B = build_of(self.model.look)
        beat = 0.5555556
        land = BEAT0 + (math.floor((self.t_at - BEAT0) / beat) - 40) * beat
        bone = 0.5 * (B.leg - B.ankle)
        return Walk(land, beat, self.speed * beat / self.h, thigh=bone, shin=bone,
                    ankle=B.ankle, heel=0.3 * B.foot, ball=0.5 * B.foot)  # fmt: skip

    def x(self, t: float) -> float:
        w = self._walk()
        return self.x_at + self.face * (w.x(t) - w.x(self.t_at)) * self.px

    def joints(self, t: float) -> dict:
        """His joints at t for the puppet (forward, up, parts of his height, from the place on
        the ground under his hips' way)."""
        w, B = self._walk(), build_of(self.model.look)
        p, x0 = w.pose(t), w.x(t)
        J = {"pel": (p.hip[0] - x0, p.hip[1])}
        a = math.radians(p.lean)

        def spine(s: float) -> tuple:
            return J["pel"][0] + math.sin(a) * s * B.torso, J["pel"][1] + math.cos(a) * s * B.torso

        J["waist"], J["chest"], J["neck"], J["sh"] = spine(0.3), spine(0.68), spine(1.0), spine(0.9)
        hn = B.neck + 0.92 * B.R
        J["head"] = (J["neck"][0] + math.sin(a) * hn, J["neck"][1] + math.cos(a) * hn)
        for k, leg, near in (("r", p.near, True), ("l", p.far, False)):
            J["knee" + k] = (leg.knee[0] - x0, leg.knee[1])
            ax, ay = leg.ankle[0] - x0, leg.ankle[1]
            J["ank" + k] = (ax, ay)
            f = math.radians(leg.foot)
            cf, sf = math.cos(f), math.sin(f)
            sx, sy = ax + B.ankle * sf, ay - B.ankle * cf  # the sole, under the ankle
            J["toe" + k] = (sx + 0.7 * B.foot * cf, sy + 0.7 * B.foot * sf)
            J["heel" + k] = (sx - 0.3 * B.foot * cf, sy - 0.3 * B.foot * sf)
            up, fore = (math.radians(v) for v in swing(p.beats, p.going, near))
            half = 0.5 * B.arm
            ex, ey = J["sh"][0] + half * math.sin(up), J["sh"][1] - half * math.cos(up)
            J["elb" + k] = (ex, ey)
            J["wr" + k] = (ex + half * math.sin(up + fore), ey - half * math.cos(up + fore))
        return J

    def draw(self, c: skia.Canvas, t: float, light: Light, tint=None, x=None, y=None) -> dict:
        x = self.x(t) if x is None else x
        y = self.y if y is None else y
        cast(c, x, y, self.px, light)
        return puppet(self.model).jointed(c, x, y, self.px, self.joints(t), self.face, tint)
