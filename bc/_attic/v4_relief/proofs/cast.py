"""The cast turning round in a light: python -m bc.still --proof cast --t 0 --scale 1 --out x.jpg
Each row one person, each column a turn (front, three-quarter, profile, three-quarter back, back,
profile left); t picks the page of three people, t's first decimal the light."""
from __future__ import annotations

import math

import numpy as np

from bc.kit.cast import BOY, GIRL, GRANDMA, GRANDMA_OLD, PAL, PAL17, ROOM_A, ROOM_B, crowd_look, him
from bc.kit.figure import STAND, figure
from bc.kit.light import LIGHTS
from bc.kit.paint import lin
from bc.kit.stage import Cam

ROWS = [BOY, him(13), him(17), him(20), him(26), GRANDMA, GRANDMA_OLD, PAL, PAL17, GIRL, ROOM_A, ROOM_B,
        crowd_look(1), crowd_look(2), crowd_look(4)]
YAWS = [0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi, -math.pi / 2]
LIGHT_KEYS = ("morning", "dawn", "golden", "night", "sunset", "tubes", "lamp", "mist", "noon", "june")


def draw(F) -> None:
    page = int(F.t) % 5
    L = LIGHTS[LIGHT_KEYS[int(round((F.t % 1.0) * 10)) % len(LIGHT_KEYS)]]
    F.light = L
    F.cam = Cam()
    with F.layer(1.0):
        lin(F.c, np.array([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]), (0, 0), (0, 1080),
            [L.sky[0], L.sky[1], L.sky[2], L.sky[3], (0.5, 0.44, 0.36), (0.42, 0.36, 0.3)],
            [0.0, 0.3, 0.5, 0.62, 0.63, 1.0])
        rows = ROWS[page * 3:page * 3 + 3]
        for r, look in enumerate(rows):
            y = 345 + r * 350
            h = 300 if look.heads > 4.3 else 250
            for col, yaw in enumerate(YAWS):
                x = 190 + col * 300
                figure(F, x, y, h, STAND.but(yaw=yaw), look, seed=3 + r)
