"""Leaving home, 127.53 to 147.53: the first chorus (LRC 34 and 35), in four shots.

The platform: the green train pulls out with him leaning from its window and waving, and his
grandmother, small on the platform, waves until the last carriage has passed and the fields lie
open beyond the empty track; her hand comes down to her chest. The carriage: the country streams
past the window, and on a ridge between the paddies the child he was runs after the train, keeps
up for a moment and falls behind; he lays his hand on the glass. The field: the child has
stopped and watches the last carriages run into the tunnel. The tunnel: black glass, a lamp
going by on every beat, the child's face in the glass, and, when he touches it, only his own.

It is one evening from the platform to the tunnel: the country and the field were first painted
at midday (the studies of version 8), under a train that had left at sunset; codex relit both.

Everything that moves is drawn animation (bx/art/sprites, specified in bx/art/spec/
p10_leaving.json) painted in the film's dabs, on places painted from studies. Measures are in px
of a study drawn 1920 wide; where a strip stands on its study and how large was found by laying
one of its drawings on the study (a figure drawn in two strips: the second against the first).
"""

from __future__ import annotations

import json
import math
from functools import cache

import cv2
import numpy as np
import skia
from PIL import Image
from scipy import ndimage

from mv.engine.palette import to_oklab

from . import dabs
from .acting import drawing_at
from .paint import Painting, cut_out, painted
from .stage import (
    CUBIC,
    TALL,
    WIDE,
    Cam,
    canvas_image,
    ease,
    front,
    glow,
    lerp,
    motif,
    seg,
    wash,
    wider,
)
from .tableau import BEAT, BEAT0, Tab, grass_rule, greens, sway

F = WIDE / 1920.0
TAU = 2 * math.pi
SCREEN = skia.BlendMode.kScreen
EVENING = (1.0, 0.90, 0.78)  # the child in the low sun (he was drawn in plain light)


def _poly(pts) -> list:
    return [(x * F, y * F) for x, y in pts]


def _shown(st: dabs.Strip, c, x: float, y: float, k: float, i: int, **how) -> None:
    """Drawing i of a strip with its mark at (x, y) on the study, a px of the drawing k px."""
    dabs.shown(st, c, x * F, y * F, k * F, i, **how)


@cache
def _seat_shift(name: str) -> list:
    """How far each drawing of a seated strip must be moved for his seat to stay where it is in
    the first drawing (strip px). Codex drew his legs a little differently from row to row of
    its sheet: held by his feet, which the frame does not show, he dropped a hand's breadth
    between two drawings. His hips and the back of his thighs do not move in the action, so
    each drawing is laid on the first by them."""
    meta = json.loads((dabs.STRIPS / f"{name}.json").read_text())
    sheet = np.asarray(Image.open(dabs.STRIPS / f"{name}.png").convert("RGBA"), np.float32) / 255

    def cell(f):
        c = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
        return c[..., :3] * c[..., 3:] + 0.5 * (1 - c[..., 3:])

    first = meta["frames"][0]
    x0, y0 = round(0.48 * first["w"]), round(0.58 * first["h"])
    piece = np.ascontiguousarray(cell(first)[y0 : round(0.84 * first["h"]), x0:])
    out, pad = [], 48
    for f in meta["frames"]:
        wide = np.full((f["h"] + 2 * pad, f["w"] + 2 * pad, 3), 0.5, np.float32)
        wide[pad : pad + f["h"], pad : pad + f["w"]] = cell(f)
        found = cv2.matchTemplate(wide, piece, cv2.TM_CCOEFF_NORMED)
        v, u = np.unravel_index(int(np.argmax(found)), found.shape)
        out.append(
            ((x0 - first["ax"]) - (u - pad - f["ax"]), (y0 - first["ay"]) - (v - pad - f["ay"]))
        )
    return out


def _seated(c, name: str, where: tuple, i: int, **how) -> None:
    """Drawing i of him sitting, his seat where the first drawing has it: where = the place of
    the first drawing's feet on the study, and a px of the drawings."""
    x, y, k = where
    dx, dy = _seat_shift(name)[i]
    _shown(dabs.soft_strip(name, 3), c, x + dx * k, y + dy * k, k, i, **how)


# ---- the train -------------------------------------------------------------------------------
ROOF, WHEELS = 5.0, 409.0  # the rows of its drawing where its roof begins and its wheels end
OPEN = (845.0, 1028.0, 104.0, 229.0)  # the open window in its drawing: from x to x, from y to y


@cache
def _train_drawn(more: int) -> np.ndarray:
    """The train as it was drawn (RGBA): its rear end with five windows, then six more windows,
    and those six again `more` times, joined where they were cut."""
    meta = json.loads((dabs.STRIPS / "sta_train.json").read_text())
    sheet = np.asarray(Image.open(dabs.STRIPS / "sta_train.png").convert("RGBA"))
    base = max(f["ay"] for f in meta["frames"])
    tall = max(round(base - f["ay"]) + f["h"] for f in meta["frames"])
    parts = []
    for f in meta["frames"]:
        cell = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
        xs = np.flatnonzero((cell[..., 3] > 128).sum(0) > 0.5 * f["h"])
        cell = cell[:, xs.min() : xs.max() + 1]
        up = round(base - f["ay"])
        parts.append(np.pad(cell, ((up, tall - f["h"] - up), (0, 0), (0, 0))))
    return np.concatenate([parts[0]] + [parts[1]] * (1 + more), axis=1)


@cache
def _train(k: float, more: int = 0) -> tuple:
    """The train painted for a place where a px of its drawing is k px of the study: the image,
    and the same drawn out a little along its way (for when it runs)."""
    drawn = _train_drawn(more)
    inside = drawn[..., 3] > 128
    rgb = drawn[..., :3].astype(np.float32)
    rgb[~inside] = rgb[inside].mean(0)
    name = f"train_{round(k * 1000)}_{more}"
    p = cut_out(name, rgb.astype(np.uint8), inside, wide=round(drawn.shape[1] * k * F), dab=1.0)
    still = dabs.rgba_image(p.canvas, p.alpha)
    pre = np.dstack([p.canvas, p.alpha]).astype(np.float32)
    pre[..., :3] *= pre[..., 3:] / 255.0
    pre = cv2.GaussianBlur(pre, (0, 0), sigmaX=7.0 * F, sigmaY=0.5)
    a = np.maximum(pre[..., 3:], 1.0)
    run = dabs.rgba_image(
        (pre[..., :3] * 255.0 / a).clip(0, 255).astype(np.uint8), pre[..., 3].astype(np.uint8)
    )
    return still, run


def _train_at(c, x: float, rail: float, k: float, speed: float, more: int = 0):
    """The train with its rear end at x and its wheels on the rail at height rail (study px),
    going at speed study px a second: the faster, the more it is drawn out."""
    still, run = _train(k, more)
    top = (rail - WHEELS * k) * F
    c.drawImage(still, x * F, top, CUBIC)
    a = min(1.0, speed * k / 1400.0)
    if a > 0.02:
        c.drawImage(run, x * F, top, CUBIC, skia.Paint(Alphaf=a))


# ---- 127.53: the platform -----------------------------------------------------------------------
# (The first cut of this shot was version 8's picture made to move: his grandmother close and
# large, cut at the hips. The owner found her body's proportions and her movement stiff, and so
# they were: a great head on a trunk that turned in one piece. She is drawn whole now, as her
# model sheet has her, standing on the platform; and he leans out of his window with a body of
# his own size, not a head that fills it.)
T_ROLL, PULL = 127.2, 215.0  # when the train begins to roll, and how it gathers way (px/s/s)
STA_K, STA_RAIL = 1.559, 815.0  # a px of the train's drawing on the platform's study; its rail
TAIL = -309.0  # where its rear end stands before it rolls (his window where the study has it)
GMA_AT, GMA_K = (480.0, 934.0), 1.1  # where she stands on the platform; her drawings' size
LAMP_BOX = (1690, 80, 1920, 965)  # the lamp post on the study that has it


def _travel(t: float) -> tuple:
    """How far the train has rolled at t, and how fast it goes (study px, px a second)."""
    tau = max(0.0, t - T_ROLL)
    return 0.5 * PULL * tau * tau, PULL * tau


@cache
def _lamp() -> skia.Image:
    """The platform's lamp post alone: it stands on this side of the track, so the train passes
    behind it. Its shape is what the study with the lamp (road_sta_b) has that the same study
    without it (sta_bg, an edit by codex) has not; the cut is by colour (GrabCut) begun from
    that difference, as for the boy at the school gate."""
    a = motif("road_sta_b")
    b = cv2.resize(motif("sta_bg"), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    k = a.shape[1] / 1920.0
    x0, y0, x1, y1 = (round(v * k) for v in LAMP_BOX)
    box = (slice(y0, y1), slice(x0, x1))
    lab_a, lab_b = (to_oklab(m[box].astype(np.float32) / 255) for m in (a, b))
    d = ndimage.gaussian_filter(np.sqrt(((lab_a - lab_b) ** 2).sum(-1)), 1.5)
    seed = np.full(d.shape, cv2.GC_PR_BGD, np.uint8)
    seed[d > 0.10] = cv2.GC_PR_FGD
    seed[ndimage.binary_erosion(d > 0.20, iterations=2)] = cv2.GC_FGD
    seed[~ndimage.binary_dilation(d > 0.06, iterations=4)] = cv2.GC_BGD
    cv2.setRNGSeed(7)
    models = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(
        np.ascontiguousarray(a[box][..., ::-1]), seed, None, *models, 10, cv2.GC_INIT_WITH_MASK
    )
    got = ndimage.binary_opening((seed == 1) | (seed == 3), iterations=1)
    parts, n = ndimage.label(got)
    sizes = ndimage.sum(got, parts, range(1, n + 1))
    got = np.isin(parts, 1 + np.flatnonzero(sizes > 0.004 * got.size))
    mask = np.zeros(a.shape[:2], bool)
    mask[box] = ndimage.binary_fill_holes(got)
    p = cut_out("sta_lamp", a, mask, wide=WIDE, dab=1.0, seed=64)
    return dabs.rgba_image(p.canvas, p.alpha)


# He at his window is ONE drawing (sixteen drawings of the wave were tried twice, and he
# writhed), and what waves is his whole arm (dabs.Rig): the upper arm from the shoulder, the
# forearm after it from the elbow, the hand after that from the wrist, his head leaning with
# it, and all of him leaning further out of the window, back toward her, as the train takes
# him away. (It was his forearm alone, ticking from side to side at one pace on a body that did
# not move: the owner, 2026-12-09: not natural.) The pieces, in the drawing's own px:
WAVER = 8  # which drawing of bx/art/sprites/car_wave16b: his arm stretched up and out
SHOULDER, ELBOW, WRIST, NECK = (100.0, 148.0), (66.0, 102.0), (41.0, 64.0), (146.0, 138.0)
# (each piece reaches well out into the empty ground on its free sides and well into its
# neighbour at its joint: the body is cut a little short of every piece, and a piece drawn to
# the arm's own outline left that outline standing in the air when the arm swung away)
UPPER = [(40, 96), (66, 82), (86, 94), (98, 108), (106, 122), (112, 134), (114, 150), (110, 164),
         (92, 182), (74, 176), (58, 150), (46, 124)]  # fmt: skip
FORE = [(16, 60), (34, 50), (58, 46), (70, 66), (86, 92), (80, 116), (60, 128), (40, 112),
        (22, 88)]  # fmt: skip
HAND = [(-8, -8), (70, -8), (70, 44), (60, 66), (52, 74), (26, 78), (-8, 50)]
HEAD = [(80, -8), (214, -8), (214, 118), (192, 140), (162, 152), (130, 148), (118, 136),
        (109, 120), (106, 100), (88, 92), (82, 74)]  # fmt: skip
WAVER_K = 0.72
LEANS = (-2.0, -9.0)  # degrees he leans out, toward her, as the shot begins and as he leaves it


@cache
def _waver_drawn() -> dabs.Rig:
    return dabs.Rig(
        "car_wave16b", WAVER,
        [
            ([UPPER, dabs.round_of(SHOULDER, 20.0)], SHOULDER, None),
            ([FORE, dabs.round_of(ELBOW, 16.0)], ELBOW, 0),
            (HAND, WRIST, 1),
            (HEAD, NECK, None),
        ],
        seam=3.0,
    )  # fmt: skip


def _beats(t: float) -> float:
    """Beats of the recording since the bar the chorus begins on."""
    return (t - 127.5272) / BEAT


def _waver(c, t: float, tail: float) -> None:
    """He leans out of his open window and waves to her with his whole arm, a wave to a beat:
    wide and eager while she is near, the arm swinging out from the shoulder and the forearm
    and the hand following a little late; slower and stretched further out as the train takes
    him away. He leans out after her, more and more. The sill cuts him at the waist; his arm
    and his head are outside the carriage."""
    x0, x1, y0, y1 = OPEN
    left, right = (tail + x0 * STA_K) * F, (tail + x1 * STA_K) * F
    top = (STA_RAIL - (WHEELS - y0) * STA_K) * F
    sill = (STA_RAIL - (WHEELS - y1) * STA_K) * F
    far = ease(seg(t, 127.6, 129.8))  # how far he has been taken from her
    b = _beats(t)
    # (no two waves quite alike, and a little smaller as he goes)
    swing = math.sin(TAU * b) * (1.0 - 0.25 * far) * (1.0 + 0.22 * math.sin(TAU * b / 3.3 + 1.0))
    late, later = math.sin(TAU * b - 0.9), math.sin(TAU * b - 1.7)
    arm = -8.0 - 6.0 * far + 13.0 * swing  # the upper arm about the shoulder
    fore = 2.0 + 11.0 * late  # the forearm about the elbow, after it
    hand = 13.0 * later  # the hand about the wrist, after that
    head = -3.0 - 3.0 * far + 2.0 * math.sin(TAU * b - 0.5)
    lean = lerp(LEANS[0], LEANS[1], far) + 1.2 * swing
    mid = (left + right) / 2 + 14 * F
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(left - 110 * F, top - 90 * F, right, sill))
    c.rotate(lean, mid, sill)
    _waver_drawn().draw(c, mid, sill, WAVER_K * F, [arm, fore, hand, head])
    c.restore()


# She waves as an old woman waves: her hand up beside her face, the forearm and the loose hand
# going quickly from side to side (dabs.Swing on ONE drawing: the first of gma_rest16 in which
# she stands on her heels), she leaning after the train, more as it goes. (She was sixteen
# drawings in a loop, three frames each: every second and a half the same great stretch up
# onto her toes, like an exercise: the owner, 2026-12-09: not natural.) When its last carriage
# has passed her the wave slows and stops with the hand still up; then the arm comes down, her
# hand to her chest, and she looks after it (gma_rest16's own drawings, from that one on).
GMA_HAND = [(154, 50), (200, 50), (200, 98), (184, 107), (160, 106), (154, 96)]
GMA_SLEEVE = [(157, 99), (183, 104), (187, 128), (184, 150), (175, 165), (160, 168), (150, 160),
              (150, 128)]  # fmt: skip
GMA_GONE = [(154, 50), (200, 50), (200, 98), (184, 107), (187, 128), (184, 148), (172, 156),
            (156, 152), (150, 128), (154, 96)]  # fmt: skip
GMA_WRIST, GMA_ELBOW = (170.0, 103.0), (165.0, 158.0)
GMA_STANDS = 3  # the drawing of gma_rest16 she waves in
T_STILL = 130.3  # her hand is up and still: the train's end has passed her
T_DOWN = 130.85  # it begins to come down
LOWERS = 0.085  # seconds to a drawing as it comes down


@cache
def _gma_drawn() -> dabs.Swing:
    return dabs.Swing("gma_rest16", GMA_STANDS, GMA_HAND, GMA_SLEEVE, GMA_GONE, GMA_WRIST,
                      GMA_ELBOW)  # fmt: skip


def _grandma(c, t: float) -> None:
    x, y = GMA_AT
    dabs.shadow(c, x * F, (y + 3) * F, 150 * F, 0.30)
    # she leans after the train as it goes, and comes back onto her heels when it has gone
    lean = 2.6 * ease(seg(t, 127.2, 129.6)) * (1.0 - ease(seg(t, T_DOWN, T_DOWN + 0.9)))
    c.save()
    c.rotate(lean, x * F, y * F)
    if t < T_DOWN:
        # a wave to a beat, a third of a beat after his, no two quite alike; wider as his
        # window goes from her; smaller and smaller, and still, as the last carriage passes
        b = _beats(t) - 0.33
        wide = lerp(7.0, 10.0, ease(seg(t, 128.4, 129.4))) * (1.0 + 0.2 * math.sin(TAU * b / 2.7))
        going = 1.0 - ease(seg(t, 129.5, T_STILL))
        arm = going * (4.0 + wide * math.sin(TAU * b))
        _gma_drawn().draw(c, x * F, y * F, GMA_K * F, arm, going * 12.0 * math.sin(TAU * b - 0.9))
    else:
        i = min(15, GMA_STANDS + int((t - T_DOWN) / LOWERS + 1e-6))
        _shown(dabs.soft_strip("gma_rest16"), c, x, y, GMA_K, i, detail=3)
    c.restore()


def _platform(c, t, shot):
    # the evening wind in the bank beyond the track and in the tree (the train covers them)
    sway(c, t, shot, key="bank", rule=greens(0.50, 0.70), n=1500, amp=5.0, period=2.3)
    sway(c, t, shot, key="tree", rule=greens(0.0, 0.42), n=700, amp=3.0, period=3.1)
    gone, speed = _travel(t)
    _train_at(c, TAIL + gone, STA_RAIL, STA_K, speed)
    _waver(c, t, TAIL + gone)
    c.drawImage(_lamp(), 0, 0, CUBIC)
    glow(c, 1778 * F, 178 * F, 150 * F, (1.0, 0.82, 0.50), 0.30)
    _grandma(c, t)


def _platform_ready() -> None:
    _train(STA_K), _lamp(), _waver_drawn(), _gma_drawn()
    dabs.soft_strip("gma_rest16")


# ---- 131.97: the country through the train's window ------------------------------------------
T_WIN = 131.97
KEEPS_UP = 0.6  # for so long the child keeps up with the train
PACE, GAIN = 330.0, 115.0  # the near land's speed past the window when the shot begins (canvas
#                            px a second: the child's own pace), and how the train gathers way
# He, at the window (seat_window16: codex's sixteen drawings, seen from behind his shoulder,
# turned to the glass). He was drawn from the side, bolt upright, facing along the carriage,
# and "touched the glass" by holding a flat hand up before his face: a window that was not
# where his hand was (the owner, 2026-12-08: the scene is good, the way he moves is very odd).
# Now he sits slumped, looking out; sees the child; leans to the window and lays his palm on
# it; his head follows the child back along the glass as far as it can; and when the child is
# gone his fingers close, the hand slides down, and he sits with his head bowed.
AT_WINDOW = "seat_window16"
LOOKS_OUT = (
    (131.97, 0), (132.55, 1), (132.95, 2), (133.15, 3), (133.35, 4), (133.50, 5), (133.65, 6),
    (133.85, 7), (134.25, 8), (134.70, 9), (135.15, 10), (135.60, 11), (136.10, 12),
    (136.50, 13), (136.80, 14), (137.05, 15),
)  # fmt: skip
SEAT = (1330.0, 1010.0, 1.72)  # where his feet stand on the carriage's study; his drawings' size
# the window's glass on the carriage's canvas (parts of it), cut round the flask on the table;
# the curtain that hangs over its left end and the window's bars are painted again on top
GLASS = [
    (0.142, 0.158), (0.686, 0.158), (0.690, 0.520), (0.449, 0.520), (0.449, 0.462),
    (0.412, 0.462), (0.412, 0.520), (0.142, 0.520),
]  # fmt: skip
CURTAIN = [
    (0.08, 0.08), (0.183, 0.08), (0.184, 0.158), (0.172, 0.20), (0.150, 0.30), (0.136, 0.365),
    (0.147, 0.42), (0.157, 0.50), (0.160, 0.56), (0.08, 0.56),
]  # fmt: skip
BARS = [
    [(0.14, 0.322), (0.70, 0.322), (0.70, 0.340), (0.14, 0.340)],
    [(0.402, 0.15), (0.417, 0.15), (0.417, 0.33), (0.402, 0.33)],
]
SEAM = 0.615  # on the country's study: where the near field begins


def _parts(pts) -> list:
    return [(fx * WIDE, fy * TALL) for fx, fy in pts]


def country_motif() -> np.ndarray:
    return wider(motif("road_country_calm"), 0.9, 0.9)


country_motif.rev = 3


def country() -> Painting:
    """The country the train crosses, carried on to both sides, for the window to slide over."""
    return painted(
        "country", country_motif, wide=round(WIDE * 2.8), tall=TALL, dab=1.0, sweep=(1.0, 0.1),
        seed=4,
    )  # fmt: skip


def _stream(c, land: skia.Image, s: float, x0: float, top: float, gone: float) -> None:
    """The land going by: laid end to end with its own mirror image, so that it never runs out
    and has no seam. (It ran out once, before the shot was over.)"""
    wide = land.width() * s
    x = x0 - gone % (2 * wide)
    for _ in range(2):
        c.save()
        c.translate(x, top)
        c.scale(s, s)
        c.drawImage(land, 0, 0, CUBIC)
        c.restore()
        c.save()
        c.translate(x + 2 * wide, top)
        c.scale(-s, s)
        c.drawImage(land, 0, 0, CUBIC)
        c.restore()
        x += 2 * wide


def _window(c, t, shot):
    land = canvas_image(country())
    x0, y0, x1, y1 = 0.14 * WIDE, 0.150 * TALL, 0.70 * WIDE, 0.525 * TALL
    s = (y1 - y0) / (0.72 * TALL)  # the study's rows 0.14 to 0.86 fill the glass
    top = y0 - 0.14 * TALL * s
    seam = top + SEAM * TALL * s
    tau = t - T_WIN
    behind = max(0.0, tau - KEEPS_UP)
    lost = 0.5 * GAIN * behind * behind  # how far the child has fallen behind the window
    gone = 300.0 + PACE * tau + lost  # how far the near land has gone by
    glass = skia.Path()
    glass.addPoly([skia.Point(x, y) for x, y in _parts(GLASS)], True)
    c.save()
    c.clipPath(glass, skia.ClipOp.kIntersect, True)
    for clip, part in (((x0, y0, x1, seam), 0.15), ((x0, seam, x1, y1), 1.0)):
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(*clip))
        _stream(c, land, s, x0, top, part * gone)
        c.restore()
    # a ridge between two paddies, and on it the child he was, running after the train: sixteen
    # drawings to two strides, two frames each
    ry = seam + 0.52 * (y1 - seam)
    dabs.dab(c, x0, ry + 3, x1, ry + 1, 9.0, (0.60, 0.52, 0.36), 4, 0.9)
    dabs.soft_strip("boy_run16").draw(
        c, x0 + 0.80 * (x1 - x0) - lost, ry, 190.0, dabs.stepped(t, T_WIN, 2, 16),
        tint=EVENING,
    )  # fmt: skip
    sheen = skia.GradientShader.MakeLinear(
        [skia.Point(x0, y0), skia.Point(x1, y1)],
        [
            skia.Color(255, 250, 235, 46),
            skia.Color(255, 250, 235, 0),
            skia.Color(255, 250, 235, 24),
        ],
        [0.0, 0.45, 1.0],
    )
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), skia.Paint(Shader=sheen, BlendMode=SCREEN))
    c.restore()
    img = canvas_image(shot.state(t)[1])
    for bar in BARS + [CURTAIN]:
        front(c, img, _parts(bar))
    _seated(c, AT_WINDOW, SEAT, drawing_at(t, LOOKS_OUT))


def _window_ready() -> None:
    country(), dabs.soft_strip("boy_run16"), dabs.soft_strip(AT_WINDOW, 3)


def _sway_of_car(t: float) -> tuple:
    """The carriage on its rails: a slow roll, in canvas px."""
    return 2.2 * math.sin(2 * math.pi * 1.3 * t), 1.6 * math.sin(2 * math.pi * 2.1 * t + 1.0)


def _win_cam(t, shot, w, h):
    u = (t - shot.t0) / (shot.t1 - shot.t0)
    dx, dy = _sway_of_car(t)
    return Cam(lerp(0.48, 0.47, u) * w + dx, lerp(0.46, 0.45, u) * h + dy, lerp(0.94, 0.88, u) * w)


# ---- 137.29: the child watches the train go ------------------------------------------------
T_FIELD = 137.29
FIELD_K, FIELD_RAIL = 0.376, 634.0  # the train's drawing on the field's study; its rail
PORTAL = 1558.0  # where the track runs into the hill
FIELD_PACE, FIELD_TAIL = 456.0, 55.0  # the train's speed there; its rear end as the shot begins
CHILD = (600.0, 866.0, 330.0)  # where he stands on the path, and how tall


def _watching(c, t, shot):
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, 0, PORTAL * F, TALL))  # the hill takes it
    tail = FIELD_TAIL + FIELD_PACE * (t - T_FIELD)
    _train_at(c, tail, FIELD_RAIL, FIELD_K, FIELD_PACE, more=1)
    c.restore()
    sway(
        c, t, shot, rule=grass_rule(shot, 0.61), n=6000, amp=12.0, period=1.6, wave=560.0,
        lean=(-1.0, 0.25), every=2.6, near=lambda y: np.clip((y - 760.0) / 600.0, 0.3, 1.0),
    )  # fmt: skip
    # he has stopped: sixteen drawings of the wind in his shirt and his hat, three frames each
    x, y, tall = CHILD
    dabs.soft_strip("child_watch16").draw(
        c, x * F, y * F, tall * F, dabs.stepped(t, T_FIELD, 3, 16), tint=EVENING
    )


def _watching_ready() -> None:
    _train(FIELD_K, 1), dabs.soft_strip("child_watch16")


# ---- 140.86: the tunnel -------------------------------------------------------------------------
T_TUN = 140.8606
T_TOUCH = 143.0828  # his palm is on the glass: a bar's first beat
T_BOW = 144.1939  # his head goes down
SITS = (1285.0, 1125.0, 1.85)  # where his feet would stand under the frame; his drawings' size
IN_TUNNEL = (
    (T_TUN, 15), (141.6, 14), (142.0, 2), (142.30, 3), (142.50, 4), (142.65, 5), (142.80, 6),
    (142.95, 7), (T_TOUCH, 8), (143.6, 9), (T_BOW, 12), (144.55, 13), (144.95, 14), (145.40, 15),
)  # fmt: skip
FACE = (940.0, 680.0)  # where the face in the glass rests: the middle of its lower edge
DARK = [  # the black glass on the tunnel's study, clear of the curtain
    (135, 205), (1235, 205), (1272, 240), (1272, 640), (1235, 675), (85, 675), (60, 560),
    (25, 470), (30, 445), (70, 420), (105, 300),
]  # fmt: skip
IN_FRONT = [  # what stands before the glass: its bars and the flask
    [(20, 412), (1282, 412), (1282, 443), (20, 443)],
    [(625, 198), (647, 198), (647, 416), (625, 416)],
    [(661, 597), (712, 597), (718, 612), (718, 682), (655, 682), (655, 612)],
]


def _tunnel(c, t, shot):
    """A lamp of the tunnel goes by on every beat: a bar of warm light across the black glass
    and a breath of it in the carriage. In the glass, level with his face, the child looks back
    at him and smiles; he reaches out; and when his palm is on the glass, under the lamp that
    passes then, the face in it is his own."""
    glass = skia.Path()
    glass.addPoly([skia.Point(x, y) for x, y in _poly(DARK)], True)
    c.save()
    c.clipPath(glass, skia.ClipOp.kIntersect, True)
    come = ease(seg(t, T_TUN, T_TUN + 0.6))
    if t < T_TOUCH + 0.07:
        st, i, tall = dabs.soft_strip("road_boy_refl"), int(t >= 142.0), 236.0
    else:
        st, i, tall = dabs.soft_strip("road_refl"), int(t >= T_BOW + 0.3), 226.0
    st.draw(
        c, FACE[0] * F, FACE[1] * F, tall * F, (i + 0.5) / st.n, loop=False, ground=False,
        alpha=0.28 * come, tint=(1.0, 0.86, 0.70),
    )  # fmt: skip
    k = (t - BEAT0) / BEAT
    u = k - math.floor(k)
    lit = 0.0
    if u < 0.5:
        x = lerp(0.70, 0.02, u / 0.5) * WIDE
        lit = math.sin(math.pi * u / 0.5)
        sh = skia.GradientShader.MakeLinear(
            [skia.Point(x - 190, 0), skia.Point(x + 190, 0)],
            [
                skia.Color(255, 200, 120, 0),
                skia.Color(255, 214, 140, int(150 * lit)),
                skia.Color(255, 200, 120, 0),
            ],
        )
        c.drawRect(
            skia.Rect.MakeLTRB(x - 190, 0, x + 190, TALL), skia.Paint(Shader=sh, BlendMode=SCREEN)
        )
    c.restore()
    img = canvas_image(shot.state(t)[1])
    for piece in IN_FRONT:
        front(c, img, _poly(piece))
    if lit:
        glow(c, lerp(0.70, 0.02, u / 0.5) * WIDE, 0.62 * TALL, 620, (1.0, 0.78, 0.45), 0.10 * lit)
    # he (the same drawings as at the window before): still, his head bowed; he looks up at the
    # face in the glass; his hand goes out to it (it is there at T_TOUCH) and he leans close;
    # then his fingers close, the hand comes away, and his head bows
    _seated(c, AT_WINDOW, SITS, drawing_at(t, IN_TUNNEL), tint=(0.86, 0.74, 0.62))


def _tunnel_ready() -> None:
    dabs.soft_strip("road_boy_refl"), dabs.soft_strip("road_refl")
    dabs.soft_strip(AT_WINDOW, 3)


def _tunnel_light(fr, t, shot):
    wash(fr.c, (1.0, 0.98, 0.93), 0.97 * ease(seg(t, 146.25, 147.45)), mode=SCREEN)


def _tun_cam(t, shot, w, h):
    u = (t - shot.t0) / (shot.t1 - shot.t0)
    dx, dy = _sway_of_car(t)
    return Cam(lerp(0.48, 0.52, u) * w + dx, 0.47 * h + dy, lerp(0.94, 0.86, u) * w)


SHOTS = [
    Tab(
        127.5272,
        "station2",
        ("sta_bg",),
        cam=((0.5, 0.5, 1.0), (0.47, 0.525, 0.92)),
        over=_platform,
        also=_platform_ready,
        flat=True,
    ),
    Tab(T_WIN, "trainwin", ("win_bg",), cam=_win_cam, over=_window, also=_window_ready, flat=True),
    Tab(
        T_FIELD,
        "watching",
        ("tun_field_eve",),
        cam=((0.47, 0.5, 0.94), (0.53, 0.5, 0.94)),
        over=_watching,
        also=_watching_ready,
        flat=True,
    ),
    Tab(
        T_TUN,
        "tunnel",
        ("tun_bg",),
        cam=_tun_cam,
        sweep=(-1.0, 0.05),
        over=_tunnel,
        lit=_tunnel_light,
        also=_tunnel_ready,
        flat=True,
    ),
]
