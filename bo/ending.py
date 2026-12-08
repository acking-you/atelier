"""Segment 6's end (303.08 to the end), in the film's own paint.

303.08  the last chorus: the boy, close, from his own height, on the path under the low sun
        (fd_close, a canvas painted like every canvas of the film; the camera still): his last
        step, and he stands, his back to us, out of breath. On the title words (304.04) he
        turns round, his head first (boy_turn: codex's drawings, laid by his hips), and looks at
        the man; on 305.86 his arm goes up and he waves with all of it (boy_farewell16:
        sixteen drawings, his body still and his whole arm going, his eyes on the man, a gentle
        smile and not a laugh): two slow, wide swings, and held out. The light grows behind him;
        into the hit inside the held
        words (308.08) the place is painted back over him, as over every one the man remembered
        (bo/memory.py: the picture's own strokes, he going under them a dab at a time), the light
        glowing where he stands; and out of it a flock of birds bursts (bird_fly: codex's wing
        beat, painted in dabs: bo/birds.py): a dozen come up past us, large, and are gone over
        our heads in under a second; the rest rise, wheel and go toward the sun.
309.75  on the bar, the man, near, from where the boy stood (fd_man: the same place seen the
        other way, the sun on his face; man_watch16): the flock goes over him, its shadows
        across him; his face follows it up, astonished; his breath is caught; on the bar 311.97
        his hand is on his chest and his eyes are full; he bows his head, lets the breath go,
        looks up again, and there is the beginning of a smile. The light on him grows.
314.19  a cut on the bar to the field (bo/field.py has the man from here).
325.31  on the outro's accent the camera draws back out of the picture (the one move, the
        opening's into the album reversed): it lies on the left page of the album on the desk of
        the opening, the sentence written in its sky; the right page is the next picture, whole,
        the two meeting at the fold: the city in the morning, where he lives now (fu_city). He
        walks out of the field (looking back at it once, over his shoulder, on his last steps
        there) and over the fold, his first step in the city on the bar 327.53, and on; the
        page he has left pales a little, as a photograph does.
329.75  on the bar a left hand comes for the album's cover where it lies open, carries it over
        (the opening's movement, mirrored: he is still walking on his page when the cover comes
        down over it: the story is not over) and on the bar 331.97 the album is shut: its name
        on it, the child's straw hat beside it on the desk, the hand lying on it while the last
        of the sound dies away. Black from 334.0.
"""

from __future__ import annotations

import json
import math
from functools import cache

import numpy as np
import skia
from PIL import Image
from scipy import ndimage

from mv.engine.prims import hash01

from . import birds, dabs, field, memory, opening
from .acting import K, drawing_at
from .paint import painted
from .scene import Take
from .stage import BAR, CUBIC, TALL, WIDE, Cam, H, W, canvas_image, ease, motif, seg
from .tableau import Scene, Tab

TAU = 2 * math.pi
T0 = field.T_CLOSE
TINT = field.TINT
SHADE = (0.52, 0.38, 0.33)  # the boy against the low sun: its shadow, warm, as the birds are
LIGHT = (1.0, 0.94, 0.80)  # the low sun's light, that the birds go into

# the boy, close: his feet on the path, as tall as the picture asks (fd_close, painting px)
CLOSE_CAM = Cam(1200.0, 779.5, 2400.0)
BOY_FEET = (836.0 * K, 847.0 * K)
BOY_TALL = 0.44 * 941.0 * K
SUN = (836.0 * K, 490.0 * K)
TURN_TALL = BOY_TALL * (441.0 / 424.0) * (415.0 / 437.0)  # boy_turn's boy as tall as he was drawn
WAVE_TALL = TURN_TALL * (437.0 / 441.0) * (393.0 / 392.0)  # boy_farewell16's as tall as boy_turn's
# he has just stopped (two drawings of boy_bye: his last step); then he stands, out of breath
STOPS = ((T0, 0), (T0 + 0.10, 1), (T0 + 0.30, 2))
# the turn (boy_turn): his head first; it rests a moment in profile, looking back; then all of
# him comes round, three frames a drawing; its last drawing is the wave's first
TURN = ((304.04, 1), (304.14, 2), (304.34, 3), (304.44, 4), (304.54, 5), (304.64, 6))
T_FACES = 304.74
# the wave (boy_farewell16: codex's sixteen drawings, his body still and his whole arm going,
# his face a gentle goodbye and not a laugh: the owner, 2026-12-07, on the wave and his eyes):
# the arm comes up on twos; two slow, wide swings out from the shoulder, each resting at its
# end, his hand never near his hair; and it is held out, at the top
T_WAVE = 305.86
WAVES = (
    (T_FACES, 0), *((T_WAVE + 0.0667 * n, n + 1) for n in range(7)),
    (306.33, 8), (306.47, 9), (306.57, 10), (306.80, 11), (306.90, 12),
    (307.10, 13), (307.20, 14), (307.43, 15),
)  # fmt: skip
BACKLIT = (307.2, 308.08)  # the light grows behind him
T_BIRDS = 308.08  # the hit inside the held words: he is a flock of birds
LIT = (307.70, 308.34)  # the place is painted back over him, in the light, stroke by stroke
BLOOM = (307.72, 308.20, 309.6)  # the glow where he stands
BIRDS, NEAR = 44, 12  # the flock; and those of it that come past us, large, as it bursts
# the man, from where the boy stood (fd_man: the same place seen the other way, the low sun
# behind us and on his face): on the bar after the hit, he watches them go over him
T_MAN = 309.749
# (near: from his thighs up, his face large enough to be read; the boy has his close view,
# and this is the man's, the one time we see his face in the field)
MAN_CAM = Cam(1200.0, 596.0, 2400.0)
MAN_FEET = (836.0 * K, 964.0 * K)  # (his feet are under the picture's edge)
MAN_TALL = 0.90 * 941.0 * K
# man_watch16: his face lifted after them, astonished; his head goes back as they pass over
# him and comes down as they go into the light behind us; his breath is caught; on the bar
# 311.97 his hand is on his chest and his eyes are full; he bows his head and shuts them; he
# lets the breath go, looks up again, and there is the beginning of a smile
WATCHES = (
    (T_MAN, 0), (310.05, 1), (310.25, 2), (310.45, 3), (310.85, 4), (311.10, 5), (311.40, 6),
    (311.75, 7), (311.972, 8), (312.35, 9), (312.65, 10), (313.15, 11), (313.45, 12),
    (313.70, 13), (313.90, 14), (314.05, 15),
)  # fmt: skip
OVER_HIM = 6  # the birds that pass over him
WARMS = (312.3, 314.9)  # the light on him grows: they have reached the sun (still, at the cut)

# the album: the field's picture on the left page, the next page on the right; they meet at the
# fold, as the two pages of a spread do, so that he walks from one straight into the other
FOLD = 13.0  # (the desk's px each stops short of the spine: a narrow margin of its own)
LEFT = (opening.SPINE - FOLD - opening.PLATE[2], opening.PLATE[1], opening.PLATE[2])
RIGHT = (opening.SPINE + FOLD, opening.PLATE[1],
         opening.PLATE[0] + opening.PLATE[2] - opening.SPINE - FOLD)  # fmt: skip
T_ALBUM = field.T_ALBUM
T_OUT = 330.3  # the camera has drawn back to the whole desk
T_CITY = 327.53  # the bar: his foot comes down in the city
# the album is shut (the owner, 2026-12-07): on the bar 329.75 his left hand comes for the
# cover, and on the next, 331.97, it is shut, its name on it, the child's straw hat beside it
# on the desk; the hand lies on it while the last of the sound dies away
T_SHUTS = 331.972 - (opening.T_FLAT - opening.T_REACH)
COMES = (520.0, 1420.0)  # where the hand comes in from, under the frame (the desk's px)
# where it comes to lie: on the shut album's cloth, under the label and clear of it, as in the
# approved ending (measured on seg6p: its fingertips were here)
LIES = (1469.0, 831.0)
T_PALES, PALES = (T_CITY + 0.3, T_CITY + 2.3), 0.5  # the page he has left pales
FADE = (334.0, 336.3)
SV, SD = W / field.VIEW, opening.PLATE[2] / W  # canvas px to the screen, the screen to the desk
CITY_SUN = (1157.0 * WIDE / 1672.0, 418.0 * WIDE / 1672.0)  # fu_city's sun on its canvas


def _smoother(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def _mix(a: tuple, b: tuple, u: float) -> tuple:
    return tuple(p + (q - p) * u for p, q in zip(a, b))


def _pixels(img: skia.Image) -> np.ndarray:
    return np.asarray(
        img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
    ).copy()


# ---- the boy, close -----------------------------------------------------------------------------
@cache
def _mids(name: str) -> tuple:
    """Where the middle of his shorts is in each drawing of a strip, from the drawing's mark
    (its px): codex lets him drift as he turns; laid by it he turns where he stands."""
    meta = json.loads((dabs.STRIPS / f"{name}.json").read_text())
    sheet = np.asarray(Image.open(dabs.STRIPS / f"{name}.png").convert("RGBA"), np.float32)
    out = []
    for f in meta["frames"]:
        cell = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
        r, g, b, a = (cell[..., q] for q in range(4))
        navy = (a > 128) & (r < 95) & (g < 95) & (b < 135) & (b > r + 8)
        navy[: int(0.45 * f["h"])] = False
        cols = np.nonzero(navy.sum(axis=0) > 6)[0]
        out.append(0.5 * (cols.min() + cols.max()) - f["ax"] if len(cols) else 0.0)
    return tuple(out)


def _hand(rest: np.ndarray, f: dict, up: int) -> np.ndarray | None:
    """Where his raised hand is in a drawing (a mask at the painted size; None when no arm is
    up): of the skin that is not his face, the largest piece is the arm, and its end furthest
    from his chest is the hand."""
    lab, n = ndimage.label(rest)
    size = ndimage.sum(rest, lab, index=np.arange(1, n + 1)) if n else np.zeros(1)
    if size.max() < 300:
        return None
    arm = lab == 1 + int(np.argmax(size))
    ys, xs = np.nonzero(arm)
    far = np.hypot(xs - f["ax"], ys - 0.30 * f["h"])
    tip = np.hypot(xs - xs[far.argmax()], ys - ys[far.argmax()]) < 0.13 * f["h"]
    cx, cy = xs[tip].mean(), ys[tip].mean()
    yy, xx = np.mgrid[: arm.shape[0], : arm.shape[1]]
    hand = ndimage.binary_fill_holes(ndimage.binary_dilation(arm, iterations=9))
    hand &= np.hypot(xx - cx, yy - cy) < 0.16 * f["h"]
    return np.asarray(Image.fromarray(hand.astype(np.uint8) * 255).resize(
        (f["w"] * up, f["h"] * up), Image.BILINEAR), np.float32) / 255  # fmt: skip


def _one_skin(out: np.ndarray, hand: np.ndarray, face: np.ndarray, ox: int, oy: int) -> None:
    """His hand in one skin (out: a painted drawing, changed in place). Codex draws a yellow rim
    of light on his finger tips, creases in his palm and lines between his fingers; painted at
    this size they were yellow nails and dark spots on a waving hand. Whatever in the hand is
    not of its skin takes the skin's colour from round it; his fingers stay apart by their
    shapes. (His hand is never before his hair or his face in these drawings.)"""
    m = np.zeros(out.shape[:2], np.float32)
    m[oy : oy + hand.shape[0], ox : ox + hand.shape[1]] = hand[: m.shape[0] - oy, : m.shape[1] - ox]
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    inside = (m > 0.5) & (out[..., 3] > 0) & (face < 0.05)
    lum = 0.30 * r + 0.59 * g + 0.11 * b
    good = inside & (r - g > 52) & (r > 225)
    if good.sum() < 50:
        return
    tone = float(np.median(lum[good]))
    good &= lum > 0.95 * tone
    bad = inside & ~good  # (the lines between his fingers too: painted, they were dark specks)
    wt = ndimage.gaussian_filter(good.astype(np.float32), 7.0)
    soft = np.clip(ndimage.gaussian_filter(bad.astype(np.float32), 1.2) * 1.6, 0.0, 1.0)
    soft *= inside
    for q in range(3):
        near = ndimage.gaussian_filter(out[..., q] * good, 7.0) / np.maximum(wt, 1e-4)
        near = np.where(wt > 1e-3, near, np.median(out[..., q][good]))
        out[..., q] += (near - out[..., q]) * soft


class Close:
    """A strip of the boy for the close view, painted large (enlarged twice before it is
    painted): his face finished with the fine brush, his hands not (the lines between fingers,
    put back as dark marks, read as dirt at this size: the owner's eye would take them for a
    fault of the hand); each drawing laid by the middle of his hips."""

    def __init__(self, name: str, up: int = 2, stands: bool = False):
        """stands: the man's strip: his feet do not move through it (it is laid by its own
        marks), and his hands are left as the plain brush has them (a hand laid on his chest
        is not an open hand against the sky, to be made one skin)."""
        fine, plain = dabs.soft_strip(name, up, True), dabs.soft_strip(name, up, False)
        meta = json.loads((dabs.STRIPS / f"{name}.json").read_text())
        sheet = np.asarray(Image.open(dabs.STRIPS / f"{name}.png").convert("RGBA"), np.float32)
        self.stand, self.anchor, self.n, self.up = fine.stand, fine.anchor, fine.n, up
        self.mid = (0.0,) * fine.n if stands else _mids(name)
        self.imgs = []
        for i, f in enumerate(meta["frames"]):
            cell = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
            r, g, b, a = (cell[..., q] for q in range(4))
            skin = (a > 128) & (r > 200) & (g > 150) & (b > 100) & (r - b > 40)
            arms = skin.copy()
            arms[int(0.58 * f["h"]) :] = False
            skin[int(0.40 * f["h"]) :] = False
            lab, n = ndimage.label(skin)
            face = np.zeros(skin.shape, np.float32)
            if n:  # his face: the largest skin at the height of his head (a hand up there is
                # smaller; a hand on his chest, with its arm, may be larger, but is lower)
                ids = np.arange(1, n + 1)
                size = ndimage.sum(skin, lab, index=ids)
                high = np.array([cy for cy, _cx in ndimage.center_of_mass(skin, lab, ids)])
                size = np.where(high < 0.22 * f["h"], size, 0.0) if (high < 0.22 * f["h"]).any() \
                    else size
                piece = lab == 1 + int(np.argmax(size))
                if stands:  # (his glasses cut his face in pieces: all of them, and his neck)
                    piece = np.isin(lab, ids[high < 0.22 * f["h"]])
                    piece = ndimage.binary_closing(piece, iterations=8)
                face = ndimage.binary_dilation(piece, iterations=5)
                face = ndimage.binary_fill_holes(face).astype(np.float32)
            hand = _hand(arms & (face < 0.5), f, up)
            face = np.asarray(Image.fromarray((face * 255).astype(np.uint8)).resize(
                (f["w"] * up, f["h"] * up), Image.BILINEAR), np.float32) / 255  # fmt: skip
            ox = fine.anchor[0] - round(f["ax"] * up)
            oy = fine.anchor[1] - round(f["ay"] * up)
            a_, b_ = _pixels(fine.poses[3][i]).astype(np.float32), _pixels(plain.poses[3][i])
            w = np.zeros(a_.shape[:2], np.float32)
            w[oy : oy + face.shape[0], ox : ox + face.shape[1]] = face[
                : w.shape[0] - oy, : w.shape[1] - ox
            ]
            out = b_.astype(np.float32) * (1.0 - w[..., None]) + a_ * w[..., None]
            if hand is not None and not stands:
                _one_skin(out, hand, w, ox, oy)
            self.imgs.append(dabs.rgba_image(out[..., :3].astype(np.uint8),
                                             out[..., 3].astype(np.uint8)))  # fmt: skip

    def draw(self, c: skia.Canvas, x: float, y: float, h: float, i: int, tint) -> None:
        """Drawing i, h canvas px tall as he stands, the middle of his hips over x, his feet at
        y (and the shadow he stands on)."""
        k = h / self.stand
        dabs.shadow(c, x, y + 2 * k, 0.42 * h, 0.26)
        p = skia.Paint(AntiAlias=True)
        if tuple(tint) != (1.0, 1.0, 1.0):
            col = skia.Color4f(tint[0], tint[1], tint[2], 1.0).toColor()
            p.setColorFilter(skia.ColorFilters.Blend(col, skia.BlendMode.kModulate))
        c.save()
        c.translate(x - self.mid[i] * self.up * k, y)
        c.scale(k, k)
        c.drawImage(self.imgs[i], -self.anchor[0], -self.anchor[1], CUBIC, p)
        c.restore()


@cache
def close(name: str, up: int = 2, stands: bool = False) -> Close:
    return Close(name, up, stands)


def _behind(c, t: float) -> None:
    """The low sun's light behind him (canvas px, drawn before him): there from the cut, and
    growing as he waves, until he is its shadow; then on, as the birds go into it."""
    g = 0.18 + 0.42 * ease(seg(t, *BACKLIT)) + 0.14 * ease(seg(t, T_BIRDS, T_BIRDS + 0.5))
    warm = skia.Color4f(1.0, 0.93, 0.78, 0.75 * g).toColor()
    gone = skia.Color4f(1.0, 0.9, 0.74, 0.0).toColor()
    shader = skia.GradientShader.MakeRadial(skia.Point(*SUN), 380.0 + 900.0 * g, [warm, gone])
    c.drawPaint(skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kScreen))


def _him(c, t: float) -> None:
    """The boy at t (canvas px): stopping, standing, turning, looking, waving."""
    x, y = BOY_FEET
    tint = _mix(TINT, SHADE, 0.7 * ease(seg(t, BACKLIT[0], T_BIRDS)))
    # out of breath when we come to him; then he breathes slowly
    quick = 1.0 - ease(seg(t, T0 + 0.3, T0 + 1.8))
    deep = 0.010 * quick * math.sin(TAU * 1.5 * (t - T0)) + 0.004 * math.sin(TAU * 0.5 * t + 1.3)
    c.save()
    c.translate(x, y)
    c.scale(1.0, 1.0 + deep)
    c.translate(-x, -y)
    if t >= T_FACES:
        close("boy_farewell16").draw(c, x, y, WAVE_TALL, drawing_at(t, WAVES), tint)
    elif t >= TURN[0][0]:
        close("boy_turn").draw(c, x, y, TURN_TALL, drawing_at(t, TURN), tint)
    else:
        close("boy_bye").draw(c, x, y, BOY_TALL, drawing_at(t, STOPS), tint)
    c.restore()


@cache
def _where() -> tuple:
    """The box and the shape (canvas px) of the boy as he stands at the last, his arm out."""
    x, y = BOY_FEET
    x0, y0 = int(x - 0.8 * BOY_TALL), int(y - 1.15 * BOY_TALL)
    w, h = int(1.6 * BOY_TALL), int(1.15 * BOY_TALL + 40)
    px = memory.layer(lambda c: _him(c, LIT[0]), x0, y0, w, h)
    return (x0, y0), px[..., 3] > 0.5


def _boy(c, t: float, shot) -> None:
    """Him; and from LIT the place painted back over him: as every one the man remembered went
    (bo/memory.py), the picture's own strokes are laid over him, in the colours it has there,
    the low sun's and the far hills', and he goes under them, a dab at a time. (He had turned to
    one flat shape of light: the blank of a page in small.)"""
    memory.painted_over(c, t, _him, _where, shot.states()[0], LIT, "boy_lit", seed=9)


def _bloom(c, t: float) -> None:
    """As the place takes him the light glows where he stands, over him and over its strokes,
    and settles: he goes into it."""
    if not BLOOM[0] <= t < BLOOM[2]:
        return
    if t < BLOOM[1]:
        f = _smoother(seg(t, BLOOM[0], BLOOM[1]))
    else:
        f = 1.0 - _smoother(seg(t, BLOOM[1], BLOOM[2]))
    hot = skia.Color4f(1.0, 0.95, 0.80, 0.85 * f).toColor()
    warm = skia.Color4f(1.0, 0.94, 0.80, 0.45 * f).toColor()
    clear = skia.Color4f(1.0, 0.94, 0.80, 0.0).toColor()
    at = skia.Point(BOY_FEET[0], BOY_FEET[1] - 0.55 * BOY_TALL)
    shader = skia.GradientShader.MakeRadial(at, BOY_TALL * (0.7 + 0.45 * f), [hot, warm, clear],
                                            [0.0, 0.5, 1.0])  # fmt: skip
    c.drawPaint(skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kScreen))


# ---- the birds ----------------------------------------------------------------------------------
def _path(j: int, t: float) -> tuple | None:
    """Bird j at t: where it is, how far along its way (0..1), how wide its wings (canvas px)
    and when it lifted. The flock bursts from him in three waves, on the hit and the two half
    beats after it. Most of it goes out and up in a curve and round into the sun, smaller and
    smaller (more to one side than the other: two flocks alike either side of the sun looked
    arranged). The first NEAR of them come toward us instead: up and outward past the edges of
    the picture, larger and larger, gone over our heads in under a second (the owner,
    2026-12-08: the height of the film should strike harder)."""
    v = [float(hash01(j, 700 + q)) for q in range(12)]
    group = j % 3
    bx, by = BOY_FEET
    side = 1.0 if j % 4 == 1 else -1.0
    p0 = (bx + (v[2] - 0.5) * 0.36 * BOY_TALL, by - (0.15 + 0.78 * v[3]) * BOY_TALL)
    if j < NEAR:
        t0 = T_BIRDS - 0.03 + 0.07 * (j % 4) + 0.08 * v[0]
        dur = 0.55 + 0.35 * v[1]
        u = (t - t0) / dur
        if not 0.0 < u < 1.0:
            return None
        way = (j + 0.5) / NEAR  # (spread over the upper half round him, none straight up)
        a = math.pi * (0.10 + 0.80 * way) + (v[4] - 0.5) * 0.2
        far = 1500.0 + 500.0 * v[5]
        p2 = (bx + math.cos(a) * far * 1.25, by - 0.5 * BOY_TALL - math.sin(a) * far * 0.8)
        p1 = (p0[0] + (p2[0] - p0[0]) * 0.25, p0[1] - BOY_TALL * (0.9 + 0.8 * v[6]))
        s = u**1.35  # it is away at once, and gathers way as it comes
        x = (1 - s) ** 2 * p0[0] + 2 * s * (1 - s) * p1[0] + s * s * p2[0]
        y = (1 - s) ** 2 * p0[1] + 2 * s * (1 - s) * p1[1] + s * s * p2[1]
        wide = (70.0 + 30.0 * v[8]) * (1.0 + 7.0 * s) * (0.5 + 0.5 * ease(seg(u, 0.0, 0.15)))
        return x, y, 0.0, wide, t0
    t0 = T_BIRDS + 0.02 + 0.278 * group + 0.22 * v[0]
    dur = 3.0 + 1.0 * v[1] + 0.25 * group
    u = (t - t0) / dur
    if not 0.0 < u < 1.0:
        return None
    p1 = (bx + side * (220.0 + (560.0 if side < 0 else 380.0) * v[4]),
          by - BOY_TALL * (0.75 + 1.05 * v[5]))  # fmt: skip
    p2 = (SUN[0] + (v[6] - 0.5) * 40.0, SUN[1] + (v[7] - 0.5) * 20.0)
    s = 1.0 - (1.0 - u) ** 1.5
    x = (1 - s) ** 2 * p0[0] + 2 * s * (1 - s) * p1[0] + s * s * p2[0]
    y = (1 - s) ** 2 * p0[1] + 2 * s * (1 - s) * p1[1] + s * s * p2[1]
    big = 104.0 if j < NEAR + 6 else 62.0  # some nearer and larger
    wide = big * (0.8 + 0.4 * v[8]) * (1.0 - 0.84 * s) * (0.5 + 0.5 * ease(seg(u, 0.0, 0.08)))
    return x, y, s, wide, t0


def _birds(c, t: float) -> None:
    """Out of the light where he stood, a flock: of the colour of his shadow, and of the sun's
    light at the last; each gone into the light before it is a speck."""
    if not T_BIRDS <= t < T_MAN:
        return
    order = sorted(range(BIRDS), key=lambda j: j < NEAR)  # the near ones over the far
    for j in order:
        here = _path(j, t)
        if here is None:
            continue
        x, y, s, wide, t0 = here
        ahead = _path(j, t + 0.02) or here
        vx, vy = ahead[0] - x, ahead[1] - y
        if abs(vx) + abs(vy) < 1e-6:
            vx, vy = 0.0, -1.0
        v = [float(hash01(j, 760 + q)) for q in range(4)]
        rate = (2.3 + 0.6 * v[0]) * (1.0 - 0.25 * s)
        beats = rate * (t - T_BIRDS) + v[1]
        # now and then it sails; and far off, small, it only sails (small wings that beat twinkle)
        glide = ((beats + 3.0 * v[2]) % 4.2 > 3.3 and s > 0.25) or s > 0.62 + 0.1 * v[3]
        i = birds.SAILS if glide else birds.beat(beats)
        rgb = _mix(birds.SHADE, LIGHT, ease(seg(s, 0.72, 0.99)))
        a = (1.0 - ease(seg(s, 0.95, 1.0))) * ease(seg(t, t0, t0 + 0.17))
        if j < NEAR:  # (past us: one stroke of its wings and it is gone; wings that beat
            # and beat across the whole picture would flash)
            i = birds.beat(min(0.99, 0.1 + 1.1 * (t - t0)))
            a = ease(seg(t, t0, t0 + 0.08))
        if wide > 5.0 and a > 0.02:
            birds.fly(c, x, y, vx, vy, wide, i, rgb, a, j)


def _close_over(c, t, shot):
    _behind(c, t)
    _boy(c, t, shot)
    _bloom(c, t)
    _birds(c, t)


def _close_cam(t, shot, w, h):
    return CLOSE_CAM


def _close_ready() -> None:
    close("boy_bye"), close("boy_turn"), close("boy_farewell16")
    _where()
    birds.held()


CLOSE = Tab(T0, "close", ("fd_close",), cam=_close_cam, over=_close_over, strokes=True,
            also=_close_ready, breath=0.0)  # fmt: skip
CLOSE.drawn = tuple(sorted({t for t, _ in (*STOPS[1:], *TURN, *WAVES)}))


# ---- the man watches them go ---------------------------------------------------------------------
def _over_him(c, t: float) -> None:
    """The flock goes over him (canvas px): it comes up past us from under the picture, large,
    over his head, smaller, and away out of the top toward the light behind us; and under each
    bird its shadow crosses the path and him. Each is painted once and only moved."""
    for j in range(OVER_HIM):
        v = [float(hash01(j, 820 + q)) for q in range(8)]
        t0 = T_MAN - 0.30 + 0.13 * j + 0.08 * v[0]
        dur = 0.75 + 0.3 * v[1]
        u = (t - t0) / dur
        if not 0.0 < u < 1.0:
            continue
        side = -1.0 if j % 2 else 1.0
        p0 = (MAN_FEET[0] + side * (420.0 + 700.0 * v[2]), MAN_CAM.cy + 700.0)
        p1 = (MAN_FEET[0] + side * (380.0 + 420.0 * v[3]), MAN_CAM.cy - 260.0 - 200.0 * v[4])
        p2 = (MAN_FEET[0] - side * (100.0 + 600.0 * v[5]), MAN_CAM.cy - 760.0)

        def at(q: float) -> tuple:
            return ((1 - q) ** 2 * p0[0] + 2 * q * (1 - q) * p1[0] + q * q * p2[0],
                    (1 - q) ** 2 * p0[1] + 2 * q * (1 - q) * p1[1] + q * q * p2[1])  # fmt: skip

        (x, y), (x2, y2) = at(u), at(min(1.0, u + 0.01))
        wide = (300.0 + 110.0 * v[6]) * (1.0 - 0.62 * u)
        # its shadow, on the ground and on him: soft, quick, under it
        shade = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.30, 0.22, 0.42, 0.20),
                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26.0))
        sx = MAN_FEET[0] + (x - MAN_FEET[0]) * 0.45
        sy = MAN_CAM.cy + 560.0 - 900.0 * u
        c.drawOval(skia.Rect.MakeXYWH(sx - 0.5 * wide, sy - 0.16 * wide, wide, 0.32 * wide),
                   shade)  # fmt: skip
        rgb = tuple(0.82 * q for q in birds.SHADE)  # (near and against the sky: dark)
        birds.fly(c, x, y, x2 - x, y2 - y, wide, birds.beat(min(0.99, 0.05 + 1.2 * u)), rgb,
                  ease(seg(u, 0.0, 0.08)) * (1.0 - ease(seg(u, 0.85, 1.0))), 60 + j)  # fmt: skip


def _man_over(c, t, shot):
    x, y = MAN_FEET
    held = 0.004 * math.sin(TAU * 0.4 * t + 0.7)  # he breathes; it catches at 311.4
    held += 0.010 * ease(seg(t, 311.3, 311.8)) * (1.0 - ease(seg(t, 312.6, 313.2)))
    c.save()
    c.translate(x, y)
    c.scale(1.0, 1.0 + held)
    c.translate(-x, -y)
    close("man_watch16", 3, True).draw(c, x, y, MAN_TALL, drawing_at(t, WATCHES), TINT)
    c.restore()
    _over_him(c, t)


def _man_lit(F, t, shot) -> None:
    """The light on him grows as they reach the sun behind us (frame px): warm, from the
    front, and the picture stays to be read under it."""
    g = _smoother(seg(t, *WARMS))
    if g <= 0.0:
        return
    at = (W / 2 + (MAN_FEET[0] - MAN_CAM.cx) * W / MAN_CAM.wide,
          H / 2 + (MAN_FEET[1] - 0.85 * MAN_TALL - MAN_CAM.cy) * W / MAN_CAM.wide)  # fmt: skip
    warm = skia.Color4f(1.0, 0.93, 0.78, 0.42 * g).toColor()
    clear = skia.Color4f(1.0, 0.92, 0.78, 0.08 * g).toColor()
    shader = skia.GradientShader.MakeRadial(skia.Point(*at), 1100.0, [warm, clear])
    F.c.drawPaint(skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kScreen))


def _man_cam(t, shot, w, h):
    return MAN_CAM


def _man_ready() -> None:
    close("man_watch16", 3, True)
    birds.held()


MAN = Tab(T_MAN, "watches", ("fd_man",), cam=_man_cam, over=_man_over, lit=_man_lit,
          strokes=True, also=_man_ready, breath=0.0)  # fmt: skip
MAN.drawn = tuple(t for t, _ in WATCHES[1:])


# ---- the field again: the man alone (bo/field.py) -----------------------------------------------
def _alone(t: float, scale: float = 1.0) -> Take:
    return field.FIELD.take(t, scale)


ALONE = Scene(field.T_AFTER, "alone", _alone, prep=field.FIELD.ready)
ALONE.drawn = field.AFTER_DRAWN


# ---- the album ----------------------------------------------------------------------------------
@cache
def _next():
    """The next picture, whole: the city in the morning (fu_city), where he lives now and goes
    on (the owner, 2026-12-07: the new page is a city, for who he has become; and no page of
    the end is a blank one)."""
    return painted("city_page", motif("fu_city"), strokes=True, seed=5, wide=WIDE,
                   keep_stages=True, sweep=(1.0, 0.12))  # fmt: skip


@cache
def _next_image() -> skia.Image:
    return canvas_image(_next()).withDefaultMipmaps()


def back(t: float) -> float:
    """How far the camera has drawn back (0 in the picture, 1 the whole desk): slowly at first
    (the sentence is still to be read), and long in coming to rest."""
    return _smoother(seg(t, T_ALBUM, T_OUT))


def _spread(c, t: float, scale: float) -> None:
    """The open album on the desk (the desk's canvas px): the field with its sentence on the
    left page, the city on the right, and him walking out of the one into the other."""
    e = back(t)
    left, top, wide = LEFT
    page = field.FIELD.take(t, scale).image()
    bar = round(BAR * scale)
    shown = page.makeSubset(skia.IRect.MakeLTRB(0, bar, page.width(), page.height() - bar))
    _, opened = (canvas_image(p) for p in opening.desk())
    smooth = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    tall = wide * opening.BAND
    c.drawImage(opened, 0, 0, CUBIC)
    for x0, wd in ((LEFT[0], LEFT[2]), (RIGHT[0], RIGHT[2])):
        c.drawRect(skia.Rect.MakeXYWH(x0, top, wd, tall).makeOffset(3.0, 4.0), skia.Paint(
            Color4f=skia.Color4f(0.2, 0.14, 0.1, 0.34 * min(1.0, 4 * e)),
            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4.0)))  # fmt: skip
    # the page he has left: once he is in the city its colours go a little, toward the paper's,
    # as a photograph's do: it is a picture in an album now, to be looked at and not gone back to
    kept = skia.Paint()
    pale = PALES * ease(seg(t, *T_PALES))
    if pale > 0:
        grey, lift = 0.55 * pale, 0.10 * pale
        rows = []
        for i, paper in enumerate((0.98, 0.93, 0.84)):
            rows += [(1.0 - lift) * (grey * w + (1.0 - grey) * (i == j))
                     for j, w in enumerate((0.30, 0.59, 0.11))]  # fmt: skip
            rows += [0.0, lift * paper]
        kept.setColorFilter(skia.ColorFilters.Matrix([*rows, 0.0, 0.0, 0.0, 1.0, 0.0]))
    c.drawImageRect(shown.withDefaultMipmaps(), skia.Rect.MakeXYWH(left, top, wide, tall),
                    smooth, kept)  # fmt: skip
    # the next page: the city, whole from the first moment it is seen, its pavement where
    # his feet are (he is a little taller on it than its own scale has him, so that its
    # towers are on the page); its morning warms as he steps into it
    rs = SV * SD * field.MAN_H / (215.0 * K)
    feet = top + ((field.RIDGE * K - field.CAM.cy) * SV + H / 2 - BAR) * SD
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(RIGHT[0], top, RIGHT[2], tall))
    c.translate(RIGHT[0] - 170.0 * rs, feet - 0.88 * 1350.0 * rs)
    c.scale(rs, rs)
    c.drawImage(_next_image(), 0, 0, smooth)
    warm = 0.30 * ease(seg(t, T_CITY - 0.5, T_CITY + 1.8))
    if warm > 0:
        cols = [skia.Color4f(1.0, 0.90, 0.70, warm).toColor(),
                skia.Color4f(1.0, 0.88, 0.70, 0.0).toColor()]  # fmt: skip
        c.drawPaint(skia.Paint(BlendMode=skia.BlendMode.kScreen,
                               Shader=skia.GradientShader.MakeRadial(
                                   skia.Point(*CITY_SUN), 1500.0, cols)))  # fmt: skip
    c.restore()
    for x0, wd in ((LEFT[0], LEFT[2]), (RIGHT[0], RIGHT[2])):  # held by their paper corners
        opening.mounted(c, skia.Rect.MakeXYWH(x0, top, wd, tall), ease(seg(e, 0.04, 0.30)))
    # the fold between the two pictures: a soft shadow, the paper going down into the spine
    fold = skia.Rect.MakeXYWH(opening.SPINE - FOLD - 5.0, top, 2 * FOLD + 10.0, tall)
    dark = skia.Color4f(0.22, 0.15, 0.12, 0.30).toColor()
    none = skia.Color4f(0.22, 0.15, 0.12, 0.0).toColor()
    c.drawRect(fold, skia.Paint(Shader=skia.GradientShader.MakeLinear(
        [skia.Point(fold.left(), 0), skia.Point(fold.right(), 0)], [none, dark, none])))
    # he walks out of the picture, over the fold, into the next
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(LEFT[0], top - 40.0, RIGHT[0] + RIGHT[2], top + tall))
    c.translate(left + W / 2 * SD, top + (H / 2 - BAR) * SD)
    c.scale(SV * SD, SV * SD)
    c.translate(-field.CAM.cx, -field.CAM.cy)
    field.walker_at(c, t)
    c.restore()


def _cover_at(t: float) -> float:
    """The angle the album's cover stands at as it is shut (pi: lying open on the left; 0:
    shut): the opening's own movement, the other way round and by the other hand."""
    return math.pi - opening._cover_at(opening.T_REACH + t - T_SHUTS)


def _left_hand(t: float) -> tuple:
    """His left hand as it shuts the album (where its fingertips are in the desk's px, which of
    the hand's drawings, how near the eye): it comes in from below, takes the cover's edge where
    it lies on the left, carries it up and over, lets it go, and comes to lie on the shut album."""
    to = opening.T_REACH + t - T_SHUTS  # (the opening's clock: the same movement, mirrored)
    mirror = 2 * opening.SPINE
    if to < opening.T_LIFT:
        e = ease(seg(to, opening.T_REACH, opening.T_LIFT - 0.06))
        gx, gy, _, _ = opening._hand_at(opening.T_LIFT)
        near = 1.0 + 0.05 * math.sin(math.pi * e)
        return (COMES[0] + (mirror - gx - COMES[0]) * e, COMES[1] + (gy - COMES[1]) * e,
                min(6, 1 + int(e * 6)), near)  # fmt: skip
    if to < opening.T_GO:
        x, y, which, near = opening._hand_at(to)
        return mirror - x, y, which, near
    gx, gy, _, s = opening._hand_at(opening.T_GO)
    u = seg(to, opening.T_GO, opening.T_REST)
    e = ease(u)
    # (it draws back toward him as soon as it lets go, so that when the cover has come down it
    # is already below the label, and then settles: it never lies over what is printed there)
    down = 0.85 * ease(seg(u, 0.0, 0.26)) + 0.15 * e
    return (mirror - gx + (LIES[0] - mirror + gx) * e, gy + (LIES[1] - gy) * down,
            min(15, 10 + int(e * 6)), s + (1.0 - s) * e)  # fmt: skip


def _album(t: float, scale: float = 1.0) -> Take:
    e = back(t)
    left, top, wide = LEFT
    full = 2250.0
    k_w = wide * (full / wide) ** e
    k = (k_w - wide) / (full - wide)
    px, py = left + wide / 2, top + wide * opening.BAND / 2
    cx, cy = px + (1125.0 - px) * k, py + (700.0 - py) * k
    s = W / k_w
    th = _cover_at(t) if t >= T_SHUTS else math.pi
    T = Take(t, scale)
    with T.draw(skia.Matrix().setAll(s, 0, W / 2 - s * cx, 0, s, H / 2 - s * cy, 0, 0, 1)) as c:
        if th >= math.pi:
            _spread(c, t, scale)
        else:
            # the cover is up: under it the desk; beside it the right page, where he walks on
            # until the cover comes down over him; on its inside the field goes over with it
            shut = canvas_image(opening.desk()[0])
            surface = skia.Surface(WIDE, TALL)
            _spread(surface.getCanvas(), t, scale)
            inside = surface.makeImageSnapshot()
            c.drawImage(shut, 0, 0, CUBIC)
            c.save()
            c.clipRect(opening._leaf(False).makeOutset(3.0, 3.0))
            c.drawImage(inside, 0, 0, CUBIC)
            c.restore()
            land = seg(th, 0.8 * math.pi, math.pi)  # (where it lay, its shadow lets go)
            if land > 0:
                c.saveLayerAlpha(opening._leaf(True).makeOutset(30.0, 30.0), int(255 * land))
                c.drawImage(inside, 0, 0, CUBIC)
                c.restore()
            if th > 0:
                opening._cover_shadow(c, th)
            opening._cover(c, th, shut, inside)
        if k > 0.02:
            opening.arm().draw(c, *opening._hand_at(opening.T_REST + 1.0))
        if t >= T_SHUTS:
            x, y, which, near = _left_hand(t)
            c.save()  # (the right hand's drawings, turned over)
            c.translate(2 * opening.SPINE, 0.0)
            c.scale(-1.0, 1.0)
            opening.arm().draw(c, 2 * opening.SPINE - x, y, which, near, turned=True)
            c.restore()
    black = 1.0 - (1.0 - seg(t, *FADE)) ** 2  # (it begins at once: no frame of it stands)
    if black > 0:
        with T.draw() as c:
            c.drawPaint(skia.Paint(Color4f=skia.Color4f(0, 0, 0, black)))
    return T


def _album_ready() -> None:
    field.FIELD.ready()
    opening.desk(), opening.arm(), _next_image()


ALBUM = Scene(T_ALBUM, "album", _album, prep=_album_ready)

SHOTS = [CLOSE, MAN, ALONE, ALBUM]
