"""The village set, side on: the sky over the valley, two ranges of mountains, the wood along
the river, the far roofs of the village, the paddies, the ridge path, the camphor tree at the
village entrance and the tall grass in front. Every layer takes the light and the season, so the
same place serves the opening, the parting, the seasons, the growing walk and the end.

    v = Valley(L, "summer")
    v.back(F)                      # sky to paddies (layers 0 to 0.45)
    with F.layer(1.0):
        v.path(F)                  # the ridge path and what stands on it
        ... the people ...
    v.front(F)                     # the grass in front (layer 1.35) and the light in the air

World units of layer 1 are 1080p pixels at zoom 1; the path's back edge is at PATH_Y and people
stand at FEET_Y.
"""
from __future__ import annotations

import numpy as np

from bc.kit import flora, fx, sky
from bc.kit import terrain as tr
from bc.kit.build import house
from bc.kit.core import hexc, mix, rnd, shade
from bc.kit.land import mist_band
from bc.kit.paint import fill
from bc.kit.stage import band

PATH_Y = 868.0
FEET_Y = 884.0

SEASON = {
    "summer": dict(rice="#5F8E46", water="#7C8AA0", wet=0.5, gold=0.0, grass="#58823E",
                   fringe="#2E5A34", earth="#8C7560", leaf=None, bare=False, wood="#3F6A58",
                   far_leaf=None),
    "autumn": dict(rice="#B39A4C", water="#8C8A90", wet=0.12, gold=0.7, grass="#8A8A48",
                   fringe="#4E5A2E", earth="#8E7458", leaf="#C98F3C", bare=False, wood="#6A6A40",
                   far_leaf="#B5873E"),
    "winter": dict(rice="#8C8070", water="#A9B4C2", wet=0.3, gold=0.0, grass="#7A7A62",
                   fringe="#4A4E44", earth="#8A7A6A", leaf=None, bare=True, wood="#5A6058",
                   far_leaf=None),
    "spring": dict(rice="#7DAA52", water="#8A9CB4", wet=1.0, gold=0.0, grass="#6E9A48",
                   fringe="#3A6A3A", earth="#8C7560", leaf="#7FB05A", bare=False, wood="#4E7A50",
                   far_leaf=None),
}


def range_cols(L) -> tuple:
    """The two ranges' colours in a light: the far one lost in the air, the near one deeper."""
    far = shade(mix(L.sky[0], L.haze, 0.5), -0.06)
    near = shade(mix(L.sky[0], L.haze, 0.3), -0.14)
    return far, near


class Valley:
    """The valley in one light and one season."""

    def __init__(self, L, season: str = "summer", sun=(330.0, 610.0), sun_r: float = 24.0,
                 clouds=None, village=(-200.0, 900.0), camphor: float | None = 1660.0,
                 trees=(300.0, 1150.0, 2100.0, 3300.0, 4300.0), path_x=(-4000.0, 14000.0),
                 sun_a: float = 1.0, stars: float = 0.0):
        self.L, self.season, self.S = L, season, SEASON[season]
        self.sun, self.sun_r, self.sun_a = sun, sun_r, sun_a
        self.clouds = clouds if clouds is not None else [
            (470, 360, 900, 170, "stratus", 3), (1330, 250, 1100, 210, "stratus", 5),
            (1760, 470, 640, 120, "stratus", 8), (900, 520, 520, 90, "stratus", 11),
            (120, 220, 800, 170, "stratus", 13), (1560, 120, 700, 150, "cumulus", 17)]
        self.village, self.camphor, self.trees, self.path_x = village, camphor, trees, path_x
        self.stars = stars
        self.key = (L, season)

    # -- layers 0 to 0.45 ---------------------------------------------------------------------
    def back(self, F, cloud_drift: float = 3.0, cloud_kw=None) -> None:
        L, S = self.L, self.S
        F.light = L
        with F.layer(0.0):
            sky.sky_wash(F, -900.0, 650.0, L)
            fill(F.c, np.array([[-3000, 640], [5000, 640], [5000, 2200], [-3000, 2200]]), L.sky[2])
            if self.stars > 0:
                sky.stars(F, 160, -200, 2200, -800, 520, a=self.stars, seed=4)
            if self.sun is not None:
                sky.sun(F, self.sun[0], self.sun[1], self.sun_r, L, a=self.sun_a)
            sky.clouds(F, self.clouds, L, lx=-0.75 if L.side < 0 else 0.75, ly=0.65,
                       drift=cloud_drift, **(cloud_kw or {}))
        far, near = range_cols(L)
        snow = 0.35 if self.season == "winter" else 0.0
        with F.layer(0.04):
            band(F, ("vr1",) + self.key, -6000, 9000, 300, 700,
                 tr.range_(L, 655.0, 250.0, 1, far, wl=900.0, sharp=0.65, haze=0.5, light_k=0.9,
                           snow=snow))
        with F.layer(0.1):
            band(F, ("vr2",) + self.key, -6000, 9000, 380, 720,
                 tr.range_(L, 672.0, 170.0, 2, near, wl=600.0, sharp=0.5, haze=0.3))
        with F.layer(0.2):
            mist_band(F, 676.0, 30.0, mix(L.haze, (1, 1, 1), 0.2), 0.6, seed=3)
            band(F, ("vf1",) + self.key, -6000, 9000, 560, 740,
                 tr.forest(L, 712.0, 70.0, 3, hexc(S["wood"]), size=22.0, top_wl=420.0,
                           haze=0.35, autumn=hexc(S["far_leaf"]) if S["far_leaf"] else None))
        if self.village is not None:
            with F.layer(0.3):
                self._village(F)
        with F.layer(0.45):
            band(F, ("vm1",) + self.key, -6000, 12000, 700, 880,
                 tr.meadow(L, 712.0, 862.0, 4, hexc(S["rice"]), water=hexc(S["water"]), rows=11,
                           gold=S["gold"], wet=S["wet"]))
            # under the paddies' near edge: so a zoom never shows the sky between them and the path
            fill(F.c, np.array([[-6000, 856], [12000, 856], [12000, 1400], [-6000, 1400]]),
                 shade(hexc(S["rice"]), -0.25))
            tr.wind_light(F, 712.0, 862.0, 0.08 if self.season != "winter" else 0.04)
            mist_band(F, 722.0, 22.0, mix(L.haze, (1, 1, 1), 0.3), 0.45, seed=5)
            for i, x in enumerate(self.trees):
                self.tree(F, "round", 120.0 + 50.0 * rnd(20 + i, 1), x, 760.0, 20 + i, 0.012)

    def tree(self, F, kind, H, x, y, seed, amp=0.01, lean=0.0, a=1.0):
        S = self.S
        spr = flora.tree(F, kind, H, seed=seed, L=self.L,
                         leaf=S["leaf"] if (S["leaf"] and kind != "camphor") else None,
                         bare=S["bare"] and kind != "camphor", lean=lean,
                         blossom=0.5 if (self.season == "spring" and kind != "camphor") else 0.0)
        F.blit(spr, x, y, a, skew=flora.sway(F.t, seed, amp))

    def _village(self, F) -> None:
        """The village's roofs on the slope at the foot of the wood, a few trees between them."""
        L = self.L
        x0, x1 = self.village
        n = 7
        for i in range(n):
            u = i / (n - 1)
            x = x0 + (x1 - x0) * u + 50.0 * (rnd(60, i) - 0.5)
            w = 120.0 + 60.0 * rnd(61, i)
            hh = 52.0 + 18.0 * rnd(62, i)
            y = 736.0 + 14.0 * rnd(63, i)
            spr = house(F, w, hh, L, seed=70 + i, lights=1.0 if rnd(64, i) < 0.7 else 0.0,
                        fog=0.35, chimney=0.75 if rnd(65, i) < 0.6 else None, windows=2)
            F.blit(spr, x, y)
            if i % 2 == 0:
                self.tree(F, "round", 90.0 + 30.0 * rnd(66, i), x + w * 0.7, y + 4.0, 90 + i,
                          0.01)

    # -- layer 1 --------------------------------------------------------------------------------
    def path(self, F, camphor_a: float = 1.0) -> None:
        L, S = self.L, self.S
        band(F, ("vg1",) + self.key, self.path_x[0], self.path_x[1], 800, 1080,
             tr.ground(L, PATH_Y, 44.0, 6, hexc(S["earth"]), hexc(S["grass"]), below=180.0,
                       wet=0.3 if self.season == "winter" else 0.0))
        if self.camphor is not None and camphor_a > 0:
            spr = flora.tree(F, "camphor", 560.0, seed=4, L=L)
            F.blit(spr, self.camphor, 872.0, camphor_a, skew=flora.sway(F.t, 4, 0.006))

    # -- layer 1.35 and the air ---------------------------------------------------------------
    def front(self, F, gap=None, motes: float = 0.5, rays: float = 0.12) -> None:
        L, S = self.L, self.S
        with F.layer(1.35):
            band(F, ("vfr",) + self.key + (gap,), -6000, 20000, 900, 1080,
                 tr.fringe(L, 1100.0, 190.0, 7, hexc(S["fringe"]), gap=gap))
        with F.screen():
            if rays > 0 and self.sun is not None:
                fx.rays(F, self.sun[0], self.sun[1], L, n=8, a=rays)
            if motes > 0:
                fx.motes(F, 90, (0, 300, 1920, 1000), L, a=motes, seed=3)

