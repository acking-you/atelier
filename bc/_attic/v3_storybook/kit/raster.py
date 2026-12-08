"""bc.kit.raster: organic forms painted as pixel fields (clouds, mountain faces, leaf masses).

A form is a density field over the sprite's pixels: an envelope (where the thing is) broken up by
smooth noise in octaves, so its edge is irregular the way a cloud's or a crown's is. Its light comes
from the field itself: the gradient of the blurred density is the form's normal, so the side that
faces the light is lit, the far side falls into shadow, and a thin rim catches the light at the edge.
Everything is a pure function of its arguments (the noise is hashed), so a sprite painted from it
is the same in every process.
"""
from __future__ import annotations

import math

import numpy as np
import skia
from scipy.ndimage import gaussian_filter

__all__ = ["noise2", "fbm", "ss", "dev_scale", "rgba_image", "draw_px", "normal_light", "colorize"]


def _hash2(ix, iy, seed: int):
    a = (np.asarray(ix, dtype=np.int64) & 0xFFFFFFFF).astype(np.uint32)
    b = (np.asarray(iy, dtype=np.int64) & 0xFFFFFFFF).astype(np.uint32)
    h = a * np.uint32(374761393) + b * np.uint32(668265263) + np.uint32((seed * 2654435761) & 0xFFFFFFFF)
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    h = h ^ (h >> np.uint32(16))
    return (h & np.uint32(0xFFFFFF)).astype(np.float32) * np.float32(1.0 / 16777215.0)


def noise2(x, y, seed: int = 0):
    """2-D value noise in 0..1 with a quintic fade (no visible lattice at one octave)."""
    x = np.asarray(x, dtype=np.float32)
    y = np.asarray(y, dtype=np.float32)
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    ux = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    uy = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    ix, iy = ix.astype(np.int64), iy.astype(np.int64)
    a = _hash2(ix, iy, seed)
    b = _hash2(ix + 1, iy, seed)
    c = _hash2(ix, iy + 1, seed)
    d = _hash2(ix + 1, iy + 1, seed)
    return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy


def fbm(x, y, seed: int = 0, octaves: int = 5, gain: float = 0.5, lac: float = 2.03):
    """Fractal noise in about 0..1: octaves of noise2, each turned a little against the last."""
    x = np.asarray(x, dtype=np.float32)
    y = np.asarray(y, dtype=np.float32)
    out = np.zeros(np.broadcast(x, y).shape, dtype=np.float32)
    amp, tot = 1.0, 0.0
    ca, sa = math.cos(0.62), math.sin(0.62)
    for o in range(octaves):
        out += amp * noise2(x, y, seed * 31 + o * 7)
        tot += amp
        x, y = (x * ca - y * sa) * lac + 3.1, (x * sa + y * ca) * lac + 1.7
        amp *= gain
    return out / tot


def ss(e0: float, e1: float, x):
    """Smoothstep from e0 to e1 (arrays)."""
    t = np.clip((np.asarray(x, dtype=np.float32) - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def dev_scale(c: skia.Canvas) -> float:
    """Device px per world unit of the canvas's current matrix."""
    m = c.getTotalMatrix()
    return math.hypot(m.getScaleX(), m.getSkewY())


def rgba_image(rgb, alpha) -> skia.Image:
    """An (h, w, 3) colour field 0..1 and an (h, w) alpha 0..1 as a premultiplied skia image."""
    al = np.clip(np.asarray(alpha, dtype=np.float32), 0.0, 1.0)
    out = np.empty(al.shape + (4,), dtype=np.uint8)
    out[..., :3] = np.clip(np.asarray(rgb, dtype=np.float32) * al[..., None] * 255.0 + 0.5, 0, 255)
    out[..., 3] = np.clip(al * 255.0 + 0.5, 0, 255)
    return skia.Image.fromarray(out, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType,
                                copy=True)


def draw_px(c: skia.Canvas, img: skia.Image, l: float, t: float, w: float, h: float,
            a: float = 1.0) -> None:
    """Draw a pixel field into the world rectangle (l, t, w, h)."""
    c.drawImageRect(img, skia.Rect.MakeXYWH(l, t, w, h), skia.SamplingOptions(skia.FilterMode.kLinear),
                    skia.Paint(Alphaf=float(a)))


def grid(w: int, h: int):
    """Pixel-centre coordinates (x, y) of an (h, w) field."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x + 0.5, y + 0.5


def normal_light(d, lx: float, ly: float, sigma: float, depth: float = 1.0):
    """How much each pixel of the density field d faces the light (lx, ly) (y down): -1 .. 1.
    The normal is the gradient of d blurred by sigma px, tilted out of the picture by `depth`."""
    g = gaussian_filter(d, sigma) if sigma > 0 else d
    gy, gx = np.gradient(g)
    nx, ny = -gx, -gy
    k = 1.0 / (np.sqrt(nx * nx + ny * ny) + 1e-6)
    mag = np.clip(np.sqrt(nx * nx + ny * ny) * sigma * 4.0, 0.0, 1.0)
    nx, ny = nx * k * mag, ny * k * mag
    nz = np.sqrt(np.clip(1.0 - nx * nx - ny * ny, 0.0, 1.0)) * depth
    ln = math.sqrt(lx * lx + ly * ly + 0.35)
    return np.clip((nx * lx + ny * ly + nz * 0.59) / ln, -1.0, 1.0)


def colorize(k, cols, pos):
    """Map a field k (any range) through colour stops: cols [(r, g, b)], pos increasing."""
    k = np.asarray(k, dtype=np.float32)
    out = np.empty(k.shape + (3,), dtype=np.float32)
    P = np.asarray(pos, dtype=np.float32)
    C = np.asarray(cols, dtype=np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(k, P, C[:, ch])
    return out


def field(c: skia.Canvas, x0: float, y0: float, x1: float, y1: float, res: float = 1.0):
    """A pixel field over the world rectangle (x0, y0)-(x1, y1) at the canvas's device scale:
    returns (X, Y, put): the world coordinates of every pixel centre, and put(rgb, alpha) to paint
    the field there. res < 1 computes it coarser (soft things: mist, far haze)."""
    s = dev_scale(c) * res
    w = max(2, int(math.ceil((x1 - x0) * s)))
    h = max(2, int(math.ceil((y1 - y0) * s)))
    gx, gy = grid(w, h)
    X = x0 + gx / s
    Y = y0 + gy / s

    def put(rgb, alpha, a: float = 1.0):
        draw_px(c, rgba_image(rgb, alpha), x0, y0, w / s, h / s, a)
    return X, Y, put


def puffs(X, Y, lobes, lx: float, ly: float, s: float, noise=None, amp: float = 0.35,
          soft: float = 0.08, occ: float = 0.7, occ_off: float = 1.0):
    """Soft round masses (clouds, smoke, foliage seen far): lobes [(cx, cy, rx, ry)] in world units
    over the world coordinates X, Y (s px per world unit). Each lobe is a ball lit by its own normal
    toward the light (lx, ly) (y down), darkened where other lobes lie between it and the light;
    they are laid back to front, so the front lobes' lit shoulders overlap those behind. noise
    (same shape as X) frays the edges by amp. Returns (alpha, light 0..1)."""
    h_px, w_px = X.shape
    l, t = float(X[0, 0]), float(Y[0, 0])
    ln = math.hypot(lx, ly) or 1.0
    lx, ly = lx / ln, ly / ln
    D = np.zeros(X.shape, dtype=np.float32)
    boxes = []
    for (cx, cy, rx, ry) in lobes:
        j0 = max(0, int((cx - 1.6 * rx - l) * s))
        j1 = min(w_px, int((cx + 1.6 * rx - l) * s) + 1)
        i0 = max(0, int((cy - 1.6 * ry - t) * s))
        i1 = min(h_px, int((cy + 1.6 * ry - t) * s) + 1)
        boxes.append((j0, j1, i0, i1))
        if j1 <= j0 or i1 <= i0:
            continue
        dx = (X[i0:i1, j0:j1] - cx) / rx
        dy = (Y[i0:i1, j0:j1] - cy) / ry
        D[i0:i1, j0:j1] += np.clip(1.0 - (dx * dx + dy * dy), 0.0, 1.0)
    r_med = float(np.median([q[3] for q in lobes])) if lobes else 10.0
    blur = gaussian_filter(D, max(1.0, r_med * s * 0.5))
    off = r_med * s * occ_off
    from scipy.ndimage import shift as nd_shift
    occl = nd_shift(blur, (-ly * off, -lx * off), order=1, mode="constant", cval=0.0)
    alpha = np.zeros(X.shape, dtype=np.float32)
    light = np.zeros(X.shape, dtype=np.float32)
    order = sorted(range(len(lobes)), key=lambda i: -(lobes[i][1] * ly + lobes[i][0] * lx))
    for i in order:
        cx, cy, rx, ry = lobes[i]
        j0, j1, i0, i1 = boxes[i]
        if j1 <= j0 or i1 <= i0:
            continue
        dx = (X[i0:i1, j0:j1] - cx) / rx
        dy = (Y[i0:i1, j0:j1] - cy) / ry
        rad = np.sqrt(dx * dx + dy * dy)
        nz_ = (noise[i0:i1, j0:j1] - 0.5) * amp if noise is not None else 0.0
        m = ss(soft, -soft, rad - 1.0 + nz_)
        nz = np.sqrt(np.clip(1.0 - rad * rad, 0.0, 1.0))
        lam = (dx * lx + dy * ly) * 0.75 + nz * 0.5
        k = np.clip(lam * 0.8 + 0.25, 0.0, 1.0) * (1.0 - occ * np.clip(occl[i0:i1, j0:j1] - 0.3, 0.0, 1.0))
        a0 = alpha[i0:i1, j0:j1]
        light[i0:i1, j0:j1] = light[i0:i1, j0:j1] * (1.0 - m) + k * m
        alpha[i0:i1, j0:j1] = a0 + (1.0 - a0) * m
    return alpha, light
