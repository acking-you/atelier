"""bc.book.vista: a flat ground seen in perspective, for the shots that look down a road, a ridge
path or an avenue (the departures). A Persp (act.py) maps ground metres to the screen; things of a
natural size are drawn at their place with place(), which sets the camera so that a thing drawn
at the origin in its own units (M a metre) appears at a screen point, at the scale of its depth.

    pr = Persp(horizon=470, cam_h=0.6, f=1400)
    ground(F, pr, far, near)                              # the ground's wash, horizon down
    path(F, pr, 0.4, col)                                 # a path 0.8 m wide straight away from us
    with place(F, pr, x, z):                              # a thing standing at (x, z)
        tree(F, 0, 0, 7 * M)                              # a tree 7 m tall

Screen points here include the camera's tilt (F.cam.ty), so a vista tilts with its sky.
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np
import skia

from .act import Persp
from .canvas import Cam, Frame
from .core import H, W, clamp, hexc, lerp, mix, rnd, shade, sk, vn
from .pencil import line, wash

__all__ = ["M", "pt", "place", "ground", "path", "ridges", "tufts", "glints", "facade", "quad", "mist_band"]

M = 100.0                  # world units a metre, for things drawn with place()


def pt(F: Frame, pr: Persp, x: float, z: float, y_m: float = 0.0) -> np.ndarray:
    """The screen point of ground point (x, z) metres (y_m metres above the ground)."""
    sx, sy = pr.pt(x, z)
    return np.array([sx, sy - y_m * pr.scale(z) + F.cam.ty])


@contextmanager
def place(F: Frame, pr: Persp, x: float, z: float, y_m: float = 0.0):
    """Draw a thing of natural size (M units a metre) standing at ground point (x, z): inside, the
    world origin is that point and a unit is 1 / M metre seen at depth z."""
    cam, p = F.cam, F.p
    s = pt(F, pr, x, z, y_m)
    F.cam = Cam.at(0.0, 0.0, pr.scale(z) / M, float(s[0]), float(s[1]))
    F.p = 1.0
    try:
        yield F
    finally:
        F.cam, F.p = cam, p


def quad(F: Frame, pr: Persp, x: float, z0: float, z1: float, y0: float, y1: float) -> np.ndarray:
    """The screen polygon of an upright wall at lateral x metres from depth z0 to z1, from height y0
    to y1 metres (a shop front, a garden wall)."""
    return np.array([pt(F, pr, x, z0, y0), pt(F, pr, x, z0, y1), pt(F, pr, x, z1, y1), pt(F, pr, x, z1, y0)])


def ground(F: Frame, pr: Persp, far, near, a: float = 1.0) -> None:
    """The ground's wash from the horizon to the bottom of the frame, far colour to near colour."""
    y0 = pr.horizon + F.cam.ty
    with F.screen():
        D = F.S(np.array([[0.0, y0 - 2.0], [W, H + 40.0]]))
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, D[0][1]), skia.Point(0, D[1][1])],
                                                   [sk(far, a), sk(mix(far, near, 0.6), a), sk(near, a)],
                                                   [0.0, 0.25, 1.0]))
        F.c.drawRect(skia.Rect.MakeLTRB(D[0][0], D[0][1], D[1][0], D[1][1]), p)


def _zs(z0: float, z1: float, n: int) -> np.ndarray:
    return z0 * (z1 / z0) ** np.linspace(0.0, 1.0, n)


def path(F: Frame, pr: Persp, hw: float, col, z0: float = 0.6, z1: float = 400.0, seed: int = 0,
         a: float = 1.0, x0: float = 0.0, edge_a: float = 0.6) -> np.ndarray:
    """A path hw metres either side of lateral x0, from depth z0 into the distance (its edges wander
    a little, by a share of the width). Returns its screen polygon."""
    zs = _zs(z0, z1, 60)
    wob = 0.12 * hw
    L = [pt(F, pr, x0 - hw + wob * (2 * float(vn(z * 0.7 + 3.1, seed)) - 1), z) for z in zs]
    R = [pt(F, pr, x0 + hw + wob * (2 * float(vn(z * 0.7 + 9.4, seed + 1)) - 1), z) for z in zs]
    P = np.array(L + R[::-1])
    with F.screen():
        wash(F, P, col, a, seed=seed, edge=0.15, grad=0.05, light=(0.0, -1.0), inset=0, tex=0.8)
        for side, E in ((0, L), (1, R)):
            E = np.array(E)
            line(F, E[:42], 1.6, mix(F.mood.ink, col, 0.35), edge_a * a, seed=seed + 5 + side, wob=0.3, boil=0.3)
    return P


def ridges(F: Frame, pr: Persp, zs, col, depth: float = 0.28, x0: float = -60.0, x1: float = 60.0,
           seed: int = 0, a: float = 1.0, skip=None) -> None:
    """Earth ridges across the view (constant depth) at each z of zs, depth metres deep: a band with
    its pencil line along the near edge. skip(x0, x1) -> list of lateral gaps (a path crossing)."""
    with F.screen():
        for i, z in enumerate(zs):
            a0, a1 = pt(F, pr, x0, z), pt(F, pr, x1, z)
            b0, b1 = pt(F, pr, x0, z + depth), pt(F, pr, x1, z + depth)
            if a0[1] - b0[1] < 0.6:
                continue
            xs = np.linspace(max(-200.0, a0[0]), min(W + 200.0, a1[0]), 24)
            wv = (a0[1] - b0[1]) * 0.25
            top = np.stack([xs, b0[1] + wv * (2 * vn(xs / 90.0 + i * 3.3, seed + i) - 1)], 1)
            bot = np.stack([xs[::-1], np.full(len(xs), a0[1])], 1)
            P = np.vstack([top, bot])
            wash(F, P, shade(col, 0.02 * ((i % 3) - 1)), a, seed=seed + i, edge=0.1, inset=0, tex=0.5)
            k = clamp((a0[1] - pr.horizon) / 300.0)
            line(F, top, lerp(0.9, 2.0, k), mix(F.mood.ink, col, 0.4), a * lerp(0.25, 0.6, k), seed=seed + i,
                 wob=0.3, boil=0.2, twice=0)


def tufts(F: Frame, pr: Persp, z0: float, z1: float, col, x0: float = -40.0, x1: float = 40.0,
          gap: float = 0.42, hgt: float = 0.32, seed: int = 0, a: float = 0.7, keep=None, wind: float = 1.0,
          min_px: float = 9.0) -> None:
    """Rice (or grass) tufts on a grid of `gap` metres between depths z0 and z1: two or three short
    strokes each, batched one path a row (they are many and small). keep(x, z) -> bool leaves a
    tuft out where it returns False (the path, the water)."""
    c = F.c
    sc = F.scale
    z = z0
    j = 0
    while z < z1:
        s = pr.scale(z)
        if gap * s < min_px:
            break
        y = pr.horizon + pr.cam_h * s + F.cam.ty
        hh = hgt * s
        half = (W / 2.0 + 80.0) / s
        xa, xb = max(x0, -half - 2 * gap), min(x1, half + 2 * gap)
        pth = skia.Path()
        i0 = math.floor(xa / gap)
        for i in range(i0, int(xb / gap) + 1):
            xm = (i + 0.5 * rnd(i * 7 + j, seed)) * gap
            if keep is not None and not keep(xm, z):
                continue
            sx = pr.cx + (xm - pr.ox) * s
            sw = wind * 0.12 * hh * math.sin(F.t * 1.6 + xm * 0.9 + z * 0.4)
            for m in range(3):
                dx = (m - 1) * 0.07 * s
                lean = (m - 1) * 0.25 * hh
                hm = hh * (0.75 + 0.3 * rnd(i * 13 + j * 5 + m, seed + 1))
                pth.moveTo((sx + dx) * sc, y * sc)
                pth.quadTo((sx + dx + lean * 0.3 + sw * 0.4) * sc, (y - hm * 0.55) * sc,
                           (sx + dx + lean + sw) * sc, (y - hm) * sc)
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap,
                       StrokeWidth=max(0.8, 0.035 * s) * sc, Color=sk(col, a * clamp(gap * s / 30.0, 0.35, 1.0)))
        c.drawPath(pth, p)
        z += gap
        j += 1


def glints(F: Frame, pr: Persp, sun_x: float, z0: float = 1.5, z1: float = 120.0, n: int = 90, seed: int = 3,
           a: float = 0.9, spread: float = 0.12, col=(1.0, 0.98, 0.9), keep=None) -> None:
    """The sun on water between the rice: short bright dashes that twinkle, gathered round the
    column under the sun (screen x sun_x), wider toward us."""
    with F.screen():
        for i in range(n):
            u = rnd(seed + i, 1)
            z = z0 * (z1 / z0) ** u
            s = pr.scale(z)
            off = (rnd(seed + i, 2) - 0.5) * 2.0
            sx = sun_x + off * (W * spread + 0.25 * W * (1 - u)) * (0.4 + 0.6 * abs(off))
            xm = (sx - pr.cx) / s + pr.ox
            if keep is not None and not keep(xm, z):
                continue
            tw = 0.5 + 0.5 * math.sin(F.t * (2.0 + 3.0 * rnd(i, 3)) + 6.0 * rnd(i, 4))
            if tw < 0.35:
                continue
            y = pr.horizon + pr.cam_h * s + F.cam.ty
            L = max(3.0, 0.2 * s) * (0.6 + 0.8 * rnd(i, 5))
            line(F, np.array([[sx - L / 2, y], [sx + L / 2, y]]), max(1.0, 0.03 * s), col,
                 a * tw * (1 - 0.7 * abs(off)), seed=i, wob=0.0, twice=0, taper=0.8, grain=0.0)


def facade(F: Frame, pr: Persp, x: float, z0: float, z1: float, h_m: float, col, seed: int = 0, a: float = 1.0,
           windows: int = 2, sign=None, awning=None, lit: float = 0.0) -> np.ndarray:
    """A shop front along the street at lateral x from depth z0 to z1, h_m metres high: the wall,
    a row or two of windows and an abstract sign board (colour blocks, never letters)."""
    P = quad(F, pr, x, z0, z1, 0.0, h_m)
    with F.screen():
        wash(F, P, col, a, seed=seed, edge=0.18, grad=0.08, tex=0.6)
        line(F, np.vstack([P[1], P[2]]), 1.4, a=0.6 * a, seed=seed + 1, wob=0.3, twice=0)
        line(F, np.vstack([P[0], P[1]]), 1.4, a=0.6 * a, seed=seed + 2, wob=0.3, twice=0)
        d = z1 - z0
        if sign is not None:
            S = quad(F, pr, x, z0 + 0.08 * d, z1 - 0.08 * d, h_m * 0.62, h_m * 0.78)
            wash(F, S, hexc(sign) if isinstance(sign, str) else sign, a, seed=seed + 3, edge=0.15)
            line(F, np.vstack([S, S[:1]]), 1.0, a=0.5 * a, seed=seed + 4, wob=0.2, twice=0)
            for k in range(3):
                u0 = 0.2 + 0.22 * k
                B = quad(F, pr, x, z0 + d * u0, z0 + d * (u0 + 0.14), h_m * 0.66, h_m * 0.74)
                wash(F, B, hexc("#F4EFE4"), 0.8 * a, seed=seed + 5 + k, edge=0.05, tex=0.2)
        if awning is not None:
            Aw = quad(F, pr, x, z0 + 0.05 * d, z1 - 0.05 * d, h_m * 0.5, h_m * 0.58)
            wash(F, Aw, hexc(awning) if isinstance(awning, str) else awning, a, seed=seed + 9, edge=0.2)
        for k in range(windows):
            u0 = (k + 0.25) / windows
            Wn = quad(F, pr, x, z0 + d * u0, z0 + d * (u0 + 0.5 / windows), h_m * 0.12, h_m * 0.44)
            wash(F, Wn, mix(hexc("#7F8D9A"), hexc("#FFD892"), lit), a, seed=seed + 10 + k, edge=0.1)
            line(F, np.vstack([Wn, Wn[:1]]), 1.0, a=0.5 * a, seed=seed + 12 + k, wob=0.2, twice=0)
    return P


def mist_band(F: Frame, y: float, hgt: float, col, a: float = 0.6) -> None:
    """A soft band of mist along screen height y (the horizon's haze, hgt px thick)."""
    with F.screen():
        y = y + F.cam.ty
        D = F.S(np.array([[0.0, y - hgt], [W, y + hgt]]))
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, D[0][1]), skia.Point(0, D[1][1])],
                                                   [sk(col, 0.0), sk(col, a), sk(col, 0.0)], [0.0, 0.5, 1.0]))
        F.c.drawRect(skia.Rect.MakeLTRB(D[0][0], D[0][1], D[1][0], D[1][1]), p)
