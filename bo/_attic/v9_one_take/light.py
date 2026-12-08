"""The light of the hour: what colour the sky is from the zenith to the horizon, where the sun
stands, what colour the light and the shadows are, how the air takes the distance. The film keys
moods in time and everything painted asks this module for its colour, so the whole canvas
changes together, as it does outdoors.
"""

from __future__ import annotations

import numpy as np

from mv.engine.palette import from_oklab, to_oklab

FIELDS = ("zen", "mid", "low", "key", "shade", "haze", "sunc", "cl", "cd")
# zen, mid, low: the sky at the top, a third of the way up, and at the horizon; key: the light on
# what the sun reaches; shade: on what it does not (and under a cloud); haze, hk: the colour of the
# air and how soon things go into it; sun: where it stands (part of the frame's width, height above
# the horizon as part of the sky), sunc its colour, glow how much of the sky it warms; cl, cd: the
# lit and the shaded side of clouds; night: how much lamps and windows show; cover: how much cloud.
MOODS = {
    "predawn": dict(
        zen=(0.33, 0.40, 0.60),
        mid=(0.56, 0.56, 0.70),
        low=(0.90, 0.66, 0.58),
        key=(0.70, 0.73, 0.88),
        shade=(0.58, 0.62, 0.84),
        haze=(0.66, 0.63, 0.76),
        hk=1.5,
        sun=(0.66, -0.02),
        sunc=(1.0, 0.44, 0.22),
        glow=0.45,
        cl=(0.95, 0.66, 0.62),
        cd=(0.46, 0.47, 0.66),
        night=0.25,
        cover=0.5,
    ),
    "sunrise": dict(
        zen=(0.42, 0.55, 0.80),
        mid=(0.80, 0.72, 0.78),
        low=(1.0, 0.80, 0.56),
        key=(1.0, 0.90, 0.78),
        shade=(0.66, 0.68, 0.90),
        haze=(0.92, 0.78, 0.72),
        hk=1.2,
        sun=(0.66, 0.07),
        sunc=(1.0, 0.72, 0.36),
        glow=0.75,
        cl=(1.0, 0.80, 0.70),
        cd=(0.60, 0.56, 0.74),
        night=0.0,
        cover=0.45,
    ),
    "morning": dict(
        zen=(0.30, 0.52, 0.86),
        mid=(0.56, 0.74, 0.93),
        low=(0.86, 0.90, 0.90),
        key=(1.0, 0.98, 0.90),
        shade=(0.66, 0.72, 0.94),
        haze=(0.78, 0.86, 0.94),
        hk=0.75,
        sun=(0.72, 0.42),
        sunc=(1.0, 0.96, 0.80),
        glow=0.30,
        cl=(1.0, 0.99, 0.95),
        cd=(0.68, 0.72, 0.88),
        night=0.0,
        cover=0.4,
    ),
    "noon": dict(
        zen=(0.20, 0.44, 0.86),
        mid=(0.44, 0.68, 0.94),
        low=(0.80, 0.90, 0.95),
        key=(1.0, 1.0, 0.94),
        shade=(0.62, 0.68, 0.94),
        haze=(0.74, 0.85, 0.96),
        hk=0.6,
        sun=(0.5, 0.95),
        sunc=(1.0, 1.0, 0.9),
        glow=0.12,
        cl=(1.0, 1.0, 0.98),
        cd=(0.66, 0.72, 0.90),
        night=0.0,
        cover=0.5,
    ),
    "gold": dict(
        zen=(0.34, 0.50, 0.80),
        mid=(0.72, 0.72, 0.80),
        low=(1.0, 0.84, 0.56),
        key=(1.0, 0.88, 0.66),
        shade=(0.62, 0.60, 0.86),
        haze=(0.96, 0.82, 0.66),
        hk=0.9,
        sun=(0.30, 0.16),
        sunc=(1.0, 0.86, 0.50),
        glow=0.6,
        cl=(1.0, 0.88, 0.70),
        cd=(0.64, 0.58, 0.76),
        night=0.0,
        cover=0.35,
    ),
    "sunset": dict(
        zen=(0.34, 0.38, 0.70),
        mid=(0.80, 0.56, 0.66),
        low=(1.0, 0.62, 0.34),
        key=(1.0, 0.72, 0.56),
        shade=(0.56, 0.50, 0.82),
        haze=(0.92, 0.62, 0.56),
        hk=1.1,
        sun=(0.28, 0.035),
        sunc=(1.0, 0.56, 0.24),
        glow=0.9,
        cl=(1.0, 0.62, 0.48),
        cd=(0.50, 0.42, 0.68),
        night=0.1,
        cover=0.5,
    ),
    "dusk": dict(
        zen=(0.16, 0.22, 0.50),
        mid=(0.34, 0.38, 0.66),
        low=(0.74, 0.54, 0.62),
        key=(0.52, 0.56, 0.84),
        shade=(0.40, 0.44, 0.74),
        haze=(0.44, 0.44, 0.68),
        hk=1.2,
        sun=(0.25, -0.08),
        sunc=(1.0, 0.5, 0.4),
        glow=0.25,
        cl=(0.70, 0.52, 0.66),
        cd=(0.30, 0.32, 0.56),
        night=0.75,
        cover=0.4,
    ),
    "night": dict(
        zen=(0.07, 0.10, 0.30),
        mid=(0.12, 0.17, 0.42),
        low=(0.22, 0.26, 0.52),
        key=(0.36, 0.42, 0.74),
        shade=(0.28, 0.32, 0.62),
        haze=(0.16, 0.20, 0.44),
        hk=1.3,
        sun=(0.8, 0.6),
        sunc=(0.9, 0.92, 1.0),
        glow=0.0,
        cl=(0.30, 0.34, 0.58),
        cd=(0.14, 0.17, 0.38),
        night=1.0,
        cover=0.3,
    ),
    "grey": dict(
        zen=(0.60, 0.63, 0.72),
        mid=(0.72, 0.74, 0.80),
        low=(0.84, 0.84, 0.86),
        key=(0.86, 0.87, 0.93),
        shade=(0.72, 0.74, 0.88),
        haze=(0.80, 0.81, 0.86),
        hk=1.6,
        sun=(0.6, 0.3),
        sunc=(1.0, 1.0, 1.0),
        glow=0.0,
        cl=(0.90, 0.90, 0.93),
        cd=(0.66, 0.68, 0.78),
        night=0.0,
        cover=1.0,
    ),
    "rain": dict(
        zen=(0.26, 0.30, 0.46),
        mid=(0.38, 0.42, 0.56),
        low=(0.54, 0.56, 0.66),
        key=(0.58, 0.62, 0.80),
        shade=(0.46, 0.50, 0.72),
        haze=(0.46, 0.50, 0.64),
        hk=2.0,
        sun=(0.5, 0.4),
        sunc=(1.0, 1.0, 1.0),
        glow=0.0,
        cl=(0.52, 0.55, 0.66),
        cd=(0.36, 0.39, 0.54),
        night=0.6,
        cover=1.0,
    ),
}
MOODS["finale"] = dict(MOODS["sunrise"], sun=(0.5, 0.06), glow=0.85)
for _m in MOODS.values():
    for _k in FIELDS:
        _m[_k] = np.array(_m[_k], np.float32)
    _m["sun"] = np.array(_m["sun"], np.float32)


def mix(a: dict, b: dict, u: float) -> dict:
    u = float(min(1.0, max(0.0, u)))
    return {k: a[k] * (1 - u) + b[k] * u for k in a}


def keyed(keys, t: float) -> dict:
    """The mood at t from [(t, name), ...]: held before the first and after the last, eased
    between two keys."""
    if t <= keys[0][0]:
        return MOODS[keys[0][1]]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            u = (t - ta) / (tb - ta)
            return mix(MOODS[a], MOODS[b], u * u * (3 - 2 * u))
    return MOODS[keys[-1][1]]


def sky(m: dict, alt) -> np.ndarray:
    """The sky's colour at a height above the horizon (0) toward the top of the frame (1 and on)."""
    alt = np.clip(np.asarray(alt, np.float32), 0.0, 2.5)[..., None]
    a = np.clip(alt / 0.34, 0, 1) ** 0.8
    b = np.clip((alt - 0.34) / 0.8, 0, 1) ** 0.9
    return (m["low"] * (1 - a) + m["mid"] * a) * (1 - b) + m["zen"] * b


def broken(lab: np.ndarray, h1, h2, h3, amount: float = 1.0) -> np.ndarray:
    """Broken colour: each mark leans a little light or dark, warm or cool of what it stands
    for, and now and then one is an accent (h1..h3: three hashes of the mark, 0..1)."""
    out = np.array(lab, np.float32, copy=True)
    out[:, 0] += (h1 - 0.5) * 0.085 * amount
    turn = (h2 - 0.5) * 0.62 * amount
    c, s = np.cos(turn), np.sin(turn)
    a, b = out[:, 1].copy(), out[:, 2].copy()
    gain = 1.0 + 0.30 * h3 * amount
    out[:, 1], out[:, 2] = (a * c - b * s) * gain, (a * s + b * c) * gain
    cool = h3 > 0.93
    out[cool, 1] += 0.012
    out[cool, 2] -= 0.045 * amount
    warm = h3 < 0.06
    out[warm, 1] += 0.02 * amount
    out[warm, 2] += 0.035 * amount
    return out


def lit(lab: np.ndarray, m: dict, sun=1.0, depth=None, wet: float = 0.0) -> np.ndarray:
    """Local colour (OKLab) under the hour's light, to sRGB: sun 1 where the light reaches,
    0 in shadow or under a cloud; depth (m) takes it into the air."""
    rgb = np.clip(from_oklab(lab), 0, 1).astype(np.float32)
    s = np.clip(np.asarray(sun, np.float32), 0, 1)
    s = s[..., None] if s.ndim else s
    rgb = rgb * (m["shade"] * (1 - s) + m["key"] * s)
    if depth is not None:
        k = 0.74 * (1 - np.exp(-np.asarray(depth, np.float32) * float(m["hk"]) / 430.0))[..., None]
        rgb = rgb * (1 - k) + m["haze"] * k
    return np.clip(rgb, 0, 1)


def lab_of(*rgb) -> np.ndarray:
    """sRGB colours (tuples 0..1) as OKLab rows."""
    return to_oklab(np.array(rgb, np.float32).reshape(-1, 3)).astype(np.float32)
