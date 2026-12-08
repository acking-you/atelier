"""bc.kit.props: the things people hold and carry. Each paints into a Relief at a point given in
that relief's units, so that it is lit with whatever holds it.

Held by a figure (drawn at the right depth, lit with the hand):

    figure(F, x, y, h, P, look, props={"hand_r": lambda R, J: props.stick(R, J["handr"], 0.0)})

J gives the figure's joints in the relief's units (origin: the ground point under the pelvis, y
down, so the ground is y = 0). For a thing standing by itself use standing():

    F.blit(props.standing(F, "case", 90, 120, lambda R: props.suitcase(R, (0, -80), 0.0, 70), L), x, ground_y)
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import TAU, clamp, hexc, mix, rnd, shade, sk
from .light import Light
from .relief import Relief

__all__ = ["standing", "egg", "stick", "suitcase", "phone", "lantern", "basin", "folder", "paper", "net", "guitar",
           "earphones", "books", "fan", "marker", "bag"]

ZP = 96.0          # held things sit a little in front of the body


def standing(F, key, w: float, h: float, fn, L: Light | None = None, res: float = 1.0, **shade_kw):
    """A sprite of a thing painted by fn(R) into a relief w x h whose origin is the middle of its
    foot (so fn paints it standing on y = 0)."""
    return F.relief(("prop", key, round(w), round(h)), w, h, fn, L or F.light, ox=w / 2, oy=h * 0.9, res=res,
                    **({"paint": 0.5} | shade_kw))


def egg(R: Relief, x: float, y: float, s: float = 9.0, z: float = ZP) -> None:
    """A boiled egg, s long."""
    with R.part(z):
        R.ball(x, y, s * 0.42, s * 0.5, hexc("#F3E6CF"), rz=s * 0.42)


def stick(R: Relief, hand, gy: float = 0.0, lean: float = 0.12, col="#7A5A3C", z: float = ZP - 4) -> tuple:
    """A walking stick from the hand down to the ground gy, its foot `lean` (of its length) ahead
    of the hand. Returns its foot."""
    hx, hy = float(hand[0]), float(hand[1])
    ln = gy - hy
    fx_ = hx + lean * ln
    with R.part(z):
        R.limb([(fx_, gy - 1.5), (hx, hy), (hx - 0.05 * ln, hy - 0.06 * ln), (hx - 0.11 * ln, hy - 0.03 * ln)],
               [2.6, 2.9, 2.9, 2.6], hexc(col))
    return fx_, gy


def suitcase(R: Relief, hand, gy: float, s: float = 80.0, col="#4F6E8E", facing: int = 1, z: float = ZP - 30) -> None:
    """A wheeled suitcase pulled behind someone walking `facing`: its handle in the hand, its
    wheels on the ground gy, s tall."""
    col = hexc(col)
    hx, hy = float(hand[0]), float(hand[1])
    bx = hx - facing * s * 0.42                     # the case trails behind the hand
    top = gy - s * 0.86
    with R.part(z):
        R.limb([(hx, hy), (bx + facing * s * 0.1, top + 2)], [1.8, 1.8], hexc("#8A8F96"))
        R.box(bx - s * 0.27, top, bx + s * 0.27, gy - s * 0.08, col, bevel=s * 0.07, lift=2.0, rad=s * 0.08)
        R.ball(bx - s * 0.18, gy - s * 0.045, s * 0.05, col=hexc("#2E2E32"))
        R.ball(bx + s * 0.18, gy - s * 0.045, s * 0.05, col=hexc("#2E2E32"))
    for i in range(3):
        yy = top + (gy - s * 0.08 - top) * (i + 1) / 4
        R.line([(bx - s * 0.24, yy), (bx + s * 0.24, yy)], 2.0, dz=-1.0, blur=0.6)


def phone(R: Relief, x: float, y: float, s: float = 20.0, glow: float = 0.0, rot: float = 0.0, z: float = ZP,
          screen=(0.72, 0.85, 1.0)) -> None:
    """A phone s tall at (x, y); glow lights its screen."""
    c, s_ = math.cos(rot), math.sin(rot)

    def pt(u, v):
        return (x + u * c - v * s_, y + u * s_ + v * c)
    P = [pt(-s * 0.24, -s * 0.5), pt(s * 0.24, -s * 0.5), pt(s * 0.24, s * 0.5), pt(-s * 0.24, s * 0.5)]
    with R.part(z):
        R.slab(P, hexc("#22242A"), bevel=1.2, lift=1.0)
    if glow > 0:
        Q = [pt(-s * 0.19, -s * 0.42), pt(s * 0.19, -s * 0.42), pt(s * 0.19, s * 0.42), pt(-s * 0.19, s * 0.42)]
        pa = skia.Path()
        pa.addPoly([skia.Point(*q) for q in Q], True)
        R.e.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(screen, clamp(glow))))


def lantern(R: Relief, hand, s: float = 34.0, lit: float = 1.0, col="#D8402C", z: float = ZP, pole: float = 0.9) -> tuple:
    """A paper lantern hanging from a short stick held in the hand; returns its centre (for the
    glow the scene lays round it)."""
    hx, hy = float(hand[0]), float(hand[1])
    tx, ty = hx + s * pole, hy - s * 0.25
    cx, cy = tx, ty + s * 0.75
    col = hexc(col)
    with R.part(z):
        R.limb([(hx - s * 0.2, hy + s * 0.05), (tx, ty)], [1.6, 1.4], hexc("#6A4A30"))
        R.limb([(tx, ty), (cx, cy - s * 0.45)], [0.8, 0.8], hexc("#3A2A20"))
        R.ball(cx, cy, s * 0.42, s * 0.5, col, rz=s * 0.4)
        R.box(cx - s * 0.2, cy - s * 0.56, cx + s * 0.2, cy - s * 0.46, hexc("#3A2A20"), bevel=1.0)
        R.box(cx - s * 0.2, cy + s * 0.46, cx + s * 0.2, cy + s * 0.56, hexc("#3A2A20"), bevel=1.0)
    for i in range(5):
        u = (i + 0.5) / 5 - 0.5
        R.line([(cx + u * s * 0.8, cy - s * 0.44), (cx + u * s * 1.0, cy), (cx + u * s * 0.8, cy + s * 0.44)], 1.2, dz=0.8)
    if lit > 0:
        sh = skia.GradientShader.MakeRadial(skia.Point(cx, cy), s * 0.5,
                                            [sk(hexc("#FFE2A0"), 0.95 * lit), sk(hexc("#FF9A50"), 0.75 * lit), sk(col, 0.3 * lit)],
                                            [0.0, 0.6, 1.0])
        R.e.drawOval(skia.Rect.MakeLTRB(cx - s * 0.4, cy - s * 0.47, cx + s * 0.4, cy + s * 0.47),
                     skia.Paint(AntiAlias=True, Shader=sh))
    return cx, cy


def basin(R: Relief, x: float, y: float, s: float = 46.0, col="#D9D6CE", rim="#C8362E", z: float = ZP) -> None:
    """An enamel washbasin seen side on, s across, its rim's middle at (x, y)."""
    with R.part(z):
        P = [(x - s * 0.5, y), (x + s * 0.5, y), (x + s * 0.36, y + s * 0.3), (x - s * 0.36, y + s * 0.3)]
        R.slab(P, hexc(col), bevel=s * 0.08, lift=2.0)
        R.limb([(x - s * 0.5, y), (x + s * 0.5, y)], [2.2, 2.2], hexc(rim))


def folder(R: Relief, x: float, y: float, s: float = 34.0, col="#3F5F8E", rot: float = 0.0, z: float = ZP, sheets: bool = True) -> None:
    """A folder of papers s tall, its middle at (x, y)."""
    c, s_ = math.cos(rot), math.sin(rot)

    def pt(u, v):
        return (x + u * c - v * s_, y + u * s_ + v * c)
    with R.part(z):
        if sheets:
            R.slab([pt(-s * 0.3, -s * 0.5), pt(s * 0.36, -s * 0.5), pt(s * 0.36, s * 0.44), pt(-s * 0.3, s * 0.44)],
                   (0.96, 0.95, 0.9), bevel=0.6, lift=0.6)
        R.slab([pt(-s * 0.36, -s * 0.46), pt(s * 0.33, -s * 0.46), pt(s * 0.33, s * 0.5), pt(-s * 0.36, s * 0.5)],
               hexc(col), bevel=1.2, lift=1.4)


def paper(R: Relief, x: float, y: float, s: float = 30.0, rot: float = 0.0, z: float = ZP, marks: int = 5, seed: int = 0,
          col=(0.97, 0.96, 0.92)) -> None:
    """A sheet of paper s tall with abstract ruled marks (never letters)."""
    c, s_ = math.cos(rot), math.sin(rot)

    def pt(u, v):
        return (x + u * c - v * s_, y + u * s_ + v * c)
    with R.part(z):
        R.slab([pt(-s * 0.36, -s * 0.5), pt(s * 0.36, -s * 0.5), pt(s * 0.36, s * 0.5), pt(-s * 0.36, s * 0.5)], col, bevel=0.5,
               lift=0.5)
    p = skia.Paint(AntiAlias=True, Color=sk((0.35, 0.38, 0.46), 0.55), StrokeWidth=max(0.8, s * 0.03))
    for i in range(marks):
        v = -s * 0.36 + s * 0.72 * (i + 0.5) / marks
        a, b = pt(-s * 0.26, v), pt(-s * 0.26 + s * 0.52 * (0.5 + 0.5 * rnd(seed, i)), v)
        R.c.drawLine(a[0], a[1], b[0], b[1], p)


def net(R: Relief, hand, ln: float = 110.0, ang: float = -1.0, col="#C9B48A", z: float = ZP - 2) -> None:
    """A dragonfly net: a bamboo pole from the hand at angle ang (radians, 0 right, y down), ln
    long, a hoop and a bag of gauze at its end."""
    hx, hy = float(hand[0]), float(hand[1])
    ex, ey = hx + math.cos(ang) * ln, hy + math.sin(ang) * ln
    with R.part(z):
        R.limb([(hx - math.cos(ang) * ln * 0.25, hy - math.sin(ang) * ln * 0.25), (ex, ey)], [2.0, 1.6], hexc(col))
    r = ln * 0.17
    cx, cy = ex + math.cos(ang) * r, ey + math.sin(ang) * r
    pg = skia.Paint(AntiAlias=True, Color=sk((1, 1, 1), 0.35))
    pa = skia.Path()
    pa.moveTo(cx - r, cy)
    pa.quadTo(cx - r * 0.2, cy + r * 2.6, cx + r, cy)
    pa.close()
    R.c.drawPath(pa, pg)
    pr = skia.Paint(AntiAlias=True, Color=sk(hexc(col)), StrokeWidth=2.0)
    pr.setStyle(skia.Paint.kStroke_Style)
    R.c.drawOval(skia.Rect.MakeLTRB(cx - r, cy - r * 0.35, cx + r, cy + r * 0.35), pr)


def guitar(R: Relief, body, neck_end, s: float = 110.0, col="#C98A4A", z: float = ZP) -> None:
    """A guitar: its body centred at `body`, its neck toward neck_end, s long."""
    bx, by = float(body[0]), float(body[1])
    nx, ny = float(neck_end[0]) - bx, float(neck_end[1]) - by
    ln = math.hypot(nx, ny) or 1.0
    ux, uy = nx / ln, ny / ln
    col = hexc(col)
    with R.part(z):
        R.limb([(bx + ux * s * 0.2, by + uy * s * 0.2), (bx + ux * s * 0.72, by + uy * s * 0.72)], [s * 0.035, s * 0.03], hexc("#5A3E2C"), k=0.5)
        R.ball(bx - ux * s * 0.08, by - uy * s * 0.08, s * 0.2, s * 0.2, col, rz=s * 0.05)
        R.ball(bx + ux * s * 0.14, by + uy * s * 0.14, s * 0.15, s * 0.15, col, rz=s * 0.05)
    R.c.drawCircle(bx + ux * s * 0.04, by + uy * s * 0.04, s * 0.055, skia.Paint(AntiAlias=True, Color=sk((0.16, 0.1, 0.08))))


def earphones(R: Relief, a, b, sag: float = 0.3) -> None:
    """The shared earphones' cord from one ear to the other, sagging between them."""
    ax, ay, bx, by = float(a[0]), float(a[1]), float(b[0]), float(b[1])
    pa = skia.Path()
    pa.moveTo(ax, ay)
    pa.quadTo((ax + bx) / 2, max(ay, by) + abs(bx - ax) * sag, bx, by)
    p = skia.Paint(AntiAlias=True, Color=sk((0.96, 0.96, 0.94), 0.95), StrokeWidth=1.6)
    p.setStyle(skia.Paint.kStroke_Style)
    R.c.drawPath(pa, p)


def books(R: Relief, x: float, y: float, w: float, h: float, seed: int = 0, n: int | None = None, z: float = 10.0) -> None:
    """A stack of books lying on a surface: x, y its bottom left, w x h."""
    n = n or max(2, int(h / 7.0))
    cols = ("#B8503E", "#3F6E8E", "#C9A24A", "#5E8A5A", "#7A5A8E", "#D9D2C0", "#8A4A3A")
    with R.part(z):
        for i in range(n):
            y1 = y - h * i / n
            y0 = y - h * (i + 1) / n
            k = rnd(seed, i)
            R.box(x + w * 0.08 * rnd(seed, 30 + i), y0 + 0.4, x + w * (0.82 + 0.18 * k), y1 - 0.4,
                  hexc(cols[int(rnd(seed, 60 + i) * len(cols))]), bevel=1.2, rad=0.8)


def fan(R: Relief, x: float, y: float, s: float = 44.0, rot: float = 0.0, z: float = 12.0) -> None:
    """A palm-leaf fan lying or held: its handle's end at (x, y), s long toward rot."""
    ux, uy = math.cos(rot), math.sin(rot)
    with R.part(z):
        R.limb([(x, y), (x + ux * s * 0.42, y + uy * s * 0.42)], [1.8, 1.6], hexc("#A98A5A"))
        R.ball(x + ux * s * 0.68, y + uy * s * 0.68, s * 0.34, s * 0.3, hexc("#D9C48A"), rz=1.5, rot=rot)
    for i in range(7):
        a = rot + (i - 3) * 0.2
        R.line([(x + ux * s * 0.42, y + uy * s * 0.42), (x + ux * s * 0.42 + math.cos(a) * s * 0.52, y + uy * s * 0.42 + math.sin(a) * s * 0.52)],
               1.0, dz=-0.5)


def marker(R: Relief, x: float, y: float, s: float = 16.0, rot: float = -0.8, col="#2E2E36", z: float = ZP + 2) -> None:
    ux, uy = math.cos(rot), math.sin(rot)
    with R.part(z):
        R.limb([(x - ux * s * 0.5, y - uy * s * 0.5), (x + ux * s * 0.5, y + uy * s * 0.5)], [2.2, 1.8], hexc(col))


def bag(R: Relief, x: float, y: float, s: float = 40.0, col="#5A6E8A", z: float = ZP - 6, strap=None) -> None:
    """A small cloth bag hanging from (x, y), s tall (strap: a point its strap goes up to)."""
    col = hexc(col)
    with R.part(z):
        if strap is not None:
            R.limb([(x, y), (float(strap[0]), float(strap[1]))], [1.6, 1.6], shade(col, -0.1))
        R.box(x - s * 0.36, y, x + s * 0.36, y + s * 0.8, col, bevel=s * 0.14, lift=1.5, rad=s * 0.14)
