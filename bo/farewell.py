"""Graduation and parting, 198.64 to 216.42: the second lift, before the second chorus.

- 198.64 the ceremony. In the full hall, under the banner, the president turns the tassel of a
  graduate's cap and shakes his hand; phones flash in the aisles.
- 203.08 the caps. On the lawn the whole class flings its caps into the sky on the beat, and the
  camera looks up after them.
- 206.42 the class photograph on the steps: forty of them, the three friends in the middle of
  the front row; the photographer counts, and the flash goes on the beat.
- 209.75 the parting. At sunset outside the gate the taxi takes his two roommates away, the tall
  one waving from its window; on the pavement, his suitcase beside him, he waves after them.
- 212.53 he rides the escalator down into the subway with his suitcase.

The owner's review of the first cut (2026-12-05) asked for this: a graduation with many people
in it, that means something and is real, not three friends laughing the same laugh over and
over; a parting whose car and people are of one size and move as they would. Everybody here is
codex's drawing; the class in the photograph, the hall's rows, are the pictures themselves.

Measures are in px of a study drawn 1920 wide.
"""

from __future__ import annotations

import math
from functools import cache

import cv2
import numpy as np
import skia

from mv.engine.prims import hash01

from . import dabs
from .scene import Take
from .stage import CUBIC, TALL, WIDE, Cam, ease, glow, motif, seg, wash, written
from .tableau import Scene, Tab, beat, greens, sway, view

F = WIDE / 1920.0
RAW = 1920.0 / 1672.0  # a px of a picture as codex made it, in px of a study 1920 wide
SCREEN = skia.BlendMode.kScreen
BLOCK = ("PingFang SC", "Heiti SC", "STHeiti")
GOLD = (255, 226, 120)


def _f(x: float, y: float) -> tuple:
    return x * F, y * F


# ---- 198.64: the ceremony -------------------------------------------------------------------
# The hall is codex's picture (cer_key) without the two on the stage (cer_bg), with the banner's
# words of ours. The president and the graduate are sixteen drawings (codex's eight and their
# in-betweens): the bow, the tassel moved across the cap, the handshake. They stand behind the
# flowers along the stage's edge: below the flowers' tops they are not seen.
TASSEL = (895.0, 528.0, 0.48)  # their mark on the hall's study, a drawing px in study px
FLOWERS_TOP = 506.0
T_BOW = 199.55


def ceremony_motif() -> np.ndarray:
    """The hall with the banner's words: the graduation, and the conferring of degrees."""
    return written(
        motif("cer_bg"), (("毕业典礼暨学位授予仪式", 962.0, 232.0, 74.0, BLOCK, GOLD, 0.14),)
    )


ceremony_motif.rev = 1


def _tassel_i(t: float) -> int:
    u = (t - T_BOW) * 10
    if u < 16:
        return int(min(15, max(0, u)))
    k = int((u - 16) / 3) % 4  # then they stand and smile: the last three, back and forth
    return 13 + (k if k <= 2 else 4 - k)


def _ceremony(c, t, shot):
    x, y, k = TASSEL
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, WIDE, FLOWERS_TOP * F))
    dabs.shown(dabs.soft_strip("cer_tassel", 1, True), c, x * F, y * F, k * F, _tassel_i(t))
    c.restore()
    glow(c, *_f(960, 330), 520, (1.0, 0.90, 0.70), 0.12)
    # the families' phones in the side aisles: a flash now and then, more as the tassel turns
    for n in range(36):
        t0 = 198.4 + 4.6 * hash01(n, 21)
        age = t - t0
        if 0 <= age < 0.16:
            side = hash01(n, 22) < 0.5
            px = (60 + 300 * hash01(n, 23)) if side else (1560 + 330 * hash01(n, 23))
            py = 470 + 220 * hash01(n, 24)
            glow(c, *_f(px, py), 46, (1.0, 1.0, 1.0), 0.75 * (1 - age / 0.16))


# ---- 203.08: the caps -----------------------------------------------------------------------
# Seen from among them, looking up: the backs of the class, row on row, and on the beat every
# cap goes up into the sky (the drawings let go of them; the caps are ours, cap_tumble16, and
# rise and fall as thrown things do); the camera looks up after them.
THROWERS = (  # drawings, x (study px), the hips' line, size, which way it faces, how late
    ("cap_throw_b", 170.0, 1010.0, 0.86, 1.0, 0.10),
    ("cap_throw_c", 520.0, 1000.0, 0.92, -1.0, 0.02),
    ("cap_throw_a", 880.0, 1012.0, 0.84, 1.0, 0.06),
    ("cap_throw_b", 1240.0, 1004.0, 0.90, -1.0, 0.00),
    ("cap_throw_c", 1590.0, 1010.0, 0.86, 1.0, 0.12),
    ("cap_throw_a", 1880.0, 1006.0, 0.88, -1.0, 0.04),
    ("cap_throw_a", 0.0, 1150.0, 1.18, -1.0, 0.03),  # the near row, larger, lower
    ("cap_throw_c", 360.0, 1160.0, 1.22, 1.0, 0.08),
    ("cap_throw_b", 720.0, 1150.0, 1.16, 1.0, 0.00),
    ("cap_throw_a", 1100.0, 1165.0, 1.24, -1.0, 0.05),
    ("cap_throw_c", 1460.0, 1150.0, 1.20, -1.0, 0.11),
    ("cap_throw_b", 1820.0, 1160.0, 1.18, 1.0, 0.02),
)
T_THROW = beat(203.6)  # the caps leave their hands
LET_GO = 9  # the drawing in which the cap has left
FALL = 330.0  # study px a second a second
# and the caps of those beyond the picture, thrown from below its edge: (x, how late)
MORE_CAPS = tuple((80.0 + 1760.0 * hash01(n, 41), 0.15 * hash01(n, 42)) for n in range(14))


def _thrower_i(t: float, late: float) -> tuple:
    """Which drawing, and how long since the cap left the hands (or None)."""
    u = (t - (T_THROW - late)) * 15 + LET_GO
    if u < 0:
        return 0, None
    if u < 16:
        i = int(u)
    else:
        k = int((u - 16) / 2.5) % 8  # arms up, waving: the last five, back and forth
        i = 11 + (k if k <= 4 else 8 - k)
    return i, (t - (T_THROW - late)) if t >= T_THROW - late else None


def _caps(c, t, shot):
    cap = dabs.soft_strip("cap_tumble16")
    flying = []
    for n, (name, x, y, k, face, late) in enumerate(THROWERS):
        i, age = _thrower_i(t, late)
        st = dabs.soft_strip(name, 1)
        dabs.shown(st, c, x * F, y * F, k * F, i, face=face, tint=(1.0, 0.98, 0.95))
        if age is not None:
            flying.append((n, x, y - 0.95 * st.stand * k, age))
    for n, (x, late) in enumerate(MORE_CAPS):
        age = t - (T_THROW - late)
        if age >= 0:
            flying.append((len(THROWERS) + n, x, 1180.0, age + 0.25))
    for n, x, y, age in flying:  # the caps, over the people: up, hanging, and down again
        vx = (hash01(n, 31) - 0.5) * 220
        vy = 440 + 130 * hash01(n, 32) + (160 if y > 1100 else 0)
        cx = x + vx * age
        cy = y - vy * age + 0.5 * FALL * age * age
        j = int(age * 14 + 16 * hash01(n, 33)) % 16
        c.save()
        c.translate(cx * F, cy * F)
        c.rotate(30 * math.sin(age * 2.7 + 6 * hash01(n, 34)))
        dabs.shown(cap, c, 0, 0, (0.55 + 0.25 * hash01(n, 35)) * F, j)
        c.restore()


def _caps_ready() -> None:
    dabs.soft_strip("cap_tumble16")
    for name, *_ in THROWERS:
        dabs.soft_strip(name, 1)


# ---- 206.42: the class photograph -------------------------------------------------------------
# The whole class on the steps (codex's picture, photo_key), holding still for the camera; the
# leaves stir; the flash goes on the beat, and they are a photograph.
T_SNAP = beat(208.64)


def _photo(c, t, shot):
    sway(c, t, shot, rule=greens(0.0, 0.40), n=700, amp=3.0, period=3.4)
    glow(c, *_f(1500, 120), 600, (1.0, 0.92, 0.70), 0.10)


def _snap(fr, t, shot):
    a = 1 - seg(t, T_SNAP, T_SNAP + 0.35)
    if t >= T_SNAP and a > 0:
        wash(fr.c, (1.0, 1.0, 1.0), 0.9 * a * a, mode=SCREEN)
    if t >= T_SNAP:  # after the click, warmer and still: the picture they will keep
        wash(fr.c, (1.0, 0.93, 0.80), 0.10 * ease(seg(t, T_SNAP, T_SNAP + 0.8)))


# ---- 209.75: the parting --------------------------------------------------------------------
# The street outside the gate at sunset, seen from the near pavement. The taxi at the kerb (one
# drawing: a car does not change; its wheels turn as it goes) pulls away to the left, the tall
# roommate's hand waving from its rear window, the small one smiling behind the glass. He stands
# on the pavement with his suitcase, turned toward them, and waves after them with the hand on
# their side (one drawing, his forearm and hand turn, dabs.Swing; the first cut waved with the
# other hand, away from the car). Both are as large as their distance makes them: the eye 1.6 m
# up, its line at y 560 on the study, a place z m away lies 1.6 f / z below it.
HORIZON = 560.0
CAR = (860.0, 920.0, 0.535)  # where the car's mark stands at first, a drawing px in study px
CAR_WHEELS = ((281.0, 554.0), (1248.0, 554.0))  # their hubs in the drawing's own px
RIM = 78.0  # the wheel's turning part, drawing px (the tyre's outline stays)
T_GO, PULL = 209.9, 430.0  # it starts; how fast it gathers speed (study px a second a second)
HIM = (1480.0, 1050.0, 0.60)
WAVES = {  # name: hand, sleeve, gone, wrist, elbow (the drawing's own px)
    "part_him2": (  # his left forearm, toward the car going off to the left
        [(0, 70), (12, 30), (55, 32), (82, 68), (72, 112), (68, 136), (40, 140), (28, 110)],
        [(36, 132), (72, 128), (100, 168), (116, 196), (108, 222), (80, 228), (52, 196),
         (40, 160)],
        [(0, 70), (12, 30), (55, 32), (82, 68), (72, 112), (70, 134), (90, 160), (104, 190),
         (96, 212), (78, 214), (54, 190), (42, 156), (36, 134), (28, 110)],
        (54.0, 136.0),
        (96.0, 206.0),
    ),
    # his hand only, at the wrist (below the roof's edge it stays: behind it is the car)
    "taxi_car": (
        [(1170, 70), (1185, 40), (1215, 35), (1262, 72), (1235, 125), (1220, 152), (1190, 152),
         (1180, 120)],
        [(1196, 150), (1200, 150), (1198, 154)],
        [(1170, 70), (1185, 40), (1215, 35), (1262, 72), (1246, 112), (1205, 98), (1178, 96)],
        (1199.0, 150.0),
        (1199.0, 152.0),
    ),
}  # fmt: skip


@cache
def _waver(name: str) -> dabs.Swing:
    return dabs.Swing(name, 0, *WAVES[name], fine=True)


def _car_x(t: float) -> float:
    return CAR[0] - 0.5 * PULL * max(0.0, t - T_GO) ** 2


def _parting(c, t, shot):
    x, y, k = CAR
    x = _car_x(t)
    st = _waver("taxi_car")
    bob = 1.2 * math.sin(t * 17.0) * min(1.0, max(0.0, t - T_GO))
    dabs.shadow(c, x * F, (y + 4) * F, 0.62 * 1563 * k * F, 0.30)
    hand = 18.0 * math.sin(2 * math.pi * (t - 209.75) / 0.8)
    st.draw(c, x * F, (y + bob) * F, k * F, 0.0, hand)
    # the wheels: their rims turned as far as the car has rolled
    car = dabs.soft_strip("taxi_car", 1, True)
    turn = -math.degrees((CAR[0] - x) / (117.0 * k))
    ax, ay = car.anchor
    for hx, hy in CAR_WHEELS:
        c.save()
        c.translate(x * F, (y + bob) * F)
        c.scale(k * F, k * F)
        c.translate(-805.0, -681.0)  # the drawing's mark: its own px from here on
        c.clipPath(skia.Path.Circle(hx, hy, RIM), skia.ClipOp.kIntersect, True)
        c.rotate(turn, hx, hy)
        c.drawImage(car.poses[3][0], 805.0 - ax, 681.0 - ay, CUBIC)
        c.restore()
    hx, hy, hk = HIM
    calm = min(1.0, max(0.4, 1.0 - 0.5 * (t - 211.9)))  # the wave slows once they are gone
    w = 2 * math.pi * (t - 209.75) / 1.05
    _waver("part_him2").draw(c, hx * F, hy * F, hk * F, 12.0 * calm * math.sin(w),
                             15.0 * calm * math.sin(w - 0.8))  # fmt: skip


def _parting_ready() -> None:
    for name in WAVES:
        _waver(name)
    dabs.soft_strip("taxi_car", 1, True)


# ---- 212.53: down into the subway -----------------------------------------------------------
# He rides the escalator down into the station with his suitcase (codex's picture of it, esc_key;
# the station without him and without its people, esc_empty; he cut from the picture). The camera
# rides down a few steps behind him: he and the escalator stay where they are in the picture,
# the station below comes nearer, people cross its floor, and the light of the ceiling slides up
# the steel sides. (The first cuts walked him down a stair step by step; his steps never looked
# trodden.)
T_ESC = 212.527  # on the beat
TOWARD = (835.0, 640.0)  # where we go: the foot of the escalator, on the study
NEAR = (  # the escalator and its sides, riding with us
    (0, 420), (300, 500), (600, 590), (760, 590), (780, 655), (905, 655), (912, 560), (1300, 580),
    (1920, 490), (1920, 1080), (0, 1080),
)  # fmt: skip
SIDES = (((0, 520), (760, 650), (760, 1080), (0, 1080)), ((910, 660), (1920, 560), (1920, 1080),
         (1260, 1080)))  # fmt: skip
CROSSERS = (  # people crossing the floor below: drawings, feet's line, x when it starts, way, size
    ("fair_w2", 455.0, 640.0, 1, 0.20),
    ("fair_w6", 520.0, 1700.0, -1, 0.24),
    ("fair_w3", 430.0, 1250.0, -1, 0.17),
    ("fair_w5", 500.0, 980.0, 1, 0.22),
)


@cache
def _esc_layers() -> tuple:
    from PIL import Image as PImage
    from PIL import ImageDraw as PDraw

    from .paint import painted
    from .stage import canvas_image

    canvas = painted("escalator", motif("esc_empty"), seed=77, wide=WIDE)
    img = canvas_image(canvas)
    h, w = canvas.canvas.shape[:2]
    m = PImage.new("L", (w, h), 0)
    PDraw.Draw(m).polygon([(x * F, y * F) for x, y in NEAR], fill=255)
    a = np.asarray(m, np.float32) / 255
    a = np.clip(cv2.GaussianBlur(a, (0, 0), 6.0), 0, 1)
    near = dabs.rgba_image(canvas.canvas[..., :3], (a * 255).astype(np.uint8))
    return img, near


def escalator(t: float, scale: float = 1.0) -> Take:
    T = Take(t, scale)
    with T.draw(view(Cam(0.5 * WIDE, 0.5 * TALL, WIDE))) as c:
        img, near = _esc_layers()
        u = max(0.0, t - (T_ESC - 0.4))
        z = 1.0 + 0.045 * u  # the station: nearer, steadily (we ride at the escalator's pace)
        c.save()
        c.translate(*_f(*TOWARD))
        c.scale(z, z)
        c.translate(-TOWARD[0] * F, -TOWARD[1] * F)
        c.drawImage(img, 0, 0, CUBIC)
        for name, feet, x0, way, k in CROSSERS:
            st = dabs.soft_strip(name)
            x = x0 + way * 70.0 * u
            i = (int(math.floor(u * 15 + 1e-6)) + int(x0) % 16) % st.n
            dabs.shown(st, c, x * F, feet * F, k * F, i, face=way, tint=(1.0, 0.95, 0.92))
        c.restore()
        c.drawImage(near, 0, 0, CUBIC)
        for side in SIDES:  # the ceiling's lights, sliding up the steel as we go down
            c.save()
            c.clipPath(_poly(side), skia.ClipOp.kIntersect, True)
            for n in range(5):
                y = 1080 - ((u * 260 + n * 230) % 1150)
                glow(c, *_f(side[0][0] * 0.3 + side[1][0] * 0.7, y), 160, (1.0, 0.95, 0.85), 0.10)
            c.restore()
        breath = 1.0 + 0.004 * math.sin(2 * math.pi * (t - T_ESC) / 2.4)
        c.save()
        c.translate(0, 1000 * F)
        c.scale(1.0, breath)
        c.translate(0, -1000 * F)
        dabs.shown(dabs.soft_strip("esc_cut", 1, True), c, 0, 0, RAW * F, 0)
        c.restore()
    return T


def _poly(pts) -> skia.Path:
    p = skia.Path()
    p.addPoly([skia.Point(x * F, y * F) for x, y in pts], True)
    return p


def _esc_ready() -> None:
    _esc_layers()
    dabs.soft_strip("esc_cut", 1, True)
    for name, *_ in CROSSERS:
        dabs.soft_strip(name)


SHOTS = [
    Tab(
        198.6383,
        "ceremony",
        (ceremony_motif,),
        cam=((0.5, 0.5, 1.0), (0.5, 0.42, 0.84)),
        over=_ceremony,
        also=lambda: dabs.soft_strip("cer_tassel", 1, True),
        flat=True,
    ),
    Tab(
        203.0828,
        "caps",
        ("caps_sky_bg",),
        cam=((0.5, 0.60, 0.86), (0.5, 0.44, 0.86)),  # it looks up after the caps
        over=_caps,
        also=_caps_ready,
        flat=True,
    ),
    Tab(
        206.42,
        "photo",
        ("photo_key",),
        cam=((0.5, 0.5, 1.0), (0.5, 0.47, 0.90)),
        over=_photo,
        lit=_snap,
        strokes=True,
        flat=True,
    ),
    Tab(
        209.75,
        "parting",
        ("taxi_bg",),
        cam=((0.5, 0.64, 0.9), (0.47, 0.64, 0.9)),
        over=_parting,
        also=_parting_ready,
        flat=True,
    ),
    Scene(T_ESC, "escalator", escalator, prep=_esc_ready),
]
