"""The examination, 109.75 to 118.64, four bars: the last nights of study under the blackboard's
countdown; the gate on the morning, its banner, the parents who wait and those who go in; the
hall where everyone writes, and he, once, lifts his face.

The owner asked that this stretch say what it is (a first cut had a close view of a hand
writing, which said nothing). So there are words in it, and they are ours: a countdown, the
examination's name, a subject and its hours. They are written on the studies before these are
painted, so the brush that paints the wall paints them too. Measures are in px of a study drawn
1920 wide.
"""

from __future__ import annotations

from functools import cache

import numpy as np
import skia

from mv.engine.prims import hash01

from . import air, dabs
from .acting import acted, drawing_at, finished
from .stage import WIDE, Cam, drawn, ease, emptied, motif, seg, written
from .tableau import Tab

F = WIDE / 1920.0
BRUSH = ("Kaiti SC", "STKaiti", "Songti SC")  # a careful hand: chalk on a blackboard
BLOCK = ("PingFang SC", "Heiti SC", "STHeiti")  # cut characters: a banner
CHALK, YELLOW, GOLD = (236, 236, 226), (246, 214, 104), (255, 230, 120)


# ---- 109.75: the countdown on the blackboard --------------------------------------------------
DAYS = ("30", "7", "1")  # the days still to go, as the board says them one after another
T_DAYS = (110.8606, 111.4161)  # when the number is rubbed out and written again: two beats
SLOT = (1222.0, 500.0)  # the middle of the number on the board's study


PASSES = ((-26, -78, 300, 104, -5), (18, -4, 316, 112, 4), (-8, 72, 304, 104, -3))
# (the eraser's passes over the number: from its middle, how wide and how high, how tilted)


def _rubbed(m: np.ndarray, times: int) -> np.ndarray:
    """The board where the number has been rubbed out so many times: each time three passes of
    the eraser leave their pale cloud, and the cloud grows. (So the whole place is painted
    again with each new number: without it the ends of the old number's strokes stayed, bright,
    beside the new one.)"""

    def draw(c, k):
        cloud = skia.Paint(AntiAlias=True, Color=skia.Color(*CHALK, 62))
        cloud.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 15 * k))
        for n in range(times):
            for dx, dy, w, h, deg in PASSES:
                c.save()
                c.translate((SLOT[0] + dx) * k, (SLOT[1] + dy + 7 * n) * k)
                c.rotate(deg * (1 - 2 * (n % 2)))
                rect = skia.Rect.MakeXYWH(-w / 2 * k, -h / 2 * k, w * k, h * k)
                c.drawRoundRect(rect, 34 * k, 34 * k, cloud)
                c.restore()

    return drawn(m, draw)


def _board(times: int):
    def board() -> np.ndarray:
        m = motif("gk_board")
        return written(
            _rubbed(m, times) if times else m,
            (
                ("距高考还有", 722.0, 548.0, 122.0, BRUSH, CHALK, 0.05),
                (DAYS[times], SLOT[0], 580.0, 236.0, BRUSH, YELLOW, 0.0),
                ("天", 1467.0, 548.0, 122.0, BRUSH, CHALK, 0.0),
            ),
        )

    board.__qualname__ = f"board_{DAYS[times]}"
    board.rev = 4
    return board


BOARDS = [_board(k) for k in range(len(DAYS))]


def _dust(c, t, shot):
    """Chalk dust falls from the number each time it is written again."""
    pen = skia.Paint(
        AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap
    )
    for k, t0 in enumerate(T_DAYS):
        age = t - t0
        if not 0.0 <= age < 0.9:
            continue
        for i in range(34):
            h = hash01(np.arange(4) + i * 23 + k * 811)
            x = SLOT[0] + (h[0] - 0.5) * 250 + 14 * (h[3] - 0.5) * age
            y = SLOT[1] + (h[1] - 0.5) * 150 + (30 + 150 * h[2]) * age * age + 22 * age
            pen.setStrokeWidth((3.0 + 4.0 * h[3]) * F)
            pen.setColor(skia.Color(*YELLOW, int(150 * (1 - age / 0.9) ** 2)))
            c.drawPoint(x * F, y * F, pen)


# ---- 111.97: the gate, the morning of the examination -----------------------------------------
T_GATE = 111.9717
EYE_Y, MID_X = 402.0, 965.0  # the eye's line on the gate's study, and where the drive runs to
EYE_M = 2.2  # the eye's height, metres: a little over the heads of those who wait
REACH = 5060.0  # a place z metres away lies REACH / z px under the eye's line
CANDIDATES = (  # (drawings, metres right of the middle, metres away at T_GATE, m/s, metres tall,
    #              the drawing it begins on)
    ("gk_in16_t", 0.25, 16.9, 1.25, 1.74, 0),
    ("gk_in16_a", -1.7, 18.4, 1.20, 1.62, 5),
    ("gk_in16_b", 2.1, 19.8, 1.38, 1.82, 11),
    ("gk_in16_c", -0.5, 23.6, 1.22, 1.56, 3),
    ("gk_in16_d", 1.45, 25.9, 1.10, 1.72, 9),
    ("gk_in16_e", -2.5, 27.6, 1.28, 1.63, 14),
)


def gate_motif() -> np.ndarray:
    """The gate's study with the banner's words: what the examination is, and whose hall."""
    return written(
        motif("gk_gate"),
        (
            ("全国普通高考", 788.0, 276.0, 52.0, BLOCK, GOLD, 0.16),
            ("县一中考点", 1170.0, 276.0, 52.0, BLOCK, GOLD, 0.16),
        ),
    )


gate_motif.rev = 1


def _candidates(c, t, shot):
    """Six of them walk in, each a different one, he in the middle and the nearest: sixteen
    drawings to two steps, two frames each. Each is as large as the ground under the feet makes
    a person there, and draws toward the middle of the drive as it goes away."""
    walking = []
    for name, side, away, pace, tall, first in CANDIDATES:
        z = away + pace * (t - T_GATE)
        walking.append((z, name, side, tall, first))
    for z, name, side, tall, first in sorted(walking, reverse=True):  # the far ones first
        below = REACH / z
        x, y, h = MID_X + side * below / EYE_M, EYE_Y + below, tall * below / EYE_M
        phase = dabs.stepped(t, T_GATE, 2, 16) + first / 16
        dabs.soft_strip(name).draw(c, x * F, y * F, h * F, phase, tint=(1.0, 0.98, 0.94))


def _gate_ready() -> None:
    for name, *_ in CANDIDATES:
        dabs.soft_strip(name)


# ---- 114.19: the hall ---------------------------------------------------------------------
# The last paper, seen from where he will look: from high on the front wall, above the
# blackboard, down over all of them (ask_hall: codex's picture of the same hall from its other
# end; the teacher who keeps watch at the back, the clock, the blackboard with the paper's name
# and hours, which are ours). Every head is bowed. As the words that ask to be looked at are
# sung the second time he does what a candidate does: he stops writing and looks up, one face
# among all the bowed heads (the first call, 115.31), still leaned over his paper, his mouth
# shut; on the second, the long one (115.86), he draws one deep breath and holds it, and the
# camera comes down to him, all the way, through the held note; he lets it go, sets his jaw,
# and bends to the paper again before the bell. Nobody in an examination hall makes a sound:
# the call is the song's, not his. (He was seen from behind, far off, and tipped his head
# back a little: there was no face in it, and nothing was at stake; the owner, 2026-12-09:
# the two looks up want more tension, and to go with the music and the story. Then he opened
# his mouth and called out, here and at night alike; the owner, 2026-12-10: the two scenes
# must not be the very same look up, and what normal person calls out in an examination?
# At night he leans back and looks at the lamp: bo/senior.py.)
# He with his desk is cut out of that picture, and what he does is drawn by codex
# on copies of that very cutout: only his head, his shoulders and his hands change (a desk drawn
# anew with him, as a strip of its own, never had the size or the slope of the desks beside
# it). The twelve drawings (ask_hall_act: bx/strips.py `changed`) are the cutout itself
# wherever nothing moves. Each is laid back into the hall's study where he sat, and the hall
# with him in it is painted as ONE canvas, state by state (acting.acted, a Tab's states,
# `exact`): he is painted by the brush that paints the thirty round him, at their size and in
# their colours, and when his drawing changes only what changed in it is painted again. (For
# one round he was painted apart, as a strip, with a finer brush and in a strip's plain
# colours: the owner, 2026-12-09: his colour, his manner and the way he sat were not those of
# everything round him, and the nearer the camera came the plainer it was.) What a painter
# adds last with a fine brush is added here too, and to him alone: the small dark marks of
# his face (dabs' own rule for a figure's face), so that his eyes can be read.
ASK_WIDE, ASK_TALL = 3000, 1688  # these two canvases are larger: the camera comes close
ASK_K = ASK_WIDE / 1672.0  # (codex's pictures are 1672 wide)
T_CALLS = (115.3050, 115.8606)  # the two calls, on two beats; the second is held
HIS_PLACE = (0.365, 0.385, 0.505, 0.76)  # he, his desk and his chair, parts of the study
HIS_ACT, ACT_BIG = "ask_hall_act", 1.5  # (his drawings are kept larger than the picture)
HIS_FACE = (640, 380, 810, 560)  # where his face can be, px of the study
# the drawings: 0, 1 writing; 2 the pen stops; 3 his head rises; 4 his eyes are on us from
# under his brows; 5 wider, his lips pressed; 6 he draws a breath, his shoulders lifting;
# 7 the breath held, his jaw clenched; 8 he lets it go; 9 his jaw is set; 10 his eyes fall;
# 11 bent to the paper again
ASKS = (
    (114.1939, 0), (114.61, 1), (115.00, 0), (115.14, 2), (115.24, 3), (115.31, 4),
    (115.60, 5), (115.86, 6), (116.04, 7), (116.95, 8), (117.25, 9), (117.60, 10),
    (117.76, 11), (118.10, 0), (118.40, 1),
)  # fmt: skip


@cache
def hall_place() -> np.ndarray:
    """The hall from above its blackboard with his place empty, and on the blackboard at the
    back the last paper's name and its hours, either side of the teacher."""
    return written(
        emptied("ask_hall", "ask_hall_nohim", HIS_PLACE),
        (
            ("科目：外语", 772.0, 196.0, 40.0, BRUSH, CHALK, 0.06),
            ("15:00 — 17:00", 1092.0, 196.0, 36.0, BRUSH, CHALK, 0.03),
        ),
    )


HALL = tuple(acted(hall_place, HIS_ACT, d, ACT_BIG) for d in range(12))


def _hall_cam(t, shot, w, h):
    """The whole hall, barely nearer while they write; on the long call, down to him; and
    still coming, barely, until the bell (a camera that stops dead leaves a dead picture)."""
    u = 0.05 * seg(t, 114.19, T_CALLS[1]) + 0.92 * ease(seg(t, T_CALLS[1], 117.15))
    u += 0.03 * seg(t, 117.0, 118.64)
    return Cam(0.5 * w, 0.40 * h, float(w)).mix(Cam(0.434 * w, 0.457 * h, 0.45 * w), u)


def _hall(c, t, shot):
    for box, n, seed in (((0.55, 0.25, 0.98, 0.80), 40, 2), ((0.05, 0.25, 0.45, 0.70), 22, 5)):
        x0, y0, x1, y1 = box
        air.motes(c, t, (x0 * ASK_WIDE, y0 * ASK_TALL, x1 * ASK_WIDE, y1 * ASK_TALL), n,
                  seed=seed, size=5.0)  # fmt: skip
    finished(c, HALL[drawing_at(t, ASKS)], HIS_FACE, ASK_K)


SHOTS = [
    Tab(
        109.7494,
        "countdown",
        (BOARDS[0], (T_DAYS[0], BOARDS[1]), (T_DAYS[1], BOARDS[2])),
        cam=((0.5, 0.5, 1.0), (0.52, 0.47, 0.90)),
        over=_dust,
        flat=True,
    ),
    Tab(
        T_GATE,
        "examgate",
        (gate_motif,),
        cam=((0.5, 0.5, 1.0), (0.5, 0.445, 0.76)),  # in with them, under the banner
        over=_candidates,
        also=_gate_ready,
        flat=True,
    ),
    Tab(
        114.1939,
        "hall",
        (HALL[ASKS[0][1]], *((t, HALL[d]) for t, d in ASKS[1:])),
        cam=_hall_cam,
        over=_hall,
        flat=True,
        par=0.0,
        breath=0.0,
        wide=ASK_WIDE,
        tall=ASK_TALL,
        exact=True,
    ),
]
