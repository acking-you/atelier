"""bc.kit.terrain: land painted as pixel fields, side on. Each function returns a painter for
stage.band (painter(c, xa, xb)); it computes the strip's pixels from hashed noise in world
coordinates, so chunks join exactly and a pan never shows a seam.

  * range_  : a mountain range: a ridged silhouette, its faces lit where they turn to the sun,
              gullies running down them, the air thickening toward its foot
  * forest  : a wooded hillside or the edge of a wood: canopy masses of round clumps, each clump
              lit on its sunny side, darker in the gaps, trunks here and there
  * meadow  : a flat of grass or rice running back from the path: rows, sky in the water between
              them, wind waves running through it
  * ground  : the path the people walk on: worn earth, ruts and stones, the grass along its edges
  * fringe  : a near foreground of big grass blades and leaves, dark against the light
"""
from __future__ import annotations

import math

import numpy as np
from scipy.ndimage import gaussian_filter

from . import raster as rs
from .core import mix, shade
from .light import Light, lit

__all__ = ["range_", "forest", "meadow", "ground", "fringe", "height_at"]


def _arr(col):
    return np.asarray(col, dtype=np.float32)


def height_at(X, seed: int, wl: float, sharp: float = 0.5, octaves: int = 5):
    """A ridged height profile 0..1 along world x."""
    X = np.asarray(X, dtype=np.float32)
    v = np.zeros_like(X)
    amp, tot, f = 1.0, 0.0, 1.0 / wl
    for o in range(octaves):
        n = rs.noise2(X * f + 11.3 * o, 0.37 * o + seed * 1.37, seed * 13 + o)
        r = 1.0 - np.abs(2.0 * n - 1.0)
        v += amp * ((1.0 - sharp) * n + sharp * r * r)
        tot += amp
        amp *= 0.42
        f *= 2.07
    return v / tot


def range_(L: Light, base: float, height: float, seed: int, col, wl: float = 800.0,
           sharp: float = 0.6, haze: float = 0.35, light_k: float = 1.0, foot=None,
           snow: float = 0.0, res: float = 1.0):
    """A range of mountains whose ridge stands up to `height` above `base`: a soft silhouette;
    its faces are a relief (a smooth 2-D height field of spurs falling from the ridge) lit from
    the sun's side, broad shifts of tone over them, the air thickening toward the foot."""
    foot = foot if foot is not None else L.haze

    def painter(c, xa, xb):
        top = base - height * 1.05
        X, Y, put = rs.field(c, xa, top, xb, base + 40.0, res)
        xs = X[0]
        hgt = height_at(xs, seed, wl, sharp)
        hgt = np.clip((hgt - 0.12) / 0.8, 0.0, 1.0) ** 1.1
        ridge = base - height * (0.12 + 0.88 * hgt)
        edge = rs.ss(-0.6, 0.9, Y - ridge[None, :])
        depth = np.clip((Y - ridge[None, :]) / (base - ridge[None, :] + 1e-3), 0.0, 1.0)
        # the relief: the ridge's height carried down the face, carved by spurs and gullies
        relief = (hgt[None, :] * (1.0 - depth) * 1.2
                  + rs.fbm(X / (wl * 0.16), Y / (height * 0.55), seed + 5, 4) * 0.55 * (1.0 - 0.6 * depth))
        sc = rs.dev_scale(c) * res
        sm = gaussian_filter(relief, max(0.8, wl * 0.01 * sc))
        gy, gx = np.gradient(sm)
        k = (-gx * L.side * 1.0 + gy * (0.3 + 0.7 * L.height) * 0.6) * (wl * 0.06 * sc)
        k = np.tanh(k * 1.2) * light_k + (relief - 0.5) * 0.15
        hi = _arr(mix(lit(L, col, 0.85), L.rim, 0.25))
        md = _arr(lit(L, col, 0.0))
        lo = _arr(lit(L, col, -0.7))
        u = np.clip((k[..., None] + 1.0) * 0.5, 0.0, 1.0)
        rgb = np.where(u < 0.5, lo + (md - lo) * (u / 0.5), md + (hi - md) * ((u - 0.5) / 0.5))
        if snow > 0:
            sn = rs.ss(0.5, 0.65, relief) * snow
            rgb = rgb * (1.0 - sn[..., None]) + _arr(mix(lit(L, (0.95, 0.96, 1.0), 0.6), L.rim, 0.2)) * sn[..., None]
        f = (haze + (1.0 - haze) * rs.ss(0.15, 1.0, depth) * 0.9)[..., None]
        rgb = rgb * (1.0 - f) + _arr(foot) * f
        put(rgb, edge)

    return painter


def _clumps(X, Y, ybase, seed: int, size: float, top_wl: float, top_h: float, density: float):
    """The canopy of a wood: density of leaf clumps, how far each pixel is up its clump (for the
    light), and the canopy's top line."""
    xs = X[0]
    crest = ybase - top_h * (0.35 + 0.65 * height_at(xs, seed, top_wl, 0.2, 4))
    # clumps: cells of a grid in world space, each a rounded blob
    cell = size
    gx = X / cell
    gy = (Y - crest[None, :]) / (cell * 0.85)
    n1 = rs.fbm(gx * 1.0, gy * 1.0, seed, 4)
    n2 = rs.noise2(gx * 2.3 + 5.0, gy * 2.3, seed + 3)
    body = (Y - crest[None, :]) + (n1 - 0.5) * cell * 1.6 + (n2 - 0.5) * cell * 0.5
    dens = rs.ss(-cell * 0.15, cell * 0.25, body) * density
    return dens, crest, n1, n2


def forest(L: Light, ybase: float, top_h: float, seed: int, col, size: float = 40.0,
           top_wl: float = 500.0, bottom: float | None = None, haze: float = 0.0,
           trunks: float = 0.0, trunk_col=(0.32, 0.24, 0.2), res: float = 1.0, autumn=None):
    """A wood seen side on: a canopy whose top lies up to top_h above ybase, clumps of leaves lit on
    the side of the light. autumn: a second leaf colour mixed through it in patches."""
    bottom = ybase + 60.0 if bottom is None else bottom

    def painter(c, xa, xb):
        top = ybase - top_h * 1.15 - size
        X, Y, put = rs.field(c, xa, top, xb, bottom, res)
        dens, crest, n1, n2 = _clumps(X, Y, ybase, seed, size, top_wl, top_h, 1.0)
        # light: up and toward the sun is lit; the gaps between clumps (low n) darker
        k = rs.normal_light(dens + (n1 - 0.5) * 0.9 + (n2 - 0.5) * 0.4, L.side, -(0.3 + 0.7 * L.height),
                            sigma=max(1.0, size * 0.18 * rs.dev_scale(c) * res), depth=0.6)
        depth = np.clip((Y - crest[None, :]) / (top_h + size), 0.0, 1.0)
        k = k * 0.9 - depth * 0.8 + 0.15
        base = _arr(col)
        if autumn is not None:
            p = rs.ss(0.45, 0.65, rs.fbm(X / (size * 4.0), Y / (size * 4.0), seed + 21, 3))
            base = base * (1.0 - p[..., None]) + _arr(autumn) * p[..., None]
            hi = base * _arr(L.key) * 1.0 + _arr(L.rim) * 0.12
            lo = base * _arr(L.amb) * 0.85
            md = (hi + lo) * 0.5
        else:
            hi = _arr(mix(lit(L, col, 1.0), L.rim, 0.15))
            md = _arr(lit(L, col, 0.0))
            lo = _arr(shade(lit(L, col, -0.9), -0.03))
        u = np.clip((k + 1.0) * 0.5, 0.0, 1.0)[..., None]
        rgb = np.where(u < 0.5, lo + (md - lo) * (u / 0.5), md + (hi - md) * ((u - 0.5) / 0.5))
        if trunks > 0:
            tx = np.floor(X / (size * 1.7))
            jit = rs._hash2(tx.astype(np.int64), np.zeros_like(tx, dtype=np.int64), seed + 31)
            on = jit < trunks
            cx = (tx + 0.3 + 0.4 * rs._hash2(tx.astype(np.int64), np.ones_like(tx, dtype=np.int64), seed + 33)) * size * 1.7
            wdt = size * 0.09 * (0.7 + 0.6 * jit)
            tr = on & (np.abs(X - cx) < wdt) & (Y > crest[None, :] + size * 0.6)
            tcol = _arr(lit(L, trunk_col, -0.5))
            rgb = np.where(tr[..., None], tcol * (0.7 + 0.3 * depth[..., None]), rgb)
            dens = np.where(tr, 1.0, dens)
        if haze > 0:
            rgb = rgb * (1.0 - haze) + _arr(L.haze) * haze
        put(rgb, dens)

    return painter


def _cells(U, V, seed: int):
    """Jittered-grid Voronoi over (U, V): (nearest cell id, distance to the border between the
    nearest and the second nearest cell, in cell units)."""
    iu, iv = np.floor(U).astype(np.int64), np.floor(V).astype(np.int64)
    d1 = np.full(U.shape, 9.0, dtype=np.float32)
    d2 = np.full(U.shape, 9.0, dtype=np.float32)
    idn = np.zeros(U.shape, dtype=np.int64)
    for du in (-1, 0, 1):
        for dv in (-1, 0, 1):
            cu, cv = iu + du, iv + dv
            pu = cu + 0.15 + 0.7 * rs._hash2(cu, cv, seed)
            pv = cv + 0.15 + 0.7 * rs._hash2(cu, cv, seed + 1)
            d = np.sqrt((U - pu) ** 2 + (V - pv) ** 2)
            closer = d < d1
            d2 = np.where(closer, d1, np.minimum(d2, d))
            idn = np.where(closer, cu * 7919 + cv, idn)
            d1 = np.where(closer, d, d1)
    return idn, (d2 - d1) * 0.5


def meadow(L: Light, top: float, bottom: float, seed: int, col, water=None, rows: int = 10,
           gold: float = 0.0, res: float = 1.0, sky=None, bund=None, wet: float = 0.5):
    """A flat running back from the path, seen from a little above. With water: rice paddies in
    long plots, row behind row, divided by low grassy bunds; a plot is open water mirroring the sky
    (the horizon's glow far off, the higher sky near), young rice standing in the water, or rice
    grown over it. Without water: a meadow of grass in soft clumps. Static: the wind is laid over
    live (wind_light)."""
    bund = bund if bund is not None else mix(col, (0.5, 0.42, 0.3), 0.5)

    def painter(c, xa, xb):
        X, Y, put = rs.field(c, xa, top, xb, bottom, res)
        v = np.clip((Y - top) / (bottom - top), 0.0, 1.0)
        z = v ** 1.7 * rows
        wav = (rs.fbm(X / 700.0, 0.3, seed + 1, 3) - 0.5) * (0.3 + 0.9 * v)
        row = z + wav
        ri = np.floor(row).astype(np.int64)
        fr = row - ri
        seg_l = 300.0 + 700.0 * rs._hash2(ri, np.zeros_like(ri), seed + 2)
        U = X / seg_l + rs._hash2(ri, np.ones_like(ri), seed + 2) * 7.0
        ci = np.floor(U).astype(np.int64)
        fu = U - ci
        pid = rs._hash2(ri * 131 + ci, np.full_like(ri, 3), seed + 2)
        base = _arr(col) * (0.86 + 0.28 * rs.fbm(X / 600.0, Y / 80.0, seed + 4, 3)[..., None])
        if gold > 0:
            base = base * (1.0 - gold) + _arr((0.86, 0.68, 0.3)) * gold
        tuft = rs.fbm(X / (2.2 + 6.0 * v), Y / (1.6 + 5.0 * v), seed + 8, 3, 0.55)
        k = np.clip((tuft - 0.5) * 1.8 + 0.2 - fr * 0.3, -1.0, 1.0)
        hi = base * _arr(L.key) * 1.07 + _arr(L.rim) * 0.07
        lo = base * _arr(L.amb) * 0.8
        u = np.clip((k + 1.0) * 0.5, 0.0, 1.0)[..., None]
        rice = lo + (hi - lo) * u
        if water is not None:
            skyc = sky if sky is not None else None
            far = _arr(skyc if skyc is not None else L.sky[2])
            near = _arr(mix(L.sky[1], L.sky[0], 0.35))
            refl = far * (1.0 - v[..., None] ** 0.8) + near * v[..., None] ** 0.8
            wc = (refl * 0.5 + _arr(water) * 0.5) * 0.82 * (0.97 + 0.06 * rs.noise2(X / 120.0, Y / 1.4, seed + 9)[..., None])
            gl = rs.ss(0.9, 0.99, rs.noise2(X / 22.0, Y / 1.3, seed + 10)) * L.rim_k * (1.0 - 0.5 * v)
            wc = wc + _arr(L.sun) * gl[..., None] * 0.3
            amount = np.where(pid < wet * 0.3, 0.3, np.where(pid < wet * 1.2, 0.65, 1.0))
            m = rs.ss(1.0 - amount, 1.0 - amount + 0.22, tuft * 0.8 + 0.2 * rs.noise2(X / 3.0, Y / 2.0, seed + 7))
            # rice is thicker toward the back of a plot (it hides the water seen at a low angle)
            m = np.clip(m + (1.0 - fr) * 0.15 * (amount > 0.2), 0.0, 1.0)
            rgb = wc * (1.0 - m[..., None]) + rice * m[..., None]
        else:
            rgb = rice
        # bunds: a soft grassy line along each row's front edge, and between plots
        th = 0.05 + 0.05 * v
        b_row = rs.ss(th, th * 0.2, 1.0 - fr)
        thx = (3.0 + 4.0 * v) / seg_l
        b_col = rs.ss(thx, thx * 0.2, np.minimum(fu, 1.0 - fu)) * (1.0 - fr * 0.3)
        bm = np.clip(b_row + b_col * 0.8, 0.0, 1.0)
        bcol = _arr(bund) * (_arr(L.amb) * 0.5 + _arr(L.key) * 0.5)
        btop = _arr(mix(bund, col, 0.6)) * _arr(L.key) * 1.05
        bb = rs.ss(0.6, 0.2, (1.0 - fr) / th)[..., None]
        rgb = rgb * (1.0 - bm[..., None]) + (bcol * (1.0 - bb) + btop * bb) * bm[..., None]
        f = ((1.0 - v) ** 2.5 * 0.5)[..., None]
        rgb = rgb * (1.0 - f) + _arr(L.haze) * f
        put(np.clip(rgb, 0.0, 1.0), np.ones_like(v))

    return painter


def wind_light(F, top: float, bottom: float, a: float = 0.12, speed: float = 90.0, seed: int = 0) -> None:
    """Wind running through grass: broad soft bands of light moving over it, drawn live."""
    import skia
    from .core import sk
    from .paint import SCREEN
    l, _t, r, _b = F.view(100.0)
    c = F.c
    col = mix(F.light.rim, (1, 1, 1), 0.3)
    span = 900.0
    off = (speed * F.t) % span
    for k in range(int((r - l) / span) + 3):
        cx = l - span + k * span + off + 180.0 * (rs._hash2(np.array([k]), np.array([0]), seed)[0] - 0.5)
        w = 260.0
        sh = skia.GradientShader.MakeLinear([skia.Point(cx - w, 0), skia.Point(cx + w, 0)],
                                            [sk(col, 0.0), sk(col, a), sk(col, 0.0)], [0.0, 0.5, 1.0])
        p = skia.Paint(AntiAlias=True, Shader=sh, BlendMode=SCREEN)
        c.drawRect(skia.Rect.MakeLTRB(cx - w, top, cx + w, bottom), p)


def _stones(X, Y, seed: int, cell: float, p: float, r0: float, r1: float):
    """Scattered stones: for each pixel the stone of its grid cell, if that cell has one: (mask,
    up) where up says how far up the stone the pixel is (for its light)."""
    gx, gy = np.floor(X / cell).astype(np.int64), np.floor(Y / (cell * 0.45)).astype(np.int64)
    best = np.zeros(X.shape, dtype=np.float32)
    up = np.zeros(X.shape, dtype=np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            cx_, cy_ = gx + dx, gy + dy
            h0 = rs._hash2(cx_, cy_, seed)
            on = h0 < p
            px = (cx_ + rs._hash2(cx_, cy_, seed + 1)) * cell
            py = (cy_ + rs._hash2(cx_, cy_, seed + 2)) * cell * 0.45
            rr = r0 + (r1 - r0) * rs._hash2(cx_, cy_, seed + 3) ** 2
            ex = (X - px) / rr
            ey = (Y - py) / (rr * 0.55)
            d = 1.0 - np.sqrt(ex * ex + ey * ey)
            m = rs.ss(0.0, 0.15, d) * on
            better = m > best
            best = np.where(better, m, best)
            up = np.where(better, np.clip(-ey * 0.5 + 0.5, 0.0, 1.0), up)
    return best, up


def ground(L: Light, y: float, depth: float, seed: int, earth, grass, below: float = 160.0,
           res: float = 1.0, wet: float = 0.0, stone=None, stones: float = 0.25):
    """The path: its back edge at y, the trodden surface `depth` deep, then the bank falling away
    under grass for `below`."""

    def painter(c, xa, xb):
        top = y - 40.0
        X, Y, put = rs.field(c, xa, top, xb, y + depth + below, res)
        xs = X[0]
        back = y + 3.0 * (rs.noise2(xs / 50.0, 0.0, seed) - 0.5)
        front = y + depth + 6.0 * (rs.noise2(xs / 80.0, 1.0, seed + 1) - 0.5)
        on = (Y >= back[None, :]) & (Y < front[None, :])
        v = np.clip((Y - back[None, :]) / (front - back + 1e-3)[None, :], 0.0, 1.0)
        n = rs.fbm(X / 90.0, Y / 22.0, seed + 2, 4)
        ruts = (rs.ss(0.3, 0.42, v) * (1.0 - rs.ss(0.42, 0.55, v)) + rs.ss(0.68, 0.78, v) * (1.0 - rs.ss(0.78, 0.88, v)))
        ruts = ruts * (0.6 + 0.4 * rs.fbm(X / 200.0, 0.5, seed + 3, 2))
        e = _arr(earth) * (0.88 + 0.24 * n[..., None]) * (1.0 - 0.14 * ruts[..., None])
        k = 0.6 - v * 0.8 + (n - 0.5) * 0.5 - ruts * 0.3
        hi = e * _arr(L.key) * 1.02
        lo = e * _arr(L.amb) * 0.95
        u = np.clip((k + 1.0) * 0.5, 0.0, 1.0)[..., None]
        rgb = lo + (hi - lo) * u
        if stones > 0:
            st, sup = _stones(X, Y, seed + 4, 70.0, stones, 2.5, 7.0)
            stc = _arr(stone if stone is not None else mix(earth, (0.82, 0.8, 0.76), 0.55))
            s_hi = stc * _arr(L.key) * 1.05 + _arr(L.rim) * 0.05
            s_lo = stc * _arr(L.amb) * 0.8
            s_rgb = s_lo + (s_hi - s_lo) * sup[..., None]
            st = st * on
            rgb = rgb * (1.0 - st[..., None]) + s_rgb * st[..., None]
        if wet > 0:
            sky = _arr(L.sky[2])
            pud = rs.ss(0.6, 0.7, rs.fbm(X / 120.0, Y / 10.0, seed + 6, 3)) * wet
            rgb = rgb * (1.0 - pud[..., None] * 0.7) + sky * pud[..., None] * 0.7
        # grass along the back of the path and over the bank in front
        gb = rs.noise2(X / 2.6, Y / 9.0, seed + 7)
        tall = 6.0 + 18.0 * rs.fbm(X / 80.0, 0.5, seed + 8, 3) ** 1.5
        blade_back = (Y < back[None, :] + 2.0) & (Y > back[None, :] - tall * gb)
        bank = Y >= front[None, :] - 2.0 * gb
        gk = rs.noise2(X / 3.0, Y / 12.0, seed + 9) * 0.6 + rs.fbm(X / 40.0, Y / 30.0, seed + 10, 3) * 0.4
        gcol_hi = _arr(lit(L, grass, 0.9)) + _arr(L.rim) * 0.06
        gcol_lo = _arr(lit(L, grass, -0.8))
        bank_v = np.clip((Y - front[None, :]) / below, 0.0, 1.0)
        # the bank faces us, away from a low sun: mostly in its own shade, lit along its top
        gkk = np.clip(gk * 0.8 - bank_v * 1.4 + 0.1, 0.0, 1.0)[..., None]
        bank_rgb = gcol_lo * (1.0 - 0.45 * bank_v[..., None]) + (gcol_hi - gcol_lo) * gkk * 0.6
        fl = rs.ss(0.93, 0.96, rs.noise2(X / 3.2, Y / 3.2, seed + 11)) * (bank_v < 0.6) *             rs.ss(0.55, 0.7, rs.fbm(X / 220.0, 0.5, seed + 13, 2))
        fcol = np.where((rs.noise2(X / 40.0, Y / 40.0, seed + 12) > 0.5)[..., None],
                        _arr((0.98, 0.95, 0.86)), _arr((0.95, 0.78, 0.4)))
        bank_rgb = bank_rgb * (1.0 - fl[..., None] * 0.85) + fcol * _arr(L.key) * fl[..., None] * 0.85
        rgb = np.where(bank[..., None], bank_rgb, rgb)
        bb = np.clip((back[None, :] - Y) / (tall + 1e-3), 0.0, 1.0)
        rgb = np.where(blade_back[..., None], gcol_lo + (gcol_hi - gcol_lo) * (0.3 + 0.7 * bb[..., None]), rgb)
        alpha = (on | bank | blade_back).astype(np.float32)
        put(np.clip(rgb, 0.0, 1.0), alpha)

    return painter


def fringe(L: Light, ybase: float, height: float, seed: int, col, res: float = 1.0,
           dark: float = 0.75, gap=None):
    """A foreground of tall grass along the bottom of the picture, in shadow against the light,
    the tips of the blades catching it; a few seed heads. gap: (x0, x1) world range where the
    grass stays low (so a figure behind it shows)."""

    def painter(c, xa, xb):
        top = ybase - height * 1.1
        X, Y, put = rs.field(c, xa, top, xb, ybase + 200.0, res)
        dens = np.zeros_like(X)
        tipk = np.zeros_like(X)
        xs = X[0]
        step = 3.6
        i0, i1 = int(math.floor((xa - 80) / step)), int(math.ceil((xb + 80) / step))
        idx = np.arange(i0, i1)
        h1 = rs._hash2(idx, np.zeros_like(idx), seed)
        h2 = rs._hash2(idx, np.ones_like(idx), seed)
        h3 = rs._hash2(idx, np.full_like(idx, 2), seed)
        clump = rs.fbm(idx * step / 160.0, 0.5, seed + 9, 3)
        for j, i in enumerate(idx):
            if h1[j] > 0.7 + 0.3 * clump[j]:
                continue
            bx = i * step + step * h2[j]
            hb = height * (0.25 + 0.75 * h3[j] ** 1.3) * (0.55 + 0.6 * clump[j])
            if gap is not None and gap[0] < bx < gap[1]:
                hb *= 0.35
            lean = (h1[j] - 0.3) * 0.8
            wb = 2.5 + 4.5 * h2[j]
            j0 = int(np.searchsorted(xs, bx - wb - abs(lean) * hb - 4))
            j1 = int(np.searchsorted(xs, bx + wb + abs(lean) * hb + 4))
            if j1 <= j0:
                continue
            Xs, Ys = X[:, j0:j1], Y[:, j0:j1]
            u = np.clip((ybase - Ys) / hb, 0.0, 1.0)
            cx = bx + lean * hb * u * u
            half = wb * (1.0 - u) ** 0.9
            blade = rs.ss(-0.7, 0.5, half - np.abs(Xs - cx)) * (u < 1.0)
            dens[:, j0:j1] = np.maximum(dens[:, j0:j1], blade)
            tipk[:, j0:j1] = np.maximum(tipk[:, j0:j1], blade * u)
        mass = rs.ss(0.0, 40.0, Y - ybase + 40.0 * rs.fbm(X / 70.0, 0.3, seed + 3, 3))
        dens = np.maximum(dens, mass)
        lo = _arr(shade(lit(L, col, -1.0), -0.16 * dark, 1.0 - 0.2 * dark))
        md = _arr(shade(lit(L, col, -0.6), -0.05 * dark))
        hi = _arr(mix(lit(L, col, 0.6), L.rim, 0.45))
        k = (tipk ** 1.6)[..., None]
        var = rs.fbm(X / 90.0, Y / 120.0, seed + 5, 2)[..., None]
        rgb = (lo * (0.85 + 0.3 * var) + (md - lo) * np.clip(k * 1.8, 0.0, 1.0) * 0.7
               + (hi - md) * np.clip(k * 1.6 - 0.6, 0.0, 1.0) * L.rim_k * 1.3)
        put(np.clip(rgb, 0.0, 1.0), dens)

    return painter
