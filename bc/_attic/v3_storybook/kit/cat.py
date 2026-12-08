"""bc.kit.cat: the cat on the windowsill of the rented room, sitting side on, painted.

    cat(F, x, sill_y, 70.0, facing=-1, lean=k)   # lean 0..1: the head pushed into a hand
"""
from __future__ import annotations

import math

import numpy as np

from .body import shaded_path, tube
from .core import TAU, hexc, spline
from .light import lit
from .paint import fill, path

__all__ = ["cat"]


def cat(F, x: float, y: float, s: float, facing: int = 1, lean: float = 0.0, a: float = 1.0,
        col="#5E5A58", t: float | None = None, blink: float = 0.0) -> dict:
    """A cat sitting at world (x, y) (its feet), s tall; lean pushes the head forward and down
    into a hand. Returns the head's centre."""
    L = F.light
    c = F.c
    fx = float(facing)
    col = hexc(col)
    t = F.t if t is None else t

    def W(px, py):
        return np.array([x + fx * px * s, y - py * s])

    # the tail curled round the feet, its tip flicking
    flick = 0.08 * math.sin(t * 1.3)
    tail = np.array([W(-0.22, 0.12), W(-0.36, 0.04), W(-0.2, -0.01), W(0.1, 0.0), W(0.26, 0.05 + flick)])
    tube(c, tail, s * 0.09, s * 0.06, col, L, a)
    body = spline(np.array([W(-0.3, 0.0), W(-0.34, 0.3), W(-0.2, 0.58), W(0.02, 0.66), W(0.16, 0.5),
                            W(0.2, 0.2), W(0.18, 0.0)]), 40, closed=True)
    shaded_path(c, path(body, True, False), col, L, 1.0, 0.0, s * 0.5, x - fx * s * 0.08, y - s * 0.3, a)
    fill(c, spline(np.array([W(0.0, 0.0), W(0.12, 0.0), W(0.14, 0.32), W(0.06, 0.45), W(0.02, 0.3)]),
                   20, closed=True), lit(L, hexc("#E8E2DA"), 0.2), 0.75 * a)
    hx, hy = 0.1 + 0.12 * lean, 0.78 - 0.1 * lean
    hc = W(hx, hy)
    R = s * 0.17
    th = np.linspace(0, TAU, 30, endpoint=False)
    H = np.stack([hc[0] + R * 1.08 * np.cos(th), hc[1] + R * np.sin(th)], 1)
    shaded_path(c, path(H, True, False), col, L, 1.0, 0.0, R * 2, hc[0], hc[1], a)
    for ex in (-0.55, 0.45):
        e0 = hc + np.array([fx * ex * R, -R * 0.55])
        E = np.array([e0 + (-fx * R * 0.32, 0), e0 + (fx * R * 0.08, -R * 0.75), e0 + (fx * R * 0.4, 0)])
        fill(c, E, lit(L, col, 0.2), a)
    ey = hc + np.array([fx * R * 0.45, -R * 0.05])
    from .build import _rect
    if blink > 0.5:
        fill(c, _rect(ey[0] - R * 0.14, ey[1] - R * 0.03, ey[0] + R * 0.14, ey[1] + R * 0.03),
             hexc("#2A2624"), a)
    else:
        fill(c, np.array([ey + (-R * 0.13, 0), ey + (0, -R * 0.12), ey + (R * 0.13, 0), ey + (0, R * 0.12)]),
             lit(L, hexc("#C9B45A"), 0.5), a)
    nose = hc + np.array([fx * R * 1.0, R * 0.22])
    fill(c, np.array([nose + (-fx * R * 0.12, -R * 0.05), nose, nose + (-fx * R * 0.1, R * 0.08)]),
         lit(L, hexc("#C98A84"), 0.3), a)
    return {"head": hc, "R": R}
