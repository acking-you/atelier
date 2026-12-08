"""The run back and the field, 278.08 to the end: the child runs off the footbridge and the man
after him, back along the road of their life (the avenue, the school, the village road, each
laid over the last on a bar line while they run); the man spent at the edge of the paddies; the
child going down the ridge path into the sunrise, turning to wave, and gone into the light; the
man with the hat, the owner's line in the sky, the walk home, and the sky the film began with.
"""

from __future__ import annotations

import math

import numpy as np
import skia

from mv.engine import prims

from . import air, dabs
from .opening import FAMILIES
from .stage import TALL, WIDE, Cam, W, ease, glow, lerp, motif, seg, stack, wash, wider
from .tableau import Tab, at, away, beat, bright, glints, greens, sway

SCREEN = skia.BlendMode.kScreen
CAPTION = "长大是一件无人生还的事情"  # the owner's own line, the one caption of the film
CAPTION_T0 = 318.64  # its first character, then one a beat
CAPTION_FADE = (329.75, 331.97)

# ---- the run, side on ----------------------------------------------------------------------------
V = 950.0  # canvas px a second: the pace of both
VIEW = 1900.0  # canvas px across the frame
MAN_H, BOY_H = 330.0, 215.0
RUN_WIDE = WIDE * 2


def _side(name):
    def make() -> np.ndarray:
        return wider(motif(name), 0.5, 0.5)

    make.__qualname__ = f"side_{name}"
    make.rev = 1
    return make


def _run_cam(t, shot, w, h):
    return Cam(w - VIEW / 2 - 40 - V * (t - shot.t0 + 0.02), 0.645 * h, VIEW)


def _pace(t: float, pair: int) -> float:
    """The phase of a run of eight drawings whose stride pair lasts a whole number of frames."""
    f = round(t * 30)
    return (math.floor((f % pair) * 8 / pair) + 0.5) / 8


def _runners(feet: float, tint, lead=None):
    def over(c, t, shot):
        w, h = shot.size()
        cx = _run_cam(t, shot, w, h).cx
        if lead:
            lead(c, t, shot, cx)
        bx, mx, y = cx - 0.13 * VIEW, cx + 0.15 * VIEW, feet * TALL
        glow(c, bx, y - 0.55 * BOY_H, 190, (1.0, 0.88, 0.55), 0.22)
        dabs.strip("road_man_run").draw(
            c, mx, y, MAN_H, _pace(t, 16), face=-1.0, loop=False, tint=tint
        )
        dabs.strip("road_boy_barerun").draw(
            c, bx, y, BOY_H, _pace(t, 11), face=-1.0, loop=False, tint=tint
        )
        _streaks(c, t, cx, (feet + 0.04) * TALL, (feet + 0.09) * TALL)

    return over


def _streaks(c, t, cx, y0, y1, n=20, speed=2600.0):
    """The ground close to the lens, streaming back past them."""
    from mv.engine.prims import hash01

    span = VIEW + 600
    for i in range(n):
        h = hash01(np.arange(4) + i * 23 + 77)
        x = cx - span / 2 + (h[0] * span + t * speed * (0.7 + 0.6 * h[1])) % span
        y = lerp(y0, y1, h[2])
        dabs.dab(c, x, y, x + 150 * (0.5 + h[3]), y + 2, 9 + 9 * h[2], (0.96, 0.90, 0.78), i, 0.30)


def _gold_air(c, t, shot, cx):
    dabs.falling(
        c,
        t,
        (cx - VIEW / 2 - 100, 0, cx + VIEW / 2 + 100, TALL),
        30,
        [(0.98, 0.80, 0.22), (0.95, 0.70, 0.18), (1.0, 0.86, 0.35)],
        18.0,
        fall=3.2,
        drift=620.0,
        seed=9,
        sway=20.0,
        turn=3.0,
    )


def _hit_light(F, t, shot):
    """The hit at 278.08: the gathered light lets go."""
    wash(F.c, (1.0, 0.92, 0.70), 0.55 * (1 - ease(seg(t, 278.0828, 278.9))), mode=SCREEN)


def _night_rain(c, t, shot):
    air.rain(c, t, (-300, -100, WIDE + 300, TALL + 100), 110, seed=2, slant=-0.5, alpha=0.3)


# ---- 288.36: the edge of the paddies ---------------------------------------------------------
def _field_air(y0=0.45, n=420):
    def over(c, t, shot):
        glints(c, t, shot, bright(y0, 0.9), n=n, bright_=0.72)
        sway(c, t, shot, rule=greens(y0), n=900, amp=4.0, period=2.8)

    return over


def goes_motif() -> np.ndarray:
    """The view from behind the man with the ridge path empty: the two studies of it differ only
    by where the child is, so each gives the other the stretch of path he stands on."""
    a, b = motif("road_q_a"), motif("road_q_b")
    m = b.copy()
    h, w = m.shape[:2]
    m[int(0.50 * h) : int(0.675 * h), int(0.47 * w) : int(0.57 * w)] = a[
        int(0.50 * h) : int(0.675 * h), int(0.47 * w) : int(0.57 * w)
    ]
    return m


goes_motif.rev = 1


def _goes(c, t, shot):
    _field_air(0.55)(c, t, shot)
    glow(c, *at(0.615, 0.275), 520, (1.0, 0.88, 0.62), 0.24)
    go = seg(t, 295.9, 304.2)
    x, y, k = away(at(0.52, 0.975), at(0.52, 0.535), go, 6.5)
    glow(c, x, y - 190 * k, 260 * k, (1.0, 0.88, 0.55), 0.22)
    dabs.strip("road_boy_runaway").draw(
        c, x, y, 430 * k, dabs.stepped(t, 296.42, 3, 4), tint=(1.0, 0.96, 0.9)
    )


# ---- 303.08: he turns, waves, and is gone into the light -----------------------------------------
STOP, TURN, WAVE, ARMS, OFF, GONE = (
    beat(304.75),
    beat(305.86),
    beat(306.42),
    beat(308.64),
    beat(310.3),
    312.0,
)
SPOT = (0.50, 0.835)  # where he stands on the path


def _farewell_cam(t, shot, w, h):
    a = Cam(0.5 * w, 0.66 * h, 0.66 * w)
    return a.mix(Cam(0.5 * w, 0.60 * h, 0.80 * w), ease(seg(t, OFF, 313.5)))


def _farewell(c, t, shot):
    _field_air(0.70, 500)(c, t, shot)
    sx, sy = at(*SPOT)
    far = at(0.50, 0.695)
    tint = (1.0, 0.96, 0.9)
    if t < STOP:  # the last strides, slowing
        u = seg(t, 302.6, STOP)
        x, y, k = away((sx, sy + 150), far, 1 - (1 - u) ** 2, 1.42)
        dabs.strip("road_boy_runaway").draw(
            c, x, sy + (y - sy), 300 * k * 1.42, dabs.stepped(t, 303.08, 3, 4), tint=tint
        )
    elif t < OFF + 0.2:
        if t < TURN:
            pose = 0
        elif t < TURN + 0.27:
            pose = 1
        elif t < WAVE:
            pose = 2
        elif t < ARMS:
            pose = 3 + int((t - WAVE) * 30 / 8) % 2  # his whole arm, side to side, two a beat
        elif t < OFF:
            pose = 5
        else:
            pose = 6
        glow(c, sx, sy - 120, 230, (1.0, 0.88, 0.55), 0.24)
        dabs.strip("road_boy_wave").draw(c, sx, sy, 300.0, (pose + 0.5) / 7, loop=False, tint=tint)
    elif t < GONE:
        go = seg(t, OFF + 0.2, GONE + 0.3)
        x, y, k = away((sx, sy), far, go, 9.0)
        dabs.strip("road_boy_runaway").draw(
            c,
            x,
            y,
            300 * k,
            dabs.stepped(t, OFF, 3, 4),
            tint=tint,
            alpha=1 - ease(seg(t, 311.2, GONE)),
        )
    # the light takes him: a gold bloom where the path meets the sky
    b = ease(seg(t, OFF, 311.9)) * (1 - 0.75 * ease(seg(t, 312.0, 314.3)))
    glow(c, far[0], far[1] - 30, 300 + 900 * b, (1.0, 0.90, 0.60), 0.25 + 0.6 * b)
    for q in range(3):  # dragonflies lift from where he stood
        u = seg(t, GONE + 0.25 * q, GONE + 3.2 + 0.3 * q)
        if 0 < u < 1:
            dabs.dragonfly(
                c,
                sx + (q - 1) * 90 + 60 * math.sin(u * 5 + q),
                sy - 60 - 420 * u,
                30,
                t,
                face=1 if q % 2 else -1,
            )


def _farewell_light(F, t, shot):
    b = ease(seg(t, OFF + 0.4, 311.9)) * (1 - ease(seg(t, 312.0, 313.6)))
    wash(F.c, (1.0, 0.93, 0.72), 0.34 * b, mode=SCREEN)


# ---- 314.3: the hat; the owner's line --------------------------------------------------------
def caption(F, t: float) -> None:
    """The owner's line, written into the sky one character a beat, and let go."""
    if t < CAPTION_T0 or t > CAPTION_FADE[1]:
        return
    out = 1 - ease(seg(t, *CAPTION_FADE))
    size, track = 54.0, 0.34
    font = skia.Font(prims.resolve_typeface(FAMILIES, CAPTION, weight=400), size)
    font.setSubpixel(True)
    widths = font.getWidths(font.textToGlyphs(CAPTION))
    x = W * 0.655 - (sum(widths) + track * size * (len(CAPTION) - 1)) / 2
    c = F.c
    for k, (ch, wd) in enumerate(zip(CAPTION, widths)):
        a = ease(seg(t, CAPTION_T0 + k * 0.5555556, CAPTION_T0 + k * 0.5555556 + 0.45)) * out
        if a > 0:
            y = 352.0 + 6 * (1 - a)
            c.drawString(
                ch,
                x + 2,
                y + 2,
                font,
                skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.22, 0.20, 0.40, 0.35 * a)),
            )
            c.drawString(
                ch,
                x,
                y,
                font,
                skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1.0, 0.98, 0.92, 0.96 * a)),
            )
        x += wd + track * size


def _hat_light(F, t, shot):
    caption(F, t)


# ---- 325.31: the walk home, and the sky ---------------------------------------------------------
def home_motif() -> np.ndarray:
    """The wide field with the cross ridge empty (the man is ours, so that he can walk), under
    the sky the film began with."""
    a, m = motif("road_v_a").copy(), motif("road_v_m")
    h, w = a.shape[:2]
    a[int(0.49 * h) : int(0.74 * h), int(0.29 * w) : int(0.40 * w)] = m[
        int(0.49 * h) : int(0.74 * h), int(0.29 * w) : int(0.40 * w)
    ]
    return stack(motif("road_v_b"), a)


home_motif.rev = 2
HOME_TALL = 2 * TALL - 215
WALK_H = 222.0
WALK_V = 0.76 * WALK_H / (32 / 30)


def _home_cam(t, shot, w, h):
    u = ease(seg(t, 329.5, 334.8))
    return Cam(
        lerp(0.50, 0.52, seg(t, 325.31, 337.5)) * w, lerp(h - 0.52 * TALL, 0.46 * TALL, u), w
    )


def _home(c, t, shot):
    w, h = shot.size()
    top = h - TALL
    p = shot.states()[0]
    dabs.made(
        p,
        "g",
        lambda: dabs.Glints(p, where=lambda x, y, lab: y > top + 0.62 * TALL, n=520, bright=0.72),
    ).draw(c, t)
    dabs.made(
        p,
        "s",
        lambda: dabs.Sway(
            p, where=lambda x, y, lab: (lab[:, 1] < -0.035) & (y > top + 0.6 * TALL), n=900
        ),
    ).draw(c, t, amp=4.0, period=2.8)
    glow(c, 0.61 * WIDE, top + 0.365 * TALL, 520, (1.0, 0.88, 0.62), 0.22)
    air.smoke(
        c,
        t,
        0.655 * WIDE,
        top + 0.515 * TALL,
        n=9,
        rise=210.0,
        spread=40.0,
        size=22.0,
        col=(0.95, 0.93, 0.95),
        period=6.0,
        alpha=0.30,
        lean=0.5,
        seed=3,
    )
    x = 0.335 * WIDE + WALK_V * (t - 325.31)
    dabs.strip("road_man_walk").draw(
        c, x, top + 0.706 * TALL, WALK_H, dabs.stepped(t, 325.31, 4, 8), tint=(1.0, 0.96, 0.9)
    )
    for k in range(3):  # the birds of the opening cross the sky again
        s = seg(t, 329.8 + 0.5 * k, 337.2 + 0.3 * k)
        if 0 < s < 1:
            dabs.bird(
                c,
                lerp(WIDE + 80, -80, s) - 60 * k,
                lerp(h * 0.36, h * 0.24, s) + 70 * k + 26 * math.sin(s * 9 + k),
                34 - 4 * k,
                t * 2.6 + 0.3 * k,
            )


def _home_light(F, t, shot):
    caption(F, t)
    wash(F.c, (0.0, 0.0, 0.0), ease(seg(t, 334.7, 336.0)))


SHOTS = [
    Tab(
        278.0828,
        "leap",
        ("road_op_a",),
        cam=((0.56, 0.48, 0.92), (0.44, 0.52, 0.80)),
        over=_night_rain,
        lit=_hit_light,
    ),
    Tab(
        279.47,
        "street",
        ("road_op_b",),
        cam=((0.56, 0.5, 0.92), (0.46, 0.5, 0.92)),
        enter=0.4,
        sweep=(-1.0, 0.05),
        over=_night_rain,
    ),
    Tab(
        280.8606,
        "run_avenue",
        ("road_ginkgo_side",),
        cam=_run_cam,
        over=_runners(0.86, (1.0, 0.90, 0.78), _gold_air),
        src=_side("road_ginkgo_side"),
        wide=RUN_WIDE,
        sweep=(-1.0, 0.05),
    ),
    Tab(
        283.0828,
        "run_school",
        ("road_school_side",),
        cam=_run_cam,
        enter=0.4,
        over=_runners(0.86, (1.0, 1.0, 1.0)),
        src=_side("road_school_side"),
        wide=RUN_WIDE,
        sweep=(-1.0, 0.05),
    ),
    Tab(
        285.305,
        "run_village",
        ("anchor_road",),
        cam=_run_cam,
        enter=0.4,
        over=_runners(0.86, (1.0, 0.95, 0.9)),
        src=_side("anchor_road"),
        wide=RUN_WIDE,
        sweep=(-1.0, 0.05),
    ),
    Tab(
        288.36,
        "spent",
        ("road_p_m", (293.85, "road_p_b", 0.6)),
        cam=((0.56, 0.52, 0.86), (0.5, 0.5, 1.0)),
        over=_field_air(0.42),
        strokes=True,
    ),
    Tab(
        296.42,
        "goes",
        ("road_q_a",),
        cam=((0.5, 0.52, 1.0), (0.52, 0.56, 0.84)),
        enter=0.6,
        over=_goes,
        strokes=True,
        src=goes_motif,
        sweep=(-1.0, 0.06),
    ),
    Tab(
        303.0828,
        "farewell",
        ("road_field_close",),
        cam=_farewell_cam,
        enter=0.5,
        over=_farewell,
        lit=_farewell_light,
        strokes=True,
    ),
    Tab(
        314.3,
        "hat",
        ("road_u_a", (beat(318.64), "road_u_m")),
        cam=((0.40, 0.5, 0.84), (0.46, 0.5, 0.94)),
        enter=0.8,
        over=_field_air(0.66),
        lit=_hat_light,
        strokes=True,
    ),
    Tab(
        325.305,
        "home",
        ("road_v_a",),
        cam=_home_cam,
        enter=0.9,
        over=_home,
        lit=_home_light,
        strokes=True,
        src=home_motif,
        tall=HOME_TALL,
    ),
]
