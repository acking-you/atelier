"""The places along the road: for each kind of stretch, what the land is from the camera outward
and what stands on it. The film (bo/film.py) says which stretch is where.

A profile is [(as far as this depth in metres, kind of ground), ...]. What stands on a stretch
is rows of things: (maker, nearest depth, farthest, one every so many metres, how often it is
really there, a number to tell rows apart, and "lamp" if it gives light at night). A maker is
fn(seed, season, u) -> a thing (bo/things.py), u a number 0..1 of that one thing.
"""

from __future__ import annotations

from . import things as T

ROAD, VERGE, PADDY, RIDGE, MEADOW, WATER, PAVE, FIELD, BALLAST, FAR = range(10)

PROFILES = {
    "paddies": [
        (10.4, VERGE),
        (13.4, ROAD),
        (15.2, VERGE),
        (64, PADDY),
        (66, RIDGE),
        (150, PADDY),
        (154, RIDGE),
        (420, PADDY),
        (1e9, FAR),
    ],
    "town": [(13.6, PAVE), (26, PAVE), (80, MEADOW), (1e9, FAR)],
    "field": [(10.4, VERGE), (13.4, PAVE), (15.0, VERGE), (75, MEADOW), (1e9, FAR)],
    "river": [(10.4, VERGE), (13.4, PAVE), (15.6, VERGE), (230, WATER), (270, MEADOW), (1e9, FAR)],
    "station": [(10.4, VERGE), (16.3, PAVE), (18.6, BALLAST), (70, MEADOW), (1e9, FAR)],
    "rail": [
        (9.5, VERGE),
        (10.7, RIDGE),
        (15.9, PADDY),
        (18.6, BALLAST),
        (150, PADDY),
        (154, RIDGE),
        (420, PADDY),
        (1e9, FAR),
    ],
    "outskirts": [(15.9, MEADOW), (18.6, BALLAST), (220, MEADOW), (1e9, FAR)],
    "avenue": [(10.4, VERGE), (13.4, PAVE), (45, VERGE), (1e9, FAR)],
    "bare": [(10.4, VERGE), (13.4, PAVE), (45, VERGE), (1e9, FAR)],
    "lake": [(10.4, VERGE), (13.4, PAVE), (15.0, VERGE), (130, WATER), (150, MEADOW), (1e9, FAR)],
    "city": [(13.6, PAVE), (70, PAVE), (1e9, FAR)],
    "lawn": [(10.4, VERGE), (13.4, PAVE), (90, MEADOW), (1e9, FAR)],
    "metro": [(16.3, PAVE), (18.6, BALLAST), (70, PAVE), (1e9, FAR)],
    "cityrail": [(15.9, PAVE), (18.6, BALLAST), (70, PAVE), (1e9, FAR)],
    "bridge": [(14.3, PAVE), (320, WATER), (1e9, FAR)],
}


def _tree(kind, lo=6.5, hi=11.0):
    return lambda seed, season, u: T.tree(seed % 24, kind, season, round(lo + (hi - lo) * u))


def _tuft(lo=0.6, hi=1.2):
    return lambda seed, season, u: T.tuft(seed % 40, season, round(lo + (hi - lo) * u, 1))


def _grove(lo, hi, h=9.0):
    return lambda seed, season, u: T.grove(seed % 30, season, round(lo + (hi - lo) * u, -1), h)


def _block(style, w0, w1, f0, f1, lit=0.6):
    return lambda seed, season, u: T.block(
        seed % 16, style, round(w0 + (w1 - w0) * u), f0 + seed % (f1 - f0 + 1), lit
    )


_NEAR = (_tuft(), 7.6, 10.2, 0.9, 0.55, 1)
_FARSIDE = (_tuft(0.5, 0.9), 13.7, 15.0, 1.5, 0.45, 2)
_GROVES = [
    (_grove(50, 120), 150.0, 420.0, 70.0, 0.55, 6),
    (_grove(120, 280, 12.0), 520.0, 1100.0, 190.0, 0.7, 7),
]
_LAMPS = (lambda seed, season, u: T.lamp(0), 14.0, 14.0, 19.0, 1.0, 20, "lamp")
_FARTOWERS = (_block("tower", 16, 26, 12, 24), 110.0, 260.0, 26.0, 0.8, 31)

SCATTER = {
    "paddies": [
        _NEAR,
        _FARSIDE,
        (_tree("willow"), 16.5, 21.0, 31.0, 0.34, 3),
        (_tree("broad"), 62.0, 68.0, 44.0, 0.45, 4),
        (lambda seed, season, u: T.pole(0), 14.3, 14.3, 34.0, 1.0, 19),
        (
            lambda seed, season, u: T.house(seed % 12, season, round(8 + 3 * u)),
            70.0,
            88.0,
            95.0,
            0.4,
            5,
        ),
        (
            lambda seed, season, u: T.haystack(seed % 9, season) if season in (1, 2) else None,
            20.0,
            50.0,
            13.0,
            0.4,
            9,
        ),
    ]
    + _GROVES,
    "town": [
        (_block("shop", 8, 12, 2, 2), 24.0, 25.0, 12.5, 0.9, 11),
        (_tree("broad", 5.0, 7.0), 14.4, 14.6, 15.0, 0.5, 12),
        _LAMPS,
    ]
    + _GROVES[1:],
    "field": [
        _NEAR,
        (_tree("broad", 7, 10), 76.0, 82.0, 13.0, 0.8, 4),
        (_block("school", 36, 44, 4, 4), 90.0, 92.0, 60.0, 0.9, 14),
    ]
    + _GROVES[1:],
    "river": [
        _NEAR,
        (_tree("poplar", 10, 13), 14.3, 14.6, 9.0, 0.85, 15),
        (_tree("poplar", 10, 13), 9.8, 10.0, 31.0, 0.5, 16),
        (_grove(40, 90), 236.0, 262.0, 46.0, 0.8, 17),
    ]
    + _GROVES[1:],
    "station": [
        (lambda seed, season, u: T.shelter(14.0), 15.4, 15.4, 22.0, 0.8, 18),
        _LAMPS,
        (_tree("broad"), 30.0, 60.0, 24.0, 0.5, 4),
    ]
    + _GROVES[1:],
    "rail": [
        (_tuft(0.5, 1.0), 7.6, 9.4, 0.9, 0.55, 1),
        (lambda seed, season, u: T.pole(0, 8.5), 19.6, 19.6, 46.0, 1.0, 8),
        (_tree("willow"), 22.0, 30.0, 37.0, 0.4, 3),
        (_tree("broad"), 62.0, 68.0, 44.0, 0.45, 4),
        (
            lambda seed, season, u: T.house(seed % 12, season, round(8 + 3 * u)),
            70.0,
            88.0,
            95.0,
            0.4,
            5,
        ),
    ]
    + _GROVES,
    "outskirts": [
        (lambda seed, season, u: T.pole(1, 14.0), 26.0, 26.0, 70.0, 1.0, 8),
        (_block("tower", 14, 22, 5, 9, 0.5), 60.0, 130.0, 40.0, 0.7, 21),
        (_block("shop", 10, 16, 2, 4), 24.0, 40.0, 28.0, 0.5, 22),
        (_tree("broad"), 20.0, 50.0, 30.0, 0.4, 4),
    ],
    "avenue": [
        (_tree("ginkgo", 9, 12), 14.5, 14.8, 8.5, 0.95, 23),
        (_tree("ginkgo", 10, 12), 9.6, 9.8, 17.0, 0.6, 24),
        (_tree("ginkgo", 9, 12), 24.0, 40.0, 9.0, 0.6, 25),
        (_block("school", 30, 44, 3, 4), 62.0, 80.0, 52.0, 0.8, 26),
        _LAMPS,
    ],
    "bare": [
        (_tree("bare", 9, 12), 14.5, 14.8, 8.5, 0.95, 27),
        (_tree("bare", 10, 12), 9.6, 9.8, 17.0, 0.6, 28),
        (_tree("bare", 9, 12), 24.0, 40.0, 9.0, 0.6, 29),
        (_block("school", 30, 44, 3, 4), 62.0, 80.0, 52.0, 0.8, 26),
        _LAMPS,
    ],
    "lake": [
        _NEAR,
        (_tree("willow", 8, 11), 14.3, 14.7, 17.0, 0.6, 30),
        _LAMPS,
        (_grove(30, 70), 134.0, 150.0, 34.0, 0.85, 17),
        (_block("school", 30, 40, 3, 4), 160.0, 200.0, 70.0, 0.7, 26),
    ],
    "city": [
        (_block("shop", 9, 13, 2, 3), 24.0, 25.0, 13.5, 0.6, 11),
        _LAMPS,
        (_block("tower", 16, 24, 12, 22), 34.0, 60.0, 25.0, 0.85, 32),
        _FARTOWERS,
    ],
    "lawn": [
        _NEAR,
        (_tree("broad", 8, 12), 22.0, 44.0, 17.0, 0.5, 4),
        (_block("school", 40, 50, 3, 4), 80.0, 86.0, 62.0, 0.9, 26),
    ]
    + _GROVES[1:],
    "metro": [
        (lambda seed, season, u: T.shelter(14.0), 15.4, 15.4, 20.0, 0.9, 18),
        _LAMPS,
        (_block("tower", 16, 24, 12, 22), 34.0, 60.0, 25.0, 0.85, 32),
        _FARTOWERS,
    ],
    "cityrail": [
        (_block("tower", 18, 26, 14, 26, 1.0), 30.0, 44.0, 25.0, 0.92, 33),
        (_block("tower", 16, 24, 12, 22, 0.8), 60.0, 100.0, 22.0, 0.85, 34),
        _FARTOWERS,
    ],
    "bridge": [
        (lambda seed, season, u: T.railing(12.0), 14.15, 14.15, 12.0, 1.0, 35),
        (lambda seed, season, u: T.railing(12.0), 10.5, 10.5, 12.0, 1.0, 36),
        _LAMPS,
        (_block("tower", 18, 28, 12, 26, 0.7), 330.0, 420.0, 36.0, 0.9, 37),
    ],
}
