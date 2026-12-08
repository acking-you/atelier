"""bc.book.bike: a bicycle and the person on it, seen side on.

    J = cyclist(F, x, ground_y, h, look, crank=crank_angle(F.t, 1.2), roll=dist / R, facing=1)

The bicycle is built round its rider (units of the rider's height h): the saddle is where the hip
sits with the leg nearly straight at the bottom of the stroke, the handlebar where the hands reach
with the back leaning a little. The feet never leave the pedals: each ankle is solved onto its
pedal as the cranks turn, and the wheels turn by the distance covered, so nothing slides.
Standing on the pedals (stand 1) lifts the hip off the saddle and over the cranks.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .canvas import Frame
from .core import TAU, A, clamp, ellipse, hexc, lerp, mix, shade
from .figure import HALF_PI, STAND, Look, Pose, build_of, figure, solve
from .pencil import dot, line, loop, shadow, wash

__all__ = ["BikeGeom", "geom_for", "ride", "cyclist", "rider_back", "crank_angle", "WHEEL_R"]

WHEEL_R = 0.19                 # wheel radius in units of the rider's height


@dataclass(frozen=True)
class BikeGeom:
    rear: tuple                # axle (x forward, y up), units of h, from the bottom bracket's ground point
    front: tuple
    bb: tuple                  # the bottom bracket (crank centre)
    crank: float
    hip: tuple                 # the rider's hip joints sitting
    saddle: tuple
    bar: tuple
    lean: float                # the rider's lean sitting


@lru_cache(maxsize=32)
def geom_for(look: Look) -> BikeGeom:
    B = build_of(look)
    bb = (0.0, 0.16)
    crank = 0.085
    Lc = B.leg - B.ankle
    ank_low = (bb[0] - B.foot * 0.22, bb[1] - crank + B.ankle)
    hx = -0.13
    dx = hx - ank_low[0]
    hy = ank_low[1] + math.sqrt(max(1e-6, (0.95 * Lc) ** 2 - dx * dx))
    lean = 0.42
    P = Pose(STAND, pu=hy / B.leg - 1.0, lean=lean)
    J = solve(look, P)
    sh = J["shr"]
    reach = 0.88 * B.arm
    ang = -0.62
    bar = (hx + sh[0] + reach * math.cos(ang), sh[1] + reach * math.sin(ang))
    return BikeGeom(rear=(-0.36, WHEEL_R), front=(0.37, WHEEL_R), bb=bb, crank=crank, hip=(hx, hy),
                    saddle=(hx - 0.01, hy - B.legw * 0.95), bar=bar, lean=lean)


def crank_angle(t: float, rev_per_s: float, phase: float = 0.0) -> float:
    """The crank's angle at t for a steady cadence (radians, 0 the right pedal at the top)."""
    return TAU * (rev_per_s * t + phase)


def _pedal(G: BikeGeom, th: float) -> np.ndarray:
    """A pedal's spindle at crank angle th (0 top, pi/2 forward): units of h, x forward, y up."""
    return np.array([G.bb[0] + G.crank * math.sin(th), G.bb[1] + G.crank * math.cos(th)])


def ride(look: Look, crank: float, stand: float = 0.0, base: Pose | None = None) -> tuple:
    """The pose of a rider at crank angle `crank` (the right pedal's), and the hip's place on the
    bicycle (x forward, units of h). Returns (pose, hip_x)."""
    B = build_of(look)
    G = geom_for(look)
    Lc = (B.leg - B.ankle) * 0.985
    stand = clamp(stand)
    hx = lerp(G.hip[0], 0.0, stand)
    ped = {"r": _pedal(G, crank), "l": _pedal(G, crank + math.pi)}
    ank = {k: p + np.array([-B.foot * 0.22, B.ankle]) for k, p in ped.items()}
    # the hip: on the saddle, or as high as the legs reach over the cranks (it bobs with the stroke)
    reach = min(a[1] + math.sqrt(max(1e-6, Lc * Lc - (hx - a[0]) ** 2)) for a in ank.values())
    hy = min(lerp(G.hip[1], reach - 0.01, stand), reach)
    lean = lerp(G.lean, 0.62, stand)
    P = Pose(base or STAND, pu=hy / B.leg - 1.0, lean=(base or STAND)["lean"] + lean)
    for k, side in (("l", 1.0), ("r", -1.0)):
        a = ank[k]
        P[k + "f"] = ((a[0] - hx) / B.leg, (a[1] - B.ankle) / B.leg, 0.04)
        th = crank + (0.0 if k == "r" else math.pi)
        P[k + "a"] = -0.12 + 0.18 * math.sin(th - 0.6)
    J = solve(look, P)
    for k, side in (("l", 1.0), ("r", -1.0)):
        sh = J["sh" + k]
        tgt = np.array([G.bar[0] - hx, G.bar[1], side * (B.shW + 0.01)])
        v = (tgt - sh) / B.arm
        P[k + "h"] = (float(v[0]), float(v[1]), float(v[2]) * side)
    return P, hx


def _bike(F: Frame, x: float, y: float, h: float, fx: float, G: BikeGeom, crank: float, roll: float,
          col, seed: int, a: float, pedal: str | None) -> None:
    """The bicycle (pedal None: frame and wheels; 'r' / 'l': only that crank and its pedal)."""
    def W(p):
        return np.array([x + fx * p[0] * h, y - p[1] * h])

    ink = F.mood.ink
    w = max(1.0, 0.011 * h)
    if pedal is not None:
        th = crank if pedal == "r" else crank + math.pi
        p = _pedal(G, th)
        line(F, np.array([W(G.bb), W(p)]), w * 1.3, shade(col, -0.25), a, seed=seed + (3 if pedal == "r" else 4),
             wob=0.1, twice=0)
        pd = W(p)
        line(F, np.array([pd - (0.03 * h, 0.0), pd + (0.03 * h, 0.0)]), w * 1.6, hexc("#3A3434"), a,
             seed=seed + 5, wob=0.1, twice=0)
        return
    R = WHEEL_R * h
    tyre = hexc("#353234")
    for i, ax in enumerate((G.rear, G.front)):
        c = W(ax)
        line(F, ellipse(c[0], c[1], R, R, 48), max(1.6, 0.016 * h), tyre, 0.95 * a, seed=seed + 10 + i, wob=0.3,
             boil=0.4, twice=0)
        line(F, ellipse(c[0], c[1], R * 0.86, R * 0.86, 44), max(0.8, 0.005 * h), mix(tyre, col, 0.5), 0.6 * a,
             seed=seed + 12 + i, wob=0.2, twice=0)
        for k in range(8):
            g = roll * fx + k * math.pi / 4
            line(F, np.array([c, c + (math.cos(g) * R * 0.85, math.sin(g) * R * 0.85)]), 0.7,
                 mix(ink, (1, 1, 1), 0.35), 0.45 * a, seed=seed + 20 + k, wob=0.0, twice=0, taper=1.0)
        dot(F, c[0], c[1], 0.012 * h, ink, a)
    head_top = (G.bar[0] - 0.06, G.bar[1] - 0.03)
    head_bot = (G.front[0] - 0.08, 0.42)
    seat_top = (G.saddle[0] + 0.01, G.saddle[1] - 0.03)
    tubes = [(G.bb, seat_top), (G.bb, head_bot), ((seat_top[0] + 0.01, seat_top[1] - 0.04), head_top),
             (G.bb, G.rear), (G.rear, (seat_top[0] + 0.005, seat_top[1] - 0.06)), (head_bot, G.front),
             (head_bot, head_top)]
    for i, (p, q) in enumerate(tubes):
        line(F, np.array([W(p), W(q)]), w * 1.25, col, a, seed=seed + 30 + i, wob=0.15, boil=0.3, twice=0.6)
    # the chain ring and the chain
    c = W(G.bb)
    line(F, ellipse(c[0], c[1], 0.045 * h, 0.045 * h, 24), w, shade(col, -0.3), 0.85 * a, seed=seed + 40,
         wob=0.1, twice=0)
    rr = W(G.rear)
    line(F, np.array([c + (0, -0.045 * h), rr + (0, -0.02 * h)]), 0.8, ink, 0.5 * a, seed=seed + 41, wob=0.1,
         twice=0)
    line(F, np.array([c + (0, 0.045 * h), rr + (0, 0.02 * h)]), 0.8, ink, 0.5 * a, seed=seed + 42, wob=0.1,
         twice=0)
    # the saddle and the handlebar
    s0 = W((G.saddle[0] - 0.05, G.saddle[1]))
    s1 = W((G.saddle[0] + 0.05, G.saddle[1] - 0.005))
    line(F, np.array([s0, (s0 + s1) / 2 + (0, -0.006 * h), s1]), 0.028 * h, hexc("#3B3432"), a, seed=seed + 43,
         wob=0.1, twice=0, taper=0.7)
    b0 = W(head_top)
    b1 = W(G.bar)
    line(F, np.array([b0, b0 + (fx * 0.02 * h, -0.03 * h), b1]), w * 1.3, shade(col, -0.2), a, seed=seed + 44,
         wob=0.1, twice=0)
    line(F, np.array([b1 - (fx * 0.005 * h, 0), b1 + (fx * 0.03 * h, 0.005 * h)]), 0.022 * h, hexc("#3B3432"), a,
         seed=seed + 45, wob=0.1, twice=0)


def cyclist(F: Frame, x: float, y: float, h: float, look: Look, crank: float, roll: float, facing: int = 1,
            stand: float = 0.0, base: Pose | None = None, seed: int = 3, a: float = 1.0, col="#3E6E8E",
            shadow_a: float = 0.2, boil: float = 0.8, props=None) -> dict:
    """A rider on a bicycle: x is the bottom bracket's ground point, y the ground, h the rider's
    height, crank the right pedal's angle, roll the wheels' turn (distance / wheel radius)."""
    G = geom_for(look)
    fx = 1.0 if facing >= 0 else -1.0
    P, hx = ride(look, crank, stand, base)
    P["yaw"] = fx * HALF_PI
    col = hexc(col) if isinstance(col, str) else col
    if shadow_a > 0:
        shadow(F, x, y + 0.004 * h, 0.5 * h, 0.03 * h, shadow_a)
    far = "l" if fx > 0 else "r"
    rx = x + fx * hx * h
    near = "r" if far == "l" else "l"
    _bike(F, x, y, h, fx, G, crank, roll, col, seed, a, far)
    figure(F, rx, y, h, P, look, seed=seed, a=a, boil=boil, parts=("leg_" + far, "arm_" + far))
    _bike(F, x, y, h, fx, G, crank, roll, col, seed, a, None)
    _bike(F, x, y, h, fx, G, crank, roll, col, seed, a, near)
    return figure(F, rx, y, h, P, look, seed=seed, a=a, boil=boil, skip=("leg_" + far, "arm_" + far, "shadow"),
                  props=props)


def rider_back(F: Frame, x: float, y: float, h: float, look: Look, crank: float, seed: int = 3, a: float = 1.0,
               col="#3E6E8E", base: Pose | None = None, shadow_a: float = 0.2, boil: float = 0.8,
               look_back: float = 0.0) -> dict:
    """A rider seen from behind riding away from us: (x, y) the ground under the rear wheel, h the
    rider's height. The legs pump as the cranks turn (the pedals go up and down either side of the
    wheel); look_back 0..1 turns the head over the left shoulder toward us."""
    G = geom_for(look)
    B = build_of(look)
    col = hexc(col) if isinstance(col, str) else col
    P, hx = ride(look, crank, 0.0, base)
    P["yaw"] = math.pi
    if look_back > 0:
        P = P.but(twist=P["twist"] - 0.4 * look_back, hy=P["hy"] - 1.35 * look_back)
    ink = F.mood.ink
    from .figure import ELEV
    lift = (G.rear[0] - hx) * h * math.sin(ELEV)          # the hip is further away: a little higher
    if shadow_a > 0:
        shadow(F, x, y, 0.09 * h, 0.02 * h, shadow_a)
    bw = 0.13 * h
    by_ = y - lift - G.bar[1] * h
    line(F, np.array([[x - bw, by_ + 0.01 * h], [x + bw, by_]]), max(1.4, 0.012 * h), shade(col, -0.2), a,
         seed=seed + 50, wob=0.1, twice=0)
    J = figure(F, x, y - lift, h, P, look, seed=seed, a=a, boil=boil)
    R = WHEEL_R * h
    cy = y - R
    tyre = hexc("#353234")
    Wl = ellipse(x, cy, R * 0.07, R, 24)
    wash(F, Wl, tyre, a, seed + 51, edge=0.1, inset=0.0)
    guard = np.array([[x - R * 0.12, cy - R * 0.9], [x - R * 0.13, cy - R * 0.2], [x + R * 0.13, cy - R * 0.2],
                      [x + R * 0.12, cy - R * 0.9]])
    wash(F, guard, col, a, seed + 52, edge=0.15)
    loop(F, guard, max(1.0, 0.006 * h), ink, 0.8 * a, seed + 52, boil=0.4)
    dot(F, x, cy - R * 0.5, R * 0.07, hexc("#D9473A"), a)
    return J
