"""The opening, 0 to 24.73 s: a desk in the morning and an album that a hand opens; the dawn
painted on its first page, into which the camera goes; the ridge run; the path into the fields
(LRC 14)."""

from __future__ import annotations

import json
import math
from functools import cache

import cv2
import numpy as np
import skia

from mv.engine import prims

from . import dabs
from .paint import Painting, chain, painted
from .scene import Take
from .stage import (
    BAR,
    ROOT,
    TALL,
    WIDE,
    Cam,
    Frame,
    H,
    Shot,
    W,
    canvas_image,
    clamp,
    ease,
    glow,
    image,
    lerp,
    motif,
    seg,
    stack,
    wider,
)
from .tableau import Scene

CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())
META = ROOT / "reference" / "buchongfeng" / "meta.json"
FAMILIES = ("Songti SC", "STSong", "Kaiti SC")


# ---- the canvases ---------------------------------------------------------------------------
@cache
def dawn() -> Painting:
    """A tall canvas: the sky before sunrise above the paddies with the path into them. The sky
    study is brought to the field's sky and the two are joined along an uneven seam."""
    out = stack(motif("road_dawn_a"), motif("anchor_field"))
    return painted(
        "dawn", out, strokes=True, seed=2, wide=WIDE, keep_stages=True, sweep=(0.12, 1.0)
    )


RIDGE_LEFT = 0.35  # how much of the motif is added on the left
RIDGE_WIDE = round(WIDE * 1.65)


@cache
def ridge() -> Painting:
    return painted(
        "ridge",
        wider(motif("vil_ridge_mid"), RIDGE_LEFT, 0.30),
        strokes=True,
        seed=1,
        wide=RIDGE_WIDE,
        dab=1.0,
        sweep=(1.0, 0.25),
    )


# ---- the title -----------------------------------------------------------------------------
@cache
def _meta() -> dict:
    return json.loads(META.read_text())


RIDGE_Y = 962.0  # the footpath on the ridge, canvas px
X0 = RIDGE_LEFT * WIDE  # where the motif itself begins on the wide canvas
DITCH = (X0 + 1150.0, X0 + 1325.0)  # where the ditch cuts the ridge
BOY_H, DOG_H = 150.0, 86.0
# his run: a stride pair covers 1.78 of his height, and each of its eight drawings is held two
# frames (16 frames a pair: drawn animation on twos), which makes the speed
PAIR = 16 / 30
RUN_V = 1.78 * BOY_H / PAIR


def _boy_x(t: float) -> float:
    if t <= 14.19:
        return DITCH[0] - RUN_V * (14.19 - t)
    if t <= 14.75:
        return lerp(DITCH[0], DITCH[1], (t - 14.19) / 0.56)
    if t <= 16.42:
        return DITCH[1] + RUN_V * (t - 14.75)
    u = seg(t, 16.42, 17.5)  # he slows to a stop
    return DITCH[1] + RUN_V * 1.67 + RUN_V * 1.08 * (u - u * u / 2)


T_RAMP = (10.8, 12.6)  # the camera stands on the empty ridge, then goes with him


def _ridge_cx(t: float) -> float:
    """The camera's place along the ridge. It stands while the dragonfly and then the boy come
    into the picture, takes up his pace in under two seconds, and goes with him: ahead of him at
    first, he draws level with it at the end."""
    a, b = T_RAMP
    if t >= b:
        follow = sum(_boy_x(t + d) for d in np.linspace(-0.45, 0.45, 9)) / 9
        return follow + 300.0 - 420.0 * ease(seg(t, b + 0.4, 18.3))
    x = seg(t, a, b)
    gone = (b - a) * (x**3 - x**4 / 2)  # its pace rises smoothly from nothing to his
    return _boy_x(b) + 300.0 - RUN_V * (b - a) / 2 + RUN_V * gone


def ridge_take(t: float, scale: float = 1.0) -> Take:
    """9.75 to 18.48: the ridge between the paddies, side on, as a camera far off sees it that
    turns to follow him (the whole picture passes together: version 10 held the sky and slid the
    land, which made the eye swim). The boy runs in after a dragonfly with the dog, leaps the
    ditch on 14.19, slows on 16.42 and stops at 17.5 to watch it go. His run is sixteen drawings
    a cycle, one to a frame."""
    p = ridge()
    cx = clamp(_ridge_cx(t), 880.0, RIDGE_WIDE - 880.0)
    wide = lerp(1740.0, 1640.0, ease(seg(t, 9.75, 18.48)))
    pace = abs(_ridge_cx(t + 1 / 60) - _ridge_cx(t - 1 / 60)) * 30 / 30.0  # canvas px a frame
    T = Take(t, scale)
    s = W / wide
    m = skia.Matrix().setAll(s, 0, W / 2 - s * cx, 0, s, H / 2 - s * 792.0, 0, 0, 1)
    with T.draw(m) as c:
        blur = None
        if pace > 2.0:  # what passes is blurred along its way, as an open shutter blurs it
            blur = skia.Paint(ImageFilter=skia.ImageFilters.Blur(0.14 * pace, 0.01))
        c.drawImage(
            canvas_image(p), 0, 0, skia.SamplingOptions(skia.CubicResampler.Mitchell()), blur
        )
        if pace <= 2.0:
            _ridge_glints().draw(c, t)
        glow(c, X0 + 0.64 * WIDE, 0.49 * TALL, 430, (1.0, 0.88, 0.66), 0.22)
        x = _boy_x(t)
        tint = (1.0, 0.95, 0.88)
        # the dog: behind him, then past him after the ditch
        dx = x - 225 + 540 * ease(seg(t, 14.9, 17.3))
        hop = 44 * math.sin(math.pi * seg(dx, DITCH[0] - 20, DITCH[1] + 20))
        if t < 17.25:
            dabs.soft_strip("dog_run16").draw(
                c, dx, RIDGE_Y + 4 - hop, DOG_H, dabs.stepped(t, 9.75, 1, 16), tint=(1.0, 0.95, 0.9)
            )
        else:
            dabs.soft_strip("dog_halt").draw(
                c, dx, RIDGE_Y + 4, DOG_H, seg(t, 17.25, 18.2), loop=False, tint=(1.0, 0.95, 0.9)
            )
        if 14.10 <= t < 14.80:
            dabs.soft_strip("boy_leap").draw(
                c, x, RIDGE_Y - 84 * math.sin(math.pi * seg(t, 14.19, 14.75)), BOY_H,
                (t - 14.10) / 0.70, loop=False, tint=tint, ground=False,
            )  # fmt: skip
            dabs.shadow(c, x, RIDGE_Y + 2, 0.34 * BOY_H, 0.2)
        elif t < 16.42:
            dabs.soft_strip("boy_run16").draw(
                c, x, RIDGE_Y, BOY_H, dabs.stepped(t, 14.19 % PAIR, 1, 16), tint=tint
            )
        else:
            dabs.soft_strip("boy_slow").draw(
                c, x, RIDGE_Y, BOY_H, seg(t, 16.42, 18.1), loop=False, tint=tint
            )
        # the dragonfly keeps ahead of him and above, and leaves over the field when he slows
        away = ease(seg(t, 16.5, 18.4))
        fx = x + 250 + 620 * away + 18 * math.sin(t * 5.1) + 10 * math.sin(t * 1.7)
        fy = RIDGE_Y - 215 - 380 * away + 18 * math.sin(t * 2.3) + 7 * math.sin(t * 7.7)
        dabs.darter(c, fx, fy, 78.0, t)
    return T


# ---- the book's cover ----------------------------------------------------------------------------
# ---- 0 to 9.75: a desk in the morning, an album, and the hand that opens it ---------------------
# (canvas px of the desk's canvas, WIDE by TALL: the frame shows it whole, the band its middle)
SPINE = 1180.0  # the album's spine
LEAF = (830.0, 467.0)  # one page of it, and its cover
BOOK_TOP = 456.0
PLATE = (1230.0, 534.5, 730.0)  # the picture mounted on the first page: left, top, width
BAND = (H - 2 * BAR) / W  # what the band shows is this high, of its width
# the cover's paper label: its middle, its width and its height, parts of the cover (the study's
# own label, LABEL_WAS on the study, is made this large: see _study)
LABEL = (0.5, 0.45, 0.58, 0.43)
LABEL_WAS = (505 / 1672, 288 / 941, 1167 / 1672, 548 / 941)
CREAM = (255.0, 246.0, 222.0)  # the label's paper is brought a little toward this
INK = (0.20, 0.13, 0.095)  # what is printed on it: a warm near-black
EYE = 3200.0  # how high the eye is over the desk: the cover comes up toward it
REST = (2075.0, 985.0)  # where his hand lies (its fingertips)
ELBOW = (1720.0, 2700.0)  # the forearm lies toward here
ARM = 660.0  # how long the forearm and hand are drawn
T_REACH, T_LIFT, T_GO, T_FLAT, T_REST = 1.70, 2.60, 3.32, 3.92, 4.80
# (the hand leaves its rest; the cover lifts; the hand lets it go; it lies open; the hand lies)
T_IN = 9.3  # the camera has gone from the desk into the picture
T_PAINT = (4.0, 9.2)  # the first picture is painted on from its first lay-in


def _leaf(left: bool) -> skia.Rect:
    return skia.Rect.MakeXYWH(SPINE - LEAF[0] if left else SPINE, BOOK_TOP, LEAF[0], LEAF[1])


# the album's leaves, shut and open: (study, whether it lies left of the spine)
COVER = "book_cover"
LEAVES = {False: ((COVER, False),),
          True: (("book2_inside", True), ("book2_page", False))}  # fmt: skip


@cache
def _study(name: str) -> np.ndarray:
    """A leaf's study. The cover is the first one made for the album (book_cover: faded
    blue-green cloth and one cream paper label with a thin ruled border, nothing else), with
    two things done to its label so that all that is printed on it is read without effort at
    the film's size: it is made larger about its middle (the study's own label with its border
    and the soft shadow it throws on the cloth, scaled), and its paper is a little paler, as the
    lightest thing on a cover is."""
    m = motif(name)
    if name != COVER:
        return m
    h, w = m.shape[:2]
    x0, y0, x1, y1 = (round(v * n) for v, n in zip(LABEL_WAS, (w, h, w, h)))
    pad = 14  # (study px of cloth round the label: its shadow goes with it)
    piece = m[y0 - pad : y1 + pad, x0 - pad : x1 + pad].astype(np.float32)
    sx, sy = LABEL[2] * w / (x1 - x0), LABEL[3] * h / (y1 - y0)
    nw, nh = round(piece.shape[1] * sx), round(piece.shape[0] * sy)
    big = cv2.resize(piece, (nw, nh), interpolation=cv2.INTER_CUBIC)
    ex, ey = round(pad * sx), round(pad * sy)
    paper = np.zeros((nh, nw), np.float32)
    paper[ey + 4 : nh - ey - 4, ex + 4 : nw - ex - 4] = 1.0
    paper = cv2.GaussianBlur(paper, (0, 0), 2.0)[..., None]
    big += (np.array(CREAM, np.float32) - big) * 0.30 * paper
    edge = round(0.45 * pad * min(sx, sy))  # its cloth melts into the cover's
    lay = np.zeros((nh, nw), np.float32)
    lay[edge : nh - edge, edge : nw - edge] = 1.0
    lay = cv2.GaussianBlur(lay, (0, 0), 0.5 * edge)[..., None]
    px, py = round(LABEL[0] * w - nw / 2), round(LABEL[1] * h - nh / 2)
    out = m.astype(np.float32)
    out[py : py + nh, px : px + nw] = out[py : py + nh, px : px + nw] * (1 - lay) + big * lay
    return np.clip(out, 0, 255).astype(np.uint8)


def _desk_motif(opened: bool) -> np.ndarray:
    """The desk from above (bx/art/plates/desk_top) with the album on it, shut or open. The
    album's cover, its first page and the inside of its cover are plates of their own, laid in
    their places in the desk's light: the leaves' shadows cross them too."""
    desk = cv2.resize(motif("desk_top"), (WIDE, TALL), interpolation=cv2.INTER_CUBIC)
    grey = cv2.cvtColor(desk, cv2.COLOR_RGB2GRAY).astype(np.float32)
    dapple = np.clip(grey / cv2.GaussianBlur(grey, (0, 0), 170), 0.55, 1.6) ** 0.5
    warm = np.array([1.0, 0.95, 0.88], np.float32)  # the morning's light on the album
    out = desk.astype(np.float32)
    for name, left in LEAVES[opened]:
        r = _leaf(left)
        x0, y0, x1, y1 = (round(v) for v in (r.left(), r.top(), r.right(), r.bottom()))
        under = np.zeros((TALL, WIDE), np.float32)  # it lies on the desk: its shadow
        under[y0 + 8 : y1 + 16, x0 + 6 : x1 + 14] = 1.0
        out *= (1.0 - 0.45 * cv2.GaussianBlur(under, (0, 0), 9.0))[..., None]
        leaf = cv2.resize(_study(name), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
        out[y0:y1, x0:x1] = leaf * warm * dapple[y0:y1, x0:x1, None]
    return np.clip(out, 0, 255).astype(np.uint8)


@cache
def desk() -> list:
    """The desk painted with the album shut, and with it open: the second is painted over the
    first only where the album is, so the desk keeps every stroke. The album's own leaves are
    then painted again with a brush a third as broad (twice their size, and brought down): the
    desk's brush, right for wood and a hat, ate what makes the album a made thing (the weave
    of its cloth, the ruled border of its label, the rice and the dragonflies printed on its
    endpaper)."""
    states = chain("desk", [_desk_motif(False), _desk_motif(True)], seed=12, wide=WIDE)
    out = []
    for p, opened in zip(states, (False, True)):
        lit = _desk_motif(opened)
        canvas = p.canvas.copy()
        for name, left in LEAVES[opened]:
            r = _leaf(left)
            x0, y0, x1, y1 = (round(v) for v in (r.left(), r.top(), r.right(), r.bottom()))
            big = cv2.resize(_study(name), (2 * (x1 - x0), 2 * (y1 - y0)),
                             interpolation=cv2.INTER_AREA).astype(np.float32)  # fmt: skip
            light = lit[y0:y1, x0:x1].astype(np.float32) / np.maximum(
                1.0, cv2.resize(_study(name), (x1 - x0, y1 - y0),
                                interpolation=cv2.INTER_AREA).astype(np.float32))  # fmt: skip
            light = cv2.resize(cv2.GaussianBlur(light, (0, 0), 6.0), big.shape[1::-1])
            fine = painted(f"leaf_{name}", np.clip(big * light, 0, 255).astype(np.uint8),
                           seed=12, wide=big.shape[1], dab=0.5)  # fmt: skip
            canvas[y0:y1, x0:x1] = cv2.resize(fine.canvas, (x1 - x0, y1 - y0),
                                              interpolation=cv2.INTER_AREA)  # fmt: skip
        out.append(Painting(canvas=canvas, flat=p.flat, height=p.height))
    return out


def _cover_at(t: float) -> float:
    """The angle the cover stands at: 0 shut, pi lying open on the desk. The hand carries it up
    and past upright, lets it go, and it falls open."""
    up = math.radians(100.0)
    if t <= T_GO:
        x = seg(t, T_LIFT, T_GO)
        return up * (2 * x * x - x**3)
    y = seg(t, T_GO, T_FLAT)
    return up + (math.pi - up) * (0.6 * y + 0.4 * y * y)


def _free_edge(th: float) -> tuple:
    """Where the cover's free edge is seen when it stands at th: its x, and how much nearer
    (larger) than the desk it is there."""
    s = EYE / (EYE - LEAF[0] * math.sin(th))
    return WIDE / 2 + (SPINE + LEAF[0] * math.cos(th) - WIDE / 2) * s, s


LRC = ROOT / "reference" / "buchongfeng" / "buchongfeng.lrc"
# (as the file names each, and as it is printed)
CREDITS = (("作词", "作词"), ("作曲", "作曲"), ("编曲", "编曲"))


@cache
def _credits() -> list:
    """Who wrote the words, the tune and the arrangement, as the recording's own lyric file
    names them in its head (read when the film is made, like every word of that file)."""
    found = {}
    for line in LRC.read_text(encoding="utf-8").splitlines():
        text = line.split("]", 1)[-1].strip()
        for key, _show in CREDITS:
            if text.startswith(key) and ":" in text and key not in found:
                found[key] = text.split(":", 1)[1].strip().replace("/", " / ")
    return [(show, found[key]) for key, show in CREDITS if key in found]


def _name(c: skia.Canvas, a: float) -> None:
    """What is printed on the album's label, all of it in one dark ink on the label's pale
    paper, where words are read most easily: the song's name (what is in the album can be
    looked at again and not met again), the singer under it, and under him in one smaller line
    who wrote its words, its tune and its arrangement, what each did a little lighter than who
    did it. Nothing is written on the cloth. (The owner, 2026-12-08 and 12-09: the first cover,
    cloth and a label, was good and is the base; a song is not its singer's alone; a picture
    set in, a gold line and leather corners were ugly and too much, gold letters alone on
    cloth not a work of art, a painting over the whole cover not a book; and names in a dark
    colour on the cloth could hardly be read: every line is to be taken in comfortably.)"""
    meta = _meta()
    cx, cy = SPINE + LABEL[0] * LEAF[0], BOOK_TOP + LABEL[1] * LEAF[1]
    room = LABEL[2] * LEAF[0] - 76.0  # inside the label's ruled border, and a margin
    # (a line as runs of (text, how dark), its size, its spacing as a part of the size, and
    # the space above it)
    lines = [([(meta["title"], 1.0)], 56.0, 0.34, 0.0), ([(meta["artist"], 1.0)], 24.0, 0.55, 20.0)]
    people = []
    for i, (role, who) in enumerate(_credits()):
        people += [(("　" if i else "") + role + " ", 0.8), (who, 1.0)]
    if people:
        lines.append((people, 19.0, 0.06, 18.0))
    laid = []
    for runs, size, track, above in lines:
        text = "".join(r for r, _ in runs)
        dark = [d for r, d in runs for _ in r]
        face = prims.resolve_typeface(FAMILIES, text, weight=700)
        wide = sum(skia.Font(face, size).getWidths(skia.Font(face, size).textToGlyphs(text)))
        wide += track * size * (len(text) - 1)
        if wide > room:  # (a longer list of names is set smaller, never past the border)
            size, wide = size * room / wide, room
        laid.append((text, dark, face, size, track, above, wide))
    y = cy - sum(above + 0.90 * size for _, _, _, size, _, above, _ in laid) / 2
    for text, dark, face, size, track, above, wide in laid:
        y += above + 0.90 * size
        font = skia.Font(face, size)
        font.setSubpixel(True)
        x = cx - wide / 2
        for ch, d, wd in zip(text, dark, font.getWidths(font.textToGlyphs(text))):
            pen = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*INK, 0.95 * d * a))
            c.drawString(ch, x, y - 0.04 * size, font, pen)
            x += wd + track * size


def _cover(c: skia.Canvas, th: float, shut: skia.Image, opened: skia.Image) -> None:
    """The cover standing at th: a board on its spine. Its outside is the shut album's, its
    inside the open album's; it is larger where it is nearer the eye, and dimmer as it turns
    from the light."""
    x, s = _free_edge(th)
    if abs(x - SPINE) < 2.0:
        return  # edge on
    y0, y1 = BOOK_TOP, BOOK_TOP + LEAF[1]
    top, bot = TALL / 2 + (y0 - TALL / 2) * s, TALL / 2 + (y1 - TALL / 2) * s
    outer = x > SPINE
    far = SPINE + LEAF[0] if outer else SPINE - LEAF[0]
    m = skia.Matrix()
    m.setPolyToPoly(
        [skia.Point(SPINE, y0), skia.Point(far, y0), skia.Point(far, y1), skia.Point(SPINE, y1)],
        [skia.Point(SPINE, y0), skia.Point(x, top), skia.Point(x, bot), skia.Point(SPINE, y1)],
    )
    lit = 1.0 - (0.30 if outer else 0.20) * math.sin(th)
    dim = skia.Paint(
        AntiAlias=True,
        ColorFilter=skia.ColorFilters.Blend(
            skia.Color4f(lit, lit, lit, 1.0).toColor(), skia.BlendMode.kModulate
        ),
    )
    c.save()
    c.concat(m)
    c.clipRect(_leaf(not outer), skia.ClipOp.kIntersect, True)
    c.drawImage(shut if outer else opened, 0, 0, CUBIC, dim)
    if outer:
        _name(c, lit)
    c.restore()
    thick = 5.0 * math.sin(th) * s  # the board's own edge
    if thick > 0.6:
        edge = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.20, 0.30, 0.28, 1.0))
        c.drawRect(skia.Rect.MakeLTRB(x - thick / 2, top, x + thick / 2, bot), edge)


def _cover_shadow(c: skia.Canvas, th: float) -> None:
    """What the lifted cover keeps from the light (it comes from the upper left)."""
    z = LEAF[0] * math.sin(th)
    sx, sy = SPINE + LEAF[0] * math.cos(th) + 0.45 * z, 0.28 * z
    y0, y1 = BOOK_TOP, BOOK_TOP + LEAF[1]
    path = skia.Path()
    path.moveTo(SPINE, y0)
    path.lineTo(sx, y0 + sy)
    path.lineTo(sx, y1 + sy)
    path.lineTo(SPINE, y1)
    path.close()
    a = 0.36 * min(1.0, th / 0.25) * (1.0 - seg(th, 0.8 * math.pi, math.pi))
    c.drawPath(
        path,
        skia.Paint(
            AntiAlias=True,
            Color4f=skia.Color4f(0.16, 0.10, 0.16, a),
            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8.0 + 0.035 * z),
        ),
    )


class Arm:
    """The reader's right forearm and hand, from above (bx/art/sprites/book_arm16: one action in
    sixteen drawings: it lies, reaches, takes the cover's edge, carries it over, lets go and
    comes back to lie), painted in the film's dabs. It is held by its fingertips, the forearm
    laid toward where his elbow is."""

    def __init__(self):
        # (the loosest of the strip's three paintings: a hand in a few loaded strokes, no outline)
        self.imgs = dabs.strip("book_arm16").poses[1]
        self.tips, self.axes, longs = [], [], []
        for img in self.imgs:
            a = np.asarray(
                img.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType)
            )[..., 3]
            ys, xs = np.nonzero(a > 60)
            long = float(ys.max() - ys.min())
            tips = ys < ys.min() + 0.10 * long  # the fingertips: its upper end
            tip = (float(xs[tips].mean()), float(ys.min()) + 0.04 * long)
            cut = ys > ys.max() - 10  # the sleeve's end: its lower edge
            end = (float(xs[cut].mean()), float(ys.max()))
            self.tips.append(tip)
            self.axes.append(math.atan2(end[1] - tip[1], end[0] - tip[0]))
            longs.append(long)
        self.k = ARM / float(np.median(longs))

    def draw(self, c: skia.Canvas, x: float, y: float, which: int, near: float,
             turned: bool = False) -> None:  # fmt: skip
        """Drawing `which` with its fingertips at (x, y); near: how much nearer the eye than the
        desk the hand is (1 on the desk). turned: the canvas is turned over left to right (the
        other hand, bo/ending.py): its shadow still falls away from the window."""
        img, tip = self.imgs[which], self.tips[which]
        turn = math.atan2(ELBOW[1] - y, ELBOW[0] - x) - self.axes[which]
        lift = 60.0 * (near - 1.0)
        shade = skia.Paint(
            AntiAlias=True,
            ColorFilter=skia.ColorFilters.Blend(
                skia.Color4f(0.16, 0.10, 0.16, 1.0).toColor(), skia.BlendMode.kSrcIn
            ),
            ImageFilter=skia.ImageFilters.Blur(7.0 + 0.5 * lift, 7.0 + 0.5 * lift),
            Alphaf=0.32,
        )
        side = -1.0 if turned else 1.0
        for dx, dy, paint in ((side * (10.0 + lift), 14.0 + 1.3 * lift, shade), (0.0, 0.0, None)):
            c.save()
            c.translate(x + dx, y + dy)
            c.rotate(math.degrees(turn))
            c.scale(self.k * near, self.k * near)
            c.drawImage(img, -tip[0], -tip[1], CUBIC, paint)
            c.restore()


@cache
def arm() -> Arm:
    return Arm()


def _hand_at(t: float) -> tuple:
    """Where his fingertips are, which of the sixteen drawings the hand is in, and how near the
    eye it is."""
    hold = BOOK_TOP + 0.54 * LEAF[1]  # where on the cover's edge he takes it

    def on_edge(th):
        x, s = _free_edge(th)
        return x - 14.0 * s, TALL / 2 + (hold - TALL / 2) * s, s

    if t < T_REACH:
        return REST[0], REST[1], 0, 1.0
    if t < T_LIFT:
        e = ease(seg(t, T_REACH, T_LIFT - 0.06))
        gx, gy, _ = on_edge(0.0)
        near = 1.0 + 0.05 * math.sin(math.pi * e)
        return lerp(REST[0], gx, e), lerp(REST[1], gy, e), min(6, 1 + int(e * 6)), near
    if t < T_GO:
        x, y, s = on_edge(_cover_at(t))
        return x, y, min(9, 6 + int(seg(t, T_LIFT, T_GO) * 4)), s
    gx, gy, s = on_edge(_cover_at(T_GO))
    e = ease(seg(t, T_GO, T_REST))
    return lerp(gx, REST[0], e), lerp(gy, REST[1], e), min(15, 10 + int(e * 6)), lerp(s, 1.0, e)


def mounted(c: skia.Canvas, dst: skia.Rect, a: float = 1.0) -> None:
    """A picture's four paper corners, as a picture is held on an album's page (drawn over its
    corners: small triangles of brown paper, a lighter edge where the light catches the fold)."""
    n = 24.0
    paper = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.47, 0.37, 0.25, 0.96 * a))
    edge = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.80, 0.70, 0.52, 0.85 * a),
                      Style=skia.Paint.kStroke_Style, StrokeWidth=1.6)  # fmt: skip
    for x, y, sx, sy in ((dst.left(), dst.top(), 1, 1), (dst.right(), dst.top(), -1, 1),
                         (dst.right(), dst.bottom(), -1, -1), (dst.left(), dst.bottom(), 1, -1)):
        x, y = x - 3.0 * sx, y - 3.0 * sy  # (the corner laps a little over the page)
        path = skia.Path()
        path.moveTo(x, y)
        path.lineTo(x + n * sx, y)
        path.lineTo(x, y + n * sy)
        path.close()
        c.drawPath(path, paper)
        c.drawLine(x + n * sx, y, x, y + n * sy, edge)


def _plate(c: skia.Canvas, t: float) -> None:
    """The picture mounted on the album's first page: the dawn over the paddies, there from the
    moment the cover is lifted as a painter's first lay-in of it is: the whole picture in a few
    broad, loose strokes of its own warm colours. As the camera comes down to it the painter
    goes on: layer on layer of smaller strokes is laid across it, each finding more of the
    place (the willows, the path, the young rice), until it is the frame the film goes on
    from. (It was a bare primed cloth, then a grey faded picture whose colour came back: the
    owner, 2026-12-08, of the first: an album opened on a blank is a poor thing to open on; of
    the second: a cold picture growing warm is a poor effect, and not this film's manner.)"""
    p = dawn()
    tall = p.canvas.shape[0]
    u = seg(t, *T_PAINT)
    if u >= 1.0:
        img = canvas_image(p)
    else:
        out = p.stages[0].copy()
        n = len(p.stages) - 1
        for k in range(1, n + 1):  # each layer is laid across over a third of the time
            a = 0.70 * (k - 1) / n
            done = clamp((u - a) / 0.30)
            if done <= 0:
                break
            m = p.arrival[k] < int(done * 65535)
            out[m] = p.stages[k][m]
        last = ease(seg(u, 0.9, 1.0))  # the last of the wet paint settles into the lit canvas
        if last > 0:
            out = (out * (1 - last) + p.canvas * last).astype(np.uint8)
        img = image(out)
    rows = WIDE * BAND
    k = PLATE[2] / WIDE
    dst = skia.Rect.MakeXYWH(PLATE[0], PLATE[1], PLATE[2], PLATE[2] * BAND)
    c.drawRect(
        dst.makeOffset(3.0, 4.0),
        skia.Paint(
            Color4f=skia.Color4f(0.2, 0.14, 0.1, 0.34),
            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4.0),
        ),
    )
    c.save()
    c.clipRect(dst)
    c.translate(PLATE[0], PLATE[1] - k * (tall - TALL / 2 - rows / 2))
    c.scale(k, k)
    c.drawImage(img, 0, 0, CUBIC)
    glow(c, 0.607 * WIDE, tall - TALL + 0.385 * TALL, 520, (1.0, 0.86, 0.62),
         0.30 * ease(seg(t, 7.2, 9.75)))  # fmt: skip
    for b in range(3):  # three birds cross the sky as it is painted
        q = seg(t, 5.6 + 0.4 * b, 10.6 + 0.3 * b)
        if 0 < q < 1:
            bx = lerp(-80, WIDE + 80, q) + 60 * b
            by = tall - TALL + lerp(0.42, 0.30, q) * TALL + 70 * b + 26 * math.sin(q * 9 + b)
            dabs.bird(c, bx, by, 34 - 4 * b, t * 2.6 + 0.3 * b)
    c.restore()
    mounted(c, dst, 1.0 - ease(seg(t, 6.6, 8.4)))  # (gone before the picture is the frame)


def desk_take(t: float, scale: float = 1.0) -> Take:
    """0 to 9.75: a desk by a window in the morning, seen from above: a child's straw hat, old
    photographs, a cup of tea, and an old album with the song's name on it. A man's hand opens
    it. On its first page is a small primed cloth; the dawn is painted on it as the camera goes
    down into it, until the page's picture is the whole frame. (The pages turn from there.)"""
    shut, opened = (canvas_image(p) for p in desk())
    e = ease(seg(t, 0.0, T_IN) ** 2)  # it barely creeps while the album is opened, then goes in
    wide = 2250.0 * (PLATE[2] / 2250.0) ** e
    k = (wide - PLATE[2]) / (2250.0 - PLATE[2])
    px, py = PLATE[0] + PLATE[2] / 2, PLATE[1] + PLATE[2] * BAND / 2
    cx, cy = px + (1125.0 - px) * k, py + (700.0 - py) * k
    s = W / wide
    T = Take(t, scale)
    th = _cover_at(t)
    with T.draw(skia.Matrix().setAll(s, 0, W / 2 - s * cx, 0, s, H / 2 - s * cy, 0, 0, 1)) as c:
        if th >= math.pi:
            c.drawImage(opened, 0, 0, CUBIC)
            _plate(c, t)
        else:
            c.drawImage(shut, 0, 0, CUBIC)
            if th > 0:
                c.save()  # what the cover uncovers: the first page
                c.clipRect(_leaf(False).makeOutset(3.0, 3.0))
                c.drawImage(opened, 0, 0, CUBIC)
                c.restore()
                _plate(c, t)
                land = seg(th, 0.8 * math.pi, math.pi)  # where it comes down, its shadow gathers
                if land > 0:
                    c.saveLayerAlpha(_leaf(True).makeOutset(30.0, 30.0), int(255 * land))
                    c.drawImage(opened, 0, 0, CUBIC)
                    c.restore()
                _cover_shadow(c, th)
            _cover(c, th, shut, opened)
        if t < T_REST + 0.2 or k > 0.02:
            arm().draw(c, *_hand_at(t))
    fade = 1 - ease(seg(t, 0.0, 1.0))
    if fade > 0:
        with T.draw() as c:
            c.drawPaint(skia.Paint(Color4f=skia.Color4f(0, 0, 0, fade)))
    return T


def _desk_ready() -> None:
    desk(), dawn(), arm()


@cache
def _ridge_glints() -> dabs.Glints:
    return dabs.Glints(
        ridge(), [(0, 1060), (RIDGE_WIDE, 1060), (RIDGE_WIDE, TALL), (0, TALL)], n=420, bright=0.70
    )


PATH_NEAR = (1262.0, 1150.0)  # the path into the fields on the dawn canvas's lower half: near end
PATH_FAR = (1252.0, 868.0)  # and where it runs out, at the horizon (canvas px from that half's top)


def shot_path(F: Frame) -> tuple:
    """18.48 to 24.73 (LRC 14): from behind, the path into the shining fields; he sets off down
    it, the dog after him, small in a big morning."""
    t = F.t
    p = dawn()
    top = p.canvas.shape[0] - TALL
    cam = Cam(WIDE / 2, top + TALL / 2, WIDE).mix(
        Cam(1200, top + 735, 1820), ease(seg(t, 18.48, 24.73))
    )
    with F.on(canvas_image(p), cam) as c:
        _path_glints().draw(c, t)
        glow(c, 0.607 * WIDE, top + 0.375 * TALL, 560, (1.0, 0.88, 0.64), 0.34)
        # he goes away along the path: equal steps on the ground are smaller and smaller here
        go = seg(t, 19.2, 24.73)
        depth = lerp(1.0, 3.3, go**0.9)
        y = PATH_FAR[1] + (PATH_NEAR[1] - PATH_FAR[1]) / depth
        x = lerp(PATH_FAR[0], PATH_NEAR[0] + 14, 1 / depth)
        h = 250.0 / depth
        tint = (1.0, 0.95, 0.88)
        steps = dabs.stepped(t, 19.2, 2, 16)  # sixteen drawings to two steps, two frames each
        dd = depth / lerp(1.12, 1.03, go)  # the dog sets off after him and catches up
        dy = PATH_FAR[1] + (PATH_NEAR[1] - PATH_FAR[1]) / dd
        dabs.soft_strip("dog_away16").draw(
            c,
            x - 0.22 * 250.0 / dd,
            top + dy,
            0.50 * 250.0 / dd,
            dabs.stepped(t, 19.5, 2, 16) * (t > 19.5),
            tint=tint,
        )
        if t < 19.2:
            dabs.soft_strip("vil_c_start").draw(
                c, x, top + y, h, seg(t, 18.48, 19.2), loop=False, tint=tint
            )
        else:
            dabs.soft_strip("boy_away16").draw(c, x, top + y, h, steps, tint=tint)
    return p, cam


@cache
def _path_glints() -> dabs.Glints:
    top = dawn().canvas.shape[0] - TALL
    return dabs.Glints(
        dawn(), [(0, top + 900), (WIDE, top + 900), (WIDE, top + TALL), (0, top + TALL)], n=620
    )


SHOTS = [
    Scene(0.0, "desk", desk_take, prep=_desk_ready),
    Scene(9.75, "ridge", ridge_take, prep=ridge),
    Shot(18.48, "path", shot_path, enter=0.7, canvas="dawn"),
]
