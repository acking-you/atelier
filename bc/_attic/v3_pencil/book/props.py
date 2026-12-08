"""bc.book.props: the things people hold and carry, drawn in the same pencil and wash.

Each takes the world point it hangs from (usually a hand from figure()'s joints, `J["handr"]`) and
a size in world units; most are meant to be handed to figure() as a prop, so they are drawn at
the right depth:  figure(F, x, y, h, P, look, props={"hand_r": lambda J: phone(F, *J["handr"], 30)}).
"""
from __future__ import annotations

import math

import numpy as np

from .canvas import Frame
from .core import TAU, A, clamp, ellipse, hexc, lerp, mix, rnd, rrect_pts, shade, spline
from .pencil import dot, glow, line, loop, shadow, wash

__all__ = ["held_hat", "phone", "sparkler", "umbrella", "suitcase", "basin", "paper", "can", "snack_bag",
           "guitar", "book", "bag"]


def held_hat(F: Frame, x: float, y: float, R: float, yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0,
             a: float = 1.0, seed: int = 0) -> None:
    """His straw hat held by its brim at (x, y) (the brim's centre), R the head radius it fits."""
    from .head import _HAT_E, _Head, straw_hat
    bx, by, _d = _Head(0.0, 0.0, R, yaw, pitch, roll).proj(0.0, 0.36, 0.0, _HAT_E)
    wpx = clamp(R * 8.0 * F.z * 0.0062, 1.05, 2.4) / max(F.z, 1e-6)
    straw_hat(F, x - float(bx), y - float(by), R, yaw, pitch, roll, a, wpx, 0.8, seed)


def worn_hat(look, P, x: float, y: float, h: float) -> tuple:
    """Where a hat worn in pose P by a figure standing at (x, y), h tall, sits: (brim centre x, y,
    yaw, pitch, roll, R), to draw it with held_hat as it is taken off or put on."""
    from .figure import _View, build_of, solve
    from .head import _HAT_E, _Head
    B = build_of(look)
    J = solve(look, P)
    up = P["yaw"] + P["twist"]
    c = _View(x, y, h, P["yaw"]).pt(J["head"], up)
    R = B.R * h
    yaw, pitch, roll = up + P["hy"], P["hp"] + P["hpd"], P["hr"]
    bx, by, _d = _Head(0.0, 0.0, R, yaw, pitch, roll).proj(0.0, 0.36, 0.0, _HAT_E)
    return float(c[0] + bx), float(c[1] + by), yaw, pitch, roll, R


def phone(F: Frame, x: float, y: float, s: float, ang: float = 0.0, lit: float = 0.0, a: float = 1.0,
          seed: int = 0, screen=None) -> None:
    """A phone held at (x, y), s tall; lit 0..1 its screen's light; screen(F, quad) draws on it."""
    w = s * 0.5
    P = rrect_pts(-w / 2, -s / 2, w / 2, s / 2, s * 0.08, 4)
    c, sn = math.cos(ang), math.sin(ang)
    rot = np.array([[c, sn], [-sn, c]])
    Q = P @ rot + (x, y)
    wash(F, Q, hexc("#3A3A40"), a, seed, edge=0.1)
    S = rrect_pts(-w / 2 + s * 0.04, -s / 2 + s * 0.06, w / 2 - s * 0.04, s / 2 - s * 0.06, s * 0.04, 3) @ rot + (x, y)
    wash(F, S, mix(hexc("#2E3442"), hexc("#E8F0FF"), lit), a, seed + 1, edge=0.05, tex=0.2)
    if lit > 0:
        glow(F, x, y, s * 2.2, hexc("#CFE0FF"), 0.35 * lit * a)
        if screen is not None:
            screen(F, S)
    loop(F, Q, 1.2, a=0.85 * a, seed=seed, wob=0.3)


def sparkler(F: Frame, x: float, y: float, s: float, ang: float = -1.1, a: float = 1.0, seed: int = 0) -> None:
    """A sparkler held at (x, y): a wire s long, a fizzing ball of sparks at its tip."""
    tx, ty = x + math.cos(ang) * s, y + math.sin(ang) * s
    line(F, A((x, y), (tx, ty)), 1.4, hexc("#77706A"), a, seed=seed, wob=0.2, twice=0)
    glow(F, tx, ty, s * 1.6, hexc("#FFD07A"), 0.55 * a, add=True)
    glow(F, tx, ty, s * 0.4, hexc("#FFF6D8"), 0.9 * a, add=True)
    for i in range(16):
        r0 = rnd(seed * 97 + F.k * 31 + i, 1)
        g = rnd(seed * 89 + F.k * 17 + i, 2) * TAU
        L = s * (0.25 + 0.75 * r0)
        p0 = (tx + math.cos(g) * L * 0.25, ty + math.sin(g) * L * 0.25)
        p1 = (tx + math.cos(g) * L, ty + math.sin(g) * L + 0.1 * L)
        line(F, A(p0, p1), 1.3, hexc("#FFE7A8"), a * (0.5 + 0.5 * r0), seed=i, wob=0.1, twice=0, grain=0.0)


def umbrella(F: Frame, x: float, y: float, R: float, tilt: float = 0.0, col="#7FA7C9", a: float = 1.0,
             seed: int = 0, shaft: float | None = None) -> np.ndarray:
    """An open umbrella held at (x, y): the shaft goes up `shaft` (default R), the canopy R wide."""
    shaft = R * 1.05 if shaft is None else shaft
    ux, uy = x + math.sin(tilt) * shaft, y - math.cos(tilt) * shaft
    sw = max(1.8, R * 0.022)
    line(F, A((x, y + R * 0.08), (ux, uy)), sw, hexc("#4A4040"), a, seed=seed, wob=0.2)
    n = 7
    ang = np.linspace(math.pi, 0, 41)
    base = []
    for k in range(41):
        u = k / 40
        sag = 0.07 * R * abs(math.sin(u * n * math.pi))
        base.append((math.cos(ang[k]) * R, R * 0.12 + sag))
    dome = [(math.cos(g) * R, -math.sin(g) * R * 0.55) for g in np.linspace(0, math.pi, 30)]
    shape = np.array(dome + base[1:-1])
    c, s = math.cos(tilt), math.sin(tilt)
    shape = shape @ np.array([[c, s], [-s, c]]) + (ux, uy + R * 0.1)
    wash(F, shape, hexc(col), a, seed + 1, edge=0.25, grad=0.12)
    loop(F, shape, 1.8, a=0.9 * a, seed=seed + 1)
    tip = np.array([0.0, -R * 0.55 - R * 0.08]) @ np.array([[c, s], [-s, c]]) + (ux, uy + R * 0.1)
    line(F, A((ux, uy), tuple(tip)), sw * 0.9, hexc("#4A4040"), a, seed=seed + 2, wob=0.1, twice=0)
    return shape


def suitcase(F: Frame, hx: float, hy: float, gy: float, s: float, back: int = -1, col="#5C6E8A", a: float = 1.0,
             seed: int = 0) -> None:
    """A wheeled suitcase pulled by its handle at (hx, hy), resting on its wheels on ground gy, s
    tall, trailing on side `back` (-1 left of the hand)."""
    wx = hx + back * s * 0.62
    body_top = gy - s * 0.95
    tl = (wx + back * s * 0.28, body_top)
    bl = (wx + back * s * 0.2, gy - s * 0.1)
    br = (wx - back * s * 0.2, gy - s * 0.13)
    tr = (wx - back * s * 0.08, body_top - s * 0.04)
    B = np.array([tl, tr, br, bl])
    line(F, A((hx, hy), (tr[0] + (tl[0] - tr[0]) * 0.3, tr[1] + 2)), 2.0, hexc("#444044"), a, seed=seed, wob=0.2)
    wash(F, spline(np.vstack([B, B[:1]]), 24, closed=False), hexc(col), a, seed + 1, edge=0.2)
    loop(F, B, 1.6, a=0.9 * a, seed=seed + 1)
    m0, m1 = (np.array(tl) + np.array(bl)) / 2, (np.array(tr) + np.array(br)) / 2
    line(F, np.array([m0, m1]), 1.0, a=0.5 * a, seed=seed + 3, twice=0)
    for p in (bl, br):
        dot(F, p[0], gy - s * 0.04, s * 0.05, hexc("#2F2C2C"), a)
    shadow(F, wx, gy, s * 0.3, s * 0.04, 0.2 * a)


def basin(F: Frame, x: float, y: float, s: float, col="#C94A3E", a: float = 1.0, seed: int = 0) -> None:
    """A red enamel washbasin carried at the hip, held by its rim at (x, y), s across."""
    rim = ellipse(x, y + s * 0.12, s * 0.5, s * 0.14, 30)
    bowl = np.vstack([ellipse(x, y + s * 0.12, s * 0.5, s * 0.14, 30)[8:23], [[x - s * 0.33, y + s * 0.42],
                                                                               [x + s * 0.33, y + s * 0.42]]])
    wash(F, np.array([[x - s * 0.5, y + s * 0.12], [x + s * 0.5, y + s * 0.12], [x + s * 0.34, y + s * 0.44],
                      [x - s * 0.34, y + s * 0.44]]), hexc(col), a, seed, edge=0.2, grad=0.1)
    wash(F, rim, shade(hexc(col), 0.12), a, seed + 1, edge=0.1)
    loop(F, rim, 1.4, a=0.85 * a, seed=seed + 1)
    line(F, np.array([[x - s * 0.5, y + s * 0.12], [x - s * 0.34, y + s * 0.44], [x + s * 0.34, y + s * 0.44],
                      [x + s * 0.5, y + s * 0.12]]), 1.4, a=0.85 * a, seed=seed + 2)
    _ = bowl


def paper(F: Frame, x: float, y: float, s: float, ang: float = 0.0, a: float = 1.0, seed: int = 0,
          lines: bool = True) -> None:
    """A sheet of paper at (x, y), s tall, with abstract ruled marks (never letters)."""
    w = s * 0.72
    P = np.array([[-w / 2, -s / 2], [w / 2, -s / 2], [w / 2, s / 2], [-w / 2, s / 2]])
    c, sn = math.cos(ang), math.sin(ang)
    rot = np.array([[c, sn], [-sn, c]])
    Q = P @ rot + (x, y)
    wash(F, Q, hexc("#FBF8F0"), a, seed, edge=0.08, tex=0.2)
    loop(F, Q, 1.0, a=0.6 * a, seed=seed, wob=0.2)
    if lines:
        for i in range(5):
            yy = -s * 0.32 + i * s * 0.14
            L = w * (0.55 + 0.25 * rnd(seed + i, 3))
            p = np.array([[-w * 0.36, yy], [-w * 0.36 + L, yy]]) @ rot + (x, y)
            line(F, p, 0.9, hexc("#9A9AA8"), 0.55 * a, seed=seed + i, wob=0.2, twice=0)


def can(F: Frame, x: float, y: float, s: float, col="#D9534A", a: float = 1.0, seed: int = 0) -> None:
    """A drink can held at (x, y), s tall."""
    w = s * 0.42
    P = rrect_pts(x - w / 2, y - s / 2, x + w / 2, y + s / 2, w * 0.18, 3)
    wash(F, P, hexc(col), a, seed, edge=0.15, grad=0.15)
    wash(F, rrect_pts(x - w / 2, y - s * 0.1, x + w / 2, y + s * 0.12, 1, 2), hexc("#F3EEE4"), a * 0.9, seed + 1,
         edge=0.05, tex=0.2)
    loop(F, P, 1.2, a=0.85 * a, seed=seed)


def snack_bag(F: Frame, x: float, y: float, s: float, a: float = 1.0, seed: int = 0) -> None:
    """A crinkly bag of snacks held at its top corner (x, y), s tall."""
    P = np.array([[x - s * 0.05, y - s * 0.08], [x + s * 0.62, y - s * 0.12], [x + s * 0.66, y + s * 0.82],
                  [x + s * 0.32, y + s * 0.9], [x - s * 0.02, y + s * 0.84]])
    S = spline(P, 24, closed=True)
    wash(F, S, hexc("#E7A83E"), a, seed, edge=0.2, grad=0.12)
    loop(F, S, 1.4, a=0.85 * a, seed=seed)
    wash(F, ellipse(x + s * 0.32, y + s * 0.4, s * 0.16, s * 0.14, 16), hexc("#D9473A"), a, seed + 1, edge=0.1)
    for i in range(3):
        line(F, A((x + s * (0.05 + 0.2 * i), y - s * 0.05), (x + s * (0.1 + 0.2 * i), y + s * 0.04)), 0.9,
             a=0.5 * a, seed=seed + 4 + i, twice=0)


def guitar(F: Frame, body, neck_end, s: float, a: float = 1.0, seed: int = 0) -> None:
    """A guitar: its body centred at `body` (a world point), its neck toward `neck_end`, s long."""
    b = np.asarray(body, float)
    d = np.asarray(neck_end, float) - b
    L = float(np.hypot(*d)) + 1e-9
    u = d / L
    n = np.array([-u[1], u[0]])
    lower = b - u * s * 0.12
    upper = b + u * s * 0.12
    Pb = np.vstack([ellipse(*lower, s * 0.2, s * 0.17, 28, rot=math.atan2(u[1], u[0])),
                    ])
    Pu = ellipse(*upper, s * 0.15, s * 0.13, 24, rot=math.atan2(u[1], u[0]))
    wash(F, Pb, hexc("#C98A4A"), a, seed, edge=0.25, grad=0.12)
    wash(F, Pu, hexc("#C98A4A"), a, seed + 1, edge=0.25, grad=0.12)
    loop(F, Pb, 1.5, a=0.85 * a, seed=seed)
    loop(F, Pu, 1.5, a=0.85 * a, seed=seed + 1)
    dot(F, *(b + u * s * 0.02), s * 0.045, hexc("#3A2E2A"), a)
    tip = b + u * s * 0.85
    neck = np.array([upper + u * s * 0.1 + n * s * 0.025, tip + n * s * 0.022, tip - n * s * 0.022,
                     upper + u * s * 0.1 - n * s * 0.025])
    wash(F, neck, hexc("#7A5236"), a, seed + 2, edge=0.1)
    loop(F, neck, 1.2, a=0.8 * a, seed=seed + 2)
    _ = lerp


def book(F: Frame, x: float, y: float, w: float, h: float, col="#7D93B0", a: float = 1.0, seed: int = 0,
         open_: bool = False) -> None:
    """A book lying flat (a box w by h at (x, y) its top left), closed or open."""
    if open_:
        for side in (0, 1):
            l = x + side * w / 2
            P = rrect_pts(l, y, l + w / 2, y + h, 2, 2)
            wash(F, P, hexc("#FBF8F0"), a, seed + side, edge=0.08, tex=0.2)
            loop(F, P, 1.0, a=0.6 * a, seed=seed + side, wob=0.2)
        return
    P = rrect_pts(x, y, x + w, y + h, 2, 2)
    wash(F, P, hexc(col), a, seed, edge=0.2)
    loop(F, P, 1.2, a=0.8 * a, seed=seed)


def bag(F: Frame, x: float, y: float, s: float, col="#B4A78C", a: float = 1.0, seed: int = 0) -> None:
    """A big woven bag (the kind migrant workers carry) held by its handles at (x, y), s tall."""
    P = np.array([[x - s * 0.5, y + s * 0.1], [x + s * 0.5, y + s * 0.08], [x + s * 0.56, y + s * 0.95],
                  [x - s * 0.55, y + s * 0.97]])
    S = spline(P, 24, closed=True)
    wash(F, S, hexc(col), a, seed, edge=0.2, grad=0.1)
    loop(F, S, 1.6, a=0.9 * a, seed=seed)
    for i in range(4):
        yy = y + s * (0.3 + 0.17 * i)
        line(F, A((x - s * 0.5, yy), (x + s * 0.52, yy - 2)), 1.6, hexc(("#C8463C", "#3E66A8")[i % 2]), 0.7 * a,
             seed=seed + i + 3, twice=0)
    line(F, A((x - s * 0.25, y + s * 0.12), (x - s * 0.1, y - s * 0.12), (x + s * 0.12, y - s * 0.12),
              (x + s * 0.25, y + s * 0.1)), 1.6, a=0.85 * a, seed=seed + 9)
