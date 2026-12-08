
from __future__ import annotations
import math
from bc.book.canvas import MOODS
from bc.book.cast import crowd_look, him, GIRL, MOM
from bc.book.core import A
from bc.book.mini import mini
from bc.book.cat import cat
from bc.book.figure import STAND, HALF_PI, figure
from bc.book.gait import gait, const_speed
from bc.book.pencil import line


def draw(F) -> None:
    F.post.band = 0.0
    F.mood = MOODS["subway"]
    t = F.t
    with F.layer(1.0):
        line(F, A((0, 500), (1920, 500)), 1.4, seed=1, a=0.5)
        for i in range(14):
            lk = crowd_look(i)
            g = gait(t, 100 + i * 130, const_speed(90 + 10 * (i % 3), 0.0), lk, 220, phase=0.37 * i)
            mini(F, g.x, 500, 220, g.pose, lk, seed=i, face=i % 2 == 0)
        line(F, A((0, 950), (1920, 950)), 1.4, seed=2, a=0.5)
        for i, yaw in enumerate((0.0, 0.8, HALF_PI, 2.3, math.pi)):
            mini(F, 200 + i * 160, 950, 300, STAND.but(yaw=yaw), crowd_look(i + 3), seed=i, face=True)
            mini(F, 1000 + i * 120, 950, 150, STAND.but(yaw=yaw), GIRL, seed=i, face=True)
        cat(F, 1750, 950, 130, -1, lean=0.5 + 0.5 * math.sin(t))

