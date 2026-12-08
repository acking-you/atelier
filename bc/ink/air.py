"""bc.ink.air: what moves in the air and on the water: mist, petals and leaves, rain and its rings,
smoke, flocks of birds, the wake of a boat. All of it is a function of the time given: hashed
starting points and closed-form drift, so any frame stands alone."""
from __future__ import annotations

import math

import numpy as np
import skia

from .brush import INDIGO, INK, PAPER, PINK, WHITE, blur, dab, hair
from .core import TAU, clamp, mix, rnd, sk, smooth
from .things import bird

__all__ = ["mist", "petals", "rain", "rings", "smoke", "skein", "swallows", "wake", "stars",
           "ripples"]


def mist(c: skia.Canvas, t: float, x0: float, x1: float, y: float, h: float, a: float = 0.5,
         seed: int = 0, drift: float = 5.0, col=PAPER) -> None:
    """Mist lying along y between x0 and x1: soft bare-paper shapes that drift."""
    if a <= 0.01:
        return
    span = 340.0
    off = (drift * t) % span
    k0 = int(math.floor((x0 - off) / span)) - 1
    k1 = int(math.ceil((x1 - off) / span)) + 1
    for k in range(k0, k1 + 1):
        cx = k * span + off + 120.0 * rnd(seed, k)
        w = 230.0 + 190.0 * rnd(seed, k + 500)
        hh = h * (0.6 + 0.6 * rnd(seed, k + 900))
        p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a * (0.5 + 0.5 * rnd(seed, k + 1300)))))
        p.setMaskFilter(blur(hh * 0.42))
        yy = y + h * 0.3 * (rnd(seed, k + 1700) - 0.5)
        c.drawOval(skia.Rect.MakeLTRB(cx - w, yy - hh * 0.5, cx + w, yy + hh * 0.5), p)


def petals(c: skia.Canvas, t: float, box, n: int, seed: int = 0, col=PINK, a: float = 0.85,
           speed: float = 34.0, wind: float = 20.0,
           size: float = 3.2, born=None, floor: float | None = None) -> None:
    """Petals or leaves falling through box (l, t, r, b) and tumbling. born: (x, y, t0, spread):
    they all leave one place at one moment (a tree shaken). floor: a water level they come to
    rest on and drift along."""
    l, tp, r, b = box
    for i in range(n):
        ph = rnd(seed, i)
        if born is not None:
            bx, by, t0, spread = born
            u = t - t0 - 0.5 * rnd(seed, 100 + i)
            if u <= 0:
                continue
            vx = wind * (0.4 + 1.2 * rnd(seed, 200 + i)) + spread * (rnd(seed, 300 + i) - 0.5)
            x = (bx + spread * 0.5 * (rnd(seed, 400 + i) - 0.5) + vx * u
                 + 14.0 * math.sin(u * (1.2 + ph) + ph * 20))
            y = (by + spread * 0.3 * (rnd(seed, 500 + i) - 0.5)
                 + speed * (0.5 + rnd(seed, 600 + i)) * u
                 - 26.0 * (1 - math.exp(-u * 1.5)) * rnd(seed, 700 + i))
            al = a * clamp(u * 4.0) * (1.0 - smooth(clamp((u - 7.0) / 4.0)))
        else:
            x = l + ((rnd(seed, 100 + i) * (r - l) + t * wind * (0.5 + ph)
                      + 18.0 * math.sin(t * (0.7 + ph) + ph * 30)) % (r - l))
            y = tp + ((rnd(seed, 200 + i) * (b - tp) + t * speed * (0.6 + 0.8 * rnd(seed, 300 + i)))
                      % (b - tp))
            al = a
        if floor is not None and y > floor:
            y = floor + 3.0 * rnd(seed, 800 + i)
            al *= 0.8
        if al <= 0.01:
            continue
        flip = abs(math.cos(t * (1.6 + ph * 2) + ph * 5)) if (floor is None or y < floor) else 0.4
        s = size * (0.6 + 0.8 * rnd(seed, 900 + i))
        dab(c, x, y, s, s * (0.3 + 0.6 * flip),
            t * (1.0 + ph) + ph * 6 if (floor is None or y < floor) else 0.0, col, al, soft=0.3)


def rain(c: skia.Canvas, t: float, box, n: int, seed: int = 0, a: float = 0.3, slant: float = 0.14,
         speed: float = 1500.0, col=None) -> None:
    """Rain: thin slanted strokes of pale ink."""
    if a <= 0.01:
        return
    col = mix(INDIGO, INK, 0.5) if col is None else col
    l, tp, r, b = box
    hh = b - tp
    for i in range(n):
        ln = 22.0 + 46.0 * rnd(seed, i)
        y = tp + ((rnd(seed, 100 + i) * hh + t * speed * (0.75 + 0.5 * rnd(seed, 200 + i))) % hh)
        x = l + ((rnd(seed, 300 + i) * (r - l) + (y - tp) * slant) % (r - l))
        p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a * (0.4 + 0.6 * rnd(seed, 400 + i)))),
                       StrokeWidth=0.8 + 0.5 * rnd(seed, 500 + i))
        c.drawLine(x, y, x + ln * slant, y + ln, p)


def rings(c: skia.Canvas, t: float, box, n: int, seed: int = 0, a: float = 0.3, col=None,
          life: float = 1.3) -> None:
    """The rings rain makes on water: small flat ovals that open and go."""
    if a <= 0.01:
        return
    col = mix(INDIGO, INK, 0.5) if col is None else col
    l, tp, r, b = box
    for i in range(n):
        ph = rnd(seed, i)
        k = math.floor(t / life + ph)
        u = (t / life + ph) - k
        x = l + (r - l) * rnd(seed * 7 + i, int(k) % 997)
        v = rnd(seed * 11 + i, int(k) % 991)
        y = tp + (b - tp) * v
        rr = (3.0 + 15.0 * u) * (0.5 + v)
        p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a * (1.0 - u) * (0.5 + 0.5 * v))),
                       StrokeWidth=0.9)
        p.setStyle(skia.Paint.kStroke_Style)
        c.drawOval(skia.Rect.MakeLTRB(x - rr, y - rr * 0.28, x + rr, y + rr * 0.28), p)


def smoke(c: skia.Canvas, t: float, x: float, y: float, h: float = 110.0, a: float = 0.3,
          seed: int = 0, wind: float = 0.25) -> None:
    """Smoke from a chimney: pale wisps of ink that climb, lean and thin."""
    for i in range(9):
        u = (t * 0.09 + i / 9.0 + rnd(seed, i) * 0.06) % 1.0
        px = x + wind * h * u * u + 7.0 * math.sin(t * 0.5 + i * 1.3 + seed) * u
        py = y - h * u
        r = 4.0 + 13.0 * u
        p = skia.Paint(AntiAlias=True, Color=sk(mix(INDIGO, PAPER, 0.35),
                                                clamp(a * math.sin(math.pi * u) ** 0.9 * 0.5)))
        p.setMaskFilter(blur(r * 0.55))
        c.drawOval(skia.Rect.MakeLTRB(px - r * 0.9, py - r * 1.3, px + r * 0.9, py + r * 1.3), p)


def skein(c: skia.Canvas, t: float, x: float, y: float, n: int = 9, s: float = 9.0, a: float = 0.7,
          face: int = 1, seed: int = 0, col=INK) -> None:
    """Geese in their V, its point at (x, y)."""
    for i in range(n):
        k = (i + 1) // 2
        sg = 1 if i % 2 else -1
        bx = x - face * k * s * 2.6 + 3.0 * math.sin(t * 0.7 + i)
        by = y + sg * k * s * 1.25 + 2.0 * math.sin(t * 0.9 + i * 1.7)
        bird(c, bx, by, s * (0.85 + 0.3 * rnd(seed, i)), math.sin(t * 5.2 + i * 0.9 + seed), col, a,
             face)


def swallows(c: skia.Canvas, t: float, box, n: int = 4, s: float = 8.0, a: float = 0.75,
             seed: int = 0, col=INK) -> None:
    """Swallows over the water: quick curving flights from point to point."""
    l, tp, r, b = box
    for i in range(n):
        ph = rnd(seed, i)
        per = 3.2 + 2.0 * ph
        k = math.floor(t / per + ph)
        u = (t / per + ph) - k
        e = u * u * (3 - 2 * u)
        x0, y0 = rnd(seed * 31 + i, int(k) % 911), rnd(seed * 37 + i, int(k) % 907)
        x1, y1 = rnd(seed * 31 + i, int(k + 1) % 911), rnd(seed * 37 + i, int(k + 1) % 907)
        x = l + (r - l) * (x0 + (x1 - x0) * e)
        y = tp + (b - tp) * (y0 + (y1 - y0) * e) - 40.0 * math.sin(math.pi * u)
        bird(c, x, y, s, math.sin(t * 16.0 + i * 2.0) * (0.4 + 0.6 * math.sin(math.pi * u)), col, a,
             1 if x1 >= x0 else -1)


def wake(c: skia.Canvas, t: float, x: float, y: float, L: float, speed: float, face: int = 1,
         a: float = 0.3, col=None) -> None:
    """The water a moving boat leaves behind: two thin lines opening from the stern and a few
    short ones along the hull."""
    k = clamp(speed / 140.0)
    if k <= 0.02:
        return
    col = mix(INDIGO, INK, 0.4) if col is None else col
    sx = x - face * L * 0.46
    for sg, off in ((1.0, 0.0), (1.0, 9.0)):
        ln = L * (0.5 + 0.9 * k)
        P = [(sx, y + 4 + off), (sx - face * ln * 0.5, y + 7 + off + 3 * math.sin(t * 2.0 + off)),
             (sx - face * ln, y + 9 + off)]
        hair(c, P, 1.1, col, a * k * (0.9 - 0.04 * off), curve=True)
    for i in range(4):
        u = ((t * (0.5 + 0.9 * k) + i / 4.0) % 1.0)
        px = x + face * L * (0.45 - 0.9 * u)
        hair(c, [(px - 12, y + 6 + 3 * (i % 2)), (px + 12, y + 6 + 3 * (i % 2))], 0.9, col,
             a * k * math.sin(math.pi * u) * 0.8)


def stars(c: skia.Canvas, t: float, n: int, box, a: float = 0.8, seed: int = 0,
          col=(1.0, 0.97, 0.88)) -> None:
    if a <= 0.01:
        return
    l, tp, r, b = box
    for i in range(n):
        x = l + (r - l) * rnd(seed, i)
        y = tp + (b - tp) * rnd(seed, 100 + i) ** 1.4
        tw = 0.65 + 0.35 * math.sin(t * (0.6 + 1.4 * rnd(seed, 200 + i)) + TAU * rnd(seed, 300 + i))
        big = rnd(seed, 400 + i)
        c.drawCircle(x, y, 0.8 + 1.5 * big ** 5, skia.Paint(AntiAlias=True,
                                                            Color=sk(col,
                                                                clamp(a * tw * (0.4 + 0.6 * big)))))


def ripples(c: skia.Canvas, t: float, box, n: int, seed: int = 0, a: float = 0.22, col=None,
            drift: float = 0.0) -> None:
    """The water breathing: short thin strokes that come and go here and there in box (l, t, r, b),
    longer and fewer toward the bottom of the picture."""
    if a <= 0.01:
        return
    col = mix(INDIGO, INK, 0.4) if col is None else col
    l, tp, r, b = box
    for i in range(n):
        ph = rnd(seed, i)
        life = 3.2 + 3.0 * ph
        k = math.floor(t / life + ph)
        u = (t / life + ph) - k
        v = rnd(seed * 13 + i, int(k) % 983)
        x = l + (r - l) * rnd(seed * 7 + i, int(k) % 997) - drift * u * life
        y = tp + (b - tp) * v ** 1.2
        ln = (16.0 + 50.0 * rnd(seed * 3 + i, int(k) % 991)) * (0.5 + v)
        al = a * math.sin(math.pi * u) ** 1.5 * (0.5 + 0.5 * v)
        hair(c, [(x - ln, y + 0.8 * math.sin(t * 1.3 + i)), (x, y - 0.8),
                 (x + ln, y + 0.6 * math.sin(t * 1.1 + i * 2.0))], 0.9 + 0.5 * v, col, al,
                 curve=True)
