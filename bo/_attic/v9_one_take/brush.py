"""The brush: marks of a loaded bristle brush, and how tens of thousands of them are laid in one
frame.

A mark is a small picture of one stroke (a body with ragged ends, streaked by the bristles),
made once by code. A frame lays marks by the array: where each sits, which way it runs, how long
and wide it is, its colour. Every mark belongs to something in the world and is laid again every
frame from that thing's own numbers, so the whole painting can move (the camera travels, the
wind goes through the grass, the light changes) and nothing boils.

    lay(canvas, x, y, ang, length, width, rgb, alpha, kind=TACHE, ids=None)

Kinds: TACHE (a loaded stroke), DRY (a dry brush dragged: broken streaks), SOFT (a soft touch:
mist, steam, the body of a cloud, a glow), FLAT (a flat brush laid square: walls, roofs, glass).
"""

from __future__ import annotations

from functools import cache

import numpy as np
import skia
from scipy import ndimage

TACHE, DRY, SOFT, FLAT = 0, 1, 2, 3
CELL = 48  # a mark's height in the atlas, px
ASPECTS = (1.35, 2.3, 3.9, 6.6)  # length over width of the marks kept
VARIANTS = 6
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def _mark(kind: int, aspect: float, rng: np.random.Generator) -> np.ndarray:
    """One mark, (CELL, CELL * aspect, 4) float RGBA: white paint, its alpha, its streaks."""
    h, w = CELL, round(CELL * aspect)
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h * 2 - 1
    U, V = np.meshgrid(u, v)
    if kind == SOFT:
        r = np.sqrt(((U - 0.5) * 2) ** 2 + V**2)
        body = np.clip(1 - r, 0, 1) ** 1.6
        grain = ndimage.gaussian_filter(rng.normal(0, 1, (h, w)), (2.0, 5.0 * aspect**0.5))
        alpha = np.clip(body * (1 + 0.9 * grain), 0, 1)
        tone = np.ones((h, w))
        return np.dstack([tone, tone, tone, alpha]).astype(np.float32)
    n = 13  # bristle tracks across the mark
    track = np.clip(((V + 1) / 2 * n).astype(int), 0, n - 1)
    start = rng.uniform(0.0, 0.13, n) * (1.6 if kind == DRY else 1.0)
    end = 1 - rng.uniform(0.0, 0.2, n) * (1.8 if kind == DRY else 1.0)
    load = rng.uniform(0.25, 1.0, n) if kind == DRY else rng.uniform(0.75, 1.0, n)
    tone_t = rng.uniform(0.84, 1.0, n)
    # the mark's outline: round where the brush comes down, thinner where it lifts
    if kind == FLAT:  # a flat brush: square shoulders, hardly any taper
        half = np.clip(1 - np.abs(2 * U - 1) ** 14, 0, 1) ** 0.5 * 0.97
        start, end = start * 0.35, 1 - (1 - end) * 0.4
    else:
        half = np.clip(1 - np.abs(2 * U - 1) ** 3.2, 0, 1) ** 0.5 * (1 - 0.22 * U)
    wob = ndimage.gaussian_filter1d(rng.normal(0, 1, w), w / 9) * 0.5
    edge = np.clip((half * (0.93 + 0.07 * wob[None, :]) - np.abs(V)) / 0.16, 0, 1)
    along = np.clip((U - start[track]) / 0.05, 0, 1) * np.clip((end[track] - U) / 0.09, 0, 1)
    alpha = edge * along * load[track]
    if kind == DRY:  # the paint breaks up along each track as the brush runs dry
        gaps = ndimage.gaussian_filter(rng.normal(0, 1, (h, w)), (0.7, 5.0 + 3.0 * aspect))
        alpha *= np.clip(0.75 + 2.6 * gaps - 0.5 * U, 0, 1)
    fine = ndimage.gaussian_filter(rng.normal(0, 1, (h, w)), (0.6, 4.0))
    alpha = np.clip(alpha * (1 + 0.5 * fine), 0, 1)
    alpha = ndimage.gaussian_filter(alpha, 0.6)
    tone = np.clip(tone_t[track] * (1 + 0.10 * fine), 0, 1)
    tone = ndimage.gaussian_filter(tone, (0.8, 1.5))
    return np.dstack([tone, tone, tone, alpha]).astype(np.float32)


class Atlas:
    """All the marks in one picture, and where each is."""

    def __init__(self, seed: int = 11):
        rng = np.random.default_rng(seed)
        rects = np.zeros((4, len(ASPECTS), VARIANTS, 4), np.float32)
        y = 0
        rows = []
        for kind in (TACHE, DRY, SOFT, FLAT):
            for vi in range(VARIANTS):
                x = 0
                row = []
                for ai, a in enumerate(ASPECTS):
                    m = _mark(kind, a, rng)
                    rects[kind, ai, vi] = (x + 1, y + 1, x + 1 + m.shape[1], y + 1 + m.shape[0])
                    row.append(np.pad(m, ((1, 1), (1, 1), (0, 0))))
                    x += m.shape[1] + 2
                rows.append(np.concatenate(row, 1))
                y += CELL + 2
        sheet = np.concatenate(rows, 0)
        sheet[..., :3] *= sheet[..., 3:4]  # premultiplied
        self.rects = rects
        self.width = np.array([round(CELL * a) for a in ASPECTS], np.float32)
        px = np.ascontiguousarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8))
        self.image = skia.Image.frombytes(
            px.tobytes(),
            (px.shape[1], px.shape[0]),
            skia.kRGBA_8888_ColorType,
            skia.kPremul_AlphaType,
        )
        self._log = np.log(np.array(ASPECTS))


@cache
def atlas() -> Atlas:
    return Atlas()


def lay(
    c: skia.Canvas,
    x,
    y,
    ang,
    length,
    width,
    rgb,
    alpha=1.0,
    kind=TACHE,
    ids=None,
    mode: skia.BlendMode = skia.BlendMode.kSrcOver,
) -> int:
    """Lay marks: arrays of centre (x, y) px, direction ang (radians), length and width px, rgb
    0..1 (n, 3), alpha; kind one of the kinds or an array of them; ids pick each mark's variant
    (the same id, the same mark, every frame). Marks are laid in the order given."""
    x = np.asarray(x, np.float32)
    n = len(x)
    if n == 0:
        return 0
    A = atlas()
    y = np.broadcast_to(np.asarray(y, np.float32), (n,))
    ang = np.broadcast_to(np.asarray(ang, np.float32), (n,))
    length = np.broadcast_to(np.asarray(length, np.float32), (n,))
    width = np.maximum(np.broadcast_to(np.asarray(width, np.float32), (n,)), 0.3)
    kind = np.broadcast_to(np.asarray(kind, np.int32), (n,))
    ids = np.arange(n) if ids is None else np.asarray(ids)
    ai = np.abs(np.log(np.maximum(length / width, 1.0))[:, None] - A._log[None, :]).argmin(1)
    vi = (ids.astype(np.int64) * 2654435761 >> 7) % VARIANTS
    rect = A.rects[kind, ai, vi]
    s = width / CELL
    cs, sn = np.cos(ang) * s, np.sin(ang) * s
    hw, hh = A.width[ai] / 2, CELL / 2
    tx = x - (cs * hw - sn * hh)
    ty = y - (sn * hw + cs * hh)
    rgb = np.broadcast_to(np.asarray(rgb, np.float32), (n, 3))
    a = np.clip(np.broadcast_to(np.asarray(alpha, np.float32), (n,)), 0, 1)
    col = (np.clip(rgb, 0, 1) * 255 + 0.5).astype(np.uint32)
    argb = (
        ((a * 255 + 0.5).astype(np.uint32) << 24) | (col[:, 0] << 16) | (col[:, 1] << 8) | col[:, 2]
    )
    xf = [skia.RSXform(*q) for q in zip(cs.tolist(), sn.tolist(), tx.tolist(), ty.tolist())]
    tex = [skia.Rect.MakeLTRB(*q) for q in rect.tolist()]
    paint = skia.Paint(AntiAlias=True, BlendMode=mode)
    c.drawAtlas(A.image, xf, tex, argb.tolist(), skia.BlendMode.kModulate, LINEAR, None, paint)
    return n
