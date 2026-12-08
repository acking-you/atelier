"""Part three's hard places: the job-fair hall, the corridor of chairs, the interview room
(P29 to P31, bc/STORY_v4.md).

Small figures in large warm rooms, still or slow cameras, long takes. The pressure is the rows:
booths in rows, a tide of dark suits, a row of chairs that moves up one place whenever a door
opens. Nobody is unkind: the recruiter nods, the interviewers are tired, the scene ends with a hand
held out.
"""

from __future__ import annotations

import math

from bc.kit import fx, nature, props, room
from bc.kit.core import lerp, rnd, smooth
from bc.kit.figure import STAND, alive, bump, figure, hand_at, mixp, sit
from bc.kit.gait import const_speed, dist_keys, gait
from bc.kit.paint import SCREEN, glow
from bc.kit.stage import Cam
from bc.story import SHOT

from . import _city as C
from ._util import shots

SPAN = (180.86, 203.08)
XF = 1.5

# ---------------------------------------------------------------------------------------------
# P29 · the job-fair hall
# ---------------------------------------------------------------------------------------------
BOOTH = 1170.0  # his booth (the middle of its counter's foot)
NEAR_Y, HIS_Y = 884.0, 905.0
# the rows leave two deep aisles open (about x 640 to 900 and 1440 to 1720) where the hall is seen
# far back and the tide of people crosses
FAR = dict(s=0.58, y=652.0, fog=0.2, xs=(-160.0, 230.0, 470.0, 1080.0, 1280.0, 1920.0, 2200.0))
MID = dict(s=0.78, y=766.0, fog=0.1, xs=(170.0, 1110.0, 1300.0, 1990.0))
NEAR_XS = (360.0, BOOTH, 1990.0)


def _booths(F, L, row: dict, seed0: int, people: bool, t: float) -> None:
    s, y, fog = row["s"], row["y"], row["fog"]
    for i, x in enumerate(row["xs"]):
        sd = seed0 + i
        F.blit(C.booth_back(F, L, s, sd, C.BANNERS[sd % len(C.BANNERS)], fog=fog), x, y)
        if people:
            _recruiter(F, x + 10 * s, y - 14 * s, 232.0 * s, sd, t, fog=fog)
        F.blit(C.booth_front(F, L, s, sd, band=C.BANNERS[(sd + 3) % len(C.BANNERS)], fog=fog), x, y)


def _recruiter(
    F, x: float, y: float, h: float, seed: int, t: float, fog: float = 0.0, P=None
) -> dict:
    look = C.staff(seed, top=("#B5764E", "#7E8E6A", "#C9A86A", "#8A6E8E", "#6E8EA6")[seed % 5])
    if P is None:
        P = sit(look, seat=0.5, base=STAND.but(yaw=-0.5 + 0.7 * (rnd(seed, 1) - 0.5)))
        talk = 0.5 + 0.5 * math.sin(t * 1.3 + seed)
        P = P.but(lh=(0.5, -0.42 + 0.06 * talk, 0.12), rh=(0.55, -0.4, 0.1), hp=0.08)
    return figure(F, x, y, h, alive(P, t, seed), look, seed=seed, fog=fog)


def _walkers(F, t: float, n: int, y: float, h: float, fog: float, seed0: int) -> None:
    """The slow tide: people in dark suits crossing at their own pace, steps on the beat."""
    for i in range(n):
        sd = seed0 + i
        face = 1 if rnd(sd, 1) < 0.5 else -1
        v = (0.4 + 0.12 * rnd(sd, 2)) * h
        look = C.suited(sd)
        hold = "r" if rnd(sd, 5) < 0.6 else ""
        base = STAND.but(rh=(0.06, -0.9, 0.08)) if hold else None
        g = gait(
            t,
            0.0,
            const_speed(v),
            look,
            h,
            face=face,
            phase=float(int(rnd(sd, 4) * 2)),
            hold=hold,
            base=base,
        )
        x = C.wrap(g.x + 2800.0 * rnd(sd, 3), -400.0, 2400.0)
        pr = (
            {
                "hand_r": lambda R, J: props.folder(
                    R,
                    J["handr"][0],
                    J["handr"][1] + 0.06 * h,
                    0.17 * h,
                    col=("#3F5F8E", "#2E2E36", "#8A3E3A")[sd % 3],
                )
            }
            if hold
            else None
        )
        figure(F, x, y + 6.0 * rnd(sd, 6), h, g.pose, look, seed=sd, fog=fog, props=pr)


def _him29(F, t: float) -> None:
    look, h = C.SUIT, 240.0
    d1 = dist_keys([(179.3, 0.0), (180.9, 170.0), (182.6, 300.0)])
    d2 = dist_keys([(185.45, 0.0), (186.35, 78.0)])
    folder_arm = (0.3, -0.62, 0.1)
    g1 = gait(t, 710.0, d1, look, h, face=1, hold="l", base=STAND.but(lh=folder_arm))
    g2 = gait(
        t, 1010.0, d2, look, h, face=-1, hold="r", base=STAND.but(rh=folder_arm, lh=folder_arm)
    )
    w = smooth((t - 185.15) / 0.3)
    P = mixp(g1.pose, g2.pose, w)
    x = lerp(g1.x, g2.x, w)
    yaw = C.kv(t, [(185.0, 1.57), (185.45, -1.57), (186.3, -1.57), (186.75, 0.42)])
    hy = C.kv(t, [(184.9, 0.0), (185.1, -0.5), (185.45, 0.0)])
    # the right hand: to the folder, a sheet out, held up to her, back down
    rest = (0.02, -0.97, 0.06)
    if t < 184.4:
        if t > 182.5:
            P = P.but(
                rh=C.kv(
                    t,
                    [
                        (182.6, rest),
                        (182.95, (0.3, -0.48, -0.1)),
                        (183.15, (0.3, -0.48, -0.1)),
                        (183.55, (0.9, 0.14, 0.04)),
                        (183.85, (0.9, 0.14, 0.04)),
                        (184.3, rest),
                    ],
                )
            )
    # the folder: under the arm, then held open in both hands
    k_open = smooth((t - 186.45) / 0.35)
    k_hold = smooth((t - 186.3) / 0.4)
    if k_hold > 0:
        hold = (0.46, -0.38, 0.0)
        P = P.but(
            lh=C.kv(t, [(186.3, P["lh"]), (186.7, hold)]),
            rh=C.kv(t, [(186.3, P["rh"]), (186.7, hold)]),
        )
    hp = C.kv(
        t,
        [
            (182.4, 0.05),
            (182.9, 0.12),
            (183.3, -0.04),
            (185.0, -0.04),
            (185.3, 0.06),
            (186.4, 0.06),
            (186.75, 0.42),
        ],
    )
    P = alive(P.but(yaw=yaw, hy=P["hy"] + hy, hp=hp), t, 21, amt=0.6)

    def folder_fn(R, J):
        hl = J["handl"]
        if k_hold <= 0.0:
            props.folder(R, hl[0] + 6, hl[1] - 4, 0.17 * h, rot=1.35)
            return
        mid = (J["handl"] + J["handr"]) * 0.5
        fx_, fy_ = lerp(hl[0] + 6, mid[0] - 14, k_hold), lerp(hl[1] - 4, mid[1] - 6, k_hold)
        if k_open <= 0.0:
            props.folder(R, fx_, fy_, 0.17 * h, rot=lerp(1.35, 0.0, k_hold))
        else:
            C.open_folder(R, fx_ - 8, fy_, 0.17 * h, k=k_open)

    pr = {"front": folder_fn}
    if 182.95 <= t < 183.8:
        pr["hand_r"] = lambda R, J: C.sheet(
            R, J["handr"][0] + 4, J["handr"][1] - 10, 30.0, rot=0.15
        )
    figure(F, x, HIS_Y + 20.0 * smooth((t - 185.45) / 0.9), h, P, look, seed=21, props=pr)


def _his_booth(F, L, t: float) -> None:
    F.blit(C.booth_back(F, L, 1.0, 7, C.BANNERS[1]), BOOTH, NEAR_Y)
    look = C.staff(7, top="#B5764E")
    P = sit(look, seat=0.5, base=STAND.but(yaw=-1.05))
    on_desk = (0.55, -0.42, 0.1)
    rh = C.kv(
        t,
        [
            (183.2, on_desk),
            (183.6, (0.98, 0.06, 0.0)),
            (183.85, (0.98, 0.06, 0.0)),
            (184.3, (0.5, -0.18, 0.05)),
            (184.85, (0.5, -0.18, 0.05)),
            (185.25, (0.95, -0.28, 0.0)),
            (185.45, (0.95, -0.28, 0.0)),
            (185.85, on_desk),
        ],
    )
    hp = C.kv(
        t,
        [
            (183.0, 0.12),
            (183.3, 0.0),
            (183.9, 0.0),
            (184.2, 0.32),
            (184.6, 0.32),
            (184.95, 0.12),
            (185.6, 0.12),
            (185.9, 0.02),
        ],
    ) + 0.28 * C.bumpy(t, 184.6, 185.0)
    lean = C.kv(
        t, [(183.2, 0.06), (183.6, 0.2), (184.0, 0.08), (185.1, 0.08), (185.35, 0.2), (185.7, 0.06)]
    )
    P = P.but(rh=rh, lh=on_desk, hp=hp, lean=lean, mouth=0.4 * C.bumpy(t, 184.5, 185.3))
    pr = {}
    if 183.8 <= t < 185.35:
        pr["hand_r"] = lambda R, J: C.sheet(
            R, J["handr"][0] - 6, J["handr"][1] - 10, 30.0, rot=-0.1
        )
    (
        _recruiter(F, BOOTH + 12.0, NEAR_Y - 12.0, 232.0, 7, t, P=P)
        if not pr
        else figure(F, BOOTH + 12.0, NEAR_Y - 12.0, 232.0, alive(P, t, 7), look, seed=7, props=pr)
    )
    F.blit(C.booth_front(F, L, 1.0, 7, band=C.BANNERS[4], leaflets=False), BOOTH, NEAR_Y)
    F.blit(C.cv_pile(F, L), BOOTH - 84.0, NEAR_Y - 104.0)
    if t >= 185.35:
        F.blit(
            props.standing(
                F, "cvtop", 70, 20, lambda R: C.sheet(R, 0, -3, 30.0, rot=1.52, z=4.0), L
            ),
            BOOTH - 86.0,
            NEAR_Y - 104.0 - 74.0,
        )


def p29(F) -> None:
    t = F.t
    L = C.HALL
    F.light = L
    F.cam = Cam.path(t, [(179.6, Cam(960.0, 560.0, 1.0)), (187.6, Cam(1070.0, 650.0, 1.14))])
    with F.layer(0.85):
        C.hall_through(F, L, t)
        F.blit(C.hall_wall(F, L), 0.0, 0.0)
        C.hall_shafts(F)
        for i in range(-2, 22, 2):
            lx = 120.0 + i * 120.0
            if C.HALL_WALL_X0 < lx < C.HALL_WALL_X1:
                glow(F.c, lx, 118.0, 70.0, (1.0, 0.86, 0.6), 0.35, SCREEN)
    with F.layer(1.0):
        F.blit(C.hall_floor(F, L), 0.0, 0.0)
        for l, t0, r, b in C.HALL_WINDOWS:
            # the windows' light lying across the floor toward us
            room.sun_patch(
                F,
                [(l + 40, 660), (r + 40, 660), (r + 260, 1060), (l + 200, 1060)],
                (1.0, 0.92, 0.74),
                a=0.22,
                blur=26.0,
            )
        _booths(F, L, FAR, 30, True, t)
        _walkers(F, t, 12, 684.0, 148.0, 0.18, 100)
        _booths(F, L, MID, 40, True, t)
        _walkers(F, t, 9, 806.0, 192.0, 0.08, 200)
        F.blit(C.booth_back(F, L, 1.0, 3, C.BANNERS[3]), NEAR_XS[0], NEAR_Y)
        _recruiter(F, NEAR_XS[0] + 14.0, NEAR_Y - 12.0, 232.0, 3, t)
        F.blit(C.booth_front(F, L, 1.0, 3, band=C.BANNERS[0]), NEAR_XS[0], NEAR_Y)
        vis = C.suited(51)
        figure(
            F,
            NEAR_XS[0] - 150.0,
            900.0,
            236.0,
            alive(STAND.but(yaw=1.2, hp=0.05), t, 51),
            vis,
            seed=51,
        )
        F.blit(C.booth_back(F, L, 1.0, 5, C.BANNERS[5]), NEAR_XS[2], NEAR_Y)
        _recruiter(F, NEAR_XS[2] + 14.0, NEAR_Y - 12.0, 232.0, 5, t)
        F.blit(C.booth_front(F, L, 1.0, 5, band=C.BANNERS[2]), NEAR_XS[2], NEAR_Y)
        _his_booth(F, L, t)
        # the next one waiting behind him steps up when he steps aside
        nx = gait(
            t,
            815.0,
            dist_keys([(185.55, 0.0), (187.0, 190.0)]),
            C.suited(61),
            232.0,
            face=1,
            hold="r",
            base=STAND.but(rh=(0.06, -0.9, 0.08)),
        )
        figure(
            F,
            nx.x,
            896.0,
            232.0,
            alive(nx.pose, t, 61, amt=0.5),
            C.suited(61),
            seed=61,
            props={
                "hand_r": lambda R, J: props.folder(
                    R, J["handr"][0], J["handr"][1] + 14, 40, col="#2E3E5E"
                )
            },
        )
        _him29(F, t)
    with F.layer(1.3):
        dark = L.but(key=(0.5, 0.45, 0.4), amb=(0.3, 0.27, 0.28), rim=(0.6, 0.5, 0.34))
        F.blit(nature.bush(F, 340.0, 300.0, 9, dark, leaf="#3C5A3A"), 40.0, 1110.0, blur=3.0)
        F.blit(nature.bush(F, 260.0, 220.0, 12, dark, leaf="#40603E"), 1880.0, 1120.0, blur=3.0)
    with F.screen():
        fx.motes(F, 70, (0, 120, 1920, 900), L, a=0.45, seed=29)


# ---------------------------------------------------------------------------------------------
# P30 · the corridor: a row of chairs that moves up one place whenever the door opens
# ---------------------------------------------------------------------------------------------
EVENTS = (188.35, 191.40, 194.19, 196.41)  # strong attacks: the door opens
CHAIR_X = tuple(1520.0 - 160.0 * k for k in range(8))
DOOR_X = 1722.0
SEAT_Y = 880.0
FWD = 42.0  # the pelvis ahead of the seat when standing up
RISE, WALK, SIT = 0.45, 1.0, 0.45
HIM_J = 3


def _plan() -> list:
    """Everyone's schedule on the corridor's clock: where they start, how far they have walked
    by when (dist keys), how seated they are (sit keys), when they go in at the door."""
    P = [
        dict(
            j=j,
            chair=j,
            x0=CHAIR_X[j] + FWD,
            d=0.0,
            dk=[(150.0, 0.0)],
            wk=[(150.0, 1.0)],
            free=150.0,
            enter=None,
            arrive=None,
        )
        for j in range(8)
    ]
    for i, e in enumerate(EVENTS):
        for p in P:
            k = p["chair"]
            if k is None:
                continue
            if k == 0:
                s = max(e + 0.1, p["free"])
                dist = DOOR_X - (CHAIR_X[0] + FWD)
                p["wk"] += [(s, 1.0), (s + RISE, 0.0)]
                p["dk"] += [(s + RISE, p["d"]), (s + RISE + WALK, p["d"] + dist)]
                p["d"] += dist
                p["enter"] = s + RISE + WALK
                p["chair"] = None
            else:
                s = max(e + 0.45 + 0.06 * k, p["free"] + 0.1)
                p["wk"] += [
                    (s, 1.0),
                    (s + RISE, 0.0),
                    (s + RISE + WALK, 0.0),
                    (s + RISE + WALK + SIT, 1.0),
                ]
                p["dk"] += [(s + RISE, p["d"]), (s + RISE + WALK, p["d"] + 160.0)]
                p["d"] += 160.0
                p["chair"] = k - 1
                p["free"] = s + RISE + WALK + SIT
        if i < 3:
            # someone new comes along the corridor to the empty chair at the end of the row
            ta = e - 1.6
            dist = CHAIR_X[7] + FWD + 170.0
            dur = dist / 150.0
            P.append(
                dict(
                    j=8 + i,
                    chair=7,
                    x0=-170.0,
                    d=dist,
                    dk=[(150.0, 0.0), (ta, 0.0), (ta + dur, dist)],
                    wk=[(150.0, 0.0), (ta + dur, 0.0), (ta + dur + SIT, 1.0)],
                    free=ta + dur + SIT,
                    enter=None,
                    arrive=ta,
                )
            )
    for p in P:
        p["dist"] = dist_keys(p["dk"])
    return P


PLAN = _plan()


def _door_k(t: float) -> float:

    return max(bump(t, e, e + 0.6, e + 2.0, e + 2.5) for e in EVENTS)


def _queuer(F, L, p: dict, t: float) -> None:
    j = p["j"]
    if p["arrive"] is not None and t < p["arrive"]:
        return
    enter = p["enter"]
    if enter is not None and t > enter + 0.9:
        return
    me = j == HIM_J
    look = C.SUIT if me else C.suited(300 + j)
    h = 240.0 if me else 226.0 + 16.0 * rnd(300 + j, 7)
    rh_hold = (0.04, -0.9, 0.08)
    g = gait(t, p["x0"], p["dist"], look, h, face=1, hold="r", base=STAND.but(rh=rh_hold))
    w = C.kv(t, p["wk"])
    Ps = sit(look, seat=0.5 * 240.0 / h, base=STAND.but(yaw=1.57))
    P = mixp(g.pose, Ps, w)
    P = P.but(lean=P["lean"] + 0.42 * 4.0 * w * (1.0 - w))
    x = g.x - FWD * w
    y = SEAT_Y + (
        16.0 * (1.0 - w) if p["arrive"] is not None and p["chair"] == 7 and t < p["free"] else 0.0
    )
    # where they look: down at the folder, or up at the door when it opens
    look_down = 0.32 if rnd(300 + j, 9) < 0.5 and not me else 0.1
    hp = look_down * w - 0.18 * _door_k(t) * w
    P = P.but(hp=P["hp"] + hp)
    a, lt = 1.0, L
    if enter is not None and t > enter:
        u = smooth((t - enter) / 0.7)
        P = P.but(yaw=lerp(1.57, 2.95, smooth((t - enter) / 0.4)))
        a = 1.0 - smooth((t - enter - 0.25) / 0.6)
        lt = L.but(
            key=tuple(k * (1.0 - 0.6 * u) for k in L.key),
            amb=tuple(k * (1.0 - 0.6 * u) for k in L.amb),
        )
        y -= 10.0 * u
    P = alive(P, t, 300 + j, amt=0.4 + 0.6 * w)
    fcol = ("#3F5F8E", "#2E2E36", "#8A3E3A", "#3E6A5A")[j % 4] if not me else "#3F5F8E"

    def folder_fn(R, J):
        hand = J["handr"]
        lap = (J["hipr"] + J["kneer"]) * 0.5 + (0.0, -0.05 * h)
        fx_, fy_ = lerp(hand[0] + 2, lap[0], w), lerp(hand[1] + 0.06 * h, lap[1], w)
        props.folder(R, fx_, fy_, 0.17 * h, col=fcol, rot=lerp(0.0, 1.5, w))

    figure(F, x, y, h, P, look, light=lt, a=a, seed=300 + j, props={"hand_r": folder_fn})


def p30(F) -> None:
    t = F.t
    L = C.CORRIDOR
    F.light = L
    F.cam = Cam(985.0, 598.0, 1.13).drift(t, 2.0, seed=30, speed=0.2)
    with F.layer(1.0):
        for i, rc in enumerate(C.CORR_WINDOWS):
            C.street_through(F, L, rc, seed=i, t=t)
        F.blit(C.corridor(F, L), 0.0, 0.0)
        for l, t0, r, b in C.CORR_WINDOWS:
            room.sun_patch(
                F,
                [
                    (l + 30, b + 40),
                    (r + 30, b + 40),
                    (r + 160, C.CORR_FLOOR_Y - 6),
                    (l + 120, C.CORR_FLOOR_Y - 6),
                ],
                (1.0, 0.92, 0.72),
                a=0.16,
                blur=14.0,
            )
            room.sun_patch(
                F,
                [
                    (l + 140, C.CORR_FLOOR_Y + 8),
                    (r + 150, C.CORR_FLOOR_Y + 8),
                    (r + 330, 1060),
                    (l + 260, 1060),
                ],
                (1.0, 0.9, 0.7),
                a=0.2,
                blur=22.0,
            )
        F.blit(C.notice_board(F, L, 280.0, 140.0, seed=4), 780.0, 600.0)
        F.blit(
            room.door(F, 130.0, 290.0, L, col="#8A6A4E", open_k=round(_door_k(t), 2)),
            DOOR_X,
            C.CORR_FLOOR_Y + 2,
        )
        room.clock(F, DOOR_X, 470.0, 34.0, t, L, rate=6.0)
        F.blit(C.water_cooler(F, L), 120.0, 872.0)
        F.blit(C.potted(F, L, 1.1, seed=3), 1870.0, 880.0)
        for x in CHAIR_X:
            F.blit(room.chair(F, 115.0, L, facing=1, col="#6E7E8E"), x, SEAT_Y)
        order = sorted(PLAN, key=lambda p: (p["arrive"] is not None, -p["x0"]))
        for p in order:
            _queuer(F, L, p, t)
    with F.layer(1.0):
        dark = L.but(key=(0.45, 0.4, 0.36), amb=(0.26, 0.24, 0.26), rim=(0.5, 0.42, 0.3))
        F.blit(C.potted(F, dark, 1.9, seed=8, leaf="#3C5A3A"), 190.0, 1180.0, blur=3.0)
    with F.screen():
        fx.motes(F, 40, (0, 140, 1920, 900), L, a=0.35, seed=30)


# ---------------------------------------------------------------------------------------------
# P31 · the interview room
# ---------------------------------------------------------------------------------------------
TABLE_X, TABLE_Y = 972.0, 866.0
PANEL = ((850.0, 0.42), (965.0, 0.5), (1088.0, 0.36))  # interviewers: x, how bent over the papers
IDOOR_X, ICHAIR_X, IY = 500.0, 650.0, 885.0
UP = 201.97  # the accent: the middle one looks up
MEET = (856.0, 752.0)  # where the two hands meet


def _shake(t: float) -> float:
    """The handshake's two small pumps."""
    return (
        4.0 * math.sin((t - 202.62) * 2 * math.pi * 1.6) * C.bumpy(t, 202.62, 203.9)
        if t > 202.62
        else 0.0
    )


def _interviewer(F, L, i: int, t: float) -> None:
    x, bent = PANEL[i]
    look = C.staff(40 + i, top=("#8E8A7E", "#5E6E8A", "#9A6E5A")[i])
    h = 230.0
    y = 846.0
    Ps = sit(look, seat=0.5, base=STAND.but(yaw=-1.12 - 0.08 * i, lean=0.55 * bent / 0.4, eye=0.35))
    write_ = 0.03 * math.sin(t * 7.0 + i * 2.0) * (0.5 + 0.5 * math.sin(t * 0.9 + i))
    Ps = Ps.but(hp=bent * 3.0, rh=(0.62 + write_, -0.36 + write_, 0.12), lh=(0.55, -0.42, 0.14))
    if i != 1 or t < UP:
        figure(
            F,
            x,
            y,
            h,
            alive(Ps, t, 40 + i, amt=0.6),
            look,
            seed=40 + i,
            props={
                "hand_r": lambda R, J: props.marker(R, J["handr"][0] - 2, J["handr"][1] - 4, 14.0)
            },
        )
        return
    # the one in the middle looks up, stands and holds out a hand
    up = smooth((t - UP) / 0.22)
    w = 1.0 - smooth((t - UP - 0.05) / 0.4)
    Pst = STAND.but(yaw=-1.5, lean=0.4)
    P = mixp(Pst, Ps.but(hp=lerp(bent * 3.0, -0.05, up), eye=lerp(0.35, 1.0, up)), w)
    P = P.but(
        lean=P["lean"] + 0.3 * 4.0 * w * (1.0 - w),
        yaw=lerp(-1.2, -1.5, smooth((t - UP - 0.05) / 0.4)),
        mouth=0.35 * smooth((t - UP - 0.3) / 0.4),
    )
    reach = smooth((t - UP - 0.22) / 0.38)
    if reach > 0:

        target = hand_at(look, P, "r", -(MEET[0] - x) / h, (y - MEET[1] - _shake(t)) / h, 0.05)
        P = P.but(rh=tuple(lerp(a, b, reach) for a, b in zip(P["rh"], target)))
    figure(F, x, y, h, alive(P, t, 41, amt=0.5), look, seed=41)


def _him31(F, L, t: float) -> None:
    look, h = C.SUIT, 240.0
    d = dist_keys(
        [
            (196.85, 0.0),
            (198.1, ICHAIR_X + FWD - IDOOR_X),
            (202.3, ICHAIR_X + FWD - IDOOR_X),
            (202.8, ICHAIR_X + FWD - IDOOR_X + 70.0),
        ]
    )
    g = gait(t, IDOOR_X, d, look, h, face=1, hold="r", base=STAND.but(rh=(0.04, -0.9, 0.08)))
    w = C.kv(t, [(198.1, 0.0), (198.55, 1.0), (202.03, 1.0), (202.43, 0.0)])
    Ps = sit(look, seat=0.5, lean=-0.03, base=STAND.but(yaw=1.57, hp=-0.05))
    talk = 0.0
    for a, b in ((198.95, 200.2), (200.5, 201.6)):
        talk = max(talk, C.bumpy(t, a, b) ** 0.3)
    Ps = Ps.but(mouth=0.55 * talk * abs(math.sin(t * 8.5)), brow=0.2)
    P = mixp(g.pose, Ps, w)
    P = P.but(lean=P["lean"] + 0.4 * 4.0 * w * (1.0 - w))
    x = g.x - FWD * w
    y = lerp(862.0, IY, smooth((t - 196.9) / 1.0))
    a = smooth((t - 196.5) / 0.4)
    P = P.but(
        yaw=lerp(0.4, 1.57, smooth((t - 196.85) / 0.4)) if t < 197.3 else P["yaw"],
        hp=P["hp"] + lerp(0.0, -0.12, smooth((t - UP) / 0.3)),
    )
    reach = smooth((t - 202.25) / 0.37)
    if reach > 0:

        target = hand_at(look, P, "r", (MEET[0] - x) / h, (y - MEET[1] - _shake(t)) / h, 0.05)
        P = P.but(rh=tuple(lerp(a_, b_, reach) for a_, b_ in zip(P["rh"], target)))
    P = alive(P, t, 21, amt=0.5)
    fold = 1.0 - reach

    def folder_fn(R, J):
        if fold <= 0.02:
            return
        hand = J["handr"]
        lap = (J["hipr"] + J["kneer"]) * 0.5 + (0.0, -0.05 * h)
        props.folder(
            R,
            lerp(hand[0] + 2, lap[0], w),
            lerp(hand[1] + 0.06 * h, lap[1], w),
            0.17 * h,
            rot=lerp(0.0, 1.5, w),
        )

    pr = {"hand_r": folder_fn} if t < 202.25 else {}
    if t >= 202.25:
        # the folder put down on the chair as he gets up
        F.blit(
            props.standing(
                F, "chairfolder", 60, 30, lambda R: props.folder(R, 0, -4, 40, rot=1.5, z=4.0), L
            ),
            ICHAIR_X,
            IY - 53.0,
        )
    figure(F, x, y, h, P, look, seed=21, a=a, props=pr)


def p31(F) -> None:
    t = F.t
    L = C.IROOM
    F.light = L
    F.cam = Cam.path(t, [(196.4, Cam(890.0, 650.0, 1.4)), (204.1, Cam(860.0, 672.0, 1.48))])
    with F.layer(1.0):
        C.street_through(F, L, C.IROOM_WINDOW, seed=7, t=t)
        F.blit(C.iroom(F, L), 0.0, 0.0)
        l, t0, r, b = C.IROOM_WINDOW
        F.blit(C.blinds(F, L, r - l, b - t0, 0.42), l, t0)
        room.sun_patch(
            F,
            [(l + 20, b + 30), (r, b + 30), (r + 240, 860), (l + 160, 860)],
            (1.0, 0.9, 0.7),
            a=0.18,
            blur=18.0,
        )
        F.blit(C.picture(F, L, 170.0, 120.0, seed=2), 250.0, 420.0)
        room.clock(F, 1520.0, 330.0, 30.0, t, L, rate=6.0)
        F.blit(C.potted(F, L, 1.3, seed=5), 1640.0, 870.0)
        F.blit(
            C.potted(
                F,
                L.but(key=(0.45, 0.4, 0.36), amb=(0.26, 0.24, 0.26)),
                2.2,
                seed=11,
                leaf="#3C5A3A",
            ),
            1560.0,
            1210.0,
            blur=3.0,
        )
        F.blit(
            room.door(
                F,
                120.0,
                280.0,
                L,
                col="#8A6A4E",
                open_k=round(
                    C.kv(t, [(196.4, 0.0), (196.7, 0.85), (197.4, 0.85), (197.9, 0.0)]), 2
                ),
            ),
            IDOOR_X,
            862.0,
        )
        _interviewer(F, L, 0, t)
        _interviewer(F, L, 2, t)
        _interviewer(F, L, 1, t)
        F.blit(C.panel_table(F, L, 440.0, 100.0), TABLE_X, TABLE_Y)
        for i, (x, _b) in enumerate(PANEL):
            F.blit(
                props.standing(
                    F,
                    f"papers{i}",
                    90,
                    30,
                    lambda R, i=i: (
                        C.sheet(R, -8, -3, 34.0, rot=1.5 + 0.1 * i, z=4.0, seed=i),
                        C.sheet(R, 12, -5, 34.0, rot=1.62, z=5.0, seed=i + 5),
                    ),
                    L,
                ),
                x - 30.0,
                TABLE_Y - 100.0,
            )
        F.blit(room.chair(F, 115.0, L, facing=1, col="#6E5A4A"), ICHAIR_X, IY)
        _him31(F, L, t)
    with F.screen():
        fx.motes(F, 40, (700, 140, 1500, 900), L, a=0.35, seed=31)


def draw(F) -> None:
    shots(F, ((SHOT[29], p29, 0.0), (SHOT[30], p30, 1.5), (SHOT[31], p31, 1.0)))
