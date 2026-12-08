"""Drawings cut from codex's pictures, laid on the places they were painted on and played in time
(the city of version 12): where a drawing lies, which one shows when, and a breath.

A cutout's drawings keep their place on the picture (bx/strips.py cutout): drawn at the canvas's
origin at K canvas px a picture px, a figure lies exactly where codex painted it. A sequence is
one cutout of several pictures, each an edit of the one before (the same people in the same
place, one pose after another); a table of (time, drawing) says which drawing shows when, each
held until the next, as in hand-drawn animation.
"""

from __future__ import annotations

import json
import math
from functools import cache

import cv2
import numpy as np
import skia
from PIL import Image

from mv.engine.palette import match_colour

from . import dabs
from .paint import painted
from .stage import MOTIFS, WIDE, motif

TAU = 2 * math.pi
F = WIDE / 1920.0
RAW = 1920.0 / 1672.0  # a px of a picture as codex made it, in px of a study 1920 wide
K = RAW * F  # and in canvas px


def canvas(name: str, study: str, seed: int):
    """A picture painted as a canvas of its own (a layer that slides, a screen's picture)."""
    return painted(name, motif(study), seed=seed, wide=WIDE)


def breath(t: float, rate: float, deep: float, t0: float = 0.0) -> float:
    return deep * math.sin(TAU * rate * (t - t0))


def laid(c, name: str, d: int, breath: float = 0.0, feet=None, tilt: float = 0.0) -> None:
    """Drawing d of a cutout where it was painted; it breathes, and leans by tilt degrees, about
    its feet (picture px)."""
    st = dabs.soft_strip(name, 1, True)
    c.save()
    if feet is not None:
        fx, fy = feet[0] * K, feet[1] * K
        c.translate(fx, fy)
        if tilt:
            c.rotate(tilt)
        c.scale(1.0, 1.0 + breath)
        c.translate(-fx, -fy)
    dabs.shown(st, c, 0, 0, K, d)
    c.restore()


@cache
def srcs(strip: str) -> tuple:
    """The pictures a cutout's drawings were cut from, in order."""
    return tuple(
        f.get("src") for f in json.loads((SPRITES / f"{strip}.json").read_text())["frames"]
    )


def indexed(strip: str, table) -> tuple:
    """A table of (time, picture) as (time, drawing) of the cutout cut from those pictures."""
    names = srcs(strip)
    return tuple((t, names.index(n)) for t, n in table)


def drawing_at(t: float, table) -> int:
    """The drawing that a table of (time, drawing) shows at t: each is held until the next."""
    d = table[0][1]
    for t0, i in table:
        if t + 1e-6 < t0:
            break
        d = i
    return d


def played(c, name: str, table, t: float, dx: float = 0.0, dy: float = 0.0) -> None:
    """The drawing of a sequence that shows at t, moved by (dx, dy) picture px."""
    c.save()
    c.translate(dx * K, dy * K)
    dabs.shown(dabs.soft_strip(name, 1, True), c, 0, 0, K, drawing_at(t, table))
    c.restore()


def outline(points, k: float = K) -> skia.Path:
    path = skia.Path()
    path.addPoly([skia.Point(x * k, y * k) for x, y in points], True)
    return path


def erase(c, points, grow: float = 3.0) -> None:
    """Clears a shape grown by a few px, so that what is drawn behind it stops at its ink line."""
    paint = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear,
                       Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=2 * grow * K)  # fmt: skip
    c.drawPath(outline(points), paint)


REV = 4  # a pose's composite is made again when this changes (and when its pictures change)
SPRITES = MOTIFS.parent / "sprites"


def _stamp(*paths) -> tuple:
    return (REV, *(p.stat().st_mtime_ns if p.exists() else 0 for p in paths))


@cache
def drawing(base: str, parts: tuple):
    """A pose as a motif: the picture base, and each (picture, outline) of parts laid over it
    inside its outline (picture px), the edge feathered. What codex redrew outside the outlines (a
    wall a shade lighter) stays as it is in base, so that the painter repaints only what moved."""

    def make() -> np.ndarray:
        ref = np.asarray(Image.open(MOTIFS / f"{base}.jpg").convert("RGB"))
        h, w = ref.shape[:2]
        out = ref.astype(np.float32)
        for name, poly in parts:
            d = np.asarray(Image.open(MOTIFS / f"{name}.jpg").convert("RGB").resize((w, h)))
            inside = np.zeros((h, w), np.uint8)
            cv2.fillPoly(inside, [np.round(np.array(poly)).astype(np.int32)], 1)
            d = match_colour(d, ref, where=inside == 0).astype(np.float32)  # its drift undone
            m = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 5.0)[..., None]
            out = out * (1.0 - m) + d * m
        return np.clip(out, 0, 255).astype(np.uint8)

    make.__qualname__ = "drawing." + "+".join(n for n, _ in parts) + "@" + base
    make.rev = _stamp(*(MOTIFS / f"{n}.jpg" for n in (base, *(p for p, _ in parts))))
    return make


def sequence(base: str, table, where) -> tuple:
    """A Tab's poses for one action: table is ((time, picture), ...) in seconds of the recording,
    the first time the shot's own; each picture laid on base inside where (an outline, picture px)
    and shown from its time in one frame, as a drawing of hand-drawn animation is; a picture may
    come back (a typing hand)."""
    first, *rest = table
    pose = lambda name: drawing(base, ((name, where),)) if name != base else base  # noqa: E731
    return (pose(first[1]), *((t, pose(n), 0.0) for t, n in rest))


def ready(*names: str):
    """An also= for a Tab: paints its cutouts' drawings before the frames need them."""

    def go() -> None:
        for n in names:
            dabs.soft_strip(n, 1, True)

    return go
