"""Look proof: one composed picture of the scroll (the village pier) at an hour picked by t
(0 dawn, 1 morning, 2 golden, 3 dusk, 4 night).

    python -m bc.still --proof look --t 1 --scale 1 --out bc/_review/look.jpg
"""
from __future__ import annotations

import math

import numpy as np
import skia

from bc.ink import land, things
from bc.ink.brush import INDIGO, INK, PAPER, STONE_GREEN, VERMILION, blur, hair, stroke
from bc.ink.core import mix, rnd, sk
from bc.ink.figure import BOY, CHILD, ELDER, STAND, figure, sit, wave
from bc.ink.paper import HOURS, grade, paper, veil

KEYS = ("dawn", "morning", "golden", "dusk", "night")
WATER = 668.0


def bank(c) -> None:
    land.terraces(c, 60, 760, 632, 70, seed=3)
    land.shore(c, -60, 2000, 640, seed=2)
    land.willow(c, 430, 642, 250, seed=4)
    land.blossom(c, 690, 640, 150, seed=5)
    land.house(c, 1210, 640, 150, 96, seed=6)
    land.house(c, 1340, 636, 110, 74, seed=7, door=False)
    land.pine(c, 1530, 640, 230, seed=8)
    land.leafy(c, 1700, 640, 170, seed=9)
    land.bamboo(c, 1120, 640, 120, seed=11)
    land.pier(c, 930, 1090, 648, seed=10)
    land.stones(c, 320, 646, 90, seed=12)


def draw(F) -> None:
    hr = HOURS[KEYS[int(F.t) % len(KEYS)]]
    t = F.t
    pimg = paper(F.w, F.h)
    with F.device() as c:
        c.drawImage(pimg, 0, 0)
    with F.screen() as c:
        land.mountain(c, -100, 2100, 600, 360, seed=3, col=mix(INDIGO, PAPER, 0.25), a=0.34, wl=900,
                      cun=0.15)
        land.mountain(c, -100, 2100, 618, 240, seed=5, col=mix(INDIGO, STONE_GREEN, 0.35), a=0.5,
                      wl=520, cun=0.6, pines=0.25)
        for i in range(9):                                 # mist lying at the mountains' feet
            x = -100 + 260 * i + 80 * rnd(1, i)
            p = skia.Paint(AntiAlias=True, Color=sk(PAPER, 0.5 * hr.mist), MaskFilter=blur(26.0))
            c.drawOval(skia.Rect.MakeLTRB(x - 240, 560 + 20 * rnd(2, i), x + 240,
                                          628 + 10 * rnd(3, i)), p)
        bank(c)
        # the far shore again in the water
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(0, WATER - 14, 1920, 1080))
        c.saveLayer(None, skia.Paint(Alphaf=0.2))
        c.translate(0, WATER - 14)
        c.scale(1.0, -0.55)
        c.translate(0, -(WATER - 14))
        bank(c)
        c.restore()
        c.restore()
        for i in range(16):                                # the water: a few long thin strokes
            y = 700 + 330 * rnd(5, i) ** 1.2
            x = 1920 * rnd(6, i)
            ln = 120 + 360 * rnd(7, i)
            stroke(c, [(x, y), (x + ln * 0.3, y + 2.5 * (rnd(10, i) - 0.5) * 2),
                       (x + ln * 0.65, y + 2.0 * (rnd(11, i) - 0.5) * 2), (x + ln, y + 1)],
                   1.4 + 2.2 * rnd(8, i), mix(INDIGO, INK, 0.4), a=0.14 + 0.2 * rnd(9, i), seed=i,
                   dry=0.85, press=0.25, lift=0.6, tip=0.05)
        # people: the old woman on the pier, the boy with the kite on the shore, a child in the boat
        figure(c, 1005, 646, 84, STAND.but(face=1, rh=wave(t, 1.0, rate=0.0)), ELDER, seed=1)
        J = figure(c, 1420, 640, 72, STAND.but(face=1, rh=(0.5, 0.35, 0.0), hp=-0.3), BOY, seed=2)
        bx, by = 800, 842
        things.boat(c, bx, by, 250, seed=3, tilt=-0.01)
        figure(c, bx - 6, by - 18, 76, sit(CHILD, seat=0.3, feet=0.5).but(face=1), CHILD, seed=4)
        hair(c, [(bx - 150, by + 8), (bx + 150, by + 8)], 1.0, mix(INDIGO, INK, 0.4), 0.25)
    with F.device() as c:
        veil(c, pimg, F.w, F.h, left=150 * F.scale, right=230 * F.scale)
        grade(c, F.w, F.h, hr)
    with F.screen() as c:
        if hr.night < 0.5:
            things.sun(c, 1560, 250, 34, a=0.85)
        else:
            things.moon(c, 1560, 230, 30)
        kx, ky = 1640, 330 + 8 * math.sin(t * 1.3)
        things.string(c, J["hand"], (kx, ky), 0.08, a=0.55)
        things.kite(c, kx, ky, 46, 0.35, t, wind=(1.0, 0.15))
        things.seal(c, 214, 372, 40)
