"""bc.kit.relief: paint a thing as a relief, then light it.

Everything solid in the film (people, trees, stones, houses, furniture) is painted twice at once:
its colours, and its HEIGHT toward the viewer. A ball is a dome of height, a limb a tube, a wall a
flat plate with a rounded edge, a leaf a small bump on a bigger bump. From the height the kit
takes the surface's normal at every pixel and lights it with the place's Light: a key light with a
painted terminator, the sky filling the shadows from above and the ground from below, the dark
that gathers in creases and under things (occlusion), the shadow one form throws on another, and a
rim of back light. Every form in a shot is lit by the same sun, which is what makes a picture of
many small painted things read as one place.

    R = Relief(300, 400, dev=F.dev, ox=150, oy=380)     # world units; the origin inside it
    with R.part(z=20):                                  # forms in a part merge like clay
        R.limb([(0, 0), (10, -90)], [22, 16], col=TROUSERS)
        R.ball(10, -130, 40, col=SKIN)
    R.box(-80, -300, 80, 0, col=WALL, bevel=3)          # a flat form with a rounded edge
    R.slab(path, col=ROOF, bevel=2)                     # the same for any outline
    R.c.drawPath(...)                                   # paint straight onto the colours (a decal)
    R.dab(x, y, 6, 3, 0.4, dz=1.5)                      # a small bump on what is there
    img = R.shade(L)                                    # a skia.Image, premultiplied RGBA

Heights are world units, kept as float arrays (colours are painted with skia). A part's z is how
far its base stands toward the viewer; a later part covers an earlier one wherever they overlap
(painter's order), and the difference of their heights is what throws shadows and gathers
occlusion between them. R.e is a canvas for things that give their own light (a lit window, a
lantern's paper): they are laid over the lit picture unshaded.
"""
from __future__ import annotations

import math
from contextlib import contextmanager

import numpy as np
import skia
from scipy.ndimage import distance_transform_edt, gaussian_filter, uniform_filter

from .core import sk
from .light import Light

__all__ = ["Relief", "kuwahara", "shade_arrays", "to_image"]

_EMPTY = -1.0e8
KEY = 0.6            # a Light's key gain is relative; this sets the exposure of every lit form


def _path(P, closed: bool = True) -> skia.Path:
    if isinstance(P, skia.Path):
        return P
    pa = skia.Path()
    pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], closed)
    return pa


def _round(d, b):
    """Height profile of a rounded edge: 0 at the edge, b at depth b and beyond."""
    u = 1.0 - np.clip(d / max(b, 1e-6), 0.0, 1.0)
    return b * np.sqrt(np.clip(1.0 - u * u, 0.0, 1.0))


class Relief:
    """Colours and heights of one painted thing, w x h world units at dev device px a unit; the
    world origin lies (ox, oy) from its top left."""

    def __init__(self, w: float, h: float, dev: float = 1.0, ox: float = 0.0, oy: float = 0.0):
        self.w, self.h, self.dev, self.ox, self.oy = float(w), float(h), float(dev), float(ox), float(oy)
        self.pw, self.ph = max(2, int(math.ceil(w * dev))), max(2, int(math.ceil(h * dev)))
        self._col = skia.Surface(self.pw, self.ph)
        self.c = self._canvas(self._col)
        self._emi: skia.Surface | None = None
        self.H = np.zeros((self.ph, self.pw), dtype=np.float32)
        self.D: np.ndarray | None = None          # small relief added on top
        self._P: np.ndarray | None = None         # the part being painted
        self._pbox = None
        self.z = 0.0
        self.xs = (np.arange(self.pw, dtype=np.float32) + 0.5) / self.dev - self.ox
        self.ys = (np.arange(self.ph, dtype=np.float32) + 0.5) / self.dev - self.oy

    def _canvas(self, surf: skia.Surface) -> skia.Canvas:
        c = surf.getCanvas()
        c.clear(skia.ColorTRANSPARENT)
        c.scale(self.dev, self.dev)
        c.translate(self.ox, self.oy)
        return c

    @property
    def e(self) -> skia.Canvas:
        """The canvas of things that shine by themselves."""
        if self._emi is None:
            self._emi = skia.Surface(self.pw, self.ph)
            self._ec = self._canvas(self._emi)
        return self._ec

    # ---- plumbing ------------------------------------------------------------------------------
    def _box(self, x0, y0, x1, y1):
        """Pixel index box (i0, i1, j0, j1) of the world rectangle, clipped; None if empty."""
        j0 = max(0, int(math.floor((x0 + self.ox) * self.dev)))
        j1 = min(self.pw, int(math.ceil((x1 + self.ox) * self.dev)) + 1)
        i0 = max(0, int(math.floor((y0 + self.oy) * self.dev)))
        i1 = min(self.ph, int(math.ceil((y1 + self.oy) * self.dev)) + 1)
        if j1 <= j0 or i1 <= i0:
            return None
        return i0, i1, j0, j1

    def _grid(self, b):
        i0, i1, j0, j1 = b
        return self.xs[None, j0:j1], self.ys[i0:i1, None]

    def _put(self, b, hh, cov) -> None:
        i0, i1, j0, j1 = b
        if self._P is not None:
            P = self._P[i0:i1, j0:j1]
            np.maximum(P, np.where(cov, hh, _EMPTY), out=P)
            pb = self._pbox
            self._pbox = b if pb is None else (min(pb[0], i0), max(pb[1], i1), min(pb[2], j0), max(pb[3], j1))
        else:
            Hs = self.H[i0:i1, j0:j1]
            Hs[cov] = (hh + self.z)[cov] if np.ndim(hh) else hh + self.z
            if self.D is not None:
                self.D[i0:i1, j0:j1][cov] = 0.0

    @contextmanager
    def part(self, z: float = 0.0):
        """Forms painted inside merge (the highest surface wins); the part then covers what was
        painted before it. z: how far the part's base stands toward the viewer."""
        if self._P is not None:                     # a part inside a part: the same clay
            yield self
            return
        old = self.z
        self.z = float(z)
        self._P = np.full((self.ph, self.pw), _EMPTY, dtype=np.float32)
        self._pbox = None
        try:
            yield self
        finally:
            P, b = self._P, self._pbox
            self._P = None
            if b is not None:
                i0, i1, j0, j1 = b
                sub = P[i0:i1, j0:j1]
                cov = sub > _EMPTY * 0.5
                self.H[i0:i1, j0:j1][cov] = sub[cov] + self.z
                if self.D is not None:
                    self.D[i0:i1, j0:j1][cov] = 0.0
            self.z = old

    # ---- forms -------------------------------------------------------------------------------
    def ball(self, x: float, y: float, rx: float, ry: float | None = None, col=None, rz: float | None = None,
             rot: float = 0.0, a: float = 1.0) -> None:
        """An ellipsoid: rx, ry its radii in the picture, rz toward the viewer (default the
        smaller of the two)."""
        ry = rx if ry is None else ry
        if rx <= 0.01 or ry <= 0.01:
            return
        rz = min(rx, ry) if rz is None else rz
        if col is not None:
            c = self.c
            c.save()
            c.translate(x, y)
            if rot:
                c.rotate(math.degrees(rot))
            c.drawOval(skia.Rect.MakeLTRB(-rx, -ry, rx, ry), skia.Paint(AntiAlias=True, Color=sk(col, a)))
            c.restore()
        m = max(rx, ry) if rot else None
        b = self._box(x - (m or rx), y - (m or ry), x + (m or rx), y + (m or ry))
        if b is None:
            return
        X, Y = self._grid(b)
        dx, dy = X - x, Y - y
        if rot:
            cr, sr = math.cos(rot), math.sin(rot)
            dx, dy = dx * cr + dy * sr, -dx * sr + dy * cr
        q = 1.0 - (dx / rx) ** 2 - (dy / ry) ** 2
        self._put(b, rz * np.sqrt(np.clip(q, 0.0, 1.0)), q > 0.0)

    def limb(self, P, R, col=None, k: float = 1.0, a: float = 1.0) -> None:
        """A tapering tube through the points P with radii R (one per point, or one for all), round
        at both ends. k scales its depth (k < 1 a flatter strap)."""
        P = np.asarray(P, dtype=np.float64)
        R = np.broadcast_to(np.asarray(R, dtype=np.float64), (len(P),))
        if col is not None:
            pt = skia.Paint(AntiAlias=True, Color=sk(col, a))
            c = self.c
            for i in range(len(P)):
                c.drawCircle(float(P[i, 0]), float(P[i, 1]), float(R[i]), pt)
            for i in range(len(P) - 1):
                ax, ay, bx, by = P[i, 0], P[i, 1], P[i + 1, 0], P[i + 1, 1]
                ra, rb = float(R[i]), float(R[i + 1])
                ln = math.hypot(bx - ax, by - ay)
                if ln > 1e-6:
                    nx, ny = -(by - ay) / ln, (bx - ax) / ln
                    q = skia.Path()
                    q.addPoly([skia.Point(ax + nx * ra, ay + ny * ra), skia.Point(bx + nx * rb, by + ny * rb),
                               skia.Point(bx - nx * rb, by - ny * rb), skia.Point(ax - nx * ra, ay - ny * ra)], True)
                    c.drawPath(q, pt)
        rm = float(R.max())
        b = self._box(P[:, 0].min() - rm, P[:, 1].min() - rm, P[:, 0].max() + rm, P[:, 1].max() + rm)
        if b is None:
            return
        X, Y = self._grid(b)
        best = np.full((b[1] - b[0], b[3] - b[2]), -1.0, dtype=np.float32)
        for i in range(len(P) - 1):
            ax, ay, bx, by = P[i, 0], P[i, 1], P[i + 1, 0], P[i + 1, 1]
            ra, rb = float(R[i]), float(R[i + 1])
            abx, aby = bx - ax, by - ay
            l2 = abx * abx + aby * aby
            if l2 < 1e-9:
                t = np.zeros_like(best)
            else:
                t = np.clip(((X - ax) * abx + (Y - ay) * aby) / l2, 0.0, 1.0)
            r = ra + (rb - ra) * t
            q = r * r - (X - (ax + abx * t)) ** 2 - (Y - (ay + aby * t)) ** 2
            np.maximum(best, q, out=best)
        self._put(b, k * np.sqrt(np.clip(best, 0.0, None)), best > 0.0)

    def box(self, l: float, t: float, r: float, b: float, col=None, bevel: float = 2.0, lift: float = 0.0,
            rad: float = 0.0, a: float = 1.0) -> None:
        """A flat rectangular form with a rounded edge: `lift` above the part's base at its edge,
        `bevel` more inside; rad rounds its corners."""
        if r <= l or b <= t:
            return
        rad = min(rad, (r - l) / 2, (b - t) / 2)
        if col is not None:
            rc = skia.Rect.MakeLTRB(l, t, r, b)
            p = skia.Paint(AntiAlias=True, Color=sk(col, a))
            if rad > 0:
                self.c.drawRoundRect(rc, rad, rad, p)
            else:
                self.c.drawRect(rc, p)
        bx = self._box(l, t, r, b)
        if bx is None:
            return
        X, Y = self._grid(bx)
        cx, cy, hw, hh = (l + r) / 2, (t + b) / 2, (r - l) / 2, (b - t) / 2
        dx, dy = np.abs(X - cx) - (hw - rad), np.abs(Y - cy) - (hh - rad)
        sd = np.hypot(np.maximum(dx, 0.0), np.maximum(dy, 0.0)) + np.minimum(np.maximum(dx, dy), 0.0) - rad
        self._put(bx, lift + (_round(-sd, bevel) if bevel > 0 else 0.0) + np.zeros_like(sd), sd < 0.0)

    def slab(self, P, col=None, bevel: float = 2.0, lift: float = 0.0, a: float = 1.0, paint=None,
             add: bool = False) -> None:
        """A flat form of any outline (points or a skia.Path) with a rounded edge. paint: a
        skia.Paint for its colours instead of col (a gradient, say). add=True lays it ON the
        surface that is there (a coat of thickness lift + bevel that follows the form under it:
        hair on a head, a collar, an apron) instead of replacing it."""
        pa = _path(P)
        if paint is not None:
            self.c.drawPath(pa, paint)
        elif col is not None:
            self.c.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(col, a)))
        rb = pa.getBounds()
        bx = self._box(rb.left(), rb.top(), rb.right(), rb.bottom())
        if bx is None:
            return
        i0, i1, j0, j1 = bx
        w, h = j1 - j0, i1 - i0
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        c.clear(skia.ColorTRANSPARENT)
        c.translate(-j0, -i0)
        c.scale(self.dev, self.dev)
        c.translate(self.ox, self.oy)
        c.drawPath(pa, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
        cov = surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[..., 3] > 127
        if not cov.any():
            return
        if bevel > 0:
            d = distance_transform_edt(np.pad(cov, 1))[1:-1, 1:-1].astype(np.float32) / self.dev
            hh = lift + _round(d, bevel)
        else:
            hh = np.full(cov.shape, lift, dtype=np.float32)
        if add:
            self._bump()[i0:i1, j0:j1][cov] += hh[cov]
        else:
            self._put(bx, hh, cov)

    # ---- small relief on what is there ----------------------------------------------------------
    def _bump(self) -> np.ndarray:
        if self.D is None:
            self.D = np.zeros((self.ph, self.pw), dtype=np.float32)
        return self.D

    def dab(self, x: float, y: float, rx: float, ry: float, rot: float = 0.0, dz: float = 1.0) -> None:
        """A small bump (dz > 0) or dent (dz < 0) of a soft dome shape added to the surface."""
        m = max(rx, ry)
        b = self._box(x - m, y - m, x + m, y + m)
        if b is None:
            return
        X, Y = self._grid(b)
        dx, dy = X - x, Y - y
        if rot:
            cr, sr = math.cos(rot), math.sin(rot)
            dx, dy = dx * cr + dy * sr, -dx * sr + dy * cr
        q = np.clip(1.0 - (dx / rx) ** 2 - (dy / ry) ** 2, 0.0, 1.0)
        self._bump()[b[0]:b[1], b[2]:b[3]] += dz * q * q * (3.0 - 2.0 * q)

    def dabs(self, X, Y, RX, RY, ROT=0.0, DZ=1.0) -> None:
        X = np.asarray(X, dtype=np.float64)
        n = len(X)
        Y, RX, RY, ROT, DZ = (np.broadcast_to(np.asarray(v, dtype=np.float64), (n,)) for v in (Y, RX, RY, ROT, DZ))
        for i in range(n):
            self.dab(float(X[i]), float(Y[i]), float(RX[i]), float(RY[i]), float(ROT[i]), float(DZ[i]))

    def line(self, P, w: float, dz: float = -1.0, blur: float = 0.0, closed: bool = False) -> None:
        """A groove (dz < 0) or a ridge (dz > 0) along a line (points or a path), w wide."""
        pa = _path(P, closed)
        p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
        if blur > 0:
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur, False))
        rb = pa.getBounds()
        m = w + 3 * blur + 1
        bx = self._box(rb.left() - m, rb.top() - m, rb.right() + m, rb.bottom() + m)
        if bx is None:
            return
        i0, i1, j0, j1 = bx
        surf = skia.Surface(j1 - j0, i1 - i0)
        c = surf.getCanvas()
        c.clear(skia.ColorTRANSPARENT)
        c.translate(-j0, -i0)
        c.scale(self.dev, self.dev)
        c.translate(self.ox, self.oy)
        c.drawPath(pa, p)
        al = surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[..., 3]
        self._bump()[i0:i1, j0:j1] += al.astype(np.float32) * (dz / 255.0)

    def field(self, arr: np.ndarray, x0: float | None = None, y0: float | None = None) -> None:
        """Add a height field (world units) over the whole relief: an array of its pixel size, or
        of any size (stretched to fit)."""
        arr = np.asarray(arr, dtype=np.float32)
        if arr.shape != (self.ph, self.pw):
            from scipy.ndimage import zoom
            arr = zoom(arr, (self.ph / arr.shape[0], self.pw / arr.shape[1]), order=1)
            out = np.zeros((self.ph, self.pw), dtype=np.float32)
            out[:min(self.ph, arr.shape[0]), :min(self.pw, arr.shape[1])] = arr[:self.ph, :self.pw]
            arr = out
        self._bump()[...] += arr

    def ramp(self, slope: float, y0: float = 0.0) -> None:
        """Tilt the whole surface so that it faces the sky (slope > 0: a ground seen from a little
        above: height grows down the picture from y0) or the ground (slope < 0)."""
        self._bump()[...] += (self.ys[:, None] - y0) * slope

    def grid(self):
        """World coordinates (X, Y) of every pixel centre (for painters that compute fields)."""
        return np.broadcast_to(self.xs[None, :], (self.ph, self.pw)), np.broadcast_to(self.ys[:, None], (self.ph, self.pw))

    # ---- lighting ----------------------------------------------------------------------------------
    def arrays(self):
        """(rgb 0..1 unpremultiplied, alpha, height in device px)."""
        col = self._col.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
        col = col.astype(np.float32) * (1.0 / 255.0)          # toarray gives unpremultiplied colour
        al = col[..., 3]
        H = self.H if self.D is None else self.H + self.D
        return col[..., :3], al, H * self.dev

    def shade(self, L: Light, depth: float = 1.0, ao: float = 0.7, shadow: float = 0.65, rim: float = 1.0,
              wrap: float = 0.3, paint: float = 0.0, fog: float = 0.0, key: float = 1.0, tint=None,
              soft: float = 0.0, alpha: float = 1.0, feather: float = 0.0, fog_y=None) -> skia.Image:
        """The lit picture. depth: how strongly heights turn the surface (1 as painted); ao and
        shadow: occlusion and form-on-form shadow strength; rim: the back light; paint: radius in
        world units of the painterly smoothing (0 none); fog: 0..1 into the air; soft: blur the
        heights by this many world units before lighting (clouds, far things)."""
        rgb, al, H = self.arrays()
        out = shade_arrays(rgb, al, H, L, self.dev, depth, ao, shadow, rim, wrap, key, soft)
        if tint is not None:
            out = out * np.asarray(tint, dtype=np.float32)
        if paint > 0:
            out = kuwahara(out, al, max(1, int(round(paint * self.dev))))
        if feather > 0:
            # soft edges (clouds, mist, far foliage): the colours bleed out, the alpha is blurred
            mk = (al > 0.02).astype(np.float32)
            sg = feather * self.dev
            w = gaussian_filter(mk, sg) + 1e-4
            fill = np.stack([gaussian_filter(out[..., i] * mk, sg) / w for i in range(3)], -1)
            out = np.where(mk[..., None] > 0, out, fill)
            g = gaussian_filter(al, sg)
            al = np.clip((g - 0.12) / 0.76, 0.0, 1.0)
            al = al * al * (3.0 - 2.0 * al)
        if fog > 0 or fog_y is not None:
            f = np.full(al.shape, fog, dtype=np.float32)
            if fog_y is not None:
                (ya, fa), (yb, fb) = fog_y           # fog fa at world y ya ... fb at yb
                u = np.clip((self.ys - ya) / (yb - ya), 0.0, 1.0)[:, None]
                f = np.maximum(f, fa + (fb - fa) * u)
            out = out * (1.0 - f[..., None]) + np.asarray(L.haze, dtype=np.float32) * f[..., None]
        if self._emi is not None:
            emi = self._emi.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)
            emi = emi.astype(np.float32) * (1.0 / 255.0)          # unpremultiplied: lay it over by its alpha
            out = out * (1.0 - emi[..., 3:4]) + emi[..., :3] * emi[..., 3:4]
            al = np.maximum(al, emi[..., 3])
        return to_image(out, al * alpha if alpha < 1.0 else al)


def to_image(rgb: np.ndarray, al: np.ndarray) -> skia.Image:
    """An (h, w, 3) colour field 0..1 and an (h, w) alpha as a premultiplied skia image."""
    al = np.clip(al, 0.0, 1.0)
    px = np.empty(al.shape + (4,), dtype=np.uint8)
    px[..., :3] = np.clip(rgb * al[..., None] * 255.0 + 0.5, 0, 255)
    px[..., 3] = np.clip(al * 255.0 + 0.5, 0, 255)
    return skia.Image.fromarray(px, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType,
                                copy=True)


def _grad(H: np.ndarray, m: np.ndarray, cliff: float):
    """Slopes of H that do not cross the edge of the form or a step taller than `cliff`."""
    def one(axis):
        a = np.roll(H, -1, axis)
        b = np.roll(H, 1, axis)
        ma = np.roll(m, -1, axis) & (np.abs(a - H) < cliff)
        mb = np.roll(m, 1, axis) & (np.abs(b - H) < cliff)
        a = np.where(ma, a, H)
        b = np.where(mb, b, H)
        n = ma.astype(np.float32) + mb.astype(np.float32)
        return (a - b) / np.maximum(n, 1.0)
    return one(1), one(0)


def _shoulder(x, knee: float = 0.78):
    """Roll highlights off softly above the knee instead of clipping them."""
    over = np.maximum(x - knee, 0.0)
    return np.minimum(x, knee) + (1.0 - knee) * (1.0 - np.exp(-over / (1.0 - knee)))


def shade_arrays(rgb, al, H, L: Light, dev: float = 1.0, depth: float = 1.0, ao: float = 0.7,
                 shadow: float = 0.65, rim: float = 1.0, wrap: float = 0.3, key: float = 1.0,
                 soft: float = 0.0) -> np.ndarray:
    """Light a colour field by its height field (device px): returns rgb 0..1."""
    m = al > 0.02
    mf = m.astype(np.float32)
    Hs = H
    if soft > 0:
        w = gaussian_filter(mf, soft * dev) + 1e-4
        Hs = gaussian_filter(H * mf, soft * dev) / w
    gx, gy = _grad(Hs, m, max(3.0, 4.0 * dev))
    gx, gy = gx * depth, gy * depth
    inv = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nx, ny, nz = -gx * inv, -gy * inv, inv
    lx, ly, lz = L.dir
    ndl = nx * lx + ny * ly + nz * lz
    d = np.clip((ndl + wrap) / (1.0 + wrap), 0.0, 1.0)
    # a painted terminator: a clear step from light to shadow, softened
    t = np.clip((d - 0.14) / 0.46, 0.0, 1.0)
    d = 0.72 * (t * t * (3.0 - 2.0 * t)) + 0.28 * d
    # occlusion: how far the surface lies under its surroundings, at two sizes
    occ = np.ones_like(H)
    if ao > 0:
        for sig, kk in ((2.5 * dev, 0.5), (9.0 * dev, 0.5)):
            w = gaussian_filter(mf, sig) + 1e-4
            Hb = gaussian_filter(H * mf, sig) / w
            occ *= 1.0 - ao * kk * np.clip((Hb - H) / (sig * 1.5), 0.0, 1.0)
    # shadow thrown by taller forms between the surface and the light
    sh = np.zeros_like(H)
    if shadow > 0:
        ll = math.hypot(lx, ly)
        if ll > 1e-3:
            ux, uy = lx / ll, ly / ll
            slope = lz / ll
            for s in (2.0, 4.0, 7.0, 11.0, 17.0, 26.0):
                s = s * dev
                dx, dy = int(round(ux * s)), int(round(uy * s))
                if dx == 0 and dy == 0:
                    continue
                Hq = np.roll(np.roll(H, -dy, 0), -dx, 1)
                mq = np.roll(np.roll(m, -dy, 0), -dx, 1)
                rise = Hq - H - math.hypot(dx, dy) * slope * 0.5
                sh = np.maximum(sh, np.where(mq, np.clip(rise / (2.0 * dev), 0.0, 1.0), 0.0))
            sh = gaussian_filter(sh, 1.3 * dev)
    lit = d * (1.0 - shadow * sh) * key
    up = 0.5 - 0.5 * ny                                   # 1 facing the sky, 0 facing the ground
    bounce = np.asarray(L.bounce, dtype=np.float32)
    amb = bounce + (np.asarray(L.amb, dtype=np.float32) - bounce) * up[..., None]
    out = rgb * (amb * occ[..., None] + np.asarray(L.key, dtype=np.float32) * (KEY * lit[..., None]))
    if rim > 0:
        rx, ry = L.rim_dir
        rl = math.hypot(rx, ry) or 1.0
        rf = np.clip((nx * rx + ny * ry) / rl, 0.0, 1.0) * (1.0 - nz) ** 1.3
        rf = rf * (0.3 + 0.7 * (1.0 - sh))
        out = out + (np.asarray(L.rim, dtype=np.float32) * rim) * rf[..., None] * (0.3 + 0.7 * rgb)
    return np.clip(_shoulder(out), 0.0, 1.0)


def kuwahara(rgb: np.ndarray, al: np.ndarray, r: int) -> np.ndarray:
    """A painter's smoothing: each pixel takes the mean colour of whichever of the four squares
    round it is the calmest, so fine noise becomes flat dabs and edges stay crisp."""
    if r < 1:
        return rgb
    m = (al > 0.02).astype(np.float32)
    w = gaussian_filter(m, r * 1.5) + 1e-4
    fill = np.stack([gaussian_filter(rgb[..., i] * m, r * 1.5) / w for i in range(3)], -1)
    src = np.where(m[..., None] > 0, rgb, fill)
    lum = src @ np.array([0.3, 0.55, 0.15], dtype=np.float32)
    size = r + 1
    o_neg, o_pos = -(size // 2), (size - 1) // 2
    best_v = None
    out = np.empty_like(src)
    for oy in (o_neg, o_pos):
        for ox in (o_neg, o_pos):
            mu = uniform_filter(lum, size, origin=(oy, ox), mode="nearest")
            var = uniform_filter(lum * lum, size, origin=(oy, ox), mode="nearest") - mu * mu
            mean = np.stack([uniform_filter(src[..., i], size, origin=(oy, ox), mode="nearest")
                             for i in range(3)], -1)
            if best_v is None:
                best_v = var
                out[...] = mean
            else:
                sel = var < best_v
                out[sel] = mean[sel]
                best_v = np.where(sel, var, best_v)
    return out
