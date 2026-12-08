"""A motif taken apart by depth, so that a camera can move through it.

Each study in bx/art/plates has a depth map beside it in bx/art/depth (1 near, 0 far, made once
by a depth model: see depthmap.py). What stands up from the land (a figure, a tree, a pole, a
bus) is cut out as a CARD that stands at the depth of its own foot; the land and sky behind are
the BACK, with the cards' places filled in from what is beside them, and keep their depth at
every place. Each is painted by itself (bo/paint.py), so every edge is an edge of dabs.

    python -m bo.layers vil_j_a --out bo/_review/cut.jpg     (what stands up, numbered)
"""

from __future__ import annotations

import argparse
import hashlib
import os
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from mv.engine.palette import to_oklab

from .paint import CACHE, Painting, cut_out, painted
from .stage import MOTIFS, ROOT, TALL, WIDE, motif

DEPTH = ROOT / "bx" / "art" / "depth"
SHAPES_REV = 2  # raise when the way shapes are found changes


@cache
def depth(name: str) -> np.ndarray:
    """The depth map of a study at the study's size: 0 far to 1 near."""
    m = Image.open(MOTIFS / f"{name}.jpg")
    d = Image.open(DEPTH / f"{name}.png").resize(m.size, Image.BICUBIC)
    return np.clip(np.asarray(d, dtype=np.float32) / 65535, 0, 1)


def depth_named(key: str, size: tuple) -> np.ndarray | None:
    """The depth map kept under a name (a study's, or a picture built by code), at a size
    (w, h); None if there is none."""
    f = DEPTH / f"{key}.png"
    if not f.exists():
        return None
    d = Image.open(f).resize(size, Image.BICUBIC)
    return np.clip(np.asarray(d, dtype=np.float32) / 65535, 0, 1)


KINDS = ROOT / "bx" / "art" / "kinds"
PERSON, PLANT, WATER, SKY, BUILT = 1, 2, 3, 4, 5  # as bo/kindmap.py writes them


def kinds_named(key: str, shape: tuple) -> np.ndarray | None:
    """What each place of a study is (kindmap.py), at a shape (h, w); None if there is no map."""
    f = KINDS / f"{key}.png"
    if not f.exists():
        return None
    return np.asarray(Image.open(f).resize((shape[1], shape[0]), Image.NEAREST))


def field(d: np.ndarray, size: tuple, soften: float = 16.0) -> np.ndarray:
    """A whole canvas's depth, for moving it in one piece under a camera: every mass that stands
    on the land at one depth of its own, thin things with the land behind them, and all of it
    softened so that the canvas stretches a little round what is near instead of tearing.
    Given at a quarter of the canvas's size (w, h)."""
    row = land(d)
    out = d.copy()
    lab, n = ndimage.label(ndimage.binary_opening(standing(d, 0.03), iterations=1))
    if n:
        idx = np.arange(1, n + 1)
        area = ndimage.sum(np.ones_like(lab), lab, idx)
        mid = ndimage.median(d, lab, idx)
        big = 0.004 * d.size
        for k in range(n):
            sel = lab == k + 1
            out[sel] = (
                mid[k] if area[k] > big else np.minimum(d[sel], row[np.nonzero(sel)[0]] + 0.02)
            )
    w, h = size
    small = cv2.resize(out, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(small, (0, 0), soften / 4).astype(np.float32)


def people(d: np.ndarray, rgb: np.ndarray) -> list:
    """Where people stand in a study: each mass that stands up from the land and has skin in
    it, as (shape, (x0, y0, x1, y1)) in parts of the picture. (For what breathes.)"""
    h, w = d.shape
    lab_ = to_oklab(rgb.astype(np.float32) / 255)
    skin = (
        (lab_[..., 0] > 0.62)
        & (lab_[..., 1] > 0.012)
        & (lab_[..., 1] < 0.075)
        & (lab_[..., 2] > 0.025)
        & (lab_[..., 2] < 0.10)
    )
    lab, n = ndimage.label(ndimage.binary_opening(standing(d, 0.04), iterations=2))
    out = []
    for k in range(1, n + 1):
        sel = lab == k
        area = sel.sum()
        if not (0.003 * d.size < area < 0.5 * d.size):
            continue
        if (skin & sel).sum() < 0.02 * area:
            continue
        ys, xs = np.nonzero(sel)
        if ys.max() - ys.min() < 0.12 * h:
            continue
        out.append((sel, (xs.min() / w, ys.min() / h, (xs.max() + 1) / w, (ys.max() + 1) / h)))
    return out


def land(d: np.ndarray) -> np.ndarray:
    """The depth of the open land and sky at each height of the picture: what a row is where
    nothing stands on it (it only comes nearer toward the bottom)."""
    row = np.percentile(d, 22, axis=1)
    row = np.maximum.accumulate(ndimage.gaussian_filter1d(row, 4))
    return row.astype(np.float32)


def standing(d: np.ndarray, lift: float = 0.045) -> np.ndarray:
    """Where something stands up from the land: nearer than its row by more than lift."""
    return (d - land(d)[:, None]) > lift


def across(rgb: np.ndarray, hole: np.ndarray) -> np.ndarray:
    """Fill a hole from what is left and right of it in the same row (land lies in level bands:
    a horizon, the edge of a field and a road's verge go on behind what hid them)."""
    out = rgb.astype(np.float32).copy()
    xs = np.arange(rgb.shape[1])
    for y in np.flatnonzero(hole.any(1)):
        known = ~hole[y]
        if known.sum() < 2:
            continue
        for q in range(out.shape[2]):
            out[y, hole[y], q] = np.interp(xs[hole[y]], xs[known], out[y, known, q])
    soft = cv2.GaussianBlur(out, (0, 0), 3.0).reshape(out.shape)
    k = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2.0)[..., None]
    return out * (1 - k) + soft * k


def outward(rgb: np.ndarray, inside: np.ndarray) -> np.ndarray:
    """Carry a shape's colours out past its edge (each place takes the nearest place inside),
    so that the dabs on its edge are of its own colour."""
    _dist, (iy, ix) = ndimage.distance_transform_edt(~inside, return_indices=True)
    return rgb[iy, ix]


def refine(rgb: np.ndarray, mask: np.ndarray, grow: int = 9) -> np.ndarray:
    """A shape found in the depth map brought to the drawing's own edges (GrabCut between what is
    surely inside and surely outside it)."""
    ys, xs = np.nonzero(mask)
    if len(xs) < 50:
        return mask
    pad = 3 * grow
    y0, y1 = max(0, ys.min() - pad), min(mask.shape[0], ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(mask.shape[1], xs.max() + pad)
    m = mask[y0:y1, x0:x1]
    sure = ndimage.binary_erosion(m, iterations=grow)
    maybe = ndimage.binary_dilation(m, iterations=grow)
    g = np.full(m.shape, cv2.GC_BGD, np.uint8)
    g[maybe] = cv2.GC_PR_BGD
    g[m] = cv2.GC_PR_FGD
    g[sure] = cv2.GC_FGD
    if not sure.any() or (g == cv2.GC_BGD).sum() < 10:
        return mask
    bgd, fgd = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.setRNGSeed(7)  # GrabCut starts from a random guess: always the same one
    cv2.grabCut(
        np.ascontiguousarray(rgb[y0:y1, x0:x1, ::-1]), g, None, bgd, fgd, 3, cv2.GC_INIT_WITH_MASK
    )
    out = mask.copy()
    out[y0:y1, x0:x1] = ndimage.binary_opening((g == cv2.GC_FGD) | (g == cv2.GC_PR_FGD))
    return out


@dataclass(frozen=True)
class Cut:
    """What to cut out of a study as a card: the box it is in (parts of the picture), how far it
    stands up from the land, and, when its foot is not in the picture, how near it is."""

    name: str
    box: tuple  # x0, y0, x1, y1
    lift: float = 0.045
    near: float | None = None  # its depth 0..1 (None: the land's at its foot)
    edge: bool = True  # bring the shape to the drawing's own edges
    grow: int = 2
    least: float = 0.0  # only what is nearer than this
    poly: tuple = ()  # its outline by hand (parts of the picture), where depth cannot find it
    hide: tuple | None = None  # what nearer cards hide of it is carried on: None by its own
    #                            span, () not at all, or only inside this box
    minus: tuple = ()  # names of cuts whose shapes are taken out of this one
    auto: int | None = None  # the k-th largest mass that stands up, found by itself
    plus: tuple = ()  # rounds that are of it whatever the depth says ((cx, cy, rx, ry), parts
    #                   of the picture): a dark tyre on dark ground, which depth cannot tell apart


@dataclass
class Card:
    name: str
    paint: Painting
    near: float  # 0..1
    box: tuple  # canvas px (x0, y0, x1, y1) of its shape
    mask: np.ndarray  # study px


@dataclass
class Apart:
    back: Painting
    near: np.ndarray  # the back's depth at every place, canvas px / 4
    cards: list  # far to near
    size: tuple


def auto_cuts(d: np.ndarray, most: int = 4) -> tuple:
    """Cuts for whatever stands up from the land in a study, found by itself: the few largest
    masses (a figure, a group, a tree, a bus), each to be a card. A mass that fills most of the
    picture is left in the back (a face seen close)."""
    h, w = d.shape
    found = masses(d)
    return tuple(
        Cut(f"c{k}", (0.0, 0.0, 1.0, 1.0), auto=k, hide=()) for k in range(min(most, len(found)))
    )


def masses(d: np.ndarray) -> list:
    """What stands up from the land, the largest first: (h, w) bool each."""
    h, w = d.shape
    lab, n = ndimage.label(ndimage.binary_opening(standing(d, 0.05), iterations=3))
    if not n:
        return []
    idx = np.arange(1, n + 1)
    area = ndimage.sum(np.ones_like(lab), lab, idx)
    out = []
    for k in np.argsort(-area):
        if not (0.006 * d.size < area[k] < 0.5 * d.size):
            continue
        sel = lab == k + 1
        ys, xs = np.nonzero(sel)
        tall, wide = (ys.max() - ys.min()) / h, (xs.max() - xs.min()) / w
        if tall < 0.12 or (wide > 0.85 and tall < 0.3):  # a low band across the picture is land
            continue
        out.append(sel)
    return out


def shapes(key: str, m: np.ndarray, d: np.ndarray, cuts: tuple) -> list:
    """The cuts' shapes in the study, each (h, w) bool. They are found once and kept in bo/_cache:
    every process that renders must cut along the very same edges, or each would paint its own
    cards and the picture would change where their stretches of the film meet."""
    stamp = hashlib.sha1(m.tobytes() + d.tobytes()).hexdigest()[:16]
    name = hashlib.sha1(repr((SHAPES_REV, key, cuts, stamp)).encode()).hexdigest()[:16]
    f = CACHE / f"cut.{key}.{name}.npz"
    if not f.exists():
        ss = _shapes(m, d, cuts)
        CACHE.mkdir(exist_ok=True)
        tmp = f.with_suffix(f".{os.getpid()}.part.npz")
        np.savez_compressed(
            tmp, shape=np.array(d.shape), **{f"s{k}": np.packbits(s) for k, s in enumerate(ss)}
        )
        tmp.replace(f)
    z = np.load(f)
    h, w = (int(v) for v in z["shape"])
    return [np.unpackbits(z[f"s{k}"])[: h * w].reshape(h, w).astype(bool) for k in range(len(cuts))]


def _shapes(m: np.ndarray, d: np.ndarray, cuts: tuple) -> list:
    h, w = d.shape
    out = []
    found = masses(d) if any(c.auto is not None for c in cuts) else []
    for c in cuts:
        box = np.zeros((h, w), bool)
        box[
            round(c.box[1] * h) : round(c.box[3] * h), round(c.box[0] * w) : round(c.box[2] * w)
        ] = True
        if c.auto is not None:
            s = found[c.auto]
        else:
            s = standing(d, c.lift) & box & (d >= c.least)
        if c.poly:
            im = Image.new("L", (w, h), 0)
            ImageDraw.Draw(im).polygon([(x * w, y * h) for x, y in c.poly], fill=255)
            s = np.asarray(im) > 127
        lab, n = ndimage.label(s)
        if n > 1:  # the small bits are not it
            size = ndimage.sum(s, lab, range(1, n + 1))
            s = np.isin(lab, 1 + np.flatnonzero(size > 0.04 * size.max()))
        if c.edge:
            s = refine(m, s) & ndimage.binary_dilation(box, iterations=6)
        s = ndimage.binary_fill_holes(ndimage.binary_dilation(s, iterations=c.grow))
        if c.plus:
            yy, xx = np.mgrid[:h, :w]
            for cx, cy, rx, ry in c.plus:
                s = s | (((xx - cx * w) / (rx * w)) ** 2 + ((yy - cy * h) / (ry * h)) ** 2 <= 1.0)
        out.append(s)
    by = {c.name: s for c, s in zip(cuts, out)}
    for k, c in enumerate(cuts):
        for other in c.minus:
            out[k] = out[k] & ~by[other]
        if c.auto is not None:  # no place belongs to two cards: the earlier (larger) keeps it
            for j in range(k):
                out[k] = out[k] & ~out[j]
    return out


def apart(name: str, cuts: tuple = (), seed: int = 1, behind: tuple | None = None, **how) -> Apart:
    """A study as a back and cards, painted. behind = (study, box) names another study of the
    same view that shows, inside the box, what is behind the cards (the same place before the bus
    came)."""
    return apart_of(name, motif(name), depth(name), cuts, seed, behind, **how)


def apart_of(
    key: str,
    m: np.ndarray,
    d: np.ndarray,
    cuts: tuple = (),
    seed: int = 1,
    behind: tuple | None = None,
    **how,
) -> Apart:
    """A picture m with its depth d as a back and cards, painted and kept under key."""
    h, w = d.shape
    if m.shape[:2] != (h, w):
        m = np.asarray(Image.fromarray(m).resize((w, h), Image.LANCZOS))
    ss = shapes(key, m, d, cuts)
    row = land(d)
    feet = []
    for c, s in zip(cuts, ss):
        ys = np.flatnonzero(s.any(1))
        foot = float(row[min(h - 1, ys.max())]) if len(ys) else 0.5
        if c.auto is not None and len(ys):  # a mass found by itself stands where it is seen to
            foot = float(np.median(d[s]))
        feet.append(c.near if c.near is not None else foot)
    order = np.argsort(feet)
    union = np.zeros((h, w), bool)
    for s in ss:
        union |= s
    hole = ndimage.binary_dilation(union, iterations=7)
    gone = hole
    clean = m
    if behind is not None:
        other = np.asarray(Image.fromarray(motif(behind[0])).resize((w, h), Image.LANCZOS))
        x0, y0, x1, y1 = behind[1]
        box = np.zeros((h, w), bool)
        box[round(y0 * h) : round(y1 * h), round(x0 * w) : round(x1 * w)] = True
        k = cv2.GaussianBlur((hole & box).astype(np.float32), (0, 0), 3.0)[..., None]
        clean = (m * (1 - k) + other * k).astype(np.uint8)
        seam = gone & box
        hole = hole & ~box
    clean = np.clip(across(clean, hole), 0, 255).astype(np.uint8)
    if behind is not None:
        # where the box ends behind a card, the other study meets what was carried across the
        # hole at a straight line (a wall of two tones, a step from top to bottom): there the
        # two are drawn into each other sideways, over a broad band
        far = 2.0 * cv2.GaussianBlur(box.astype(np.float32), (0, 0), 26.0) - 1.0
        band = np.clip(1.0 - np.abs(far), 0.0, 1.0) * ndimage.binary_dilation(seam, iterations=30)
        band = cv2.GaussianBlur(band.astype(np.float32), (0, 0), 6.0)[..., None]
        drawn = cv2.GaussianBlur(clean.astype(np.float32), (0, 0), sigmaX=34.0, sigmaY=1.5)
        clean = np.clip(clean * (1 - band) + drawn * band, 0, 255).astype(np.uint8)
    dback = across(d[..., None], gone)[..., 0]
    # what is left standing in the back (a far tree, a pole, a house) is all at one depth, so
    # that it moves in one piece and does not bend
    lab, n = ndimage.label(ndimage.binary_opening(standing(d, 0.03) & ~gone, iterations=1))
    if n:
        idx = np.arange(1, n + 1)
        size = ndimage.sum(np.ones_like(lab), lab, idx)
        mid = ndimage.median(d, lab, idx)
        for k in range(n):
            sel = lab == k + 1
            # a mass (a wood, a house) keeps its own depth; a thin thing left in the back (a far
            # post) lies with the land behind it, or the picture would tear round it
            dback[sel] = (
                mid[k] if size[k] > 6000 else np.minimum(dback[sel], row[np.nonzero(sel)[0]] + 0.02)
            )
    dback = cv2.GaussianBlur(dback, (0, 0), 6.0)
    how = {"wide": WIDE, "tall": TALL, "dab": 1.0, **how}
    back = painted(f"{key}__back", clean, seed=seed, **how)
    cards = []
    for k in order:
        c, s = cuts[k], ss[k]
        if not s.any():
            continue
        # what a nearer card hides of this one is carried on behind it, row by row
        nearer = np.zeros((h, w), bool)
        for j in order[list(order).index(k) + 1 :]:
            nearer |= ss[j]
        full = s
        src = m
        if c.hide:
            x0, y0, x1, y1 = c.hide
            box = np.zeros((h, w), bool)
            box[round(y0 * h) : round(y1 * h), round(x0 * w) : round(x1 * w)] = True
            full = s | (nearer & box)
            src = np.clip(across(m, ndimage.binary_dilation(nearer, iterations=5) & full), 0, 255)
            src = src.astype(np.uint8)
        elif c.hide is None and (nearer & ndimage.binary_dilation(s, iterations=12)).any():
            cols = np.flatnonzero(s.any(0))
            top = np.full(w, h, int)
            bot = np.zeros(w, int)
            top[cols] = np.argmax(s[:, cols], 0)
            bot[cols] = h - 1 - np.argmax(s[::-1, cols], 0)
            top = ndimage.minimum_filter1d(top, 61)
            bot = ndimage.maximum_filter1d(bot, 61)
            yy = np.arange(h)[:, None]
            span = (yy >= top[None, :]) & (yy <= bot[None, :])
            hid = nearer & span & ndimage.binary_dilation(s, iterations=40)
            full = s | hid
            src = np.clip(across(m, ndimage.binary_dilation(nearer, iterations=5) & full), 0, 255)
            src = src.astype(np.uint8)
        ext = outward(src, full)
        p = cut_out(f"{key}__{c.name}", ext, full, seed=seed + 3 * k + 1, **how)
        ys, xs = np.nonzero(full)
        sc = how["wide"] / w
        box = (xs.min() * sc, ys.min() * sc, (xs.max() + 1) * sc, (ys.max() + 1) * sc)
        cards.append(Card(c.name, p, float(feet[k]), box, full))
    ch, cw = back.canvas.shape[:2]
    small = cv2.resize(dback, (cw // 4, ch // 4), interpolation=cv2.INTER_AREA)
    return Apart(back, small.astype(np.float32), cards, (cw, ch))


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("name")
    ap.add_argument("--out", required=True)
    ap.add_argument("--lift", type=float, default=0.045)
    a = ap.parse_args()
    m, d = motif(a.name), depth(a.name)
    s = standing(d, a.lift)
    lab, n = ndimage.label(ndimage.binary_opening(s, iterations=2))
    out = m.astype(np.float32)
    rng = np.random.default_rng(1)
    for k in range(1, n + 1):
        sel = lab == k
        if sel.sum() < 400:
            continue
        out[sel] = out[sel] * 0.45 + 255 * 0.55 * rng.uniform(0.2, 1.0, 3)
    im = Image.fromarray(out.astype(np.uint8))
    side = Image.fromarray((np.dstack([d, d, d]) * 255).astype(np.uint8))
    pg = Image.new("RGB", (im.width * 2, im.height))
    pg.paste(im, (0, 0))
    pg.paste(side, (im.width, 0))
    pg.save(Path(a.out), quality=90)
    print(a.out, n, "shapes; land:", np.round(land(d)[:: max(1, len(d) // 12)], 2))


if __name__ == "__main__":
    main()
