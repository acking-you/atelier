"""bc.ink.core: the ground floor of the kit. Frame constants, easing, hashing and noise,
geometry on plain point arrays, colour.

Everything here is pure: the same arguments give the same result, so a frame is a function of the
recording's time only. All randomness comes from the hashes (`rnd`, `vn`, `htab`) with a seed.
Points are numpy arrays of shape (N, 2), x right and y DOWN, in world units (the pixels of the
1920x1080 frame at the rest camera on the subject's plane).
"""
from __future__ import annotations

import math

import numpy as np

from mv.engine.palette import from_oklab, hex_rgb, mix, sk, to_oklab
from mv.engine.prims import hash01

W, H, FPS = 1920, 1080, 30
CX, CY = W / 2.0, H / 2.0
TAU = 2.0 * math.pi

__all__ = ["W", "H", "FPS", "CX", "CY", "TAU", "TAB", "vn", "vn2", "rnd", "rsym", "htab",
           "clamp", "lerp", "smooth", "smoother", "ease", "ease_in", "ease_out", "ease_io",
           "back", "seg", "ramp", "window", "keys", "A", "resample", "fit", "spline", "arc",
           "ellipse", "blob", "bend", "rrect_pts", "rect_pts", "normals", "offset", "hexc",
           "mix", "sk", "shade", "to_oklab", "from_oklab", "rot2", "lowfreq", "fbm2"]

TAB = hash01(np.arange(8192), 9001)


# ---------------------------------------------------------------------------------------------
# hashes and noise
# ---------------------------------------------------------------------------------------------
def vn(x, seed: int = 0):
    """1-D value noise in 0..1 (C1), array or scalar."""
    x = np.asarray(x, dtype=np.float64)
    i = np.floor(x).astype(np.int64)
    f = x - i
    f = f * f * (3.0 - 2.0 * f)
    o = int(seed) * 131
    a = TAB[(i + o) & 8191]
    b = TAB[(i + 1 + o) & 8191]
    out = a + (b - a) * f
    return out if np.ndim(out) else float(out)


def vn2(x, y, seed: int = 0):
    """2-D value noise in 0..1, arrays or scalars."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - ix, y - iy
    ux, uy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    o = int(seed) * 977

    def h(a, b):
        return TAB[(a * 73 + b * 1931 + o) & 8191]
    top = h(ix, iy) + (h(ix + 1, iy) - h(ix, iy)) * ux
    bot = h(ix, iy + 1) + (h(ix + 1, iy + 1) - h(ix, iy + 1)) * ux
    out = top + (bot - top) * uy
    return out if np.ndim(out) else float(out)


def rnd(seed: int, salt: int = 0) -> float:
    """Scalar hash in 0..1."""
    return float(TAB[((int(seed) * 2654435761 + int(salt) * 40503 + 12345) >> 5) & 8191])


def rsym(seed: int, salt: int = 0) -> float:
    return rnd(seed, salt) * 2.0 - 1.0


def htab(i, mul: int, add: int = 0):
    """Hashed 0..1 per index (array in, array out)."""
    return TAB[(np.asarray(i, dtype=np.int64) * int(mul) + int(add)) & 8191]


def fbm2(x, y, seed: int = 0, octaves: int = 4, gain: float = 0.5, lac: float = 2.03,
         ridged: bool = False):
    """Fractal value noise in about 0..1 over arrays x, y (ridged: sharp crests)."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    out = np.zeros(np.broadcast(x, y).shape)
    amp, tot = 1.0, 0.0
    ca, sa = math.cos(0.62), math.sin(0.62)
    for o in range(octaves):
        n = vn2(x, y, seed * 31 + o * 7)
        if ridged:
            n = 1.0 - np.abs(2.0 * n - 1.0)
            n = n * n
        out += amp * n
        tot += amp
        x, y = (x * ca - y * sa) * lac + 3.1, (x * sa + y * ca) * lac + 1.7
        amp *= gain
    return out / tot


def lowfreq(w: int, h: int, cell: float, salt: int, aniso: float = 1.0) -> np.ndarray:
    """Smooth 0..1 noise of pixel size (h, w), features about `cell` px (x stretched by aniso)."""
    from scipy.ndimage import zoom
    gw, gh = max(3, int(w / (cell * aniso)) + 3), max(3, int(h / cell) + 3)
    g = hash01(np.arange(gw * gh), salt).reshape(gh, gw)
    z = zoom(g, (h / (gh - 2.0), w / (gw - 2.0)), order=3)[:h, :w]
    if z.shape != (h, w):
        z = np.pad(z, ((0, h - z.shape[0]), (0, w - z.shape[1])), mode="edge")
    return np.clip(z, 0.0, 1.0)


# ---------------------------------------------------------------------------------------------
# numbers and easing
# ---------------------------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def lerp(a, b, w):
    return a + (b - a) * w


def smooth(x):
    """Smoothstep of an array or a scalar (clamped to 0..1)."""
    x = np.clip(x, 0.0, 1.0)
    out = x * x * (3.0 - 2.0 * x)
    return out if np.ndim(out) else float(out)


def smoother(x: float) -> float:
    x = clamp(float(x))
    return x * x * x * (x * (x * 6 - 15) + 10)


def ease(x: float) -> float:
    x = clamp(float(x))
    return x * x * (3.0 - 2.0 * x)


def ease_in(x: float, p: float = 2.0) -> float:
    return clamp(float(x)) ** p


def ease_out(x: float, p: float = 2.0) -> float:
    return 1.0 - (1.0 - clamp(float(x))) ** p


def ease_io(x: float, p: float = 3.0) -> float:
    x = clamp(float(x))
    return (2 * x) ** p / 2 if x < 0.5 else 1 - (2 - 2 * x) ** p / 2


def back(x: float, s: float = 1.2) -> float:
    """Overshoots a little and settles."""
    x = clamp(float(x)) - 1.0
    return 1.0 + x * x * ((s + 1) * x + s)


def seg(t: float, a: float, b: float) -> float:
    """0 before a, 1 after b, linear between."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return min(1.0, max(0.0, (t - a) / (b - a)))


def ramp(t: float, a: float, b: float) -> float:
    """Smooth 0..1 as t goes from a to b."""
    return ease(seg(t, a, b))


def window(t: float, a: float, b: float, c: float, d: float) -> float:
    """Up from a to b, hold, down from c to d (smooth both ways)."""
    return min(ramp(t, a, b), 1.0 - ramp(t, c, d))


def keys(t: float, k, ease_fn=ease) -> float:
    """A smooth step through keyframes [(t, v), ...]: eased between each pair, held outside."""
    if t <= k[0][0]:
        return k[0][1]
    for i in range(1, len(k)):
        if t < k[i][0]:
            t0, v0 = k[i - 1][0], k[i - 1][1]
            t1, v1 = k[i][0], k[i][1]
            return v0 + (v1 - v0) * ease_fn((t - t0) / (t1 - t0))
    return k[-1][1]


# ---------------------------------------------------------------------------------------------
# geometry (plain arrays of points; no camera here)
# ---------------------------------------------------------------------------------------------
def A(*pts) -> np.ndarray:
    return np.asarray(pts, dtype=np.float64)


def resample(P, step: float):
    """Polyline resampled at about `step`. Returns (points, arclength)."""
    P = np.asarray(P, dtype=np.float64)
    d = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
    s = np.concatenate([[0.0], np.cumsum(d)])
    L = float(s[-1])
    if L < 1e-6:
        return P[:1].repeat(3, axis=0), np.zeros(3)
    n = max(3, int(L / max(step, 1e-3)) + 2)
    u = np.linspace(0.0, L, n)
    return np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], axis=1), u


def fit(P, n: int) -> np.ndarray:
    """Polyline resampled to exactly n points, evenly along its arc length."""
    P = np.asarray(P, dtype=np.float64)
    d = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
    s = np.concatenate([[0.0], np.cumsum(d)])
    u = np.linspace(0.0, s[-1], n)
    return np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], axis=1)


def spline(Cp, n: int = 24, closed: bool = False) -> np.ndarray:
    """Catmull-Rom curve through control points (closed: a loop, first point repeated)."""
    Cp = np.asarray(Cp, dtype=np.float64)
    k = len(Cp)
    if k < 3:
        return Cp
    if closed:
        P = np.vstack([Cp[-1:], Cp, Cp[:2]])
        t = np.linspace(0.0, float(k), n)
        i = np.minimum(t.astype(int), k - 1)
    else:
        P = np.vstack([2 * Cp[0] - Cp[1], Cp, 2 * Cp[-1] - Cp[-2]])
        t = np.linspace(0.0, k - 1.0, n)
        i = np.minimum(t.astype(int), k - 2)
    f = (t - i)[:, None]
    p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


def arc(cx, cy, rx, ry, a0, a1, n=24, rot=0.0) -> np.ndarray:
    """Ellipse arc, angles in radians (y down: a = pi/2 is the bottom)."""
    a = np.linspace(a0, a1, n)
    x, y = np.cos(a) * rx, np.sin(a) * ry
    cr, sr = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * cr - y * sr, cy + x * sr + y * cr], axis=1)


def ellipse(cx, cy, rx, ry=None, n=40, rot=0.0, a0=0.0) -> np.ndarray:
    """A closed ellipse (first point repeated)."""
    ry = rx if ry is None else ry
    return arc(cx, cy, rx, ry, a0, a0 + TAU, n + 1, rot)


def blob(cx, cy, rx, ry, seed, rough=0.06, n=40, rot=0.0, freq=5.0) -> np.ndarray:
    """A hand-drawn closed round shape (first point repeated); the wobble closes on itself."""
    a = np.linspace(0.0, TAU, n, endpoint=False)
    # noise on a circle in 2-D noise space, so the loop is seamless
    r = 1.0 + rough * (2.0 * vn2(np.cos(a) * freq / 2 + 50, np.sin(a) * freq / 2 + 50, seed) - 1.0)
    x, y = np.cos(a) * rx * r, np.sin(a) * ry * r
    cr, sr = math.cos(rot), math.sin(rot)
    P = np.stack([cx + x * cr - y * sr, cy + x * sr + y * cr], axis=1)
    return np.vstack([P, P[:1]])


def bend(a, c, b, n: int = 12) -> np.ndarray:
    """A quadratic arc from a to b pulled toward the control point c."""
    u = np.linspace(0.0, 1.0, n)[:, None]
    a, b, c = np.asarray(a, float), np.asarray(b, float), np.asarray(c, float)
    return (1 - u) ** 2 * a + 2 * u * (1 - u) * c + u * u * b


def rrect_pts(l, t, r, b, rad, n=6) -> np.ndarray:
    """Rounded rectangle as a closed polyline."""
    rad = max(0.01, min(rad, (r - l) / 2, (b - t) / 2))
    out = []
    for cx, cy, a0 in ((r - rad, t + rad, -math.pi / 2), (r - rad, b - rad, 0.0),
                       (l + rad, b - rad, math.pi / 2), (l + rad, t + rad, math.pi)):
        out.append(arc(cx, cy, rad, rad, a0, a0 + math.pi / 2, n))
    P = np.vstack(out)
    return np.vstack([P, P[:1]])


def rect_pts(l, t, r, b) -> np.ndarray:
    return A((l, t), (r, t), (r, b), (l, b), (l, t))


def normals(P) -> np.ndarray:
    """Unit normals of a polyline (left of the direction of travel, y down)."""
    d = np.gradient(np.asarray(P, dtype=np.float64), axis=0)
    ln = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    return np.stack([-d[:, 1] / ln, d[:, 0] / ln], axis=1)


def offset(P, dist) -> np.ndarray:
    """The polyline moved along its normals by dist (a number or one per point)."""
    P = np.asarray(P, dtype=np.float64)
    return P + normals(P) * np.asarray(dist, dtype=np.float64).reshape(-1, 1)


def rot2(P, ang: float, cx: float = 0.0, cy: float = 0.0) -> np.ndarray:
    c, s = math.cos(ang), math.sin(ang)
    P = np.asarray(P, dtype=np.float64)
    x, y = P[:, 0] - cx, P[:, 1] - cy
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], axis=1)


# ---------------------------------------------------------------------------------------------
# colour: (r, g, b) floats in sRGB 0..1; blends go through OKLab (mv.engine.palette)
# ---------------------------------------------------------------------------------------------
def hexc(h):
    """A colour from "#rrggbb"; a colour that is already a triple passes through."""
    if isinstance(h, str):
        return hex_rgb(h)
    return h


def shade(c, dl: float = 0.0, chroma: float = 1.0, hue: float = 0.0):
    """The colour lighter (dl > 0) or darker in OKLab, its chroma scaled, its hue turned
    (radians)."""
    L, a, b = (float(v) for v in to_oklab(c))
    ch, h = math.hypot(a, b) * chroma, math.atan2(b, a) + hue
    out = from_oklab(np.array([min(1.0, max(0.0, L + dl)), ch * math.cos(h), ch * math.sin(h)]))
    return tuple(float(min(1.0, max(0.0, v))) for v in out)
