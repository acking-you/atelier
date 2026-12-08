"""The cast turning round in the light: python -m bc.still --proof people --t 0 --scale 1 --out x.jpg
Each row one person, each column a turn (front, three-quarter, profile, three-quarter back, back,
profile left); t picks the page of three people, t's fraction the light."""
from __future__ import annotations

import math

import numpy as np

from bc.kit.body import figure
from bc.kit.canvas import Cam
from bc.kit.cast import BOY, CHILD, DAD, GIRL, GRANDMA, MOM, PAL, him
from bc.kit.light import LIGHTS
from bc.kit.paint import lin
from bc.kit.rig import STAND

ROWS = [BOY, him(15), him(20), him(25), GRANDMA, MOM, DAD, PAL, GIRL, CHILD]
YAWS = [0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi, -math.pi / 2]
LIGHT_KEYS = ("dawn", "morning", "golden", "night")


def draw(F) -> None:
    page = int(F.t) % 4
    F.light = LIGHTS[LIGHT_KEYS[int(round((F.t % 1.0) * 10)) % 4]]
    F.cam = Cam()
    L = F.light
    with F.layer(1.0):
        lin(F.c, np.array([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]), (0, 0), (0, 1080),
            [L.sky[0], L.sky[1], L.sky[2], (0.42, 0.38, 0.32)], [0.0, 0.4, 0.62, 0.63])
        rows = ROWS[page * 3:page * 3 + 3]
        for r, look in enumerate(rows):
            y = 330 + r * 350
            h = 300 if look.heads > 5 else 240
            for col, yaw in enumerate(YAWS):
                x = 190 + col * 300
                figure(F, x, y, h, STAND.but(yaw=yaw, mouth=0.4), look, seed=3 + r)
