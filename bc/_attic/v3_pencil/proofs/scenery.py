"""Scenery proof: a village morning with the Boy walking and Grandma at the gate."""
from __future__ import annotations

from bc.book.canvas import MOODS
from bc.book.cast import BOY, GRANDMA
from bc.book.figure import STAND, figure
from bc.book.gait import gait, speed_keys
from bc.book import world as w

DIST = speed_keys([(0.0, 120.0), (10.0, 120.0)])


def draw(F) -> None:
    F.mood = MOODS[("morning", "golden", "night", "winter")[int(F.t // 10) % 4]]
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 1500, 300, 40, a=0.0 if F.mood.night else 1.0)
        if F.mood.night:
            w.stars(F)
            w.moon(F, 1500, 280, 30)
        w.clouds(F, (300, 900, 1500), 300, 90, seed=2, a=0.0 if F.mood.night else 0.9)
    with F.layer(0.2):
        w.hills(F, 640, 110, seed=1)
    with F.layer(0.45):
        w.hills(F, 700, 50, col=F.mood.mid, seed=4)
        w.tree(F, 300, 700, 220, seed=8)
    with F.layer(0.7):
        w.paddies(F, 700, 790, rows=4, seed=3)
    with F.layer(1.0):
        w.ground(F, 800)
        w.road(F, 800, 860)
        w.house(F, 1350, 800, 380, 210, seed=5, lit=F.mood.night, chimney=0.7, smoke=1.0, lantern=F.mood.night,
                strips=True)
        w.tree(F, 1700, 800, 520, seed=12)
        p0 = w.pole(F, 200, 800, 380, seed=2)
        p1 = w.pole(F, 900, 800, 380, seed=3)
        w.wires(F, [p0, p1, (1920 + 200, p1[1])])
        figure(F, 1250, 845, 300, STAND.but(yaw=-1.2, joy=0.5), GRANDMA, seed=11, shadow_a=0.2)
        g = gait(F.t % 10, 100.0, DIST, BOY, 260.0)
        figure(F, g.x, 845, 260, g.pose.but(joy=0.6), BOY, seed=3, shadow_a=0.2)
        w.grass(F, 870, 0, 1920, seed=4)
        w.dragonfly(F, 700 + 30 * (F.t % 3), 600, 1.2)
        w.kite(F, 1100, 380, 1.0, 1000, 760)
