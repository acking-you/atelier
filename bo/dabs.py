"""Things painted on top of a canvas that move: a child, a dog, a bus, a dragonfly, glints on
water. Each is laid in dabs of the same brush as the painting (bo/paint.py), so it belongs to the
canvas, and each dab keeps its own place on the thing and its own bristle marks from frame to
frame (they depend on a seed, never on the time), so nothing boils while it moves.

A figure is painted FROM DRAWINGS: a strip of drawings of an action (bx/art/sprites, drawn for
version 6) is the model; each drawing is painted once, in dabs on a lattice shared by all of
them, and at any moment the figure is exactly one of them. The figure's anatomy and action are
the drawing's, the paint is ours.

Everything here draws in canvas pixels on a skia canvas that already carries the camera.
"""

from __future__ import annotations

import json
import math
import os
from functools import cache
from pathlib import Path

import numpy as np
import skia
from PIL import Image, ImageDraw
from scipy import ndimage

from mv.engine.prims import hash01

RGB = tuple[float, float, float]
TAU = 2 * math.pi
CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())
STRIPS = Path(__file__).resolve().parent.parent / "bx" / "art" / "sprites"
CACHE = Path(__file__).resolve().parent / "_cache"


def _col(rgb, a: float = 1.0, dv: float = 0.0) -> int:
    r, g, b = (min(1.0, max(0.0, float(c) + dv)) for c in rgb)
    return skia.Color(int(r * 255), int(g * 255), int(b * 255), int(max(0.0, min(1.0, a)) * 255))


def dab(
    c: skia.Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    width: float,
    rgb,
    seed: int,
    alpha: float = 1.0,
    bend: float = 0.0,
) -> None:
    """One loaded stroke from (x0, y0) to (x1, y1): its body, and the streaks of the bristles."""
    pen = skia.Paint(
        AntiAlias=True,
        Style=skia.Paint.kStroke_Style,
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeWidth=width,
        Color=_col(rgb, 0.96 * alpha),
    )
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / ln, dx / ln
    path = skia.Path()
    path.moveTo(x0, y0)
    path.quadTo((x0 + x1) / 2 + nx * bend * ln, (y0 + y1) / 2 + ny * bend * ln, x1, y1)
    c.drawPath(path, pen)
    if width < 5.0:
        return
    j = hash01(np.arange(8) + seed * 131)
    for s in range(2):
        off = (j[s * 4] - 0.5) * 0.7 * width
        slip = (j[s * 4 + 1] - 0.5) * 0.4 * width
        sub = skia.Path(path)
        sub.offset(nx * off + dx / ln * slip, ny * off + dy / ln * slip)
        pen.setStrokeWidth(width * (0.18 + 0.18 * j[s * 4 + 3]))
        pen.setColor(_col(rgb, 0.6 * alpha, (j[s * 4 + 2] - 0.5) * 0.16))
        c.drawPath(sub, pen)


def shadow(c: skia.Canvas, x: float, y: float, w: float, alpha: float = 0.3) -> None:
    """Where something stands on the ground: a cool flat dab under it."""
    dab(c, x - w / 2, y, x + w / 2, y, max(2.0, w * 0.2), (0.30, 0.28, 0.48), 7, alpha)


# drawings mended before they are painted: boxes (from the anchor, strip px) in which a shape
# that belongs to nothing was drawn (a strip of shirt behind the arm of the boy on the seat, which
# the owner saw as a third arm)
MEND = {"vil_k_seat": [(-160, -455, -110, -318)]}


def _mend(cell: np.ndarray, ax: float, ay: float, boxes) -> None:
    """Take out of a drawing (RGBA 0..1, changed in place) every flat shape that lies wholly
    inside one of the boxes, and the bit of outline left hanging beside it."""
    a = cell[..., 3]
    fill = (a > 0.8) & (cell[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32) > 0.45)
    lab, _n = ndimage.label(fill)
    bad = np.zeros(a.shape, bool)
    for x0, y0, x1, y1 in boxes:
        inside = np.zeros(a.shape, bool)
        inside[
            max(0, int(ay + y0)) : max(0, int(ay + y1)), max(0, int(ax + x0)) : max(0, int(ax + x1))
        ] = True
        for k in np.unique(lab[inside & fill]):
            shape = lab == k
            if not (shape & ~inside).any():
                bad |= shape
    if not bad.any():
        return
    near = ndimage.binary_dilation(bad, iterations=9)
    a[bad] = 0
    solid = ndimage.binary_opening(a > 0.5, structure=np.ones((9, 9), bool))
    a[near & ~solid] = 0


class Strip:
    """An action painted from a strip of drawings. Each drawing is a POSE, painted once: an
    undercoat of the drawing's own colours inside its outline, then dabs on a lattice that is the
    same for every pose (so what does not move is painted the same from pose to pose and nothing
    boils): large dabs only deep inside a shape, finer ones where the large left the colour wrong,
    and the whole kept inside the drawing's outline. At any moment the figure is exactly one pose.

    What went wrong before, each time as a double image for the owner: fading one drawing into the
    next (two poses at once); dabs travelling from one pose to the next (a hand in two places);
    and dabs larger than the limb they stood for, spilling past the outline (a second, fatter
    head and arm behind the real ones)."""

    TIERS = (0.050, 0.027, 0.0135, 0.007)  # dab radii as parts of the figure's standing height
    NEED = (0.0, 0.055, 0.055, 0.075)  # how wrong the colour must be for a dab of that size
    FINEST_PX = 2.1  # a figure drawn small is painted with the larger dabs only: no dab under this
    VERSION = 3

    def __init__(
        self,
        name: str,
        seed: int = 5,
        stand: float | None = None,
        soft: bool | float = False,
        up: int = 1,
        fine: bool = False,
    ):
        """stand: the height (strip px) the dabs are sized for, when the drawings are pieces of a
        figure and not whole figures (bo/kit.py). soft: the drawings' ink lines are taken out
        before they are painted (a figure drawn large is otherwise ringed with dashes of ink);
        a number is how wide a line is, as a part of the standing height (a thin thing drawn
        with a heavy line: a sheet of paper). up: the drawings are enlarged so many times
        before they are painted (a figure drawn small and shown large: painted at its drawn
        size and then enlarged, its dabs were soft blobs beside the canvas's own). fine: the
        small dark marks of faces and hands are put back over the dabs (_features)."""
        meta = json.loads((STRIPS / f"{name}.json").read_text())
        if stand:
            meta["stand"] = stand
        drawn = Image.open(STRIPS / f"{name}.png").convert("RGBA")
        if up > 1:
            drawn = drawn.resize((drawn.width * up, drawn.height * up), Image.LANCZOS)
            meta["stand"] = meta["stand"] * up
            for f in meta["frames"]:
                for key in ("x", "y", "w", "h", "ax", "ay"):
                    f[key] = f[key] * up
        sheet = np.asarray(drawn, dtype=np.float32) / 255
        self.stand, self.up = float(meta["stand"]), up
        fr = meta["frames"]
        for f in fr if name in MEND else ():
            _mend(
                sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]],
                f["ax"],
                f["ay"],
                MEND[name],
            )
        marks = (
            [_features(sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]], self.stand)
             for f in fr]
            if fine
            else None
        )  # fmt: skip
        if soft:
            for f in fr:
                cell = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
                _unline(cell, self.stand, 0.0075 if soft is True else float(soft))
        self.n = len(fr)
        pad = 4
        left = int(max(f["ax"] for f in fr)) + pad
        up = int(max(f["ay"] for f in fr)) + pad
        bw = left + int(max(f["w"] - f["ax"] for f in fr)) + pad
        bh = up + int(max(f["h"] - f["ay"] for f in fr)) + pad
        self.anchor = (left, up)
        self.size = (bw, bh)
        rng = np.random.default_rng(seed)
        lattice = []
        for r in (q * self.stand for q in self.TIERS):
            gap = 1.3 * r
            gx, gy = np.meshgrid(np.arange(0, bw, gap), np.arange(0, bh, gap))
            pts = np.stack([gx.ravel(), gy.ravel()], 1) + rng.uniform(-0.4, 0.4, (gx.size, 2)) * gap
            pts = np.clip(pts, 0, [bw - 1, bh - 1]).astype(np.float32)
            lattice.append(
                (
                    pts,
                    r * rng.uniform(0.8, 1.1, len(pts)),
                    rng.uniform(1.1, 1.9, len(pts)),
                    rng.normal(0.0, 1.0, (len(pts), 3)) * np.array([0.028, 0.028, 0.032]),
                )
            )
        noise = ndimage.gaussian_filter(rng.normal(0, 1, (bh, bw)), 1.2) * 2.2
        # painted once and kept: poses[detail][drawing], detail 1 (loose) to 3 (fine)
        src = STRIPS / f"{name}.png"
        how = "" if not soft else "~soft2" if soft is True else f"~soft{soft}"
        tag = (f"{name}@{round(stand)}" if stand else name) + how + (f"~up{up}" if up > 1 else "")
        tag += "~fine" if fine else ""
        keep = CACHE / f"strip_{tag}.{self.VERSION}.{int(src.stat().st_mtime)}.npz"
        if keep.exists():
            z = np.load(keep)
            arrs = {d: [z[f"{d}_{i}"] for i in range(self.n)] for d in (1, 2, 3)}
        else:
            arrs = {1: [], 2: [], 3: []}
            for i, f in enumerate(fr):
                box = np.zeros((bh, bw, 4), np.float32)
                x0, y0 = left - round(f["ax"]), up - round(f["ay"])
                box[y0 : y0 + f["h"], x0 : x0 + f["w"]] = sheet[
                    f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]
                ]
                fine = None
                if marks is not None:
                    fine = np.zeros((bh, bw, 4), np.float32)
                    fine[y0 : y0 + f["h"], x0 : x0 + f["w"]] = marks[i]
                for d in (1, 2, 3):
                    arrs[d].append(_finished(self._paint(box, lattice[: d + 1], noise, d), fine))
            CACHE.mkdir(exist_ok=True)
            for old in CACHE.glob(f"strip_{tag}.*.npz"):
                if old != keep and ".part." not in old.name:
                    old.unlink(missing_ok=True)
            # written aside and then moved into place: a strip several shots use is painted by
            # several processes at once from an empty cache, and one of them read the file
            # while another was still writing it (zipfile.BadZipFile)
            tmp = keep.with_suffix(f".{os.getpid()}.part.npz")
            np.savez_compressed(tmp, **{f"{d}_{i}": a for d in arrs for i, a in enumerate(arrs[d])})
            tmp.replace(keep)
        self.poses = {
            d: [
                skia.Image.frombytes(
                    np.ascontiguousarray(a).tobytes(),
                    (bw, bh),
                    skia.kRGBA_8888_ColorType,
                    skia.kUnpremul_AlphaType,
                )
                for a in arrs[d]
            ]
            for d in arrs
        }

    def _paint(self, box: np.ndarray, lattice, noise, detail: int) -> np.ndarray:
        bh, bw = box.shape[:2]
        alpha = box[..., 3]
        # a painter squints: the drawn outline and the small print go (more of them for a figure
        # that will be small)
        size = max(3, int((0.006 if detail == 3 else 0.013) * self.stand)) | 1
        rgb0 = np.stack([ndimage.median_filter(box[..., q], size=size) for q in range(3)], -1)
        pre = rgb0 * alpha[..., None]

        def soft(sigma):
            a = ndimage.gaussian_filter(alpha, sigma)
            rgb = np.stack([ndimage.gaussian_filter(pre[..., q], sigma) for q in range(3)], -1)
            return rgb / np.maximum(a, 1e-3)[..., None], a

        lum = pre @ np.array([0.3, 0.59, 0.11], np.float32) + 0.5 * (1 - alpha)
        g = ndimage.gaussian_filter(lum, 2.5)
        gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
        jxx, jyy, jxy = (ndimage.gaussian_filter(v, 7.0) for v in (gx * gx, gy * gy, gx * gy))
        along = 0.5 * np.arctan2(2 * jxy, jxx - jyy) + math.pi / 2
        # the undercoat: the drawing's colours, softened, everywhere the figure is
        under, _ = soft(self.TIERS[detail] * self.stand * (1.0 if detail == 3 else 0.7))
        coat = np.dstack([np.clip(under, 0, 1), np.ones((bh, bw), np.float32)])
        surf = skia.Surface.MakeRaster(
            skia.ImageInfo.Make(bw, bh, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
        )
        c = surf.getCanvas()
        c.drawImage(skia.Image.fromarray(np.ascontiguousarray((coat * 255).astype(np.uint8))), 0, 0)
        pen = skia.Paint(
            AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap
        )
        for k, (pts, rad, lng, jit) in enumerate(lattice):
            r = self.TIERS[k] * self.stand
            want, _ = soft(0.38 * r)
            deep = ndimage.gaussian_filter(alpha, 0.55 * r)  # how far inside the outline
            now = np.asarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType))
            now = now[..., :3].astype(np.float32) / 255
            now = np.stack([ndimage.gaussian_filter(now[..., q], 0.38 * r) for q in range(3)], -1)
            px, py = pts[:, 0].astype(int), pts[:, 1].astype(int)
            wrong = np.linalg.norm(want[py, px] - now[py, px], axis=1)
            go = (deep[py, px] > (0.86 if k < 2 else 0.62)) & (wrong >= self.NEED[k])
            col = np.clip(want[py, px] + jit * (1.0 if k < 2 else 0.5), 0, 1)
            ang = along[py, px]
            for n in np.flatnonzero(go):
                hl = lng[n] * rad[n] / 2
                dx, dy = math.cos(ang[n]) * hl, math.sin(ang[n]) * hl
                pen.setStrokeWidth(float(2 * rad[n]))
                pen.setColor(
                    skia.Color(
                        int(col[n, 0] * 255), int(col[n, 1] * 255), int(col[n, 2] * 255), 245
                    )
                )
                c.drawLine(
                    float(pts[n, 0] - dx),
                    float(pts[n, 1] - dy),
                    float(pts[n, 0] + dx),
                    float(pts[n, 1] + dy),
                    pen,
                )
        out = np.asarray(
            surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        ).copy()
        # everything stays inside the drawing's outline; the edge is a brush's, a little uneven
        edge = ndimage.gaussian_filter(alpha, 1.3) + 0.06 * noise
        keep = np.clip((edge - 0.42) / 0.2, 0.0, 1.0)
        keep = keep * keep * (3 - 2 * keep)
        out[..., 3] = (keep * 255).astype(np.uint8)
        return out

    def draw(
        self,
        c: skia.Canvas,
        x: float,
        y: float,
        h: float,
        phase: float,
        face: float = 1.0,
        loop: bool = True,
        tint=(1.0, 1.0, 1.0),
        alpha: float = 1.0,
        ground: bool = True,
        turn: float = 0.0,
        detail: int | None = None,
    ) -> None:
        """The figure h px tall (standing), its feet at (x, y). phase counts the action: cycles of
        a looping strip, or 0..1 through a strip that plays once. The pose is the drawing the
        phase has reached; give a phase that steps in whole frames (stepped) for an even beat.
        turn: degrees it is turned about its feet. detail: the brush (1 loose to 3 fine), for a
        face that must be read at a size the rule below would paint loosely."""
        if loop:
            i = int(math.floor((phase % 1.0) * self.n + 1e-6)) % self.n
        else:
            i = min(self.n - 1, int(min(max(phase, 0.0), 1.0) * self.n))
        k = h / self.stand
        if ground:
            shadow(c, x, y + 2 * k, 0.42 * h, 0.26 * alpha)
        p = skia.Paint(AntiAlias=True, Alphaf=alpha)
        if tuple(tint) != (1.0, 1.0, 1.0):
            p.setColorFilter(
                skia.ColorFilters.Blend(
                    skia.Color4f(tint[0], tint[1], tint[2], 1.0).toColor(), skia.BlendMode.kModulate
                )
            )
        c.save()
        c.translate(x, y)
        if turn:
            c.rotate(turn)
        c.scale(k * face, k)
        detail = detail or (
            3
            if self.TIERS[3] * h >= self.FINEST_PX
            else 2
            if self.TIERS[2] * h >= self.FINEST_PX
            else 1
        )
        c.drawImage(self.poses[detail][i], -self.anchor[0], -self.anchor[1], CUBIC, p)
        c.restore()


def stepped(t: float, t0: float, frames: int, poses: int, fps: int = 30) -> float:
    """The phase of an action that started at t0 and holds each of its drawings for a whole number
    of frames (drawn animation's twos and threes), for Strip.draw."""
    return math.floor((t - t0) * fps / frames + 1e-6) / poses


def _features(cell: np.ndarray, stand: float) -> np.ndarray:
    """The small dark marks inside faces and hands (eyes, brows, a mouth, the rims of glasses),
    RGBA 0..1. The squint and the dabs kept some of them and lost others, drawing by drawing, and
    a face blinked its eyes from frame to frame; put back over the dabs, as a painter finishes a
    face with a fine brush, they are the same in every drawing."""
    rgb, a = cell[..., :3], cell[..., 3]
    hi, lo = rgb.max(axis=-1), rgb.min(axis=-1)
    sat = (hi - lo) / np.maximum(hi, 1e-3)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    skin = (a > 0.9) & (hi > 0.55) & (sat > 0.1) & (sat < 0.62) & (r >= g) & (g >= 0.92 * b)
    skin &= (r - b) > 0.06
    skin = ndimage.binary_opening(skin, iterations=1)
    lab, n = ndimage.label(skin)
    if n:
        # faces and hands, not a sweater of the same colour: patches neither specks nor large
        size = ndimage.sum(skin, lab, index=np.arange(1, n + 1))
        ok = (size >= (0.012 * stand) ** 2) & (size <= 0.03 * stand**2)
        skin = np.isin(lab, np.flatnonzero(ok) + 1)
    grow = max(2, round(0.006 * stand))
    region = ndimage.binary_fill_holes(ndimage.binary_closing(skin, iterations=grow))
    inner = ndimage.binary_erosion(region, iterations=max(1, round(0.003 * stand)))
    lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    dark = np.clip((0.55 - lum) / 0.25, 0.0, 1.0) * inner * (a > 0.5)
    return np.dstack([rgb, np.clip(0.92 * ndimage.gaussian_filter(dark, 0.6), 0.0, 1.0)])


def _finished(painted: np.ndarray, fine: np.ndarray | None) -> np.ndarray:
    """A painted pose (RGBA uint8) with the fine marks of _features laid over it."""
    if fine is None:
        return painted
    fa = fine[..., 3:4]
    out = painted.astype(np.float32) / 255
    out[..., :3] = out[..., :3] * (1 - fa) + fine[..., :3] * fa
    out[..., 3] = np.maximum(out[..., 3], fa[..., 0])
    return (out * 255 + 0.5).astype(np.uint8)


def _unline(cell: np.ndarray, stand: float, part: float = 0.0075) -> None:
    """Take the ink line from round a drawing (RGBA 0..1, changed in place): its outline takes
    the colour just inside it. What is drawn within (a face, a fold, a stripe) stays: a painter
    leaves out the contour, not the eyes."""
    a = cell[..., 3] > 0.5
    if not a.any():
        return
    w = max(2, round(part * stand))
    inner = ndimage.binary_erosion(a, iterations=w)
    if not inner.any():
        return
    idx = ndimage.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    cell[..., :3] = cell[..., :3][idx[0], idx[1]]  # the rim, and all outside, from just inside


def _alpha(img: skia.Image) -> np.ndarray:
    return np.asarray(
        img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    )[..., 3]


def head_of(a: np.ndarray) -> tuple:
    """The middle of a drawing's upper part (a kite's body, above its tail)."""
    ys, xs = np.nonzero(a > 60)
    top = ys < ys.min() + 0.42 * (ys.max() - ys.min())
    return float(xs[top].mean()), float(ys[top].mean())


def top_of(a: np.ndarray) -> tuple:
    """A drawing's highest point (the end of a stick held up)."""
    ys, xs = np.nonzero(a > 60)
    top = ys <= ys.min() + 3
    return float(xs[top].mean()), float(ys.min())


def reach_of(a: np.ndarray) -> tuple:
    """A drawing's point furthest up and to the right (the end of a stick held out)."""
    ys, xs = np.nonzero(a > 60)
    k = int(np.argmax(xs - 0.6 * ys))
    return float(xs[k]), float(ys[k])


class Held:
    """A strip's drawings, painted, each held by a place of its own that hold(alpha) finds: a
    kite by its body (its tail changes the drawing's box, the body must not jump)."""

    def __init__(self, name: str, hold, soft: bool | float = False, detail: int = 2):
        st = Strip(name, soft=soft)
        self.stand, self.n = st.stand, st.n
        self.imgs = st.poses[detail]
        self.at = [hold(_alpha(img)) for img in self.imgs]

    def draw(
        self, c: skia.Canvas, x: float, y: float, h: float, i: int, turn: float = 0.0,
        alpha: float = 1.0,
    ) -> None:  # fmt: skip
        """Drawing i with its held place at (x, y), the whole drawn for a standing height h."""
        k = h / self.stand
        ax, ay = self.at[i % self.n]
        c.save()
        c.translate(x, y)
        if turn:
            c.rotate(turn)
        c.scale(k, k)
        c.drawImage(
            self.imgs[i % self.n], -ax, -ay, CUBIC, skia.Paint(AntiAlias=True, Alphaf=alpha)
        )
        c.restore()


def tips(st: "Strip", find) -> list:
    """For each drawing of a strip, where find(alpha) is from its feet, in parts of its standing
    height: (dx, dy). (Where a sparkler's sparks belong.)"""
    out = []
    for img in st.poses[3]:
        x, y = find(_alpha(img))
        out.append(((x - st.anchor[0]) / st.stand, (y - st.anchor[1]) / st.stand))
    return out


def shown(st: Strip, c: skia.Canvas, x: float, y: float, k: float, i: int, **how) -> None:
    """Drawing i of a strip with its mark at (x, y), a px of the drawing as it was drawn (before
    any enlarging) k canvas px."""
    st.draw(c, x, y, st.stand / st.up * k, (i + 0.5) / st.n, loop=False, ground=False, **how)


def rgba_image(rgb: np.ndarray, alpha: np.ndarray) -> skia.Image:
    rgba = np.ascontiguousarray(np.dstack([rgb, alpha]))
    return skia.Image.frombytes(
        rgba.tobytes(), (rgba.shape[1], rgba.shape[0]),
        skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType,
    )  # fmt: skip


class Swing:
    """ONE drawing of a strip, still, of which only a forearm and its hand move: someone who
    waves. (Asked for as a strip of the whole figure, codex draws the body anew in every drawing
    and the figure writhes: the owner's word for the young man at the train's window.) The
    pieces are cut from the painted drawing, their shapes given in the drawing's own px: the
    hand above the cuff, the sleeve from the cuff down to the elbow, and what is gone from the
    body (a little less than hand and sleeve, so that the sleeve's lower end always lies on
    the body it turns on)."""

    def __init__(
        self, name, i, hand, sleeve, gone, wrist, elbow, up: int = 1, detail: int = 3, fine=False
    ):
        st = soft_strip(name, up, fine)
        f = json.loads((STRIPS / f"{name}.json").read_text())["frames"][i]
        ox, oy = st.anchor[0] - f["ax"] * up, st.anchor[1] - f["ay"] * up
        rgba = np.asarray(
            st.poses[detail][i].toarray(
                colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType
            )
        )

        def piece(shape, keep: bool) -> skia.Image:
            m = Image.new("L", (rgba.shape[1], rgba.shape[0]), 0)
            pts = [(round(px * up + ox), round(py * up + oy)) for px, py in shape]
            ImageDraw.Draw(m).polygon(pts, fill=255)
            m = ndimage.gaussian_filter(np.asarray(m, np.float32), 1.0 * up) / 255
            a = rgba[..., 3] * (m if keep else 1.0 - m)
            return rgba_image(rgba[..., :3], a.astype(np.uint8))

        self.body, self.sleeve, self.hand = (
            piece(gone, False),
            piece(sleeve, True),
            piece(hand, True),
        )
        self.anchor, self.up = st.anchor, up
        self.wrist = (wrist[0] * up + ox, wrist[1] * up + oy)
        self.elbow = (elbow[0] * up + ox, elbow[1] * up + oy)

    def draw(self, c: skia.Canvas, x: float, y: float, k: float, arm: float, wrist: float) -> None:
        """The drawing with its mark at (x, y), a px of it (as drawn) k canvas px; the forearm
        turned arm degrees about the elbow, the hand wrist degrees more about the wrist."""
        c.save()
        c.translate(x, y)
        c.scale(k / self.up, k / self.up)
        c.translate(-self.anchor[0], -self.anchor[1])
        c.drawImage(self.body, 0, 0, CUBIC)
        c.save()
        c.rotate(arm, *self.elbow)
        c.save()
        c.rotate(wrist, *self.wrist)
        c.drawImage(self.hand, 0, 0, CUBIC)
        c.restore()
        c.drawImage(self.sleeve, 0, 0, CUBIC)
        c.restore()
        c.restore()


def round_of(at: tuple, r: float, n: int = 20) -> list:
    """The round of a joint as an outline: laid with a limb's own outline (Rig), the limb
    turns without a corner showing."""
    return [(at[0] + r * math.cos(TAU * k / n), at[1] + r * math.sin(TAU * k / n))
            for k in range(n)]  # fmt: skip


class Rig:
    """ONE drawing of a strip, still, with pieces of it that turn about their joints: a girl who
    leans her head onto a shoulder, the head turning about the neck and the upper body about the
    hips, as slowly and evenly as wanted. (Drawn by codex in steps, the lean came in uneven
    jumps; in-betweens drawn by codex did not lie between.) pieces: [(shape, joint, parent)], in
    the drawing's own px, the parent the index of the piece it turns with (or None)."""

    def __init__(self, name, i, pieces, up: int = 1, fine: bool = False, detail: int = 3,
                 stand: float | None = None, seam: float = 0.0, only=None):  # fmt: skip
        """seam (px of the drawing): the body is cut that much short of each piece, so that
        where a piece meets it there is no thin place to see through (a drawing shown large).
        only(rgba) -> 0..1 for every px of the painted drawing: what the pieces may take of it
        (an arm that lies against hair or trousers takes its own colours and leaves theirs); a
        piece may carry its own such rule as a fourth entry."""
        st = soft_strip(name, up, fine, stand)
        f = json.loads((STRIPS / f"{name}.json").read_text())["frames"][i]
        ox, oy = st.anchor[0] - f["ax"] * up, st.anchor[1] - f["ay"] * up
        rgba = np.asarray(
            st.poses[detail][i].toarray(
                colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType
            )
        )

        def mask(shape, short: float = 0.0) -> np.ndarray:
            m = Image.new("L", (rgba.shape[1], rgba.shape[0]), 0)
            # (a shape is an outline, or several laid together: a limb and the round of its joint)
            parts = shape if isinstance(shape[0][0], (tuple, list)) else [shape]
            for part in parts:
                ImageDraw.Draw(m).polygon([(round(px * up + ox), round(py * up + oy))
                                           for px, py in part], fill=255)  # fmt: skip
            a = np.asarray(m, np.float32) / 255
            if short > 0:
                a = ndimage.binary_erosion(a > 0.5, iterations=round(short * up)).astype(np.float32)
            return ndimage.gaussian_filter(a, 1.2 * up)

        masks = [mask(p[0]) for p in pieces]
        cut = [mask(p[0], seam) for p in pieces] if seam else list(masks)
        for n, p in enumerate(pieces):
            rule = p[3] if len(p) > 3 else only
            if rule is not None:
                sel = np.asarray(rule(rgba), np.float32)
                masks[n], cut[n] = masks[n] * sel, cut[n] * sel
        gone = np.clip(sum(cut), 0.0, 1.0)
        self.body = rgba_image(rgba[..., :3], (rgba[..., 3] * (1.0 - gone)).astype(np.uint8))
        self.pieces = [
            (rgba_image(rgba[..., :3], (rgba[..., 3] * m).astype(np.uint8)),
             (p[1][0] * up + ox, p[1][1] * up + oy), p[2])
            for m, p in zip(masks, pieces)
        ]  # fmt: skip
        self.anchor, self.up = st.anchor, up

    def draw(self, c: skia.Canvas, x: float, y: float, k: float, turns, **how) -> None:
        """The drawing with its mark at (x, y), a px of it (as drawn) k canvas px; each piece
        turned so many degrees about its joint (and with its parent): a number, or (degrees, dx,
        dy) with a shift (px of the drawing) as well: a body that sinks as it leans."""
        p = skia.Paint(AntiAlias=True, Alphaf=how.get("alpha", 1.0))
        if how.get("tint"):
            t = how["tint"]
            tint = skia.Color4f(t[0], t[1], t[2], 1.0).toColor()
            p.setColorFilter(skia.ColorFilters.Blend(tint, skia.BlendMode.kModulate))
        c.save()
        c.translate(x, y)
        c.scale(k / self.up, k / self.up)
        c.translate(-self.anchor[0], -self.anchor[1])
        if how.get("body", True):  # (without: only the pieces, a leg laid over another drawing)
            c.drawImage(self.body, 0, 0, CUBIC, p)
        for n, (img, _joint, _parent) in enumerate(self.pieces):
            chain, j = [], n
            while j is not None:
                chain.append(j)
                j = self.pieces[j][2]
            c.save()
            for j in reversed(chain):
                deg, dx, dy = turns[j] if isinstance(turns[j], tuple) else (turns[j], 0.0, 0.0)
                c.translate(dx * self.up, dy * self.up)
                c.rotate(deg, *self.pieces[j][1])
            c.drawImage(img, 0, 0, CUBIC, p)
            c.restore()
        c.restore()


class Bend:
    """ONE drawing of a strip, still, of which parts turn about their joints without being cut
    out of it: the drawing is bent. What lies well inside a part's outline turns with it whole,
    what lies well outside stays, and across the outline the one goes over into the other, so
    that nothing tears: a head of loose hair that goes back as he laughs (cut out along an
    outline, as Rig cuts, the hair the outline left on the shoulders stood still and the head
    came away from it; the owner, 2026-12-10: the heads look torn). parts: [(shape, joint)],
    in the drawing's own px; an outline may run freely over the bare ground round the figure,
    and where it crosses the figure (a neck) it is the hinge. soft: how broad the going over
    is, px of the drawing."""

    GRID = 10.0  # px of the drawing between the mesh's knots

    def __init__(self, name, i, parts, up: int = 1, fine: bool = False, detail: int = 3,
                 stand: float | None = None, soft: float = 9.0):  # fmt: skip
        st = soft_strip(name, up, fine, stand)
        f = json.loads((STRIPS / f"{name}.json").read_text())["frames"][i]
        ox, oy = st.anchor[0] - f["ax"] * up, st.anchor[1] - f["ay"] * up
        img = st.poses[detail][i]
        h, w = img.height(), img.width()
        # the mesh covers the drawing's own cell and a margin round it (a head that turns
        # leaves its place a little)
        x0, y0 = ox - 3 * self.GRID * up, oy - 3 * self.GRID * up
        nx = int((f["w"] * up + 6 * self.GRID * up) // (self.GRID * up)) + 2
        ny = int((f["h"] * up + 6 * self.GRID * up) // (self.GRID * up)) + 2
        step = self.GRID * up
        gx, gy = np.meshgrid(x0 + np.arange(nx) * step, y0 + np.arange(ny) * step)
        self.at = np.stack([gx.ravel(), gy.ravel()], 1).astype(np.float32)
        quad = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel()
        self.tris = np.stack(
            [quad, quad + 1, quad + nx, quad + 1, quad + nx + 1, quad + nx], 1
        ).ravel().tolist()  # fmt: skip
        self.texs = [skia.Point(float(px), float(py)) for px, py in self.at]
        self.weights, self.joints = [], []
        for shape, joint in parts:
            m = Image.new("L", (w, h), 0)
            pts = [(round(px * up + ox), round(py * up + oy)) for px, py in shape]
            ImageDraw.Draw(m).polygon(pts, fill=255)
            m = ndimage.gaussian_filter(np.asarray(m, np.float32) / 255, soft * up)
            ix = np.clip(np.round(self.at[:, 0]).astype(int), 0, w - 1)
            iy = np.clip(np.round(self.at[:, 1]).astype(int), 0, h - 1)
            inside = (self.at[:, 0] >= 0) & (self.at[:, 0] < w) & (self.at[:, 1] >= 0)
            inside &= self.at[:, 1] < h
            self.weights.append(np.where(inside, m[iy, ix], 0.0).astype(np.float32)[:, None])
            self.joints.append(np.array([joint[0] * up + ox, joint[1] * up + oy], np.float32))
        self.shader = img.makeShader(skia.TileMode.kDecal, skia.TileMode.kDecal, CUBIC)
        self.anchor, self.up = st.anchor, up

    def draw(self, c: skia.Canvas, x: float, y: float, k: float, turns, **how) -> None:
        """The drawing with its mark at (x, y), a px of it (as drawn) k canvas px; each part
        turned so many degrees about its joint."""
        to = self.at.copy()
        for wgt, joint, deg in zip(self.weights, self.joints, turns):
            a = math.radians(deg)
            rot = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]], np.float32)
            to += wgt * ((self.at - joint) @ rot + joint - self.at)
        p = skia.Paint(AntiAlias=True, Alphaf=how.get("alpha", 1.0), Shader=self.shader)
        mesh = skia.Vertices(
            skia.Vertices.kTriangles_VertexMode,
            [skia.Point(float(px), float(py)) for px, py in to],
            self.texs,
            None,
            self.tris,
        )
        c.save()
        c.translate(x, y)
        c.scale(k / self.up, k / self.up)
        c.translate(-self.anchor[0], -self.anchor[1])
        c.drawVertices(mesh, p, skia.BlendMode.kDst)
        c.restore()


@cache
def soft_strip(name: str, up: int = 1, fine: bool = False, stand: float | None = None) -> Strip:
    """A strip painted without its ink lines: for figures that are drawn large (and, with up,
    enlarged before they are painted: for those shown larger than they were drawn; with fine,
    their faces finished with a fine brush; with stand, its dabs sized for a figure that tall:
    a limb drawn alone and large, laid on a body drawn smaller)."""
    return Strip(name, soft=True, up=up, fine=fine, stand=stand)


@cache
def strip(name: str) -> Strip:
    return Strip(name)


def dragonfly(c: skia.Canvas, x: float, y: float, size: float, t: float, face: float = 1.0) -> None:
    """A red dragonfly: a line of a body and two pairs of pale wings that blur."""
    dab(
        c,
        x - size * face,
        y + size * 0.1,
        x + size * 0.5 * face,
        y,
        size * 0.2,
        (0.85, 0.20, 0.16),
        3,
    )
    beat = 0.55 + 0.45 * math.sin(t * 46.0)
    for k, a in enumerate((-0.9, -1.25)):
        ax = x + (0.1 - 0.35 * k) * size * face
        for sg in (1, -1):
            dab(
                c,
                ax,
                y,
                ax + math.cos(a) * size * 0.45 * face,
                y + sg * math.sin(a) * size * 0.9 * beat,
                size * 0.2,
                (0.96, 0.97, 1.0),
                5 + k,
                0.55,
            )


def darter(c: skia.Canvas, x: float, y: float, long: float, t: float) -> None:
    """A red dragonfly near enough to be looked at, flying to the right, its body `long` and
    its middle at (x, y), in the painting's own brush: a thin tail, a thicker chest, a dark
    head, each one loaded stroke; and its wings, which beat too fast to be seen, a pale fan of
    thin paint over its back that only trembles (wings drawn beating flash, and codex's drawn
    dragonfly, with its line, was a cel laid on the oil: the owner, 2026-12-08)."""
    red, deep, dark = (0.86, 0.20, 0.14), (0.70, 0.13, 0.11), (0.42, 0.12, 0.10)
    dab(c, x - 0.62 * long, y + 0.035 * long, x - 0.04 * long, y, 0.055 * long, red, 21, 1.0, 0.03)
    dab(c, x - 0.10 * long, y - 0.005 * long, x + 0.20 * long, y - 0.02 * long, 0.13 * long,
        deep, 22)  # fmt: skip
    dab(c, x + 0.24 * long, y - 0.015 * long, x + 0.31 * long, y - 0.01 * long, 0.115 * long,
        dark, 23)  # fmt: skip
    tremble = 0.06 * math.sin(TAU * 2.3 * t)
    for k, (root, lean) in enumerate(((0.10, 1.25), (0.00, 0.78))):  # fore wings, hind wings
        for j, off in enumerate((-0.30, 0.0, 0.30)):
            a = lean + off + tremble * (1.0 if k else -1.0)
            wx, wy = x + root * long, y - 0.05 * long
            dab(c, wx, wy, wx - math.cos(a) * 0.50 * long, wy - math.sin(a) * 0.50 * long,
                0.085 * long, (0.97, 0.97, 1.0), 30 + 3 * k + j, 0.24 if j != 1 else 0.36)


def bird(
    c: skia.Canvas, x: float, y: float, span: float, phase: float, rgb=(0.24, 0.22, 0.36)
) -> None:
    """A far bird: two dark strokes that beat."""
    f = math.sin(phase * TAU)
    for sg in (1, -1):
        dab(c, x, y, x + sg * span / 2, y - span * (0.16 + 0.26 * f), span * 0.13, rgb, 9)


def falling(
    c: skia.Canvas,
    t: float,
    box,
    n: int,
    cols,
    size: float,
    fall: float = 5.0,
    drift: float = 30.0,
    seed: int = 0,
    sway: float = 26.0,
    turn: float = 2.0,
    round_: bool = False,
    alpha: float = 1.0,
) -> None:
    """Things that fall through the air (leaves, petals, snow) as dabs: n of them in the box
    (x0, y0, x1, y1, canvas px), each falling the box's height in about fall seconds, drifting
    and swaying, turning as it goes, and starting again at the top. Where each one is depends
    only on its number and the time."""
    x0, y0, x1, y1 = box
    ids = np.arange(n) + seed * 977
    u = hash01(ids, 1)
    speed = 0.75 + 0.5 * hash01(ids, 2)
    start = hash01(ids, 3)
    big = 0.6 + 0.8 * hash01(ids, 4)
    for i in range(n):
        life = (t * speed[i] / fall + start[i]) % 1.0
        y = y0 + life * (y1 - y0)
        ph = t * (0.9 + 0.8 * u[i]) + 9.0 * start[i]
        x = x0 + (u[i] * (x1 - x0) + drift * t * speed[i] + sway * math.sin(ph)) % (x1 - x0)
        a = alpha * min(1.0, life / 0.08, (1 - life) / 0.08)
        s = size * big[i]
        if round_:
            dab(c, x - s * 0.2, y, x + s * 0.2, y + s * 0.1, s, cols[i % len(cols)], i + seed, a)
        else:
            ang = turn * ph
            flat = 0.35 + 0.65 * abs(math.sin(ph * 1.7))  # it turns its edge to us
            dx, dy = math.cos(ang) * s * 0.42, math.sin(ang) * s * 0.42
            dab(
                c,
                x - dx,
                y - dy,
                x + dx,
                y + dy,
                s * (0.35 + 0.5 * flat),
                cols[i % len(cols)],
                i + seed,
                a,
            )


def _chosen(painting, region=None, where=None, layers=(1, 2, 3)) -> list:
    """Dabs of a painting, picked by a region (a polygon, canvas px) and/or a rule where(x, y,
    lab) -> bool array: [(start, end, width, rgb, lab)]."""
    poly = None
    if region is not None:
        poly = skia.Path()
        poly.addPoly([skia.Point(float(px), float(py)) for px, py in region], True)
    out = []
    for st in (painting.layers[k] for k in layers if k < len(painting.layers)):
        last = np.maximum(st.cnt - 1, 0)
        rows = np.arange(len(st.cnt))
        mid = st.pts[rows, last // 2]
        ok = (
            np.ones(len(rows), bool)
            if where is None
            else np.asarray(where(mid[:, 0], mid[:, 1], st.lab))
        )
        for i in np.flatnonzero(ok):
            if poly is None or poly.contains(float(mid[i, 0]), float(mid[i, 1])):
                out.append(
                    (st.pts[i, 0], st.pts[i, last[i]], float(st.width[i]), st.rgb[i], st.lab[i])
                )
    return out


def made(painting, key: str, make):
    """Something built once from a painting's dabs and kept with the painting."""
    box = painting.__dict__.setdefault("_made", {})
    if key not in box:
        box[key] = make()
    return box[key]


class Glints:
    """Light on water: some of a painting's own dabs, in a region, that brighten and die away,
    each in its own time."""

    def __init__(
        self, painting, region=None, n: int = 700, seed: int = 3, bright: float = 0.62, where=None
    ):
        rng = np.random.default_rng(seed)
        picks = [d for d in _chosen(painting, region, where) if d[4][0] > bright]
        take = rng.permutation(len(picks))[:n]
        self.items = [picks[i][:4] for i in take]
        self.period = rng.uniform(1.6, 4.2, len(self.items))
        self.shift = rng.random(len(self.items))

    def draw(self, c: skia.Canvas, t: float, gain: float = 1.0, warm=(1.0, 0.96, 0.82)) -> None:
        pen = skia.Paint(
            AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap
        )
        for (a, b, wd, rgb), per, sh in zip(self.items, self.period, self.shift):
            p = math.sin(TAU * (t / per + sh))
            if p <= 0.55:
                continue
            p = ((p - 0.55) / 0.45) ** 2 * gain
            col = [rgb[k] + (warm[k] - rgb[k]) * 0.55 for k in range(3)]
            pen.setStrokeWidth(float(wd) * 0.55)
            pen.setColor(_col(col, min(1.0, 0.7 * p)))
            c.drawLine(float(a[0]), float(a[1]), float(b[0]), float(b[1]), pen)


class Sway:
    """Wind in grass, rice and leaves: some of a painting's own dabs laid again a little to one
    side and back, in waves that travel across the canvas, each dab a little out of step."""

    def __init__(
        self, painting, region=None, where=None, n: int = 1600, seed: int = 5, layers=(2, 3, 4)
    ):
        rng = np.random.default_rng(seed)
        picks = _chosen(painting, region, where, layers)
        take = rng.permutation(len(picks))[:n]
        self.a = np.array([picks[i][0] for i in take], np.float32).reshape(-1, 2)
        self.b = np.array([picks[i][1] for i in take], np.float32).reshape(-1, 2)
        self.width = np.array([picks[i][2] for i in take], np.float32)
        self.rgb = np.array([picks[i][3] for i in take], np.float32).reshape(-1, 3)
        self.own = rng.random(len(take)) * 0.9

    def draw(
        self,
        c: skia.Canvas,
        t: float,
        amp: float = 5.0,
        period: float = 2.6,
        wave: float = 900.0,
        lean=(1.0, -0.25),
        gust: float = 0.0,
        near=None,
        every: float = 0.0,
    ) -> None:
        """amp: how far a blade's tip goes (canvas px); wave: the length of a wave of wind; lean:
        the way it pushes; gust (0..1) makes it stronger. near(y) -> 0..1 scales it by how near
        the place is. every: seconds between gusts that cross the canvas the way the wind blows
        (0: an even wind): where a gust is, the blades go over further and catch the light.

        A dab is a blade: its lower end is its root and stays, its upper end bends."""
        if len(self.width) == 0:
            return
        low = self.a[:, 1] >= self.b[:, 1]
        root = np.where(low[:, None], self.a, self.b)
        tip = np.where(low[:, None], self.b, self.a)
        along = (root[:, 0] * lean[0] + root[:, 1] * lean[1]) / math.hypot(*lean)
        ph = TAU * (t / period - along / wave) + TAU * self.own
        s = np.sin(ph) * (0.75 + 0.25 * np.sin(ph * 0.37 + 1.3))
        blow = np.zeros(len(s), np.float32)
        k = np.full(len(s), amp * (1 + 1.6 * gust), np.float32)
        if every > 0:  # a gust: a band of harder wind that travels with it
            blow = (0.5 + 0.5 * np.sin(TAU * (t / every - along / (wave * 2.6)))) ** 3
            k = k * (0.45 + 1.1 * blow)
        if near is not None:
            k = k * np.asarray(near(root[:, 1]), np.float32)
        push = (s + 1.3 * blow) * k  # in a gust they lie over, and tremble there
        dx, dy = push * lean[0], push * lean[1]
        lift = 0.05 * np.sin(ph) + 0.11 * blow
        pen = skia.Paint(
            AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap
        )
        for i in range(len(self.width)):
            pen.setStrokeWidth(float(self.width[i]) * 0.9)
            pen.setColor(_col(self.rgb[i], 0.92, float(lift[i])))
            c.drawLine(
                float(root[i, 0] + 0.12 * dx[i]),
                float(root[i, 1] + 0.12 * dy[i]),
                float(tip[i, 0] + dx[i]),
                float(tip[i, 1] + dy[i]),
                pen,
            )
