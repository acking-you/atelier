"""bc.ink.stage: one frame of the scroll. The camera travels along the river; every layer of the
painting slides past at its own share of that travel (its parallax), and the sheet stays still.

    with F.layer(0.8):             # the far shore: it moves 0.8 as far as the boat's water
        land.shore(F.c, ...)
    with F.screen():               # 1920x1080 units, fixed to the sheet
        ...

World units are 1080p pixels at zoom 1. A layer's point (wx, wy) is drawn at
screen x = 960 + (wx - p * cam_x - 960) * zoom, y = 540 + (wy - py * cam_y - 540) * zoom.
"""
from __future__ import annotations

from contextlib import contextmanager

import numpy as np
import skia

from .core import CX, CY, H, W

__all__ = ["Frame"]


class Frame:
    def __init__(self, t: float, tl, surface: skia.Surface, scale: float = 1.0):
        self.t, self.tl, self.surf, self.scale = float(t), tl, surface, float(scale)
        self.c: skia.Canvas = surface.getCanvas()
        self.cam_x, self.cam_y, self.zoom = 0.0, 0.0, 1.0
        self.w, self.h = surface.width(), surface.height()
        self.c.resetMatrix()

    @contextmanager
    def layer(self, p: float = 1.0, py: float | None = None):
        c = self.c
        c.save()
        c.resetMatrix()
        c.scale(self.scale, self.scale)
        c.translate(CX, CY)
        c.scale(self.zoom, self.zoom)
        c.translate(-CX - p * self.cam_x, -CY - (p if py is None else py) * self.cam_y)
        try:
            yield c
        finally:
            c.restore()

    @contextmanager
    def screen(self):
        c = self.c
        c.save()
        c.resetMatrix()
        c.scale(self.scale, self.scale)
        try:
            yield c
        finally:
            c.restore()

    @contextmanager
    def device(self):
        c = self.c
        c.save()
        c.resetMatrix()
        try:
            yield c
        finally:
            c.restore()

    def sx(self, wx: float, p: float = 1.0) -> float:
        """Screen x (1080p) of a layer's world x."""
        return CX + (wx - p * self.cam_x - CX) * self.zoom

    def wx(self, sx: float, p: float = 1.0) -> float:
        """A layer's world x under screen x."""
        return (sx - CX) / self.zoom + CX + p * self.cam_x

    def span(self, p: float = 1.0, margin: float = 80.0) -> tuple:
        """The layer's world x range in view (margin in screen px)."""
        return self.wx(-margin, p), self.wx(W + margin, p)

    def pixels(self) -> np.ndarray:
        return self.surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
