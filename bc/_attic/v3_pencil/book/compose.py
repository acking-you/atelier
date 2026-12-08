"""bc.book.compose: putting pictures together on the page. Clips, mirror images, panels laid on
the page, a page turned over the picture, a layer drawn at an alpha.

    with clip(F, poly):  ...                       # draw only inside a world polygon
    with mirror(F, y_water): ...                    # draw upside down about a line (a reflection)
    with alpha_layer(F, 0.4): ...                   # draw a group at an opacity
    panel(F, (l, t, r, b), draw, k=arrive)          # a small picture laid on the page
    page_turn(F, u, draw_new, seed)                 # the next picture wiping in from the left

Everything drawn inside keeps using the same Frame and its world mapping; these only change the
canvas (its clip and matrix) round it. A `draw(F)` handed to panel or page_turn may set F.cam,
F.mood and F.p freely: they are put back afterwards.
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np
import skia

from .canvas import PAPER, Frame, dev_path
from .core import BAND_BOT, BAND_TOP, CX, CY, H, W, A, clamp, ease, hexc, mix, rnd, rrect_pts, sk, vn
from .pencil import line, loop

__all__ = ["clip", "mirror", "alpha_layer", "keep", "panel", "page_turn", "edge_pts", "wipe_x"]


@contextmanager
def keep(F: Frame):
    """Put back the camera, the mood and the layer after a block that changes them."""
    cam, mood, p = F.cam, F.mood, F.p
    try:
        yield F
    finally:
        F.cam, F.mood, F.p = cam, mood, p


@contextmanager
def clip(F: Frame, P, aa: bool = True):
    """Draw only inside the closed polygon P (world points of the current layer)."""
    F.c.save()
    F.c.clipPath(F.path(P, True), skia.ClipOp.kIntersect, aa)
    try:
        yield F
    finally:
        F.c.restore()


@contextmanager
def mirror(F: Frame, y: float):
    """Everything drawn inside is flipped upside down about the world line y of the current layer
    (a reflection in water or in a polished floor)."""
    yd = float(F.S(np.array([[0.0, y]]))[0][1])
    F.c.save()
    F.c.translate(0.0, 2.0 * yd)
    F.c.scale(1.0, -1.0)
    try:
        yield F
    finally:
        F.c.restore()


@contextmanager
def alpha_layer(F: Frame, a: float, blend=None):
    """Draw a group into its own layer and lay it down at opacity a."""
    p = skia.Paint(Alphaf=clamp(a))
    if blend is not None:
        p.setBlendMode(blend)
    F.c.saveLayer(None, p)
    try:
        yield F
    finally:
        F.c.restore()


def edge_pts(x: float, seed: int, tilt: float = 0.0, amp: float = 7.0, y0: float = -40.0,
             y1: float = H + 40.0, n: int = 28) -> np.ndarray:
    """A torn-paper vertical edge at screen x (top to bottom), wobbling by amp px."""
    ys = np.linspace(y0, y1, n)
    w = amp * (2 * vn(ys / 60.0 + seed * 3.7, seed) - 1) + 0.4 * amp * (2 * vn(ys / 17.0 + seed, seed + 1) - 1)
    return np.stack([x + w + tilt * (ys - CY), ys], 1)


def wipe_x(u: float) -> float:
    """Where the turning page's edge is (screen x) at progress u of the turn (0 off the left side,
    1 off the right side)."""
    return -80.0 + (W + 160.0) * ease(clamp(u))


def page_turn(F: Frame, u: float, draw_new, seed: int = 0, tilt: float = 0.06) -> None:
    """The next picture comes in from the left like a turned page: everything left of the page's
    edge is the new picture; a soft shadow lies on the old one along the edge. u is the turn's
    progress (0 nothing yet, 1 done). Call after drawing the old picture."""
    if u <= 0.0:
        return
    x = wipe_x(u)
    E = edge_pts(x, seed, tilt)
    region = np.vstack([[[-200.0, -200.0], [E[0, 0], -200.0]], E, [[E[-1, 0], H + 200.0], [-200.0, H + 200.0]]])
    with keep(F):
        F.p = None
        if u < 1.0:
            # the shadow the lifted page casts on the old picture
            sh = skia.Paint(AntiAlias=True, Color=sk(hexc("#3B3330"), 0.22 * math.sin(math.pi * clamp(u))))
            sh.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22.0 * F.scale))
            F.c.drawPath(dev_path(F.S(np.vstack([E + (18.0, 0.0), E[::-1] + (-30.0, 0.0)])), True), sh)
        F.c.save()
        F.c.clipPath(dev_path(F.S(region), True), skia.ClipOp.kIntersect, True)
        draw_new(F)
        F.c.restore()
        if u < 1.0:
            F.p = None
            line(F, E, 1.6, hexc("#8C8078"), 0.5, seed=seed, wob=0.4, twice=0)     # the page's own edge


def panel(F: Frame, rect, draw, k: float = 1.0, seed: int = 0, rot: float = 0.0, border: float = 1.0,
          shadow: float = 1.0, fit: str = "cover") -> None:
    """A small picture laid on the page in the screen rectangle rect = (l, t, r, b): `draw(F)` paints
    a whole 1920x1080 picture, shown scaled into the rectangle (fit 'cover' fills it). k is how far
    it has arrived (0 not there ... 1 lying in place: it drops in a little larger, turned, and
    fades in). rot: the panel's turn in radians when it lies in place."""
    if k <= 0.0:
        return
    l, t, r, b = rect
    e = ease(clamp(k))
    grow = 1.0 + 0.06 * (1.0 - e)
    ang = rot + 0.05 * (1.0 - e) * (1 if seed % 2 else -1)
    cx, cy = (l + r) / 2.0, (t + b) / 2.0 - 14.0 * (1.0 - e)
    w, h = (r - l) * grow, (b - t) * grow
    s = max(w / W, h / H) if fit == "cover" else min(w / W, h / H)
    sc = F.scale
    outline = rrect_pts(-w / 2, -h / 2, w / 2, h / 2, 6.0, 4)
    ca, sa = math.cos(ang), math.sin(ang)
    P = outline @ np.array([[ca, sa], [-sa, ca]]) + (cx, cy)
    with keep(F):
        F.p = None
        a = clamp(k * 1.6)
        if shadow > 0:
            p = skia.Paint(AntiAlias=True, Color=sk(hexc("#5A4E46"), 0.22 * a * shadow))
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10.0 * sc))
            F.c.drawPath(dev_path(F.S(P + (6.0, 9.0)), True), p)
        F.c.saveLayer(None, skia.Paint(Alphaf=a))
        F.c.drawPath(dev_path(F.S(P), True), skia.Paint(AntiAlias=True, Color=sk(PAPER)))
        F.c.save()
        F.c.clipPath(dev_path(F.S(P), True), skia.ClipOp.kIntersect, True)
        F.c.translate(cx * sc, cy * sc)
        F.c.rotate(math.degrees(ang))
        F.c.scale(s, s)
        F.c.translate(-CX * sc, -CY * sc)
        draw(F)
        F.c.restore()
        F.p = None
        if border > 0:
            loop(F, P, 2.0, a=0.85 * border, seed=seed + 5, wob=0.6, boil=0.3)
        F.c.restore()


def band_rect(pad: float = 0.0) -> tuple:
    """The picture's band on the page (screen units), shrunk by pad."""
    return (pad, BAND_TOP + pad, W - pad, BAND_BOT - pad)
