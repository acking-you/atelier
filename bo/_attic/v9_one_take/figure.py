"""The people of the road: small figures in a few touches, as a landscape painter puts them in.

They stand on a real rig (bc/ink/figure.py: a pose is a flat set of numbers, any blend of two
poses is a pose) and walk on it with feet that stay where they stand, a step to the beat
(bc/ink/gait.py). Here they are painted: a touch for the head, one or two for the body, thin
ones for the limbs, far limbs first and darker; a hat, a bag, what they carry. No faces.

    who = Actor(CHILD, x0=3.0, speed=[(0, 0.0), (9.75, 0.0), (10.4, 3.3)], run=[(0, 0), (9.75, 1)])
    who.paint(M, v, env, t)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from bc.ink.figure import (
    STAND,
    Look,
    Pose,
    arm_to,
    build_of,
    crouch,
    hand_at,
    mixp,
    sit,
    solve,
    wave,
)
from bc.ink.gait import gait, speed_keys

from . import brush
from .light import MOODS, lab_of, lit
from .world import ZR, Env, F, Marks, View, cloud_shadow, h01

__all__ = [
    "Kind",
    "Actor",
    "person",
    "dog",
    "CHILD",
    "BOY12",
    "TEEN",
    "YOUTH",
    "MAN",
    "GRANNY",
    "DAD",
    "MUM",
    "FRIEND",
    "GIRL",
    "MATE_A",
    "MATE_B",
    "SUIT",
    "STAND",
    "Pose",
    "mixp",
    "sit",
    "crouch",
    "wave",
    "arm_to",
    "hand_at",
    "keyed",
    "ease",
]


@dataclass(frozen=True)
class Kind:
    """Who someone is: build, height (m), and the colours of the few touches they are."""

    look: Look
    h: float
    top: tuple
    legs: tuple
    hair: tuple = (0.20, 0.15, 0.14)
    skin: tuple = (0.93, 0.74, 0.60)
    shoe: tuple = (0.30, 0.24, 0.26)
    hat: str = ""  # "straw": a straw hat with a red band; "cap"
    pack: tuple | None = None  # a bag on the back
    cadence: float = 1.0  # steps a beat at a walk
    own_light: bool = False  # the child he was carries his summer's light wherever he is


def _look(name, heads, stoop=0.0, bulk=1.0):
    return Look(name, heads=heads, stoop=stoop, bulk=bulk)


CHILD = Kind(
    _look("child", 4.3), 1.22, (0.98, 0.80, 0.26), (0.27, 0.30, 0.42), hat="straw", cadence=1.5
)
BOY12 = Kind(
    _look("boy12", 5.2),
    1.46,
    (0.95, 0.95, 0.93),
    (0.24, 0.28, 0.46),
    pack=(0.34, 0.36, 0.56),
    cadence=1.0,
)
TEEN = Kind(
    _look("teen", 5.9), 1.62, (0.90, 0.92, 0.96), (0.20, 0.26, 0.52), pack=(0.30, 0.30, 0.40)
)
YOUTH = Kind(
    _look("youth", 6.4), 1.74, (0.46, 0.50, 0.30), (0.34, 0.42, 0.58), pack=(0.30, 0.28, 0.30)
)
MAN = Kind(_look("man", 6.6), 1.76, (0.66, 0.76, 0.92), (0.24, 0.24, 0.32))
GRANNY = Kind(
    _look("granny", 5.3, stoop=0.22, bulk=1.1),
    1.48,
    (0.36, 0.42, 0.66),
    (0.26, 0.26, 0.34),
    hair=(0.82, 0.82, 0.84),
    cadence=1.0,
)
DAD = Kind(
    _look("dad", 6.6, bulk=1.1),
    1.74,
    (0.22, 0.26, 0.40),
    (0.26, 0.26, 0.30),
    pack=(0.50, 0.30, 0.24),
)
MUM = Kind(
    _look("mum", 6.3, bulk=0.92),
    1.62,
    (0.72, 0.26, 0.30),
    (0.24, 0.24, 0.32),
    hair=(0.16, 0.12, 0.12),
)
FRIEND = Kind(
    _look("friend", 5.9, bulk=1.1),
    1.60,
    (0.90, 0.92, 0.96),
    (0.20, 0.26, 0.52),
    hair=(0.12, 0.10, 0.10),
)
GIRL = Kind(
    _look("girl", 6.2, bulk=0.88),
    1.62,
    (0.94, 0.90, 0.82),
    (0.44, 0.52, 0.76),
    hair=(0.14, 0.11, 0.12),
)
MATE_A = Kind(
    _look("mate_a", 6.7),
    1.82,
    (0.78, 0.36, 0.20),
    (0.26, 0.24, 0.26),
    hair=(0.26, 0.18, 0.14),
    pack=(0.36, 0.24, 0.18),
)
MATE_B = Kind(_look("mate_b", 6.2), 1.66, (0.34, 0.30, 0.46), (0.66, 0.54, 0.38))
SUIT = Kind(
    _look("suit", 6.5), 1.72, (0.20, 0.22, 0.32), (0.18, 0.19, 0.28), hair=(0.12, 0.11, 0.13)
)


def ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def keyed(keys, t: float) -> float:
    """A number keyed in time [(t, value), ...], eased between keys, held outside them."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (ta, a), (tb, b) in zip(keys, keys[1:]):
        if t < tb:
            return a + (b - a) * ease((t - ta) / (tb - ta))
    return keys[-1][1]


def person(
    M: Marks,
    v: View,
    env: Env,
    X: float,
    Z: float,
    kind: Kind,
    pose: Pose,
    key: int = 0,
    alpha: float = 1.0,
    hold=None,
    hat: bool = True,
    state: int = 0,
    h: float | None = None,
    up: float = 0.0,
) -> dict:
    """Paint someone whose feet are at world (X, Z), in the pose. hold: fn(M, joints, px) drawn
    with the near hand (a kite's line, an umbrella, a suitcase, a hat). Gives back the joints in
    base px, for whatever is tied to them."""
    h = h or kind.h
    k = F / Z  # px a metre here
    J0 = solve(kind.look, pose)
    fc = min(1.0, max(-1.0, pose["face"]))
    sg = 1.0 if fc >= 0 else -1.0
    w = max(0.3, abs(fc))
    J = {
        n: np.array([float(v.bx(X + q[0] * h * sg * w, Z)), float(v.by(q[1] * h + up, Z))])
        for n, q in J0.items()
    }
    near, far = ("r", "l") if sg > 0 else ("l", "r")
    m = MOODS["morning"] if kind.own_light else env.mood
    sun = 1.0 if kind.own_light else float(cloud_shadow(env, X, Z))
    cols = lab_of(
        kind.top,
        kind.legs,
        kind.hair,
        kind.skin,
        kind.shoe,
        kind.pack or kind.top,
        (0.92, 0.76, 0.42),
        (0.80, 0.20, 0.16),
    )
    rgb = lit(cols, m, np.full(len(cols), 0.55 + 0.45 * sun), np.full(len(cols), Z))
    dim = lit(cols, m, np.full(len(cols), 0.25 * sun), np.full(len(cols), Z)) * 0.93
    TOP, LEGS, HAIR, SKIN, SHOE, PACK, STRAW, BAND = range(8)
    seg: list[tuple] = []  # (a, b, width px, colour, kind of mark)
    px = h * k
    B = build_of(kind.look)
    bulk = kind.look.bulk

    def limb(a, b, wd, col, br=brush.TACHE):
        seg.append(
            (J[a] if isinstance(a, str) else a, J[b] if isinstance(b, str) else b, wd * px, col, br)
        )

    def leg(s, c):
        limb("pel", "knee" + s, 0.092 * bulk, c[LEGS])
        limb("knee" + s, "ank" + s, 0.070 * bulk, c[LEGS])
        mid = (J["heel" + s] + J["toe" + s]) / 2
        seg.append(
            (
                mid + (J["heel" + s] - mid) * 0.55,
                mid + (J["toe" + s] - mid) * 0.55,
                0.046 * px,
                c[SHOE],
                brush.TACHE,
            )
        )

    def arm(s, c):
        limb("sh", "elb" + s, 0.064 * bulk, c[TOP])
        limb("elb" + s, "wr" + s, 0.052 * bulk, c[TOP])
        seg.append(
            (
                J["wr" + s] + (-0.01 * px, 0),
                J["wr" + s] + (0.01 * px, 0.004 * px),
                0.044 * px,
                c[SKIN],
                brush.TACHE,
            )
        )

    # where he stands: a cool flat touch on the ground
    foot = (J["ankl"] + J["ankr"]) / 2
    base_y = float(v.by(up, Z))
    lean = -0.9 if float(env.mood["sun"][0]) > 0.5 else 0.9
    if not kind.own_light and float(env.mood["night"]) < 0.9:
        sh = np.clip(env.mood["shade"] * np.array([0.42, 0.40, 0.62]), 0, 1)
        M.add(
            [foot[0] + lean * 0.16 * px],
            [base_y + 0.012 * px],
            0.0,
            0.62 * px,
            0.085 * px,
            sh,
            0.5 * alpha * (0.4 + 0.6 * sun),
            brush.SOFT,
            [key * 131 + 1],
        )
    leg(far, dim)
    arm(far, dim)
    if kind.pack and abs(fc) > 0.5:  # the bag rides on the back
        back = J["chest"] - np.array([sg * 0.085 * px, 0.0])
        seg.append(
            (back + (0, -0.075 * px), back + (0, 0.085 * px), 0.105 * px, rgb[PACK], brush.TACHE)
        )
    seg.append(
        (
            J["pel"] + (0, -0.035 * px),
            J["pel"] + (0, 0.035 * px),
            0.150 * bulk * px,
            rgb[LEGS],
            brush.TACHE,
        )
    )
    limb("pel", "chest", 0.168 * bulk * (0.8 + 0.2 * w), rgb[TOP])
    limb("waist", "neck", 0.150 * bulk * (0.8 + 0.2 * w), rgb[TOP])
    # the light on the shoulder and back: one paler touch
    seg.append(
        (
            J["chest"] + (-sg * 0.045 * px, 0.02 * px),
            J["neck"] + (-sg * 0.035 * px, 0.03 * px),
            0.05 * px,
            np.clip(rgb[TOP] * 1.12 + 0.03, 0, 1),
            brush.DRY,
        )
    )
    leg(near, rgb)
    if hold is not None:
        hold(M, J, px)
    arm(near, rgb)
    R = B.R * px
    hd = J["head"]
    seg.append(
        (hd + (-0.1 * R, 0.12 * R), hd + (0.1 * R, 0.12 * R), 1.75 * R, rgb[SKIN], brush.TACHE)
    )
    seg.append(
        (
            hd + (-sg * 0.55 * R, -0.42 * R),
            hd + (sg * 0.05 * R, -0.66 * R),
            1.3 * R,
            rgb[HAIR],
            brush.TACHE,
        )
    )
    if kind.hat == "straw" and hat:
        seg.append(
            (hd + (-1.5 * R, -0.52 * R), hd + (1.5 * R, -0.6 * R), 0.6 * R, rgb[STRAW], brush.TACHE)
        )
        seg.append(
            (
                hd + (-0.55 * R, -1.02 * R),
                hd + (0.55 * R, -1.05 * R),
                1.0 * R,
                rgb[STRAW],
                brush.TACHE,
            )
        )
        seg.append(
            (
                hd + (-0.62 * R, -0.76 * R),
                hd + (0.62 * R, -0.79 * R),
                0.24 * R,
                rgb[BAND],
                brush.TACHE,
            )
        )
    a = np.array([s[0] for s in seg])
    b = np.array([s[1] for s in seg])
    d = b - a
    ln = np.hypot(d[:, 0], d[:, 1])
    wd = np.array([s[2] for s in seg])
    ids = key * 131 + 10 + np.arange(len(seg))
    al = alpha * env.shown(v.sx((a[:, 0] + b[:, 0]) / 2), 30.0, h01(ids, 5))
    if state:
        al = al * (env.side(v.sx(np.full(len(seg), float(foot[0]))), 0.5) == (state == 2))
    if kind.own_light:  # his own summer afternoon, round him like a breath
        c = (J["chest"] + J["pel"]) / 2
        g = np.array([1.0, 0.86, 0.50]) * (0.5 + 0.5 * float(env.mood["night"]))
        M.add(
            [c[0]] * 3,
            [c[1]] * 3,
            0.0,
            [2.6 * px, 1.7 * px, 1.1 * px],
            [2.4 * px, 1.6 * px, 1.0 * px],
            g,
            np.array([0.10, 0.12, 0.14]) * alpha * (0.5 + 0.7 * float(env.mood["night"])),
            brush.SOFT,
            [key * 131 + 2, key * 131 + 3, key * 131 + 4],
            mode=__import__("skia").BlendMode.kPlus,
        )
    M.add(
        (a[:, 0] + b[:, 0]) / 2,
        (a[:, 1] + b[:, 1]) / 2,
        np.arctan2(d[:, 1], d[:, 0]),
        ln * 1.12 + wd * 0.6,
        wd,
        np.array([s[3] for s in seg]),
        al,
        np.array([s[4] for s in seg]),
        ids,
    )
    return J


@dataclass
class Actor:
    """Someone with a road to walk: where they start, how fast they go when (m/s, signed: to
    the right +), when they run. Feet land on the beat."""

    kind: Kind
    x0: float
    speed: list  # [(t, m/s), ...]
    z: float = ZR
    run: list = field(default_factory=lambda: [(0.0, 0.0)])
    phase: float = 0.0  # beats by which this one's steps are late
    key: int = 1
    cadence: float | None = None
    arms: float = 1.0

    def __post_init__(self):
        self.dist = speed_keys(self.speed, self.speed[0][0])

    def pin(self, t: float, x: float) -> "Actor":
        """Start so as to be at x at time t."""
        self.x0 = x - self.dist(t)
        return self

    def x(self, t: float) -> float:
        return self.x0 + self.dist(t)

    def v(self, t: float) -> float:
        return (self.dist(t + 0.02) - self.dist(t - 0.02)) / 0.04

    def walk(self, t: float, base: Pose | None = None, hold: str = "", face: float | None = None):
        """The gait at t: (world x, pose). Standing still, he breathes."""
        vv = self.v(t)
        run = keyed(self.run, t)
        cad = (self.cadence or self.kind.cadence) * (
            1.0 + (2.0 / (self.cadence or self.kind.cadence) - 1.0) * run
        )
        sgn = -1 if vv < -1e-3 else 1
        if face is None:
            face = float(sgn)
        dist = (lambda q: -self.dist(q)) if sgn < 0 else self.dist
        g = gait(
            t,
            0.0,
            dist,
            self.kind.look,
            self.kind.h,
            face=1,
            cadence=cad,
            run=run,
            phase=self.phase,
            arms=self.arms,
            hold=hold,
            base=base,
        )
        pose = g.pose
        br = 0.006 * math.sin(t * 1.7 + self.key)
        pose = pose.but(face=face, lean=pose["lean"] + br * (abs(vv) < 0.1))
        return self.x(t), pose

    def paint(
        self,
        M: Marks,
        v: View,
        env: Env,
        t: float,
        base: Pose | None = None,
        hold=None,
        grip: str = "",
        face: float | None = None,
        **kw,
    ) -> dict:
        x, pose = self.walk(t, base, grip, face)
        return person(M, v, env, x, kw.pop("z", self.z), self.kind, pose, self.key, hold=hold, **kw)


def dog(
    M: Marks,
    v: View,
    env: Env,
    X: float,
    Z: float,
    dist,
    t: float,
    key: int = 77,
    sit_k: float = 0.0,
    face: float = 1.0,
    alpha: float = 1.0,
    col=(0.90, 0.66, 0.34),
) -> None:
    """The yellow dog: a body, a head, a tail that wags, four legs whose feet stay where they
    are put (a trot: the diagonal pairs together, two beats of four feet to the walker's one)."""
    k = F / Z
    L = 0.52  # its length, m
    T = 0.5555556 / 2
    vv = (dist(t + 0.02) - dist(t - 0.02)) / 0.04
    moving = min(1.0, abs(vv) / 0.4)
    rgb = lit(
        lab_of(col, (0.98, 0.90, 0.72), (0.62, 0.42, 0.22)),
        env.mood,
        np.full(3, 0.5 + 0.5 * float(cloud_shadow(env, X, Z))),
        np.full(3, Z),
    )
    hip_y = 0.34 * (1 - 0.42 * sit_k)
    sh_y = 0.36
    bob = 0.012 * math.sin(t / T * math.pi) * moving
    seg = []

    def pt(x, y):
        return np.array([float(v.bx(X + face * x, Z)), float(v.by(y, Z))])

    for i, (x_at, top, ph) in enumerate(
        ((-L / 2, hip_y, 0.0), (L / 2, sh_y, 0.5), (-L / 2, hip_y, 0.5), (L / 2, sh_y, 0.0))
    ):
        # a foot stands while its leg passes over it, then swings to where the leg will pass next
        u = ((t / (2 * T)) + ph) % 1.0
        k0 = math.floor(t / (2 * T) + ph)
        t_land = (k0 - ph) * 2 * T
        stride = (dist(t_land + 2 * T) - dist(t_land)) if moving > 0 else 0.0
        if u < 0.55:
            fx = (dist(t_land + 0.55 * T) - dist(t)) * 1.0
            fy = 0.0
        else:
            w_ = (u - 0.55) / 0.45
            e = w_ * w_ * (3 - 2 * w_)
            fx = (dist(t_land + 0.55 * T) - dist(t)) * (1 - e) + (
                dist(t_land + 2 * T + 0.55 * T) - dist(t)
            ) * e
            fy = 0.07 * math.sin(math.pi * w_) * moving
        if sit_k > 0 and x_at < 0:
            fx, fy = fx * (1 - sit_k) + 0.12 * sit_k, fy
        knee = pt(x_at + fx * 0.5 + (0.03 if x_at > 0 else -0.04), (top + fy) / 2 + bob)
        seg.append((pt(x_at, top + bob), knee, 0.045, rgb[2] if i < 2 else rgb[0]))
        seg.append((knee, pt(x_at + fx, fy), 0.034, rgb[2] if i < 2 else rgb[0]))
        _ = stride
    seg.append((pt(-L / 2, hip_y + bob), pt(L / 2, sh_y + bob + 0.02), 0.17, rgb[0]))
    wag = math.sin(t * 9.0) * 0.5 * (0.4 + 0.6 * moving)
    seg.append(
        (
            pt(-L / 2 - 0.02, hip_y + 0.05 + bob),
            pt(-L / 2 - 0.12 - 0.05 * wag, hip_y + 0.22 + bob),
            0.05,
            rgb[0],
        )
    )
    hx, hy = L / 2 + 0.13, sh_y + 0.14 + bob + 0.05 * sit_k
    seg.append((pt(L / 2, sh_y + 0.04 + bob), pt(hx, hy), 0.11, rgb[0]))
    seg.append((pt(hx - 0.02, hy + 0.01), pt(hx + 0.12, hy - 0.03), 0.10, rgb[1]))
    seg.append((pt(hx - 0.05, hy + 0.07), pt(hx - 0.03, hy + 0.13), 0.04, rgb[2]))
    a = np.array([s[0] for s in seg])
    b = np.array([s[1] for s in seg])
    d = b - a
    wd = np.array([s[2] for s in seg]) * k
    ids = key * 131 + np.arange(len(seg))
    M.add(
        [float(pt(0, 0)[0])],
        [float(pt(0, 0)[1]) + 2],
        0.0,
        0.8 * k,
        0.06 * k,
        np.clip(env.mood["shade"] * np.array([0.42, 0.40, 0.62]), 0, 1),
        0.4 * alpha,
        brush.SOFT,
        [key * 131 + 60],
    )
    M.add(
        (a[:, 0] + b[:, 0]) / 2,
        (a[:, 1] + b[:, 1]) / 2,
        np.arctan2(d[:, 1], d[:, 0]),
        np.hypot(d[:, 0], d[:, 1]) * 1.15 + wd * 0.5,
        wd,
        np.array([s[3] for s in seg]),
        alpha,
        brush.TACHE,
        ids,
    )
