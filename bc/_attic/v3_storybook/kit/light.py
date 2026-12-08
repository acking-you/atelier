"""bc.kit.light: the light of a place at a time of day, and how a colour looks in it.

    L = LIGHTS["dawn"]
    lit(L, base, +1.0)        # the side of a thing that faces the light
    lit(L, base, -1.0)        # its shadow side: darker and cooler (or warmer by a fire)
    atmo(L, col, 0.6)         # the same colour 0.6 of the way into the air (atmospheric depth)

Shading multiplies the colour (in linear light) by a tint between the ambient light (`amb`) and
the key light (`key`); the tints are RGB multipliers, so a warm key and a cool ambient turn every
colour the way paint does in a sunset: lights warm, shadows blue. Depth mixes toward the air's
colour (`haze`) in OKLab. `side` and `height` say where the key light comes from on the screen,
so that every painter lights its things from the same sun.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, fields, replace

import numpy as np

from mv.engine.palette import from_oklab, linear_to_srgb, srgb_to_linear, to_oklab

from .core import clamp, ease, hexc, lerp, mix

__all__ = ["Light", "LIGHTS", "lit", "atmo", "mix_light", "light_path", "toward_light"]


@dataclass(frozen=True)
class Light:
    sky: tuple            # the sky's colours from the top to the horizon (three)
    sun: tuple            # the sun's (or the moon's) disc and halo
    key: tuple            # RGB multiplier of the lit side
    amb: tuple            # RGB multiplier of the shadow side
    rim: tuple            # the colour of a back light along edges
    haze: tuple           # the air's colour far away
    side: float = -0.6    # where the key light comes from: -1 the left of the screen ... +1 the right
    height: float = 0.5   # 0 a low sun (long shadows, strong rims) ... 1 overhead
    rim_k: float = 0.3    # how strong rims are
    bloom: float = 0.35   # how much bright things glow at the finish
    night: float = 0.0    # 0 day ... 1 night (lit windows, stars, lamps)
    warm: float = 0.0     # the finish's grade: + warmer, - cooler
    sat: float = 1.0      # ... its saturation
    contrast: float = 1.0
    vignette: float = 0.35


def _L(sky, sun, key, amb, rim, haze, **kw) -> Light:
    return Light(tuple(hexc(c) for c in sky), hexc(sun), tuple(key), tuple(amb), hexc(rim), hexc(haze),
                 **kw)


LIGHTS = {
    # the hour before sunrise: deep blue, the last stars
    "predawn": _L(("#141C3E", "#2E3B6E", "#7C6E9A"), "#F6C9A8", (0.62, 0.64, 0.86), (0.22, 0.25, 0.42),
                  "#B9A6D6", "#6C6A98", side=-0.7, height=0.05, rim_k=0.2, bloom=0.45, night=0.75,
                  warm=-0.05),
    # sunrise over the paddies: pink and gold, long light from the left
    "dawn": _L(("#5E6FA8", "#E7A9A6", "#FFD6A0"), "#FFE2B0", (1.18, 0.98, 0.80), (0.42, 0.42, 0.62),
               "#FFD9A4", "#E9C2B6", side=-0.85, height=0.12, rim_k=0.65, bloom=0.55, warm=0.06,
               sat=1.1, contrast=1.04),
    # a clear summer morning
    "morning": _L(("#5F9AD8", "#A9CDEB", "#F3E7C8"), "#FFF1CC", (1.12, 1.04, 0.88), (0.48, 0.55, 0.70),
                  "#FFF0CC", "#CFE0EA", side=-0.75, height=0.35, rim_k=0.35, bloom=0.4, warm=0.03),
    # noon on the hill: towering clouds
    "noon": _L(("#3E86D6", "#86BCEA", "#E4F1F6"), "#FFFBEA", (1.10, 1.07, 0.98), (0.50, 0.58, 0.74),
               "#FFFFFF", "#C9DDEA", side=-0.4, height=0.8, rim_k=0.15, bloom=0.3),
    # late afternoon gold
    "golden": _L(("#6E86C0", "#E8B98E", "#FFD58E"), "#FFE0A0", (1.22, 1.00, 0.74), (0.45, 0.42, 0.58),
                 "#FFC780", "#E8C7A8", side=0.8, height=0.2, rim_k=0.6, bloom=0.55, warm=0.08),
    # sunset: orange and rose, violet shadows
    "sunset": _L(("#4B4F92", "#D9839A", "#FFB077"), "#FFC88A", (1.25, 0.92, 0.70), (0.40, 0.36, 0.58),
                 "#FFB27A", "#D99AA8", side=0.85, height=0.08, rim_k=0.75, bloom=0.6, warm=0.08),
    # after the sun: blue hour
    "dusk": _L(("#232C5E", "#5E5E96", "#C48E9A"), "#F2B6A0", (0.80, 0.74, 0.90), (0.28, 0.30, 0.50),
               "#E9A9A0", "#7A719C", side=0.7, height=0.05, rim_k=0.35, bloom=0.5, night=0.45),
    # a clear night: blue, warm windows and lamps
    "night": _L(("#0C1330", "#1D2B5C", "#3B4E86"), "#E8EEFF", (0.52, 0.60, 0.92), (0.16, 0.20, 0.38),
                "#9FB4F0", "#2E3E72", side=0.3, height=0.6, rim_k=0.3, bloom=0.7, night=1.0, warm=-0.04),
    # New Year's Eve: a cold clear night, the village lit red and gold
    "newyear": _L(("#0B0E26", "#1C1F4C", "#3A2F5E"), "#FFD7A0", (0.58, 0.55, 0.82), (0.15, 0.15, 0.32),
                  "#FFB070", "#2C2A58", side=0.0, height=0.6, rim_k=0.35, bloom=0.8, night=1.0),
    # a winter dawn: grey-blue, frost, a pale sun
    "winter": _L(("#7D8DB0", "#B9C3D6", "#EADFD8"), "#FFF2E2", (1.02, 1.00, 1.00), (0.55, 0.60, 0.74),
                 "#FFF4E8", "#C8D0DE", side=-0.6, height=0.15, rim_k=0.3, bloom=0.35, warm=-0.04,
                 sat=0.85),
    # rain: soft grey light, wet reflections
    "rain": _L(("#5E6E80", "#8C9AA8", "#B6C0C6"), "#E6ECEE", (0.92, 0.96, 1.00), (0.50, 0.56, 0.64),
               "#DCE4EA", "#98A6B2", side=0.0, height=0.9, rim_k=0.1, bloom=0.25, warm=-0.06, sat=0.8),
    # under fluorescent tubes at night (an office, a classroom after dark)
    "tubes": _L(("#1A2238", "#2A3654", "#44547A"), "#EEF6FF", (0.98, 1.02, 1.05), (0.42, 0.46, 0.58),
                "#DDE8FF", "#3A4868", side=0.0, height=1.0, rim_k=0.1, bloom=0.45, night=1.0, warm=-0.06),
    # a lamp-lit room at night
    "lamp": _L(("#141224", "#241E38", "#3A2E48"), "#FFD9A0", (1.20, 0.98, 0.74), (0.26, 0.24, 0.38),
               "#FFC27E", "#2E2840", side=-0.5, height=0.4, rim_k=0.4, bloom=0.65, night=1.0, warm=0.05),
    # June heat in a classroom: white light through the windows
    "june": _L(("#7FB6E6", "#CFE6F2", "#FFF6DE"), "#FFFBEE", (1.16, 1.10, 0.96), (0.56, 0.58, 0.68),
               "#FFF6E0", "#E8EEF0", side=-0.8, height=0.55, rim_k=0.25, bloom=0.5, warm=0.04),
    # the platform underground: greenish white light
    "metro": _L(("#2C3438", "#46524F", "#6D7A72"), "#F2FFF4", (0.98, 1.04, 1.00), (0.40, 0.46, 0.48),
                "#E4F4EA", "#5E6C66", side=0.0, height=1.0, rim_k=0.1, bloom=0.4, night=0.6, warm=-0.05,
                sat=0.85),
}


def mix_light(a: Light, b: Light, w: float) -> Light:
    """The light between a and b (colours through OKLab, numbers linearly)."""
    w = clamp(float(w))
    if w <= 0.0:
        return a
    if w >= 1.0:
        return b
    out = {}
    for f in fields(Light):
        x, y = getattr(a, f.name), getattr(b, f.name)
        if f.name in ("key", "amb"):
            out[f.name] = tuple(lerp(p, q, w) for p, q in zip(x, y))
        elif f.name == "sky":
            out[f.name] = tuple(mix(p, q, w) for p, q in zip(x, y))
        elif isinstance(x, tuple):
            out[f.name] = mix(x, y, w)
        else:
            out[f.name] = lerp(x, y, w)
    return Light(**out)


def light_path(t: float, keys) -> Light:
    """A light through keyframes [(t, light), ...], eased between each pair."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1, len(keys)):
        if t < keys[i][0]:
            (t0, a), (t1, b) = keys[i - 1], keys[i]
            return mix_light(a, b, ease((t - t0) / (t1 - t0)))
    return keys[-1][1]


def _tint_mul(col, m) -> tuple:
    lin = srgb_to_linear(np.asarray(col, dtype=np.float64))
    out = linear_to_srgb(np.clip(lin * np.asarray(m, dtype=np.float64), 0.0, 1.0))
    return tuple(float(v) for v in out)


_LIT: dict = {}


def lit(L: Light, base, k: float) -> tuple:
    """The colour `base` on a surface turned k toward the light (+1 full light, 0 side on, -1 in
    full shadow)."""
    k = clamp(float(k), -1.0, 1.0)
    key = (L, tuple(base), round(k, 3))
    v = _LIT.get(key)
    if v is None:
        u = (k + 1.0) * 0.5
        m = tuple(lerp(a, b, u) for a, b in zip(L.amb, L.key))
        v = _tint_mul(base, m)
        if len(_LIT) > 200_000:
            _LIT.clear()
        _LIT[key] = v
    return v


def atmo(L: Light, col, d: float) -> tuple:
    """`col` seen d of the way into the air (0 here ... 1 lost in the haze)."""
    d = clamp(float(d))
    if d <= 0.0:
        return tuple(col)
    return mix(col, L.haze, d)


def toward_light(L: Light, nx: float, ny: float) -> float:
    """How much a surface whose screen normal is (nx, ny) (y down) faces the key light: -1 .. 1."""
    lx = L.side
    ly = -(0.25 + 0.75 * L.height)
    n = math.hypot(lx, ly) or 1.0
    return clamp((nx * lx + ny * ly) / n * 1.0, -1.0, 1.0)


def with_(L: Light, **kw) -> Light:
    return replace(L, **kw)


def lab(col) -> np.ndarray:
    return to_oklab(col)


def unlab(v) -> tuple:
    return tuple(float(min(1.0, max(0.0, x))) for x in from_oklab(np.asarray(v)))
