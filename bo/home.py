"""Segment 6, 278.08 to 294.19: the run back (the field that follows is bo/field.py's, the end
bo/ending.py's).

278.08  on the footbridge the boy runs for the stairs and the man goes after him (meeting.py: the
        landing's last drawings; he runs on in the run's own drawings)
278.64  something upright passes close to the lens and we are side on to the two of them running
        back through his life, one place a bar, each place given way to the next by a post, a
        trunk or a pole passing close: the footbridge after rain, the ginkgo avenue of his
        university, the river road home from school at sunset, the village road at sunrise; and
        on, further back than the village road (the owner, 2026-12-07: the field had stood too
        long with nothing happening): the road past the camphor trees where the years went by,
        summer to spring, while he waited for his parents; the lane outside the gate on New
        Year's Eve, the one night they were home; the hill where his kite flew. The boy always a
        few strides ahead; the man, the hat against his ribs, cannot close the gap; in each place
        of his life the people of that time, alive, lost just before he reaches them
        (bo/memory.py).

Every figure is a strip of codex drawings painted apart from the places (bo/dabs.py): the runs
are drawn over our own pose guides, one drawing a frame, so that a foot on the ground stays where
it is put while the ground goes by (bo/runners.py: their swinging arms are ours).
"""

from __future__ import annotations

import math
from functools import cache

import numpy as np
import skia

from mv.engine.prims import hash01

from . import air, dabs, memory, runners
from .acting import K, ready
from .runners import BAND, BOY_H, MAN_H, V_BOY, V_MAN, VIEW
from .stage import TALL, WIDE, Cam, ease, lerp, motif, seg, wider
from .tableau import Tab, bright, glints

# ---- the run: 278.64 to 288.36 ---------------------------------------------------------------
# the two of them side on, one drawing a frame (bo/runners.py: codex's bodies, our swinging arms)
T_RUN = 278.638  # the bar: the first post passes, and they are side on
# where in the frame they run when the run begins (parts of VIEW): the boy at 40% of its width,
# the man at 70%, so that a remembered moment the boy has passed is a second away from the man
BOY_AT, MAN_AT = -0.10, 0.20
MORE = 0.13  # each place's picture carried on by its own edges mirrored, for the camera's way


def _boy_off(t: float) -> float:
    """The boy's place in the frame, canvas px from its middle: the camera goes with him."""
    return BOY_AT * VIEW


def _man_off(t: float) -> float:
    """The man's: he falls behind by the difference of their speeds."""
    return MAN_AT * VIEW + (V_BOY - V_MAN) * (t - T_RUN)


def pair(c, t: float, cx: float, feet: float, tint, reach: float = 0.0) -> None:
    """The two of them side on, running to the left, their feet on the line feet (canvas px);
    reach: how far the man's free hand is held out (bo/runners.py)."""
    runners.draw(c, runners.MAN, t, cx + _man_off(t), feet, MAN_H, tint, reach)
    runners.draw(c, runners.BOY, t, cx + _boy_off(t), feet, BOY_H, tint)


def _also(*names: str):
    """A Tab's also=: the cutouts' drawings and the runners painted before the frames need them."""
    go = ready(*names)

    def both() -> None:
        from .campus import friends_ready

        go()
        runners.prepare()
        friends_ready()

    return both


MARGIN = MORE * WIDE  # a place's picture carried on at both ends: its px x at MARGIN + x * K
START = round(WIDE * (1 + 2 * MORE)) - VIEW / 2 - 24.0  # the camera at its bar: the right end


def _at(x: float, y: float) -> tuple:
    """A place's picture px in canvas px."""
    return MARGIN + x * K, y * K


def _level(t0: float, start: float, x: float, at: float) -> float:
    """When the one running at `at` (a part of VIEW from the frame's middle) is level with
    canvas x, in the place of the bar t0 whose camera stood at `start` then."""
    return t0 + (start + at * VIEW - x) / V_BOY


def _place(name: str, t0: float, study: str, feet: float, tint, air_=None, strokes=False,
           start: float = START, memory_=None, reach=None, after=None,
           drawn: tuple = ()) -> Tab:  # fmt: skip
    """One place of the run: its picture (carried on at both ends), a camera that goes left with
    the boy from `start`, what is remembered there (bo/memory.py), the two of them (reach(t): how
    far the man's free hand is held out), and the place's own air; after: a light over all of
    it, the two of them too."""

    def src() -> np.ndarray:
        return wider(motif(study), MORE, MORE)

    src.__qualname__ = f"run_{study}"
    src.rev = 1

    def cam(t, shot, w, h):
        return Cam(start - V_BOY * (t - t0), feet * K - 0.30 * BAND, VIEW)

    def over(c, t, shot):
        cx = shot.cam_at(t).cx
        if air_ is not None:
            air_(c, t, shot, cx)
        if memory_ is not None:
            memory_(c, t, shot)
        pair(c, t, cx, feet * K, tint, reach(t) if reach is not None else 0.0)
        if after is not None:
            after(c, t, shot, cx)

    tab = Tab(t0, name, (study,), cam=cam, over=over, src=src, wide=round(WIDE * (1 + 2 * MORE)),
              also=_also(*MEMORY_STRIPS), breath=0.0, wind=0.0,
              strokes=strokes)  # fmt: skip
    tab.drawn = drawn  # (a light that changes the whole frame at once: bo/check.py)
    return tab


def _rain(c, t, shot, cx):
    air.rain(c, t, (cx - VIEW, -100, cx + VIEW, TALL + 100), 120, seed=4, slant=-0.35,
             length=46.0, alpha=0.26)  # fmt: skip


def _leaves(c, t, shot, cx):
    """Ginkgo leaves in the wind, blowing the way they run."""
    dabs.falling(c, t, (cx - VIEW, 0, cx + VIEW, TALL), 26,
                 [(0.98, 0.80, 0.22), (0.95, 0.70, 0.18), (1.0, 0.86, 0.35)], 16.0, fall=2.6,
                 drift=-520.0, seed=9, sway=18.0, turn=3.0)  # fmt: skip


def _water(c, t, shot, cx):
    glints(c, t, shot, bright(0.45, 0.78), n=220, bright_=0.7, gain=0.8)


# ---- what is remembered in each place (bo/memory.py) ---------------------------------------
T_AVENUE, T_RIVER, T_VILLAGE = 280.861, 283.083, 285.305
GAP = (MAN_AT - BOY_AT) * VIEW / V_BOY  # how long after the boy the man is level with a thing


def _ramp(t: float, t0: float, t1: float, t2: float, t3: float) -> float:
    """0 before t0, up to 1 by t1, 1 until t2, down to 0 by t3."""
    return ease(seg(t, t0, t1)) * (1.0 - ease(seg(t, t2, t3)))


# the university: his three friends (bo/campus.py's riders) ride toward the two of them on the
# far side of the path, laughing; as the boy runs past them the wind takes them, the last rider
# first, the first one's face the last, just before the man would meet him
RIDE_Y, RIDE_V, RIDE_TALL = 745.0 * K, 300.0, 150.0 * K  # their wheels; speed; the middle one
T_MEET = T_AVENUE + 0.95  # the first of them is level with the boy
RIDE_X = START + BOY_AT * VIEW - (T_MEET - T_AVENUE) * (RIDE_V + V_BOY)  # the first, at T_AVENUE
RIDERS = ((2, 0.0, 0.0), (1, -175.0, -6.0), (0, -340.0, 4.0))  # who (FRIENDS), where (canvas px)
RIDE_BOX = (-520.0, -330.0, 210.0, 40.0)  # all of them, about the first one's wheels
SCATTER = (T_MEET + 0.08, T_MEET + (MAN_AT - BOY_AT) * VIEW / (RIDE_V + V_BOY) - 0.06)


def _ride_at(t: float) -> tuple:
    return RIDE_X + RIDE_V * (t - T_AVENUE), RIDE_Y


def _riders(c, t: float) -> None:
    from .campus import FRIENDS, friend

    x, y = _ride_at(t)
    mid = FRIENDS[1]
    k = RIDE_TALL / (dabs.soft_strip(mid.name, 2, True).stand / 2)
    for who, dx, dy in RIDERS:  # the far ones first
        friend(c, FRIENDS[who], x + dx, y + dy, k, t - T_AVENUE + 1.7 * who, (1.0, 0.91, 0.76))


def _uni(c, t, shot):
    memory.scatter(c, t, _riders, _ride_at, RIDE_BOX, SCATTER, RIDE_V)


# the school: his friend waits astride his bicycle at the roadside, calling and waving him on;
# the river's own strokes are laid over him from the wheels up, the waving hand the last
PAL_FOOT, PAL_TALL = _at(880.0, 765.0), 135.0 * K  # his foot on the road; his height, no arm
PAL_SHOULDER, PAL_ELBOW = (590.0, 262.0), (668.0, 150.0)  # in sch_wait's px
T_PAL = _level(T_RIVER, START, PAL_FOOT[0], BOY_AT)
PAINTED = (T_PAL + 0.15, T_PAL + GAP - 0.08)


@cache
def _pal_arm() -> dabs.Rig:
    arm = memory.part("sch_wait", "sch_wait_b")
    way = (PAL_ELBOW[0] - PAL_SHOULDER[0], PAL_ELBOW[1] - PAL_SHOULDER[1])
    upper, fore = memory.split(arm, PAL_ELBOW, way)
    pieces = [(memory.outline(upper), PAL_SHOULDER, None), (memory.outline(fore), PAL_ELBOW, 0)]
    return dabs.Rig("sch_wait", 0, pieces, up=1, fine=True)


def _pal_wave(t: float) -> list:
    w = math.sin(math.tau * 2.1 * (t - T_RIVER))
    return [4.0 * math.sin(math.tau * 2.1 * (t - T_RIVER) - 0.7), 20.0 * w]


def _pal(c, t: float, turns=None) -> None:
    body = dabs.soft_strip("sch_wait_b", 1, True)
    k = PAL_TALL / body.stand
    tint = (1.0, 0.85, 0.74)
    body.draw(c, PAL_FOOT[0], PAL_FOOT[1], PAL_TALL, 0.5, loop=False, tint=tint)
    _pal_arm().draw(c, PAL_FOOT[0], PAL_FOOT[1], k, turns or _pal_wave(t), body=False, tint=tint)


@cache
def _pal_sweep() -> tuple:
    """Where he is, his arm at every place of its wave: a box (canvas px) and a mask in it."""
    k = PAL_TALL / dabs.soft_strip("sch_wait_b", 1, True).stand
    x0, y0 = int(PAL_FOOT[0] - 700 * k), int(PAL_FOOT[1] - 1000 * k)
    w, h = int(1400 * k), int(1060 * k)
    m = np.zeros((h, w), bool)
    for q in range(9):
        a = 20.0 * math.sin(math.tau * q / 9)
        turns = [4.0 * math.sin(math.tau * q / 9 - 0.7), a]
        px = memory.layer(lambda c: _pal(c, 0.0, turns), x0, y0, w, h)  # noqa: B023
        m |= px[..., 3] > 0.05
    from scipy import ndimage

    return (x0, y0), ndimage.binary_dilation(m, iterations=6)


def _sch(c, t, shot):
    memory.painted_over(c, t, _pal, _pal_sweep, shot.states()[0], PAINTED, "pal2")


# home: his grandmother on her stool outside the gate, fanning herself, the dog beside her; she
# waves the fan at the boy; the minibus that took him away comes up behind the man and goes by
# between them, and when it has passed there is the stool and her fan on it. The man's free hand
# goes out to her as it covers her.
GRAN_FOOT, GRAN_TALL = _at(880.0, 692.0), 134.0 * K  # her feet; sitting, with the stool
GRAN_ELBOW = (318.0, 498.0)  # in gran_sit's px: the forearm, the hand and the fan turn about it
DOG_FOOT, DOG_TALL = _at(1018.0, 702.0), 94.0 * K
DOG_TAIL = ((0, 267), (17, 167), (83, 113), (167, 100), (242, 130), (283, 192), (280, 267),
            (250, 317), (217, 342), (208, 372), (125, 372), (50, 358), (8, 325))  # fmt: skip
DOG_BASE = (167.0, 362.0)
T_GRAN = _level(T_VILLAGE, START, GRAN_FOOT[0], BOY_AT)
HER_LEFT, DOG_RIGHT = GRAN_FOOT[0] - 70.0 * K, DOG_FOOT[0] + 55.0 * K
LANE, BUS_TALL = 715.0 * K, 325.0 * K
BUS_FRONT = (1247.0 - 651.2) * BUS_TALL / 826.0  # from its mark (its wheels' middle) to its front
BUS_LONG = 1247.0 * BUS_TALL / 826.0
BUS_V = 1000.0  # canvas px a second along the road, to the left: over the frame it goes slower
T_DOG_MAN = _level(T_VILLAGE, START, DOG_RIGHT, MAN_AT)  # its back leaves the dog's place then
T_COVER = T_DOG_MAN - (BUS_LONG - (DOG_RIGHT - HER_LEFT)) / BUS_V  # its front at her far side
T_HIDDEN = (T_COVER + T_DOG_MAN) / 2  # both wholly behind it
T_EMPTY = T_DOG_MAN + 0.12  # the stool is seen again


def _bus_mark(t: float) -> float:
    return HER_LEFT + BUS_FRONT - BUS_V * (t - T_COVER)


@cache
def _gran_arm() -> dabs.Rig:
    fan = memory.outline(memory.part("gran_sit", "gran_sit_b"))
    return dabs.Rig("gran_sit", 0, [(fan, GRAN_ELBOW, None)], up=1, fine=True)


@cache
def _dog() -> dabs.Rig:
    return dabs.Rig("dog_stand", 0, [(DOG_TAIL, DOG_BASE, None)], up=1, fine=True)


@cache
def _stool_off() -> tuple:
    """Where the stool with her fan (stool_fan) lies in gran_sit's px: the same stool."""
    import cv2

    a, ax, ay, _ = memory._cell("gran_sit")
    b, bx, by, _ = memory._cell("stool_fan")
    gray = lambda p: p[..., :3].mean(-1) * (p[..., 3] / 255) + 128 * (1 - p[..., 3] / 255)  # noqa: E731
    pa, pb = gray(a).astype(np.float32), gray(b).astype(np.float32)
    leg = pb[int(0.55 * pb.shape[0]) :, : int(0.8 * pb.shape[1])]  # its legs, below the fan
    hit = cv2.matchTemplate(pa, np.ascontiguousarray(leg), cv2.TM_CCOEFF_NORMED)
    _, _, _, (mx, my) = cv2.minMaxLoc(hit)
    return mx - ax, my - int(0.55 * pb.shape[0]) - ay, bx, by


def _home_people(c, t: float) -> None:
    near = _ramp(t, T_GRAN - 0.75, T_GRAN - 0.35, T_GRAN + 0.55, T_GRAN + 0.95)
    tint = (1.0, 0.97, 0.91)
    body = dabs.soft_strip("gran_sit_b", 1, True)
    k = GRAN_TALL / body.stand
    body.draw(c, GRAN_FOOT[0], GRAN_FOOT[1], GRAN_TALL, 0.5, loop=False, tint=tint)
    fan = 7.0 * math.sin(math.tau * 1.15 * (t - T_VILLAGE))
    fan = fan * (1 - near) + near * (-16.0 + 17.0 * math.sin(math.tau * 2.0 * (t - T_VILLAGE)))
    _gran_arm().draw(c, GRAN_FOOT[0], GRAN_FOOT[1], k, [fan], body=False, tint=tint)
    dog = dabs.soft_strip("dog_stand", 1, True)
    kd = DOG_TALL / dog.stand
    wag = (6.0 + 9.0 * near) * math.sin(math.tau * (2.6 + 2.4 * near) * (t - T_VILLAGE))
    _dog().draw(c, DOG_FOOT[0], DOG_FOOT[1], kd, [wag], tint=tint)


def _vil(c, t, shot):
    gk = GRAN_TALL / dabs.soft_strip("gran_sit_b", 1, True).stand
    if t < T_HIDDEN:
        _home_people(c, t)
    else:  # her stool, her fan on it
        ox, oy, bx, by = _stool_off()
        st = dabs.soft_strip("stool_fan", 1, True)
        st.draw(c, GRAN_FOOT[0] + gk * (ox + bx), GRAN_FOOT[1] + gk * (oy + by), gk * st.stand,
                0.5, loop=False, tint=(1.0, 0.97, 0.91))  # fmt: skip
    gone = BUS_V * (t - T_COVER)
    memory.bus(c, t, _bus_mark(t), LANE, BUS_TALL, gone, BUS_V, face=-1.0)


def _reach(t: float) -> float:
    """How far the man's free hand is held out to her: as the bus comes over her, until he has
    seen the stool."""
    return _ramp(t, T_COVER - 0.30, T_COVER + 0.05, T_EMPTY + 0.10, T_EMPTY + 0.45)


# ---- further back: the years, the New Year, the kite (the owner, 2026-12-07) -------------------
T_SEASONS, T_NEWYEAR, T_HILL = 287.527, 289.749, 291.972


# the years he waited: the road past the camphor trees, summer at the left to spring at the right
# (rn_seasons); they run through them backward, from the spring he left to the first summer.
# Leaves come down only from the autumn tree, snow over the winter one, petals from the blossom.
LEAF = ((0.85, 0.55, 0.23), (0.79, 0.39, 0.18), (0.89, 0.69, 0.29), (0.66, 0.31, 0.16))
SNOW = ((0.97, 0.97, 1.0), (0.92, 0.94, 0.99))
PETAL = ((0.98, 0.84, 0.87), (1.0, 0.91, 0.93), (0.96, 0.75, 0.80))
SEASON_FEET = 836.0


def _seasons(c, t, shot, cx):
    top, low = (SEASON_FEET - 430.0) * K, SEASON_FEET * K
    x = [MARGIN + px * K for px in (300.0, 650.0, 1250.0, 1672.0)]
    dabs.falling(c, t, (x[0], top, x[1], low), 14, LEAF, 15.0, fall=2.6, drift=-240.0, seed=21,
                 sway=16.0, turn=0.7)  # fmt: skip
    dabs.falling(c, t, (x[1], top, x[2], low), 44, SNOW, 6.5, fall=3.4, drift=-110.0, seed=22,
                 sway=10.0, turn=0.0, round_=True)  # fmt: skip
    dabs.falling(c, t, (x[2], top, x[3], low), 16, PETAL, 8.5, fall=3.0, drift=-200.0, seed=23,
                 sway=14.0, turn=0.5)  # fmt: skip


# New Year's Eve: his father and mother in front of their open gateway, the one night they were
# home (rn_newyear, ny_parents): she waves him in, he bends with his arms open to swing him up
# onto his shoulders. The boy runs past them on the beat; on the next beat the night's biggest
# firework opens over the lane, and when its light goes, so are they.
PAR_FOOT = _at(815.0, 790.0)  # their mark (ny_parents' feet), on the far side of the lane
PAR_K = 185.0 * K / 820.0  # canvas px a px of the drawing: the father 185 px of the picture tall
PAR_SHOULDER = (200.0, 262.0)  # in ny_parents' px: her raised arm turns about it
T_PAR = _level(T_NEWYEAR, START, PAR_FOOT[0], BOY_AT)  # the boy is level with them
T_FLASH = 291.416  # the beat after: the big firework, overhead
BURSTS = (  # (when it opens, its colour, how bright its light on the lane, where: canvas px)
    (290.03, (1.0, 0.56, 0.36), 0.20, -300.0),
    (290.58, (0.72, 1.0, 0.74), 0.16, 420.0),
    (T_FLASH, (1.0, 0.84, 0.58), 0.97, 80.0),
)  # fmt: skip
NIGHT = (0.84, 0.76, 0.86)  # the two runners in the lane: lantern light, night blue


@cache
def _par_arm() -> dabs.Rig:
    wave = memory.outline(memory.part("ny_parents", "ny_parents_b"))
    return dabs.Rig("ny_parents", 0, [(wave, PAR_SHOULDER, None)], up=1, fine=True, seam=2.0)


def _parents(c, t, shot):
    keep = 1.0 - ease(seg(t, T_FLASH + 0.04, T_FLASH + 0.12))
    if keep <= 0.0:
        return
    x, y = PAR_FOOT
    body = dabs.soft_strip("ny_parents_b", 1, True)
    tint = (1.0, 0.9, 0.84)
    if keep < 1.0:
        c.saveLayerAlpha(skia.Rect(x - 400, y - 400, x + 400, y + 40), int(255 * keep))
    c.save()
    c.translate(x, y)  # they breathe, laughing
    c.scale(1.0, 1.0 + 0.006 * math.sin(math.tau * 1.3 * (t - T_NEWYEAR)))
    c.translate(-x, -y)
    body.draw(c, x, y, PAR_K * body.stand, 0.5, loop=False, tint=tint, detail=3)
    wave = 16.0 * math.sin(math.tau * 2.2 * (t - T_NEWYEAR))
    _par_arm().draw(c, x, y, PAR_K, [wave], body=False, tint=tint)
    c.restore()
    if keep < 1.0:
        c.restore()


def _embers(c, t: float, t0: float, x: float, top: float, rgb, n: int, seed: int) -> None:
    """What comes down out of a firework that opened above the frame: glowing bits drifting down
    into it slowly, cooling as they go."""
    age = t - t0
    if not 0.15 < age < 2.4:
        return
    for i in range(n):
        v = [float(hash01(i, seed * 17 + q)) for q in range(4)]
        a = age - 0.15 - 0.25 * v[0]
        if a <= 0.0:
            continue
        gx = x + (v[1] - 0.5) * 900.0 - 60.0 * a
        gy = top - 30.0 + 70.0 * a + 45.0 * a * a * (0.6 + 0.8 * v[2])
        fade = max(0.0, 1.0 - a / (1.6 + 0.5 * v[3]))
        col = tuple(p + (1.0 - p) * 0.25 * fade for p in (1.0, 0.78, 0.42))  # a cooling ember
        dabs.dab(c, gx, gy - 2.5, gx, gy, 5.0 + 2.5 * v[3], col, seed + i, 0.9 * fade)


def _ny_light(c, t, shot, cx):
    """The fireworks over the lane, seen by their light: each opens just above the frame and
    lights the lane, the wall and the people from above in its colour, and its embers come down
    into it."""
    top = shot.cam_at(t).cy - BAND / 2
    for k, (t0, rgb, peak, dx) in enumerate(BURSTS):
        age = t - t0
        if not 0.0 <= age < 2.4:
            continue
        f = peak * min(1.0, age / 0.05) * math.exp(-age / 0.5)
        x = PAR_FOOT[0] + dx
        hot = skia.Color4f(*rgb, f).toColor()
        mid = skia.Color4f(*rgb, 0.5 * f).toColor()
        none = skia.Color4f(*rgb, 0.0).toColor()
        shader = skia.GradientShader.MakeRadial(skia.Point(x, top - 120.0), 1300.0,
                                                [hot, mid, none], [0.0, 0.35, 1.0])  # fmt: skip
        c.drawPaint(skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kScreen))
        _embers(c, t, t0, x, top, rgb, 10 if k < 2 else 22, 40 + k)


def _ny_reach(t: float) -> float:
    """His free hand goes out to them as the light takes them."""
    return _ramp(t, T_FLASH - 0.30, T_FLASH + 0.05, T_FLASH + 0.35, T_FLASH + 0.75)


# the hill where his kite flew (rn_hill; the kite of the village, kite_fly16): it flies over the
# crest, its string caught in the grass; the boy runs past where the string goes in, on the beat
# the wind takes it out of the grass, and the kite goes up and away, its string trailing out of
# the man's reach.
HILL_FEET = 841.0
T_KITE = 292.15  # the boy runs past where the string goes into the grass
KITE_END = (START + BOY_AT * VIEW - V_BOY * (T_KITE - T_HILL), 801.0 * K)  # (canvas px)
T_FREE = 292.527  # on the beat: the string comes out of the grass
KITE_H = 300.0  # the kite with its tail, canvas px


def _kite_at(t: float) -> tuple:
    """The kite's head (canvas px), how it leans, and how near (1: as it flew)."""
    u = t - T_HILL
    x = KITE_END[0] - 340.0 + 26.0 * math.sin(0.9 * u + 0.4) + 8.0 * math.sin(2.3 * u)
    y = 770.0 + 14.0 * math.sin(1.7 * u + 1.1)
    lean = -8.0 + 6.0 * math.sin(0.9 * u + 1.9)
    g = ease(seg(t, T_FREE, T_FREE + 1.6))  # free: up and away on the wind
    a = max(0.0, t - T_FREE)
    return x - 300.0 * a - 120.0 * g, y - 330.0 * g, lean - 10.0 * g, 1.0 - 0.3 * g


def _hill(c, t, shot, cx):
    from .village import _kite_sprite, _pose, _string

    x, y, lean, near = _kite_at(t)
    tie = (x + 5.0 * near, y + 18.0 * near)
    lift = ease(seg(t, T_FREE, T_FREE + 0.9))
    end = (lerp(KITE_END[0], tie[0] + 90.0, lift), lerp(KITE_END[1], tie[1] + 260.0, lift))
    _string(c, end, tie, (0.0, 40.0 + 14.0 * math.sin(1.3 * t) + 60.0 * lift))
    _kite_sprite().draw(c, x, y, KITE_H * near, _pose(t, T_HILL, 2, 16), turn=lean)


def _hill_reach(t: float) -> float:
    """His hand goes out after the string, too late."""
    return _ramp(t, T_KITE + GAP - 0.45, T_KITE + GAP - 0.1, T_KITE + GAP + 0.4, T_KITE + GAP + 0.8)


MEMORY_STRIPS = ("sch_wait", "sch_wait_b", "gran_sit", "gran_sit_b", "stool_fan", "dog_stand",
                 "bus_side", "ny_parents", "ny_parents_b", "kite_fly16")  # fmt: skip


PLACES = [
    _place(
        "run_deck",
        T_RUN,
        "cty_op_deck",
        822.0,
        (0.62, 0.68, 0.98),
        _rain,
    ),  # fmt: skip
    _place(
        "run_avenue", T_AVENUE, "cam_ride_bg", 838.0, (1.0, 0.91, 0.76), _leaves, memory_=_uni
    ),  # fmt: skip
    _place(
        "run_river",
        T_RIVER,
        "rn_river",
        842.0,
        (1.0, 0.85, 0.74),
        _water,
        strokes=True,
        memory_=_sch,
    ),  # fmt: skip
    _place(
        "run_village", T_VILLAGE, "vil_run", 765.0, (1.0, 0.97, 0.91), memory_=_vil, reach=_reach
    ),  # fmt: skip
    _place("run_seasons", T_SEASONS, "rn_seasons", SEASON_FEET, (1.0, 0.95, 0.9), _seasons),
    _place(
        "run_newyear",
        T_NEWYEAR,
        "rn_newyear",
        822.0,
        NIGHT,
        memory_=_parents,
        reach=_ny_reach,
        after=_ny_light,
        drawn=tuple(b[0] for b in BURSTS),
    ),  # fmt: skip
    _place("run_kite", T_HILL, "rn_hill", HILL_FEET, (1.0, 0.98, 0.95), _hill, reach=_hill_reach),
]


SHOTS = [*PLACES]  # the field that follows is bo/field.py's
