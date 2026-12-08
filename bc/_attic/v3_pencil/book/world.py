"""bc.book.world: the scenery of the picture book, drawn like the figures (a pencil line over a
watercolour wash on the cream page).

Every function draws into the current layer of the Frame (world units of that layer) and takes a
seed for its hand. Nothing here keeps state: the same arguments give the same strokes.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .canvas import Frame
from .core import (BAND_BOT, BAND_TOP, A, W, blob, clamp, ellipse, hexc, lerp, mix, rnd, rrect_pts, shade, sk,
                   spline, vn)
from .pencil import dot, glow, line, loop, shadow, wash


# ---------------------------------------------------------------------------------------------
# sky and light
# ---------------------------------------------------------------------------------------------
def sky(F: Frame, top=None, bot=None, y0: float = BAND_TOP, y1: float = BAND_BOT, world: bool = False) -> None:
    """The sky's wash, top colour at y0 to horizon colour at y1: screen units over the band, or
    (world) world units of the current layer, so that it moves with a camera that tilts."""
    top = F.mood.sky0 if top is None else top
    bot = F.mood.sky1 if bot is None else bot
    if world:
        D = F.S(A((0, y0), (W, y1)))
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(0, D[0][1]), skia.Point(0, D[1][1])],
            [sk(top), sk(mix(top, bot, 0.55)), sk(bot)], [0.0, 0.55, 1.0]))
        F.c.drawPaint(p)
        return
    with F.screen():
        D = F.S(A((0, y0 - 20), (W, y1 + 20)))
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(0, D[0][1]), skia.Point(0, D[1][1])],
            [sk(top), sk(mix(top, bot, 0.55)), sk(bot)], [0.0, 0.55, 1.0]))
        F.c.drawRect(skia.Rect.MakeLTRB(D[0][0], D[0][1], D[1][0], D[1][1]), p)


def sun(F: Frame, x: float, y: float, r: float, col=None, a: float = 1.0, halo: float = 1.0) -> None:
    col = col or F.mood.light
    if halo > 0:
        glow(F, x, y, r * 6.0, col, 0.55 * a * halo, 1.6)
        glow(F, x, y, r * 2.2, (1.0, 1.0, 0.95), 0.5 * a * halo, 2.0)
    wash(F, ellipse(x, y, r, r, 36), mix(col, (1, 1, 0.94), 0.6), a, seed=91, edge=0.08, grad=0.0, tex=0.3)


def moon(F: Frame, x: float, y: float, r: float, a: float = 1.0) -> None:
    glow(F, x, y, r * 5, (0.95, 0.93, 0.8), 0.25 * a)
    wash(F, ellipse(x, y, r, r, 30), hexc("#F4EED8"), a, seed=77, edge=0.1, grad=0.04, tex=0.4)


def stars(F: Frame, n: int = 60, seed: int = 5, a: float = 1.0, y1: float = 620.0) -> None:
    l, t, r, b = F.view(0)
    for i in range(n):
        x = l + (r - l) * rnd(seed + i, 1)
        y = t + (min(b, y1) - t) * rnd(seed + i, 2) ** 1.4
        tw = 0.6 + 0.4 * math.sin(F.t * (1.5 + rnd(i, 3) * 2) + i)
        dot(F, x, y, 1.2 + 1.6 * rnd(i, 4), (1.0, 0.97, 0.85), a * tw * 0.85)


def clouds(F: Frame, xs, y: float, size: float = 120.0, seed: int = 0, drift: float = 6.0, a: float = 0.95,
           col=None) -> None:
    """Puffy clouds: overlapping lobes on a flat base, lit from above."""
    col = col or mix((1, 1, 1), F.mood.sky1, 0.15)
    for j, x0 in enumerate(xs):
        sd = seed * 31 + j
        s = size * (0.7 + 0.6 * rnd(sd, 1))
        x = x0 + drift * F.t
        yy = y + (rnd(sd, 2) - 0.5) * size * 0.6
        lobes = 3 + int(rnd(sd, 3) * 3)
        P = []
        for k in range(lobes):
            u = (k + 0.5) / lobes
            cx = x + (u - 0.5) * s * 2.2
            r = s * (0.38 + 0.32 * math.sin(math.pi * u)) * (0.8 + 0.4 * rnd(sd, 10 + k))
            P.append((cx, yy - r * 0.5, r))
        xs_ = np.linspace(x - s * 1.4, x + s * 1.4, 60)
        top = []
        for xx in xs_:
            best = yy
            for cx, cy, r in P:
                d = xx - cx
                if abs(d) < r:
                    best = min(best, cy - math.sqrt(r * r - d * d))
            top.append((xx, best))
        top = np.asarray(top)
        top = top[top[:, 1] < yy - 1]
        if len(top) < 4:
            continue
        poly = np.vstack([top, [[top[-1, 0], yy], [top[0, 0], yy]]])
        wash(F, poly, col, a, seed=sd, edge=0.12, grad=0.12, light=(0.0, -1.0), tex=0.5)
        line(F, top, 1.4, mix(F.mood.ink, col, 0.55), a * 0.6, seed=sd, boil=0.3)


# ---------------------------------------------------------------------------------------------
# land
# ---------------------------------------------------------------------------------------------
def hills(F: Frame, y: float, amp: float = 80.0, col=None, seed: int = 0, freq: float = 1 / 500.0,
          a: float = 1.0, line_a: float = 0.55) -> None:
    """A ridge of rounded hills along y, filled down to the bottom of the view."""
    col = F.mood.far if col is None else col
    l, t, r, b = F.view(80)
    xs = np.linspace(l, r, 90)
    ys = y - amp * (0.6 * vn(xs * freq + seed * 13.1, seed) + 0.4 * vn(xs * freq * 2.3 + seed, seed + 1))
    top = np.stack([xs, ys], 1)
    poly = np.vstack([top, [[r, b], [l, b]]])
    wash(F, poly, col, a, seed=seed + 300, edge=0.15, grad=0.06, light=(0, -1), tex=0.7)
    if line_a > 0:
        line(F, top, 1.8, mix(F.mood.ink, col, 0.35), a * line_a, seed=seed + 300, boil=0.4)


def ground(F: Frame, y: float, col=None, a: float = 1.0, edge: bool = True, seed: int = 9) -> None:
    col = F.mood.near if col is None else col
    l, t, r, b = F.view(80)
    wash(F, A((l, y), (r, y), (r, b), (l, b)), col, a, seed=seed, edge=0.0, grad=0.05, light=(0, -1),
         inset=0, tex=0.8)
    if edge:
        line(F, A((l, y), (r, y)), 1.6, mix(F.mood.ink, col, 0.3), 0.55 * a, seed=seed, boil=0.3)


def paddies(F: Frame, y0: float, y1: float, rows: int = 5, col=None, seed: int = 0, gold: float = 0.0,
            a: float = 1.0) -> None:
    """Fields between y0 (far) and y1 (near) in rows, ridges between them, rice strokes on top."""
    col = F.mood.mid if col is None else col
    l, t, r, b = F.view(80)
    edges = [y0 + (y1 - y0) * (i / rows) ** 1.5 for i in range(rows + 1)]
    for i in range(rows):
        ya, yb = edges[i], edges[i + 1]
        c = shade(mix(col, hexc("#E1BE5E"), gold), 0.03 * ((i * 7 + seed) % 3 - 1))
        wash(F, A((l, ya), (r, ya), (r, yb), (l, yb)), c, a, seed=seed + i, edge=0.1, grad=0.04, inset=0,
             tex=0.6)
        xs = np.linspace(l, r, 40)
        ys = yb + 3 * (vn(xs / 90 + i * 5, seed + i) - 0.5)
        k = (yb - y0) / max(1.0, y1 - y0)
        line(F, np.stack([xs, ys], 1), 1.0 + 1.6 * k, mix(F.mood.ink, c, 0.45), a * 0.5, seed=seed + i * 3,
             boil=0.3)
        gap = lerp(70, 26, k)
        hh = lerp(4, 16, k)
        sway = 2.5 * math.sin(F.t * 1.3 + i)
        x0 = math.floor(l / gap) * gap
        cc = mix(shade(c, -0.12), F.mood.ink, 0.15)
        for j in range(int((r - l) / gap) + 2):
            x = x0 + j * gap + gap * 0.5 * rnd(int(x0 / gap) + j * 13 + i, seed)
            yy = ya + (yb - ya) * (0.3 + 0.6 * rnd(int(x0 / gap) + j, i + seed + 3))
            line(F, A((x, yy), (x - 2 + sway, yy - hh)), 1.0 + k, cc, a * 0.45, seed=j * 7 + i, wob=0.3, twice=0)
            line(F, A((x + 3, yy), (x + 6 + sway, yy - hh * 0.8)), 1.0 + k, cc, a * 0.35, seed=j * 9 + i,
                 wob=0.3, twice=0)


def grass(F: Frame, y: float, x0: float, x1: float, h: float = 26.0, gap: float = 14.0, col=None,
          seed: int = 0, a: float = 0.7, wind: float = 1.0) -> None:
    col = col or shade(F.mood.near, -0.15)
    for j in range(int((x1 - x0) / gap)):
        x = x0 + j * gap + gap * rnd(seed + j, 1)
        hh = h * (0.5 + 0.7 * rnd(seed + j, 2))
        sw = wind * (6 * math.sin(F.t * 2.1 + x * 0.01) + 3 * math.sin(F.t * 3.7 + j))
        line(F, A((x, y), (x + sw * 0.4, y - hh * 0.55), (x + sw, y - hh)), 1.4, col, a, seed=seed + j, wob=0.4,
             taper=0.9, twice=0)


def road(F: Frame, y0: float, y1: float, col=None, a: float = 1.0, seed: int = 4, dashes: bool = False) -> None:
    col = col or hexc("#CDBE9F")
    l, t, r, b = F.view(80)
    wash(F, A((l, y0), (r, y0), (r, y1), (l, y1)), col, a, seed=seed, edge=0.12, grad=0.03, inset=0, tex=0.9)
    for yy in (y0, y1):
        xs = np.linspace(l, r, 30)
        line(F, np.stack([xs, yy + 2 * (vn(xs / 70, seed) - 0.5)], 1), 1.3, mix(F.mood.ink, col, 0.4),
             0.5 * a, seed=seed + int(yy), boil=0.3)
    if dashes:
        g = 160
        for j in range(int(l // g), int(r // g) + 1):
            x = j * g
            line(F, A((x, (y0 + y1) / 2), (x + 70, (y0 + y1) / 2)), 3.0, hexc("#F3EFE4"), 0.8 * a, seed=j,
                 twice=0)


# ---------------------------------------------------------------------------------------------
# things
# ---------------------------------------------------------------------------------------------
_TREE = {
    "camphor": ("#6E9A58", "#5A7F48", "#6B4E3E"),
    "ginkgo": ("#EBC048", "#D8A532", "#6B5244"),
    "autumn": ("#D7A64C", "#BE8640", "#6B4E3E"),
    "blossom": ("#F1C7CF", "#E3A9B6", "#6B4E3E"),
    "bare": (None, None, "#6B5A50"),
    "poplar": ("#7FA563", "#678C4F", "#6B5546"),
    "night": ("#3A4A55", "#2E3C47", "#2A2830"),
}


def tree(F: Frame, x: float, y: float, h: float, kind: str = "camphor", seed: int = 0, a: float = 1.0,
         wind: float = 1.0, snow: float = 0.0) -> None:
    """A tree at (x, y), h tall: a leaning trunk, a few branches, a crown of lumpy blobs."""
    c0, c1, ct = _TREE[kind]
    ct = hexc(ct)
    sw = wind * 0.012 * h * math.sin(F.t * 0.9 + seed)
    trunk_h = h * (0.45 if kind != "poplar" else 0.3)
    lean = (rnd(seed, 1) - 0.5) * 0.08 * h
    tw = h * 0.045
    trunk = A((x - tw, y), (x - tw * 0.6 + lean, y - trunk_h), (x + tw * 0.6 + lean, y - trunk_h), (x + tw, y))
    wash(F, trunk, ct, a, seed=seed + 1, edge=0.2, grad=0.1, tex=0.6)
    line(F, A((x - tw, y), (x - tw * 0.6 + lean, y - trunk_h)), 1.6, a=a * 0.8, seed=seed + 2, boil=0.6)
    line(F, A((x + tw, y), (x + tw * 0.6 + lean, y - trunk_h)), 1.6, a=a * 0.8, seed=seed + 3, boil=0.6)
    nb = 4 if kind == "bare" else 3
    for k in range(nb):
        u = 0.35 + 0.6 * k / nb
        side = 1 if k % 2 else -1
        bx, by = x + lean * u, y - trunk_h * u
        ex = bx + side * h * (0.16 + 0.1 * rnd(seed, k + 4))
        ey = by - h * (0.18 + 0.12 * rnd(seed, k + 9))
        line(F, A((bx, by), ((bx + ex) / 2 + side * 6, (by + ey) / 2 + 4), (ex + sw, ey)),
             2.2 if kind == "bare" else 1.6, ct if kind != "bare" else None, a * 0.9, seed=seed + k + 20,
             taper=0.8, boil=0.6)
        if kind == "bare":
            for m in range(2):
                fx = ex + side * h * 0.06 * (m + 1)
                line(F, A((ex + sw, ey), (fx + sw, ey - h * 0.07 * (m + 1))), 1.2, None, a * 0.7,
                     seed=seed + k * 5 + m, taper=0.9, twice=0)
    if c0 is None:
        return
    c0, c1 = hexc(c0), hexc(c1)
    top = (x + lean, y - trunk_h)
    cy = y - trunk_h - h * (0.22 if kind != "poplar" else 0.32)
    R = h * (0.36 if kind != "poplar" else 0.2)
    ry = R * (0.78 if kind != "poplar" else 2.2)
    lobes = ((0.0, 0.0, 1.0), (-0.55, 0.25, 0.62), (0.55, 0.22, 0.66), (-0.2, -0.45, 0.6), (0.3, -0.38, 0.55))
    for k, (ox, oy, s) in enumerate(lobes):
        P = blob(top[0] + ox * R + sw * (1 - oy), cy + oy * ry, R * s, ry * s, seed + k * 3, rough=0.1, n=36)
        col = c1 if oy > 0.1 else c0
        wash(F, P, col, a, seed=seed + k, edge=0.25, grad=0.12, tex=0.8)
        loop(F, P, 1.6, mix(F.mood.ink, col, 0.35), a * 0.55, seed=seed + k, boil=0.7)
        if snow > 0 and oy < 0.1:
            S = blob(top[0] + ox * R, cy + oy * ry - ry * s * 0.55, R * s * 0.8, ry * s * 0.35, seed + k, 0.1)
            wash(F, S, hexc("#FBFBFA"), a * snow, seed=seed + k, edge=0.05)


def house(F: Frame, x: float, y: float, w: float, h: float, wall="#EFE3CF", roof="#6E7380", seed: int = 0,
          a: float = 1.0, door="#8A5A44", windows: int = 2, lit: float = 0.0, lantern: float = 0.0,
          strips: bool = False, chimney: float = -1.0, smoke: float = 0.0) -> dict:
    """A village house, its foot centred at (x, y): whitewashed wall, tiled roof, door, windows."""
    wall, roof = hexc(wall), hexc(roof)
    l, r, t = x - w / 2, x + w / 2, y - h
    body = A((l, y), (l, t), (r, t), (r, y))
    wash(F, body, wall, a, seed=seed, edge=0.2, grad=0.06)
    loop(F, body, 1.8, a=a * 0.85, seed=seed, boil=0.6)
    rh = h * 0.45
    ov = w * 0.08
    if chimney >= 0:
        cx = lerp(x - w * 0.3, x + w * 0.3, chimney)
        ch = A((cx - 12, t - rh * 0.4), (cx - 12, t - rh * 1.15), (cx + 12, t - rh * 1.15), (cx + 12, t - rh * 0.4))
        wash(F, ch, shade(wall, -0.1), a, seed=seed + 5)
        loop(F, ch, 1.5, a=a * 0.8, seed=seed + 5)
        if smoke > 0:
            for k in range(7):
                u = (F.t * 0.18 + k / 7) % 1.0
                sx = cx + 40 * u + 12 * math.sin(F.t * 0.8 + k + u * 5)
                sy = t - rh * 1.2 - 240 * u
                wash(F, blob(sx, sy, 10 + 30 * u, 8 + 22 * u, seed + k, 0.15), hexc("#ECEAE6"),
                     a * smoke * (1 - u) * 0.85, seed=k, edge=0.05, tex=0.3)
    rf = A((l - ov - 6, t + 6), (l - ov, t), (x - w * 0.36, t - rh), (x + w * 0.36, t - rh), (r + ov, t),
           (r + ov + 6, t + 6))
    wash(F, rf, roof, a, seed=seed + 1, edge=0.25, grad=0.1)
    loop(F, rf, 1.8, a=a * 0.85, seed=seed + 1, boil=0.6)
    for k in range(1, 4):
        u = k / 4
        yy = t - rh * u
        line(F, A((lerp(l - ov, x - w * 0.36, u) + 4, yy), (lerp(r + ov, x + w * 0.36, u) - 4, yy)), 1.0,
             a=a * 0.35, seed=seed + 10 + k, twice=0)
    out = {"l": l, "r": r, "t": t, "door": None}
    dw = w * 0.18
    if door:
        dh = h * 0.62
        D = A((x - dw / 2, y), (x - dw / 2, y - dh), (x + dw / 2, y - dh), (x + dw / 2, y))
        wash(F, D, mix(hexc(door), hexc("#FFD38A"), lit * 0.7), a, seed=seed + 2)
        loop(F, D, 1.5, a=a * 0.8, seed=seed + 2)
        out["door"] = (x, y - dh / 2)
        if lit > 0:
            glow(F, x, y - dh / 2, dw * 2.5, hexc("#FFC872"), 0.4 * lit * a)
        if strips:
            for sx in (-1, 1):
                xx = x + sx * dw * 0.75
                wash(F, A((xx - 7, y - dh * 0.15), (xx - 7, y - dh * 0.95), (xx + 7, y - dh * 0.95),
                          (xx + 7, y - dh * 0.15)), hexc("#C8463C"), a, seed=seed + 30 + sx)
            wash(F, A((x - dw * 0.7, y - dh - 4), (x - dw * 0.7, y - dh - 18), (x + dw * 0.7, y - dh - 18),
                      (x + dw * 0.7, y - dh - 4)), hexc("#C8463C"), a, seed=seed + 33)
    for k in range(windows):
        u = (k + 0.5) / windows
        wx = lerp(l + w * 0.14, r - w * 0.14, u)
        if door and abs(wx - x) < w * 0.2:
            wx = x + w * 0.3 * (1 if wx >= x else -1)
        ww, wh = w * 0.13, h * 0.24
        wt = t + h * 0.25
        Wp = A((wx - ww / 2, wt), (wx + ww / 2, wt), (wx + ww / 2, wt + wh), (wx - ww / 2, wt + wh))
        wash(F, Wp, mix(hexc("#8E9AA6"), hexc("#FFD48A"), lit), a, seed=seed + 40 + k, edge=0.1)
        loop(F, Wp, 1.4, a=a * 0.8, seed=seed + 40 + k)
        line(F, A((wx, wt), (wx, wt + wh)), 1.0, a=a * 0.6, seed=seed + 50 + k, twice=0)
        if lit > 0:
            glow(F, wx, wt + wh / 2, ww * 2.2, hexc("#FFCF7A"), 0.35 * lit * a)
    if lantern > 0:
        for sx in (-1, 1):
            lx, ly = x + sx * w * 0.3, t + 18
            sway = 3 * math.sin(F.t * 1.4 + sx)
            line(F, A((lx, t + 2), (lx + sway, ly - 12)), 1.0, a=a * 0.7, seed=seed + 60 + sx, twice=0)
            P = ellipse(lx + sway, ly + 8, 17, 21, 24)
            glow(F, lx + sway, ly + 8, 90, hexc("#FF8A4A"), 0.45 * lantern * a)
            wash(F, P, hexc("#D9473A"), a, seed=seed + 61 + sx, edge=0.25)
            loop(F, P, 1.3, a=a * 0.7, seed=seed + 61 + sx)
    return out


def pole(F: Frame, x: float, y: float, h: float, a: float = 1.0, seed: int = 0, col="#B7B1A6") -> tuple:
    """A concrete utility pole with its cross-arm; returns the wire point."""
    w = h * 0.018
    P = A((x - w, y), (x - w * 0.7, y - h), (x + w * 0.7, y - h), (x + w, y))
    wash(F, P, hexc(col), a, seed=seed, edge=0.2, grad=0.1)
    loop(F, P, 1.5, a=a * 0.8, seed=seed, boil=0.5)
    line(F, A((x - h * 0.09, y - h * 0.93), (x + h * 0.09, y - h * 0.93)), 2.4, a=a * 0.85, seed=seed + 1)
    return (x, y - h * 0.93)


def wires(F: Frame, pts, sag: float = 26.0, a: float = 0.6, seed: int = 0) -> None:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        u = np.linspace(0, 1, 20)
        P = np.stack([lerp(x0, x1, u), lerp(y0, y1, u) + sag * 4 * u * (1 - u)], 1)
        line(F, P, 1.0, a=a, seed=seed + int(x0) % 997, wob=0.3, twice=0)


def box(F: Frame, l, t, r, b, col, a: float = 1.0, seed: int = 0, w: float = 1.6, rad: float = 4.0,
        line_a: float = 0.85, edge: float = 0.2) -> np.ndarray:
    P = rrect_pts(l, t, r, b, rad)
    wash(F, P, hexc(col) if isinstance(col, str) else col, a, seed=seed, edge=edge)
    if line_a > 0:
        loop(F, P, w, a=a * line_a, seed=seed, boil=0.5)
    return P


def bus(F: Frame, x: float, y: float, w: float = 420.0, col="#E6E0D0", stripe="#5C8F7A", a: float = 1.0,
        seed: int = 0, facing: int = 1, lit: float = 0.0, wheel: float = 0.0) -> None:
    """A bus (a minibus when w is small), its wheels on y, nose toward facing."""
    h = w * 0.36
    l, r = x - w / 2, x + w / 2
    shadow(F, x, y, w * 0.5, 10, 0.25 * a)
    box(F, l, y - h, r, y - h * 0.12, col, a, seed)
    box(F, l + 4, y - h * 0.52, r - 4, y - h * 0.4, stripe, a, seed + 1, line_a=0)
    n = max(3, int(w / 70))
    for k in range(n):
        wx = lerp(l + 14, r - 14, (k + 0.3) / n)
        ww = (w - 28) / n * 0.8
        box(F, wx, y - h * 0.9, wx + ww, y - h * 0.58, mix(hexc("#9EB3C0"), hexc("#FFD48A"), lit), a,
            seed + 10 + k, w=1.2, rad=3)
    for wx in (l + w * 0.2, r - w * 0.2):
        wash(F, ellipse(wx, y - h * 0.1, h * 0.17, h * 0.17, 24), hexc("#3E3A3A"), a, seed=seed + 40)
        line(F, A((wx, y - h * 0.1), (wx + h * 0.1 * math.cos(wheel), y - h * 0.1 + h * 0.1 * math.sin(wheel))),
             1.4, hexc("#BDB7AE"), a, seed=seed, twice=0)


def train(F: Frame, x: float, y: float, n: int = 4, car: float = 520.0, col="#4F7D5C", a: float = 1.0,
          seed: int = 0, lit: float = 0.0, windows_cb=None) -> None:
    """The green train: n cars from x leftwards (x is the front of the first car), wheels on y."""
    h = car * 0.27
    for k in range(n):
        r = x - k * (car + 12)
        l = r - car
        box(F, l, y - h, r, y - h * 0.1, col, a, seed + k * 7)
        box(F, l + 4, y - h * 0.34, r - 4, y - h * 0.26, hexc("#E9D9A6"), a, seed + k * 7 + 1, line_a=0)
        m = 6
        for j in range(m):
            wl = lerp(l + 20, r - 20, j / m) + 6
            wr = wl + (car - 40) / m - 14
            wt, wb = y - h * 0.86, y - h * 0.48
            box(F, wl, wt, wr, wb, mix(hexc("#BFD3D8"), hexc("#FFD994"), lit), a, seed + k * 7 + j + 2, w=1.2)
            if windows_cb:
                windows_cb(k * m + j, wl, wt, wr, wb)
        for wx in (l + 50, l + 100, r - 100, r - 50):
            wash(F, ellipse(wx, y - h * 0.06, 16, 16, 18), hexc("#3E3A3A"), a, seed=seed + 3)


def window_lit(F: Frame, l, t, r, b, k: float, seed: int, a: float = 1.0, figure_a: float = 0.0,
               dark="#4A5470", on="#FFE0A0") -> None:
    c = mix(hexc(dark), hexc(on), k)
    D = F.S(A((l, t), (r, b)))
    F.c.drawRect(skia.Rect.MakeLTRB(D[0][0], D[0][1], D[1][0], D[1][1]), skia.Paint(AntiAlias=True, Color=sk(c, a)))
    if figure_a > 0 and k > 0.3:
        cx = (l + r) / 2 + (rnd(seed, 3) - 0.5) * (r - l) * 0.4
        hh = b - t
        fc = hexc("#5A5048")
        fill_ = skia.Paint(AntiAlias=True, Color=sk(fc, a * figure_a))
        Hd = F.S(A((cx, b - hh * 0.58)))[0]
        F.c.drawCircle(Hd[0], Hd[1], F.s(hh * 0.13), fill_)
        F.c.drawPath(F.path(A((cx - hh * 0.22, b), (cx - hh * 0.16, b - hh * 0.4), (cx + hh * 0.16, b - hh * 0.4),
                              (cx + hh * 0.22, b)), True), fill_)


def tower(F: Frame, x: float, y: float, w: float, h: float, col="#9AA3AE", lit: float = 0.0, seed: int = 0,
          a: float = 1.0, cols: int = 0, rows: int = 0, figures: float = 0.0, line_a: float = 0.6) -> None:
    """A city tower with a grid of windows; each window switches on at its own hashed threshold."""
    col = hexc(col)
    l, r, t = x - w / 2, x + w / 2, y - h
    P = A((l, y), (l, t), (r, t), (r, y))
    wash(F, P, col, a, seed=seed, edge=0.2, grad=0.08, tex=0.5)
    if line_a > 0:
        loop(F, P, 1.6, a=a * line_a, seed=seed, boil=0.4)
    cols = cols or max(3, int(w / 34))
    rows = rows or max(4, int(h / 40))
    cw, rh = (w - 16) / cols, (h - 16) / rows
    for i in range(rows):
        for j in range(cols):
            k = clamp((lit - rnd(seed * 977 + i * 31 + j, 7) * 0.7) * 3.0)
            wl, wt = l + 8 + j * cw + cw * 0.18, t + 8 + i * rh + rh * 0.2
            window_lit(F, wl, wt, wl + cw * 0.64, wt + rh * 0.6, k, seed + i * 31 + j, a * 0.95, figures)


def railing(F: Frame, x0: float, x1: float, y: float, h: float = 70.0, gap: float = 34.0, a: float = 1.0,
            seed: int = 0, col=None) -> None:
    col = col or mix(F.mood.ink, F.mood.shade, 0.3)
    line(F, A((x0, y - h), (x1, y - h)), 3.0, col, a, seed=seed, boil=0.4)
    line(F, A((x0, y - h * 0.5), (x1, y - h * 0.5)), 1.6, col, a * 0.8, seed=seed + 1, boil=0.4)
    for j in range(int((x1 - x0) / gap) + 1):
        x = x0 + j * gap
        line(F, A((x, y), (x, y - h)), 1.5, col, a * 0.8, seed=seed + j + 3, twice=0)


def lamp(F: Frame, x: float, y: float, h: float = 330.0, on: float = 1.0, a: float = 1.0, seed: int = 0) -> tuple:
    line(F, A((x, y), (x, y - h), (x + h * 0.12, y - h - 12)), 3.0, a=a, seed=seed, boil=0.4)
    hx_, hy_ = x + h * 0.12, y - h + 4
    if on > 0:
        glow(F, hx_, hy_ + 20, h * 0.9, hexc("#FFD48A"), 0.42 * on * a)
        glow(F, hx_, hy_, 40, hexc("#FFF2C8"), 0.8 * on * a)
    wash(F, ellipse(hx_, hy_, 16, 7, 16), hexc("#FFE6A8") if on else hexc("#777777"), a, seed=seed + 1)
    return hx_, hy_


# ---------------------------------------------------------------------------------------------
# weather and small life
# ---------------------------------------------------------------------------------------------
def rain(F: Frame, a: float = 1.0, n: int = 160, seed: int = 3, speed: float = 1400.0, slant: float = 0.18) -> None:
    with F.screen():
        for i in range(n):
            x = rnd(seed + i, 1) * (W + 200) - 100
            ph = (F.t * speed / 900.0 + rnd(seed + i, 2)) % 1.0
            y = BAND_TOP - 60 + ph * (BAND_BOT - BAND_TOP + 120)
            L = 26 + 20 * rnd(i, 3)
            line(F, A((x, y), (x - slant * L, y + L)), 1.2, hexc("#7F8C99"), a * 0.5, seed=i, wob=0, twice=0,
                 taper=0.8)


def snow(F: Frame, a: float = 1.0, n: int = 120, seed: int = 4) -> None:
    with F.screen():
        for i in range(n):
            ph = (F.t * 0.08 * (0.6 + 0.6 * rnd(i, 1)) + rnd(seed + i, 2)) % 1.0
            x = rnd(seed + i, 3) * W + 30 * math.sin(F.t * 0.7 + i)
            y = BAND_TOP - 20 + ph * (BAND_BOT - BAND_TOP + 40)
            dot(F, x, y, 2.0 + 2.5 * rnd(i, 4), hexc("#FFFFFF"), a * 0.9)


def dragonfly(F: Frame, x: float, y: float, s: float = 1.0, a: float = 1.0, seed: int = 0) -> None:
    flap = 0.5 + 0.5 * math.sin(F.t * 40 + seed)
    line(F, A((x - 18 * s, y), (x + 12 * s, y)), 2.4 * s, hexc("#B8563F"), a, seed=seed, twice=0)
    for sx in (-4, 4):
        for sy in (-1, 1):
            P = ellipse(x + sx * s, y + sy * (6 + 3 * flap) * s, 4 * s, 10 * s, 12, rot=sx * 0.06)
            wash(F, P, hexc("#E9F1F2"), a * 0.6, seed=seed + sx + sy, edge=0, tex=0)


def birds(F: Frame, x: float, y: float, n: int = 3, s: float = 1.0, a: float = 0.8, seed: int = 0) -> None:
    for i in range(n):
        bx = x + (i - n / 2) * 46 * s + 20 * rnd(seed + i, 1)
        by = y + 26 * s * rnd(seed + i, 2)
        f = math.sin(F.t * 6 + i * 1.7)
        w = 14 * s
        line(F, A((bx - w, by - 4 * f * s), (bx, by + 2 * s), (bx + w, by - 4 * f * s)), 1.6 * s, a=a,
             seed=seed + i, twice=0)


def kite(F: Frame, x: float, y: float, s: float = 1.0, ax: float = 0.0, ay: float = 0.0, a: float = 1.0,
         seed: int = 0) -> None:
    """A red and yellow diamond kite at (x, y) on a string to (ax, ay), its tail fluttering."""
    rot = 0.15 * math.sin(F.t * 1.7)
    D = np.array([[0, -40], [28, 0], [0, 52], [-28, 0]], dtype=float) * s
    c, sn = math.cos(rot), math.sin(rot)
    D = D @ np.array([[c, sn], [-sn, c]]) + np.array([x, y])
    u = np.linspace(0, 1, 30)
    tail = np.stack([D[2, 0] - u * 120 * s + 14 * np.sin(u * 9 - F.t * 6) * s, D[2, 1] + u * 90 * s], 1)
    line(F, tail, 1.4, a=a * 0.8, seed=seed + 2, twice=0)
    for k in range(4):
        p = tail[6 + k * 6]
        line(F, A((p[0] - 7 * s, p[1] - 4 * s), (p[0] + 7 * s, p[1] + 4 * s)), 4 * s,
             hexc("#D9473A" if k % 2 else "#EFC04E"), a, seed=seed + k, twice=0)
    wash(F, np.vstack([D[0], D[1], D[2]]), hexc("#D9473A"), a, seed=seed)
    wash(F, np.vstack([D[0], D[3], D[2]]), hexc("#EFC04E"), a, seed=seed + 1)
    loop(F, D, 1.6, a=a * 0.85, seed=seed)
    mid = ((x + ax) / 2, (y + ay) / 2 + 0.12 * abs(ax - x) + 20)
    line(F, spline(np.array([[ax, ay], mid, [x, y + 6 * s]]), 20), 0.9, a=a * 0.6, seed=seed + 5, wob=0.2,
         twice=0)


def papers(F: Frame, t0: float, n: int = 120, a: float = 1.0, seed: int = 7, origin=(960, 700), spread=1300.0,
           up: float = 900.0, size: float = 1.0) -> None:
    """Test papers thrown out of windows, rising and fluttering like a flock (screen units)."""
    tt = F.t - t0
    if tt <= 0:
        return
    with F.screen():
        for i in range(n):
            u = tt - rnd(seed + i, 1) * 3.0
            if u <= 0:
                continue
            ox = origin[0] + (rnd(seed + i, 2) - 0.5) * spread
            oy = origin[1] + (rnd(seed + i, 3) - 0.5) * 200
            vx = (rnd(seed + i, 4) - 0.5) * 260
            x = ox + vx * u + 40 * math.sin(u * 2.3 + i)
            y = oy - up * (1 - math.exp(-u * 0.45)) * (0.6 + 0.6 * rnd(seed + i, 5))
            ang = u * (1.5 + 2 * rnd(i, 6)) + i
            s = (22 + 18 * rnd(i, 7)) * size
            fl = 0.25 + 0.75 * abs(math.cos(ang))
            P = np.array([[-s, -s * 0.7 * fl], [s, -s * 0.7 * fl], [s, s * 0.7 * fl], [-s, s * 0.7 * fl]])
            c, sn = math.cos(ang * 0.4), math.sin(ang * 0.4)
            P = P @ np.array([[c, sn], [-sn, c]]) + np.array([x, y])
            wash(F, P, hexc("#FBF8F0"), a, seed=i, edge=0.1, tex=0)
            loop(F, P, 1.0, a=a * 0.5, seed=i, twice=0)


def firework(F: Frame, x: float, y: float, t0: float, col, r: float = 220.0, n: int = 28, a: float = 1.0,
             seed: int = 0) -> None:
    """A firework bloom born at t0: a ring of sparks flying out, falling and fading."""
    u = F.t - t0
    if u < 0 or u > 2.6:
        return
    col = hexc(col) if isinstance(col, str) else col
    k = 1 - math.exp(-u * 3.2)
    fade = clamp(1 - u / 2.6) ** 1.3
    glow(F, x, y, r * 1.6, col, 0.35 * fade * a * math.exp(-u * 1.5), add=True)
    for i in range(n):
        ang = i / n * math.tau + rnd(seed, i) * 0.2
        rr = r * k * (0.85 + 0.3 * rnd(seed + i, 3))
        px, py = x + math.cos(ang) * rr, y + math.sin(ang) * rr + 40 * u * u
        qx, qy = x + math.cos(ang) * rr * 0.75, y + math.sin(ang) * rr * 0.75 + 34 * u * u
        line(F, A((qx, qy), (px, py)), 2.4, mix(col, (1, 1, 1), 0.3), a * fade, seed=seed + i, wob=0.2, twice=0,
             taper=0.9)
        dot(F, px, py, 2.6, mix(col, (1, 1, 0.9), 0.5), a * fade)


# ---------------------------------------------------------------------------------------------
# the picture's own marks
# ---------------------------------------------------------------------------------------------
def focus_lines(F: Frame, cx: float, cy: float, r0: float, r1: float = 1300.0, n: int = 70, seed: int = 0,
                a: float = 0.55, col=None) -> None:
    """Pencil strokes rushing in toward (cx, cy) from beyond r1 and stopping short of r0 (screen
    units): the manga way of holding a look. They are redrawn on twos."""
    col = col or F.mood.ink
    with F.screen():
        for i in range(n):
            g = (i + 0.6 * rnd(seed * 7 + i + F.k * 13, 1)) / n * math.tau
            ra = r0 * (1.0 + 0.5 * rnd(seed + i + F.k * 31, 2))
            ca, sa = math.cos(g), math.sin(g)
            P = np.array([[cx + ca * r1, cy + sa * r1], [cx + ca * ra, cy + sa * ra]])
            line(F, P, 2.2 + 2.5 * rnd(i, 3), col, a * (0.5 + 0.5 * rnd(i + F.k, 4)), seed=seed + i, wob=0.2,
                 taper=0.05, twice=0)


def speed_lines(F: Frame, dirx: float = -1.0, n: int = 26, y0: float = BAND_TOP + 30, y1: float = BAND_BOT - 30,
                a: float = 0.4, seed: int = 0, col=None, length: float = 420.0) -> None:
    """Horizontal strokes streaking past (screen units), dirx the way the world rushes."""
    col = col or mix(F.mood.ink, (1.0, 1.0, 1.0), 0.25)
    with F.screen():
        for i in range(n):
            ph = (F.t * (1.4 + 0.8 * rnd(seed + i, 1)) + rnd(seed + i, 2)) % 1.0
            x = (W + length) * (ph if dirx > 0 else 1.0 - ph) - length * 0.5
            y = y0 + (y1 - y0) * rnd(seed + i, 3)
            L = length * (0.4 + 0.6 * rnd(seed + i, 4))
            line(F, np.array([[x - L / 2, y], [x + L / 2, y]]), 1.6 + 1.8 * rnd(i, 5), col,
                 a * (0.4 + 0.6 * rnd(i, 6)), seed=seed + i, wob=0.1, taper=0.1, twice=0)


def mist(F: Frame, y: float, hgt: float, col=None, a: float = 0.55, seed: int = 0, drift: float = 8.0) -> None:
    """Low mist lying over the land at world y of the current layer: long soft blobs, drifting."""
    col = col or mix(F.mood.sky1, (1.0, 1.0, 1.0), 0.4)
    l, t, r, b = F.view(200)
    span = r - l
    for i in range(9):
        x = l + ((rnd(seed + i, 1) * span + drift * F.t) % (span + 600)) - 300
        yy = y + (rnd(seed + i, 2) - 0.5) * hgt
        P = blob(x, yy, 260 + 200 * rnd(seed + i, 3), hgt * (0.35 + 0.3 * rnd(seed + i, 4)), seed + i, 0.12)
        wash(F, P, col, a * (0.5 + 0.5 * rnd(seed + i, 5)), seed=seed + i, edge=0.0, grad=0.0, inset=0, tex=0.2)


def smoke(F: Frame, x: float, y: float, t0: float, a: float = 1.0, seed: int = 0, n: int = 14,
          spread: float = 500.0, col=None) -> None:
    """The smoke of fireworks hanging over the roofs after t0: soft grey blobs, growing and thinning."""
    u = F.t - t0
    if u <= 0:
        return
    col = col or hexc("#8E8AA0")
    for i in range(n):
        k = clamp(u / (2.0 + 2.0 * rnd(seed + i, 1)))
        px = x + (rnd(seed + i, 2) - 0.5) * spread + 30 * u * (rnd(seed + i, 3) - 0.3)
        py = y + (rnd(seed + i, 4) - 0.5) * spread * 0.4 - 12 * u
        r = 60 + 140 * k + 60 * rnd(seed + i, 5)
        wash(F, blob(px, py, r, r * 0.7, seed + i, 0.15), col, a * 0.35 * (1.0 - 0.6 * k), seed=seed + i, edge=0.0,
             grad=0.0, inset=0, tex=0.3)
