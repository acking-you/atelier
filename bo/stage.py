"""The frame: a painted canvas under a camera, the things that move on it, the light on it,
and how one canvas is laid over another.

A frame is a pure function of the recording's time: every canvas is painted once from its motif
and a seed (bo/paint.py, kept in bo/_cache), and everything that moves is computed from t.
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Callable

import cv2
import numpy as np
import skia
from PIL import Image

from mv.engine.prims import resolve_typeface

from .paint import GROUND, Painting

ROOT = Path(__file__).resolve().parent.parent
MOTIFS = ROOT / "bx" / "art" / "plates"  # the studies the canvases are painted from
WIDE, TALL = 2400, 1350  # a canvas that the frame shows whole
PLATE = WIDE / 1920  # a study's own film px (1920 across) to canvas px

W, H, FPS = 1920, 1080, 30
BAR = 131.5  # the letterbox: the picture is 2.35:1
CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())
NEAREST = skia.SamplingOptions()
# when each layer of a canvas is laid, as parts of its making: large dabs first, overlapping
WINDOWS = ((0.0, 0.40), (0.20, 0.60), (0.40, 0.78), (0.58, 0.90), (0.72, 0.97), (0.84, 1.0))


def clamp(v: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if v < a else b if v > b else v


def seg(t: float, a: float, b: float) -> float:
    """How far t is from a to b, 0..1."""
    return clamp((t - a) / (b - a))


def ease(u: float) -> float:
    u = clamp(u)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


@dataclass(frozen=True)
class Cam:
    """What the frame shows of a canvas: its centre and how many canvas px it is wide."""

    cx: float
    cy: float
    wide: float

    def mix(self, other: "Cam", u: float) -> "Cam":
        # the width is mixed in log, so that a push in is even
        return Cam(
            lerp(self.cx, other.cx, u),
            lerp(self.cy, other.cy, u),
            float(np.exp(lerp(np.log(self.wide), np.log(other.wide), u))),
        )


def motif(name: str) -> np.ndarray:
    """A study by name, (h, w, 3) uint8."""
    return np.asarray(Image.open(MOTIFS / f"{name}.jpg").convert("RGB"))


def stack(sky: np.ndarray, land: np.ndarray, lap: int = 150, seed: int = 4) -> np.ndarray:
    """A tall motif: a sky study above a view of the land, the study's colours brought to the
    land's own sky toward the bottom and the two joined along an uneven seam, for a camera that
    comes down to the land or rises from it."""
    from scipy import ndimage

    from mv.engine.palette import from_oklab, to_oklab

    land = land.astype(np.float32) / 255
    h, w = land.shape[:2]
    sky = np.asarray(Image.fromarray(sky).resize((w, h), Image.LANCZOS), dtype=np.float32) / 255
    a, b = to_oklab(sky), to_oklab(land)
    shift = b[:40].reshape(-1, 3).mean(0) - a[-lap:].reshape(-1, 3).mean(0)
    rise = (np.linspace(0, 1, h) ** 1.6)[:, None, None]
    sky = np.clip(from_oklab(a + shift * rise), 0, 1)
    out = np.zeros((2 * h - lap, w, 3), np.float32)
    out[:h] = sky
    rng = np.random.default_rng(seed)
    wob = ndimage.gaussian_filter(rng.normal(0, 1, (lap, w)), 18) * 6
    k = np.clip(np.linspace(0, 1, lap)[:, None] + wob, 0, 1)[..., None]
    out[h - lap : h] = sky[h - lap :] * (1 - k) + land[:lap] * k
    out[h:] = land[lap:]
    return (out * 255).astype(np.uint8)


def wider(m: np.ndarray, left: float, right: float) -> np.ndarray:
    """A motif carried on to the left and right by its own outer parts mirrored (open country:
    rows of rice, far hills), for a canvas the camera can travel along."""
    w = m.shape[1]
    a, b = round(w * left), round(w * right)
    return np.concatenate([m[:, :a][:, ::-1], m, m[:, w - b :][:, ::-1]], axis=1)


@dataclass
class Shot:
    t0: float
    name: str
    draw: Callable  # draws the frame; gives back (painting, camera) of its canvas
    enter: float = 0.0  # seconds in which its canvas is laid over the shot before
    t1: float = 0.0  # where it ends (the film sets it: the next shot's start)
    canvas: str = ""  # the canvas it shares with another shot, if it does


def image(arr: np.ndarray) -> skia.Image:
    """An (h, w, 3) uint8 picture as a skia image."""
    return skia.Image.fromarray(
        np.ascontiguousarray(np.dstack([arr, np.full(arr.shape[:2], 255, np.uint8)]))
    )


def canvas_image(p: Painting) -> skia.Image:
    """The finished canvas of a painting (made once, and let go with the painting)."""
    img = getattr(p, "_image", None)
    if img is None:
        img = p._image = image(p.canvas)
    return img


def arrive_image(p: Painting) -> skia.Image:
    img = getattr(p, "_arrive", None)
    if img is None:
        img = p._arrive = skia.Image.fromarray(
            np.ascontiguousarray((p.arrive >> 8).astype(np.uint8)), colorType=skia.kGray_8_ColorType
        )
    return img


@cache
def bare(w: int, h: int) -> np.ndarray:
    """The toned ground before anything is on it: its colour and the weave of the cloth."""
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:h, 0:w]
    weave = 0.5 * np.sin(xx * 2.1) * np.sin(yy * 2.1) + 0.5 * rng.normal(0, 1, (h, w))
    out = np.asarray(GROUND, np.float32)[None, None, :] * (1 + 0.035 * weave[..., None])
    return np.clip(out * 255, 0, 255).astype(np.uint8)


def laid(p: Painting, u: float) -> np.ndarray:
    """The canvas as it stands when a part u of its making is done: the ground, then layer on
    layer of dabs, each working across the canvas (the painting must keep its stages)."""
    if u >= 1.0:
        return p.canvas
    out = bare(p.canvas.shape[1], p.canvas.shape[0]).copy()
    for (a, b), stage, when in zip(WINDOWS, p.stages, p.arrival):
        done = clamp((u - a) / (b - a))
        if done <= 0:
            break
        m = when < int(done * 65535)
        out[m] = stage[m]
    k = ease(seg(u, 0.9, 1.0))  # the last of the wet paint settles into the lit canvas
    if k > 0:
        out = (out * (1 - k) + p.canvas * k).astype(np.uint8)
    return out


class Frame:
    """One frame being made: a skia canvas in 1080p units (drawn at scale), and the time."""

    def __init__(self, t: float, scale: float = 1.0):
        self.t = t
        self.scale = scale
        self.surface = skia.Surface(round(W * scale), round(H * scale))
        self.c = self.surface.getCanvas()
        self.c.scale(scale, scale)
        self.c.clear(skia.ColorBLACK)

    @contextmanager
    def on(self, img: skia.Image, cam: Cam):
        """Draw a canvas under the camera and keep drawing in canvas px until the block ends."""
        c = self.c
        c.save()
        s = W / cam.wide
        c.translate(W / 2, H / 2)
        c.scale(s, s)
        c.translate(-cam.cx, -cam.cy)
        c.drawImage(img, 0, 0, CUBIC)
        try:
            yield c
        finally:
            c.restore()

    def array(self) -> np.ndarray:
        return np.asarray(
            self.surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        )[..., :3].copy()

    def arrived(self, p: Painting, cam: Cam, u: float) -> np.ndarray:
        """Where the dabs of a canvas have been laid when a part u of it is done, as the frame
        sees it: (h, w) bool."""
        s = skia.Surface.MakeRaster(
            skia.ImageInfo.Make(
                round(W * self.scale),
                round(H * self.scale),
                skia.kGray_8_ColorType,
                skia.kOpaque_AlphaType,
            )
        )
        c = s.getCanvas()
        c.clear(skia.ColorBLACK)
        k = W / cam.wide * self.scale
        c.translate(W / 2 * self.scale, H / 2 * self.scale)
        c.scale(k, k)
        c.translate(-cam.cx, -cam.cy)
        c.drawImage(arrive_image(p), 0, 0, NEAREST)
        when = np.asarray(s.makeImageSnapshot().toarray(colorType=skia.kGray_8_ColorType))
        return when.reshape(when.shape[0], when.shape[1]) <= int(clamp(u) * 255)


def wash(c: skia.Canvas, rgb, alpha: float = 1.0, mode=skia.BlendMode.kMultiply) -> None:
    """Light over the whole frame: multiply to cool and dim it, screen to warm and lift it."""
    if alpha <= 0:
        return
    if mode == skia.BlendMode.kMultiply:  # toward white as alpha falls
        rgb = [1 - (1 - v) * alpha for v in rgb]
        alpha = 1.0
    p = skia.Paint(Color4f=skia.Color4f(rgb[0], rgb[1], rgb[2], alpha), BlendMode=mode)
    c.save()
    c.resetMatrix()
    c.drawPaint(p)
    c.restore()


def glow(
    c: skia.Canvas, x: float, y: float, r: float, rgb, alpha: float, mode=skia.BlendMode.kScreen
) -> None:
    """A soft light at (x, y) in the units the canvas is in."""
    if alpha <= 0 or r <= 0:
        return
    cols = [
        skia.Color4f(rgb[0], rgb[1], rgb[2], alpha * a).toColor() for a in (1.0, 0.55, 0.18, 0.0)
    ]
    sh = skia.GradientShader.MakeRadial(skia.Point(x, y), r, cols, [0.0, 0.25, 0.6, 1.0])
    c.drawCircle(x, y, r, skia.Paint(Shader=sh, BlendMode=mode, AntiAlias=True))


def front(c: skia.Canvas, img: skia.Image, poly) -> None:
    """Paint a part of the canvas again over what has been drawn on it: what stands in front of
    a figure (tall rice, a wall, a wood the road goes behind). poly in canvas px."""
    path = skia.Path()
    path.addPoly([skia.Point(float(x), float(y)) for x, y in poly], True)
    c.save()
    c.clipPath(path, skia.ClipOp.kIntersect, True)
    c.drawImage(img, 0, 0, CUBIC)
    c.restore()


def emptied(name: str, without: str, box: tuple) -> np.ndarray:
    """A study with one of its people taken out: codex painted the picture again without him
    (`without`), but an edit never comes back in quite the same frame; so the second picture is
    laid on the first (an affine fit of everything outside his box) and only his box is taken
    from it: every other stroke of the study stays where it was. box: (x0, y0, x1, y1), parts of
    the picture."""
    a, b = motif(name), motif(without)
    h, w = a.shape[:2]
    b = cv2.resize(b, (w, h), interpolation=cv2.INTER_AREA)
    k = 480.0 / w
    small = (round(w * k), round(h * k))
    ga, gb = (cv2.cvtColor(cv2.resize(m, small, interpolation=cv2.INTER_AREA),
                           cv2.COLOR_RGB2GRAY).astype(np.float32) for m in (a, b))  # fmt: skip
    x0, y0, x1, y1 = box
    rest = np.full(ga.shape, 255, np.uint8)
    rows = slice(round(y0 * small[1]), round(y1 * small[1]))
    rest[rows, round(x0 * small[0]) : round(x1 * small[0])] = 0
    fit = np.eye(2, 3, dtype=np.float32)
    stop = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-6)
    _cc, fit = cv2.findTransformECC(ga, gb, fit, cv2.MOTION_AFFINE, stop, rest, 5)
    fit[:, 2] /= k
    laid_on = cv2.warpAffine(b, fit, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                             borderMode=cv2.BORDER_REPLICATE)  # fmt: skip
    m = np.zeros((h, w), np.float32)
    m[round(y0 * h) : round(y1 * h), round(x0 * w) : round(x1 * w)] = 1.0
    m = cv2.GaussianBlur(m, (0, 0), 0.006 * w)[..., None]
    return np.clip(a * (1.0 - m) + laid_on * m + 0.5, 0, 255).astype(np.uint8)


def streaming(canvas: np.ndarray, y0: float, y1: float, blur: float, soft: float) -> skia.Image:
    """A band of a canvas (rows y0 to y1, canvas px) as a camera that travels sees it: drawn out
    along the way (blur px), and laid end to end with its own mirror image so that it can stream
    past without a seam; its upper edge melts, over soft px, into what stands behind it."""
    rows = canvas[round(y0) : min(canvas.shape[0], round(y1))]
    rows = cv2.GaussianBlur(rows, (0, 0), sigmaX=blur, sigmaY=0.6, borderType=cv2.BORDER_REFLECT)
    both = np.concatenate([rows, rows[:, ::-1]], axis=1)
    a = np.full(both.shape[:2], 255, np.uint8)
    n = round(soft)
    a[:n] = (np.linspace(0, 1, n)[:, None] * 255).astype(np.uint8)
    rgba = np.dstack([both, a])
    return skia.Image.frombytes(
        np.ascontiguousarray(rgba).tobytes(), (both.shape[1], both.shape[0]),
        skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType,
    )  # fmt: skip


def letterbox(c: skia.Canvas) -> None:
    p = skia.Paint(Color=skia.ColorBLACK)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, BAR), p)
    c.drawRect(skia.Rect.MakeXYWH(0, H - BAR, W, BAR), p)


# ---- words of ours on a study (painted with it: a banner, a sign, a blackboard) ---------------
def drawn(m: np.ndarray, draw) -> np.ndarray:
    """A study with something of ours drawn on it: draw(c, k), k its px to one of 1920."""
    rgba = np.ascontiguousarray(np.dstack([m, np.full(m.shape[:2], 255, np.uint8)]))
    surf = skia.Surface(rgba.shape[1], rgba.shape[0])
    c = surf.getCanvas()
    c.drawImage(skia.Image.fromarray(rgba), 0, 0)
    draw(c, m.shape[1] / 1920.0)
    out = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    return np.ascontiguousarray(out[..., :3])


def lettered(c: skia.Canvas, runs, k: float = 1.0, alpha: int = 240, blur: float = 0.0) -> None:
    """Words drawn straight onto a canvas, a study px k canvas px. runs: (text, x of its middle,
    baseline, size, families, rgb, space between characters as a part of the size); with blur
    (canvas px), a glow of them."""
    for text, cx, base, size, families, rgb, track in runs:
        font = skia.Font(resolve_typeface(families, text, weight=700), size * k)
        font.setSubpixel(True)
        widths = font.getWidths(font.textToGlyphs(text))
        gap = track * size * k
        x = cx * k - (sum(widths) + gap * (len(text) - 1)) / 2
        ink = skia.Paint(
            AntiAlias=True,
            Color=skia.Color(*rgb, alpha),
            Style=skia.Paint.kStrokeAndFill_Style,
            # (heavier than the type, and the more the smaller: the brush eats a thin stroke)
            StrokeWidth=(0.03 if size > 80 else 0.055) * size * k,
        )
        if blur > 0:
            ink.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        for ch, wd in zip(text, widths):
            c.drawString(ch, x, base * k, font, ink)
            x += wd + gap


def written(m: np.ndarray, runs) -> np.ndarray:
    """A study with words on it (runs as lettered() takes them), painted with it."""
    return drawn(m, lambda c, k: lettered(c, runs, k))
