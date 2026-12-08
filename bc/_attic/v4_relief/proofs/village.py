"""Village proof: the road-end frame in a season and a light, with the people; t picks the
variant (0 summer morning, 1 spring, 2 autumn, 3 winter mist, 4 the New Year wait, 5 the yard at dawn)."""
from __future__ import annotations

import math

from bc.kit.cast import BOY, GRANDMA, HEIGHT
from bc.kit.dog import dog, dog_gait, dog_sit
from bc.kit.figure import figure
from bc.kit.gait import const_speed, gait
from bc.kit.light import LIGHTS
from bc.kit.stage import Cam
from bc.scenes import _village as V
from bc.scenes._common import FEET_Y

VAR = (("morning", "summer"), ("morning", "spring"), ("golden", "autumn"), ("mist", "winter"))


def draw(F) -> None:
    k = int(F.t) % 6
    t = F.t
    if k == 4:
        F.t = 170.0 + (t % 1.0) * 3.0
        V.newyear_wait(F)
        return
    if k == 5:
        L = LIGHTS["dawn"]
        v = V.Valley(L, "summer")
        F.cam = Cam(V.HOUSE_X + 250.0, 540.0, 1.0)
        v.back(F)
        with F.layer(1.0):
            v.ground(F, door_open=1.0, stool=True)
            figure(F, V.DOOR_X + 60.0, FEET_Y, HEIGHT["grandma"], V.grandma_pose(t), GRANDMA, seed=5)
            figure(F, V.DOOR_X + 150.0, FEET_Y, HEIGHT["boy"], V.grandma_pose(t, 0.0).but(yaw=-math.pi / 2), BOY, seed=3)
            dog(F, V.DOOR_X + 250.0, FEET_Y, 46.0, dog_sit(), face=-1)
        v.front(F)
        return
    L = LIGHTS[VAR[k][0]]
    v = V.Valley(L, VAR[k][1])
    F.cam = V.road_end_cam()
    v.back(F)
    with F.layer(1.0):
        v.ground(F)
        figure(F, V.GRANDMA_X, FEET_Y, HEIGHT["grandma"], V.grandma_pose(t, 1.0), GRANDMA, seed=5)
        g = gait(2.0 + (t % 1.0) * 2.0, V.GRANDMA_X + 300.0, const_speed(250.0), BOY, HEIGHT["boy"], cadence=2.0, run=1.0)
        figure(F, g.x, FEET_Y, HEIGHT["boy"], g.pose, BOY, seed=3)
        dg = dog_gait(2.0 + (t % 1.0) * 2.0, V.GRANDMA_X + 420.0, const_speed(250.0), 46.0, cadence=2.0)
        dog(F, dg.x, FEET_Y, 46.0, dg.pose)
    v.front(F)
