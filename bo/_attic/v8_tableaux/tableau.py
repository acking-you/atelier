"""A tableau: one view painted as a canvas and held under a slow camera, with what moves on it
drawn over it. Most of the film's shots are these.

A view can have several STATES (the boy alone in the grass, then with the dog beside him): the
first is painted whole, each next one only where its motif differs (bo/paint.py, chain), so a
change of state changes nothing else on the canvas. A state takes over on a beat, either at
once (a figure's new pose: never two poses of one figure in a frame) or laid in across the
canvas in a moment (something that arrives: a bus, a train, the light of a room).

Places on a canvas are written as parts of its width and height (0..1); at() turns them into
canvas px for the functions that draw.
"""

from __future__ import annotations

import zlib
from dataclasses import dataclass
from typing import Callable

import numpy as np

from .dabs import Glints, Sway, made
from .paint import Painting, chain
from .stage import BAR, MOTIFS, TALL, WIDE, Cam, Frame, H, canvas_image, clamp, ease, image, seg

WHOLE = (0.5, 0.5, 1.0)
BEAT0, BEAT = 0.305, 0.5555556  # the recording's beats (bc/data/timeline.json)


def beat(t: float) -> float:
    """The beat nearest to t."""
    return BEAT0 + round((t - BEAT0) / BEAT) * BEAT


def at(fx: float, fy: float, wide: int = WIDE, tall: int = TALL) -> tuple[float, float]:
    return fx * wide, fy * tall


def greens(y0: float = 0.0, y1: float = 1.0):
    """The rule that picks a canvas's green dabs (grass, rice, leaves) between two heights."""
    return lambda x, y, lab: (lab[:, 1] < -0.035) & (y > y0 * TALL) & (y < y1 * TALL)


def bright(y0: float = 0.0, y1: float = 1.0, x0: float = 0.0, x1: float = 1.0):
    """The rule that picks dabs in a band of the canvas (for light on water, on wet ground)."""
    return lambda x, y, lab: (y > y0 * TALL) & (y < y1 * TALL) & (x > x0 * WIDE) & (x < x1 * WIDE)


def sway(c, t, shot, key="sway", rule=None, n=1500, **how):
    p = shot.states()[0]
    made(p, key, lambda: Sway(p, where=rule or greens(), n=n)).draw(c, t, **how)


def glints(c, t, shot, rule, n=500, bright_=0.66, gain=1.0, key="glints"):
    p = shot.states()[0]
    made(p, key, lambda: Glints(p, where=rule, n=n, bright=bright_)).draw(c, t, gain)


def along(path, u: float) -> tuple[float, float]:
    """A place a part u of the way along a path of canvas fractions, in canvas px."""
    pts = np.array(path, float) * [WIDE, TALL]
    seg_len = np.hypot(*np.diff(pts, axis=0).T)
    d = min(max(u, 0.0), 1.0) * seg_len.sum()
    k = int(min(np.searchsorted(np.cumsum(seg_len), d), len(seg_len) - 1))
    f = (d - (np.cumsum(seg_len)[k] - seg_len[k])) / seg_len[k]
    q = pts[k] + (pts[k + 1] - pts[k]) * f
    return float(q[0]), float(q[1])


@dataclass
class Tab:
    t0: float
    name: str
    poses: tuple  # "motif", then (t, "motif") or (t, "motif", seconds to lay it in)
    cam: tuple | Callable = (
        WHOLE,
        (0.5, 0.5, 0.955),
    )  # (cx, cy, part of the width shown) at t0, at t1
    enter: float = 0.0  # seconds in which the canvas is laid over the shot before
    sweep: tuple = (1.0, 0.06)  # the way the painter works across it (and so the way it is laid)
    over: Callable | None = None  # over(c, t, shot): what moves, drawn on the canvas in canvas px
    lit: Callable | None = None  # lit(F, t, shot): light over the whole frame
    strokes: bool = False  # keep the dabs (for light on water, for leaves that stir)
    even: bool = True  # the camera goes at one speed (else it eases in and out)
    src: Callable | None = None  # builds the first motif instead of reading a study
    also: Callable | None = None  # paints what else the shot needs (a second canvas)
    wide: int = WIDE
    tall: int = TALL
    seed: int = 0
    t1: float = 0.0  # set by the film: where the next shot starts

    def __post_init__(self):
        first, *rest = self.poses
        self.motifs = [first] + [r[1] for r in rest]
        self.changes = [(r[0], r[2] if len(r) > 2 else 0.0) for r in rest]
        self.seed = self.seed or zlib.crc32(self.name.encode()) % 997 + 1

    def states(self) -> list[Painting]:
        files = [m if callable(m) else str(MOTIFS / f"{m}.jpg") for m in self.motifs]
        how = {"wide": self.wide, "tall": self.tall, "dab": 1.0, "sweep": self.sweep}
        if self.src is not None:
            files[0] = self.src
        if self.also is not None:
            self.also()
        return chain(self.name, files, strokes=self.strokes, seed=self.seed, **how)

    def size(self) -> tuple[int, int]:
        h, w = self.states()[0].canvas.shape[:2]
        return w, h

    def cam_at(self, t: float) -> Cam:
        w, h = self.size()
        if callable(self.cam):
            return self.cam(t, self, w, h)
        u = (t - self.t0) / max(1e-6, self.t1 - self.t0)
        u = clamp(u, 0.0, 1.3) if self.even else ease(clamp(u))
        a, b = (Cam(k[0] * w, k[1] * h, k[2] * w) for k in self.cam)
        m = a.mix(b, u)
        # the picture band (the frame less its two bars) never leaves the canvas
        wide = min(m.wide, float(w))
        band = wide * 9 / 16 * (1 - 2 * BAR / H)
        return Cam(clamp(m.cx, wide / 2, w - wide / 2), clamp(m.cy, band / 2, h - band / 2), wide)

    def state(self, t: float):
        """The canvas as it stands at t: a skia image, and the painting of its newest state."""
        ps = self.states()
        i = sum(t >= c[0] - 1e-6 for c in self.changes)
        p = ps[i]
        if i:
            t_i, lay = self.changes[i - 1]
            if lay > 0 and t < t_i + lay:  # the new state is being laid in across the canvas
                m = (p.arrive >> 8) <= int(ease(seg(t, t_i, t_i + lay)) * 255)
                return image(np.where(m[..., None], p.canvas, ps[i - 1].canvas)), p
        return canvas_image(p), p

    def draw(self, F: Frame) -> tuple:
        img, _p = self.state(F.t)
        cam = self.cam_at(F.t)
        with F.on(img, cam) as c:
            if self.over:
                self.over(c, F.t, self)
        if self.lit:
            self.lit(F, F.t, self)
        return self.states()[0], cam


def away(near: tuple, far: tuple, go: float, deep: float = 3.0) -> tuple[float, float, float]:
    """Where something that goes away along a road stands, and how small it is: near and far are
    the road's near end and its vanishing point (canvas px), go 0..1 the way gone, deep how many
    times smaller it is at the end. Equal steps on the ground are smaller and smaller here."""
    depth = 1.0 + (deep - 1.0) * clamp(go) ** 0.9
    return (far[0] + (near[0] - far[0]) / depth, far[1] + (near[1] - far[1]) / depth, 1.0 / depth)


def _flat() -> np.ndarray:
    """The motif of a bare studio wall: the toned ground's colour, a little uneven."""
    rng = np.random.default_rng(3)
    from scipy import ndimage

    from .paint import GROUND

    base = np.asarray(GROUND, np.float32)[None, None, :] * np.ones((540, 960, 1), np.float32)
    mott = ndimage.gaussian_filter(rng.normal(0, 1, (540, 960)), 40)
    base = base * (1 + 0.5 * mott[..., None]) * np.array([1.0, 0.985, 0.95], np.float32)
    return np.clip(base * 255, 0, 255).astype(np.uint8)


_flat.rev = 1


@dataclass
class Wall:
    """Small canvases hung on a bare wall, each painted in as it arrives on its beat: a stage of
    his life as a handful of pictures (version 2's panels). panels: (motif, crop, place, when,
    seconds), crop and place as (x0, y0, x1, y1) parts of the motif and of the wall."""

    t0: float
    name: str
    panels: tuple
    cam: tuple = (WHOLE, (0.5, 0.5, 0.95))
    enter: float = 0.5
    grey: bool = False
    over: Callable | None = None
    t1: float = 0.0

    def _ground(self) -> Painting:
        from .paint import painted

        return painted("wall", _flat, wide=WIDE, tall=TALL, dab=1.0, sweep=(1.0, 0.1), seed=5)

    def _panel(self, k: int) -> tuple[Painting, tuple[int, int, int, int]]:
        from .paint import painted
        from .stage import motif

        name, crop, place, _when, _lay = self.panels[k]
        x0, y0, x1, y1 = (
            round(v) for v in (place[0] * WIDE, place[1] * TALL, place[2] * WIDE, place[3] * TALL)
        )

        def cut() -> np.ndarray:
            m = motif(name)
            h, w = m.shape[:2]
            m = m[round(crop[1] * h) : round(crop[3] * h), round(crop[0] * w) : round(crop[2] * w)]
            if self.grey:  # a drawing in grey becomes a study in one cool colour
                g = m.astype(np.float32).mean(-1, keepdims=True) / 255
                m = (
                    np.clip(
                        g * np.array([0.93, 0.95, 1.0]) + (1 - g) * np.array([0.16, 0.17, 0.33]),
                        0,
                        1,
                    )
                    * 255
                ).astype(np.uint8)
            return m

        cut.__qualname__ = f"Wall.{self.name}.{k}.{name}.{crop}"
        p = painted(
            f"{self.name}_{k}",
            cut,
            wide=x1 - x0,
            tall=y1 - y0,
            dab=0.8,
            sweep=(0.1, 1.0),
            seed=7 + k,
        )
        return p, (x0, y0, x1, y1)

    def states(self) -> list[Painting]:
        return [self._ground()] + [self._panel(k)[0] for k in range(len(self.panels))]

    def draw(self, F: Frame) -> tuple:
        import skia

        from .stage import CUBIC

        t = F.t
        ground = self._ground()
        u = (t - self.t0) / max(1e-6, self.t1 - self.t0)
        a, b = (Cam(k[0] * WIDE, k[1] * TALL, k[2] * WIDE) for k in self.cam)
        cam = a.mix(b, clamp(u, 0.0, 1.3))
        with F.on(canvas_image(ground), cam) as c:
            for k, (_n, _crop, _place, when, lay) in enumerate(self.panels):
                if t < when:
                    continue
                p, (x0, y0, x1, y1) = self._panel(k)
                done = ease(seg(t, when, when + lay))
                shadow = skia.Paint(Color=skia.Color(40, 34, 60, int(70 * done)), AntiAlias=True)
                shadow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
                c.drawRect(skia.Rect.MakeLTRB(x0 + 10, y0 + 16, x1 + 10, y1 + 16), shadow)
                if done >= 1:
                    c.drawImage(canvas_image(p), x0, y0, CUBIC)
                else:  # the cloth first, then the dabs from the top down
                    c.drawRect(
                        skia.Rect.MakeLTRB(x0, y0, x1, y1),
                        skia.Paint(Color=skia.Color(226, 219, 204, int(255 * min(1.0, done * 6)))),
                    )
                    m = (p.arrive >> 8) <= int(done * 255)
                    rgba = np.dstack([p.canvas, (m * 255).astype(np.uint8)])
                    c.drawImage(skia.Image.fromarray(np.ascontiguousarray(rgba)), x0, y0, CUBIC)
            if self.over:
                self.over(c, t, self)
        return ground, cam
