"""bc.ink.scroll: the scroll itself: layers of painting that slide past at their own share of the
journey, painted tile by tile the first time the journey reaches them and kept.

    BANK = Layer("bank", 0.69)
    BANK.add(900.0, 1100.0, lambda c: land.pier(c, 930, 1090, 648, seed=10))   # the layer's own x
    BANK.draw(F)                                                                # the tiles in view

A feature is a painter with the span of x it touches; a tile paints every feature that touches
it, clipped to the tile, so features may straddle tiles. Painters are pure, so a tile is the same
whenever and wherever it is painted. Tiles are kept, the least recently used dropped.
"""
from __future__ import annotations

import math
import os
from collections import OrderedDict

import skia

from .core import CX, CY, H, W, clamp
from .water import reflect

__all__ = ["Layer", "TW", "Y0", "Y1"]

TW = 768.0                       # a tile's width in world units
Y0, Y1 = -620.0, 1240.0          # the band of world y every tile covers
_TILES: OrderedDict = OrderedDict()
_LIMIT = int(os.environ.get("BC_TILES", "70"))
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)


class Layer:
    def __init__(self, name: str, p: float, py: float | None = None):
        self.name, self.p = name, float(p)
        self.py = self.p if py is None else float(py)
        self.feats: list = []

    def add(self, x0: float, x1: float, fn) -> None:
        """A painter fn(c) that touches the layer's x from x0 to x1 (give it room: strokes
        wobble, washes are soft)."""
        self.feats.append((float(min(x0, x1)), float(max(x0, x1)), fn))

    def x_at(self, X: float, sx: float) -> float:
        """The layer's x that lies under screen x sx (zoom 1) when the journey has travelled X."""
        return sx + self.p * X

    def tile(self, i: int, scale: float) -> skia.Image:
        key = (self.name, i, round(scale, 4))
        img = _TILES.get(key)
        if img is not None:
            _TILES.move_to_end(key)
            return img
        xa, xb = i * TW, (i + 1) * TW
        surf = skia.Surface(int(math.ceil(TW * scale)), int(math.ceil((Y1 - Y0) * scale)))
        c = surf.getCanvas()
        c.clear(skia.ColorTRANSPARENT)
        c.scale(scale, scale)
        c.translate(-xa, -Y0)
        for x0, x1, fn in self.feats:
            if x1 > xa and x0 < xb:
                c.save()
                fn(c)
                c.restore()
        img = surf.makeImageSnapshot()
        _TILES[key] = img
        while len(_TILES) > _LIMIT:
            _TILES.popitem(last=False)
        return img

    def lay(self, c: skia.Canvas, l: float, r: float, scale: float,
            p: skia.Paint | None = None) -> None:
        """The tiles that cover the layer's x from l to r, onto a canvas in the layer's units."""
        for i in range(int(math.floor(l / TW)), int(math.floor(r / TW)) + 1):
            if not any(x1 > i * TW and x0 < (i + 1) * TW for x0, x1, _f in self.feats):
                continue
            c.drawImageRect(self.tile(i, scale), skia.Rect.MakeXYWH(i * TW, Y0, TW, Y1 - Y0),
                            LINEAR, p or skia.Paint())

    def draw(self, F, a: float = 1.0, soft: float = 0.0) -> None:
        """Lay the tiles in view. soft: blur (wet ink that has not settled)."""
        if a <= 0.004:
            return
        l, r = F.span(self.p, 60.0)
        with F.layer(self.p, self.py) as c:
            p = skia.Paint(Alphaf=clamp(a))
            if soft > 0.05:
                s = soft * F.scale * F.zoom
                p.setImageFilter(skia.ImageFilters.Blur(s, s))
            self.lay(c, l, r, F.scale, p)

    def mirror(self, F, y0: float, height: float, a: float = 0.2, squash: float = 0.55,
               rough: float = 1.0, seed: float = 0.0) -> None:
        """The layer's image in the water below its world y0 (bc.ink.water.reflect)."""
        if a <= 0.004:
            return
        l, r = F.span(self.p, 30.0)
        with F.layer(self.p, self.py) as c:
            reflect(c, lambda oc: self.lay(oc, l, r, F.scale), l, r, y0, height, F.t, a=a,
                    squash=squash, rough=rough, seed=seed)
