"""A page turned.

The picture is a page of a book bound at the frame's left edge. To turn it, a roll comes across
from the right, leaning at first so that the upper corner lifts first: what the roll has passed
is wound over it and lies, face down, on the part of the page not yet reached, and where the
page has gone the next page shows. Both pages go on living while the page turns: turn() is given
the two frames of the same moment.

    band = turn(old, new, u)        # (h, w, 3) uint8 pictures of the picture band, u 0..1
"""

from __future__ import annotations

import math
from functools import cache

import cv2
import numpy as np

PAPER = np.array([218, 205, 178], np.float32)  # the back of a painted cloth


@cache
def _grid(h: int, w: int) -> tuple:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return xx, yy


@cache
def _weave(h: int, w: int) -> np.ndarray:
    rng = np.random.default_rng(11)
    xx, yy = _grid(h, w)
    k = 2.1 * 1920 / w
    return (
        1.0
        + 0.02 * np.sin(xx * k) * np.sin(yy * k)
        + 0.012 * cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2)
    )[..., None]


def _ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _line(h: int, w: int, u: float) -> tuple:
    """Where the page leaves the book when a part u of it is turned: the roll's radius, the
    direction across it, and a point on its line."""
    e = _ease(u)
    r = w * (0.050 + 0.055 * math.sin(math.pi * min(1.0, u * 1.15)))  # the roll
    lean = 0.50 * (1.0 - _ease(min(1.0, u / 0.8)))  # it leans, then stands upright
    nx, ny = math.cos(lean), -math.sin(lean)  # across the roll, toward what is being turned
    # from past the lower right corner to past the spine
    x_from = w + h * math.tan(0.50) * 0.5 + 0.02 * w
    cx = x_from + (-(math.pi * 0.5) * r - 0.02 * w - x_from) * e
    return r, nx, ny, cx, h * 0.5


def turn(old: np.ndarray, new: np.ndarray, u: float) -> np.ndarray:
    """The band with the old page a part u of the way turned over the new one."""
    if u <= 0:
        return old
    if u >= 1:
        return new
    h, w = old.shape[:2]
    xx, yy = _grid(h, w)
    r, nx, ny, cx, cy = _line(h, w, u)
    s = (xx - cx) * nx + (yy - cy) * ny  # how far each place is past the line
    back_src = cv2.GaussianBlur(old, (0, 0), 6.0 * w / 1920)
    out = np.where((s <= 0)[..., None], old, new).astype(np.float32)

    def lift(d):  # the page's place d past the line, seen at this place of the frame
        k = d - s
        mx, my = xx + nx * k, yy + ny * k
        ok = (mx >= 0) & (mx <= w - 1) & (my >= 0) & (my <= h - 1)
        return mx, my, ok

    # what the turned page keeps from the light: on the page still lying, beside and under it;
    # on the next page, under the roll
    edge = math.pi * r - 2.0 * s  # the lying flap's page place: beyond the page's edge, no flap
    mx, my, flap = lift(np.where(s < 0, edge, 0.0))
    flap &= s < 0
    cover = cv2.GaussianBlur(flap.astype(np.float32), (0, 0), 0.9 * r + 1)
    reach = 1.0 - 0.42 * np.clip(cover * 1.5, 0, 1) * (s < 0)
    under = 0.42 * np.exp(-np.clip(s, 0, None) / (1.25 * r)) * (s >= 0)
    rows = ((yy + ny * (math.pi * 0.5 * r)) >= -r) & (yy <= h + r)
    out *= (reach - under * rows)[..., None]
    # the roll's lower half: the page's face, turning away from the eye
    on = (s > 0) & (s < r)
    d1 = r * np.arcsin(np.clip(s / r, 0, 1))
    mx1, my1, ok1 = lift(d1)
    face = cv2.remap(old, mx1, my1, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    shade1 = 1.0 - 0.40 * np.clip(s / r, 0, 1) ** 2.2
    m1 = (on & ok1)[..., None]
    out = np.where(m1, face.astype(np.float32) * shade1[..., None], out)
    # its upper half: the page's back, coming over
    d2 = r * (math.pi - np.arcsin(np.clip(s / r, 0, 1)))
    mx2, my2, ok2 = lift(d2)
    paper = PAPER * _weave(h, w)
    through = cv2.remap(back_src, mx2, my2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    q = np.clip(s / r, 0, 1)
    sheen = 0.97 - 0.30 * q**2.2 + 0.07 * np.exp(-(((q - 0.45) / 0.16) ** 2))
    back2 = (paper * 0.80 + through.astype(np.float32) * 0.20) * sheen[..., None]
    out = np.where((on & ok2)[..., None], back2, out)
    # the flap: the page's back lying on the page
    through = cv2.remap(back_src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    tone = 0.97 - 0.05 * np.exp(s / (1.5 * r))  # s < 0 here: a breath darker beside the roll
    back1 = (paper * 0.80 + through.astype(np.float32) * 0.20) * tone[..., None]
    out = np.where(flap[..., None], back1, out)
    return np.clip(out, 0, 255).astype(np.uint8)
