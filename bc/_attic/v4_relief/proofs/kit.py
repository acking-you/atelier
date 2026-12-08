"""Kit proof: rooms, furniture, props, buildings and the bus in one page; t picks the light
(0 morning, 1 lamp, 2 tubes, 3 golden, 4 night)."""
from __future__ import annotations

import sys
import traceback

from bc.kit import build, nature, props, room, vehicle
from bc.kit.cast import GIRL, GRANDMA_OLD, PAL, him
from bc.kit.figure import STAND, figure, hand_at, sit
from bc.kit.light import LIGHTS
from bc.kit.stage import Cam

KEYS = ("morning", "lamp", "tubes", "golden", "night")
ERR: list = []


def _try(name, fn):
    try:
        fn()
    except Exception:
        if name not in ERR:
            ERR.append(name)
            print("[kit proof]", name, traceback.format_exc(limit=5), file=sys.stderr)


def draw(F) -> None:
    L = LIGHTS[KEYS[int(F.t) % len(KEYS)]]
    F.light = L
    F.cam = Cam()
    t = F.t
    with F.layer(0.0):
        nature.sky(F, 0.0, 700.0, L)
    with F.layer(1.0):
        _try("block", lambda: F.blit(build.block(F, 520, 330, L, floors=4, bays=6, seed=2, lit=0.6 * L.night, corridor=True), 300, 420))
        _try("block2", lambda: F.blit(build.block(F, 360, 300, L, floors=3, bays=4, seed=5, lit=0.7 * L.night, roof="tile", shop="#C8553D",
                                                  wall="#E9D2B0"), 780, 420))
        _try("house", lambda: F.blit(build.house(F, 300, 190, L, seed=3, lit=L.night, couplets=True), 1180, 420))
        _try("lamp", lambda: F.blit(build.lamp_post(F, 260, L, lit=L.night), 1420, 420))
        _try("bus", lambda: vehicle.bus(F, 1680, 420, 380, L, dist=t * 40, lights=L.night, door=1.0))
        with room.through(F, 250, 560, 520, 800):
            nature.sky(F, 500.0, 900.0, L)
        _try("shell", lambda: F.blit(room.shell(F, "proof", 1920, 560, L, holes=[(250, 60, 520, 300)], wainscot="#8FB09A", floor_h=150), 0, 500))
        fy = 500 + 560 - 150 + 30
        _try("bunk", lambda: F.blit(room.bunk(F, 300, 330, L, seed=2), 740, fy))
        _try("desk", lambda: F.blit(room.desk(F, 160, 100, L, stack=0.5, paper=True, lamp=True), 1020, fy + 20))
        _try("chair", lambda: F.blit(room.chair(F, 110, L, facing=1), 1150, fy + 20))
        _try("table", lambda: F.blit(room.table(F, 220, 100, L, cloth="#C9D8E8"), 1340, fy + 20))
        _try("shelf", lambda: F.blit(room.shelf(F, 150, 270, L, seed=3), 1560, fy - 10))
        _try("door", lambda: F.blit(room.door(F, 110, 250, L, open_k=0.4), 1760, fy - 20))
        _try("board", lambda: F.blit(room.board(F, 300, 130, L, seed=2), 1330, 640))
        _try("clock", lambda: room.clock(F, 1060, 600, 34, t, L))
        _try("tube", lambda: room.tube_light(F, 620, 900, 540, a=L.night))
        look = him(17)
        P = sit(look, seat=0.52)
        _try("sit", lambda: figure(F, 1130, fy + 20, 232, P.but(yaw=1.57), look, seed=3))

        def holding():
            g = him(20)
            Pg = STAND.but(yaw=1.57, rh=(0.35, -0.75, 0.1))
            figure(F, 420, fy + 40, 240, Pg, g, seed=4,
                   props={"hand_r": lambda R, J: props.suitcase(R, J["handr"], 0.0, 84)})
        _try("suitcase", holding)

        def gm():
            Pg = STAND.but(yaw=1.57, rh=(0.3, -0.55, 0.1))
            figure(F, 160, fy + 40, 206, Pg, GRANDMA_OLD, seed=5, props={"hand_r": lambda R, J: props.stick(R, J["handr"], 0.0)})
        _try("stick", gm)

        def lan():
            Pg = STAND.but(yaw=1.57, rh=(0.5, -0.3, 0.1))
            figure(F, 580, fy + 40, 172, Pg, him(8), seed=3, pad=0.3, props={"hand_r": lambda R, J: props.lantern(R, J["handr"], 36)})
        _try("lantern", lan)
        _try("girl", lambda: figure(F, 1900 - 60, fy + 40, 226, STAND.but(yaw=-1.57), GIRL, seed=7))
        _try("pal", lambda: figure(F, 1650, fy + 40, 200, STAND.but(yaw=0.6), PAL, seed=8))
        _try("things", lambda: F.blit(props.standing(F, "things", 400, 120, lambda R: (
            props.egg(R, -160, -8, 12, z=10), props.phone(R, -120, -16, 30, glow=1.0, z=10), props.basin(R, -60, -26, 50, z=10),
            props.folder(R, 10, -22, 40, z=10), props.paper(R, 60, -20, 36, 0.2, z=10), props.books(R, 100, 0, 50, 40, 3),
            props.fan(R, 150, -6, 44, -0.3)), L), 250, fy + 110))
