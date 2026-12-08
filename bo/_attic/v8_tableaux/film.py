"""The film: which canvas the frame of a time shows, under which camera, with what moving on
it, and how each canvas is laid over the one before.

    frame(t, scale) -> (h, w, 3) uint8

Times are seconds of the recording (bc/data/timeline.json: beats at 0.305 + 0.5556 k, a bar line
every fourth). The shots of each stretch are in their own module. A shot with an `enter` time
is laid over the shot before it dab by dab, in the direction its canvas was painted; without
one it cuts.

The lyric line sits in the lower bar when BC_LYRICS is set (bc/lyrics.py: a path to the LRC
file, or "placeholder"); no line text lives in this package.
"""

from __future__ import annotations

import multiprocessing as mp
from functools import cache

import numpy as np

from bc import lyrics as line
from bc.timeline import get_timeline

from . import campus, city, home, opening, school, seasons, village
from .stage import Frame, ease, image, letterbox, seg

END = 337.49
SHOTS = sorted(
    opening.SHOTS
    + seasons.SHOTS
    + village.SHOTS
    + school.SHOTS
    + campus.SHOTS
    + city.SHOTS
    + home.SHOTS,
    key=lambda s: s.t0,
)
for _a, _b in zip(SHOTS, SHOTS[1:] + [None]):
    _a.t1 = _b.t0 if _b else END

_tl = cache(get_timeline)


def shot_at(t: float) -> int:
    return max(k for k, s in enumerate(SHOTS) if s.t0 <= t + 1e-9)


def _paint(i: int) -> str:
    s = SHOTS[i]
    if hasattr(s, "states"):
        s.states()
    else:
        s.draw(Frame(s.t0 + 0.01, 0.1))
    return s.name


def prepare(t0: float, t1: float, workers: int = 8) -> None:
    """Paint the canvases the span needs (once; they are kept in bo/_cache), several at a time.
    Shots that share a canvas name it in `canvas` and it is painted by one of them."""
    todo, seen = [], set()
    for k, s in enumerate(SHOTS):
        if s.t0 < t1 and s.t1 + 1.0 > t0:
            key = getattr(s, "canvas", None) or s.name
            if key not in seen:
                seen.add(key)
                todo.append(k)
    if len(todo) <= 1 or workers <= 1:
        for k in todo:
            _paint(k)
        return
    with mp.get_context("spawn").Pool(min(workers, len(todo))) as pool:
        for _name in pool.imap_unordered(_paint, todo):
            pass


def frame(t: float, scale: float = 1.0) -> np.ndarray:
    """The frame of time t."""
    i = shot_at(t)
    shot = SHOTS[i]
    F = Frame(t, scale)
    p, cam = shot.draw(F)
    if i and shot.enter and t < shot.t0 + shot.enter:
        # the canvas is laid over the one before, dab by dab across the frame
        G = Frame(t, scale)
        SHOTS[i - 1].draw(G)
        new, old = F.array(), G.array()
        m = F.arrived(p, cam, ease(seg(t, shot.t0 - 0.02, shot.t0 + shot.enter)))
        new[~m] = old[~m]
        F.c.save()
        F.c.resetMatrix()
        F.c.drawImage(image(new), 0, 0)
        F.c.restore()
    letterbox(F.c)
    line.draw(F.c, _tl(), t, scale, dark=1.0)
    return F.array()
