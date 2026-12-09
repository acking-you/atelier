"""The brush: a picture painted again as an impressionist canvas, dab by dab.

    python -m bo.paint SRC.jpg [SRC2.jpg ...] --out bo/_review/x.jpg [--seed 1] [--wide 2400]

paint() takes a motif (any picture: a photograph of the place, a painted study, a frame drawn
by code) and paints it again on a toned ground with short loaded strokes, large ones first:
broken colour (neighbouring dabs lean warm and cool of the colour they stand for), no black
(shadows go blue and violet), strokes that follow the forms, fine dabs only where the picture
needs them. What comes back is the canvas and the strokes themselves, so that the film can lay
them in over time, light them, and let the ones on water and leaves move.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import skia
from PIL import Image
from scipy import ndimage

from mv.engine.palette import from_oklab, to_oklab

WIDE = 2400  # the canvas the numbers below are written for
GROUND = (0.78, 0.74, 0.66)  # the toned ground, warm grey
# radius, grid spacing, most steps, how often a dab goes down where the canvas is already right,
# and how wrong the canvas must be for one to go down anyway
LAYERS = [
    (30.0, 25.0, 4, 0.97, 0.000),
    (17.0, 16.0, 4, 0.60, 0.030),
    (10.0, 10.5, 4, 0.40, 0.035),
    (6.0, 6.5, 3, 0.16, 0.045),
    (3.6, 4.4, 3, 0.00, 0.060),
    (2.3, 3.0, 2, 0.00, 0.070),
]


@dataclass
class Strokes:
    """The dabs of one layer, in the order they were laid."""

    pts: np.ndarray  # (n, k, 2) the path of each, canvas px
    when: np.ndarray  # (n,) when it is laid, 0..1 across the canvas (the painter's sweep)
    cnt: np.ndarray  # (n,) how many points of the path are used
    width: np.ndarray  # (n,)
    rgb: np.ndarray  # (n, 3) sRGB 0..1
    lab: np.ndarray  # (n, 3) OKLab
    thick: np.ndarray  # (n,) how loaded the brush was, 0..1


@dataclass
class Painting:
    canvas: np.ndarray  # (h, w, 3) uint8, lit
    flat: np.ndarray  # the same before the relief's light
    height: np.ndarray  # (h, w) float32, the paint's thickness 0..1
    layers: list[Strokes] = field(default_factory=list)
    arrive: np.ndarray | None = None  # (h, w) uint16: when the dab on top of each px was laid
    stages: list[np.ndarray] = field(default_factory=list)  # the canvas after each layer
    alpha: np.ndarray | None = None  # (h, w) uint8 where a cut-out has paint (None: everywhere)
    arrival: list[np.ndarray] = field(default_factory=list)  # per layer: when each px got its dab


def palette(lab: np.ndarray) -> np.ndarray:
    """The motif's colours as this painter sees them: nothing black, shadows cool and coloured,
    lights a little warm, everything a little more saturated."""
    out = lab.copy()
    lum = out[..., 0]
    lum = lum + 0.10 * (1.0 - lum) ** 3
    shadow = np.clip((0.50 - lum) / 0.50, 0.0, 1.0)
    light = np.clip((lum - 0.72) / 0.28, 0.0, 1.0)
    out[..., 0] = lum
    out[..., 1] = out[..., 1] * 1.12 + 0.012 * shadow
    out[..., 2] = out[..., 2] * 1.12 - 0.034 * shadow + 0.014 * light
    return out


def flow(lum: np.ndarray, rng: np.random.Generator, scale: float) -> tuple[np.ndarray, np.ndarray]:
    """The direction a stroke takes at each place: along the forms where the picture has them,
    and where it is open (sky, water, a field), nearly level with a slow wander. Also how much
    form there is at each place, 0 (open) to 1 (busy)."""
    g = ndimage.gaussian_filter(lum, 2.0 * scale)
    gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    s = 11.0 * scale
    jxx = ndimage.gaussian_filter(gx * gx, s)
    jyy = ndimage.gaussian_filter(gy * gy, s)
    jxy = ndimage.gaussian_filter(gx * gy, s)
    along = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + np.pi / 2
    energy = jxx + jyy
    coherent = np.sqrt((jxx - jyy) ** 2 + 4 * jxy**2) / (energy + 1e-9)
    w = np.clip(coherent * energy / (np.percentile(energy, 80) + 1e-9), 0.0, 1.0)
    h, wd = lum.shape
    coarse = rng.normal(size=(h // 160 + 3, wd // 160 + 3))
    wander = ndimage.zoom(coarse, (h / coarse.shape[0], wd / coarse.shape[1]), order=3)[:h, :wd]
    level = 0.30 * wander
    c = w * np.cos(2 * along) + (1 - w) * np.cos(2 * level)
    sn = w * np.sin(2 * along) + (1 - w) * np.sin(2 * level)
    busy = np.clip(energy / (np.percentile(energy, 92) + 1e-9), 0.0, 1.0) ** 0.5
    return (0.5 * np.arctan2(sn, c)).astype(np.float32), busy.astype(np.float32)


def _trace(start, theta, ref, col, step, most, rng, loose, allow=None):
    """Every stroke of a layer at once: from its start along the flow, a few steps, stopping
    where the picture stops being its colour."""
    h, w = theta.shape
    n = len(start)
    want = rng.integers(2, most + 1, n) + (loose * rng.integers(0, 4, n)).astype(int)
    most = most + 3
    pts = np.repeat(start[:, None, :], most + 1, axis=1).astype(np.float32)
    cnt = np.ones(n, np.int32)
    pos = start.astype(np.float32).copy()
    a = theta[pos[:, 1].astype(int), pos[:, 0].astype(int)]
    d = np.stack([np.cos(a), np.sin(a)], 1) * rng.choice([-1.0, 1.0], n)[:, None]
    alive = np.ones(n, bool)
    for k in range(1, most + 1):
        nxt = pos + d * step
        ix = np.clip(nxt[:, 0], 0, w - 1).astype(int)
        iy = np.clip(nxt[:, 1], 0, h - 1).astype(int)
        inside = (
            (nxt[:, 0] > -step)
            & (nxt[:, 0] < w + step)
            & (nxt[:, 1] > -step)
            & (nxt[:, 1] < h + step)
        )
        near = np.sqrt(((ref[iy, ix] - col) ** 2).sum(1)) < 0.085
        ok = alive & inside & (k <= want) & (near | (k == 1))
        if allow is not None:  # a cut-out's strokes stay inside its shape
            ok &= allow[iy, ix]
        pos = np.where(ok[:, None], nxt, pos)
        pts[:, k:] = pos[:, None, :]
        cnt += ok
        alive = ok
        a = theta[iy, ix]
        d2 = np.stack([np.cos(a), np.sin(a)], 1)
        d2 *= np.where((d2 * d).sum(1) < 0, -1.0, 1.0)[:, None]
        d = 0.5 * d + 0.5 * d2
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    return pts, cnt


def _colours(lab: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Broken colour: each dab leans a little warm or cool, light or dark of what it stands for,
    and now and then one is a pure accent (blue-violet in a shadow, yellow-rose in a light)."""
    n = len(lab)
    out = lab.copy()
    out[:, 0] += rng.normal(0.0, 0.024, n)
    turn = rng.uniform(0.08, 0.30, n) * rng.choice([-1.0, 1.0], n)
    c, s = np.cos(turn), np.sin(turn)
    a, b = out[:, 1].copy(), out[:, 2].copy()
    gain = rng.uniform(1.0, 1.28, n)
    out[:, 1] = (a * c - b * s) * gain
    out[:, 2] = (a * s + b * c) * gain
    accent = rng.random(n) < 0.07
    dark = accent & (lab[:, 0] < 0.52)
    lit = accent & (lab[:, 0] > 0.70)
    out[dark, 1] += 0.022
    out[dark, 2] -= 0.055
    out[lit, 1] += 0.016
    out[lit, 2] += 0.040
    return out


def _path(p: np.ndarray, k: int) -> skia.Path:
    path = skia.Path()
    path.moveTo(float(p[0, 0]), float(p[0, 1]))
    if k == 2:
        path.lineTo(float(p[1, 0]), float(p[1, 1]))
        return path
    for i in range(1, k - 1):
        mx, my = (p[i] + p[i + 1]) / 2
        path.quadTo(float(p[i, 0]), float(p[i, 1]), float(mx), float(my))
    path.lineTo(float(p[k - 1, 0]), float(p[k - 1, 1]))
    return path


def _lay(
    colour: skia.Canvas,
    relief: skia.Canvas,
    st: Strokes,
    rng: np.random.Generator,
    orders: tuple = (),
) -> None:
    """Put a layer's dabs on the canvas: the body of each, then two or three streaks of the
    bristles in it (a little lighter, a little darker, ragged at the ends)."""
    pen = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeJoin=skia.Paint.kRound_Join,
    )
    grey = skia.Paint(pen)
    mark = skia.Paint(pen)
    mark.setAntiAlias(False)
    n = len(st.cnt)
    jit = rng.random((n, 3, 4))
    c8 = np.clip(st.rgb * 255 + 0.5, 0, 255).astype(int)
    for i in range(n):
        k = int(st.cnt[i])
        p = st.pts[i, :k]
        wd = float(st.width[i])
        path = _path(p, k)
        r, g, b = c8[i]
        pen.setStrokeWidth(wd)
        pen.setColor(skia.Color(int(r), int(g), int(b), 246))
        colour.drawPath(path, pen)
        t = int(255 * st.thick[i])
        grey.setStrokeWidth(wd)
        grey.setColor(skia.Color(t, t, t, 255))
        relief.drawPath(path, grey)
        if orders:  # when this dab is laid, 16 bits in two channels
            v = int(st.when[i] * 65534)
            mark.setStrokeWidth(wd)
            mark.setColor(skia.Color(v >> 8, v & 255, 0, 255))
            for o in orders:
                o.drawPath(path, mark)
        if wd < 9.0:
            continue
        along = p[-1] - p[0]
        ln = float(np.hypot(*along)) + 1e-6
        nx, ny = -along[1] / ln, along[0] / ln
        ux, uy = along[0] / ln, along[1] / ln
        for s in range(3 if wd > 24 else 2):
            j = jit[i, s]
            off = (j[0] - 0.5) * 0.78 * wd
            slip = (j[1] - 0.5) * 0.5 * wd
            dv = (j[2] - 0.5) * 38.0
            sub = skia.Path(path)
            sub.offset(nx * off + ux * slip, ny * off + uy * slip)
            pen.setStrokeWidth(wd * (0.16 + 0.2 * j[3]))
            pen.setColor(
                skia.Color(
                    int(np.clip(r + dv, 0, 255)),
                    int(np.clip(g + dv, 0, 255)),
                    int(np.clip(b + dv * 0.9, 0, 255)),
                    150,
                )
            )
            colour.drawPath(sub, pen)
            grey.setStrokeWidth(wd * 0.2)
            tt = int(np.clip(t + (j[2] - 0.5) * 160, 0, 255))
            grey.setColor(skia.Color(tt, tt, tt, 255))
            relief.drawPath(sub, grey)


def _pixels(surface: skia.Surface) -> np.ndarray:
    return np.asarray(surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))


def light(flat: np.ndarray, height: np.ndarray, scale: float, k: float = 0.30) -> np.ndarray:
    """Daylight from the upper left across the paint: the ridges of the strokes catch it, a
    little. (A sheen on the paint, not a modelled relief.)"""
    hgt = ndimage.gaussian_filter(height, 1.3 * scale)
    dx, dy = ndimage.sobel(hgt, 1), ndimage.sobel(hgt, 0)
    slope = np.clip(-(dx * 0.75 + dy * 0.65) * k, -0.06, 0.07)
    out = flat.astype(np.float32) * (1.0 + slope[..., None])
    return np.clip(out, 0, 255).astype(np.uint8)


def paint(
    src: np.ndarray,
    seed: int = 1,
    wide: int = WIDE,
    on: Painting | None = None,
    where: np.ndarray | None = None,
    keep_stages: bool = False,
    dab: float | None = None,
    sweep: tuple[float, float] = (0.35, 1.0),
    tall: int | None = None,
    mask: np.ndarray | None = None,
    held: bool = False,
) -> Painting:
    """Paint the motif src (h, w, 3 uint8 or float sRGB). on is a painting to paint over (the
    same size): dabs then go down only where it differs from the motif (and, with where, only
    inside that mask), which is how a figure changes its pose on a canvas that otherwise stays
    stroke for stroke. held: no dab leaves `where` (a broad dab begun at its edge otherwise lies
    half outside it, where nothing finer comes to cover it: over a dozen drawings of a head
    that is lifted, pale blobs gathered round the head). dab scales the brushes (1 is right
    for a canvas WIDE across shown whole).
    sweep is the way the painter works across the canvas (a direction; the film replays the
    dabs in that order). tall forces the canvas's height (motifs of one view differ by a row).
    mask (h, w, true inside) paints a cut-out on bare cloth that stays transparent round it: no
    stroke leaves the shape, so its edge is the edge of its own dabs."""
    rng = np.random.default_rng(seed)
    im = (
        Image.fromarray(np.asarray(src).astype(np.uint8))
        if np.asarray(src).dtype != np.float32
        else None
    )
    if im is None:
        im = Image.fromarray(np.clip(np.asarray(src) * 255, 0, 255).astype(np.uint8))
    tall = tall or round(wide * im.height / im.width)
    motif = (
        np.asarray(im.convert("RGB").resize((wide, tall), Image.LANCZOS), dtype=np.float32) / 255
    )
    sc = dab if dab else wide / WIDE
    # the motif without its drawn outlines and small print: a painter squints
    soft = np.stack(
        [ndimage.median_filter(motif[..., c], size=max(3, int(9 * sc)) | 1) for c in range(3)], -1
    )
    lab = palette(to_oklab(soft)).astype(np.float32)
    theta, busy = flow(lab[..., 0], rng, sc)
    info = skia.ImageInfo.Make(wide, tall, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    order = skia.Surface.MakeRaster(info)  # the dab on top of each px
    order.getCanvas().clear(skia.Color(0, 0, 0, 255))
    layer_order = skia.Surface.MakeRaster(info) if keep_stages else None
    sx, sy = sweep
    lo, hi = min(sx, 0) + min(sy, 0), max(sx, 0) + max(sy, 0)
    colour, relief = skia.Surface.MakeRaster(info), skia.Surface.MakeRaster(info)
    deep = None
    if mask is not None:  # how far inside the shape each place is, px
        mk = (
            np.asarray(
                Image.fromarray((np.asarray(mask) > 0).astype(np.uint8) * 255).resize(
                    (wide, tall), Image.BILINEAR
                )
            )
            > 127
        )
        deep = ndimage.distance_transform_edt(mk).astype(np.float32)
    if on is None and mask is not None:
        colour.getCanvas().clear(skia.Color(0, 0, 0, 0))
        relief.getCanvas().clear(skia.Color(70, 70, 70, 255))
    elif on is None:
        colour.getCanvas().clear(skia.Color4f(*GROUND, 1.0))
        relief.getCanvas().clear(skia.Color(70, 70, 70, 255))
    else:
        solid = np.full(on.flat.shape[:2], 255, np.uint8)
        grey = (np.clip(on.height, 0, 1) * 255).astype(np.uint8)
        colour.getCanvas().drawImage(
            skia.Image.fromarray(np.ascontiguousarray(np.dstack([on.flat, solid]))), 0, 0
        )
        relief.getCanvas().drawImage(
            skia.Image.fromarray(np.ascontiguousarray(np.dstack([grey, grey, grey, solid]))), 0, 0
        )
    inside = None
    if held and where is not None:  # how far inside what changed each place is, px
        inside = ndimage.distance_transform_edt(where).astype(np.float32)
    out = Painting(canvas=None, flat=None, height=None)
    for li, (radius, grid, most, often, wrong) in enumerate(LAYERS):
        r, gsp = radius * sc, grid * sc
        ref = np.stack([ndimage.gaussian_filter(lab[..., c], 0.42 * r) for c in range(3)], -1)
        px = _pixels(colour).astype(np.float32) / 255
        if deep is not None:  # bare cloth shows where nothing is laid yet
            px = px[..., :3] * px[..., 3:] + (1 - px[..., 3:]) * np.asarray(GROUND, np.float32)
        now = to_oklab(px[..., :3]).astype(np.float32)
        now = np.stack([ndimage.gaussian_filter(now[..., c], 0.42 * r) for c in range(3)], -1)
        err = np.sqrt(((now - ref) ** 2).sum(-1))
        gy, gx = np.mgrid[0 : int(tall / gsp) + 1, 0 : int(wide / gsp) + 1]
        cx = (gx.ravel() + rng.random(gx.size)) * gsp
        cy = (gy.ravel() + rng.random(gy.size)) * gsp
        keep = (cx < wide) & (cy < tall)
        cx, cy = cx[keep], cy[keep]
        e = err[cy.astype(int), cx.astype(int)]
        b = busy[cy.astype(int), cx.astype(int)]
        if on is None:
            go = (rng.random(len(cx)) < often * (0.30 + 0.70 * b if li else 1.0)) | (e > wrong)
        else:
            go = e > max(wrong, 0.05, 0.10 if li == 0 else 0.0)
            if where is not None:
                go &= where[cy.astype(int), cx.astype(int)]
        allow = None
        if deep is not None:
            allow = deep > min(0.85 * r, 0.5 * float(deep.max()))
            go &= allow[cy.astype(int), cx.astype(int)]
        elif inside is not None:
            allow = inside > min(0.85 * r, 0.5 * float(inside.max()))
            go &= allow[cy.astype(int), cx.astype(int)]
        cx, cy = cx[go], cy[go]
        if len(cx) == 0:
            continue
        # (a start can round up onto the canvas's last line as a float32: keep it inside)
        start = np.stack([np.minimum(cx, wide - 1.001), np.minimum(cy, tall - 1.001)], 1)
        start = start.astype(np.float32)
        col = ref[cy.astype(int), cx.astype(int)]
        b = busy[cy.astype(int), cx.astype(int)]
        # painting over a state, the strokes stay short: they must not run out of what changed
        pts, cnt = _trace(
            start,
            theta,
            ref,
            col,
            r * 1.15,
            most if on is None else 2,
            rng,
            (1.0 - b) * (li < 3) * (on is None),
            allow,
        )
        # when each dab is laid: the painter works across the canvas, not evenly
        across = (cx / wide * sx + cy / tall * sy - lo) / (hi - lo)
        when = np.clip(0.93 * across + 0.07 * rng.random(len(cx)), 0, 1)
        mixed = _colours(col, rng) if li < 4 else col + rng.normal(0, 0.012, col.shape)
        seq = np.argsort(when)
        st = Strokes(
            pts=pts[seq],
            cnt=cnt[seq],
            when=when[seq].astype(np.float32),
            width=(2 * r * rng.uniform(0.45, 1.08, len(cx)) ** 1.0)[seq].astype(np.float32),
            rgb=np.clip(from_oklab(mixed), 0, 1)[seq].astype(np.float32),
            lab=mixed[seq].astype(np.float32),
            thick=np.clip(0.25 + 0.6 * mixed[:, 0] + rng.normal(0, 0.08, len(cx)), 0.05, 1)[seq],
        )
        orders = (order.getCanvas(),)
        if keep_stages:
            layer_order.getCanvas().clear(skia.Color(255, 255, 0, 255))
            orders += (layer_order.getCanvas(),)
        _lay(colour.getCanvas(), relief.getCanvas(), st, rng, orders)
        out.layers.append(st)
        if keep_stages:
            out.stages.append(_pixels(colour)[..., :3].copy())
            o = _pixels(layer_order)
            out.arrival.append((o[..., 0].astype(np.uint16) << 8) | o[..., 1])
    o = _pixels(order)
    out.arrive = (o[..., 0].astype(np.uint16) << 8) | o[..., 1]
    px = _pixels(colour)
    if deep is not None:  # (_pixels gives the colour itself, not colour times cover)
        out.alpha = px[..., 3].copy()
        out.flat = px[..., :3].copy()
    else:
        out.flat = px[..., :3].copy()
    out.height = _pixels(relief)[..., 0].astype(np.float32) / 255
    out.canvas = light(out.flat, out.height, sc)
    return out


CACHE = Path(__file__).resolve().parent / "_cache"
VERSION = 6  # raise when the brush changes: cached canvases are painted again
KEEP = 12  # paintings held in memory at once (a canvas is about 16 MB)
_MEM: OrderedDict[str, list] = OrderedDict()


def changed(a: np.ndarray, b: np.ndarray, sc: float = 1.0) -> np.ndarray:
    """Where two motifs of one view really differ (a figure's new pose, a bus that has come),
    as a mask a little larger than the difference; what two renderings of the same wall or the
    same grass differ by is left out."""
    d = np.sqrt(((to_oklab(a) - to_oklab(b)) ** 2).sum(-1))
    d = ndimage.gaussian_filter(d, 3.0 * sc)
    floor = max(0.06, min(0.12, 2.6 * float(np.median(d))))
    m = ndimage.binary_opening(d > floor, iterations=max(1, round(2 * sc)))
    lab, n = ndimage.label(m)
    if n:  # a real change is a shape of some size that is strongly different somewhere
        idx = range(1, n + 1)
        size = ndimage.sum(m, lab, idx)
        peak = ndimage.maximum(d, lab, idx)
        m = np.isin(
            lab, 1 + np.flatnonzero((size > 500 * sc * sc) & (peak > max(0.13, 2.2 * floor)))
        )
    return ndimage.binary_dilation(m, iterations=max(1, round(10 * sc)))


def _fit(src: np.ndarray, wide: int, tall: int) -> np.ndarray:
    return (
        np.asarray(
            Image.fromarray(src).convert("RGB").resize((wide, tall), Image.LANCZOS),
            dtype=np.float32,
        )
        / 255
    )


def _save(f: Path, ps: list[Painting], strokes: bool) -> None:
    out = {"n": np.array(len(ps))}
    for i, p in enumerate(ps):
        out[f"canvas_{i}"] = p.canvas
        out[f"arrive_{i}"] = p.arrive
        if p.alpha is not None:
            out[f"alpha_{i}"] = p.alpha
    for k, (stage, arr) in enumerate(zip(ps[0].stages, ps[0].arrival)):
        out[f"stage_{k}"], out[f"arrival_{k}"] = stage, arr
    if strokes:
        for k, st in enumerate(ps[0].layers):
            for name in ("pts", "when", "cnt", "width", "rgb", "lab", "thick"):
                out[f"L{k}_{name}"] = getattr(st, name)
    CACHE.mkdir(exist_ok=True)
    tmp = f.with_suffix(f".{os.getpid()}.part.npz")
    np.savez_compressed(tmp, **out)
    tmp.replace(f)


def _load(f: Path) -> list[Painting]:
    z = np.load(f)
    ps = [
        Painting(
            canvas=z[f"canvas_{i}"],
            flat=None,
            height=None,
            arrive=z[f"arrive_{i}"],
            alpha=z[f"alpha_{i}"] if f"alpha_{i}" in z else None,
        )
        for i in range(int(z["n"]))
    ]
    k = 0
    while f"stage_{k}" in z:
        ps[0].stages.append(z[f"stage_{k}"])
        ps[0].arrival.append(z[f"arrival_{k}"])
        k += 1
    k = 0
    while f"L{k}_pts" in z:
        ps[0].layers.append(
            Strokes(
                **{
                    n: z[f"L{k}_{n}"]
                    for n in ("pts", "when", "cnt", "width", "rgb", "lab", "thick")
                }
            )
        )
        k += 1
    return ps


def kept(name: str, ident, make, strokes: bool = False) -> list[Painting]:
    """make()'s paintings, kept in bo/_cache under name (a canvas takes ten seconds to paint)
    and, the last KEEP of them, in memory. ident is everything the result depends on."""
    key = hashlib.sha1(repr((VERSION, strokes, ident)).encode()).hexdigest()[:16]
    hit = _MEM.get(name)
    if hit is not None and hit[0] == key:
        _MEM.move_to_end(name)
        return hit[1]
    f = CACHE / f"{name}.{key}.npz"
    if not f.exists():
        for old in CACHE.glob(f"{name}.*.npz"):
            old.unlink()
        _save(f, make(), strokes)
    ps = _load(f)
    _MEM[name] = (key, ps)
    while len(_MEM) > KEEP:
        _MEM.popitem(last=False)
    return ps


def _ident(src) -> tuple:
    if isinstance(src, str):
        return (src, Path(src).stat().st_mtime_ns)
    if callable(src):  # a motif built by code: named, and numbered by .rev
        return (src.__module__, src.__qualname__, getattr(src, "rev", 0))
    a = np.ascontiguousarray(src)
    return (a.shape, hashlib.sha1(a.tobytes()).hexdigest())


def _read(src) -> np.ndarray:
    if callable(src):
        return np.asarray(src())
    return np.asarray(Image.open(src).convert("RGB")) if isinstance(src, str) else np.asarray(src)


def painted(name: str, src, strokes: bool = False, **how) -> Painting:
    """paint(src, **how), kept under name. src is a picture file's path or an array; strokes
    keeps the dabs themselves too (for light on water, for leaves that stir)."""
    return kept(
        name, (_ident(src), sorted(how.items())), lambda: [paint(_read(src), **how)], strokes
    )[0]


def cut_out(name: str, src: np.ndarray, mask: np.ndarray, **how) -> Painting:
    """paint(src, mask=mask, **how), kept under name: something that stands on a canvas, painted
    by itself on bare cloth."""
    return kept(
        name,
        ("cut 2", _ident(src), _ident(mask), sorted(how.items())),
        lambda: [paint(np.asarray(src), mask=mask, **how)],
    )[0]


def chain(
    name: str, srcs: list, strokes: bool = False, seed: int = 1, exact: bool = False, **how
) -> list[Painting]:
    """One view in several states: the first motif painted whole, each next one painted over
    the state before only where the two motifs differ, so that everything else stays stroke for
    stroke and only what changed changes. exact: the motifs are one picture to the px but for
    what changed (an action's drawings laid on one place): every px that differs counts, a pen
    that moves a hand's breadth as much as a head that is lifted, and no dab leaves what
    changed (paint's held)."""

    def make() -> list[Painting]:
        ps = [paint(_read(srcs[0]), seed=seed, **how)]
        h, w = ps[0].canvas.shape[:2]
        fit = [_fit(_read(s), w, h) for s in srcs]
        sc = how.get("dab") or w / WIDE
        for i in range(1, len(srcs)):
            same = next((j for j in range(i) if _ident(srcs[j]) == _ident(srcs[i])), None)
            if same is not None:  # back to a state it was in before: that very canvas again
                old = ps[same]
                ps.append(
                    Painting(canvas=old.canvas, flat=old.flat, height=old.height, arrive=old.arrive)
                )
                continue
            where = changed(fit[i - 1], fit[i], sc)
            if exact:
                d = np.abs(fit[i - 1] - fit[i]).max(-1) > 0.04  # (the motifs are 0..1)
                d = ndimage.binary_opening(d, iterations=1)
                where = ndimage.binary_dilation(d, iterations=max(1, round(10 * sc)))
            nxt = paint(
                _read(srcs[i]),
                seed=seed + 17 * i,
                on=ps[-1],
                where=where,
                held=exact,
                **{**how, "tall": h, "wide": w, "keep_stages": False},
            )
            ps.append(nxt)
        return ps

    ident = ([_ident(s) for s in srcs], seed, sorted(how.items()), *((("exact", 2),) * exact))
    return kept(name, ident, make, strokes)


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("src", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--wide", type=int, default=WIDE)
    a = ap.parse_args()
    import time

    for i, s in enumerate(a.src):
        t0 = time.time()
        p = paint(np.asarray(Image.open(s).convert("RGB")), a.seed, a.wide)
        out = (
            Path(a.out)
            if len(a.src) == 1
            else Path(a.out).with_name(f"{Path(a.out).stem}_{Path(s).stem}.jpg")
        )
        Image.fromarray(p.canvas).save(out, quality=93)
        print(
            f"{out}  {p.canvas.shape[1]}x{p.canvas.shape[0]}, "
            f"{sum(len(st.cnt) for st in p.layers)} dabs, {time.time() - t0:.1f} s"
        )


if __name__ == "__main__":
    main()
