"""The last university years, 180.86 to 198.64: the second pre-chorus (LRC 42 to 45). In the
rain the girl walks away under her umbrella and is lost in the mist while he stands; at the job
fair everyone hurries past him, and he stands still; the library empties around him as the
clock's hands race, until it is midnight and he is alone; in the washroom he leans over the
basin, and in the mirror, in the lit doorway behind him, the child he was waves to him.

What moves is drawn animation (bx/art/sprites, specified in bx/art/spec/p11_campus.json and
p12_campus2.json), painted in the film's dabs, on places painted from studies. Measures are in px
of a study drawn 1920 wide. The fair says what it is (the owner's review of the first cut: the
banners had no words): its banner and what each stand looks for are ours, written on the study.
"""

from __future__ import annotations

import math
import os
from functools import cache

import cv2
import numpy as np
import skia
from PIL import Image
from scipy import ndimage

from mv.engine.palette import to_oklab

from . import air, dabs
from .dabs import CACHE
from .stage import CUBIC, MOTIFS, TALL, WIDE, clamp, drawn, ease, glow, motif, seg, written
from .tableau import Tab

F = WIDE / 1920.0
BLOCK = ("PingFang SC", "Heiti SC", "STHeiti")  # cut characters: a banner, a sign
GOLD, WHITE = (255, 230, 120), (255, 255, 255)


def _f(x: float, y: float) -> tuple:
    return x * F, y * F


# ---- 180.86: the rain (LRC 42) ------------------------------------------------------------------
RAIN_EYE, RAIN_X = 565.0, 955.0  # the avenue's vanishing point on the rain's study
RAIN_REACH = 1362.0  # px below the eye's line of a place 1 m away
RAIN_TALL = 1.076  # her height per px below the eye's line (measured on the study)


def _rain(c, t, shot):
    """She walks away along the avenue and into the mist: two steps are 32 drawings, one a frame,
    drawn by codex over mannequins we posed (bx/pose.py: her feet alternate, evenly)."""
    air.ripples(c, t, (0, 0.62 * TALL, WIDE, TALL), 24, seed=3)
    z = 6.0 + 1.1 * (t - 180.86)
    below = RAIN_REACH / z
    x, y = RAIN_X + (983.0 - RAIN_X) * below / 227.0, RAIN_EYE + below
    h = RAIN_TALL * below
    fade = clamp((14.0 - z) / 5.0)
    st = dabs.soft_strip("wg_girl")
    i = int(math.floor((t - 180.86) * 30 + 1e-6)) % st.n
    k = h / st.stand * st.up  # canvas px a drawn px, as dabs.shown takes it
    c.save()  # on the wet stones, her reflection
    c.translate(x * F, y * F)
    c.scale(k / st.up * F, -0.85 * k / st.up * F)
    c.translate(-st.anchor[0], -st.anchor[1])
    c.drawImage(st.poses[2][i], 0, 0, CUBIC, skia.Paint(AntiAlias=True, Alphaf=0.20 * fade))
    c.restore()
    dabs.shown(st, c, x * F, y * F, k * F, i, alpha=fade, tint=(0.92, 0.95, 1.0))
    air.rain(c, t, (-200, -100, WIDE + 200, TALL + 100), 260, seed=2)


# ---- 186.96: the job fair (LRC 43) ------------------------------------------------------------
T_FAIR, T_LIB, T_MID, T_WASH = 186.961, 191.402, 195.024, 196.972  # on hits and beats (timeline)
# The hall is empty but for him; people in suits hurry across it, near and far, one each of eight
# that codex drew, and he does not move. His eyes are at the eye's height of the picture, and so
# is everybody's: how tall someone is follows from where their feet are.
FAIR_EYE, FAIR_TALL = 510.0, 1.188
FAIR_HIM = 1000.0  # his feet's line
WALKERS = (  # (drawings, feet's line, x when they start, which way, when they start)
    ("fair_w2", 700.0, 2050.0, -1, -0.6),
    ("fair_w3", 704.0, -150.0, 1, 1.3),
    ("fair_w5", 782.0, -200.0, 1, -0.2),
    ("fair_w7", 788.0, 2100.0, -1, 1.9),
    ("fair_w4", 872.0, 2100.0, -1, 0.2),
    ("fair_w6", 884.0, -300.0, 1, 1.5),
    ("fair_w1", 1075.0, -520.0, 1, 0.5),
)


@cache
def _fair_hero() -> skia.Image:
    """He alone, cut from the hall's canvas: those who pass behind him are drawn first, then he.
    His shape is what the study with him (fair_empty) has that the same study without him
    (fair_void, codex's edit) has not, cut by colour (GrabCut) begun from that difference."""
    canvas = _fair_canvas().canvas
    h, w = canvas.shape[:2]
    keep = CACHE / "fair_hero.1.npz"
    if keep.exists():
        cut = np.load(keep)["cut"]
    else:
        size = (w // 2, h // 2)
        a, b = (cv2.resize(motif(n), size, interpolation=cv2.INTER_AREA)
                for n in ("fair_empty", "fair_void"))  # fmt: skip
        lab_a, lab_b = (to_oklab(m.astype(np.float32) / 255) for m in (a, b))
        d = ndimage.gaussian_filter(np.sqrt(((lab_a - lab_b) ** 2).sum(-1)), 1.2)
        k = size[0] / 1920.0
        box = (slice(round(380 * k), round(1040 * k)), slice(round(580 * k), round(860 * k)))
        seed = np.full(d[box].shape, cv2.GC_PR_BGD, np.uint8)
        seed[d[box] > 0.10] = cv2.GC_PR_FGD
        seed[ndimage.binary_erosion(d[box] > 0.20, iterations=2)] = cv2.GC_FGD
        seed[~ndimage.binary_dilation(d[box] > 0.06, iterations=3)] = cv2.GC_BGD
        cv2.setRNGSeed(7)
        models = np.zeros((1, 65)), np.zeros((1, 65))
        cv2.grabCut(np.ascontiguousarray(a[box][..., ::-1]), seed, None, *models, 10,
                    cv2.GC_INIT_WITH_MASK)  # fmt: skip
        got = ndimage.binary_opening((seed == 1) | (seed == 3), iterations=2)
        parts, n = ndimage.label(got)
        sizes = ndimage.sum(got, parts, range(1, n + 1))
        got = ndimage.binary_fill_holes(np.isin(parts, 1 + np.flatnonzero(sizes > 0.01 * got.size)))
        cut = np.zeros(d.shape, bool)
        cut[box] = got
        CACHE.mkdir(exist_ok=True)
        tmp = keep.with_suffix(f".{os.getpid()}.part.npz")  # (moved into place when whole)
        np.savez_compressed(tmp, cut=cut)
        tmp.replace(keep)
    a = cv2.GaussianBlur(cv2.resize(cut.astype(np.float32), (w, h)), (0, 0), 1.6)
    return dabs.rgba_image(canvas, (np.clip(a * 1.3 - 0.15, 0, 1) * 255).astype(np.uint8))


def _fair_canvas():
    from .paint import painted

    return painted("fair", fair_motif(), seed=71, wide=WIDE)


def fair_motif() -> np.ndarray:
    """The hall's study with what makes it a job fair: the banner over the stands, and what each
    stand is looking for, on its coloured header."""

    def banner(c, k):
        cloth = skia.Paint(AntiAlias=True, Color=skia.Color(196, 38, 36))
        c.drawRect(skia.Rect.MakeLTRB(600 * k, 228 * k, 1320 * k, 290 * k), cloth)
        string = skia.Paint(AntiAlias=True, Color=skia.Color(90, 92, 100), StrokeWidth=3 * k)
        for x in (640, 1280):
            c.drawLine(x * k, 204 * k, x * k, 229 * k, string)

    return written(
        drawn(motif("fair_empty"), banner),
        (
            ("校园招聘会", 960.0, 276.0, 46.0, BLOCK, GOLD, 0.30),
            ("技术研发", 208.0, 328.0, 29.0, BLOCK, WHITE, 0.12),
            ("管培生", 557.0, 328.0, 29.0, BLOCK, WHITE, 0.12),
            ("市场营销", 881.0, 328.0, 29.0, BLOCK, WHITE, 0.12),
            ("产品设计", 1276.0, 328.0, 29.0, BLOCK, WHITE, 0.12),
            ("诚聘英才", 1688.0, 328.0, 29.0, BLOCK, WHITE, 0.12),
        ),
    )


fair_motif.rev = 1


def _walker(c, t, name, feet, x0, way, t0):
    tall = FAIR_TALL * (feet - FAIR_EYE)
    speed = 1.4 * tall / 1.74  # study px a second
    u = t - T_FAIR - t0
    if u < 0:
        return
    x = x0 + way * speed * u
    if not -400 < x < 2320:
        return
    st = dabs.soft_strip(name, 2)
    i = (int(math.floor(u * 15 + 1e-6)) + int(7 * abs(x0)) % 16) % 16
    dabs.shadow(c, x * F, (feet + 3) * F, 0.30 * tall * F, 0.18)
    dabs.shown(st, c, x * F, feet * F, tall / st.stand * st.up * F, i, face=way)


def _fair(c, t, shot):
    for name, feet, x0, way, t0 in WALKERS:
        if feet < FAIR_HIM:
            _walker(c, t, name, feet, x0, way, t0)
    c.drawImage(_fair_hero(), 0, 0, CUBIC)
    for name, feet, x0, way, t0 in WALKERS:
        if feet >= FAIR_HIM:
            _walker(c, t, name, feet, x0, way, t0)


def _fair_ready() -> None:
    _fair_hero()
    for name, *_ in WALKERS:
        dabs.soft_strip(name, 2)


# ---- 191.40: the library (LRC 44) -------------------------------------------------------------
# The library empties around him in four states laid in one after another (version 8's
# studies); he is the same in all four: he is taken from the first, and so he is never painted
# again. The clock's hands are ours: they race from ten to nearly midnight.
# How he is taken. The four studies are four pictures: in each he sits a little elsewhere and
# a little larger. He used to be an outline drawn round him by hand, and all inside it came
# from the first study: with him came a piece of the girl's sleeve at his left, of the other
# girl's at his right, a lit lamp, and a paler ground all round his hair that stood in the
# darker room like a patch cut out (the owner, 2026-12-09: his hair is cut out wrongly). Now
# his head and shoulders are his own shape and nothing else (the study's matte, bx/matte.py,
# parted from his neighbours where they touch him), the study he is laid on has its own
# figure of him taken out first (filled from what is beside it, row by row), and only below
# his shoulders, where nobody else is, does the first study's desk come with him (his book,
# his bottle), inside the old outline.
LIB = ("cam_l1_a", "cam_l2_a", "cam_l3_a", "cam_l4_a")
HIM = [
    (405, 520), (470, 505), (560, 515), (590, 560), (600, 640), (650, 680), (690, 720),
    (700, 760), (740, 760), (745, 885), (330, 900), (290, 790), (300, 720), (350, 680),
    (395, 640), (400, 560),
]  # fmt: skip
SHOULDERS = 715.0  # below this height (study px, 1920 wide) the desk before him comes with him
# his neighbours of the first study, who touch him (px of the study as codex made it, 1672
# wide): what the matte holds inside these outlines is theirs
OTHERS = (
    ((230, 430), (356, 430), (356, 545), (350, 594), (230, 597)),
    ((512, 430), (512, 575), (522, 606), (540, 618), (560, 640), (574, 655), (760, 655),
     (760, 430)),
)  # fmt: skip
LAMP = 280.0  # left of this (study px, 1920 wide) is the lamp on his desk: the room's, not his
MATTES = MOTIFS.parent / "mattes"
CLOCK = (958.5, 132.5, 83.0)  # the clock's middle on the library's studies, and its radius


def _clean_clock(m: np.ndarray) -> np.ndarray:
    """The clock's face without its painted hands (ours are drawn over it)."""
    k = m.shape[1] / 1920.0
    cx, cy, r = (v * k for v in CLOCK)
    yy, xx = np.mgrid[0 : m.shape[0], 0 : m.shape[1]]
    disc = np.hypot(xx - cx, yy - cy) < 0.80 * r
    grey = m.astype(np.float32).mean(-1)
    face = float(np.median(grey[disc]))
    hands = disc & (grey < 0.72 * face)
    hands = ndimage.binary_dilation(hands, iterations=max(2, round(3 * k)))
    return cv2.inpaint(m, hands.astype(np.uint8) * 255, 6, cv2.INPAINT_TELEA)


def _figure(i: int, shape: tuple) -> np.ndarray:
    """He in study i, his own shape (bool): of the study's matte, the piece his face is in."""
    h, w = shape
    k = w / 1920.0
    a = np.asarray(Image.open(MATTES / f"{LIB[i]}.png").resize((w, h), Image.BILINEAR)) > 127
    a[:, : round(LAMP * k)] = False
    if i == 0:  # (he has neighbours only in the first)
        theirs = np.zeros((h, w), np.uint8)
        for shape in OTHERS:
            cv2.fillPoly(theirs, [np.round(np.array(shape) * w / 1672.0).astype(np.int32)], 1)
        a &= theirs == 0
    lab, _n = ndimage.label(a)
    box = lab[round(500 * k) : round(760 * k), round(430 * k) : round(690 * k)]
    return lab == np.bincount(box[box > 0]).argmax()


@cache
def _him() -> tuple:
    """He as the first study has him: the study, and how much of each place is his."""
    first = motif(LIB[0])
    h, w = first.shape[:2]
    k = w / 1920.0
    own = ndimage.binary_dilation(_figure(0, (h, w)), iterations=1).astype(np.float32)
    desk = np.zeros((h, w), np.uint8)
    cv2.fillPoly(desk, [np.round(np.array(HIM) * k).astype(np.int32)], 1)
    desk[: round(SHOULDERS * k)] = 0
    a = np.maximum(cv2.GaussianBlur(own, (0, 0), 1.2 * k),
                   cv2.GaussianBlur(desk.astype(np.float32), (0, 0), 3.0 * k))  # fmt: skip
    return first, a[..., None]


def _lib(i: int):
    def lib() -> np.ndarray:
        m = motif(LIB[i]).copy()
        if i:
            first, a = _him()
            # the study's own figure of him gives way to the room round it, all of it (filled
            # only where ours would not cover it, the filling began at that figure's own hair
            # and left a brown haze beside ours), and ours is laid there
            theirs = ndimage.binary_dilation(_figure(i, m.shape[:2]), iterations=9)
            m = cv2.inpaint(m, theirs.astype(np.uint8) * 255, 6, cv2.INPAINT_TELEA)
            m = (m * (1 - a) + first * a).astype(np.uint8)
        return _clean_clock(m)

    lib.__qualname__ = f"lib_{i}"
    lib.rev = 4
    return lib


def lib_late() -> np.ndarray:
    return _clean_clock(motif("cam_l4_b"))


lib_late.rev = 1
T_EMPTY = (192.52, 193.35, 194.20)  # when the next state is laid in


def _hands(c, hours: float) -> None:
    cx, cy, r = (v * F for v in CLOCK)
    for turn, ln, wd in (((hours % 12) / 12, 0.50, 10.0), ((hours % 1.0), 0.76, 6.5)):
        a = turn * 2 * math.pi - math.pi / 2
        x0, y0 = cx - math.cos(a) * r * 0.10, cy - math.sin(a) * r * 0.10
        x1, y1 = cx + math.cos(a) * r * ln, cy + math.sin(a) * r * ln
        dabs.dab(c, x0, y0, x1, y1, wd * F, (0.18, 0.14, 0.12), int(wd))
    dabs.dab(c, cx - 1, cy, cx + 1, cy, 14.0 * F, (0.18, 0.14, 0.12), 2)


def _library(c, t, shot):
    _hands(c, 21.83 + 2.10 * seg(t, T_LIB, T_MID))
    glow(c, *_f(165, 615), 300, (1.0, 0.82, 0.5), 0.13 + 0.02 * math.sin(t * 2.1))
    off = ease(seg(t, T_EMPTY[2], T_EMPTY[2] + 0.35))  # the last lamp but his goes out
    glow(c, *_f(1795, 615), 300, (1.0, 0.82, 0.5), 0.12 * (1 - off))


def _midnight(c, t, shot):
    """The minute hand steps onto twelve on the bar."""
    _hands(c, 24.0 if t >= 196.416 else 23.0 + 59.0 / 60.0)
    glow(c, *_f(165, 615), 340, (1.0, 0.82, 0.5), 0.14 + 0.02 * math.sin(t * 2.1))


# ---- 196.97: the washroom (LRC 45) ------------------------------------------------------------
# the child in the mirror on version 8's study (ours waves there):
CHILD = (1066, 416, 1146, 590)
MIRROR_CHILD = (1110.1, 571.7, 0.284)  # where our child stands in the mirror, and his size


def wash_motif() -> np.ndarray:
    m = motif("cam_m_a").copy()
    k = m.shape[1] / 1920.0
    x0, y0, x1, y1 = (round(v * k) for v in CHILD)
    hole = np.zeros(m.shape[:2], np.uint8)
    hole[y0:y1, x0:x1] = 255
    return cv2.inpaint(m, hole, 7, cv2.INPAINT_TELEA)


wash_motif.rev = 1


def _wash(c, t, shot):
    x, y, k = MIRROR_CHILD
    i = int(math.floor((t - T_WASH) * 15 + 1e-6)) % 16
    dabs.shown(dabs.soft_strip("child_wave16"), c, x * F, y * F, k * F, i,
               tint=(0.96, 0.86, 0.70), alpha=0.95)  # fmt: skip
    tx, ty = _f(933, 700)
    for j in range(7):  # the tap runs
        q = (t * 3.1 + j / 7) % 1.0
        dabs.dab(c, tx + 1.5 * math.sin(j * 2.4), ty + 150 * q * F, tx, ty + (150 * q + 26) * F,
                 4.5, (0.86, 0.93, 0.96), j, 0.75)  # fmt: skip
    flick = 0.04 * (math.sin(t * 37.0) > 0.92)
    glow(c, *_f(800, 100), 700, (0.86, 1.0, 0.92), 0.07 + flick)


SHOTS = [
    Tab(
        180.8606,
        "rain",
        ("rain_bg",),
        cam=((0.5, 0.5, 1.0), (0.45, 0.52, 0.86)),
        over=_rain,
        also=lambda: dabs.soft_strip("wg_girl"),
        flat=True,
    ),
    Tab(
        T_FAIR,
        "fair",
        (fair_motif,),
        cam=((0.5, 0.5, 1.0), (0.44, 0.52, 0.88)),
        over=_fair,
        also=_fair_ready,
        flat=True,
    ),
    Tab(
        T_LIB,
        "library",
        (
            _lib(0),
            (T_EMPTY[0], _lib(1), 0.35),
            (T_EMPTY[1], _lib(2), 0.35),
            (T_EMPTY[2], _lib(3), 0.35),
        ),
        cam=((0.5, 0.43, 1.0), (0.48, 0.455, 0.97)),  # the clock in view: it races
        over=_library,
        flat=True,
    ),  # fmt: skip
    Tab(
        T_MID,
        "midnight",
        (lib_late,),
        cam=((0.47, 0.45, 0.96), (0.5, 0.43, 1.0)),  # he looks up to the clock, and so do we
        over=_midnight,
        flat=True,
    ),
    Tab(
        T_WASH,
        "washroom",
        (wash_motif,),
        cam=((0.5, 0.5, 1.0), (0.55, 0.47, 0.86)),
        over=_wash,
        also=lambda: dabs.soft_strip("child_wave16"),
        flat=True,
    ),
]
