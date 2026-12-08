"""Sets of the county school (part 2) and the school building the papers fly from: the street
to the gate, the building's face, the dorm's bunks, a classroom seen from the front in
perspective (evening study, the exam), the wall clock, the fan, the basketball hoop.

Signs, boards and books carry abstract marks only (blocks and bars), never letters or numerals.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from bc.book import vista as v
from bc.book import world as w
from bc.book.act import Persp, sit
from bc.book.compose import clip
from bc.book.core import A, TAU, clamp, ellipse, hexc, lerp, mix, rnd, rrect_pts, shade, sk
from bc.book.figure import STAND, Look, Pose, solve
from bc.book.mini import mini, stick
from bc.book.pencil import dot, glow, line, loop, shadow, wash

TRACK = hexc("#5D7DB8")
WHITE = hexc("#F3F1EA")
TILE = hexc("#E9E4D8")
GLASS = hexc("#9DB1C2")


def student(i: int, age: float = 15.0) -> Look:
    """One of the county school's students: the same tracksuit, a face of their own."""
    st = ("boy", "short", "buzz", "pony", "bob", "short", "parted", "pony")[int(rnd(i, 1) * 8)]
    k = clamp((age - 13.0) / 5.0)
    return Look(f"st{i}", heads=lerp(5.0, 6.0, k) + 0.4 * (rnd(i, 2) - 0.5),
                skin=hexc(("#F5D9BF", "#EFCFB2", "#F2D6BE")[i % 3]),
                hair=hexc(("#2E2724", "#3A2E2A", "#2A2422")[i % 3]), style=st, top=TRACK, sleeve=1.0,
                bottom=TRACK, stripe=WHITE, shoes=hexc("#ECEAE2"), glasses=rnd(i, 3) < 0.3,
                width=0.9 + 0.2 * rnd(i, 4), slim=0.95)


# ---------------------------------------------------------------------------------------------
# outside
# ---------------------------------------------------------------------------------------------
def building(F, l: float, b: float, r: float, t: float, floors: int = 5, cols: int = 10, seed: int = 0,
             a: float = 1.0, opened=None, inside=None, col=TILE, door: bool = True, line_a: float = 0.8) -> list:
    """The school building's face from l to r, from its foot b up to t (world units of the current
    layer): tiled wall, rows of windows, the entrance in the middle. opened(i, j) -> 0..1 how far
    window (floor i from the top, column j) is open; inside(i, j, rect) draws in an open window.
    Returns the window rectangles."""
    P = A((l, b), (l, t), (r, t), (r, b))
    wash(F, P, col, a, seed=seed, edge=0.15, grad=0.06, tex=0.7)
    if line_a > 0:
        loop(F, P, 2.0, a=a * line_a, seed=seed, boil=0.3)
    hgt = b - t
    fh = hgt / (floors + 0.35)
    for i in range(1, floors + 1):
        yy = t + fh * i + fh * 0.1
        line(F, A((l, yy), (r, yy)), 1.2, a=0.3 * a, seed=seed + i, wob=0.4, twice=0)
    # the roof's parapet
    wash(F, A((l - 10, t + 4), (l - 10, t - 22), (r + 10, t - 22), (r + 10, t + 4)), shade(col, -0.08), a,
         seed=seed + 7, edge=0.15)
    rects = []
    cw = (r - l) / cols
    mid = cols // 2
    for i in range(floors):
        wt = t + fh * (i + 0.25) + fh * 0.12
        wb = wt + fh * 0.5
        for j in range(cols):
            if door and i == floors - 1 and j in (mid - 1, mid):
                continue
            wl, wr = l + cw * (j + 0.18), l + cw * (j + 0.82)
            rects.append((i, j, (wl, wt, wr, wb)))
            k = opened(i, j) if opened else 0.0
            Wp = A((wl, wt), (wr, wt), (wr, wb), (wl, wb))
            if k > 0.02:
                wash(F, Wp, hexc("#4A4A52"), a, seed=seed + 100 + i * 31 + j, edge=0.05)
                if inside is not None:
                    with clip(F, Wp):
                        inside(i, j, (wl, wt, wr, wb))
                # the casements swung out to the sides
                pw = (wr - wl) * 0.5
                for side, x0 in ((-1, wl), (1, wr)):
                    ex = x0 + side * pw * 0.55 * k
                    Q = A((x0, wt), (ex, wt - 4 * k), (ex, wb + 4 * k), (x0, wb))
                    wash(F, Q, mix(GLASS, hexc("#FFFFFF"), 0.25), a, seed=seed + 200 + i * 31 + j + side, edge=0.1)
                    loop(F, Q, 1.2, a=0.7 * a, seed=seed + 300 + i * 31 + j + side, wob=0.3)
            else:
                wash(F, Wp, mix(GLASS, F.mood.sky0, 0.3), a, seed=seed + 100 + i * 31 + j, edge=0.12, grad=0.15,
                     light=(0.6, -1.0))
                line(F, A(((wl + wr) / 2, wt), ((wl + wr) / 2, wb)), 1.1, a=0.5 * a, seed=seed + 400 + j, twice=0)
            loop(F, Wp, 1.3, a=0.75 * a, seed=seed + 500 + i * 31 + j, wob=0.4)
    if door:
        dl, dr = l + cw * (mid - 0.8), l + cw * (mid + 0.8)
        dt = b - fh * 0.85
        D = A((dl, b), (dl, dt), (dr, dt), (dr, b))
        wash(F, D, hexc("#6E6A6E"), a, seed=seed + 8, edge=0.15)
        loop(F, D, 1.6, a=0.8 * a, seed=seed + 8)
        line(F, A(((dl + dr) / 2, dt), ((dl + dr) / 2, b)), 1.2, a=0.6 * a, seed=seed + 9, twice=0)
        # the board over the entrance: a red band with pale blocks (no letters)
        bt = dt - fh * 0.32
        wash(F, A((dl - 20, bt), (dr + 20, bt), (dr + 20, bt + fh * 0.2), (dl - 20, bt + fh * 0.2)), hexc("#B8483E"), a,
             seed=seed + 10, edge=0.15)
        for k in range(4):
            x0 = lerp(dl, dr, 0.08 + 0.23 * k)
            wash(F, A((x0, bt + fh * 0.05), (x0 + (dr - dl) * 0.15, bt + fh * 0.05), (x0 + (dr - dl) * 0.15, bt + fh * 0.15),
                      (x0, bt + fh * 0.15)), hexc("#F2E6C8"), a * 0.9, seed=seed + 11 + k, edge=0.05)
    return rects


def flag(F, x: float, y: float, h: float, a: float = 1.0, seed: int = 0) -> None:
    """A flagpole and a red flag rippling."""
    line(F, A((x, y), (x, y - h)), 2.4, hexc("#8A8580"), a, seed=seed, wob=0.2)
    t = F.t
    fw, fh = h * 0.22, h * 0.14
    us = np.linspace(0, 1, 12)
    top = np.stack([x + us * fw, y - h + 6 + 6 * np.sin(us * 5 - t * 4) * us], 1)
    bot = np.stack([x + us[::-1] * fw, y - h + fh + 6 * np.sin(us[::-1] * 5 - t * 4 + 0.5) * us[::-1]], 1)
    P = np.vstack([top, bot])
    wash(F, P, hexc("#C8463C"), a, seed=seed + 1, edge=0.2)
    loop(F, P, 1.2, a=0.6 * a, seed=seed + 1, wob=0.3)


def motorbike(F, x: float, y: float, s: float, facing: int = 1, rider: Look | None = None, a: float = 1.0,
              seed: int = 0, col="#C8553D", t: float = 0.0) -> None:
    """A small motorbike side on, its wheels on y, s its length (world units)."""
    fx = 1.0 if facing >= 0 else -1.0
    R = s * 0.2
    for k, u in enumerate((-0.36, 0.36)):
        cx = x + fx * u * s
        line(F, ellipse(cx, y - R, R, R, 24), max(1.4, s * 0.04), hexc("#353234"), a, seed=seed + k, wob=0.2, twice=0)
    body = A((x - fx * s * 0.3, y - R * 1.2), (x - fx * s * 0.05, y - R * 2.1), (x + fx * s * 0.25, y - R * 2.0),
             (x + fx * s * 0.34, y - R * 1.2), (x + fx * s * 0.05, y - R * 1.0))
    wash(F, body, hexc(col), a, seed=seed + 3, edge=0.2)
    loop(F, body, 1.3, a=0.8 * a, seed=seed + 3)
    line(F, A((x + fx * s * 0.3, y - R * 2.0), (x + fx * s * 0.36, y - R * 2.9)), 1.6, a=0.8 * a, seed=seed + 4,
         twice=0)
    if rider is not None:
        P = sit(rider, seat=0.62, feet=0.3, lean=0.12, hands=None).but(
            yaw=fx * math.pi / 2, lh=(0.55, -0.25, 0.12), rh=(0.55, -0.25, 0.12))
        hh = s * 0.87
        pel = float(solve(rider, P)["pel"][1]) * hh
        mini(F, x - fx * s * 0.05, y - R * 2.05 + pel, hh, P, rider, seed=seed + 5)


def gate(F, pr: Persp, z: float, a: float = 1.0, seed: int = 0) -> None:
    """The school gate at the end of the street: two square pillars and the bar between them."""
    with F.screen():
        for side in (-1.0, 1.0):
            x0, x1 = side * 3.2, side * 3.9
            P = np.array([v.pt(F, pr, x0, z, 0), v.pt(F, pr, x0, z, 3.6), v.pt(F, pr, x1, z, 3.6), v.pt(F, pr, x1, z, 0)])
            wash(F, P, hexc("#D9D1C2"), a, seed=seed + int(side), edge=0.15)
            loop(F, P, 1.4, a=0.7 * a, seed=seed + int(side) + 4)
        B = np.array([v.pt(F, pr, -3.9, z, 3.6), v.pt(F, pr, -3.9, z, 4.4), v.pt(F, pr, 3.9, z, 4.4), v.pt(F, pr, 3.9, z, 3.6)])
        wash(F, B, hexc("#B8483E"), a, seed=seed + 7, edge=0.15)
        loop(F, B, 1.4, a=0.7 * a, seed=seed + 7)
        for k in range(5):
            x0 = -3.0 + 1.25 * k
            Q = np.array([v.pt(F, pr, x0, z, 3.8), v.pt(F, pr, x0, z, 4.2), v.pt(F, pr, x0 + 0.8, z, 4.2),
                          v.pt(F, pr, x0 + 0.8, z, 3.8)])
            wash(F, Q, hexc("#F2E6C8"), 0.9 * a, seed=seed + 10 + k, edge=0.05)


def hoop(F, x: float, y: float, h: float, facing: int = -1, a: float = 1.0, seed: int = 0) -> None:
    """A basketball hoop side on: the pole, the arm, the board, the rim and its net."""
    fx = 1.0 if facing >= 0 else -1.0
    line(F, A((x, y), (x, y - h)), 4.0, hexc("#5A6878"), a, seed=seed, wob=0.2)
    ax = x + fx * h * 0.22
    line(F, A((x, y - h * 0.92), (ax, y - h * 0.92)), 3.0, hexc("#5A6878"), a, seed=seed + 1, wob=0.2)
    B = A((ax - 6, y - h * 1.05), (ax + 6, y - h * 1.05), (ax + 6, y - h * 0.8), (ax - 6, y - h * 0.8))
    wash(F, B, hexc("#F2F0EA"), a, seed=seed + 2, edge=0.1)
    loop(F, B, 1.4, a=0.8 * a, seed=seed + 2)
    rx = ax + fx * h * 0.09
    line(F, A((ax, y - h * 0.84), (rx + fx * h * 0.05, y - h * 0.84)), 2.4, hexc("#D2573E"), a, seed=seed + 3,
         twice=0)
    for k in range(4):
        u = k / 3
        x0 = ax + fx * (h * 0.02 + u * h * 0.12)
        line(F, A((x0, y - h * 0.84), (x0 + fx * 4 * (0.5 - u), y - h * 0.74)), 1.0, hexc("#F4F2EC"), 0.8 * a,
             seed=seed + 4 + k, twice=0)


# ---------------------------------------------------------------------------------------------
# inside
# ---------------------------------------------------------------------------------------------
def bunk(F, x: float, y: float, w_: float, h: float, a: float = 1.0, seed: int = 0, col="#6E7C8C",
         blanket="#8C9CB4", lower: bool = True, upper: bool = True, sleeper: tuple = (False, False)) -> tuple:
    """An iron bunk bed side on, its feet on y, w_ long and h tall. Returns the tops of the lower
    and upper mattresses (y)."""
    col = hexc(col)
    l, r = x - w_ / 2, x + w_ / 2
    y_low, y_up = y - h * 0.24, y - h * 0.72
    for xx in (l, r):
        line(F, A((xx, y), (xx, y - h)), max(2.0, h * 0.012), col, a, seed=seed + int(xx) % 7, wob=0.2)
    for yy, show, sl, k in ((y_low, lower, sleeper[0], 0), (y_up, upper, sleeper[1], 1)):
        line(F, A((l, yy + h * 0.04), (r, yy + h * 0.04)), max(2.0, h * 0.012), col, a, seed=seed + 10 + k, wob=0.2)
        if not show:
            continue
        M = rrect_pts(l + 4, yy, r - 4, yy + h * 0.04, 6, 3)
        wash(F, M, hexc("#E8E2D6"), a, seed=seed + 20 + k, edge=0.1)
        loop(F, M, 1.2, a=0.6 * a, seed=seed + 20 + k)
        if sl:
            # someone asleep: a long lump under the blanket and a dark head on the pillow
            Bp = np.array([[l + w_ * 0.18, yy + 2], [l + w_ * 0.25, yy - h * 0.1], [l + w_ * 0.7, yy - h * 0.12],
                           [r - w_ * 0.06, yy - h * 0.06], [r - w_ * 0.04, yy + 2]])
            from bc.book.core import spline
            S = spline(Bp, 24, closed=True)
            wash(F, S, hexc(blanket), a, seed=seed + 30 + k, edge=0.2, grad=0.1)
            loop(F, S, 1.4, a=0.7 * a, seed=seed + 30 + k)
            dot(F, l + w_ * 0.12, yy - h * 0.045, h * 0.045, hexc("#2E2724"), a)
    # the rail of the top bunk and the ladder at the foot
    line(F, A((l, y_up - h * 0.1), (l + w_ * 0.45, y_up - h * 0.1)), max(1.6, h * 0.009), col, a, seed=seed + 40,
         wob=0.2)
    for k in range(4):
        yy = y - h * (0.12 + 0.17 * k)
        line(F, A((r, yy), (r + w_ * 0.08, yy)), 1.6, col, a, seed=seed + 41 + k, wob=0.2, twice=0)
    line(F, A((r + w_ * 0.08, y), (r + w_ * 0.08, y_up)), 1.8, col, a, seed=seed + 46, wob=0.2)
    return y_low, y_up


def clock(F, x: float, y: float, r: float, t: float, beat0: float, beat_s: float, a: float = 1.0, seed: int = 0,
          minute: float = 0.92) -> None:
    """A round wall clock: twelve marks, no numerals; the second hand jumps on every beat."""
    P = ellipse(x, y, r, r, 48)
    wash(F, ellipse(x, y, r * 1.08, r * 1.08, 48), hexc("#5A5458"), a, seed=seed, edge=0.15)
    wash(F, P, hexc("#F6F3EA"), a, seed=seed + 1, edge=0.08, grad=0.04)
    loop(F, P, 1.6, a=0.8 * a, seed=seed + 1)
    for k in range(12):
        g = k / 12 * TAU
        L = 0.16 if k % 3 == 0 else 0.08
        line(F, A((x + math.sin(g) * r * (0.9 - L), y - math.cos(g) * r * (0.9 - L)),
                  (x + math.sin(g) * r * 0.9, y - math.cos(g) * r * 0.9)), 2.6 if k % 3 == 0 else 1.4, a=0.85 * a,
             seed=seed + 2 + k, wob=0.1, twice=0)
    n = math.floor((t - beat0) / beat_s)
    tick = (t - beat0) / beat_s - n
    snap = n + min(1.0, tick / 0.08)                   # the hand jumps at the beat and rests
    gs = snap / 60.0 * TAU
    gm = (minute + snap / 3600.0) * TAU
    gh = (11.0 + minute) / 12.0 * TAU
    for g, L, wd, col in ((gh, 0.5, 5.0, None), (gm, 0.76, 3.6, None), (gs, 0.82, 1.5, hexc("#C8463C"))):
        line(F, A((x - math.sin(g) * r * 0.12, y + math.cos(g) * r * 0.12), (x + math.sin(g) * r * L, y - math.cos(g) * r * L)),
             wd, col, a, seed=seed + 20 + int(L * 10), wob=0.1, twice=0, taper=0.8)
    dot(F, x, y, r * 0.04, F.mood.ink, a)


def fan(F, x: float, y: float, r: float, ang: float, a: float = 1.0, seed: int = 0) -> None:
    """A ceiling fan seen a little from below: three blades turning about the hub (screen units)."""
    with F.screen():
        line(F, A((x, y - r * 0.8), (x, y)), 2.0, a=0.8 * a, seed=seed, wob=0.1)
        for k in range(3):
            g = ang + k * TAU / 3
            cx, cy = x + math.cos(g) * r * 0.55, y + math.sin(g) * r * 0.12
            P = ellipse(cx, cy, r * 0.5, r * 0.07, 18, rot=math.atan2(math.sin(g) * 0.12, math.cos(g)))
            wash(F, P, hexc("#D8D2C6"), 0.9 * a, seed=seed + k, edge=0.1)
            loop(F, P, 1.2, a=0.6 * a, seed=seed + k)
        dot(F, x, y, r * 0.08, hexc("#6A6466"), a)


def classroom(F, pr: Persp, t: float, rows: int, cols: int, pose_of, z0: float = 2.4, dz: float = 1.05,
              dx: float = 1.15, light: float = 0.0, skip=None, wall="#E3D9C4", seed: int = 0, him_at=None,
              draw_him=None, moon: bool = False, sun: float = 0.0, tubes: float = 1.0, ceiling: float = 3.3,
              eye: float = 1.25) -> None:
    """A classroom from the front: the back wall, the ceiling with its tubes, a window on the left
    wall, rows of desks with stacks of books and a student bent over each, drawn far to near.
    pose_of(i, j) -> Pose of the student in row i (0 nearest), column j; him_at=(i, j) is his seat,
    drawn by draw_him(x, y, h_px, desk_y) instead. light: the sun's whitening (0..1)."""
    m = F.mood
    zb = z0 + dz * rows + 1.4                         # the back wall's depth
    up = ceiling - eye
    with F.screen():
        hz = pr.horizon + F.cam.ty
        def cpt(x, z, yy):
            p = v.pt(F, pr, x, z, yy)
            return p
        half = dx * cols / 2 + 0.9
        # the back wall, the floor, the ceiling, the side walls
        back = np.array([cpt(-half, zb, 0), cpt(-half, zb, ceiling), cpt(half, zb, ceiling), cpt(half, zb, 0)])
        floor = np.array([cpt(-half, zb, 0), cpt(half, zb, 0), cpt(half, 0.6, 0), cpt(-half, 0.6, 0)])
        ceil = np.array([cpt(-half, zb, ceiling), cpt(half, zb, ceiling), cpt(half, 0.6, ceiling), cpt(-half, 0.6, ceiling)])
        lw = np.array([cpt(-half, 0.6, 0), cpt(-half, zb, 0), cpt(-half, zb, ceiling), cpt(-half, 0.6, ceiling)])
        rw = np.array([cpt(half, 0.6, 0), cpt(half, zb, 0), cpt(half, zb, ceiling), cpt(half, 0.6, ceiling)])
        wcol = hexc(wall)
        wash(F, ceil, shade(wcol, 0.04), 1.0, seed=seed + 1, edge=0.0, grad=0.06, inset=0, tex=0.6)
        wash(F, lw, shade(wcol, -0.05), 1.0, seed=seed + 2, edge=0.0, grad=0.08, inset=0, tex=0.6)
        wash(F, rw, shade(wcol, -0.03), 1.0, seed=seed + 3, edge=0.0, grad=0.08, inset=0, tex=0.6)
        wash(F, back, wcol, 1.0, seed=seed + 4, edge=0.0, grad=0.05, inset=0, tex=0.6)
        wash(F, floor, hexc("#B9AD98"), 1.0, seed=seed + 5, edge=0.0, grad=0.08, light=(0, 1), inset=0, tex=0.8)
        for P in (back,):
            loop(F, P, 1.4, a=0.5, seed=seed + 6, wob=0.4)
        # we look from the teacher's desk: the notice board is on the back wall
        bb = np.array([cpt(-1.6, zb, 1.1), cpt(-1.6, zb, 2.2), cpt(1.6, zb, 2.2), cpt(1.6, zb, 1.1)])
        wash(F, bb, hexc("#5E6B5A"), 1.0, seed=seed + 7, edge=0.15)
        loop(F, bb, 1.3, a=0.6, seed=seed + 7)
        for k in range(4):
            yy = 1.3 + 0.22 * k
            line(F, np.array([cpt(-1.3, zb, yy), cpt(-1.3 + 1.6 + 0.8 * rnd(k, seed), zb, yy)]), 1.2, hexc("#E8EEE2"),
                 0.55, seed=seed + 8 + k, wob=0.3, twice=0)
        # the windows on the left wall
        for k in range(3):
            za, zb_ = z0 + 0.6 + k * (zb - z0) / 3, z0 + 0.6 + k * (zb - z0) / 3 + (zb - z0) / 3 * 0.6
            Wn = np.array([cpt(-half, za, 1.0), cpt(-half, za, 2.6), cpt(-half, zb_, 2.6), cpt(-half, zb_, 1.0)])
            sky = mix(m.sky0, m.sky1, 0.5)
            wash(F, Wn, sky, 1.0, seed=seed + 20 + k, edge=0.05, grad=0.1)
            if moon and k == 1:
                c = Wn.mean(axis=0)
                w.moon(F, c[0] + 10, c[1] - 30, 12.0)
            if sun > 0:
                glow(F, *Wn.mean(axis=0), 260.0, m.light, 0.45 * sun)
            loop(F, Wn, 1.4, a=0.7, seed=seed + 23 + k)
            mid = (Wn[0] + Wn[3]) / 2, (Wn[1] + Wn[2]) / 2
            line(F, np.array(mid), 1.2, a=0.6, seed=seed + 26 + k, twice=0)
        # the tubes
        for i in range(rows // 2 + 1):
            z = z0 + 0.8 + i * 2.2
            for xs in (-1.6, 1.6):
                a0, a1 = cpt(xs - 0.6, z, ceiling - 0.25), cpt(xs + 0.6, z, ceiling - 0.25)
                if a0[1] > -40:
                    tube_s(F, a0, a1, tubes, seed + 40 + i)
        # desks and students, far to near
        for i in reversed(range(rows)):
            z = z0 + i * dz
            for j in range(cols):
                x = (j - (cols - 1) / 2) * dx
                if skip and skip(i, j):
                    continue
                s = pr.scale(z + 0.35)
                feet = cpt(x, z + 0.35, 0.0)
                hpx = 1.62 * s
                desk_top = cpt(x, z, 0.75)
                if him_at == (i, j) and draw_him is not None:
                    draw_him(feet[0], feet[1], hpx, desk_top[1], s)
                else:
                    P = pose_of(i, j)
                    lk = student(i * 37 + j * 11 + seed, 15.0)
                    if hpx > 70:
                        mini(F, feet[0], feet[1], hpx, P, lk, seed=i * 37 + j)
                    else:
                        stick(F, feet[0], feet[1], hpx, P, lk)
                desk(F, pr, x, z, seed + i * 31 + j)
        if light > 0:
            F.c.drawRect(skia_rect(F), _white(F, light))


def tube_s(F, a0, a1, on, seed) -> None:
    l, r = float(min(a0[0], a1[0])), float(max(a0[0], a1[0]))
    y = float((a0[1] + a1[1]) / 2)
    hgt = max(3.0, (r - l) * 0.05)
    if on > 0:
        glow(F, (l + r) / 2, y + hgt, (r - l) * 0.8, hexc("#F4FAFF"), 0.22 * on)
    P = rrect_pts(l, y - hgt / 2, r, y + hgt / 2, hgt / 2, 3)
    wash(F, P, mix(hexc("#BFC6CC"), hexc("#FBFEFF"), on), 1.0, seed=seed, edge=0.05, tex=0.2)


def desk(F, pr: Persp, x: float, z: float, seed: int, books: bool = True) -> None:
    """A school desk at lateral x, its front edge at depth z, with a stack of books on it."""
    m = F.mood
    wood = hexc("#C9A77A")
    top = np.array([v.pt(F, pr, x - 0.32, z, 0.75), v.pt(F, pr, x + 0.32, z, 0.75),
                    v.pt(F, pr, x + 0.32, z + 0.42, 0.75), v.pt(F, pr, x - 0.32, z + 0.42, 0.75)])
    front = np.array([v.pt(F, pr, x - 0.32, z, 0.45), v.pt(F, pr, x - 0.32, z, 0.75), v.pt(F, pr, x + 0.32, z, 0.75),
                      v.pt(F, pr, x + 0.32, z, 0.45)])
    s = pr.scale(z)
    big = s > 120
    wash(F, top, shade(wood, 0.06), 1.0, seed=seed, edge=0.1 if big else 0.0, tex=0.4 if big else 0.0)
    wash(F, front, wood, 1.0, seed=seed + 1, edge=0.12 if big else 0.0, tex=0.4 if big else 0.0)
    if big:
        loop(F, front, 1.2, a=0.6, seed=seed + 1, wob=0.3)
    for xx in (x - 0.29, x + 0.29):
        line(F, np.array([v.pt(F, pr, xx, z + 0.02, 0.45), v.pt(F, pr, xx, z + 0.02, 0.0)]), max(1.0, 0.02 * s),
             hexc("#6E6A6A"), 0.9, seed=seed + 2, wob=0.1, twice=0)
    if books:
        n = 2 + int(rnd(seed, 3) * 3)
        yb = 0.75
        bx0 = x - 0.28 + 0.06 * rnd(seed, 4)
        for k in range(n):
            hk = 0.045 + 0.03 * rnd(seed + k, 5)
            wk = 0.26 + 0.06 * rnd(seed + k, 6)
            off = 0.02 * (rnd(seed + k, 7) - 0.5)
            col = hexc(("#D7D0C0", "#9DB0C8", "#E0C890", "#C7A0A0", "#B8C8A8")[int(rnd(seed + k, 8) * 5)])
            fr = np.array([v.pt(F, pr, bx0 + off, z + 0.04, yb), v.pt(F, pr, bx0 + off, z + 0.04, yb + hk),
                           v.pt(F, pr, bx0 + off + wk, z + 0.04, yb + hk), v.pt(F, pr, bx0 + off + wk, z + 0.04, yb)])
            tp = np.array([v.pt(F, pr, bx0 + off, z + 0.04, yb + hk), v.pt(F, pr, bx0 + off + wk, z + 0.04, yb + hk),
                           v.pt(F, pr, bx0 + off + wk, z + 0.34, yb + hk), v.pt(F, pr, bx0 + off, z + 0.34, yb + hk)])
            wash(F, tp, shade(col, 0.08), 1.0, seed=seed + 10 + k, edge=0.0, tex=0.0)
            wash(F, fr, col, 1.0, seed=seed + 20 + k, edge=0.0, tex=0.0)
            if big:
                loop(F, fr, 0.9, a=0.5, seed=seed + 20 + k, wob=0.2)
            yb += hk
    _ = m


def skia_rect(F):
    info = F.surf.imageInfo()
    return skia.Rect.MakeWH(info.width(), info.height())


def _white(F, k: float):
    return skia.Paint(Color=sk(hexc("#FFFBF0"), clamp(k)))


def seated(look: Look, write: float = 0.0, t: float = 0.0, bent: float = 0.6, seed: int = 0, yaw: float = 0.0) -> Pose:
    """A student at a desk facing yaw (0 toward us), bent over the books; write moves the right hand."""
    P = sit(look, seat=0.55, feet=0.3, lean=0.1 + 0.2 * bent, hands=None).but(yaw=yaw, hp=0.25 + 0.55 * bent)
    wr = 0.04 * math.sin(t * 7.0 + seed) * write
    P["lh"] = (0.55, -0.38, 0.0)
    P["rh"] = (0.6 + wr, -0.36 + 0.5 * wr, 0.05 + wr)
    return P
