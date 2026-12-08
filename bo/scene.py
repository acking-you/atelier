"""A canvas, whole or taken apart (layers.py), under a camera that moves in space.

The camera (Eye) stands somewhere and has come some way in. What is far hardly moves when it
moves, what is near sweeps by, and coming in makes the near things grow faster than the far:
every place of the back and every card goes to the screen by its own depth. Between the layers
anything can be drawn in canvas px at a depth of its own (a figure on a rig, snow, a bus), and
any layer can be bent on its way (leaves in wind, a chest breathing).

    sp = Space(apart("vil_j_a", CUTS), ref=0.55)
    T = Take(t, scale)
    sp.back(T, eye)
    sp.card(T, eye, "boy", bend=breath)
    with sp.at(T, eye, near=0.9) as c: ...
"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass

import cv2
import numpy as np
import skia

from .layers import Apart
from .stage import H, W

COARSE = 4  # the screen grid the lookups are worked out on, px
MOST = 2.6  # no depth sweeps by more than this many times the reference
PLAIN = skia.SamplingOptions()


@dataclass(frozen=True)
class Eye:
    """The camera: where it stands (canvas px, at the reference depth) and how far it has come
    in (what stands at the reference depth is push times larger)."""

    x: float
    y: float
    push: float = 1.0


class Take:
    """A frame being put together on a skia surface, and the time."""

    def __init__(self, t: float, scale: float = 1.0):
        self.t, self.scale = t, scale
        self.w, self.h = round(W * scale), round(H * scale)
        self.s = skia.Surface(self.w, self.h)
        self.c = self.s.getCanvas()
        self.c.clear(skia.ColorBLACK)
        self.ground = None  # the back as it was laid, for what stands in front of a figure
        gy, gx = np.mgrid[0 : self.h // COARSE + 2, 0 : self.w // COARSE + 2].astype(np.float32)
        # the coarse grid's places as offsets from the middle of the frame, in 1080p px
        self.ox = (gx * COARSE + 0.5) / scale - W / 2
        self.oy = (gy * COARSE + 0.5) / scale - H / 2

    def fine(self, m: np.ndarray) -> np.ndarray:
        """A map on the coarse grid at every px."""
        big = cv2.resize(
            m.astype(np.float32),
            (m.shape[1] * COARSE, m.shape[0] * COARSE),
            interpolation=cv2.INTER_LINEAR,
        )
        # the coarse sample k sits at px k * COARSE; resize puts it at (k + 0.5) * COARSE - 0.5
        s = COARSE // 2
        return big[s : s + self.h, s : s + self.w]

    def lay(self, rgb: np.ndarray) -> None:
        """Lay a picture the size of the frame, (h, w, 3) uint8, over everything."""
        self.c.drawImage(skia.Image.fromarray(cv2.cvtColor(rgb, cv2.COLOR_RGB2RGBA)), 0, 0)

    def over(self, rgba: np.ndarray, alpha: float = 1.0) -> None:
        """Lay a picture with its own cover (colour already times cover) over the frame."""
        img = skia.Image.fromarray(np.ascontiguousarray(rgba), alphaType=skia.kPremul_AlphaType)
        self.c.drawImage(img, 0, 0, PLAIN, skia.Paint(Alphaf=alpha))

    @contextmanager
    def draw(self, matrix: skia.Matrix | None = None, alpha: float = 1.0):
        """The frame's own canvas, in 1080p px, or under the matrix given: what is drawn lands
        on the frame as it stands, so that light can be screened or added onto it."""
        c = self.c
        if alpha < 1.0:
            c.saveLayerAlpha(None, int(max(0.0, alpha) * 255))
        else:
            c.save()
        c.scale(self.scale, self.scale)
        if matrix is not None:
            c.concat(matrix)
        try:
            yield c
        finally:
            c.restore()

    def image(self) -> skia.Image:
        return self.s.makeImageSnapshot()

    def array(self) -> np.ndarray:
        return np.asarray(
            self.image().toarray(
                colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType
            )
        )[..., :3].copy()


@dataclass(frozen=True)
class _Box:
    name: str
    box: tuple


def premul(rgb: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    a = alpha.astype(np.float32)[..., None] / 255
    return np.dstack([(rgb * a + 0.5).astype(np.uint8), alpha])


class Space:
    def __init__(
        self,
        ap: Apart,
        ref: float,
        home: tuple | None = None,
        wide: float | None = None,
        sky: float = 0.06,
        par: float = 1.0,
        push0: float = 1.0,
        cap: float = MOST,
    ):
        """ref: the depth (0..1) the camera's numbers are written for; home: where the camera
        stood when the study was made (its middle); wide: how many canvas px the frame shows
        across at the reference depth with the camera not pushed in; sky: the depth of what is
        endlessly far; par: how much of the true difference between depths is shown (1 all of
        it; less for a canvas that is one piece and would be pulled out of shape); push0: how
        far in the camera was when the study was made (every depth is then at its own size);
        cap: nothing passes more than this many times faster than the reference depth (1: what
        is nearer than the subject goes with it, and then no depth ever needs canvas beyond what
        the camera's own view takes)."""
        self.ap = ap
        self.ref, self.sky, self.par, self.push0, self.cap = ref, sky, par, push0, cap
        cw, ch = ap.size
        self.size = ap.size
        self.home = home or (cw / 2, ch / 2)
        self.wide = wide or float(cw)
        self.back_rgb = ap.back.canvas
        self.phi_map = self.phi(ap.near).astype(np.float32)
        self.cards = {}
        for c in ap.cards:
            self.cards[c.name] = (premul(c.paint.canvas, c.paint.alpha), self.phi(c.near), c)
        self._half = {}

    def phi(self, near):
        p = np.clip((near - self.sky) / (self.ref - self.sky), 0.0, self.cap)
        return 1.0 + self.par * (p - 1.0)

    def _gain(self, phi, eye: Eye):
        rel = eye.push / self.push0
        return self.push0 / np.maximum(1.0 - phi * (1.0 - 1.0 / rel), 0.3)

    def lookup(self, T: Take, eye: Eye, phi) -> tuple:
        """Where in the canvas each place of the coarse screen grid looks, for a depth (a number,
        or None for the back with its depth at every place)."""
        k = self.wide / W
        ox, oy = T.ox * k, T.oy * k
        hx, hy = self.home
        dx, dy = eye.x - hx, eye.y - hy
        if phi is not None:
            g = float(self._gain(phi, eye))
            return (
                (hx + ox / g + phi * dx).astype(np.float32),
                (hy + oy / g + phi * dy).astype(np.float32),
            )
        x = (hx + ox / eye.push + dx).astype(np.float32)
        y = (hy + oy / eye.push + dy).astype(np.float32)
        for _ in range(3):
            p = cv2.remap(
                self.phi_map,
                (x / 4.0).astype(np.float32),
                (y / 4.0).astype(np.float32),
                cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REPLICATE,
            )
            g = self._gain(p, eye)
            x, y = hx + ox / g + p * dx, hy + oy / g + p * dy
        return x.astype(np.float32), y.astype(np.float32)

    def _src(self, key, arr, T: Take):
        """The picture to look up in: at half size for a half-size frame."""
        if T.scale > 0.6:
            return arr, 1.0
        if key is None:
            small = (arr.shape[1] // 2, arr.shape[0] // 2)
            return cv2.resize(arr, small, interpolation=cv2.INTER_AREA), 0.5
        if key not in self._half:
            self._half[key] = cv2.resize(
                arr, (arr.shape[1] // 2, arr.shape[0] // 2), interpolation=cv2.INTER_AREA
            )
        return self._half[key], 0.5

    def back(self, T: Take, eye: Eye, bend=None, rgb: np.ndarray | None = None) -> None:
        """Lay the back. rgb: the canvas as it stands at this moment, if it is not the finished
        one (a state being laid in, a pose on its way to the next)."""
        x, y = self.lookup(T, eye, None)
        if bend is not None:
            bx, by = bend(x, y, T.t)
            x, y = x - bx, y - by
        src, k = self._src(
            None if rgb is not None else "back", self.back_rgb if rgb is None else rgb, T
        )
        T.lay(
            cv2.remap(
                src,
                T.fine(x * k),
                T.fine(y * k),
                cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REFLECT_101,
            )
        )
        T.ground = T.image()

    def arrived(self, T: Take, eye: Eye, u: float) -> np.ndarray:
        """Where the dabs of the back have been laid when a part u of it is done, as the frame
        sees it: (h, w) bool (the order the painter worked across the canvas)."""
        x, y = self.lookup(T, eye, None)
        when = (self.ap.back.arrive >> 8).astype(np.uint8)
        got = cv2.remap(
            when, T.fine(x), T.fine(y), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REFLECT_101
        )
        return got <= int(min(1.0, max(0.0, u)) * 255)

    def front(self, T: Take, eye: Eye, poly, near: float) -> None:
        """Lay a part of the back again over what has been drawn since: what stands in front of
        a figure (rice to the knees). poly in canvas px, on the ground at the depth near."""
        path = skia.Path()
        path.addPoly([skia.Point(float(x), float(y)) for x, y in poly], True)
        c = T.c
        c.save()
        c.scale(T.scale, T.scale)
        c.concat(self.matrix(eye, near))
        c.clipPath(path, skia.ClipOp.kIntersect, True)
        c.resetMatrix()
        c.drawImage(T.ground, 0, 0)
        c.restore()

    def add(self, name: str, rgba: np.ndarray, near: float, box: tuple) -> None:
        """One more card: a picture the size of the canvas with its own cover (colour times
        cover), standing at the depth near."""
        self.cards[name] = (rgba, float(self.phi(near)), _Box(name, box))

    def card(
        self,
        T: Take,
        eye: Eye,
        name: str,
        bend=None,
        shift: tuple = (0.0, 0.0),
        alpha: float = 1.0,
        near: float | None = None,
        grow: float = 1.0,
        about: tuple | None = None,
    ) -> None:
        """Lay a card. shift moves it on its own (canvas px), grow makes it larger about a place
        of its own (a bus that comes nearer), near puts it at another depth."""
        rgba, phi, c = self.cards[name]
        if near is not None:
            phi = float(self.phi(near))
        x, y = self.lookup(T, eye, phi)
        x, y = x - shift[0], y - shift[1]
        if grow != 1.0:
            ax, ay = about or ((c.box[0] + c.box[2]) / 2, c.box[3])
            x, y = ax + (x - ax) / grow, ay + (y - ay) / grow
        if bend is not None:
            bx, by = bend(x, y, T.t)
            x, y = x - bx, y - by
        src, k = self._src(name, rgba, T)
        T.over(
            cv2.remap(
                src,
                T.fine(x * k),
                T.fine(y * k),
                cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_CONSTANT,
                borderValue=0,
            ),
            alpha,
        )

    def matrix(self, eye: Eye, near: float) -> skia.Matrix:
        """Canvas px at a depth to 1080p px."""
        phi = float(self.phi(near))
        g = float(self._gain(phi, eye))
        k = g * W / self.wide
        hx, hy = self.home
        tx = W / 2 - k * (hx + phi * (eye.x - hx))
        ty = H / 2 - k * (hy + phi * (eye.y - hy))
        return skia.Matrix().setAll(k, 0, tx, 0, k, ty, 0, 0, 1)

    @contextmanager
    def at(self, T: Take, eye: Eye, near: float, alpha: float = 1.0):
        """Draw in canvas px at a depth."""
        with T.draw(self.matrix(eye, near), alpha) as c:
            yield c

    def near_at(self, x: float, y: float) -> float:
        """The back's depth at a place of the canvas (where something standing there stands), as
        the mean of a patch, so that what walks across it does not tremble."""
        m = self.ap.near
        i = int(np.clip(y / 4, 2, m.shape[0] - 3))
        j = int(np.clip(x / 4, 6, m.shape[1] - 7))
        return float(m[i - 2 : i + 3, j - 6 : j + 7].mean())
