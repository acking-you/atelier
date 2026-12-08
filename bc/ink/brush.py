"""bc.ink.brush: ink on paper. Strokes that press, travel and lift; washes that pool at their
edges and granulate; dabs. Everything is drawn with skia on a canvas that already carries its
matrix, in the units of that canvas, and is a pure function of its arguments and seed.

    stroke(c, [(0, 0), (40, -30), (90, -20)], 9.0, dry=0.6, seed=3)     # one stroke of the brush
    wash(c, polygon, INDIGO, a=0.5, a1=0.0, seed=4)                     # a graded wash
    dabs(c, X, Y, 4.0, 2.4, ROT, GREEN, 0.7)                            # leaves, blossom

A stroke is its centreline and a width that changes along it (pressed in at the start, thinning
to a tip); its ink gathers a little at the edges; `dry` lets the paper show through in streaks
toward its end (飞白). Texture comes from strokes laid by the hundred, never from a noise image.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import clamp, hexc, mix, rnd, sk, smooth, spline, vn

__all__ = ["INK", "PAPER", "WHITE", "INDIGO", "STONE_GREEN", "GRASS", "OCHRE", "VERMILION",
           "GAMBOGE", "PINK", "ROSE",
           "stroke", "wash", "dabs", "dab", "hair", "centreline", "path_of", "blur"]

INK = hexc("#211D1C")              # warm black
PAPER = hexc("#F1E9D9")            # rice paper
WHITE = hexc("#FBF8F0")            # lead white
INDIGO = hexc("#3B4B6B")           # 花青
STONE_GREEN = hexc("#5F8F82")      # 石绿
GRASS = hexc("#7E9A5A")            # 草绿
OCHRE = hexc("#B4763F")            # 赭石
VERMILION = hexc("#D43F2A")        # 朱砂: the kite, the sun, the seal, nothing else
GAMBOGE = hexc("#E3B44A")          # 藤黄
PINK = hexc("#EDA6B0")
ROSE = hexc("#D46C7C")


def blur(sigma: float):
    return skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.01, float(sigma)))


def path_of(P, closed: bool = False) -> skia.Path:
    pa = skia.Path()
    pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], closed)
    return pa


def centreline(P, step: float = 1.5, curve: bool = True):
    """The stroke's path through control points P, resampled every `step`: (points, arclength)."""
    P = np.asarray(P, dtype=np.float64)
    C = spline(P, max(8, len(P) * 10)) if (curve and len(P) >= 3) else P
    d = np.hypot(np.diff(C[:, 0]), np.diff(C[:, 1]))
    s = np.concatenate([[0.0], np.cumsum(d)])
    L = float(s[-1])
    if L < 1e-6:
        return C[:1].repeat(2, axis=0) + np.array([[0.0, 0.0], [0.01, 0.0]]), np.array([0.0, 0.01])
    n = max(3, int(L / max(step, 0.5)) + 2)
    u = np.linspace(0.0, L, n)
    return np.stack([np.interp(u, s, C[:, 0]), np.interp(u, s, C[:, 1])], axis=1), u


def _frame(C):
    d = np.gradient(C, axis=0)
    ln = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    T = d / ln[:, None]
    return T, np.stack([-T[:, 1], T[:, 0]], axis=1)


def _outline(C, W, T, N):
    hw = W[:, None] * 0.5
    Lp, Rp = C + N * hw, C - N * hw
    a = np.linspace(-math.pi / 2, math.pi / 2, 6)
    cap1 = C[-1] + hw[-1] * (np.outer(np.cos(a), T[-1]) + np.outer(np.sin(a), N[-1]))
    cap0 = C[0] + hw[0] * (np.outer(np.cos(a), -T[0]) - np.outer(np.sin(a), N[0]))
    return np.vstack([Lp, cap1[::-1], Rp[::-1], cap0[::-1]])


def stroke(c: skia.Canvas, P, w, col=INK, a: float = 0.9, seed: int = 0, dry: float = 0.0,
           press: float = 0.14,
           lift: float = 0.3, tip: float = 0.2, wobble: float = 0.06, soft: float = 0.3,
           pool: float = 0.18, curve: bool = True) -> None:
    """One stroke of the brush through P. w: its width (a number: pressed in over the first
    `press` of its length and lifted to `tip` of its width over the last `lift`; or a list: the
    width at each control point). dry 0..1: how much paper shows through toward its end."""
    if a <= 0.003:
        return
    seq = not np.isscalar(w)
    wmax = float(max(w)) if seq else float(w)
    if wmax <= 0.05:
        return
    C, u = centreline(P, max(0.8, wmax * 0.3), curve)
    v = u / float(u[-1])
    if seq:
        W = np.interp(v, np.linspace(0.0, 1.0, len(w)), np.asarray(w, dtype=np.float64))
    else:
        pressed = 0.5 + 0.5 * smooth(v / max(press, 1e-6))
        W = w * pressed * (tip + (1.0 - tip) * smooth((1.0 - v) / max(lift, 1e-6)))
    W = np.maximum(0.3, W * (1.0 + wobble * (2.0 * vn(u * 0.045 + seed * 3.7, seed) - 1.0)))
    T, N = _frame(C)
    pa = path_of(_outline(C, W, T, N), True)
    streaks = dry > 0.01 and wmax >= 2.2
    if streaks:
        b = pa.getBounds()
        b.outset(3.0, 3.0)
        c.saveLayer(b, None)
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)))
    if soft > 0:
        p.setMaskFilter(blur(soft))
    c.drawPath(pa, p)
    if pool > 0 and wmax >= 2.0:
        pp = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a * pool)),
                        StrokeWidth=max(0.5, 0.12 * wmax))
        pp.setStyle(skia.Paint.kStroke_Style)
        pp.setMaskFilter(blur(0.5))
        c.drawPath(pa, pp)
    if streaks:
        nb = int(wmax / 1.25) + 2
        n = len(C)
        for k in range(nb):
            o = ((k + 0.5) / nb * 2.0 - 1.0) * 0.9 + 0.12 * (rnd(seed, 50 + k) - 0.5)
            i0 = int(n * (1.0 - dry) * rnd(seed, 100 + k) * 0.85)
            if n - i0 < 3:
                continue
            S = C[i0:] + N[i0:] * (W[i0:, None] * 0.5 * o)
            sp = skia.Paint(AntiAlias=True, Color=sk((0.0, 0.0, 0.0),
                                                     clamp(dry * (0.3 + 0.65 * rnd(seed,
                                                         200 + k)))),
                            StrokeWidth=max(0.5, wmax / nb * (0.35 + 0.9 * rnd(seed, 150 + k))))
            sp.setStyle(skia.Paint.kStroke_Style)
            sp.setStrokeCap(skia.Paint.kRound_Cap)
            sp.setBlendMode(skia.BlendMode.kDstOut)
            on = 3.0 + 26.0 * rnd(seed, 250 + k) ** 2
            off = 2.0 + 22.0 * rnd(seed, 300 + k)
            sp.setPathEffect(skia.DashPathEffect.Make([on, off], 40.0 * rnd(seed, 350 + k)))
            c.drawPath(path_of(S, False), sp)
        c.restore()


def hair(c: skia.Canvas, P, w: float = 1.0, col=INK, a: float = 0.7, curve: bool = False) -> None:
    """A hairline: a thin plain line through P (strings, reeds, ripples)."""
    if a <= 0.003:
        return
    P = np.asarray(P, dtype=np.float64)
    if curve and len(P) >= 3:
        P = spline(P, max(8, len(P) * 8))
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)), StrokeWidth=float(w))
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeCap(skia.Paint.kRound_Cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    c.drawPath(path_of(P, False), p)


def wash(c: skia.Canvas, P, col, a: float = 0.5, a1: float | None = None, y0: float | None = None,
         y1: float | None = None, soft: float = 1.5, grain: float = 0.5, seed: int = 0, edge=None,
         edge_a: float = 0.35, edge_w: float = 1.6, mid: float = 0.45) -> None:
    """A wash over the polygon P: alpha a at y0 (default its top) grading to a1 at y1 (its bottom);
    it granulates (soft darker and lighter dabs, laid inside it); `edge`: a line of points where
    the pigment gathers (a ridge)."""
    P = np.asarray(P, dtype=np.float64)
    pa = P if isinstance(P, skia.Path) else path_of(P, True)
    b = pa.getBounds()
    a1 = a if a1 is None else a1
    y0 = b.top() if y0 is None else y0
    y1 = b.bottom() if y1 is None else y1
    lb = skia.Rect.MakeLTRB(b.left() - 6, b.top() - 6, b.right() + 6, b.bottom() + 6)
    c.saveLayer(lb, None)
    sh = skia.GradientShader.MakeLinear([skia.Point(0.0, float(y0)), skia.Point(0.0, float(y1))],
                                        [sk(col, clamp(a)), sk(col, clamp(a + (a1 - a) * 0.62)),
                                         sk(col, clamp(a1))],
                                        [0.0, mid, 1.0])
    p = skia.Paint(AntiAlias=True, Shader=sh)
    if soft > 0:
        p.setMaskFilter(blur(soft))
    c.drawPath(pa, p)
    if grain > 0:
        n = int(min(700.0, b.width() * b.height() / 1500.0 * grain))
        c.save()
        c.clipPath(pa, skia.ClipOp.kIntersect, True)
        for i in range(n):
            x = b.left() + b.width() * rnd(seed, i)
            y = b.top() + b.height() * rnd(seed, 1000 + i)
            r = 5.0 + 30.0 * rnd(seed, 2000 + i) ** 2
            k = clamp(1.0 - (y - y0) / max(1e-6, y1 - y0)) if a1 < a else 1.0
            if rnd(seed, 3000 + i) > 0.5:
                q = skia.Paint(AntiAlias=True, Color=sk(col,
                                                        clamp(0.16 * a * grain * (0.3 + 0.7 * k))))
            else:
                q = skia.Paint(AntiAlias=True, Color=sk((0.0, 0.0, 0.0), clamp(0.13 * grain)))
                q.setBlendMode(skia.BlendMode.kDstOut)
            q.setMaskFilter(blur(r * 0.4))
            c.drawOval(skia.Rect.MakeLTRB(x - r * 1.5, y - r, x + r * 1.5, y + r), q)
        c.restore()
    c.restore()
    if edge is not None and edge_a > 0:
        q = skia.Paint(AntiAlias=True, Color=sk(col, clamp(edge_a)), StrokeWidth=edge_w)
        q.setStyle(skia.Paint.kStroke_Style)
        q.setStrokeJoin(skia.Paint.kRound_Join)
        q.setMaskFilter(blur(0.7))
        c.drawPath(path_of(edge, False), q)


def dab(c: skia.Canvas, x: float, y: float, rx: float, ry: float, rot: float = 0.0, col=INK,
        a: float = 0.8, soft: float = 0.3) -> None:
    """One touch of the brush tip: a small oval, turned."""
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)))
    if soft > 0:
        p.setMaskFilter(blur(soft))
    c.save()
    c.translate(x, y)
    if rot:
        c.rotate(math.degrees(rot))
    c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), p)
    c.restore()


def dabs(c: skia.Canvas, X, Y, RX, RY, ROT, col, a: float = 0.8, soft: float = 0.3) -> None:
    """Many dabs of one colour and strength, in one path."""
    X = np.asarray(X, dtype=np.float64)
    n = len(X)
    if n == 0 or a <= 0.003:
        return
    Y, RX, RY, ROT = (np.broadcast_to(np.asarray(q, dtype=np.float64), (n,)) for q in (Y, RX, RY,
            ROT))
    pa = skia.Path()
    for i in range(n):
        o = skia.Path()
        o.addOval(skia.Rect.MakeLTRB(-RX[i], -RY[i], RX[i], RY[i]))
        m = skia.Matrix.RotateRad(float(ROT[i]))
        m.postTranslate(float(X[i]), float(Y[i]))
        o.transform(m)
        pa.addPath(o)
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)))
    if soft > 0:
        p.setMaskFilter(blur(soft))
    c.drawPath(pa, p)
