"""bc.kit.flora: painted trees, bushes and flowers, side on.

A tree is a sprite (painted once per light and kept): a trunk and branches as tapered strokes lit
on the side of the light, and a crown of leaf clumps painted as a density field: clumps are soft
round masses whose edge the noise breaks into leaves; each pixel is lit by how little foliage lies
between it and the light (the blurred density sampled toward the sun), so a crown is bright on its
sunny shoulder, deep inside, and every clump carries its own small shadow.

    spr = tree(F, "camphor", 520.0, seed=4, L=LIGHTS["dawn"])
    F.blit(spr, x, ground_y, skew=sway(F.t, 4))
"""
from __future__ import annotations

import math

import numpy as np
import skia
from scipy.ndimage import gaussian_filter, shift as nd_shift

from . import raster as rs
from .core import clamp, hexc, mix, rnd, shade, sk
from .light import Light, lit

__all__ = ["tree", "bush", "sway", "KINDS", "flowers", "reeds"]

# kind: crown width / height, crown start (share of the height), clump size, trunk share, spread
KINDS = {
    "camphor": dict(w=1.45, base=0.42, clump=0.17, trunk=0.055, spread=0.95, leaf="#4E7A3A",
                    bark="#5E4A3C", depth=4),
    "round": dict(w=0.85, base=0.42, clump=0.2, trunk=0.045, spread=0.7, leaf="#55813E",
                  bark="#5A4636", depth=3),
    "poplar": dict(w=0.32, base=0.18, clump=0.12, trunk=0.03, spread=0.25, leaf="#5C8A44",
                   bark="#857868", depth=3),
    "ginkgo": dict(w=0.62, base=0.3, clump=0.14, trunk=0.04, spread=0.45, leaf="#E2B33E",
                   bark="#5B4A3E", depth=3),
    "maple": dict(w=1.1, base=0.36, clump=0.15, trunk=0.04, spread=0.85, leaf="#C8502E",
                  bark="#4E3A32", depth=4),
    "pine": dict(w=1.0, base=0.3, clump=0.11, trunk=0.045, spread=0.9, leaf="#3E5E40",
                 bark="#5A4234", depth=3),
    "willow": dict(w=1.1, base=0.3, clump=0.1, trunk=0.05, spread=0.8, leaf="#86A458",
                   bark="#5E5040", depth=3),
}


def sway(t: float, seed: int, amp: float = 0.012, rate: float = 0.6) -> float:
    """The skew of a tree's sprite in the wind (a function of t)."""
    return amp * (math.sin(t * rate * 2.1 + seed * 1.7) * 0.7 + math.sin(t * rate * 3.7 + seed) * 0.3)


def _branches(seed, x0, y0, ang, ln, wd, depth, spread, out, tips, k=0):
    """Branches from (x0, y0) at angle ang (0 straight up, + to the right), recursively."""
    x1 = x0 + math.sin(ang) * ln
    y1 = y0 - math.cos(ang) * ln
    out.append((x0, y0, x1, y1, wd, wd * 0.68))
    if depth == 0:
        tips.append((x1, y1, ang))
        return
    n = 2 if rnd(seed, 40 + k) < 0.55 else 3
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, n - 1)
        a = ang * 0.55 + spread * u * (0.8 + 0.4 * rnd(seed, 60 + k * 5 + i)) + 0.25 * (rnd(seed, 80 + k * 5 + i) - 0.5)
        f = 0.66 + 0.18 * rnd(seed, 100 + k * 5 + i)
        _branches(seed, x1, y1, a, ln * f, wd * 0.62, depth - 1, spread * 0.85, out, tips, k * 3 + i + 1)


def _limb_path(x0, y0, x1, y1, w0, w1) -> skia.Path:
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    pa = skia.Path()
    pa.moveTo(x0 + nx * w0 / 2, y0 + ny * w0 / 2)
    pa.lineTo(x1 + nx * w1 / 2, y1 + ny * w1 / 2)
    pa.lineTo(x1 - nx * w1 / 2, y1 - ny * w1 / 2)
    pa.lineTo(x0 - nx * w0 / 2, y0 - ny * w0 / 2)
    pa.close()
    pa.addCircle(x1, y1, w1 / 2)
    return pa


def _paint_wood(c, segs, bark, L: Light, snow: float = 0.0):
    lx = 1.0 if L.side >= 0 else -1.0
    dark = lit(L, bark, -0.8)
    mid = lit(L, bark, -0.1)
    hi = mix(lit(L, bark, 0.9), L.rim, 0.2)
    p = skia.Paint(AntiAlias=True, Color=sk(dark))
    for x0, y0, x1, y1, w0, w1 in segs:
        c.drawPath(_limb_path(x0, y0, x1, y1, w0, w1), p)
    p = skia.Paint(AntiAlias=True, Color=sk(mid))
    for x0, y0, x1, y1, w0, w1 in segs:
        c.drawPath(_limb_path(x0 + lx * w0 * 0.12, y0, x1 + lx * w1 * 0.12, y1, w0 * 0.7, w1 * 0.7), p)
    p = skia.Paint(AntiAlias=True, Color=sk(hi, 0.8))
    for x0, y0, x1, y1, w0, w1 in segs:
        if w0 > 1.5:
            c.drawPath(_limb_path(x0 + lx * w0 * 0.32, y0, x1 + lx * w1 * 0.32, y1, w0 * 0.22, w1 * 0.22), p)
    if snow > 0:
        p = skia.Paint(AntiAlias=True, Color=sk(mix(lit(L, (0.96, 0.97, 1.0), 0.6), L.rim, 0.15), 0.9 * snow))
        for x0, y0, x1, y1, w0, w1 in segs:
            if abs(x1 - x0) > abs(y1 - y0) * 0.35:
                c.drawPath(_limb_path(x0, y0 - w0 * 0.45, x1, y1 - w1 * 0.45, w0 * 0.55, w1 * 0.5), p)


# the crown's envelope: (centre height, half width, half height) in units of the tree's height
_ENV = {"camphor": (0.66, 0.74, 0.32), "round": (0.64, 0.4, 0.34), "ginkgo": (0.6, 0.3, 0.4),
        "maple": (0.62, 0.55, 0.36), "poplar": (0.55, 0.15, 0.45), "pine": (0.6, 0.45, 0.4),
        "willow": (0.62, 0.5, 0.36)}


def _crown_clumps(kind, seed, H, Wc, base_y, tips, cr):
    """Clump centres and radii (the trunk's foot at the origin, the tree H tall): clumps along the
    outline of the crown's envelope (so its silhouette is a lumpy dome), others filling it, and one
    at each branch tip that lies inside it (so the branches lead into the leaves)."""
    out = []
    cy0, ex, ey = _ENV.get(kind, (0.62, 0.45, 0.34))
    cy, rx, ry = -cy0 * H, ex * H, ey * H
    if kind == "pine":
        for i, (x, y, a) in enumerate(tips):
            out.append((x, y, cr * (0.9 + 0.5 * rnd(seed, 300 + i)), 0.5))
            out.append((x - math.sin(a) * cr * 0.8, y + cr * 0.15, cr * 0.8, 0.45))
        return out
    if kind == "willow":
        for i, (x, y, a) in enumerate(tips):
            for j in range(4):
                out.append((x + (j - 1.5) * cr * 0.45, y + j * cr * 0.7, cr * 0.7, 1.7))
        return out
    n_out = int(10 + 14 * ex / 0.5)
    for i in range(n_out):
        a = math.pi * (1.08 + 0.84 * (i + 0.5 * rnd(seed, 400 + i)) / n_out)
        bump = 0.86 + 0.2 * rnd(seed, 420 + i)
        x = math.cos(a) * rx * bump
        y = cy + math.sin(a) * ry * bump
        out.append((x, y, cr * (0.8 + 0.45 * rnd(seed, 440 + i)), 0.88))
    n_in = int(8 + 10 * ex / 0.5)
    for i in range(n_in):
        u, v = rnd(seed, 500 + i) * 2 - 1, rnd(seed, 700 + i) * 2 - 1
        if u * u + v * v > 1.0:
            continue
        out.append((u * rx * 0.75, cy + v * ry * 0.7, cr * (0.9 + 0.5 * rnd(seed, 900 + i)), 0.9))
    for i, (x, y, a) in enumerate(tips):
        if ((x / rx) ** 2 + ((y - cy) / ry) ** 2) < 1.1:
            out.append((x, y, cr * (0.7 + 0.3 * rnd(seed, 300 + i)), 0.9))
    return out


def _foliage(c, clumps, seed, leaf, L: Light, box, autumn=None, blossom: float = 0.0, cover: float = 1.0,
             leaf_px: float = 6.0, snow: float = 0.0, gold: float = 0.0):
    """Paint the crown's clumps inside box (l, t, r, b) world units. Each clump is a ball of leaves:
    lit on its own sunny side (its own normal), and darkened where other foliage lies between it
    and the light; its edge breaks into leaves. Clumps are painted back to front (the ones lower
    and further from the light first), so the front clumps' lit tops overlap the ones behind."""
    l, t, r, b = box
    X, Y, put = rs.field(c, l, t, r, b)
    s = rs.dev_scale(c)
    h_px, w_px = X.shape
    lx, ly = L.side, -(0.3 + 0.7 * L.height)
    ln = math.hypot(lx, ly) or 1.0
    lx, ly = lx / ln, ly / ln
    alpha = np.zeros(X.shape, dtype=np.float32)
    shadeK = np.zeros(X.shape, dtype=np.float32)
    # the whole crown's density, for the shadow foliage casts on foliage
    D = np.zeros(X.shape, dtype=np.float32)
    for (cx, cy, rr, sq) in clumps:
        j0 = max(0, int((cx - 2.2 * rr - l) * s))
        j1 = min(w_px, int((cx + 2.2 * rr - l) * s) + 1)
        i0 = max(0, int((cy - 2.2 * rr * sq - t) * s))
        i1 = min(h_px, int((cy + 2.2 * rr * sq - t) * s) + 1)
        if j1 <= j0 or i1 <= i0:
            continue
        dx = (X[i0:i1, j0:j1] - cx) / rr
        dy = (Y[i0:i1, j0:j1] - cy) / (rr * sq)
        D[i0:i1, j0:j1] += np.clip(1.0 - (dx * dx + dy * dy), 0.0, 1.0)
    cr = float(np.median([q[2] for q in clumps])) if clumps else 20.0
    sig = max(1.0, cr * s * 0.6)
    blur = gaussian_filter(D, sig)
    off = cr * s * 1.1
    occl = nd_shift(blur, (-ly * off, -lx * off), order=1, mode="constant", cval=0.0)
    # leaf texture: fractal noise on a turned grid (one octave of value noise shows its lattice)
    ca, sa = 0.8, 0.6
    U, V = (X * ca - Y * sa) / leaf_px, (X * sa + Y * ca) / leaf_px
    nf = rs.fbm(U, V, seed + 1, 3, 0.55)
    nf2 = rs.fbm(U * 1.9 + 7.0, V * 1.9, seed + 2, 2, 0.5)
    order = sorted(range(len(clumps)), key=lambda i: (clumps[i][1] * -ly + clumps[i][0] * -lx))
    for i in order:
        cx, cy, rr, sq = clumps[i]
        j0 = max(0, int((cx - 1.4 * rr - l) * s))
        j1 = min(w_px, int((cx + 1.4 * rr - l) * s) + 1)
        i0 = max(0, int((cy - 1.4 * rr * sq - t) * s))
        i1 = min(h_px, int((cy + 1.4 * rr * sq - t) * s) + 1)
        if j1 <= j0 or i1 <= i0:
            continue
        dx = (X[i0:i1, j0:j1] - cx) / rr
        dy = (Y[i0:i1, j0:j1] - cy) / (rr * sq)
        rad = np.sqrt(dx * dx + dy * dy)
        # the clump's outline breaks into leaves
        edge_n = (nf[i0:i1, j0:j1] - 0.5) * 0.9 + (nf2[i0:i1, j0:j1] - 0.5) * 0.45
        m = rs.ss(0.06, -0.04, rad - 1.0 + edge_n)
        if cover < 1.0:
            m = m * rs.ss(1.0 - cover - 0.1, 1.0 - cover + 0.1, nf2[i0:i1, j0:j1])
        nz = np.sqrt(np.clip(1.0 - rad * rad, 0.0, 1.0))
        lam = (dx * lx + dy * ly) * 0.9 + nz * 0.45
        k = np.clip(lam * 0.9 + 0.22, 0.0, 1.0) * (1.0 - 0.6 * np.clip(occl[i0:i1, j0:j1] - 0.45, 0.0, 1.0))
        # each clump's own underside in shadow where it lies on the clump behind
        k = k * (1.0 - 0.45 * rs.ss(0.2, 0.95, dy * -ly + dx * -lx))
        k = np.clip(k + (nf[i0:i1, j0:j1] - 0.5) * 0.45, 0.0, 1.0)
        a0 = alpha[i0:i1, j0:j1]
        shadeK[i0:i1, j0:j1] = shadeK[i0:i1, j0:j1] * (1.0 - m) + k * m
        alpha[i0:i1, j0:j1] = a0 + (1.0 - a0) * m
    base = np.asarray(leaf, dtype=np.float32)
    if autumn is not None:
        p = rs.ss(0.4, 0.6, rs.fbm(X / (cr * 2.5), Y / (cr * 2.5), seed + 21, 3))[..., None]
        base = base * (1.0 - p) + np.asarray(autumn, dtype=np.float32) * p
    if gold > 0:
        base = base * (1.0 - gold) + np.asarray(hexc("#E6B640"), dtype=np.float32) * gold
    key = np.asarray(L.key, dtype=np.float32)
    amb = np.asarray(L.amb, dtype=np.float32)
    rim = np.asarray(L.rim, dtype=np.float32)
    lo = base * amb * 0.62
    md = base * (amb * 0.45 + key * 0.55)
    hi = base * key * 1.12 + rim * 0.1
    u = shadeK[..., None]
    rgb = np.where(u < 0.5, lo + (md - lo) * (u / 0.5), md + (hi - md) * ((u - 0.5) / 0.5))
    if blossom > 0:
        bl = rs.ss(0.72, 0.8, rs.noise2(X / (leaf_px * 0.9), Y / (leaf_px * 0.9), seed + 11)) * blossom
        pink = np.asarray(hexc("#F4C6D2"), dtype=np.float32) * (key * 0.6 + 0.4 * u)
        rgb = rgb * (1.0 - bl[..., None]) + pink * bl[..., None]
    if snow > 0:
        top_k = rs.ss(0.55, 0.75, shadeK) * snow
        sw = np.asarray(lit(L, (0.95, 0.96, 1.0), 0.7), dtype=np.float32)
        rgb = rgb * (1.0 - top_k[..., None]) + sw * top_k[..., None]
    put(np.clip(rgb, 0.0, 1.0), alpha)


def _tree_geom(kind: str, H: float, seed: int, lean: float):
    """The wood (segments), the crown's clumps and the crown's box, scaled so the crown's top is H
    above the trunk's foot."""
    K = KINDS[kind]
    segs, tips = [], []
    tw = 0.055 * K["trunk"] / 0.055
    h0 = K["base"] * (1.25 if kind != "poplar" else 1.0)
    segs.append((0.0, 0.0, lean * h0, -h0, tw * 1.3, tw))
    ln = {"poplar": 0.32, "willow": 0.28, "camphor": 0.24}.get(kind, 0.26)
    _branches(seed, lean * h0, -h0, lean * 0.5, ln, tw * 0.95, K["depth"], K["spread"], segs, tips)
    cr = K["clump"]
    clumps = _crown_clumps(kind, seed, 1.0, K["w"], -K["base"], tips, cr)
    tips = [q for q in tips]
    top = min(min(y - r * sq * 1.2 for _x, y, r, sq in clumps), min(y for _x, y, _a in tips) - cr)
    k = H / max(1e-3, -top)
    segs = [tuple(v * k for v in sg) for sg in segs]
    clumps = [(x * k, y * k, r * k, sq) for x, y, r, sq in clumps]
    tips = [(x * k, y * k, a) for x, y, a in tips]
    l = min(x - r * 2.0 for x, _y, r, _sq in clumps)
    r_ = max(x + r * 2.0 for x, _y, r, _sq in clumps)
    t = min(y - r * sq * 2.0 for _x, y, r, sq in clumps)
    b = max(y + r * sq * 2.0 for _x, y, r, sq in clumps)
    return segs, clumps, tips, (l, t, r_, b), cr * k


def tree(F, kind: str, H: float, seed: int = 0, L: Light | None = None, leaf=None, bark=None,
         autumn=None, blossom: float = 0.0, cover: float = 1.0, snow: float = 0.0, gold: float = 0.0,
         bare: bool = False, res: float = 1.0, lean: float = 0.0):
    """A tree sprite about H world units tall, its anchor at the foot of the trunk."""
    L = L or F.light
    K = KINDS[kind]
    leaf = hexc(leaf) if leaf is not None else hexc(K["leaf"])
    bark = hexc(bark) if bark is not None else hexc(K["bark"])
    segs, clumps, tips, box, cr = _tree_geom(kind, H, seed, lean)
    l, t, r, b = box
    l, r = min(l, -H * 0.1), max(r, H * 0.1)
    b = max(b, 4.0)
    w, h = r - l, b - t

    def paint(c):
        if bare:
            _paint_wood(c, segs, bark, L, snow)
            return
        # under leaves the finest twigs would poke out of the crown: draw only the limbs
        wmin = min(sg[4] for sg in segs)
        _paint_wood(c, [sg for sg in segs if sg[4] > wmin * 1.3], bark, L, 0.0)
        _foliage(c, clumps, seed, leaf, L, box, autumn, blossom, cover, max(1.5, cr * 0.16), snow, gold)

    return F.sprite(("tree", kind, round(H), seed, L, leaf, bark, autumn, round(blossom, 2), round(cover, 2),
                     round(snow, 2), round(gold, 2), bare, round(lean, 3)),
                    w, h, paint, ox=-l, oy=-t, res=res)


def bush(F, w: float, h: float, seed: int = 0, L: Light | None = None, leaf=None, flowers=None,
         res: float = 1.0):
    """A low bush sprite, w by h, its anchor at the middle of its foot."""
    L = L or F.light
    leaf = hexc(leaf) if leaf is not None else hexc("#4F7A3A")
    cr = h * 0.36

    def paint(c):
        clumps = []
        n = 4 + int(w / (cr * 1.1))
        for i in range(n):
            u = (i + 0.5) / n
            x = (u - 0.5) * w * 0.85
            y = -cr * (0.75 + 0.9 * math.sin(math.pi * u) * (0.6 + 0.4 * rnd(seed, i)))
            clumps.append((x, y, cr * (0.8 + 0.4 * rnd(seed, 50 + i)), 0.85))
        _foliage(c, clumps, seed, leaf, L, (-w / 2 - cr, -h - cr, w / 2 + cr, cr * 0.3), None,
                 0.0, 1.0, max(1.5, cr * 0.2))
        if flowers is not None:
            for i in range(int(w / 5)):
                fx = (rnd(seed, 200 + i) - 0.5) * w * 0.85
                fy = -h * (0.2 + 0.7 * rnd(seed, 300 + i))
                p = skia.Paint(AntiAlias=True, Color=sk(lit(L, hexc(flowers), 0.6), 0.9))
                c.drawCircle(fx, fy, max(0.8, h * 0.035), p)

    return F.sprite(("bush", round(w), round(h), seed, L, leaf, flowers), w + cr * 2.4, h + cr * 1.6, paint,
                    ox=w / 2 + cr * 1.2, oy=h + cr * 1.2, res=res)


def flowers(c, L: Light, X, Y, cols, size: float = 2.0, seed: int = 0) -> None:
    """Small flower heads (painted dots with a lit side) at world points."""
    from .paint import dabs
    n = len(X)
    if n == 0:
        return
    cl = [lit(L, hexc(cols[i % len(cols)]), 0.6) for i in range(n)]
    dabs(c, X, Y, size, size * 0.8, 0.0, cl, 0.95)
    dabs(c, np.asarray(X) + L.side * size * 0.3, np.asarray(Y) - size * 0.3, size * 0.45, size * 0.4, 0.0,
         mix(L.rim, (1, 1, 1), 0.4), 0.5)


def reeds(c, L: Light, x0: float, x1: float, y: float, h: float, seed: int, col, n_per: float = 0.08,
          t: float = 0.0, wind: float = 1.0) -> None:
    """A stand of reeds or tall grass drawn live (they move): thin curved strokes."""
    n = int((x1 - x0) * n_per)
    lo = lit(L, col, -0.6)
    hi = mix(lit(L, col, 0.9), L.rim, 0.25)
    pa_lo, pa_hi = skia.Path(), skia.Path()
    for i in range(n):
        x = x0 + (x1 - x0) * rnd(seed, i)
        hh = h * (0.5 + 0.5 * rnd(seed, i + 999))
        bendk = (0.15 + 0.1 * math.sin(t * 1.3 * wind + x * 0.01 + i)) * hh
        pa = pa_hi if rnd(seed, i + 3333) < 0.35 else pa_lo
        pa.moveTo(x, y)
        pa.quadTo(x + bendk * 0.3, y - hh * 0.6, x + bendk, y - hh)
    p = skia.Paint(AntiAlias=True, Color=sk(lo, 0.9), Style=skia.Paint.kStroke_Style, StrokeWidth=max(0.8, h * 0.02),
                   StrokeCap=skia.Paint.kRound_Cap)
    c.drawPath(pa_lo, p)
    p.setColor(sk(hi, 0.85))
    c.drawPath(pa_hi, p)
    _ = clamp, shade
