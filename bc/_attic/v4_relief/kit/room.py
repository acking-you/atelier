"""bc.kit.room: rooms seen side on like a doll's house, and the furniture people live with, painted
as reliefs and lit by the room's Light.

    spr = room.shell(F, "dorm", 1920, 900, L, wall="#E9E1D0", floor="#B08A64", floor_h=150,
                     holes=[(600, 260, 900, 560)])          # a window opening
    with room.through(F, x0 + 600, y0 + 260, x0 + 900, y0 + 560):
        ...paint what is outside the window (sky, a tree) ...
    F.blit(spr, x0, y0)                                     # the room over it; anchor = top left
    F.blit(room.bunk(F, 300, 330, L, seed=2), x, floor_y)   # furniture: anchor = middle of its foot

A shell is the back wall, the floor running toward us and the ceiling's edge. The floor's back
edge is at y = h - floor_h (people stand a little in front of it). Boards, books and clocks carry
abstract marks only, never letters or numerals.
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np
import skia

from .build import wall_texture
from .core import TAU, clamp, hexc, mix, rnd, shade, sk
from .light import Light
from .paint import ADD, SCREEN, glow
from .relief import Relief

__all__ = ["shell", "through", "sun_patch", "bunk", "desk", "chair", "table", "bench", "shelf", "door", "clock",
           "tube_light", "lamp_glow", "board", "bed", "window_frame"]


def window_frame(R: Relief, l: float, t: float, r: float, b: float, frame="#EEE8DC", bars=(2, 2), z: float = 4.0,
                 sill: bool = True) -> None:
    """The frame, bars and sill round a window opening (l, t, r, b)."""
    frame = hexc(frame)
    fw = max(4.0, (r - l) * 0.035)
    with R.part(z):
        R.box(l - fw, t - fw, r + fw, t, frame, bevel=fw * 0.35)
        R.box(l - fw, b, r + fw, b + fw, frame, bevel=fw * 0.35)
        R.box(l - fw, t, l, b, frame, bevel=fw * 0.35)
        R.box(r, t, r + fw, b, frame, bevel=fw * 0.35)
        for i in range(1, bars[0]):
            x = l + (r - l) * i / bars[0]
            R.box(x - fw * 0.3, t, x + fw * 0.3, b, frame, bevel=fw * 0.25)
        for i in range(1, bars[1]):
            y = t + (b - t) * i / bars[1]
            R.box(l, y - fw * 0.3, r, y + fw * 0.3, frame, bevel=fw * 0.25)
    if sill:
        with R.part(z + 4.0):
            R.box(l - fw * 1.8, b + fw * 0.6, r + fw * 1.8, b + fw * 1.9, shade(frame, 0.03), bevel=fw * 0.5)


def shell(F, key, w: float, h: float, L: Light | None = None, wall="#E9E1D0", floor="#B08A64", floor_h: float = 150.0,
          ceiling: float = 36.0, skirting="#C9BBA4", wainscot=None, holes=(), bars=(2, 2), frame="#EEE8DC",
          planks: bool = True, seed: int = 0, res: float = 1.0):
    """A room w x h (anchor: its top left): the back wall down to y = h - floor_h, the floor in
    front of it, the ceiling's edge. holes: window or door openings (l, t, r, b) in the room's own
    units, left open so what is painted under the room shows through them; each gets a frame.
    wainscot: a colour for the lower wall (a school's green dado)."""
    L = L or F.light
    wallc, floorc = hexc(wall), hexc(floor)
    fy = h - floor_h

    def build(R: Relief):
        with R.part(0.0):
            R.box(0, 0, w, fy, wallc, bevel=0.0)
        wall_texture(R, 0, ceiling, w, fy, wallc, seed, stains=0.6, bumps=0.35)
        if wainscot is not None:
            wy = fy - (fy - ceiling) * 0.36
            with R.part(1.0):
                R.box(0, wy, w, fy, hexc(wainscot), bevel=0.0, lift=0.5)
            R.line([(0, wy), (w, wy)], 3.0, dz=1.0)
        with R.part(6.0):
            R.box(-4, -4, w + 4, ceiling, shade(wallc, -0.06), bevel=4.0)
        with R.part(3.0):
            R.box(0, fy - 14, w, fy, hexc(skirting), bevel=2.5)
        # the floor: it faces the ceiling, so it is tilted toward the light from above
        sh = skia.GradientShader.MakeLinear([skia.Point(0, fy), skia.Point(0, h)],
                                            [sk(shade(floorc, -0.05)), sk(floorc), sk(shade(floorc, -0.08))], [0.0, 0.4, 1.0])
        R.c.drawRect(skia.Rect.MakeLTRB(0, fy, w, h), skia.Paint(Shader=sh))
        X, Y = R.grid()
        R.field(np.where(Y > fy, (Y - fy) * 1.4 + 2.0, 0.0).astype(np.float32))
        if planks:
            n = max(3, int(floor_h / 34.0))
            for i in range(1, n):
                yy = fy + floor_h * (i / n) ** 1.3
                R.line([(0, yy), (w, yy)], 1.6, dz=-0.9)
            for i in range(int(w / 120.0)):
                x = w * rnd(seed, 100 + i)
                j = int(rnd(seed, 200 + i) * n)
                y0, y1 = fy + floor_h * (j / n) ** 1.3, fy + floor_h * ((j + 1) / n) ** 1.3
                R.line([(x, y0), (x, y1)], 1.2, dz=-0.7)
        for (l, t, r, b) in holes:
            pe = skia.Paint(Color=skia.ColorTRANSPARENT)
            pe.setBlendMode(skia.BlendMode.kClear)
            R.c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), pe)
            window_frame(R, l, t, r, b, frame, bars, sill=b < fy - 20)

    return F.relief(("room", key, round(w), round(h), wallc, floorc, round(floor_h), wainscot, tuple(holes), bars, seed), w, h,
                    build, L, res=res, paint=0.8, ao=0.6, shadow=0.7)


@contextmanager
def through(F, l: float, t: float, r: float, b: float):
    """Paint inside an opening (world units of the current layer): what is seen through a window."""
    c = F.c
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(l, t, r, b), skia.ClipOp.kIntersect, True)
    try:
        yield F
    finally:
        c.restore()


def sun_patch(F, P, col=(1.0, 0.95, 0.8), a: float = 0.35, blur: float = 6.0) -> None:
    """Light from a window lying on a wall or a floor: the polygon P (world points), screened."""
    pa = skia.Path()
    pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], True)
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)))
    p.setBlendMode(SCREEN)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    F.c.drawPath(pa, p)


def tube_light(F, x0: float, x1: float, y: float, a: float = 1.0, col=(0.92, 0.97, 1.0)) -> None:
    """A fluorescent tube on the ceiling and the light it throws down (drawn live)."""
    c = F.c
    c.drawRect(skia.Rect.MakeLTRB(x0, y - 3, x1, y + 3), skia.Paint(AntiAlias=True, Color=sk(col, clamp(a))))
    glow(c, (x0 + x1) / 2, y + 10, (x1 - x0) * 0.7, col, 0.3 * a, SCREEN, 1.8, sy=0.5)
    glow(c, (x0 + x1) / 2, y, (x1 - x0) * 0.55, col, 0.4 * a, ADD, 2.5, sy=0.12)


def lamp_glow(F, x: float, y: float, r: float, col=(1.0, 0.82, 0.5), a: float = 0.5, sy: float = 0.7) -> None:
    """A pool of warm lamplight round (x, y) (drawn live)."""
    glow(F.c, x, y, r, col, a, SCREEN, 1.7, sy=sy)
    glow(F.c, x, y, r * 0.35, mix(col, (1, 1, 1), 0.4), a * 0.8, SCREEN, 2.0, sy=sy)


def _spr(F, key, w, h, build, L, **kw):
    return F.relief(key, w * 1.2 + 20, h * 1.15 + 20, build, L or F.light, ox=w * 0.6 + 10, oy=h * 1.1 + 12,
                    **({"paint": 0.6} | kw))


def bunk(F, w: float = 300.0, h: float = 330.0, L: Light | None = None, seed: int = 0, frame="#5E6E7E", sheet="#7FA0C6",
         blanket="#E0C38A", ladder: bool = True, bare: bool = False):
    """A metal bunk bed side on, w long and h tall: posts, two mattresses with quilts and pillows,
    a ladder. bare: stripped to the boards (moving out)."""
    fr = hexc(frame)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(2.0):
            for x in (l, r):
                R.limb([(x, 0), (x, -h)], [4.5, 4.5], fr)
        for k, top in enumerate((-h * 0.36, -h * 0.82)):
            with R.part(6.0 + k):
                R.box(l, top, r, top + 12, shade(fr, -0.04), bevel=3.0)
                if bare:
                    R.box(l + 6, top - 10, r - 6, top, hexc("#C9B08A"), bevel=2.0)
                else:
                    R.box(l + 6, top - 20, r - 6, top, hexc("#EDE8DC"), bevel=7.0, rad=6.0)
            if not bare:
                with R.part(10.0 + k):
                    bl = hexc(blanket) if (k + seed) % 2 == 0 else hexc(sheet)
                    R.limb([(l + w * 0.34, top - 22), (r - 16, top - 24)], [14.0, 12.0], bl, k=0.6)
                    R.ball(l + w * 0.15, top - 26, w * 0.1, 11.0, hexc("#F3EFE6"), rz=8.0)
                for i in range(4):
                    x = l + w * (0.4 + 0.14 * i)
                    R.line([(x, top - 34), (x + 6, top - 12)], 5.0, dz=-1.2, blur=2.0)
            with R.part(12.0 + k):
                R.limb([(l, top - 44), (l + w * 0.55, top - 44)], [2.6, 2.6], fr)
        if ladder:
            with R.part(16.0):
                x0 = r - w * 0.2
                R.limb([(x0, 0), (x0, -h * 0.86)], [2.6, 2.6], fr)
                R.limb([(x0 + 26, 0), (x0 + 26, -h * 0.86)], [2.6, 2.6], fr)
                for i in range(1, 6):
                    yy = -h * 0.86 * i / 6
                    R.limb([(x0, yy), (x0 + 26, yy)], [2.2, 2.2], fr)

    return _spr(F, ("bunk", round(w), round(h), seed, fr, ladder, bare, hexc(sheet), hexc(blanket)), w, h, build, L)


def desk(F, w: float = 150.0, h: float = 96.0, L: Light | None = None, seed: int = 0, col="#B98A5E", legs="#5A6672",
         stack: float = 0.0, paper: bool = False, lamp: bool = False):
    """A desk side on, w long, its top h high: the top, a shelf under it, legs; stack: a pile of
    books on it (in units of h); paper: a sheet on it; lamp: a small desk lamp."""
    from . import props
    cc = hexc(col)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(2.0):
            for x in (l + 8, r - 8):
                R.limb([(x, 0), (x, -h + 6)], [3.2, 3.2], hexc(legs))
            R.box(l + 8, -h * 0.62, r - 8, -h * 0.56, shade(cc, -0.1), bevel=1.5)
        with R.part(8.0):
            R.box(l, -h, r, -h + 9, cc, bevel=3.0, rad=1.5)
        if stack > 0:
            props.books(R, l + w * 0.1, -h, w * 0.4, h * stack, seed, z=12.0)
        if paper:
            with R.part(10.0):
                R.box(l + w * 0.45, -h - 2, l + w * 0.8, -h, (0.96, 0.95, 0.9), bevel=0.5)
        if lamp:
            with R.part(14.0):
                R.limb([(r - 24, -h), (r - 30, -h - 34), (r - 46, -h - 44)], [2.0, 2.0, 2.0], hexc("#3A3E46"))
                R.ball(r - 52, -h - 42, 12, 7, hexc("#3E6E5A"), rot=0.4)

    return _spr(F, ("desk", round(w), round(h), seed, cc, round(stack, 2), paper, lamp), w, h + 80, build, L)


def chair(F, s: float = 100.0, L: Light | None = None, facing: int = 1, col="#8E6A4C", seat: float = 0.46):
    """A chair side on, s tall to the top of its back; a figure on it faces `facing`."""
    cc = hexc(col)

    def build(R: Relief):
        sy = -s * seat
        bx = -facing * s * 0.2
        with R.part(2.0):
            R.limb([(bx, 0), (bx, -s)], [3.0, 2.6], cc)
            R.limb([(-bx, 0), (-bx, sy)], [3.0, 3.0], cc)
        with R.part(6.0):
            R.box(-s * 0.24, sy - 5, s * 0.24, sy + 2, shade(cc, 0.04), bevel=2.5, rad=1.5)
            R.box(bx - 4, -s, bx + 4, -s * 0.66, shade(cc, 0.02), bevel=2.5, rad=2.0)

    return _spr(F, ("chair", round(s), facing, cc, seat), s * 0.7, s, build, L)


def table(F, w: float = 200.0, h: float = 100.0, L: Light | None = None, col="#A9784E", cloth=None, seed: int = 0):
    """A table side on (a cloth hangs over its edge if given)."""
    cc = hexc(col)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(2.0):
            R.limb([(l + 12, 0), (l + 12, -h + 6)], [4.0, 4.0], shade(cc, -0.06))
            R.limb([(r - 12, 0), (r - 12, -h + 6)], [4.0, 4.0], shade(cc, -0.06))
        with R.part(8.0):
            R.box(l, -h, r, -h + 10, cc, bevel=3.5, rad=1.5)
            if cloth is not None:
                R.box(l - 2, -h - 2, r + 2, -h + 30, hexc(cloth), bevel=3.0, rad=3.0)

    return _spr(F, ("table", round(w), round(h), cc, cloth, seed), w, h, build, L)


def bench(F, w: float = 220.0, h: float = 56.0, L: Light | None = None, col="#8A6A4A"):
    cc = hexc(col)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(2.0):
            R.limb([(l + 14, 0), (l + 18, -h + 6)], [3.6, 3.6], shade(cc, -0.06))
            R.limb([(r - 14, 0), (r - 18, -h + 6)], [3.6, 3.6], shade(cc, -0.06))
        with R.part(6.0):
            R.box(l, -h, r, -h + 9, cc, bevel=3.0, rad=1.5)

    return _spr(F, ("bench", round(w), round(h), cc), w, h, build, L)


def shelf(F, w: float = 140.0, h: float = 260.0, L: Light | None = None, seed: int = 0, col="#7A5A40", rows: int = 4):
    """A bookcase full of books, seen from its front."""
    cc = hexc(col)
    cols = ("#B8503E", "#3F6E8E", "#C9A24A", "#5E8A5A", "#7A5A8E", "#D9D2C0", "#8A4A3A")

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(0.0):
            R.box(l, -h, r, 0, shade(cc, -0.14), bevel=0.0)
        with R.part(8.0):
            R.box(l, -h, l + 7, 0, cc, bevel=2.5)
            R.box(r - 7, -h, r, 0, cc, bevel=2.5)
            for i in range(rows + 1):
                yy = -h * i / rows
                R.box(l, yy - 3 if i else yy - 7, r, yy + 4 if i else yy, cc, bevel=2.5)
        with R.part(5.0):
            for i in range(rows):
                y1 = -h * i / rows - 4
                x = l + 9
                j = 0
                while x < r - 14:
                    bw = 7.0 + 9.0 * rnd(seed, i * 50 + j)
                    bh = h / rows * (0.62 + 0.26 * rnd(seed, i * 50 + j + 500))
                    R.box(x, y1 - bh, min(x + bw, r - 9), y1, hexc(cols[int(rnd(seed, i * 50 + j + 900) * len(cols))]), bevel=1.8, rad=1.0)
                    x += bw + 1.0
                    j += 1

    return _spr(F, ("shelf", round(w), round(h), seed, cc, rows), w, h, build, L)


def door(F, w: float = 110.0, h: float = 250.0, L: Light | None = None, col="#9A7A5A", open_k: float = 0.0, knob: int = 1,
         glass: bool = False):
    """A door in its frame seen from the front, anchored at the middle of its foot; open_k 0..1
    swings it open (it narrows) to show the dark beyond."""
    cc = hexc(col)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(-6.0):
            R.box(l, -h, r, 0, (0.12, 0.11, 0.14), bevel=0.0)
        dw = w * (1.0 - 0.8 * open_k)
        x0 = l if knob > 0 else r - dw
        with R.part(2.0):
            R.box(x0, -h, x0 + dw, 0, cc, bevel=2.5)
            R.box(x0 + dw * 0.14, -h * 0.92, x0 + dw * 0.86, -h * 0.55, shade(cc, 0.03) if not glass else hexc("#9AB0C2"), bevel=2.0, lift=1.0)
            R.box(x0 + dw * 0.14, -h * 0.48, x0 + dw * 0.86, -h * 0.08, shade(cc, 0.03), bevel=2.0, lift=1.0)
            kx = x0 + dw * (0.88 if knob > 0 else 0.12)
            R.ball(kx, -h * 0.5, 4.5, col=hexc("#C9B070"))
        with R.part(6.0):
            R.box(l - 8, -h - 8, r + 8, -h, shade(cc, -0.08), bevel=3.0)
            R.box(l - 8, -h, l, 0, shade(cc, -0.08), bevel=3.0)
            R.box(r, -h, r + 8, 0, shade(cc, -0.08), bevel=3.0)

    return _spr(F, ("door", round(w), round(h), cc, round(open_k, 2), knob, glass), w + 20, h + 10, build, L)


def clock(F, x: float, y: float, r: float, t: float, L: Light | None = None, rate: float = 1.0) -> None:
    """A round wall clock at world (x, y) (ticks only, no numerals), its hands turning with t."""
    L = L or F.light

    def build(R: Relief):
        with R.part(4.0):
            R.ball(0, 0, r, r, hexc("#4A5466"), rz=r * 0.25)
        with R.part(6.0):
            R.ball(0, 0, r * 0.86, r * 0.86, hexc("#F3F0E6"), rz=r * 0.08)
        for i in range(12):
            a = TAU * i / 12
            R.c.drawLine(math.cos(a) * r * 0.66, math.sin(a) * r * 0.66, math.cos(a) * r * 0.78, math.sin(a) * r * 0.78,
                         skia.Paint(AntiAlias=True, Color=sk((0.25, 0.27, 0.33)), StrokeWidth=max(1.0, r * 0.05)))
    F.blit(F.relief(("clock", round(r)), r * 2.4, r * 2.4, build, L, ox=r * 1.2, oy=r * 1.2, paint=0.4), x, y)
    c = F.c
    mins = t * rate / 60.0
    for ang, ln, wd in ((TAU * (mins / 12.0) - math.pi / 2 + 1.0, 0.42, 0.09), (TAU * mins - math.pi / 2, 0.64, 0.06)):
        p = skia.Paint(AntiAlias=True, Color=sk((0.16, 0.17, 0.22)), StrokeWidth=max(1.2, r * wd))
        p.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawLine(x, y, x + math.cos(ang) * r * ln, y + math.sin(ang) * r * ln, p)


def board(F, w: float = 420.0, h: float = 180.0, L: Light | None = None, seed: int = 0, col="#2F4A3E", marks: float = 1.0):
    """A blackboard with chalk marks (abstract strokes, never letters), anchored at its foot's middle."""
    cc = hexc(col)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(2.0):
            R.box(l - 8, -h - 8, r + 8, 8, hexc("#9A7A56"), bevel=3.0)
        with R.part(0.0):
            R.box(l, -h, r, 0, cc, bevel=0.0)
        c = R.c
        for i in range(int(14 * marks)):
            x0 = l + 20 + (w - 60) * rnd(seed, i)
            y0 = -h + 18 + (h - 36) * (int(rnd(seed, 50 + i) * 5) / 5.0)
            ln = 30 + 90 * rnd(seed, 100 + i)
            p = skia.Paint(AntiAlias=True, Color=sk((0.92, 0.94, 0.9), 0.5 + 0.3 * rnd(seed, 150 + i)), StrokeWidth=2.2)
            p.setStrokeCap(skia.Paint.kRound_Cap)
            p.setStyle(skia.Paint.kStroke_Style)
            pa = skia.Path()
            pa.moveTo(x0, y0)
            for j in range(1, 6):
                pa.lineTo(x0 + ln * j / 5, y0 + 5.0 * (rnd(seed, 200 + i * 7 + j) - 0.5))
            c.drawPath(pa, p)

    return _spr(F, ("board", round(w), round(h), seed, cc, round(marks, 2)), w + 20, h + 20, build, L)


def bed(F, w: float = 320.0, h: float = 86.0, L: Light | None = None, frame="#8A6A50", sheet="#E9E4DA", blanket="#8FA6C2"):
    """A single bed side on, h to the mattress's top."""
    fr = hexc(frame)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(2.0):
            R.box(l, -h * 1.5, l + 10, 0, fr, bevel=3.0, rad=3.0)
            R.box(r - 10, -h * 1.15, r, 0, fr, bevel=3.0, rad=3.0)
            R.box(l, -h * 0.55, r, -h * 0.35, shade(fr, -0.04), bevel=3.0)
        with R.part(6.0):
            R.box(l + 8, -h, r - 8, -h * 0.5, hexc(sheet), bevel=9.0, rad=8.0)
            R.ball(l + w * 0.15, -h - 6, w * 0.1, 12.0, hexc("#F6F2EA"), rz=9.0)
            R.limb([(l + w * 0.36, -h - 2), (r - 20, -h - 4)], [15.0, 13.0], hexc(blanket), k=0.6)

    return _spr(F, ("bed", round(w), round(h), fr, hexc(sheet), hexc(blanket)), w, h * 1.6, build, L)
