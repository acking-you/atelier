"""bc.kit.room: rooms seen side on like a doll's house: the back wall, the floor running toward
us as a strip, the ceiling's edge, windows onto the outside, and the furniture people live with.

    back(F, ("dorm", L), l, t, r, b, L, wall="#E9E1D0", floor="#B08A64", floor_h=120)
    with window_view(F, (x0, y0, x1, y1)) as inside:   # draw the outside clipped to the glass
        ...
    F.blit(bunk(F, 260, 300, L, seed=2), x, floor_y)

Furniture painters return sprites keyed by their arguments and the light, anchored at the middle
of their foot. Boards and books carry abstract marks only, never letters or numerals.
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np
import skia

from .build import _rect, _soft_rect, grain, wall_face
from .core import TAU, hexc, mix, rnd, shade, sk
from .light import Light, atmo, lit
from .paint import SCREEN, fill, glow, lin

__all__ = ["back", "window_view", "frame_window", "bunk", "desk", "table", "chair", "bed",
           "shelf", "clock", "board", "tube_light", "lamp_pool", "books", "monitor"]

_SD = hexc("#1A1C26")


def _p(col, a=1.0, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=sk(col, a))
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def back(F, key, l: float, t: float, r: float, b: float, L: Light, wall="#E9E1D0",
         floor="#B08A64", floor_h: float = 120.0, skirting="#C9BBA4", ceiling: float = 40.0,
         seed: int = 0, boards: bool = True, wainscot=None, holes=()) -> None:
    """The back wall from (l, t) to (r, b - floor_h), the floor strip below it to b and the
    ceiling's edge at the top, painted once per key (put the light and the size in it). holes:
    rectangles (windows) left open so what is drawn under the room shows through them."""
    wall, floor = hexc(wall), hexc(floor)
    fy = b - floor_h

    def paint(c):
        c.translate(-l, -t)
        if holes:
            c.save()
            pa = skia.Path()
            pa.addRect(_rect(l, t, r, b))
            for (x0, y0, x1, y1) in holes:
                q = skia.Path()
                q.addRect(_rect(x0, y0, x1, y1))
                pa = skia.Op(pa, q, skia.PathOp.kDifference_PathOp)
            c.clipPath(pa, skia.ClipOp.kIntersect, True)
        wall_face(c, l, t, r, fy, wall, L, seed, None, k=0.15, stains=0.7, foot_ao=0.6)
        if wainscot is not None:
            wc = atmo(L, lit(L, hexc(wainscot), 0.1), 0.0)
            fill(c, _rect(l, fy - (fy - t) * 0.3, r, fy), wc, 0.9)
            fill(c, _rect(l, fy - (fy - t) * 0.3 - 3, r, fy - (fy - t) * 0.3),
                 lit(L, shade(hexc(wainscot), 0.08), 0.5))
        if holes:
            c.restore()
        # the skirting and the floor
        fill(c, _rect(l, fy - 8, r, fy), lit(L, hexc(skirting), 0.2))
        hi, lo = lit(L, floor, 0.35), lit(L, floor, -0.25)
        lin(c, _rect(l, fy, r, b), (0, fy), (0, b), [shade(lo, -0.05), mix(hi, lo, 0.4), hi],
            [0.0, 0.45, 1.0])
        if boards:
            # floorboards run toward us: lines fanning from a vanishing point above the room
            vx, vy = (l + r) * 0.5, fy - (b - fy) * 3.0
            p = skia.Paint(AntiAlias=True, Color=sk(shade(lo, -0.1), 0.35), StrokeWidth=1.0)
            p.setStyle(skia.Paint.kStroke_Style)
            x = l - (r - l)
            while x < r + (r - l):
                u = (fy - vy) / (b - vy)
                c.drawLine(float(vx + (x - vx) * u), float(fy), float(x), float(b), p)
                x += 70.0
        _soft_rect(c, l, fy, r, fy + floor_h * 0.25, _SD, 0.25, floor_h * 0.08)
        grain(c, _rect(l, fy, r, b), 0.25, 0.5, seed + 2)
        if ceiling > 0:
            cc = lit(L, shade(wall, -0.08), -0.4)
            fill(c, _rect(l, t, r, t + ceiling), cc)
            _soft_rect(c, l, t + ceiling, r, t + ceiling + 30, _SD, 0.22, 12.0)

    spr = F.sprite(("back", key, round(l), round(t), round(r), round(b)), r - l, b - t, paint)
    F.blit(spr, l, t)


@contextmanager
def window_view(F, rect):
    """Draw inside the window's glass rectangle (world units of the layer)."""
    c = F.c
    c.save()
    c.clipRect(_rect(*rect), skia.ClipOp.kIntersect, True)
    try:
        yield F
    finally:
        c.restore()


def frame_window(F, rect, L: Light, frame="#EEE8DC", bars=(2, 1), glass: float = 0.12,
                 sill: bool = True, depth: float = 10.0) -> None:
    """The frame, bars, sill and a faint reflection over a window drawn with window_view."""
    c = F.c
    l, t, r, b = rect
    fc = lit(L, hexc(frame), 0.25)
    # the glass: a faint sheen of the room
    sh = skia.GradientShader.MakeLinear([skia.Point(l, t), skia.Point(r, b)],
                                        [sk((1, 1, 1), 0.0), sk((1, 1, 1), glass), sk((1, 1, 1), 0.0)],
                                        [0.2, 0.5, 0.8])
    c.drawRect(_rect(l, t, r, b), skia.Paint(AntiAlias=True, Shader=sh, BlendMode=SCREEN))
    _soft_rect(c, l, t, r, t + depth * 0.8, _SD, 0.3, depth * 0.4)
    fw = max(3.0, depth * 0.45)
    for (x0, y0, x1, y1) in ((l - fw, t - fw, r + fw, t), (l - fw, b, r + fw, b + fw),
                             (l - fw, t, l, b), (r, t, r + fw, b)):
        fill(c, _rect(x0, y0, x1, y1), fc)
    nx, ny = bars
    for i in range(1, nx):
        x = l + (r - l) * i / nx
        fill(c, _rect(x - fw * 0.35, t, x + fw * 0.35, b), fc)
    for j in range(1, ny):
        y = t + (b - t) * j / ny
        fill(c, _rect(l, y - fw * 0.35, r, y + fw * 0.35), fc)
    if sill:
        fill(c, _rect(l - fw * 2, b + fw, r + fw * 2, b + fw * 2.2), lit(L, hexc(frame), 0.5))
        _soft_rect(c, l - fw, b + fw * 2.2, r + fw, b + fw * 4, _SD, 0.25, fw * 0.5)


def tube_light(F, x0: float, x1: float, y: float, a: float = 1.0, col=(0.94, 0.98, 1.0)) -> None:
    """A fluorescent tube on the ceiling and the light it throws down."""
    c = F.c
    fill(c, _rect(x0, y - 3, x1, y + 3), col, a)
    glow(c, (x0 + x1) * 0.5, y, (x1 - x0) * 0.8, col, 0.28 * a, SCREEN, 1.6, sy=0.35)


def lamp_pool(F, x: float, y: float, r: float, col, a: float = 0.4, sy: float = 0.6) -> None:
    """A warm pool of lamplight (screen blend) round (x, y)."""
    glow(F.c, x, y, r, col, a, SCREEN, 1.7, sy=sy)


def _box(c, l, t, r, b, col, L, k=0.25, top=None, side=0.0):
    """A piece of furniture's face, lit, with a lighter top edge."""
    hi, lo = lit(L, col, k + 0.25), lit(L, col, k - 0.35)
    lin(c, _rect(l, t, r, b), (0, t), (0, b), [hi, lo], [0.0, 1.0])
    if top is not None:
        fill(c, _rect(l - 1, t - top, r + 1, t), lit(L, shade(col, 0.1), 0.8))


def books(c, x: float, y: float, w: float, h: float, L: Light, seed: int, n: int | None = None,
          lying: bool = True) -> None:
    """A stack (lying) or a row (standing) of books with x, y the bottom left, w x h."""
    cols = ("#C65B4A", "#E0B14E", "#4E7AA6", "#6D9A62", "#E8E0CE", "#8C5E8A", "#D98E52", "#3E5E7A")
    if lying:
        n = n or max(2, int(h / 6.0))
        y0 = y
        for i in range(n):
            bh = h / n * (0.8 + 0.4 * rnd(seed, i))
            ox = (rnd(seed, i + 40) - 0.5) * w * 0.12
            bw = w * (0.85 + 0.15 * rnd(seed, i + 80))
            col = hexc(cols[int(rnd(seed, i + 20) * len(cols))])
            _box(c, x + ox, y0 - bh, x + ox + bw, y0, col, L, 0.1)
            fill(c, _rect(x + ox + bw * 0.04, y0 - bh * 0.7, x + ox + bw * 0.96, y0 - bh * 0.3),
                 lit(L, hexc("#F2ECE0"), 0.2), 0.35)
            y0 -= bh
    else:
        n = n or max(3, int(w / 9.0))
        x0 = x
        for i in range(n):
            bw = w / n * (0.7 + 0.5 * rnd(seed, i))
            bh = h * (0.72 + 0.28 * rnd(seed, i + 50))
            col = hexc(cols[int(rnd(seed, i + 20) * len(cols))])
            _box(c, x0, y - bh, x0 + bw * 0.92, y, col, L, 0.05)
            fill(c, _rect(x0 + bw * 0.2, y - bh * 0.8, x0 + bw * 0.7, y - bh * 0.74),
                 lit(L, hexc("#F2ECE0"), 0.2), 0.5)
            x0 += bw
            if x0 > x + w:
                break


def bunk(F, w: float, h: float, L: Light, seed: int = 0, frame="#5E6E7E", sheet="#7FA0C6",
         blanket="#E0C38A", lower: bool = True, upper: bool = True, ladder: bool = True):
    """A metal bunk bed side on: posts, two mattresses with blankets and pillows, a ladder."""
    frame, sheet, blanket = hexc(frame), hexc(sheet), hexc(blanket)

    def paint(c):
        fc = lit(L, frame, 0.2)
        pw = max(4.0, w * 0.025)
        for x in (-w * 0.5, w * 0.5 - pw):
            fill(c, _rect(x, -h, x + pw, 0), fc)
        for lvl, y in ((0, -h * 0.22), (1, -h * 0.72)):
            if (lvl == 0 and not lower) or (lvl == 1 and not upper):
                fill(c, _rect(-w * 0.5, y, w * 0.5, y + pw), fc)
                continue
            fill(c, _rect(-w * 0.5, y, w * 0.5, y + pw * 1.2), fc)
            mh = h * 0.07
            _box(c, -w * 0.48, y - mh, w * 0.48, y, sheet, L, 0.2)
            # the pillow and the blanket's soft lump
            px = -w * 0.44 if rnd(seed, lvl) < 0.5 else w * 0.3
            c.drawRRect(skia.RRect.MakeRectXY(_rect(px, y - mh * 1.9, px + w * 0.14, y - mh), 6, 6),
                        _p(lit(L, hexc("#F2EEE4"), 0.4)))
            bl = np.array([[-w * 0.3, y - mh], [-w * 0.25, y - mh * 2.2], [w * 0.1, y - mh * 2.6],
                           [w * 0.4, y - mh * 1.6], [w * 0.46, y - mh * 0.4], [w * 0.46, y + mh * 0.5],
                           [-w * 0.3, y + mh * 0.5]])
            hi, lo = lit(L, blanket, 0.5), lit(L, blanket, -0.3)
            lin(c, bl, (0, y - mh * 2.6), (0, y + mh * 0.5), [hi, lo], [0.0, 1.0], smooth=True)
            # the rail along the top bunk
            if lvl == 1:
                fill(c, _rect(-w * 0.5, y - h * 0.12, w * 0.2, y - h * 0.12 + pw), fc)
                for x in (-w * 0.2, w * 0.18):
                    fill(c, _rect(x, y - h * 0.12, x + pw * 0.7, y), fc)
        if ladder:
            lx = w * 0.32
            for x in (lx, lx + w * 0.1):
                fill(c, _rect(x, -h * 0.72, x + pw * 0.7, 0), fc)
            for k in range(4):
                y = -h * 0.72 + (k + 1) * h * 0.72 / 5
                fill(c, _rect(lx, y, lx + w * 0.1 + pw * 0.7, y + pw * 0.6), fc)
        _soft_rect(c, -w * 0.5, -h * 0.22, w * 0.5, -h * 0.22 + h * 0.15, _SD, 0.25, h * 0.04)

    return F.sprite(("bunk", round(w), round(h), L, seed, frame, sheet, blanket, lower, upper,
                     ladder), w + 40, h + 40, paint, ox=w * 0.5 + 20, oy=h + 20)


def desk(F, w: float, h: float, L: Light, seed: int = 0, col="#B98A5E", stack: float = 0.0,
         legs="#5A6672", paper: bool = False):
    """A school desk side on: the top, the shelf under it, metal legs; stack: a pile of books on
    it, in units of h."""
    col = hexc(col)

    def paint(c):
        lc = lit(L, hexc(legs), 0.1)
        for x in (-w * 0.44, w * 0.4):
            fill(c, _rect(x, -h, x + w * 0.04, 0), lc)
        _box(c, -w * 0.5, -h, w * 0.5, -h + h * 0.07, col, L, 0.4)
        _box(c, -w * 0.45, -h + h * 0.07, w * 0.45, -h + h * 0.28, shade(col, -0.15), L, -0.2)
        _soft_rect(c, -w * 0.45, -h + h * 0.28, w * 0.45, -h + h * 0.36, _SD, 0.25, h * 0.03)
        if stack > 0:
            books(c, -w * 0.42, -h, w * 0.36, h * stack, L, seed)
            books(c, w * 0.08, -h, w * 0.3, h * stack * 0.6, L, seed + 9)
        if paper:
            fill(c, _rect(-w * 0.05, -h - 1.5, w * 0.35, -h), lit(L, hexc("#F6F3EA"), 0.6))

    return F.sprite(("desk", round(w), round(h), L, seed, col, round(stack, 2), legs, paper),
                    w + 40, h * (1 + max(stack, 0.1)) + 40, paint, ox=w * 0.5 + 20,
                    oy=h * (1 + max(stack, 0.1)) + 20)


def table(F, w: float, h: float, L: Light, seed: int = 0, col="#A9784E", cloth=None,
          legs=None, thick: float = 0.08):
    """A table side on (a cloth hangs over its edge if given)."""
    col = hexc(col)

    def paint(c):
        lc = lit(L, hexc(legs) if legs else shade(col, -0.15), -0.1)
        for x in (-w * 0.45, w * 0.41):
            fill(c, _rect(x, -h, x + w * 0.04, 0), lc)
        _box(c, -w * 0.5, -h, w * 0.5, -h + h * thick, col, L, 0.45)
        if cloth is not None:
            cc = hexc(cloth)
            _box(c, -w * 0.52, -h - 1, w * 0.52, -h + h * 0.3, cc, L, 0.3)
        _soft_rect(c, -w * 0.45, -h + h * thick, w * 0.45, -h + h * (thick + 0.12), _SD, 0.3,
                   h * 0.04)

    return F.sprite(("table", round(w), round(h), L, seed, col, cloth, legs, round(thick, 3)),
                    w + 40, h + 40, paint, ox=w * 0.5 + 20, oy=h + 20)


def chair(F, s: float, L: Light, facing: int = 1, col="#8E6A4C", seat: float = 0.48):
    """A chair side on, s tall (the back's top), its seat seat*s high, its back behind a figure
    facing `facing`."""
    col = hexc(col)

    def paint(c):
        fx = -float(facing)
        cc = lit(L, col, 0.2)
        sy = -s * seat
        fill(c, _rect(-s * 0.2, sy - s * 0.04, s * 0.2, sy), lit(L, col, 0.5))
        for x in (-s * 0.18, s * 0.16):
            fill(c, _rect(x, sy, x + s * 0.03, 0), cc)
        bx = fx * s * 0.18
        fill(c, _rect(min(bx, bx + fx * s * 0.03), -s, max(bx, bx + fx * s * 0.03), sy), cc)
        fill(c, _rect(min(bx, bx - fx * s * 0.02), -s, max(bx, bx - fx * s * 0.02) + 0.01,
                      -s * 0.8), lit(L, col, 0.4))

    return F.sprite(("chair", round(s), L, facing, col, seat), s + 20, s + 20, paint,
                    ox=s * 0.5 + 10, oy=s + 10)


def bed(F, w: float, h: float, L: Light, seed: int = 0, frame="#8A6A50", sheet="#E9E4DA",
        blanket="#8FA6C2"):
    """A single bed side on, h the mattress's top."""
    frame, sheet, blanket = hexc(frame), hexc(sheet), hexc(blanket)

    def paint(c):
        fc = lit(L, frame, 0.1)
        fill(c, _rect(-w * 0.5, -h * 1.9, -w * 0.47, 0), fc)
        fill(c, _rect(w * 0.47, -h * 1.2, w * 0.5, 0), fc)
        _box(c, -w * 0.48, -h * 0.55, w * 0.48, -h * 0.25, frame, L, 0.0)
        _box(c, -w * 0.47, -h, w * 0.47, -h * 0.55, sheet, L, 0.3)
        bl = np.array([[-w * 0.15, -h], [-w * 0.1, -h * 1.25], [w * 0.3, -h * 1.3], [w * 0.47, -h * 1.1],
                       [w * 0.48, -h * 0.4], [-w * 0.15, -h * 0.4]])
        lin(c, bl, (0, -h * 1.3), (0, -h * 0.4), [lit(L, blanket, 0.5), lit(L, blanket, -0.3)],
            [0.0, 1.0], smooth=True)
        c.drawRRect(skia.RRect.MakeRectXY(_rect(-w * 0.45, -h * 1.3, -w * 0.22, -h * 0.98), 8, 8),
                    _p(lit(L, hexc("#F4F0E6"), 0.4)))
        _soft_rect(c, -w * 0.47, -h * 0.25, w * 0.47, 0, _SD, 0.35, h * 0.1)

    return F.sprite(("bed", round(w), round(h), L, seed, frame, sheet, blanket), w + 40,
                    h * 2 + 40, paint, ox=w * 0.5 + 20, oy=h * 2 + 20)


def shelf(F, w: float, h: float, L: Light, seed: int = 0, col="#7A5A40", rows: int = 5):
    """A bookcase full of books, side on to us (its front)."""
    col = hexc(col)

    def paint(c):
        _box(c, -w * 0.5, -h, w * 0.5, 0, shade(col, -0.2), L, -0.3)
        rh = h / rows
        for i in range(rows):
            y = -h + (i + 1) * rh
            books(c, -w * 0.46, y - rh * 0.08, w * 0.92, rh * 0.8, L, seed + i * 13, lying=False)
            fill(c, _rect(-w * 0.5, y - rh * 0.08, w * 0.5, y), lit(L, col, 0.4))
            _soft_rect(c, -w * 0.46, y - rh, w * 0.46, y - rh * 0.78, _SD, 0.35, rh * 0.06)
        for x in (-w * 0.5, w * 0.46):
            fill(c, _rect(x, -h, x + w * 0.04, 0), lit(L, col, 0.3))

    return F.sprite(("shelf", round(w), round(h), L, seed, col, rows), w + 30, h + 30, paint,
                    ox=w * 0.5 + 15, oy=h + 15)


def clock(F, x: float, y: float, r: float, t: float, L: Light, tick: bool = True) -> None:
    """A round wall clock (tick marks only, no numerals); the minute hand steps on the beats
    when tick, the second hand on every beat."""
    from .rig import BEAT0, BEAT_S
    c = F.c
    c.drawCircle(float(x), float(y + r * 0.08), float(r * 1.05), _p(_SD, 0.25, r * 0.08))
    c.drawCircle(float(x), float(y), float(r), _p(lit(L, hexc("#3E4650"), 0.2)))
    c.drawCircle(float(x), float(y), float(r * 0.88), _p(lit(L, hexc("#F4F1EA"), 0.5)))
    for k in range(12):
        a = k * TAU / 12
        x0, y0 = x + math.sin(a) * r * 0.72, y - math.cos(a) * r * 0.72
        x1, y1 = x + math.sin(a) * r * 0.82, y - math.cos(a) * r * 0.82
        p = _p(lit(L, hexc("#3E4650"), 0.0))
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(max(1.0, r * 0.05))
        c.drawLine(float(x0), float(y0), float(x1), float(y1), p)
    beats = math.floor((t - BEAT0) / BEAT_S) if tick else (t - BEAT0) / BEAT_S
    sec = beats * TAU / 60.0
    minute = (t / 60.0 + 0.62) * TAU / 6.0
    hour = minute / 12.0 + 1.7
    for a, ln, wd, col in ((hour, 0.45, 0.08, "#2E343C"), (minute, 0.68, 0.06, "#2E343C"),
                           (sec, 0.74, 0.025, "#C84A3A")):
        p = _p(hexc(col))
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(max(0.8, r * wd))
        p.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawLine(float(x), float(y), float(x + math.sin(a) * r * ln), float(y - math.cos(a) * r * ln), p)
    c.drawCircle(float(x), float(y), float(r * 0.06), _p(hexc("#2E343C")))


def board(F, w: float, h: float, L: Light, seed: int = 0, col="#2F4A3E"):
    """A blackboard with chalk marks (abstract strokes, never letters)."""
    col = hexc(col)

    def paint(c):
        fill(c, _rect(-w * 0.5 - 6, -h - 6, w * 0.5 + 6, 6), lit(L, hexc("#8A6A4C"), 0.2))
        lin(c, _rect(-w * 0.5, -h, w * 0.5, 0), (0, -h), (0, 0), [lit(L, col, 0.2), lit(L, col, -0.2)],
            [0.0, 1.0])
        ch = lit(L, hexc("#E8EEE8"), 0.4)
        for row in range(int(h / 26)):
            y = -h + 22 + row * 26
            x = -w * 0.45
            while x < w * (0.1 + 0.3 * rnd(seed, row)):
                ln = 10 + 26 * rnd(seed, int(x) + row * 97)
                p = _p(ch, 0.55)
                p.setStyle(skia.Paint.kStroke_Style)
                p.setStrokeWidth(2.0)
                p.setStrokeCap(skia.Paint.kRound_Cap)
                pa = skia.Path()
                pa.moveTo(float(x), float(y))
                pa.cubicTo(float(x + ln * 0.3), float(y - 6), float(x + ln * 0.6), float(y + 5),
                           float(x + ln), float(y - 1))
                c.drawPath(pa, p)
                x += ln + 8 + 10 * rnd(seed, int(x) + 5)
        grain(c, _rect(-w * 0.5, -h, w * 0.5, 0), 0.35, 0.6, seed)

    return F.sprite(("board", round(w), round(h), L, seed, col), w + 30, h + 30, paint,
                    ox=w * 0.5 + 15, oy=h + 15)


def monitor(F, x: float, y: float, w: float, L: Light, on: float = 1.0, facing: int = 1,
            col=(0.72, 0.84, 1.0)) -> None:
    """A computer screen on a desk, seen from the side and a little behind: its back, the glow
    of its face on whoever sits at it. (x, y) the foot of its stand."""
    c = F.c
    h = w * 0.62
    fill(c, _rect(x - w * 0.06, y - h * 0.35, x + w * 0.06, y), lit(L, hexc("#3A3E44"), 0.1))
    fill(c, _rect(x - w * 0.25, y - 3, x + w * 0.25, y), lit(L, hexc("#3A3E44"), 0.2))
    fx = float(facing)
    P = np.array([[x - fx * w * 0.05, y - h * 0.3 - h], [x + fx * w * 0.08, y - h * 0.3 - h],
                  [x + fx * w * 0.08, y - h * 0.3], [x - fx * w * 0.05, y - h * 0.3]])
    fill(c, P, lit(L, hexc("#2E3238"), 0.0))
    if on > 0:
        glow(c, x - fx * w * 0.4, y - h * 0.8, w * 1.1, col, 0.3 * on, SCREEN, 1.5)
