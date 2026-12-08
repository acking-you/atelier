"""frame(t): every picture of the film is a pure function of the recording's time.

    r = Renderer(scale=0.5)
    rgba = r.render(61.2)          # (h, w, 4) uint8
    rgba = r.render_frame(1836)    # frame n is sampled at (n + 0.5) / 30

The film (bc/film) paints the whole frame: the sheet, the scroll, the hour, the lights, the
inscriptions. The lyric line is laid over the bottom of the picture last, when asked for.
"""
from __future__ import annotations

import numpy as np
import skia

from mv.engine import prims

from . import lyrics
from .ink.core import FPS, H, W
from .ink.stage import Frame
from .timeline import get_timeline


def frame_time(n: int) -> float:
    return (n + 0.5) / FPS


class Renderer:
    def __init__(self, scale: float = 1.0, debug: bool = False, proof=None):
        self.tl = get_timeline()
        self.scale, self.debug, self.proof = float(scale), debug, proof
        self.w, self.h = int(round(W * scale)), int(round(H * scale))
        self.surface = skia.Surface(self.w, self.h)

    def render_frame(self, n: int) -> np.ndarray:
        return self.render(frame_time(n))

    def render(self, t: float) -> np.ndarray:
        tt = t if self.proof else min(max(0.0, t), self.tl.duration)
        F = Frame(tt, self.tl, self.surface, self.scale)
        dark = 0.0
        if self.proof:
            self.proof(F)
        else:
            from . import film
            dark = film.draw(F)
            lyrics.draw(F.c, self.tl, t, self.scale, dark or 0.0)
        if self.debug:
            self._debug(F.c, t)
        return F.pixels()

    def _debug(self, c: skia.Canvas, t: float) -> None:
        tl = self.tl
        sec = tl.section_at(min(t, tl.duration))
        bar, bb, _f = tl.bar_at(t)
        cue = tl.cue_at(t)
        c.save()
        c.resetMatrix()
        c.scale(self.scale, self.scale)
        c.drawRect(skia.Rect.MakeLTRB(0, 0, 760, 44), skia.Paint(Color=0xB0000000))
        font = skia.Font(prims.resolve_typeface(("Menlo", "Courier New", "Helvetica Neue"),
                                                "0123456789"), 24)
        label = (f"{sec.id} bar {bar:03d}.{bb + 1}  t {t:7.3f}  f {int(t * FPS):05d}"
                 f"  lrc {cue.lrc if cue else '--'}")
        c.drawString(label, 14, 31, font, skia.Paint(AntiAlias=True, Color=0xFFFFFFFF))
        c.restore()


_RENDERERS: dict = {}


def get_renderer(scale: float = 1.0, debug: bool = False, proof=None) -> Renderer:
    key = (round(scale, 4), debug, proof)
    if key not in _RENDERERS:
        _RENDERERS[key] = Renderer(scale, debug, proof)
    return _RENDERERS[key]
