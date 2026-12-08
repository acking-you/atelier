"""Walks and runs on the beat, starting and stopping.

    python -m bc.still --proof walk --strip 1.0 --n 16 --cols 4 --tile 480 --out bc/_review/walk.jpg
    python -m bc.proofs.walk          # the numbers: how far a contact point slides while it bears weight

Rows: the Boy walking (he starts at 0.5 s, stops by 6 s), the Man walking, the Boy running. A
tick under each foot is green while the heel bears weight, red while the toe does.
"""
from __future__ import annotations

import math

import numpy as np

from bc.book.canvas import MOODS
from bc.book.cast import BOY, him
from bc.book.core import A, hexc
from bc.book.figure import HALF_PI, _View, figure, solve
from bc.book.gait import gait, speed_keys
from bc.book.pencil import line

MAN = him(25)
ROWS = [
    (BOY, 300.0, 330.0, speed_keys([(0.5, 0.0), (1.5, 118.0), (4.5, 118.0), (6.0, 0.0)]), 0.0, HALF_PI, 120.0),
    (MAN, 680.0, 420.0, speed_keys([(0.5, 0.0), (1.5, 150.0), (4.5, 150.0), (6.0, 0.0)]), 0.0, HALF_PI, 120.0),
    (BOY, 1000.0, 300.0, speed_keys([(0.5, 0.0), (1.2, 380.0), (5.0, 380.0), (6.0, 0.0)]), 1.0, -HALF_PI, 1700.0),
]


def draw(F) -> None:
    F.post.band = 0.0
    F.mood = MOODS["morning"]
    t = F.t % 7.0
    with F.layer(1.0):
        for i, (look, y, h, dist, run, yaw, x0) in enumerate(ROWS):
            line(F, A((0, y + 2), (1920, y + 1)), 1.6, seed=i + 5, a=0.6)
            g = gait(t, x0, dist, look, h, yaw=yaw, run=run)
            J = solve(look, g.pose)
            V = _View(g.x, y, h, yaw)
            for k, col in (("l", "#3B8F4A"), ("r", "#C2483D")):
                heel, toe = V.pt(J["heel" + k]), V.pt(J["toe" + k])
                on_heel = heel[1] >= toe[1] - 0.5
                xk = heel[0] if on_heel else toe[0]
                line(F, A((xk, y + 10), (xk, y + 34)), 3.0, hexc(col if (g.planted[0 if k == "l" else 1]) else "#BBBBBB"),
                     seed=9, wob=0.0)
            figure(F, g.x, y, h, g.pose, look, seed=3, shadow_a=0.15)


def numbers() -> None:
    """For each row: the largest slide (world units) of the heel while it is down and of the toe while
    it is down, between consecutive frames at 30 fps (a point is down when it is within 0.3 units of
    the lowest it ever gets: the ground under that foot), and the hip's height range."""
    for i, (look, y, h, dist, run, yaw, x0) in enumerate(ROWS):
        rows = []
        for n in range(0, 210):
            t = (n + 0.5) / 30.0
            g = gait(t, x0, dist, look, h, yaw=yaw, run=run)
            J = solve(look, g.pose)
            V = _View(g.x, y, h, yaw)
            rows.append({k: (V.pt(J["heel" + k]), V.pt(J["toe" + k])) for k in "lr"} | {"hip": V.pt(J["pel"])[1]})
        worst = {"heel": 0.0, "toe": 0.0}
        for k in "lr":
            for j, name in ((0, "heel"), (1, "toe")):
                ground = max(r[k][j][1] for r in rows)
                for r0, r1 in zip(rows, rows[1:]):
                    p0, p1 = r0[k][j], r1[k][j]
                    if ground - p0[1] < 0.3 and ground - p1[1] < 0.3:
                        worst[name] = max(worst[name], abs(p1[0] - p0[0]))
        hips = np.asarray([r["hip"] for r in rows])
        print(f"row {i}: heel slide {worst['heel']:.4f}  toe slide {worst['toe']:.4f}  (h {h:.0f})  "
              f"hip y {hips.min():.1f}..{hips.max():.1f}  hip accel max {float(np.max(np.abs(np.diff(hips, 2)))):.2f}")


if __name__ == "__main__":
    numbers()
