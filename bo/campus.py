"""The first university years' days, 147.53 to 167.53: the interlude after the first chorus and
the third verse's first line (LRC 37), shot by shot (their evenings, LRC 38 to 40: bo/nights.py):

- 147.53 the gate on moving-in day. Out of the tunnel's light: the banner over the gate welcomes
  the new students, and families carry their things in, a father with a box, a mother with a
  quilt; he walks in among them alone, pulling his suitcase.
- 151.97 the room. He stands in its door, and his two roommates wave hello, one from his bed
  with a guitar, one from beside his desk.
- 154.19 their first dinner together in the canteen, laughing over their trays.
- 157.53 the military training's evening singing: rows of freshmen in camouflage, every one a
  different face, clap on the beat while the instructor conducts; he sits among them.
- 160.86 (LRC 37) the three of them ride side by side under the ginkgos, pedalling, laughing.

Every shot begins on a bar line or on the strongest hit near it, and every join begins on it
(bo/film.py ON_BEAT): the owner asked for the cuts on the music, and a scene between the room
and the drill, which were long (2026-12-05).

The owner's reviews of 2026-12-05 asked that it say plainly what happens (words on banners and
screens); walks on both feet (pose guides, bx/pose.py); faces that do not blink (dabs.Strip's
fine brush); no flicker (joins tone-matched); a lean that is slow and smooth (dabs.Rig); riders
whose legs never stop (codex cannot draw an even pedal cycle: our program turns the legs it drew,
dabs.Rig with the crank); a crowd without clones; no meal in the dormitory.

What moves is drawn animation (bx/art/sprites, specified in bx/art/spec/p11_campus.json and
p12_campus2.json), painted in the film's dabs, on places painted from studies. Measures are in
px of a study drawn 1920 wide.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from functools import cache

import numpy as np
import skia

from mv.engine.prims import hash01

from . import air, dabs
from .paint import Painting, painted
from .scene import Take
from .stage import (
    CUBIC,
    TALL,
    WIDE,
    Cam,
    canvas_image,
    ease,
    glow,
    motif,
    seg,
    streaming,
    wash,
    written,
)
from .tableau import (
    BEAT,
    BEAT0,
    Scene,
    Tab,
    greens,
    sway,
    view,
)

F = WIDE / 1920.0
RAW = 1920.0 / 1672.0  # a px of a picture as codex made it, in px of a study 1920 wide
SCREEN = skia.BlendMode.kScreen
GINKGO = [(0.98, 0.80, 0.22), (0.95, 0.70, 0.18), (1.0, 0.86, 0.35), (0.90, 0.62, 0.16)]
WARM = (1.0, 0.95, 0.86)
BLOCK = ("PingFang SC", "Heiti SC", "STHeiti")  # cut characters: a banner, a sign
GOLD, RED_INK = (255, 230, 120), (190, 36, 34)


def _f(x: float, y: float) -> tuple:
    return x * F, y * F


def _canvas(name: str, study: str, seed: int) -> Painting:
    return painted(name, motif(study), seed=seed, wide=WIDE)


def _leaves(c, t, n=26, seed=3, drift=36.0, size=17.0, fall=5.5, sway_=34.0):
    dabs.falling(c, t, (0, -30, WIDE, TALL), n, GINKGO, size, fall=fall, drift=drift, seed=seed,
                 sway=sway_)  # fmt: skip


def _walk(c, name, up, x, y, h, phase, face=1.0, tint=WARM, alpha=1.0) -> None:
    dabs.soft_strip(name, up).draw(c, x * F, y * F, h * F, phase, face=face, tint=tint,
                                   alpha=alpha)  # fmt: skip


# ---- 147.53: the gate on moving-in day -------------------------------------------------------
# Everyone walks away from us toward the gate, every walk drawn by codex over mannequins we posed
# (bx/pose.py: the feet alternate, the drawings are evenly spaced). Where their feet are and how
# tall they are follow
# from one eye: the line at the eye's height on the study, and how far below it a place z metres
# away lies (REACH / z); a person H metres tall is H / EYE_M of that.
GATE_EYE, GATE_REACH, GATE_MID = 623.0, 1407.0, 962.0
EYE_M = 1.6  # how high the camera's eye is, in metres
T_IN = 147.2  # (they began to walk before the shot: it opens on the tunnel's light)
WALKERS = (  # strip, metres right of the middle, metres away at T_IN, metres a second, height,
    #          the drawing it begins on, frames a drawing, which way it faces
    ("wg_dad", -1.3, 6.2, 1.05, 1.72, 0, 2, 1.0),
    ("wg_lass", -0.75, 6.7, 1.08, 1.62, 5, 2, 1.0),
    ("wg_mom", 1.15, 8.6, 1.0, 1.58, 3, 2, 1.0),
    ("wg_lad", 1.7, 8.3, 1.12, 1.76, 9, 2, 1.0),
    ("wg_lass", 2.2, 13.0, 1.05, 1.60, 2, 2, -1.0),
    ("wg_dad", -2.0, 14.5, 1.0, 1.70, 7, 2, -1.0),
    # he: two steps in sixteen drawings, on twos; his free arm swings (it hung stiff at his side
    # through every drawing: the owner, 2026-12-08; codex drew the arm again, and the second
    # sheet that was laid between the drawings of the first, its arm not quite the same, is left
    # out: two arms in turn, a frame each, would flutter)
    ("wg_him", 0.25, 3.25, 1.25, 1.75, 0, 2, 1.0),
)


def gate_motif() -> np.ndarray:
    """The gate's study with words of ours: the banner that welcomes the new students, and the
    tables where they register."""
    return written(
        motif("gate_bg"),
        (
            ("热烈欢迎新同学", 958.0, 259.0, 58.0, BLOCK, GOLD, 0.16),
            ("新生报到", 178.0, 741.0, 30.0, BLOCK, RED_INK, 0.12),
            ("新生报到", 1737.0, 741.0, 30.0, BLOCK, RED_INK, 0.12),
        ),
    )


gate_motif.rev = 2


def _gate(c, t, shot):
    sway(c, t, shot, rule=greens(0.25, 0.62), n=700, amp=3.0, period=3.0)
    now = [(w[2] + w[3] * (t - T_IN), w) for w in WALKERS]
    for z, (name, side, _z0, _pace, tall, first, frames, face) in sorted(now, reverse=True):
        below = GATE_REACH / z
        n = dabs.soft_strip(name, 2 if name == "wg_him" else 1).n
        phase = dabs.stepped(t, T_IN, frames, n) + first / n
        _walk(
            c,
            name,
            2 if name == "wg_him" else 1,
            GATE_MID + side * below / EYE_M,
            GATE_EYE + below,
            tall / EYE_M * below,
            phase,
            face,
            tint=(1.0, 0.98, 0.95),
        )


def _gate_ready() -> None:
    for name in {w[0] for w in WALKERS}:
        dabs.soft_strip(name, 2 if name == "wg_him" else 1)


def _gate_light(fr, t, shot):
    wash(fr.c, (1.0, 0.98, 0.93), 0.97 * (1 - ease(seg(t, 147.5272, 148.5))), mode=SCREEN)


# Every shot here begins on the music (the owner, 2026-12-05: "踩点", and the room and the drill
# were long): on a bar line, or on the strongest hit near it (bc/data/timeline.json onsets); the
# canteen came in between the room and the drill.
T_CANTEEN, T_DRILL, T_RIDE = 154.194, 157.527, 160.861  # bar lines


# ---- 151.97: the room ---------------------------------------------------------------------
# Painted from codex's picture of the moment (dorm_meet_key): the room without them
# (dorm_meet_bg), and the three of them cut from the picture (meet_cut), each where he was
# painted. They stand still and the roommates' raised forearms wave (dabs.Swing: one drawing,
# only the forearm and the hand turn, as at the train's window).
MEET_WAVES = (  # drawing; the hand, the sleeve, what is gone from the body (its own px); the wrist,
    #              the elbow; how far a wave turns (degrees), seconds a wave, where it begins
    (
        0,  # the tall one, on his bed: his right forearm, raised high
        [(268, 70), (270, 25), (290, 5), (335, 10), (342, 52), (300, 78), (287, 90)],
        [(265, 68), (289, 92), (262, 118), (232, 120), (224, 104)],
        [(268, 72), (270, 25), (290, 5), (335, 10), (342, 52), (300, 78), (287, 90), (258, 114),
         (236, 116), (230, 104)],
        (276.0, 79.0),
        (238.0, 110.0),
        15.0,
        0.85,
        0.0,
    ),
    (
        2,  # the small one, by his desk: his left forearm
        [(0, 70), (8, 55), (30, 55), (52, 72), (48, 100), (42, 110), (22, 116), (14, 100)],
        [(20, 110), (44, 106), (52, 130), (56, 160), (54, 186), (36, 188), (26, 165), (20, 135)],
        [(0, 70), (8, 55), (30, 55), (52, 72), (48, 100), (46, 118), (48, 150), (46, 172),
         (34, 176), (24, 150), (20, 118)],
        (31.0, 112.0),
        (44.0, 175.0),
        17.0,
        0.75,
        1.7,
    ),
)  # fmt: skip


@cache
def _meet_waver(i: int) -> dabs.Swing:
    d, hand, sleeve, gone, wrist, elbow, *_ = MEET_WAVES[i]
    return dabs.Swing("meet_cut", d, hand, sleeve, gone, wrist, elbow, fine=True)


def _meet(c, t, shot):
    _dapples(c, t)
    k = RAW * F
    waving = {w[0] for w in MEET_WAVES}
    st = dabs.soft_strip("meet_cut", 1, True)
    for d in range(st.n):
        if d not in waving:  # he stands in the door, breathing: a little taller, a little less
            c.save()
            c.translate(0, 840 * F)
            c.scale(1.0, 1.0 + 0.006 * math.sin(2 * math.pi * (t - 151.97) / 2.6))
            c.translate(0, -840 * F)
            dabs.shown(st, c, 0, 0, k, d)
            c.restore()
    for i, (_d, *_shape, deg, period, first) in enumerate(MEET_WAVES):
        u = 2 * math.pi * (t - 151.97) / period + first
        _meet_waver(i).draw(c, 0, 0, k, deg * math.sin(u), 1.2 * deg * math.sin(u - 0.8))
    air.motes(c, t, (0.3 * WIDE, 0.1 * TALL, 0.75 * WIDE, 0.8 * TALL), 40, col=(1.0, 0.92, 0.7),
              seed=4, size=5.0, alpha=0.75)  # fmt: skip


def _dapples(c, t: float) -> None:
    """The afternoon sun through the leaves outside the window behind us: bright patches on the
    floor and the lower walls that drift and breathe as the leaves move in the breeze."""
    for n in range(11):
        x = 300 + 1320 * hash01(n, 51) + 26 * math.sin(t * 0.9 + 6 * hash01(n, 52))
        y = 780 + 260 * hash01(n, 53) + 10 * math.sin(t * 1.3 + 6 * hash01(n, 54))
        r = 70 + 90 * hash01(n, 55)
        a = 0.10 + 0.07 * math.sin(t * 1.7 + 6 * hash01(n, 56))
        glow(c, *_f(x, y), r * F, (1.0, 0.86, 0.58), a)


def _meet_ready() -> None:
    dabs.soft_strip("meet_cut", 1, True)
    for i in range(len(MEET_WAVES)):
        _meet_waver(i)


# ---- 154.19: the canteen -----------------------------------------------------------------------
# Their first dinner together, that evening, in the canteen (added between the room and the drill,
# the owner, 2026-12-05): codex's picture of the moment (canteen_key), the canteen without them
# (canteen_bg, our words on its sign) and the three cut from the picture (canteen_cut). They laugh
# on the beat: each head goes back on the beats of his bursts of laughter (dabs.Bend: a head
# about its neck; the small one's on the hand under his chin); the tall one, telling the story,
# lifts his open hand on the beat; steam rises from the soup and from the serving windows.
# (The heads were cut out along outlines that ran through their hair, and turned as pieces:
# the hair an outline left on the shoulders stood still, and the head came away from it; the
# owner, 2026-12-10: their heads look torn as they shake. Now nothing is cut: each drawing is
# bent, and the outlines, which only say what turns, go round all of a head and its hair.)
CANTEEN = (  # drawing of canteen_cut; its parts (outline, joint) in its own px; laughing
    (0, [([(205, 150), (210, 90), (240, 40), (290, 5), (360, -5), (430, 0), (480, 25), (510, 70),
           (520, 130), (515, 190), (495, 228), (460, 243), (430, 246), (395, 243), (365, 246),
           (335, 250), (300, 243), (262, 228), (232, 212), (212, 185)], (399.0, 237.0)),
         ([(462, 425), (478, 400), (500, 388), (540, 378), (556, 384), (552, 398), (598, 405),
           (625, 425), (610, 440), (585, 452), (540, 462), (500, 470), (470, 470), (458, 450)],
          (470.0, 455.0))], 0.0),
    (1, [([(62, 120), (75, 70), (120, 25), (165, 5), (215, 5), (270, 30), (310, 70), (318, 125),
           (305, 170), (288, 205), (265, 228), (235, 243), (200, 243), (170, 232), (140, 222),
           (112, 212), (85, 205), (64, 170)], (215.0, 238.0))], 1.3),
    (2, [([(176, 95), (182, 55), (210, 25), (255, 5), (315, 3), (365, 22), (400, 60), (415, 105),
           (412, 150), (400, 185), (375, 202), (340, 208), (300, 210), (262, 206), (232, 197),
           (212, 180), (198, 160), (186, 135)], (216.0, 184.0))], 2.4),
)  # fmt: skip
STEAM = ((764.0, 850.0), (1137.0, 821.0), (1473.0, 856.0), (1240.0, 367.0), (1424.0, 379.0))


def canteen_motif() -> np.ndarray:
    """The canteen without the three of them, its sign written."""
    return written(
        motif("canteen_bg"), (("第一食堂", 1424.0, 226.0, 56.0, BLOCK, (168, 42, 34), 0.12),)
    )


canteen_motif.rev = 1


@cache
def _diner(d: int) -> dabs.Bend:
    return dabs.Bend("canteen_cut", d, CANTEEN[d][1], up=1, fine=True)


def _canteen(c, t, shot):
    glow(c, *_f(230, 380), 760, (1.0, 0.80, 0.52), 0.20)  # the low sun in the windows
    for n, (x, y) in enumerate(STEAM):
        air.smoke(c, t, x * F, y * F, n=8, rise=150 * F, spread=40 * F, size=24 * F,
                  col=(0.97, 0.95, 0.92), alpha=0.24 if n < 3 else 0.16, seed=n)  # fmt: skip
    k = RAW * F
    on = 0.5 - 0.5 * math.cos(2 * math.pi * ((t - BEAT0) % BEAT) / BEAT)  # 1 on each beat
    for d, pieces, ph in CANTEEN:
        burst = (0.5 + 0.5 * math.sin(2 * math.pi * (t - T_CANTEEN) / 2.2 + ph)) ** 1.5
        turns = [-3.0 * burst * on if d != 2 else -2.0 * burst * on]
        if len(pieces) > 1:  # the tall one's hand rises on the beat as he talks
            turns.append(-6.0 * (0.5 - 0.5 * math.cos(math.pi * ((t - BEAT0) % (2 * BEAT)) / BEAT)))
        _diner(d).draw(c, 0, 0, k, turns)
    air.motes(c, t, (0.0, 0.1 * TALL, 0.45 * WIDE, 0.8 * TALL), 22, col=(1.0, 0.9, 0.65), seed=8,
              size=4.0, alpha=0.6)  # fmt: skip


def _canteen_ready() -> None:
    for d, *_ in CANTEEN:
        _diner(d)


# ---- 157.53: the military training, the evening singing --------------------------------------
# On the field at sunset the new students sit in rows in their camouflage and sing, clapping on
# every beat, and the young instructor conducts them; he is among them, in the second row. The
# field is codex's picture of it without anyone (drill_field); each student is one of four
# clappers that codex drew over mannequins we posed (bx/pose.py: the hands' every place in a clap
# is ours, so all eight drawings of a clap are even), sat in rows that grow nearer and larger,
# a little out of step with each other as people are. The instructor is cut from codex's picture
# of the scene (drill_key), his raised forearm conducting (dabs.Swing).
ROWS = (  # (where their feet are, how tall they sit, the row's ends, who sits there) back to front:
    #       twenty students of codex's, none twice in a row, the front two rows all different (the
    #       owner saw three or four clones, 2026-12-05); he is the third of the second row
    (560.0, 190.0, 250.0, 1500.0, ("clap_b4", "clap_g1", "clap_b5", "clap_b2", "clap_g7",
                                   "clap_b1", "clap_g4", "clap_boy", "clap_girl", "clap_lass",
                                   "clap_g3")),
    (650.0, 270.0, 190.0, 1550.0, ("clap_boy", "clap_girl", "clap_lass", "clap_b7", "clap_b8",
                                   "clap_g5", "clap_g8", "clap_g2", "clap_b3w")),
    (785.0, 380.0, 130.0, 1600.0, ("clap_b3w", "clap_g4", "clap_him", "clap_g3", "clap_b6",
                                   "clap_g6", "clap_b1")),
    (1015.0, 560.0, 110.0, 1640.0, ("clap_g2", "clap_b2", "clap_g7", "clap_b5", "clap_g1",
                                    "clap_b4")),
)  # fmt: skip
INSTRUCTOR = (  # his hand, his forearm's sleeve, what goes from the body; wrist, elbow
    [(-4, 150), (8, 138), (30, 140), (60, 155), (76, 160), (80, 200), (74, 225), (82, 254),
     (48, 279), (40, 262), (30, 240), (-4, 190)],
    [(46, 280), (84, 252), (100, 270), (112, 292), (114, 330), (100, 352), (84, 366), (70, 360),
     (56, 335), (44, 305)],
    [(-4, 150), (8, 138), (30, 140), (60, 155), (76, 160), (80, 200), (74, 225), (82, 254),
     (100, 272), (108, 295), (104, 325), (90, 334), (72, 330), (58, 318), (46, 300), (40, 270),
     (30, 240), (-4, 190)],
    (62.0, 262.0),
    (88.0, 338.0),
)  # fmt: skip


# (the canvas the owner approved was painted when this shot was named "drill": a shot's name
# seeds its brush, and under its later name the field came out paler and softer; the whole film
# is checked against the approved clips, which is how it was found)
DRILL_SEED = 818  # zlib.crc32(b"drill") % 997 + 1


@cache
def _conductor() -> dabs.Swing:
    return dabs.Swing(
        "drill_inst2", 0, *INSTRUCTOR, fine=True
    )  # codex's, alone (no one else's face)


def _drill(c, t, shot):
    glow(c, *_f(720, 260), 620, (1.0, 0.78, 0.50), 0.16)
    n, faced = 0, {}
    for feet, tall, x0, x1, who in ROWS:
        for j, name in enumerate(who):
            n += 1
            x = (
                x0
                + (x1 - x0) * j / max(1, len(who) - 1)
                + 40.0 * (hash01(n, 61) - 0.5) * tall / 400
            )
            h = tall * (0.95 + 0.1 * hash01(n, 62))
            late = 0.05 * hash01(n, 63)
            p = ((t - BEAT0 - late) % BEAT) / BEAT  # the clap on the beat
            # the second time a face is seen it looks the other way
            face = -faced[name] if name in faced else (-1.0 if hash01(n, 64) < 0.5 else 1.0)
            faced.setdefault(name, face)
            dabs.soft_strip(name, 1, True).draw(c, x * F, (feet + 4 * hash01(n, 65)) * F, h * F,
                                                p, face=face, tint=(1.0, 0.96, 0.9))  # fmt: skip
    k = RAW * F
    beat_arm = math.cos(2 * math.pi * ((t - BEAT0) % BEAT) / BEAT)  # down on the beat
    _conductor().draw(c, 0, 0, k, 7.0 * beat_arm, 9.0 * beat_arm)
    air.motes(c, t, (0.0, 0.2 * TALL, WIDE, 0.7 * TALL), 18, col=(1.0, 0.85, 0.6), seed=12,
              size=4.0, alpha=0.5)  # fmt: skip


def _drill_ready() -> None:
    for name in {name for *_, who in ROWS for name in who}:
        dabs.soft_strip(name, 1, True)
    _conductor()


# ---- 160.86: riding with them (LRC 37) ----------------------------------------------------------
# They set off together: the camera rides beside the three of them.
# The camera rides beside them: the avenue streams past, drawn out by the speed (the trees and
# the building behind them as one band, so that no trunk breaks; the path nearer and faster).
# They ride side by side, pedalling, and their legs never stop (the owner, 2026-12-05): asked to
# pedal, codex drew the same eight poses of its own in every sheet whatever the guide said, and
# played in turn they jerked ("a disc that skips"); so each friend is a Friend (below) whose legs
# our program turns with the crank, every frame. The road, the leaves, how they draw ahead of each
# other and drop back, and their heads as they laugh move too.
RIDE_BANDS = ((0.0, 795.0, 420.0, 14.0), (790.0, 1081.0, 980.0, 30.0))


@dataclass(frozen=True)
class Friend:
    """One of the three, riding: drawing 1 of his strip is him on his bicycle without legs, with
    his head (shape and neck, drawing 1's px) turning as he laughs; drawing 0 is him as codex drew
    him with legs, from which his near leg is cut in three pieces, thigh, shin and shoe (shapes and
    joints in drawing 0's px), that turn about hip, knee and ankle so that his foot stays on a
    pedal going round the bottom bracket (crank: shorter than codex drew it, for the saddle is
    drawn low); his far leg is the same pieces half a turn later, darker, behind the bicycle."""

    name: str
    x: float  # canvas px
    y: float  # his wheels' line
    k: float  # canvas px a drawing px
    laugh: float  # when he laughs
    drift: float  # which way he drifts
    turn: float  # seconds a turn of the pedals
    first: float  # where his near pedal is at the start (degrees, 0 at the top, forward)
    head: tuple
    neck: tuple
    hip: tuple
    knee: tuple
    ankle: tuple
    pedal: tuple
    bb: tuple
    crank: float
    thigh: tuple
    shin: tuple
    shoe: tuple


FRIENDS = (  # the far ones first
    Friend(
        "rg_a_rig", 1720.0, 1085.0, 1.24, 0, 1, 1.48, 40.0,
        head=((138.1, 14.2), (165.1, -2.8), (200.1, -0.8), (215.1, 24.2), (212.1, 54.2),
              (200.1, 67.2), (185.1, 74.2), (170.1, 67.2), (155.1, 57.2), (142.1, 44.2)),
        neck=(180, 71),
        hip=(145, 222), knee=(225, 226), ankle=(205, 309),
        pedal=(226, 338), bb=(184, 374), crank=38.0,
        thigh=((134, 208), (160, 206), (190, 206), (215, 208), (230, 212), (238, 218), (240, 230),
               (232, 240), (215, 242), (195, 240), (170, 240), (150, 240), (136, 234), (130, 220)),
        shin=((208, 222), (232, 218), (241, 230), (236, 260), (226, 290), (220, 306), (200, 310),
              (190, 306), (192, 280), (200, 250), (204, 232)),
        shoe=((176, 312), (195, 305), (218, 305), (235, 312), (246, 320), (244, 333), (225, 340),
              (190, 340), (177, 334)),
    ),
    Friend(
        "rg_b_rig", 620.0, 1120.0, 1.36, 1.9, -1, 1.33, 200.0,
        head=((123.8, 18.5), (158.8, -3.5), (203.8, -1.5), (216.8, 38.5), (210.8, 66.5),
              (196.8, 78.5), (180.8, 82.5), (158.8, 76.5), (136.8, 63.5), (120.8, 43.5)),
        neck=(179, 80),
        hip=(122, 222), knee=(218, 246), ankle=(222, 325),
        pedal=(240, 352), bb=(185, 360), crank=42.0,
        thigh=((112, 214), (135, 210), (165, 210), (200, 218), (222, 228), (232, 240), (232, 252),
               (218, 260), (200, 258), (175, 250), (150, 242), (130, 236), (116, 230)),
        shin=((198, 245), (230, 240), (238, 255), (240, 290), (244, 318), (228, 326), (210, 325),
              (204, 320), (200, 290), (198, 262)),
        shoe=((205, 322), (222, 318), (238, 320), (255, 330), (271, 337), (270, 350), (250, 354),
              (215, 354), (205, 345)),
    ),
    Friend(
        "rg_t_rig", 1180.0, 1172.0, 1.55, 3.7, 0.3, 1.4, 110.0,
        head=((98.6, 13.9), (148.6, -3.1), (198.6, -1.1), (213.6, 38.9), (210.6, 73.9),
              (198.6, 93.9), (180.6, 100.9), (163.6, 100.9), (138.6, 93.9), (110.6, 86.9),
              (93.6, 58.9)),
        neck=(167, 97),
        hip=(112, 228), knee=(203, 257), ankle=(207, 341),
        pedal=(226, 360), bb=(168, 362), crank=42.0,
        thigh=((112, 218), (130, 214), (160, 217), (186, 226), (202, 234), (211, 243), (216, 255),
               (214, 268), (200, 272), (186, 268), (165, 262), (145, 255), (125, 249), (114, 240)),
        shin=((190, 258), (212, 255), (218, 270), (218, 300), (221, 330), (224, 340), (206, 343),
              (194, 339), (192, 300), (190, 275)),
        shoe=((190, 333), (205, 330), (224, 331), (240, 340), (253, 347), (252, 358), (236, 363),
              (200, 363), (191, 352)),
    ),
)  # fmt: skip
FAR = (0.60, 0.58, 0.62)  # the far leg, in the shadow of the bicycle


@cache
def _friend(name: str) -> dabs.Rig:
    f = next(f for f in FRIENDS if f.name == name)
    return dabs.Rig(name, 1, [(f.head, f.neck, None)], up=2, fine=True)


@cache
def _legs(name: str) -> dabs.Rig:
    f = next(f for f in FRIENDS if f.name == name)
    pieces = [(f.thigh, f.hip, None), (f.shin, f.knee, 0), (f.shoe, f.ankle, 1)]
    return dabs.Rig(name, 0, pieces, up=2, fine=True)


@cache
def _mark(name: str) -> tuple:
    f = json.loads((dabs.STRIPS / f"{name}.json").read_text())["frames"][0]
    return f["ax"], f["ay"]


def _deg(v: tuple) -> float:
    return math.degrees(math.atan2(v[1], v[0]))


def _pedalling(f: Friend, th: float) -> tuple:
    """Where his pedal is at crank angle th (degrees, 0 at the top, going forward), and how far
    each piece of the leg turns (thigh about the hip; shin about the knee; shoe about the ankle)
    to keep the foot on it: the knee from the two lengths (it bends forward), the foot a little
    heel-down as it pushes, toe-down as it comes back."""
    r = math.radians(th)
    p = (f.bb[0] + f.crank * math.sin(r), f.bb[1] - f.crank * math.cos(r))
    first = math.atan2(f.pedal[0] - f.bb[0], -(f.pedal[1] - f.bb[1]))
    tilt = 10.0 * (math.sin(r - math.pi / 2) - math.sin(first - math.pi / 2))
    t = math.radians(tilt)
    ox, oy = f.ankle[0] - f.pedal[0], f.ankle[1] - f.pedal[1]
    ankle = (p[0] + ox * math.cos(t) - oy * math.sin(t), p[1] + ox * math.sin(t) + oy * math.cos(t))
    a, b = math.dist(f.knee, f.hip), math.dist(f.ankle, f.knee)
    dx, dy = ankle[0] - f.hip[0], ankle[1] - f.hip[1]
    d = min(math.hypot(dx, dy), a + b - 0.5)
    c = max(-1.0, min(1.0, (a * a + d * d - b * b) / (2 * a * d)))
    s = math.atan2(dy, dx) - math.acos(c)  # the knee forward of the line from hip to ankle
    knee = (f.hip[0] + a * math.cos(s), f.hip[1] + a * math.sin(s))
    thigh = _deg((knee[0] - f.hip[0], knee[1] - f.hip[1])) - _deg(
        (f.knee[0] - f.hip[0], f.knee[1] - f.hip[1])
    )
    shin = _deg((ankle[0] - knee[0], ankle[1] - knee[1])) - _deg(
        (f.ankle[0] - f.knee[0], f.ankle[1] - f.knee[1])
    )
    return p, [thigh, shin - thigh, tilt - shin]


def _crank(c, f: Friend, x: float, y: float, p: tuple, k: float) -> None:
    ax, ay = _mark(f.name)
    to = lambda q: (x + k * (q[0] - ax), y + k * (q[1] - ay))  # noqa: E731
    paint = skia.Paint(AntiAlias=True, Color=skia.Color(52, 50, 54), StrokeWidth=5.0 * k,
                       StrokeCap=skia.Paint.kRound_Cap)  # fmt: skip
    c.drawLine(*to(f.bb), *to(p), paint)


def friend(c, f: Friend, x: float, y: float, k: float, s: float, tint) -> None:
    """One of the three on his bicycle, his wheels on (x, y), a px of his drawings k canvas px, s
    seconds into his ride: his pedals going round under his feet, his head bobbing as he laughs
    (the ride, 160.86; and the run home, bo/home.py, where they ride toward the two of them)."""
    stand = dabs.soft_strip(f.name, 2, True).stand / 2
    dabs.shadow(c, x + 30 * k / f.k, y + 4 * k / f.k, 0.75 * stand * k, 0.25)
    th = 360.0 * s / f.turn + f.first
    far, far_turns = _pedalling(f, th + 180.0)
    near, near_turns = _pedalling(f, th)
    _crank(c, f, x, y, far, k)  # behind: the far crank and leg
    far_tint = tuple(w * v for w, v in zip(tint, FAR))
    _legs(f.name).draw(c, x, y, k, far_turns, body=False, tint=far_tint)
    _friend(f.name).draw(c, x, y, k, [_laugh(s, f.laugh)], tint=tint)
    _crank(c, f, x, y, near, k)
    _legs(f.name).draw(c, x, y, k, near_turns, body=False, tint=tint)


def _laugh(s: float, ph: float) -> float:
    """How far his head is thrown back (degrees, back is less) as he laughs: in bursts, each a
    few soft bobs."""
    burst = (0.5 + 0.5 * math.sin(2 * math.pi * s / 3.3 + ph)) ** 2
    return -2.2 * burst * (0.5 + 0.5 * math.sin(2 * math.pi * s / 0.72 + 2 * ph))


@cache
def _ride_band(k: int) -> skia.Image:
    y0, y1, _speed, blur = RIDE_BANDS[k]
    canvas = _canvas("avenue_run", "cam_ride_bg", 61).canvas
    return streaming(canvas, y0 * F, y1 * F, blur * F, 14 * F if k else 1)


def riders(t: float, scale: float = 1.0) -> Take:
    """160.86 to 167.53: beside the three of them as they ride, laughing; ginkgo leaves
    stream past; one of them draws ahead a little and drops back."""
    T = Take(t, scale)
    with T.draw(view(Cam(0.5 * WIDE, 0.5 * TALL, WIDE))) as c:
        c.drawImage(canvas_image(_canvas("avenue_run", "cam_ride_bg", 61)), 0, 0, CUBIC)
        for k, (y0, _y1, speed, _blur) in enumerate(RIDE_BANDS):
            img = _ride_band(k)
            x = -((speed * F * (t - 150.0)) % img.width())
            for dx in (x, x + img.width()):
                c.drawImage(img, dx, y0 * F, CUBIC)
        glow(c, *_f(1700, 380), 700, (1.0, 0.86, 0.55), 0.18)
        s = t - T_RIDE
        u = 2 * math.pi * s / 6.4
        for f in FRIENDS:
            friend(c, f, f.x + 70 * f.drift * math.sin(u), f.y, f.k, s, WARM)
        dabs.falling(c, t, (0, -30, WIDE, TALL), 40, GINKGO, 22.0, fall=3.0, drift=-760.0, seed=6,
                     sway=20.0, turn=3.0)  # fmt: skip
    return T


def friends_ready() -> None:
    """The three of them painted, for the run home (bo/home.py)."""
    for f in FRIENDS:
        _friend(f.name)
        _legs(f.name)


def _riders_ready() -> None:
    for k in range(len(RIDE_BANDS)):
        _ride_band(k)
    for f in FRIENDS:
        _friend(f.name)
        _legs(f.name)


SHOTS = [
    Tab(
        147.5272,
        "gate",
        (gate_motif,),
        cam=((0.5, 0.5, 1.0), (0.5, 0.53, 0.9)),
        over=_gate,
        lit=_gate_light,
        also=_gate_ready,
        strokes=True,
        flat=True,
    ),
    Tab(
        151.97,
        "room",
        ("dorm_meet_bg",),
        cam=((0.5, 0.43, 1.0), (0.5, 0.415, 1.0)),  # (codex drew the bed high: no nearer)
        over=_meet,
        also=_meet_ready,
        flat=True,
    ),
    Tab(
        T_CANTEEN,
        "canteen",
        (canteen_motif,),
        cam=((0.5, 0.5, 1.0), (0.5, 0.49, 0.95)),
        over=_canteen,
        also=_canteen_ready,
        flat=True,
    ),
    Tab(
        T_DRILL,
        "training",
        ("drill_field",),
        cam=((0.5, 0.5, 1.0), (0.5, 0.53, 0.9)),
        over=_drill,
        also=_drill_ready,
        flat=True,
        seed=DRILL_SEED,
    ),
    Scene(T_RIDE, "riders", riders, prep=_riders_ready),
]
