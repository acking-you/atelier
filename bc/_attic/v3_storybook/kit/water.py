"""bc.kit.water: still water that mirrors what stands over it (a lake at night, the river at
sunset, a wet street), and its ripples.

    with reflection(F, y_water, a=0.55, top=y_water, bottom=1080):
        draw_things_over_the_water(F)          # drawn again upside down about y_water
    ripples(F, x0, x1, y_water, 1080, L)
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np
import skia

from .core import mix, rnd, sk
from .light import Light
from .paint import SCREEN, lin

__all__ = ["reflection", "ripples", "water_band"]


@contextmanager
def reflection(F, y: float, a: float = 0.6, top: float | None = None, bottom: float | None = None,
               squash: float = 0.9, blur: float = 1.5, tint=None, tint_a: float = 0.25):
    """Everything drawn inside is drawn mirrored about the line y (world units of the current
    layer), clipped to the water from top to bottom, softened and laid down at alpha a."""
    c = F.c
    l, _t, r, _b = F.view(100.0)
    top = y if top is None else top
    bottom = (y + 2000.0) if bottom is None else bottom
    p = skia.Paint(Alphaf=max(0.0, min(1.0, a)))
    if blur > 0:
        p.setImageFilter(skia.ImageFilters.Blur(blur * F.scale, blur * 2.5 * F.scale))
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(l, top, r, bottom), skia.ClipOp.kIntersect, True)
    c.saveLayer(None, p)
    c.translate(0.0, y)
    c.scale(1.0, -squash)
    c.translate(0.0, -y)
    try:
        yield F
    finally:
        c.restore()
        if tint is not None:
            c.drawRect(skia.Rect.MakeLTRB(l, top, r, bottom), skia.Paint(Color=sk(tint, tint_a)))
        c.restore()


def water_band(F, top: float, bottom: float, L: Light, far=None, near=None, a: float = 1.0) -> None:
    """The water's own colour from the far edge to the near: the sky's colours, darker near."""
    l, _t, r, _b = F.view(100.0)
    far = far if far is not None else mix(L.sky[2], L.haze, 0.3)
    near = near if near is not None else mix(L.sky[0], (0.05, 0.06, 0.1), 0.45)
    lin(F.c, np.array([[l, top], [r, top], [r, bottom], [l, bottom]]), (0, top), (0, bottom),
        [far, mix(far, near, 0.6), near], [0.0, 0.4, 1.0], a=a)


def ripples(F, x0: float, x1: float, top: float, bottom: float, L: Light, seed: int = 0,
            a: float = 0.5, density: float = 1.0, col=None, speed: float = 6.0) -> None:
    """Fine horizontal glints moving slowly on the water, thinner and closer together far off."""
    c = F.c
    col = col if col is not None else mix(L.sky[2], (1, 1, 1), 0.3)
    l, _t, r, _b = F.view(60.0)
    x0, x1 = max(x0, l), min(x1, r)
    n = int((bottom - top) / 5.0 * density)
    for i in range(n):
        v = (i + 0.5) / n
        yy = top + (bottom - top) * v ** 1.6
        k = int(20 * (x1 - x0) / 1000.0 * (0.4 + v))
        for j in range(max(1, k)):
            u = rnd(seed + i, j)
            ph = rnd(seed + i, j + 50)
            xx = x0 + (x1 - x0) * ((u + F.t * speed / 1000.0 * (0.5 + ph)) % 1.0)
            ln = (6.0 + 30.0 * rnd(seed + i, j + 90)) * (0.4 + v)
            al = a * (0.3 + 0.7 * rnd(seed + i, j + 130)) * (0.5 + 0.5 * math.sin(F.t * 1.5 + ph * 6.3))
            if al <= 0.02:
                continue
            p = skia.Paint(AntiAlias=True, Color=sk(col, al), StrokeWidth=max(0.6, 1.4 * v))
            p.setBlendMode(SCREEN)
            c.drawLine(float(xx - ln), float(yy), float(xx + ln), float(yy), p)
