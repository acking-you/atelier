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
from functools import cache
from pathlib import Path

import numpy as np
import skia
from PIL import Image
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

    def __init__(self, name: str, seed: int = 5):
        meta = json.loads((STRIPS / f"{name}.json").read_text())
        sheet = (
            np.asarray(Image.open(STRIPS / f"{name}.png").convert("RGBA"), dtype=np.float32) / 255
        )
        self.stand = float(meta["stand"])
        fr = meta["frames"]
        for f in fr if name in MEND else ():
            _mend(
                sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]],
                f["ax"],
                f["ay"],
                MEND[name],
            )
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
        keep = CACHE / f"strip_{name}.{self.VERSION}.{int(src.stat().st_mtime)}.npz"
        if keep.exists():
            z = np.load(keep)
            arrs = {d: [z[f"{d}_{i}"] for i in range(self.n)] for d in (1, 2, 3)}
        else:
            arrs = {1: [], 2: [], 3: []}
            for f in fr:
                box = np.zeros((bh, bw, 4), np.float32)
                x0, y0 = left - round(f["ax"]), up - round(f["ay"])
                box[y0 : y0 + f["h"], x0 : x0 + f["w"]] = sheet[
                    f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]
                ]
                for d in (1, 2, 3):
                    arrs[d].append(self._paint(box, lattice[: d + 1], noise, d))
            CACHE.mkdir(exist_ok=True)
            for old in CACHE.glob(f"strip_{name}.*.npz"):
                old.unlink()
            np.savez_compressed(
                keep, **{f"{d}_{i}": a for d in arrs for i, a in enumerate(arrs[d])}
            )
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
    ) -> None:
        """The figure h px tall (standing), its feet at (x, y). phase counts the action: cycles of
        a looping strip, or 0..1 through a strip that plays once. The pose is the drawing the
        phase has reached; give a phase that steps in whole frames (stepped) for an even beat."""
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
        c.scale(k * face, k)
        detail = (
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
    ) -> None:
        """amp: how far a dab goes (canvas px); wave: the length of a wave of wind; lean: the way
        it pushes; gust (0..1) makes it stronger."""
        if len(self.width) == 0:
            return
        ph = TAU * (t / period - self.a[:, 0] / wave - self.a[:, 1] / (wave * 2.3)) + TAU * self.own
        s = np.sin(ph) * (0.75 + 0.25 * np.sin(ph * 0.37 + 1.3)) * amp * (1 + 1.6 * gust)
        dx, dy = s * lean[0], s * lean[1]
        lift = 0.05 * np.sin(ph)
        pen = skia.Paint(
            AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap
        )
        for i in range(len(self.width)):
            pen.setStrokeWidth(float(self.width[i]) * 0.9)
            pen.setColor(_col(self.rgb[i], 0.92, float(lift[i])))
            c.drawLine(
                float(self.a[i, 0] + dx[i]),
                float(self.a[i, 1] + dy[i]),
                float(self.b[i, 0] + dx[i]),
                float(self.b[i, 1] + dy[i]),
                pen,
            )
