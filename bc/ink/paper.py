"""bc.ink.paper: the sheet the film is painted on, the colour of the hour laid over it, and the
soft margins where the painting gives way to bare paper.

The sheet does not travel: the painting scrolls over it. Its texture is drawn (fibres laid one by
one, a few soft stains), once per output size.
"""
from __future__ import annotations

import math

import skia

from .brush import PAPER, blur
from .core import TAU, clamp, lerp, mix, rnd, sk

__all__ = ["paper", "grade", "veil", "Hour", "HOURS", "hour_at"]

_CACHE: dict = {}


def paper(w: int, h: int, seed: int = 7) -> skia.Image:
    """The sheet at w x h device px."""
    key = (w, h, seed)
    img = _CACHE.get(key)
    if img is not None:
        return img
    surf = skia.Surface(w, h)
    c = surf.getCanvas()
    c.clear(sk(PAPER))
    s = w / 1920.0
    for i in range(70):                                  # soft stains, darker and lighter
        x, y = rnd(seed, i) * w, rnd(seed, 100 + i) * h
        r = (110.0 + 280.0 * rnd(seed, 200 + i)) * s
        col = (0.55, 0.44, 0.28) if rnd(seed, 300 + i) > 0.45 else (1.0, 1.0, 1.0)
        p = skia.Paint(AntiAlias=True, Color=sk(col, 0.02 + 0.022 * rnd(seed, 400 + i)))
        p.setMaskFilter(blur(r * 0.5))
        c.drawCircle(x, y, r, p)
    for i in range(9000):                                # fibres: short, fine, barely there
        x, y = rnd(seed, 1000 + i) * w, rnd(seed, 9000 + i) * h
        ln = (3.0 + 22.0 * rnd(seed, 17000 + i) ** 2.5) * s
        ang = TAU * rnd(seed, 25000 + i)
        bend = (rnd(seed, 33000 + i) - 0.5) * ln * 0.5
        dx, dy = math.cos(ang) * ln, math.sin(ang) * ln
        pa = skia.Path()
        pa.moveTo(x, y)
        pa.quadTo(x + dx * 0.5 - dy / ln * bend, y + dy * 0.5 + dx / ln * bend, x + dx, y + dy)
        dark = rnd(seed, 41000 + i) > 0.42
        p = skia.Paint(AntiAlias=True, Color=sk((0.42, 0.33, 0.2) if dark else (1.0, 1.0, 1.0),
                                                (0.014 + 0.028 * rnd(seed,
                                                    49000 + i)) if dark else 0.07),
                       StrokeWidth=(0.5 + 0.5 * rnd(seed, 57000 + i)) * s)
        p.setStyle(skia.Paint.kStroke_Style)
        c.drawPath(pa, p)
    # the sheet's age: a little darker and warmer toward its edges (a smooth curve in many
    # stops, so that no ring shows on the bare paper)
    n = 16
    us = [i / (n - 1) for i in range(n)]
    cols = []
    for u in us:
        q = clamp((u - 0.42) / 0.58)
        cols.append(sk((0.48, 0.36, 0.19), 0.13 * (q * q * (3.0 - 2.0 * q)) ** 1.4))
    sh = skia.GradientShader.MakeRadial(skia.Point(w * 0.5, h * 0.48), math.hypot(w, h) * 0.56,
                                        cols, us)
    p = skia.Paint(Shader=sh)
    p.setDither(True)
    c.drawPaint(p)
    img = _CACHE[key] = surf.makeImageSnapshot()
    return img


class Hour:
    """The colour of an hour: what the sheet and everything painted on it are multiplied by, from
    the top of the frame, through the horizon, to the bottom; `night` 0..1 says how far lights
    should be lit; `mist` thickens the paper-coloured mist."""

    def __init__(self, top, mid, bot, night: float = 0.0, mist: float = 1.0):
        self.top, self.mid, self.bot = tuple(top), tuple(mid), tuple(bot)
        self.night, self.mist = night, mist

    @staticmethod
    def mix(a: "Hour", b: "Hour", w: float) -> "Hour":
        w = clamp(w)
        return Hour(mix(a.top, b.top, w), mix(a.mid, b.mid, w), mix(a.bot, b.bot, w),
                    lerp(a.night, b.night, w), lerp(a.mist, b.mist, w))

    @property
    def luma(self) -> float:
        return 0.3 * self.mid[0] + 0.55 * self.mid[1] + 0.15 * self.mid[2]


HOURS = {
    "blank": Hour((1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)),
    "dawn": Hour((0.80, 0.84, 0.93), (1.0, 0.90, 0.86), (0.93, 0.92, 0.94), mist=1.5),
    "morning": Hour((0.93, 0.96, 0.99), (1.0, 0.99, 0.96), (0.98, 0.98, 0.97)),
    "noon": Hour((0.95, 0.975, 1.0), (1.0, 1.0, 0.99), (0.99, 0.99, 0.985), mist=0.8),
    "gorge": Hour((0.80, 0.86, 0.92), (0.90, 0.93, 0.95), (0.84, 0.88, 0.92), mist=1.2),
    "wind": Hour((0.94, 0.965, 0.99), (1.0, 0.985, 0.95), (0.985, 0.975, 0.955), mist=0.7),
    "golden": Hour((0.92, 0.86, 0.78), (1.0, 0.86, 0.66), (0.96, 0.86, 0.72)),
    "rain": Hour((0.66, 0.70, 0.76), (0.78, 0.81, 0.84), (0.72, 0.75, 0.80), night=0.15, mist=1.6),
    "dusk": Hour((0.42, 0.40, 0.60), (0.92, 0.62, 0.52), (0.52, 0.46, 0.60), night=0.75, mist=1.1),
    "night": Hour((0.10, 0.13, 0.27), (0.27, 0.31, 0.50), (0.15, 0.18, 0.33), night=1.0, mist=0.8),
    "moon": Hour((0.13, 0.18, 0.34), (0.36, 0.43, 0.62), (0.20, 0.26, 0.43), night=1.0, mist=1.3),
    "predawn": Hour((0.34, 0.40, 0.62), (0.80, 0.66, 0.70), (0.42, 0.46, 0.64), night=0.5,
                    mist=1.5),
    "sunrise": Hour((0.80, 0.84, 0.95), (1.0, 0.84, 0.70), (0.95, 0.88, 0.84), mist=1.2),
    "day": Hour((0.95, 0.97, 1.0), (1.0, 0.975, 0.94), (0.99, 0.98, 0.96), mist=0.9),
}


def hour_at(t: float, keys) -> Hour:
    """The hour at time t through keys [(t, name or Hour), ...], eased between each pair."""
    def get(v):
        return HOURS[v] if isinstance(v, str) else v
    if t <= keys[0][0]:
        return get(keys[0][1])
    for i in range(1, len(keys)):
        if t < keys[i][0]:
            (t0, a), (t1, b) = keys[i - 1], keys[i]
            u = (t - t0) / (t1 - t0)
            return Hour.mix(get(a), get(b), u * u * (3.0 - 2.0 * u))
    return get(keys[-1][1])


def grade(c: skia.Canvas, w: float, h: float, hr: Hour, horizon: float = 0.58) -> None:
    """Lay the hour over the picture (multiply), graded from the top through the horizon down."""
    # a smooth curve through the three colours
    n = 14
    us, cols = [], []
    for i in range(n):
        u = i / (n - 1)
        us.append(u)
        if u < horizon:
            q = u / horizon
            cols.append(sk(mix(hr.top, hr.mid, q * q * (3.0 - 2.0 * q))))
        else:
            q = (u - horizon) / (1.0 - horizon)
            cols.append(sk(mix(hr.mid, hr.bot, q * q * (3.0 - 2.0 * q))))
    sh = skia.GradientShader.MakeLinear([skia.Point(0.0, 0.0), skia.Point(0.0, float(h))], cols, us)
    p = skia.Paint(Shader=sh)
    p.setDither(True)
    p.setBlendMode(skia.BlendMode.kMultiply)
    c.drawRect(skia.Rect.MakeWH(w, h), p)


def veil(c: skia.Canvas, img: skia.Image, w: float, h: float, left: float = 0.0, right: float = 0.0,
         top: float = 0.0, bottom: float = 0.0, a: float = 1.0) -> None:
    """Bare paper along the edges of the frame, each fading in over the given width (device px
    of the canvas's current matrix must be identity: call in device space)."""
    for side, d in (("l", left), ("r", right), ("t", top), ("b", bottom)):
        if d <= 0.5:
            continue
        if side == "l":
            rc, p0, p1 = skia.Rect.MakeLTRB(0, 0, d, h), (0.0, 0.0), (d, 0.0)
        elif side == "r":
            rc, p0, p1 = skia.Rect.MakeLTRB(w - d, 0, w, h), (w, 0.0), (w - d, 0.0)
        elif side == "t":
            rc, p0, p1 = skia.Rect.MakeLTRB(0, 0, w, d), (0.0, 0.0), (0.0, d)
        else:
            rc, p0, p1 = skia.Rect.MakeLTRB(0, h - d, w, h), (0.0, h), (0.0, h - d)
        c.saveLayer(rc, None)
        c.drawImage(img, 0, 0)
        sh = skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)],
                                            [sk((0, 0, 0), clamp(a)),
                                             sk((0, 0, 0), clamp(a) * 0.55), sk((0, 0, 0), 0.0)],
                                            [0.0, 0.45, 1.0])
        q = skia.Paint(Shader=sh)
        q.setBlendMode(skia.BlendMode.kDstIn)
        c.drawRect(rc, q)
        c.restore()
