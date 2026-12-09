"""A tableau: one view painted as a canvas, with what moves on it drawn over it. Most of the
film's shots are these.

Version 8 held the canvas flat under a slow pan and changed a figure's pose in one frame.
Here the canvas has depth (bx/art/depth, layers.field) and the camera moves through it: what is
near passes a little faster than what is far, and comes nearer faster when the camera comes in.
Wind goes through whatever is green, whoever stands in it breathes, and a new pose comes with a
cut to a nearer view on its beat, as a film would cut it.

A view can have several STATES (the boy alone in the grass, then with the dog beside him): the
first is painted whole, each next one only where its motif differs (bo/paint.py, chain), so a
change of state changes nothing else on the canvas. A state takes over on a beat, either at once
(a figure's new pose: never two poses of one figure in a frame) or laid in across the canvas in
a moment (something that arrives: a bus, a train, the light of a room).

Places on a canvas are written as parts of its width and height (0..1); at() turns them into
canvas px for the functions that draw.
"""

from __future__ import annotations

import math
import zlib
from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Callable

import cv2
import numpy as np
import skia
from PIL import Image

from mv.engine.palette import to_oklab

from . import life
from .dabs import Glints, Sway, made
from .layers import (
    BUILT,
    PERSON,
    PLANT,
    WATER,
    Apart,
    apart_of,
    auto_cuts,
    depth_named,
    field,
    kinds_named,
    masses,
    people,
)
from .paint import Painting, chain
from .scene import Eye, Space, Take
from .stage import (
    BAR,
    CUBIC,
    MOTIFS,
    NEAREST,
    TALL,
    WIDE,
    Cam,
    H,
    W,
    arrive_image,
    canvas_image,
    clamp,
    ease,
    seg,
)

WHOLE = (0.5, 0.5, 1.0)
BEAT0, BEAT = 0.305, 0.5555556  # the recording's beats (bc/data/timeline.json)
CLOSE = 0.80  # how much of its view the camera keeps when it cuts in on a change of pose
BOLD = 1.0  # (the first draft sent the camera half as far again: restless)
TAU = 2 * math.pi
ROOM = 42.0  # canvas px: how far what is near may part from what is far in a canvas of one piece
#              (twice that between a back and its cards, which do not pull at each other)
_KEPT: OrderedDict = OrderedDict()  # the last few spaces and ways (a canvas is large)


def kept(key, make, most: int = 10):
    """make()'s result, kept while it is among the last few asked for."""
    if key in _KEPT:
        _KEPT.move_to_end(key)
        return _KEPT[key]
    out = _KEPT[key] = make()
    while len(_KEPT) > most:
        _KEPT.popitem(last=False)
    return out


def beat(t: float) -> float:
    """The beat nearest to t."""
    return BEAT0 + round((t - BEAT0) / BEAT) * BEAT


def at(fx: float, fy: float, wide: int = WIDE, tall: int = TALL) -> tuple[float, float]:
    return fx * wide, fy * tall


def greens(y0: float = 0.0, y1: float = 1.0):
    """The rule that picks a canvas's green dabs (grass, rice, leaves) between two heights."""
    return lambda x, y, lab: (lab[:, 1] < -0.035) & (y > y0 * TALL) & (y < y1 * TALL)


def grass_rule(shot, y0: float = 0.0, y1: float = 1.0, pad: float = 24.0):
    """The rule that picks a shot's green dabs between two heights, but none within pad canvas px
    of what is not green (a figure, a path, the sky): blades that sway must not eat at the edge
    of someone who stands in them."""

    def make():
        m = cv2.resize(shot.motif_of(0), (WIDE // 4, TALL // 4), interpolation=cv2.INTER_AREA)
        lab = to_oklab(m.astype(np.float32) / 255)
        other = (~((lab[..., 1] < -0.03) & (lab[..., 0] > 0.3))).astype(np.uint8)
        # (a flower or a seed head in the grass is not something to keep clear of)
        other = cv2.morphologyEx(other, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        r = max(1, round(pad / 4))
        ball = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        return cv2.dilate(other, ball) > 0

    near = kept(("grass rule", shot.name, pad), make)

    def rule(x, y, lab):
        xi = np.clip((x / 4).astype(int), 0, near.shape[1] - 1)
        yi = np.clip((y / 4).astype(int), 0, near.shape[0] - 1)
        return (lab[:, 1] < -0.035) & (y > y0 * TALL) & (y < y1 * TALL) & ~near[yi, xi]

    return rule


def view(cam: Cam) -> skia.Matrix:
    """The matrix that lays a canvas under a camera (for Take.draw)."""
    s = W / cam.wide
    return skia.Matrix().setAll(s, 0, W / 2 - s * cam.cx, 0, s, H / 2 - s * cam.cy, 0, 0, 1)


def bright(y0: float = 0.0, y1: float = 1.0, x0: float = 0.0, x1: float = 1.0):
    """The rule that picks dabs in a band of the canvas (for light on water, on wet ground)."""
    return lambda x, y, lab: (y > y0 * TALL) & (y < y1 * TALL) & (x > x0 * WIDE) & (x < x1 * WIDE)


def sway(c, t, shot, key="sway", rule=None, n=1500, **how):
    """Wind in what grows: some of the canvas's own green dabs are laid again as blades that
    bend from their roots (dabs.Sway). (Version 10 bent the whole canvas instead, and the
    owner's eye swam: the place stays still, the grass moves.)"""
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


class Frame8:
    """A frame as version 8's shots drew it (a canvas flat under a camera), on a Take: for the
    shots that are still drawn that way."""

    def __init__(self, T: Take):
        self.T, self.t, self.scale = T, T.t, T.scale
        self.c = T.c
        self.c.scale(T.scale, T.scale)  # for the rest of this frame's life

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


def arrived8(p: Painting, cam: Cam, u: float, scale: float) -> np.ndarray:
    """Where the dabs of a flat canvas have been laid when a part u of it is done, as the frame
    sees it: (h, w) bool."""
    s = skia.Surface.MakeRaster(
        skia.ImageInfo.Make(
            round(W * scale), round(H * scale), skia.kGray_8_ColorType, skia.kOpaque_AlphaType
        )
    )
    c = s.getCanvas()
    c.clear(skia.ColorBLACK)
    k = W / cam.wide * scale
    c.translate(W / 2 * scale, H / 2 * scale)
    c.scale(k, k)
    c.translate(-cam.cx, -cam.cy)
    c.drawImage(arrive_image(p), 0, 0, NEAREST)
    when = np.asarray(s.makeImageSnapshot().toarray(colorType=skia.kGray_8_ColorType))
    return when.reshape(when.shape[0], when.shape[1]) <= int(clamp(u) * 255)


@dataclass
class Shot8:
    """A shot drawn by a function in version 8's way: draw(F) on a Frame8, giving back the
    painting and camera of its canvas."""

    t0: float
    name: str
    draw: Callable
    enter: float = 0.0  # seconds in which its canvas is laid over the shot before
    t1: float = 0.0
    canvas: str = ""  # the canvas it shares with another shot, if it does

    def take(self, t: float, scale: float = 1.0) -> Take:
        T = Take(t, scale)
        self.draw(Frame8(T))
        return T

    def veil(self, t: float, scale: float, u: float) -> np.ndarray:
        p, cam = self.draw(Frame8(Take(t, min(scale, 0.1))))
        return arrived8(p, cam, u, scale)

    def ready(self) -> None:
        self.draw(Frame8(Take(self.t0 + 0.01, 0.1)))


@dataclass
class Scene:
    """A shot made for this version: fn(t, scale) gives its Take."""

    t0: float
    name: str
    fn: Callable
    enter: float = 0.0
    t1: float = 0.0
    prep: Callable | None = None

    def take(self, t: float, scale: float = 1.0) -> Take:
        return self.fn(t, scale)

    def veil(self, t: float, scale: float, u: float) -> np.ndarray:
        """Where it has been laid over the shot before when a part u of that is done: from the
        right, as its road is painted in ahead (a ragged edge, by the cloth's own grain)."""
        h, w = round(H * scale), round(W * scale)
        x = np.arange(w, dtype=np.float32)[None, :] / w
        rng = np.random.default_rng(7)
        n = cv2.resize(
            rng.random((27, 48)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC
        )
        return (1.0 - x) * 0.86 + 0.14 * n <= u

    def ready(self) -> None:
        if self.prep:
            self.prep()


def _people(person: np.ndarray) -> list:
    """Each someone of a kinds map: (shape, box in parts of the picture)."""
    from scipy import ndimage

    h, w = person.shape
    lab, n = ndimage.label(ndimage.binary_opening(person, iterations=1))
    out = []
    for k in range(1, n + 1):
        sel = lab == k
        if sel.sum() < 0.002 * person.size:
            continue
        ys, xs = np.nonzero(sel)
        out.append((sel, (xs.min() / w, ys.min() / h, (xs.max() + 1) / w, (ys.max() + 1) / h)))
    return out


def cloud_shadows(T: Take, t: float, deep: float, salt: int = 0) -> None:
    """The shadows of clouds passing over the land: large soft shapes of cooler, dimmer light
    that travel across the lower part of the frame (the sky above keeps its light)."""
    gy, gx = np.mgrid[0:27, 0:48].astype(np.float32)
    x, y = gx / 48.0, gy / 27.0
    a = np.sin(TAU * (x * 1.1 - t / 11.0 + 0.13 * salt) + 1.4 * np.sin(TAU * (y * 0.9 + t / 37.0)))
    b = np.sin(TAU * (y * 1.3 + x * 0.35 - t / 17.0 + 0.29 * salt))
    n = np.clip(0.5 + 0.5 * a * b + 0.25 * b, 0, 1) ** 1.5
    land = np.clip((y - 0.40) / 0.22, 0, 1)
    land = land * land * (3 - 2 * land)
    k = deep * n * land
    rgb = np.stack([1 - k, 1 - 0.92 * k, 1 - 0.72 * k], -1)  # dimmer, and cooler
    img = cv2.resize((rgb * 255).astype(np.uint8), (T.w, T.h), interpolation=cv2.INTER_CUBIC)
    T.c.drawImage(
        skia.Image.fromarray(cv2.cvtColor(img, cv2.COLOR_RGB2RGBA)),
        0,
        0,
        skia.SamplingOptions(),
        skia.Paint(BlendMode=skia.BlendMode.kMultiply),
    )


class _Lit:
    def __init__(self, c, t, scale):
        self.c, self.t, self.scale = c, t, scale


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
    strokes: bool = False  # keep the dabs (for light on water)
    even: bool = True  # the camera goes at one speed (else it eases in and out)
    src: Callable | None = None  # builds the first motif instead of reading a study
    also: Callable | None = None  # paints what else the shot needs (a second canvas)
    wide: int = WIDE
    tall: int = TALL
    seed: int = 0
    t1: float = 0.0  # set by the film: where the next shot starts
    par: float | None = None  # how much of its depth is shown (None: what the camera's way allows)
    wind: float | None = None  # canvas px the wind moves what is green (None: 4; 0: none)
    breath: float = 0.007  # how deep those who stand in it breathe (0: they do not)
    breath_s: float = 3.1  # and how long a breath is, seconds
    stand: tuple | None = None  # the place whose depth moves just as the camera's numbers say
    still: bool = False  # poses change in one frame, as in version 8
    flat: bool = False  # the canvas stays one piece (what is drawn over it is cut to its shapes)
    steady: bool = False  # (unused: no camera floats any more)
    only: int | None = None  # the one state the shot shows (a figure is in one pose a shot)
    drift: float | None = None  # how deep the shadows of clouds are that pass (None: by the
    #                             scene: outdoors by day, some; else none)
    exact: bool = False  # the states are one picture to the px but for what changed (paint.chain)

    def __post_init__(self):
        first, *rest = self.poses
        self.motifs = [first] + [r[1] for r in rest]
        self.changes = [(r[0], r[2] if len(r) > 2 else 0.0) for r in rest]
        self.seed = self.seed or zlib.crc32(self.name.encode()) % 997 + 1

    # ---- the canvases ----------------------------------------------------------------------
    def states(self) -> list[Painting]:
        files = [m if callable(m) else str(MOTIFS / f"{m}.jpg") for m in self.motifs]
        how = {"wide": self.wide, "tall": self.tall, "dab": 1.0, "sweep": self.sweep}
        if self.src is not None:
            files[0] = self.src
        if self.also is not None:
            self.also()
        return chain(
            self.name, files, strokes=self.strokes, seed=self.seed, exact=self.exact, **how
        )

    def size(self) -> tuple[int, int]:
        h, w = self.states()[0].canvas.shape[:2]
        return w, h

    def motif_of(self, i: int) -> np.ndarray:
        """The picture state i was painted from."""
        if i == 0 and self.src is not None:
            return np.asarray(self.src())
        m = self.motifs[i]
        return (
            np.asarray(m())
            if callable(m)
            else np.asarray(Image.open(MOTIFS / f"{m}.jpg").convert("RGB"))
        )

    def depth_key(self, i: int) -> str:
        m = self.motifs[i]
        return f"_{self.name}" if (i == 0 and self.src is not None) or callable(m) else m

    # ---- the camera ------------------------------------------------------------------------
    def _on_canvas(self, c: Cam) -> Cam:
        """The camera with its picture band (the frame less its two bars) on the canvas."""
        w, h = self.size()
        wide = min(c.wide, float(w))
        band = wide * 9 / 16 * (1 - 2 * BAR / H)
        return Cam(clamp(c.cx, wide / 2, w - wide / 2), clamp(c.cy, band / 2, h - band / 2), wide)

    def _ends(self) -> tuple:
        """Where the camera begins and ends. Version 8's moves were written for a flat canvas,
        and timid: with depth under it the camera goes further, BOLD times as far. It goes
        further at both ends if the canvas has room, else at the end that has (a move that
        begins on the whole canvas can only end nearer), else as far as there is room for: it
        is never held against the canvas's edge, which would pin it for part of the shot."""

        def make():
            w, h = self.size()
            a, b = (self._on_canvas(Cam(k[0] * w, k[1] * h, k[2] * w)) for k in self.cam)

            def fits(c: Cam) -> bool:
                d = self._on_canvas(c)
                return (
                    abs(d.cx - c.cx) < 0.5 and abs(d.cy - c.cy) < 0.5 and abs(d.wide - c.wide) < 0.5
                )

            k = BOLD
            while k > 1.001:
                e = (k - 1.0) / 2
                for a2, b2 in ((a.mix(b, -e), a.mix(b, 1 + e)), (a, a.mix(b, k)), (b.mix(a, k), b)):
                    if fits(a2) and fits(b2):
                        return a2, b2
                k -= 0.05
            return a, b

        return kept(("ends", self.name, self.t0), make, 400)

    def _base_cam(self, t: float) -> Cam:
        """The camera's own way through the shot."""
        w, h = self.size()
        if callable(self.cam):
            return self.cam(t, self, w, h)
        u = (t - self.t0) / max(1e-6, self.t1 - self.t0)
        # (it is already going when the shot arrives, and still going as it leaves)
        u = clamp(u, -0.25, 1.3) if self.even else ease(clamp(u))
        a, b = self._ends()
        return a.mix(b, u)

    def _float(self, t: float) -> tuple:
        """(The first draft let every camera float as if hand held. A whole film of it made the
        owner dizzy: a camera here moves only where its shot says so.)"""
        return 0.0, 0.0

    def cam_at(self, t: float) -> Cam:
        m = self._cut_in(t, self._base_cam(t))
        fx, fy = self._float(t)
        return self._on_canvas(Cam(m.cx + fx, m.cy + fy, m.wide))

    def _cut_in(self, t: float, cam: Cam) -> Cam:
        """(The first draft cut to a nearer view with every change of pose, 37 times: the owner
        found it dizzying. A shot now shows one pose: see `only`.)"""
        return cam

    def _nearer(self, k: int) -> tuple:
        """The nearer view that change k cuts to, as what it adds to the camera's own way (two
        shifts and a part of its width): fixed at the change, so that the camera goes on from
        there as smoothly as it came."""

        def make():
            cam = self._base_cam(self.changes[k][0])
            x0, y0, x1, y1 = self._changed(k)
            # as near as CLOSE says, but wide enough to hold what changed, with room over it
            wide = max(
                cam.wide * CLOSE, min(cam.wide * 0.92, 1.3 * (x1 - x0), 1.3 * 2.35 * (y1 - y0))
            )
            band = wide / 2.35
            cx = cam.cx + ((x0 + x1) / 2 - cam.cx) * 0.75
            if x1 - x0 < 0.9 * wide:  # all of what changed is in the frame
                cx = min(max(cx, x1 - 0.46 * wide), x0 + 0.46 * wide)
            cy = min(max(cam.cy, y1 - 0.5 * band + 0.04 * band), y0 + 0.5 * band - 0.10 * band)
            if (y1 - y0) > 0.86 * band:  # taller than the frame: keep its upper part (a face)
                cy = y0 + 0.5 * band - 0.08 * band
            return cx - cam.cx, cy - cam.cy, wide / cam.wide

        return kept(("nearer", self.name, self.t0, k), make, 400)

    def _changed(self, k: int) -> tuple:
        """The box (canvas px) of what change k changes: whoever stands, after it, where the
        canvas has changed (the whole of them: a head that did not move belongs to the body
        that did)."""

        def make():
            ps = self.states()
            diff = (ps[k].canvas != ps[k + 1].canvas).any(-1)
            h, w = diff.shape
            if not diff.any():
                return 0.3 * w, 0.3 * h, 0.7 * w, 0.7 * h
            d = depth_named(self.depth_key(k + 1), (w // 4, h // 4))
            small = cv2.resize(
                diff.astype(np.uint8), (w // 4, h // 4), interpolation=cv2.INTER_AREA
            )
            small = small > 0
            who = np.zeros(small.shape, bool)
            if d is not None:
                for m in masses(d):
                    if (m & small).sum() > 0.2 * m.sum():
                        who |= m
            if who.sum() < 0.1 * small.sum():
                who = small
            ys, xs = np.nonzero(who)
            x0, x1 = np.percentile(xs, [1, 99]) * 4.0
            y0, y1 = np.percentile(ys, [1, 99]) * 4.0
            return float(x0), float(y0), float(x1), float(y1)

        return kept(("changed", self.name, self.t0, k), make, 400)

    def _way(self) -> tuple:
        """The camera's way through the shot: its widest view, how far it goes from the middle
        of the canvas, how far it comes in."""

        def make():
            cams = [self.cam_at(t) for t in np.linspace(self.t0, self.t1, 25)]
            w, h = self.size()
            lens = max(c.wide for c in cams)
            far = max(max(abs(c.cx - w / 2), abs(c.cy - h / 2)) for c in cams)
            return lens, far, lens / min(c.wide for c in cams)

        return kept(("way", self.name, self.t0), make, 400)

    def eye(self, t: float) -> Eye:
        cam = self.cam_at(t)
        return Eye(cam.cx, cam.cy, self._way()[0] / cam.wide)

    # ---- depth, wind, breath ---------------------------------------------------------------
    def in_cards(self) -> bool:
        """Whether the canvas is taken apart into a back and cards (layers.apart_of), as the
        proof's scenes are. Not where a state is laid in across the canvas (the two states must
        be the same canvas stroke for stroke), nor for canvases built for a long travel."""
        return not (
            self.flat
            or self.src is not None
            or any(callable(m) for m in self.motifs)
            or any(lay > 0 for _t, lay in self.changes)
            or (self.wide, self.tall) != (WIDE, TALL)
        )

    def _mid(self) -> tuple:
        """Where the camera is at the middle of its way: (x, y), and how far in."""

        def make():
            cams = [self.cam_at(t) for t in np.linspace(self.t0, self.t1, 25)]
            lens = self._way()[0]
            x = 0.5 * (min(c.cx for c in cams) + max(c.cx for c in cams))
            y = 0.5 * (min(c.cy for c in cams) + max(c.cy for c in cams))
            push = [lens / c.wide for c in cams]
            travel = max(max(abs(c.cx - x), abs(c.cy - y)) for c in cams)
            # (at its furthest in, and at the middle of its way, the camera sees the study as it
            # was made; from there what is far lags behind and shrinks more slowly)
            return (x, y), float(max(push)), travel, max(push) / min(push)

        return kept(("mid", self.name, self.t0), make, 400)

    def space(self, i: int) -> Space:
        same = next(j for j in range(i + 1) if self.motifs[j] == self.motifs[i])
        if same != i:  # back to a state it was in before
            return self.space(same)
        return kept(("space", self.name, self.t0, i), lambda: self._space(i))

    def _space(self, i: int) -> Space:
        home, push0, travel, zoom = self._mid()
        lens = self._way()[0]
        size = self.size()
        cw, ch = size
        d = depth_named(self.depth_key(i), (cw // 2, ch // 2))
        if d is None:
            near = np.full((ch // 4, cw // 4), 0.5, np.float32)
            sp = Space(Apart(self.states()[i], near, [], size), 0.5, home, lens, par=0.0)
            sp.moves, sp.bends, sp.order, sp.drift = None, {}, [], 0.0
            return sp
        rgb = cv2.resize(self.motif_of(i), (d.shape[1], d.shape[0]), interpolation=cv2.INTER_AREA)
        cuts = auto_cuts(d) if self.in_cards() else ()
        kinds = kinds_named(self.depth_key(i), d.shape)
        if kinds is None:
            kinds = np.zeros(d.shape, np.uint8)
        built, person = kinds == BUILT, kinds == PERSON
        if cuts:
            ap = apart_of(f"{self.name}{i}", rgb, d, cuts, seed=self.seed, sweep=self.sweep)
            near = ap.near
        else:
            ap, near = Apart(self.states()[i], field(d, size), [], size), None
            near = ap.near
        if self.stand:
            j, k = int(self.stand[1] * near.shape[0]), int(self.stand[0] * near.shape[1])
            ref = float(near[min(j, near.shape[0] - 1), min(k, near.shape[1] - 1)])
        elif ap.cards:  # the camera's numbers are for whoever is in the picture: the largest
            # someone, or else the largest thing that is not a building
            def part(c, m):
                return float((m & c.mask).sum()) / max(1, int(c.mask.sum()))

            pool = (
                [c for c in ap.cards if part(c, person) > 0.10]
                or [c for c in ap.cards if part(c, built) < 0.5]
                or ap.cards
            )
            ref = max(pool, key=lambda c: (c.box[2] - c.box[0]) * (c.box[3] - c.box[1])).near
        else:
            ref = float(np.percentile(near[near.shape[0] // 2 :], 60))
        ref = max(ref, 0.2)
        # What is nearer than the subject goes with it (cap=1): then every depth looks at a part
        # of the canvas between the camera's own view and its view at the middle of its way, and
        # the frame can never look past the canvas's edge. What is further lags behind, by as
        # much as the canvas can bear: a canvas of one piece stretches, a back behind cards only
        # shows a little more of what the cards hid.
        room = ROOM * (2.0 if ap.cards else 1.0)
        par = self.par
        if par is None:
            par = min(1.0, room / (travel + 1e-6), 0.10 / (zoom - 1.0 + 1e-6))
        sp = Space(ap, ref=ref, home=home, wide=lens, par=float(par), push0=push0, cap=1.0)
        cards = np.zeros(d.shape, bool)
        for c in ap.cards:
            cards |= c.mask
        amp = 0.0 if self.wind is None else self.wind  # wind only where a shot asks for it
        lab = to_oklab(rgb.astype(np.float32) / 255)
        green = (lab[..., 1] < -0.035) & (lab[..., 0] > 0.25)
        skin = (
            (lab[..., 0] > 0.62)
            & (lab[..., 1] > 0.012)
            & (lab[..., 1] < 0.075)
            & (lab[..., 2] > 0.025)
            & (lab[..., 2] < 0.10)
        )
        # what the wind moves: leaves and grass, not the trunks under them
        plant = (green | ((kinds == PLANT) & (lab[..., 0] > 0.55))) & ~built & ~person
        salt = (zlib.crc32(self.name.encode()) % 628) / 100.0
        bends = []
        if amp > 0 and (plant & ~cards).mean() > 0.012:  # the wind in what grows
            bends.append(
                life.wind(life.weight(plant & ~cards, size, 10.0), amp, 2.9, 1000.0, seed=salt)
            )
        water = (kinds == WATER) & ~cards
        if water.mean() > 0.02:  # water trembles
            bends.append(life.ripple(life.weight(water, size, 8.0), seed=salt))
        if self.breath > 0 and not ap.cards:  # those who stand in a canvas of one piece
            found = _people(person) if person.any() else people(d, rgb)
            for k, (shape, box) in enumerate(found):
                x0, y0, x1, y1 = box
                bends.append(
                    life.breathe(
                        (x0 * cw, y0 * ch, x1 * cw, y1 * ch),
                        self.breath,
                        self.breath_s * (1.0 + 0.16 * (k % 3)),
                        1.9 * k,
                        sway=0.0,
                        wt=life.weight(shape, size, 8.0),
                    )
                )
        sp.moves = life.both(*bends) if bends else None
        sp.bends, sp.order = {}, [c.name for c in ap.cards]
        sp.drift = self.drift
        if sp.drift is None:  # outdoors by day: the shadows of clouds pass over the land
            sp.drift = 0.0  # (the first draft sent cloud shadows over every daylit land)
        for k, c in enumerate(ap.cards):
            area = max(1, int(c.mask.sum()))
            share = {
                q: float((m & c.mask).sum()) / area
                for q, m in (("person", person), ("built", built), ("plant", plant), ("skin", skin))
            }
            someone = share["person"] > 0.10 or (
                share["skin"] > 0.04 and share["built"] < 0.3 and area < 0.5 * d.size
            )
            if someone and self.breath > 0 and share["built"] < 0.5:  # they breathe
                sp.bends[c.name] = life.breathe(
                    c.box,
                    self.breath * 1.3,
                    self.breath_s * (1.0 + 0.16 * (k % 3)),
                    1.9 * k,
                    sway=0.003,
                )
            tall = (c.box[3] - c.box[1]) / max(1.0, c.box[2] - c.box[0])
            if c.name in sp.bends:
                pass
            elif share["plant"] > 0.4 and share["built"] < 0.3 and amp > 0 and tall < 3.0:
                # the wind is in it (a post among the trees is not a tree)
                sp.bends[c.name] = life.wind(
                    life.weight(c.mask & plant, size, 6.0),
                    amp * 1.2,
                    3.1,
                    1100.0,
                    seed=salt + 1 + k,
                )
        return sp

    # ---- the frame -------------------------------------------------------------------------
    def canvas_at(self, t: float) -> tuple:
        """The state that stands at t, and the canvas as it is at t if a state is being laid in."""
        ps = self.states()
        if self.only is not None:
            return self.only, None
        i = sum(t >= c[0] - 1e-6 for c in self.changes)
        if i:
            t_i, lay = self.changes[i - 1]
            if lay > 0 and t < t_i + lay:  # the new state is being laid in across the canvas
                m = (ps[i].arrive >> 8) <= int(ease(seg(t, t_i, t_i + lay)) * 255)
                return i, np.where(m[..., None], ps[i].canvas, ps[i - 1].canvas)
        return i, None

    def state(self, t: float) -> tuple:
        """The canvas of the state that stands at t (a skia image) and its painting: for what
        draws a part of the canvas again over something (the bars of a window over the land)."""
        i = self.only if self.only is not None else sum(t >= c[0] - 1e-6 for c in self.changes)
        p = self.states()[i]
        return canvas_image(p), p

    def take(self, t: float, scale: float = 1.0) -> Take:
        T = Take(t, scale)
        i, rgb = self.canvas_at(t)
        sp, eye = self.space(i), self.eye(t)
        if sp.order:  # a back and cards: what moves is drawn among them, where the subject is
            sp.back(T, eye, bend=sp.moves)
            for name in sp.order:
                sp.card(T, eye, name, bend=sp.bends.get(name))
            if self.over:
                with sp.at(T, eye, sp.ref) as c:
                    self.over(c, t, self)
        else:
            if self.over:
                # what moves on a canvas of one piece is drawn on the canvas itself, before the
                # camera sees it: it has the depth of the place it is drawn at
                base = sp.back_rgb if rgb is None else rgb
                s = skia.Surface(base.shape[1], base.shape[0])
                c = s.getCanvas()
                c.drawImage(skia.Image.fromarray(cv2.cvtColor(base, cv2.COLOR_RGB2RGBA)), 0, 0)
                self.over(c, t, self)
                rgb = cv2.cvtColor(
                    np.asarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)),
                    cv2.COLOR_RGBA2RGB,
                )
            sp.back(T, eye, bend=sp.moves, rgb=rgb)
        if sp.drift > 0:
            cloud_shadows(T, t, sp.drift, zlib.crc32(self.name.encode()) % 97)
        if self.lit:
            with T.draw() as c:
                self.lit(_Lit(c, t, scale), t, self)
        return T

    def veil(self, t: float, scale: float, u: float) -> np.ndarray:
        return self.space(0).arrived(Take(t, scale), self.eye(t), u)

    def ready(self) -> None:
        for i in range(len(self.motifs)):
            self.space(i)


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

    def take(self, t: float, scale: float = 1.0) -> Take:
        T = Take(t, scale)
        self.draw(Frame8(T))
        return T

    def veil(self, t: float, scale: float, u: float) -> np.ndarray:
        p, cam = self.draw(Frame8(Take(t, min(scale, 0.1))))
        return arrived8(p, cam, u, scale)

    def ready(self) -> None:
        self.states()

    def draw(self, F: Frame8) -> tuple:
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
