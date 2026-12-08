"""The road: one long take along a painted world, as a multiplane camera sees it.

Version 10's first draft cut between 95 canvases and shook them; the owner found it dizzying and
asked for one take, calm, with comfortable joins. Here a stretch of the film is a journey to the
right along one road, and the camera travels at the walker's pace and never cuts.

A GROUND is a study painted side on (bo/paint.py) and cut into level BANDS: the far paddies, the
nearer ones, the bank or the road the people walk on, the verge at the picture's foot. Each band
is a strip of the canvas that slides whole, at its own pace (the walker's band at the camera's
pace, the far ones slowly), and goes on for ever to both sides by its own mirror image. Nothing
inside a band is bent, so every brush mark stays as it was painted. (Sliding every row by its own
depth would be truer to a plane seen in perspective, but it shears the marks into streaks as
soon as the camera has gone a few metres.) What is far (the sky, the hills) is one picture, the
FAR, which hardly moves. What stands on the land (a pole, a tree, a ditch) is a CARD at its place
along the road.

    cam = Cam(x, m, feet)          # where the camera is (m along the road), screen px a metre at
                                   # the walker's row, and the screen row of that row (1080 units)
    T = World(far, grounds).take(t, scale, cam, at="ridge", things=[...])

things: [(pace, fn(c))] drawn among the cards in order of pace (1 = the walker's band); fn draws
in 1080p px on the frame's canvas. Place them with World.spot().
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

import cv2
import numpy as np
import skia

from .layers import Apart, Cut, apart_of, depth
from .scene import Take, premul
from .stage import W, bare, motif
from .tableau import kept

FAR = 0.035  # how fast the far picture passes, as a part of the camera's pace
TAU = 2 * np.pi
SHUTTER = 0.6  # the part of a frame's time the shutter is open
CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())


@dataclass(frozen=True)
class Cam:
    x: float  # metres along the road
    m: float  # screen px (of 1920) a metre, at the walker's row
    feet: float  # the screen row (of 1080) of the walker's row


def _fold(x: np.ndarray, n: int, span: tuple = (0.0, 1.0)) -> np.ndarray:
    """A place along a strip that goes on for ever by its own mirror image: where on the canvas
    (0 .. n - 1) it is. span: the part of the canvas that is so carried on."""
    lo, hi = span[0] * (n - 1), span[1] * (n - 1)
    p = 2.0 * (hi - lo)
    x = np.mod(x - lo, p)
    return lo + (hi - lo) - np.abs(x - (hi - lo))


@dataclass(frozen=True)
class Band:
    top: float  # its upper edge, canvas px from the top (it runs down to the next band's)
    pace: float  # how fast it passes: 1 the camera's own pace
    soft: float = 10.0  # the rows over which its upper edge is blended into the band behind
    wind: float = 0.0  # canvas px its upper part sways in the wind (rice, grass): its foot stays


def _source(study) -> tuple:
    if callable(study):
        return study()
    return motif(study), depth(study)


@dataclass
class Ground:
    name: str
    study: str | Callable  # a study's name, or fn() -> (picture, depth map)
    P: float  # canvas px a metre at its walker's row
    yh: float  # its horizon, canvas px from the top (things are placed by it)
    yr: float  # its walker's row
    bands: tuple  # far to near; above the first is the far picture
    x0: float = 0.0  # metres along the road of the middle of its canvas
    cuts: tuple = ()  # what stands up in the study: taken out of the bands (see cards())
    sweep: tuple = (-1.0, 0.06)  # the way it is painted in (from ahead)
    seed: int = 1
    size: tuple = (2400, 1350)
    span: tuple = (0.0, 1.0)  # the part of its width that goes on by its mirror image (its ends
    #                           set between two trees, so that no trunk is doubled)

    def parts(self) -> Apart:
        def make():
            m, d = _source(self.study)
            return apart_of(
                f"gr_{self.name}", m, d, self.cuts, seed=self.seed, sweep=self.sweep,
                wide=self.size[0], tall=self.size[1],
            )  # fmt: skip

        return kept(("ground", self.name), make, 24)

    def back(self) -> np.ndarray:
        return self.parts().back.canvas

    def when(self) -> np.ndarray:
        return kept(
            ("when", self.name), lambda: (self.parts().back.arrive >> 8).astype(np.uint8), 24
        )

    def card(self, name: str) -> tuple:
        """One of its cut-outs as a card: (image, canvas x and y of its corner, its foot row)."""

        def make():
            c = next(q for q in self.parts().cards if q.name == name)
            x0, y0, x1, y1 = (int(v) for v in c.box)
            x0, y0 = max(0, x0 - 4), max(0, y0 - 4)
            rgba = premul(c.paint.canvas, c.paint.alpha)[y0 : y1 + 4, x0 : x1 + 4]
            img = skia.Image.fromarray(np.ascontiguousarray(rgba), alphaType=skia.kPremul_AlphaType)
            return img, x0, y0, y1

        return kept(("card", self.name, name), make, 64)

    def patch(self, box: tuple, soft: float = 60.0) -> tuple:
        """A piece of its canvas as a card with soft left and right edges (a ditch laid into a
        bank that has none): box in parts of the canvas."""

        def make():
            w, h = self.size
            x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
            rgb = self.back()[y0:y1, x0:x1]
            k = np.arange(x1 - x0, dtype=np.float32)
            a = np.clip(np.minimum(k, x1 - x0 - 1 - k) / soft, 0, 1)
            a = (a * a * (3 - 2 * a) * 255).astype(np.uint8)
            rgba = premul(rgb, np.repeat(a[None, :], y1 - y0, 0))
            img = skia.Image.fromarray(np.ascontiguousarray(rgba), alphaType=skia.kPremul_AlphaType)
            return img, x0, y0, y1

        return kept(("patch", self.name, box), make, 64)

    def pace_at(self, row: float) -> float:
        z = self.bands[0].pace
        for b in self.bands:
            if row >= b.top:
                z = b.pace
        return z


@dataclass
class Far:
    """The far picture of a stretch: sky, hills, the last fields. yh is its horizon row."""

    name: str
    study: str | Callable
    P: float
    yh: float
    x0: float = 0.0
    size: tuple = (2400, 1350)
    sweep: tuple = (0.12, 1.0)
    seed: int = 2
    pace: float = FAR

    def parts(self) -> Apart:
        def make():
            m, d = _source(self.study)
            return apart_of(
                f"far_{self.name}", m, d, (), seed=self.seed, sweep=self.sweep,
                wide=self.size[0], tall=self.size[1],
            )  # fmt: skip

        return kept(("far", self.name), make, 8)

    def back(self) -> np.ndarray:
        return self.parts().back.canvas

    def when(self) -> np.ndarray:
        return kept(
            ("fwhen", self.name), lambda: (self.parts().back.arrive >> 8).astype(np.uint8), 8
        )


@dataclass
class Placed:
    """A card at its place: the ground it was cut from, its name (or a patch's box), how far
    along the road its ground's middle is taken to be for it (m), and its pace."""

    ground: str
    what: str | tuple
    x0: float
    pace: float
    flip: bool = False
    on: str = ""  # the ground it stands on, if not the one it was cut from


@dataclass
class World:
    far: Far
    grounds: list
    placed: list = field(default_factory=list)

    def __post_init__(self):
        self.by = {g.name: g for g in self.grounds}

    # ---- geometry ------------------------------------------------------------------------------
    def horizon(self, g: Ground, cam: Cam) -> float:
        return cam.feet - (g.yr - g.yh) * cam.m / g.P

    def spot(self, cam: Cam, x: float, z: float = 1.0, at: str | None = None) -> tuple:
        """Where something on the ground at x (m along the road) stands on the screen when it is
        z times as near as the walker's row, and how many screen px a metre is there."""
        g = self.by[at] if at else self.grounds[0]
        hz = self.horizon(g, cam)
        return W / 2 + (x - cam.x) * cam.m * z, hz + z * (cam.feet - hz), cam.m * z

    # ---- pictures ------------------------------------------------------------------------------
    def _rows(self, T: Take) -> tuple:
        sy = (np.arange(T.h, dtype=np.float32) + 0.5) / T.scale
        sx = (np.arange(T.w, dtype=np.float32) + 0.5) / T.scale
        return sx, sy

    def _far(self, T: Take, g: Ground, cam: Cam, src=None, nearest=False) -> np.ndarray:
        """The far picture with its horizon on the ground's horizon."""
        f = self.far
        z = cam.m / f.P
        sx, sy = self._rows(T)
        hz = self.horizon(g, cam)
        v = f.yh + (sy - hz) / z
        mx = _fold(f.size[0] / 2 + (sx - W / 2) / z + (cam.x - f.x0) * f.P * f.pace, f.size[0])
        mx = np.repeat(mx[None, :], T.h, 0).astype(np.float32)
        my = np.repeat(np.clip(v, 0, f.size[1] - 1)[:, None], T.w, 1).astype(np.float32)
        return cv2.remap(
            f.back() if src is None else src,
            mx,
            my,
            cv2.INTER_NEAREST if nearest else cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REFLECT_101,
        )

    def _ground(self, T: Take, g: Ground, cam: Cam, pic: np.ndarray, src=None, nearest=False):
        """Lay the ground's bands over pic, far to near, each slid whole at its own pace."""
        z = cam.m / g.P
        sx, sy = self._rows(T)
        v = g.yr + (sy - cam.feet) / z
        base = g.size[0] / 2 + (sx - W / 2) / z
        img = g.back() if src is None else src
        for k, b in enumerate(g.bands):
            foot = g.bands[k + 1].top if k + 1 < len(g.bands) else float(g.size[1])
            lo = b.top - b.soft / 2
            rows = np.flatnonzero(v >= lo)
            if len(rows) == 0:
                continue
            r0 = rows[0]
            mx = base + (cam.x - g.x0) * g.P * b.pace
            mx = np.repeat(mx[None, :], T.h - r0, 0)
            if b.wind and not nearest:  # waves that travel along the row, gusts that come and go
                up = np.clip((foot - v[r0:]) / max(foot - b.top, 1.0), 0, 1)[:, None]
                ph = TAU * (T.t / 3.1 - mx / 900.0)
                gust = 0.6 + 0.4 * np.sin(TAU * (T.t / 9.7 - mx / 2600.0))
                mx = mx + b.wind * up * gust * (np.sin(ph) + 0.3 * np.sin(2.3 * ph + k))
            mx = _fold(mx, g.size[0], g.span).astype(np.float32)
            my = np.repeat(np.clip(v[r0:], 0, g.size[1] - 1)[:, None], T.w, 1).astype(np.float32)
            strip = cv2.remap(
                img, mx, my, cv2.INTER_NEAREST if nearest else cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REFLECT_101,
            )  # fmt: skip
            blur = int(getattr(self, "_smear", 0.0) * b.pace)
            if blur >= 2 and not nearest:
                strip = cv2.blur(strip, (blur, 1))
            k = np.clip((v[r0:] - lo) / max(b.soft, 1e-3), 0, 1)
            if nearest:
                pic[r0:][k >= 0.5] = strip[k >= 0.5]
            else:
                k = (k * k * (3 - 2 * k))[:, None, None]
                pic[r0:] = (pic[r0:] * (1 - k) + strip * k).astype(pic.dtype)
        return pic

    def picture(self, T: Take, g: Ground, cam: Cam) -> np.ndarray:
        return self._ground(T, g, cam, self._far(T, g, cam))

    def arrived(self, T: Take, g: Ground, cam: Cam, u: float, far: bool = True) -> np.ndarray:
        """Where the picture has been painted when a part u of it is done (the far picture and
        the ground each in the order the painter worked across them)."""
        f = self.far
        when = self._far(T, g, cam, src=f.when(), nearest=True)
        if not far:
            when[:] = 0
        when = self._ground(T, g, cam, when, src=g.when(), nearest=True)
        return when <= int(min(1.0, max(0.0, u)) * 255)

    # ---- the frame -----------------------------------------------------------------------------
    def take(
        self,
        t: float,
        scale: float,
        cam: Cam,
        at: str,
        things: list = (),
        veil: tuple | None = None,
        laid: float = 1.0,
        speed: float = 0.0,
    ) -> Take:
        """The frame over the ground `at`. veil = (ground, u): that ground is being painted in
        ahead over this one, a part u of it done. laid: how much of the whole picture has been
        painted on the bare cloth. speed: how fast the camera travels (m/s): what passes fast
        is blurred along its way, as an open shutter blurs it (the figures are not: a figure
        the camera goes with is sharp, and a blurred limb would read as two)."""
        T = Take(t, scale)
        g = self.by[at]
        self._smear = abs(speed) * cam.m * scale / 30.0 * SHUTTER  # px at the walker's pace
        pic = self.picture(T, g, cam)
        shown = {at: None}  # ground name -> where it shows (None: everywhere)
        if veil and veil[1] > 0:
            new = self.by[veil[0]]
            # painted in from ahead: across the frame from the right, its edge ragged by the dabs
            # of the new canvas (each dab arrives whole)
            when = np.zeros((T.h, T.w), np.uint8)
            when = self._ground(T, new, cam, when, src=new.when(), nearest=True)
            sx, _sy = self._rows(T)
            rng = np.random.default_rng(11)  # and by the cloth: a slow unevenness, fixed to it
            lump = cv2.resize(
                rng.random((14, 24)).astype(np.float32), (T.w, T.h), interpolation=cv2.INTER_CUBIC
            )
            edge = (1.0 - sx[None, :] / W) * 0.70 + 0.22 * lump + 0.08 * (when / 255.0)
            m = edge <= veil[1] * 1.02
            pic = np.where(m[..., None], self.picture(T, new, cam), pic)
            shown = {at: ~m, veil[0]: m}
        if laid < 1.0:
            m = self.arrived(T, g, cam, laid)
            cloth = cv2.resize(bare(W, 1080), (T.w, T.h), interpolation=cv2.INTER_AREA)
            pic = np.where(m[..., None], pic, cloth)
        T.lay(np.ascontiguousarray(pic))
        draw = [(z, fn) for z, fn in things]
        for p in self.placed:
            on = p.on or p.ground
            if on in shown:
                draw.append((p.pace, self._placed(T, p, cam, shown[on], laid)))
        for _z, fn in sorted(draw, key=lambda q: q[0]):
            with T.draw() as c:
                fn(c)
        return T

    def _placed(self, T: Take, p: Placed, cam: Cam, mask, laid: float):
        g = self.by[p.ground]
        img, cx, cy, y1 = g.card(p.what) if isinstance(p.what, str) else g.patch(p.what)
        zc = cam.m / g.P

        def fn(c):
            x = W / 2 + (cx - g.size[0] / 2 - (cam.x - p.x0) * g.P * p.pace) * zc
            y = cam.feet + (cy - g.yr) * zc
            wd = img.width() * zc
            if x > W + 40 or x + wd < -40 or laid < 0.97:
                return
            if mask is not None:  # of a ground being painted in or out: only where it shows
                col = int(np.clip((x + wd / 2) * T.scale, 0, T.w - 1))
                row = int(np.clip((cam.feet - 8) * T.scale, 0, T.h - 1))
                if not mask[row, col]:
                    return
            paint = None
            blur = getattr(self, "_smear", 0.0) * p.pace / T.scale
            if blur >= 2:
                paint = skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur / 3.4 / zc, 0.01))
            c.save()
            c.translate(x + (wd if p.flip else 0), y)
            c.scale(-zc if p.flip else zc, zc)
            c.drawImage(img, 0, 0, CUBIC, paint)
            c.restore()

        return fn


__all__ = ["Band", "Cam", "Cut", "Far", "Ground", "Placed", "World", "FAR"]
