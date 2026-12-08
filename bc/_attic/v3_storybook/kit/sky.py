"""bc.kit.sky: the sky's wash, the sun and its halo, painted clouds, stars and the moon.

The sky lies in layer 0 (it does not pan; a tilt moves it with everything else). Clouds are
sprites painted once, lit from the side the sun is on: the edge that faces it warm and bright, the
far side in the cool of the air, so a dawn sky has pink undersides and blue tops.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import TAU, clamp, htab, mix, rnd, shade
from .light import Light
from scipy.ndimage import gaussian_filter, shift as nd_shift

from . import raster
from .paint import ADD, SCREEN, dabs, glow, lin, rad

__all__ = ["sky_wash", "sun", "cloud", "clouds", "stars", "moon", "horizon_glow"]


def sky_wash(F, y0: float, y1: float, L: Light | None = None, x0: float = -3000.0,
             x1: float = 5000.0, mid: float = 0.55) -> None:
    """The sky from y0 (its top colour) to y1 (the horizon), in the current layer."""
    L = L or F.light
    c = F.c
    P = np.array([[x0, y0 - 2000.0], [x1, y0 - 2000.0], [x1, y1 + 600.0], [x0, y1 + 600.0]])
    lin(c, P, (0.0, y0), (0.0, y1), [L.sky[0], L.sky[0], L.sky[1], L.sky[2], L.sky[2]],
        [0.0, 0.02, mid, 0.985, 1.0])


def horizon_glow(F, x: float, y: float, w: float, h: float, col, a: float = 0.6) -> None:
    """The bright band low over the horizon on the sun's side."""
    glow(F.c, x, y, w, col, a, SCREEN, 1.6, sy=h / w)


def sun(F, x: float, y: float, r: float, L: Light | None = None, a: float = 1.0,
        disc: float = 1.0) -> None:
    """The sun: a disc of radius r and its halo (several sizes of glow)."""
    L = L or F.light
    c = F.c
    col = L.sun
    glow(c, x, y, r * 26.0, mix(col, L.sky[2], 0.3), 0.32 * a, SCREEN, 1.8)
    glow(c, x, y, r * 10.0, col, 0.45 * a, SCREEN, 2.2)
    glow(c, x, y, r * 3.2, mix(col, (1, 1, 1), 0.4), 0.7 * a, SCREEN, 1.6)
    if disc > 0:
        c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=_sk(mix(col, (1, 1, 1), 0.65), a * disc),
                                         MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,
                                                                             r * 0.12)))


def _sk(col, a):
    from .core import sk
    return sk(col, clamp(a))


# ---------------------------------------------------------------------------------------------
# clouds
# ---------------------------------------------------------------------------------------------
def _cloud_lobes(seed: int, w: float, h: float, kind: str):
    """The round masses a cloud is built of: (cx, cy, rx, ry) in world units, (0, 0) the top left
    of a w x h box whose bottom is the cloud's base."""
    out = []
    if kind == "cumulus":
        n = 14 + int(rnd(seed, 1) * 8)
        for i in range(n):
            u = 0.12 + 0.76 * rnd(seed, 10 + i)
            bump = math.sin(math.pi * u) ** 1.1
            r = h * (0.1 + 0.2 * bump) * (0.65 + 0.6 * rnd(seed, 20 + i))
            cy = h * 0.86 - r * 0.7 - h * 0.5 * bump * rnd(seed, 30 + i) ** 0.8
            out.append((u * w, cy, r * 1.15, r))
    else:
        n = 16 + int(rnd(seed, 2) * 10)
        for i in range(n):
            u = 0.08 + 0.84 * rnd(seed, 40 + i)
            env = math.sin(math.pi * u) ** 0.7
            r = h * (0.12 + 0.2 * env) * (0.6 + 0.7 * rnd(seed, 50 + i))
            cy = h * (0.7 - 0.28 * env * rnd(seed, 60 + i))
            out.append((u * w, cy, r * (1.5 + 1.3 * rnd(seed, 70 + i)), r))
    return out


def cloud(F, key, w: float, h: float, kind: str = "cumulus", L: Light | None = None,
          lx: float = -0.7, ly: float = -0.7, seed: int = 0, body=None, lit=None, rim=None,
          res: float = 1.0):
    """A painted cloud sprite, its masses within w x h world units (plus a margin), its anchor at
    the middle of its base. (lx, ly): the way toward the light (y down; a dawn sun below the clouds
    is ly > 0). Its body is the sky's own colour deepened, its lit side the sun's, so it sits in
    the sky instead of on it."""
    L = L or F.light
    body = body or mix(L.sky[0], L.sky[1], 0.6)
    lit = lit or mix(L.sun, L.sky[2], 0.3)
    rim = rim or mix(L.sun, (1.0, 1.0, 1.0), 0.55)
    pad = h * 0.4

    def paint(c):
        s = raster.dev_scale(c)
        X, Y, put = raster.field(c, -w / 2 - pad, -h - pad, w / 2 + pad, pad * 0.5)
        lobes = [(x - w / 2, y - h, rx, ry) for x, y, rx, ry in _cloud_lobes(seed, w, h, kind)]
        nz = raster.fbm(X / 26.0, Y / 13.0, seed, 4)
        al, k = raster.puffs(X, Y, lobes, lx, ly, s, noise=nz, amp=0.6, soft=0.18, occ=0.8)
        # a flat, soft underside for a bank of cloud
        if kind != "cumulus":
            al = al * raster.ss(h * 0.02, -h * 0.12, Y + h * 0.12)
        tex = raster.fbm(X / 40.0, Y / 11.0, seed + 3, 3)
        k = np.clip(k + (tex - 0.5) * 0.3, 0.0, 1.0)
        rgb = raster.colorize(k, [shade(body, -0.05), body, mix(body, lit, 0.6), lit, rim],
                              [0.0, 0.3, 0.6, 0.85, 1.0])
        put(rgb, al * 0.95)

    return F.sprite(("cloud", key, kind, seed, round(w), round(h), round(lx, 2), round(ly, 2), body, lit),
                    w + 2 * pad, h + pad * 1.5, paint, ox=w / 2 + pad, oy=h + pad, res=res)


def clouds(F, items, L: Light | None = None, lx: float = -0.7, ly: float = -0.7, drift: float = 4.0,
           a: float = 1.0, **kw) -> None:
    """Several clouds [(x, y, w, h, kind, seed)] drifting `drift` world units a second."""
    for x, y, w, h, kind, seed in items:
        spr = cloud(F, "c", w, h, kind, L, lx, ly, seed, **kw)
        F.blit(spr, x + drift * F.t, y, a)


# ---------------------------------------------------------------------------------------------
# night
# ---------------------------------------------------------------------------------------------
def stars(F, n: int, x0: float, x1: float, y0: float, y1: float, a: float = 1.0, seed: int = 0,
          col=(1.0, 0.98, 0.92)) -> None:
    """Stars twinkling slowly; a few bigger ones with a soft halo."""
    if a <= 0.01:
        return
    i = np.arange(n)
    X = x0 + htab(i, 73, seed) * (x1 - x0)
    Y = y0 + htab(i, 151, seed + 1) ** 1.4 * (y1 - y0)
    big = htab(i, 211, seed + 2)
    tw = 0.65 + 0.35 * np.sin(F.t * (0.7 + 1.6 * htab(i, 97, seed + 3)) + TAU * htab(i, 31, seed + 4))
    R = 0.8 + 1.6 * big ** 6
    A = a * tw * (0.35 + 0.65 * big ** 2)
    dabs(F.c, X, Y, R, R, 0.0, col, A, levels=8)
    for j in np.nonzero(big > 0.97)[0][:12]:
        glow(F.c, float(X[j]), float(Y[j]), 14.0, col, 0.35 * a * float(tw[j]), ADD, 2.5)


def moon(F, x: float, y: float, r: float, a: float = 1.0, col=(0.98, 0.96, 0.88)) -> None:
    c = F.c
    glow(c, x, y, r * 9.0, mix(col, (0.6, 0.7, 1.0), 0.4), 0.25 * a, SCREEN, 2.0)
    glow(c, x, y, r * 2.5, col, 0.35 * a, SCREEN, 1.6)
    disc = skia.Path()
    disc.addCircle(x, y, r)
    c.drawPath(disc, skia.Paint(AntiAlias=True, Color=_sk(col, a)))
    rad(c, disc, x + r * 0.3, y + r * 0.2, r * 1.3, [(0.85, 0.84, 0.8), (0.85, 0.84, 0.8)], None,
        [0.0, 0.25 * a])
