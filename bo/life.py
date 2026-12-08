"""What moves in a painted layer without leaving its place: leaves and grass in wind, a chest
that breathes, a body that shifts its weight, a head or an arm that turns a little.

Each is a BEND: bend(x, y, t) gives, for places of the canvas (arrays, canvas px), how far the
paint there has moved. The layers of a scene are drawn through them (scene.Space.back, .card).
"""

from __future__ import annotations

import math

import cv2
import numpy as np

TAU = 2 * math.pi


def weight(mask: np.ndarray, size: tuple, soft: float = 6.0) -> np.ndarray:
    """A mask (any size, true where the bend acts) as a soft weight at a quarter of the canvas."""
    w, h = size
    m = cv2.resize(mask.astype(np.float32), (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(m, (0, 0), soft / 4)


def _at(wt: np.ndarray, x, y):
    return cv2.remap(
        wt,
        (x / 4.0).astype(np.float32),
        (y / 4.0).astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=0,
    )


def wind(wt: np.ndarray, amp: float = 6.0, period: float = 2.4, wave: float = 800.0, seed=0.0):
    """Wind through what the weight marks: waves that travel to the right, gusts that come and
    go, every place a little out of step with its neighbours."""

    def bend(x, y, t):
        w = _at(wt, x, y)
        ph = TAU * (t / period - x / wave) + seed
        gust = 0.62 + 0.38 * np.sin(
            TAU * (t / (period * 3.3) - x / (wave * 2.9) + y / (wave * 3.7))
        )
        s = np.sin(ph + 0.9 * np.sin(0.37 * ph + y / 170.0))
        dx = amp * w * gust * (s + 0.32 * np.sin(2.3 * ph + y / 57.0))
        dy = 0.24 * amp * w * gust * np.cos(1.3 * ph + x / 83.0)
        return dx, dy

    return bend


def breathe(
    box: tuple, amp: float = 0.012, period: float = 3.4, phase: float = 0.0, sway=0.0, wt=None
):
    """Someone who stands or sits in the box (x0, y0, x1, y1): the chest rises and falls (the
    feet stay), and the weight shifts a little from side to side. wt: their own shape as a
    weight (weight()), when they are part of a canvas and what is round them must stay."""
    x0, y0, x1, y1 = box
    cx, hgt = (x0 + x1) / 2, (y1 - y0)

    def bend(x, y, t):
        inside = np.clip((x - x0) / 30 + 1, 0, 1) * np.clip((x1 - x) / 30 + 1, 0, 1)
        if wt is not None:
            inside = inside * _at(wt, x, y)
        up = np.clip((y1 - y) / hgt, 0, 1.3)  # 0 at the feet
        b = math.sin(TAU * t / period + phase)
        s = math.sin(TAU * t / (period * 2.3) + 1.7 * phase)
        dy = -amp * hgt * up * (0.5 + 0.5 * b) * inside
        dx = (
            sway * hgt * up * up * s + 0.25 * amp * (x - cx) * b * np.clip(up * 2 - 0.6, 0, 1)
        ) * inside
        return dx, dy

    return bend


def ripple(wt: np.ndarray, amp: float = 2.2, period: float = 2.1, wave: float = 46.0, seed=0.0):
    """Water: what the weight marks goes a little from side to side in bands that travel down
    toward the eye, each band out of step with the next (what the water holds trembles)."""

    def bend(x, y, t):
        w = _at(wt, x, y)
        ph = TAU * (t / period + y / wave) + seed
        dx = amp * w * (np.sin(ph) + 0.5 * np.sin(2.7 * ph + x / 190.0))
        dy = 0.3 * amp * w * np.sin(0.6 * ph + x / 120.0)
        return dx, dy

    return bend


def turn(pivot: tuple, reach: float, angle, soft: float = 0.35, centre: tuple | None = None):
    """What lies within reach of the centre (the pivot, if none is given) turns about the pivot
    by angle(t) radians (a head that nods, a hand that pats, a body that rocks), fading out
    toward the edge of its reach."""
    px, py = pivot
    qx, qy = centre or pivot

    def bend(x, y, t):
        dx, dy = x - px, y - py
        r = np.hypot(x - qx, y - qy) / reach
        w = np.clip((1.0 - r) / soft, 0, 1)
        a = angle(t) * w
        c, s = np.cos(a) - 1.0, np.sin(a)
        return dx * c - dy * s, dx * s + dy * c

    return bend


def both(*bends):
    def bend(x, y, t):
        ax, ay = 0.0, 0.0
        for b in bends:
            bx, by = b(x, y, t)
            ax, ay = ax + bx, ay + by
        return ax, ay

    return bend
