"""bc.kit.light: the light of a place at an hour, as numbers every painter shares.

A Light says where the key light comes from (`dir`, a vector toward the light in screen space: x
right, y DOWN, z toward the viewer), what colour it is (`key`, an RGB gain), what fills the shadows
from the sky above (`amb`) and from the ground below (`bounce`), the colour of the back light that
rims every form on the side away from us (`rim`, from `rim_dir`), and the air (`haze`). The sky's
own colours and the finish (grade, bloom, vignette) ride along, so one name sets a whole picture.

    L = LIGHTS["dawn"]
    L2 = mix_light(LIGHTS["dawn"], LIGHTS["morning"], 0.4)
    L3 = L.but(key=(1.3, 1.0, 0.7))
"""
from __future__ import annotations

import math
from dataclasses import dataclass, fields, replace

from .core import clamp, ease, hexc, lerp, mix

__all__ = ["Light", "LIGHTS", "mix_light", "light_path", "atmo"]


def _n(v):
    m = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / m for x in v)


@dataclass(frozen=True)
class Light:
    sky: tuple                     # the sky from the top to the horizon (four colours)
    sun: tuple                     # the colour of the sun's (moon's) disc and halo
    dir: tuple                     # toward the key light: (x right, y down, z to the viewer)
    key: tuple                     # RGB gain of the key light
    amb: tuple                     # RGB gain of the light from the sky above
    bounce: tuple                  # RGB gain of the light from the ground below
    rim: tuple                     # RGB of the back light along edges (already scaled)
    haze: tuple                    # the air's colour far off
    rim_dir: tuple = (-0.7, -0.7)  # the side of a form the back light catches (screen x, y)
    night: float = 0.0             # 0 day ... 1 night (windows lit, stars)
    warm: float = 0.0              # finish: + warmer, - cooler
    sat: float = 1.08              # finish: saturation
    contrast: float = 1.04
    bloom: float = 0.5
    vignette: float = 0.4

    def but(self, **kw) -> "Light":
        if "dir" in kw:
            kw["dir"] = _n(kw["dir"])
        return replace(self, **kw)


def _L(sky, sun, dir_, key, amb, bounce, rim, haze, **kw) -> Light:
    return Light(tuple(hexc(c) for c in sky), hexc(sun), _n(dir_), tuple(key), tuple(amb), tuple(bounce),
                 tuple(rim), hexc(haze), **kw)


# The sun rises on the LEFT of the picture and sets on the RIGHT (bc/STORY_v4.md, "Directions").
LIGHTS = {
    # before sunrise: blue and violet, a first warmth low on the left
    "predawn": _L(("#101A3A", "#283C6E", "#5E5E96", "#B88FA0"), "#FFD9B8", (-0.75, -0.25, 0.45),
                  (0.62, 0.66, 0.92), (0.30, 0.36, 0.58), (0.20, 0.20, 0.32), (0.55, 0.42, 0.50),
                  "#6C6E9E", rim_dir=(-0.9, -0.4), night=0.7, bloom=0.6, warm=-0.02),
    # sunrise: rose and gold, long warm light from the left
    "dawn": _L(("#3F5A9A", "#8E8CC2", "#F2A9A0", "#FFD9A0"), "#FFE6B8", (-0.85, -0.28, 0.42),
               (1.38, 1.10, 0.78), (0.42, 0.46, 0.72), (0.40, 0.32, 0.34), (1.0, 0.72, 0.42),
               "#E8B9B4", rim_dir=(-0.95, -0.3), bloom=0.75, warm=0.05, sat=1.12),
    # a clear summer morning
    "morning": _L(("#2E78C8", "#5FA4E0", "#A9D2EE", "#F6E9C6"), "#FFF4D6", (-0.70, -0.52, 0.48),
                  (1.30, 1.20, 0.98), (0.50, 0.60, 0.82), (0.42, 0.44, 0.34), (0.75, 0.68, 0.46),
                  "#CFE2EE", rim_dir=(-0.85, -0.5), bloom=0.5, warm=0.03, sat=1.12),
    # noon: tall white cloud, short shadows
    "noon": _L(("#1F6FC4", "#4C98DE", "#9CCBEC", "#EAF3F2"), "#FFFDF0", (-0.30, -0.82, 0.48),
               (1.28, 1.24, 1.12), (0.52, 0.62, 0.84), (0.44, 0.46, 0.36), (0.55, 0.55, 0.50),
               "#CFE2EE", rim_dir=(-0.4, -0.9), bloom=0.4, sat=1.12),
    # late afternoon gold, the sun low on the right
    "golden": _L(("#4E78BE", "#9AA6CE", "#F0BE90", "#FFD890"), "#FFE2A0", (0.80, -0.34, 0.45),
                 (1.42, 1.10, 0.72), (0.44, 0.46, 0.68), (0.42, 0.34, 0.30), (1.0, 0.70, 0.36),
                 "#EBC9A6", rim_dir=(0.95, -0.3), bloom=0.75, warm=0.07, sat=1.12),
    # sunset: orange and rose under violet
    "sunset": _L(("#3A3F8A", "#8A64A8", "#E8839A", "#FFB070"), "#FFC890", (0.88, -0.18, 0.42),
                 (1.45, 1.00, 0.66), (0.40, 0.38, 0.66), (0.44, 0.30, 0.32), (1.0, 0.62, 0.36),
                 "#D99AA8", rim_dir=(0.97, -0.2), bloom=0.85, warm=0.08, sat=1.14),
    # blue hour
    "dusk": _L(("#141C4C", "#2E3A7A", "#6A5E98", "#D08E96"), "#F6B8A0", (0.80, -0.20, 0.50),
               (0.78, 0.72, 0.92), (0.32, 0.36, 0.60), (0.24, 0.22, 0.34), (0.70, 0.46, 0.44),
               "#6E6898", rim_dir=(0.95, -0.25), night=0.55, bloom=0.8),
    # a clear night under a moon
    "night": _L(("#060B24", "#0E1A44", "#1E3270", "#3A5290"), "#E6EEFF", (0.35, -0.75, 0.50),
                (0.56, 0.66, 1.00), (0.20, 0.26, 0.48), (0.12, 0.14, 0.26), (0.36, 0.46, 0.80),
                "#263A72", rim_dir=(0.5, -0.85), night=1.0, bloom=0.9, warm=-0.03),
    # New Year's Eve: a cold dark night, lanterns and far fireworks
    "newyear": _L(("#070920", "#11143C", "#221E52", "#3C2E60"), "#FFD9A6", (0.1, -0.8, 0.55),
                  (0.50, 0.52, 0.86), (0.18, 0.20, 0.42), (0.14, 0.12, 0.24), (0.34, 0.36, 0.70),
                  "#2A2858", rim_dir=(0.3, -0.9), night=1.0, bloom=0.95),
    # a grey, misty dawn with almost no colour
    "mist": _L(("#6E7E98", "#93A0B4", "#B9C0CC", "#D9D6D6"), "#F4EEE6", (-0.6, -0.55, 0.55),
               (0.98, 0.98, 1.00), (0.56, 0.60, 0.70), (0.40, 0.40, 0.42), (0.40, 0.40, 0.42),
               "#C2C8D2", rim_dir=(-0.8, -0.5), bloom=0.35, sat=0.78, warm=-0.03),
    # winter mist in the morning
    "winter": _L(("#7890B4", "#A6B6D0", "#D2D8E2", "#EFE4DC"), "#FFF2E2", (-0.65, -0.45, 0.55),
                 (1.10, 1.06, 1.04), (0.56, 0.62, 0.78), (0.42, 0.42, 0.44), (0.56, 0.54, 0.50),
                 "#CCD4E0", rim_dir=(-0.85, -0.45), bloom=0.4, sat=0.9, warm=-0.02),
    # rooms: fluorescent tubes at night, June sun through tall windows, a warm lamp
    "tubes": _L(("#161E34", "#243050", "#34446A", "#44547A"), "#EEF6FF", (0.0, -0.95, 0.35),
                (1.02, 1.08, 1.14), (0.46, 0.52, 0.66), (0.34, 0.36, 0.42), (0.30, 0.34, 0.42),
                "#3A4868", rim_dir=(0.0, -1.0), night=1.0, bloom=0.5, warm=-0.05, sat=0.95),
    "june": _L(("#5FA4E0", "#A9D2EE", "#DCECF2", "#FFF6DE"), "#FFFBEE", (-0.78, -0.42, 0.48),
               (1.36, 1.26, 1.04), (0.56, 0.60, 0.74), (0.46, 0.44, 0.36), (0.9, 0.84, 0.62),
               "#EAF0F0", rim_dir=(-0.9, -0.4), bloom=0.7, warm=0.04),
    "lamp": _L(("#100E20", "#1C1830", "#2A2238", "#3A2E48"), "#FFD9A0", (-0.45, -0.6, 0.65),
               (1.42, 1.10, 0.74), (0.26, 0.26, 0.42), (0.30, 0.22, 0.20), (0.9, 0.60, 0.32),
               "#2E2840", rim_dir=(-0.7, -0.7), night=1.0, bloom=0.85, warm=0.05),
}


def mix_light(a: Light, b: Light, w: float) -> Light:
    """The light between a and b (colours through OKLab, gains and numbers linearly)."""
    w = clamp(float(w))
    if w <= 0.0:
        return a
    if w >= 1.0:
        return b
    out = {}
    for f in fields(Light):
        x, y = getattr(a, f.name), getattr(b, f.name)
        if f.name == "sky":
            out[f.name] = tuple(mix(p, q, w) for p, q in zip(x, y))
        elif f.name in ("sun", "haze"):
            out[f.name] = mix(x, y, w)
        elif f.name == "dir":
            out[f.name] = _n(tuple(lerp(p, q, w) for p, q in zip(x, y)))
        elif isinstance(x, tuple):
            out[f.name] = tuple(lerp(p, q, w) for p, q in zip(x, y))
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


def atmo(L: Light, col, d: float) -> tuple:
    """`col` seen d of the way into the air (0 here ... 1 lost in the haze)."""
    d = clamp(float(d))
    return tuple(col) if d <= 0.0 else mix(col, L.haze, d)
