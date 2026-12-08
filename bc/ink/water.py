"""bc.ink.water: the image of things in the water.

What stands at the water's edge is seen again below it: upside down, squashed, paler, and broken
into thin bands that slide sideways as the water moves, wider and looser toward the viewer. Calm
water (rough near 0) gives nearly a mirror; a fast river or rain breaks the image up. The slide
of each band is a closed form of its depth and the time, so any frame stands alone.
"""
from __future__ import annotations

import math

import skia

from .core import clamp

__all__ = ["reflect"]

LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)


def reflect(c: skia.Canvas, paint, l: float, r: float, y0: float, height: float, t: float, *,
            a: float = 0.2, squash: float = 0.55, rough: float = 1.0, seed: float = 0.0) -> None:
    """Lay in the water below y0 the image of what paint(canvas) draws above it, between x = l and
    r and up to `height` over the line (all in c's units). paint is called once, into a picture of
    its own; the bands are cut from that picture."""
    if a <= 0.004 or r <= l or height <= 0:
        return
    s = abs(c.getTotalMatrix().getScaleX())
    depth = height * squash
    wpx, hpx = int(math.ceil((r - l) * s)), int(math.ceil(depth * s))
    if wpx < 2 or hpx < 2 or wpx * hpx > 12_000_000:
        return
    surf = skia.Surface(wpx, hpx)
    oc = surf.getCanvas()
    oc.clear(skia.ColorTRANSPARENT)
    oc.scale(s, s)
    oc.translate(-l, 0.0)
    oc.scale(1.0, -squash)
    oc.translate(0.0, -y0)
    paint(oc)
    img = surf.makeImageSnapshot()
    d, i = 0.0, 0
    p = skia.Paint()
    while d < depth:
        # a band: thin enough that a trunk wavers, not steps
        hb = max(1.0 / s, 1.3 + 0.008 * d)
        d1 = min(depth, d + hb)
        dm = 0.5 * (d + d1)
        amp = rough * (0.5 + 0.05 * dm)
        dx = amp * (math.sin(dm * 0.52 - 2.1 * t + seed)
                    + 0.5 * math.sin(dm * 0.21 + 1.3 * t + 1.7 * seed))
        fade = 1.0 - 0.62 * (dm / depth) ** 1.2
        ripple = 0.5 + 0.5 * math.sin(dm * 0.83 + 1.6 * t + 2.3 * seed)
        broken = 1.0 - 0.34 * clamp(rough) * ripple
        p.setAlphaf(clamp(a * fade * broken))
        c.drawImageRect(img, skia.Rect.MakeLTRB(0.0, d * s, wpx, min(hpx, d1 * s)),
                        skia.Rect.MakeLTRB(l + dx, y0 + d, l + dx + wpx / s, y0 + d1), LINEAR, p)
        d, i = d1, i + 1
