"""The journey: how far the river has carried the boat at each moment of the recording, the
camera, the hour of the day, and where things lie along the scroll.

Everything in the film is placed by the time the boat passes it: X(t) is the water's travel (the
world x of the camera, parallax 1); a layer of parallax p has slid p * X(t). Speeds follow the
song's sections (bc/data/timeline.json): the river is slow in the verses, takes the boat fast
through the gorge of the first lift, lets it drift in the silence of the third chorus.
"""
from __future__ import annotations

from functools import lru_cache

from bc.ink.gait import dist_keys, speed_keys
from bc.ink.paper import Hour, hour_at
from bc.ink.scroll import Layer

END = 337.5
BP = 0.69                 # the far shore: its parallax and the scale of what stands on it
SHORE_Y = 640.0           # the far shore's ground line
WATER_Y = 662.0           # where the water begins under it
# the boat's place in the frame (zoom 1) once it is out on the river
BOAT_X, BOAT_Y = 800.0, 846.0
BOAT_L = 250.0

# the river's speed (world units a second) at times of the recording
SPEED = [(0.0, 0.0), (18.64, 0.0), (22.5, 70.0), (41.0, 70.0), (44.0, 58.0), (50.0, 60.0),
         (53.0, 80.0), (72.0, 80.0),
         (74.5, 72.0), (89.75, 80.0), (104.0, 120.0), (107.53, 150.0), (125.31, 150.0),
         (127.53, 185.0), (131.0, 150.0),
         (147.53, 125.0), (163.08, 105.0), (180.86, 90.0), (197.0, 62.0), (200.0, 76.0),
         (216.42, 80.0), (236.42, 72.0),
         (250.0, 40.0), (259.05, 14.0), (270.0, 12.0), (278.08, 30.0), (284.0, 70.0),
         (303.08, 75.0), (314.3, 55.0), (END, 22.0)]
X = speed_keys(SPEED, 0.0)


def speed(t: float) -> float:
    return (X(t + 0.02) - X(t - 0.02)) / 0.04


@lru_cache(maxsize=512)
def _curve(k: tuple):
    return dist_keys(k)


def keys(t: float, k) -> float:
    """A value through keyframes [(t, v), ...]: one smooth move through every key (a monotone
    cubic), at rest only where the keys say so: at a hold, at a turn and at both ends. A move keyed
    in several steps therefore never stops on the way."""
    return _curve(tuple(k))(t)


def track(t: float, k) -> tuple:
    """keys() for keyframes that carry several values: [(t, a, b, ...), ...] -> (a, b, ...)."""
    return tuple(_curve(tuple((q[0], q[j]) for q in k))(t) for j in range(1, len(k[0])))


# the camera: close for the boarding, closer still when the two of them almost touch at the landing
# (77.6), far back where the land ends, creeping in on the night city until it is gone
ZOOM = [(0.0, 1.14), (17.0, 1.14), (27.5, 1.0), (71.5, 1.0), (77.6, 1.3), (81.2, 1.3), (88.0, 1.0),
        (104.0, 1.0), (110.0, 0.9),
        (124.0, 0.9), (128.5, 0.86), (134.0, 0.8), (147.5, 0.8), (156.0, 0.92), (163.0, 1.0),
        (240.0, 1.0), (258.4, 1.14),
        (265.0, 1.08), (275.0, 1.08), (281.0, 0.92), (300.0, 0.9), (308.0, 0.8), (318.0, 0.76),
        (END, 0.72)]
TILT = [(0.0, 0.0), (102.0, 0.0), (110.0, -110.0), (123.5, -110.0), (128.5, 0.0), (END, 0.0)]

HOURS_T = [(0.0, "dawn"), (15.0, "dawn"), (25.0, "morning"), (70.0, "morning"), (88.0, "noon"),
           (101.0, "gorge"),
           (124.5, "gorge"), (128.2, "wind"), (147.0, "wind"), (156.0, "golden"), (176.0, "golden"),
           (181.5, "rain"),
           (197.0, "rain"), (204.0, "dusk"), (233.0, "dusk"), (240.0, "night"), (258.0, "night"),
           (262.5, "moon"),
           (272.0, "moon"), (277.2, "predawn"), (279.4, "sunrise"), (300.0, "sunrise"),
           (312.0, "day"), (328.0, "blank")]


def hour(t: float) -> Hour:
    return hour_at(t, HOURS_T)


# the layers of the scroll, far to near
FAR = Layer("far", 0.07, 0.03)
FAR2 = Layer("far2", 0.07, 0.03)
MID = Layer("mid", 0.16, 0.08)
SKYLINE = Layer("skyline", 0.22, 0.12)     # the far towers of the night city
HILL = Layer("hill", 0.34, 0.2)
CITY = Layer("city", 0.34, 0.2)            # its near blocks, where the hills were
BANK = Layer("bank", BP)
BANK2 = Layer("bank2", BP)
WATER = Layer("water", 1.0)
NEAR = Layer("near", 1.5)


def abeam(layer: Layer, t: float, sx: float = 1100.0) -> float:
    """The layer's x that is at screen x sx (zoom 1) at time t."""
    return layer.x_at(X(t), sx)
