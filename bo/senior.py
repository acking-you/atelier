"""The last school years, 96.12 to 109.75 and 118.64 to 127.53: basketball at sunset, the bicycles
on the river road, the child who stands on the road behind him (LRC 32); and, after the
examination (bo/exam.py), the papers thrown out of the windows into the sky.

What moves here is drawn animation (bx/art/sprites: sixteen drawings to a cycle), painted in the
film's dabs without its ink line, on places painted from studies; measures are in px of a study
drawn 1920 wide.
"""

from __future__ import annotations

import math
from functools import cache

import numpy as np
import skia

from mv.engine.prims import hash01

from . import air, dabs
from .acting import acted, drawing_at, finished
from .paint import Painting, painted
from .scene import Take
from .stage import (
    CUBIC,
    TALL,
    WIDE,
    Cam,
    canvas_image,
    ease,
    emptied,
    lerp,
    motif,
    seg,
    stack,
)
from .tableau import Scene, Tab, view

F = WIDE / 1920.0


def _f(x: float, y: float) -> tuple:
    return x * F, y * F


def _canvas(name: str, study: str, seed: int) -> Painting:
    return painted(name, motif(study), seed=seed, wide=WIDE)


def _once(t: float, t0: float, frames: int, n: int) -> int:
    """Which drawing of an action of n drawings stands at t, each held so many frames from t0."""
    return int(min(n - 1, max(0, math.floor((t - t0) * 30 / frames + 1e-6))))


# ---- 96.12: the ranking on the wall (LRC 30) -------------------------------------------------
# The line calls on fate, and what fate is at seventeen in a county-town school is a list: the
# examination ranking pasted along the corridor wall, sheet after sheet of names, taller than he
# is. (Here the two of them played basketball at sunset, which had nothing to do with the line:
# the owner, 2026-12-08.) Everyone has gone; he comes to it alone, looks up, runs his finger
# down a sheet until it stops at his own name, lays his hand flat there, bows his head to the
# wall, and straightens with his fist closed (rank_him16, seen from behind: codex's sixteen
# drawings). The camera does not move; the last sun lies across the wall.
RANK_K = WIDE / 1672.0  # (the corridor's study is drawn 1672 wide)
RANK_AT = (930.0, 838.0, 0.52 * 941.0)  # where his feet are on it, and how tall he stands
RANKS = (
    (96.12, 0), (96.35, 1), (96.62, 2), (97.00, 3), (97.15, 4), (97.36, 5), (97.50, 6),
    (97.64, 7), (97.80, 8), (97.97, 9), (98.50, 10), (98.75, 11), (99.05, 12), (99.50, 13),
    (99.90, 14), (100.15, 15),
)  # fmt: skip


SHEETS = ((352, 462), (472, 582), (590, 700), (708, 822), (828, 940), (948, 1060),
          (1068, 1180))  # each sheet's left and right edge, the study seen 1200 wide


def _rows(c) -> None:
    """The lists themselves (the brush that paints the wall eats marks so small): on every
    sheet row under row, a place, a name, a mark; nobody's to be read."""
    k = WIDE / 1200.0
    ink = (0.30, 0.08, 0.08)
    for q, (a, b) in enumerate(SHEETS):
        for r in range(29):
            y = (190.0 + 9.0 * r) * k
            v = [hash01(q * 40 + r, 5 + j) for j in range(4)]
            x = (a + 9.0) * k
            dabs.dab(c, x, y, x + 5.0 * k, y, 3.2, ink, r, 0.55)
            x += 16.0 * k
            long = (14.0 + 12.0 * (v[0] > 0.3)) * k
            dabs.dab(c, x, y + (v[1] - 0.5), x + long, y + (v[2] - 0.5), 3.6, ink, r + 1, 0.62)
            x = (b - 30.0) * k
            dabs.dab(c, x, y, x + (10.0 + 8.0 * v[3]) * k, y, 3.2, ink, r + 2, 0.55)


def _ranks(c, t, shot):
    _rows(c)
    st = dabs.soft_strip("rank_him16", 2, True)
    x, y, tall = (v * RANK_K for v in RANK_AT)
    breath = 1.0 + 0.004 * math.sin(2 * math.pi * 0.4 * t)
    c.save()
    c.translate(x, y)
    c.scale(1.0, breath)
    c.translate(-x, -y)
    st.draw(c, x, y, tall, (drawing_at(t, RANKS) + 0.5) / st.n, loop=False,
            tint=(1.0, 0.93, 0.86))  # fmt: skip
    c.restore()
    air.motes(c, t, (0.0, 0.25 * TALL, 0.45 * WIDE, 0.85 * TALL), 22, col=(1.0, 0.82, 0.6),
              seed=7, size=4.0, alpha=0.45)  # fmt: skip


def _ranks_ready() -> None:
    dabs.soft_strip("rank_him16", 2, True)


# ---- 100.36: the night's study (LRC 31, LRC 32) ------------------------------------------------
# The line calls on fate a second time, and then asks, twice, to be looked at. (Here the two of
# them raced their bicycles home at sunset and the child waved from the road behind: a happy
# ride straight after the ranking, and nothing of the lines; the owner asked what it meant,
# 2026-12-08. Then the child stood waving outside the window at the words that ask to be looked
# at: but the child has only just been seen, and it is not the child who asks.) The evening's
# study: the whole class under the tube lights, a tower of books on every desk, everyone bent
# the same way. On the bar 102.53 it is hours later (painted over what was: the others are gone,
# the lights at the back are out, the clock is at half past eleven) and he alone still sits
# there writing. Just before the words are first sung he stops and begins to sit up; and on
# the first call the picture is cut to what he looks up at (nightask, below). The second time
# they are sung he asks again in the examination hall (bo/exam.py). (The picture after these
# is this room's blackboard, counting the days.)
T_LATER = 102.527  # the bar: hours later
T_ASKS = 106.40  # the frame the first call falls on: the cut to his face
# He is a strip of drawings of his own on the room's two pictures (night_asks12: bent over the
# page, stopping, sitting up), and the pictures have his place empty (stage.emptied). For one
# round the looking up was another whole picture of the room laid over the first stroke by
# stroke: codex had him a little larger and further right in it, and while the strokes were
# laid there were two of him, one head down and one up: a figure that changes its pose is
# drawn as a figure, never painted over itself (the owner, 2026-12-08: the new drawings left a
# ghost).
HIS_DESK = (0.655, 0.40, 0.83, 0.99)  # where he sits, parts of the study
NIGHT_K = WIDE / 1672.0  # (the room's study is drawn 1672 wide)
SITS = (1225.0, 930.0, 445.0 * 1.18)  # his chair's feet on the study; how tall its drawing is
ASKS = (  # he writes (two drawings, in turn); stops; his back straightens, and the cut
    *((100.36 + 0.45 * n, n % 2) for n in range(13)),
    (105.98, 2), (106.16, 3), (106.30, 4),
)  # fmt: skip


def night_class_motif() -> np.ndarray:
    return emptied("sch_study_a", "sch_study_a_nohim", HIS_DESK)


def night_alone_motif() -> np.ndarray:
    return emptied("sch_study_alone", "sch_study_alone_nohim", HIS_DESK)


night_class_motif.rev = 1
night_alone_motif.rev = 1


def _night(c, t, shot):
    air.motes(c, t, (0.55 * WIDE, 0.15 * TALL, 0.95 * WIDE, 0.6 * TALL), 14,
              col=(0.9, 0.95, 1.0), seed=3, size=3.5, alpha=0.35)  # fmt: skip
    st = dabs.soft_strip("night_asks12", 2, True)
    x, y, tall = (v * NIGHT_K for v in SITS)
    late = ease(seg(t, T_LATER, T_LATER + 1.5))  # the light on him goes with the room's
    tint = tuple(lerp(a, b, late) for a, b in zip((1.0, 0.99, 0.97), (0.72, 0.80, 0.96)))
    st.draw(c, x, y, tall, (drawing_at(t, ASKS) + 0.5) / st.n, loop=False, ground=False,
            tint=tint)  # fmt: skip


def _night_ready() -> None:
    dabs.soft_strip("night_asks12", 2, True)


# ---- 106.40: he asks (LRC 32) ------------------------------------------------------------------
# What he looks up at, looking down at him: the same room from high on its front wall, above
# the blackboard (ask_night: codex's picture of it from its other end): the dark, the rows of
# empty desks under their towers of books, the one lit tube, and under it his face, lifted.
# He does what a pupil does who has written for hours: on the first call (the cut: 106.42) he
# has laid the pen down and his face is coming up, near; on the second, the long one (106.97),
# he is leaned back in his chair, his head tipped back, looking up at the lamp (at us), and
# lets a long breath go; his eyes close, and the camera draws back and up through the held
# note until he is one small lit figure in the whole dark room: nothing answers. He opens his
# eyes, comes forward, takes the pen, and bends to the page again; then the blackboard,
# counting the days. In the hall the same words are put the other way round, and are another
# act: the whole hall first, the camera comes down to him, and he, who may not stir there,
# only looks up over his paper and holds a breath (bo/exam.py). (He was seen from behind all
# through, far off, tipping his head back a little: no face, and nothing at stake; the owner,
# 2026-12-09. Then both times he lifted his face and called out, one act twice; the owner,
# 2026-12-10: the two scenes must not be the very same look up; and, of a hand put up here
# and a call in the hall: what normal person would do that?)
ASK_WIDE, ASK_TALL = 3000, 1688  # this canvas is larger: the camera begins close
ASK_K = ASK_WIDE / 1672.0  # (codex's picture is 1672 wide)
T_CALLS = (106.4161, 106.9717)  # the two calls, on two beats; the second is held
HIS_PLACE = (0.48, 0.355, 0.66, 0.79)  # he, his desk and his chair, parts of the study
# He with his desk is cut out of that picture, and what he does is drawn by codex on copies of
# that very cutout: only his head, his shoulders and his hands change; wherever nothing moves
# the twelve drawings (ask_night_act: bx/strips.py `changed`) are the cutout itself. Each is
# laid back into the room's study where he sat, and the room with him in it is painted as ONE
# canvas, state by state (acting.acted, a Tab's states, `exact`): his desk is painted by the
# brush that paints the desks round it, and when his drawing changes only what changed is
# painted again; the small dark marks of his face are added last, with a fine brush
# (acting.finished). (For one round he and his desk were a strip painted apart: finer and
# paler than everything round them; the owner, 2026-12-09, of the same thing in the hall.)
# The drawings: 0, 1 writing; 2 the pen stops; 3 his head rises; 4 he sits up, the pen laid
# down; 5 leaning back, his eyes coming up; 6 leaned right back, his head tipped back, his
# lips parted on the breath; 7 his eyes closed; 8 open again; 9 coming forward, his hand on
# the pen; 10 leaning over the desk; 11 bent to the page again.
ASK_ACT, ACT_BIG = "ask_night_act", 1.5  # (his drawings are kept larger than the picture)
ASK_FACE = (858, 318, 988, 470)  # where his face can be, px of the study
ASK_ASKS = (
    (T_ASKS, 4), (106.75, 5), (106.97, 6), (107.62, 7), (108.30, 8), (108.62, 9), (108.95, 10),
    (109.20, 11), (109.45, 0),
)  # fmt: skip
# (The cut falls on drawing 4: seen from behind he has stopped and straightened; begun on
# drawing 3, the pen was in his hand for two frames and then lay on the book.)


@cache
def night_ask_place() -> np.ndarray:
    return emptied("ask_night", "ask_night_nohim", HIS_PLACE)


ASKING = tuple(acted(night_ask_place, ASK_ACT, d, ACT_BIG) for d in range(12))


def _ask_cam(t, shot, w, h):
    """Near him as his face comes up, coming barely nearer; on the long call, back and up to
    the whole room, and still going, barely, until the picture changes."""
    u = -0.04 * (1.0 - seg(t, T_ASKS, T_CALLS[1])) + 0.96 * ease(seg(t, T_CALLS[1], 108.75))
    u += 0.04 * seg(t, 108.4, 109.75)
    # (near, the frame leaves room over his head: it goes up the picture when he leans back)
    return Cam(0.56 * w, 0.515 * h, 0.60 * w).mix(Cam(0.5 * w, 0.5 * h, 0.985 * w), u)


def _ask(c, t, shot):
    air.motes(c, t, (0.40 * ASK_WIDE, 0.10 * ASK_TALL, 0.72 * ASK_WIDE, 0.55 * ASK_TALL), 18,
              col=(0.9, 0.95, 1.0), seed=7, size=4.0, alpha=0.30)  # fmt: skip
    finished(c, ASKING[drawing_at(t, ASK_ASKS)], ASK_FACE, ASK_K)


# ---- 118.64: the papers ---------------------------------------------------------------------
SILLS = ((415.0, 240.0, 590.0), (957.0, 785.0, 1130.0), (1508.0, 1333.0, 1684.0))
# (each window on the study: the middle of its sill, and its opening from x to x)
SILL_Y, LINTEL_Y = 853.0, 419.0
PAIRS = ("fling_pair16_a", "fling_pair16_b", "fling_pair16_c")
T_FLING = 119.19  # the stacks leave their hands: a beat


@cache
def _pair(k: int) -> dabs.Held:
    """Two at a window, held by their waists: their arms go up and down and change a drawing's
    box, but they stand where they stand."""

    def waist(a):
        ys, xs = np.nonzero(a > 60)
        low = ys > ys.max() - 0.2 * (ys.max() - ys.min())
        return float(xs[low].mean()), float(ys.max())

    return dabs.Held(PAIRS[k], waist, soft=True, detail=3)


@cache
def _paper() -> dabs.Held:
    def middle(a):
        ys, xs = np.nonzero(a > 60)
        return float(xs.mean()), float(ys.mean())

    return dabs.Held("paper_tumble16", middle, soft=0.024, detail=2)


def papers(c, t: float, t0: float, mouths, n: int, up: float, size: float, seed: int) -> None:
    """Sheets of paper thrown up from the mouths [(x, y), ...] at t0 (bx/art/sprites/
    paper_tumble16: a sheet turning over in sixteen drawings): each climbs fast, slows, tumbles
    as it goes on rising on the warm air, and drifts."""
    if t < t0:
        return
    sheet = _paper()
    late = 0.5 * hash01(np.arange(n) + seed * 331, 1)
    for i in range(n):
        age = t - t0 - late[i]
        if age <= 0:
            continue
        h = hash01(np.arange(5) + i * 41 + seed * 977)
        mx, my = mouths[i % len(mouths)]
        fast = up * (0.55 + 0.6 * h[0]) * (1 - math.exp(-1.5 * age)) * 0.5
        rise = fast + 95.0 * (0.6 + h[1]) * age
        sway_x = 26 * math.sin(age * (1.4 + h[1]) + 6 * h[4])
        x = mx + (h[2] - 0.5) * 150 + 140.0 * (h[3] - 0.4) * age + sway_x
        which = int(age * 30 / 2 * (0.7 + 0.6 * h[0]) + 16 * h[3])
        sheet.draw(
            c, x, my - rise, size * (0.7 + 0.6 * h[4]), which,
            turn=40.0 * math.sin(age * (1.1 + h[2]) + 6 * h[1]),
        )  # fmt: skip


def fling(t: float, scale: float = 1.0) -> Take:
    """118.64 to 120.86: the bell has gone. At every window two of them swing their papers down
    and fling them up with all their strength, and jump and shout after them; the air is full of
    sheets turning over."""
    cam = Cam(0.5 * WIDE, 0.56 * TALL, 0.84 * WIDE).mix(
        Cam(0.5 * WIDE, 0.46 * TALL, WIDE), ease(seg(t, 118.64, 120.86))
    )
    T = Take(t, scale)
    with T.draw(view(cam)) as c:
        c.drawImage(canvas_image(_canvas("fling", "sch_fling_bg", 53)), 0, 0, CUBIC)
        mouths = []
        for k, (mid, x0, x1) in enumerate(SILLS):
            t0 = T_FLING + 0.07 * k - 8 * 2 / 30  # (its ninth drawing lets go)
            i = _once(t, t0, 2, 16)
            if t >= t0 + 32 / 30:  # after the throw they go on jumping: its last seven drawings
                i = 9 + int((t - t0 - 32 / 30) * 15) % 7
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(*_f(x0, LINTEL_Y), *_f(x1, SILL_Y)))
            _pair(k).draw(c, mid * F, SILL_Y * F, 345 * F, i)
            c.restore()
            mouths += [_f(mid - 70, 560), _f(mid + 70, 560)]
        papers(c, t, T_FLING, mouths, 96, 1500.0, 128.0, 3)
    return T


def _fling_ready() -> None:
    _canvas("fling", "sch_fling_bg", 53), _paper()
    for k in range(len(PAIRS)):
        _pair(k)


def sky_motif() -> np.ndarray:
    return stack(motif("sch_sky_b"), motif("sch_sky_a"))


sky_motif.rev = 1
SKY_TALL = 2 * TALL - round(150 * WIDE / 1672) + 0  # set from the canvas when it is drawn


def _sky_cam(t, shot, w, h):
    u = ease(seg(t, 120.86, 127.7))  # from the shot's first frame to past its last
    return Cam(w / 2, lerp(h - 0.52 * TALL, 0.44 * TALL, u), lerp(0.80, 1.0, u) * w)


def _sky(c, t, shot):
    w, h = shot.size()
    top = h - TALL  # where the building's own study begins
    mouths = [
        (fx * WIDE, top + fy * TALL)
        for fy in (0.435, 0.50, 0.565)
        for fx in np.linspace(0.15, 0.85, 12)
    ]
    air.sheets(c, t, 120.2, mouths, n=380, up=1150.0, drift=150.0, size=17.0, seed=9, wings=2.5)
    air.sheets(c, t, 121.6, mouths, n=200, up=1500.0, drift=-110.0, size=15.0, seed=12, wings=2.2)


SHOTS = [
    Tab(96.12, "ranks", ("rank_bg",), cam=((0.5, 0.5, 1.0), (0.5, 0.5, 1.0)), over=_ranks,
        also=_ranks_ready, flat=True, par=0.0),  # fmt: skip
    Tab(100.36, "nightstudy", (night_class_motif, (T_LATER, night_alone_motif, 1.5)),
        cam=((0.5, 0.5, 1.0), (0.54, 0.52, 0.86)), over=_night, also=_night_ready, flat=True,
        par=0.0, breath=0.0),  # fmt: skip
    Tab(T_ASKS, "nightask", (ASKING[ASK_ASKS[0][1]], *((t, ASKING[d]) for t, d in ASK_ASKS[1:])),
        cam=_ask_cam, over=_ask, flat=True, par=0.0, breath=0.0, wide=ASK_WIDE, tall=ASK_TALL,
        exact=True),  # fmt: skip
    Scene(118.64, "fling", fling, prep=_fling_ready),
    Tab(
        120.86,
        "sky",
        ("sch_sky_a",),
        cam=_sky_cam,
        over=_sky,
        src=sky_motif,
        tall=2 * 1350 - 215,
        sweep=(0.05, -1.0),
    ),
]
