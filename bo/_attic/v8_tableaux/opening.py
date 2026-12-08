"""The opening, 0 to 24.73 s: the bare canvas and the dawn laid on it, the ridge run, the path
into the fields (LRC 14)."""

from __future__ import annotations

import json
import math
from functools import cache

import numpy as np
import skia

from mv.engine import prims

from . import dabs
from .paint import Painting, painted
from .stage import (
    ROOT,
    TALL,
    WIDE,
    Cam,
    Frame,
    Shot,
    W,
    canvas_image,
    clamp,
    ease,
    glow,
    image,
    laid,
    lerp,
    motif,
    seg,
    stack,
    wash,
    wider,
)

META = ROOT / "reference" / "buchongfeng" / "meta.json"
FAMILIES = ("Songti SC", "STSong", "Kaiti SC")


# ---- the canvases ---------------------------------------------------------------------------
@cache
def dawn() -> Painting:
    """A tall canvas: the sky before sunrise above the paddies with the path into them. The sky
    study is brought to the field's sky and the two are joined along an uneven seam."""
    out = stack(motif("road_dawn_a"), motif("anchor_field"))
    return painted(
        "dawn", out, strokes=True, seed=2, wide=WIDE, keep_stages=True, sweep=(0.12, 1.0)
    )


RIDGE_LEFT = 0.35  # how much of the motif is added on the left
RIDGE_WIDE = round(WIDE * 1.65)


@cache
def ridge() -> Painting:
    return painted(
        "ridge",
        wider(motif("vil_ridge_mid"), RIDGE_LEFT, 0.30),
        strokes=True,
        seed=1,
        wide=RIDGE_WIDE,
        dab=1.0,
        sweep=(1.0, 0.25),
    )


# ---- the title -----------------------------------------------------------------------------
@cache
def _meta() -> dict:
    return json.loads(META.read_text())


def title(c: skia.Canvas, a: float) -> None:
    """The song's title and the singer, read from the recording's metadata, in the sky."""
    if a <= 0:
        return
    m = _meta()
    for text, size, y, track in ((m["title"], 92.0, 432.0, 0.42), (m["artist"], 32.0, 500.0, 0.6)):
        font = skia.Font(prims.resolve_typeface(FAMILIES, text, weight=400), size)
        font.setSubpixel(True)
        widths = font.getWidths(font.textToGlyphs(text))
        total = sum(widths) + track * size * (len(text) - 1)
        x = W / 2 - total / 2
        for ch, wd in zip(text, widths):
            for dx, col, al in ((2.0, (0.20, 0.16, 0.30), 0.35), (0.0, (1.0, 0.97, 0.90), 0.95)):
                p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(*col, al * a))
                c.drawString(ch, x + dx, y + dx, font, p)
            x += wd + track * size


# ---- shots ---------------------------------------------------------------------------------
def _dawn_cam(t: float) -> Cam:
    tall = dawn().canvas.shape[0]
    return Cam(WIDE / 2, lerp(TALL / 2, tall - TALL / 2, ease(seg(t, 1.6, 9.75))), WIDE)


def shot_dawn(F: Frame) -> tuple:
    """0 to 9.75: the bare canvas; the sky is laid in, then the land as the camera comes down to
    it; the light warms; birds; the title."""
    t = F.t
    p = dawn()
    cam = _dawn_cam(t)
    tall = p.canvas.shape[0]
    u = seg(t, 0.35, 7.9) ** 0.85
    img = canvas_image(p) if u >= 1 else image(laid(p, u))
    sun = (0.607 * WIDE, tall - TALL + 0.385 * TALL)
    with F.on(img, cam) as c:
        glow(c, sun[0], sun[1], 520, (1.0, 0.86, 0.62), 0.30 * ease(seg(t, 5.5, 9.75)))
        for k in range(3):  # three birds, crossing the sky as it is painted
            s = seg(t, 2.8 + 0.5 * k, 9.9 + 0.3 * k)
            if 0 < s < 1:
                bx = lerp(-80, WIDE + 80, s) + 60 * k
                by = lerp(tall * 0.42, tall * 0.30, s) + 70 * k + 26 * math.sin(s * 9 + k)
                dabs.bird(c, bx, by, 34 - 4 * k, t * 2.6 + 0.3 * k)
    cool = 1 - ease(seg(t, 2.0, 9.4))
    wash(F.c, (0.74, 0.78, 0.96), 0.55 * cool)
    title(F.c, ease(seg(t, 3.08, 4.4)) * (1 - ease(seg(t, 8.0, 9.0))))
    wash(F.c, (0.0, 0.0, 0.0), 1 - ease(seg(t, 0.0, 1.1)))
    return p, cam


RIDGE_Y = 962.0  # the footpath on the ridge, canvas px
X0 = RIDGE_LEFT * WIDE  # where the motif itself begins on the wide canvas
DITCH = (X0 + 1150.0, X0 + 1325.0)  # where the ditch cuts the ridge
BOY_H, DOG_H = 150.0, 86.0
# his run: a stride pair covers 1.78 of his height, and each of its eight drawings is held three
# frames (0.8 s a pair), which makes the speed
RUN_V = 1.78 * BOY_H / 0.8


def _boy_x(t: float) -> float:
    if t <= 14.19:
        return DITCH[0] - RUN_V * (14.19 - t)
    if t <= 14.75:
        return lerp(DITCH[0], DITCH[1], (t - 14.19) / 0.56)
    if t <= 16.42:
        return DITCH[1] + RUN_V * (t - 14.75)
    u = seg(t, 16.42, 17.5)  # he slows to a stop
    return DITCH[1] + RUN_V * 1.67 + RUN_V * 1.08 * (u - u * u / 2)


def shot_ridge(F: Frame) -> tuple:
    """9.75 to 18.48: the ridge between the paddies, side on. The boy runs after a dragonfly with
    the dog, leaps the ditch on 14.19, slows on 16.42 and stops at 17.5 to watch it go."""
    t = F.t
    p = ridge()
    # the camera travels with him: ahead of him at first, he draws level with it at the end
    follow = sum(_boy_x(t + d) for d in np.linspace(-0.45, 0.45, 9)) / 9
    cx = follow + lerp(560.0, -120.0, ease(seg(t, 9.75, 18.3)))
    cam = Cam(
        clamp(cx, 880.0, RIDGE_WIDE - 880.0), 792, lerp(1740.0, 1640.0, ease(seg(t, 9.75, 18.48)))
    )
    with F.on(canvas_image(p), cam) as c:
        _ridge_glints().draw(c, t)
        glow(c, X0 + 0.64 * WIDE, 0.49 * TALL, 430, (1.0, 0.88, 0.66), 0.22)
        x = _boy_x(t)
        # the dog: behind him, then past him after the ditch
        dx = x - 225 + 540 * ease(seg(t, 14.9, 17.3))
        hop = 44 * math.sin(math.pi * seg(dx, DITCH[0] - 20, DITCH[1] + 20))
        if t < 17.25:
            dabs.strip("dog_run").draw(
                c, dx, RIDGE_Y + 4 - hop, DOG_H, dabs.stepped(t, 9.75, 2, 8), tint=(1.0, 0.95, 0.9)
            )
        else:
            dabs.strip("dog_halt").draw(
                c, dx, RIDGE_Y + 4, DOG_H, seg(t, 17.25, 18.2), loop=False, tint=(1.0, 0.95, 0.9)
            )
        tint = (1.0, 0.95, 0.88)
        if 14.10 <= t < 14.80:
            u = (t - 14.10) / 0.70
            dabs.strip("boy_leap").draw(
                c,
                x,
                RIDGE_Y - 84 * math.sin(math.pi * seg(t, 14.19, 14.75)),
                BOY_H,
                u,
                loop=False,
                tint=tint,
                ground=False,
            )
            dabs.shadow(c, x, RIDGE_Y + 2, 0.34 * BOY_H, 0.2)
        elif t < 16.42:
            dabs.strip("boy_run").draw(
                c, x, RIDGE_Y, BOY_H, dabs.stepped(t, 14.19 % 0.8, 3, 8), tint=tint
            )
        else:
            dabs.strip("boy_slow").draw(
                c, x, RIDGE_Y, BOY_H, seg(t, 16.42, 18.1), loop=False, tint=tint
            )
        # the dragonfly keeps ahead of him and above, and leaves over the field when he slows
        away = ease(seg(t, 16.5, 18.4))
        fx = x + 250 + 620 * away + 18 * math.sin(t * 5.1) + 10 * math.sin(t * 1.7)
        fy = RIDGE_Y - 215 - 380 * away + 18 * math.sin(t * 2.3) + 7 * math.sin(t * 7.7)
        dabs.dragonfly(c, fx, fy, 38, t)
    return p, cam


@cache
def _ridge_glints() -> dabs.Glints:
    return dabs.Glints(
        ridge(), [(0, 1060), (RIDGE_WIDE, 1060), (RIDGE_WIDE, TALL), (0, TALL)], n=420, bright=0.70
    )


PATH_NEAR = (1262.0, 1150.0)  # the path into the fields on the dawn canvas's lower half: near end
PATH_FAR = (1252.0, 868.0)  # and where it runs out, at the horizon (canvas px from that half's top)


def shot_path(F: Frame) -> tuple:
    """18.48 to 24.73 (LRC 14): from behind, the path into the shining fields; he sets off down
    it, the dog after him, small in a big morning."""
    t = F.t
    p = dawn()
    top = p.canvas.shape[0] - TALL
    cam = Cam(WIDE / 2, top + TALL / 2, WIDE).mix(
        Cam(1200, top + 735, 1820), ease(seg(t, 18.48, 24.73))
    )
    with F.on(canvas_image(p), cam) as c:
        _path_glints().draw(c, t)
        glow(c, 0.607 * WIDE, top + 0.375 * TALL, 560, (1.0, 0.88, 0.64), 0.34)
        # he goes away along the path: equal steps on the ground are smaller and smaller here
        go = seg(t, 19.2, 24.73)
        depth = lerp(1.0, 3.3, go**0.9)
        y = PATH_FAR[1] + (PATH_NEAR[1] - PATH_FAR[1]) / depth
        x = lerp(PATH_FAR[0], PATH_NEAR[0] + 14, 1 / depth)
        h = 250.0 / depth
        tint = (1.0, 0.95, 0.88)
        steps = dabs.stepped(
            t, 19.2, 4, 8
        )  # two steps to (nearly) two beats, each drawing four frames
        dd = depth / lerp(1.12, 1.03, go)  # the dog sets off after him and catches up
        dy = PATH_FAR[1] + (PATH_NEAR[1] - PATH_FAR[1]) / dd
        dabs.strip("vil_dog_away").draw(
            c,
            x - 0.22 * 250.0 / dd,
            top + dy,
            0.50 * 250.0 / dd,
            dabs.stepped(t, 19.5, 3, 8) * (t > 19.5),
            tint=tint,
        )
        if t < 19.2:
            dabs.strip("vil_c_start").draw(
                c, x, top + y, h, seg(t, 18.48, 19.2), loop=False, tint=tint
            )
        else:
            dabs.strip("vil_c_walk").draw(c, x, top + y, h, steps, tint=tint)
    return p, cam


@cache
def _path_glints() -> dabs.Glints:
    top = dawn().canvas.shape[0] - TALL
    return dabs.Glints(
        dawn(), [(0, top + 900), (WIDE, top + 900), (WIDE, top + TALL), (0, top + TALL)], n=620
    )


SHOTS = [
    Shot(0.0, "dawn", shot_dawn, canvas="dawn"),
    Shot(9.75, "ridge", shot_ridge, enter=0.7),
    Shot(18.48, "path", shot_path, enter=0.7, canvas="dawn"),
]
