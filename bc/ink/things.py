"""bc.ink.things: the boat, the kite and its string, the sun and the moon, lanterns, the seal,
birds. Small things that move: all drawn live, each a few strokes."""
from __future__ import annotations

import math

import numpy as np
import skia

from .brush import (GAMBOGE, INK, OCHRE, PAPER, VERMILION, WHITE, blur, dab, hair, path_of, stroke,
                    wash)
from .core import TAU, clamp, hexc, lerp, mix, rnd, shade, sk, smooth, vn

__all__ = ["boat", "kite", "string", "sun", "moon", "glow", "lantern", "seal", "bird", "kite_tip"]


def boat(c: skia.Canvas, x: float, y: float, L: float = 250.0, seed: int = 0, a: float = 0.9,
         tilt: float = 0.0, col=INK, oar: bool = True, post: bool = True) -> None:
    """A small boat in one stroke of the brush, (x, y) the middle of its waterline: a hull that
    swells and thins, a pale plank line, an oar laid at the stern, a post at the bow for a
    lantern."""
    c.save()
    c.translate(x, y)
    if tilt:
        c.rotate(math.degrees(tilt))
    keel = [(-0.5 * L, -0.13 * L), (-0.37 * L, -0.065 * L), (-0.13 * L, -0.036 * L),
            (0.14 * L, -0.036 * L), (0.38 * L, -0.07 * L), (0.5 * L, -0.155 * L)]
    stroke(c, keel, [0.012 * L, 0.066 * L, 0.088 * L, 0.088 * L, 0.066 * L, 0.012 * L], col, a=a,
           seed=seed, dry=0.45, soft=0.4, wobble=0.03)
    hair(c, [(-0.4 * L, -0.085 * L), (-0.13 * L, -0.064 * L), (0.14 * L, -0.064 * L),
             (0.4 * L, -0.092 * L)], max(0.8, L * 0.006),
         PAPER, 0.35 * a, curve=True)
    for q in (-0.2, 0.16):
        hair(c, [(q * L, -0.075 * L), (q * L + 0.012 * L, -0.045 * L)], max(0.8, L * 0.006), PAPER,
             0.25 * a)
    if oar:
        hair(c, [(-0.3 * L, -0.105 * L), (-0.62 * L, 0.012 * L)], max(1.0, L * 0.008), col,
             0.75 * a)
    if post:
        hair(c, [(0.4 * L, -0.085 * L), (0.405 * L, -0.3 * L)], max(1.0, L * 0.008), col, 0.8 * a)
    c.restore()


def kite_tip(x: float, y: float, s: float, rot: float) -> tuple:
    """Where the string is tied: the middle of the kite."""
    return x, y


def kite(c: skia.Canvas, x: float, y: float, s: float, rot: float, t: float, col=VERMILION,
         a: float = 1.0, seed: int = 0,
         wind=(-1.0, 0.2), flutter: float = 1.0, tail: float = 1.0) -> None:
    """A paper kite at (x, y), s tall, turned by rot (radians): a diamond with a fold down its
    middle, two ribs, and two paper tails that stream downwind and ripple."""
    cr, sr = math.cos(rot), math.sin(rot)

    def R(u, v):
        return (x + u * cr - v * sr, y + u * sr + v * cr)
    top, right, bot, left = R(0, -0.56 * s), R(0.4 * s, -0.08 * s), R(0, 0.58 * s), R(-0.4 * s,
            -0.08 * s)
    # the tails first (they hang behind the kite)
    wl = math.hypot(*wind) or 1.0
    wx, wy = wind[0] / wl, wind[1] / wl
    for k in range(2):
        n = 16
        ln = s * (2.4 + 0.6 * k) * tail
        P = []
        for i in range(n + 1):
            q = i / n
            wob = flutter * s * 0.16 * q * math.sin(q * 9.0 - t * (7.0 + k) + seed + k * 1.7)
            dx = (wx * 0.75 + 0.0) * ln * q
            dy = (wy * 0.75 + 0.42 * q) * ln * q + 0.1 * ln * q
            P.append((bot[0] + dx - wy * wob + (k - 0.5) * s * 0.1 * q, bot[1] + dy + wx * wob))
        hair(c, P, max(1.2, s * 0.06), col, 0.85 * a, curve=True)
    c.drawPath(path_of([top, right, bot, left], True), skia.Paint(AntiAlias=True, Color=sk(col, a),
            MaskFilter=blur(0.35)))
    c.drawPath(path_of([top, right, bot], True), skia.Paint(AntiAlias=True,
                                                            Color=sk(shade(col, -0.1), 0.55 * a)))
    hair(c, [top, bot], max(0.8, s * 0.03), mix(col, INK, 0.6), 0.6 * a)
    hair(c, [left, right], max(0.8, s * 0.03), mix(col, INK, 0.6), 0.6 * a)


def string(c: skia.Canvas, a_pt, b_pt, sag: float = 0.1, col=INK, a: float = 0.5,
           w: float = 0.9) -> None:
    """A kite's string from the hand to the kite, hanging a little."""
    ax, ay, bx, by = float(a_pt[0]), float(a_pt[1]), float(b_pt[0]), float(b_pt[1])
    d = math.hypot(bx - ax, by - ay)
    P = [(ax, ay), ((ax + bx) / 2, (ay + by) / 2 + sag * d), (bx, by)]
    pa = skia.Path()
    pa.moveTo(*P[0])
    pa.quadTo(P[1][0], P[1][1] + sag * d, bx, by)
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)), StrokeWidth=w)
    p.setStyle(skia.Paint.kStroke_Style)
    c.drawPath(pa, p)


def glow(c: skia.Canvas, x: float, y: float, r: float, col, a: float = 0.5,
         blend=skia.BlendMode.kScreen, power: float = 2.0, sy: float = 1.0) -> None:
    """A soft light: alpha a at the centre falling to nothing at r."""
    if a <= 0.003 or r <= 0:
        return
    us = [i / 6.0 for i in range(7)]
    sh = skia.GradientShader.MakeRadial(skia.Point(0.0, 0.0), r, [sk(col,
            clamp(a * (1.0 - u) ** power)) for u in us], us)
    p = skia.Paint(AntiAlias=True, Shader=sh)
    p.setBlendMode(blend)
    c.save()
    c.translate(x, y)
    if sy != 1.0:
        c.scale(1.0, sy)
    c.drawCircle(0.0, 0.0, r, p)
    c.restore()


def sun(c: skia.Canvas, x: float, y: float, r: float, a: float = 0.9, col=VERMILION,
        halo: float = 0.3) -> None:
    """The sun of an ink painting: a flat red disc, its edge a little soft."""
    glow(c, x, y, r * 5.0, mix(col, GAMBOGE, 0.5), halo * a, power=1.8)
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)),
                                     MaskFilter=blur(r * 0.035 + 0.4)))


def moon(c: skia.Canvas, x: float, y: float, r: float, a: float = 0.95,
         col=(0.98, 0.96, 0.88)) -> None:
    glow(c, x, y, r * 7.0, (0.7, 0.8, 1.0), 0.22 * a, power=2.0)
    glow(c, x, y, r * 2.2, col, 0.35 * a, power=1.6)
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)), MaskFilter=blur(0.6)))


def lantern(c: skia.Canvas, x: float, y: float, s: float, lit: float = 1.0,
            col=hexc("#F2A04A")) -> None:
    """A paper lantern hanging at (x, y), s tall (call after the hour is laid: it gives light)."""
    c.drawOval(skia.Rect.MakeLTRB(x - s * 0.38, y, x + s * 0.38, y + s),
               skia.Paint(AntiAlias=True, Color=sk(mix(col, INK, 0.5 * (1 - lit)), 0.95)))
    if lit > 0.01:
        c.drawOval(skia.Rect.MakeLTRB(x - s * 0.2, y + s * 0.2, x + s * 0.2, y + s * 0.8),
                   skia.Paint(AntiAlias=True, Color=sk(hexc("#FFE9B0"), clamp(lit)),
                              MaskFilter=blur(s * 0.12)))
        glow(c, x, y + s * 0.5, s * 5.0, col, 0.45 * lit)
        glow(c, x, y + s * 0.5, s * 1.8, hexc("#FFD890"), 0.5 * lit)


def seal(c: skia.Canvas, x: float, y: float, s: float, a: float = 0.92, seed: int = 3) -> None:
    """A red seal, s square, its top left at (x, y): carved lines that are no word."""
    rc = skia.Rect.MakeXYWH(x - 2, y - 2, s + 4, s + 4)
    c.saveLayer(rc, None)
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, s, s), s * 0.12, s * 0.12,
                    skia.Paint(AntiAlias=True, Color=sk(VERMILION, a)))
    p = skia.Paint(AntiAlias=True, Color=sk((0, 0, 0), 1.0), StrokeWidth=s * 0.075)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeCap(skia.Paint.kSquare_Cap)
    p.setBlendMode(skia.BlendMode.kDstOut)
    m = s * 0.2
    g = (s - 2 * m) / 3.0
    pa = skia.Path()
    pa.moveTo(x + m, y + m)
    pa.lineTo(x + m + 2 * g, y + m)
    pa.lineTo(x + m + 2 * g, y + m + g)
    pa.lineTo(x + m, y + m + g)
    pa.lineTo(x + m, y + m + 3 * g)
    pa.lineTo(x + m + g, y + m + 3 * g)
    pa.lineTo(x + m + g, y + m + 2 * g)
    pa.lineTo(x + m + 3 * g, y + m + 2 * g)
    pa.moveTo(x + m + 3 * g, y + m)
    pa.lineTo(x + m + 3 * g, y + m + g)
    pa.moveTo(x + m + 2 * g, y + m + 3 * g)
    pa.lineTo(x + m + 3 * g, y + m + 3 * g)
    c.drawPath(pa, p)
    q = skia.Paint(AntiAlias=True, Color=sk((0, 0, 0), 0.5))
    q.setBlendMode(skia.BlendMode.kDstOut)
    for i in range(26):                                   # the stone's wear
        c.drawCircle(x + s * rnd(seed, i), y + s * rnd(seed, 50 + i),
                     s * (0.012 + 0.03 * rnd(seed, 100 + i) ** 2), q)
    c.restore()


def bird(c: skia.Canvas, x: float, y: float, s: float, flap: float, col=INK, a: float = 0.8,
         face: int = 1) -> None:
    """A bird far off in two strokes: its wings up (flap +1) or down (-1)."""
    lift = s * 0.45 * flap
    for sg in (-1.0, 1.0):
        P = [(x, y), (x + sg * s * 0.45, y - lift * 0.9 - s * 0.12),
             (x + sg * s, y - lift * 0.55 + s * 0.05)]
        hair(c, P, max(0.9, s * 0.16), col, a, curve=True)
    c.drawCircle(x + face * s * 0.08, y, max(0.7, s * 0.1), skia.Paint(AntiAlias=True,
            Color=sk(col, a)))
