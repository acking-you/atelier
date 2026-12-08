"""Segment 6's field (294.19 to 303.08, and again after the birds, from 314.19): the place of the
album's first page, at dawn, painted, as the run brings the two of them into it.

One picture, seen from one place, every figure at the size the run gave it; the camera never
moves (any move over this canvas makes its strokes shimmer) and nothing in the place moves either
(wind in the rice, lights on the water: the owner saw both as flicker); the two of them are alive.

294.19  the run's last post passes and it is the field (behind it the camera has stopped): the
        boy turns down the path and runs; the man brakes at its mouth and bends over, out of
        breath. On the hardest hit (296.42) he straightens.
297.00  (from here the owner asked for more fluid acting, 2026-12-07; and then that the man
        look where the boy is.) His head turns to the boy, down the path, until we see his face
        from the side, and his empty hand goes out after him (man_reach16: codex's sixteen
        drawings from the one he stands in), furthest as LRC 59 ends (he never said goodbye, he
        watched him go); his fingers close on nothing, the arm comes down, and he stands looking
        after him while the boy runs on down the path, smaller and smaller. The low sun's light
        grows. (303.08: the boy close, bo/ending.py.)
314.19  the field again (a cut from his face, bo/ending.py): the man alone, still looking where the
        boy went, the last of the birds crossing the sky into the sun there. Now, too late, he waves
        (man_wave16): a small slow wave, held up still on the long breath (316.42); it comes down
        and his head turns away and bows. On 318.64 the owner's sentence begins, written into the
        picture a character a beat (bo/lettering.py), and with its first words he puts the boy's hat
        on (man_hat16, on twos). Into the bar 320.86 he turns to the way on (man_turn, eight
        drawings, the head first), and on 322.53 his first step comes down: he walks on to the right
        under the sentence, a step a beat (bo/walker.py: his own pose at every frame, a planted foot
        never sliding), his eyes on the ground at first, then up.
325.31  (the album, bo/ending.py, draws back from the picture and takes him on.)
"""

from __future__ import annotations

import math
from functools import cache

import skia

from mv.engine.prims import hash01

from . import birds, dabs, gait, lettering, runners, walker
from .acting import K, drawing_at, indexed, ready
from .home import BOY_AT, MAN_AT, T_RUN, _man_off
from .runners import BOY_H, FPS, MAN_H, V_BOY, V_MAN, VIEW
from .stage import BAR, Cam, W, ease, lerp, seg
from .tableau import Tab

TAU = 2 * math.pi
TINT = (1.0, 0.96, 0.9)
FIGURES = ("boy_back", "fd_hi")

T_FIELD = 294.194  # the bar: a post passes and it is the field, the run's last place
T_TURN = T_FIELD + 0.833  # the boy turns off the ridge, down the path
RIDGE = 827.0  # their feet on the near ridge (picture px of fd_master)
MOUTH = (700.0, 827.0)  # where the path leaves the ridge
FAR = (686.0, 488.0)  # where it meets the horizon, under the low sun
SUN = (680.0, 385.0)  # the sun itself
# The camera stands still from the first frame: where the run's camera is as the post passes, so
# that the boy, running on across the frame from where the run had him, reaches the path on LRC
# 59; and as high as holds the sun and the near ridge (behind the post the two of them come down).
CAM = Cam(MOUTH[0] * K - BOY_AT * VIEW + V_BOY * (T_TURN - T_FIELD), 600.0 * K, VIEW)
T_CLOSE = 303.08  # the boy, close (bo/ending.py), until the field is painted back
T_AFTER = 314.194  # the bar: the field again, the man alone
T_ALBUM = 325.31  # the outro's accent: the camera begins to draw back (bo/ending.py)
BRAKE_X = 1135.0  # where his run brings him to fd_m1's braking step (picture px)
T_BRAKE = T_FIELD + (CAM.cx + MAN_AT * VIEW + (V_BOY - V_MAN) * (T_FIELD - T_RUN)
                     - BRAKE_X * K) / V_MAN  # fmt: skip
T_NEW = 297.0  # (before this the cut is as the owner approved it: nothing of it changes)

# ---- the boy: down the path, on and on, until we are with him (bo/ending.py) -----------------
EARLY = (298.638, 1.30)  # the way he went down the path in the approved cut: until, how deep
V_PATH = 0.0850  # how fast he goes on from T_NEW (depths a second: as he was going)


def _early(t: float) -> float:
    u = seg(t, T_TURN, EARLY[0])
    return lerp(1.0, EARLY[1], 1.0 - (1.0 - u) ** 1.4)


def _deep(t: float) -> float:
    """How deep down the path the boy is (1 at the ridge)."""
    return _early(t) if t <= T_NEW else _early(T_NEW) + V_PATH * (t - T_NEW)


# ---- the man in the field's own drawings (fd_hi), each held until the next --------------------
HIS = (
    (T_FIELD, "fd_master"), (T_BRAKE, "fd_m1"), (T_BRAKE + 0.40, "fd_m2"),
    (T_BRAKE + 0.85, "fd_m3"),  # bent over, out of breath
    (296.05, "fd_m5"), (296.25, "fd_m6"), (296.42, "fd_m7"),  # on the hit he straightens
)  # fmt: skip
# the reach (man_reach16: codex's sixteen drawings from the one he stands in, fd_m7; the owner,
# 2026-12-07: where he looked was plainly wrong, he must look at the boy): on T_NEW his head
# turns to the boy, down the path, until we see his face from the side; his empty hand goes out
# after him, furthest on the hit inside LRC 59 (297.85), and is held as the line ends; his
# fingers close on nothing, the arm comes down at the pace an arm falls, and he stands and
# looks after him; at the last his head sinks a little
REACH = "man_reach16"
# where its first drawing lies on fd_m7 (measured on the frames either side of T_NEW: canvas px
# to the right and down of his mark, and how large beside his height in the field's drawings)
REACH_AT = (-3.2 * VIEW / W, 2.0 * VIEW / W, 0.987)
REACHES = (
    (T_NEW, 1), (297.10, 2), (297.20, 3),
    (297.40, 4), (297.50, 5), (297.60, 6), (297.72, 7), (297.85, 8),
    (299.60, 9), (300.00, 10), (300.13, 11), (300.27, 12), (300.40, 13), (300.53, 14),
    (302.00, 15),
)  # fmt: skip
T_FEET = (1003.0, 827.0)  # where he stands on the ridge (picture px)
STANDS = 373.0  # how tall he stands in the field's drawings, bare-headed (fd_hi's px)

# ---- the man after the light: the hat, the turn, and he walks on -----------------------------
T_SIGH = 316.416  # the bar: a long breath
T_HAT = 318.638  # the bar of the sentence's first character: he puts the hat on
HAT = "man_hat16"
# the goodbye he did not say (man_wave16): when the field is painted back he is still looking
# where the boy went, the last of the birds going into the sun there; and now, too late, he
# lifts his hand and waves, a small slow wave, twice; on the long breath it is held up, still;
# then it comes down and his head turns away and bows (its last drawing is the hat's first)
WAVE = "man_wave16"
WAVES = (
    (T_AFTER, 0), (315.00, 1), (315.07, 2), (315.13, 3), (315.20, 4), (315.30, 5),
    (315.43, 6), (315.53, 7), (315.70, 8), (315.80, 9), (315.97, 8), (316.07, 6), (316.17, 7),
    (316.33, 8), (T_SIGH, 10), (317.00, 11), (317.13, 12), (317.23, 13), (317.37, 14),
    (317.60, 15),
)  # fmt: skip
# with the sentence's first words the hat goes up and on, on twos (the hand with it is already
# leaving his side when the hat's drawings take over from the wave's: the change of sheet lies
# in a movement); his hand rests on its crown a moment; and the arm comes down, on threes
T_PUTS = T_HAT - 0.20
PUTS = ((T_PUTS, 1), (T_HAT - 0.10, 2),
        *((T_HAT + 0.0667 * n, n + 3) for n in range(8)),
        (T_HAT + 1.00, 11), (T_HAT + 1.10, 12), (T_HAT + 1.20, 13), (T_HAT + 1.30, 14),
        (T_HAT + 1.40, 15))  # fmt: skip
T_BODY = 320.70  # through the bar 320.86 he turns: his head first, then all of him
TURN = tuple((T_BODY + 0.0667 * n, n + 1) for n in range(6))  # man_turn's drawings, on twos
# our legs take him as the turn's last drawing (man_turn's own last, in profile, is left out):
# the change from codex's whole drawings to the figure that walks is one more drawing of the
# turn, where every drawing differs from the one before, and not two drawings of one pose
T_OURS = T_BODY + 0.0667 * 6
T_LAND = 322.527  # a beat: his first foot comes down, and then one on every beat
STEP = 0.40  # footfall to footfall, parts of his height: a quiet walk at this song's pace
T_GO = T_LAND - gait.Walk.air - gait.PEEL  # his heel begins to rise
# his head as he goes (walker's heads, man_glance8): he sets off looking at the ground, and
# lifts his head as the sentence ends over him; on his last steps in the field he looks back
# over his shoulder at it, once, without stopping (on twos; the look held for a beat and a
# half), and as he comes to the page's edge he faces the way he is going, his chin up
T_BOWS = (T_GO - 0.2, T_LAND + 0.3, 323.6, 324.9)  # it sinks; it is down; it comes up
BOWED = 13.0  # degrees
GLANCE = ((325.60, 1), (325.70, 2), (325.80, 3), (325.93, 4), (326.90, 5), (327.03, 6),
          (327.17, 7))  # fmt: skip


def _head(t: float) -> tuple:
    """Which of his heads at t, and how far it is bowed (degrees)."""
    bowed = BOWED * (ease(seg(t, *T_BOWS[:2])) - ease(seg(t, *T_BOWS[2:])))
    bowed += 3.0 * math.sin(math.pi * seg(t, GLANCE[3][0], GLANCE[4][0]))  # (a little, looking)
    return (drawing_at(t, GLANCE) if t >= GLANCE[0][0] else 0), bowed


@cache
def _walk():
    return walker.figure(3).walk(T_LAND, step=STEP)


@cache
def _sizes() -> tuple:
    """How large each of his three figures is laid, so that he is one size through them: the
    hat strip as tall (bare-headed) as he stands in the field's drawings, the turn as tall (the
    hat on) as the hat strip's last drawing, the walking figure as tall as the turn's last (a px
    of each strip in canvas px; and the walking figure's standing height)."""
    hat, turn = walker.whole(HAT, True), walker.whole("man_turn")
    k_hat = STANDS * K / 2 / hat.tall[0]
    k_turn = k_hat * hat.tall[-1] / turn.tall[0]
    return k_hat, k_turn, k_turn * turn.tall[-2] * 864.0 / 863.0


@cache
def _bare() -> tuple:
    """How large his two bare-headed strips are laid (the reach, the wave): as tall as he
    stands in the field's drawings."""
    return STANDS * K / 2 / _reach().tall[0], STANDS * K / 2 / walker.whole(WAVE, True).tall[0]


def _reach() -> walker.Toned:
    """The reach's drawings, painted as the field's own are (as large as drawn) and in their
    colours: they take over from one of them in the middle of the shot."""
    return walker.whole(REACH, True, 1, "field")


def _breath(t: float, quick: float, calm: float) -> float:
    """How much taller than drawn one of them stands at t: out of breath after the run (quick
    breaths), then breathing slowly; a held drawing is never dead still."""
    k = ease(seg(t, T_BRAKE + 0.3, T_BRAKE + 4.0))
    return (0.009 * (1.0 - k) * math.sin(TAU * quick * t)
            + 0.005 * k * math.sin(TAU * calm * t + 1.3))  # fmt: skip


@cache
def _his() -> tuple:
    return indexed("fd_hi", HIS)


def _ready() -> None:
    ready(*FIGURES)()
    runners.prepare()
    walker.ready()
    walker.whole(HAT, True), walker.whole("man_turn")
    _reach(), walker.whole(WAVE, True)
    birds.held()
    lettering.ready(CAPTION, CAPTION_SIZE, CAPTION_INK)


# ---- the two of them ---------------------------------------------------------------------------
def _path(d: float) -> tuple:
    """A place on the path d deep (1 at the ridge) in canvas px, and how small things are there."""
    return (
        (FAR[0] + (MOUTH[0] - FAR[0]) / d) * K,
        (FAR[1] + (MOUTH[1] - FAR[1]) / d) * K,
        1.0 / d,
    )


def _boy(c, t: float) -> None:
    if t >= T_CLOSE:  # (from here he is close: bo/ending.py; and then gone)
        return
    if t < T_TURN:  # still running along the ridge, as he ran through the run
        x0 = CAM.cx + BOY_AT * VIEW
        runners.draw(c, runners.BOY, t, x0 - V_BOY * (t - T_FIELD), RIDGE * K, BOY_H, TINT)
        return
    x, y, k = _path(_deep(t))  # down the path, seen from behind, on twos, until we cut to him
    run = dabs.soft_strip("boy_back", 1, True)
    i = math.floor((t - T_TURN) * FPS / 2)
    run.draw(c, x, y, BOY_H * k, (i % 16 + 0.5) / 16, tint=TINT, detail=3)


def _reaching(c, t: float) -> None:
    """He looks after the boy and reaches for him (man_reach16), breathing about his feet."""
    fx, fy = T_FEET[0] * K, RIDGE * K
    c.save()
    c.translate(fx, fy)
    c.scale(1.0, 1.0 + _breath(t, 1.05, 0.42))
    c.translate(-fx, -fy)
    _reach().draw(c, fx + REACH_AT[0], fy + REACH_AT[1], _bare()[0] * REACH_AT[2],
                  drawing_at(t, REACHES), TINT, shadow=False)  # fmt: skip
    c.restore()


def walk_x(t: float) -> float:
    """Where his hips are along the ridge as he goes on (canvas px)."""
    return T_FEET[0] * K + _walk().x(t) * _sizes()[2]


def walker_at(c, t: float) -> None:
    """Him after the light (canvas px; the album draws him with this too): from behind, the hat
    put on, turning, and walking on to the right."""
    x, feet = T_FEET[0] * K, RIDGE * K
    k_hat, k_turn, tall = _sizes()
    if t >= T_OURS:
        w = _walk()
        still = 1.0 - ease(seg(t, T_GO - 0.3, T_GO))  # he breathes while he stands
        head, nod = _head(t)
        walker.draw(c, w.pose(t), x - w.lead * tall, feet, tall, TINT,
                    breath=0.005 * still * math.sin(TAU * 0.36 * t + 0.6), head=head, nod=nod)
        return
    sigh = math.sin(math.pi * seg(t, T_SIGH, T_SIGH + 2.2) ** 0.7)
    deep = 0.005 * math.sin(TAU * 0.36 * t + 0.6) + 0.012 * sigh
    c.save()
    c.translate(x, feet)
    c.scale(1.0, 1.0 + deep)
    c.translate(-x, -feet)
    if t >= T_BODY:
        walker.whole("man_turn").draw(c, x, feet, k_turn, drawing_at(t, TURN), TINT)
    elif t < T_PUTS:
        walker.whole(WAVE, True).draw(c, x, feet, _bare()[1], drawing_at(t, WAVES), TINT)
    else:
        walker.whole(HAT, True).draw(c, x, feet, k_hat, drawing_at(t, PUTS), TINT)
    c.restore()


def _man(c, t: float) -> None:
    if t >= T_ALBUM:  # (the album draws him, walking out of the picture)
        return
    if t >= T_AFTER:
        walker_at(c, t)
        return
    if t < T_BRAKE:  # running in along the ridge
        x0 = CAM.cx + _man_off(T_FIELD)
        runners.draw(c, runners.MAN, t, x0 - V_MAN * (t - T_FIELD), RIDGE * K, MAN_H, TINT)
        return
    if t >= T_NEW:
        _reaching(c, t)
        return
    c.save()  # his held drawings, breathing about his feet on the ridge
    c.translate(0.0, RIDGE * K)
    c.scale(1.0, 1.0 + _breath(t, 1.05, 0.42) * ease(seg(t, T_BRAKE, T_BRAKE + 0.5)))
    c.translate(0.0, -RIDGE * K)
    dabs.shown(dabs.soft_strip("fd_hi", 1, True), c, 0, 0, K / 2, drawing_at(t, _his()))
    c.restore()


# ---- the shot ----------------------------------------------------------------------------------
def _cam(t, shot, w, h):
    return CAM


def glow_at(t: float) -> float:
    """How strong the low sun's light is: it grows from the hit as the man reaches out; after
    the boy has gone into it, it draws back into the sun, and the morning stays a little
    lighter than it was."""
    if t < T_CLOSE:
        return ease(seg(t, 296.42, T_CLOSE))
    return 0.22 + 0.68 * (1.0 - ease(seg(t, T_AFTER - 0.1, T_AFTER + 1.7)))


def _glow(c, t: float) -> None:
    """A warm light laid over the sky and the far field about the sun."""
    g = glow_at(t)
    if g <= 0.0:
        return
    sx, sy = SUN[0] * K, SUN[1] * K
    warm = skia.Color4f(1.0, 0.93, 0.78, 0.55 * g).toColor()
    gone = skia.Color4f(1.0, 0.9, 0.74, 0.0).toColor()
    shader = skia.GradientShader.MakeRadial(skia.Point(sx, sy), 260.0 + 420.0 * g, [warm, gone])
    c.drawPaint(skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kScreen))


# the last of the birds he became, seen from where the man stands: up the path and into the sun
LEAVING = 7
T_LEFT = 318.3  # the last of them is in the sun: then his head turns
SHADE, LIGHT = birds.SHADE, (1.0, 0.94, 0.80)


def _leaving(c, t: float) -> None:
    """While the field is painted back the last of the flock is still in the sky over the
    fields, and goes to the left into the sun: what the man stands and looks after. Each is
    painted once and only moved; they fly level, a slow beat of the wings and then sailing; far
    off and small they only sail (small wings that beat twinkle), and each is gone into the
    light before it is a speck."""
    if not T_AFTER - 0.6 < t < T_LEFT:
        return
    sx, sy = SUN[0] * K, SUN[1] * K
    for j in range(LEAVING):
        v = [float(hash01(j, 900 + q)) for q in range(7)]
        # (in twos and threes, not a row: the gaps between them are not equal)
        t1 = T_LEFT - 0.30 * (LEAVING - 1 - j) - 0.55 * v[0] - 0.5 * (j % 3 == 0)
        t0 = T_AFTER - 1.6 - 0.9 * v[1]
        u = (t - t0) / (t1 - t0)
        if not 0.0 < u < 1.0:
            continue
        s = u * (1.0 - 0.18 * u) / 0.82  # (a little slower as it comes to the sun, far off)
        p0 = (sx + 560.0 + 170.0 * j + 260.0 * v[2], sy + 90.0 + 230.0 * v[3])
        p1 = (sx + 260.0 + 90.0 * j * v[6], sy - 20.0 + 190.0 * v[4])
        x = (1 - s) ** 2 * p0[0] + 2 * s * (1 - s) * p1[0] + s * s * sx
        y = (1 - s) ** 2 * p0[1] + 2 * s * (1 - s) * p1[1] + s * s * sy
        s2 = min(1.0, s + 1e-3)
        vx = (1 - s2) ** 2 * p0[0] + 2 * s2 * (1 - s2) * p1[0] + s2 * s2 * sx - x
        vy = (1 - s2) ** 2 * p0[1] + 2 * s2 * (1 - s2) * p1[1] + s2 * s2 * sy - y
        vy = max(-0.5 * abs(vx), min(0.5 * abs(vx), vy))  # (it banks, it does not stand on end)
        wide = (72.0 + 26.0 * v[5]) * (1.0 - 0.80 * s)
        beats = 1.9 * (t - t0) + v[0]
        i = birds.SAILS if s > 0.5 or beats % 3.4 > 2.2 else birds.beat(beats)
        rgb = tuple(a + (b - a) * ease(seg(s, 0.82, 0.99)) for a, b in zip(SHADE, LIGHT))
        a = 1.0 - ease(seg(s, 0.94, 1.0))  # (they are in the sky when we cut to it)
        if a > 0.02 and abs(vx) > 0:
            birds.fly(c, x, y, vx, vy, wide, i, rgb, a, 30 + j)


def _over(c, t, shot):
    _glow(c, t)
    _leaving(c, t)
    _boy(c, t)
    _man(c, t)


# ---- the owner's sentence ----------------------------------------------------------------------
CAPTION = "长大是一件无人生还的事情"  # the owner's own sentence, the one caption of the film
CAPTION_T0 = 318.64  # its first character, then one a beat
CAPTION_AT = (0.412 * W, BAR + 124.0)  # the middle of the line, and its baseline (frame px)
CAPTION_SIZE, CAPTION_TRACK = 64.0, 0.10
# sepia: the brown of ink on an old photograph and of the album's own writing, the birds' warm
# dark and the path's earth, deepened; less dark than the man (it was the hills' violet: cold,
# and a colour nothing written by hand has; the owner, 2026-12-08)
CAPTION_INK = (0.40, 0.24, 0.15)
CAPTION_LEAD = 0.13  # a character is begun this long before its beat: half laid on the beat


def caption(c, t: float) -> None:
    """The owner's sentence, written into the picture one character a beat, over the far hills
    between the sun and the big tree: an inscription, as a painting carries one, in a brush's
    running hand and in sepia, the birds' own warm dark (bo/lettering.py). It belongs to the
    canvas: it is there for as long as the picture is, and goes with it onto the album's page."""
    if t < CAPTION_T0 - CAPTION_LEAD:
        return
    shown = [(t - CAPTION_T0 + CAPTION_LEAD - k * 0.5555556) / 0.40 for k in range(len(CAPTION))]
    lettering.written(c, CAPTION, *CAPTION_AT, CAPTION_SIZE, CAPTION_TRACK, shown,
                      CAPTION_INK, shade=False)  # fmt: skip


def _lit(F, t, shot):
    caption(F.c, t)


FIELD = Tab(T_FIELD, "field", ("fd_empty",), cam=_cam, over=_over, lit=_lit, strokes=True,
            also=_ready, breath=0.0)  # fmt: skip
FIELD.drawn = tuple(sorted({t for t, _ in HIS[1:]} | {T_TURN} | {t for t, _ in REACHES}))
# (for bo/check.py: where a drawing of the man after the light gives way to the next)
AFTER_DRAWN = (*(t for t, _ in WAVES[1:]), *(t for t, _ in PUTS), *(t for t, _ in TURN), T_OURS)

SHOTS = [FIELD]
