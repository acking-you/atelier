"""The two of them running side on (segment 6): the boy and the man, to the left, one drawing a
frame. Their bodies are codex's, one picture a pose painted over our pose guide (bx/pose.py
side_runner) and laid as painted; their swinging arms are ours.

Codex drew the arms of every pose its own way, and played one drawing a frame they jumped about
(the owner, 2026-12-06: the hands flash). So the bodies were drawn again without the swinging
arms (the boy's without either arm and without the stub of a sleeve, the man's without his free
arm: his near hand holds the hat to his ribs), and a swinging arm is one drawing of the arm alone,
hanging (arm_boy, arm_man; arm_man_open with the hand open), cut at the elbow and turned about the
shoulder and the elbow at every frame by the guide's own swing, which the legs were drawn to: back
as the leg of its side strikes ahead, the forearm bent up and forward. Where the shoulder is in
each body drawing is found by matching that drawing's collar against the first drawing's.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from functools import cache

import cv2
import numpy as np
import skia
from PIL import Image

from . import dabs
from .acting import K
from .stage import BAR, WIDE, H

FPS = 30
VIEW = 0.70 * WIDE  # canvas px across the frame while they run
BAND = VIEW * 9 / 16 * (1 - 2 * BAR / H)  # and how high the picture band is
MAN_H, BOY_H = 189.0 * K, 138.0 * K  # their running heights (the man as he stands in the field)
# one drawing a frame: the boy's stride pair is 16 drawings, the man's 24. From one drawing to the
# next a foot on the ground goes back under the body by a part of the standing height, measured
# on the drawings and evened out by their nudges (0.0773 the boy's, 0.0560 the man's): the ground
# goes by that fast, and each one runs that fast over it; the boy a hair faster
BOY_N, MAN_N = 16, 24
V_BOY = 0.0773 * BOY_H * FPS
V_MAN = 0.0560 * MAN_H * FPS
FAR = (0.87, 0.86, 0.91)  # an arm behind the body, in its shadow


@dataclass(frozen=True)
class Arm:
    """One arm drawn alone, hanging (anchor "origin"); its joints in its own px, the round of the
    elbow (a radius), and how long it is from the shoulder joint to the end of the fist."""

    name: str
    shoulder: tuple
    elbow: tuple
    cap: float
    long: float
    ball: float = 62.0  # the round of the top about the shoulder joint


@dataclass(frozen=True)
class Runner:
    """A body strip, n drawings a stride pair; where the swinging arm's shoulder is in drawing 0
    (its px) and a box round the collar to find it by in the others; the arms that swing (near:
    drawn over the body; far: under it), how long they are in the body's px, and the drawing a
    frame's offset into the cycle."""

    body: str
    n: int
    shoulder: tuple
    collar: tuple
    near: Arm | None
    far: Arm | None
    reach: Arm | None  # the far arm with its hand open, held out
    long: float
    step: int
    swing: float = 0.75  # the guide's swing either way of hanging (radians)
    bend: float = 95.0  # how far the forearm is bent up from the upper arm (degrees)


BOY_ARM = Arm("arm_boy", (113.0, 95.0), (97.0, 430.0), 54.0, 671.0)
MAN_ARM = Arm("arm_man", (113.0, 100.0), (98.0, 430.0), 53.0, 735.0)
MAN_OPEN = Arm("arm_man_open", (113.0, 100.0), (98.0, 430.0), 53.0, 735.0)
BOY = Runner("run5_boy", BOY_N, (176.0, 262.0), (130, 186, 250, 262), BOY_ARM, BOY_ARM, None,
             210.0, 5)  # fmt: skip
MAN = Runner(
    "run4_man",
    MAN_N,
    (186.0, 200.0),
    (110, 150, 262, 262),
    None,
    MAN_ARM,
    MAN_OPEN,
    262.0,
    11,
    swing=0.58,
    bend=84.0,
)  # fmt: skip  (a hat held: he runs less wildly)


def drawing(r: Runner, t: float) -> int:
    """Which drawing of the stride pair is shown at t: one a frame."""
    return (round(t * FPS) + r.step) % r.n


def phase(r: Runner, t: float) -> float:
    """The phase for Strip.draw."""
    return (drawing(r, t) + 0.5) / r.n


@cache
def _frames(name: str) -> tuple:
    meta = json.loads((dabs.STRIPS / f"{name}.json").read_text())
    return float(meta["stand"]), tuple(meta["frames"])


@cache
def _shoulders(r: Runner) -> tuple:
    """Where the shoulder is in each body drawing (its px): its collar matched to drawing 0's."""
    _, frames = _frames(r.body)
    sheet = np.asarray(Image.open(dabs.STRIPS / f"{r.body}.png").convert("RGBA"), np.float32)

    def cell(f) -> np.ndarray:
        c = sheet[f["y"] : f["y"] + f["h"], f["x"] : f["x"] + f["w"]]
        a = c[..., 3:] / 255
        return np.ascontiguousarray(c[..., :3] * a + 128.0 * (1 - a))

    x0, y0, x1, y1 = r.collar
    tpl = cell(frames[0])[y0:y1, x0:x1]
    out = []
    for f in frames[: r.n]:
        hit = cv2.matchTemplate(cell(f), tpl, cv2.TM_CCOEFF_NORMED)
        _, _, _, (mx, my) = cv2.minMaxLoc(hit)
        out.append((r.shoulder[0] + mx - x0, r.shoulder[1] + my - y0))
    return tuple(out)


def _pieces(a: Arm) -> list:
    """The upper arm, its top a round about the shoulder joint (so that the sleeve does not stand
    out of the body's outline as it turns), and the forearm; each with the whole round of the
    elbow."""
    ex, ey = a.elbow
    sx, sy = a.shoulder
    half = [(ex + a.cap * math.cos(u), ey + a.cap * math.sin(u))
            for u in np.linspace(0.0, math.pi, 13)]  # fmt: skip
    top = [(sx + a.ball * math.cos(u), sy - a.ball * math.sin(u))
           for u in np.linspace(math.pi, 0.0, 13)]  # fmt: skip
    upper = [(-40.0, sy), *top, (400.0, sy), (400.0, ey), *half, (-40.0, ey)]
    lower = [(-40.0, ey), (ex - a.cap, ey)]
    lower += [(ex + a.cap * math.cos(u), ey - a.cap * math.sin(u))
              for u in np.linspace(math.pi, 0.0, 13)]  # fmt: skip
    lower += [(400.0, ey), (400.0, 2000.0), (-40.0, 2000.0)]
    return [(upper, a.shoulder, None), (lower, a.elbow, 0)]


@cache
def _rig(a: Arm, detail: int, stand: float) -> dabs.Rig:
    return dabs.Rig(a.name, 0, _pieces(a), up=1, fine=True, detail=detail, stand=stand)


def _swing(r: Runner, p: float) -> tuple:
    """The guide's arm at phase p of its own leg: how far the upper arm is turned forward from
    hanging, and the forearm up from it (degrees)."""
    fwd = -math.cos(2 * math.pi * p)
    return math.degrees(r.swing * fwd), r.bend + 8.0 * fwd


def _arm(c, r: Runner, a: Arm, at: tuple, k: float, turns: tuple, tint, detail: int) -> None:
    """The arm a with its shoulder at canvas px at, the body's px k canvas px."""
    stand, frames = _frames(a.name)
    f = frames[0]
    s = r.long / a.long  # its px in the body's
    ka = k * s
    body_stand = _frames(r.body)[0]
    rig = _rig(a, detail, body_stand / s)
    x = at[0] - ka * (a.shoulder[0] - f["ax"])
    y = at[1] - ka * (a.shoulder[1] - f["ay"])
    rig.draw(c, x, y, ka, list(turns), body=False, tint=tint)


def draw(c: skia.Canvas, r: Runner, t: float, x: float, feet: float, h: float, tint,
         reach: float = 0.0, start: tuple | None = None) -> None:  # fmt: skip
    """The runner r at t, h canvas px tall, his feet at (x, feet): the far arm under the body, the
    near arm over it. reach (0..1): the far arm leaves its swing and is held out ahead, the hand
    open (the man, to the one he cannot reach). start (t0, i0): the run begins at t0 on drawing
    i0 (a run that sets off from a pose of its own)."""
    i = drawing(r, t) if start is None else (start[1] + round((t - start[0]) * FPS)) % r.n
    pose(c, r, i, i / r.n, x, feet, h, tint, reach)


def pose(c: skia.Canvas, r: Runner, i: int, p: float, x: float, feet: float, h: float, tint,
         reach: float = 0.0, detail: int | None = None) -> None:  # fmt: skip
    """Drawing i of r's body, its feet at (x, feet), h canvas px tall, the near arm at phase p of
    its swing (0: as far back as it goes) and the far arm half a swing from it (a walk too: its
    own drawings, its own beat). detail: the brush, for a figure that must be read closely."""
    stand, frames = _frames(r.body)
    f = frames[i]
    k = h / stand
    sx, sy = _shoulders(r)[i]
    at = (x + k * (sx - round(f["ax"])), feet + k * (sy - round(f["ay"])))
    body_detail = detail
    detail = detail or (3 if dabs.Strip.TIERS[3] * h >= dabs.Strip.FINEST_PX else 2)
    dark = tuple(u * v for u, v in zip(tint, FAR))
    if r.far is not None:
        up, bend = _swing(r, p + 0.5)
        arm = r.far
        if reach > 0.0:
            u = reach * reach * (3 - 2 * reach)
            up, bend = up + (72.0 - up) * u, bend + (14.0 - bend) * u
            if reach > 0.35 and r.reach is not None:
                arm = r.reach
        back = (at[0] + 6.0 * k, at[1] - 2.0 * k) if r.near is not None else at
        _arm(c, r, arm, back, k, (up, bend), dark, detail)
    dabs.soft_strip(r.body, 1, True).draw(c, x, feet, h, (i + 0.5) / r.n, tint=tint,
                                          detail=body_detail)  # fmt: skip
    if r.near is not None:
        _arm(c, r, r.near, at, k, _swing(r, p), tint, detail)


def ready(r: Runner) -> None:
    """Paint a body and its arms before the frames need them."""
    dabs.soft_strip(r.body, 1, True)
    _shoulders(r)
    stand = _frames(r.body)[0]
    for a in {r.near, r.far, r.reach} - {None}:
        for detail in (2, 3):
            _rig(a, detail, stand * a.long / r.long)


def prepare() -> None:
    for r in (BOY, MAN):
        ready(r)
