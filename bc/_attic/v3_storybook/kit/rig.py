"""bc.kit.rig: the people's bodies in three dimensions, how they walk and run, and how they act.

    P = STAND.but(yaw=HALF_PI, hp=0.1)           # a pose: a flat dict of numbers and tuples
    g = gait(F.t, 300.0, dist, BOY, 380.0)       # a walk from x 300, facing right
    J = solve(BOY, g.pose)                       # the joints in body space (units of h)

Body space: f forward, u up, l to the figure's left; the origin is the ground point under the
pelvis. A figure turns by its yaw (0 faces us, +pi/2 a profile facing screen right, pi its back):
every yaw is a valid drawing, so a turn is a rotation and never a swap of pictures. The camera is
orthographic, a little above (ELEV).

Pose units are the character's own, so one pose fits a child and a grown-up:
  * feet ("lf", "rf"): (forward, up, out) of the ankle in leg lengths from the ground point under
    the hip; the knee bends forward by inverse kinematics;
  * hands ("lh", "rh"): (forward, up, out) of the wrist in arm lengths from the shoulder; the elbow
    bends backward and out, or down and out to the side as "le", "re" go from 0 to 1 (hands raised
    to the face or the head keep their elbows low);
  * pelvis ("pf", "pu"): forward and up offsets in leg lengths (pu < 0 crouches, sits).
Angles in radians: "lean" (spine forward), "bend" (spine curl), "roll" (sideways), "twist" (the
upper body turned on the hips), "hy", "hp", "hr" (the head turned, nodded down, tilted).

The walk and the run (gait): cadence comes from the beat (a walk steps on every beat, a run on
every half beat), phase-locked to the measured grid; the distance comes from the speed. A foot's
stance is planted where the hip has travelled at the moment it lands, and it does not move while
it carries weight: it lands on the heel and rocks onto the sole about the heel, stands flat, then
peels off about the toe. A figure that slows takes shorter steps until both feet stand side by
side, and its arm swing shrinks with the step. Each arm swings forward with the opposite leg
(never the leg on its own side). The hip is as high as the planted legs can reach; it takes the
lowest of that a moment either side and smooths it, so it lowers into each landing instead of
dropping at the heel strike. Everything is a pure function of t.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from .core import TAU, clamp, ease, hexc, lerp, rnd, smooth, vn

__all__ = ["Look", "Build", "Pose", "STAND", "mixp", "build_of", "solve", "View", "ELEV", "HALF_PI",
           "arm_to", "speed_keys", "dist_keys", "const_speed", "gait", "Gait", "BEAT0", "BEAT_S",
           "bump", "blink", "alive", "sit", "sit_ground", "lie_back", "kneel", "crouch", "slump",
           "wave_arm", "hand_at", "foot_at", "body_pt", "seat_y", "turn", "Persp", "persp_walk", "leap",
           "steps", "breathe_hard", "look_at"]

HALF_PI = math.pi / 2
ELEV = 0.10                        # the camera's height: radians it looks down
_CE, _SE = math.cos(ELEV), math.sin(ELEV)
BEAT0, BEAT_S = 0.305, 60.0 / 108.0
HIP_W = 0.07                       # cycles: the window the hip looks ahead and back over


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
class View:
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


# ---------------------------------------------------------------------------------------------
# the walk and the run
# ---------------------------------------------------------------------------------------------
def speed_keys(keys, t0: float | None = None):
    """Distance since t0 (world units) for speed keys [(t, v)], eased between keys, held outside."""
    keys = [(float(a), float(b)) for a, b in keys]
    t0 = keys[0][0] if t0 is None else float(t0)

    def v(t):
        if t <= keys[0][0]:
            return keys[0][1]
        for i in range(1, len(keys)):
            if t < keys[i][0]:
                (ta, va), (tb, vb) = keys[i - 1], keys[i]
                u = (t - ta) / (tb - ta)
                return va + (vb - va) * u * u * (3 - 2 * u)
        return keys[-1][1]

    # the exact integral of each eased segment (smoothstep integrates to u^3 - u^4 / 2)
    def seg_int(i, t):
        (ta, va), (tb, vb) = keys[i - 1], keys[i]
        u = (t - ta) / (tb - ta)
        return (tb - ta) * (va * u + (vb - va) * (u ** 3 - 0.5 * u ** 4))

    cum = [0.0]
    for i in range(1, len(keys)):
        cum.append(cum[-1] + seg_int(i, keys[i][0]))

    def S(t):                       # distance from keys[0][0]
        if t <= keys[0][0]:
            return keys[0][1] * (t - keys[0][0])
        for i in range(1, len(keys)):
            if t < keys[i][0]:
                return cum[i - 1] + seg_int(i, t)
        return cum[-1] + keys[-1][1] * (t - keys[-1][0])

    base = S(t0)

    def dist(t):
        return S(float(t)) - base
    dist.v = v
    return dist


def const_speed(v: float, t0: float):
    def dist(t):
        return v * (float(t) - t0)
    dist.v = lambda t: v
    return dist


def dist_keys(keys):
    """Distance through position keys [(t, d)], smooth (C1) through every key, at rest at both ends."""
    keys = [(float(a), float(b)) for a, b in keys]
    n = len(keys)
    # monotone cubic Hermite with zero slope at the ends
    ts = np.array([k[0] for k in keys])
    ds = np.array([k[1] for k in keys])
    m = np.zeros(n)
    for i in range(1, n - 1):
        s0 = (ds[i] - ds[i - 1]) / (ts[i] - ts[i - 1])
        s1 = (ds[i + 1] - ds[i]) / (ts[i + 1] - ts[i])
        m[i] = 0.0 if s0 * s1 <= 0 else 2.0 / (1.0 / s0 + 1.0 / s1)

    def dist(t):
        t = float(t)
        if t <= ts[0]:
            return float(ds[0])
        if t >= ts[-1]:
            return float(ds[-1])
        i = int(np.searchsorted(ts, t, side="right")) - 1
        h = ts[i + 1] - ts[i]
        u = (t - ts[i]) / h
        h00, h10 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u
        h01, h11 = -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        return float(h00 * ds[i] + h10 * h * m[i] + h01 * ds[i + 1] + h11 * h * m[i + 1])
    dist.v = lambda t: (dist(t + 0.01) - dist(t - 0.01)) / 0.02
    return dist


@dataclass
class Gait:
    x: float                  # world x of the ground point under the hip
    dy: float                 # world y offset (a walk turned toward or away from us)
    d: float                  # distance travelled
    v: float                  # speed now
    pose: Pose
    feet: tuple               # world x of each ankle (left, right)
    planted: tuple            # (left, right) carrying weight
    step: float               # the current step length (world units)
    phase: float              # cycles (two steps)


def gait(t: float, x0: float, dist, look: Look, h: float, *, yaw: float = HALF_PI, run: float = 0.0,
         cadence: float | None = None, phase: float = 0.0, arms: float = 1.0, bounce: float = 1.0, lean: float = 0.0,
         base: Pose | None = None, lift: float = 1.0) -> Gait:
    """The walk (run 0) or run (run 1) at time t. dist(t): distance travelled (world units, from 0
    at the start); yaw: the way the figure faces (+pi/2 right, -pi/2 left); cadence: steps per
    second (default one a beat, two a beat running); phase: beats by which the left foot's landing
    is late; base: the face and anything the gait does not drive."""
    B = build_of(look)
    run = clamp(run)
    cad = cadence if cadence is not None else lerp(1.0, 2.0, run) / BEAT_S
    T = 2.0 / cad                                   # a cycle: two steps
    duty = lerp(0.6, 0.36, run)                     # the share of a cycle a foot carries weight
    land = lerp(0.42, 0.36, run)                    # the share of its stance a foot lands ahead
    legW = B.leg * h                                # world units of a leg
    anc = B.ankle * h
    hb, tf = B.foot * 0.3 * h, B.foot * 0.7 * h     # ankle to heel, ankle to toe (world)
    bone = (B.leg - B.ankle) * h                    # hip to ankle at full stretch
    v = (dist(t + 0.02) - dist(t - 0.02)) / 0.04
    t_ph = BEAT0 + phase * BEAT_S
    p_strike = lerp(0.32, 0.05, run)                # toe up as the heel lands
    p_off = lerp(0.55, 0.75, run)                   # heel up as the toe pushes off
    c_heel = lerp(0.14, 0.02, run)                  # share of the stance on the heel
    c_toe = lerp(0.62, 0.55, run)                   # where the toe takes over

    def plant(off, j):
        return dist(t_ph + (j + off + duty * land) * T)

    def stance_foot(ap, c, rock):
        """Ankle (world forward, up) and pitch during a stance at fraction c of the cycle; ap is
        where the ankle stands while the foot is flat. rock scales the heel and toe roll (0 when the
        figure does not travel)."""
        if c < c_heel * duty:
            # on the heel: the heel is fixed, the foot rocks down flat about it
            w = smooth(c / (c_heel * duty))
            p = p_strike * rock * (1 - w)
            hx = ap - hb
            return hx + hb * math.cos(p) - anc * math.sin(p), hb * math.sin(p) + anc * math.cos(p), p
        if c < c_toe * duty:
            return ap, anc, 0.0
        # on the toe: the toe is fixed, the heel comes up
        w = smooth((c - c_toe * duty) / ((1 - c_toe) * duty))
        p = -p_off * rock * w
        tx = ap + tf
        return tx - tf * math.cos(p) - anc * math.sin(p), anc * math.cos(p) - tf * math.sin(p), p

    def rock_of(step):
        return clamp(step / (legW * 0.45))

    def foot(off, ph):
        """(ankle forward, up, pitch, planted, step, hold) of the foot whose cycle starts off
        cycles late, at phase ph; hold: how far it holds the hip down."""
        p = ph - off
        k = math.floor(p)
        c = p - k
        s_in = abs(plant(off, k) - plant(off, k - 1))       # the step that landed this stance
        s_out = abs(plant(off, k + 1) - plant(off, k))      # the step that leaves it
        if c < duty:
            rock = rock_of(s_in) if c < c_toe * duty else rock_of(s_out)
            ax, au, pitch = stance_foot(plant(off, k), c, rock)
            # the weight is on the other foot by the time this one peels off its toe
            return ax, au, pitch, True, s_in, 1.0 - smooth((c / duty - 0.8) / 0.2)
        u = (c - duty) / (1 - duty)
        a0x, a0u, p0 = stance_foot(plant(off, k), duty * 0.99999, rock_of(s_out))
        a1x, a1u, p1 = stance_foot(plant(off, k + 1), 0.0, rock_of(s_out))
        step = s_out
        e = smooth(u)
        big = rock_of(step)
        ax = lerp(a0x, a1x, e)
        hgt = lerp(0.075, 0.16, run) * legW * big * lift
        au = lerp(a0u, a1u, e) + math.sin(math.pi * u) ** 1.2 * hgt
        # the toe stays pointed down a little longer after push-off, then comes up for the landing
        pitch = lerp(p0, p1, smooth(clamp((u - 0.15) / 0.75)))
        return ax, au, pitch, False, step, 0.0

    def hip_at(tq):
        """The feet at time tq and the highest the hip can be then with the feet that carry
        weight within the legs' reach (a smooth minimum, so a long stride drops the hip instead of
        dragging a foot)."""
        phq = (tq - t_ph) / T
        dq = dist(tq)
        Lq, Rq = foot(0.0, phq), foot(0.5, phq)
        bigq = clamp(max(Lq[4], Rq[4]) / (legW * 0.5))
        # a little low in the walk; the bounce at its highest over the planted foot in a walk and
        # in the air in a run
        c2 = math.cos(4 * math.pi * (phq - duty / 2) + math.pi * run)
        hh = legW * (1.0 + lerp(-0.012, -0.075, run) * bigq + bounce * bigq * lerp(0.009, 0.035, run) * c2
                     + lerp(0.0, -0.01, run))
        for f in (Lq, Rq):
            if f[5] > 0.0:
                dz = f[0] - dq
                lim = f[1] + math.sqrt(max(1e-6, (bone * 0.997) ** 2 - dz * dz))
                k = 0.02 * legW
                hh = lerp(hh, 0.5 * (hh + lim - math.sqrt((hh - lim) ** 2 + k * k)), f[5])
        return hh, Lq, Rq, dq, phq

    # the hip: the lowest it has to be within HIP_W cycles of now, smoothed over as long again, so
    # that it lowers into a landing and rises out of it without a jolt, and never so high that a
    # planted foot is out of reach
    m = 3
    hw = HIP_W * T
    samples = [hip_at(t + hw * j / m) for j in range(-2 * m, 2 * m + 1)]
    hs = [q[0] for q in samples]
    lows = [min(hs[i - m:i + m + 1]) for i in range(m, 3 * m + 1)]
    wts = [1.0 + math.cos(math.pi * j / (m + 1)) for j in range(-m, m + 1)]
    hip_h = sum(wq * lq for wq, lq in zip(wts, lows)) / sum(wts)
    _hh, L, Rf, d, ph = samples[2 * m]
    step = max(L[4], Rf[4])
    big = clamp(step / (legW * 0.5))
    pu = (hip_h - legW) / legW
    # feet in leg lengths from the ground point under the hip
    lf = ((L[0] - d) / legW, (L[1] - anc) / legW, 0.02)
    rf = ((Rf[0] - d) / legW, (Rf[1] - anc) / legW, 0.02)
    # arms: each against its own leg, a little late
    zs = clamp((lf[0] - rf[0]) / 0.9, -1.3, 1.3)
    amp = arms * lerp(0.55, 0.9, run) * clamp(step / (legW * 0.85), 0.0, 1.25)
    sw = -amp * zs
    el = lerp(0.38, 1.45, run)
    lh = arm_to(sw * 0.9 + 0.04, el * (0.75 + 0.25 * clamp(sw + 0.6)), 0.13)
    rh = arm_to(-sw * 0.9 + 0.04, el * (0.75 + 0.25 * clamp(-sw + 0.6)), 0.13)
    speed_lean = clamp(abs(v) / (legW * 3.2))
    tw = 0.1 * zs * big * (1 - 0.4 * run)          # the shoulders turn against the hips
    P = Pose(base or Pose(),
             yaw=yaw, pf=0.0, pu=pu, lf=lf, rf=rf, la=L[2], ra=Rf[2], lh=lh, rh=rh,
             lean=(base or Pose())["lean"] + lean + lerp(0.03, 0.2, run) * speed_lean,
             twist=tw, hy=(base or Pose())["hy"] - tw,
             hp=(base or Pose())["hp"] + 0.03 * big * math.sin(4 * math.pi * ph + 0.4),
             sway=clamp(abs(v) / (legW * 2.5)) * (0.5 + 0.5 * run) + 0.12 * big * math.sin(4 * math.pi * ph - 1.0))
    sx = math.sin(yaw)
    cz = math.cos(yaw)
    return Gait(x=x0 + d * sx, dy=d * cz * math.sin(ELEV), d=d, v=v, pose=P,
                feet=(x0 + L[0] * sx, x0 + Rf[0] * sx), planted=(L[3], Rf[3]), step=step, phase=ph)


# ---------------------------------------------------------------------------------------------
# acting
# ---------------------------------------------------------------------------------------------
def bump(t: float, a: float, b: float, c: float, d: float) -> float:
    """0 before a, eased up to 1 by b, held to c, eased down to 0 by d."""
    if t <= a or t >= d:
        return 0.0
    if t < b:
        return ease((t - a) / (b - a))
    if t <= c:
        return 1.0
    return 1.0 - ease((t - c) / (d - c))


# ---------------------------------------------------------------------------------------------
# the life of a figure standing still
# ---------------------------------------------------------------------------------------------
def blink(t: float, seed: int = 0, period: float = 3.4) -> float:
    """How shut the eyes are (0..1): a blink of 0.15 s at a hashed moment in every period."""
    k = math.floor(t / period)
    out = 0.0
    for j in (k - 1, k, k + 1):
        tb = (j + 0.1 + 0.75 * rnd(seed * 131 + j, 3)) * period
        u = (t - tb) / 0.15
        if 0.0 <= u <= 1.0:
            out = max(out, math.sin(math.pi * u))
    return out


def alive(P: Pose, t: float, seed: int = 0, amt: float = 1.0, blinks: bool = True) -> Pose:
    """Breath (one every 3.6 s or so), a slow drift of the weight and of the head, blinks."""
    br = 0.5 + 0.5 * math.sin(t / 3.6 * TAU + seed * 1.7)
    d = float(vn(t * 0.3 + seed * 7.1, seed)) - 0.5
    e = float(vn(t * 0.45 + seed * 3.3, seed + 1)) - 0.5
    g = float(vn(t * 0.38 + seed * 5.9, seed + 2)) - 0.5
    lh, rh = P["lh"], P["rh"]
    out = P.but(breath=P["breath"] + amt * br,
                lean=P["lean"] + amt * 0.014 * d,
                hy=P["hy"] + amt * 0.16 * e,
                hp=P["hp"] + amt * 0.06 * g,
                hr=P["hr"] + amt * 0.03 * e,
                sway=P["sway"] + amt * 0.25 * d,
                lh=(lh[0] + amt * 0.02 * d, lh[1] + amt * 0.008 * br, lh[2]),
                rh=(rh[0] - amt * 0.02 * d, rh[1] + amt * 0.008 * br, rh[2]))
    if blinks:
        out["blink"] = max(P["blink"], blink(t, seed))
    return out


# ---------------------------------------------------------------------------------------------
# poses
# ---------------------------------------------------------------------------------------------
def sit(look: Look, seat: float = 0.52, feet: float = 0.46, lean: float = 0.08, base: Pose | None = None,
        hands: str = "knees") -> Pose:
    """Sitting on a seat `seat` leg lengths high, the feet `feet` leg lengths ahead on the floor.
    hands: 'knees' rests them on the thighs, 'lap' in the lap, 'seat' on the seat beside the hips."""
    B = build_of(look)
    P = Pose(base or STAND, pu=seat + 0.1 - 1.0, lean=lean, lf=(feet, 0.0, 0.05), rf=(feet - 0.03, 0.0, 0.03),
             la=0.0, ra=0.0)
    if hands:
        J = solve(look, P)
        for k, side in (("l", 1.0), ("r", -1.0)):
            knee = J["knee" + k]
            hip = J["hip" + k]
            if hands == "knees":
                tgt = hip + (knee - hip) * 0.78 + np.array([0.0, B.legw * 0.6, 0.0])
            elif hands == "lap":
                tgt = hip + (knee - hip) * 0.35 + np.array([0.0, B.legw * 0.9, -side * B.hipW * 0.8])
            else:
                tgt = hip + np.array([-0.02, -0.01, side * B.hipW * 1.9])
            P[k + "h"] = hand_at(look, P, k, tgt, J)
    return P


def sit_ground(look: Look, knees: float = 0.55, lean: float = -0.05, base: Pose | None = None,
               hands: str = "behind") -> Pose:
    """Sitting on the ground, knees up by `knees` (0 legs out straight, 1 hugged to the chest);
    hands 'behind' propped on the ground behind the hips, 'knees' round the knees."""
    B = build_of(look)
    seat = 0.13
    ff = lerp(0.9, 0.45, knees)
    P = Pose(base or STAND, pu=seat - 1.0, lean=lean, lf=(ff, 0.0, 0.06), rf=(ff - 0.04, 0.0, 0.04),
             la=lerp(0.9, 0.0, knees), ra=lerp(0.9, 0.0, knees))
    J = solve(look, P)
    for k, side in (("l", 1.0), ("r", -1.0)):
        if hands == "behind":
            tgt = np.array([-0.16, 0.035, side * (B.shW + 0.03)])
        else:
            tgt = J["knee" + k] + np.array([0.02, -0.01, -side * 0.02])
        P[k + "h"] = hand_at(look, P, k, tgt, J)
    return P


def lie_back(look: Look, base: Pose | None = None, reach: float = 0.0) -> Pose:
    """Lying on the back in the grass, the face up, the far hand under the head; the near hand
    rests on the chest (reach 0) or is held up to the sky (reach 1). The root is the ground point
    under the hip; the head is toward the figure's back."""
    B = build_of(look)
    hip_h = 0.075
    P = Pose(base or STAND, pu=hip_h / B.leg - 1.0, lean=-HALF_PI + 0.04, lf=(0.93, 0.0, 0.07),
             rf=(0.5, 0.0, 0.0), la=1.25, ra=0.0, hp=0.0, hpd=-HALF_PI + 0.12, hr=0.5, hat=0.0)
    J = solve(look, P)
    head = J["head"]
    P["lh"] = hand_at(look, P, "l", head + np.array([0.0, -0.02, 0.06]), J)
    chest = J["chest"] + np.array([0.0, 0.05, -0.02])
    sky = J["shr"] + np.array([0.06, 0.3, -0.04])
    P["rh"] = hand_at(look, P, "r", chest + (sky - chest) * reach, J)
    return P


def kneel(look: Look, base: Pose | None = None, lean: float = 0.25, open_arms: float = 0.0) -> Pose:
    """Down on one knee (the right): the left foot planted ahead, the right toe behind."""
    P = Pose(base or STAND, pu=-0.5, lean=lean, lf=(0.34, 0.0, 0.05), rf=(-0.42, 0.0, 0.03), la=0.0, ra=-1.15)
    if open_arms:
        P["lh"] = (lerp(0.05, 0.75, open_arms), lerp(-0.95, -0.15, open_arms), lerp(0.05, 0.2, open_arms))
        P["rh"] = (lerp(0.03, 0.75, open_arms), lerp(-0.95, -0.15, open_arms), lerp(0.05, 0.2, open_arms))
    return P


def crouch(look: Look, k: float = 1.0, base: Pose | None = None) -> Pose:
    """Squatting down (k 0 standing ... 1 low on the heels)."""
    P = Pose(base or STAND)
    P.update(pu=-0.55 * k, lean=0.42 * k, lf=(0.12 * k + 0.03, 0.0, 0.07 * k + 0.02),
             rf=(0.06 * k - 0.03, 0.0, 0.07 * k + 0.02))
    P["lh"] = (0.05 + 0.45 * k, -0.95 + 0.4 * k, 0.05)
    P["rh"] = (0.03 + 0.45 * k, -0.95 + 0.4 * k, 0.05)
    return P


def slump(P: Pose, k: float = 1.0) -> Pose:
    """Shoulders dropped, head down: the weight of a moment."""
    return P.but(lean=P["lean"] + 0.07 * k, bend=P["bend"] + 0.22 * k, hp=P["hp"] + 0.5 * k,
                 lh=(P["lh"][0] + 0.06 * k, P["lh"][1] - 0.03 * k, P["lh"][2] - 0.03 * k),
                 rh=(P["rh"][0] + 0.06 * k, P["rh"][1] - 0.03 * k, P["rh"][2] - 0.03 * k),
                 mouth=lerp(P["mouth"], -0.3, k), brow=P["brow"] + 0.5 * k)


def wave_arm(t: float, k: float = 1.0, big: bool = False, rate: float = 1.0, side_on: bool = False) -> tuple:
    """A hand waving above the shoulder; big: the whole arm swings over the head. side_on: the
    wave of a figure seen from the side (the hand sweeps forward and back, high in front)."""
    s = math.sin(t * TAU * rate * (1.5 if big else 2.2))
    if side_on:
        hand = (0.38 + (0.3 if big else 0.18) * s, 0.78 if big else 0.62, 0.18)
    elif big:
        hand = (0.1, 0.9 - 0.1 * abs(s), 0.5 + 0.35 * s)
    else:
        hand = (0.25, 0.62 + 0.06 * s, 0.38 + 0.22 * s)
    rest = (0.03, -0.95, 0.05)
    return tuple(lerp(r, h, k) for r, h in zip(rest, hand))


# ---------------------------------------------------------------------------------------------
# targets
# ---------------------------------------------------------------------------------------------
def hand_at(look: Look, P: Pose, k: str, tgt, J: dict | None = None) -> tuple:
    """The hand target (in arm lengths from the shoulder) that puts hand k at body point tgt."""
    B = build_of(look)
    J = J if J is not None else solve(look, P)
    sh = J["sh" + k]
    side = 1.0 if k == "l" else -1.0
    v = (np.asarray(tgt, dtype=np.float64) - sh) / B.arm
    return (float(v[0]), float(v[1]), float(v[2]) * side)


def foot_at(look: Look, k: str, tgt) -> tuple:
    """The foot value (lf/rf: forward, up, out in leg lengths) that puts ankle k at body point tgt."""
    B = build_of(look)
    side = 1.0 if k == "l" else -1.0
    f, u, l = (float(v) for v in tgt)
    return (f / B.leg, (u - B.ankle) / B.leg, (side * l - B.hipW) / B.leg)


def body_pt(x: float, y: float, x0: float, y0: float, h: float, yaw: float, depth: float = 0.0) -> np.ndarray:
    """The body point (f, u, l) of a figure standing at world (x0, y0), h tall, facing yaw, that is
    drawn at world (x, y), depth units of h toward the camera: where to put a hand so that it lands
    on something drawn at (x, y)."""
    s_, c_ = math.sin(yaw), math.cos(yaw)
    X, Y, D = (x - x0) / h, (y - y0) / h, depth
    f = X * s_ + D * c_
    l = X * c_ - D * s_
    u = (D * math.sin(ELEV) - Y) / math.cos(ELEV)
    return np.array([f, u, l])


def seat_y(look: Look, P: Pose, y: float, h: float) -> float:
    """World y of the top of the seat a figure at ground y, h tall, sits on in pose P."""
    B = build_of(look)
    J = solve(look, P)
    return y - (J["pel"][1] - B.legw * 0.95) * h


# ---------------------------------------------------------------------------------------------
# turning round on the spot
# ---------------------------------------------------------------------------------------------
def _rot(th: float, a: float, b: float) -> tuple:
    """(f, l) body <-> (X, D) world horizontal (the map is its own inverse)."""
    s, c = math.sin(th), math.cos(th)
    return a * s + b * c, a * c - b * s


def turn(t: float, t0: float, t1: float, yaw0: float, yaw1: float, look: Look, base: Pose | None = None,
         lead: float = 0.35) -> Pose:
    """Turning from yaw0 to yaw1 between t0 and t1 without the feet swivelling on the ground: each
    foot stays where it stands, lifts in its turn and steps to where it stands at the new yaw (the
    foot on the side of the turn first). The head leads and the shoulders follow."""
    P = Pose(base or STAND)
    B = build_of(look)
    u = clamp((t - t0) / max(1e-6, t1 - t0))
    w = smooth(clamp((u - 0.05) / 0.85))
    yaw = lerp(yaw0, yaw1, w)
    head = lerp(yaw0, yaw1, smooth(clamp(u / 0.7))) - yaw
    sh = lerp(yaw0, yaw1, smooth(clamp((u - 0.02) / 0.8))) - yaw
    P.update(yaw=yaw, hy=P["hy"] + head * lead / 0.35, twist=P["twist"] + sh * 0.6)
    order = ("l", "r") if math.sin(yaw1 - yaw0) > 0 else ("r", "l")
    for i, k in enumerate(order):
        side = 1.0 if k == "l" else -1.0
        ff, fu, fo = P[k + "f"]
        f_body, l_body = ff * B.leg, side * (B.hipW + fo * B.leg)
        a0, a1 = _rot(yaw0, f_body, l_body), _rot(yaw1, f_body, l_body)
        s = smooth(clamp((u - (0.0 if i == 0 else 0.42)) / 0.5))
        X, D = lerp(a0[0], a1[0], s), lerp(a0[1], a1[1], s)
        f_now, l_now = _rot(yaw, X, D)
        lift = math.sin(math.pi * s) * 0.07
        P[k + "f"] = (f_now / B.leg, fu + lift, (side * l_now - B.hipW) / B.leg)
        P[k + "a"] = P[k + "a"] - 0.25 * math.sin(math.pi * s)
    P["pu"] = P["pu"] - 0.012 * math.sin(math.pi * u)
    return P


# ---------------------------------------------------------------------------------------------
# a ground seen in perspective (a walk toward or away from us)
# ---------------------------------------------------------------------------------------------
class Persp:
    """A flat ground seen from a camera cam_h up looking level, standing ox to the side: a point x
    to the side at depth z is at screen (cx + (x - ox) f / z, horizon + cam_h f / z), and a unit
    there is f / z px. Moving ox is the camera tracking sideways (near things pass faster)."""

    def __init__(self, horizon: float, cam_h: float, f: float, cx: float = 960.0, ox: float = 0.0):
        self.horizon, self.cam_h, self.f, self.cx = float(horizon), float(cam_h), float(f), float(cx)
        self.ox = float(ox)

    def pt(self, x: float, z: float) -> tuple:
        z = max(z, 1e-3)
        return self.cx + (x - self.ox) * self.f / z, self.horizon + self.cam_h * self.f / z

    def scale(self, z: float) -> float:
        return self.f / max(z, 1e-3)

    def z_of_y(self, y: float) -> float:
        return self.cam_h * self.f / max(1e-3, y - self.horizon)


def persp_walk(t: float, pr: Persp, x_m: float, z0: float, dist, look: Look, H_m: float, away: bool = True,
               **kw):
    """A walk straight away from (or toward) the camera over a perspective ground: dist(t) metres
    from depth z0 at side offset x_m; H_m the figure's height in metres. Returns (x, y, h, pose, z):
    where to draw the figure and how tall, the pose of its gait."""
    from .gait import gait
    g = gait(t, 0.0, lambda u: dist(u) / H_m, look, 1.0, yaw=math.pi if away else 0.0, **kw)
    z = z0 + (g.d * H_m if away else -g.d * H_m)
    x, y = pr.pt(x_m, z)
    return x, y, H_m * pr.scale(z), g.pose, z


def leap(t: float, t0: float, t1: float, look: Look, h: float, run_pose: Pose, height: float = 0.22,
         blend: float = 0.1) -> tuple:
    """A leap over a ditch: take-off at t0, landing at t1. Returns (dy, pose): dy the root's lift
    (world units, negative is up) and the pose, the run's pose blended into a leap for the flight:
    the left leg reaching forward, the right folded back, and the arms against the legs (the right
    arm forward at the shoulder's height, the left thrown back), never over the face."""
    if t < t0 - blend or t > t1 + blend:
        return 0.0, run_pose
    u = clamp((t - t0) / (t1 - t0))
    dy = -height * h * 4.0 * u * (1.0 - u)
    w = smooth(clamp((t - (t0 - blend)) / blend)) * (1.0 - smooth(clamp((t - t1) / blend)))
    B = build_of(look)
    reach = lerp(0.55, 0.35, u)
    P = Pose(run_pose, lf=(reach, 0.32 - 0.22 * u, 0.04), rf=(-0.55 + 0.2 * u, 0.42 - 0.2 * u, 0.04), la=0.25,
             ra=-0.9, lh=(-0.6, -0.25, 0.22), rh=(0.66, -0.02, 0.16), lean=run_pose["lean"] + 0.16, pu=-0.08,
             twist=-0.12, hy=0.1, joy=1.0, mopen=0.7)
    _ = B
    from .figure import mixp
    return dy, mixp(run_pose, P, w)


def steps(t: float, look: Look, base: Pose, keys, h: float) -> tuple:
    """A few steps without travelling far (a pace or two back, a step closer): keys [(foot, t0, t1,
    d)] move that foot ("l" or "r") d world units along the way the figure faces (negative: back)
    between t0 and t1, lifting it on the way, while the other stays planted. The hips stay between
    the feet and each arm swings against the opposite leg. Returns (dx, pose): how far the root has
    moved along the facing (world units) and the pose."""
    B = build_of(look)
    legW = B.leg * h
    P = Pose(base)
    pos, lift = {}, {}
    for k in "lr":
        pos[k] = P[k + "f"][0] * legW
        lift[k] = 0.0
    for k, t0, t1, d in keys:
        u = clamp((t - t0) / max(1e-6, t1 - t0))
        pos[k] += d * smooth(u)
        lift[k] += 0.08 * math.sin(math.pi * u) if 0.0 < u < 1.0 else 0.0
    b0 = (P["lf"][0] + P["rf"][0]) * legW / 2.0
    root = (pos["l"] + pos["r"]) / 2.0 - b0
    rel = {k: (pos[k] - root) / legW for k in "lr"}
    for k in "lr":
        _f0, _u0, o0 = P[k + "f"]
        P[k + "f"] = (rel[k], lift[k], o0)
    c = 0.5 * B.leg / B.arm
    for k, o in (("l", "r"), ("r", "l")):
        hf, hu, ho = P[k + "h"]
        P[k + "h"] = (hf + c * (rel[o] - base[o + "f"][0]), hu, ho)
    P["pu"] = P["pu"] - 0.012 * (lift["l"] + lift["r"]) / 0.08
    return root, P


def breathe_hard(P: Pose, t: float, k: float = 1.0, rate: float = 1.45) -> Pose:
    """Out of breath: the chest heaving, the shoulders rising and falling, the mouth open."""
    b = 0.5 + 0.5 * math.sin(t * TAU * rate)
    return P.but(breath=P["breath"] + 2.5 * k * b, lean=P["lean"] + 0.1 * k + 0.03 * k * b, bend=P["bend"] + 0.08 * k,
                 hp=P["hp"] + 0.12 * k * (1 - b), mopen=max(P["mopen"], 0.45 * k * (0.6 + 0.4 * b)))


def look_at(P: Pose, yaw_target: float, k: float = 1.0, limit: float = 1.3) -> Pose:
    """Turn the head (and a little of the shoulders) toward the yaw yaw_target (0 faces us)."""
    d = (yaw_target - P["yaw"] - P["twist"] + math.pi) % TAU - math.pi
    d = clamp(d, -limit - 0.5, limit + 0.5) * k
    tw = clamp(d * 0.3, -0.45, 0.45)
    return P.but(twist=P["twist"] + tw, hy=P["hy"] + clamp(d - tw, -limit, limit))
