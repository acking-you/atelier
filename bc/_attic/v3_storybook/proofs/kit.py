"""Kit proof: every module the scenes rely on, in one page; t picks the light (0 day, 1 night)."""
from __future__ import annotations

import sys
import traceback

import numpy as np

from bc.kit import fx, props, room, vehicle, water
from bc.kit.bike import crank_angle, cyclist
from bc.kit.canvas import Cam
from bc.kit.cast import BOY, PAL, crowd_look, him
from bc.kit.cat import cat
from bc.kit.light import LIGHTS
from bc.kit.mini import mini
from bc.kit.paint import lin
from bc.kit.rig import STAND

ERR: list = []


def _try(name, fn):
    try:
        fn()
    except Exception:
        if name not in ERR:
            ERR.append(name)
            print("[kit proof]", name, traceback.format_exc(limit=4), file=sys.stderr)


def draw(F) -> None:
    night = int(F.t) % 2 == 1
    L = LIGHTS["night" if night else "golden"]
    F.light = L
    F.cam = Cam()
    t = F.t
    with F.layer(1.0):
        lin(F.c, np.array([[0, 0], [1920, 0], [1920, 1080], [0, 1080]]), (0, 0), (0, 1080),
            [L.sky[0], L.sky[1], L.sky[2], (0.42, 0.38, 0.32)], [0.0, 0.3, 0.5, 0.51])
        _try("bus", lambda: vehicle.bus(F, 260, 520, 380, L, dist=t * 50))
        _try("minibus", lambda: vehicle.bus(F, 620, 520, 240, L, mini=True, dusty=True))
        _try("train", lambda: vehicle.train(F, 1900, 520, 3, 300, L, dist=t * 50))
        _try("metro", lambda: vehicle.metro(F, 1900, 300, 2, 300, L, open_k=0.6))
        _try("car", lambda: vehicle.car(F, 900, 520, 200, L))
        _try("car_lights", lambda: vehicle.car_lights(F, 0, 1920, 560, 2, t))
        _try("bunk", lambda: F.blit(room.bunk(F, 220, 260, L), 140, 840))
        _try("desk", lambda: F.blit(room.desk(F, 200, 110, L, stack=0.6), 400, 840))
        _try("table", lambda: F.blit(room.table(F, 200, 100, L), 640, 840))
        _try("chair", lambda: F.blit(room.chair(F, 100, L), 800, 840))
        _try("bed", lambda: F.blit(room.bed(F, 260, 90, L), 980, 840))
        _try("shelf", lambda: F.blit(room.shelf(F, 120, 240, L), 1180, 840))
        _try("board", lambda: F.blit(room.board(F, 240, 140, L), 1400, 760))
        _try("clock", lambda: room.clock(F, 1640, 640, 40, t, L))
        _try("monitor", lambda: room.monitor(F, 1800, 820, 90, L))
        _try("tube", lambda: room.tube_light(F, 1500, 1800, 590))
        _try("books", lambda: room.books(F.c, 1500, 840, 80, 40, L, 3))
        _try("hat", lambda: props.held_hat(F, 80, 960, 30, L))
        _try("basin", lambda: props.basin(F, 180, 980, 40, L))
        _try("bag", lambda: props.woven_bag(F, 270, 990, 50, L))
        _try("suitcase", lambda: props.suitcase(F, 380, 930, 1000, 60, L))
        _try("umbrella", lambda: props.umbrella(F, 500, 930, 50, L))
        _try("phone", lambda: props.phone(F, 580, 960, 20, L, glow_k=1.0))
        _try("kite", lambda: props.kite(F, 700, 880, 640, 1000, 40, t))
        _try("sparkler", lambda: props.sparkler(F, 780, 980, 40, t))
        _try("paper", lambda: props.paper(F, 860, 960, 30, L, rot=0.3))
        _try("snack", lambda: props.snack_bag(F, 920, 980, 30, L))
        _try("guitar", lambda: props.guitar(F, (1000, 990), (1060, 900), 50, L))
        _try("earphones", lambda: props.earphones(F, (1080, 940), (1140, 950)))
        _try("cyclist", lambda: cyclist(F, 1260, 1060, 160, him(15), crank_angle(t, 1.0),
                                         t * 3.0))
        _try("cyclist2", lambda: cyclist(F, 1460, 1060, 160, PAL, crank_angle(t, 1.0, 0.3),
                                          t * 3.0, stand=1.0))
        for i in range(6):
            _try("mini", lambda i=i: mini(F, 1560 + i * 34, 1060, 90 + 6 * (i % 3), STAND,
                                          crowd_look(i)))
        _try("cat", lambda: cat(F, 1800, 1060, 40, t=t))
        _try("dragonflies", lambda: fx.dragonflies(F, 4, (0, 100, 600, 300)))
        _try("papers", lambda: fx.papers(F, 12, (600, 50, 1200, 300), t - 1.0))
        _try("fireworks", lambda: fx.fireworks(F, [t - 0.6, t - 1.4], 1200, 1800, 60, 200))
        _try("steam", lambda: fx.steam(F, 640, 700, 60, 120))
        _try("birds", lambda: fx.birds(F, 5, (200, 40, 900, 120)))

        def refl():
            water.water_band(F, 600, 760, L)
            with water.reflection(F, 600, top=420, bottom=600):
                from bc.kit.body import figure
                figure(F, 1100, 600, 120, STAND, BOY)
            water.ripples(F, 0, 1920, 600, 760, L)
        _ = refl
