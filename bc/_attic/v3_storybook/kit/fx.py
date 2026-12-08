"""bc.kit.fx: light in the air. God rays from a low sun, motes and seeds drifting in it, fireflies,
falling leaves, petals and snow, rain, and a soft glow over the lens. Everything is a function of
the frame's time (hashed starting points, closed-form drift), so any frame stands alone.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import TAU, clamp, htab, mix, sk
from .light import Light
from .paint import ADD, SCREEN, dabs, glow

__all__ = ["rays", "motes", "fireflies", "falling", "rain", "lens_glow", "snowfall", "fireworks",
           "papers", "dragonflies", "steam", "birds"]


def rays(F, sx: float, sy: float, L: Light | None = None, n: int = 9, length: float = 2200.0,
         a: float = 0.16, spread: float = 1.1, seed: int = 0, aim: float | None = None) -> None:
    """Soft shafts of light fanning from (sx, sy) (screen units), slowly breathing. aim: the angle
    they fan about (radians, 0 to the right, y down); default away from the sun into the picture."""
    L = L or F.light
    c = F.c
    col = mix(L.sun, (1, 1, 1), 0.2)
    if aim is None:
        aim = math.atan2(540.0 - sy, 960.0 - sx)
    for i in range(n):
        u = (i + 0.5) / n - 0.5
        ang = aim + u * spread + 0.04 * math.sin(F.t * 0.21 + i * 1.7 + seed)
        wid = 0.025 + 0.05 * htab(i, 37, seed)
        br = a * (0.45 + 0.55 * htab(i, 41, seed)) * (0.75 + 0.25 * math.sin(F.t * 0.33 + i * 2.3 + seed))
        p0 = (sx, sy)
        p1 = (sx + math.cos(ang - wid) * length, sy + math.sin(ang - wid) * length)
        p2 = (sx + math.cos(ang + wid) * length, sy + math.sin(ang + wid) * length)
        pa = skia.Path()
        pa.moveTo(*p0)
        pa.lineTo(*p1)
        pa.lineTo(*p2)
        pa.close()
        sh = skia.GradientShader.MakeRadial(skia.Point(sx, sy), length, [sk(col, br), sk(col, br * 0.5), sk(col, 0.0)],
                                            [0.0, 0.35, 1.0])
        p = skia.Paint(AntiAlias=True, Shader=sh, BlendMode=SCREEN)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18.0))
        c.drawPath(pa, p)


def motes(F, n: int, box, L: Light | None = None, a: float = 0.6, size: float = 1.6, seed: int = 0,
          speed: float = 6.0, col=None) -> None:
    """Dust and seeds hanging in the light, drifting slowly up and across in box (l, t, r, b)."""
    L = L or F.light
    l, t, r, b = box
    col = col or mix(L.sun, (1, 1, 1), 0.5)
    i = np.arange(n)
    w, h = r - l, b - t
    ph = htab(i, 13, seed) * 100.0
    X = l + (htab(i, 17, seed) * w + speed * (F.t + ph) * (0.6 + 0.8 * htab(i, 19, seed))) % w
    Y = t + (htab(i, 23, seed) * h - speed * 0.4 * (F.t + ph)) % h
    X = X + 6.0 * np.sin(F.t * 0.7 + ph)
    tw = 0.5 + 0.5 * np.sin(F.t * (0.8 + 1.5 * htab(i, 29, seed)) + ph)
    R = size * (0.6 + 0.9 * htab(i, 31, seed) ** 2)
    dabs(F.c, X, Y, R, R, 0.0, col, a * tw, blend=ADD, levels=5)


def fireflies(F, n: int, box, a: float = 0.9, seed: int = 0) -> None:
    """Fireflies blinking slowly over grass at dusk."""
    l, t, r, b = box
    i = np.arange(n)
    w, h = r - l, b - t
    ph = htab(i, 13, seed) * TAU
    X = l + htab(i, 17, seed) * w + 30.0 * np.sin(F.t * 0.4 + ph) + 12.0 * np.sin(F.t * 1.1 + ph * 2)
    Y = t + htab(i, 23, seed) * h + 18.0 * np.sin(F.t * 0.5 + ph * 1.3)
    on = np.clip(np.sin(F.t * (0.6 + 0.7 * htab(i, 29, seed)) + ph) * 1.6 - 0.4, 0.0, 1.0)
    col = (0.86, 1.0, 0.55)
    for k in range(n):
        if on[k] > 0.02:
            glow(F.c, float(X[k]), float(Y[k]), 16.0, col, 0.55 * a * float(on[k]), ADD, 2.2)
    dabs(F.c, X, Y, 1.6, 1.6, 0.0, (1.0, 1.0, 0.8), a * on, blend=ADD)


def falling(F, n: int, box, kind: str = "leaf", a: float = 1.0, seed: int = 0, col=None,
            speed: float = 40.0, size: float = 6.0, wind: float = 20.0) -> None:
    """Leaves, petals or seeds falling and tumbling through box (l, t, r, b) at `speed`."""
    L = F.light
    l, t, r, b = box
    i = np.arange(n)
    w, h = r - l, b - t
    ph = htab(i, 13, seed)
    life = h / speed
    u = ((F.t / life) + ph) % 1.0
    X = l + (htab(i, 17, seed) * w + wind * u * life) % w + 30.0 * np.sin(u * TAU * 2.0 + ph * 9.0)
    Y = t + u * h
    spin = F.t * (1.5 + 2.5 * htab(i, 19, seed)) + ph * 10.0
    col = col or (0.9, 0.62, 0.22)
    flip = np.abs(np.cos(spin))
    S = size * (0.7 + 0.6 * htab(i, 23, seed))
    fade = np.clip(np.minimum(u * 8.0, (1.0 - u) * 8.0), 0.0, 1.0)
    lit_c = tuple(min(1.0, v * k) for v, k in zip(col, L.key))
    dark_c = tuple(v * k for v, k in zip(col, L.amb))
    dabs(F.c, X, Y, S, S * (0.25 + 0.75 * flip), np.sin(spin) * 0.8, dark_c, a * fade)
    dabs(F.c, X - 0.2 * S, Y - 0.15 * S, S * 0.6, S * (0.15 + 0.5 * flip), np.sin(spin) * 0.8, lit_c,
         a * fade * flip)


def snowfall(F, n: int, box, a: float = 0.9, seed: int = 0, speed: float = 30.0) -> None:
    l, t, r, b = box
    i = np.arange(n)
    w, h = r - l, b - t
    ph = htab(i, 13, seed)
    depth = htab(i, 37, seed)
    life = h / (speed * (0.5 + depth))
    u = ((F.t / life) + ph) % 1.0
    X = l + htab(i, 17, seed) * w + 14.0 * np.sin(u * TAU * 1.5 + ph * 9.0)
    Y = t + u * h
    R = 1.0 + 2.6 * depth ** 2
    dabs(F.c, X, Y, R, R, 0.0, (1.0, 1.0, 1.0), a * (0.5 + 0.5 * depth), blur=0.6)


def rain(F, n: int, box, a: float = 0.35, seed: int = 0, speed: float = 1400.0, slant: float = 0.12) -> None:
    """Rain streaks in box (screen or world units of the current layer)."""
    l, t, r, b = box
    i = np.arange(n)
    w, h = r - l, b - t
    ph = htab(i, 13, seed)
    life = h / speed
    u = ((F.t / life) + ph) % 1.0
    X = l + htab(i, 17, seed) * w + slant * u * h
    Y = t + u * h
    ln = 18.0 + 22.0 * htab(i, 19, seed)
    pa = skia.Path()
    for k in range(n):
        pa.moveTo(float(X[k]), float(Y[k]))
        pa.lineTo(float(X[k] - slant * ln[k]), float(Y[k] - ln[k]))
    p = skia.Paint(AntiAlias=True, Color=sk((0.85, 0.9, 0.95), a), Style=skia.Paint.kStroke_Style,
                   StrokeWidth=1.1)
    F.c.drawPath(pa, p)


def lens_glow(F, x: float, y: float, r: float, col, a: float = 0.25) -> None:
    """A wide soft glow over the picture from a light near the edge of the frame."""
    glow(F.c, x, y, r, col, a, SCREEN, 1.4)
    _ = clamp



def fireworks(F, births, x0: float, x1: float, y0: float, y1: float, seed: int = 0,
              a: float = 1.0, life: float = 2.6, size: float = 230.0) -> list:
    """Firework blooms over a sky: births are the times they burst (the measured hits). Each is
    a ring of sparks flying out from a hashed point, slowing, falling and fading; returns the
    (x, y, colour, brightness) of each live bloom for lighting the faces below."""
    cols = ((1.0, 0.78, 0.4), (1.0, 0.5, 0.42), (0.72, 0.86, 1.0), (1.0, 0.92, 0.7), (0.86, 0.6, 1.0))
    out = []
    c = F.c
    for k, tb in enumerate(births):
        age = F.t - tb
        if age < -0.6 or age > life:
            continue
        cx = x0 + (x1 - x0) * float(htab(k, 17, seed))
        cy = y0 + (y1 - y0) * float(htab(k, 19, seed))
        col = cols[int(htab(k, 23, seed) * len(cols)) % len(cols)]
        if age < 0:
            # the shell climbing: a faint trail of sparks
            u = (age + 0.6) / 0.6
            yy = cy + (1.0 - u) * 260.0
            glow(c, cx, yy, 6.0, col, 0.6 * a, ADD, 1.6)
            continue
        R = size * (0.6 + 0.5 * float(htab(k, 29, seed)))
        e = 1.0 - math.exp(-age * 2.4)
        fall = 28.0 * age * age
        fade = clamp(1.0 - age / life) ** 1.4
        n = 46
        i = np.arange(n)
        ang = i / n * TAU + float(htab(k, 31, seed)) * TAU
        rr = R * e * (0.85 + 0.3 * htab(i, 37, seed + k))
        X = cx + np.cos(ang) * rr
        Y = cy + np.sin(ang) * rr * 0.92 + fall
        tw = 0.6 + 0.4 * np.sin(F.t * 25.0 + i * 1.7)
        # each spark trails back toward the centre
        pa = skia.Path()
        for j in range(n):
            back = 0.9 if age < 0.8 else 0.95
            pa.moveTo(float(cx + (X[j] - cx) * back), float(cy + (Y[j] - cy - fall) * back + fall * 0.9))
            pa.lineTo(float(X[j]), float(Y[j]))
        p = skia.Paint(AntiAlias=True, Color=sk(col, 0.3 * a * fade), StrokeWidth=2.4,
                       Style=skia.Paint.kStroke_Style, BlendMode=ADD)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawPath(pa, p)
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 1.2))
        for j in range(n):
            glow(c, float(X[j]), float(Y[j]), 7.0, col, 0.35 * a * fade * float(tw[j]), ADD, 1.6)
        dabs(c, X, Y, 1.8, 1.8, 0.0, mix(col, (1, 1, 1), 0.4), a * fade * tw, blend=ADD, levels=4)
        flash = clamp(1.0 - age / 0.5)
        glow(c, cx, cy, R * 1.6, col, 0.22 * a * fade + 0.25 * a * flash, SCREEN, 1.6)
        out.append((cx, cy, col, fade * 0.6 + flash * 0.4))
    return out


def papers(F, n: int, box, t0: float, a: float = 1.0, seed: int = 0, size: float = 28.0,
           rise: float = 1.0, origin=None) -> None:
    """Sheets of paper thrown at t0 (from origin points if given, else from the box's bottom),
    rising on the warm air, tumbling and drifting like a flock (rise > 0) or falling (rise < 0)."""
    from .props import paper
    l, t, r, b = box
    age = F.t - t0
    if age < 0:
        return
    for k in range(n):
        st = float(htab(k, 13, seed)) * 2.5
        u = age - st
        if u < 0:
            continue
        if origin is not None:
            ox, oy = origin[k % len(origin)]
        else:
            ox, oy = l + (r - l) * float(htab(k, 17, seed)), b
        vx = (float(htab(k, 19, seed)) - 0.5) * 160.0
        vy = -(60.0 + 90.0 * float(htab(k, 23, seed))) * rise
        x = ox + vx * u + 40.0 * math.sin(u * 1.3 + k)
        y = oy + vy * u - 30.0 * (1.0 - math.exp(-u)) * rise
        if y < t - 100 or y > b + 200:
            continue
        rot = math.sin(u * (1.2 + float(htab(k, 29, seed))) + k) * 1.2
        flip = math.cos(u * (2.0 + 2.0 * float(htab(k, 31, seed))) + k * 0.7)
        s = size * (0.7 + 0.6 * float(htab(k, 37, seed)))
        paper(F, x, y, s, rot=rot, flip=flip, a=a * clamp(u * 3.0), seed=k)


def dragonflies(F, n: int, box, a: float = 1.0, seed: int = 0, size: float = 9.0,
                lift: float | None = None) -> None:
    """Dragonflies hovering and darting over the field (lift: a time after which they rise and
    drift off into the light)."""
    l, t, r, b = box
    c = F.c
    L = F.light
    for k in range(n):
        ph = float(htab(k, 13, seed)) * 50.0
        tt = F.t + ph
        # hover in place, then a dart: a smooth step every few seconds
        hop = math.floor(tt / 2.7)
        frac = tt / 2.7 - hop
        w = clamp((frac - 0.75) / 0.25)
        w = w * w * (3 - 2 * w)
        def pos(j):
            return (l + (r - l) * float(htab(int(j) + k * 97, 17, seed)),
                    t + (b - t) * float(htab(int(j) + k * 97, 19, seed)))
        (xa, ya), (xb, yb) = pos(hop), pos(hop + 1)
        x = xa + (xb - xa) * w + 3.0 * math.sin(tt * 3.1)
        y = ya + (yb - ya) * w + 2.0 * math.sin(tt * 4.3)
        if lift is not None and F.t > lift:
            u = F.t - lift
            x += u * 30.0 * (float(htab(k, 23, seed)) - 0.6)
            y -= u * (40.0 + 30.0 * float(htab(k, 29, seed)))
        s = size
        body = mix((0.32, 0.22, 0.2), L.sun, 0.15)
        p = skia.Paint(AntiAlias=True, Color=sk(body, 0.9 * a), StrokeWidth=s * 0.18,
                       Style=skia.Paint.kStroke_Style)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        dirx = 1.0 if xb >= xa else -1.0
        c.drawLine(float(x - dirx * s), float(y), float(x + dirx * s * 0.6), float(y), p)
        flap = 0.4 + 0.6 * abs(math.sin(F.t * 40.0 + k))
        wing = mix((0.92, 0.95, 1.0), L.sun, 0.3)
        for sgn in (-1.0, 1.0):
            for off in (0.1, -0.35):
                cx = x + dirx * s * off
                c.drawOval(skia.Rect.MakeLTRB(cx - s * 0.18, y + sgn * s * 0.05 - s * 0.6 * flap,
                                              cx + s * 0.18, y + sgn * s * 0.05),
                           skia.Paint(AntiAlias=True, Color=sk(wing, 0.35 * a), BlendMode=SCREEN))


def steam(F, x: float, y: float, w: float, h: float, a: float = 0.3, seed: int = 0,
          col=(1.0, 1.0, 1.0)) -> None:
    """Steam rising from a pot (or breath on a cold morning): soft puffs climbing and widening."""
    c = F.c
    for k in range(9):
        u = (F.t * 0.35 + float(htab(k, 13, seed))) % 1.0
        px = x + (float(htab(k, 17, seed)) - 0.5) * w * 0.4 + math.sin(u * 5.0 + k) * w * 0.25 * u
        py = y - u * h
        r = w * (0.2 + 0.5 * u)
        glow(c, px, py, r, col, a * math.sin(u * math.pi) * 0.6, SCREEN, 1.5)


def birds(F, n: int, box, a: float = 0.8, seed: int = 0, size: float = 7.0, speed: float = 40.0,
          col=(0.2, 0.2, 0.26)) -> None:
    """A few birds far off, crossing the sky slowly, wings beating."""
    l, t, r, b = box
    c = F.c
    for k in range(n):
        x = l + ((float(htab(k, 17, seed)) * (r - l) + speed * F.t * (0.7 + 0.6 * float(htab(k, 19, seed))))
                 % (r - l))
        y = t + (b - t) * float(htab(k, 23, seed)) + 8.0 * math.sin(F.t * 0.5 + k)
        fl = math.sin(F.t * 7.0 + k * 1.3)
        s = size * (0.7 + 0.6 * float(htab(k, 29, seed)))
        pa = skia.Path()
        pa.moveTo(float(x - s), float(y - s * 0.5 * fl))
        pa.quadTo(float(x - s * 0.4), float(y - s * 0.3), float(x), float(y))
        pa.quadTo(float(x + s * 0.4), float(y - s * 0.3), float(x + s), float(y - s * 0.5 * fl))
        p = skia.Paint(AntiAlias=True, Color=sk(col, a), StrokeWidth=max(1.0, s * 0.18),
                       Style=skia.Paint.kStroke_Style)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawPath(pa, p)

