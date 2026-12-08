"""bc.kit.vehicle: the things that take people away, side on: the village bus and the minibus,
the green train, the metro, cars. A body is a sprite painted once per light (its anchor the
middle of its foot, the ground under its wheels); the wheels are drawn live and turn by the
distance travelled, so nothing slides.

    bus(F, x, ground_y, 420.0, L, dist=d, facing=1)
    train(F, x_front, rail_y, 3, 1400.0, L, dist=d)
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .build import LIT_COOL, LIT_WARM, _rect, _soft_rect, grain
from .core import hexc, mix, rnd, shade, sk
from .light import Light, atmo, lit
from .paint import SCREEN, fill, glow, lin

__all__ = ["bus", "train", "metro", "car", "wheel", "car_lights"]

_SD = hexc("#1A1C26")


def _rr(l, t, r, b, rad):
    return skia.RRect.MakeRectXY(_rect(l, t, r, b), rad, rad)


def _p(col, a=1.0, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=sk(col, a))
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def wheel(F, x: float, y: float, r: float, roll: float, L: Light, fog: float = 0.0,
          hub="#B9BEC4") -> None:
    """A wheel touching the ground at y: the tyre, the hub, spokes turned by roll (radians)."""
    c = F.c
    cy = y - r
    c.drawCircle(float(x), float(cy), float(r), _p(atmo(L, lit(L, hexc("#2A2A2E"), 0.0), fog)))
    c.drawCircle(float(x), float(cy), float(r * 0.62), _p(atmo(L, lit(L, hexc(hub), 0.2), fog)))
    c.drawCircle(float(x), float(cy), float(r * 0.45), _p(atmo(L, lit(L, shade(hexc(hub), -0.2), -0.2), fog)))
    p = _p(atmo(L, lit(L, hexc(hub), 0.5), fog))
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(max(1.0, r * 0.08))
    for k in range(5):
        a = roll + k * 2 * math.pi / 5
        c.drawLine(float(x), float(cy), float(x + math.cos(a) * r * 0.55), float(cy + math.sin(a) * r * 0.55), p)
    c.drawCircle(float(x), float(cy), float(r * 0.12), _p(atmo(L, lit(L, hexc("#3A3A3E"), 0.0), fog)))
    # the light's sheen along the tyre's lit edge
    sh = skia.GradientShader.MakeLinear([skia.Point(x - r, cy - r), skia.Point(x + r, cy + r)],
                                        [sk((1, 1, 1), 0.12 if L.side < 0 else 0.0),
                                         sk((1, 1, 1), 0.0), sk((1, 1, 1), 0.12 if L.side > 0 else 0.0)])
    c.drawCircle(float(x), float(cy), float(r), skia.Paint(AntiAlias=True, Shader=sh, BlendMode=SCREEN))


def _windows_row(c, l, r, t, b, n, L, fog, gap=0.12, lit_k=0.0, lit_col=LIT_WARM, seed=0,
                 people: float = 0.0, rad: float = 4.0):
    """A row of n windows between l and r, t to b: glass reflecting the sky by day, the inside's
    light by night; people: the share of windows with somebody's head and shoulders in them."""
    w = (r - l) / n
    sky_hi = atmo(L, mix(L.sky[1], L.sky[2], 0.3), fog)
    deep = atmo(L, lit(L, hexc("#28303C"), -0.4), fog)
    for i in range(n):
        x0, x1 = l + w * i + w * gap * 0.5, l + w * (i + 1) - w * gap * 0.5
        if lit_k > 0:
            top, bot = mix(deep, mix(lit_col, (1, 1, 1), 0.2), lit_k), mix(deep, lit_col, lit_k * 0.8)
        else:
            top, bot = mix(sky_hi, deep, 0.3), deep
        c.save()
        c.clipRRect(_rr(x0, t, x1, b, rad), skia.ClipOp.kIntersect, True)
        lin(c, _rect(x0, t, x1, b), (0, t), (0, b), [top, bot], [0.0, 1.0])
        if rnd(seed, i + 300) < people:
            hc = atmo(L, mix(deep, hexc("#1E2028"), 0.5), fog)
            hx = x0 + (x1 - x0) * (0.3 + 0.4 * rnd(seed, i + 310))
            hr = (b - t) * 0.17
            c.drawCircle(float(hx), float(b - (b - t) * 0.42), float(hr), _p(hc, 0.75))
            c.drawRRect(_rr(hx - hr * 1.6, b - (b - t) * 0.3, hx + hr * 1.6, b + hr, hr), _p(hc, 0.75))
        P = np.array([[x0 + (x1 - x0) * 0.2, t], [x0 + (x1 - x0) * 0.45, t], [x0 + (x1 - x0) * 0.05, b],
                      [x0 - (x1 - x0) * 0.2, b]])
        fill(c, P, mix(sky_hi, (1, 1, 1), 0.5), 0.12 * (1 - L.night * 0.7))
        c.restore()


# ---------------------------------------------------------------------------------------------
def _bus_body(F, w, L, col, stripe, mini, lights, fog, seed, dusty):
    h = w * (0.42 if mini else 0.36)
    col, stripe = hexc(col), hexc(stripe)

    def paint(c):
        l, r, t, b = -w * 0.5, w * 0.5, -h - w * 0.03, -w * 0.03
        hi, lo = atmo(L, lit(L, col, 0.55), fog), atmo(L, lit(L, col, -0.35), fog)
        c.save()
        c.clipRRect(_rr(l, t, r, b, w * 0.05), skia.ClipOp.kIntersect, True)
        lin(c, _rect(l, t, r, b), (0, t), (0, b), [hi, mix(hi, lo, 0.4), lo], [0.0, 0.5, 1.0])
        fill(c, _rect(l, t + h * 0.62, r, t + h * 0.72), atmo(L, lit(L, stripe, 0.3), fog))
        fill(c, _rect(l, t + h * 0.76, r, t + h * 0.8), atmo(L, lit(L, stripe, 0.1), fog), 0.8)
        # windows; the windscreen at the front (right)
        lk = lights * L.night
        _windows_row(c, l + w * 0.06, r - w * 0.2, t + h * 0.14, t + h * 0.55, 5 if mini else 7, L, fog,
                     lit_k=lk, seed=seed, people=0.5)
        ws = np.array([[r - w * 0.17, t + h * 0.14], [r - w * 0.035, t + h * 0.18], [r - w * 0.005, t + h * 0.55],
                       [r - w * 0.17, t + h * 0.55]])
        lin(c, ws, (0, t), (0, t + h * 0.55), [atmo(L, mix(L.sky[1], (1, 1, 1), 0.2), fog),
                                               atmo(L, lit(L, hexc("#2C3440"), -0.3), fog)], [0.0, 1.0])
        # the door
        dl = r - w * 0.165
        fill(c, _rect(dl, t + h * 0.6, dl + w * 0.11, b - h * 0.04), atmo(L, lit(L, hexc("#2C3440"), -0.3), fog),
             0.8)
        if dusty:
            sh = skia.GradientShader.MakeLinear([skia.Point(0, b), skia.Point(0, b - h * 0.45)],
                                                [sk(hexc("#9A8064"), 0.55), sk(hexc("#9A8064"), 0.0)])
            c.drawRect(_rect(l, t, r, b), skia.Paint(AntiAlias=True, Shader=sh))
        # wheel arches, inside the body only: the wheels sit in them
        for ax in (-w * 0.3, w * 0.3):
            c.drawCircle(float(ax), float(b + w * 0.012), float(w * 0.08),
                         _p(atmo(L, lit(L, hexc("#2A2A30"), -0.2), fog)))
        grain(c, _rect(l, t, r, b), 0.2, 0.5, seed)
        c.restore()
        # lamps
        fill(c, _rect(r - w * 0.02, b - h * 0.2, r + 1, b - h * 0.1), atmo(L, hexc("#FFF4D6"), fog))
        fill(c, _rect(l - 1, b - h * 0.2, l + w * 0.015, b - h * 0.1), atmo(L, hexc("#D9463A"), fog))
        # the roof rack (the village bus carries bags)
        if not mini:
            fill(c, _rect(l + w * 0.1, t - h * 0.05, r - w * 0.25, t), atmo(L, lit(L, hexc("#55585E"), 0.2), fog))

    return F.sprite(("bus", round(w), L, col, stripe, mini, round(lights, 2), round(fog, 3), seed, dusty),
                    w + 60, h + w * 0.2 + 40, paint, ox=w * 0.5 + 30, oy=h + w * 0.13 + 20)


def bus(F, x: float, y: float, w: float, L: Light | None = None, dist: float = 0.0, facing: int = 1,
        col="#E9E2D0", stripe="#3F78B8", mini: bool = False, lights: float = 1.0, fog: float = 0.0,
        seed: int = 0, dusty: bool = False, bob: float = 0.0, a: float = 1.0) -> None:
    """A bus standing on ground y, its middle at x, w long, facing +1 right or -1 left."""
    L = L or F.light
    spr = _bus_body(F, w, L, col, stripe, mini, lights, fog, seed, dusty)
    r = w * 0.062
    roll = dist / r * facing
    F.blit(spr, x, y - r * 0.55 + bob, a, sx=float(facing))
    for ax in (-w * 0.3, w * 0.3):
        wheel(F, x + ax, y, r, roll, L, fog)
    if L.night > 0.2 and lights > 0:
        glow(F.c, x + facing * w * 0.52, y - w * 0.06, w * 0.25, hexc("#FFF0CC"), 0.4 * L.night * a, SCREEN,
             1.6, sy=0.4)
    _soft_rect(F.c, x - w * 0.5, y - 3, x + w * 0.5, y + 4, atmo(L, _SD, fog), 0.3 * a, 4.0)


# ---------------------------------------------------------------------------------------------
def _car_body(F, w, L, col, stripe, kind, lights, fog, seed, people, open_k):
    h = w * (0.2 if kind == "train" else 0.21)
    col, stripe = hexc(col), hexc(stripe)

    def paint(c):
        l, r, t, b = -w * 0.5, w * 0.5, -h - w * 0.035, -w * 0.035
        hi, lo = atmo(L, lit(L, col, 0.5), fog), atmo(L, lit(L, col, -0.35), fog)
        c.save()
        c.clipRRect(_rr(l, t, r, b, h * 0.12), skia.ClipOp.kIntersect, True)
        lin(c, _rect(l, t, r, b), (0, t), (0, b), [hi, mix(hi, lo, 0.35), lo], [0.0, 0.45, 1.0])
        # the roof's curve
        rf = atmo(L, lit(L, hexc("#8C9094") if kind == "train" else hexc("#C4CACF"), 0.45), fog)
        fill(c, _rect(l, t, r, t + h * 0.1), rf)
        lk = lights * max(L.night, 0.35 if kind == "metro" else 0.0)
        lc = LIT_WARM if kind == "train" else LIT_COOL
        if kind == "train":
            fill(c, _rect(l, t + h * 0.72, r, t + h * 0.8), atmo(L, lit(L, stripe, 0.4), fog))
            fill(c, _rect(l, t + h * 0.12, r, t + h * 0.17), atmo(L, lit(L, stripe, 0.3), fog), 0.9)
            _windows_row(c, l + w * 0.09, r - w * 0.09, t + h * 0.26, t + h * 0.62, 13, L, fog, gap=0.28,
                         lit_k=lk, lit_col=lc, seed=seed, people=people, rad=h * 0.04)
            for dx in (l + w * 0.025, r - w * 0.065):
                fill(c, _rect(dx, t + h * 0.2, dx + w * 0.04, b - h * 0.05),
                     atmo(L, lit(L, shade(col, -0.08), -0.1), fog))
                fill(c, _rect(dx + w * 0.008, t + h * 0.26, dx + w * 0.032, t + h * 0.5),
                     atmo(L, lit(L, hexc("#2C3440"), -0.3), fog))
        else:
            fill(c, _rect(l, t + h * 0.68, r, t + h * 0.76), atmo(L, lit(L, stripe, 0.4), fog))
            # big windows and two pairs of doors
            for k, (wl, wr) in enumerate(((0.06, 0.2), (0.32, 0.68), (0.8, 0.94))):
                _windows_row(c, l + w * wl, l + w * wr, t + h * 0.2, t + h * 0.6, 1 if k != 1 else 3, L, fog,
                             gap=0.06, lit_k=lk, lit_col=lc, seed=seed + k, people=people, rad=h * 0.05)
            for dc in (0.26, 0.74):
                dx = l + w * dc
                dw = w * 0.05
                inside = atmo(L, mix(hexc("#2C3440"), lc, 0.5 + 0.4 * lk), fog)
                fill(c, _rect(dx - dw, t + h * 0.16, dx + dw, b - h * 0.02), inside)
                for sgn in (-1.0, 1.0):
                    o = open_k * dw * 0.95
                    x0 = dx + sgn * o if sgn > 0 else dx - dw - o
                    leaf = _rect(x0, t + h * 0.16, x0 + dw, b - h * 0.02)
                    c.save()
                    c.clipRect(_rect(dx - dw, t, dx + dw, b), skia.ClipOp.kIntersect, True)
                    fill(c, leaf, atmo(L, lit(L, shade(col, -0.05), 0.1), fog))
                    gx0 = leaf.left() + dw * 0.18
                    lin(c, _rect(gx0, t + h * 0.22, gx0 + dw * 0.64, t + h * 0.58), (0, t), (0, t + h * 0.6),
                        [atmo(L, mix(lc, (1, 1, 1), 0.2), fog), atmo(L, mix(hexc("#2C3440"), lc, 0.4), fog)],
                        [0.0, 1.0], a=0.9)
                    c.restore()
        grain(c, _rect(l, t, r, b), 0.16, 0.6, seed)
        c.restore()
        # bogies
        for bx in (-w * 0.33, w * 0.33):
            fill(c, _rect(bx - w * 0.07, b - 2, bx + w * 0.07, b + h * 0.12), atmo(L, lit(L, hexc("#2E3034"), 0.0), fog))
        fill(c, _rect(l + w * 0.02, b, r - w * 0.02, b + h * 0.05), atmo(L, lit(L, hexc("#3A3C40"), -0.2), fog))

    return F.sprite(("car", kind, round(w), L, col, stripe, round(lights, 2), round(fog, 3), seed,
                     round(people, 2), round(open_k, 2)),
                    w + 40, h + w * 0.12 + 40, paint, ox=w * 0.5 + 20, oy=h + w * 0.05 + 20)


def train(F, x: float, y: float, n: int, w: float, L: Light | None = None, dist: float = 0.0,
          col="#2F5F48", stripe="#E2C35A", lights: float = 1.0, fog: float = 0.0, seed: int = 0,
          people: float = 0.6, a: float = 1.0, gap: float = 0.012, skip=()) -> list:
    """The green train: n cars w long, the front of the first at x, running right on rails at y.
    Returns each car's middle x (for drawing someone in a window). skip: cars not drawn."""
    L = L or F.light
    mids = []
    for i in range(n):
        cx = x - w * 0.5 - i * w * (1 + gap)
        mids.append(cx)
        if i in skip:
            continue
        spr = _car_body(F, w, L, col, stripe, "train", lights, fog, seed + i, people, 0.0)
        r = w * 0.022
        for bx in (-w * 0.33, w * 0.33):
            for dx in (-w * 0.035, w * 0.035):
                wheel(F, cx + bx + dx, y, r, dist / r, L, fog, hub="#5A5E64")
        F.blit(spr, cx, y - r * 1.4, a)
    return mids


def metro(F, x: float, y: float, n: int, w: float, L: Light | None = None, dist: float = 0.0,
          col="#DDE1E4", stripe="#3E78C0", lights: float = 1.0, fog: float = 0.0, seed: int = 0,
          people: float = 0.7, open_k: float = 0.0, a: float = 1.0, skip=()) -> list:
    """A metro train: n cars w long, the front of the first at x (running right), floor at y."""
    L = L or F.light
    mids = []
    for i in range(n):
        cx = x - w * 0.5 - i * w * 1.01
        mids.append(cx)
        if i in skip:
            continue
        spr = _car_body(F, w, L, col, stripe, "metro", lights, fog, seed + i, people, open_k)
        F.blit(spr, cx, y, a)
    return mids


def car(F, x: float, y: float, w: float, L: Light | None = None, col="#B8463A", facing: int = 1,
        dist: float = 0.0, fog: float = 0.0, lights: float = 1.0, a: float = 1.0) -> None:
    """A small car side on, its middle at x, on ground y."""
    L = L or F.light
    col = hexc(col)
    h = w * 0.3

    def paint(c):
        hi, lo = atmo(L, lit(L, col, 0.55), fog), atmo(L, lit(L, col, -0.35), fog)
        body = np.array([[-w * 0.5, -h * 0.2], [-w * 0.48, -h * 0.55], [-w * 0.3, -h * 0.62],
                         [-w * 0.18, -h], [w * 0.2, -h], [w * 0.32, -h * 0.62], [w * 0.48, -h * 0.55],
                         [w * 0.5, -h * 0.2], [w * 0.46, 0.0], [-w * 0.46, 0.0]])
        lin(c, body, (0, -h), (0, 0), [hi, lo], [0.0, 1.0], smooth=True)
        gl = np.array([[-w * 0.24, -h * 0.62], [-w * 0.15, -h * 0.92], [w * 0.18, -h * 0.92],
                       [w * 0.28, -h * 0.62]])
        lin(c, gl, (0, -h), (0, -h * 0.6), [atmo(L, mix(L.sky[1], (1, 1, 1), 0.2), fog),
                                            atmo(L, lit(L, hexc("#2C3440"), -0.3), fog)], [0.0, 1.0])
        fill(c, _rect(-w * 0.02, -h * 0.92, w * 0.02, -h * 0.62), hi)
        fill(c, _rect(w * 0.46, -h * 0.45, w * 0.5, -h * 0.32), atmo(L, hexc("#FFF4D6"), fog))
        fill(c, _rect(-w * 0.5, -h * 0.45, -w * 0.47, -h * 0.32), atmo(L, hexc("#D9463A"), fog))

    spr = F.sprite(("car", round(w), L, col, round(fog, 3)), w + 30, h + 30, paint, ox=w * 0.5 + 15,
                   oy=h + 15)
    r = w * 0.1
    for ax in (-w * 0.3, w * 0.3):
        wheel(F, x + ax, y, r, dist / r * facing, L, fog)
    F.blit(spr, x, y - r * 0.7, a, sx=float(facing))
    if L.night > 0.2 and lights > 0:
        glow(F.c, x + facing * w * 0.55, y - h * 0.45, w * 0.5, hexc("#FFF0CC"), 0.35 * L.night * a, SCREEN,
             1.6, sy=0.35)
        glow(F.c, x - facing * w * 0.52, y - h * 0.45, w * 0.22, hexc("#FF4A3A"), 0.4 * L.night * a, SCREEN, 1.6)


def car_lights(F, x0: float, x1: float, y: float, lanes: int, t: float, speed: float = 260.0,
               seed: int = 0, a: float = 1.0, gap: float = 120.0) -> None:
    """A river of car lights at night: lanes of headlights coming toward the right and tail
    lights going left, soft streaks moving at speed (world units a second)."""
    c = F.c
    for k in range(lanes):
        toward = k % 2 == 0
        col = hexc("#FFF1D0") if toward else hexc("#FF5A40")
        ly = y + k * 14.0
        v = speed * (1.0 + 0.2 * rnd(seed, k)) * (1 if toward else -1)
        span = x1 - x0 + 400.0
        n = int(span / gap)
        for i in range(n):
            base = x0 - 200.0 + (i + rnd(seed + k, i)) * gap
            x = x0 - 200.0 + ((base - x0 + 200.0 + v * t) % span)
            ln = 20.0 + 30.0 * rnd(seed + k, i + 50)
            glow(c, x, ly, ln, col, 0.5 * a, SCREEN, 1.4, sy=0.15)
            c.drawRect(_rect(x - ln * 0.4, ly - 1.2, x + ln * 0.4, ly + 1.2), _p(col, 0.7 * a))
