"""The city's windows, 236.42 to 247.53 (LRC 50 and 51): from his lit window the camera draws back
until his is one of hundreds; lights go out and come on with the beats; on the hit at 243.08 the
windows become rows of one same worker, and on the hit at 246.97 windows again. The owner named
it the best of the city (2026-12-05): it stays as it is. The rest of the city is in commute.py
(216.42 to 236.42) and meeting.py (247.53 to 278.08).
"""

from __future__ import annotations

import math

import numpy as np
import skia

from mv.engine.prims import hash01

from . import dabs
from .stage import (
    TALL,
    WIDE,
    Cam,
    clamp,
    ease,
    lerp,
    seg,
)
from .tableau import BEAT, BEAT0, Tab

# ---- 236.42: the towers -------------------------------------------------------------------------
T_TOWERS, T_ROWS, T_UNROWS = 236.416, 243.083, 246.97  # the bar line; the two strongest hits
COLS, ROWS = 34, 21  # windows across the canvas, and down it
PITCH = (WIDE / COLS, TALL / ROWS)
HIS = (17, 10)  # his window
BIG = 2  # the towers' canvas is painted twice the usual size


def _cells():
    ids = np.arange(COLS * ROWS)
    lit = hash01(ids, 11) < 0.56
    warm = hash01(ids, 12) < 0.72
    lit[HIS[1] * COLS + HIS[0]] = warm[HIS[1] * COLS + HIS[0]] = True
    gap = np.isin(ids % COLS, (8, 26))  # the sky between two towers
    return lit & ~gap, warm, gap


def _desk(c, x, y, w, h, dark):
    """A window's worker, side on: the chair's back, a body bent a little toward the desk, the
    head, an arm out to the keys, the desk, and the bright screen he faces."""
    p = skia.Paint(AntiAlias=True, Color=dark)
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.17, y + h * 0.48, x + w * 0.21, y + h), p)
    body = skia.Path()
    body.addPoly(
        [
            skia.Point(x + w * 0.24, y + h),
            skia.Point(x + w * 0.26, y + h * 0.52),
            skia.Point(x + w * 0.40, y + h * 0.46),
            skia.Point(x + w * 0.46, y + h),
        ],
        True,
    )
    c.drawPath(body, p)
    c.drawCircle(x + w * 0.385, y + h * 0.30, h * 0.135, p)
    arm = skia.Paint(
        AntiAlias=True,
        Color=dark,
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=h * 0.085,
        StrokeCap=skia.Paint.kRound_Cap,
    )
    c.drawLine(x + w * 0.40, y + h * 0.58, x + w * 0.60, y + h * 0.70, arm)
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.52, y + h * 0.74, x + w * 0.98, y + h * 0.80), p)
    c.drawRect(skia.Rect.MakeLTRB(x + w * 0.76, y + h * 0.58, x + w * 0.79, y + h * 0.76), p)
    c.drawRect(
        skia.Rect.MakeLTRB(x + w * 0.70, y + h * 0.30, x + w * 0.86, y + h * 0.60),
        skia.Paint(AntiAlias=True, Color=skia.Color(214, 232, 255)),
    )


def _draw_towers(figures: bool) -> np.ndarray:
    s = BIG
    surf = skia.Surface(WIDE * s, TALL * s)
    c = surf.getCanvas()
    c.scale(s, s)
    lit, warm, gap = _cells()
    if figures:
        c.clear(skia.Color(196, 202, 222))
    else:
        c.clear(skia.Color(22, 28, 66))
        for k, (a, b, col) in enumerate(
            ((0, 11, (38, 44, 92)), (13, 34, (44, 48, 100)), (35, 46, (34, 40, 86)))
        ):
            c.drawRect(
                skia.Rect.MakeLTRB(a * PITCH[0], 0, b * PITCH[0], TALL),
                skia.Paint(Color=skia.Color(*col)),
            )
    for j in range(ROWS):
        for i in range(COLS):
            k = j * COLS + i
            x, y = i * PITCH[0] + 9, j * PITCH[1] + 10
            w, h = PITCH[0] - 18, PITCH[1] - 19
            if figures:  # the same worker in every place, the walls gone
                if not gap[k]:
                    _desk(c, x, y, w, h, skia.Color(44, 50, 96))
                    c.drawRect(
                        skia.Rect.MakeLTRB(x, y + h, x + w, y + h + 3),
                        skia.Paint(Color=skia.Color(120, 128, 168)),
                    )
                continue
            if gap[k]:
                continue
            if not lit[k]:
                c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(Color=skia.Color(18, 24, 58)))
                continue
            col = skia.Color(255, 214, 122) if warm[k] else skia.Color(206, 226, 255)
            c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), skia.Paint(Color=col))
            _desk(c, x, y, w, h, skia.Color(60, 44, 60) if warm[k] else skia.Color(40, 50, 90))
    return np.asarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[
        ..., :3
    ].copy()


def towers_motif() -> np.ndarray:
    return _draw_towers(False)


def rows_motif() -> np.ndarray:
    return _draw_towers(True)


towers_motif.rev = rows_motif.rev = 3


def _towers_cam(t, shot, w, h):
    """From his window out to the whole grid; at the end back toward his window."""
    cx, cy = (HIS[0] + 0.5) * PITCH[0] * BIG, (HIS[1] + 0.5) * PITCH[1] * BIG
    near, whole = Cam(cx, cy, 0.14 * w), Cam(w / 2, h / 2, w)
    # (each move begins before the one before it has come to rest: the camera never stands)
    out = near.mix(whole, ease(seg(t, T_TOWERS, 242.9)) ** 0.85)
    # among the rows the camera goes in until the marks are people, and on toward his window
    rows = Cam(lerp(w / 2, cx, 0.7), lerp(h / 2, cy, 0.7), 0.40 * w)
    back = Cam(cx, cy, 0.26 * w)
    return out.mix(rows, ease(seg(t, 242.4, 245.8))).mix(back, ease(seg(t, 245.2, 247.5)) ** 1.4)


def _towers(c, t, shot):
    """Windows go dark and others light up, a few on every beat."""
    if not (t < T_ROWS or t > T_UNROWS + 0.8):
        return
    lit, warm, gap = _cells()
    n = math.floor((t - BEAT0) / BEAT)
    age = (t - BEAT0) / BEAT - n
    for back in range(0, 14):
        beat_n = n - back
        if beat_n * BEAT + BEAT0 < T_TOWERS:
            break
        for q in range(6):
            k = int(hash01(beat_n * 31 + q, 7) * COLS * ROWS)
            i, j = k % COLS, k // COLS
            if gap[k] or (
                abs(i - HIS[0]) < 7 and abs(j - HIS[1]) < 5
            ):  # never beside his own window
                continue
            a = clamp((back + age) / 0.5) if back == 0 else 1.0
            x, y = (i * PITCH[0] + 9) * BIG, (j * PITCH[1] + 10) * BIG
            w, h = (PITCH[0] - 18) * BIG, (PITCH[1] - 19) * BIG
            on = not lit[k]
            col = ((1.0, 0.84, 0.48) if q % 3 else (0.80, 0.89, 1.0)) if on else (0.08, 0.10, 0.24)
            for r in range(3):
                yy = y + h * (0.2 + 0.3 * r)
                dabs.dab(c, x + 6, yy, x + w - 6, yy + 2, h * 0.42, col, k + r, a)
            if on:  # and the worker in it: body, head, desk, screen
                ink = (0.22, 0.17, 0.26)
                dabs.dab(
                    c, x + w * 0.33, y + h * 0.56, x + w * 0.35, y + h * 0.96, h * 0.30, ink, k, a
                )
                dabs.dab(
                    c,
                    x + w * 0.38,
                    y + h * 0.30,
                    x + w * 0.39,
                    y + h * 0.31,
                    h * 0.27,
                    ink,
                    k + 1,
                    a,
                )
                dabs.dab(
                    c,
                    x + w * 0.52,
                    y + h * 0.77,
                    x + w * 0.96,
                    y + h * 0.77,
                    h * 0.08,
                    ink,
                    k + 2,
                    a,
                )
                dabs.dab(
                    c,
                    x + w * 0.78,
                    y + h * 0.36,
                    x + w * 0.78,
                    y + h * 0.54,
                    h * 0.16,
                    (0.86, 0.92, 1.0),
                    k + 3,
                    a,
                )


SHOTS = [
    Tab(
        T_TOWERS,
        "towers",
        (towers_motif, (T_ROWS, rows_motif, 0.9), (T_UNROWS, towers_motif, 0.8)),
        cam=_towers_cam,
        over=_towers,
        wide=WIDE * BIG,
        tall=TALL * BIG,
    ),
]
