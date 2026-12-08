"""Look proof: the road end at an hour (t picks the light), every layer of the village set, with
Grandma and the Boy. python -m bc.still --proof look --t 0 --scale 1 --out bc/_review/look.jpg"""
from __future__ import annotations

from bc.kit import build, fx, nature
from bc.kit.cast import BOY, GRANDMA
from bc.kit.core import hexc, mix, shade
from bc.kit.figure import STAND, alive, figure, wave
from bc.kit.gait import const_speed, gait
from bc.kit.light import LIGHTS
from bc.kit.stage import Cam, band

KEYS = ("dawn", "morning", "golden", "sunset", "night", "mist", "noon", "dusk")


def draw(F) -> None:
    L = LIGHTS[KEYS[int(F.t) % len(KEYS)]]
    F.light = L
    F.cam = Cam(960.0, 540.0, 1.0)
    t = F.t
    left = L.dir[0] < 0
    sx, sy = (330.0, 560.0) if left else (1620.0, 540.0)
    with F.layer(0.0):
        nature.sky(F, -200.0, 660.0, L)
        if L.night > 0.3:
            nature.stars(F, 220, -100, 2100, -100, 600, a=L.night, seed=4)
        nature.sun(F, sx, sy, 26.0, L)
        nature.clouds(F, [(520, 330, 620, 190, "cumulus", 3), (1380, 260, 760, 230, "cumulus", 5),
                          (1000, 470, 620, 80, "bank", 8), (140, 180, 520, 150, "cumulus", 13),
                          (1780, 460, 420, 90, "bank", 21)], L, drift=3.0)
    far = shade(mix(L.sky[1], L.haze, 0.45), -0.05)
    near = shade(mix(L.sky[0], L.haze, 0.3), -0.12)
    with F.layer(0.04):
        band(F, "m1", -2000, 5000, 280, 720, nature.mountains(L, 668.0, 290.0, 1, far, wl=900.0), relief=True,
             fog=0.5, paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
    with F.layer(0.1):
        band(F, "m2", -2000, 5000, 380, 740, nature.mountains(L, 684.0, 190.0, 2, near, wl=600.0, sharp=0.45), relief=True,
             fog=0.3, paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
        nature.mist(F, 690.0, 26.0, a=0.5, seed=2)
    with F.layer(0.2):
        band(F, "h1", -2000, 5000, 560, 760, nature.hills(L, 724.0, 86.0, 3, hexc("#4E7A4A"), wood=hexc("#41744A")), relief=True,
             fog=0.22, paint=1.2)
    with F.layer(0.32):
        for i, x in enumerate((230.0, 520.0, 1250.0, 1560.0)):
            F.blit(build.house(F, 150.0, 92.0, L, seed=40 + i, lit=0.9 * L.night, fog=0.18, windows=(0.25, 0.75)), x, 742.0)
            F.blit(nature.tree(F, "round", 110.0, 60 + i, L, fog=0.18), x + 96.0, 744.0)
    with F.layer(0.5):
        band(F, "p1", -2000, 6000, 712, 880, nature.paddies(L, 722.0, 868.0, 4), relief=True, paint=0.8, ao=0.5, shadow=0.4)
        nature.mist(F, 734.0, 18.0, a=0.4, seed=5)
    with F.layer(0.8):
        F.blit(build.house(F, 380.0, 230.0, L, seed=7, lit=L.night), 420.0, 866.0)
        F.blit(nature.tree(F, "camphor", 560.0, 4, L), 760.0, 870.0, skew=nature.sway(t, 4, 0.006))
        F.blit(nature.bush(F, 150.0, 70.0, 5, L, flowers="#F0E6C0"), 640.0, 872.0)
    with F.layer(1.0):
        band(F, "g1", -2000, 6000, 820, 1100, nature.ground(L, 868.0, 46.0, 6), relief=True, paint=0.7)
        F.blit(build.bus_stop(F, 250.0, L), 1320.0, 880.0)
        F.blit(build.boulder(F, 80.0, 44.0, L, seed=3, moss="#6E8A4A"), 1400.0, 892.0)
        figure(F, 1180.0, 886.0, 206.0, alive(STAND.but(yaw=1.57, rh=wave(t, 1.0, rate=0.0)), t, 5), GRANDMA, seed=5)
        g = gait(t + 2.0, 1300.0, const_speed(90.0), BOY, 172.0, face=1, cadence=2.0, run=1.0)
        figure(F, 1500.0 + (g.x - 1300.0) % 200.0, 886.0, 172.0, g.pose, BOY, seed=3)
    with F.layer(1.35):
        band(F, "f1", -2000, 6000, 880, 1300, nature.fringe(L, 1110.0, 200.0, 7), relief=True, paint=1.0, rim=1.6)
    with F.screen():
        fx.rays(F, sx, sy, L, n=9, a=0.14 * (1.0 - L.night))
        fx.motes(F, 80, (0, 300, 1920, 1000), L, a=0.5, seed=3)
