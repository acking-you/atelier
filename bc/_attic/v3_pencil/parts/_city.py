"""Sets of the city (216.416 to 278.083): the metro platform and its cars, the towers' window
grids at night, the office floor, the overpass over the traffic.

Places seen in perspective are drawn with a Persp camera through pp(): x metres to the side, y
metres up, z metres away.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from bc.book import world as w
from bc.book.act import Persp
from bc.book.core import A, BAND_TOP, H, W, clamp, ellipse, hexc, lerp, mix, rnd, rrect_pts, shade, sk
from bc.book.pencil import dot, fill, glow, line, loop, wash

from . import _campus as cmp

TILE = hexc("#DCE2D8")
LINE_G = hexc("#3E8E6A")          # the metro line's colour (the sign at the campus entrance)
CAR_BODY = hexc("#E2E4E0")
CAR_IN = hexc("#F1EDE0")          # a car's lit inside
STEEL = hexc("#B4BABD")
FLOOR = hexc("#C6C9C1")
POSTERS = ("#E3B85A", "#7FA7C9", "#D9786A", "#9CC49A", "#C9A8D0", "#E8D6A8")
SUITS = ("#3A3F4C", "#2F3440", "#444852", "#353A44", "#4A4E58", "#5A5F6A")


def pp(pr, x: float, y: float, z: float) -> tuple:
    """Screen point of a place x metres to the side, y metres up, z metres away."""
    s = pr.f / max(z, 1e-3)
    return (pr.cx + (x - pr.ox) * s, pr.horizon + (pr.cam_h - y) * s)


def quad(pr, x0: float, x1: float, y0: float, y1: float, z: float) -> np.ndarray:
    """An upright rectangle facing us at depth z (x0..x1 across, y0..y1 up)."""
    return A(pp(pr, x0, y1, z), pp(pr, x1, y1, z), pp(pr, x1, y0, z), pp(pr, x0, y0, z))


def holed(F, outer, holes, col, a: float = 1.0) -> None:
    """A flat fill of the polygon outer with the polygon(s) holes cut out of it."""
    p = skia.Path()
    p.setFillType(skia.PathFillType.kEvenOdd)
    holes = [holes] if isinstance(holes, np.ndarray) and holes.ndim == 2 else list(holes)
    for P in [outer] + holes:
        D = F.S(np.asarray(P, dtype=np.float64))
        p.moveTo(*D[0])
        for q in D[1:]:
            p.lineTo(*q)
        p.close()
    F.c.drawPath(p, skia.Paint(AntiAlias=True, Color=sk(col, a)))


# ---------------------------------------------------------------------------------------------
# the metro
# ---------------------------------------------------------------------------------------------
def poster(F, P, k: int, a: float = 1.0) -> None:
    """A framed poster of colour blocks (no words) filling the quad P."""
    wash(F, P, hexc("#F4F1E8"), a, seed=k, edge=0.1, tex=0.3)
    (x0, y0), (x1, _), (_, y1) = P[0], P[1], P[2]
    c0, c1 = hexc(POSTERS[k % len(POSTERS)]), hexc(POSTERS[(k * 3 + 2) % len(POSTERS)])
    ww, hh = x1 - x0, y1 - y0
    wash(F, A((x0 + ww * 0.1, y0 + hh * 0.1), (x1 - ww * 0.1, y0 + hh * 0.1), (x1 - ww * 0.1, y0 + hh * 0.62),
              (x0 + ww * 0.1, y0 + hh * 0.62)), c0, a, seed=k + 1, edge=0.15, tex=0.4)
    r = min(ww, hh) * (0.12 + 0.08 * rnd(k, 3))
    wash(F, ellipse(x0 + ww * (0.3 + 0.4 * rnd(k, 4)), y0 + hh * 0.36, r, r, 18), c1, a, seed=k + 2, edge=0.1)
    for j in range(2):
        yy = y0 + hh * (0.72 + 0.1 * j)
        line(F, A((x0 + ww * 0.12, yy), (x0 + ww * (0.5 + 0.35 * rnd(k, 5 + j)), yy)), max(1.0, hh * 0.025),
             hexc("#8C8A86"), 0.6 * a, seed=k + 3 + j, wob=0.2, twice=0)
    loop(F, P, 1.6, a=0.8 * a, seed=k + 4)


def station_sign(F, x: float, y: float, s: float, a: float = 1.0, seed: int = 0) -> None:
    """The line's sign: a green ring with a pale bar beside it (no letters)."""
    wash(F, ellipse(x, y, s, s, 22), LINE_G, a, seed=seed, edge=0.12)
    wash(F, ellipse(x, y, s * 0.42, s * 0.42, 16), hexc("#F2EFE6"), a, seed=seed + 1, edge=0.05)
    wash(F, rrect_pts(x + s * 1.5, y - s * 0.5, x + s * 6.5, y + s * 0.5, s * 0.2, 3), hexc("#F2EFE6"), a,
         seed=seed + 2, edge=0.05)
    loop(F, ellipse(x, y, s, s, 22), 1.2, a=0.7 * a, seed=seed)


def platform_far(F, pr, z: float = 14.0, seed: int = 0) -> None:
    """The far side of the tracks seen from the platform: the tiled wall with the line's band,
    posters and signs, the dark pit wall at its foot; the ceiling with its strips of light."""
    l, r = -40.0, 40.0
    wash(F, quad(pr, l, r, -1.3, 3.8, z), TILE, 1.0, seed=seed, edge=0.0, inset=0, tex=0.7)
    wash(F, quad(pr, l, r, -1.3, -0.15, z), hexc("#5E645F"), 1.0, seed=seed + 1, edge=0.0, inset=0, tex=0.8)
    for k, yy in enumerate((-0.55, -0.8)):
        a_, b_ = pp(pr, l, yy, z), pp(pr, r, yy, z)
        line(F, A(a_, b_), 2.0, hexc("#3E423F"), 0.7, seed=seed + 2 + k, wob=0.6, twice=0)
    wash(F, quad(pr, l, r, 2.25, 2.5, z), LINE_G, 1.0, seed=seed + 4, edge=0.0, inset=0, tex=0.5)
    xs = (-11.0, -7.4, -3.1, 1.6, 5.2, 9.6, 13.4)
    for k, x in enumerate(xs):
        ww = 1.1 + 0.3 * rnd(seed + k, 1)
        poster(F, quad(pr, x, x + ww, 0.55, 1.95, z), seed + k * 7)
    for k, x in enumerate((-5.4, 3.6, 11.6)):
        sx, sy = pp(pr, x, 3.05, z)
        station_sign(F, sx, sy, 0.16 * pr.f / z, seed=seed + 40 + k)
    # the ceiling: one plane from the far wall to over our heads, its strips of light across
    ceil = A(pp(pr, l, 3.8, z), pp(pr, r, 3.8, z), pp(pr, r, 3.8, 1.2), pp(pr, l, 3.8, 1.2))
    wash(F, ceil, hexc("#C3CAC3"), 1.0, seed=seed + 5, edge=0.0, inset=0, tex=0.6)
    for k, zz in enumerate((5.6, 7.2, 9.2, 11.8)):
        y = pp(pr, 0.0, 3.8, zz)[1]
        if y < BAND_TOP - 30:
            continue
        hh = 0.07 * pr.f / zz
        glow(F, 960.0, y, 900.0, hexc("#F6FBF2"), 0.12)
        x = -30.0 + 0.6 * rnd(seed + k, 1)
        while x < 30.0:
            a_, b_ = pp(pr, x, 3.8, zz), pp(pr, x + 1.25, 3.8, zz)
            line(F, A(a_, b_), hh, hexc("#FBFDF6"), 0.95, seed=seed + k * 50 + int(x * 3), wob=0.1, twice=0)
            x += 1.6
    line(F, A(pp(pr, l, 3.8, z), pp(pr, r, 3.8, z)), 1.6, a=0.5, seed=seed + 6)


def platform_floor(F, pr, z_edge: float = 8.0, seed: int = 0) -> None:
    """The platform's floor from its edge at z_edge to our feet: the pale edge strip, the yellow
    line behind it, the long reflections of the ceiling's lights."""
    y0 = pp(pr, 0.0, 0.0, z_edge)[1]
    wash(F, A((-80, y0), (W + 80, y0), (W + 80, H + 80), (-80, H + 80)), FLOOR, 1.0, seed=seed, edge=0.0,
         grad=0.06, light=(0, 1), inset=0, tex=0.8)
    for z0, z1, col in ((z_edge - 0.12, z_edge, "#ECE9DF"), (z_edge - 0.75, z_edge - 0.5, "#E3C45A")):
        ya, yb = pp(pr, 0.0, 0.0, z1)[1], pp(pr, 0.0, 0.0, z0)[1]
        wash(F, A((-80, ya), (W + 80, ya), (W + 80, yb), (-80, yb)), hexc(col), 1.0, seed=seed + 1, edge=0.0,
             inset=0, tex=0.5)
    line(F, A((-80, y0), (W + 80, y0)), 1.8, a=0.6, seed=seed + 2)
    for k in range(9):
        x = -200.0 + 260.0 * k + 80.0 * rnd(seed + k, 1)
        ya = y0 + 30.0
        line(F, A((x, ya), (x + (x - 960.0) * 0.35, H)), 26.0, hexc("#F4F7F0"), 0.12, seed=seed + 10 + k,
             wob=0.3, taper=0.8, twice=0)


CAR_L = 19.0                       # a car's length (m)
DOORS = (2.6, 7.2, 11.8, 16.4)     # its doors' centres behind its front (m)
DOOR_W = 1.3


def metro(F, pr, front: float, z: float = 8.6, open_: float = 0.0, cars: int = 3, speed: float = 0.0,
          seed: int = 0) -> list:
    """The metro side on at depth z, moving right, the first car's front at x = front (m); its
    doors open by open_ (0 shut ... 1 open). Returns the doorways in the frame as (x, quad): the
    door's centre (m) and its screen quad from its top down past the sill, to clip the people
    boarding."""
    s = pr.f / z
    doors = []
    blur = clamp(speed / 14.0)
    for c in range(cars):
        r = front - c * (CAR_L + 0.5)
        l = r - CAR_L
        if pp(pr, r, 0, z)[0] < -100 or pp(pr, l, 0, z)[0] > W + 100:
            continue
        nose = 0.9 if c == 0 else 0.0
        body = A(pp(pr, l, -0.9, z), pp(pr, l, 3.3, z), pp(pr, r - nose, 3.35, z), pp(pr, r, 2.6, z),
                 pp(pr, r, -0.9, z))
        wash(F, body, CAR_BODY, 1.0, seed=seed + c, edge=0.1, grad=0.08)
        wash(F, A(pp(pr, l, 0.62, z), pp(pr, r, 0.62, z), pp(pr, r, 0.82, z), pp(pr, l, 0.82, z)), LINE_G, 1.0,
             seed=seed + c + 10, edge=0.0, inset=0, tex=0.4)
        wash(F, A(pp(pr, l, 2.9, z), pp(pr, r - 0.3, 2.9, z), pp(pr, r - 0.3, 2.98, z), pp(pr, l, 2.98, z)), LINE_G,
             1.0, seed=seed + c + 11, edge=0.0, inset=0, tex=0.4)
        # windows between the doors, with heads inside
        edges = sorted([r - d for d in DOORS])
        spans = [(l + 0.5, edges[0] - DOOR_W / 2 - 0.35)] + \
            [(edges[i] + DOOR_W / 2 + 0.35, edges[i + 1] - DOOR_W / 2 - 0.35) for i in range(3)] + \
            [(edges[-1] + DOOR_W / 2 + 0.35, r - nose - 0.6)]
        for j, (a_, b_) in enumerate(spans):
            if b_ - a_ < 0.4:
                continue
            Wq = quad(pr, a_, b_, 1.05, 2.15, z)
            wash(F, Wq, mix(CAR_IN, hexc("#9AA4A8"), 0.25), 1.0, seed=seed + c * 20 + j, edge=0.05, tex=0.2)
            if blur < 0.5:
                for q in range(int((b_ - a_) / 0.55)):
                    hx = a_ + 0.3 + q * 0.55 + 0.2 * rnd(seed + c * 50 + j * 9 + q, 1)
                    if rnd(seed + c * 50 + j * 9 + q, 2) < 0.3:
                        continue
                    hy = 1.55 + 0.12 * rnd(seed + c * 50 + j * 9 + q, 3)
                    cx, cy = pp(pr, hx, hy, z + 0.6)
                    rr = 0.11 * pr.f / (z + 0.6)
                    dot(F, cx, cy, rr, hexc("#4A4846"), 0.5 * (1 - 2 * blur))
                    fill(F, A((cx - rr * 1.6, cy + rr * 4), (cx - rr * 1.3, cy + rr * 1.2), (cx + rr * 1.3, cy + rr * 1.2),
                              (cx + rr * 1.6, cy + rr * 4)), hexc("#5A5856"), 0.45 * (1 - 2 * blur))
            else:
                line(F, A(pp(pr, a_, 1.6, z), pp(pr, b_, 1.6, z)), 0.5 * s, hexc("#8A8C8A"), 0.35, seed=seed + j,
                     wob=0.1, taper=0.9, twice=0)
            loop(F, Wq, 1.4, a=0.7, seed=seed + c * 20 + j)
        for d in DOORS:
            x = r - d
            dq = quad(pr, x - DOOR_W / 2, x + DOOR_W / 2, 0.0, 2.0, z)
            if open_ > 0.0:
                wash(F, dq, CAR_IN, 1.0, seed=seed + 70, edge=0.0, inset=0, tex=0.3)
                # the pole and the people already standing inside
                px_ = pp(pr, x + 0.1, 0.0, z + 1.2)
                line(F, A(pp(pr, x + 0.1, 2.0, z + 1.2), px_), 0.04 * s, STEEL, 1.0, seed=seed + 71, wob=0.0,
                     twice=0)
                for q in range(3):
                    hx = x - 0.45 + 0.45 * q + 0.1 * rnd(seed + q + int(d), 4)
                    cx, cy = pp(pr, hx, 1.62, z + 2.0)
                    rr = 0.11 * pr.f / (z + 2.0)
                    with clip_quad(F, dq):
                        dot(F, cx, cy, rr, hexc("#5A5653"), 0.8)
                        fill(F, A((cx - rr * 2.2, cy + rr * 9), (cx - rr * 1.8, cy + rr * 1.3), (cx + rr * 1.8, cy + rr * 1.3),
                                  (cx + rr * 2.2, cy + rr * 9)), hexc("#626060"), 0.75)
            # the two leaves slide apart along the outside of the car
            o = open_ * DOOR_W * 0.5
            for side in (-1.0, 1.0):
                a0 = x + side * o if side > 0 else x - DOOR_W / 2 - o
                b0 = x + DOOR_W / 2 + o if side > 0 else x - o
                Lq = quad(pr, a0, b0, 0.0, 2.0, z - 0.02)
                lw = quad(pr, a0 + 0.12, b0 - 0.12, 1.05, 1.85, z - 0.02)
                holed(F, Lq, lw, shade(CAR_BODY, -0.03))
                wash(F, lw, mix(CAR_IN, hexc("#9AA4A8"), 0.25), 0.85, seed=seed + 80, edge=0.0, tex=0.1)
                loop(F, Lq, 1.4, a=0.75, seed=seed + 81 + int(side))
                loop(F, lw, 1.1, a=0.6, seed=seed + 83 + int(side))
            top = pp(pr, x - DOOR_W / 2, 2.0, z)
            bot = pp(pr, x + DOOR_W / 2, -0.25, z)
            doors.append((x, A((top[0], top[1]), (bot[0], top[1]), (bot[0], bot[1] + 40.0),
                               (top[0], bot[1] + 40.0))))
        loop(F, body, 1.8, a=0.8, seed=seed + c + 30)
        if c == 0:
            # the cab's window and its light
            cw = A(pp(pr, r - 0.75, 2.95, z), pp(pr, r - 0.12, 2.55, z), pp(pr, r - 0.12, 1.75, z),
                   pp(pr, r - 0.75, 1.75, z))
            wash(F, cw, hexc("#3E4A52"), 1.0, seed=seed + 90, edge=0.05)
            if speed > 0.5:
                hx, hy = pp(pr, r, 0.9, z)
                glow(F, hx + 40.0, hy, 380.0, hexc("#FFF6D8"), 0.5 * clamp(speed / 8.0))
                glow(F, hx, hy, 50.0, hexc("#FFFFFF"), 0.8)
    return doors


class zoom_about:
    """Everything drawn inside is scaled by z about the screen point (cx, cy): a slow push in on a
    picture drawn in screen units."""

    def __init__(self, F, z: float, cx: float, cy: float):
        self.F, self.z, self.cx, self.cy = F, z, cx, cy

    def __enter__(self):
        F, z = self.F, self.z
        F.c.save()
        F.c.translate(self.cx * (1.0 - z) * F.scale, self.cy * (1.0 - z) * F.scale)
        F.c.scale(z, z)
        return F

    def __exit__(self, *exc):
        self.F.c.restore()
        return False


class clip_quad:
    """Draw only inside the screen polygon P (a doorway, a window)."""

    def __init__(self, F, P):
        self.F, self.P = F, P

    def __enter__(self):
        self.F.c.save()
        self.F.c.clipPath(self.F.path(self.P, True), skia.ClipOp.kIntersect, True)
        return self.F

    def __exit__(self, *exc):
        self.F.c.restore()
        return False


def platform_view(F, pr, xo: float, x_start: float, seed: int = 0) -> float:
    """The platform seen from inside a car (pr: the car's camera, the door 1.5 m away), slid right by
    xo metres as the train pulls out: the ceiling's strips, the tiled back wall 4.5 m off with its
    band, posters, signs and benches, the floor to the edge at the door; left of x_start + xo the
    platform's end wall, then the tunnel's dark and its lamps. Returns the end's x (m)."""
    zw, zn = 4.5, 1.55
    xe = x_start + xo
    l, r = -12.0, 12.0
    wash(F, A((-80, -80), (W + 80, -80), (W + 80, H + 80), (-80, H + 80)), hexc("#C3CAC3"), 1.0, seed=seed,
         edge=0.0, inset=0, tex=0.6)
    for k in range(-6, 8):
        x = 2.2 * k + (xo % 2.2)
        a_, b_ = pp(pr, x, 3.8, 3.0), pp(pr, x + 1.4, 3.8, 3.0)
        line(F, A(a_, b_), 0.08 * pr.f / 3.0, hexc("#FBFDF6"), 0.95, seed=seed + 40 + k, wob=0.1, twice=0)
    wash(F, quad(pr, l, r, 0.0, 3.8, zw), TILE, 1.0, seed=seed + 1, edge=0.0, inset=0, tex=0.7)
    wash(F, quad(pr, l, r, 2.25, 2.5, zw), LINE_G, 1.0, seed=seed + 2, edge=0.0, inset=0, tex=0.5)
    line(F, A(pp(pr, l, 3.8, zw), pp(pr, r, 3.8, zw)), 1.6, a=0.5, seed=seed + 3)
    for k in range(-6, 7):
        bx = 4.6 * k + 1.2 * rnd(seed + k, 1) + xo
        if bx < xe + 0.4 or bx > 9.0:
            continue
        if k % 2 == 0:
            poster(F, quad(pr, bx, bx + 1.1, 0.6, 2.0, zw), seed + k * 5)
        else:
            sx, sy = pp(pr, bx + 0.3, 3.0, zw)
            station_sign(F, sx, sy, 0.15 * pr.f / zw, seed=seed + k)
            B = A(pp(pr, bx - 0.2, 0.45, zw - 0.4), pp(pr, bx + 1.6, 0.45, zw - 0.4), pp(pr, bx + 1.6, 0.38, zw - 0.4),
                  pp(pr, bx - 0.2, 0.38, zw - 0.4))
            wash(F, B, hexc("#9AA4A8"), 1.0, seed=seed + k + 3, edge=0.1)
            for lx in (bx, bx + 1.4):
                line(F, A(pp(pr, lx, 0.38, zw - 0.4), pp(pr, lx, 0.0, zw - 0.4)), 0.05 * pr.f / zw,
                     hexc("#6E7478"), 1.0, seed=seed + k + 4, wob=0.1, twice=0)
            loop(F, B, 1.3, a=0.7, seed=seed + k)
    yw = pp(pr, 0.0, 0.0, zw)[1]
    wash(F, A((-80, yw), (W + 80, yw), (W + 80, H + 80), (-80, H + 80)), FLOOR, 1.0, seed=seed + 7, edge=0.0,
         grad=0.05, light=(0, 1), inset=0, tex=0.8)
    line(F, A((-80, yw), (W + 80, yw)), 1.6, a=0.55, seed=seed + 8)
    ya, yb = pp(pr, 0.0, 0.0, zn + 0.55)[1], pp(pr, 0.0, 0.0, zn + 0.45)[1]
    wash(F, A((-80, ya), (W + 80, ya), (W + 80, yb), (-80, yb)), hexc("#E3C45A"), 1.0, seed=seed + 9, edge=0.0,
         inset=0, tex=0.5)
    # the platform's end: its wall facing us at x = xe, the tunnel beyond it
    if pp(pr, xe, 0.0, zw)[0] > -80:
        sn = pp(pr, xe, 0.0, zn)[0]
        wash(F, A((-4000, -80), (sn, -80), (sn, H + 80), (-4000, H + 80)), hexc("#15171B"), 1.0, seed=seed + 10,
             edge=0.0, inset=0, tex=0.3)
        Q = A(pp(pr, xe, 4.2, zn), pp(pr, xe, 4.2, zw), pp(pr, xe, -0.2, zw), pp(pr, xe, -0.2, zn))
        wash(F, Q, hexc("#9AA09A"), 1.0, seed=seed + 11, edge=0.05, grad=0.15, light=(1, 0))
        loop(F, Q, 1.4, a=0.6, seed=seed + 11)
        for k in range(8):
            lx = xe - 2.5 - 5.0 * k
            sx, sy = pp(pr, lx, 2.6, 3.4)
            if -300 < sx < sn:
                glow(F, sx, sy, 0.9 * pr.f / 3.4, hexc("#FFD9A0"), 0.45)
                line(F, A((sx - 0.25 * pr.f / 3.4, sy), (sx + 0.25 * pr.f / 3.4, sy)), 0.06 * pr.f / 3.4,
                     hexc("#FFF2D0"), 0.95, seed=seed + 60 + k, wob=0.0, twice=0)
    return xe


# ---------------------------------------------------------------------------------------------
# the street at night after rain, and the overpass over it
# ---------------------------------------------------------------------------------------------
HEAD_L, TAIL_L = hexc("#FFF1CC"), hexc("#FF5A48")
ASPHALT = hexc("#232838")
CONCRETE = hexc("#8E94A0")
RAIL = hexc("#3E4458")
WET = hexc("#454B60")             # a wet walkway at night


def road(F, pr, z0: float, z1: float, seed: int = 0, blocks: float = 30.0) -> None:
    """The road seen along its length from above (pr.cam_h metres over it): the wet asphalt, its
    lane marks, the pavements, the shopfronts and the walls of the blocks on both sides (from depth
    blocks on) with their lit windows."""
    wash(F, A(pp(pr, -40, 0, z0), pp(pr, 40, 0, z0), pp(pr, 40, 0, z1), pp(pr, -40, 0, z1)), hexc("#30364A"), 1.0,
         seed=seed, edge=0.0, inset=0, tex=0.5)
    wash(F, A(pp(pr, -7, 0, z0), pp(pr, 7, 0, z0), pp(pr, 7, 0, z1), pp(pr, -7, 0, z1)), ASPHALT, 1.0, seed=seed + 1,
         edge=0.0, inset=0, tex=0.6)
    for x, col in ((-3.5, "#7E8290"), (0.0, "#C9A860"), (3.5, "#7E8290")):
        z = z0 - (z0 % 9.0)
        while z < z1:
            if z + 3.0 > z0:
                Q = A(pp(pr, x - 0.08, 0, max(z, z0)), pp(pr, x + 0.08, 0, max(z, z0)), pp(pr, x + 0.08, 0, z + 3.0),
                      pp(pr, x - 0.08, 0, z + 3.0))
                fill(F, Q, hexc(col), 0.7)
            z += 9.0 if x != 0.0 else 3.0
    for x in (-7.0, 7.0):
        line(F, A(pp(pr, x, 0, z0), pp(pr, x, 0, z1)), 2.0, hexc("#5A6072"), 0.9, seed=seed + 2, wob=0.2, twice=0)
    # the blocks: walls along the pavement, gaps for the side streets, windows floor by floor
    for side in (-1.0, 1.0):
        X = 11.0 * side
        z = max(z0, blocks)
        k = 0
        while z < z1:
            L = 22.0 + 18.0 * rnd(seed + k * 3 + int(side), 1)
            hh = 14.0 + 26.0 * rnd(seed + k * 3 + int(side), 2)
            za, zb = z, min(z + L, z1)
            Wq = A(pp(pr, X, 0, za), pp(pr, X, hh, za), pp(pr, X, hh, zb), pp(pr, X, 0, zb))
            fill(F, Wq, mix(hexc("#2A3048"), hexc("#3A4260"), rnd(seed + k, 4)))
            # the shopfronts lit along the bottom
            fill(F, A(pp(pr, X, 0.3, za), pp(pr, X, 2.6, za), pp(pr, X, 2.6, zb), pp(pr, X, 0.3, zb)),
                 mix(hexc("#C9A070"), hexc("#B8C4CC"), rnd(seed + k, 5)), 0.3)
            floors = int((hh - 4.0) / 3.2)
            cols = int(L / 2.6)
            for i in range(floors):
                y0 = 4.4 + 3.2 * i
                for j in range(cols):
                    q = seed * 997 + k * 131 + i * 17 + j + int(side) * 7
                    if rnd(q, 6) > 0.55:
                        continue
                    zz = za + 0.6 + 2.6 * j
                    Q = A(pp(pr, X, y0, zz), pp(pr, X, y0 + 1.6, zz), pp(pr, X, y0 + 1.6, zz + 1.5),
                          pp(pr, X, y0, zz + 1.5))
                    if abs(Q[1][1] - Q[0][1]) < 1.2:
                        continue
                    fill(F, Q, WARM_WIN if rnd(q, 7) < 0.7 else COOL_WIN, 0.9)
            z = zb + 6.0 + 6.0 * rnd(seed + k, 8)
            k += 1


WARM_WIN, COOL_WIN = hexc("#F2DDA4"), hexc("#D6E2EC")


def traffic(F, pr, t: float, z0: float, z1: float, seed: int = 0, bloom: float = 0.0) -> None:
    """The cars on the road, far to near: on the left lanes they come toward the camera
    (headlights), on the right ones they go away (tail lights); every light has its glow and its
    streak of reflection on the wet road."""
    cars = []
    for li, (x, d) in enumerate(((-5.2, 1), (-1.8, 1), (1.8, -1), (5.2, -1))):
        v = 10.0 + 3.0 * rnd(seed + li, 1)
        gap = 7.0 + 4.0 * rnd(seed + li, 2)
        n = int((z1 - z0) / gap) + 2
        for k in range(n):
            base = k * gap + 5.0 * rnd(seed * 31 + li * 7 + k, 3)
            z = z0 + (base - d * v * t) % (n * gap)
            if z0 <= z <= z1:
                cars.append((z, x + 0.3 * (rnd(seed + li * 13 + k, 4) - 0.5), d, li * 50 + k))
    cars.sort(key=lambda c: -c[0])
    for z, x, d, k in cars:
        s = pr.f / z
        body = A(pp(pr, x - 0.9, 0.15, z), pp(pr, x - 0.8, 1.3, z), pp(pr, x + 0.8, 1.3, z), pp(pr, x + 0.9, 0.15, z))
        fill(F, body, hexc("#151822"), 0.9)
        col = HEAD_L if d > 0 else TAIL_L
        for dx in (-0.62, 0.62):
            lx, ly = pp(pr, x + dx, 0.62, z)
            r = 0.13 * s
            # its reflection on the wet road: a soft streak from under the car toward us
            a_, b_ = pp(pr, x + dx, 0.0, z), pp(pr, x + dx, -1.1, z)
            line(F, A(a_, b_), 0.22 * s, col, 0.2 + 0.08 * bloom, seed=k, wob=0.0, taper=0.95, twice=0)
            glow(F, lx, ly, (1.1 + 1.2 * bloom) * s, col, 0.3 + 0.2 * bloom)
            dot(F, lx, ly, r, mix(col, hexc("#FFFFFF"), 0.5), 0.95)


def railing_pp(F, pr, x0: float, x1: float, base: float, z: float, h: float = 1.15, post: float = 2.0,
               bar: float = 0.2, a: float = 1.0, bar_a: float = 0.5, seed: int = 0) -> None:
    """A railing along x at depth z standing on height base: the handrail, a rail at the foot,
    posts every post metres and thin bars between them."""
    s = pr.f / z
    x = math.floor(x0 / bar) * bar
    while x <= x1:
        line(F, A(pp(pr, x, base + 0.05, z), pp(pr, x, base + h, z)), max(0.9, 0.018 * s), RAIL, bar_a * a,
             seed=seed + int(x * 10) % 97, wob=0.0, twice=0)
        x += bar
    x = math.floor(x0 / post) * post
    while x <= x1:
        line(F, A(pp(pr, x, base, z), pp(pr, x, base + h + 0.04, z)), 0.05 * s, RAIL, a, seed=seed + 3, wob=0.1,
             twice=0)
        x += post
    for yy, wd in ((base + h, 0.06), (base + 0.1, 0.035)):
        line(F, A(pp(pr, x0, yy, z), pp(pr, x1, yy, z)), wd * s, RAIL, a, seed=seed + 5, wob=0.15, twice=0)
    line(F, A(pp(pr, x0, base + h + 0.02, z), pp(pr, x1, base + h + 0.02, z)), 0.012 * s, hexc("#9AA2B8"), 0.6 * a,
         seed=seed + 6, wob=0.15, twice=0)


# ---------------------------------------------------------------------------------------------
# the overpass after rain from the side (its arrival and the run's first shot)
# ---------------------------------------------------------------------------------------------
OV = Persp(horizon=430.0, cam_h=7.2, f=1050.0)
OV_ZF, OV_ZW, OV_ZB = 10.6, 12.0, 13.4    # the walkway's front edge, middle line, back edge (m)
OV_DECK = 6.0                             # its height over the road (m)
OV_S = OV.f / OV_ZW                       # px a metre on the walkway
OV_Y = OV.horizon + (OV.cam_h - OV_DECK) * OV_S
OV_LAMPS = (-8.0, 0.0, 8.0)


def ov_x(xm: float) -> float:
    """x of a point xm metres along the walkway (the picture's own units)."""
    return OV.cx + xm * OV_S


def overpass_side(F, t: float, figures, bloom: float = 0.0, seed: int = 0, pr=None, x0: float = -16.0,
                  x1: float = 16.0) -> None:
    """The overpass after rain seen from the side across the street: the night street running away
    under it, its traffic, the bridge from x0 to x1 (m) with its two railings, its piers and lamps;
    figures(F) draws the people on the walkway (standing on OV_Y, OV_S units a metre). pr: the
    camera (OV, or OV tracking sideways by its ox)."""
    pr = pr or OV
    w.sky(F)
    w.stars(F, 50, seed=seed + 1, a=0.45, y1=420.0)
    w.moon(F, 1530.0, 215.0, 20.0, a=0.9)
    w.clouds(F, (380.0, 1200.0), 200.0, 70.0, seed=seed + 2, drift=3.0, a=0.35)
    sky_dx = -pr.ox * pr.f / 450.0
    cmp.skyline(F, 432.0, seed=seed + 3, lit=0.9, hmax=230.0, col="#2E3656", x0=-900.0 + sky_dx,
                x1=2900.0 + sky_dx)
    road(F, pr, 13.0, 420.0, seed=seed + 4)
    traffic(F, pr, t, 13.0, 90.0, seed=seed + 5, bloom=bloom)
    vis = lambda x: abs(pp(pr, x, OV_DECK, OV_ZF)[0] - 960.0) < 1400.0          # noqa: E731
    # the piers under the slab
    for x in np.arange(math.ceil((x0 + 2.0) / 15.2) * 15.2 - 7.6, x1 - 1.0, 15.2):
        if not vis(x):
            continue
        P = quad(pr, x - 0.45, x + 0.45, 0.0, 5.1, OV_ZW)
        wash(F, P, shade(CONCRETE, -0.22), 1.0, seed=seed + 6, edge=0.1, grad=0.15, light=(1, 0))
        loop(F, P, 1.4, a=0.5, seed=seed + 6)
    # the walkway: the back railing, the wet floor and the lamps' light on it
    lamps = [x for x in np.arange(math.ceil(x0 / 8.0) * 8.0, x1 + 0.1, 8.0) if vis(x)]
    railing_pp(F, pr, x0, x1, OV_DECK, OV_ZB, bar=0.22, bar_a=0.55, seed=seed + 7)
    floor = A(pp(pr, x0, OV_DECK, OV_ZF), pp(pr, x1, OV_DECK, OV_ZF), pp(pr, x1, OV_DECK, OV_ZB),
              pp(pr, x0, OV_DECK, OV_ZB))
    wash(F, floor, WET, 1.0, seed=seed + 8, edge=0.0, inset=0, tex=0.6)
    for x in lamps:
        pool(F, pp(pr, x, OV_DECK, OV_ZW)[0], OV_Y + 4.0, 260.0, hexc("#FFD48A"), 0.35 * (1.0 + bloom))
    figures(F)
    # the front railing over their legs, the slab's face, the lamps on their posts
    railing_pp(F, pr, x0, x1, OV_DECK, OV_ZF, bar=0.22, bar_a=0.3, seed=seed + 9)
    face = quad(pr, x0, x1, 5.1, OV_DECK, OV_ZF)
    wash(F, face, CONCRETE, 1.0, seed=seed + 10, edge=0.0, grad=0.1, light=(0, -1), inset=0, tex=0.7)
    line(F, A(pp(pr, x0, OV_DECK, OV_ZF), pp(pr, x1, OV_DECK, OV_ZF)), 2.0, a=0.7, seed=seed + 11)
    line(F, A(pp(pr, x0, 5.1, OV_ZF), pp(pr, x1, 5.1, OV_ZF)), 1.6, a=0.6, seed=seed + 12)
    line(F, A(pp(pr, x0, 5.75, OV_ZF), pp(pr, x1, 5.75, OV_ZF)), 4.0, hexc("#B9BFCA"), 0.4, seed=seed + 13,
         twice=0)
    s = pr.f / OV_ZF
    for k, x in enumerate(lamps):
        bx, by = pp(pr, x, OV_DECK, OV_ZF)
        tx, ty = pp(pr, x, OV_DECK + 4.2, OV_ZF)
        line(F, A((bx, by), (tx, ty), (tx + 0.45 * s, ty + 0.05 * s)), 0.07 * s, RAIL, 1.0,
             seed=seed + 14 + int(x) % 7, wob=0.1)
        hx, hy = tx + 0.45 * s, ty + 0.12 * s
        glow(F, hx, hy + 30.0, 330.0 * (1.0 + 0.4 * bloom), hexc("#FFD48A"), 0.38 * (1.0 + 0.5 * bloom))
        glow(F, hx, hy, 40.0, hexc("#FFF2C8"), 0.85)
        wash(F, ellipse(hx, hy, 0.22 * s, 0.08 * s, 16), hexc("#FFE6A8"), 1.0, seed=seed + 20 + k, edge=0.05)


def pool(F, x: float, y: float, r: float, col, a: float, flat: float = 0.22) -> None:
    """A light's pool on the ground: a glow squashed flat (by flat: seen low, small)."""
    D = F.S(np.array([[x, y]]))[0]
    F.c.save()
    F.c.translate(float(D[0]), float(D[1]))
    F.c.scale(1.0, flat)
    F.c.translate(-float(D[0]), -float(D[1]))
    glow(F, x, y, r, col, a)
    F.c.restore()
