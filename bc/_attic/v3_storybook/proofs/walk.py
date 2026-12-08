"""Walk proof: the people walking and running on a plain ground, big, with a mark under each foot
that carries weight (the mark must not move while it shows) and the beat's tick along the top.

    python -m bc.still --proof walk --strip 2.0 --n 8 --step 3 --out bc/_review/walk.jpg
"""
from __future__ import annotations

import numpy as np

from bc.kit.body import figure
from bc.kit.canvas import Cam
from bc.kit.cast import BOY, GRANDMA, him
from bc.kit.light import LIGHTS
from bc.kit.paint import fill, lin
from bc.kit.rig import BEAT0, BEAT_S, HALF_PI, alive, const_speed, gait

ROWS = (
    # look, height, ground y, speed in heights a second, run, cadence (steps a beat)
    (BOY, 300.0, 330.0, 0.76, 0.0, 1.0),
    (him(25), 330.0, 700.0, 0.68, 0.0, 1.0),
    (GRANDMA, 290.0, 1050.0, 0.40, 0.0, 1.0),
)
ROWS_B = (
    (BOY, 300.0, 330.0, 1.9, 1.0, 2.0),
    (him(17), 330.0, 700.0, 0.92, 0.0, 1.5),
    (him(20), 330.0, 1050.0, 0.68, 0.0, 1.0),
)


def draw(F) -> None:
    t = F.t
    L = LIGHTS["morning"]
    F.light = L
    F.cam = Cam()
    rows = ROWS_B if t >= 100.0 else ROWS
    t = t % 100.0
    with F.layer(1.0):
        lin(F.c, np.array([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]), (0, 0), (0, 1080),
            [L.sky[1], L.sky[2]], None)
        for i, (look, h, gy, v, run, cad) in enumerate(rows):
            fill(F.c, np.array([[0, gy], [1920, gy], [1920, gy + 6], [0, gy + 6]]), (0.45, 0.4, 0.33))
            dist = const_speed(v * h, 0.0)
            g = gait(t, 0.0, dist, look, h, yaw=HALF_PI, run=run, cadence=cad / BEAT_S)
            x = 300.0 + (g.x % 1400.0)
            P = alive(g.pose, t, seed=i, amt=0.4)
            figure(F, x, gy, h, P, look, seed=3 + i)
            for fx_, on in zip(g.feet, g.planted):
                if on:
                    xx = 300.0 + (fx_ % 1400.0)
                    fill(F.c, np.array([[xx - 3, gy + 10], [xx + 3, gy + 10], [xx + 3, gy + 30],
                                        [xx - 3, gy + 30]]), (0.8, 0.2, 0.15))
            # the beat: a tick that is tall on the beat
            k = ((t - BEAT0) / BEAT_S) % 1.0
            fill(F.c, np.array([[20, gy - 40 * (1 - k)], [34, gy - 40 * (1 - k)], [34, gy], [20, gy]]),
                 (0.2, 0.3, 0.6))
