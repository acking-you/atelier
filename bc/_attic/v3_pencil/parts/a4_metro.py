"""Part 4a, the city: the metro (216.416 to 236.416).

  216.416  rush hour, from behind the crowd on the platform: the train comes in out of the tunnel
           on the left in a rush of wind; the Man (25: the blue shirt, the lanyard, the bag) waits
           in the queue at a door; at the platform's edge, in his own light, the Boy stands
           holding his hat on; the doors open (219.5), the queues go in and the Man is carried
           into the car; the Boy turns and walks the other way, toward us, against the crowd
  223.08   inside the car by the door, over the Man's shoulder: on the platform the Boy has
           stopped and looks back at him; LRC 48 (226.11) the doors close between them; the Man's
           hand on the glass; the Boy waves a little; the train pulls out and the Boy slides away
           in a smear of yellow; the platform's end, the tunnel; the Man's own face in the glass
  229.75   the city's days as panels laid on the page on the half bars: the video call with
           Grandma on her new phone; the rented room at dusk, the cat on the sill leaning into his
           hand; overtime with a cold takeaway; the rooftop at evening, cans with a colleague
"""
from __future__ import annotations

import math

import numpy as np

from bc.book import world as w
from bc.book.act import Persp, alive, body_pt, hand_at, sit, turn, wave_arm
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.cast import CHILD, crowd_look, him
from bc.book.cat import cat
from bc.book.compose import alpha_layer, clip, panel
from bc.book.core import A, BAND_BOT, BAND_TOP, H, W, clamp, ease, ease_io, ellipse, hexc, lerp, mix, rnd, \
    rrect_pts, seg, shade, smooth
from bc.book.figure import HALF_PI, STAND, Look, build_of, figure, mixp, solve
from bc.book.gait import BEAT0, BEAT_S, dist_keys, gait
from bc.book.mini import mini
from bc.book.pencil import dot, fill, glow, line, loop, shadow, wash
from bc.book.props import can, phone
from bc.story import SEED

from . import _campus as cmp
from . import _city as cty
from . import _village as vil

SPAN = (216.4161, 236.4161)
CUTS = (223.0828, 229.7494)

SM = SEED["man"]
MAN = him(25, pack=True)
MAN_IN = him(25)
H_MAN, H_BOY = 1.75, 1.25
COLLEAGUE = Look("colleague", heads=6.7, skin=hexc("#F0D0B4"), hair=hexc("#2A2422"), style="short",
                 top=hexc("#ECE8E0"), sleeve=1.0, bottom=hexc("#3A3F4C"), shoes=hexc("#2F2C2C"),
                 collar="shirt", width=1.06, belly=0.45)


def _walk(t: float, pr, x0: float, z0: float, tx: float, tz: float, dist, look, H_m: float):
    """A walk over a floor seen in perspective from (x0, z0) toward (tx, tz) (metres), dist(t)
    metres along the way: (screen x, screen y, h px, pose, z, x)."""
    dx, dz = tx - x0, tz - z0
    L = math.hypot(dx, dz) or 1.0
    fx, fz = dx / L, dz / L
    g = gait(t, 0.0, lambda u: dist(u) / H_m, look, 1.0, yaw=math.atan2(fx, -fz))
    d = g.d * H_m
    x, z = x0 + fx * d, z0 + fz * d
    sx, sy = pr.pt(x, z)
    return sx, sy, H_m * pr.scale(z), g.pose, z, x


def _hat_hold(look, P, k: float, side: str = "r"):
    """The hand on the hat's brim, holding it on in the wind (by k)."""
    if k <= 0.0:
        return P
    B = build_of(look)
    J = solve(look, P)
    s = 1.0 if side == "l" else -1.0
    tgt = J["head"] + np.array([0.03, 0.55 * B.R, s * 1.0 * B.R])
    hold = hand_at(look, P, side, tgt, J)
    P = P.but()
    P[side + "h"] = tuple(lerp(a_, b_, k) for a_, b_ in zip(P[side + "h"], hold))
    return P


# ---------------------------------------------------------------------------------------------
# 216.416 the platform, from behind the crowd
# ---------------------------------------------------------------------------------------------
PRM = Persp(horizon=470.0, cam_h=1.62, f=1050.0)
Z_EDGE, Z_CAR = 8.0, 8.6
T_STOP, FRONT_STOP, DECEL = 219.3, 7.5, 6.0
OPEN = (219.5, 219.95)
DOOR_X = (-4.3, 0.3, 4.9)
MAN_AT, BOY_AT = (0.45, 6.3), (-2.3, 7.0)


def _front(t: float) -> float:
    u = max(0.0, T_STOP - t)
    return FRONT_STOP - 0.5 * DECEL * u * u


def _queue() -> list:
    """The people queueing at the three doors: where each stands, which door they go in by, when."""
    out, taken = [], [MAN_AT, BOY_AT]
    i = 0
    for di, dx in enumerate(DOOR_X):
        n = 0
        while n < 7:
            i += 1
            x0 = dx + (rnd(i, 1) - 0.5) * 1.7
            z0 = 4.5 + 2.9 * rnd(i, 2)
            if any(abs(x0 - a) < 0.55 and abs(z0 - b) < 0.6 for a, b in taken):
                continue
            taken.append((x0, z0))
            n += 1
            tx = dx + (rnd(i, 3) - 0.5) * 0.5
            tz = Z_CAR + 0.5 + 1.3 * rnd(i, 4)
            t_go = 219.9 + 0.36 * (7.4 - z0) + 0.25 * rnd(i, 5)
            L = math.hypot(tx - x0, tz - z0)
            out.append(dict(x0=x0, z0=z0, tx=tx, tz=tz, door=dx, t0=t_go, t1=t_go + L / 1.3, L=L, i=i,
                            H=1.6 + 0.2 * rnd(i, 6), phone=rnd(i, 7) < 0.45, big=z0 < 5.6))
    return out


QUEUE = _queue()
NEAR = ((-2.45, 3.0, 61), (2.55, 3.2, 63))      # two in the foreground at the frame's edges, waiting on


def _rider(F, pr, t: float, q: dict, doors: dict) -> tuple:
    """(z, draw) for one of the queue: standing, walking in, standing inside behind the doorway."""
    lk = crowd_look(q["i"])
    if t < q["t0"]:
        sx, sy = pr.pt(q["x0"], q["z0"])
        h, z = q["H"] * pr.scale(q["z0"]), q["z0"]
        P = alive(STAND.but(yaw=math.pi + 0.3 * (rnd(q["i"], 8) - 0.5), hp=0.35 if q["phone"] else 0.05), t, q["i"],
                  0.6)
    else:
        dist = dist_keys([(q["t0"], 0.0), (q["t1"], q["L"])])
        sx, sy, h, P, z, _x = _walk(t, pr, q["x0"], q["z0"], q["tx"], q["tz"], dist, lk, q["H"])

    def draw():
        if z > Z_CAR + 0.05:
            quad = doors.get(q["door"])
            if quad is None:
                return
            with cty.clip_quad(F, quad):
                mini(F, sx, sy, h, P, lk, seed=q["i"])
            return
        shadow(F, sx, sy, h * 0.16, h * 0.03, 0.16)
        if q["big"]:
            figure(F, sx, sy, h, P, lk, seed=q["i"])
        else:
            mini(F, sx, sy, h, P, lk, seed=q["i"])
    return z, draw


def _man_board(t: float, pr):
    """The Man: in the queue, carried in by it (219.95), turning round inside to face out."""
    x0, z0 = MAN_AT
    tx, tz = 0.15, 9.5
    L = math.hypot(tx - x0, tz - z0)
    if t < 219.95:
        sx, sy = pr.pt(x0, z0)
        P = alive(STAND.but(yaw=math.pi + 0.08, hp=0.12), t, SM, 0.6)
        return sx, sy, H_MAN * pr.scale(z0), P, z0
    dist = dist_keys([(219.95, 0.0), (222.4, L)])
    sx, sy, h, P, z, _x = _walk(t, pr, x0, z0, tx, tz, dist, MAN, H_MAN)
    if t > 222.4:
        T = turn(t, 222.45, 223.4, math.pi - 0.09, 2.0 * math.pi - 0.1, MAN)
        P = mixp(P, T, smooth(seg(t, 222.4, 222.7)))
    return sx, sy, h, P, z


def _boy_platform(t: float, pr):
    """The Boy at the platform's edge in the trains' wind, holding his hat on; when the queues go
    in (219.95) he turns round and walks toward us, against them."""
    x0, z0 = BOY_AT
    hold = smooth(seg(t, 217.2, 217.7))
    if t < 220.65:
        sx, sy = pr.pt(x0, z0)
        P = alive(STAND.but(yaw=math.pi + 0.25, hp=-0.05), t, 3, 0.6)
        if t > 219.95:
            P = turn(t, 219.95, 220.65, math.pi + 0.25, 2.0 * math.pi - 0.2, CHILD, base=P)
        z = z0
        h = H_BOY * pr.scale(z0)
    else:
        tx, tz = -2.9, 4.0
        dist = dist_keys([(220.65, 0.0), (223.6, math.hypot(tx - x0, tz - z0))])
        sx, sy, h, P, z, _x = _walk(t, pr, x0, z0, tx, tz, dist, CHILD, H_BOY)
        P = P.but(joy=0.2, hp=-0.05)
    return sx, sy, h, _hat_hold(CHILD, P, hold), z


def platform(F) -> None:
    t = F.t
    F.mood = MOODS["subway"]
    F.cam = Cam()
    pr = PRM
    front = _front(t)
    v = max(0.0, DECEL * (T_STOP - t))
    open_ = ease(seg(t, *OPEN))
    with F.screen(), cty.zoom_about(F, 1.0 + 0.06 * ease_io(seg(t, 216.4161, 223.0828), 2.0), 700.0, 600.0):
        cty.platform_far(F, pr, seed=10)
        # the headlight's light coming out of the tunnel ahead of the train
        fx, fy = cty.pp(pr, front, 0.9, Z_CAR)
        if fx < 300.0:
            k = clamp(1.0 + fx / 1600.0)
            glow(F, max(-60.0, fx + 60.0), fy, 700.0, hexc("#FFF6D8"), 0.45 * k)
        doors = dict(cty.metro(F, pr, front, z=Z_CAR, open_=open_, cars=3, speed=v, seed=20))
        cty.platform_floor(F, pr, Z_EDGE, seed=30)
        if fx < 1900.0 and v > 0.5:
            glow(F, fx + 120.0, cty.pp(pr, 0.0, 0.0, Z_EDGE)[1] + 10.0, 500.0, hexc("#FFF6D8"), 0.25 * clamp(v / 8.0))
        # leaflets blown along the platform's edge by the train's wind
        for k in range(3):
            u = t - 217.3 - 0.4 * k
            if 0.0 < u < 3.0:
                x = -8.5 + 7.0 * (1.0 - math.exp(-u * 0.9)) + 0.6 * k
                z = 7.3 + 0.25 * k
                px, py = cty.pp(pr, x, 0.06 + 0.12 * abs(math.sin(u * 5.0 + k)), z)
                s = 0.12 * pr.scale(z)
                ang = u * (6.0 + k)
                Q = np.array([[-s, -s * 0.6 * abs(math.cos(ang))], [s, -s * 0.6 * abs(math.cos(ang))],
                              [s, s * 0.6 * abs(math.cos(ang)) + 1], [-s, s * 0.6 * abs(math.cos(ang)) + 1]])
                c, sn = math.cos(ang * 0.5), math.sin(ang * 0.5)
                wash(F, Q @ np.array([[c, sn], [-sn, c]]) + (px, py), hexc("#F4F1E8"), 0.95, seed=k, edge=0.05, tex=0)
        # everyone, far to near
        things = [_rider(F, pr, t, q, doors) for q in QUEUE]
        mx, my, mh, MP, mz = _man_board(t, pr)

        def man():
            if mz > Z_CAR + 0.05:
                quad = doors.get(0.3)
                if quad is not None:
                    with cty.clip_quad(F, quad):
                        figure(F, mx, my, mh, MP, MAN, seed=SM)
                return
            shadow(F, mx, my, mh * 0.16, mh * 0.03, 0.16)
            figure(F, mx, my, mh, MP, MAN, seed=SM)
        things.append((mz, man))
        bx, by, bh, BP, bz = _boy_platform(t, pr)
        things.append((bz, lambda: figure(F, bx, by, bh, BP, CHILD, seed=3)))
        for x, z, i in NEAR:
            sx, sy = pr.pt(x, z)
            lk = crowd_look(i)
            P = alive(STAND.but(yaw=math.pi + 0.25 * (rnd(i, 1) - 0.5), hy=0.3 * (rnd(i, 2) - 0.5)), t, i, 0.6)
            things.append((z, lambda sx=sx, sy=sy, z=z, lk=lk, P=P, i=i:
                           figure(F, sx, sy, 1.72 * pr.scale(z), P, lk, seed=i)))
        things.sort(key=lambda q: -q[0])
        for _z, fn in things:
            fn()


# ---------------------------------------------------------------------------------------------
# 223.08 inside the car, over his shoulder
# ---------------------------------------------------------------------------------------------
PRC = Persp(horizon=470.0, cam_h=1.6, f=900.0)
Z_DOOR = 1.5
X_END = -4.5
DEPART, ACC = 227.0, 2.0
CLOSE = (226.0, 226.42)
BOY_IN = (0.98, 4.0)
MAN_IN_AT = (-0.2, 1.12)
GLASS_HAND = (1060.0, 640.0)
PASSERS = ((2.5, 1, 223.0, 1.5), (3.6, -1, 223.3, 1.4), (2.9, 1, 223.9, 1.6), (4.3, -1, 224.4, 1.3),
           (3.2, -1, 225.0, 1.5), (2.6, 1, 225.6, 1.6))


def _xo(t: float) -> float:
    u = max(0.0, t - DEPART)
    return 0.5 * ACC * u * u


def _leaves(F, pr, c: float) -> list:
    """The two door leaves sliding shut by c (0 open, in their pockets ... 1 shut); returns their
    windows (screen quads)."""
    out = []
    for side in (-1.0, 1.0):
        a0 = (-1.3 + 0.65 * c) if side < 0 else (0.65 - 0.65 * c)
        b0 = a0 + 0.65
        Lq = cty.quad(pr, a0, b0, 0.0, 2.0, Z_DOOR + 0.02)
        Wq = cty.quad(pr, a0 + 0.12, b0 - 0.12, 1.05, 1.85, Z_DOOR + 0.02)
        cty.holed(F, Lq, Wq, hexc("#B9BFC0"))
        wash(F, Wq, hexc("#CFE0E8"), 0.14, seed=int(side) + 5, edge=0.0, tex=0.0)
        line(F, A(Wq[0] + (30.0, 40.0), Wq[0] + (120.0, -10.0) + (0.0, 260.0)), 10.0, hexc("#FFFFFF"), 0.1,
             seed=7, wob=0.1, twice=0)
        loop(F, Lq, 1.8, a=0.75, seed=int(side) + 8)
        loop(F, Wq, 1.4, a=0.6, seed=int(side) + 10)
        out.append(Wq)
    return out


def _car_wall(F, pr) -> None:
    """The car's inside round the doorway: the wall with its windows, the door's frame, the line's
    map over the door, a grab pole."""
    door = cty.quad(pr, -0.65, 0.65, -0.3, 2.0, Z_DOOR)
    wl = cty.quad(pr, -2.6, -1.05, 1.0, 1.9, Z_DOOR)
    wr = cty.quad(pr, 1.05, 2.6, 1.0, 1.9, Z_DOOR)
    full = A((-80, -80), (W + 80, -80), (W + 80, H + 80), (-80, H + 80))
    cty.holed(F, full, [door, wl, wr], cty.CAR_IN)
    wash(F, A((-80, -80), (W + 80, -80), (W + 80, 200), (-80, 200)), shade(cty.CAR_IN, -0.03), 0.6, seed=3,
         edge=0.0, inset=0, tex=0.4)
    for Q in (wl, wr):
        loop(F, Q, 2.2, a=0.7, seed=4)
    fr = cty.quad(pr, -0.72, 0.72, -0.3, 2.07, Z_DOOR)
    cty.holed(F, fr, door, hexc("#9AA2A6"))
    loop(F, fr, 2.0, a=0.75, seed=5)
    loop(F, door, 1.6, a=0.6, seed=6)
    # the line's map: a strip of light over the door, the green line and its stations, this one lit
    mp = cty.quad(pr, -0.6, 0.6, 2.12, 2.3, Z_DOOR)
    wash(F, mp, hexc("#F6F4EC"), 1.0, seed=7, edge=0.05)
    loop(F, mp, 1.2, a=0.6, seed=7)
    y = (mp[0][1] + mp[2][1]) / 2
    line(F, A((mp[0][0] + 30, y), (mp[1][0] - 30, y)), 5.0, cty.LINE_G, 0.95, seed=8, wob=0.1, twice=0)
    for k in range(9):
        x = lerp(mp[0][0] + 40, mp[1][0] - 40, k / 8)
        dot(F, x, y, 7.0 if k != 3 else 10.0, hexc("#F6F4EC") if k != 3 else hexc("#E8553F"))
        loop(F, ellipse(x, y, 7.0, 7.0, 10), 1.0, a=0.6, seed=9 + k, twice=0)
    px = cty.pp(pr, 0.95, 0.0, 1.32)[0]
    line(F, A((px, -80), (px, H + 80)), 0.035 * pr.scale(1.32), cty.STEEL, 1.0, seed=10, wob=0.0, twice=0)
    line(F, A((px - 8, -80), (px - 8, H + 80)), 2.0, hexc("#FFFFFF"), 0.5, seed=11, wob=0.0, twice=0)


def car_inside(F) -> None:
    t = F.t
    F.mood = MOODS["subway"]
    F.cam = Cam()
    pr = PRC
    xo = _xo(t)
    vt = ACC * max(0.0, t - DEPART)
    with F.screen():
        xe = cty.platform_view(F, pr, xo, X_END, seed=200)
        # the platform: people hurrying past both ways, the Boy standing still
        things = []
        for k, (z, d, t0, vv) in enumerate(PASSERS):
            sc = pr.scale(z)
            lk = crowd_look(80 + k)
            g = gait(t, (-3.6 * d) * sc, lambda u, t0=t0, vv=vv: max(0.0, u - t0) * vv * sc, lk, 1.68 * sc,
                     yaw=d * HALF_PI)
            sx = pr.cx + g.x + xo * sc
            if g.x * d > 4.0 * sc or (sx < -300 or sx > W + 300):
                continue
            things.append((z, lambda sx=sx, z=z, g=g, lk=lk, sc=sc, k=k:
                           mini(F, sx, pr.pt(0.0, z)[1], 1.68 * sc, g.pose, lk, seed=80 + k)))
        bxm, bz = BOY_IN[0] + xo, BOY_IN[1]
        bx, by = pr.pt(bxm, bz)
        bh = H_BOY * pr.scale(bz)
        wv = smooth(seg(t, 226.5, 226.9))
        BP = alive(STAND.but(yaw=0.12, hp=0.12, joy=0.6 * smooth(seg(t, 224.4, 225.2)), mouth=0.45), t, 3, 0.6)
        if wv > 0:
            BP = BP.but(rh=wave_arm(t, wv * 0.8))

        def boy():
            smear = clamp((vt - 0.6) / 2.5)
            if smear > 0:
                for j in range(1, 5):
                    with alpha_layer(F, 0.22 * smear):
                        figure(F, bx - j * vt * 6.0 * pr.scale(bz) / 225.0 * 4.0, by, bh, BP, CHILD, seed=3)
            with alpha_layer(F, 1.0 - 0.45 * smear):
                figure(F, bx, by, bh, BP, CHILD, seed=3)
        things.append((bz, boy))
        things.sort(key=lambda q: -q[0])
        for _z, fn in things:
            fn()
        # the doors shutting
        c = ease(seg(t, *CLOSE))
        c = min(1.0, c + 0.03 * math.sin(math.pi * clamp((t - CLOSE[1]) / 0.2)))
        wins = _leaves(F, pr, c)
        # his face in the dark glass once the tunnel is outside: the mirror image of him turned to
        # follow the Boy, shown in the window beside his hand (his head hides the one behind it)
        dark = smooth(seg(xe, 0.4, 1.2))
        follow = smooth(seg(t, 227.3, 228.7))
        if dark > 0:
            zr = 2.0 * Z_DOOR - MAN_IN_AT[1]
            rx, ry = pr.pt(0.36, zr)
            P = alive(STAND.but(yaw=-0.12, hy=0.75 * follow, hp=0.1, eye=0.75, mouth=0.0, brow=0.3), t, SM, 0.3)
            with cty.clip_quad(F, wins[1]), alpha_layer(F, 0.34 * dark):
                figure(F, rx, ry, H_MAN * pr.scale(zr), P, MAN_IN, seed=SM)
        _car_wall(F, pr)
        # two of the crowd inside, at the right
        sway = 0.05 * math.sin(t * 2.1) * clamp(vt)
        for x, z, i in ((0.95, 1.25, 91), (1.75, 1.7, 92)):
            sx, sy = pr.pt(x, z)
            P = alive(STAND.but(yaw=math.pi - 0.45, lean=sway, hp=0.3), t, i, 0.5)
            figure(F, sx, sy, 1.72 * pr.scale(z), P, crowd_look(i), seed=i)
        # the Man by the door, over whose shoulder we look; his hand to the glass once it shuts
        mx, my = pr.pt(*MAN_IN_AT)
        mh = H_MAN * pr.scale(MAN_IN_AT[1])
        yaw = math.pi + 0.12
        P = alive(STAND.but(yaw=yaw, hp=0.12, lean=sway, hy=-0.75 * follow), t, SM, 0.5)
        reach = smooth(seg(t, 226.45, 227.0))
        if reach > 0:
            tgt = body_pt(GLASS_HAND[0] + 24.0 * follow, GLASS_HAND[1], mx, my, mh, yaw, depth=-0.2)
            P["rh"] = tuple(lerp(a_, b_, reach) for a_, b_ in zip(P["rh"], hand_at(MAN, P, "r", tgt)))
        figure(F, mx, my, mh, P, MAN, seed=SM)


# ---------------------------------------------------------------------------------------------
# 229.75 the city's days, as panels on the page
# ---------------------------------------------------------------------------------------------
PANELS = ((229.7494, (85.0, 165.0, 943.0, 530.0), -0.012), (230.8606, (977.0, 158.0, 1835.0, 523.0), 0.01),
          (231.9717, (95.0, 562.0, 953.0, 927.0), 0.008), (233.0828, (985.0, 555.0, 1843.0, 920.0), -0.01))


def _window_city(F, l: float, tp: float, r: float, b: float, lit: float, seed: int = 0) -> None:
    """A window onto the towers (screen units of the picture), the sky of the mood."""
    Wq = A((l, tp), (r, tp), (r, b), (l, b))
    with clip(F, Wq):
        w.sky(F, y0=tp, y1=b)
        x = l - 40.0
        k = 0
        while x < r + 40:
            wd = 110.0 + 90.0 * rnd(seed + k, 1)
            hh = (b - tp) * (0.45 + 0.5 * rnd(seed + k, 2))
            w.tower(F, x + wd / 2, b + 6, wd, hh, col=mix(F.mood.far, F.mood.shade, 0.3 + 0.3 * rnd(seed + k, 3)),
                    lit=lit, seed=seed + k, line_a=0.3)
            x += wd + 14.0
            k += 1
    loop(F, Wq, 3.0, seed=seed)
    line(F, A(((l + r) / 2, tp), ((l + r) / 2, b)), 3.0, a=0.8, seed=seed + 1)


def _p_call(F) -> None:
    """The first pay: Grandma on the new phone he sent her, waving; over his shoulder."""
    t = F.t
    F.mood = mix_mood(MOODS["indoor"], MOODS["dusk"], 0.35)
    F.cam = Cam()
    with F.screen():
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, H + 60), (-60, H + 60)), hexc("#D9CBB6"), 1.0, seed=1,
             edge=0.0, inset=0, tex=0.8)
        _window_city(F, 120.0, 230.0, 620.0, 700.0, 0.5, seed=5)
        glow(F, 1500.0, 300.0, 700.0, hexc("#FFE2B0"), 0.25)
        mx, my, mh = 1330.0, 1960.0, 1560.0
        yaw = math.pi + 0.62
        P = alive(STAND.but(yaw=yaw, hp=0.12, joy=0.8), t, SM, 0.4)
        ph = (860.0, 560.0)
        P["rh"] = hand_at(MAN_IN, P, "r", body_pt(ph[0] + 40.0, ph[1] + 120.0, mx, my, mh, yaw, depth=-0.3))
        P["lh"] = wave_arm(t, 0.8, side_on=False)

        def held(J):
            phone(F, ph[0], ph[1], 430.0, ang=0.04, lit=1.0, seed=7,
                  screen=lambda G, S: vil.grandma_screen(G, S, wave=1.0))
        figure(F, mx, my, mh, P, MAN_IN, seed=SM, props={"hand_r": held})


MX_ROOM = 1010.0


def _p_room(F) -> None:
    """The rented room at dusk: on the end of the narrow bed, his hand to the cat on the sill;
    outside, the towers' lights coming on."""
    t = F.t
    F.mood = mix_mood(MOODS["dusk"], MOODS["lamp"], 0.25)
    F.cam = Cam()
    with F.screen():
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, H + 60), (-60, H + 60)), hexc("#B9A898"), 1.0, seed=11,
             edge=0.0, inset=0, tex=0.8)
        wash(F, A((-60, 905), (W + 60, 905), (W + 60, H + 60), (-60, H + 60)), hexc("#8E7A6A"), 1.0, seed=12,
             edge=0.0, inset=0, tex=0.8)
        _window_city(F, 300.0, 240.0, 880.0, 640.0, 0.15 + 0.8 * seg(t, 230.9, 235.8), seed=13)
        wash(F, A((270, 640), (910, 640), (920, 664), (260, 664)), hexc("#E6DCCB"), 1.0, seed=14, edge=0.1)
        loop(F, A((270, 640), (910, 640), (920, 664), (260, 664)), 1.8, seed=14)
        # the shirts and the badge on the rail by the door
        line(F, A((1480, 250), (1820, 250)), 4.0, hexc("#6E6660"), 1.0, seed=15, wob=0.2)
        for k, x in enumerate((1540.0, 1660.0)):
            S = A((x, 262), (x + 46, 280), (x + 40, 470), (x - 40, 470), (x - 46, 280))
            wash(F, S, hexc("#AFC9E2"), 1.0, seed=16 + k, edge=0.15)
            loop(F, S, 1.6, seed=16 + k)
        line(F, A((1760, 255), (1748, 330), (1772, 330), (1760, 255)), 1.6, hexc("#3E66A8"), 1.0, seed=18)
        wash(F, rrect_pts(1742, 330, 1778, 376, 4, 3), hexc("#F2F0EA"), 1.0, seed=19, edge=0.05)
        loop(F, rrect_pts(1742, 330, 1778, 376, 4, 3), 1.2, seed=19)
        glow(F, 1300.0, 420.0, 520.0, hexc("#FFD08A"), 0.3)
        # the bed
        bed = A((930, 790), (1900, 790), (1900, 905), (930, 905))
        wash(F, bed, hexc("#E8E0D2"), 1.0, seed=20, edge=0.15, grad=0.1)
        loop(F, bed, 2.0, seed=20)
        wash(F, A((1560, 790), (1880, 790), (1880, 812), (1560, 812)), hexc("#7F9FB8"), 1.0, seed=21, edge=0.1)
        wash(F, rrect_pts(1700, 740, 1880, 792, 20, 4), hexc("#F6F2EA"), 1.0, seed=22, edge=0.1)
        loop(F, rrect_pts(1700, 740, 1880, 792, 20, 4), 1.6, seed=22)
        # the cat on the sill; it leans its head into his hand
        lean = smooth(seg(t, 231.6, 232.6)) * (0.8 + 0.2 * math.sin(t * 2.0))
        ch = cat(F, 835.0, 640.0, 120.0, facing=1, lean=lean,
                 blink=smooth(seg(t, 232.2, 232.6)))
        h = 620.0
        seat = (905.0 - 790.0) / (build_of(MAN_IN).leg * h)
        P = alive(sit(MAN_IN, seat=seat, feet=0.4, hands="knees").but(yaw=-0.75, hp=0.1, joy=0.5, mouth=0.4), t,
                  SM, 0.4)
        reach = smooth(seg(t, 231.2, 231.9))
        hx, hy = ch["head"]
        tgt = body_pt(hx + 10.0, hy - ch["R"] * 0.6, MX_ROOM, 905.0, h, P["yaw"], depth=-0.05)
        P["rh"] = tuple(lerp(a_, b_, reach) for a_, b_ in zip(P["rh"], hand_at(MAN_IN, P, "r", tgt)))
        figure(F, MX_ROOM, 905.0, h, P, MAN_IN, seed=SM)


def _p_late(F) -> None:
    """Overtime: alone at his desk with a cold takeaway, the screen's glow, the clock late."""
    t = F.t
    F.mood = MOODS["lamp"]
    F.cam = Cam()
    with F.screen():
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, H + 60), (-60, H + 60)), hexc("#2C3044"), 1.0, seed=31,
             edge=0.0, inset=0, tex=0.7)
        _window_city(F, 120.0, 200.0, 1180.0, 700.0, 0.85, seed=32)
        P_ = A((1340, 160), (1440, 160), (1440, 960), (1340, 960))
        wash(F, P_, hexc("#3A3E52"), 1.0, seed=33, edge=0.1)
        loop(F, P_, 1.6, a=0.6, seed=33)
        cx, cy, R = 1390.0, 330.0, 38.0
        wash(F, ellipse(cx, cy, R, R, 28), hexc("#F2EEE4"), 1.0, seed=34, edge=0.05)
        loop(F, ellipse(cx, cy, R, R, 28), 1.6, seed=34)
        for ang, L in ((math.radians(-60.0), 0.5), (math.radians(80.0), 0.75)):
            line(F, A((cx, cy), (cx + math.cos(ang) * R * L, cy + math.sin(ang) * R * L)), 2.4, seed=35, wob=0.1,
                 twice=0)
        # the partition and the desk
        wash(F, A((-60, 620), (1300, 620), (1300, 760), (-60, 760)), hexc("#59627A"), 1.0, seed=36, edge=0.1)
        loop(F, A((-60, 620), (1300, 620), (1300, 760), (-60, 760)), 1.6, a=0.7, seed=36)
        # the monitor on the desk, turned to him, its light on his face
        Mq = A((1080, 520), (1220, 500), (1220, 720), (1080, 704))
        wash(F, Mq, hexc("#DDEBFF"), 1.0, seed=38, edge=0.05)
        loop(F, Mq, 2.0, seed=38)
        line(F, A((1150, 712), (1150, 760)), 8.0, hexc("#3A3A40"), 1.0, seed=39, twice=0)
        glow(F, 1000.0, 560.0, 420.0, hexc("#CFE0FF"), 0.35)
        h = 640.0
        P = alive(sit(MAN_IN, seat=0.55, feet=0.42, hands="knees").but(yaw=HALF_PI - 0.4, hp=0.05, eye=0.7,
                                                                      mouth=0.0), t, SM, 0.3)
        J0 = solve(MAN_IN, P)
        bite = 0.5 - 0.5 * math.cos(math.pi * ((t - BEAT0) / BEAT_S % 2.0))
        mouth_pt = J0["head"] + np.array([0.06, -0.04, -0.03])
        box_pt = body_pt(920.0, 712.0, 760.0, 960.0, h, P["yaw"], depth=0.05)
        tgt = box_pt + (mouth_pt - box_pt) * bite
        P["rh"] = hand_at(MAN_IN, P, "r", tgt, J0)
        P["lh"] = hand_at(MAN_IN, P, "l", body_pt(1060.0, 752.0, 760.0, 960.0, h, P["yaw"], depth=-0.05), J0)

        def sticks(J):
            hx, hy = J["handr"]
            for d in (0.0, 9.0):
                line(F, A((hx - 6.0, hy + d - 4.0), (hx + 70.0, hy + d - 30.0)), 2.6, hexc("#B98E5A"), 1.0,
                     seed=44 + int(d), wob=0.1, twice=0)
        # his office chair: the back behind him, the seat, the post, the feet on their casters
        seat_y = 960.0 - 0.55 * build_of(MAN_IN).leg * h
        chair = hexc("#2E3140")
        line(F, A((700, seat_y + 12), (700, 948)), 10.0, chair, 1.0, seed=46, wob=0.1, twice=0)
        for dx in (-70.0, 70.0):
            line(F, A((700, 945), (700 + dx, 958)), 8.0, chair, 1.0, seed=47, wob=0.1, twice=0)
            dot(F, 700 + dx, 960.0, 8.0, chair)
        Bk = A((612, seat_y - 210), (650, seat_y - 215), (668, seat_y - 10), (632, seat_y - 6))
        wash(F, Bk, chair, 1.0, seed=48, edge=0.1)
        loop(F, Bk, 1.6, a=0.7, seed=48)
        line(F, A((650, seat_y - 8), (680, seat_y + 10)), 8.0, chair, 1.0, seed=49, wob=0.1, twice=0)
        Sq = A((628, seat_y - 6), (800, seat_y - 6), (796, seat_y + 14), (632, seat_y + 14))
        wash(F, Sq, shade(chair, 0.04), 1.0, seed=50, edge=0.1)
        loop(F, Sq, 1.6, a=0.7, seed=50)
        figure(F, 760.0, 960.0, h, P, MAN_IN, seed=SM, props={"hand_r": sticks})
        # the desk side on in front of him (over his knees), the cold takeaway on it
        desk = A((880, 760), (1500, 760), (1500, 788), (880, 788))
        for lx in (905.0, 1470.0):
            line(F, A((lx, 788), (lx, 1000)), 12.0, hexc("#8E7E68"), 1.0, seed=int(lx), wob=0.1, twice=0)
        wash(F, desk, hexc("#C9B79C"), 1.0, seed=37, edge=0.1)
        loop(F, desk, 1.8, seed=37)
        Bx = A((860, 715), (980, 715), (965, 760), (875, 760))
        wash(F, Bx, hexc("#F4F0E6"), 1.0, seed=40, edge=0.1)
        loop(F, Bx, 1.6, seed=40)
        for k in range(4):
            line(F, A((880 + 22 * k, 716), (890 + 22 * k, 706), (900 + 22 * k, 716)), 2.2, hexc("#D8B070"), 1.0,
                 seed=41 + k, twice=0)


def _p_roof(F) -> None:
    """The rooftop at evening: cans with a colleague, leaning on the parapet over the city; they
    knock the cans together on the bar."""
    t = F.t
    F.mood = MOODS["dusk"]
    F.cam = Cam()
    w.sky(F)
    with F.screen():
        w.clouds(F, (300.0, 1200.0), 250.0, 90.0, seed=51, drift=4.0)
        cmp.skyline(F, 735.0, seed=52, lit=0.25 + 0.3 * seg(t, 233.1, 236.4), hmax=330.0, col="#8E8AA8")
        roof = A((-60, 985), (W + 60, 985), (W + 60, H + 60), (-60, H + 60))
        wash(F, roof, hexc("#9C9694"), 1.0, seed=53, edge=0.0, grad=0.08, inset=0, tex=0.9)
        wall = A((-60, 712), (W + 60, 712), (W + 60, 985), (-60, 985))
        wash(F, wall, hexc("#B1AAA6"), 1.0, seed=56, edge=0.0, grad=0.1, light=(0, -1), inset=0, tex=0.9)
        cap = A((-60, 700), (W + 60, 700), (W + 60, 716), (-60, 716))
        wash(F, cap, hexc("#C9C2BC"), 1.0, seed=57, edge=0.0, inset=0, tex=0.6)
        line(F, A((-60, 700), (W + 60, 700)), 2.0, a=0.8, seed=54)
        line(F, A((-60, 716), (W + 60, 716)), 1.4, a=0.6, seed=58)
        line(F, A((-60, 985), (W + 60, 985)), 1.6, a=0.6, seed=59)
        w.railing(F, -60.0, W + 60.0, 700.0, h=60.0, gap=90.0, seed=55)
        clink = smooth(seg(t, 233.95, 234.2)) * (1.0 - smooth(seg(t, 234.5, 234.9)))
        meet = np.array([975.0, 545.0])
        for x, lk, yaw, side, sd, col in ((800.0, MAN_IN, math.pi + 0.22, "r", SM, "#D9534A"),
                                          (1150.0, COLLEAGUE, math.pi - 0.22, "l", 71, "#5C8FB8")):
            h = 640.0
            P = alive(STAND.but(yaw=yaw, lean=0.12, hy=(0.5 if side == "r" else -0.5) * clink, joy=0.6), t, sd, 0.5)
            rest = body_pt(x + (60.0 if side == "r" else -60.0), 690.0, x, 1010.0, h, yaw, depth=-0.12)
            up = body_pt(meet[0] + (-22.0 if side == "r" else 22.0), meet[1], x, 1010.0, h, yaw, depth=-0.15)
            J0 = solve(lk, P)
            P[side + "h"] = hand_at(lk, P, side, rest + (up - rest) * clink, J0)
            o = "l" if side == "r" else "r"
            P[o + "h"] = hand_at(lk, P, o, body_pt(x + (-80.0 if side == "r" else 80.0), 696.0, x, 1010.0, h, yaw,
                                                   depth=-0.12), J0)

            def held(J, side=side, col=col):
                hx, hy = J["hand" + side]
                can(F, hx, hy - 18.0, 70.0, col=col, seed=60 + len(side))
            figure(F, x, 1010.0, h, P, lk, seed=sd, props={"hand_" + side: held})
        if clink > 0.8:
            for k in range(5):
                g = k / 5 * math.tau
                line(F, A(meet + (math.cos(g) * 40.0, math.sin(g) * 40.0 - 30.0),
                          meet + (math.cos(g) * 70.0, math.sin(g) * 70.0 - 30.0)), 2.4, hexc("#FFF2C8"), 0.9,
                     seed=70 + k, twice=0)


def panels(F) -> None:
    t = F.t
    F.cam = Cam()
    F.mood = MOODS["indoor"]
    z = 1.0 + 0.1 * ease_io(seg(t, 234.1939, 236.4161), 2.0)
    l, tp, r, b = PANELS[3][1]
    with cty.zoom_about(F, z, (l + r) / 2, (tp + b) / 2):
        for (t0, rect, rot), fn in zip(PANELS, (_p_call, _p_room, _p_late, _p_roof)):
            panel(F, rect, fn, k=seg(t, t0, t0 + 0.3), seed=int(t0 * 10) % 7, rot=rot)


SHOTS = ((216.4161, platform), (223.0828, car_inside), (229.7494, panels))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
