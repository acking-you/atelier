"""bc.kit.props: the things people hold and carry, painted like them (soft lit forms).

Each takes the world point it hangs from (usually a hand from figure()'s joints, J["handr"]) and
a size in world units; most are meant to be handed to figure() as a prop so that they are drawn
at the right depth:

    figure(F, x, y, h, P, look, props={"hand_r": lambda J: phone(F, *J["handr"], 22.0)})
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .body import shaded_path, tube
from .build import _rect
from .core import TAU, hexc, rnd, sk, spline
from .light import Light, lit
from .paint import ADD, SCREEN, fill, glow, path, stroke

__all__ = ["held_hat", "basin", "woven_bag", "suitcase", "umbrella", "phone", "kite",
           "sparkler", "light_trail", "paper", "snack_bag", "guitar", "earphones"]


def _p(col, a=1.0, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=sk(col, a))
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def held_hat(F, x: float, y: float, R: float, L: Light | None = None, roll: float = 0.0,
             pitch: float = 0.0, yaw: float = math.pi / 2, a: float = 1.0, fog: float = 0.0) -> None:
    """His straw hat held by its brim, its brim's middle at (x, y); R the head radius it fits.
    roll tilts it in the picture's plane, pitch tips its top toward (+) or away from us."""
    from .head import straw_hat
    L = L or F.light
    # straw_hat sits on a head centre; the brim's middle is 0.52 R above that centre
    cx = x + math.sin(roll) * 0.52 * R
    cy = y + math.cos(roll) * 0.52 * R
    straw_hat(F.c, cx, cy, R, yaw, L, pitch=pitch, roll=roll, a=a, fogd=fog)


def basin(F, x: float, y: float, s: float, L: Light | None = None, col="#C8362E",
          a: float = 1.0) -> None:
    """A red enamel washbasin held at the hip by its rim at (x, y), s across, seen side on."""
    L = L or F.light
    c = F.c
    col = hexc(col)
    P = np.array([[x - s * 0.5, y], [x + s * 0.5, y], [x + s * 0.36, y + s * 0.3],
                  [x - s * 0.36, y + s * 0.3]])
    shaded_path(c, path(P, True, True), col, L, 0.0, -1.0, s * 0.3, x, y + s * 0.15, a)
    fill(c, _rect(x - s * 0.52, y - s * 0.03, x + s * 0.52, y + s * 0.03),
         lit(L, hexc("#F2EEE6"), 0.5), a)
    for k in range(3):
        c.drawCircle(float(x - s * 0.2 + k * s * 0.2), float(y + s * 0.14), float(s * 0.04),
                     _p(lit(L, hexc("#F4E8D8"), 0.3), 0.8 * a))


def woven_bag(F, x: float, y: float, s: float, L: Light | None = None, a: float = 1.0,
              seed: int = 0) -> None:
    """The big striped woven bag of people going to work in the city, held by its handles at
    (x, y), s tall."""
    L = L or F.light
    c = F.c
    w = s * 1.3
    top = y + s * 0.12
    P = np.array([[x - w * 0.5, top], [x + w * 0.5, top], [x + w * 0.54, top + s],
                  [x - w * 0.54, top + s]])
    shaded_path(c, path(P, True, True), hexc("#E8E4DA"), L, 1.0, 0.0, w, x, top + s * 0.5, a)
    c.save()
    c.clipPath(path(P, True, True), skia.ClipOp.kIntersect, True)
    for i, colh in enumerate(("#C8463A", "#3E6EB0", "#C8463A", "#3E6EB0")):
        yy = top + s * (0.15 + i * 0.22)
        fill(c, _rect(x - w, yy, x + w, yy + s * 0.07), lit(L, hexc(colh), 0.1), 0.85 * a)
    c.restore()
    for dx in (-w * 0.18, w * 0.18):
        stroke(c, np.array([[x + dx, top], [x, y - s * 0.02], [x + dx * 0.3, top]]),
               max(1.2, s * 0.04), lit(L, hexc("#C8463A"), 0.0), a, smooth=True)


def suitcase(F, hx: float, hy: float, gy: float, s: float, L: Light | None = None,
             col="#4F6E8E", facing: int = 1, a: float = 1.0, roll: float = 0.0) -> None:
    """A wheeled suitcase pulled behind someone walking `facing`: its handle at (hx, hy), its
    wheels on the ground gy, s tall; it leans from the wheels up to the handle."""
    L = L or F.light
    c = F.c
    col = hexc(col)
    fx = float(facing)
    hl = s * 0.55                                   # the pulled-out handle's length
    d = math.hypot(s * 0.5, 0) + hl
    dy = gy - hy
    ang = math.asin(max(-0.98, min(0.98, dy / (s + hl))))
    ux, uy = -fx * math.cos(ang), math.sin(ang)     # from the handle down to the wheels
    wx, wy = hx + ux * (s + hl), gy
    del d
    # the case: a rounded box along that line, its back at the wheels
    ax, ay = wx - ux * s * 0.05, wy - s * 0.06
    bx, by = wx - ux * s, wy - uy * s
    nx, ny = -uy, ux
    wd = s * 0.62
    P = np.array([[ax + nx * wd * 0.5, ay + ny * wd * 0.5], [bx + nx * wd * 0.5, by + ny * wd * 0.5],
                  [bx - nx * wd * 0.1, by - ny * wd * 0.1], [ax - nx * wd * 0.1, ay - ny * wd * 0.1]])
    shaded_path(c, path(P, True, True), col, L, nx, ny, wd * 0.6, (ax + bx) / 2, (ay + by) / 2, a)
    stroke(c, np.array([[bx, by], [hx, hy]]), max(1.0, s * 0.035), lit(L, hexc("#7A7E84"), 0.4), a)
    stroke(c, np.array([[hx - fx * s * 0.04, hy], [hx + fx * s * 0.04, hy]]), max(1.4, s * 0.06),
           lit(L, hexc("#3A3C40"), 0.2), a)
    for k in (0.0, 0.42):
        cx, cy = ax + nx * wd * k, gy - s * 0.05
        c.drawCircle(float(cx), float(cy), float(s * 0.05), _p(lit(L, hexc("#2A2A2E"), 0.0), a))


def umbrella(F, x: float, y: float, R: float, L: Light | None = None, col="#C9564A",
             shaft: float | None = None, tilt: float = 0.0, a: float = 1.0) -> None:
    """An open umbrella held at (x, y): the shaft goes up `shaft` (default R), the canopy R wide."""
    L = L or F.light
    c = F.c
    col = hexc(col)
    sh = shaft if shaft is not None else R
    tx, ty = x + math.sin(tilt) * sh, y - math.cos(tilt) * sh
    stroke(c, np.array([[x, y], [tx, ty]]), max(1.0, R * 0.03), lit(L, hexc("#3A3434"), 0.0), a)
    ca, sa = math.cos(tilt), math.sin(tilt)
    pts = []
    for u in np.linspace(0, math.pi, 25):
        px, py = -math.cos(u) * R, -math.sin(u) * R * 0.42
        pts.append((tx + px * ca - py * sa, ty + px * sa + py * ca))
    for k in range(7, -1, -1):
        u = k / 7
        px = -R + 2 * R * u
        py = 0.06 * R * math.sin(u * 7 * math.pi) ** 2
        pts.append((tx + px * ca - py * sa, ty + px * sa + py * ca))
    P = np.asarray(pts)
    shaded_path(c, path(P, True, False), col, L, -sa, -ca, R * 0.42, tx, ty - R * 0.2, a)


def phone(F, x: float, y: float, s: float, L: Light | None = None, glow_k: float = 0.0,
          ang: float = 0.0, a: float = 1.0, col=(0.75, 0.86, 1.0)) -> None:
    """A phone held at (x, y), s tall; glow_k lights its screen (and the face over it)."""
    L = L or F.light
    c = F.c
    c.save()
    c.translate(float(x), float(y))
    c.rotate(math.degrees(ang))
    c.drawRRect(skia.RRect.MakeRectXY(_rect(-s * 0.26, -s * 0.5, s * 0.26, s * 0.5), s * 0.08,
                                      s * 0.08), _p(lit(L, hexc("#2A2C32"), 0.2), a))
    if glow_k > 0:
        c.drawRect(_rect(-s * 0.21, -s * 0.43, s * 0.21, s * 0.43), _p(col, glow_k * a))
    c.restore()
    if glow_k > 0:
        glow(c, x, y, s * 3.2, col, 0.28 * glow_k * a, SCREEN, 1.6)


def kite(F, x: float, y: float, ax: float, ay: float, s: float, t: float,
         L: Light | None = None, a: float = 1.0, sag: float = 0.12, seed: int = 0) -> None:
    """A red and yellow diamond kite at (x, y) on a string down to (ax, ay), its tail fluttering;
    s its height."""
    L = L or F.light
    c = F.c
    # the string: a soft sag between hand and kite
    n = 24
    u = np.linspace(0, 1, n)
    dx, dy = x - ax, y - ay
    d = math.hypot(dx, dy)
    sx = ax + dx * u
    sy = ay + dy * u + np.sin(u * math.pi) * d * sag
    stroke(c, np.stack([sx, sy], 1), max(0.6, s * 0.012), lit(L, hexc("#F2EEE4"), 0.4), 0.8 * a)
    rot = 0.25 + 0.1 * math.sin(t * 1.7 + seed)
    cr, sr = math.cos(rot), math.sin(rot)

    def R(px, py):
        return (x + px * cr - py * sr, y + px * sr + py * cr)
    top, left, bot, right = R(0, -s * 0.55), R(-s * 0.36, -s * 0.08), R(0, s * 0.45), R(s * 0.36, -s * 0.08)
    ctr = R(0, -s * 0.08)
    for tri, col in (((top, left, ctr), "#D9463A"), ((top, right, ctr), "#F2C14E"),
                     ((bot, left, ctr), "#F2C14E"), ((bot, right, ctr), "#D9463A")):
        fill(c, np.array(tri), lit(L, hexc(col), 0.5), a)
    stroke(c, np.array([top, bot]), max(0.6, s * 0.02), lit(L, hexc("#7A5A40"), 0.2), a)
    stroke(c, np.array([left, right]), max(0.6, s * 0.02), lit(L, hexc("#7A5A40"), 0.2), a)
    # the tail
    pts = [bot]
    for k in range(1, 9):
        px = math.sin(t * 6.0 - k * 0.9 + seed) * s * 0.12 * k ** 0.5
        pts.append(R(px, s * 0.45 + k * s * 0.18))
    stroke(c, spline(np.array(pts), 30), max(0.8, s * 0.02), lit(L, hexc("#F2EEE4"), 0.4), a)
    for k in (2, 4, 6, 8):
        bx, by = pts[k]
        fill(c, np.array([[bx - s * 0.06, by - s * 0.03], [bx, by], [bx - s * 0.06, by + s * 0.03]]),
             lit(L, hexc("#D9463A"), 0.4), a)
        fill(c, np.array([[bx + s * 0.06, by - s * 0.03], [bx, by], [bx + s * 0.06, by + s * 0.03]]),
             lit(L, hexc("#D9463A"), 0.4), a)


def sparkler(F, x: float, y: float, s: float, t: float, ang: float = -1.2, a: float = 1.0,
             seed: int = 0) -> tuple:
    """A sparkler held at (x, y): a wire s long at angle ang (radians, 0 right, y down) and a
    fizzing ball of sparks at its tip. Returns the tip."""
    c = F.c
    tx, ty = x + math.cos(ang) * s, y + math.sin(ang) * s
    stroke(c, np.array([[x, y], [tx, ty]]), max(0.8, s * 0.02), hexc("#6A6A70"), a)
    gold = hexc("#FFD58A")
    glow(c, tx, ty, s * 1.6, hexc("#FFB15A"), 0.45 * a, SCREEN, 1.6)
    glow(c, tx, ty, s * 0.4, (1.0, 0.97, 0.9), 0.9 * a, SCREEN, 1.4)
    p = _p(gold, 0.9 * a)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(max(0.7, s * 0.012))
    p.setBlendMode(ADD)
    k0 = int(t * 30.0)
    for k in range(18):
        a0 = TAU * rnd(seed + k0, k)
        ln = s * (0.15 + 0.45 * rnd(seed + k0, k + 40))
        x1, y1 = tx + math.cos(a0) * ln, ty + math.sin(a0) * ln
        c.drawLine(float(tx), float(ty), float(x1), float(y1), p)
        # a fork at the end of some
        if rnd(seed + k0, k + 80) < 0.4:
            b = a0 + 0.6
            c.drawLine(float(x1), float(y1), float(x1 + math.cos(b) * ln * 0.3),
                       float(y1 + math.sin(b) * ln * 0.3), p)
    return tx, ty


def light_trail(F, pts, w: float, col=(1.0, 0.86, 0.55), a: float = 1.0) -> None:
    """A trail of light through points (oldest first): it fades and thins toward the oldest."""
    c = F.c
    n = len(pts)
    for i in range(1, n):
        u = i / (n - 1)
        p = _p(col, a * u ** 1.5)
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(max(0.5, w * (0.3 + 0.7 * u)))
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setBlendMode(ADD)
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        c.drawLine(float(x0), float(y0), float(x1), float(y1), p)
    if n:
        x, y = pts[-1]
        glow(c, x, y, w * 6, col, 0.3 * a, SCREEN, 1.6)


def paper(F, x: float, y: float, s: float, L: Light | None = None, rot: float = 0.0,
          flip: float = 1.0, a: float = 1.0, seed: int = 0) -> None:
    """A sheet of paper at (x, y), s tall, turned rot and foreshortened by flip (-1 .. 1: its
    face turning over), with abstract ruled marks (never letters)."""
    L = L or F.light
    c = F.c
    w = s * 0.72 * max(0.08, abs(flip))
    cr, sr = math.cos(rot), math.sin(rot)
    P = np.array([[x + px * cr - py * sr, y + px * sr + py * cr]
                  for px, py in ((-w / 2, -s / 2), (w / 2, -s / 2), (w / 2, s / 2), (-w / 2, s / 2))])
    k = 0.5 + 0.4 * flip
    fill(c, P, lit(L, hexc("#F7F4EC"), k), a)
    if abs(flip) > 0.3 and flip > 0:
        mk = lit(L, hexc("#A8B0BC"), k - 0.2)
        for j in range(5):
            py = -s * 0.32 + j * s * 0.14
            ln = w * (0.5 + 0.3 * rnd(seed, j))
            q = np.array([[x + (-w * 0.35) * cr - py * sr, y + (-w * 0.35) * sr + py * cr],
                          [x + (-w * 0.35 + ln) * cr - py * sr, y + (-w * 0.35 + ln) * sr + py * cr]])
            stroke(c, q, max(0.5, s * 0.025), mk, 0.6 * a)


def snack_bag(F, x: float, y: float, s: float, L: Light | None = None, a: float = 1.0) -> None:
    """A crinkly bag of snacks held at its top corner (x, y), s tall."""
    L = L or F.light
    c = F.c
    P = np.array([[x, y], [x + s * 0.7, y + s * 0.05], [x + s * 0.68, y + s], [x - s * 0.04, y + s * 0.95]])
    shaded_path(c, path(P, True, True), hexc("#E8A33C"), L, 1.0, 0.0, s * 0.7, x + s * 0.33, y + s * 0.5, a)
    fill(c, _rect(x + s * 0.12, y + s * 0.35, x + s * 0.55, y + s * 0.62), lit(L, hexc("#D9463A"), 0.3),
         0.9 * a)


def guitar(F, body, neck_end, s: float, L: Light | None = None, a: float = 1.0) -> None:
    """A guitar: its body centred at body (a world point), its neck toward neck_end, s long."""
    L = L or F.light
    c = F.c
    bx, by = body
    nx, ny = neck_end
    tube(c, np.array([[bx, by], [nx, ny]]), s * 0.06, s * 0.05, hexc("#6E4A30"), L, a)
    d = math.atan2(ny - by, nx - bx)
    c.save()
    c.translate(float(bx), float(by))
    c.rotate(math.degrees(d))
    shaded_path(c, path(np.array([[-s * 0.22, -s * 0.16], [s * 0.02, -s * 0.13], [s * 0.1, -s * 0.15],
                                  [s * 0.16, 0.0], [s * 0.1, s * 0.15], [s * 0.02, s * 0.13],
                                  [-s * 0.22, s * 0.16], [-s * 0.3, 0.0]]), True, True),
                hexc("#D09A5A"), L, 0.0, -1.0, s * 0.3, 0.0, 0.0, a)
    c.drawCircle(0.0, 0.0, float(s * 0.045), _p(hexc("#2A1E18"), a))
    c.restore()


def earphones(F, a_pt, b_pt, a: float = 1.0) -> None:
    """The shared earphones' cord from one ear to the other, sagging between them."""
    c = F.c
    (x0, y0), (x1, y1) = a_pt, b_pt
    mid = ((x0 + x1) / 2, max(y0, y1) + abs(x1 - x0) * 0.6)
    stroke(c, spline(np.array([a_pt, mid, b_pt]), 16), 1.2, (0.95, 0.95, 0.93), 0.85 * a)
