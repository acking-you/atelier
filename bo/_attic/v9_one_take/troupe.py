"""The company: the walker at every age, the people who walk a stretch of the road with him, how
they ride, what they carry, and the words that are set in the picture.
"""

from __future__ import annotations

import json
import math
from functools import cache

import numpy as np
import skia

from bc.ink.figure import build_of
from mv.engine import prims

from . import brush
from . import things as T
from .figure import BOY12, CHILD, MAN, TEEN, YOUTH, Actor, Kind, Pose, hand_at, keyed, person
from .light import lab_of, lit
from .score import BEAT, END, HERO, HERO_RUN, HERO_X, SWEEP, S
from .world import ZR, Env, F, Marks, View, W, cloud_shadow, h01, put

__all__ = [
    "hero_kind",
    "hero_x",
    "hero",
    "SELF",
    "MAN_HAT",
    "rider",
    "umbrella",
    "hat_in_hand",
    "title",
    "caption",
    "into",
    "Crowd",
    "window_man",
    "CAPTION_T0",
]

FAMILIES = ("Songti SC", "STSong", "Kaiti SC")
META = (
    __import__("pathlib").Path(__file__).resolve().parent.parent
    / "reference"
    / "buchongfeng"
    / "meta.json"
)
CAPTION = "长大是一件无人生还的事情"  # the owner's own line, the one caption of the film
CAPTION_T0 = 318.64
T_AGE = 65.5  # he passes behind the great trunk and comes out a year older
SELF = Kind(
    CHILD.look, CHILD.h, CHILD.top, CHILD.legs, hat="straw", cadence=1.5, own_light=True
)  # the child he was
MAN_HAT = Kind(MAN.look, MAN.h, MAN.top, MAN.legs, hat="straw")
WINTER_CHILD = Kind(
    CHILD.look, CHILD.h, (0.80, 0.22, 0.20), CHILD.legs, cadence=1.5
)  # his red padded jacket
_AGES = [
    (0.0, CHILD),
    (46.45, WINTER_CHILD),
    (54.1939, CHILD),
    (58.6383, WINTER_CHILD),
    (60.8606, BOY12),
    (T_AGE, TEEN),
    (127.5, YOUTH),
    (221.0, MAN),
    (CAPTION_T0, MAN_HAT),
]
_HERO = {id(k): Actor(k, 0.0, HERO, key=1, run=HERO_RUN) for _t, k in _AGES}


def hero_kind(t: float) -> Kind:
    return [k for t0, k in _AGES if t0 <= t][-1]


def hero_x(t: float) -> float:
    return HERO_X(t)


def hero(
    out: list,
    v: View,
    env: Env,
    t: float,
    base: Pose | None = None,
    hold=None,
    grip: str = "",
    face: float | None = None,
    z: float = ZR,
    **kw,
) -> None:
    """The walker as he is at t, walking the film's road. When the season is being painted
    across the frame, he changes as the paint reaches him."""
    tk = t
    if env.season2 is not None:
        t0 = max(q[0] for q in _AGES if q[0] <= t)
        if t - t0 < SWEEP and not bool(env.side(float(v.sx(v.bx(hero_x(t), z))), 0.5)):
            tk = t0 - 0.01
    a = _HERO[id(hero_kind(tk))]
    out.append((z, lambda M: a.paint(M, v, env, t, base, hold, grip, face, z=z, **kw)))


def into(t: float, t0: float, t1: float, z0: float, z1: float) -> tuple[float, float]:
    """Walking across to something and into it (a bus, a train's door): the depth he is at and
    how much of him is still to be seen."""
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    return z0 + (z1 - z0) * u, 1.0 - max(0.0, (u - 0.8) / 0.2)


def rider(
    M: Marks,
    v: View,
    env: Env,
    X: float,
    Z: float,
    kind: Kind,
    dist,
    t: float,
    key: int = 5,
    stand: float = 0.0,
    frame=(0.24, 0.34, 0.60),
    look_back: float = 0.0,
) -> None:
    """Someone on a bicycle whose wheels stand at X: the wheels turn with the road, the feet go
    round with the pedals, the hands are on the bar. stand: up on the pedals, 0..1."""
    k = F / Z
    h = kind.h
    B = build_of(kind.look)
    d = dist(t)
    R = 0.34
    rgb = lit(
        lab_of(frame, (0.16, 0.15, 0.20), (0.74, 0.74, 0.78)),
        env.mood,
        np.full(3, 0.4 + 0.5 * float(cloud_shadow(env, X, Z))),
        np.full(3, Z),
    )

    def px(x, y):
        return float(v.bx(X + x, Z)), float(v.by(y, Z))

    seg = []
    for wx in (-0.52, 0.54):  # the wheels: a rim of touches that turns, a few spokes
        a = np.arange(11) / 11 * 2 * math.pi - d / R
        for j in range(11):
            x0, y0 = px(wx + R * math.cos(a[j] - 0.3), R + R * math.sin(a[j] - 0.3))
            x1, y1 = px(wx + R * math.cos(a[j] + 0.3), R + R * math.sin(a[j] + 0.3))
            seg.append((x0, y0, x1, y1, 0.06, *(rgb[1] if j % 4 else rgb[2])))
        for j in (0, 4, 8):
            x0, y0 = px(wx, R)
            x1, y1 = px(wx + 0.9 * R * math.cos(a[j]), R + 0.9 * R * math.sin(a[j]))
            seg.append((x0, y0, x1, y1, 0.014, *rgb[2]))
    seat = (-0.22 + 0.10 * stand, 0.92 + 0.13 * stand)
    bb = (0.02, 0.30)
    for (ax, ay), (bx_, by_) in (
        ((-0.52, R), seat),
        (seat, bb),
        ((-0.52, R), bb),
        (bb, (0.40, 0.86)),
        (seat, (0.36, 0.90)),
        ((0.54, R), (0.40, 1.02)),
        ((0.34, 1.04), (0.46, 1.0)),
    ):
        seg.append((*px(ax, ay), *px(bx_, by_), 0.03, *rgb[0]))
    th = d / 0.9
    Lg = B.leg * h
    P = Pose(face=1.0, pu=seat[1] / Lg - 1.0, lean=0.42 + 0.25 * stand)
    for s, ph in (("l", 0.0), ("r", math.pi)):
        fx, fy = bb[0] + 0.17 * math.cos(-th + ph), bb[1] + 0.17 * math.sin(-th + ph)
        P[s + "f"] = ((fx - seat[0]) / Lg, (fy - B.ankle * h) / Lg)
    for s in "lr":
        P[s + "h"] = hand_at(kind.look, P, s, (0.40 - seat[0]) / h, 1.02 / h)
    if look_back > 0:
        P["face"] = 1.0 - 1.6 * look_back
    a = np.array(seg, np.float64)
    dx, dy = a[:, 2] - a[:, 0], a[:, 3] - a[:, 1]
    M.add(
        [px(0, 0)[0]],
        [px(0, 0)[1] + 2],
        0.0,
        1.5 * k,
        0.08 * k,
        np.clip(env.mood["shade"] * [0.42, 0.40, 0.62], 0, 1),
        0.4,
        brush.SOFT,
        [key * 911],
    )
    M.add(
        (a[:, 0] + a[:, 2]) / 2,
        (a[:, 1] + a[:, 3]) / 2,
        np.arctan2(dy, dx),
        np.hypot(dx, dy) * 1.2 + 1,
        a[:, 4] * k,
        a[:, 5:8],
        1.0,
        brush.TACHE,
        key * 911 + 1 + np.arange(len(seg)),
    )
    person(M, v, env, X + seat[0], Z, kind, P, key)


def umbrella(col=(0.20, 0.22, 0.36), reach: float = 0.0):
    """An umbrella held up in the near hand (and over whoever walks close)."""

    def hold(M: Marks, J: dict, px: float) -> None:
        w = J["wr" + ("r" if J["wrr"][1] < J["wrl"][1] else "l")]
        top = w + np.array([reach * px, -0.42 * px])
        M.add(
            [w[0] + reach * px * 0.5],
            [(w[1] + top[1]) / 2],
            1.57,
            0.44 * px,
            0.012 * px,
            (0.3, 0.3, 0.34),
            1.0,
            brush.TACHE,
            [4401],
        )
        k = np.arange(5)
        M.add(
            top[0] + (k - 2) * 0.13 * px,
            top[1] + np.abs(k - 2) ** 1.6 * 0.022 * px,
            (k - 2) * 0.22,
            0.2 * px,
            0.10 * px,
            np.array(col)[None, :] * (0.85 + 0.1 * (k % 2))[:, None],
            1.0,
            brush.TACHE,
            4402 + k,
        )

    return hold


def hat_in_hand(M: Marks, J: dict, px: float, at=None) -> None:
    """The straw hat held in two hands (or wherever at says, base px)."""
    c = (J["wrl"] + J["wrr"]) / 2 if at is None else np.asarray(at)
    R = 0.062 * px
    M.add(
        [c[0], c[0], c[0]],
        [c[1] + 0.2 * R, c[1] - 0.45 * R, c[1] - 0.12 * R],
        0.0,
        [3.4 * R, 1.5 * R, 1.6 * R],
        [0.62 * R, 1.0 * R, 0.25 * R],
        [(0.92, 0.76, 0.42), (0.92, 0.76, 0.42), (0.80, 0.20, 0.16)],
        1.0,
        brush.TACHE,
        [4411, 4412, 4413],
    )


def window_man(
    M: Marks, v: View, env: Env, X: float, Z: float, y: float, kind: Kind, hand: float = 0.0
) -> None:
    """Someone seen in a train's window: a head and shoulders (and a hand laid on the glass)."""
    k = F / Z
    bx, by = float(v.bx(X, Z)), float(v.by(y, Z))
    night = float(env.mood["night"])
    cols = np.array([kind.top, kind.skin, kind.hair], np.float32) * (0.72 + 0.25 * night)
    M.add(
        [bx],
        [by - 0.1 * k],
        0.0,
        1.25 * k,
        1.1 * k,
        (1.0, 0.88, 0.58),
        0.55 + 0.4 * night,
        brush.FLAT,
        [4420],
    )
    M.add(
        [bx, bx, bx - 0.02 * k],
        [by + 0.08 * k, by - 0.34 * k, by - 0.46 * k],
        0.0,
        [0.7 * k, 0.3 * k, 0.3 * k],
        [0.5 * k, 0.29 * k, 0.17 * k],
        cols,
        1.0,
        brush.TACHE,
        [4421, 4422, 4423],
    )
    if hand > 0:
        M.add(
            [bx - 0.36 * k],
            [by - 0.16 * k * hand],
            1.2,
            0.2 * k,
            0.11 * k,
            cols[1],
            hand,
            brush.TACHE,
            [4424],
        )


class Crowd:
    """People who go the same way for a while: each a walker with a pace of his own."""

    def __init__(
        self,
        kinds,
        n: int,
        t0: float,
        x_at_t0: float,
        spread: float,
        speed=(1.5, 1.9),
        z=(11.0, 13.8),
        seed: int = 0,
        sign: float = 1.0,
    ):
        self.actors = []
        for i in range(n):
            h = h01(np.arange(4) + i * 17 + seed * 1009)
            k = kinds[i % len(kinds)]
            vv = sign * (speed[0] + (speed[1] - speed[0]) * h[0])
            a = Actor(
                k,
                0.0,
                [(0.0, vv), (END, vv)],
                z=z[0] + (z[1] - z[0]) * h[1],
                phase=float(h[2]),
                key=200 + seed * 50 + i,
                arms=0.7 + 0.5 * h[3],
            )
            self.actors.append(a.pin(t0, x_at_t0 + (h[3] - 0.5) * 2 * spread))

    def add(self, out: list, v: View, env: Env, t: float, alpha: float = 1.0, **kw) -> None:
        a0, a1 = v.span(ZR, 2.0)
        for a in self.actors:
            if a0 < a.x(t) < a1:
                out.append((a.z, lambda M, a=a: a.paint(M, v, env, t, alpha=alpha, **kw)))


@cache
def _meta() -> dict:
    return json.loads(META.read_text())


def _words(
    c: skia.Canvas, text: str, size: float, cx: float, y: float, track: float, alphas
) -> None:
    font = skia.Font(prims.resolve_typeface(FAMILIES, text, weight=400), size)
    font.setSubpixel(True)
    widths = font.getWidths(font.textToGlyphs(text))
    x = cx - (sum(widths) + track * size * (len(text) - 1)) / 2
    for ch, wd, a in zip(text, widths, alphas):
        if a > 0:
            c.drawString(
                ch,
                x + 2,
                y + 2,
                font,
                skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0.22, 0.20, 0.40, 0.34 * a)),
            )
            c.drawString(
                ch,
                x,
                y,
                font,
                skia.Paint(AntiAlias=True, Color4f=skia.Color4f(1.0, 0.98, 0.92, 0.96 * a)),
            )
        x += wd + track * size


def title(c: skia.Canvas, t: float) -> None:
    """The song's title and the singer, read from the recording's metadata, in the dawn sky."""
    a = keyed([(3.08, 0.0), (4.5, 1.0), (8.0, 1.0), (9.2, 0.0)], t)
    if a > 0:
        m = _meta()
        _words(c, m["title"], 92.0, W / 2, 440.0, 0.42, [a] * len(m["title"]))
        _words(c, m["artist"], 32.0, W / 2, 506.0, 0.6, [a] * len(m["artist"]))


def caption(c: skia.Canvas, t: float) -> None:
    """The owner's line, written into the sky one character a beat, and let go."""
    if t < CAPTION_T0 or t > 332.0:
        return
    out = 1.0 - keyed([(329.75, 0.0), (331.97, 1.0)], t)
    _words(
        c,
        CAPTION,
        54.0,
        W * 0.5,
        340.0,
        0.34,
        [
            keyed([(CAPTION_T0 + k * BEAT, 0.0), (CAPTION_T0 + k * BEAT + 0.45, 1.0)], t) * out
            for k in range(len(CAPTION))
        ],
    )


def thing(out: list, v: View, env: Env, th: dict, X: float, Z: float, key: int, **kw) -> None:
    out.append((Z, lambda M: put(M, v, env, th, X, Z, key=key, **kw)))


_ = (S, T)
