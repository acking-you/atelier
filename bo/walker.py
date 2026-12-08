"""The man walking on, side on (segment 6's end): codex's profile drawing for his body, and our
legs and arms, so that he is in a pose of his own at every frame.

His body is one drawing (walk3_man's first: shirt, belt and the trousers' seat, no arms); his
head is codex's too (man_glance8: he looks ahead, looks back over his shoulder, and faces
forward again with his chin up), cut at the collar, laid on the body's neck and tipped about it
(he walks off looking at the ground, and lifts his head); his arm is the run's (arm_man,
bo/runners.py), swinging against the leg of its side; his leg is one drawing of a leg alone
(leg_man), cut at the knee and above the shoe and turned about hip, knee and ankle as
bo/gait.py's footfalls ask: a foot that is down stays where it was put. The far leg and arm are
the same pieces, darker, behind. Painted in the film's dabs like every figure; what is cut keeps
its paint.

He is drawn facing left, as his drawings are, and turned over for the way he goes.
"""

from __future__ import annotations

import json
import math
from functools import cache

import numpy as np
import skia
from PIL import Image, ImageDraw
from scipy import ndimage

from . import dabs, runners
from .gait import Pose, Walk, swing

CUBIC = dabs.CUBIC
# his pieces are drawn large and shown small: laid through smaller copies of themselves, or
# their edges come out in steps (the legs' most: a fifth of their drawn size)
SMALL = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
CARD = (206.0, 213.0, 226.0)  # his lanyard's card: bare white, it read as a hole in the shirt
BODY, DRAWING = "walk3_man", 0
HIP = (171.0, 428.0)  # his hip joint in that drawing's px
SEAT = 47.0  # the trousers' seat: this far round the joint the drawing is kept
BELT = 399.0  # and everything above the belt's lower edge
SHOULDER = (185.0, 231.0)
HEADS = "man_glance8"
NECK = (152.0, 163.0)  # where his head sits on his neck, in the body drawing's px
CHIN = 158.0  # the body's own head is taken off above this row (and its hair, below it)
HEAD_K = 150.0 / 103.0  # a px of the heads' drawings in the body's: hat top to chin, alike
ARM = runners.Arm("arm_man", (113.0, 100.0), (98.0, 430.0), 53.0, 735.0, ball=100.0)
ARM_LONG = 246.0  # the arm's length in the body's px
LEG = "leg_man"
SLIM = 0.86  # codex drew the leg a little stouter than the body's own: its width is brought to it
L_HIP, L_KNEE, L_ANKLE = (187.0, 60.0), (192.0, 425.0), (196.0, 795.0)  # leg_man's px
L_SOLE, L_HEEL, L_TOE, L_HEM = 856.0, 255.0, 4.0, 772.0
FAR = runners.FAR
TROUSERS = (93.0, 85.0, 75.0)  # the trousers as the field's drawings have them (fd_hi)


def _pixels(img: skia.Image) -> np.ndarray:
    return np.asarray(
        img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    ).copy()


def toned(rgba: np.ndarray, own, to=TROUSERS, rows: tuple | None = None, reach: float = 46.0):
    """A painted drawing (RGBA uint8) with what is of the colour `own` brought to `to`: codex
    gives the same trousers a little differently in every sheet, and one man must not change
    his from drawing to drawing."""
    rgb = rgba[..., :3].astype(np.float32)
    far = np.linalg.norm(rgb - np.asarray(own, np.float32), axis=-1)
    w = np.clip((reach - far) / (0.5 * reach), 0.0, 1.0)
    if rows is not None:
        keep = np.zeros(rgba.shape[0], np.float32)
        keep[max(0, int(rows[0])) : int(rows[1])] = 1.0
        w = w * ndimage.gaussian_filter1d(keep, 6.0)[:, None]
    shift = np.asarray(to, np.float32) - np.asarray(own, np.float32)
    out = rgba.copy()
    out[..., :3] = np.clip(rgb + w[..., None] * shift, 0, 255).astype(np.uint8)
    return out


def carded(rgba: np.ndarray, rows: tuple) -> np.ndarray:
    """A painted drawing with what is white between rows (the card on his chest) toned down."""
    rgb = rgba[..., :3].astype(np.float32)
    white = np.clip((rgb.min(axis=-1) - 214.0) / 18.0, 0.0, 1.0) * (rgba[..., 3] > 128)
    keep = np.zeros(rgba.shape[0], np.float32)
    keep[max(0, int(rows[0])) : int(rows[1])] = 1.0
    w = ndimage.gaussian_filter(white * keep[:, None], 1.0)[..., None]
    out = rgba.copy()
    out[..., :3] = np.clip(rgb + w * (np.asarray(CARD, np.float32) - rgb), 0, 255)
    return out


def _streaked(rgba: np.ndarray, seed: int, along: tuple = (16.0, 2.4), deep: float = 6.5):
    """A painted piece with the brush's streaks a little stronger, running its length: codex's
    leg is one flat colour, and beside the body's painted shirt it read as a rod."""
    rng = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(rng.normal(0, 1, rgba.shape[:2]), along)
    n = n / max(1e-6, float(np.abs(n).max())) * deep
    out = rgba.copy()
    out[..., :3] = np.clip(rgba[..., :3].astype(np.float32) + n[..., None] * (1.0, 0.95, 0.9),
                           0, 255)  # fmt: skip
    return out


def _own(rgba: np.ndarray, rows: tuple) -> np.ndarray:
    """The colour most of a band of a painted drawing has (its trousers)."""
    band = rgba[int(rows[0]) : int(rows[1])]
    return np.median(band[band[..., 3] > 200][:, :3], axis=0)


def _mask(shape: tuple, polys: list, discs: list, soft: float = 1.2) -> np.ndarray:
    m = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(m)
    for p in polys:
        d.polygon([(float(x), float(y)) for x, y in p], fill=255)
    for (x, y), r in discs:
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return ndimage.gaussian_filter(np.asarray(m, np.float32) / 255.0, soft)


class Figure:
    """His painted pieces at one brush (detail), ready to be laid in a pose."""

    def __init__(self, detail: int = 3):
        # ---- the body: above the belt, and the seat round the hip joint
        st = dabs.soft_strip(BODY, 1, True)
        f = json.loads((dabs.STRIPS / f"{BODY}.json").read_text())["frames"][DRAWING]
        ox, oy = st.anchor[0] - round(f["ax"]), st.anchor[1] - round(f["ay"])
        self.stand = st.stand
        self.hip = (HIP[0] + ox, HIP[1] + oy)
        self.shoulder = (SHOULDER[0] - HIP[0], SHOULDER[1] - HIP[1])
        rgba = _pixels(st.poses[detail][DRAWING])
        h, w = rgba.shape[:2]
        band = (BELT + oy + 4, BELT + oy + 60)
        rgba = toned(rgba, _own(rgba, band), rows=(BELT + oy - 2, h))
        rgba = carded(rgba, (SHOULDER[1] + oy, BELT + oy))
        keep = _mask((h, w), [[(0, 0), (w, 0), (w, BELT + oy), (0, BELT + oy)]],
                     [(self.hip, SEAT)])  # fmt: skip
        # (his own head off: above the chin; and under it what is of his hair's colour)
        yy, xx = np.mgrid[:h, :w]
        hair = (rgba[..., 0] < 150) & (rgba[..., 0] > rgba[..., 2] + 12.0) & (xx < 215 + ox)
        hair = ndimage.binary_dilation(hair, iterations=2)
        off = (yy < CHIN + oy) | ((yy < CHIN + oy + 34) & hair)
        keep = keep * (1.0 - ndimage.gaussian_filter(off.astype(np.float32), 1.0))
        self.neck = (NECK[0] - HIP[0], NECK[1] - HIP[1])
        self.heads = _heads(detail, _own_hair(rgba, oy))
        rgba[..., 3] = (rgba[..., 3] * keep).astype(np.uint8)
        self.body = dabs.rgba_image(rgba[..., :3], rgba[..., 3]).withDefaultMipmaps()
        # ---- the leg: thigh, shin and shoe, each with the round of its joint
        s = (f["ay"] - HIP[1]) / (L_SOLE - L_HIP[1])  # a px of the leg's drawing in the body's
        self.leg_k = s
        lst = dabs.soft_strip(LEG, 1, True, stand=self.stand / s)
        lf = json.loads((dabs.STRIPS / f"{LEG}.json").read_text())["frames"][0]
        lx, ly = lst.anchor[0] - round(lf["ax"]), lst.anchor[1] - round(lf["ay"])
        # (painted a brush looser than his body: the leg is plain, and its dabs are to be seen)
        leg = _pixels(lst.poses[max(1, detail - 1)][0])
        leg = toned(leg, _own(leg, (ly + 200, ly + 700)), rows=(0, ly + L_HEM + 6))
        leg = _streaked(leg, 11, deep=11.0)
        wide = max(2, round(leg.shape[1] * SLIM))
        leg = np.asarray(Image.fromarray(leg).resize((wide, leg.shape[0]), Image.LANCZOS))
        lh, lw = leg.shape[:2]

        def at(p: tuple) -> tuple:
            return (p[0] + lx) * SLIM, p[1] + ly

        self.j_hip, self.j_knee, self.j_ankle = at(L_HIP), at(L_KNEE), at(L_ANKLE)
        ky, hy = self.j_knee[1], L_HEM + ly
        r_knee, r_ankle = 0.5 * 118.0 * SLIM - 1.0, 0.5 * 104.0 * SLIM
        cuts = (
            ([[(0, 0), (lw, 0), (lw, ky), (0, ky)]], [(self.j_knee, r_knee)]),  # the thigh
            ([[(0, ky), (lw, ky), (lw, hy), (0, hy)]], [(self.j_knee, r_knee)]),  # the shin
            ([[(0, hy - 14), (lw, hy - 14), (lw, lh), (0, lh)]], [(self.j_ankle, r_ankle)]),
        )
        self.leg = [dabs.rgba_image(leg[..., :3], (leg[..., 3] * _mask((lh, lw), p, d))
                                    .astype(np.uint8)).withDefaultMipmaps()
                    for p, d in cuts]  # fmt: skip
        # ---- the arm: the run's (arm_man), its pieces laid small the same way
        rig = runners._rig(ARM, detail, self.stand * ARM.long / ARM_LONG)
        self.arm = [(img.withDefaultMipmaps(), joint, parent) for img, joint, parent in rig.pieces]
        self.arm_anchor, self.arm_up = rig.anchor, rig.up
        af = json.loads((dabs.STRIPS / f"{ARM.name}.json").read_text())["frames"][0]
        self.arm_at = (ARM.shoulder[0] - af["ax"], ARM.shoulder[1] - af["ay"])

    def walk(self, land: float, beat: float = 0.5555556, step: float = 0.33) -> Walk:
        """A walk in his own measure (the legs as long as they are drawn)."""
        u = self.leg_k / self.stand
        return Walk(
            land,
            beat,
            step,
            thigh=math.dist(L_HIP, L_KNEE) * u,
            shin=math.dist(L_KNEE, L_ANKLE) * u,
            ankle=(L_SOLE - L_ANKLE[1]) * u,
            heel=(L_HEEL - L_ANKLE[0]) * SLIM * u,
            ball=0.70 * (L_ANKLE[0] - L_TOE) * SLIM * u,
        )


def _own_hair(rgba: np.ndarray, oy: int) -> np.ndarray:
    """The colour of his hair in the body's painted drawing (above its chin)."""
    top = rgba[: int(CHIN + oy)]
    dark = top[(top[..., 3] > 200) & (top[..., 0] < 150) & (top[..., 0] > top[..., 2] + 12.0)]
    return np.median(dark[:, :3], axis=0)


def _heads(detail: int, hair_to: np.ndarray) -> list:
    """His heads (man_glance8, painted and brought to his own hat as every strip of him is):
    each cut off at the collar (nothing of the shirt's blue is kept), its hair brought to the
    hair he has, and where it sits on the neck (the image, and that place in its px)."""
    st = whole(HEADS, True)
    meta = json.loads((dabs.STRIPS / f"{HEADS}.json").read_text())
    drawn = np.asarray(Image.open(dabs.STRIPS / f"{HEADS}.png").convert("RGBA"), np.float32)
    out = []
    for i, f in enumerate(meta["frames"]):
        cell = drawn[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
        r, g, b, a = (cell[..., q] for q in range(4))
        ys = np.nonzero((a > 128).any(axis=1))[0]
        top, tall = ys.min(), ys.max() - ys.min()
        blue = (a > 128) & (b > r + 10.0) & (b > 140)
        blue[: int(top + 0.20 * tall)] = False
        collar = int(np.nonzero(blue.any(axis=1))[0].min())  # the shirt's first row
        skin = (a > 128) & (r > 200) & (g > 140) & (r - b > 40)
        cols = np.nonzero(skin[collar - 3 : collar + 1].any(axis=0))[0]
        neck = (float(cols.mean()), float(collar))
        cut = np.ones(cell.shape[:2], np.float32)
        cut[collar + 2 :] = 0.0
        cut *= 1.0 - ndimage.binary_dilation(blue, iterations=2)
        cut = np.asarray(Image.fromarray((cut * 255).astype(np.uint8)).resize(
            (f["w"] * st.up, f["h"] * st.up), Image.BILINEAR), np.float32) / 255  # fmt: skip
        ox = st.anchor[0] - round(f["ax"] * st.up)
        oy = st.anchor[1] - round(f["ay"] * st.up)
        rgba = _pixels(st.imgs[i])
        keep = np.zeros(rgba.shape[:2], np.float32)
        keep[oy : oy + cut.shape[0], ox : ox + cut.shape[1]] = cut[
            : keep.shape[0] - oy, : keep.shape[1] - ox
        ]
        keep = ndimage.gaussian_filter(keep, 0.8)
        dark = rgba[(keep > 0.5) & (rgba[..., 3] > 200) & (rgba[..., 0] < 120)]
        if len(dark) > 50:
            rgba = toned(rgba, np.median(dark[:, :3], axis=0), hair_to, reach=60.0)
        rgba[..., 3] = (rgba[..., 3] * keep).astype(np.uint8)
        at = (neck[0] * st.up + ox, neck[1] * st.up + oy)
        out.append((dabs.rgba_image(rgba[..., :3], rgba[..., 3]).withDefaultMipmaps(), at))
    return out


@cache
def figure(detail: int = 3) -> Figure:
    return Figure(detail)


STRAW, BAND, SHOE = (251.0, 199.0, 106.0), (212.0, 50.0, 44.0), (68.0, 53.0, 40.0)  # his own
# what his clothes are brought to: the walking figure's own; or, for the strip that takes over
# from the field's drawing of him in the middle of a shot (fd_m7), that drawing's, as painted
LOOKS = {
    "walk": (STRAW, BAND, TROUSERS, SHOE, None, None),
    "field": ((245.0, 183.0, 99.0), (207.0, 70.0, 58.0), (88.0, 77.0, 66.0), (79.0, 61.0, 45.0),
              (99.0, 74.0, 50.0), (163.0, 167.0, 184.0)),  # (and his hair and his shirt)
}


def _unmarked(rgba: np.ndarray, inside: np.ndarray) -> np.ndarray:
    """A painted drawing (float RGBA) with the dark marks in his bare skin (inside: where it
    is) given the skin's colour from round them: the shadow inside a closed hand, painted so
    small, is a red-brown spot at the end of his arm."""
    r, g, b = rgba[..., 0], rgba[..., 1], rgba[..., 2]
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    there = inside & (rgba[..., 3] > 0)
    skin = there & (r > 200) & (r - b > 40)
    if skin.sum() < 50:
        return rgba
    tone = float(np.median(lum[skin]))
    good = skin & (lum > 0.80 * tone) & (r - g < 95) & (r - g > 38)  # (nor a yellow rim)
    soft = ndimage.gaussian_filter((there & ~good).astype(np.float32), 1.0) * 1.6
    soft = np.clip(soft, 0.0, 1.0) * there
    wt = ndimage.gaussian_filter(good.astype(np.float32), 5.0)
    out = rgba.copy()
    for q in range(3):
        near = ndimage.gaussian_filter(rgba[..., q] * good, 5.0) / np.maximum(wt, 1e-4)
        near = np.where(wt > 1e-3, near, np.median(rgba[..., q][good]))
        out[..., q] += (near - out[..., q]) * soft
    return out


class Toned:
    """A strip of whole drawings of him (the hat put on, the turn) with his clothes brought to
    the walking figure's own: the hat's straw and its band, his trousers, his shoes, the card on
    his chest. Codex paints the same hat paler in one sheet and the trousers greyer in another;
    from one drawing to the next he must not change them. The hat is found on the drawing as
    codex drew it (the straw that touches the red band: his skin is the same colour), the rest
    by its colour and where on him it is. Also measured, in the strip's own px: how tall each
    drawing's figure is, and where the middle of his hips is from the drawing's mark (codex lets
    him drift from drawing to drawing; laid by his hips he stays where he stands)."""

    def __init__(self, name: str, detail: int = 3, up: int = 2, stands: bool = False,
                 look: str = "walk"):  # fmt: skip
        """stands: his feet do not move through the strip; it is laid by its own mark. look:
        whose colours his clothes are brought to (LOOKS)."""
        # (enlarged before it is painted, so that its dabs are as fine as the walking figure's)
        st = dabs.soft_strip(name, up, True)
        plain = dabs.soft_strip(name, up, False)
        straw_to, band_to, trousers_to, shoe_to, hair_to, shirt_to = LOOKS[look]
        meta = json.loads((dabs.STRIPS / f"{name}.json").read_text())
        drawn = Image.open(dabs.STRIPS / f"{name}.png").convert("RGBA")
        drawn = drawn.resize((drawn.width * up, drawn.height * up), Image.LANCZOS)
        sheet = np.asarray(drawn, np.float32)
        self.stand, self.anchor, self.n, self.up = st.stand / up, st.anchor, st.n, up
        self.imgs, self.tall, self.mid = [], [], []
        for i, f in enumerate(meta["frames"]):
            f = {k: v * up for k, v in f.items()}
            cell = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
            r, g, b, a = (cell[..., q] for q in range(4))
            there = a > 128
            ys, xs = np.nonzero(there)
            self.tall.append((ys.max() - ys.min() + 1) / up)
            # the middle of his hips: of his trousers just under the belt (not of the arms
            # that hang beside them)
            rows = slice(int(ys.max() - 0.50 * self.tall[0] * up),
                         int(ys.max() - 0.42 * self.tall[0] * up))  # fmt: skip
            dark = (there & (r < 150) & (g < 140) & (b < 130))[rows]
            cols = np.nonzero(dark.sum(axis=0) > 0.5 * dark.shape[0])[0]
            mid = 0.0 if stands or not len(cols) else 0.5 * (cols.min() + cols.max()) - f["ax"]
            self.mid.append(mid / up)
            straw = there & (r > 200) & (g > 150) & (b > 90) & (b < 190) & (r - b > 50)
            band = there & (r > 150) & (g < 120) & (b < 120) & (r - g > 60)
            band = ndimage.binary_opening(band, iterations=up)
            lab, n_lab = ndimage.label(straw)
            by = np.unique(lab[ndimage.binary_dilation(band, iterations=4 * up)])
            by = by[by > 0]
            if len(by):  # (not the hand that holds it: the hat is the large shape of them)
                area = ndimage.sum(straw, lab, index=by)
                by = by[area >= 0.3 * area.max()]
            straw = np.isin(lab, by)
            ox, oy = st.anchor[0] - round(f["ax"]), st.anchor[1] - round(f["ay"])
            rgba = _pixels(st.poses[detail][i])
            h = rgba.shape[0]
            # his bare arms and hands in the plain brush: the fine one puts the lines between
            # his fingers back as dark marks, and a hand held out had a red-brown spot for a fist
            skin = there & (r > 200) & (g > 140) & (b > 90) & (r - b > 40) & ~straw
            # (not his face, his ear, his neck: the skin of his upper part that his hair touches)
            upper = skin.copy()
            upper[int(ys.min() + 0.24 * (ys.max() - ys.min())) :] = False
            hair = ndimage.binary_opening(there & (r < 160) & (g < 120) & (b < 110),
                                          iterations=3 * up)  # (its mass, not the drawn lines)
            hair = ndimage.binary_dilation(hair, iterations=6 * up)
            lab, n_lab = ndimage.label(upper)
            face = np.isin(lab, np.unique(lab[hair & upper]))
            face = ndimage.binary_dilation(face & upper, iterations=4 * up)
            skin &= ~face
            skin = ndimage.binary_closing(skin, iterations=2 * up)  # (over his fingers' lines)
            w = np.zeros(rgba.shape[:2], np.float32)
            w[oy : oy + f["h"], ox : ox + f["w"]] = ndimage.gaussian_filter(
                (ndimage.binary_dilation(skin & ~ndimage.binary_dilation(straw, iterations=3 * up),
                                         iterations=3 * up) & ~face).astype(np.float32),
                1.0 * up)  # fmt: skip
            rgba = (rgba * (1.0 - w[..., None]) + _pixels(plain.poses[detail][i]) * w[..., None])
            rgba = np.clip(_unmarked(rgba, w > 0.5) + 0.5, 0, 255).astype(np.uint8)
            for mask, to in ((straw, straw_to), (band, band_to)):
                if not mask.any():
                    continue
                own = np.median(cell[mask][:, :3], axis=0)
                w = np.zeros(rgba.shape[:2], np.float32)
                w[oy : oy + f["h"], ox : ox + f["w"]] = ndimage.gaussian_filter(
                    ndimage.binary_dilation(mask, iterations=2 * up).astype(np.float32),
                    1.3 * up)  # fmt: skip
                shift = np.asarray(to, np.float32) - own
                rgba[..., :3] = np.clip(rgba[..., :3] + w[..., None] * shift, 0, 255)
            top = oy + ys.min()
            legs = (top + 0.46 * (ys.max() - ys.min()), top + 0.955 * (ys.max() - ys.min()))
            rgba = toned(rgba, _own(rgba, (legs[0] + 20 * up, legs[1] - 20 * up)), trousers_to,
                         rows=legs)  # fmt: skip
            # the low sun's rim of light down the edge of each leg and shoe, as codex draws it
            # (a thin warm line): painted so small it is a row of orange specks, in other
            # places in every drawing (they twinkle as the drawings change): it takes the
            # colour of what is beside it
            warm = there & (r > 170) & (r - b > 60) & (g > 90)
            warm &= ~ndimage.binary_opening(warm, iterations=3 * up)  # (not the hat, a hand)
            warm[: int(legs[0] - oy)] = False
            rim = np.zeros(rgba.shape[:2], bool)
            rim[oy : oy + f["h"], ox : ox + f["w"]] = ndimage.binary_dilation(warm, iterations=up)
            if rim.any() and look == "field":  # (the other sheets were drawn without it)
                rgba = rgba.astype(np.float32)
                rest = (rgba[..., 3] > 128) & ~ndimage.binary_dilation(rim, iterations=up)
                wt = ndimage.gaussian_filter(rest.astype(np.float32), 2.0 * up)
                soft = ndimage.gaussian_filter(rim.astype(np.float32), 0.6 * up)
                soft = np.clip(2.0 * soft, 0.0, 1.0) * (wt > 0.02)
                for q in range(3):
                    near = ndimage.gaussian_filter(rgba[..., q] * rest, 2.0 * up)
                    rgba[..., q] += (near / np.maximum(wt, 1e-4) - rgba[..., q]) * soft
                rgba = np.clip(rgba + 0.5, 0, 255).astype(np.uint8)
            feet = (top + 0.945 * (ys.max() - ys.min()), h)
            rgba = toned(rgba, _own(rgba, (feet[0] + 6 * up, oy + f["h"] - 2 * up)), shoe_to,
                         rows=feet, reach=60.0)  # fmt: skip
            rgba = carded(rgba, (top + 0.2 * (ys.max() - ys.min()), legs[0]))
            if shirt_to is not None:
                rows = (top + 0.16 * (ys.max() - ys.min()), top + 0.44 * (ys.max() - ys.min()))
                body = rgba[int(rows[0]) : int(rows[1])]
                blue = body[(body[..., 3] > 200) & (body[..., 2] > body[..., 0] + 12.0)]
                if len(blue) > 50:
                    rgba = toned(rgba, np.median(blue[:, :3], axis=0), shirt_to, rows=rows,
                                 reach=40.0)  # fmt: skip
            if hair_to is not None:
                head = rgba[int(top) : int(top + 0.20 * (ys.max() - ys.min()))]
                dark = head[(head[..., 3] > 200) & (head[..., 0] < 150)]
                if len(dark) > 50:
                    rgba = toned(rgba, np.median(dark[:, :3], axis=0), hair_to,
                                 rows=(top - 2, top + 0.20 * (ys.max() - ys.min())), reach=70.0)
            self.imgs.append(dabs.rgba_image(rgba[..., :3], rgba[..., 3]).withDefaultMipmaps())

    def draw(self, c: skia.Canvas, x: float, y: float, k: float, i: int, tint,
             shadow: bool = True) -> None:  # fmt: skip
        """Drawing i, a px of the strip as codex drew it k canvas px, the middle of his hips
        over x, his feet at y (and, unless the drawings before it had none, his shadow)."""
        if shadow:
            dabs.shadow(c, x, y + 2 * k, 0.34 * k * self.stand, 0.34)
        c.save()
        c.translate(x - self.mid[i] * k, y)
        c.scale(k / self.up, k / self.up)
        c.drawImage(self.imgs[i], -self.anchor[0], -self.anchor[1], SMALL, _paint(tint))
        c.restore()


@cache
def whole(name: str, stands: bool = False, up: int = 2, look: str = "walk") -> Toned:
    return Toned(name, up=up, stands=stands, look=look)


@cache
def _arm_runner() -> runners.Runner:
    return runners.Runner(BODY, 12, SHOULDER, (105, 140, 215, 205), ARM, ARM, None, ARM_LONG, 0)


def _paint(tint) -> skia.Paint:
    p = skia.Paint(AntiAlias=True)
    if tuple(tint) != (1.0, 1.0, 1.0):
        col = skia.Color4f(tint[0], tint[1], tint[2], 1.0).toColor()
        p.setColorFilter(skia.ColorFilters.Blend(col, skia.BlendMode.kModulate))
    return p


def draw(c: skia.Canvas, pose: Pose, x: float, feet: float, h: float, tint,
         face: float = 1.0, detail: int = 3, breath: float = 0.0, head: int = 0,
         nod: float = 0.0) -> None:  # fmt: skip
    """Him in a pose, h canvas px tall as he stands, the place he set off from at (x, feet);
    face +1: he goes to the right.
    head: which of his heads (man_glance8's drawings); nod: how far it is bowed (degrees)."""
    fig = figure(detail)
    k = h / fig.stand
    dark = tuple(u * v for u, v in zip(tint, FAR))
    c.save()
    c.translate(x, 0.0)
    c.scale(-face, 1.0)  # (drawn facing left: forward is -x)
    hx, hy = -pose.hip[0] * h, feet - pose.hip[1] * h
    dabs.shadow(c, hx, feet + 2 * k, 0.34 * h, 0.34)
    if breath:
        c.translate(0.0, feet)
        c.scale(1.0, 1.0 + breath)
        c.translate(0.0, -feet)

    def trunk():
        c.save()
        c.translate(hx, hy)
        c.rotate(-pose.lean)

    def arm(near: bool, col) -> None:
        ka = k * ARM_LONG / ARM.long  # a px of the arm's drawing in canvas px
        turns = swing(pose.beats, pose.going, near)
        p = _paint(col)
        for n, (img, _joint, _parent) in enumerate(fig.arm):
            c.save()
            c.translate(fig.shoulder[0] * k - ka * fig.arm_at[0],
                        fig.shoulder[1] * k - ka * fig.arm_at[1])  # fmt: skip
            c.scale(ka / fig.arm_up, ka / fig.arm_up)
            c.translate(-fig.arm_anchor[0], -fig.arm_anchor[1])
            for j in range(n + 1):  # the upper arm about the shoulder, the forearm with it
                c.rotate(turns[j], *fig.arm[j][1])
            c.drawImage(img, 0, 0, SMALL, p)
            c.restore()

    def leg(lg, col) -> None:
        kl = k * fig.leg_k
        p = _paint(col)
        turns = (lg.thigh, lg.shin - lg.thigh, lg.foot - lg.shin)
        joints = (fig.j_hip, fig.j_knee, fig.j_ankle)
        for n in (2, 1, 0):  # the shoe, the shin over it, the thigh over the shin
            c.save()
            c.translate(hx, hy)
            c.scale(kl, kl)
            c.translate(-fig.j_hip[0], -fig.j_hip[1])
            for j in range(n + 1):
                c.rotate(turns[j], *joints[j])
            c.drawImage(fig.leg[n], 0, 0, SMALL, p)
            c.restore()

    trunk()
    arm(False, dark)  # the far arm, behind his body
    c.restore()
    leg(pose.far, dark)
    leg(pose.near, tint)
    trunk()
    c.scale(k, k)
    c.drawImage(fig.body, -fig.hip[0], -fig.hip[1], SMALL, _paint(tint))
    img, at = fig.heads[head]
    c.translate(*fig.neck)
    c.rotate(-nod)  # (drawn facing left: bowed is turned against the clock)
    c.scale(HEAD_K / 2, HEAD_K / 2)
    c.drawImage(img, -at[0], -at[1], SMALL, _paint(tint))
    c.restore()
    trunk()
    arm(True, tint)  # the near arm, over it
    c.restore()
    c.restore()


def ready() -> None:
    figure(3)
    runners.ready(_arm_runner())
