"""bc.book.pencil: the hand of the picture book. Lines, loops, washes of colour, hatching.

    line(F, A((100, 700), (600, 690)), 2.4, seed=5)          # a pencil line through world points
    loop(F, ellipse(400, 500, 60), 2.2, seed=6)              # a closed shape drawn in one go
    wash(F, body, col, seed=7)                               # a colour wash inside a shape

The rules of the hand:

  * a line is never straight: a slow wobble that belongs to the drawing (keyed by the line's own
    arc length in world units, so it moves and zooms with what it draws), and, for things that are
    alive, a small boil: the line is redrawn on twos and trembles by a third of a pixel;
  * a line has pressure: it tapers in and out and breathes along its length; closed shapes are drawn
    as one stroke that overruns its start a little, the way a hand closes a circle;
  * colour is a wash laid inside the line, not quite meeting it, a little darker where it dries at
    its edge and lighter toward the light;
  * widths are world units (a camera that pushes in sees a thicker line); under a floor of about a
    screen pixel a line keeps the floor width and fades instead of thinning out.
"""
from __future__ import annotations

import math

import numpy as np
import skia
from scipy.ndimage import gaussian_filter

from mv.engine.prims import hash01

from .canvas import INK, Frame, dev_path
from .core import TAB, clamp, normals, resample, rnd, shade, sk, smooth, vn

__all__ = ["line", "loop", "fill", "wash", "hatch", "dot", "shadow", "glow", "LINE_FLOOR"]

LINE_FLOOR = 0.9           # screen px (1080p): a line is never drawn thinner than this, it fades instead
BOIL_PX = 0.32             # screen px of boil for a line that is alive
_CAP = np.array([[math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)] for q in (0.5, 0.0, -0.5)])
_CACHE: dict = {}


def _grain_shader(grain: float):
    """The paper's tooth as an alpha-only shader fixed to the screen (pencil skips the pits): a paint
    with this shader draws its colour through it. grain 0 is a solid line, 1 the full tooth."""
    q = round(clamp(grain) * 20) / 20
    key = ("pgrain", q)
    sh = _CACHE.get(key)
    if sh is None:
        n = 384
        g = gaussian_filter(hash01(np.arange(n * n), 91).reshape(n, n), 0.7, mode="wrap")
        g = (g - g.mean()) / (g.std() + 1e-9)
        cov = 1.0 - q * (1.0 - np.clip(0.78 + 0.24 * g, 0.0, 1.0))
        arr = np.ascontiguousarray((cov * 255 + 0.5).astype(np.uint8))
        img = skia.Image.frombytes(arr.tobytes(), (n, n), skia.kAlpha_8_ColorType)
        sh = _CACHE[key] = img.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions())
    return sh


def _pigment() -> skia.Image:
    """A tile of watercolour pigment as a multiply image (white = untouched): soft blotches where the
    wash pooled and dried, granulation where pigment settled in the paper. Tileable, made once."""
    img = _CACHE.get("pigment")
    if img is None:
        n = 512
        w = hash01(np.arange(n * n), 93).reshape(n, n)
        blot = gaussian_filter(w, 22.0, mode="wrap")
        blot = (blot - blot.mean()) / (blot.std() + 1e-9)
        mid = gaussian_filter(hash01(np.arange(n * n), 94).reshape(n, n), 5.0, mode="wrap")
        mid = (mid - mid.mean()) / (mid.std() + 1e-9)
        gran = gaussian_filter(hash01(np.arange(n * n), 95).reshape(n, n), 0.9, mode="wrap")
        gran = (gran - gran.mean()) / (gran.std() + 1e-9)
        v = 1.0 - 0.035 - 0.030 * np.clip(blot, -2, 2) - 0.014 * mid - 0.012 * np.clip(gran, -2.5, 2.5)
        v = np.clip(v, 0.82, 1.0)
        a = np.empty((n, n, 4), dtype=np.uint8)
        a[..., 0] = a[..., 1] = a[..., 2] = np.clip(v * 255 + 0.5, 0, 255).astype(np.uint8)
        a[..., 3] = 255
        img = _CACHE["pigment"] = skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType)
    return img


def _texture(F: Frame, path: skia.Path, lo, hi, seed: int, amount: float) -> None:
    """Lay the pigment tile through a filled path (device box lo..hi), keyed to the seed."""
    img = _pigment()
    sc = F.scale
    n = 512.0 * sc
    ox = (rnd(seed, 41) * 512.0) * sc
    oy = (rnd(seed, 42) * 512.0) * sc
    x0 = math.floor((lo[0] + ox) / n) * n - ox
    y0 = math.floor((lo[1] + oy) / n) * n - oy
    F.c.save()
    F.c.clipPath(path, skia.ClipOp.kIntersect, True)
    p = skia.Paint(BlendMode=skia.BlendMode.kMultiply, Alphaf=clamp(amount))
    y = y0
    while y < hi[1]:
        x = x0
        while x < hi[0]:
            F.c.drawImageRect(img, skia.Rect.MakeXYWH(x, y, n, n), skia.SamplingOptions(skia.FilterMode.kLinear), p)
            x += n
        y += n
    F.c.restore()


def _paint(F: Frame, col, a: float, grain: float = 0.0, blend=None) -> skia.Paint:
    """A paint for a line. Paints with the tooth are kept and reused (setting an image shader on a
    paint is slow in skia-python); only their colour changes."""
    q = round(clamp(grain) * 20) / 20
    if q <= 0.0:
        p = skia.Paint(AntiAlias=True, Color=sk(col, a))
        if blend is not None:
            p.setBlendMode(blend)
        return p
    key = ("ppaint", q, blend)
    p = _CACHE.get(key)
    if p is None:
        p = _CACHE[key] = skia.Paint(AntiAlias=True)
        p.setShader(_grain_shader(q))
        if blend is not None:
            p.setBlendMode(blend)
    p.setColor(sk(col, a))
    return p


def _hand(F: Frame, P, seed: int, wob: float, boil: float, step_px: float = 3.5):
    """Resample world points and give them the hand. Returns (device points, device arc length)."""
    zs = F.z * F.scale                               # device px per world unit
    Q, s = resample(P, max(0.5, step_px * F.scale) / max(zs, 1e-6))
    o = rnd(seed, 3) * 400.0
    L = s[-1] + 1e-9
    # the ends tremble less, so that lines still meet where they were aimed
    e = 0.5 + 0.5 * smooth(np.minimum(s, L - s) / (0.15 * L + 4.0 / max(zs, 1e-6)))
    if wob > 0.0:
        # the static wobble of the drawing: world units, keyed by world arc length
        d = (0.9 * wob * (2 * vn(s / 70.0 + o, seed) - 1) + 0.35 * wob * (2 * vn(s / 19.0 + o, seed + 1) - 1))
        Q = Q + normals(Q) * (d * e)[:, None]
    D = F.S(Q)
    if boil > 0.0:
        b = BOIL_PX * boil * F.scale * e
        kk = int(seed) * 3 + F.k * 7919
        sd = s * zs / F.scale / 22.0 + o
        D = D + np.stack([b * (2 * vn(sd, kk) - 1), b * (2 * vn(sd, kk + 1) - 1)], axis=1)
    ds = np.hypot(np.diff(D[:, 0]), np.diff(D[:, 1]))
    return D, np.concatenate([[0.0], np.cumsum(ds)])


def _ribbon(D, s, w: float, seed: int, taper: float, var: float) -> skia.Path:
    """Closed outline of a variable-width stroke along device points D (arc length s)."""
    d = np.gradient(D, axis=0)
    ln = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    nrm = np.stack([-d[:, 1] / ln, d[:, 0] / ln], axis=1)
    L = s[-1] + 1e-9
    tz = min(0.5 * L, 2.6 * w + 2.5)
    env = 1.0 - (1.0 - taper) * (1.0 - smooth(np.minimum(s, L - s) / tz))
    prof = 0.5 * w * env * (1.0 + var * (2.0 * vn(s / 27.0 + rnd(seed, 5) * 99.0, seed + 101) - 1.0))
    prof = prof[:, None]
    t1, t0 = d[-1] / ln[-1], -d[0] / ln[0]
    cap1 = D[-1] + prof[-1] * (_CAP[:, :1] * t1 + _CAP[:, 1:] * nrm[-1])
    cap0 = D[0] + prof[0] * (_CAP[:, :1] * t0 - _CAP[:, 1:] * nrm[0])
    return dev_path(np.vstack([D + nrm * prof, cap1, (D - nrm * prof)[::-1], cap0]), True)


def line(F: Frame, P, w: float = 2.2, col=None, a: float = 0.92, seed: int = 0, wob: float = 1.0,
         taper: float = 0.45, boil: float = 0.0, var: float = 0.24, grain: float = 0.45, blend=None,
         twice: float = 1.0) -> None:
    """A pencil line through world points P of the current layer (w in world units)."""
    P = np.asarray(P, dtype=np.float64)
    if len(P) < 2:
        return
    wd = w * F.z                                     # screen px
    if wd < LINE_FLOOR:
        a *= max(0.15, wd / LINE_FLOOR)
        wd = LINE_FLOOR
    if a <= 0.004:
        return
    D, s = _hand(F, P, seed, wob, boil)
    if s[-1] < 0.3:
        return
    paint = _paint(F, col or F.mood.ink, a * (0.86 if wd > 1.3 else 1.0), grain, blend)
    F.c.drawPath(_ribbon(D, s, wd * F.scale, seed, taper, var), paint)
    if wd > 1.3 and twice > 0:
        # the hand went over it again, a little off and lighter
        D2, s2 = _hand(F, P, seed + 7, wob * 1.3, boil)
        paint = _paint(F, col or F.mood.ink, a * 0.32 * twice, grain, blend)
        F.c.drawPath(_ribbon(D2, s2, wd * 0.55 * F.scale, seed + 7, 0.2, 0.35), paint)


def loop(F: Frame, P, w: float = 2.2, col=None, a: float = 0.92, seed: int = 0, wob: float = 1.0,
         boil: float = 0.0, over: float = 0.07, start: float | None = None, grain: float = 0.45,
         twice: float = 1.0) -> None:
    """A closed shape drawn as one stroke: it starts somewhere (seeded), goes round and overruns its
    start by `over` of the way, tapering in and out."""
    P = np.asarray(P, dtype=np.float64)
    if np.hypot(*(P[0] - P[-1])) > 1e-6:
        P = np.vstack([P, P[:1]])
    d = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
    sc = np.concatenate([[0.0], np.cumsum(d)])
    L = sc[-1]
    if L < 1e-6:
        return
    u0 = (rnd(seed, 17) if start is None else start) * L
    u1 = u0 + L * (1.0 + over)
    u = np.linspace(u0, u1, max(8, len(P) + int(len(P) * over) + 2))
    vs = np.concatenate([sc[:-1], sc[:-1] + L])          # the corners stay corners
    u = np.sort(np.concatenate([u, vs[(vs > u0) & (vs < u1)]]))
    Q = np.stack([np.interp(u % L, sc, P[:, 0]), np.interp(u % L, sc, P[:, 1])], axis=1)
    line(F, Q, w, col, a, seed, wob, 0.35, boil, 0.2, grain, twice=twice)


def fill(F: Frame, P, col, a: float = 1.0, blend=None) -> None:
    """A plain fill of the world polygon P."""
    p = skia.Paint(AntiAlias=True, Color=sk(col, a))
    if blend is not None:
        p.setBlendMode(blend)
    F.c.drawPath(F.path(P, True), p)


def _edge_wobble(P, seed: int, amp: float, lo: float, hi: float):
    """The polygon moved along its normals by a seeded amount between lo and hi world units (a wash
    that falls short of its line in places and runs over it in others)."""
    P = np.asarray(P, dtype=np.float64)
    d = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
    s = np.concatenate([[0.0], np.cumsum(d)])
    k = lo + (hi - lo) * vn(s / 45.0 + rnd(seed, 9) * 50, seed + 7)
    n = normals(P)
    # inward = against the normal for a clockwise outline in y-down space; pick by the signed area
    area = 0.5 * np.sum(P[:-1, 0] * P[1:, 1] - P[1:, 0] * P[:-1, 1])
    sign = -1.0 if area > 0 else 1.0
    return P + n * (sign * k * amp)[:, None]


def wash(F: Frame, P, col, a: float = 1.0, seed: int = 0, edge: float = 0.22, grad: float = 0.05,
         light=(-0.45, -1.0), inset: float = 1.0, pool: float = 1.0, tex: float = 1.0) -> None:
    """A colour wash inside the closed world polygon P: it falls a little short of the line in
    places, is lighter toward the light (direction `light`, y down) and darker where it dries at its
    edge. Opaque: it covers what is behind (a figure is painted over its background)."""
    P = np.asarray(P, dtype=np.float64)
    if len(P) < 3:
        return
    Q = _edge_wobble(P, seed, inset, -0.7, 2.4) if inset > 0 else P
    D = F.S(Q)
    path = dev_path(D, True)
    lo, hi = D.min(axis=0), D.max(axis=0)
    c0 = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2])
    r = 0.5 * float(np.hypot(*(hi - lo))) + 1.0
    lx, ly = light
    ll = math.hypot(lx, ly) or 1.0
    p0 = c0 + np.array([lx, ly]) / ll * r
    p1 = c0 - np.array([lx, ly]) / ll * r
    paint = skia.Paint(AntiAlias=True)
    if grad > 0:
        cols = [sk(shade(col, grad * 0.6), a), sk(col, a), sk(shade(col, -grad), a)]
        paint.setShader(skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], cols, [0.0, 0.45, 1.0]))
    else:
        paint.setColor(sk(col, a))
    F.c.drawPath(path, paint)
    if edge > 0 and pool > 0:
        size = float(np.hypot(*(hi - lo)))
        wpx = min(5.0 * F.scale, max(1.2 * F.scale, size * 0.05))
        F.c.save()
        F.c.clipPath(path, skia.ClipOp.kIntersect, True)
        ep = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wpx * 2.0,
                        Color=sk(shade(col, -0.14, 1.1), a * edge * pool))
        ep.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.6, wpx * 0.45)))
        F.c.drawPath(path, ep)
        F.c.restore()
    if tex > 0:
        _texture(F, path, lo, hi, seed, tex * a)


def hatch(F: Frame, P, col=None, ang: float = -0.95, gap: float = 7.0, w: float = 1.1, a: float = 0.5,
          seed: int = 0, boil: float = 0.0, cover: float = 1.0) -> None:
    """Pencil hatching inside the closed world polygon P: strokes at angle ang (radians), gap world
    units apart, each a little irregular, some cut short (cover < 1 leaves gaps)."""
    P = np.asarray(P, dtype=np.float64)
    lo, hi = P.min(axis=0), P.max(axis=0)
    cx, cy = (lo + hi) / 2
    R = 0.5 * float(np.hypot(*(hi - lo))) + gap
    ca, sa = math.cos(ang), math.sin(ang)
    F.c.save()
    F.c.clipPath(F.path(P, True), skia.ClipOp.kIntersect, True)
    n = int(2 * R / gap) + 1
    for i in range(n):
        if rnd(seed * 31 + i, 4) > cover:
            continue
        o = -R + (i + 0.3 * (rnd(seed + i, 5) - 0.5)) * gap
        px, py = cx - sa * o, cy + ca * o
        l0 = -R * (0.6 + 0.4 * rnd(seed + i, 6))
        l1 = R * (0.6 + 0.4 * rnd(seed + i, 7))
        seg_ = np.array([[px + ca * l0, py + sa * l0], [px + ca * l1, py + sa * l1]])
        line(F, seg_, w, col, a * (0.75 + 0.25 * rnd(seed + i, 8)), seed * 7 + i, 0.5, 0.6, boil, 0.25, 0.6)
    F.c.restore()


def dot(F: Frame, x: float, y: float, r: float, col=None, a: float = 1.0) -> None:
    D = F.S(np.array([[x, y]]))[0]
    F.c.drawCircle(float(D[0]), float(D[1]), max(0.4, F.s(r)), skia.Paint(AntiAlias=True, Color=sk(col or F.mood.ink, a)))


def shadow(F: Frame, x: float, y: float, rx: float, ry: float, a: float = 0.25, col=None) -> None:
    """A soft shadow on the ground (multiply): the contact shadow under a figure."""
    D = F.S(np.array([[x, y]]))[0]
    rxd, ryd = F.s(rx), F.s(ry)
    p = skia.Paint(AntiAlias=True, Color=sk(col or F.mood.shade, a), BlendMode=skia.BlendMode.kMultiply)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.8, ryd * 0.45)))
    F.c.drawOval(skia.Rect.MakeLTRB(D[0] - rxd, D[1] - ryd, D[0] + rxd, D[1] + ryd), p)


def glow(F: Frame, x: float, y: float, r: float, col, a: float = 0.5, power: float = 2.0, add: bool = False) -> None:
    """Soft radial light (a lamp, a window, the sun's halo, the child's own light)."""
    if a <= 0.003:
        return
    D = F.S(np.array([[x, y]]))[0]
    R = max(1.0, F.s(r))
    stops = [i / 8 for i in range(9)]
    cols = [sk(col, a * (1 - u) ** power) for u in stops]
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(*D), R, cols, stops))
    if add:
        p.setBlendMode(skia.BlendMode.kPlus)
    F.c.drawCircle(float(D[0]), float(D[1]), R, p)
