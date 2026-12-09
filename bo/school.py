"""The county-town school, 71.45 to 96.12: the bus station, the street up to the gate, the gate on
the first morning, the classroom, the dormitory nights, the morning reading, run and exercises.
(The years after, to 127.53, are bo/senior.py.)
"""

from __future__ import annotations

import math
import os
from functools import cache

import cv2
import numpy as np
import skia
from scipy import ndimage

from mv.engine.palette import to_oklab
from mv.engine.prims import hash01

from . import air, dabs
from .dabs import CACHE
from .paint import Painting, painted
from .scene import Take
from .stage import CUBIC, TALL, WIDE, Cam, canvas_image, ease, glow, lerp, motif, seg
from .tableau import BEAT, BEAT0, Scene, Tab, at, away, beat, greens, sway, view

TINT_EVE = (1.0, 0.90, 0.82)  # figures in the sunset


# ---- 74.19: up the street to the gate --------------------------------------------------------
def _walkup(c, t, shot):
    go = seg(t, 73.9, 78.6)
    x, y, k = away(at(0.565, 0.97), at(0.597, 0.585), go, 3.1)
    dabs.strip("sch_walk_back").draw(c, x, y, 420 * k, dabs.stepped(t, 74.19, 3, 8))
    sway(c, t, shot, rule=greens(0.0, 0.62), n=500, amp=3.0, period=3.2)


# ---- 82.59: the dormitory -----------------------------------------------------------------
def _moon(fx, fy, r=300):
    def over(c, t, shot):
        glow(c, *at(fx, fy), r, (0.75, 0.84, 1.0), 0.13 + 0.03 * math.sin(t * 0.9))

    return over


# ---- places measured on studies drawn 1920 wide ------------------------------------------------
F = WIDE / 1920.0


def _f(x: float, y: float) -> tuple:
    return x * F, y * F


def _canvas(name: str, study: str, seed: int) -> Painting:
    return painted(name, motif(study), seed=seed, wide=WIDE)


# ---- 77.77: the gate (LRC 25) ------------------------------------------------------------------
# (measured on the study drawn 1920 wide)
GATE_EYE = 460.0  # the line at the eye's height: the study was asked for at his eye level
HERO = (905.0, 480.0)  # where his feet are, and how tall he is there
T_GATE = 77.3  # the others are already walking when the picture comes
# Who walks by: (strip, the lane, x of the feet at T_GATE, drawings ahead in the walk, stature of
# the boy's). Two lanes behind him and one in front, each clear of the next and of the trees'
# pits; in a lane nobody is within reach of the one ahead; nobody is the same person twice.
GATE_LANES = {"far": 828.0, "mid": 858.0, "near": 950.0}  # where the feet go, each lane
WALKERS = [
    ("stu_w5", "far", 40, 3, 0.98),
    ("stu_w2", "far", 640, 11, 0.97),
    ("stu_w6", "far", 1270, 6, 0.93),
    ("stu_w1", "mid", -330, 0, 1.07),
    ("stu_w4", "mid", 330, 9, 0.97),
    ("stu_w8", "mid", 1010, 5, 1.05),
    ("stu_w7", "near", 1160, 12, 0.92),
    ("stu_w3", "near", -1300, 4, 1.03),
]
PACE = {  # how far each goes in one cycle of two steps, in heights (python -m bx.art pace)
    "stu_w1": 0.75,
    "stu_w2": 1.04,
    "stu_w3": 0.91,
    "stu_w4": 1.15,
    "stu_w5": 0.81,
    "stu_w6": 1.16,
    "stu_w7": 0.78,
    "stu_w8": 0.95,
}


def _gate_tall(y: float) -> float:
    """How tall someone of the boy's height is with the feet at y (study px)."""
    return HERO[1] * (y - GATE_EYE) / (HERO[0] - GATE_EYE)


@cache
def _gate_hero() -> skia.Image:
    """The boy and his luggage alone, on the gate's canvas: those who pass behind him are drawn
    first and then he again. His shape is found from what the study has that the same study
    without him (bx/art/plates/sch_gate_bg, an edit by codex) has not."""
    canvas = _canvas("gate", "sch_gate_a", 41).canvas
    h, w = canvas.shape[:2]
    keep = CACHE / "gate_hero.4.npz"
    if keep.exists():
        cut = np.load(keep)["cut"]
    else:
        size = (w // 2, h // 2)
        studies = ("sch_gate_a", "sch_gate_bg")
        a, b = (cv2.resize(motif(n), size, interpolation=cv2.INTER_AREA) for n in studies)
        lab_a, lab_b = (to_oklab(m.astype(np.float32) / 255) for m in (a, b))
        d = ndimage.gaussian_filter(np.sqrt(((lab_a - lab_b) ** 2).sum(-1)), 1.2)
        k = size[0] / 1920.0  # he and his bags are in this box of the study
        box = (slice(round(395 * k), round(925 * k)), slice(round(690 * k), round(990 * k)))
        # Codex painted the wall and the railings behind him a little differently too, so the
        # difference alone takes a block of them along (and whoever passed behind him vanished
        # at its edge). The cut is by colour (GrabCut), begun from the difference: surely he
        # where the two pictures are far apart, surely not he where they are the same.
        seed = np.full(d[box].shape, cv2.GC_PR_BGD, np.uint8)
        seed[d[box] > 0.10] = cv2.GC_PR_FGD
        seed[ndimage.binary_erosion(d[box] > 0.20, iterations=2)] = cv2.GC_FGD
        seed[~ndimage.binary_dilation(d[box] > 0.06, iterations=3)] = cv2.GC_BGD
        cv2.setRNGSeed(7)
        models = np.zeros((1, 65)), np.zeros((1, 65))
        crop = np.ascontiguousarray(a[box][..., ::-1])
        cv2.grabCut(crop, seed, None, *models, 10, cv2.GC_INIT_WITH_MASK)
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
    rgba = np.dstack([canvas, (np.clip(a * 1.3 - 0.15, 0, 1) * 255).astype(np.uint8)])
    return skia.Image.frombytes(
        np.ascontiguousarray(rgba).tobytes(), (w, h),
        skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType,
    )  # fmt: skip


def gate(t: float, scale: float = 1.0) -> Take:
    """77.77 to 82.59 (all of LRC 25: the classroom that followed it for two seconds is gone,
    with the two boys on their bunks, the morning run, the glance back and the examination's
    clock: the owner, 2026-12-08: the pictures of these years changed too often, the eye swam):
    the school gate on the first morning. He has come with everything he owns
    on his back and stands still on the pavement, looking up at the building; the others, each
    someone else, all in the same tracksuit, walk past him behind and in front and in at the
    gate, and none of them stops. (They are drawn animation: a walk in sixteen drawings, two
    frames each, each at the pace its own steps measure.)"""
    cam = Cam(0.5 * WIDE, 0.5 * TALL, WIDE).mix(
        Cam(0.475 * WIDE, 0.5 * TALL, 0.90 * WIDE), ease(seg(t, 77.77, 82.59))
    )
    T = Take(t, scale)
    with T.draw(view(cam)) as c:
        c.drawImage(canvas_image(_canvas("gate", "sch_gate_a", 41)), 0, 0, CUBIC)
        walkers = []
        for name, lane, x0, on, stature in WALKERS:
            y = GATE_LANES[lane]
            h = _gate_tall(y) * stature
            walkers.append((y, name, x0 + PACE[name] * h / (32 / 30) * (t - T_GATE), h, on))
        hero_drawn = False
        for y, name, x, h, on in sorted(walkers):
            if y > HERO[0] and not hero_drawn:
                c.drawImage(_gate_hero(), 0, 0, CUBIC)
                hero_drawn = True
            dabs.soft_strip(name).draw(
                c, x * F, y * F, h * F, dabs.stepped(t, T_GATE - on * 2 / 30, 2, 16),
                tint=(1.0, 0.97, 0.92),
            )  # fmt: skip
    return T


def _gate_ready() -> None:
    _gate_hero()
    for name, *_rest in WALKERS:
        dabs.soft_strip(name)


# ---- 87.02: the morning reading (LRC 27) -------------------------------------------------------
MOUTHS = [  # where each reader's mouth is on the study
    (345, 345), (428, 322), (508, 335), (588, 322), (645, 360), (708, 345), (772, 322),
    (838, 352), (910, 335), (978, 322), (1042, 352), (1098, 322), (1135, 372), (1203, 328),
    (1262, 345), (1322, 335), (1398, 345),
]  # fmt: skip


def reading(t: float, scale: float = 1.0) -> Take:
    """87.02 to 91.97 (LRC 27 and the question of LRC 29): before sunrise the class stands on
    the track and reads aloud. In the cold each breath shows, and they come together, word by
    word on the beat; the sky warms at the right. He stands in the front row with his eyes
    closing."""
    cam = Cam(0.5 * WIDE, 0.5 * TALL, WIDE).mix(
        Cam(0.485 * WIDE, 0.475 * TALL, 0.88 * WIDE), ease(seg(t, 87.02, 91.97))
    )
    T = Take(t, scale)
    with T.draw(view(cam)) as c:
        c.drawImage(canvas_image(_canvas("reading", "sch_read_a", 43)), 0, 0, CUBIC)
        glow(c, *_f(1780, 330), 760, (1.0, 0.70, 0.56), 0.08 + 0.12 * seg(t, 87.0, 91.97))
        for k, (mx, my) in enumerate(MOUTHS):
            near = 0.75 + 0.5 * (my - 320) / 50  # the front row's breath is nearer, larger
            ph = ((t - BEAT0) / BEAT + 0.18 * hash01(k, 3)) % 1.0  # a word to a beat
            x, y = _f(mx + 12 + 34 * ph, my - 4 - 26 * ph * ph)
            puff = skia.Paint(
                AntiAlias=True,
                Color4f=skia.Color4f(0.93, 0.95, 1.0, 0.34 * math.sin(math.pi * ph) ** 1.5),
                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9.0 * near),
            )
            c.drawOval(
                skia.Rect.MakeXYWH(x, y, (20 + 36 * ph) * near * F, (13 + 20 * ph) * near * F), puff
            )
    return T


# ---- 91.97: the morning exercises (LRC 30) ------------------------------------------------------
FIELD_EYE = 300.0  # the line the field runs away to, on the study
DRILLERS = ("drill16", "drill16_b", "drill16_c")
T_DRILL = 91.975  # the routine's first count: a beat


def drill(t: float, scale: float = 1.0) -> Take:
    """91.97 to 96.12: the whole school at its morning exercises: every row the same movement on
    the same count, a count to a beat (two drawings to a count: the way there, and the
    position). The camera draws back until all of them are in it. A few are a moment late."""
    cam = Cam(0.5 * WIDE, 0.56 * TALL, 0.78 * WIDE).mix(
        Cam(0.5 * WIDE, 0.5 * TALL, WIDE), ease(seg(t, 91.97, 96.12))
    )
    T = Take(t, scale)
    with T.draw(view(cam)) as c:
        c.drawImage(canvas_image(_canvas("field", "sch_field", 45)), 0, 0, CUBIC)
        air.shade(c, lerp(-500, 2900, seg(t, 90.5, 97.5)), 900, 760, 240, 0.15)
        for r in range(13, -1, -1):  # the far rows first
            d = 710.0 / (1.0 + 0.24 * r)
            y, h, gap = FIELD_EYE + d, 0.355 * d, 0.47 * d
            n = int(1150 / gap) + 1
            for j in range(-n, n + 1):
                x = 960 + (j + 0.5 * (r % 2)) * gap + 0.06 * gap * (hash01(r * 41 + j, 1) - 0.5)
                who = r * 41 + j + 500
                late = 3 / 30 if hash01(who, 2) > 0.9 else 0.0
                count = (t - late - T_DRILL) / BEAT
                which = (
                    15 if count < 0 else 2 * (int(count) % 8) + (1 if count % 1.0 >= 0.30 else 0)
                )
                me = r == 1 and j == 0
                name = "drill16" if me else DRILLERS[int(hash01(who, 3) * 3) % 3]
                dabs.soft_strip(name).draw(
                    c, x * F, y * F, h * F * (1.0 if me else 0.94 + 0.1 * hash01(who, 4)),
                    (which + 0.5) / 16, tint=(1.0, 0.98, 0.94),
                )  # fmt: skip
    return T


def _drill_ready() -> None:
    _canvas("field", "sch_field", 45)
    for name in DRILLERS:
        dabs.soft_strip(name)


SHOTS = [
    Tab(
        71.45,
        "station",
        ("sch_arrive_a", (72.3, "sch_arrive_b", 0.7)),
        cam=((0.47, 0.5, 0.94), (0.52, 0.5, 1.0)),
        enter=0.7,
        # (one piece: taken apart by depth, the bus was a card that lost the lower part of its
        # dark tyres to the dark ground under them, as the bus at the roadside had; the owner,
        # 2026-12-09: its tyres are still not whole)
        flat=True,
    ),
    Tab(
        74.19,
        "walkup",
        ("sch_street",),
        cam=((0.56, 0.52, 1.0), (0.585, 0.50, 0.80)),
        enter=0.7,
        over=_walkup,
        strokes=True,
    ),
    Scene(77.77, "schoolgate", gate, prep=_gate_ready),
    Tab(
        82.59,
        "dorm",
        ("sch_dormwide_a", (beat(84.5), "sch_dormwide_b")),
        cam=((0.5, 0.5, 1.0), (0.42, 0.5, 0.86)),
        enter=0.7,
        over=_moon(0.615, 0.40),
        sweep=(-1.0, 0.06),
    ),
    Scene(87.02, "reading", reading, prep=lambda: _canvas("reading", "sch_read_a", 43)),
    Scene(91.97, "drill", drill, prep=_drill_ready),
]
