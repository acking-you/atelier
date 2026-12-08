"""bc.kit.bike: a bicycle and the person on it, seen side on, painted.

    J = cyclist(F, x, ground_y, h, look, crank=crank_angle(F.t, 1.2), roll=dist / (WHEEL_R * h))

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
import skia

from .body import figure, shadow_under
from .core import TAU, clamp, hexc, lerp, shade, sk
from .light import atmo, lit
from .paint import stroke
from .rig import HALF_PI, STAND, Look, Pose, build_of, solve

__all__ = ["BikeGeom", "geom_for", "ride", "cyclist", "crank_angle", "WHEEL_R"]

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


def _bike(F, x: float, y: float, h: float, fx: float, G: BikeGeom, crank: float, roll: float,
          col, a: float, pedal: str | None, fog: float) -> None:
    """The bicycle (pedal None: frame and wheels; 'r' / 'l': only that crank and its pedal)."""
    L = F.light
    c = F.c

    def W(p):
        return np.array([x + fx * p[0] * h, y - p[1] * h])

    w = max(1.0, 0.014 * h)
    dark = atmo(L, lit(L, hexc("#2E2C30"), 0.0), fog)
    if pedal is not None:
        th = crank if pedal == "r" else crank + math.pi
        p = _pedal(G, th)
        stroke(F.c, np.array([W(G.bb), W(p)]), w * 1.3, atmo(L, lit(L, shade(col, -0.25), 0.2), fog), a)
        pd = W(p)
        stroke(F.c, np.array([pd - (0.03 * h, 0.0), pd + (0.03 * h, 0.0)]), w * 1.7, dark, a)
        return
    R = WHEEL_R * h
    for ax in (G.rear, G.front):
        cx, cy = W(ax)
        p = skia.Paint(AntiAlias=True, Color=sk(dark, a), StrokeWidth=max(1.6, 0.022 * h))
        p.setStyle(skia.Paint.kStroke_Style)
        c.drawCircle(float(cx), float(cy), float(R * 0.95), p)
        rim = atmo(L, lit(L, hexc("#B9BEC4"), 0.4), fog)
        p2 = skia.Paint(AntiAlias=True, Color=sk(rim, 0.8 * a), StrokeWidth=max(0.8, 0.006 * h))
        p2.setStyle(skia.Paint.kStroke_Style)
        c.drawCircle(float(cx), float(cy), float(R * 0.86), p2)
        p3 = skia.Paint(AntiAlias=True, Color=sk(rim, 0.35 * a), StrokeWidth=0.7)
        for k in range(9):
            g = roll * fx + k * math.pi / 4.5
            c.drawLine(float(cx), float(cy), float(cx + math.cos(g) * R * 0.85), float(cy + math.sin(g) * R * 0.85), p3)
        c.drawCircle(float(cx), float(cy), float(0.014 * h), skia.Paint(AntiAlias=True, Color=sk(rim, a)))
    head_top = (G.bar[0] - 0.06, G.bar[1] - 0.03)
    head_bot = (G.front[0] - 0.08, 0.42)
    seat_top = (G.saddle[0] + 0.01, G.saddle[1] - 0.03)
    tubes = [(G.bb, seat_top), (G.bb, head_bot), ((seat_top[0] + 0.01, seat_top[1] - 0.04), head_top),
             (G.bb, G.rear), (G.rear, (seat_top[0] + 0.005, seat_top[1] - 0.06)), (head_bot, G.front),
             (head_bot, head_top)]
    fc = atmo(L, lit(L, col, 0.35), fog)
    hi = atmo(L, lit(L, col, 0.9), fog)
    for p_, q_ in tubes:
        P = np.array([W(p_), W(q_)])
        stroke(c, P, w * 1.4, fc, a)
        stroke(c, P - (0.0, w * 0.35), w * 0.45, hi, 0.5 * a)
    cx, cy = W(G.bb)
    p = skia.Paint(AntiAlias=True, Color=sk(atmo(L, lit(L, hexc("#8E9298"), 0.2), fog), a), StrokeWidth=w)
    p.setStyle(skia.Paint.kStroke_Style)
    c.drawCircle(float(cx), float(cy), float(0.045 * h), p)
    rr = W(G.rear)
    stroke(c, np.array([(cx, cy - 0.045 * h), rr + (0, -0.02 * h)]), 0.9, dark, 0.6 * a)
    stroke(c, np.array([(cx, cy + 0.045 * h), rr + (0, 0.02 * h)]), 0.9, dark, 0.6 * a)
    s0 = W((G.saddle[0] - 0.05, G.saddle[1]))
    s1 = W((G.saddle[0] + 0.05, G.saddle[1] - 0.005))
    stroke(c, np.array([s0, (s0 + s1) / 2 + (0, -0.006 * h), s1]), 0.03 * h, dark, a, smooth=True)
    b0 = W(head_top)
    b1 = W(G.bar)
    stroke(c, np.array([b0, b0 + (fx * 0.02 * h, -0.03 * h), b1]), w * 1.3, fc, a, smooth=True)
    stroke(c, np.array([b1 - (fx * 0.005 * h, 0), b1 + (fx * 0.03 * h, 0.005 * h)]), 0.024 * h, dark, a)


def cyclist(F, x: float, y: float, h: float, look: Look, crank: float, roll: float, facing: int = 1,
            stand: float = 0.0, base: Pose | None = None, seed: int = 3, a: float = 1.0, col="#3E6E8E",
            shadow_a: float = 0.28, props=None, fog: float = 0.0, head=None) -> dict:
    """A rider on a bicycle: x is the bottom bracket's ground point, y the ground, h the rider's
    height, crank the right pedal's angle, roll the wheels' turn (distance / wheel radius).
    head: a function of the pose that turns the head (a look back)."""
    G = geom_for(look)
    fx = 1.0 if facing >= 0 else -1.0
    P, hx = ride(look, crank, stand, base)
    P["yaw"] = fx * HALF_PI
    if head is not None:
        P = head(P)
    col = hexc(col) if isinstance(col, str) else col
    if shadow_a > 0:
        shadow_under(F, x, y + 0.004 * h, 0.5 * h, 0.03 * h, shadow_a * a)
    far = "l" if fx > 0 else "r"
    near = "r" if far == "l" else "l"
    rx = x + fx * hx * h
    _bike(F, x, y, h, fx, G, crank, roll, col, a, far, fog)
    figure(F, rx, y, h, P, look, seed=seed, a=a, fog=fog, shadow_a=0.0, parts=("leg_" + far, "arm_" + far))
    _bike(F, x, y, h, fx, G, crank, roll, col, a, None, fog)
    _bike(F, x, y, h, fx, G, crank, roll, col, a, near, fog)
    return figure(F, rx, y, h, P, look, seed=seed, a=a, fog=fog, shadow_a=0.0,
                  skip=("leg_" + far, "arm_" + far, "shadow"), props=props)
