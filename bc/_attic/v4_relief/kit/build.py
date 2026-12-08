"""bc.kit.build: houses and the things that stand by a road, painted as reliefs and lit.

Every painter returns a Sprite (painted once per light and kept) anchored at the middle of its
foot. Signs and boards carry abstract marks only, never letters or numerals.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import TAU, clamp, hexc, mix, rnd, shade, sk
from .light import Light
from .relief import Relief

__all__ = ["house", "block", "wall_texture", "window", "tiles", "bus_stop", "boulder", "stool", "lamp_post", "LIT_WARM", "LIT_COOL"]

LIT_WARM = hexc("#FFD08A")
LIT_COOL = hexc("#DCEBFF")


def wall_texture(R: Relief, l: float, t: float, r: float, b: float, col, seed: int = 0, stains: float = 1.0, bumps: float = 1.0) -> None:
    """Plaster: soft lumps in the relief, and the paint a little darker toward the foot, streaked
    under the eaves."""
    c = R.c
    sh = skia.GradientShader.MakeLinear([skia.Point(0, t), skia.Point(0, b)],
                                        [sk(shade(col, -0.04), 0.5 * stains), sk(col, 0.0), sk(shade(col, -0.1, 0.9), 0.75 * stains)],
                                        [0.0, 0.3, 1.0])
    c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), skia.Paint(Shader=sh))
    n = int((r - l) * (b - t) / 900.0)
    for i in range(n):
        x, y = l + (r - l) * rnd(seed, i), t + (b - t) * rnd(seed, 1000 + i)
        s = 6.0 + 16.0 * rnd(seed, 2000 + i)
        R.dab(x, y, s * 1.6, s, 0.3 * rnd(seed, 3000 + i), 0.5 * bumps * (rnd(seed, 4000 + i) - 0.4))
    for i in range(int((r - l) / 40.0 * stains)):
        x = l + (r - l) * rnd(seed, 5000 + i)
        ln = (b - t) * (0.15 + 0.3 * rnd(seed, 6000 + i))
        p = skia.Paint(AntiAlias=True, Color=sk(shade(col, -0.12, 0.8), 0.18), StrokeWidth=2.0 + 4.0 * rnd(seed, 7000 + i))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 2.0))
        c.drawLine(x, t, x + 2.0 * (rnd(seed, 8000 + i) - 0.5), t + ln, p)


def window(R: Relief, l: float, t: float, r: float, b: float, lit: float = 0.0, frame="#7A5A44", glass="#4A5A6E",
           bars=(2, 2), lit_col=LIT_WARM, sill: bool = True, depth: float = 6.0, z: float = 0.0) -> None:
    """A window set into a wall from (l, t) to (r, b): the recess, the glass (the room's light when
    lit > 0), a wooden frame and bars, a sill. z: the wall's own height."""
    frame = hexc(frame)
    with R.part(z - depth):
        R.box(l, t, r, b, hexc(glass), bevel=0.0)
    if lit > 0:
        sh = skia.GradientShader.MakeLinear([skia.Point(0, t), skia.Point(0, b)],
                                            [sk(mix(lit_col, (1, 1, 1), 0.25), lit), sk(lit_col, lit), sk(shade(lit_col, -0.08, 1.1), lit)],
                                            [0.0, 0.5, 1.0])
        R.e.drawRect(skia.Rect.MakeLTRB(l, t, r, b), skia.Paint(Shader=sh))
    fw = max(1.6, (r - l) * 0.07)
    with R.part(z - depth * 0.3):
        R.box(l - fw * 0.3, t - fw * 0.3, r + fw * 0.3, t + fw, frame, bevel=fw * 0.4)
        R.box(l - fw * 0.3, b - fw, r + fw * 0.3, b + fw * 0.3, frame, bevel=fw * 0.4)
        R.box(l - fw * 0.3, t, l + fw, b, frame, bevel=fw * 0.4)
        R.box(r - fw, t, r + fw * 0.3, b, frame, bevel=fw * 0.4)
        for i in range(1, bars[0]):
            x = l + (r - l) * i / bars[0]
            R.box(x - fw * 0.35, t, x + fw * 0.35, b, frame, bevel=fw * 0.3)
        for i in range(1, bars[1]):
            y = t + (b - t) * i / bars[1]
            R.box(l, y - fw * 0.35, r, y + fw * 0.35, frame, bevel=fw * 0.3)
    if lit > 0:
        # the bars stay dark against the light
        pe = skia.Paint(AntiAlias=True, Color=sk(shade(frame, -0.2), 0.95))
        e = R.e
        for i in range(1, bars[0]):
            x = l + (r - l) * i / bars[0]
            e.drawRect(skia.Rect.MakeLTRB(x - fw * 0.35, t, x + fw * 0.35, b), pe)
        for i in range(1, bars[1]):
            y = t + (b - t) * i / bars[1]
            e.drawRect(skia.Rect.MakeLTRB(l, y - fw * 0.35, r, y + fw * 0.35), pe)
    if sill:
        with R.part(z + 2.0):
            R.box(l - fw, b + fw * 0.2, r + fw, b + fw * 1.5, shade(frame, 0.06), bevel=fw * 0.5)


def tiles(R: Relief, P, col, rows: int = 8, pitch: float = 12.0, seed: int = 0, z: float = 14.0) -> None:
    """A tiled roof slope over the polygon P (seen from the eave side): rows of round-ended
    tiles overlapping down the slope, a little uneven, lighter along each row's lip."""
    col = hexc(col)
    P = np.asarray(P, dtype=np.float64)
    l, t, r, b = P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()
    pa = skia.Path()
    pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], True)
    with R.part(z):
        R.slab(pa, col, bevel=3.0, lift=2.0)
    c = R.c
    c.save()
    c.clipPath(pa, skia.ClipOp.kIntersect, True)
    rh = (b - t) / rows
    for i in range(rows):
        y0 = t + i * rh
        # the lip of the row above throws a line of shadow; the row's own lip catches the light
        R.line([(l, y0 + rh * 0.08), (r, y0 + rh * 0.08)], rh * 0.28, dz=-1.6, blur=rh * 0.1)
        R.line([(l, y0 + rh * 0.86), (r, y0 + rh * 0.86)], rh * 0.3, dz=1.2, blur=rh * 0.1)
        n = int((r - l) / pitch) + 2
        off = pitch * 0.5 * (i % 2)
        for j in range(n):
            x = l + j * pitch + off
            k = rnd(seed, i * 131 + j)
            c.drawRect(skia.Rect.MakeLTRB(x - pitch * 0.48, y0, x + pitch * 0.48, y0 + rh),
                       skia.Paint(Color=sk(shade(col, 0.07 * (k - 0.5), 1.0, 0.1 * (k - 0.5)), 0.85)))
            R.dab(x, y0 + rh * 0.55, pitch * 0.5, rh * 0.6, 0.0, 1.4)
            c.drawLine(x - pitch * 0.5, y0, x - pitch * 0.5, y0 + rh,
                       skia.Paint(AntiAlias=True, Color=sk(shade(col, -0.12), 0.5), StrokeWidth=1.0))
    c.restore()


def house(F, w: float = 420.0, h: float = 250.0, L: Light | None = None, seed: int = 0, wall="#EFE6D4", base="#8E8A84",
          roof="#5A5F6B", wood="#6E4E3A", door: float = 0.42, door_open: float = 0.0, windows=(0.16, 0.74),
          lit: float = 0.0, couplets: bool = False, chimney: float | None = 0.78, res: float = 1.0, fog: float = 0.0,
          lock: bool = False):
    """A village house seen from its long side, anchored at the middle of its foot: a whitewashed
    wall over a stone base, a grey tiled roof with a ridge and deep eaves, a wooden door (door: its
    place along the wall 0..1; door_open 0..1 shows the lit room behind it), small barred windows
    (windows: their places; lit: their light), red paper by the door at New Year, a chimney."""
    L = L or F.light
    wallc, basec, woodc = hexc(wall), hexc(base), hexc(wood)
    wh = h * 0.56                      # the wall's height
    eave = w * 0.07

    def build(R: Relief):
        l, r = -w / 2, w / 2
        # the wall and its stone base
        with R.part(0.0):
            R.box(l, -wh, r, 0.0, wallc, bevel=2.0, lift=2.0)
        wall_texture(R, l, -wh, r, 0.0, wallc, seed)
        bh = wh * 0.16
        n = int(w / 34.0)
        with R.part(3.0):
            for i in range(n + 1):
                x0 = l + (w / n) * i - (w / n) * 0.5 * (1 if i else 0)
                k = rnd(seed, 50 + i)
                R.box(x0 + 1.0, -bh, x0 + w / n * (0.6 + 0.4 * k) + 8.0, 0.0, shade(basec, 0.08 * (k - 0.5)), bevel=3.0, rad=4.0)
        # the door
        dx = l + w * door
        dw, dh = w * 0.11, wh * 0.74
        with R.part(-7.0):
            R.box(dx - dw / 2, -dh, dx + dw / 2, 0.0, shade(woodc, -0.12), bevel=0.0)
        if door_open > 0:
            sh = skia.GradientShader.MakeLinear([skia.Point(0, -dh), skia.Point(0, 0)],
                                                [sk(mix(LIT_WARM, (1, 1, 1), 0.2), door_open), sk(shade(LIT_WARM, -0.06, 1.1), door_open)], None)
            R.e.drawRect(skia.Rect.MakeLTRB(dx - dw / 2 + 2, -dh + 2, dx + dw / 2 - 2, 0.0), skia.Paint(Shader=sh))
        else:
            with R.part(-3.0):
                for i in range(4):
                    x0 = dx - dw / 2 + dw * i / 4
                    R.box(x0 + 0.8, -dh + 2, x0 + dw / 4 - 0.8, -1.0, shade(woodc, 0.04 * (rnd(seed, 70 + i) - 0.5)), bevel=1.6)
            if lock:
                with R.part(1.0):
                    R.box(dx - 5.0, -dh * 0.52, dx + 5.0, -dh * 0.52 + 7.0, hexc("#6A6258"), bevel=2.0, rad=2.0)
        with R.part(1.0):
            R.box(dx - dw / 2 - 5, -dh - 6, dx + dw / 2 + 5, -dh, woodc, bevel=2.5)
            R.box(dx - dw / 2 - 5, -dh, dx - dw / 2, 0.0, woodc, bevel=2.0)
            R.box(dx + dw / 2, -dh, dx + dw / 2 + 5, 0.0, woodc, bevel=2.0)
            R.box(dx - dw / 2 - 12, -5.0, dx + dw / 2 + 12, 3.0, shade(basec, 0.06), bevel=2.5)      # the doorstep
        if couplets:
            red = hexc("#C8322A")
            with R.part(2.5):
                for sgn in (-1, 1):
                    x0 = dx + sgn * (dw / 2 + 14)
                    R.box(x0 - 6, -dh * 0.95, x0 + 6, -dh * 0.18, red, bevel=0.8, lift=0.6)
                R.box(dx - dw * 0.4, -dh - 22, dx + dw * 0.4, -dh - 9, red, bevel=0.8, lift=0.6)
            for sgn in (-1, 1):
                x0 = dx + sgn * (dw / 2 + 14)
                for j in range(5):
                    yy = -dh * 0.9 + j * dh * 0.15
                    R.c.drawLine(x0 - 2.5, yy, x0 + 2.5, yy + 4, skia.Paint(AntiAlias=True, Color=sk((0.2, 0.1, 0.08), 0.7), StrokeWidth=1.4))
        # windows
        for u in windows:
            wx = l + w * u
            ww, whh = w * 0.1, wh * 0.3
            window(R, wx - ww / 2, -wh * 0.74, wx + ww / 2, -wh * 0.74 + whh, lit=lit, frame=woodc, bars=(3, 2), z=2.0)
        # the roof: a slope of tiles overhanging the wall, the ridge along its top
        rt, rb = -h, -wh + 6.0
        P = [(l - eave, rb), (l + w * 0.03, rt + h * 0.08), (r - w * 0.03, rt + h * 0.08), (r + eave, rb)]
        tiles(R, P, roof, rows=7, pitch=13.0, seed=seed, z=16.0)
        with R.part(22.0):
            R.limb([(l + w * 0.01, rt + h * 0.085), (r - w * 0.01, rt + h * 0.085)], [5.0, 5.0], shade(hexc(roof), -0.05))
            R.limb([(l + w * 0.01, rt + h * 0.085), (l - w * 0.012, rt + h * 0.045)], [5.0, 3.0], shade(hexc(roof), -0.05))
            R.limb([(r - w * 0.01, rt + h * 0.085), (r + w * 0.012, rt + h * 0.045)], [5.0, 3.0], shade(hexc(roof), -0.05))
        with R.part(20.0):
            R.box(l - eave - 2, rb - 3, r + eave + 2, rb + 4, shade(woodc, -0.05), bevel=2.5)      # the eave's board
        if chimney is not None:
            cx = l + w * chimney
            with R.part(12.0):
                R.box(cx - 11, rt - 14, cx + 11, rt + h * 0.2, shade(wallc, -0.08), bevel=2.5)
                R.box(cx - 14, rt - 19, cx + 14, rt - 12, shade(basec, -0.02), bevel=2.5)

    return F.relief(("house", round(w), round(h), seed, wallc, basec, hexc(roof), woodc, door, round(door_open, 2), windows,
                     round(lit, 2), couplets, chimney, lock), w * 1.3, h * 1.25, build, L, ox=w * 0.65, oy=h * 1.18,
                    res=res, paint=0.9, fog=fog, ao=0.8, shadow=0.8)


def bus_stop(F, hgt: float = 250.0, L: Light | None = None, col="#3F78B8", seed: int = 0):
    """A country bus stop: an iron pole with a round plate that carries marks, not words."""
    L = L or F.light
    col = hexc(col)

    def build(R: Relief):
        with R.part(4.0):
            R.limb([(0, 2.0), (0, -hgt)], [3.6, 3.2], hexc("#8A8F96"))
            R.ball(0, 0, 9.0, 4.0, hexc("#6E6A66"))
        with R.part(9.0):
            R.ball(0, -hgt + 6, 26.0, 26.0, col, rz=4.0)
        c = R.c
        c.drawCircle(0, -hgt + 6, 19.0, skia.Paint(AntiAlias=True, Color=sk((0.95, 0.95, 0.92))))
        p = skia.Paint(AntiAlias=True, Color=sk(col, 0.9), StrokeWidth=3.0)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        for i in range(3):
            c.drawLine(-9.0, -hgt - 1 + i * 7.0, 9.0 - 5.0 * rnd(seed, i), -hgt - 1 + i * 7.0, p)
        for i in range(8):
            R.dab(-2 + 4 * rnd(seed, 10 + i), -hgt * rnd(seed, 20 + i), 3.0, 6.0, 0.0, -0.5)

    return F.relief(("bus_stop", round(hgt), col, seed), 80.0, hgt + 60.0, build, L, ox=40.0, oy=hgt + 44.0, paint=0.6)


def boulder(F, w: float = 70.0, h: float = 40.0, L: Light | None = None, seed: int = 0, col="#8E8A82", moss=None):
    """A stone by the road, anchored at the middle of its foot."""
    L = L or F.light
    col = hexc(col)

    def build(R: Relief):
        with R.part(6.0):
            R.ball(0, -h * 0.5, w * 0.5, h * 0.55, col, rz=h * 0.5)
            R.ball(w * 0.18, -h * 0.4, w * 0.36, h * 0.42, shade(col, 0.03), rz=h * 0.45)
        for i in range(10):
            a = TAU * rnd(seed, i)
            R.dab(math.cos(a) * w * 0.3 * rnd(seed, 20 + i), -h * 0.5 + math.sin(a) * h * 0.3, w * 0.16, h * 0.14, a, 1.5 * (rnd(seed, 40 + i) - 0.4))
        if moss is not None:
            for i in range(9):
                x, y = (rnd(seed, 60 + i) - 0.5) * w * 0.7, -h * (0.75 + 0.2 * rnd(seed, 70 + i))
                R.c.drawOval(skia.Rect.MakeLTRB(x - 9, y - 4, x + 9, y + 4), skia.Paint(AntiAlias=True, Color=sk(hexc(moss), 0.8)))
                R.dab(x, y, 9, 4, 0.0, 1.0)

    return F.relief(("boulder", round(w), round(h), seed, col, moss), w * 1.3, h * 1.5, build, L, ox=w * 0.65, oy=h * 1.3, paint=0.8)


def stool(F, s: float = 60.0, L: Light | None = None, col="#8A6444", seed: int = 0):
    """A low wooden stool, s wide, anchored at the middle of its foot."""
    L = L or F.light
    col = hexc(col)

    def build(R: Relief):
        hgt = s * 0.62
        with R.part(2.0):
            R.limb([(-s * 0.36, 0), (-s * 0.3, -hgt)], [3.0, 3.4], shade(col, -0.06))
            R.limb([(s * 0.36, 0), (s * 0.3, -hgt)], [3.0, 3.4], shade(col, -0.06))
            R.box(-s * 0.3, -hgt * 0.45, s * 0.3, -hgt * 0.36, shade(col, -0.04), bevel=1.5)
        with R.part(6.0):
            R.box(-s * 0.5, -hgt - 7, s * 0.5, -hgt + 1, col, bevel=3.0, rad=2.0)

    return F.relief(("stool", round(s), col, seed), s * 1.4, s * 1.1, build, L, ox=s * 0.7, oy=s * 0.95, paint=0.5)


def block(F, w: float = 900.0, h: float = 520.0, L: Light | None = None, floors: int = 4, bays: int = 9, seed: int = 0,
          wall="#E6DCCB", trim="#F2EEE6", frame="#EDE8DC", glass="#56687E", roof: str = "flat", roof_col="#5A5E68",
          lit: float = 0.0, lit_col=LIT_WARM, cool: float = 0.0, win=(0.52, 0.56), ground: float = 1.0, door: float | None = 0.5,
          corridor: bool = False, shop=None, bars=(2, 2), res: float = 1.0, fog: float = 0.0, stains: float = 1.0):
    """A building seen from the front, w x h, anchored at the middle of its foot: floors x bays
    windows set into a plastered wall, ledges between floors, a parapet (roof 'flat') or a tiled
    slope ('tile'). lit: the share of windows lit (which ones is hashed by seed); cool: the share
    of those in a white tube light; ground: the ground floor's height in floors; door: a door's
    place along the ground floor (None: none); corridor: open galleries with railings along each
    upper floor (a school, a dormitory); shop: a colour for striped awnings over shop fronts."""
    L = L or F.light
    wallc = hexc(wall)
    top_h = h * (0.1 if roof == "flat" else 0.2)
    body = h - top_h
    fh = body / (floors - 1 + ground)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(0.0):
            R.box(l, -body, r, 0.0, wallc, bevel=2.0, lift=2.0)
        wall_texture(R, l, -body, r, 0.0, wallc, seed, stains)
        bw = w / bays
        for f in range(floors):
            y1 = -fh * (f - 1 + ground) if f else 0.0
            y0 = y1 - (fh if f else fh * ground)
            if f:
                with R.part(5.0):
                    R.box(l - 3, y1 - 5, r + 3, y1 + 3, hexc(trim), bevel=3.0)
            for b in range(bays):
                cx = l + bw * (b + 0.5)
                sd = seed * 977 + f * 131 + b
                if f == 0 and door is not None and b == int(door * (bays - 1) + 0.5):
                    dw, dh = bw * 0.5, fh * ground * 0.8
                    with R.part(-6.0):
                        R.box(cx - dw / 2, -dh, cx + dw / 2, 0, (0.2, 0.18, 0.2), bevel=0.0)
                    with R.part(2.0):
                        R.box(cx - dw / 2 - 5, -dh - 6, cx + dw / 2 + 5, -dh, hexc(trim), bevel=2.5)
                        R.box(cx - dw / 2 - 5, -dh, cx - dw / 2, 0, hexc(trim), bevel=2.0)
                        R.box(cx + dw / 2, -dh, cx + dw / 2 + 5, 0, hexc(trim), bevel=2.0)
                    continue
                ww, wh = bw * win[0], (y1 - y0) * win[1]
                wy = y0 + (y1 - y0) * 0.2
                is_lit = rnd(sd, 1) < lit
                lc = hexc(LIT_COOL) if (is_lit and rnd(sd, 2) < cool) else lit_col
                if f == 0 and shop is not None:
                    ww, wh, wy = bw * 0.8, (y1 - y0) * 0.6, y0 + (y1 - y0) * 0.3
                window(R, cx - ww / 2, wy, cx + ww / 2, wy + wh, lit=(0.55 + 0.45 * rnd(sd, 3)) if is_lit else 0.0, frame=frame,
                       glass=glass, bars=bars, lit_col=lc, z=2.0, depth=5.0)
                if f == 0 and shop is not None:
                    aw = hexc(shop)
                    with R.part(12.0):
                        P = [(cx - bw * 0.46, wy - 16), (cx + bw * 0.46, wy - 16), (cx + bw * 0.5, wy + 12), (cx - bw * 0.5, wy + 12)]
                        R.slab(P, aw, bevel=2.0, lift=2.0)
                    for i in range(0, 6, 2):
                        x0 = cx - bw * 0.46 + bw * 0.92 * i / 6
                        R.c.drawRect(skia.Rect.MakeLTRB(x0, wy - 16, x0 + bw * 0.92 / 6, wy + 12), skia.Paint(Color=sk((0.97, 0.95, 0.9), 0.85)))
            if corridor and f:
                with R.part(9.0):
                    R.box(l, y1 - fh * 0.3, r, y1 - fh * 0.3 + 4, hexc(trim), bevel=2.0)
                    for i in range(int(w / 14.0)):
                        x = l + 7 + i * 14.0
                        R.box(x - 1.2, y1 - fh * 0.3, x + 1.2, y1 - 4, hexc(trim), bevel=1.0)
        if roof == "flat":
            with R.part(8.0):
                R.box(l - 6, -h, r + 6, -body + 2, shade(wallc, -0.05), bevel=4.0)
                R.box(l - 9, -h - 5, r + 9, -h + 5, hexc(trim), bevel=3.0)
        else:
            P = [(l - 14, -body + 6), (l + w * 0.04, -h), (r - w * 0.04, -h), (r + 14, -body + 6)]
            tiles(R, P, roof_col, rows=max(4, int(top_h / 14.0)), pitch=13.0, seed=seed, z=14.0)

    return F.relief(("block", round(w), round(h), floors, bays, seed, wallc, hexc(trim), roof, hexc(roof_col), round(lit, 2),
                     lit_col, round(cool, 2), win, ground, door, corridor, shop, bars, hexc(glass)), w * 1.08, h * 1.1, build, L,
                    ox=w * 0.54, oy=h * 1.06, res=res, paint=0.9, fog=fog, ao=0.7, shadow=0.7)


def lamp_post(F, hgt: float = 300.0, L: Light | None = None, lit: float = 0.0, col="#3E444E", arm: float = 0.0):
    """A street lamp, anchored at its foot; lit lights its lantern (lay a glow round its head,
    which is at (arm * hgt * 0.2, -hgt) from the anchor, in the scene)."""
    L = L or F.light
    cc = hexc(col)

    def build(R: Relief):
        hx = arm * hgt * 0.2
        with R.part(4.0):
            R.limb([(0, 2), (0, -hgt * 0.94), (hx, -hgt)], [4.0, 3.0, 2.6], cc)
            R.ball(0, 0, 10.0, 5.0, cc)
        with R.part(8.0):
            R.box(hx - 13, -hgt - 4, hx + 13, -hgt + 20, hexc("#C9C2A8"), bevel=5.0, rad=6.0)
            R.box(hx - 16, -hgt - 9, hx + 16, -hgt - 3, cc, bevel=2.5, rad=2.0)
        if lit > 0:
            R.e.drawRoundRect(skia.Rect.MakeLTRB(hx - 11, -hgt - 2, hx + 11, -hgt + 18), 5, 5,
                              skia.Paint(AntiAlias=True, Color=sk(hexc("#FFE0A0"), clamp(lit))))

    return F.relief(("lamp_post", round(hgt), cc, round(lit, 2), arm), 120.0, hgt + 50.0, build, L, ox=60.0, oy=hgt + 34.0, paint=0.5)
