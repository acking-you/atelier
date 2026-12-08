"""The village set, side on: the sky over the valley, two ranges of mountains, wooded hills, the
far roofs of the village, the paddies, and along the ground people walk on, from left to right:
Grandma's house and its yard (HOUSE_X), the camphor tree (TREE_X), the ridge path, and the road
end (GRANDMA_X where she stands, the bus stop's pole and a stone), where the path meets the road
that leaves the valley to the right.

    v = Valley(LIGHTS["dawn"], "summer")
    v.back(F)                      # sky to paddies
    with F.layer(1.0):
        v.ground(F)                # the ground and what stands on it
        ... the people ...
    v.front(F)                     # the grass in front of the lens and the light in the air

Every layer takes the light and the season, so the same place serves every visit. A Valley's
light must be one of a few fixed Lights (sprites are painted once per light): change the light
across a dissolve (bc.scenes._util.relight), never a little every frame.
"""
from __future__ import annotations

import math

from bc.kit import build, fx, nature, props
from bc.kit.cast import GRANDMA, HEIGHT
from bc.kit.core import clamp, hexc, mix, rnd, shade, smooth
from bc.kit.figure import STAND, alive, figure, wave
from bc.kit.light import LIGHTS
from bc.kit.paint import ADD, SCREEN, glow
from bc.kit.stage import Cam, band
from bc.kit.vehicle import bus

from ._common import FEET_Y

HOUSE_X = 1700.0           # the middle of the house
DOOR_X = HOUSE_X - 190.0 + 380.0 * 0.42   # the door's middle
TREE_X = 2080.0            # the camphor tree
ROAD_X = 2880.0            # where the ridge path meets the road
GRANDMA_X = 2616.0         # where she stands at the road end
POLE_X = 3080.0            # the bus stop
STONE_X = 3190.0
RE_CAM = 3000.0            # the camera of the road-end frame
PATH_Y = 868.0

SEASON = {
    "summer": dict(rice="#6A9A48", gold=0.0, wet=0.5, bare=False, grass="#5E8C40", fringe="#2F5A32", wood="#41744A",
                   leaf=None, blossom=None, tree_bare=False, hill="#4E7A4A"),
    "spring": dict(rice="#86B25A", gold=0.0, wet=0.9, bare=False, grass="#74A04C", fringe="#3A6A3A", wood="#5A8A52",
                   leaf="#7FB05A", blossom="#F6C9D2", tree_bare=False, hill="#5E8E54"),
    "autumn": dict(rice="#B9A04A", gold=0.8, wet=0.1, bare=False, grass="#8E8A48", fringe="#4E5A2E", wood="#7A7A40",
                   leaf="#C98F3C", blossom=None, tree_bare=False, hill="#7A8048"),
    "winter": dict(rice="#8A7A5A", gold=0.0, wet=0.3, bare=True, grass="#847E5A", fringe="#4A4E40", wood="#5A6058",
                   leaf=None, blossom=None, tree_bare=True, hill="#6A7058"),
}

CLOUDS = [(520, 330, 620, 190, "cumulus", 3), (1380, 260, 760, 230, "cumulus", 5), (1000, 470, 620, 80, "bank", 8),
          (140, 180, 520, 150, "cumulus", 13), (1780, 460, 420, 90, "bank", 21)]


class Valley:
    """The valley in one light and one season."""

    def __init__(self, L, season: str = "summer", sun=None, sun_r: float = 26.0, clouds=None, stars: float | None = None,
                 moon=None, camphor: bool = True):
        self.L, self.season, self.S = L, season, SEASON[season]
        left = L.dir[0] < 0
        self.sun = sun if sun is not None else ((330.0, 560.0) if left else (1620.0, 540.0))
        self.sun_r = sun_r
        self.clouds = CLOUDS if clouds is None else clouds
        self.stars = L.night if stars is None else stars
        self.moon = moon
        self.camphor = camphor
        self.key = season

    # -- sky to paddies -------------------------------------------------------------------------
    def back(self, F, sun_a: float = 1.0, cloud_drift: float = 3.0, mist: float = 1.0) -> None:
        L, S = self.L, self.S
        F.light = L
        with F.layer(0.0):
            nature.sky(F, -200.0, 660.0, L)
            if self.stars > 0.05:
                nature.stars(F, 240, -100, 2100, -150, 620, a=self.stars, seed=4)
            if self.moon is not None:
                nature.moon(F, self.moon[0], self.moon[1], 30.0)
            elif sun_a > 0 and self.sun is not None:
                nature.sun(F, self.sun[0], self.sun[1], self.sun_r, L, a=sun_a)
            nature.clouds(F, self.clouds, L, drift=cloud_drift)
        far = shade(mix(L.sky[1], L.haze, 0.45), -0.05)
        near = shade(mix(L.sky[0], L.haze, 0.3), -0.12)
        with F.layer(0.04):
            band(F, ("m1", self.key), -3000, 7000, 280, 720, nature.mountains(L, 668.0, 290.0, 1, far, wl=900.0), relief=True,
                 fog=0.5, paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
        with F.layer(0.1):
            band(F, ("m2", self.key), -3000, 7000, 380, 740, nature.mountains(L, 684.0, 190.0, 2, near, wl=600.0, sharp=0.45),
                 relief=True, fog=0.3, paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
            nature.mist(F, 690.0, 26.0, a=0.5 * mist, seed=2)
        with F.layer(0.2):
            band(F, ("h1", self.key), -3000, 8000, 560, 760,
                 nature.hills(L, 724.0, 86.0, 3, hexc(S["hill"]), wood=hexc(S["wood"])), relief=True, fog=0.22, paint=1.2)
        with F.layer(0.32):
            for i, x in enumerate((60.0, 420.0, 760.0, 1500.0, 1900.0, 2400.0)):
                F.blit(build.house(F, 150.0, 92.0, L, seed=40 + i, lit=0.9 * L.night, fog=0.18, windows=(0.25, 0.75)), x, 742.0)
                self.tree(F, "round", 110.0, 60 + i, x + 96.0, 744.0, fog=0.18)
        with F.layer(0.5):
            band(F, ("p1", self.key), -3000, 9000, 712, 880,
                 nature.paddies(L, 722.0, 868.0, 4, rice=S["rice"], gold=S["gold"], wet=S["wet"], bare=S["bare"]),
                 relief=True, paint=0.8, ao=0.5, shadow=0.4)
            nature.mist(F, 734.0, 18.0, a=0.4 * mist, seed=5)

    def tree(self, F, kind, H, seed, x, y, fog: float = 0.0, amp: float = 0.008):
        S = self.S
        camph = kind == "camphor"
        spr = nature.tree(F, kind, H, seed, self.L, leaf=None if camph else S["leaf"], bare=S["tree_bare"] and not camph,
                          blossom=None if camph else S["blossom"], fog=fog)
        F.blit(spr, x, y, skew=nature.sway(F.t, seed, amp))

    # -- the ground people walk on ---------------------------------------------------------------
    def ground(F_self, F, house_lit: float | None = None, door_open: float = 0.0, lock: bool = False, couplets: bool = False,
               stool: bool = False, things: bool = False) -> None:
        self = F_self
        L, S = self.L, self.S
        lit = L.night if house_lit is None else house_lit
        F.blit(build.house(F, 380.0, 230.0, L, seed=7, lit=lit, door_open=door_open, lock=lock, couplets=couplets),
               HOUSE_X, PATH_Y + 2.0)
        with F.layer(0.8):
            if self.camphor:
                self.tree(F, "camphor", 600.0, 4, TREE_X * 0.8 + 192.0 + 40.0, 870.0, amp=0.005)
            self.tree(F, "round", 240.0, 11, 3520.0 * 0.8 + 192.0, 870.0)
            self.tree(F, "round", 200.0, 12, 4300.0 * 0.8 + 192.0, 870.0)
        F.blit(nature.bush(F, 150.0, 70.0, 5, L, flowers="#F0E6C0" if self.season != "winter" else None), HOUSE_X + 270.0, PATH_Y + 4.0)
        band(F, ("g1", self.key), -2000, ROAD_X + 20, 820, 1100,
             nature.ground(L, PATH_Y, 46.0, 6, grass=S["grass"], wet=0.4 if self.season == "winter" else 0.0), relief=True, paint=0.7)
        band(F, ("g2", self.key), ROAD_X - 20, 12000, 820, 1100,
             nature.ground(L, PATH_Y, 50.0, 9, earth="#A2835F", grass=S["grass"], kind="road", stones=0.2), relief=True, paint=0.7)
        F.blit(nature.bush(F, 90.0, 40.0, 15, L, leaf=S["grass"]), ROAD_X - 6.0, FEET_Y + 40.0)
        F.blit(build.bus_stop(F, 250.0, L), POLE_X, FEET_Y - 4.0)
        F.blit(build.boulder(F, 80.0, 44.0, L, seed=3, moss="#6E8A4A"), STONE_X, FEET_Y + 8.0)
        if stool:
            F.blit(build.stool(F, 56.0, L), DOOR_X + 96.0, FEET_Y - 2.0)

    # -- the grass in front and the air -----------------------------------------------------------
    def front(self, F, rays: float = 0.14, motes: float = 0.5, fringe: bool = True, blur: float = 1.2) -> None:
        L, S = self.L, self.S
        if fringe:
            with F.layer(1.35):
                band(F, ("f1", self.key), -3000, 14000, 880, 1300, nature.fringe(L, 1110.0, 200.0, 7, col=S["fringe"]),
                     relief=True, paint=1.0, rim=1.6)
        with F.screen():
            if rays > 0 and self.sun is not None and self.moon is None:
                fx.rays(F, self.sun[0], self.sun[1], L, n=9, a=rays * (1.0 - L.night))
            if motes > 0:
                fx.motes(F, 70, (0, 300, 1920, 1000), L, a=motes, seed=3)


def road_end_cam(dx: float = 0.0, zoom: float = 1.0) -> Cam:
    """The road-end frame: Grandma's place at 0.3 of the width, the road leaving to the right."""
    return Cam(RE_CAM + dx, 540.0, zoom)


def grandma_pose(t: float, hand: float = 0.0, look=GRANDMA, yaw: float = math.pi / 2, seed: int = 5, stick: bool = False):
    """Grandma standing, facing the road, her hand raised by `hand` (0 down ... 1 up, held still:
    the same slow gesture every time)."""
    P = STAND.but(yaw=yaw, rh=wave(t, hand, rate=0.0))
    if stick:
        P = P.but(lh=(0.3, -0.6, 0.1))
    return alive(P, t, seed, amt=0.6)


# ---------------------------------------------------------------------------------------------
# P26 (the campus part's): New Year's Eve at the road end, Grandma waiting with the lantern
# ---------------------------------------------------------------------------------------------
def water_fireworks(F, t: float, t0: float, a: float = 1.0, seed: int = 0, x0: float | None = None, x1: float | None = None) -> list:
    """Fireworks too far off to see, as colours opening and going out in the paddy water (layer
    0.5 must be current): soft blooms every beat or so from t0. Returns the live blooms as
    (colour, strength) for lighting faces."""
    from bc.kit.gait import BEAT_S
    cols = ("#FFB36A", "#FF7A8A", "#9AD0FF", "#FFE08A", "#C99AFF")
    out = []
    l, _t, r, _b = F.view(0.0)
    x0 = l + (r - l) * 0.04 if x0 is None else x0
    x1 = l + (r - l) * 0.96 if x1 is None else x1
    step = BEAT_S * 0.9
    k0 = int(math.floor((t - t0) / step))
    for k in range(max(0, k0 - 6), k0 + 1):
        tb = t0 + k * step + 0.3 * rnd(seed, k)
        u = (t - tb) / 2.6
        if not 0.0 < u < 1.0:
            continue
        e = smooth(clamp(u * 3.0)) * (1.0 - smooth(clamp((u - 0.3) / 0.7)))
        col = hexc(cols[int(rnd(seed, 100 + k) * len(cols))])
        x = x0 + (x1 - x0) * ((0.37 * k + 0.5 * rnd(seed, 200 + k)) % 1.0)
        y = 752.0 + 86.0 * rnd(seed, 300 + k)
        glow(F.c, x, y, 420.0 + 200.0 * u, col, 0.9 * e * a, SCREEN, 1.25, sy=0.2)
        glow(F.c, x, y, 170.0 + 90.0 * u, mix(col, (1, 1, 1), 0.5), 0.75 * e * a, ADD, 1.6, sy=0.2)
        for j in range(9):                       # the sparks themselves, mirrored: small lights falling apart
            a_ = 6.283 * rnd(seed, 400 + k * 13 + j)
            rr = (40.0 + 150.0 * u) * (0.5 + 0.5 * rnd(seed, 500 + k * 13 + j))
            glow(F.c, x + math.cos(a_) * rr, y + math.sin(a_) * rr * 0.3, 9.0, mix(col, (1, 1, 1), 0.6), 0.9 * e * a, ADD, 2.0, sy=0.6)
        out.append((col, e))
    return out


def newyear_wait(F) -> None:
    """Grandma waiting at the road end on New Year's Eve with the lantern while the last bus
    pulls away and far fireworks open in the paddy water (P26's second half): paints the whole
    picture for the frame's time."""
    t = F.t
    L = LIGHTS["newyear"]
    v = Valley(L, "winter", moon=None, sun=None, clouds=[(700, 300, 700, 120, "bank", 31), (1500, 420, 600, 90, "bank", 33)])
    F.cam = road_end_cam()
    v.back(F, sun_a=0.0, mist=0.6)
    with F.layer(0.5):
        blooms = water_fireworks(F, t, 168.0, seed=26)
    with F.layer(1.0):
        v.ground(F, couplets=True)
        bx = POLE_X + 260.0 + 120.0 * smooth(clamp((t - 170.5) / 1.5)) + 170.0 * max(0.0, t - 172.0)
        bus(F, bx, FEET_Y + 6.0, 460.0, L, dist=bx, facing=1, lights=1.0, people=0.3, seed=2)
        gx = GRANDMA_X + 180.0
        tint = [1.0, 1.0, 1.0]
        for col, e in blooms:
            for i in range(3):
                tint[i] += 0.25 * e * col[i]
        Lg = L.but(key=tuple(k * q for k, q in zip(L.key, tint)), amb=tuple(a_ + 0.12 for a_ in L.amb))
        P = alive(STAND.but(yaw=math.pi / 2, rh=(0.45, -0.35, 0.1), hy=-0.1), t, 5, amt=0.6)
        J = figure(F, gx, FEET_Y, HEIGHT["grandma"], P, GRANDMA, light=Lg, seed=5, pad=0.35,
                   props={"hand_r": lambda R, Jr: props.lantern(R, Jr["handr"], 34.0)})
        lx, ly = J["handr"][0] + 30.0, J["handr"][1] + 18.0
        glow(F.c, lx, ly, 170.0, hexc("#FFB060"), 0.5, SCREEN, 1.8)
        glow(F.c, lx, FEET_Y + 6.0, 150.0, hexc("#FF9A50"), 0.3, SCREEN, 1.8, sy=0.25)
    v.front(F, rays=0.0, motes=0.2)


# ---------------------------------------------------------------------------------------------
# the hilltop (P05, P06)
# ---------------------------------------------------------------------------------------------
HILL_X = 1000.0            # the crest
HILL_Y = 800.0


def hill_y(x: float) -> float:
    """The hill's surface under world x (its crest at HILL_X)."""
    d = (x - HILL_X) / 900.0
    return HILL_Y + 150.0 * d * d + 6.0 * math.sin(x / 70.0)


def _hill_painter(L, grass):
    import numpy as np
    grass = hexc(grass)

    def painter(R, xa, xb):
        xs = np.arange(xa - 10.0, xb + 11.0, 10.0)
        ys = np.array([hill_y(float(x)) for x in xs])
        P = np.vstack([np.stack([xs, ys], 1), [[xs[-1], 1400.0], [xs[0], 1400.0]]])
        with R.part(0.0):
            R.slab(P, shade(grass, -0.04), bevel=18.0)
        X, Y = R.grid()
        top = np.interp(R.xs, xs, ys)[None, :]
        R.field(np.clip(Y - top, 0.0, 400.0) * 0.9)
        for row in range(9):
            for i, x in enumerate(np.arange(xa - 20.0, xb + 20.0, 60.0)):
                y0 = hill_y(float(x)) + 6.0 + row * 34.0
                nature.grass_tufts(R, float(x), float(x) + 60.0, y0, 500 + row * 7, shade(grass, -0.02 * row), hgt=20.0 + 4.0 * row,
                                   per=0.3, jitter=8.0, z=8.0 + row * 30.0, flowers=("#F4EFE0", "#F2C94C", "#E88A6A") if row < 4 else None)
    return painter


class Hilltop:
    """A grassy hilltop above the valley: the paddies and the house small below, hills behind hills."""

    def __init__(self, L):
        self.L = L

    def back(self, F) -> None:
        L = self.L
        F.light = L
        with F.layer(0.0):
            nature.sky(F, -300.0, 760.0, L)
            nature.sun(F, 620.0, 150.0, 30.0, L)
            nature.clouds(F, [(380, 360, 760, 260, "cumulus", 41), (1420, 300, 880, 300, "cumulus", 43), (980, 560, 640, 100, "bank", 45),
                              (1880, 520, 520, 150, "cumulus", 47), (-60, 540, 520, 120, "bank", 49)], L, drift=5.0)
        far = shade(mix(L.sky[1], L.haze, 0.45), -0.05)
        near = shade(mix(L.sky[0], L.haze, 0.3), -0.12)
        with F.layer(0.03):
            band(F, "hm1", -3000, 6000, 420, 840, nature.mountains(L, 800.0, 260.0, 11, far, wl=1000.0), relief=True, fog=0.55,
                 paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
        with F.layer(0.07):
            band(F, "hm2", -3000, 6000, 520, 880, nature.mountains(L, 830.0, 190.0, 12, near, wl=640.0, sharp=0.4), relief=True, fog=0.35,
                 paint=2.0, ao=0.3, shadow=0.3, rim=0.6)
            nature.mist(F, 836.0, 26.0, a=0.5, seed=12)
        with F.layer(0.14):
            band(F, "hh1", -3000, 6000, 740, 900, nature.hills(L, 880.0, 70.0, 13, hexc("#4E7A4A"), wood=hexc("#41744A"), wood_r=10.0),
                 relief=True, fog=0.3, paint=1.2)
        with F.layer(0.22):
            band(F, "hp1", -3000, 6000, 860, 1000, nature.paddies(L, 866.0, 990.0, 14, rows=7), relief=True, paint=0.8, ao=0.5,
                 shadow=0.4, fog=0.18)
            for i, x in enumerate((300.0, 760.0, 1500.0)):
                F.blit(build.house(F, 90.0, 56.0, L, seed=80 + i, fog=0.2, windows=(0.3, 0.7), chimney=None), x, 884.0)
                F.blit(nature.tree(F, "round", 70.0, 90 + i, L, fog=0.2), x + 60.0, 886.0)

    def ground(self, F) -> None:
        band(F, "hill", -1000, 3000, 700, 1300, _hill_painter(self.L, "#6A9A44"), relief=True, paint=0.8)

    def front(self, F) -> None:
        with F.screen():
            fx.motes(F, 50, (0, 200, 1920, 900), self.L, a=0.4, seed=9)
