"""bc.book.figure: the people of the picture book. A pose rig solved in three dimensions, projected
flat and drawn in pencil and wash.

    J = figure(F, x, ground_y, h, P, BOY, seed=3)       # P: a Pose; BOY: a Look (cast.py)

Body space: f forward, u up, l to the figure's left; the origin is the ground point under the
pelvis. A figure turns by its yaw (0 faces us, +pi/2 is a profile facing screen right, pi shows its
back): every yaw is a valid drawing, so a turn is a rotation and never a swap of pictures. The
camera is orthographic, a little above (ELEV): the near foot stands a little lower on the paper.

Pose units are the character's own (so that one pose fits a child and a grown-up):
  * feet ("lf", "rf"): (forward, up, out) of the ankle in leg lengths from the ground point under
    the hip; the knee bends forward by inverse kinematics;
  * hands ("lh", "rh"): (forward, up, out) of the wrist in arm lengths from the shoulder; the elbow
    bends backward and out, or down and out to the side as "le", "re" go from 0 to 1 (hands
    raised to the face or the head keep their elbows low and out);
  * pelvis ("pf", "pu"): forward and up offsets in leg lengths (pu < 0 crouches, sits).
Angles in radians: "lean" (spine forward), "bend" (spine curl), "roll" (sideways), "twist" (the
upper body turned on the hips: shoulders, arms and head turn by yaw + twist), "hy", "hp", "hr" (the
head turned, nodded down, tilted).

figure() returns the joints in world units (dict of (x, y) arrays): head, neck, chest, pel, hands
l/r, elbows, feet l/r, toes, shoulders, the hat's anchor and the head radius in world units.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache

import numpy as np

from .canvas import Frame
from .core import TAU, clamp, hexc, lerp, mix, shade, smooth, spline
from .pencil import glow, line, loop, shadow, wash

__all__ = ["Look", "Build", "Pose", "mixp", "build_of", "solve", "figure", "ELEV", "arm_to", "HALF_PI", "STAND"]

HALF_PI = math.pi / 2
ELEV = 0.10                        # the camera's height: radians it looks down
_CE, _SE = math.cos(ELEV), math.sin(ELEV)


@dataclass(frozen=True)
class Look:
    """How a character is drawn (cast.py has the film's people)."""
    name: str
    heads: float = 6.4             # proportions: height in head heights
    skin: tuple = hexc("#F6DCC4")
    hair: tuple = hexc("#2E2724")
    style: str = "short"           # hairstyle (head.py)
    top: tuple = hexc("#E8E2D4")   # shirt, jumper, coat
    sleeve: float = 1.0            # 0 short sleeves ... 1 long
    bottom: tuple = hexc("#4B5568")  # trousers, shorts, skirt
    shorts: bool = False
    skirt: bool = False
    hem: float = 0.92              # a skirt's hem: 1 the knee, 2 the ankle
    under: tuple | None = None     # what shows under a skirt or a gown (None: bare legs)
    shoes: tuple = hexc("#4A3F3A")
    socks: tuple | None = None
    stripe: tuple | None = None    # a tracksuit's stripe down the sleeve and the trouser leg
    collar: str = "round"          # round, shirt, hood, open
    glasses: bool = False
    hat: str | None = None         # straw, grad, beanie
    hat_col: tuple = hexc("#E5C46E")
    lanyard: tuple | None = None
    pack: tuple | None = None      # a backpack
    pack_style: str = "bag"        # bag, roll (a bedroll strapped across the back)
    scarf: tuple | None = None
    apron: tuple | None = None
    cowlick: bool = False          # his mark at every age
    blush: float = 0.0
    slim: float = 1.0              # limb thickness factor
    width: float = 1.0             # shoulder width factor
    belly: float = 0.0             # a rounder middle
    stoop: float = 0.0             # grandma's back
    glow: float = 0.0              # the child self's own light
    tint: bool = True              # the figure takes the colour of the light it stands in


@dataclass(frozen=True)
class Build:
    R: float        # head radius (units of h)
    neck: float
    torso: float    # pelvis to the base of the neck
    leg: float      # hip joint height when standing
    hipW: float     # hip joints' half spacing
    shW: float      # shoulder joints' half spacing
    levels: tuple   # torso cross-sections (s along the torso, half width, half depth, forward offset)
    arm: float      # shoulder to wrist
    armw: float     # arm thickness (bare)
    legw: float     # leg thickness at the thigh (bare)
    foot: float     # foot length
    hand: float     # hand radius
    ankle: float    # ankle height


@lru_cache(maxsize=64)
def build_of(look: Look) -> Build:
    n = look.heads
    g = clamp((n - 4.0) / 2.6)                  # 0 a child of eight ... 1 grown up
    R = 0.5 / n * 0.97
    neck = lerp(0.012, 0.028, g)
    leg = lerp(0.4, 0.47, g)
    torso = 1.0 - leg - neck - 2.0 * R
    w = look.width
    sh = lerp(0.094, 0.104, g) * w
    b = look.belly
    # s (0 the hip, 1 the neck), half width, half depth, forward offset of the centre
    levels = (
        (-0.10, lerp(0.096, 0.086, g) * w + 0.01 * b, lerp(0.068, 0.058, g) + 0.012 * b, 0.0),
        (0.06, lerp(0.095, 0.088, g) * w + 0.012 * b, lerp(0.07, 0.06, g) + 0.016 * b, 0.004),
        (0.38, lerp(0.094, 0.082, g) * w + 0.016 * b, lerp(0.07, 0.056, g) + 0.02 * b, 0.008 + 0.012 * b),
        (0.70, lerp(0.097, 0.095, g) * w + 0.006 * b, lerp(0.068, 0.06, g) + 0.008 * b, 0.006),
        (0.90, sh * 1.03, lerp(0.06, 0.052, g), 0.0),
        (1.00, sh * 0.55, lerp(0.045, 0.04, g), -0.004),
    )
    return Build(R=R, neck=neck, torso=torso, leg=leg, hipW=lerp(0.047, 0.05, g) * w, shW=sh,
                 levels=levels, arm=lerp(0.315, 0.335, g), armw=lerp(0.045, 0.04, g) * look.slim,
                 legw=lerp(0.06, 0.056, g) * look.slim, foot=lerp(0.12, 0.135, g), hand=lerp(0.029, 0.025, g),
                 ankle=lerp(0.026, 0.03, g))


# ---------------------------------------------------------------------------------------------
# poses
# ---------------------------------------------------------------------------------------------
_DEF = dict(
    yaw=HALF_PI, lean=0.0, bend=0.0, roll=0.0, twist=0.0, hy=0.0, hp=0.0, hr=0.0, pf=0.0, pu=0.0,
    lf=(0.03, 0.0, 0.02), rf=(-0.03, 0.0, 0.02), la=0.0, ra=0.0,
    lh=(0.05, -0.95, 0.05), rh=(0.03, -0.95, 0.05), le=0.0, re=0.0,
    eye=1.0, blink=0.0, joy=0.0, brow=0.0, mouth=0.25, mopen=0.0, gaze=(0.0, 0.0), blush=0.0,
    sway=0.0, hat=1.0, hpd=0.0, breath=0.0,
)


class Pose(dict):
    """A pose: a flat dict of numbers and tuples; any blend of two poses is a pose."""

    def __init__(self, base=None, **kw):
        super().__init__(_DEF)
        if base:
            self.update(base)
        self.update(kw)

    def but(self, **kw) -> "Pose":
        out = Pose(self)
        out.update(kw)
        return out

    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError as e:
            raise AttributeError(k) from e


STAND = Pose()


def mixp(a: Pose, b: Pose, w: float) -> Pose:
    """The pose between a and b (numbers and tuples linearly)."""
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


def arm_to(swing: float, elbow: float = 0.15, out: float = 0.12) -> tuple:
    """A hand target from angles: the upper arm swung forward by `swing` (radians from hanging), the
    forearm a further `elbow` forward, `out` to the side. In arm lengths from the shoulder."""
    e = (0.5 * math.sin(swing), -0.5 * math.cos(swing))
    hnd = (e[0] + 0.5 * math.sin(swing + elbow), e[1] - 0.5 * math.cos(swing + elbow))
    return (hnd[0], hnd[1], out)


# ---------------------------------------------------------------------------------------------
# solving: 3-D joints in body space (f, u, l), units of h
# ---------------------------------------------------------------------------------------------
def _ik(a, b, l1, l2, pole):
    """Two-bone chain from a to b: the middle joint, bent toward `pole` (3-vectors)."""
    d = b - a
    dist = float(np.linalg.norm(d))
    if dist < 1e-9:
        return a + pole / (np.linalg.norm(pole) + 1e-9) * l1, b
    reach = l1 + l2
    if dist > reach * 0.9995:
        b = a + d / dist * reach * 0.9995
        d = b - a
        dist = reach * 0.9995
    c = d / dist
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    hgt = math.sqrt(max(0.0, l1 * l1 - x * x))
    p = pole - c * float(np.dot(pole, c))
    pn = float(np.linalg.norm(p))
    p = p / pn if pn > 1e-9 else np.array([1.0, 0.0, 0.0])
    return a + c * x + p * hgt, b


def _spine(B: Build, P: Pose, s: float):
    """The point at fraction s along the spine (0 the pelvis, 1 the neck), with its direction."""
    lean, bend, roll = P["lean"], P["bend"], P["roll"]
    # integrate the curling spine: angle(s) = lean + bend * s
    if abs(bend) < 1e-6:
        f = math.sin(lean) * s
        u = math.cos(lean) * s
    else:
        f = (math.cos(lean) - math.cos(lean + bend * s)) / bend
        u = (math.sin(lean + bend * s) - math.sin(lean)) / bend
    ang = lean + bend * s
    return np.array([f * B.torso, u * B.torso, math.sin(roll) * s * B.torso]), ang


def solve(look: Look, P: Pose) -> dict:
    """The joints of the pose in body space (units of h), each with the yaw it is seen at."""
    B = build_of(look)
    stoop = look.stoop
    pel = np.array([P["pf"] * B.leg, B.leg + P["pu"] * B.leg, 0.0])
    lean = P["lean"] + 0.25 * stoop
    PP = Pose(P, lean=lean, bend=P["bend"] + 0.55 * stoop)
    J: dict = {"pel": pel, "spine_pose": PP}
    for name, s in (("waist", 0.38), ("chest", 0.72), ("neck", 1.0)):
        v, ang = _spine(B, PP, s)
        J[name] = pel + v
        J[name + "_ang"] = ang
    # the head sits on the neck, nodded by hp
    hang = J["neck_ang"] + P["hp"] * 0.35 + 0.15 * stoop
    J["head"] = J["neck"] + np.array([math.sin(hang), math.cos(hang), 0.0]) * (B.neck + B.R * 0.96)
    # shoulders and hips
    for side, k in ((1.0, "l"), (-1.0, "r")):
        J["hip" + k] = pel + np.array([0.0, 0.0, side * B.hipW])
        sv, sang = _spine(B, PP, 0.86)
        lift = 0.006 * P["breath"]                     # a breath lifts the shoulders a little
        J["sh" + k] = pel + sv + np.array([-0.006 * math.cos(sang), lift - 0.006 * -math.sin(sang),
                                           side * B.shW * 0.94])
    # legs: ankle targets, the knees bent toward the body's front (up for a figure lying down)
    knee_pole = np.array([math.cos(lean), -math.sin(lean), 0.0])
    for side, k in ((1.0, "l"), (-1.0, "r")):
        ff, fu, fo = P[k + "f"]
        ank = np.array([ff * B.leg, B.ankle + fu * B.leg, side * (B.hipW + fo * B.leg)])
        hipj = J["hip" + k]
        l1 = (B.leg - B.ankle) * 0.5
        knee, ank = _ik(hipj, ank, l1, l1, knee_pole + np.array([0.0, 0.0, side * 0.08]))
        J["knee" + k], J["ank" + k] = knee, ank
        # the foot is rigid: toe and heel turn about the ankle by the pitch (+ toe up)
        p = P[k + "a"]
        cp, sp = math.cos(p), math.sin(p)
        tf, hb, an = B.foot * 0.7, B.foot * 0.3, B.ankle
        J["toe" + k] = ank + np.array([tf * cp + an * sp, tf * sp - an * cp, 0.0])
        J["heel" + k] = ank + np.array([-hb * cp + an * sp, -hb * sp - an * cp, 0.0])
    # arms: wrist targets relative to the shoulders, elbows back and out
    for side, k in ((1.0, "l"), (-1.0, "r")):
        hf, hu, ho = P[k + "h"]
        sh = J["sh" + k]
        tgt = sh + np.array([hf, hu, side * ho]) * B.arm
        l1 = B.arm * 0.52
        l2 = B.arm * 0.48
        e = P[k + "e"]
        pole = np.array([-1.0 + 0.7 * e, -0.25 - 0.75 * e, side * (0.45 + 0.35 * e)])
        elb, wr = _ik(sh, tgt, l1, l2, pole)
        J["elb" + k], J["wr" + k] = elb, wr
    return J


# ---------------------------------------------------------------------------------------------
# projection
# ---------------------------------------------------------------------------------------------
class _View:
    """Body space -> world: yaw about the vertical, the camera ELEV above, scale h at (x, y)."""

    def __init__(self, x: float, y: float, h: float, yaw: float, twist: float = 0.0):
        self.x, self.y, self.h = x, y, h
        self.yaw, self.twist = yaw, twist

    def depth(self, v, yaw=None) -> float:
        th = self.yaw if yaw is None else yaw
        f, u, l = v[0], v[1], v[2]
        D = f * math.cos(th) - l * math.sin(th)
        return D * _CE + u * _SE

    def pt(self, v, yaw=None) -> np.ndarray:
        th = self.yaw if yaw is None else yaw
        f, u, l = v[0], v[1], v[2]
        X = f * math.sin(th) + l * math.cos(th)
        D = f * math.cos(th) - l * math.sin(th)
        Y = -u * _CE + D * _SE
        return np.array([self.x + X * self.h, self.y + Y * self.h])

    def pts(self, V, yaw=None) -> np.ndarray:
        th = self.yaw if yaw is None else yaw
        V = np.asarray(V, dtype=np.float64)
        X = V[:, 0] * math.sin(th) + V[:, 2] * math.cos(th)
        D = V[:, 0] * math.cos(th) - V[:, 2] * math.sin(th)
        Y = -V[:, 1] * _CE + D * _SE
        return np.stack([self.x + X * self.h, self.y + Y * self.h], axis=1)


def _tube(A, wa, wb, n=10):
    """A tube along the world polyline A, width wa at the start to wb at the end, with round ends.
    Returns (outline to fill, the open line to draw: both sides and the far end, not the start, so
    that a sleeve or a trouser leg grows out of the body without a seam)."""
    A = np.asarray(A, dtype=np.float64)
    C = spline(A, n) if len(A) >= 3 else np.stack([np.linspace(A[0, 0], A[-1, 0], n), np.linspace(A[0, 1], A[-1, 1], n)], 1)
    d = np.gradient(C, axis=0)
    ln = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    nrm = np.stack([-d[:, 1] / ln, d[:, 0] / ln], axis=1)
    w = np.linspace(wa, wb, len(C))[:, None] * 0.5
    left, right = C + nrm * w, C - nrm * w
    t1 = d[-1] / ln[-1]
    t0 = -d[0] / ln[0]
    a1 = np.linspace(-HALF_PI, HALF_PI, 7)
    cap1 = C[-1] + w[-1] * (np.outer(np.cos(a1), t1) + np.outer(np.sin(a1), nrm[-1]))
    cap0 = C[0] + w[0] * (np.outer(np.cos(a1), t0) - np.outer(np.sin(a1), nrm[0]))
    return np.vstack([left, cap1[::-1], right[::-1], cap0[::-1]]), np.vstack([left, cap1[::-1], right[::-1]])


def _limb(F, A, wa, wb, col, ink, wpx, a, seed, boil, edge=0.2, n=10):
    """A sleeve, an arm, a trouser leg: a washed tube with its line open at the start."""
    fillp, opn = _tube(A, wa, wb, n)
    wash(F, fillp, col, a, seed, edge=edge, inset=0.45)
    line(F, opn, wpx, ink, 0.92 * a, seed, 1.0, 0.5, boil, 0.22)
    return fillp


def _tint(look: Look, F: Frame, col):
    if not look.tint:
        return col
    t = F.mood.tint
    return (col[0] * t[0], col[1] * t[1], col[2] * t[2])


# ---------------------------------------------------------------------------------------------
# drawing
# ---------------------------------------------------------------------------------------------
PARTS = ("glow", "shadow", "arm_l", "arm_r", "leg_l", "leg_r", "skirt", "pack", "neck", "torso", "head")


def figure(F: Frame, x: float, y: float, h: float, P: Pose, look: Look, seed: int = 0, a: float = 1.0,
           boil: float = 0.8, shadow_a: float = 0.0, props=None, parts=None, skip=()) -> dict:
    """Draw the figure standing at world (x, y) of the current layer, h world units tall.

    props: optional callables fn(J) drawn at their depth: "behind" (before the figure), "hand_l" /
    "hand_r" (just after that arm: a thing held in that hand), "front" (after the figure). J holds
    every joint in world units from the start, so a prop drawn behind already knows the hands.
    parts / skip: draw only these parts, or all but these (PARTS names them): one figure drawn in
    two passes round another (a hug, a ride on the shoulders, a hand on a shoulder)."""
    from .head import draw_head

    B = build_of(look)
    J = solve(look, P)
    th = P["yaw"]
    tw = P["twist"]
    V = _View(x, y, h, th)
    up = th + tw                                   # the upper body's yaw
    zf = max(F.z, 1e-6)
    wpx = clamp(h * zf * 0.0062, 1.05, 2.7) / zf    # the pencil's width (world units; px on screen)
    ink = F.mood.ink
    T = lambda c: _tint(look, F, c)                # noqa: E731
    skin, top, bottom = T(look.skin), T(look.top), T(look.bottom)
    shoe = T(look.shoes)
    sd = seed * 101

    def W(v, upper=False):
        return V.pt(v, up if upper else th)

    want = (lambda n: n in parts) if parts is not None else (lambda n: n not in skip)   # noqa: E731
    out = _joints(V, J, B, h, up)
    if look.glow > 0 and want("glow"):
        c = W(J["chest"], True)
        glow(F, float(c[0]), float(c[1]) - 0.05 * h, h * 0.75, hexc("#FFD58E"), 0.30 * look.glow)
        glow(F, float(c[0]), float(c[1]) - 0.05 * h, h * 0.35, hexc("#FFE6B8"), 0.25 * look.glow)
    if shadow_a > 0 and want("shadow"):
        shadow(F, x, y + 0.006 * h, h * 0.2, h * 0.028, shadow_a)

    def far(col, v3, yw):
        d = V.depth(v3, yw) - V.depth(J["pel"] + np.array([0.0, 0.0, 0.0]), yw)
        k = clamp(-d / 0.06)
        return shade(col, -0.075 * k, 1.0 - 0.1 * k) if k > 0 else col

    def leg(k, side):
        hip, knee, ank = J["hip" + k], J["knee" + k], J["ank" + k]
        skin_, bottom_, shoe_ = (far(c_, hip, th) for c_ in (skin, bottom, shoe))
        pts = V.pts([hip + np.array([0, 0.03, 0]), knee, ank])
        wt = B.legw * h * (1.25 if not look.shorts else 1.0)
        wa = B.legw * h * (1.05 if not look.shorts else 0.85)
        sdk = sd + (1 if k == "l" else 2)
        if look.skirt:
            legc = far(T(look.under), hip, th) if look.under is not None else skin_
            _limb(F, pts, wa * 0.92, wa * 0.84, legc, ink, wpx * 0.9, a, sdk, boil, 0.12, 9)
        elif look.shorts:
            _limb(F, pts, wa, wa * 0.92, skin_, ink, wpx * 0.9, a, sdk, boil, 0.12, 9)
            m = pts[0] + (pts[1] - pts[0]) * 0.7
            _limb(F, [pts[0] - (pts[1] - pts[0]) * 0.1, m], wt * 1.3, wt * 1.22, bottom_, ink, wpx, a, sdk + 7, boil, 0.2, 5)
        else:
            _limb(F, pts, wt * 1.02, wa * 0.9, bottom_, ink, wpx, a, sdk, boil, 0.2, 10)
            if look.stripe is not None:
                st = [pts[0] + (pts[1] - pts[0]) * 0.1, pts[1], pts[2] + (pts[1] - pts[2]) * 0.12]
                line(F, spline(np.asarray(st), 8), wt * 0.16, T(look.stripe), 0.95 * a, sdk + 3, 0.4, 0.8, boil)
        # the shoe: a small rigid foot in 3-D (sole and instep round the heel-toe line), its outline
        # in the picture the hull of the projected points, so it reads from the side and the front alike
        heel3, toe3, ank3 = J["heel" + k], J["toe" + k], J["ank" + k]
        p = P[k + "a"]
        upv = np.array([-math.sin(p), math.cos(p), 0.0])
        lat = np.array([0.0, 0.0, 1.0])
        wf = B.legw * (0.62 if look.shorts else 0.66)
        pts3 = []
        for s_, top_h, wk in ((0.0, 0.9, 0.8), (0.12, 1.55, 0.95), (0.4, 1.7, 1.0), (0.7, 1.05, 1.0), (0.92, 0.7, 0.85),
                              (1.0, 0.45, 0.6)):
            base = heel3 + (toe3 - heel3) * s_
            for sg in (-1.0, 1.0):
                pts3.append(base + lat * sg * wf * wk)
                pts3.append(base + lat * sg * wf * wk * 0.8 + upv * B.ankle * top_h)
        S = _hull(V.pts(pts3))
        S = spline(S, max(18, 3 * len(S)), closed=True)
        wash(F, S, shoe_, a, sdk + 11, edge=0.12, inset=0.3)
        loop(F, S, wpx * 0.95, ink, 0.92 * a, sdk + 11, boil=boil)
        ankp = pts[2]
        mid = V.pt((heel3 + toe3) / 2)
        toe = V.pt(toe3)
        if look.socks is not None and (look.shorts or look.skirt):
            _limb(F, [ankp + (pts[1] - ankp) * 0.22, ankp], wa * 0.98, wa * 0.98, T(look.socks), ink, wpx * 0.8, a,
                  sdk + 13, boil, 0.1, 4)
        out["foot" + k] = mid
        out["toe" + k] = toe
        out["knee" + k] = pts[1]

    def arm(k, side):
        sh, el, wr = J["sh" + k], J["elb" + k], J["wr" + k]
        top_, skin_ = far(top, sh, up), far(skin, sh, up)
        pts = V.pts([sh, el, wr], up)
        sdk = sd + (21 if k == "l" else 22)
        wa = B.armw * h
        sleeve = look.sleeve
        # the tube starts a little inside the shoulder, so the sleeve grows out of the body
        p0 = pts[0] + (pts[0] - pts[1]) * 0.12
        if sleeve >= 0.99:
            _limb(F, [p0, pts[1], pts[2]], wa * 1.38, wa * 1.12, top_, ink, wpx * 0.95, a, sdk, boil, 0.2, 10)
            if look.stripe is not None:
                line(F, spline(np.asarray([pts[0], pts[1], pts[2]]), 8), wa * 0.22, T(look.stripe), 0.95 * a, sdk + 5,
                     0.4, 0.8, boil)
        else:
            _limb(F, [p0, pts[1], pts[2]], wa * 0.95, wa * 0.85, skin_, ink, wpx * 0.85, a, sdk, boil, 0.12, 10)
            m = pts[0] + (pts[1] - pts[0]) * (0.5 + 0.45 * sleeve)
            _limb(F, [p0, m], wa * 1.62, wa * 1.5, top_, ink, wpx * 0.95, a, sdk + 3, boil, 0.2, 5)
        # the hand: a small mitten along the forearm
        d = pts[2] - pts[1]
        dl = float(np.hypot(*d)) + 1e-9
        u = d / dl
        hr = B.hand * h
        c = pts[2] + u * hr * 0.55
        n = np.array([-u[1], u[0]])
        thumb = 1.0 if side * math.sin(up) * (1 if k == "l" else 1) >= 0 else -1.0
        hp = np.array([c - u * hr * 0.75 + n * hr * 0.62, c + u * hr * 0.15 + n * hr * 0.78, c + u * hr * 0.95 + n * hr * 0.25,
                       c + u * hr * 0.8 - n * hr * 0.55, c + u * hr * 0.05 - n * hr * 0.8 * (1 + 0.25 * thumb),
                       c - u * hr * 0.75 - n * hr * 0.6])
        Hd = spline(hp, 22, closed=True)
        wash(F, Hd, skin_, a, sdk + 9, edge=0.1, inset=0.25)
        loop(F, Hd, wpx * 0.85, ink, 0.9 * a, sdk + 9, boil=boil)
        out["hand" + k] = c
        out["elb" + k] = pts[1]
        out["sh" + k] = pts[0]

    def torso():
        sdk = sd + 41
        # cross-sections along the spine, each seen at the yaw of its height (the twist grows up the
        # body); a section's half extent is measured across the spine as it is seen, so a figure that
        # bends over or lies down keeps its body
        PP = J["spine_pose"]
        _v0, ang0 = _spine(B, PP, 0.0)
        left, right = [], []
        tu = np.array([0.0, -1.0])
        for s_, hw, hd, fo in B.levels:
            sv, ang = _spine(B, PP, max(0.0, s_))
            if s_ < 0:
                sv, ang = np.array([math.sin(ang0), math.cos(ang0), 0.0]) * s_ * B.torso, ang0
            fwd = np.array([math.cos(ang), -math.sin(ang), 0.0])
            c3 = J["pel"] + sv + fwd * fo
            yw = th + tw * clamp(s_)
            cp = V.pt(c3, yw)
            tan = V.pt(c3 + np.array([math.sin(ang), math.cos(ang), 0.0]) * 0.05, yw) - cp
            tu = tan / (float(np.hypot(*tan)) + 1e-9)
            n = np.array([-tu[1], tu[0]])
            p1 = V.pt(c3 + np.array([0.0, 0.0, hw]), yw) - cp
            p2 = V.pt(c3 + fwd * hd, yw) - cp
            ext = math.hypot(float(p1 @ n), float(p2 @ n))
            left.append(cp - n * ext)
            right.append(cp + n * ext)
        L = np.asarray(left)
        Rr = np.asarray(right)
        top_c = (L[-1] + Rr[-1]) / 2
        outline = np.vstack([L, [top_c + tu * 0.004 * h], Rr[::-1]])
        S = spline(outline, 40, closed=True)
        wash(F, S, top, a, sdk, inset=0.6)
        loop(F, S, wpx, ink, 0.93 * a, sdk, boil=boil)
        out["torso"] = S

    def skirt():
        # from the waist (the torso's second cross-section) to just above the knees, wide enough to
        # hold both legs wherever they are
        PP = J["spine_pose"]
        _s, hw, hd, _fo = B.levels[1]
        cp = V.pt(J["pel"] + _spine(B, PP, 0.06)[0], th)
        ext = math.hypot(hw * math.cos(th), hd * math.sin(th)) * h * 1.04
        def along(k_, u_):
            hp_, kn_, an_ = V.pt(J["hip" + k_]), V.pt(J["knee" + k_]), V.pt(J["ank" + k_])
            return hp_ + (kn_ - hp_) * u_ if u_ <= 1 else kn_ + (an_ - kn_) * (u_ - 1)
        pl, pr = along("l", look.hem), along("r", look.hem)
        hem = max(pl[1], pr[1])
        xs = (pl[0], pr[0], cp[0] - ext, cp[0] + ext)
        l_, r_ = min(xs) - 0.04 * h, max(xs) + 0.04 * h
        sw = 0.01 * h * P["sway"]
        wl, wr = [cp[0] - ext, cp[1] - 0.01 * h], [cp[0] + ext, cp[1] - 0.01 * h]
        if look.hem > 1.0:
            # a long skirt or a gown hangs as a cone round both legs: the hull of the waist and of
            # each leg at the knee and at the hem, so a swinging knee stays inside it
            kw = B.legw * h * 0.8
            pts = [wl, wr, [(l_ + r_) / 2 - sw, hem + 0.012 * h]]
            for k_ in "lr":
                for q in (V.pt(J["knee" + k_]), along(k_, look.hem)):
                    pts += [[q[0] - kw, q[1]], [q[0] + kw, q[1]]]
            pts += [[l_ - sw, hem], [r_ - sw, hem]]
            S = _hull(np.array(pts, dtype=np.float64))
        else:
            Q = np.array([wl, [l_ - sw, hem], [(l_ + r_) / 2 - sw, hem + 0.012 * h], [r_ - sw, hem], wr])
            S = spline(Q, 30, closed=True)
        wash(F, S, bottom, a, sd + 45, inset=0.5)
        loop(F, S, wpx, ink, 0.92 * a, sd + 45, boil=boil)

    def neck():
        d = J["head"] - J["neck"]
        d = d / (float(np.linalg.norm(d)) + 1e-9)
        n0 = W(J["neck"] - d * 0.01, True)
        n1 = W(J["head"] - d * B.R * 0.6, True)
        _limb(F, [n0, n1], B.R * h * 0.6, B.R * h * 0.6, skin, ink, wpx * 0.8, a, sd + 51, boil, 0.1, 4)

    def head():
        out.update(draw_head(F, look, P, V, J, up, wpx, ink, a, boil, sd))

    # the parts in depth order (far first)
    dl_leg = {k: V.depth(J["hip" + k]) for k in "lr"}
    dl_arm = {k: V.depth((J["sh" + k] + J["wr" + k]) / 2, up) for k in "lr"}
    sides = {"l": 1.0, "r": -1.0}
    behind_arms = sorted((k for k in "lr" if dl_arm[k] < -0.012), key=lambda k: dl_arm[k])
    front_arms = sorted((k for k in "lr" if dl_arm[k] >= -0.012), key=lambda k: dl_arm[k])
    pack_front = look.pack is not None and V.depth(np.array([-0.08, 0.6, 0.0]), up) >= 0
    seq = []
    if props and "behind" in props:
        seq.append(("prop", "behind"))
    seq += [("arm", k) for k in behind_arms]
    seq += [("leg", k) for k in sorted("lr", key=lambda k: dl_leg[k])]
    if look.skirt:
        seq.append(("skirt", None))
    if look.pack is not None and not pack_front:
        seq.append(("pack", None))
    seq += [("neck", None), ("torso", None)]
    if pack_front:
        seq.append(("pack", None))
    seq.append(("head", None))
    seq += [("arm", k) for k in front_arms]
    if props and "front" in props:
        seq.append(("prop", "front"))
    for kind, k in seq:
        if kind != "prop" and not want(kind + ("_" + k if k else "")):
            continue
        if kind == "leg":
            leg(k, sides[k])
        elif kind == "arm":
            arm(k, sides[k])
            if props and "hand_" + k in props:
                props["hand_" + k](out)
        elif kind == "skirt":
            skirt()
        elif kind == "torso":
            torso()
        elif kind == "neck":
            neck()
        elif kind == "head":
            head()
        elif kind == "pack":
            _pack(F, look, J, V, up, h, wpx, ink, a, boil, sd, T)
        elif kind == "prop":
            props[k](out)
    return out


def _joints(V, J, B, h, up) -> dict:
    """Every joint of the solved pose in world units (what figure() returns), before any drawing."""
    out = {"R": B.R * h, "h": h}
    for k in "lr":
        sh, el, wr = V.pts([J["sh" + k], J["elb" + k], J["wr" + k]], up)
        d = wr - el
        u = d / (float(np.hypot(*d)) + 1e-9)
        out["hand" + k] = wr + u * B.hand * h * 0.55
        out["wr" + k], out["elb" + k], out["sh" + k] = wr, el, sh
        out["knee" + k] = V.pt(J["knee" + k])
        out["ank" + k] = V.pt(J["ank" + k])
        out["foot" + k] = V.pt((J["heel" + k] + J["toe" + k]) / 2)
        out["toe" + k] = V.pt(J["toe" + k])
        out["hip" + k] = V.pt(J["hip" + k])
    for k in ("chest", "neck", "head", "waist"):
        out[k] = V.pt(J[k], up)
    out["pel"] = V.pt(J["pel"])
    out["top"] = out["head"] - np.array([0.0, B.R * h])
    return out


def _hull(P) -> np.ndarray:
    """Convex hull of 2-D points (counter-clockwise in y-down space, no repeat)."""
    pts = sorted(map(tuple, np.asarray(P, dtype=np.float64)))
    if len(pts) <= 2:
        return np.asarray(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return np.asarray(lower[:-1] + upper[:-1])


def _pack(F, look, J, V, up, h, wpx, ink, a, boil, sd, T):
    """A school backpack on the back, or a bedroll strapped across the shoulders."""
    B = build_of(look)
    c3 = J["pel"] + (J["chest"] - J["pel"]) * 0.72 + np.array([-B.levels[3][2] - 0.035, 0.0, 0.0])
    c = V.pt(c3, up)
    if look.pack_style == "roll":
        r3 = J["pel"] + (J["chest"] - J["pel"]) * 1.02 + np.array([-B.levels[3][2] - 0.05, 0.0, 0.0])
        c = V.pt(r3, up)
        ext = math.hypot(0.13 * math.cos(up), 0.05 * math.sin(up)) * h + 0.035 * h
        rr = 0.034 * h
        S = spline(np.array([c + (-ext, -rr), c + (ext, -rr), c + (ext + rr * 0.6, 0.0), c + (ext, rr),
                             c + (-ext, rr), c + (-ext - rr * 0.6, 0.0)]), 28, closed=True)
        wash(F, S, T(look.pack), a, sd + 61, inset=0.4)
        loop(F, S, wpx, ink, 0.92 * a, sd + 61, boil=boil)
        for u in (-0.45, 0.45):
            x_ = c[0] + u * ext
            line(F, np.array([[x_, c[1] - rr], [x_ + 0.004 * h, c[1] + rr]]), wpx * 1.2, shade(T(look.pack), -0.3),
                 0.8 * a, sd + 62, 0.3, 0.6, boil)
        return
    ext = math.hypot(0.075 * math.cos(up), 0.04 * math.sin(up)) * h
    hh = B.torso * 0.36 * h
    Q = np.array([c + (-ext, -hh), c + (ext, -hh), c + (ext * 1.05, hh), c + (-ext * 1.05, hh)])
    S = spline(Q, 24, closed=True)
    wash(F, S, T(look.pack), a, sd + 61, inset=0.5)
    loop(F, S, wpx, ink, 0.92 * a, sd + 61, boil=boil)
