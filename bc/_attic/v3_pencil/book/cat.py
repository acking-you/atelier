"""bc.book.cat: the cat on the windowsill of the rented room (and any cat), sitting, side on.

    cat(F, x, sill_y, 90.0, facing=-1, lean=k)   # lean 0..1: the head pushed into a hand
"""
from __future__ import annotations

import math

import numpy as np

from .canvas import Frame
from .core import clamp, ellipse, hexc, shade, spline
from .pencil import dot, line, loop, shadow, wash

__all__ = ["cat"]


def cat(F: Frame, x: float, y: float, s: float, facing: int = 1, lean: float = 0.0, blink: float = 0.0,
        col="#8E8A86", a: float = 1.0, seed: int = 41, tint: bool = True) -> dict:
    """A cat sitting at world (x, y) (its feet), s tall. lean pushes the head forward and down."""
    fx = 1.0 if facing >= 0 else -1.0
    c = hexc(col) if isinstance(col, str) else col
    if tint:
        c = tuple(c[i] * F.mood.tint[i] for i in range(3))
    ink = F.mood.ink
    zf = max(F.z, 1e-6)
    wpx = clamp(s * zf * 0.016, 0.9, 2.2) / zf
    t = F.t
    sd = seed * 13

    def W(px, py):
        return np.array([x + fx * px * s, y - py * s])

    shadow(F, x, y, s * 0.35, s * 0.05, 0.2 * a)
    # the tail, curled round the feet, its tip twitching
    tw = 0.06 * math.sin(t * 1.7 + seed)
    tail = np.array([W(-0.25, 0.1), W(-0.42, 0.05), W(-0.38, -0.02), W(0.1, -0.01), W(0.32 + tw, 0.04)])
    line(F, spline(tail, 20), s * 0.08, c, a, seed=sd, wob=0.3, taper=0.6, grain=0.1, twice=0)
    line(F, spline(tail, 20) + (0.0, -s * 0.03), wpx, ink, 0.7 * a, seed=sd + 1, wob=0.3, twice=0)
    body = np.array([W(-0.3, 0.02), W(-0.34, 0.3), W(-0.16, 0.55), W(0.08, 0.62), W(0.2, 0.5), W(0.24, 0.2),
                     W(0.2, 0.0)])
    B = spline(body, 36, closed=True)
    wash(F, B, c, a, sd + 2, edge=0.2, grad=0.08)
    loop(F, B, wpx, ink, 0.85 * a, sd + 2, boil=0.6)
    hx, hy = 0.12 + 0.16 * lean, 0.72 - 0.14 * lean
    ang = -0.35 * lean * fx
    hc = W(hx, hy)
    R = s * 0.17
    H = ellipse(hc[0], hc[1], R * 1.08, R, 28, rot=ang)
    for side in (-1.0, 1.0):
        e0 = hc + np.array([side * R * 0.75, -R * 0.55])
        ear = np.array([e0 + (-R * 0.32, R * 0.15), e0 + (side * R * 0.05, -R * 0.62), e0 + (R * 0.32, R * 0.12)])
        ca, sa = math.cos(ang), math.sin(ang)
        ear = (ear - hc) @ np.array([[ca, sa], [-sa, ca]]) + hc
        wash(F, ear, c, a, sd + 3, edge=0.1)
        loop(F, ear, wpx, ink, 0.85 * a, sd + 4 + int(side), boil=0.6)
    wash(F, H, c, a, sd + 5, edge=0.15)
    loop(F, H, wpx, ink, 0.85 * a, sd + 5, boil=0.6)
    for side in (-1.0, 1.0):
        ex = hc + np.array([side * R * 0.4 + fx * R * 0.18, -R * 0.05])
        if blink > 0.5 or lean > 0.6:
            line(F, np.array([ex - (R * 0.14, 0), ex + (0, R * 0.06), ex + (R * 0.14, 0)]), wpx, ink, a,
                 seed=sd + 6, wob=0.1, twice=0)
        else:
            dot(F, ex[0], ex[1], R * 0.12, ink, a)
    nz = hc + np.array([fx * R * 0.3, R * 0.25])
    dot(F, nz[0], nz[1], R * 0.07, hexc("#B9787A"), a)
    for side in (-1.0, 1.0):
        line(F, np.array([nz + (side * R * 0.2, R * 0.05), nz + (side * R * 0.85, -R * 0.02)]), wpx * 0.5, ink,
             0.45 * a, seed=sd + 8, wob=0.1, twice=0)
    _ = shade
    return {"head": hc, "R": R}
