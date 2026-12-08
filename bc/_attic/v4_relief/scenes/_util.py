"""Helpers the scenes share: shots that dissolve into each other, the clock in bars and beats,
walkers whose camera follows the distance (never the stepping hip), fades.

    def draw(F):
        shots(F, ((147.53, avenue_walk, 0.0), (151.97, avenue_bikes, 1.6)))

A shot is a function draw(F) that sets the frame's camera and light and paints the whole
picture; xf is the length of the dissolve into it (centred on its start; 0 a cut).
"""
from __future__ import annotations

from bc.kit.core import clamp, ease, smooth
from bc.kit.gait import BEAT0, BEAT_S

BAR0, BAR_S = 0.8606, 4 * BEAT_S


def bar(n: float) -> float:
    """The time of bar n (bar lines from 0.8606, 2.2222 s each)."""
    return BAR0 + BAR_S * n


def beat(n: float) -> float:
    return BEAT0 + BEAT_S * n


def mix_draw(F, fa, fb, w: float) -> None:
    """Draw shot fa, and shot fb over it at w (0 .. 1, eased): each is finished in its own light
    before they are laid together, and the frame's own finish is reduced to the fades."""
    w = ease(clamp(w))
    if w <= 0.002:
        fa(F)
        return
    if w >= 0.998:
        fb(F)
        return
    F.sub(fa, finish=True)
    G = F.sub(fb, alpha=w, finish=True)
    F.light = G.light
    F.post.grade = False
    F.post.bloom = 0.0
    F.post.vignette = 0.0


def relight(F, fn, La, Lb, w: float) -> None:
    """Draw fn(F, light) in light La, and in Lb over it at w (0 .. 1): light that arrives (a sun
    coming out) without anything being relit a frame at a time."""
    mix_draw(F, lambda G: fn(G, La), lambda G: fn(G, Lb), w)


def shots(F, seq) -> None:
    """seq: ((t0, draw, xf), ...) in order of t0; the shot whose span holds F.t is drawn, mixed
    with its neighbour inside a dissolve."""
    t = F.t
    i = 0
    for k, (t0, _fn, _xf) in enumerate(seq):
        if t >= t0:
            i = k
    t0, fn, xf = seq[i]
    if i > 0 and xf > 0 and t < t0 + xf * 0.5:
        mix_draw(F, seq[i - 1][1], fn, (t - (t0 - xf * 0.5)) / xf)
        return
    if i + 1 < len(seq):
        t1, fn1, xf1 = seq[i + 1]
        if xf1 > 0 and t >= t1 - xf1 * 0.5:
            mix_draw(F, fn, fn1, (t - (t1 - xf1 * 0.5)) / xf1)
            return
    fn(F)


def fade(F, t_in0: float | None = None, t_in1: float | None = None, t_out0: float | None = None,
         t_out1: float | None = None, col=(0.0, 0.0, 0.0)) -> None:
    """From col to the picture between t_in0 and t_in1, and back to col from t_out0 to t_out1."""
    k = 0.0
    if t_in0 is not None and F.t < t_in1:
        k = max(k, 1.0 - smooth(clamp((F.t - t_in0) / (t_in1 - t_in0))))
    if t_out0 is not None and F.t > t_out0:
        k = max(k, smooth(clamp((F.t - t_out0) / (t_out1 - t_out0))))
    if k > 0:
        F.post.fade = max(F.post.fade, k)
        F.post.fade_col = col


def wash(F, k: float, col=(1.0, 0.97, 0.9)) -> None:
    """The picture whitening toward col (the light taking everything)."""
    if k > 0:
        F.post.wash = max(F.post.wash, clamp(k))
        F.post.wash_col = col
