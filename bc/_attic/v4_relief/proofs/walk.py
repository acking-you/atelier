"""Walk proof: the people walking and running on a plain ground, big, with a mark under each
point a foot stands on (the mark must not move while it shows) and the beat's tick at the left.

    python -m bc.still --proof walk --strip 2.0 --n 8 --step 3 --out bc/_review/walk.jpg     # page 0
    ... --strip 102.0 ...                                                                   # page 1
"""
from __future__ import annotations

import numpy as np

from bc.kit.cast import BOY, GRANDMA, PAL17, him
from bc.kit.figure import alive, figure
from bc.kit.gait import BEAT0, BEAT_S, const_speed, gait
from bc.kit.light import LIGHTS
from bc.kit.paint import fill, lin
from bc.kit.stage import Cam

ROWS = (
    # look, height, ground y, speed in heights a second, run, cadence, high
    (BOY, 300.0, 330.0, 0.50, 0.0, 1.0, 1.0),
    (him(26), 320.0, 700.0, 0.56, 0.0, 1.0, 1.0),
    (GRANDMA, 290.0, 1050.0, 0.30, 0.0, 1.0, 0.5),
)
ROWS_B = (
    (him(8, hat=False), 300.0, 330.0, 1.45, 1.0, 2.0, 1.0),
    (him(17), 320.0, 700.0, 0.72, 0.0, 1.5, 1.0),
    (PAL17, 310.0, 1050.0, 0.5, 0.0, 1.0, 1.0),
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
            [L.sky[1], L.sky[3]], None)
        for i, (look, h, gy, v, run, cad, high) in enumerate(rows):
            fill(F.c, np.array([[0, gy], [1920, gy], [1920, gy + 6], [0, gy + 6]]), (0.45, 0.4, 0.33))
            g = gait(t, 0.0, const_speed(v * h), look, h, face=1, run=run, cadence=cad, high=high)
            sh = (g.x // 1400.0) * 1400.0 - 300.0
            figure(F, g.x - sh, gy, h, alive(g.pose, t, seed=i, amt=0.3), look, seed=3 + i)
            for cx in g.contact:
                if cx is not None:
                    xx = cx - sh
                    fill(F.c, np.array([[xx - 3, gy + 10], [xx + 3, gy + 10], [xx + 3, gy + 30], [xx - 3, gy + 30]]),
                         (0.8, 0.2, 0.15))
            k = ((t - BEAT0) / BEAT_S) % 1.0
            fill(F.c, np.array([[20, gy - 40 * (1 - k)], [34, gy - 40 * (1 - k)], [34, gy], [20, gy]]), (0.2, 0.3, 0.6))
