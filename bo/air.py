"""What is in the air over a canvas: rain, smoke, sparks, fireworks, dust in a sunbeam, sheets of
paper, a far bus. All of it is dabs of the same brush (bo/dabs.py), drawn in canvas px on a
canvas that carries the camera, and all of it depends only on the time and on fixed numbers
(hash01): nothing is simulated from frame to frame.
"""

from __future__ import annotations

import math

import numpy as np
import skia

from mv.engine.prims import hash01

from .dabs import TAU, _col, bird, dab

PLUS = skia.BlendMode.kPlus
SCREEN = skia.BlendMode.kScreen


def _pen(width: float, rgb, alpha: float = 1.0, mode=None) -> skia.Paint:
    p = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeWidth=width,
        Color=_col(rgb, alpha),
    )
    if mode is not None:
        p.setBlendMode(mode)
    return p


def rain(
    c: skia.Canvas,
    t: float,
    box,
    n: int = 240,
    slant: float = 0.16,
    length: float = 52.0,
    speed: float = 2100.0,
    col=(0.80, 0.86, 0.98),
    alpha: float = 0.42,
    seed: int = 0,
    width: float = 2.4,
) -> None:
    """Rain as short slanting strokes falling through the box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    ids = np.arange(n) + seed * 613
    u, v, k = hash01(ids, 1), hash01(ids, 2), hash01(ids, 3)
    pen = _pen(width, col, alpha)
    tall = y1 - y0 + length
    for i in range(n):
        sp = speed * (0.7 + 0.6 * k[i])
        y = y0 - length + (v[i] * tall + t * sp) % tall
        x = x0 + (u[i] * (x1 - x0) - slant * (y - y0)) % (x1 - x0)
        ln = length * (0.6 + 0.8 * k[i])
        pen.setAlphaf(alpha * (0.45 + 0.55 * k[i]))
        pen.setStrokeWidth(width * (0.6 + 0.7 * k[i]))
        c.drawLine(x, y, x - slant * ln, y + ln, pen)


def ripples(
    c: skia.Canvas,
    t: float,
    box,
    n: int = 22,
    col=(0.86, 0.90, 1.0),
    alpha: float = 0.5,
    seed: int = 0,
    size: float = 30.0,
    flat: float = 0.3,
) -> None:
    """Rings where drops land on wet ground: each opens and fades, then another somewhere else."""
    x0, y0, x1, y1 = box
    p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style)
    for i in range(n):
        per = 0.9 + 0.8 * float(hash01(i + seed * 71, 1))
        turn = math.floor(t / per + float(hash01(i + seed * 71, 2)))
        life = (t / per + float(hash01(i + seed * 71, 2))) % 1.0
        x = x0 + float(hash01(i * 131 + turn * 17 + seed, 3)) * (x1 - x0)
        y = y0 + float(hash01(i * 131 + turn * 17 + seed, 4)) * (y1 - y0)
        near = 0.5 + 0.8 * (y - y0) / max(1.0, y1 - y0)
        r = size * near * (0.15 + 0.85 * life)
        p.setStrokeWidth(2.6 * near * (1 - life))
        p.setColor(_col(col, alpha * (1 - life) ** 1.5))
        c.drawOval(skia.Rect.MakeLTRB(x - r, y - r * flat, x + r, y + r * flat), p)


def smoke(
    c: skia.Canvas,
    t: float,
    x: float,
    y: float,
    n: int = 10,
    rise: float = 150.0,
    spread: float = 46.0,
    size: float = 26.0,
    col=(0.93, 0.93, 0.95),
    period: float = 4.0,
    alpha: float = 0.36,
    lean: float = 0.25,
    seed: int = 0,
) -> None:
    """Smoke or steam from (x, y): soft dabs that rise, widen, lean with the air and thin out."""
    for i in range(n):
        life = (t / period + i / n + 0.37 * float(hash01(i + seed * 53, 1))) % 1.0
        wob = math.sin(t * 0.9 + i * 2.1) * spread * 0.35 * life
        px = (
            x
            + lean * rise * life * life
            + wob
            + (float(hash01(i + seed * 53, 2)) - 0.5) * spread * life
        )
        py = y - rise * life
        s = size * (0.45 + 1.1 * life)
        a = alpha * min(1.0, life / 0.12) * (1 - life) ** 1.3
        dab(c, px - s * 0.35, py + s * 0.08, px + s * 0.35, py - s * 0.08, s, col, i + seed, a)


def sparks(
    c: skia.Canvas,
    t: float,
    x: float,
    y: float,
    r: float = 34.0,
    n: int = 16,
    col=(1.0, 0.92, 0.62),
    seed: int = 0,
) -> None:
    """A sparkler: short bright rays from (x, y), new ones every two frames, and a small glow."""
    tick = math.floor(t * 15)
    core = skia.Paint(
        AntiAlias=True,
        BlendMode=PLUS,
        Shader=skia.GradientShader.MakeRadial(
            skia.Point(x, y), r * 1.5, [_col(col, 0.55), _col(col, 0.0)]
        ),
    )
    c.drawCircle(x, y, r * 1.5, core)
    pen = _pen(2.2, col, 0.95, PLUS)
    for i in range(n):
        a = TAU * float(hash01(i * 7 + tick * 131 + seed, 1))
        ln = r * (0.35 + 0.65 * float(hash01(i * 7 + tick * 131 + seed, 2)))
        s = 0.25 + 0.3 * float(hash01(i * 7 + tick * 131 + seed, 3))
        pen.setStrokeWidth(1.4 + 1.6 * float(hash01(i + tick, 4)))
        c.drawLine(
            x + math.cos(a) * ln * s,
            y + math.sin(a) * ln * s,
            x + math.cos(a) * ln,
            y + math.sin(a) * ln,
            pen,
        )


def burst(
    c: skia.Canvas,
    t: float,
    t0: float,
    x: float,
    y: float,
    r: float,
    col,
    n: int = 38,
    seed: int = 0,
    life: float = 2.3,
    inner=None,
    launch: float = 430.0,
    droop: float = 0.17,
) -> float:
    """One firework that opens at t0 at (x, y) to about r across, painted: the rocket's climb
    before it, then loaded strokes that fly out from the middle, each a short comet of three
    dabs (pale and hot at its head, the colour deepening behind), slowing and sagging; at the
    end their heads are left as gold points that wink and fall. Gives back how bright it is
    (0..1), for the light it throws on the scene."""
    age = t - t0
    if -0.55 < age < 0:  # the rocket goes up
        u = 1 + age / 0.55
        hy = y + launch * (1 - u) ** 1.7
        dab(c, x + 4 * math.sin(age * 31), hy + 46, x, hy, 6.0, (1.0, 0.86, 0.6), seed, 0.85 * u)
        return 0.0
    if age < 0 or age > life:
        return 0.0
    k = age / life
    fade = min(1.0, (1 - k) / 0.55) ** 1.2
    halo = skia.Paint(
        AntiAlias=True,
        BlendMode=SCREEN,
        Shader=skia.GradientShader.MakeRadial(
            skia.Point(x, y + droop * r * age * age * 0.5),
            r * 1.25,
            [
                _col(col, 0.34 * fade + 0.5 * max(0.0, 1 - age / 0.25)),
                _col(col, 0.12 * fade),
                _col(col, 0.0),
            ],
            [0.0, 0.5, 1.0],
        ),
    )
    c.drawCircle(x, y, r * 1.25, halo)
    ids = np.arange(n) + seed * 211
    ang = TAU * (np.arange(n) + 0.7 * hash01(ids, 1)) / n
    far = 0.58 + 0.42 * hash01(ids, 2)
    wide = 0.75 + 0.5 * hash01(ids, 3)

    def place(a: float, reach: float) -> tuple[float, float]:
        a = max(0.0, a)
        return reach * (1 - math.exp(-3.1 * a)), droop * r * a * a

    tw = math.floor(t * 12)
    size = r / 34.0
    for ring, (tint, reach, every) in enumerate(((col, 1.0, 1), (inner, 0.5, 2))):
        if tint is None:
            continue
        for i in range(0, n, every):
            dx, dy = math.cos(ang[i]) * far[i], math.sin(ang[i]) * far[i]
            if k < 0.72:
                for j in (2, 1, 0):  # the tail first, the head on top
                    o0, s0 = place(age - 0.085 * (j + 1), reach)
                    o1, s1 = place(age - 0.085 * j, reach)
                    heat = (0.46 if j == 0 else 0.14 if j == 1 else 0.0) + max(0.0, 0.45 - age)
                    rgb = [v + (1.0 - v) * min(1.0, heat) for v in tint]
                    a = fade * (1.0, 0.85, 0.6)[j] * min(1.0, (0.72 - k) / 0.12)
                    dab(
                        c,
                        x + dx * r * o0,
                        y + dy * r * o0 + s0,
                        x + dx * r * o1,
                        y + dy * r * o1 + s1,
                        size * wide[i] * (1.0, 0.8, 0.55)[j] * (1.25 if ring == 0 else 0.9),
                        rgb,
                        i * 3 + j + seed,
                        a,
                    )
            if k > 0.5 and ring == 0:  # what is left: gold points that wink and fall
                o1, s1 = place(age, reach)
                on = float(hash01(i * 5 + tw * 13 + seed, 5)) > 0.4
                a = min(1.0, (k - 0.5) / 0.1) * (1 - k) / 0.5 * (1.0 if on else 0.25)
                gx, gy = x + dx * r * o1, y + dy * r * o1 + s1 + 40 * (k - 0.5)
                dab(c, gx, gy, gx + 0.6, gy + 1.5, size * 0.62, (1.0, 0.90, 0.62), i + seed, a)
    return max(max(0.0, 1 - age / 0.3), 0.6 * fade)


def motes(
    c: skia.Canvas,
    t: float,
    box,
    n: int = 40,
    col=(1.0, 0.95, 0.8),
    seed: int = 0,
    size: float = 4.0,
    alpha: float = 0.55,
) -> None:
    """Dust in a sunbeam (or fireflies, or far lights): small bright dabs that drift slowly and
    come and go."""
    x0, y0, x1, y1 = box
    pen = _pen(size, col, alpha, SCREEN)
    for i in range(n):
        h = hash01(np.arange(4) + i * 29 + seed * 401)
        x = x0 + (h[0] * (x1 - x0) + 14 * math.sin(t * (0.3 + 0.4 * h[2]) + 9 * h[1])) % (x1 - x0)
        y = y0 + (h[1] * (y1 - y0) - t * (4 + 10 * h[3]) + 10 * math.sin(t * 0.5 + 7 * h[0])) % (
            y1 - y0
        )
        a = 0.5 + 0.5 * math.sin(t * (0.8 + 1.4 * h[3]) + TAU * h[2])
        pen.setAlphaf(alpha * a * a)
        pen.setStrokeWidth(size * (0.5 + h[2]))
        c.drawPoint(x, y, pen)


def stars(
    c: skia.Canvas,
    t: float,
    box,
    n: int = 40,
    seed: int = 0,
    size: float = 4.5,
    col=(1.0, 0.97, 0.86),
) -> None:
    """Stars in a night sky: points that stay where they are and each wink in their own time."""
    x0, y0, x1, y1 = box
    pen = _pen(size, col, 1.0, SCREEN)
    for i in range(n):
        h = hash01(np.arange(4) + i * 37 + seed * 577)
        a = 0.25 + 0.75 * max(0.0, math.sin(t * (0.9 + 1.8 * h[2]) + TAU * h[3])) ** 2
        pen.setAlphaf(0.85 * a)
        pen.setStrokeWidth(size * (0.45 + 0.9 * h[2]))
        c.drawPoint(x0 + h[0] * (x1 - x0), y0 + h[1] * (y1 - y0), pen)


def sheets(
    c: skia.Canvas,
    t: float,
    t0: float,
    mouths,
    n: int = 90,
    up: float = 1500.0,
    drift: float = 160.0,
    size: float = 26.0,
    seed: int = 0,
    wings: float | None = None,
    col=(0.99, 0.98, 0.95),
) -> None:
    """Sheets of paper thrown up from the mouths [(x, y), ...] at t0: each climbs fast, slows,
    turns over and over as it goes on rising on the warm air, and drifts. wings: the age (s)
    from which a sheet beats like a bird instead of tumbling."""
    if t < t0:
        return
    ids = np.arange(n) + seed * 331
    late = 0.9 * hash01(ids, 1)
    for i in range(n):
        age = t - t0 - late[i]
        if age <= 0:
            continue
        h = hash01(np.arange(5) + i * 41 + seed * 977)
        mx, my = mouths[i % len(mouths)]
        # a fast start that eases into a steady climb
        rise = (
            up * (0.55 + 0.6 * h[0]) * (1 - math.exp(-1.5 * age)) * 0.5 + 95.0 * (0.6 + h[1]) * age
        )
        x = (
            mx
            + (h[2] - 0.5) * 120
            + drift * (h[3] - 0.35) * age
            + 26 * math.sin(age * (1.4 + h[1]) + 6 * h[4])
        )
        y = my - rise
        s = size * (0.7 + 0.6 * h[4])
        if wings is not None and age > wings * (0.8 + 0.4 * h[2]):
            bird(c, x, y, s * 1.5, age * (2.2 + h[1]) + h[3], rgb=col)
            continue
        turn = age * (5.0 + 5.0 * h[0]) + TAU * h[3]
        flat = 0.22 + 0.78 * abs(math.sin(turn))
        ang = 0.9 * math.sin(turn * 0.43 + h[2] * 6)
        dx, dy = math.cos(ang) * s * 0.5, math.sin(ang) * s * 0.5
        shade = 0.10 * (math.sin(turn) < 0)
        dab(
            c,
            x - dx,
            y - dy,
            x + dx,
            y + dy,
            s * 0.8 * flat,
            [v - shade for v in col],
            i + seed,
            0.96,
        )


def far_bus(
    c: skia.Canvas,
    x: float,
    y: float,
    size: float,
    face: float = 1.0,
    dust: float = 1.0,
    t: float = 0.0,
    body=(0.95, 0.94, 0.90),
) -> None:
    """A small bus far off, its wheels at (x, y): a pale block, a dark line of windows, a stripe,
    and the dust it raises behind it."""
    for i in range(5):
        k = (t * 0.9 + i / 5) % 1.0
        dab(
            c,
            x - face * size * (0.7 + 1.6 * k),
            y - size * 0.1 * k,
            x - face * size * (0.9 + 1.6 * k),
            y - size * (0.12 + 0.3 * k),
            size * (0.25 + 0.4 * k),
            (0.86, 0.80, 0.68),
            40 + i,
            0.30 * dust * (1 - k),
        )
    dab(c, x - size * 0.5, y - size * 0.28, x + size * 0.5, y - size * 0.28, size * 0.52, body, 3)
    dab(
        c,
        x - size * 0.42,
        y - size * 0.40,
        x + size * 0.40,
        y - size * 0.40,
        size * 0.16,
        (0.28, 0.33, 0.46),
        4,
    )
    dab(
        c,
        x - size * 0.46,
        y - size * 0.20,
        x + size * 0.46,
        y - size * 0.20,
        size * 0.07,
        (0.25, 0.42, 0.74),
        5,
    )
    for wx in (-0.3, 0.3):
        dab(
            c,
            x + wx * size,
            y - size * 0.03,
            x + wx * size + 0.5,
            y - size * 0.03,
            size * 0.16,
            (0.2, 0.2, 0.26),
            6,
        )


def shade(
    c: skia.Canvas,
    x: float,
    y: float,
    rx: float,
    ry: float,
    alpha: float = 0.16,
    rgb=(0.36, 0.38, 0.62),
) -> None:
    """A cloud's shadow on the land: a soft cool patch (move it with the time)."""
    sh = skia.GradientShader.MakeRadial(
        skia.Point(0, 0),
        1.0,
        [_col(rgb, alpha), _col(rgb, alpha * 0.6), _col(rgb, 0.0)],
        [0.0, 0.55, 1.0],
    )
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    c.drawCircle(
        0, 0, 1.0, skia.Paint(AntiAlias=True, Shader=sh, BlendMode=skia.BlendMode.kMultiply)
    )
    c.restore()
