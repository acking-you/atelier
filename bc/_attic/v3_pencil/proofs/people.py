"""The cast turning round: python -m bc.still --proof people --t 0 --scale 1 --out bc/_review/people.jpg
Each row one person, each column a turn (front, three-quarter, profile, three-quarter back, back)."""
from __future__ import annotations

import math

from bc.book.canvas import MOODS
from bc.book.cast import BOY, DAD, GIRL, GRANDMA, MOM, PAL, him
from bc.book.core import A
from bc.book.figure import STAND, figure
from bc.book.pencil import line

ROWS = [BOY, him(15), him(20), him(25), GRANDMA, MOM, DAD, PAL, GIRL]
YAWS = [0.0, math.pi / 4, math.pi / 2, 3 * math.pi / 4, math.pi, -math.pi / 2]


def draw(F) -> None:
    F.post.band = 0.0
    F.mood = MOODS["morning"]
    page = int(F.t) % 3
    rows = ROWS[page * 3:page * 3 + 3]
    with F.layer(1.0):
        for r, look in enumerate(rows):
            y = 330 + r * 350
            line(F, A((40, y + 4), (1880, y + 2)), 1.4, seed=r + 1, a=0.5)
            h = 300 if look.heads > 5 else 240
            for c, yaw in enumerate(YAWS):
                x = 190 + c * 300
                figure(F, x, y, h, STAND.but(yaw=yaw, mouth=0.4), look, seed=3 + r, shadow_a=0.18)
