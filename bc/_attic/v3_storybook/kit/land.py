"""bc.kit.land: mountains, wooded hills, paddies, paths and mist, painted side on.

Each painter returns a function painter(c, xa, xb) for stage.band: it paints world x from xa to
xb of its strip, placing things by world position with their own seeds so chunks join. Colours
come in already set for their depth (atmo); the painters add the light: slopes that face the sun
catch it in long strokes, the others fall into the cool of the air.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import clamp, htab, lerp, mix, rnd, shade, smooth, vn
from .light import Light, lit, toward_light
from .paint import dabs, fill, lin, path, stroke

__all__ = ["profile", "mountains", "hills", "paddies", "earth_path", "mist_band", "crowns"]


def profile(xs, seed: int, wl: float, sharp: float = 0.5, octaves: int = 4) -> np.ndarray:
    """Heights 0..1 along world x: value noise in octaves, ridged by `sharp` (peaks, not domes)."""
    xs = np.asarray(xs, dtype=np.float64)
    v = np.zeros_like(xs)
    tot, amp, f = 0.0, 1.0, 1.0 / wl
    for o in range(octaves):
        n = vn(xs * f + seed * 17.31 + o * 3.7, seed * 7 + o)
        r = 1.0 - np.abs(2.0 * n - 1.0)
        v += amp * ((1.0 - sharp) * n + sharp * r)
        tot += amp
        amp *= 0.48
        f *= 2.13
    return v / tot


def _poly(xs, ys, bottom):
    return np.vstack([[[xs[0], bottom]], np.stack([xs, ys], 1), [[xs[-1], bottom]]])


def mountains(L: Light, base: float, height: float, seed: int, top_col, foot_col, wl: float = 900.0,
              sharp: float = 0.6, light_k: float = 1.0, bottom: float | None = None, snow=None):
    """A range of mountains: its ridge `height` above `base` at the highest, its faces lit in
    long strokes down the slopes that face the light."""
    bottom = base + 400.0 if bottom is None else bottom

    def painter(c, xa, xb):
        xs = np.arange(xa - 8.0, xb + 8.0, 3.0)
        hgt = profile(xs, seed, wl, sharp)
        hgt = 0.15 + 0.85 * smooth((hgt - 0.18) / 0.72)
        ys = base - height * hgt
        P = _poly(xs, ys, bottom)
        lin(c, P, (0.0, base - height), (0.0, base + 30.0), [top_col, mix(top_col, foot_col, 0.55),
                                                                foot_col], [0.0, 0.55, 1.0])
        # the faces: strokes down from the ridge, lit or shaded by the slope's normal
        dy = np.gradient(ys, xs)
        nx, ny = dy / np.sqrt(1 + dy * dy), -1.0 / np.sqrt(1 + dy * dy)
        lit_col = lit(L, top_col, 1.0)
        lit_col = mix(lit_col, L.rim, 0.35)
        dark_col = shade(lit(L, top_col, -0.6), -0.02)
        idx = np.arange(0, len(xs), 2)
        k = np.array([toward_light(L, float(nx[i]), float(ny[i])) for i in idx])
        i = idx
        ln = (height * hgt[i] * (0.35 + 0.5 * htab(np.round(xs[i]).astype(int), 131, seed))
              + 6.0)
        on = k > 0.05
        X = xs[i] + 2.0 * (htab(np.round(xs[i]).astype(int), 17, seed) - 0.5)
        Y = ys[i] + ln * 0.5
        dabs(c, X[on], Y[on], 1.6 + 0.8 * k[on], ln[on] * 0.5, np.clip(-dy[i][on], -0.6, 0.6) * 0.5,
             lit_col, 0.22 * light_k * k[on] ** 0.8, blur=1.2)
        off = k < -0.05
        dabs(c, X[off], Y[off], 2.2, ln[off] * 0.45, np.clip(-dy[i][off], -0.6, 0.6) * 0.5, dark_col,
             0.16 * np.minimum(1.0, -k[off] * 1.5), blur=1.6)
        # the ridge line catches the light
        rim = ys - 0.8
        top = np.stack([xs, rim], 1)
        kk = np.array([toward_light(L, float(nx[j]), float(ny[j])) for j in range(len(xs))])
        for j0 in range(0, len(xs) - 1, 6):
            j1 = min(len(xs), j0 + 7)
            a = float(np.clip(kk[j0:j1].mean(), 0.0, 1.0))
            if a > 0.05:
                stroke(c, top[j0:j1], 1.6, mix(L.rim, (1, 1, 1), 0.2), 0.45 * a * light_k, blur=0.6)
        if snow is not None:
            sn = ys + height * 0.12 * (0.5 + 0.5 * htab(np.round(xs).astype(int), 7, seed))
            S = np.vstack([np.stack([xs, ys], 1), np.stack([xs, np.minimum(sn, base)], 1)[::-1]])
            fill(c, S, snow, 0.8, blur=1.0)

    return painter


def crowns(c, L: Light, X, Y, R, col, seed: int, depth: float = 0.0, sun_k: float = 1.0) -> None:
    """Tree crowns far off: each a few round clumps, dark below, lit on the side of the light,
    with a few bright dabs on top."""
    n = len(X)
    if n == 0:
        return
    lx = L.side
    dark = lit(L, col, -0.8)
    mid = lit(L, col, 0.0)
    hi = mix(lit(L, col, 1.0), L.rim, 0.25)
    ids = np.arange(n) + seed * 1000
    BX, BY, BR, CL = [], [], [], []
    for j in range(n):
        m = 3 + int(htab(ids[j], 3, 1) * 3)
        for q in range(m):
            a = (q / m) * math.pi + math.pi
            BX.append(X[j] + math.cos(a) * R[j] * 0.55 * (0.6 + 0.6 * htab(ids[j] * 7 + q, 5, 2)))
            BY.append(Y[j] + math.sin(a) * R[j] * 0.35 - R[j] * 0.2 * (q % 2))
            BR.append(R[j] * (0.55 + 0.35 * htab(ids[j] * 7 + q, 11, 3)))
    BX, BY, BR = np.array(BX), np.array(BY), np.array(BR)
    dabs(c, BX, BY + BR * 0.15, BR * 1.05, BR, 0.0, dark, 0.98)
    dabs(c, BX + lx * BR * 0.22, BY - BR * 0.12, BR * 0.78, BR * 0.72, 0.0, mid, 0.9, blur=0.6)
    dabs(c, BX + lx * BR * 0.42, BY - BR * 0.38, BR * 0.42, BR * 0.34, 0.0, hi, 0.55 * sun_k, blur=0.8)


def hills(L: Light, base: float, height: float, seed: int, col, foot_col, wl: float = 700.0,
          trees: float = 1.0, tree_col=None, tree_r: float = 16.0, bottom: float | None = None):
    """Rounded hills, wooded along their tops and here and there on their faces."""
    bottom = base + 300.0 if bottom is None else bottom
    tree_col = tree_col or shade(col, -0.05, 1.1)

    def painter(c, xa, xb):
        xs = np.arange(xa - 40.0, xb + 40.0, 4.0)
        hgt = profile(xs, seed, wl, 0.0, 3)
        ys = base - height * (0.25 + 0.75 * hgt)
        P = _poly(xs, ys, bottom)
        lin(c, P, (0.0, base - height), (0.0, base + 20.0), [lit(L, col, 0.2), col, foot_col],
            [0.0, 0.5, 1.0])
        dy = np.gradient(ys, xs)
        nx, ny = dy / np.sqrt(1 + dy * dy), -1.0 / np.sqrt(1 + dy * dy)
        k = np.array([toward_light(L, float(a), float(b)) for a, b in zip(nx, ny)])
        lc = lit(L, col, 1.0)
        step = 8
        for j0 in range(0, len(xs) - step, step):
            a = float(np.clip(k[j0:j0 + step].mean(), 0.0, 1.0))
            if a > 0.05:
                seg_ = np.vstack([np.stack([xs[j0:j0 + step + 1], ys[j0:j0 + step + 1]], 1),
                                  np.stack([xs[j0:j0 + step + 1], ys[j0:j0 + step + 1] + 26.0], 1)[::-1]])
                lin(c, seg_, (0.0, float(ys[j0])), (0.0, float(ys[j0]) + 26.0), [lc, lc], None,
                    [0.5 * a, 0.0], blur=2.0)
        if trees > 0:
            # crowns along the top and scattered down the faces
            g0 = int(math.floor((xa - 60.0) / (tree_r * 1.6)))
            g1 = int(math.ceil((xb + 60.0) / (tree_r * 1.6)))
            g = np.arange(g0, g1)
            keep = htab(g, 37, seed) < trees * 0.85
            g = g[keep]
            X = g * tree_r * 1.6 + tree_r * (htab(g, 41, seed) - 0.5)
            yt = base - height * (0.25 + 0.75 * profile(X, seed, wl, 0.0, 3))
            drop = htab(g, 43, seed) ** 2.5 * height * 0.7
            Y = yt + drop + tree_r * 0.4
            R = tree_r * (0.7 + 0.6 * htab(g, 47, seed)) * (1.0 - 0.3 * drop / max(height, 1.0))
            order = np.argsort(Y)
            crowns(c, L, X[order], Y[order], R[order], tree_col, seed)

    return painter


def paddies(L: Light, top: float, bottom: float, seed: int, rice, water, earth, rows: int = 9,
            sky_col=None, glint=None, gold: float = 0.0):
    """Terraced paddies seen side on from a little above: rows of rice with the sky in the water
    between them, thin at the back and wider toward us."""
    sky_col = sky_col or L.sky[2]
    glint = glint or mix(L.sun, (1, 1, 1), 0.4)
    edges = [top + (bottom - top) * ((i / rows) ** 1.6) for i in range(rows + 1)]

    def painter(c, xa, xb):
        R = np.array([[xa - 40, top], [xb + 40, top], [xb + 40, bottom + 40], [xa - 40, bottom + 40]])
        fill(c, R, mix(rice, earth, 0.2))
        for i in range(rows):
            y0, y1 = edges[i], edges[i + 1]
            hh = y1 - y0
            # the water, mirroring the sky's horizon colour, brighter toward its far edge
            wy0 = y0 + hh * (0.18 + 0.1 * rnd(seed, i))
            W_ = np.array([[xa - 40, wy0], [xb + 40, wy0], [xb + 40, y1], [xa - 40, y1]])
            wc = mix(water, sky_col, 0.55)
            lin(c, W_, (0.0, wy0), (0.0, y1), [mix(wc, (1, 1, 1), 0.18), wc, shade(wc, -0.06)],
                [0.0, 0.4, 1.0])
            # the rice standing in it: a band of blades along the row's back
            n = int((xb - xa + 80) / max(2.0, 3.5 - 0.25 * i)) + 1
            gx = np.arange(n) + int((xa - 40) / max(2.0, 3.5 - 0.25 * i))
            X = gx * max(2.0, 3.5 - 0.25 * i) + 2.0 * htab(gx, 13, seed + i)
            Ht = hh * (0.55 + 0.35 * htab(gx, 17, seed + i)) * (0.5 + 0.5 * vn(X / 80.0, seed + i))
            base_y = wy0 + hh * 0.25
            rc = mix(rice, (0.95, 0.85, 0.35), gold * 0.8)
            dabs(c, X, base_y - Ht * 0.5, 0.6 + 0.05 * i, Ht * 0.5, 0.08 * (htab(gx, 19, seed) - 0.5),
                 lit(L, rc, -0.3), 0.9)
            dabs(c, X + L.side * 0.5, base_y - Ht * 0.62, 0.5 + 0.04 * i, Ht * 0.36, 0.0,
                 lit(L, rc, 0.8), 0.55 * htab(gx, 23, seed + i))
            # reflections of the rice in the water, and the sun's glints
            dabs(c, X, base_y + Ht * 0.3, 0.6, Ht * 0.25, 0.0, shade(wc, -0.1), 0.25)
            gl = htab(gx, 29, seed + i) > 0.985
            dabs(c, X[gl], (base_y + hh * 0.35 + 2.0) * np.ones(int(gl.sum())), 3.0 + 0.4 * i, 0.8, 0.0,
                 glint, 0.5)
            # the ridge between rows: a thin line of earth and grass
            stroke(c, np.array([[xa - 40, y1], [xb + 40, y1]]), 1.0 + 0.35 * i, shade(earth, -0.05), 0.7)

    return painter


def earth_path(L: Light, y: float, depth: float, seed: int, earth, grass, front: float = 60.0,
               worn=None):
    """The path the people walk on, side on: its top at y, the trodden surface `depth` deep, the
    grass along its back and its front edge falling away `front` deeper."""
    worn = worn or mix(earth, (0.95, 0.88, 0.75), 0.25)

    def painter(c, xa, xb):
        x0, x1 = xa - 40.0, xb + 40.0
        xs = np.arange(x0, x1 + 4, 4.0)
        wob = 2.0 * (vn(xs / 40.0, seed) - 0.5)
        top = y - 3.0 + wob
        bot = y + depth + 4.0 * (vn(xs / 70.0, seed + 1) - 0.5)
        S = np.vstack([np.stack([xs, top], 1), np.stack([xs, bot], 1)[::-1]])
        lin(c, S, (0.0, y), (0.0, y + depth), [lit(L, worn, 0.6), lit(L, earth, 0.2), lit(L, earth, -0.4)],
            [0.0, 0.45, 1.0])
        # the front edge: earth falling away under the grass
        F_ = np.vstack([np.stack([xs, bot - 1], 1), np.stack([xs, bot + front], 1)[::-1]])
        lin(c, F_, (0.0, y + depth), (0.0, y + depth + front), [lit(L, earth, -0.5), shade(earth, -0.2)],
            None)
        # pebbles and ruts
        n = int((x1 - x0) / 9.0)
        g = np.arange(n) + int(x0 / 9.0)
        X = g * 9.0 + 8.0 * htab(g, 3, seed)
        Y = y + depth * (0.15 + 0.8 * htab(g, 5, seed))
        r = 0.8 + 2.2 * htab(g, 7, seed) ** 3
        dabs(c, X, Y, r * 1.5, r * 0.7, 0.0, lit(L, earth, -0.6), 0.5)
        dabs(c, X + L.side * r * 0.4, Y - r * 0.35, r * 1.1, r * 0.4, 0.0, lit(L, worn, 1.0), 0.45)
        # grass along the back of the path, a fringe of blades
        m = int((x1 - x0) / 2.2)
        g = np.arange(m) + int(x0 / 2.2)
        X = g * 2.2 + 1.5 * htab(g, 11, seed)
        Hh = 4.0 + 11.0 * htab(g, 13, seed) ** 2 * (0.4 + 0.6 * vn(X / 60.0, seed + 3))
        tilt = 0.25 * (htab(g, 17, seed) - 0.5)
        dabs(c, X, y - Hh * 0.45, 0.9, Hh * 0.5, tilt, lit(L, grass, -0.2), 0.9)
        dabs(c, X + L.side * 0.4, y - Hh * 0.6, 0.6, Hh * 0.35, tilt, lit(L, grass, 0.9),
             0.5 * htab(g, 19, seed))
        # and over the front edge
        Hf = 5.0 + 14.0 * htab(g, 23, seed) ** 2
        dabs(c, X, y + depth + Hf * 0.1, 1.0, Hf * 0.5, tilt, lit(L, grass, -0.5), 0.85)
        dabs(c, X + L.side * 0.4, y + depth - Hf * 0.1, 0.7, Hf * 0.35, tilt, lit(L, grass, 0.5),
             0.45 * htab(g, 29, seed))

    return painter


def mist_band(F, y: float, h: float, col, a: float = 0.5, drift: float = 6.0, seed: int = 0,
              x0: float | None = None, x1: float | None = None) -> None:
    """A long soft band of mist lying at y, drifting; drawn live in the current layer."""
    l, _t, r, _b = F.view(200.0)
    x0 = l if x0 is None else x0
    x1 = r if x1 is None else x1
    c = F.c
    P = np.array([[x0, y - h], [x1, y - h], [x1, y + h], [x0, y + h]])
    lin(c, P, (0.0, y - h), (0.0, y + h), [col, col, col], [0.0, 0.5, 1.0], [0.0, a, 0.0])
    off = (drift * F.t) % 600.0
    for k in range(int((x1 - x0) / 300.0) + 3):
        cx = x0 - 600.0 + k * 300.0 + off + 120.0 * rnd(seed, k)
        w_ = 260.0 + 200.0 * rnd(seed, k + 50)
        p = skia.Paint(AntiAlias=True, Color=_ska(col, a * 0.5 * (0.5 + 0.5 * rnd(seed, k + 90))),
                       MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, h * 0.5))
        c.drawOval(skia.Rect.MakeLTRB(cx - w_, y - h * 0.45, cx + w_, y + h * 0.35), p)


def _ska(col, a):
    from .core import sk
    return sk(col, clamp(a))
