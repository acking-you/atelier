"""bc.kit.vehicle: the things that take people away, side on: the country bus (and a wheel for
anything else). A body is a relief sprite painted once per light, anchored at the middle of its
foot (the ground under its wheels); the wheels are drawn live and turn by the distance travelled,
so nothing slides.

    vehicle.bus(F, x, ground_y, 460.0, L, dist=d, facing=1, lights=1.0, door=0.0)
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .build import LIT_WARM, window
from .core import TAU, clamp, hexc, mix, rnd, shade, sk
from .light import Light
from .paint import SCREEN, glow
from .relief import Relief

__all__ = ["wheel", "bus", "bus_body"]


def wheel(F, x: float, y: float, r: float, roll: float, L: Light | None = None, hub="#B9BEC4") -> None:
    """A wheel touching the ground at world (x, y): the tyre and hub from a sprite, the spokes
    turned by roll (radians)."""
    L = L or F.light

    def build(R: Relief):
        with R.part(4.0):
            R.ball(0, 0, r, r, hexc("#33333A"), rz=r * 0.4)
        with R.part(5.0):
            R.ball(0, 0, r * 0.66, r * 0.66, hexc("#4A4A52"), rz=r * 0.1)
        with R.part(8.0):
            R.ball(0, 0, r * 0.5, r * 0.5, hexc(hub), rz=r * 0.22)
        for i in range(12):
            a = TAU * i / 12
            R.dab(math.cos(a) * r * 0.86, math.sin(a) * r * 0.86, r * 0.1, r * 0.06, a, -r * 0.03)
    F.blit(F.relief(("wheel", round(r, 1), hub), r * 2.3, r * 2.3, build, L, ox=r * 1.15, oy=r * 1.15, paint=0.0, ao=0.5), x, y - r)
    c = F.c
    p = skia.Paint(AntiAlias=True, Color=sk((0.3, 0.31, 0.34), 0.9), StrokeWidth=max(1.0, r * 0.1))
    p.setStrokeCap(skia.Paint.kRound_Cap)
    for i in range(5):
        a = roll + TAU * i / 5
        c.drawLine(x + math.cos(a) * r * 0.14, y - r + math.sin(a) * r * 0.14, x + math.cos(a) * r * 0.46, y - r + math.sin(a) * r * 0.46, p)


def bus_body(F, w: float, L: Light, col, stripe, lights: float, door: float, seed: int, people: float, facing: int):
    """The bus's body as a sprite (see bus)."""
    col, stripe = hexc(col), hexc(stripe)
    h = w * 0.42
    wr = w * 0.062

    def build(R: Relief):
        l, r = -w / 2, w / 2
        fr = facing
        with R.part(6.0):
            R.box(l, -h, r, -wr * 0.9, col, bevel=w * 0.03, lift=3.0, rad=w * 0.05)
        with R.part(7.0):
            R.box(l + 3, -h * 0.52, r - 3, -h * 0.4, stripe, bevel=1.5, lift=1.0)
            R.box(l - 3, -wr * 1.5, r + 3, -wr * 0.75, hexc("#5A5E66"), bevel=3.0, rad=3.0)
        n = 6
        x0, x1 = l + w * 0.07, r - w * 0.07
        dx = (x0 + (x1 - x0) * (0.86 if fr > 0 else 0.14))            # the door near the front
        dw = w * 0.11
        for i in range(n):
            a = x0 + (x1 - x0) * i / n + w * 0.012
            b = x0 + (x1 - x0) * (i + 1) / n - w * 0.012
            if a < dx < b:
                continue
            window(R, a, -h * 0.9, b, -h * 0.58, lit=lights * (0.7 + 0.3 * rnd(seed, i)), frame="#DAD6CC", glass="#5E7288",
                   bars=(1, 1), sill=False, z=8.0, depth=3.0, lit_col=LIT_WARM)
            if rnd(seed, 20 + i) < people:
                hx = (a + b) / 2 + (rnd(seed, 40 + i) - 0.5) * (b - a) * 0.3
                tgt = R.e if lights > 0.2 else R.c
                tgt.drawCircle(hx, -h * 0.66, h * 0.075, skia.Paint(AntiAlias=True, Color=sk((0.2, 0.17, 0.18), 0.9)))
                tgt.drawRoundRect(skia.Rect.MakeLTRB(hx - h * 0.1, -h * 0.63, hx + h * 0.1, -h * 0.58), 3, 3,
                                  skia.Paint(AntiAlias=True, Color=sk((0.3, 0.28, 0.3), 0.9)))
        # the windscreen at the front, the door behind it
        fx0 = r - w * 0.065 if fr > 0 else l + w * 0.012
        window(R, fx0, -h * 0.9, fx0 + w * 0.053, -h * 0.5, lit=lights * 0.5, frame="#DAD6CC", glass="#6A8098", bars=(1, 1), sill=False,
               z=8.0, depth=2.0)
        with R.part(8.0):
            R.box(dx - dw / 2, -h * 0.9, dx + dw / 2, -wr * 1.5, shade(col, -0.05), bevel=1.5, lift=0.5)
        R.line([(dx, -h * 0.88), (dx, -wr * 1.5)], 1.6, dz=-1.5 * (1.0 - door))
        if door > 0.0:
            # the door folding open: the dark of the inside (or its light) shows through more and more
            rc = skia.Rect.MakeLTRB(dx - dw / 2 + 2, -h * 0.88, dx + dw / 2 - 2, -wr * 1.5)
            R.e.drawRect(rc, skia.Paint(Color=sk(mix((0.12, 0.11, 0.14), shade(LIT_WARM, -0.1), 0.8 * lights), clamp(door))))
            R.e.drawRect(skia.Rect.MakeLTRB(dx - dw / 2 + 2, -wr * 1.95, dx + dw / 2 - 2, -wr * 1.5),
                         skia.Paint(Color=sk(hexc("#6A6E76"), clamp(door))))
        # lamps
        hx = r - 4 if fr > 0 else l + 4
        tx = l + 4 if fr > 0 else r - 4
        with R.part(10.0):
            R.ball(hx, -wr * 2.3, 6.0, 7.0, hexc("#F6EFD8"))
            R.ball(tx, -wr * 2.3, 4.5, 6.0, hexc("#B8342C"))
        if lights > 0:
            R.e.drawOval(skia.Rect.MakeLTRB(hx - 5, -wr * 2.3 - 6, hx + 5, -wr * 2.3 + 6), skia.Paint(AntiAlias=True, Color=sk(hexc("#FFF2C8"), lights)))
            R.e.drawOval(skia.Rect.MakeLTRB(tx - 4, -wr * 2.3 - 5, tx + 4, -wr * 2.3 + 5), skia.Paint(AntiAlias=True, Color=sk(hexc("#FF5A40"), 0.9 * lights)))
        # wheel arches
        for u in (0.2, 0.78):
            with R.part(5.0):
                R.ball(l + w * u, -wr * 1.0, wr * 1.25, wr * 1.2, (0.12, 0.12, 0.14), rz=1.0)

    return F.relief(("bus", round(w), col, stripe, round(lights, 2), round(door, 2), seed, round(people, 2), facing), w * 1.1, h * 1.25,
                    build, L, ox=w * 0.55, oy=h * 1.18, paint=0.6)


def bus(F, x: float, y: float, w: float = 460.0, L: Light | None = None, dist: float = 0.0, facing: int = 1,
        col="#EDE4CE", stripe="#3F78B8", lights: float = 0.0, door: float = 0.0, seed: int = 0, people: float = 0.5,
        bob: float = 0.0, a: float = 1.0) -> dict:
    """The country bus standing on ground y, its middle at world x, w long, facing +1 right or -1
    left. dist: how far it has travelled (turns the wheels); door 0..1: open, showing two steps;
    lights: its windows and lamps lit (lay beams with headlight() if wanted); bob: a small bounce.
    Returns where its door's step is (for someone climbing in) and its lamps."""
    L = L or F.light
    h = w * 0.42
    wr = w * 0.062
    yb = y - 2.0 * bob
    for u in (0.2, 0.78):
        wheel(F, x - w / 2 + w * u, y, wr, facing * dist / wr, L)
    F.blit(bus_body(F, w, L, col, stripe, lights, door, seed, people, facing), x, yb, a)
    dx = x - w / 2 + w * 0.07 + (w * 0.86) * (0.86 if facing > 0 else 0.14)
    hx = x + facing * (w / 2 - 4)
    if lights > 0.05:
        glow(F.c, hx + facing * 30, yb - wr * 2.3, 150.0, (1.0, 0.92, 0.7), 0.3 * lights * a, SCREEN, 1.8, sy=0.5)
    return {"door": (dx, y - wr * 1.45), "step": wr * 0.45, "front": (hx, yb - wr * 2.3), "top": yb - h}
