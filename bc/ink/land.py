"""bc.ink.land: what the scroll is made of: mountains in mist, the shore, trees, houses, piers.

Every painter draws with the brush (bc.ink.brush) at a place given in the canvas's own units and
is a pure function of its arguments and seed, so a tile of the scroll painted twice is the same
tile. y grows DOWN; a thing's (x, y) is the point where it meets the ground.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .brush import (GAMBOGE, GRASS, INDIGO, INK, OCHRE, PAPER, PINK, ROSE, STONE_GREEN, WHITE, blur,
                    dab, dabs, hair, path_of, stroke, wash)
from .core import TAU, clamp, hexc, lerp, mix, rnd, sk, smooth, vn

__all__ = ["ridge", "mountain", "shore", "grass", "pine", "willow", "blossom", "leafy", "bare",
           "reeds", "bamboo", "house", "pier", "stones", "terraces", "haystack"]


def ridge(xs, seed: int, wl: float, sharp: float = 0.5):
    """Heights 0..1 along x: a ridge line (sharp 0 rounded hills ... 1 peaks)."""
    xs = np.asarray(xs, dtype=np.float64)
    v = np.zeros_like(xs)
    amp, tot, f = 1.0, 0.0, 1.0 / wl
    for o in range(5):
        n = vn(xs * f + seed * 17.31 + o * 3.7, seed * 7 + o)
        r = 1.0 - np.abs(2.0 * n - 1.0)
        v += amp * ((1.0 - sharp) * n + sharp * r * r)
        tot += amp
        amp *= 0.45
        f *= 2.1
    return v / tot


def mountain(c: skia.Canvas, x0: float, x1: float, base: float, height: float, seed: int,
             col=INDIGO, a: float = 0.5,
             wl: float = 700.0, sharp: float = 0.55, cun: float = 0.5, pines: float = 0.0,
             edge: float = 0.4, foot: float = 0.0, lo: float = 0.12, env=None) -> None:
    """A range of mountains from x0 to x1: a wash that is darkest at the peaks and gives way to
    mist toward `base` (foot: the alpha left there), its ridge a gathered line, a few dry strokes
    down its faces (cun), small pines on its shoulders."""
    xs = np.arange(math.floor((x0 - 24.0) / 4.0) * 4.0, x1 + 25.0, 4.0)
    r = np.clip((ridge(xs, seed, wl, sharp) - 0.2) / 0.62, 0.0, 1.0) ** 1.15
    ys = base - height * (lo + (1.0 - lo) * r)
    if env is not None:                                    # env(x) 0..1: where the range runs out
        ys = base - (base - ys) * np.array([env(float(q)) for q in xs])
    P = np.vstack([np.stack([xs, ys], 1), [[xs[-1], base + 30.0], [xs[0], base + 30.0]]])
    wash(c, P, col, a=a, a1=foot, y0=base - height, y1=base, soft=1.2, grain=0.5, seed=seed,
         edge=np.stack([xs, ys], 1), edge_a=edge * a, edge_w=1.8)
    # a second, darker tone gathered under the peaks
    k = np.clip((base - ys) / height, 0.0, 1.0)
    ys2 = ys + (base - ys) * (0.28 + 0.2 * vn(xs / (wl * 0.3), seed + 9))
    P2 = np.vstack([np.stack([xs, ys], 1), np.stack([xs, ys2], 1)[::-1]])
    wash(c, P2, col, a=a * 0.42, a1=0.0, y0=base - height, y1=base - height * 0.25, soft=3.0,
         grain=0.3, seed=seed + 4)
    if cun > 0:
        # 披麻皴: long thin strokes falling from the ridge down the faces, each face its own way
        g0, g1 = int(math.floor(x0 / 26.0)), int(math.ceil(x1 / 26.0))
        for i in range(g0, g1):
            if rnd(seed, 400 + i) > cun:
                continue
            x = (i + rnd(seed, 500 + i)) * 26.0
            j = int(np.clip((x - xs[0]) / 4.0, 3, len(xs) - 4))
            y = float(ys[j])
            hgt = base - y
            if hgt < height * 0.32:
                continue
            slope = float(ys[j + 3] - ys[j - 3]) / 24.0
            s = 1.0 if slope > 0 else -1.0
            ln = hgt * (0.18 + 0.42 * rnd(seed, 600 + i))
            y_s = y + 3.0 + hgt * 0.12 * rnd(seed, 650 + i)
            dx = s * ln * (0.25 + 0.5 * min(1.0, abs(slope))) + (rnd(seed,
                    700 + i) - 0.5) * ln * 0.2
            stroke(c, [(x, y_s), (x + dx * 0.3, y_s + ln * 0.45), (x + dx, y_s + ln)],
                   1.4 + 2.6 * rnd(seed, 800 + i), col,
                   a=a * (0.2 + 0.25 * rnd(seed, 900 + i)), seed=seed * 31 + i, dry=0.7, press=0.08,
                   lift=0.7, tip=0.1, soft=0.5, pool=0.0)
    if pines > 0:
        dk = mix(col, INK, 0.45)
        g0, g1 = int(math.floor(x0 / 30.0)), int(math.ceil(x1 / 30.0))
        for i in range(g0, g1):
            if rnd(seed, 1000 + i) > pines:
                continue
            x = (i + rnd(seed, 1100 + i)) * 30.0
            j = int(np.clip((x - xs[0]) / 4.0, 0, len(xs) - 1))
            y = float(ys[j]) + 3.0
            if base - y < height * 0.38:
                continue
            hh = 6.0 + 9.0 * rnd(seed, 1200 + i)
            for q in range(3):
                dab(c, x + (q - 1) * hh * 0.12, y - hh * (0.3 + 0.3 * q), hh * (0.34 - 0.08 * q),
                    hh * 0.22, 0.0, dk, min(0.85, a * 1.3), soft=0.5)


def grass(c: skia.Canvas, x0: float, x1: float, y: float, seed: int, col=None, a: float = 0.7,
          hgt: float = 12.0, per: float = 0.05, lean: float = 0.0) -> None:
    """Tufts of grass along a line: a few thin curved blades each."""
    col = mix(GRASS, INK, 0.45) if col is None else col
    n = int((x1 - x0) * per)
    for i in range(n):
        x = x0 + (x1 - x0) * rnd(seed, i)
        k = 3 + int(rnd(seed, 100 + i) * 4)
        big = 0.5 + rnd(seed, 200 + i) ** 2
        for b in range(k):
            dx = (rnd(seed, 300 + i * 7 + b) - 0.5) * 9.0
            hh = hgt * big * (0.5 + 0.8 * rnd(seed, 400 + i * 7 + b))
            ln = (rnd(seed, 500 + i * 7 + b) - 0.5) * 0.9 + lean
            hair(c, [(x + dx, y + 1.0), (x + dx + ln * hh * 0.35, y - hh * 0.6),
                     (x + dx + ln * hh, y - hh)],
                 0.9 + 0.5 * rnd(seed, 600 + i * 7 + b), col, a * (0.6 + 0.4 * rnd(seed,
                     700 + i * 7 + b)), curve=True)


def shore(c: skia.Canvas, x0: float, x1: float, y: float, seed: int, col=INK, a: float = 0.75,
          wash_a: float = 0.16,
          depth: float = 46.0, tufts: float = 1.0, tint=None, gaps: float = 1.0) -> None:
    """The line where the land meets the water: a long broken dry stroke, a faint wash of earth
    under it going to nothing, tufts of grass, a pebble here and there."""
    tint = mix(OCHRE, INK, 0.35) if tint is None else tint
    xs = np.arange(math.floor((x0 - 12.0) / 12.0) * 12.0, x1 + 13.0, 12.0)
    ys = y + 5.0 * (vn(xs / 110.0, seed) - 0.5) + 2.0 * (vn(xs / 27.0, seed + 1) - 0.5)
    P = np.vstack([np.stack([xs, ys], 1), np.stack([xs, ys + depth], 1)[::-1]])
    wash(c, P, tint, a=wash_a, a1=0.0, soft=2.0, grain=0.4, seed=seed + 2)
    cell = 260.0
    for i in range(int(math.floor(x0 / cell)) - 1, int(math.ceil(x1 / cell)) + 1):
        xa = (i + 0.12 * rnd(seed, 10 + i)) * cell
        xb = xa + cell * (0.72 + 0.5 * rnd(seed, 200 + i)) - 30.0 * gaps * rnd(seed, 300 + i)
        pts = [(q, y + 5.0 * (float(vn(q / 110.0, seed)) - 0.5) + 2.0 * (float(vn(q / 27.0,
                seed + 1)) - 0.5))
               for q in np.linspace(xa, xb, max(3, int((xb - xa) / 40.0)))]
        stroke(c, pts, 2.6 + 3.2 * rnd(seed, 400 + i), col, a=a * (0.7 + 0.3 * rnd(seed, 600 + i)),
               seed=seed * 13 + i, dry=0.65, press=0.04, lift=0.25, tip=0.15, soft=0.4)
    if tufts > 0:
        grass(c, x0, x1, y + 1.0, seed + 5, per=0.035 * tufts)
        n = int((x1 - x0) / 130.0)
        for j in range(n):
            px = x0 + (x1 - x0) * rnd(seed, 900 + j)
            dab(c, px, y + 5.0 + 8.0 * rnd(seed, 950 + j), 3.0 + 4.0 * rnd(seed, 1000 + j),
                1.6 + 1.5 * rnd(seed, 1050 + j), 0.0, mix(col, tint, 0.3), 0.5)


def stones(c: skia.Canvas, x: float, y: float, w: float, seed: int, col=INK,
           a: float = 0.7) -> None:
    """A group of rocks at the water's edge: each an angular stroke for its top and a wash."""
    n = 2 + int(rnd(seed, 1) * 3)
    for i in range(n):
        cx = x + (rnd(seed, 10 + i) - 0.5) * w
        sw = w * (0.22 + 0.3 * rnd(seed, 20 + i))
        sh = sw * (0.45 + 0.4 * rnd(seed, 30 + i))
        P = [(cx - sw * 0.5, y + 2), (cx - sw * 0.35, y - sh * 0.7), (cx - sw * 0.05, y - sh),
             (cx + sw * 0.3, y - sh * 0.75), (cx + sw * 0.5, y + 2)]
        wash(c, P, mix(INDIGO, INK, 0.4), a=0.34 * a, a1=0.1 * a, soft=0.8, grain=0.4,
             seed=seed + i)
        stroke(c, P[:4], 3.0, col, a=a, seed=seed + i, dry=0.6, curve=False, soft=0.4)
        stroke(c, [P[2], (cx + sw * 0.05, y - sh * 0.4), (cx + sw * 0.12, y + 1)], 1.6, col,
               a=a * 0.6, seed=seed + i + 3, dry=0.7)


# ---------------------------------------------------------------------------------------------
# trees
# ---------------------------------------------------------------------------------------------
def _limbs(seed: int, x: float, y: float, h: float, lean: float, n: int, spread: float,
           top: float = 0.55):
    """A trunk and n limbs: [(points, widths)], and the limb tips."""
    tx, ty = x + lean * h * 0.5, y - h * top
    out = [([(x, y), (x + lean * h * 0.18 + h * 0.03 * (rnd(seed, 1) - 0.5), y - h * top * 0.5),
             (tx, ty)],
            [h * 0.06, h * 0.046, h * 0.036])]
    tips = []
    for i in range(n):
        u = (i + 0.5) / n - 0.5
        ang = -math.pi / 2 + u * spread * 2.0 + (rnd(seed, 10 + i) - 0.5) * 0.35
        ln = h * (0.3 + 0.2 * rnd(seed, 20 + i))
        ex, ey = tx + math.cos(ang) * ln, ty + math.sin(ang) * ln
        mx, my = (tx + ex) / 2 + (rnd(seed, 30 + i) - 0.5) * ln * 0.3, (ty + ey) / 2 - ln * 0.08
        out.append(([(tx, ty), (mx, my), (ex, ey)], [h * 0.03, h * 0.02, h * 0.008]))
        tips.append((ex, ey))
        for j in range(2):
            a2 = ang + (j - 0.5) * 1.0 + (rnd(seed, 40 + i * 3 + j) - 0.5) * 0.4
            l2 = ln * (0.4 + 0.3 * rnd(seed, 60 + i * 3 + j))
            fx, fy = mx + math.cos(a2) * l2, my + math.sin(a2) * l2
            out.append(([(mx, my), (fx, fy)], [h * 0.014, h * 0.005]))
            tips.append((fx, fy))
    return out, tips


def _wood(c, limbs, seed: int, col=INK, a: float = 0.85) -> None:
    for i, (pts, ws) in enumerate(limbs):
        stroke(c, pts, ws, col, a=a, seed=seed * 7 + i, dry=0.55 if i == 0 else 0.3, soft=0.35)


def pine(c: skia.Canvas, x: float, y: float, h: float, seed: int = 0, a: float = 0.88,
         lean: float = 0.0) -> None:
    """A pine: a bent trunk, flat tiers of needles."""
    s = 1.0 if rnd(seed, 1) > 0.5 else -1.0
    T = [(x, y), (x + s * h * 0.06 + lean * h * 0.3, y - h * 0.38),
         (x - s * h * 0.03 + lean * h * 0.6, y - h * 0.72), (x + s * h * 0.02 + lean * h, y - h)]
    stroke(c, T, [h * 0.062, h * 0.046, h * 0.03, h * 0.012], INK, a=a, seed=seed, dry=0.6,
           soft=0.35)
    needle = mix(STONE_GREEN, INK, 0.72)
    tiers = 4 + int(rnd(seed, 2) * 2)
    for i in range(tiers):
        u = 0.42 + 0.56 * i / (tiers - 1)
        bx = x + (T[1][0] - x) * min(1.0, u / 0.38) if u < 0.38 else np.interp(u, [0.38, 0.72, 1.0],
                [T[1][0], T[2][0], T[3][0]])
        by = y - h * u
        reach = h * (0.36 - 0.24 * (u - 0.42) / 0.58) * (0.8 + 0.4 * rnd(seed, 10 + i))
        for side in (-1.0, 1.0):
            if rnd(seed, 20 + i * 2 + int(side > 0)) < 0.18:
                continue
            ex, ey = bx + side * reach, by - h * 0.02 + h * 0.03 * rnd(seed, 30 + i)
            stroke(c, [(bx, by), ((bx + ex) / 2, by - h * 0.035), (ex, ey)],
                   [h * 0.016, h * 0.011, h * 0.005], INK, a=a * 0.9, seed=seed + i, soft=0.3)
            nf = 4 + int(reach / (h * 0.05))
            for f in range(nf):
                q = (f + 0.6) / nf
                fx, fy = bx + (ex - bx) * q, by + (ey - by) * q - h * 0.03 * math.sin(math.pi * q)
                wash(c, [(fx - h * 0.06, fy + h * 0.012), (fx - h * 0.035, fy - h * 0.045),
                         (fx + h * 0.035, fy - h * 0.045),
                         (fx + h * 0.06, fy + h * 0.012)], needle, a=0.4 * a, a1=0.22 * a, soft=1.0,
                         grain=0.0)
                p = skia.Paint(AntiAlias=True, Color=sk(needle, 0.85 * a),
                               StrokeWidth=max(0.7, h * 0.006))
                p.setStrokeCap(skia.Paint.kRound_Cap)
                for k in range(7):
                    ang = -math.pi / 2 + (k - 3) * 0.3 + (rnd(seed,
                                                              100 + i * 50 + f * 7 + k) - 0.5) * 0.2
                    ln = h * (0.035 + 0.02 * rnd(seed, 200 + i * 50 + f * 7 + k))
                    c.drawLine(fx, fy, fx + math.cos(ang) * ln, fy + math.sin(ang) * ln, p)


def willow(c: skia.Canvas, x: float, y: float, h: float, seed: int = 0, a: float = 0.85, col=None,
           wind: float = 0.1, leaves: float = 1.0) -> None:
    """A willow by the water: a leaning trunk and long strands that hang and lean with the wind."""
    col = mix(GRASS, INK, 0.3) if col is None else col
    s = 1.0 if rnd(seed, 1) > 0.5 else -1.0
    limbs, tips = _limbs(seed, x, y, h * 0.8, s * 0.22, 5, 0.62, top=0.6)
    _wood(c, limbs, seed, a=a)
    pts = list(tips)
    for pts_l, _w in limbs[1:6]:
        pts.append(pts_l[1])
    for i, (sx, sy) in enumerate(pts):
        for k in range(3):
            if rnd(seed, 250 + i * 5 + k) < 0.25:
                continue
            ox = sx + (rnd(seed, 300 + i * 5 + k) - 0.5) * h * 0.16
            ln = h * (0.25 + 0.6 * rnd(seed, 400 + i * 5 + k) ** 0.8)
            ln = min(ln, (y - 4.0 - 14.0 * rnd(seed, 450 + i * 5 + k)) - sy)
            if ln < h * 0.1:
                continue
            out = (1.0 if ox > x else -1.0) * h * 0.05 * rnd(seed, 480 + i * 5 + k)
            bend = wind * ln + (rnd(seed, 500 + i * 5 + k) - 0.5) * h * 0.06
            S = [(ox, sy), (ox + out + bend * 0.2, sy + ln * 0.3),
                 (ox + out * 1.2 + bend * 0.6, sy + ln * 0.7), (ox + out + bend, sy + ln)]
            hair(c, S, 0.9, col, a * 0.5, curve=True)
            if leaves > 0:
                n = int(ln / 9.0)
                X, Y, R = [], [], []
                for j in range(1, n):
                    q = j / n
                    px = ox + out * math.sin(math.pi * q * 0.6) * 1.2 + bend * q
                    X.append(px + (2.2 if j % 2 else -2.2))
                    Y.append(sy + ln * q + 2.0 * (rnd(seed, 9000 + i * 97 + k * 31 + j) - 0.5))
                    R.append(0.7 if j % 2 else -0.7)
                dabs(c, X, Y, 2.8, 0.9, [1.35 + r for r in R], mix(col, GAMBOGE, 0.3),
                     a * 0.5 * leaves)


def blossom(c: skia.Canvas, x: float, y: float, h: float, seed: int = 0, a: float = 0.9, col=PINK,
            deep=ROSE, full: float = 1.0) -> None:
    """A tree in blossom: dark angular wood, flowers in clusters of dabs."""
    s = 1.0 if rnd(seed, 1) > 0.5 else -1.0
    limbs, tips = _limbs(seed, x, y, h, s * 0.16, 4, 0.8, top=0.42)
    _wood(c, limbs, seed, a=a * 0.92)
    spots = list(tips) + [l[0][1] for l in limbs[1:]]
    for i, (px, py) in enumerate(spots):
        n = int((7 + rnd(seed, 100 + i) * 9) * full)
        X = [px + (rnd(seed, 200 + i * 20 + k) - 0.5) * h * 0.2 for k in range(n)]
        Y = [py + (rnd(seed, 600 + i * 20 + k) - 0.5) * h * 0.13 for k in range(n)]
        R = [h * (0.014 + 0.014 * rnd(seed, 1000 + i * 20 + k)) for k in range(n)]
        dabs(c, X, Y, R, [r * 0.85 for r in R], 0.0, mix(col, WHITE, 0.25), a * 0.8, soft=0.5)
        m = max(1, n // 3)
        dabs(c, X[:m], Y[:m], [r * 0.5 for r in R[:m]], [r * 0.45 for r in R[:m]], 0.0, deep,
             a * 0.75)


def leafy(c: skia.Canvas, x: float, y: float, h: float, seed: int = 0, a: float = 0.85, col=None,
          dark=None, full: float = 1.0) -> None:
    """A broad-leaved tree: wood, then leaves dabbed in clumps, a lighter tone first, a darker
    over it."""
    col = mix(GRASS, STONE_GREEN, 0.4) if col is None else col
    dark = mix(col, INK, 0.62) if dark is None else dark
    s = 1.0 if rnd(seed, 1) > 0.5 else -1.0
    limbs, tips = _limbs(seed, x, y, h, s * 0.1, 4, 0.75, top=0.48)
    _wood(c, limbs, seed, a=a * 0.9)
    for i, (px, py) in enumerate(tips):
        n = int((16 + rnd(seed, 100 + i) * 16) * full)
        r0 = h * 0.14
        X = np.array([px + (rnd(seed, 200 + i * 40 + k) - 0.5) * 2.0 * r0 for k in range(n)])
        Y = np.array([py + (rnd(seed, 2000 + i * 40 + k) - 0.6) * 1.5 * r0 for k in range(n)])
        ROT = np.array([(rnd(seed, 4000 + i * 40 + k) - 0.5) * 1.6 for k in range(n)])
        sz = h * 0.022
        dabs(c, X, Y, sz * 1.5, sz * 0.8, ROT, col, a * 0.55, soft=0.5)
        m = n // 2
        dabs(c, X[:m] + sz * 0.6, Y[:m] + sz * 0.9, sz * 1.25, sz * 0.7, ROT[:m], dark, a * 0.72,
             soft=0.4)


def bare(c: skia.Canvas, x: float, y: float, h: float, seed: int = 0, a: float = 0.8) -> None:
    """A tree in winter: wood only, to the finest twigs."""
    s = 1.0 if rnd(seed, 1) > 0.5 else -1.0
    limbs, tips = _limbs(seed, x, y, h, s * 0.12, 5, 0.8, top=0.45)
    _wood(c, limbs, seed, a=a)
    for i, (px, py) in enumerate(tips):
        for k in range(3):
            ang = -math.pi / 2 + (rnd(seed, 100 + i * 3 + k) - 0.5) * 2.2
            ln = h * (0.06 + 0.08 * rnd(seed, 200 + i * 3 + k))
            hair(c, [(px, py), (px + math.cos(ang) * ln, py + math.sin(ang) * ln)], 0.9, INK,
                 a * 0.7)


def reeds(c: skia.Canvas, x: float, y: float, w: float, h: float, seed: int = 0, a: float = 0.75,
          col=None, plume=None, wind: float = 0.25, n: int | None = None) -> None:
    """A stand of reeds: thin leaning stems, long leaves, pale plumes."""
    col = mix(OCHRE, INK, 0.5) if col is None else col
    plume = mix(OCHRE, WHITE, 0.55) if plume is None else plume
    n = n or int(w / 7.0) + 4
    for i in range(n):
        bx = x + (rnd(seed, i) - 0.5) * w
        hh = h * (0.45 + 0.6 * rnd(seed, 100 + i))
        ln = wind + (rnd(seed, 200 + i) - 0.5) * 0.5
        tipx, tipy = bx + ln * hh, y - hh
        hair(c, [(bx, y + 2.0), (bx + ln * hh * 0.3, y - hh * 0.55), (tipx, tipy)],
             1.0 + 0.5 * rnd(seed, 300 + i), col,
             a * (0.55 + 0.45 * rnd(seed, 400 + i)), curve=True)
        if rnd(seed, 500 + i) > 0.45:
            ang = math.atan2(-hh * 0.45, ln * hh * 0.7) + 0.5 * wind
            for k in range(3):
                dab(c, tipx + math.cos(ang) * k * 3.5, tipy + math.sin(ang) * k * 3.5 - 1.0,
                    5.5 - k, 1.8, ang, plume, a * 0.8, soft=0.6)
        if rnd(seed, 600 + i) > 0.5:
            my = y - hh * (0.3 + 0.3 * rnd(seed, 700 + i))
            mx = bx + ln * hh * 0.25
            side = 1.0 if rnd(seed, 800 + i) > 0.5 else -1.0
            hair(c, [(mx, my), (mx + side * hh * 0.16, my - hh * 0.1),
                     (mx + side * hh * 0.3, my + hh * 0.05)], 1.0, col,
                 a * 0.6, curve=True)


def bamboo(c: skia.Canvas, x: float, y: float, h: float, seed: int = 0, a: float = 0.8,
           n: int = 4) -> None:
    """A clump of bamboo: jointed stalks and leaves in threes."""
    col = mix(STONE_GREEN, INK, 0.55)
    for i in range(n):
        bx = x + (rnd(seed, i) - 0.5) * h * 0.3
        hh = h * (0.7 + 0.3 * rnd(seed, 10 + i))
        ln = (rnd(seed, 20 + i) - 0.5) * 0.3
        k = 6
        for j in range(k):
            q0, q1 = j / k, (j + 0.9) / k
            hair(c, [(bx + ln * hh * q0 * q0, y - hh * q0), (bx + ln * hh * q1 * q1, y - hh * q1)],
                 2.2 - 1.2 * q0, col, a * 0.8)
        for j in range(5):
            q = 0.55 + 0.45 * rnd(seed, 100 + i * 9 + j)
            px, py = bx + ln * hh * q * q, y - hh * q
            side = 1.0 if rnd(seed, 200 + i * 9 + j) > 0.5 else -1.0
            for m in range(3):
                ang = (0.5 + 0.45 * m) * side + math.pi / 2 * (1 - side)
                ex, ey = px + math.cos(ang) * h * 0.11, py + abs(math.sin(ang)) * h * 0.07
                stroke(c, [(px, py), ((px + ex) / 2, (py + ey) / 2 - 2), (ex, ey)], h * 0.014, col,
                       a=a * 0.85, seed=seed + i * 9 + j + m, press=0.3, lift=0.5, tip=0.05)


# ---------------------------------------------------------------------------------------------
# what people build
# ---------------------------------------------------------------------------------------------
def house(c: skia.Canvas, x: float, y: float, w: float = 130.0, h: float = 86.0, seed: int = 0,
          a: float = 0.88, wall: float = 0.55, door: bool = True) -> None:
    """A village house: a dark tiled roof laid in a few strokes over a wall left almost bare."""
    l, r = x - w / 2, x + w / 2
    wt = y - h * 0.56
    if wall > 0:
        wash(c, [(l + 7, wt), (r - 7, wt), (r - 7, y), (l + 7, y)], WHITE, a=wall, a1=wall * 0.8,
             soft=0.8, grain=0.2, seed=seed)
    for sx, q in ((l + 7, 0), (r - 7, 1)):
        stroke(c, [(sx, wt + 2), (sx + (rnd(seed, q) - 0.5) * 2, y)], 1.6, INK, a=a * 0.55,
               seed=seed + q, dry=0.5)
    # the roof: a slope of tiles between the ridge and the eaves
    ridge_y = y - h
    R = [(l - 10, wt + 3), (l + w * 0.1, ridge_y + 2), (r - w * 0.1, ridge_y + 2), (r + 10, wt + 3)]
    wash(c, R, INK, a=0.72 * a, a1=0.6 * a, soft=0.7, grain=0.5, seed=seed + 3)
    n = int(w / 9.0)
    c.save()
    c.clipPath(path_of(R, True), skia.ClipOp.kIntersect, True)
    p = skia.Paint(AntiAlias=True, Color=sk(PAPER, 0.22), StrokeWidth=1.0)
    for i in range(n):
        q = (i + 0.5) / n
        c.drawLine(l - 10 + (w + 20) * q, wt + 3, l + w * 0.1 + w * 0.8 * q, ridge_y + 2, p)
    c.restore()
    stroke(c, [(l + w * 0.07, ridge_y + 3), (x, ridge_y - 1), (r - w * 0.07, ridge_y + 3)], 4.2,
           INK, a=a, seed=seed + 5, dry=0.35, press=0.1, lift=0.15, tip=0.6)
    stroke(c, [(l - 13, wt + 2), (x, wt + 5), (r + 13, wt + 1)], 3.4, INK, a=a, seed=seed + 6,
           dry=0.5, press=0.08, lift=0.2, tip=0.4)
    if door:
        dx = l + w * (0.3 + 0.3 * rnd(seed, 9))
        wash(c, [(dx - w * 0.07, y - h * 0.36), (dx + w * 0.07, y - h * 0.36), (dx + w * 0.07, y),
                 (dx - w * 0.07, y)],
             mix(OCHRE, INK, 0.6), a=0.6 * a, soft=0.5, grain=0.0)
        wx = l + w * (0.72 if dx < x else 0.24)
        hair(c, [(wx - 6, y - h * 0.34), (wx + 6, y - h * 0.34), (wx + 6, y - h * 0.22),
                 (wx - 6, y - h * 0.22), (wx - 6, y - h * 0.34)],
             1.2, INK, a * 0.6)


def pier(c: skia.Canvas, x0: float, x1: float, y: float, seed: int = 0, a: float = 0.85,
         post: float = 22.0) -> None:
    """A wooden pier out over the water: one plank stroke on posts."""
    stroke(c, [(x0, y), ((x0 + x1) / 2, y + 1.0), (x1, y)], 4.2, INK, a=a, seed=seed, dry=0.55,
           press=0.05, lift=0.1, tip=0.6)
    n = max(2, int(abs(x1 - x0) / 38.0))
    for i in range(n + 1):
        px = x0 + (x1 - x0) * i / n
        stroke(c, [(px, y + 1), (px + (rnd(seed, i) - 0.5) * 2, y + post * (0.8 + 0.4 * rnd(seed,
                10 + i)))], 3.0, INK, a=a * 0.85,
               seed=seed + i, dry=0.4, lift=0.5)
    ex = x1 if abs(x1) > abs(x0) else x0
    stroke(c, [(ex, y + 2), (ex, y - 20)], 3.6, INK, a=a, seed=seed + 40, dry=0.3)


def terraces(c: skia.Canvas, x0: float, x1: float, y: float, h: float, seed: int = 0,
             a: float = 0.4, col=None, rows: int = 4) -> None:
    """Fields stepping up a slope behind the shore: a few long uneven lines, broken here and
    there, a breath of green under each."""
    col = mix(GRASS, INK, 0.25) if col is None else col
    for i in range(rows):
        q = (i + 1) / rows
        yy = y - h * q ** 0.8
        xa = x0 + (x1 - x0) * 0.25 * rnd(seed, 10 + i)
        xb = x1 - (x1 - x0) * 0.3 * rnd(seed, 20 + i)
        xs = np.linspace(xa, xb, 14)
        ys = yy - h * 0.16 * np.sin(np.linspace(0.2, math.pi - 0.3, 14) + rnd(seed,
                i) * 1.4) * (1 - 0.4 * q) \
            + 3.0 * (vn(xs / 60.0, seed + i) - 0.5)
        wash(c, np.vstack([np.stack([xs, ys], 1), np.stack([xs, ys + h / rows * 0.7], 1)[::-1]]),
             col, a=a * 0.3, a1=0.0, soft=2.5, grain=0.2, seed=seed + i)
        k = 5 + int(rnd(seed, 30 + i) * 3)
        stroke(c, np.stack([xs[:k], ys[:k]], 1), 1.5, mix(col, INK, 0.3), a=a * (1.0 - 0.45 * q),
               seed=seed + i, dry=0.7, press=0.08, lift=0.4)
        stroke(c, np.stack([xs[k + 1:], ys[k + 1:]], 1), 1.3, mix(col, INK, 0.3),
               a=a * (0.9 - 0.45 * q), seed=seed + i + 50, dry=0.7, press=0.08, lift=0.4)


def haystack(c: skia.Canvas, x: float, y: float, s: float, seed: int = 0, a: float = 0.8) -> None:
    col = mix(GAMBOGE, OCHRE, 0.5)
    wash(c, [(x - s * 0.5, y), (x - s * 0.42, y - s * 0.45), (x, y - s * 0.95),
             (x + s * 0.42, y - s * 0.45), (x + s * 0.5, y)], col,
         a=0.6 * a, a1=0.4 * a, soft=0.8, grain=0.4, seed=seed)
    for i in range(7):
        q = (i + 0.5) / 7 - 0.5
        hair(c, [(x + q * s * 0.2, y - s * 0.9), (x + q * s * 0.9, y)], 0.9, mix(col, INK, 0.5),
             a * 0.5)
