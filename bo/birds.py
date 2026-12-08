"""The birds of the film's end: codex's drawings of one small bird through a wing beat
(bird_fly), painted in the film's dabs, each laid by its beak and turned the way it flies.

(The far birds of the opening are two strokes that beat, bo/dabs.py bird: far enough to be
that. These are near: the boy becomes them.) Codex's bird is one flat colour with a hard edge;
laid as it was, the flock read as cut paper on the oil. So each drawing is worked over once: the
brush's streaks run along it, lighter and darker, and its edge is a brush's, soft and a little
uneven. A bird's colour is asked for when it is laid (a warm dark against the sun; the sun's light
at the last), and no two of a flock are quite the same shape.
"""

from __future__ import annotations

import math
from functools import cache

import numpy as np
import skia
from scipy import ndimage

from mv.engine.prims import hash01

from . import dabs

SMALL = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
OWN = (0.30, 0.19, 0.21)  # the colour codex gave the bird, before it takes the colour asked
# a bird against the low sun: a warm dark, burnt umber, as anything is that stands before a
# sunrise (it was the hills' violet, and the owner asked why the birds were purple, 2026-12-08:
# a cold colour for what the boy becomes, and no colour a bird against the sun has)
SHADE = (0.44, 0.28, 0.19)
WIDE = 310.0  # a drawing's bird is about that many px from wing tip to wing tip
SAILS = 2  # the drawing with the wings spread level: a bird that sails


def _beak(a: np.ndarray) -> tuple:
    """Where a drawing of the bird is held: the tip of its beak, its body's own place (the
    wings change the drawing's box, the body must not jump)."""
    ys, xs = np.nonzero(a > 90)
    k = int(np.argmin(xs))
    return float(xs[k]), float(ys[k])


def _worked(img: skia.Image, seed: int) -> skia.Image:
    """A drawing of the bird painted again as the film paints: its shape filled with short
    loaded dabs that run the way its wings and body run, lighter and darker, a few lighter
    still along its upper edge (where the light comes over it), and an edge that is laid, not
    cut. (Its colour stays codex's: fly() moves it to the colour asked.)"""
    px = np.asarray(
        img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    ).astype(np.float32)
    h, w = px.shape[:2]
    mask = px[..., 3] / 255.0
    rng = np.random.default_rng(seed)
    g = ndimage.gaussian_filter(mask, 5.0)
    gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    jxx, jyy, jxy = (ndimage.gaussian_filter(v, 9.0) for v in (gx * gx, gy * gy, gx * gy))
    along = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + math.pi / 2
    upper = np.clip(ndimage.gaussian_filter(mask, 7.0, order=(1, 0)) * 28.0, 0.0, 1.0)
    own = tuple(255.0 * v for v in OWN)
    surf = skia.Surface(w, h)
    c = surf.getCanvas()
    c.clear(skia.Color4f(OWN[0], OWN[1], OWN[2], 1.0).toColor())
    gap = 11.0
    ys, xs = np.mgrid[0:h:gap, 0:w:gap]
    pts = np.stack([xs.ravel(), ys.ravel()], 1) + rng.uniform(-0.45, 0.45, (xs.size, 2)) * gap
    for n, (x, y) in enumerate(pts):
        xi, yi = int(min(w - 1, max(0, x))), int(min(h - 1, max(0, y)))
        if g[yi, xi] < 0.2:
            continue
        a = along[yi, xi] + rng.normal(0, 0.2)
        half = 13.0 * rng.uniform(0.7, 1.3)
        tone = rng.normal(0, 22.0) + 46.0 * upper[yi, xi] * rng.random()
        col = tuple((v + tone * k) / 255.0 for v, k in zip(own, (1.0, 0.92, 1.12)))
        dabs.dab(c, x - math.cos(a) * half, y - math.sin(a) * half, x + math.cos(a) * half,
                 y + math.sin(a) * half, 12.0, col, n)  # fmt: skip
    rgb = np.asarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[
        ..., :3
    ]
    grain = ndimage.gaussian_filter(rng.normal(0, 1, (h, w)), 3.5)
    grain = grain / max(1e-6, float(np.abs(grain).max()))
    edge = ndimage.gaussian_filter(mask, 2.8) + 0.20 * grain
    cover = np.clip((edge - 0.38) / 0.30, 0.0, 1.0)
    cover = cover * cover * (3.0 - 2.0 * cover)
    return dabs.rgba_image(rgb.astype(np.uint8), (255.0 * cover).astype(np.uint8)
                           ).withDefaultMipmaps()  # fmt: skip


@cache
def held() -> tuple:
    """The eight drawings, worked over, and where each is held."""
    b = dabs.Held("bird_fly", _beak, soft=True, detail=2)
    return tuple(_worked(img, 40 + i) for i, img in enumerate(b.imgs)), tuple(b.at)


def beat(p: float) -> int:
    """The drawing of a wing beat at p of it: the stroke down quicker than the stroke up."""
    p %= 1.0
    return int(p / 0.4 * 4) if p < 0.4 else 4 + min(3, int((p - 0.4) / 0.6 * 4))


def fly(c: skia.Canvas, x: float, y: float, vx: float, vy: float, wide: float, i: int, rgb,
        a: float = 1.0, which: int = 0) -> None:  # fmt: skip
    """The bird's drawing i, its beak at (x, y), `wide` from wing tip to wing tip, heading the
    way it goes (vx, vy; drawn flying to the left, turned over to go right), in the colour rgb:
    its paint kept, each colour of it moved to the colour asked. which: the bird of a flock it
    is (each a little longer or deeper of wing than the next)."""
    imgs, at = held()
    k = wide / WIDE
    long = 0.9 + 0.22 * float(hash01(which, 41))
    deep = 0.86 + 0.26 * float(hash01(which, 42))
    img, (ax, ay) = imgs[i % len(imgs)], at[i % len(imgs)]
    paint = skia.Paint(AntiAlias=True, Alphaf=a, ColorFilter=skia.ColorFilters.Matrix(
        [1.1, 0, 0, 0, rgb[0] - 1.1 * OWN[0], 0, 1.1, 0, 0, rgb[1] - 1.1 * OWN[1],
         0, 0, 1.1, 0, rgb[2] - 1.1 * OWN[2], 0, 0, 0, 1, 0]))  # fmt: skip
    c.save()
    c.translate(x, y)
    if vx > 0:
        c.rotate(math.degrees(math.atan2(vy, vx)))
        c.scale(-1.0, 1.0)
    else:
        c.rotate(math.degrees(math.atan2(-vy, -vx)))
    c.scale(k * long, k * deep)
    c.drawImage(img, -ax, -ay, SMALL, paint)
    c.restore()
