"""bc.kit.fx: light in the air. Shafts of light from a low sun, motes and seeds hanging in it,
fireflies, falling leaves and petals, snow, birds, a glow over the lens. Everything is a function
of the frame's time (hashed starting points, closed-form drift), so any frame stands alone."""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import TAU, clamp, hexc, htab, mix, rnd, sk
from .light import Light
from .paint import ADD, SCREEN, glow

__all__ = ["rays", "motes", "fireflies", "falling", "snowfall", "birds", "lens_glow", "dragonflies", "steam"]


def rays(F, sx: float, sy: float, L: Light | None = None, n: int = 9, length: float = 2400.0, a: float = 0.16,
         spread: float = 1.1, seed: int = 0, aim: float | None = None) -> None:
    """Soft shafts of light fanning from (sx, sy) (screen units), slowly breathing. aim: the angle
    they fan about (radians, 0 to the right, y down); default into the picture."""
    L = L or F.light
    c = F.c
    col = mix(L.sun, (1, 1, 1), 0.25)
    if aim is None:
        aim = math.atan2(620.0 - sy, 960.0 - sx)
    for i in range(n):
        u = (i + 0.5) / n
        ang = aim + (u - 0.5) * spread + 0.05 * math.sin(F.t * 0.21 + i * 1.9 + seed)
        wdt = (0.035 + 0.05 * rnd(seed, i)) * (0.8 + 0.2 * math.sin(F.t * 0.33 + i))
        al = a * (0.4 + 0.6 * rnd(seed, 40 + i)) * (0.75 + 0.25 * math.sin(F.t * 0.4 + i * 2.3))
        pa = skia.Path()
        pa.moveTo(sx, sy)
        pa.lineTo(sx + math.cos(ang - wdt) * length, sy + math.sin(ang - wdt) * length)
        pa.lineTo(sx + math.cos(ang + wdt) * length, sy + math.sin(ang + wdt) * length)
        pa.close()
        sh = skia.GradientShader.MakeRadial(skia.Point(sx, sy), length, [sk(col, clamp(al)), sk(col, clamp(al * 0.5)), sk(col, 0.0)],
                                            [0.0, 0.35, 1.0])
        p = skia.Paint(AntiAlias=True, Shader=sh)
        p.setBlendMode(SCREEN)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14.0))
        c.drawPath(pa, p)


def motes(F, n: int, box, L: Light | None = None, a: float = 0.6, size: float = 1.8, seed: int = 0,
          speed: float = 6.0, col=None) -> None:
    """Dust and seeds hanging in the light, drifting slowly up and across in box (l, t, r, b)."""
    L = L or F.light
    col = col if col is not None else mix(L.sun, (1, 1, 1), 0.4)
    l, t, r, b = box
    c = F.c
    for i in range(n):
        ph = rnd(seed, i)
        x0, y0 = l + (r - l) * rnd(seed, 100 + i), t + (b - t) * rnd(seed, 200 + i)
        x = l + ((x0 - l + F.t * speed * (0.4 + rnd(seed, 300 + i)) + 14.0 * math.sin(F.t * 0.5 + ph * 9)) % (r - l))
        y = t + ((y0 - t - F.t * speed * 0.4 * (0.3 + rnd(seed, 400 + i)) + 9.0 * math.sin(F.t * 0.37 + ph * 7)) % (b - t))
        tw = 0.5 + 0.5 * math.sin(F.t * (0.6 + ph) + ph * 20.0)
        s = size * (0.5 + 1.6 * rnd(seed, 500 + i) ** 3)
        glow(c, x, y, s * 3.0, col, clamp(a * tw * 0.55), ADD, 2.0)
        c.drawCircle(x, y, s * 0.55, skia.Paint(AntiAlias=True, Color=sk(col, clamp(a * tw))))


def fireflies(F, n: int, box, a: float = 0.9, seed: int = 0, col=(0.85, 1.0, 0.5)) -> None:
    """Fireflies blinking slowly over grass at dusk."""
    l, t, r, b = box
    c = F.c
    for i in range(n):
        ph = rnd(seed, i)
        x = l + (r - l) * ((rnd(seed, 100 + i) + 0.02 * math.sin(F.t * 0.3 + ph * 30) + F.t * 0.004 * (ph - 0.5)) % 1.0)
        y = t + (b - t) * ((rnd(seed, 200 + i) + 0.04 * math.sin(F.t * 0.23 + ph * 17)) % 1.0)
        k = max(0.0, math.sin(F.t * (0.5 + 0.6 * ph) + ph * 40.0)) ** 3
        if k < 0.02:
            continue
        glow(c, x, y, 16.0, col, clamp(a * k * 0.6), ADD, 2.2)
        c.drawCircle(x, y, 1.6, skia.Paint(AntiAlias=True, Color=sk((1.0, 1.0, 0.8), clamp(a * k))))


def falling(F, n: int, box, col=("#E8B93C", "#D99A2E", "#F0CF5A"), a: float = 1.0, seed: int = 0, speed: float = 46.0,
            size: float = 7.0, wind: float = 24.0, kind: str = "leaf") -> None:
    """Leaves, petals or seeds falling and tumbling through box (l, t, r, b)."""
    l, t, r, b = box
    c = F.c
    L = F.light
    for i in range(n):
        ph = rnd(seed, i)
        v = speed * (0.6 + 0.8 * rnd(seed, 100 + i))
        y = t + ((rnd(seed, 200 + i) * (b - t) + F.t * v) % (b - t))
        x = l + ((rnd(seed, 300 + i) * (r - l) + F.t * wind * (0.5 + ph) + 26.0 * math.sin(F.t * (0.7 + ph) + ph * 30)) % (r - l))
        rot = F.t * (1.0 + 2.0 * ph) + ph * 10
        flip = abs(math.cos(F.t * (1.3 + ph * 2) + ph * 5))
        s = size * (0.6 + 0.8 * rnd(seed, 400 + i))
        cc = hexc(col[int(rnd(seed, 500 + i) * len(col))]) if not isinstance(col[0], float) else col
        cc = tuple(min(1.0, q * (0.55 + 0.6 * flip) * (0.5 + 0.5 * max(L.key))) for q in cc)
        c.save()
        c.translate(x, y)
        c.rotate(math.degrees(rot))
        if kind == "leaf":
            pa = skia.Path()
            pa.moveTo(-s, 0)
            pa.quadTo(0, -s * 0.7 * flip - 0.6, s, 0)
            pa.quadTo(0, s * 0.7 * flip + 0.6, -s, 0)
            c.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(cc, a)))
        else:
            c.drawOval(skia.Rect.MakeLTRB(-s * 0.6, -s * 0.4 * flip - 0.4, s * 0.6, s * 0.4 * flip + 0.4),
                       skia.Paint(AntiAlias=True, Color=sk(cc, a)))
        c.restore()


def snowfall(F, n: int, box, a: float = 0.9, seed: int = 0, speed: float = 34.0, wind: float = 0.0) -> None:
    l, t, r, b = box
    c = F.c
    for i in range(n):
        ph = rnd(seed, i)
        d = 0.4 + 0.6 * rnd(seed, 100 + i)
        y = t + ((rnd(seed, 200 + i) * (b - t) + F.t * speed * d) % (b - t))
        x = l + ((rnd(seed, 300 + i) * (r - l) + F.t * wind * d + 12.0 * math.sin(F.t * (0.5 + ph) + ph * 30)) % (r - l))
        s = 1.0 + 2.4 * d * d
        p = skia.Paint(AntiAlias=True, Color=sk((1, 1, 1), clamp(a * (0.4 + 0.6 * d))))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.3 + (1.0 - d) * 1.2))
        c.drawCircle(x, y, s, p)


def birds(F, n: int, box, a: float = 0.8, seed: int = 0, size: float = 7.0, speed: float = 40.0, col=(0.2, 0.2, 0.26),
          vee: bool = False, face: int = 1) -> None:
    """A few birds far off crossing the sky, wings beating; vee: flying in a skein."""
    l, t, r, b = box
    c = F.c
    for i in range(n):
        ph = rnd(seed, i)
        if vee:
            k = (i + 1) // 2
            sgn = 1 if i % 2 else -1
            x = l + ((F.t * speed) % (r - l + 400.0)) - 200.0 - face * k * size * 3.0
            y = (t + b) / 2 + sgn * k * size * 1.4 + 4.0 * math.sin(F.t * 0.6 + i)
            if face < 0:
                x = r - (x - l)
        else:
            x = l + ((rnd(seed, 100 + i) * (r - l) + F.t * speed * (0.6 + 0.8 * ph)) % (r - l))
            y = t + (b - t) * rnd(seed, 200 + i) + 10.0 * math.sin(F.t * 0.5 + ph * 20)
        fl = math.sin(F.t * (5.0 + 3.0 * ph) + ph * 30)
        s = size * (0.7 + 0.6 * rnd(seed, 300 + i))
        pa = skia.Path()
        pa.moveTo(x - s, y - s * 0.5 * fl)
        pa.quadTo(x - s * 0.4, y - s * 0.15 * fl - s * 0.2, x, y)
        pa.quadTo(x + s * 0.4, y - s * 0.15 * fl - s * 0.2, x + s, y - s * 0.5 * fl)
        p = skia.Paint(AntiAlias=True, Color=sk(col, a), StrokeWidth=max(1.0, s * 0.22))
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawPath(pa, p)


def dragonflies(F, n: int, box, a: float = 1.0, seed: int = 0, size: float = 9.0) -> None:
    """Dragonflies hovering and darting over the field."""
    l, t, r, b = box
    c = F.c
    for i in range(n):
        ph = rnd(seed, i)
        k = math.floor(F.t * 0.5 + ph * 7)
        u = (F.t * 0.5 + ph * 7) - k
        e = clamp(u * 3.0)
        e = e * e * (3 - 2 * e)
        x0, y0 = rnd(seed * 31 + i, k), rnd(seed * 37 + i, k)
        x1, y1 = rnd(seed * 31 + i, k + 1), rnd(seed * 37 + i, k + 1)
        x = l + (r - l) * (x0 + (x1 - x0) * e) + 3.0 * math.sin(F.t * 9 + ph * 20)
        y = t + (b - t) * (y0 + (y1 - y0) * e) + 2.0 * math.sin(F.t * 11 + ph * 13)
        d = 1.0 if x1 >= x0 else -1.0
        p = skia.Paint(AntiAlias=True, Color=sk((0.75, 0.25, 0.2), a), StrokeWidth=size * 0.14)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawLine(x - d * size * 0.6, y, x + d * size * 0.5, y, p)
        wing = skia.Paint(AntiAlias=True, Color=sk((1, 1, 1), 0.5 * a))
        fl = 0.6 + 0.4 * math.sin(F.t * 60 + i)
        for sg in (-1, 1):
            c.drawOval(skia.Rect.MakeLTRB(x - size * 0.1, y + sg * size * 0.05 - size * 0.38 * fl * (sg < 0), x + size * 0.36,
                                          y + sg * size * 0.05 + size * 0.38 * fl * (sg > 0)), wing)


def steam(F, x: float, y: float, w: float, h: float, a: float = 0.3, seed: int = 0, col=(1.0, 1.0, 1.0)) -> None:
    """Steam or chimney smoke rising from (x, y): soft puffs climbing, widening and thinning."""
    c = F.c
    n = 7
    for i in range(n):
        u = ((F.t * 0.16 + i / n + rnd(seed, i) * 0.1) % 1.0)
        px = x + w * 0.6 * u * math.sin(F.t * 0.5 + i * 1.3 + seed) + w * 0.5 * u
        py = y - h * u
        r = w * (0.2 + 0.5 * u)
        p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a * math.sin(math.pi * u) ** 0.8)))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.5))
        c.drawCircle(px, py, r, p)


def lens_glow(F, x: float, y: float, r: float, col, a: float = 0.25) -> None:
    """A wide soft glow over the picture from a light near the edge of the frame."""
    glow(F.c, x, y, r, col, a, SCREEN, 1.6)
