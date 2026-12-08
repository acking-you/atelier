"""The dog: python -m bc.still --proof dog --strip 1 --step 2 --n 8 --out bc/_review/dog.jpg
Row 1 trotting right, row 2 bounding left beside the running Boy, row 3 standing, sitting, lying."""
from __future__ import annotations

from bc.book.canvas import MOODS
from bc.book.cast import BOY
from bc.book.core import A
from bc.book.dog import dog, dog_gait, dog_lie, dog_sit, dog_stand
from bc.book.figure import HALF_PI, figure
from bc.book.gait import gait, speed_keys
from bc.book.pencil import line

TROT = speed_keys([(0.0, 0.0), (0.6, 160.0), (5.0, 160.0), (6.0, 0.0)])
RUN = speed_keys([(0.0, 380.0), (8.0, 380.0)])


def draw(F) -> None:
    F.post.band = 0.0
    F.mood = MOODS["morning"]
    t = F.t % 7.0
    with F.layer(1.0):
        for y in (330, 680, 1010):
            line(F, A((0, y + 2), (1920, y + 1)), 1.4, seed=y, a=0.5)
        g = dog_gait(t, 200.0, TROT, 150.0, 1)
        dog(F, g.x, 330, 150.0, g.pose, 1)
        b = gait(t, 1700.0, RUN, BOY, 300.0, yaw=-HALF_PI, run=1.0)
        dg = dog_gait(t, 1640.0, RUN, 120.0, -1, run=1.0)
        dog(F, dg.x, 690, 120.0, dg.pose, -1)
        figure(F, b.x, 680, 300.0, b.pose.but(joy=0.8, mopen=0.5), BOY, seed=3, shadow_a=0.15)
        dog(F, 300, 1010, 150.0, dog_stand(), 1)
        dog(F, 800, 1010, 150.0, dog_sit(), 1)
        dog(F, 1300, 1010, 150.0, dog_lie(), -1)
        dog(F, 1700, 1010, 150.0, dog_stand(mouth=1.0, head=0.5), -1)
