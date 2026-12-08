"""A drawn figure taken apart and moved on the rig.

Version 8 played strips of drawings a few frames each, and the owner saw the low frame rate. Here
ONE drawing of a strip (bx/art/sprites, painted in dabs by dabs.Strip as before) is cut into its
parts (the trunk with the head, each thigh, shin and foot, the arms), and every part is carried
by its bone of version 5's rig (bc/ink/figure.py) on version 5's gait (bc/ink/gait.py): the
drawing's own look, a new pose at every frame, feet that stay where they stand, and never two
poses at once, because there is only one drawing.

A part is a polygon on the drawing and the bone it hangs on, given twice: where the bone lies in
the drawing (box px) and which joints of the rig it joins. What a nearer part hid of the trunk is
filled in from the trunk round it.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache

import cv2
import numpy as np
import skia
from PIL import Image, ImageDraw
from scipy import ndimage

from bc.ink.figure import Build, Look, Pose, solve

from . import dabs

CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())


@dataclass(frozen=True)
class Part:
    name: str
    src: tuple  # ((x, y), (x, y)): its bone on the drawing, box px
    bone: tuple  # the rig's joints it joins, e.g. ("pel", "kneeN"): N the near side, F the far
    round: tuple = ()  # (r0, r1[, on]): the part is what lies within r of its bone (grown by
    #                    on px past its end): a limb, round at its joints
    poly: tuple = ()  # and/or what lies inside this polygon
    lit: float = 0.0  # only what is lighter than this (an arm without the dark strap over it)
    dim: float = 1.0  # darker by this (the far arm's sleeve, painted from the near one)
    mend: tuple = ()  # names of parts whose place on this one is filled in
    less: tuple = ()  # names of parts whose shapes are taken out of this one
    mend_at: tuple = ()  # ((x, y), (x, y), split): where the two colours of the filling are
    #                      taken from on the drawing (behind the hidden place, before it) and
    #                      what part of each row gets the first


@dataclass(frozen=True)
class Model:
    strip: str
    index: int
    look: Look
    parts: tuple  # far to near


def _mask(size: tuple, p: Part, lum: np.ndarray) -> np.ndarray:
    w, h = size
    m = np.ones((h, w), np.float32)
    if p.poly:
        im = Image.new("L", (w * 4, h * 4), 0)
        ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in p.poly], fill=255)
        m *= np.asarray(im.resize((w, h), Image.LANCZOS), dtype=np.float32) / 255
    if p.round:
        r0, r1, *on = p.round
        a, b = np.array(p.src[0], float), np.array(p.src[1], float)
        d = b - a
        ln = np.hypot(*d)
        b = b + d / ln * (on[0] if on else 0.0)
        d = b - a
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / (d @ d), 0, 1)
        far = np.hypot(xx - (a[0] + u * d[0]), yy - (a[1] + u * d[1]))
        m *= np.clip(r0 + (r1 - r0) * u - far + 0.5, 0, 1)
    if p.lit > 0:
        m *= cv2.GaussianBlur((lum > p.lit).astype(np.float32), (0, 0), 0.8)
    return m


class Puppet:
    def __init__(self, model: Model, detail: int = 3):
        s = dabs.Strip(model.strip)
        self.model, self.stand, self.anchor = model, s.stand, s.anchor
        a = np.asarray(
            s.poses[detail][model.index].toarray(
                colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType
            )
        ).copy()
        size = (a.shape[1], a.shape[0])
        lum = a[..., :3].astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32) / 255
        masks = {p.name: _mask(size, p, lum) for p in model.parts}
        for p in model.parts:  # a part less the parts that are cut out of it
            for other in p.less:
                masks[p.name] = masks[p.name] * (1.0 - masks[other])
        self.parts = []
        for p in model.parts:
            rgba = a.copy()
            m = masks[p.name]
            if p.mend:  # what the nearer parts hid of this one: each place takes the colour of
                # the nearest place of it that shows
                hole = np.zeros(m.shape, bool)
                for other in p.mend:
                    hole |= masks[other] > 0.25
                hole = ndimage.binary_dilation(hole, iterations=3)
                # ... as two plain colours of the drawing itself: what is behind the hidden place
                # (a bag) and before it (the side of the shirt)
                rgb = rgba[..., :3].astype(np.float32)
                (bx, by), (fx, fy), split = p.mend_at
                two = [
                    np.median(rgb[y - 4 : y + 5, x - 4 : x + 5].reshape(-1, 3), axis=0)
                    for x, y in ((bx, by), (fx, fy))
                ]
                xs = np.arange(m.shape[1])
                fill = rgb.copy()
                for r in np.flatnonzero(hole.any(1)):
                    lo, hi = xs[hole[r]].min(), xs[hole[r]].max()
                    cut = int(lo + (hi - lo) * split)
                    fill[r, lo:cut] = two[0]
                    fill[r, cut : hi + 1] = two[1]
                fill = cv2.GaussianBlur(fill, (0, 0), 1.6)
                rgba[hole, :3] = fill[hole]
            rgba[..., 3] = (rgba[..., 3] * m).astype(np.uint8)
            if p.dim != 1.0:
                rgba[..., :3] = (
                    rgba[..., :3] * np.array([p.dim, p.dim, min(1.0, p.dim * 1.12)])
                ).astype(np.uint8)
            img = skia.Image.frombytes(
                np.ascontiguousarray(rgba).tobytes(),
                size,
                skia.kRGBA_8888_ColorType,
                skia.kUnpremul_AlphaType,
            )
            self.parts.append((p, img))

    def draw(
        self,
        c: skia.Canvas,
        x: float,
        y: float,
        px: float,
        pose: Pose,
        tint=None,
        alpha: float = 1.0,
    ) -> dict:
        """Draw the figure px tall with its ground point at (x, y), in the pose. tint: the
        scene's light as a colour that multiplies it. Gives back the joints in canvas px."""
        return self.jointed(c, x, y, px, solve(self.model.look, pose),
                            1.0 if pose["face"] >= 0 else -1.0, tint, alpha)  # fmt: skip

    def jointed(self, c: skia.Canvas, x: float, y: float, px: float, J0: dict, sg: float = 1.0,
                tint=None, alpha: float = 1.0) -> dict:  # fmt: skip
        """Draw the figure px tall with its ground point at (x, y), its joints given (forward,
        up, in parts of its height, from the ground point; sg -1: it faces left)."""
        J = {n: (x + q[0] * px * sg, y - q[1] * px) for n, q in J0.items()}
        near, far = "r", "l"
        paint = skia.Paint(AntiAlias=True, Alphaf=alpha)
        if tint is not None:
            paint.setColorFilter(
                skia.ColorFilters.Matrix(
                    [tint[0], 0, 0, 0, 0, 0, tint[1], 0, 0, 0, 0, 0, tint[2], 0, 0, 0, 0, 0, 1, 0]
                )
            )
        for p, img in self.parts:
            a, b = (J[n.replace("N", near).replace("F", far)] for n in p.bone)
            (sx0, sy0), (sx1, sy1) = p.src
            # the drawing faces right: a figure that faces left is its mirror image
            ax, bx = (a[0] - x) * sg, (b[0] - x) * sg
            dx, dy = bx - ax, b[1] - a[1]
            ux, uy = sx1 - sx0, sy1 - sy0
            k = np.hypot(dx, dy) / (np.hypot(ux, uy) + 1e-9)
            ang = np.arctan2(dy, dx) - np.arctan2(uy, ux)
            co, si = k * np.cos(ang), k * np.sin(ang)
            c.save()
            c.translate(x, 0)
            c.scale(sg, 1)
            c.concat(
                skia.Matrix().setAll(
                    co,
                    -si,
                    ax - (co * sx0 - si * sy0),
                    si,
                    co,
                    a[1] - (si * sx0 + co * sy0),
                    0,
                    0,
                    1,
                )
            )
            c.drawImage(img, 0, 0, CUBIC, paint)
            c.restore()
        return J

    def free(
        self,
        c: skia.Canvas,
        x: float,
        y: float,
        px: float,
        turns: dict,
        tint=None,
        alpha: float = 1.0,
        face: float = 1.0,
        ground: bool = False,
    ) -> None:
        """Draw it as it was drawn, px tall with its ground point at (x, y), each part named in
        turns turned about the start of its bone by that many radians (legs that swing from a
        seat, a tail)."""
        k = px / self.stand
        if ground:
            dabs.shadow(c, x, y + 2 * k, 0.42 * px, 0.26 * alpha)
        paint = skia.Paint(AntiAlias=True, Alphaf=alpha)
        if tint is not None:
            paint.setColorFilter(
                skia.ColorFilters.Matrix(
                    [tint[0], 0, 0, 0, 0, 0, tint[1], 0, 0, 0, 0, 0, tint[2], 0, 0, 0, 0, 0, 1, 0]
                )
            )
        for p, img in self.parts:
            c.save()
            c.translate(x, y)
            c.scale(k * face, k)
            c.translate(-self.anchor[0], -self.anchor[1])
            a = turns.get(p.name, 0.0)
            if a:
                c.rotate(float(np.degrees(a)), p.src[0][0], p.src[0][1])
            c.drawImage(img, 0, 0, CUBIC, paint)
            c.restore()


@cache
def puppet(model: Model) -> Puppet:
    return Puppet(model)


# The walkers. Each brings the measures of its own drawing to the rig (Build, in parts of its
# standing height), so that no part is stretched to fit, and its bones are marked where the rig's
# joints are: the knee and the elbow half way along the limb, the ankle low in the shoe, the toe
# at the tip of the sole.

# the boy at twelve, from the first drawing of his walk (a stride, both feet down)
BOY12 = Model(
    "vil_k_walk12",
    0,
    Look(
        "boy12d",
        build=Build(
            R=0.098, neck=0.018, torso=0.331, leg=0.4345, arm=0.281, foot=0.125, ankle=0.03
        ),
    ),
    (
        Part("upF", ((122, 134), (96, 193)), ("sh", "elbF"), round=(19, 15), lit=0.42, dim=0.70),
        Part(
            "foreF",
            ((166, 177), (203, 226)),
            ("elbF", "wrF"),
            round=(15, 17, 14),
            poly=((146, 150), (166, 172), (226, 210), (228, 250), (192, 250), (146, 212)),
        ),
        Part("thighF", ((124, 254), (75.5, 329)), ("pel", "kneeF"), round=(25, 19)),
        Part("shinF", ((75.5, 329), (27, 404)), ("kneeF", "ankF"), round=(19, 15)),
        Part(
            "footF",
            ((27, 404), (50, 436)),
            ("ankF", "toeF"),
            poly=((2, 374), (46, 374), (64, 440), (18, 446), (0, 410)),
        ),
        Part(
            "trunk",
            ((128, 252), (135, 108)),
            ("pel", "neck"),
            poly=(
                (60, 0),
                (200, 0),
                (200, 120),
                (166, 148),
                (158, 182),
                (160, 258),
                (150, 272),
                (108, 272),
                (98, 250),
                (52, 244),
                (48, 130),
                (80, 100),
            ),
            mend=("armN", "foreN"),
            mend_at=((78, 185), (138, 200), 0.5),
        ),
        Part("thighN", ((133, 254), (169, 338)), ("pel", "kneeN"), round=(25, 20)),
        Part("shinN", ((169, 338), (205, 422)), ("kneeN", "ankN"), round=(20, 15)),
        Part(
            "footN",
            ((205, 422), (245, 424)),
            ("ankN", "toeN"),
            poly=((184, 390), (214, 386), (252, 396), (252, 442), (186, 442)),
        ),
        Part("armN", ((122, 134), (96, 193)), ("sh", "elbN"), round=(20, 16), lit=0.42),
        Part("foreN", ((96, 193), (78, 248)), ("elbN", "wrN"), round=(16, 16, 18), lit=0.42),
    ),
)

# a year on, with his bedroll, from the first drawing of that walk
BOY13 = Model(
    "vil_l_walk13",
    0,
    Look(
        "boy13d",
        build=Build(
            R=0.096, neck=0.018, torso=0.3176, leg=0.431, arm=0.317, foot=0.125, ankle=0.03
        ),
    ),
    (
        Part("upF", ((142, 138), (114, 205)), ("sh", "elbF"), round=(20, 17), dim=0.68),
        Part(
            "foreF",
            ((174, 190), (205, 255)),
            ("elbF", "wrF"),
            poly=((170, 196), (232, 236), (234, 284), (196, 284), (168, 246)),
        ),
        Part("thighF", ((132, 266), (84.5, 342)), ("pel", "kneeF"), round=(27, 21)),
        Part("shinF", ((84.5, 342), (37, 418)), ("kneeF", "ankF"), round=(21, 16)),
        Part(
            "footF",
            ((37, 418), (62, 452)),
            ("ankF", "toeF"),
            poly=((2, 396), (58, 396), (78, 458), (20, 464), (0, 430)),
        ),
        Part(
            "trunk",
            ((138, 264), (150, 120)),
            ("pel", "neck"),
            poly=(
                (16, 0),
                (232, 0),
                (232, 125),
                (182, 150),
                (178, 200),
                (174, 264),
                (162, 284),
                (116, 284),
                (104, 264),
                (16, 264),
            ),
            mend=("armN", "foreN"),
            mend_at=((95, 215), (128, 150), 0.3),
        ),
        Part("thighN", ((145, 266), (191.5, 347.5)), ("pel", "kneeN"), round=(27, 22)),
        Part("shinN", ((191.5, 347.5), (238, 429)), ("kneeN", "ankN"), round=(22, 16)),
        Part(
            "footN",
            ((238, 429), (280, 430)),
            ("ankN", "toeN"),
            poly=((208, 400), (242, 394), (288, 400), (288, 462), (214, 462)),
        ),
        Part("armN", ((142, 138), (114, 205)), ("sh", "elbN"), round=(21, 18)),
        Part("foreN", ((114, 205), (88, 272)), ("elbN", "wrN"), round=(17, 17, 20)),
    ),
)

# the man, with the hat on, from the first drawing of his walk home
MAN = Model(
    "road_man_walk",
    0,
    Look(
        "mand",
        build=Build(R=0.09, neck=0.018, torso=0.259, leg=0.502, arm=0.291, foot=0.122, ankle=0.03),
    ),
    (
        Part("upF", ((115, 148), (84, 208)), ("sh", "elbF"), round=(18, 15), dim=0.72),
        Part(
            "foreF",
            ((163.5, 195.5), (203, 248)),
            ("elbF", "wrF"),
            poly=((150, 188), (175, 196), (222, 236), (224, 270), (196, 270), (150, 214)),
        ),
        Part("thighF", ((116, 232), (73.5, 326.5)), ("pel", "kneeF"), round=(23, 18)),
        Part("shinF", ((73.5, 326.5), (31, 421)), ("kneeF", "ankF"), round=(18, 14)),
        Part(
            "footF",
            ((31, 421), (60, 450)),
            ("ankF", "toeF"),
            poly=((8, 402), (58, 402), (70, 456), (22, 462), (6, 432)),
        ),
        Part(
            "trunk",
            ((118, 232), (135, 116)),
            ("pel", "neck"),
            poly=(
                (70, 0),
                (180, 0),
                (180, 120),
                (152, 140),
                (150, 196),
                (146, 240),
                (140, 252),
                (100, 252),
                (92, 236),
                (96, 200),
                (100, 140),
                (76, 110),
            ),
            mend=("armN", "foreN"),
            mend_at=((125, 170), (130, 185), 0.5),
        ),
        Part("thighN", ((120, 232), (160, 327.5)), ("pel", "kneeN"), round=(24, 19)),
        Part("shinN", ((160, 327.5), (200, 423)), ("kneeN", "ankN"), round=(19, 14)),
        Part(
            "footN",
            ((200, 423), (240, 424)),
            ("ankN", "toeN"),
            poly=((188, 404), (214, 400), (246, 410), (246, 460), (190, 460)),
        ),
        Part("armN", ((115, 148), (84, 208)), ("sh", "elbN"), round=(19, 16)),
        Part("foreN", ((84, 208), (62, 268)), ("elbN", "wrN"), round=(15, 15, 20)),
    ),
)

# the boy of eight on the stone seat: his shins hang from the knees and swing
SEAT = Model(
    "vil_k_seat",
    0,
    Look("seat"),
    (
        Part("shinL", ((148, 596), (152, 800)), ("", ""), round=(46, 50, 70)),
        Part("shinR", ((254, 598), (266, 800)), ("", ""), round=(46, 52, 70)),
        Part(
            "body", ((181, 604), (181, 0)), ("", ""), poly=((0, 0), (441, 0), (441, 606), (0, 606))
        ),
    ),
)

# the child of eight waving goodbye with his whole arm: the arm turns at the shoulder
WAVE1 = Model(
    "road_boy_wave",
    3,
    Look("wave1"),
    (
        Part(
            "arm",
            ((100, 113), (32, 38)),
            ("", ""),
            round=(15, 30, 8),
            poly=((0, 0), (84, 0), (90, 60), (100, 96), (112, 116), (100, 128), (84, 120), (0, 80)),
        ),
        Part(
            "body",
            ((148, 463), (148, 0)),
            ("", ""),
            poly=((0, 0), (313, 0), (313, 468), (0, 468)),
            less=("arm",),
        ),
    ),
)

# and with both arms thrown up
WAVE2 = Model(
    "road_boy_wave",
    5,
    Look("wave2"),
    (
        Part(
            "armL",
            ((108, 113), (60, 45)),
            ("", ""),
            round=(14, 29, 8),
            poly=(
                (20, 0),
                (96, 0),
                (100, 70),
                (106, 98),
                (116, 116),
                (104, 126),
                (88, 116),
                (20, 80),
            ),
        ),
        Part(
            "armR",
            ((222, 113), (272, 45)),
            ("", ""),
            round=(14, 29, 8),
            poly=(
                (310, 0),
                (234, 0),
                (230, 70),
                (224, 98),
                (214, 116),
                (226, 126),
                (242, 116),
                (310, 80),
            ),
        ),
        Part(
            "body",
            ((148, 463), (148, 0)),
            ("", ""),
            poly=((0, 0), (313, 0), (313, 468), (0, 468)),
            less=("armL", "armR"),
        ),
    ),
)
