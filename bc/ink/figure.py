"""bc.ink.figure: the people of the scroll: small figures of a few strokes (点景人物).

A figure is a head touched in with the tip of the brush, a body in one pressed stroke, limbs in
thin ones. It stands on a real rig (a pose is a flat dict of numbers; any blend of two poses is a
pose) so that it walks with feet that stay where they stand (bc.ink.gait) and acts by blending
poses, never by swapping drawings.

    P = STAND.but(face=1)                       # facing screen right
    figure(c, x, ground_y, h, P, BOY)           # h: its height in the canvas's units

Pose values: "face" +1 right / -1 left (a turn passes through 0: the figure narrows and opens
the other way); feet "lf", "rf": (forward, up) of the ankle in leg lengths from the ground point
under the pelvis; hands "lh", "rh": (forward, up, _) of the wrist in arm lengths from the
shoulder; "pf", "pu": the pelvis forward and up in leg lengths (pu < 0 crouches or sits); "lean",
"bend": the spine forward and its curl (radians); "hp": the head nodded down; "la", "ra": the
feet's pitch.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import skia

from .brush import INK, OCHRE, PAPER, WHITE, blur, dab, hair, path_of, stroke, wash
from .core import TAU, clamp, lerp, mix, rnd, sk, smooth, vn

__all__ = ["Look", "Build", "Pose", "STAND", "mixp", "build_of", "solve", "figure", "HALF_PI",
           "arm_to", "hand_at",
           "alive", "sit", "crouch", "wave", "bump", "BOY", "CHILD", "YOUTH", "MAN", "ELDER",
           "GIRL", "FOLK"]

HALF_PI = math.pi / 2


@dataclass(frozen=True)
class Look:
    """How a figure is built and brushed."""
    name: str
    heads: float = 6.2          # height in head heights (4 a child, 6.5 a grown-up)
    stoop: float = 0.0          # an old back
    bulk: float = 1.0
    robe: float = 0.0           # 0 legs free ... 1 a robe to the shins
    tone: float = 0.9           # how dark the body is brushed
    top: str = ""               # "", "bun", "hat" (a straw hat), "bob", "tuft"
    cape: bool = False          # a straw cape over the shoulders
    build: "Build | None" = None  # its own measures (a drawn figure's), instead of heads' rule


BOY = Look("boy", heads=4.0, tone=0.82, top="tuft")
CHILD = Look("child", heads=4.0, tone=0.9)
YOUTH = Look("youth", heads=5.4, tone=0.88)
MAN = Look("man", heads=6.3, tone=0.92)
ELDER = Look("elder", heads=5.2, stoop=0.5, robe=0.92, tone=0.72, top="bun", bulk=1.1)
GIRL = Look("girl", heads=5.8, robe=0.86, tone=0.42, top="bob", bulk=0.9)
FOLK = Look("folk", heads=6.0, robe=0.6, tone=0.7)


@dataclass(frozen=True)
class Build:
    R: float       # head radius (units of the height)
    neck: float
    torso: float
    leg: float
    arm: float
    foot: float
    ankle: float


@lru_cache(maxsize=64)
def build_of(look: Look) -> Build:
    if look.build is not None:
        return look.build
    n = look.heads
    g = clamp((n - 3.6) / 2.8)
    R = 0.5 / n * 0.98
    neck = lerp(0.008, 0.02, g)
    leg = lerp(0.34, 0.46, g)
    return Build(R=R, neck=neck, torso=1.0 - leg - neck - 1.94 * R, leg=leg,
                 arm=lerp(0.3, 0.335, g), foot=lerp(0.15, 0.14, g), ankle=0.03)


_DEF = dict(yaw=HALF_PI, face=1.0, lean=0.0, bend=0.0, tw=0.0, hy=0.0, hp=0.0, pf=0.0, pu=0.0,
            lf=(0.02, 0.0), rf=(-0.02, 0.0),
            la=0.0, ra=0.0, lh=(0.04, -0.97, 0.0), rh=(0.02, -0.97, 0.0))


class Pose(dict):
    def __init__(self, base=None, **kw):
        super().__init__(_DEF)
        if base:
            self.update(base)
        self.update(kw)

    def but(self, **kw) -> "Pose":
        out = Pose(self)
        out.update(kw)
        return out


STAND = Pose()


def mixp(a: Pose, b: Pose, w: float) -> Pose:
    w = float(w)
    if w <= 0.0:
        return Pose(a)
    if w >= 1.0:
        return Pose(b)
    out = Pose()
    for k in _DEF:
        x, y = a[k], b[k]
        if isinstance(x, tuple):
            out[k] = tuple(xi + (yi - xi) * w for xi, yi in zip(x, y))
        else:
            out[k] = x + (y - x) * w
    return out


def arm_to(swing: float, elbow: float = 0.2, out: float = 0.0) -> tuple:
    """A hand from angles: the upper arm swung forward by `swing` from hanging, the forearm a
    further `elbow`."""
    e = (0.5 * math.sin(swing), -0.5 * math.cos(swing))
    return (e[0] + 0.5 * math.sin(swing + elbow), e[1] - 0.5 * math.cos(swing + elbow), out)


def _ik2(ax, ay, bx, by, l1, l2, bend: float):
    dx, dy = bx - ax, by - ay
    d = math.hypot(dx, dy)
    reach = (l1 + l2) * 0.9995
    if d > reach:
        bx, by = ax + dx / d * reach, ay + dy / d * reach
        dx, dy, d = bx - ax, by - ay, reach
    if d < 1e-9:
        return (ax + l1, ay), (bx, by)
    x = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    hgt = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / d, dy / d
    return (ax + ux * x - uy * hgt * bend, ay + uy * x + ux * hgt * bend), (bx, by)


def solve(look: Look, P: Pose) -> dict:
    """The joints of the pose: (forward, up) in units of the height, from the ground point."""
    B = build_of(look)
    st = look.stoop
    lean = P["lean"] + 0.24 * st
    bend = P["bend"] + 0.55 * st
    pel = (P["pf"] * B.leg, B.leg + P["pu"] * B.leg)
    J: dict = {"pel": pel}

    def spine(s):
        if abs(bend) < 1e-6:
            f, u = math.sin(lean) * s, math.cos(lean) * s
        else:
            f = (math.cos(lean) - math.cos(lean + bend * s)) / bend
            u = (math.sin(lean + bend * s) - math.sin(lean)) / bend
        return pel[0] + f * B.torso, pel[1] + u * B.torso
    J["waist"], J["chest"], J["neck"] = spine(0.3), spine(0.68), spine(1.0)
    na = lean + bend + 0.3 * P["hp"] + 0.12 * st
    hn = B.neck + B.R * 0.92
    J["head"] = (J["neck"][0] + math.sin(na) * hn, J["neck"][1] + math.cos(na) * hn)
    sh = spine(0.9)
    J["sh"] = sh
    for k in "lr":
        ff, fu = P[k + "f"][0], P[k + "f"][1]
        ax, ay = ff * B.leg, B.ankle + fu * B.leg
        l1 = (B.leg - B.ankle) * 0.5
        (kx, ky), (ax, ay) = _ik2(pel[0], pel[1], ax, ay, l1, l1, 1.0)
        J["knee" + k], J["ank" + k] = (kx, ky), (ax, ay)
        p = P[k + "a"]
        cp, sp = math.cos(p), math.sin(p)
        tf, hb, an = B.foot * 0.7, B.foot * 0.3, B.ankle
        J["toe" + k] = (ax + tf * cp + an * sp, ay + tf * sp - an * cp)
        J["heel" + k] = (ax - hb * cp + an * sp, ay - hb * sp - an * cp)
        hf, hu = P[k + "h"][0], P[k + "h"][1]
        (ex, ey), (wx, wy) = _ik2(sh[0], sh[1], sh[0] + hf * B.arm, sh[1] + hu * B.arm, B.arm * 0.5,
                                  B.arm * 0.5, -1.0)
        J["elb" + k], J["wr" + k] = (ex, ey), (wx, wy)
    return J


def hand_at(look: Look, P: Pose, k: str, f: float, u: float) -> tuple:
    """The hand value that puts wrist k at body point (forward f, up u), in units of the height."""
    B = build_of(look)
    sh = solve(look, P)["sh"]
    return ((f - sh[0]) / B.arm, (u - sh[1]) / B.arm, 0.0)


def figure(c: skia.Canvas, x: float, y: float, h: float, P: Pose, look: Look, col=INK,
           a: float = 1.0, seed: int = 0, face_col=PAPER, held=None) -> dict:
    """Brush the figure standing at (x, y), h tall. held: fn(c, J) drawn with the near hand (a
    stick, a string). Returns its joints in the canvas's units."""
    B = build_of(look)
    J0 = solve(look, P)
    fc = clamp(P["face"], -1.0, 1.0)
    k = max(0.28, abs(fc))
    sgn = 1.0 if fc >= 0 else -1.0
    J = {n: np.array([x + v[0] * h * sgn * k, y - v[1] * h]) for n, v in J0.items()}
    near, far = ("r", "l") if sgn > 0 else ("l", "r")
    b = look.bulk
    tone = look.tone

    body_col = mix(face_col if face_col is not None else PAPER, col, tone)
    far_col = mix(face_col if face_col is not None else PAPER, col, 0.5 * tone)

    def leg(s, cc):
        stroke(c, [J["pel"], J["knee" + s], J["ank" + s]], [0.074 * h * b, 0.06 * h * b, 0.044 * h],
               cc, a=a, seed=seed + 1, soft=0.3, pool=0.0, wobble=0.03)
        heel, toe = J["heel" + s], J["toe" + s]
        stroke(c, [heel + (0, -0.012 * h), toe + (0, -0.008 * h)], [0.04 * h, 0.022 * h], cc, a=a,
               seed=seed + 2, soft=0.3, pool=0.0, curve=False, wobble=0.0)

    def arm(s, cc, hand_col):
        # a sleeve that opens a little at the cuff, and the hand a touch of the face's colour
        e, w = J["elb" + s], J["wr" + s]
        cuff = e + (w - e) * 0.84
        stroke(c, [J["sh"], e, cuff], [0.054 * h * b, 0.044 * h * b, 0.05 * h * b], cc, a=a,
               seed=seed + 3, soft=0.3, pool=0.0, wobble=0.03, lift=0.0, tip=0.0)
        if hand_col is not None:
            c.drawCircle(float(w[0]), float(w[1]), max(1.0, 0.021 * h),
                         skia.Paint(AntiAlias=True, Color=sk(hand_col, a)))

    robed = look.robe > 0.5
    leg(far, far_col)
    if robed:
        leg(near, col)                 # under a robe only the feet show
    skin = None if face_col is None else mix(face_col, OCHRE, 0.2)
    arm(far, far_col, None if skin is None else mix(skin, far_col, 0.35))
    wb = lerp(0.72, 1.0, k) * b
    if look.robe > 0:
        # a robe: one shape from the shoulders to its hem, opening a little with the stride
        hem_y = lerp(float(J["pel"][1]), y - 0.07 * h, look.robe)
        stride = abs(float(J["ankl"][0] - J["ankr"][0])) * 0.5
        cx = float(J["pel"][0])
        hw = 0.105 * h * wb + stride * 0.55
        sh_, ch_ = J["neck"] + (0, 0.03 * h), J["chest"]
        Q = [sh_ + (-0.07 * h * wb, 0), sh_ + (0.07 * h * wb, 0), ch_ + (0.115 * h * wb, 0),
             (cx + hw, hem_y), (cx - hw, hem_y), ch_ + (-0.115 * h * wb, 0)]
        from .core import spline
        c.drawPath(path_of(spline(Q, 40, closed=True), True), skia.Paint(AntiAlias=True,
                Color=sk(body_col, a), MaskFilter=blur(0.4)))
    else:
        # a tunic: the shoulders, a waist, a hem that opens a little below the hips
        down = J["pel"] - J["waist"]
        hem = J["pel"] + down / (float(np.hypot(*down)) or 1.0) * 0.055 * h
        stroke(c, [hem, J["pel"], J["waist"], J["chest"], J["neck"] + (0, 0.02 * h)],
               [0.2 * h * wb, 0.178 * h * wb, 0.156 * h * wb, 0.2 * h * wb, 0.1 * h * wb], body_col,
               a=a, seed=seed, soft=0.35, pool=0.12, wobble=0.04, lift=0.0, tip=0.0)
    if look.cape:
        ch = J["chest"]
        Q = [J["neck"] + (-0.05 * h, 0), J["neck"] + (0.05 * h, 0), ch + (0.2 * h * wb, 0.2 * h),
             ch + (-0.2 * h * wb, 0.2 * h)]
        c.drawPath(path_of(Q, True), skia.Paint(AntiAlias=True, Color=sk(mix(OCHRE, col, 0.55),
                a * 0.96), MaskFilter=blur(0.4)))
        for i in range(7):
            q = (i + 0.5) / 7
            px = lerp(Q[3][0], Q[2][0], q)
            hair(c, [(lerp(Q[0][0], Q[1][0], q), Q[0][1] + 2), (px,
                                                                Q[2][1] + 0.03 * h * rnd(seed,
                                                                    60 + i))], 1.0, col, a * 0.5)
    # the head: a pale face, the hair brushed over its top and back
    hx, hy = float(J["head"][0]), float(J["head"][1])
    r = B.R * h
    if face_col is None:
        c.drawCircle(hx, hy, r, skia.Paint(AntiAlias=True, Color=sk(col, a * 0.95),
                                           MaskFilter=blur(0.3)))
    else:
        prof = clamp((k - 0.45) / 0.35)                       # how much of a profile the turn shows
        # the nose: a small bump on the side he faces
        if prof > 0:
            c.drawCircle(hx + sgn * r * 0.96, hy + r * 0.2, r * 0.19,
                         skia.Paint(AntiAlias=True, Color=sk(skin, a * prof)))
        c.drawCircle(hx, hy, r, skia.Paint(AntiAlias=True, Color=sk(skin, a), MaskFilter=blur(0.3)))
        c.save()
        c.clipPath(skia.Path().addCircle(hx, hy, r * 1.04), skia.ClipOp.kIntersect, True)
        off = sgn * k
        c.drawOval(skia.Rect.MakeLTRB(hx - off * r * 0.62 - r * 1.25, hy - r * 1.9,
                                      hx - off * r * 0.62 + r * 1.05, hy + r * 0.12 + (1 - k) * r),
                   skia.Paint(AntiAlias=True, Color=sk(col, a * 0.95), MaskFilter=blur(0.3)))
        c.restore()
        ring = skia.Paint(AntiAlias=True, Color=sk(col, a * 0.5), StrokeWidth=max(0.6, r * 0.09))
        ring.setStyle(skia.Paint.kStroke_Style)
        c.drawCircle(hx, hy, r, ring)
        # the eye: one touch of the brush, rounder on a child
        if prof > 0:
            grown = clamp((look.heads - 4.2) / 1.6)
            ex, ew = hx + sgn * r * 0.5, r * lerp(0.07, 0.14, grown)
            hair(c, [(ex - sgn * ew, hy + r * 0.03), (ex + sgn * ew, hy + r * 0.01)],
                 max(0.9, r * lerp(0.17, 0.12, grown)), col, a * 0.8 * prof)
    if look.top == "bun":
        c.drawCircle(hx - sgn * k * r * 0.62, hy - r * 0.78, r * 0.38,
                     skia.Paint(AntiAlias=True, Color=sk(col, a * 0.95)))
    elif look.top == "tuft":
        hair(c, [(hx - sgn * r * 0.1, hy - r * 0.9), (hx, hy - r * 1.3),
                 (hx + sgn * r * 0.35, hy - r * 1.42)], max(1.0, r * 0.2), col,
             a * 0.9, curve=True)
    elif look.top == "bob":
        c.drawOval(skia.Rect.MakeLTRB(hx - sgn * k * r * 0.95 - r * 0.42, hy - r * 0.5,
                                      hx - sgn * k * r * 0.95 + r * 0.42, hy + r * 1.25),
                   skia.Paint(AntiAlias=True, Color=sk(col, a * 0.95), MaskFilter=blur(0.3)))
    elif look.top == "hat":
        Q = [(hx - r * 1.9, hy - r * 0.35), (hx - sgn * r * 0.05, hy - r * 1.75),
             (hx + r * 1.9, hy - r * 0.35), (hx, hy - r * 0.12)]
        c.drawPath(path_of(Q, True), skia.Paint(AntiAlias=True, Color=sk(mix(OCHRE, col, 0.7),
                a * 0.96), MaskFilter=blur(0.35)))
    if not robed:
        leg(near, col)
    arm(near, mix(body_col, col, 0.25 if robed else 0.6), None if skin is None else mix(skin, col,
            0.1))
    J["hand"] = J["wr" + near]
    J["hand_far"] = J["wr" + far]
    if held is not None:
        held(c, J)
    J["top"] = np.array([hx, hy - r])
    J["r"] = r
    return J


# ---------------------------------------------------------------------------------------------
# acting
# ---------------------------------------------------------------------------------------------
def bump(t: float, a: float, b: float, c: float, d: float) -> float:
    """0 before a, eased up to 1 by b, held to c, eased down to 0 by d."""
    if t <= a or t >= d:
        return 0.0
    if t < b:
        return smooth((t - a) / (b - a))
    if t <= c:
        return 1.0
    return 1.0 - smooth((t - c) / (d - c))


def alive(P: Pose, t: float, seed: int = 0, amt: float = 1.0) -> Pose:
    """Breath and a slow drift of the weight."""
    br = 0.5 + 0.5 * math.sin(t / 3.6 * TAU + seed * 1.7)
    d = float(vn(t * 0.3 + seed * 7.1, seed)) - 0.5
    lh, rh = P["lh"], P["rh"]
    return P.but(lean=P["lean"] + amt * 0.02 * d, hp=P["hp"] + amt * 0.08 * d,
                 lh=(lh[0] + amt * 0.02 * d, lh[1] + amt * 0.008 * br, 0.0),
                 rh=(rh[0] - amt * 0.02 * d, rh[1] + amt * 0.008 * br, 0.0))


def sit(look: Look, seat: float = 0.45, feet: float = 0.5, lean: float = 0.06,
        base: Pose | None = None) -> Pose:
    """Sitting on something `seat` leg lengths high, the feet `feet` leg lengths ahead, hands on
    the knees."""
    B = build_of(look)
    P = Pose(base or STAND, pu=seat + 0.08 - 1.0, lean=lean, lf=(feet, max(0.0, seat - 0.92)),
             rf=(feet - 0.05, max(0.0, seat - 0.92)))
    J = solve(look, P)
    for k in "lr":
        kn, hp = J["knee" + k], J["pel"]
        P[k + "h"] = hand_at(look, P, k, hp[0] + (kn[0] - hp[0]) * 0.8,
                             hp[1] + (kn[1] - hp[1]) * 0.8 + 0.04)
    return P


def crouch(look: Look, k: float = 1.0, base: Pose | None = None) -> Pose:
    P = Pose(base or STAND)
    P.update(pu=-0.52 * k, lean=0.45 * k, lf=(0.14 * k + 0.02, 0.0), rf=(0.06 * k - 0.02, 0.0),
             lh=(0.04 + 0.5 * k, -0.97 + 0.35 * k, 0.0), rh=(0.02 + 0.5 * k, -0.97 + 0.35 * k, 0.0))
    return P


def wave(t: float, k: float = 1.0, big: bool = False, rate: float = 1.0) -> tuple:
    """A hand held up (k 0 hanging ... 1 raised), swaying if rate > 0; big: the whole arm
    overhead."""
    s = math.sin(t * TAU * rate * 1.3) if rate > 0 else 0.0
    hand = (0.2 + 0.3 * s, 0.92, 0.0) if big else (0.55 + 0.1 * s, 0.6, 0.0)
    rest = (0.02, -0.97, 0.0)
    return tuple(lerp(r, q, k) for r, q in zip(rest, hand))
