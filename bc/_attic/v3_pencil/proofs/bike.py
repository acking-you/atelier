"""Cycling: python -m bc.still --proof bike --strip 1 --step 3 --n 8 --out bc/_review/bike.jpg
The teen riding right, sitting; the Pal riding left; the student standing on the pedals."""
from __future__ import annotations

from bc.book.bike import WHEEL_R, crank_angle, cyclist
from bc.book.canvas import MOODS
from bc.book.cast import PAL, him
from bc.book.core import A
from bc.book.pencil import line

TEEN, STUDENT = him(15), him(20)


def draw(F) -> None:
    F.post.band = 0.0
    F.mood = MOODS["golden"]
    t = F.t
    with F.layer(1.0):
        for y in (330, 680, 1030):
            line(F, A((0, y + 2), (1920, y + 1)), 1.4, seed=y, a=0.5)
        v = 300.0
        d = v * t
        h = 300.0
        x = 200 + d % 1500
        cyclist(F, x, 330, h, TEEN, crank_angle(t, 1.0), d / (WHEEL_R * h), 1)
        cyclist(F, 1700 - d % 1500, 680, h, PAL, crank_angle(t, 1.0, 0.3), d / (WHEEL_R * h), -1, col="#B5523E")
        cyclist(F, 300 + (d * 1.2) % 1400, 1030, 340, STUDENT, crank_angle(t, 1.5), d * 1.2 / (WHEEL_R * 340), 1,
                stand=1.0)
