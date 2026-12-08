"""The run's remembered people (segment 6, 278.64 to 294.19 s).

In each place of his life the people of that time are there, alive, doing what they did, turned
toward the two of them as they come: the boy runs past them (that time is his); the man, a second
behind, never reaches them. Each is lost the way that time was lost (the owner, 2026-12-06: they
go, each with its own meaning; the change has to be well made; they are not still pictures):

- the university: his three friends ride toward them down the ginkgo avenue, laughing, as they
  rode with him (bo/campus.py); as the boy runs past them the wind takes them a flake at a time,
  from the last rider to the first, and the flakes turn to ginkgo leaves and blow after the boy:
  they scattered like leaves, and the man runs into the leaves;
- the school: his friend waits astride his bicycle at the roadside, calling and waving him on,
  as he waited every day; the place's own strokes are laid over him one after another, as a brush
  lays them, from the wheels up, the waving hand the last: time paints him over;
- home: his grandmother on her low stool outside the gate, her fan in her hand, the dog beside
  her; she waves the fan at the boy; the minibus that once took him away comes up behind the man
  and goes by between them, and when it has passed there is only the stool, her fan on it;
- (further back, bo/home.py) the years go by along the road past the camphor trees; on New Year's
  Eve his father and mother wait at the lit gateway, and are gone in a firework's light; on the
  hill his kite is let go by the wind, out of the man's reach.

Everything is a function of the time; what is cached is made once and is the same in every
process.
"""

from __future__ import annotations

import json
import math
from functools import cache

import cv2
import numpy as np
import skia
from scipy import ndimage
from scipy.spatial import cKDTree

from mv.engine.prims import hash01

from . import dabs
from .stage import CUBIC

TAU = 2 * math.pi
FPS = 30
GOLDS = ((0.98, 0.80, 0.22), (0.95, 0.68, 0.16), (1.0, 0.87, 0.38))


def _image(rgba: np.ndarray) -> skia.Image:
    """Straight-alpha float pixels as a skia image."""
    a8 = np.ascontiguousarray((np.clip(rgba, 0.0, 1.0) * 255 + 0.5).astype(np.uint8))
    return skia.Image.frombytes(
        a8.tobytes(), (a8.shape[1], a8.shape[0]), skia.kRGBA_8888_ColorType,
        skia.kUnpremul_AlphaType,
    )  # fmt: skip


def layer(draw, x0: int, y0: int, w: int, h: int) -> np.ndarray:
    """What draw(c) paints (canvas px) in the box w x h at (x0, y0): straight alpha, 0..1."""
    sur = skia.Surface(w, h)
    c = sur.getCanvas()
    c.clear(skia.Color4f(0, 0, 0, 0))
    c.translate(-x0, -y0)
    draw(c)
    px = sur.makeImageSnapshot().toarray(
        colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType
    )
    return px.astype(np.float32) / 255.0


# ---- pieces of a drawing: what an edit of it took away ----------------------------------------
def _cell(name: str) -> tuple:
    meta = json.loads((dabs.STRIPS / f"{name}.json").read_text())
    f = meta["frames"][0]
    sheet = cv2.imread(str(dabs.STRIPS / f"{name}.png"), cv2.IMREAD_UNCHANGED)
    rgba = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]][..., [2, 1, 0, 3]]
    return rgba.astype(np.float32), f["ax"], f["ay"], float(meta["stand"])


@cache
def part(a: str, b: str) -> np.ndarray:
    """What drawing a has and b, an edit of a without it, lacks (a's px, the two laid by their
    marks): an arm, an arm and its fan."""
    pa, ax, ay, _ = _cell(a)
    pb, bx, by, _ = _cell(b)
    dx, dy = int(round(bx - ax)), int(round(by - ay))
    h, w = pa.shape[:2]
    lay = np.zeros_like(pa)
    y0, x0 = max(0, -dy), max(0, -dx)
    y1, x1 = min(h, pb.shape[0] - dy), min(w, pb.shape[1] - dx)
    lay[y0:y1, x0:x1] = pb[y0 + dy : y1 + dy, x0 + dx : x1 + dx]
    aa, ab = pa[..., 3] / 255, lay[..., 3] / 255
    differ = np.abs(pa[..., :3] - lay[..., :3]).mean(-1) / 255 * np.minimum(aa, ab)
    got = ndimage.binary_opening((aa > 0.5) & ((ab < 0.5) | (differ > 0.18)), iterations=2)
    lab, n = ndimage.label(got)
    if n:
        got = lab == 1 + int(np.argmax(ndimage.sum(got, lab, range(1, n + 1))))
    return ndimage.binary_fill_holes(got)


def outline(mask: np.ndarray, grow: int = 3) -> list:
    """A mask's outline as a polygon (its px), a little grown so that no edge is left behind."""
    m = ndimage.binary_dilation(mask, iterations=grow).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, 1.2, True)[:, 0, :]
    return [(float(x), float(y)) for x, y in c]


def split(mask: np.ndarray, at: tuple, way: tuple) -> tuple:
    """A limb's mask cut across at the joint at, way pointing along it from the root: the root's
    part and the far part, each with the whole round of the joint."""
    h, w = mask.shape
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    n = math.hypot(*way)
    along = ((xs - at[0]) * way[0] + (ys - at[1]) * way[1]) / n
    near = np.hypot(xs - at[0], ys - at[1]) < 0.55 * _width(mask, at, way)
    return mask & ((along <= 0) | near), mask & ((along > 0) | near)


def _width(mask: np.ndarray, at: tuple, way: tuple) -> float:
    """How wide the limb is across the joint at."""
    n = math.hypot(*way)
    ux, uy = -way[1] / n, way[0] / n
    hits = [s for s in range(-200, 201) if 0 <= int(at[1] + s * uy) < mask.shape[0]
            and 0 <= int(at[0] + s * ux) < mask.shape[1]
            and mask[int(at[1] + s * uy), int(at[0] + s * ux)]]  # fmt: skip
    return float(max(hits) - min(hits)) if hits else 40.0


def disc(at: tuple, r: float, n: int = 40) -> list:
    return [
        (at[0] + r * math.cos(TAU * i / n), at[1] + r * math.sin(TAU * i / n)) for i in range(n)
    ]


# ---- scattered on the wind (the university) ---------------------------------------------------
@cache
def _flakes(w: int, h: int, size: float, seed: int) -> tuple:
    """A box w x h cut into flakes about size px across: the flake of each px, its middle, and
    when it goes (0..1): from the left of the box to the right, a little at random, the top a
    little later (the faces the last)."""
    rng = np.random.default_rng(seed)
    n = max(8, int(w * h / (size * size)))
    pts = rng.uniform((0.0, 0.0), (w, h), (n, 2)).astype(np.float32)
    ys, xs = np.mgrid[0:h, 0:w]
    lab = cKDTree(pts).query(np.stack([xs.ravel(), ys.ravel()], 1))[1].reshape(h, w)
    when = 0.80 * pts[:, 0] / w + 0.10 * (1.0 - pts[:, 1] / h) + 0.10 * rng.random(n)
    when = (when - when.min()) / (when.max() - when.min())
    return lab.astype(np.int32), when.astype(np.float32), pts


@cache
def _what_goes(draw, origin, box: tuple, t_ref: float, size: float, seed: int) -> tuple:
    """The flakes there is something of at t_ref: (index, middle in the box, colour, how much)."""
    bx0, by0, bx1, by1 = box
    w, h = int(bx1 - bx0), int(by1 - by0)
    lab, when, _ = _flakes(w, h, size, seed)
    ox, oy = origin(t_ref)
    x0, y0 = math.floor(ox + bx0), math.floor(oy + by0)
    px = layer(lambda c: draw(c, t_ref), x0, y0, w, h)
    a = px[..., 3]
    n = int(lab.max()) + 1
    area = np.bincount(lab.ravel(), a.ravel(), n)
    out = []
    for i in np.flatnonzero(area > 0.30 * size * size):
        m = (lab == i) & (a > 0.3)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        col = (px[ys, xs, :3] * a[ys, xs, None]).sum(0) / a[ys, xs].sum()
        out.append((int(i), float(xs.mean()), float(ys.mean()), tuple(float(v) for v in col),
                    float(area[i])))  # fmt: skip
    return tuple(out)


def _ginkgo(c, x: float, y: float, s: float, ang: float, flip: float, col, alpha: float) -> None:
    """A ginkgo leaf: a small fan on a short stalk, turned ang, seen edge-on as flip goes to 0."""
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*col, alpha))
    c.save()
    c.translate(x, y)
    c.rotate(math.degrees(ang))
    c.scale(max(0.18, flip), 1.0)
    fan = skia.Path()
    fan.moveTo(0, 0)
    fan.arcTo(skia.Rect.MakeLTRB(-s, -s, s, s), 205, 130, False)
    fan.close()
    c.drawPath(fan, p)
    stalk = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*col, alpha),
                       StrokeWidth=max(1.0, s * 0.12), Style=skia.Paint.kStroke_Style)  # fmt: skip
    c.drawLine(0, 0, 0, s * 0.55, stalk)
    c.restore()


def scatter(c, t: float, draw, origin, box: tuple, gone: tuple, drift: float,
            wind: tuple = (-520.0, -30.0), size: float = 15.0, seed: int = 4) -> None:  # fmt: skip
    """draw(c, t): figures (canvas px) that go along with origin(t), inside box in that frame.
    Between gone[0] and gone[1] the wind takes them a flake at a time, from the left of the box
    to the right; a flake as it goes keeps their way (drift, canvas px a second) a moment, is
    turned by the wind, flutters and turns over, its colour going to gold: a ginkgo leaf if it
    is big enough, else a fleck of gold; and is gone in a second or two."""
    g0, g1 = gone
    bx0, by0, bx1, by1 = box
    w, h = int(bx1 - bx0), int(by1 - by0)
    lab, when, _ = _flakes(w, h, size, seed)
    if t < g1 + 1.0 / FPS:
        ox, oy = origin(t)
        x0, y0 = math.floor(ox + bx0), math.floor(oy + by0)
        px = layer(lambda cc: draw(cc, t), x0, y0, w, h)
        if t >= g0:
            u = (t - g0) / (g1 - g0)
            px[..., 3] *= (when[lab] > u).astype(np.float32)
        c.drawImage(_image(px), x0, y0, CUBIC)
    if t < g0:
        return
    for i, mx, my, col, area in _what_goes(draw, origin, box, 0.5 * (g0 + g1), size, seed):
        go = g0 + float(when[i]) * (g1 - g0)
        age = t - go
        u = [float(hash01(i, 40 + k)) for k in range(12)]
        leaf = area > 0.22 * size * size
        life = (1.5 + 0.9 * u[1]) if leaf else (0.5 + 0.3 * u[1])
        if not 0.0 <= age < life:
            continue
        ox, oy = origin(go)
        sx, sy = math.floor(ox + bx0) + mx, math.floor(oy + by0) + my
        hold = 0.22 * (1.0 - math.exp(-age / 0.22))
        blow = (age - 0.3 * (1.0 - math.exp(-age / 0.3))) * (0.75 + 0.5 * u[2])
        flut_x = 9.0 * math.sin(TAU * (1.1 + 0.8 * u[3]) * age + TAU * u[4])
        flut_y = 6.0 * math.sin(TAU * (1.6 + 0.7 * u[8]) * age)
        lift = 30.0 * (0.5 + u[6]) * (1 - math.exp(-age / 0.25))
        sink = 50.0 * (0.3 + 0.4 * u[7]) * age * age
        x = sx + drift * hold + wind[0] * blow + flut_x
        y = sy + wind[1] * age * (0.6 + 0.8 * u[5]) - lift + sink + flut_y
        gold = GOLDS[int(u[9] * 3) % 3]
        k = min(1.0, age / 0.16)
        k = k * k * (3 - 2 * k)
        rgb = tuple((1 - k) * a + k * b for a, b in zip(col, gold))
        alpha = min(1.0, (life - age) / (0.3 * life))
        if leaf:
            s = (0.42 + 0.18 * u[2]) * math.sqrt(area) * (1.0 + 0.30 * k)
            ang = TAU * u[10] + (1.0 + 1.4 * u[11]) * age * TAU * 0.5
            flip = abs(math.cos(TAU * (0.8 + 0.5 * u[3]) * age + TAU * u[6]))
            _ginkgo(c, x, y, s, ang, flip, rgb, alpha)
        else:
            r = 0.30 * math.sqrt(area) * (1.0 - 0.4 * age / life)
            p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*rgb, alpha))
            c.drawOval(skia.Rect.MakeLTRB(x - 1.4 * r, y - 0.8 * r, x + 1.4 * r, y + 0.8 * r), p)


# ---- painted over by the place's own strokes (the school) ------------------------------------
def painted_over(c, t: float, draw, sweep, painting, gone: tuple, key: str, seed: int = 5) -> None:
    """draw(c, t): the figure (canvas px); sweep(): the box and mask (canvas px) of all the places
    it moves through. Between gone[0] and gone[1] the place is painted back over him: short
    loaded strokes, each the colour the canvas has where it lies and laid the way the canvas's
    own strokes go there, each drawn out along its length in two frames as a brush lays it, all
    over him at once and at random, few at first and more and more; under them he goes a dab's
    breadth at a time, a little ahead of them, so that no part of him is left alone in the air.
    Then the new strokes sink into the canvas they were taken from: nothing is left that was
    not there before."""
    g0, g1 = gone
    (x0, y0), m = sweep()
    h, w = m.shape

    def make() -> list:
        rng = np.random.default_rng(seed)
        ys, xs = np.nonzero(m)
        n = int(len(xs) / 60)
        pick = rng.choice(len(xs), n, replace=False)
        px, py = (
            xs[pick] + x0 + rng.uniform(-0.5, 0.5, n),
            ys[pick] + y0 + rng.uniform(-0.5, 0.5, n),
        )
        fine = [painting.layers[k] for k in (2, 3) if k < len(painting.layers)]
        mids, ways = [], []
        for st in fine:
            last = np.maximum(st.cnt - 1, 0)
            rows = np.arange(len(st.cnt))
            a, b = st.pts[rows, 0], st.pts[rows, last]
            mids.append((a + b) / 2)
            ways.append(b - a)
        mids, ways = np.concatenate(mids), np.concatenate(ways)
        _, near = cKDTree(mids).query(np.stack([px, py], 1))
        cv = painting.canvas
        out = []
        for i in range(n):
            wx, wy = ways[near[i]]
            ln = math.hypot(wx, wy)
            ux, uy = (wx / ln, wy / ln) if ln > 1e-3 else (1.0, 0.0)
            half = 0.5 * (14.0 + 12.0 * rng.random())
            cx, cy = int(round(px[i])), int(round(py[i]))
            win = cv[max(0, cy - 2) : cy + 3, max(0, cx - 2) : cx + 3].reshape(-1, 3)
            rgb = tuple(float(v) / 255.0 for v in win.mean(0))
            a = (px[i] - ux * half, py[i] - uy * half)
            b = (px[i] + ux * half, py[i] + uy * half)
            out.append((a, b, 6.0 + 4.0 * rng.random(), rgb, float(rng.random())))
        return out

    if t >= g1 + 0.6:
        return
    if t < g0:
        draw(c, t)
        return
    u = min(1.0, (t - g0) / (g1 - g0))
    if u < 1.0:  # what is left of him: dab-sized flakes, going a little ahead of the strokes
        lab, when, _ = _flakes(w, h, 5.0, seed + 1)
        px = layer(lambda cc: draw(cc, t), x0, y0, w, h)
        px[..., 3] *= (0.88 * np.sqrt(when[lab]) > u).astype(np.float32)
        c.drawImage(_image(px), x0, y0, CUBIC)
    sink = 1.0 - min(1.0, max(0.0, (t - g1) / 0.6)) ** 2
    for k, (a, b, wd, rgb, o) in enumerate(dabs.made(painting, key, make)):
        laid = g0 + math.sqrt(o) * (g1 - g0)  # few at first: he goes evenly, not all at once
        g = (t - laid) * FPS / 2.0
        if g <= 0:
            continue
        g = min(1.0, g)
        dabs.dab(c, float(a[0]), float(a[1]), float(a[0] + g * (b[0] - a[0])),
                 float(a[1] + g * (b[1] - a[1])), float(wd), rgb, k, alpha=sink)  # fmt: skip


# ---- the minibus (home) -----------------------------------------------------------------------
BUS_HUBS = ((290.0, 706.0), (1034.0, 706.0))  # its wheels' middles (bus_side's px)
BUS_WHEEL = 108.0  # cut a little inside the tyre: the rubber's edge stays still


@cache
def _bus() -> dabs.Rig:
    return dabs.Rig("bus_side", 0, [(disc(h, BUS_WHEEL), h, None) for h in BUS_HUBS], up=1,
                    fine=True)  # fmt: skip


def bus(c, t: float, x: float, lane: float, tall: float, gone: float, speed: float,
        face: float = -1.0) -> None:  # fmt: skip
    """The minibus that took him away, the middle of its wheels at (x, lane), tall canvas px high,
    facing right (face 1) or left (-1); gone: how far it has gone along the road (canvas px), so
    that its wheels have turned as far, at speed canvas px a second (each frame laid as four turns
    of the wheel across half the frame, as a lens would smear them). Its body rides a little on
    its springs."""
    rig = _bus()
    st = dabs.soft_strip("bus_side", 1, True)
    k = tall / st.stand
    r = BUS_WHEEL * k
    turn = math.degrees(gone / r)
    step = math.degrees(speed / FPS / r) * 0.5 / 4
    bob = 2.0 * math.sin(TAU * 2.4 * t)
    c.save()
    c.translate(x, lane)
    c.scale(face, 1.0)
    for q in range(4):
        turns = [(turn - q * step, 0.0, -bob / k)] * 2
        rig.draw(c, 0.0, bob, k, turns, body=(q == 0), alpha=1.0 / (q + 1))
    c.restore()
