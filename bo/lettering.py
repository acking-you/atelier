"""Words written into a picture with a brush: an inscription, as a painting carries one.

The owner's sentence at the film's end was set in type over the frame, thin and near black: a
caption laid on an oil painting, foreign to it (the owner, 2026-12-07: its style and colour do
not go with the picture). Here each character is written once in a brush's hand (a running
script, the hand of someone writing on a picture of their own; the first version's heavy
regular script still read as type: the owner, 2026-12-08), laid in short loaded dabs that run
the way its strokes run, of more than one colour as every stroke of the picture is, its edge a
brush's and not a printer's, its upper left edges catching the low sun as thick paint does;
and it comes onto the canvas as a brush lays it, from its upper left to its lower right, never
all at once. No two characters of a line are quite the same size or stand quite alike: a hand
wrote it. (Light letters may have a little of the hills' shadow under them.)

Everything is made once per character and kept; a frame only lays them.
"""

from __future__ import annotations

from functools import cache

import numpy as np
import skia
from scipy import ndimage

from mv.engine import prims
from mv.engine.prims import hash01

from .dabs import dab

FAMILIES = ("Xingkai SC", "Xingkai TC", "Kaiti SC", "STKaiti")
LIGHT = (1.0, 0.94, 0.80)  # the low sun's light
SHADE = (0.27, 0.19, 0.40)  # the far hills' shadow
UP = 3  # a character is written this many times larger than it is shown
CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())


def _font(text: str, size: float) -> skia.Font:
    font = skia.Font(prims.resolve_typeface(FAMILIES, text, weight=700), size)
    font.setSubpixel(True)
    return font


def _seed(ch: str) -> int:
    return ord(ch) % 9973


@cache
def _written(ch: str, size: float, rgb: tuple) -> tuple:
    """One character as it is when it is all there: its paint (h, w, 4 float, colour not yet
    times cover), when each place of it is laid (0..1), and where its pen's origin is in it."""
    s = size * UP
    pad = round(0.22 * s)
    n = round(s) + 2 * pad
    surf = skia.Surface(n, n)
    c = surf.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    ink = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStrokeAndFill_Style,
                     StrokeWidth=0.028 * s, StrokeJoin=skia.Paint.kRound_Join)  # fmt: skip
    c.drawString(ch, pad, pad + 0.86 * s, _font(ch, s), ink)
    mask = np.asarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[
        ..., 3
    ].astype(np.float32) / 255
    rng = np.random.default_rng(_seed(ch))
    # the way its strokes run: across the steepest change of the softened shape
    g = ndimage.gaussian_filter(mask, 0.035 * s)
    gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    jxx, jyy, jxy = (ndimage.gaussian_filter(v, 0.05 * s) for v in (gx * gx, gy * gy, gx * gy))
    along = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    paint = skia.Surface(n, n)
    pc = paint.getCanvas()
    pc.clear(skia.Color4f(rgb[0], rgb[1], rgb[2], 1.0).toColor())
    gap = 0.050 * s
    ys, xs = np.mgrid[0:n:gap, 0:n:gap]
    pts = np.stack([xs.ravel(), ys.ravel()], 1) + rng.uniform(-0.45, 0.45, (xs.size, 2)) * gap
    for i, (x, y) in enumerate(pts):
        xi, yi = int(min(n - 1, max(0, x))), int(min(n - 1, max(0, y)))
        if g[yi, xi] < 0.25:
            continue
        a = along[yi, xi] + rng.normal(0, 0.16)
        half = 0.085 * s * rng.uniform(0.7, 1.2)
        # (a loaded brush and a drier one: the strokes are to be seen in the character)
        # (and, as everywhere in the picture, more than one colour in a stroke: the path's
        # ochre in some dabs, a deeper red-brown in others)
        tone = rng.normal(0, 0.05) + 0.09 * (rng.random() < 0.18)
        hue = rng.random()
        w = (0.10, 0.05, -0.02) if hue < 0.22 else (0.0, 0.0, 0.0)
        w = (-0.05, -0.05, -0.03) if hue > 0.70 else w
        col = (rgb[0] + tone + w[0], rgb[1] + tone * 0.9 + w[1], rgb[2] + tone * 0.8 + w[2])
        dab(pc, x - np.cos(a) * half, y - np.sin(a) * half, x + np.cos(a) * half,
            y + np.sin(a) * half, 0.070 * s, col, i)  # fmt: skip
    rgbf = np.asarray(paint.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))[
        ..., :3
    ].astype(np.float32) / 255
    # its edge is a brush's: a little uneven, never ruled
    grain = ndimage.gaussian_filter(rng.normal(0, 1, (n, n)), 0.040 * s)
    grain /= max(1e-6, float(np.abs(grain).max()))
    edge = ndimage.gaussian_filter(mask, 0.016 * s) + 0.30 * grain
    cover = np.clip((edge - 0.40) / 0.24, 0.0, 1.0)
    cover = cover * cover * (3 - 2 * cover)
    # where the brush ran dry the canvas shows through its stroke, along the way it went
    dry = ndimage.gaussian_filter(rng.normal(0, 1, (n, n)), (0.012 * s, 0.07 * s))
    dry /= max(1e-6, float(np.abs(dry).max()))
    cover = cover * (1.0 - 0.55 * np.clip((dry - 0.35) / 0.3, 0.0, 1.0))
    # when each place is laid: from the upper left to the lower right, raggedly
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    when = (0.55 * xx + 0.45 * yy) / n + 0.10 * ndimage.gaussian_filter(
        rng.normal(0, 1, (n, n)), 0.05 * s
    ) / 0.02
    when = (when - when[cover > 0.1].min()) / max(1e-6, np.ptp(when[cover > 0.1]))
    # thick paint in the low sun: the upper left edge of each stroke catches its light
    lit = np.clip((ndimage.gaussian_filter(cover, 0.010 * s)
                   - np.roll(ndimage.gaussian_filter(cover, 0.010 * s), (round(0.014 * s),) * 2,
                             (0, 1))) * 2.2, 0.0, 1.0)[..., None]  # fmt: skip
    rgbf = rgbf + (np.asarray(LIGHT, np.float32) - rgbf) * 0.38 * lit
    small = (n // UP, n // UP)
    out = np.dstack([rgbf, cover])[: small[1] * UP, : small[0] * UP]
    out = out.reshape(small[1], UP, small[0], UP, 4).mean(axis=(1, 3))
    wh = when[: small[1] * UP, : small[0] * UP].reshape(small[1], UP, small[0], UP).mean((1, 3))
    return out.astype(np.float32), np.clip(wh, 0.0, 1.0).astype(np.float32), pad / UP


def _image(rgb: np.ndarray, cover: np.ndarray) -> skia.Image:
    a = np.clip(cover, 0.0, 1.0)[..., None]
    rgba = np.dstack([np.clip(rgb, 0, 1) * a, a])
    return skia.Image.fromarray(
        np.ascontiguousarray((rgba * 255 + 0.5).astype(np.uint8)),
        alphaType=skia.kPremul_AlphaType,
    )


@cache
def _whole(ch: str, size: float, rgb: tuple) -> tuple:
    out, _when, pad = _written(ch, size, rgb)
    shade = ndimage.gaussian_filter(out[..., 3], 2.0)
    return _image(out[..., :3], out[..., 3]), _image(np.ones_like(out[..., :3]) * SHADE,
                                                     0.50 * shade), pad  # fmt: skip


def _partly(ch: str, size: float, rgb: tuple, u: float) -> tuple:
    out, when, pad = _written(ch, size, rgb)
    laid = np.clip((u * 1.28 - when) / 0.28, 0.0, 1.0)
    laid = laid * laid * (3 - 2 * laid)
    cover = out[..., 3] * laid
    shade = ndimage.gaussian_filter(cover, 2.0)
    return _image(out[..., :3], cover), _image(np.ones_like(out[..., :3]) * SHADE,
                                               0.50 * shade), pad  # fmt: skip


def written(c: skia.Canvas, text: str, cx: float, base: float, size: float, track: float,
            shown: list, rgb: tuple = LIGHT, shade: bool = True) -> None:  # fmt: skip
    """The line with its middle at cx and its baseline at base (the canvas's px), a character
    `size` high and track * size between two; shown: how far each character is written (0 not
    yet, 1 and more all of it). A hand wrote it: no two characters are quite the same size, sit
    quite on one line or stand quite upright, and the spaces between them are not equal. shade:
    a little of the hills' shadow under light letters."""
    widths = _font(text, size).getWidths(_font(text, size).textToGlyphs(text))
    gaps = [track * size * (0.75 + 0.5 * float(hash01(_seed(ch), 11 + k)))
            for k, ch in enumerate(text[:-1])]  # fmt: skip
    x = cx - (sum(widths) + sum(gaps)) / 2
    for k, (ch, wd) in enumerate(zip(text, widths)):
        u = shown[k]
        if u > 0.0:
            img, under, pad = _whole(ch, size, rgb) if u >= 1.0 else _partly(ch, size, rgb, u)
            v = [float(hash01(_seed(ch), q + k)) - 0.5 for q in (3, 5, 7)]
            mid = (x + wd / 2, base - 0.40 * size)
            c.save()
            c.translate(mid[0], mid[1] + v[0] * 0.13 * size)
            c.rotate(v[1] * 7.0)
            c.scale(1.0 + v[2] * 0.16, 1.0 + v[2] * 0.16)
            c.translate(-mid[0], -mid[1])
            ox, oy = x - pad, base - 0.86 * size - pad
            if shade:
                c.drawImage(under, ox + 1.2, oy + 1.8, CUBIC)
            c.drawImage(img, ox, oy, CUBIC)
            c.restore()
        if k < len(gaps):
            x += wd + gaps[k]


def ready(text: str, size: float = 52.0, rgb: tuple = LIGHT) -> None:
    for ch in text:
        _whole(ch, float(size), rgb)
