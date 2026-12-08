"""Walk proof: the figures walking and running, large and at the size they have in the film."""
from __future__ import annotations

import skia

from bc.ink.brush import INK, PAPER, hair
from bc.ink.core import sk
from bc.ink.figure import BOY, ELDER, GIRL, MAN, YOUTH, figure
from bc.ink.gait import const_speed, gait
from bc.ink.paper import paper

ROWS = ((BOY, 0.62, 1.0, 0.0, 1.0), (BOY, 1.5, 2.0, 1.0, 1.0), (MAN, 0.55, 1.0, 0.0, 1.0),
        (ELDER, 0.3, 1.0, 0.0, 0.5), (GIRL, 0.48, 1.0, 0.0, 1.0), (YOUTH, 0.8, 1.5, 0.0, 1.0))


def draw(F) -> None:
    t = F.t
    with F.device() as c:
        c.drawImage(paper(F.w, F.h), 0, 0)
    with F.screen() as c:
        for i, (look, v, cad, run, high) in enumerate(ROWS):
            for h, gy, x0 in ((230.0, 300.0 + 300.0 * (i % 3), 120.0 + 640.0 * (i // 3)),
                              (80.0, 300.0 + 300.0 * (i % 3), 480.0 + 640.0 * (i // 3))):
                g = gait(t, 0.0, const_speed(v * h), look, h, face=1, cadence=cad, run=run,
                         high=high)
                hair(c, [(x0 - 60, gy + 2), (x0 + 260, gy + 2)], 1.0, INK, 0.3)
                figure(c, x0 + (g.x % 200.0), gy, h, g.pose, look, seed=i)
