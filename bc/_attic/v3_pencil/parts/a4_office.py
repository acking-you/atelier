"""Part 4b, the city: the office at night (236.416 to 259.05).

  236.416  LRC 50: the Man at his office window at night, his hand on the glass; the camera pulls
           back through the glass until his window is one of hundreds, lit, each with somebody at a
           desk; tower after tower the same
  243.14   LRC 51: the lit windows turn into rows of the same little figure, then back into windows
  247.53   LRC 52: the office at midnight down its aisle: rows of desks, backs bent to the screens,
           everyone typing on the beat; empty seats with dark screens; the Man at the nearest desk
  251.97   LRC 53: in the dark glass his reflection; beyond it, far down on the empty street, under
           the one lamp that is lit, the Boy looks up at him; the camera pushes past the reflection
           toward the Boy
  256.42   the Man at his desk by the window: he stands up, the chair rolling back; he looks down
           once more, turns and runs out (to the left) as the band stops (259.05)
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from bc.book import world as w
from bc.book.act import Persp, alive, body_pt, hand_at, sit, turn
from bc.book.canvas import Cam, MOODS
from bc.book.cast import CHILD, crowd_look, him
from bc.book.compose import alpha_layer, clip
from bc.book.core import A, BAND_BOT, BAND_TOP, H, W, clamp, ease, ease_io, ellipse, hexc, lerp, mix, rnd, \
    rrect_pts, seg, shade, smooth
from bc.book.figure import HALF_PI, STAND, build_of, figure, mixp
from bc.book.gait import BEAT0, BEAT_S, gait, speed_keys
from bc.book.mini import mini
from bc.book.pencil import dot, fill, glow, line, loop, shadow, wash
from bc.story import SEED

from . import _city as cty

SPAN = (236.4161, 259.05)
CUTS = (247.5272, 251.9717, 256.4161)

SM = SEED["man"]
MAN = him(25)
NIGHT = MOODS["night"]
OFFICE = replace(MOODS["lamp"], tint=hexc("#B4BED2"))        # the screens' cold light
FACADE = hexc("#2A3048")
WARM, COOL, OFF = hexc("#F2DDA4"), hexc("#DCE6EE"), hexc("#323A55")
SCREEN = hexc("#DDEBFF")


def _tap(t: float, k: int = 0) -> float:
    """A key struck on the beat (1 at the beat, gone in a tenth of a second); k shifts by half beats."""
    f = ((t - BEAT0) / BEAT_S + 0.5 * k) % 1.0
    return math.exp(-f / 0.12)


# ---------------------------------------------------------------------------------------------
# 236.416 the window grid
# ---------------------------------------------------------------------------------------------
CW, CH = 120.0, 100.0
COLS, ROWS = 15, 26
I0, J0 = 9, 7
X0, Y0 = 960.0 - (J0 + 0.5) * CW, 540.0 - (I0 + 0.5) * CH
MORPH = (243.1, 247.25)


def _zoom(t: float) -> float:
    u = ease_io(seg(t, 236.4161, 243.0828), 2.0)
    return math.exp(lerp(math.log(7.2), math.log(0.42), u)) * (1.0 - 0.07 * ease(seg(t, 243.0828, 247.5272)))


def _morph(t: float, i: int, j: int) -> float:
    d = 0.05 * math.hypot(i - I0, (j - J0) * 1.2) + 0.12 * rnd(i * 41 + j, 9)
    return ease(seg(t, MORPH[0] + d, MORPH[0] + d + 0.45)) * (1.0 - ease(seg(t, MORPH[1] - 1.1 + d * 0.5,
                                                                             MORPH[1] - 0.6 + d * 0.5)))


def _little(F, l: float, tp: float, r: float, b: float, col, a: float) -> None:
    """The one little figure every window turns into: a person standing, arms at the sides."""
    ww, wh = r - l, b - tp
    cx = (l + r) / 2
    dot(F, cx, tp + wh * 0.2, wh * 0.11, col, a)
    body = A((cx - ww * 0.17, tp + wh * 0.36), (cx + ww * 0.17, tp + wh * 0.36), (cx + ww * 0.2, tp + wh * 0.66),
             (cx + ww * 0.1, tp + wh * 0.67), (cx + ww * 0.1, b - wh * 0.03), (cx - ww * 0.1, b - wh * 0.03),
             (cx - ww * 0.1, tp + wh * 0.67), (cx - ww * 0.2, tp + wh * 0.66))
    fill(F, body, col, a)


def _worker_cell(F, t: float, l: float, tp: float, r: float, b: float, k: int, px: float) -> None:
    """One lit window close enough to see into: the room, a desk with its screen, somebody at it
    typing (or the empty chair)."""
    ww, wh = r - l, b - tp
    face = 1 if rnd(k, 3) < 0.5 else -1
    here = rnd(k, 4) < 0.8
    # the ceiling light, the back wall's skirting
    line(F, A((l + ww * 0.15, tp + wh * 0.05), (r - ww * 0.15, tp + wh * 0.05)), wh * 0.035, hexc("#FFFBEA"), 0.9,
         seed=k, wob=0.1, twice=0)
    line(F, A((l, b - wh * 0.08), (r, b - wh * 0.08)), wh * 0.012, a=0.35, seed=k + 1, twice=0)
    h = wh * 0.88
    dx = l + ww * (0.62 if face > 0 else 0.38)
    dtop = b - h * 0.43
    desk = A((dx - ww * 0.18, dtop), (dx + ww * 0.18, dtop), (dx + ww * 0.18, dtop + wh * 0.03),
             (dx - ww * 0.18, dtop + wh * 0.03))
    for lx in (dx - ww * 0.15, dx + ww * 0.15):
        line(F, A((lx, dtop), (lx, b)), ww * 0.015, hexc("#7E705E"), 1.0, seed=k + 2, wob=0.1, twice=0)
    fill(F, desk, hexc("#B9A88C"))
    mx = dx - face * ww * 0.12
    Ms = A((mx - face * ww * 0.015, dtop - wh * 0.2), (mx + face * ww * 0.015, dtop - wh * 0.21),
           (mx + face * ww * 0.015, dtop), (mx - face * ww * 0.015, dtop))
    fill(F, Ms, hexc("#3A3A40"))
    glow(F, mx - face * ww * 0.05, dtop - wh * 0.12, wh * 0.3, SCREEN, 0.35)
    sx = dx - face * ww * 0.36
    if not here:
        # the chair pushed back, the screen dark
        line(F, A((sx - face * ww * 0.06, b - h * 0.27), (sx - face * ww * 0.08, b - h * 0.6)), ww * 0.025,
             hexc("#2E3140"), 1.0, seed=k + 3, wob=0.1, twice=0)
        line(F, A((sx - face * ww * 0.06, b - h * 0.27), (sx + face * ww * 0.08, b - h * 0.27)), ww * 0.03,
             hexc("#2E3140"), 1.0, seed=k + 4, wob=0.1, twice=0)
        return
    lk = crowd_look(k)
    yaw = face * HALF_PI
    P = sit(lk, seat=0.52, feet=0.45, hands=None).but(yaw=yaw, lean=0.12, hp=0.15)
    tap = _tap(t, k % 2) * 0.012
    kb = body_pt(mx - face * ww * 0.08, dtop - wh * 0.005, sx, b, h, yaw, depth=0.0)
    for side, o in (("l", 0.05), ("r", -0.05)):
        tgt = kb + np.array([0.0, tap if side == "r" else 0.012 - tap, o])
        P[side + "h"] = hand_at(lk, P, side, tgt)
    P = alive(P, t, k, 0.4)
    if px > 420.0:
        figure(F, sx, b, h, P, lk, seed=k)
    else:
        mini(F, sx, b, h, P, lk, seed=k)


def _him_cell(F, t: float, l: float, tp: float, r: float, b: float) -> None:
    """His window: the office behind him, half dark; he stands at the glass, a hand on it."""
    ww, wh = r - l, b - tp
    wash(F, A((l, tp), (r, tp), (r, b), (l, b)), hexc("#C9BFA8"), 1.0, seed=5, edge=0.0, inset=0, tex=0.5)
    wash(F, A((l, tp), (r, tp), (r, tp + wh * 0.1), (l, tp + wh * 0.1)), hexc("#9E9688"), 1.0, seed=6, edge=0.0,
         inset=0, tex=0.4)
    for k, x in enumerate((0.12, 0.62)):
        line(F, A((l + ww * x, tp + wh * 0.06), (l + ww * (x + 0.22), tp + wh * 0.06)), wh * 0.03,
             hexc("#FFFBEA") if k == 0 else hexc("#BDB6A8"), 0.95, seed=7 + k, wob=0.1, twice=0)
    # the clock on the back wall at ten to twelve
    cx, cy, R = l + ww * 0.2, tp + wh * 0.28, wh * 0.055
    wash(F, ellipse(cx, cy, R, R, 24), hexc("#F4F0E6"), 1.0, seed=8, edge=0.05)
    loop(F, ellipse(cx, cy, R, R, 24), R * 0.12, seed=8)
    for ang, L in ((math.radians(-90.0), 0.8), (math.radians(-150.0), 0.55)):
        line(F, A((cx, cy), (cx + math.cos(ang) * R * L, cy + math.sin(ang) * R * L)), R * 0.12, seed=9,
             wob=0.1, twice=0)
    # desks behind him with their screens, one still lit
    for k, (x, lit) in enumerate(((0.1, 0.0), (0.7, 1.0))):
        dl, dr, dt = l + ww * x, l + ww * (x + 0.22), b - wh * 0.36
        fill(F, A((dl, dt), (dr, dt), (dr, dt + wh * 0.025), (dl, dt + wh * 0.025)), hexc("#9E8E74"))
        Mq = A((dl + ww * 0.05, dt - wh * 0.14), (dr - ww * 0.05, dt - wh * 0.14), (dr - ww * 0.05, dt - wh * 0.01),
               (dl + ww * 0.05, dt - wh * 0.01))
        fill(F, Mq, mix(hexc("#3A3A40"), SCREEN, lit))
        if lit:
            glow(F, (dl + dr) / 2, dt - wh * 0.08, wh * 0.25, SCREEN, 0.3)
    h = wh * 0.95
    x = l + ww * 0.47
    P = alive(STAND.but(yaw=0.08, eye=0.72, mouth=0.0, brow=0.25, hp=0.04), t, SM, 0.3)
    P["rh"] = hand_at(MAN, P, "r", np.array([0.3, 0.8, -0.13]))
    figure(F, x, b + wh * 0.02, h, P, MAN, seed=SM)


def _tower(F, t: float, x0: float, y0: float, seed: int, him_here: bool = False) -> None:
    """A tower's face of COLS x ROWS windows from (x0, y0) in the current layer."""
    vl, vt, vr, vb = F.view(20)
    tw, th = COLS * CW, ROWS * CH
    if x0 > vr or x0 + tw < vl or y0 > vb or y0 + th < vt:
        return
    fill(F, A((x0, max(y0, vt)), (x0 + tw, max(y0, vt)), (x0 + tw, min(y0 + th, vb)), (x0, min(y0 + th, vb))), FACADE)
    if y0 > vt:
        line(F, A((x0, y0), (x0 + tw, y0)), 2.0, hexc("#5A6280"), 0.8, seed=seed, twice=0)
    px = F.s(CW)
    j0, j1 = max(0, int((vl - x0) // CW)), min(COLS, int((vr - x0) // CW) + 1)
    i0, i1 = max(0, int((vt - y0) // CH)), min(ROWS, int((vb - y0) // CH) + 1)
    for i in range(i0, i1):
        for j in range(j0, j1):
            l, tp = x0 + j * CW + CW * 0.1, y0 + i * CH + CH * 0.12
            r, b = l + CW * 0.8, tp + CH * 0.76
            k = seed * 977 + i * 53 + j
            m = _morph(t, i, j)
            if him_here and i == I0 and j == J0:
                if px > 30.0:
                    with clip(F, A((l, tp), (r, tp), (r, b), (l, b))):
                        _him_cell(F, t, l, tp, r, b)
                else:
                    fill(F, A((l, tp), (r, tp), (r, b), (l, b)), WARM)
            else:
                on = rnd(k, 1) < 0.82
                col = (mix(WARM, COOL, 0.8) if rnd(k, 2) < 0.35 else WARM) if on else OFF
                Q = A((l, tp), (r, tp), (r, b), (l, b))
                fill(F, Q, col if m < 1.0 else FACADE)
                if on and m < 1.0:
                    if px > 150.0:
                        with clip(F, Q):
                            _worker_cell(F, t, l, tp, r, b, k, px)
                    elif px > 14.0 and rnd(k, 4) < 0.8:
                        # far: the back of a head and shoulders over a screen's light
                        hx = l + CW * (0.3 + 0.2 * rnd(k, 5))
                        sc = mix(col, hexc("#3A3A48"), 0.75)
                        dot(F, hx, tp + CH * 0.42, CH * 0.075, sc)
                        fill(F, A((hx - CW * 0.1, b), (hx - CW * 0.08, tp + CH * 0.52), (hx + CW * 0.08, tp + CH * 0.52),
                                  (hx + CW * 0.1, b)), sc)
                        fill(F, A((hx + CW * 0.16, tp + CH * 0.46), (hx + CW * 0.3, tp + CH * 0.46),
                                  (hx + CW * 0.3, tp + CH * 0.58), (hx + CW * 0.16, tp + CH * 0.58)), SCREEN)
                if m > 0.0:
                    fill(F, Q, FACADE, m)
                    _little(F, l, tp, r, b, WARM, m)
            if px > 60.0:
                Q = A((l, tp), (r, tp), (r, b), (l, b))
                loop(F, Q, CW * 0.012, hexc("#8E96AE"), 0.8, seed=k, wob=0.2, twice=0)
                if px > 110.0:
                    line(F, A((l + CW * 0.1, b - CH * 0.1), (l + CW * 0.34, tp + CH * 0.08)), CW * 0.04,
                         hexc("#FFFFFF"), 0.07, seed=k, wob=0.1, twice=0)


def grid(F) -> None:
    t = F.t
    F.mood = NIGHT
    z = _zoom(t)
    F.cam = Cam(960.0, 538.0, z)
    w.sky(F)
    with F.layer(0.0):
        w.stars(F, 40, seed=3, a=0.5)
    tw = COLS * CW
    for p, dx in ((0.55, (-2.6, -0.9, 0.8, 2.5)), (0.75, (-1.75, 1.7))):
        with F.layer(p):
            for k, d in enumerate(dx):
                _tower(F, t, X0 + d * tw * 1.12, Y0 + 260.0 * (k % 2) - 300.0, seed=20 + int(p * 10) + k)
    with F.layer(1.0):
        for k, d in enumerate((-1.18, 0.0, 1.18)):
            _tower(F, t, X0 + d * tw, Y0 + (0.0 if d == 0.0 else 500.0), seed=7 + k, him_here=d == 0.0)


# ---------------------------------------------------------------------------------------------
# 247.53 the office at midnight, down the aisle
# ---------------------------------------------------------------------------------------------
ROWS_Z = (3.1, 5.5, 7.9, 10.3, 12.7, 15.1)
SEATS_X = (-4.1, -2.7, -1.35, 1.35, 2.7, 4.1)
HIM_SEAT = (0, 4)                 # row, seat: the nearest row, right of the aisle
DARK = hexc("#252B40")
CHAIR = hexc("#2B2E3C")


def _seat_state(r: int, s: int) -> str:
    if (r, s) == HIM_SEAT:
        return "him"
    u = rnd(r * 13 + s, 7)
    return "empty" if u < 0.3 else "here"


def _box(F, pr, x0, x1, y0, y1, z0, z1, top, front, side, a: float = 1.0, ink: float = 0.5) -> None:
    """A box in the room: its front, its top (from above) and the side that faces the aisle."""
    if x1 < 0.0:
        S = A(cty.pp(pr, x1, y0, z0), cty.pp(pr, x1, y1, z0), cty.pp(pr, x1, y1, z1), cty.pp(pr, x1, y0, z1))
        fill(F, S, side, a)
    elif x0 > 0.0:
        S = A(cty.pp(pr, x0, y0, z0), cty.pp(pr, x0, y1, z0), cty.pp(pr, x0, y1, z1), cty.pp(pr, x0, y0, z1))
        fill(F, S, side, a)
    if pr.cam_h > y1:
        T = A(cty.pp(pr, x0, y1, z0), cty.pp(pr, x1, y1, z0), cty.pp(pr, x1, y1, z1), cty.pp(pr, x0, y1, z1))
        fill(F, T, top, a)
    Fq = cty.quad(pr, x0, x1, y0, y1, z0)
    fill(F, Fq, front, a)
    if ink > 0:
        loop(F, Fq, 1.2, a=ink * a, seed=int(abs(x0) * 10 + z0 * 7), wob=0.3, twice=0)


def _screen(F, pr, x: float, z: float, on: bool, t: float, k: int) -> None:
    """A monitor on a desk facing us, its stand; lit, it fills with lines of work, one a beat."""
    Q = cty.quad(pr, x - 0.28, x + 0.28, 0.82, 1.17, z)
    fill(F, Q, hexc("#2E3038"))
    S = cty.quad(pr, x - 0.25, x + 0.25, 0.85, 1.14, z - 0.005)
    fill(F, S, SCREEN if on else hexc("#1E2230"))
    a_, b_ = cty.pp(pr, x, 0.82, z), cty.pp(pr, x, 0.75, z)
    line(F, A(a_, b_), 0.05 * pr.scale(z), hexc("#2E3038"), 1.0, seed=k, wob=0.0, twice=0)
    if on:
        sc = pr.scale(z)
        glow(F, *cty.pp(pr, x, 1.0, z - 0.3), 0.9 * sc, SCREEN, 0.22)
        n = int(((t - BEAT0) / BEAT_S + k) % 9)
        for q in range(n):
            y = 1.1 - 0.03 * q
            L = 0.12 + 0.3 * rnd(k * 31 + q, 1)
            line(F, A(cty.pp(pr, x - 0.21, y, z - 0.01), cty.pp(pr, x - 0.21 + L, y, z - 0.01)), 0.008 * sc,
                 hexc("#8E9AB0"), 0.8, seed=k + q, wob=0.0, twice=0)


def _chair(F, pr, x: float, z: float, ang: float = 0.0, k: int = 0) -> None:
    """An office chair at (x, z), its back toward us (turned by ang radians when pushed back)."""
    sc = pr.scale(z)
    bx = x + 0.3 * math.sin(ang)
    a_, b_ = cty.pp(pr, bx, 0.47, z), cty.pp(pr, bx, 0.06, z)
    line(F, A(a_, b_), 0.05 * sc, CHAIR, 1.0, seed=k, wob=0.0, twice=0)
    for dx in (-0.25, 0.25):
        line(F, A(cty.pp(pr, bx, 0.06, z), cty.pp(pr, bx + dx, 0.03, z - 0.05)), 0.04 * sc, CHAIR, 1.0, seed=k + 1,
             wob=0.0, twice=0)
    S = A(cty.pp(pr, bx - 0.24, 0.48, z - 0.24), cty.pp(pr, bx + 0.24, 0.48, z - 0.24), cty.pp(pr, bx + 0.24, 0.48, z + 0.22),
          cty.pp(pr, bx - 0.24, 0.48, z + 0.22))
    fill(F, S, shade(CHAIR, 0.06))
    wb = 0.22 * abs(math.cos(ang)) + 0.04
    Bk = A(cty.pp(pr, bx - wb, 1.02, z - 0.27), cty.pp(pr, bx + wb, 1.02, z - 0.27), cty.pp(pr, bx + wb, 0.56, z - 0.27),
           cty.pp(pr, bx - wb, 0.56, z - 0.27))
    wash(F, Bk, CHAIR, 1.0, seed=k + 2, edge=0.1, tex=0.3)
    loop(F, Bk, 1.1, a=0.6, seed=k + 2, twice=0)


def office(F) -> None:
    t = F.t
    F.mood = OFFICE
    F.cam = Cam()
    cz = 1.3 * ease_io(seg(t, 247.5272, 251.9717), 2.0)
    pr = Persp(horizon=440.0, cam_h=1.55, f=880.0, cx=960.0 - 30.0 * seg(t, 247.5, 252.0))
    Z = lambda z: z - cz                                                    # noqa: E731
    with F.screen():
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, H + 60), (-60, H + 60)), DARK, 1.0, seed=1, edge=0.0, inset=0,
             tex=0.6)
        # the window wall at the end of the room: the night city in its panes
        zw = Z(17.0)
        Wq = cty.quad(pr, -6.0, 6.0, 0.0, 2.9, zw)
        with clip(F, Wq):
            wash(F, Wq, hexc("#1C2440"), 1.0, seed=2, edge=0.0, inset=0, tex=0.3)
            for k in range(9):
                x0 = -6.4 + 1.5 * k
                hh = 1.2 + 1.5 * rnd(k, 3)
                Tq = cty.quad(pr, x0, x0 + 1.2, 0.2, 0.2 + hh, zw + 0.01)
                fill(F, Tq, hexc("#2E3656"))
                for i in range(int(hh / 0.2)):
                    for j in range(5):
                        if rnd(k * 97 + i * 7 + j, 2) < 0.6:
                            y = 0.3 + 0.2 * i
                            fill(F, cty.quad(pr, x0 + 0.1 + 0.22 * j, x0 + 0.2 + 0.22 * j, y, y + 0.1, zw),
                                 WARM, 0.8)
        for k in range(9):
            x = -6.0 + 1.5 * k
            line(F, A(cty.pp(pr, x, 0.0, zw), cty.pp(pr, x, 2.9, zw)), 0.06 * pr.scale(zw), hexc("#3A4260"), 1.0,
                 seed=k, wob=0.0, twice=0)
        # the ceiling and its grid of light panels, most off at this hour
        for r, z0 in enumerate(ROWS_Z):
            for xa in (-3.6, -1.6, 0.6, 2.6):
                Q = A(cty.pp(pr, xa, 2.9, Z(z0 - 0.6)), cty.pp(pr, xa + 1.0, 2.9, Z(z0 - 0.6)),
                      cty.pp(pr, xa + 1.0, 2.9, Z(z0 + 0.6)), cty.pp(pr, xa, 2.9, Z(z0 + 0.6)))
                on = rnd(r * 7 + int(xa * 3), 4) < 0.25
                fill(F, Q, hexc("#EEF2E8") if on else hexc("#363C52"))
                if on:
                    glow(F, float(Q[:, 0].mean()), float(Q[:, 1].mean()), 160.0, hexc("#EEF2E8"), 0.12)
        # the rows, far to near
        for r in range(len(ROWS_Z) - 1, -1, -1):
            zr = Z(ROWS_Z[r])
            if zr < 0.6:
                continue
            for x0, x1 in ((-4.8, -0.8), (0.8, 4.8)):
                _box(F, pr, x0, x1, 0.72, 1.32, zr + 0.78, zr + 0.82, hexc("#4A5270"), hexc("#3E4662"),
                     hexc("#343B55"))
            for s, x in enumerate(SEATS_X):
                st = _seat_state(r, s)
                _screen(F, pr, x, zr + 0.62, st != "empty", t, r * 10 + s)
            for x0, x1 in ((-4.8, -0.8), (0.8, 4.8)):
                _box(F, pr, x0, x1, 0.0, 0.74, zr, zr + 0.8, hexc("#8E8270"), hexc("#5E5648"), hexc("#4E483E"))
            for s, x in enumerate(SEATS_X):
                st = _seat_state(r, s)
                zs = zr - 0.45
                if zs < 0.5:
                    continue
                sc = pr.scale(zs)
                gx, gy = pr.pt(x, zs)
                k = r * 10 + s
                if st == "empty":
                    _chair(F, pr, x - 0.35 * (1 if x < 0 else -1), zs - 0.5, ang=0.7 * (1 if x > 0 else -1), k=k)
                    continue
                lk = MAN if st == "him" else crowd_look(k)
                h = 1.74 * sc
                P = sit(lk, seat=0.57, feet=0.42, hands=None).but(yaw=math.pi + (0.06 if x < 0 else -0.06), lean=0.15,
                                                                  hp=0.12 + 0.1 * rnd(k, 2))
                tp = _tap(t, k % 2)
                for side, o in (("l", 0.08), ("r", -0.08)):
                    tgt = np.array([0.24, 0.43 + (0.01 * tp if side == "r" else 0.01 * (1 - tp)), o])
                    P[side + "h"] = hand_at(lk, P, side, tgt)
                P = alive(P, t, k, 0.4).but(pu=P["pu"] - 0.004 * tp)
                if st == "him":
                    P = P.but(hp=0.02, hy=0.25, lean=0.08)
                if h > 200.0:
                    figure(F, gx, gy, h, P, lk, seed=SM if st == "him" else k)
                else:
                    mini(F, gx, gy, h, P, lk, seed=k)
                _chair(F, pr, x, zs, k=k)


# ---------------------------------------------------------------------------------------------
# 251.97 the glass: his reflection; far down, the Boy under the one lamp
# ---------------------------------------------------------------------------------------------
BOY_AT = (1180.0, 600.0)
PUSH = (252.3, 256.3)


def _ry(x: float, y960: float) -> float:
    """y of a line along the street (it runs a little uphill to the right) through (960, y960)."""
    return y960 - 0.04 * (x - 960.0)


def _street(F, t: float) -> None:
    """The empty street seen from high above at night (world units): the road with its lanes and a
    crossing, the pavements, tree crowns, parked cars, the lamps, one lit, the Boy in its light."""
    x0, x1 = -600.0, 2600.0
    wash(F, A((x0, -300), (x1, -300), (x1, 1400), (x0, 1400)), hexc("#2C3242"), 1.0, seed=1, edge=0.0, inset=0,
         tex=0.6)
    road = A((x0, _ry(x0, 340.0)), (x1, _ry(x1, 340.0)), (x1, _ry(x1, 560.0)), (x0, _ry(x0, 560.0)))
    wash(F, road, hexc("#1E2330"), 1.0, seed=2, edge=0.0, inset=0, tex=0.7)
    for y0 in (340.0, 560.0):
        line(F, A((x0, _ry(x0, y0)), (x1, _ry(x1, y0))), 3.0, hexc("#5A6070"), 0.8, seed=int(y0), wob=0.2, twice=0)
    x = x0
    while x < x1:
        line(F, A((x, _ry(x, 450.0)), (x + 80.0, _ry(x + 80.0, 450.0))), 4.0, hexc("#8C8E86"), 0.7, seed=int(x) % 997,
             wob=0.1, twice=0)
        x += 160.0
    # the zebra crossing: bars along the road, one after another across it
    for k in range(7):
        y = _ry(860.0, 352.0 + 30.0 * k)
        Q = A((860.0, y), (990.0, y - 5.2), (990.0, y + 9.0), (860.0, y + 14.2))
        wash(F, Q, hexc("#9A9C94"), 0.65, seed=40 + k, edge=0.1, tex=0.4)
    for k, (cx, y9, col) in enumerate(((400.0, 372.0, "#6E5A58"), (560.0, 372.0, "#4E5E72"),
                                       (1500.0, 528.0, "#5E6A5A"), (1700.0, 528.0, "#7A7064"))):
        cy = _ry(cx, y9)
        C = rrect_pts(cx - 60, cy - 22, cx + 60, cy + 22, 16, 4)
        wash(F, C, hexc(col), 1.0, seed=50 + k, edge=0.1)
        wash(F, rrect_pts(cx - 20, cy - 18, cx + 22, cy + 18, 8, 3), hexc("#2A3040"), 1.0, seed=60 + k, edge=0.05)
        loop(F, C, 1.4, a=0.6, seed=50 + k)
    for k in range(10):
        cx = -500.0 + 330.0 * k
        for y9, sgn in ((262.0, 1), (680.0, -1)):
            R = 70.0 + 20.0 * rnd(k, 2 + sgn)
            cy = _ry(cx, y9)
            wash(F, ellipse(cx, cy, R, R * 0.9, 24), hexc("#1E3028"), 1.0, seed=70 + k, edge=0.2)
            wash(F, ellipse(cx - R * 0.2, cy - R * 0.2, R * 0.6, R * 0.5, 20), hexc("#2A4234"), 0.8, seed=80 + k,
                 edge=0.2)
    # the lamps along the near pavement, all out but the one over the Boy: seen from high above a
    # post reaches up the picture from its foot, its arm out over the pavement
    bx, by = BOY_AT
    cty.pool(F, bx, by, 240.0, hexc("#FFD48A"), 0.5, flat=0.42)
    for k, x in enumerate((420.0, 800.0, 1180.0, 1560.0)):
        lit = abs(x - bx) < 1.0
        fx, fy = x + 40.0, _ry(x + 40.0, 586.0)
        hx, hy = fx - 34.0, fy - 250.0
        line(F, A((fx, fy), (fx, hy + 6.0), (hx, hy)), 3.4, hexc("#4A4E5C"), 1.0, seed=90 + k, wob=0.1, twice=0)
        if lit:
            glow(F, hx, hy + 8.0, 120.0, hexc("#FFD48A"), 0.45)
            glow(F, hx, hy + 4.0, 30.0, hexc("#FFF2C8"), 0.7)
        wash(F, ellipse(hx, hy + 3.0, 11.0, 5.0, 12), hexc("#FFE6A8") if lit else hexc("#606470"), 1.0, seed=95 + k,
             edge=0.05)
    P = alive(STAND.but(yaw=-0.1, hp=-0.55, joy=0.5, mouth=0.4), t, 3, 0.5)
    shadow(F, bx, by, 16.0, 5.0, 0.3)
    figure(F, bx, by, 72.0, P, CHILD, seed=3)


def window_down(F) -> None:
    t = F.t
    F.mood = NIGHT
    u = ease_io(seg(t, *PUSH), 2.0)
    z = lerp(1.0, 3.4, u)
    F.cam = Cam.at(lerp(960.0, BOY_AT[0], u), lerp(540.0, BOY_AT[1] - 30.0, u), z)
    with F.layer(1.0):
        _street(F, t)
    with F.screen():
        # the glass: its frame and the reflection of him and the office, nearer, so it grows and goes
        gz = lerp(1.0, 4.5, u)
        fade = 1.0 - smooth(seg(t, 253.4, 255.4))
        with cty.zoom_about(F, gz, BOY_AT[0] * 0.5 + 480.0, 560.0):
            with alpha_layer(F, 0.3 * fade):
                for k in range(4):
                    x = 120.0 + 260.0 * k
                    fill(F, A((x, 200 + 20 * k), (x + 180, 190 + 20 * k), (x + 180, 214 + 20 * k), (x, 224 + 20 * k)),
                         hexc("#EEF2E8"))
                P = alive(STAND.but(yaw=-0.05, eye=0.75, mouth=0.0, brow=0.3), t, SM, 0.3)
                figure(F, 560.0, 560.0 + 0.9 * 1300.0, 1300.0, P, MAN, seed=SM)
            for x in (-40.0, 1530.0):
                fill(F, A((x, -200), (x + 46, -200), (x + 46, 1300), (x, 1300)), hexc("#3A4058"))
                line(F, A((x + 46, -200), (x + 46, 1300)), 1.6, hexc("#8E96AE"), 0.7, seed=int(x), twice=0)
            fill(F, A((-200, 905), (2200, 905), (2200, 940), (-200, 940)), hexc("#3A4058"))
            line(F, A((-200, 905), (2200, 905)), 1.6, hexc("#8E96AE"), 0.7, seed=3, twice=0)


# ---------------------------------------------------------------------------------------------
# 256.42 he stands up, and goes
# ---------------------------------------------------------------------------------------------
FLOOR_Y, H_STAND = 965.0, 560.0
SEAT_X = 760.0
UP = (256.85, 257.55)
TURN = (257.95, 258.4)
RUN = speed_keys([(258.4, 0.0), (258.75, 1500.0), (259.1, 2000.0)])


def stands(F) -> None:
    t = F.t
    F.mood = OFFICE
    F.cam = Cam()
    h = H_STAND
    with F.screen():
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, H + 60), (-60, H + 60)), DARK, 1.0, seed=1, edge=0.0, inset=0,
             tex=0.6)
        # the window at the right: the city at night, far down the street's one warm light
        Wq = A((1290, 150), (1920 + 60, 150), (1920 + 60, FLOOR_Y), (1290, FLOOR_Y))
        with clip(F, Wq):
            wash(F, Wq, hexc("#1C2440"), 1.0, seed=2, edge=0.0, inset=0, tex=0.3)
            for k in range(6):
                x0 = 1280.0 + 120.0 * k
                hh = 160.0 + 220.0 * rnd(k, 1)
                fill(F, A((x0, 700 - hh), (x0 + 100, 700 - hh), (x0 + 100, 700), (x0, 700)), hexc("#2E3656"))
                for i in range(int(hh / 26)):
                    for j in range(4):
                        if rnd(k * 31 + i * 5 + j, 2) < 0.55:
                            y = 700 - hh + 10 + 26 * i
                            fill(F, A((x0 + 10 + 22 * j, y), (x0 + 22 + 22 * j, y), (x0 + 22 + 22 * j, y + 12),
                                      (x0 + 10 + 22 * j, y + 12)), WARM, 0.85)
            glow(F, 1560.0, 880.0, 130.0, hexc("#FFD48A"), 0.45)
        for x in (1290.0, 1640.0):
            line(F, A((x, 150), (x, FLOOR_Y)), 14.0, hexc("#3A4058"), 1.0, seed=int(x), wob=0.0, twice=0)
        line(F, A((1290, 150), (1980, 150)), 14.0, hexc("#3A4058"), 1.0, seed=4, wob=0.0, twice=0)
        wash(F, A((-60, FLOOR_Y), (W + 60, FLOOR_Y), (W + 60, H + 60), (-60, H + 60)), hexc("#1E2234"), 1.0, seed=5,
             edge=0.0, inset=0, tex=0.6)
        # the desk and its screen
        dt = FLOOR_Y - 0.43 * h
        for lx in (880.0, 1230.0):
            line(F, A((lx, dt), (lx, FLOOR_Y)), 12.0, hexc("#6E6250"), 1.0, seed=int(lx), wob=0.1, twice=0)
        Dk = A((850, dt), (1260, dt), (1260, dt + 22), (850, dt + 22))
        wash(F, Dk, hexc("#9E8E74"), 1.0, seed=6, edge=0.1)
        loop(F, Dk, 1.6, a=0.7, seed=6)
        Mq = A((1040, dt - 170), (1058, dt - 176), (1058, dt - 8), (1040, dt - 6))
        fill(F, Mq, hexc("#3A3A40"))
        line(F, A((1049, dt - 8), (1049, dt)), 10.0, hexc("#3A3A40"), 1.0, seed=7, twice=0)
        glow(F, 950.0, dt - 100.0, 380.0, SCREEN, 0.35 * (1.0 - 0.6 * smooth(seg(t, *UP))))
        # him: at the screen, then up, the chair rolling away; a look down; he turns and runs
        up = smooth(seg(t, *UP))
        P0 = sit(MAN, seat=0.57, feet=0.45, hands=None).but(yaw=HALF_PI, lean=0.08)
        kb = body_pt(1000.0, dt - 4.0, SEAT_X, FLOOR_Y, h, HALF_PI)
        for side, o in (("l", 0.06), ("r", -0.06)):
            P0[side + "h"] = hand_at(MAN, P0, side, kb + np.array([0.0, 0.0, o]))
        P1 = STAND.but(yaw=HALF_PI, hp=0.3, lean=0.02)
        P = mixp(P0, P1, up).but(lean=lerp(0.08, 0.02, up) + 0.3 * math.sin(math.pi * up))
        P = alive(P, t, SM, 0.4).but(hy=-0.1 + 0.15 * up, hp=0.25 + 0.15 * up, eye=1.1, brow=0.4, mouth=0.3)
        x = SEAT_X + 60.0 * up
        if t > TURN[0]:
            P = turn(t, TURN[0], TURN[1], HALF_PI, -HALF_PI, MAN, base=P.but(hp=0.1))
        if t > TURN[1]:
            g = gait(t, x, RUN, MAN, h, yaw=-HALF_PI, run=1.0, cadence=2.0 / BEAT_S)
            P, x = g.pose.but(mopen=0.3, brow=0.4), g.x
        cx = SEAT_X - 10.0 - 140.0 * ease(seg(t, UP[0] + 0.1, UP[1] + 0.3))
        _office_chair(F, cx, FLOOR_Y, h)
        figure(F, x, FLOOR_Y, h, P, MAN, seed=SM, shadow_a=0.2)


def _office_chair(F, x: float, y: float, h: float) -> None:
    """An office chair side on, its back to the left (screen units)."""
    s = h / 1.75
    seat = y - 0.47 * s
    line(F, A((x, seat + 10), (x, y - 14)), 0.05 * s, CHAIR, 1.0, seed=46, wob=0.1, twice=0)
    for dx in (-0.28, 0.28):
        line(F, A((x, y - 16), (x + dx * s, y - 4)), 0.04 * s, CHAIR, 1.0, seed=47, wob=0.1, twice=0)
        dot(F, x + dx * s, y - 4, 0.035 * s, CHAIR)
    Sq = A((x - 0.25 * s, seat - 6), (x + 0.25 * s, seat - 6), (x + 0.24 * s, seat + 14), (x - 0.24 * s, seat + 14))
    wash(F, Sq, shade(CHAIR, 0.06), 1.0, seed=48, edge=0.1)
    Bk = A((x - 0.34 * s, seat - 0.6 * s), (x - 0.24 * s, seat - 0.62 * s), (x - 0.2 * s, seat - 0.04 * s),
           (x - 0.3 * s, seat - 0.02 * s))
    wash(F, Bk, CHAIR, 1.0, seed=49, edge=0.1)
    loop(F, Bk, 1.6, a=0.7, seed=49)
    loop(F, Sq, 1.4, a=0.6, seed=48)


SHOTS = ((236.4161, grid), (247.5272, office), (251.9717, window_down), (256.4161, stands))


def draw(F) -> None:
    fn = SHOTS[0][1]
    for t0, f in SHOTS:
        if F.t >= t0:
            fn = f
    fn(F)
