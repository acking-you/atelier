"""Acting poses: python -m bc.still --proof acting --t 0 --scale 0.5 --out bc/_review/acting.jpg
Top row: sitting on a bench, sitting on the ground, lying in the grass, kneeling, squatting.
Bottom row: slumped, waving, a big wave facing us, turning round (t drives it), the Man sitting."""
from __future__ import annotations

import math

from bc.book import world as w
from bc.book.act import alive, crouch, kneel, lie_back, sit, sit_ground, slump, turn, wave_arm
from bc.book.canvas import MOODS
from bc.book.cast import BOY, GRANDMA, MOM, him
from bc.book.core import A
from bc.book.figure import HALF_PI, STAND, figure
from bc.book.pencil import line

MAN = him(25)


def draw(F) -> None:
    F.post.band = 0.0
    F.mood = MOODS["morning"]
    t = F.t
    with F.layer(1.0):
        for y in (480, 980):
            line(F, A((40, y + 3), (1880, y + 1)), 1.4, seed=int(y), a=0.5)
        h = 330
        # bench
        w.box(F, 110, 480 - 0.52 * 0.42 * h, 330, 480 - 0.52 * 0.42 * h + 14, "#9C7A5A", seed=4)
        figure(F, 200, 480, h, alive(sit(BOY), t, 3), BOY, seed=3, shadow_a=0.15)
        figure(F, 520, 480, h, alive(sit_ground(BOY), t, 4), BOY, seed=3, shadow_a=0.15)
        figure(F, 900, 480, h, lie_back(BOY, reach=0.5 + 0.5 * math.sin(t)).but(eye=0.0, joy=0.4, mouth=0.6), BOY, seed=3, shadow_a=0.15)
        figure(F, 1300, 480, 400, alive(kneel(MOM, open_arms=0.7), t, 5), MOM, seed=13, shadow_a=0.15)
        figure(F, 1650, 480, 400, alive(crouch(GRANDMA, 0.8), t, 6), GRANDMA, seed=11, shadow_a=0.15)
        figure(F, 160, 980, h, alive(slump(STAND), t, 7), BOY, seed=3, shadow_a=0.15)
        figure(F, 480, 980, h, alive(STAND.but(rh=wave_arm(t, side_on=True), joy=0.7, mouth=0.6), t, 8), BOY, seed=3,
               shadow_a=0.15)
        figure(F, 800, 980, h, STAND.but(yaw=0.0, lh=wave_arm(t, big=True), joy=1.0, mopen=0.6), BOY,
               seed=3, shadow_a=0.15)
        u = t % 3.0
        figure(F, 1150, 980, h, turn(u, 0.5, 1.5, HALF_PI, -HALF_PI, BOY), BOY, seed=3, shadow_a=0.15)
        w.box(F, 1420, 980 - 0.5 * 0.47 * 440, 1700, 980 - 0.5 * 0.47 * 440 + 14, "#9C7A5A", seed=5)
        figure(F, 1560, 980, 440, alive(sit(MAN, seat=0.5, hands="lap"), t, 9), MAN, seed=3, shadow_a=0.15)
        _ = math
