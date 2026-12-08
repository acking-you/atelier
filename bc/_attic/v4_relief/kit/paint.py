"""bc.kit.paint: the brushes. Fills, gradients, soft shapes, glows and dabs on a skia canvas that
already carries its matrix (a Frame layer or a sprite), so every size is in world units.

Colours are (r, g, b) floats 0..1. Shapes are point arrays (N, 2); `smooth=True` rounds a polygon
through the midpoints of its edges, which is how most painted shapes here are made: a few hashed
control points, rounded.
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np
import skia

from .core import clamp, sk

__all__ = ["path", "fill", "lin", "rad", "stroke", "glow", "oval", "clip_to", "layer_alpha",
           "dabs", "pnt", "ADD", "SCREEN", "MULT"]

ADD = skia.BlendMode.kPlus
SCREEN = skia.BlendMode.kScreen
MULT = skia.BlendMode.kMultiply


def path(P, closed: bool = True, smooth: bool = False) -> skia.Path:
    """A skia path through the points; smooth rounds it through the midpoints of its edges."""
    P = np.asarray(P, dtype=np.float64)
    pa = skia.Path()
    n = len(P)
    if n == 0:
        return pa
    if not smooth or n < 3:
        pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], closed)
        return pa
    if closed:
        if np.allclose(P[0], P[-1]):
            P = P[:-1]
            n -= 1
        M = (P + np.roll(P, -1, axis=0)) * 0.5
        pa.moveTo(float(M[-1, 0]), float(M[-1, 1]))
        for i in range(n):
            pa.quadTo(float(P[i, 0]), float(P[i, 1]), float(M[i, 0]), float(M[i, 1]))
        pa.close()
    else:
        M = (P[:-1] + P[1:]) * 0.5
        pa.moveTo(float(P[0, 0]), float(P[0, 1]))
        for i in range(1, n - 1):
            pa.quadTo(float(P[i, 0]), float(P[i, 1]), float(M[i, 0]), float(M[i, 1]))
        pa.lineTo(float(P[-1, 0]), float(P[-1, 1]))
    return pa


def pnt(col=None, a: float = 1.0, blur: float = 0.0, blend=None, shader=None,
        stroke_w: float = 0.0, cap: bool = True) -> skia.Paint:
    p = skia.Paint(AntiAlias=True)
    if shader is not None:
        p.setShader(shader)
        p.setAlphaf(clamp(a))
    else:
        p.setColor(sk(col, clamp(a)))
    if blur > 0.0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend is not None:
        p.setBlendMode(blend)
    if stroke_w > 0.0:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke_w)
        if cap:
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def _shape(P, smooth):
    if isinstance(P, skia.Rect):
        pa = skia.Path()
        pa.addRect(P)
        return pa
    return P if isinstance(P, skia.Path) else path(P, True, smooth)


def fill(c: skia.Canvas, P, col, a: float = 1.0, blur: float = 0.0, blend=None,
         smooth: bool = False) -> None:
    if a <= 0.002:
        return
    c.drawPath(_shape(P, smooth), pnt(col, a, blur, blend))


def _stops(cols, pos, a):
    if isinstance(a, (int, float)):
        a = [a] * len(cols)
    colors = [sk(cc, clamp(aa)) for cc, aa in zip(cols, a)]
    return colors, (list(pos) if pos is not None else None)


def lin(c: skia.Canvas, P, p0, p1, cols, pos=None, a=1.0, blur: float = 0.0, blend=None,
        smooth: bool = False) -> None:
    """A linear gradient fill from p0 to p1 (cols at pos; a one alpha or one per stop)."""
    colors, ps = _stops(cols, pos, a)
    sh = skia.GradientShader.MakeLinear([skia.Point(*map(float, p0)), skia.Point(*map(float, p1))],
                                        colors, ps)
    c.drawPath(_shape(P, smooth), pnt(None, 1.0, blur, blend, sh))


def rad(c: skia.Canvas, P, cx: float, cy: float, r: float, cols, pos=None, a=1.0,
        blur: float = 0.0, blend=None, smooth: bool = False, sy: float = 1.0) -> None:
    """A radial gradient fill about (cx, cy) of radius r (sy squashes it vertically)."""
    colors, ps = _stops(cols, pos, a)
    m = skia.Matrix.Scale(1.0, sy) if sy != 1.0 else None
    if m is not None:
        m.postTranslate(0.0, cy - cy * sy)
        sh = skia.GradientShader.MakeRadial(skia.Point(cx, cy), max(r, 1e-3), colors, ps,
                                            skia.TileMode.kClamp, 0, m)
    else:
        sh = skia.GradientShader.MakeRadial(skia.Point(cx, cy), max(r, 1e-3), colors, ps)
    c.drawPath(_shape(P, smooth), pnt(None, 1.0, blur, blend, sh))


def stroke(c: skia.Canvas, P, w: float, col, a: float = 1.0, blur: float = 0.0, smooth=False,
           closed: bool = False, blend=None, cap: bool = True) -> None:
    if a <= 0.002 or w <= 0:
        return
    pa = P if isinstance(P, skia.Path) else path(P, closed, smooth)
    c.drawPath(pa, pnt(col, a, blur, blend, None, w, cap))


def glow(c: skia.Canvas, x: float, y: float, r: float, col, a: float = 1.0, blend=SCREEN,
         power: float = 2.0, sy: float = 1.0) -> None:
    """A soft light: alpha falling from a at the centre to 0 at r (a power curve); sy squashes it
    vertically (a pool of light on the ground)."""
    if a <= 0.002 or r <= 0:
        return
    n = 7
    us = [i / (n - 1) for i in range(n)]
    colors = [sk(col, clamp(a * (1.0 - u) ** power)) for u in us]
    sh = skia.GradientShader.MakeRadial(skia.Point(0.0, 0.0), r, colors, us)
    p = skia.Paint(AntiAlias=True, Shader=sh)
    if blend is not None:
        p.setBlendMode(blend)
    c.save()
    c.translate(x, y)
    if sy != 1.0:
        c.scale(1.0, sy)
    c.drawCircle(0.0, 0.0, r, p)
    c.restore()


def oval(c: skia.Canvas, x: float, y: float, rx: float, ry: float, col, a: float = 1.0,
         rot: float = 0.0, blur: float = 0.0, blend=None) -> None:
    if a <= 0.002:
        return
    p = pnt(col, a, blur, blend)
    if rot:
        c.save()
        c.translate(x, y)
        c.rotate(math.degrees(rot))
        c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), p)
        c.restore()
    else:
        c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), p)


@contextmanager
def clip_to(c: skia.Canvas, P, smooth: bool = False):
    c.save()
    c.clipPath(_shape(P, smooth), skia.ClipOp.kIntersect, True)
    try:
        yield c
    finally:
        c.restore()


@contextmanager
def layer_alpha(c: skia.Canvas, a: float, blend=None):
    """Everything drawn inside composited at once with alpha a (no double darkening where
    shapes overlap)."""
    p = skia.Paint(Alphaf=clamp(a))
    if blend is not None:
        p.setBlendMode(blend)
    c.saveLayer(None, p)
    try:
        yield c
    finally:
        c.restore()


def dabs(c: skia.Canvas, X, Y, RX, RY, ROT, cols, alphas, blur: float = 0.0, blend=None,
         levels: int = 6) -> None:
    """Many brush dabs (ellipses) at once. Dabs that share a colour and a rounded alpha are put
    in one path, so thousands cost a few draws. cols: one colour or one per dab."""
    X = np.asarray(X, dtype=np.float64)
    n = len(X)
    if n == 0:
        return
    Y, RX, RY, ROT = (np.broadcast_to(np.asarray(v, dtype=np.float64), (n,)) for v in (Y, RX, RY, ROT))
    al = np.broadcast_to(np.asarray(alphas, dtype=np.float64), (n,))
    one = isinstance(cols, tuple) and len(cols) == 3 and not isinstance(cols[0], tuple)
    groups: dict = {}
    for i in range(n):
        a = float(al[i])
        if a <= 0.004:
            continue
        col = cols if one else cols[i]
        q = round(a * levels) / levels or 1.0 / levels
        groups.setdefault((col, q), []).append(i)
    for (col, q), idx in groups.items():
        pa = skia.Path()
        for i in idx:
            rx, ry = float(RX[i]), float(RY[i])
            if ROT[i] == 0.0:
                pa.addOval(skia.Rect.MakeLTRB(X[i] - rx, Y[i] - ry, X[i] + rx, Y[i] + ry))
            else:
                o = skia.Path()
                o.addOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry))
                m = skia.Matrix.RotateRad(float(ROT[i]))
                m.postTranslate(float(X[i]), float(Y[i]))
                o.transform(m)
                pa.addPath(o)
        c.drawPath(pa, pnt(col, q, blur, blend))
