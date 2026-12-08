"""The film: one take. frame(t, scale) -> (h, w, 3) uint8, a pure function of the recording's time.

The camera travels the road with the walker (bo/score.py); the world is painted afresh in
every frame, mark by mark (bo/world.py); the people are in bo/early.py and bo/late.py. The lyric
line sits in the lower bar when BC_LYRICS is set (bc/lyrics.py: a path to the LRC file, or
"placeholder"); no line text lives in this package.
"""

from __future__ import annotations

from functools import cache

import numpy as np

from bc import lyrics as line
from bc.timeline import get_timeline

from . import early, late, score
from .troupe import caption, hero_x, title
from .world import ZR, finish, new_canvas, paint

END = score.END
_tl = cache(get_timeline)


def frame(t: float, scale: float = 1.0) -> np.ndarray:
    v = score.view(t)
    env, under, edge = score.env(t, float(v.sx(v.bx(hero_x(t), ZR))))
    env.cross = early.crossings(t)
    out: list = []
    early.cast(t, v, env, out)
    late.cast(t, v, env, out)
    s, c = new_canvas()
    paint(c, v, env, out, under, edge)
    title(c, t)
    caption(c, t)
    return finish(s, scale, lambda cc: line.draw(cc, _tl(), t, 1.0, dark=1.0))


def prepare(t0: float, t1: float, workers: int = 1) -> None:
    """Nothing to prepare: every frame is painted from nothing."""
