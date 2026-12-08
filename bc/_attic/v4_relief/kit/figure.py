"""bc.kit.figure: the people. Round storybook figures with big heads, modelled as reliefs (balls and
tapering tubes) and lit by the place's light like everything else.

    P = STAND.but(yaw=HALF_PI)                   # a pose: a flat dict of numbers and tuples
    J = figure(F, x, ground_y, h, P, BOY)        # painted into the current layer; returns joints

Body space: f forward, u up, l to the figure's LEFT; the origin is the ground point under the
pelvis; units are the figure's height h. A figure turns by its yaw (0 faces us, +pi/2 a profile
facing screen right, -pi/2 facing left, pi its back): every yaw is a valid drawing, so a turn is a
rotation, never a swap of pictures. The camera looks from a little above (ELEV).

Pose values are in the character's own measures, so one pose fits a child and a grown-up:
  * feet "lf", "rf": (forward, up) of the ANKLE in leg lengths from the ground point under the
    pelvis; "la", "ra" the foot's pitch (+ toe up); the knee bends forward;
  * hands "lh", "rh": (forward, up, out) of the WRIST in arm lengths from the shoulder; the elbow
    bends back and down;
  * pelvis "pf", "pu": forward and up offsets in leg lengths (pu < 0 crouches or sits);
  * angles in radians: "lean" (the spine forward), "bend" (its curl), "hy" (the head turned
    relative to the body, + toward its left), "hp" (nodded down), "tw" (shoulders against hips).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np
import skia

from .core import TAU, clamp, hexc, lerp, mix, rnd, shade, sk, smooth, vn
from .light import Light
from .relief import Relief

__all__ = ["Look", "Build", "Pose", "STAND", "mixp", "build_of", "solve", "figure", "ELEV", "HALF_PI",
           "arm_to", "hand_at", "alive", "blink", "sit", "crouch", "wave", "look_toward", "bump"]

HALF_PI = math.pi / 2
ELEV = 0.10
Z0 = 80.0                      # relief depth of the figure's middle


@dataclass(frozen=True)
class Look:
    """How a character is built and dressed (bc/kit/cast.py has the film's people)."""
    name: str
    heads: float = 4.9             # height in head heights (3.5 a child of eight, 5 a grown-up)
    skin: tuple = hexc("#F4D3B4")
    hair: tuple = hexc("#2C2422")
    style: str = "short"           # boy, short, buzz, bun, bob, curly, parted
    top: tuple = hexc("#E8E2D4")
    sleeve: float = 1.0            # 0 short sleeves ... 1 long
    bottom: tuple = hexc("#4B5568")
    shorts: bool = False
    skirt: bool = False
    shoes: tuple = hexc("#5A4038")
    socks: tuple | None = None
    stripe: tuple | None = None    # a tracksuit's stripe down arm and leg
    open_top: tuple | None = None  # a jacket worn open: the colour of the shirt that shows
    hood: bool = False
    glasses: bool = False
    hat: str | None = None         # "straw"
    hat_col: tuple = hexc("#E9C56A")
    band: tuple = hexc("#C8553D")
    pack: tuple | None = None
    pack_style: str = "bag"        # bag, roll (a bedroll across the back)
    scarf: tuple | None = None
    apron: tuple | None = None
    lanyard: tuple | None = None
    cowlick: bool = False
    blush: float = 0.4
    belly: float = 0.0
    stoop: float = 0.0             # an old back
    bulk: float = 1.0              # overall chunkiness


@dataclass(frozen=True)
class Build:
    R: float       # head radius (units of h)
    neck: float
    torso: float   # pelvis to the base of the neck
    leg: float     # hip height standing
    hipW: float    # hip joints' half spacing
    shW: float     # shoulder joints' half spacing
    tw: float      # torso half width (side to side)
    td: float      # torso half depth (front to back)
    arm: float     # shoulder to wrist
    ru: float      # upper arm radius
    rf: float      # forearm radius
    rh: float      # hand radius
    rt: float      # thigh radius
    rk: float      # knee radius
    ra: float      # ankle radius
    foot: float    # foot length
    ankle: float   # ankle height


@lru_cache(maxsize=128)
def build_of(look: Look) -> Build:
    n = look.heads
    g = clamp((n - 3.5) / 1.5)
    b = look.bulk
    R = 0.5 / n * 0.98
    neck = lerp(0.010, 0.022, g)
    leg = lerp(0.31, 0.44, g)
    torso = 1.0 - leg - neck - 1.94 * R
    tw = lerp(0.135, 0.116, g) * b
    ru = lerp(0.05, 0.041, g) * b
    return Build(R=R, neck=neck, torso=torso, leg=leg, hipW=lerp(0.062, 0.056, g) * b,
                 shW=tw + ru * 0.25, tw=tw,
                 td=lerp(0.112, 0.086, g) * b + 0.03 * look.belly, arm=lerp(0.30, 0.335, g),
                 ru=ru, rf=lerp(0.044, 0.036, g) * b, rh=lerp(0.043, 0.035, g),
                 rt=lerp(0.07, 0.06, g) * b, rk=lerp(0.058, 0.048, g) * b, ra=lerp(0.048, 0.04, g) * b,
                 foot=lerp(0.175, 0.16, g), ankle=lerp(0.05, 0.042, g))


# ---------------------------------------------------------------------------------------------
# poses
# ---------------------------------------------------------------------------------------------
_DEF = dict(
    yaw=HALF_PI, lean=0.0, bend=0.0, tw=0.0, hy=0.0, hp=0.0, pf=0.0, pu=0.0,
    lf=(0.02, 0.0), rf=(-0.02, 0.0), la=0.0, ra=0.0,
    lh=(0.04, -0.97, 0.06), rh=(0.02, -0.97, 0.06),
    eye=1.0, blink=0.0, mouth=0.0, brow=0.0, breath=0.0, hat=1.0,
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
    """The pose between a and b."""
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


def arm_to(swing: float, elbow: float = 0.2, out: float = 0.06) -> tuple:
    """A hand target from angles: the upper arm swung forward by `swing` (radians from hanging),
    the forearm a further `elbow` forward. In arm lengths from the shoulder."""
    e = (0.5 * math.sin(swing), -0.5 * math.cos(swing))
    return (e[0] + 0.5 * math.sin(swing + elbow), e[1] - 0.5 * math.cos(swing + elbow), out)


# ---------------------------------------------------------------------------------------------
# solving
# ---------------------------------------------------------------------------------------------
def _ik2(ax, ay, bx, by, l1, l2, bend: float):
    """Two-bone chain in a plane from a to b: the middle joint, on the side `bend` (+1: to the
    left of a->b in an x-right, y-up plane). The end is pulled in if out of reach."""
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
    """The joints of the pose in body space: each a tuple (f, u, l) in units of h."""
    B = build_of(look)
    st = look.stoop
    lean = P["lean"] + 0.22 * st
    bend = P["bend"] + 0.5 * st
    pel = (P["pf"] * B.leg, B.leg + P["pu"] * B.leg)
    J: dict = {"pel": (pel[0], pel[1], 0.0)}

    def spine(s):
        a = lean + bend * s
        if abs(bend) < 1e-6:
            f, u = math.sin(lean) * s, math.cos(lean) * s
        else:
            f = (math.cos(lean) - math.cos(lean + bend * s)) / bend
            u = (math.sin(lean + bend * s) - math.sin(lean)) / bend
        return pel[0] + f * B.torso, pel[1] + u * B.torso, a
    for name, s in (("waist", 0.3), ("chest", 0.68), ("neck", 1.0)):
        f, u, a = spine(s)
        J[name] = (f, u, 0.0)
        J[name + "_a"] = a
    na = J["neck_a"] + 0.3 * P["hp"] + 0.12 * st
    hn = B.neck + B.R * 0.9
    J["head"] = (J["neck"][0] + math.sin(na) * hn, J["neck"][1] + math.cos(na) * hn, 0.0)
    sf, su, sa = spine(0.9)
    lift = 0.006 * P["breath"]
    for side, k in ((1.0, "l"), (-1.0, "r")):
        tw = P["tw"] * side * 0.5          # shoulders turned against the hips
        J["hip" + k] = (pel[0], pel[1], side * B.hipW)
        sh = (sf - tw * B.shW, su + lift, side * B.shW)
        J["sh" + k] = sh
        # legs: the ankle target; the knee bends forward
        ff, fu = P[k + "f"]
        ax, ay = ff * B.leg, B.ankle + fu * B.leg
        l1 = (B.leg - B.ankle) * 0.5
        (kx, ky), (ax, ay) = _ik2(pel[0], pel[1], ax, ay, l1, l1, 1.0)
        J["knee" + k] = (kx, ky, side * B.hipW)
        J["ank" + k] = (ax, ay, side * B.hipW)
        p = P[k + "a"]
        cp, sp = math.cos(p), math.sin(p)
        tf, hb, an = B.foot * 0.7, B.foot * 0.3, B.ankle
        J["toe" + k] = (ax + tf * cp + an * sp, ay + tf * sp - an * cp, side * B.hipW)
        J["heel" + k] = (ax - hb * cp + an * sp, ay - hb * sp - an * cp, side * B.hipW)
        # arms: the wrist target from the shoulder; the elbow bends back
        hf, hu, ho = P[k + "h"]
        wx, wy = sh[0] + hf * B.arm, sh[1] + hu * B.arm
        (ex, ey), (wx, wy) = _ik2(sh[0], sh[1], wx, wy, B.arm * 0.5, B.arm * 0.5, -1.0)
        J["elb" + k] = (ex, ey, side * (B.shW + ho * B.arm * 0.6))
        J["wr" + k] = (wx, wy, side * (B.shW + ho * B.arm))
    return J


def hand_at(look: Look, P: Pose, k: str, f: float, u: float, out: float | None = None) -> tuple:
    """The hand value that puts wrist k at body point (f, u) (units of h)."""
    B = build_of(look)
    J = solve(look, P)
    sh = J["sh" + k]
    return ((f - sh[0]) / B.arm, (u - sh[1]) / B.arm, P[k + "h"][2] if out is None else out)


# ---------------------------------------------------------------------------------------------
# painting
# ---------------------------------------------------------------------------------------------
def _dim(col, k: float):
    """A colour on the far side of the body: in its own shadow."""
    return shade(col, -0.07 * k, 1.0 - 0.1 * k) if k > 0 else col


_HAIRLINE = {"boy": (0.30, 0.72), "short": (0.26, 0.74), "buzz": (0.22, 0.80), "bun": (0.28, 0.74),
             "bob": (0.30, 0.72), "curly": (0.30, 0.72), "parted": (0.26, 0.74)}


def _head(R: Relief, look: Look, P: Pose, cx: float, cy: float, r: float, th: float, z: float, seed: int) -> None:
    """The head at relief point (cx, cy), radius r, its face turned th (0 toward us, pi/2 a
    profile to the right)."""
    s_, c_ = math.sin(th), math.cos(th)
    vis = smooth(clamp((c_ + 0.45) / 0.5))                      # how much of the face shows
    skin, hair = look.skin, look.hair
    c = R.c

    def ear(side):
        a = th + side * HALF_PI
        if math.cos(a) > -0.15:
            R.ball(cx + 0.92 * r * math.sin(a), cy + 0.16 * r, 0.15 * r, 0.2 * r, shade(skin, -0.03))
    with R.part(z):
        R.ball(cx, cy, r, col=skin)
        if vis > 0.2:
            R.ball(cx + 0.96 * r * s_, cy + 0.3 * r, 0.115 * r * (0.5 + 0.5 * abs(s_)), 0.1 * r, skin)   # the nose
        # ears that lie behind the hair's edge
        for side in (-1.0, 1.0):
            ear(side)
    # the face
    if vis > 0.02:
        def on_face(az, v, rad=0.82):
            a = th + az
            return cx + rad * r * math.sin(a), cy + v * r, math.cos(a)
        ey = 0.14
        for side in (-1.0, 1.0):
            x, y, d = on_face(side * 0.40, ey)
            if d > 0.1:
                sx = max(0.38, d) ** 0.7
                bl = look.blush * 0.42 * clamp(d * 2.0)
                bx, by, bd = on_face(side * 0.62, 0.46, 0.74)
                if bl > 0.01 and bd > 0.05:
                    pb = skia.Paint(AntiAlias=True, Color=sk(hexc("#F0957F"), bl))
                    pb.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.06 * r, False))
                    c.drawOval(skia.Rect.MakeLTRB(bx - 0.17 * r * sx, by - 0.11 * r, bx + 0.17 * r * sx, by + 0.11 * r), pb)
                op = clamp(P["eye"] * (1.0 - P["blink"]), 0.1, 1.2)
                ew, eh = 0.075 * r * sx, 0.115 * r * op
                c.drawOval(skia.Rect.MakeLTRB(x - ew, y - eh, x + ew, y + eh),
                           skia.Paint(AntiAlias=True, Color=sk(hexc("#231A1A"))))
                if op > 0.5 and r > 26:
                    c.drawCircle(x - 0.02 * r, y - 0.05 * r, 0.026 * r, skia.Paint(AntiAlias=True, Color=sk((1, 1, 1), 0.85)))
                # the brow
                pbrow = skia.Paint(AntiAlias=True, Color=sk(shade(hair, 0.08), 0.85), StrokeWidth=0.05 * r)
                pbrow.setStyle(skia.Paint.kStroke_Style)
                pbrow.setStrokeCap(skia.Paint.kRound_Cap)
                lift = P["brow"] * 0.05 * r
                c.drawLine(x - 0.13 * r * sx, y - 0.25 * r - lift * side * s_, x + 0.13 * r * sx, y - 0.27 * r + lift, pbrow)
                if look.glasses:
                    pg = skia.Paint(AntiAlias=True, Color=sk(hexc("#4A4244"), 0.8), StrokeWidth=0.035 * r)
                    pg.setStyle(skia.Paint.kStroke_Style)
                    c.drawOval(skia.Rect.MakeLTRB(x - 0.17 * r * sx, y - 0.18 * r, x + 0.17 * r * sx, y + 0.18 * r), pg)
        if look.glasses and abs(s_) > 0.5:
            x, y, d = on_face(-0.40 * (1 if s_ > 0 else -1), ey)
            pg = skia.Paint(AntiAlias=True, Color=sk(hexc("#3A3436"), 0.9), StrokeWidth=0.04 * r)
            pg.setStyle(skia.Paint.kStroke_Style)
            c.drawLine(x - 0.2 * r * (1 if s_ > 0 else -1), y, cx - 0.1 * r * (1 if s_ > 0 else -1), y - 0.02 * r, pg)
        m = P["mouth"]
        mx, my, md = on_face(0.0, 0.6, 0.78)
        if md > -0.05:
            mw = (0.07 + 0.1 * abs(c_)) * r
            pm = skia.Paint(AntiAlias=True, Color=sk(hexc("#A0584E"), 0.75), StrokeWidth=0.045 * r)
            pm.setStyle(skia.Paint.kStroke_Style)
            pm.setStrokeCap(skia.Paint.kRound_Cap)
            pa = skia.Path()
            pa.moveTo(mx - mw, my)
            pa.quadTo(mx, my + m * 0.09 * r, mx + mw, my)
            c.drawPath(pa, pm)
    # the hair: the head's cap, cut away where the face is
    hy_, hry = _HAIRLINE.get(look.style, (0.28, 0.74))
    cap = skia.Path()
    if look.style == "bob":
        cap.addOval(skia.Rect.MakeLTRB(cx - 1.12 * r - 0.1 * r * s_, cy - 1.08 * r, cx + 1.12 * r - 0.1 * r * s_, cy + 1.2 * r))
    else:
        cap.addCircle(cx, cy - 0.02 * r, 1.07 * r)
    k = 0.25 + 0.75 * vis
    fx = (0.38 + 0.5 * max(c_, 0.0)) * k
    face = skia.Path()
    fcx = cx + 0.58 * r * s_
    face.addOval(skia.Rect.MakeLTRB(fcx - fx * r, cy + (hy_ - hry * k) * r, fcx + fx * r, cy + (hy_ + hry * k * 1.6) * r))
    neckcut = skia.Path()
    if look.style != "bob":
        neckcut.addRect(skia.Rect.MakeLTRB(cx - 2 * r, cy + 0.62 * r, cx + 2 * r, cy + 2 * r))
    hairp = skia.Op(cap, face, skia.PathOp.kDifference_PathOp)
    hairp = skia.Op(hairp, neckcut, skia.PathOp.kDifference_PathOp)
    thick = 0.1 * r if look.style != "buzz" else 0.03 * r
    R.slab(hairp, hair, bevel=thick, lift=0.02 * r, add=True)
    if look.style not in ("buzz",):
        # locks of hair: soft ridges fanning from the crown
        for i in range(9):
            a = math.pi * (1.08 + 0.84 * (i + rnd(seed, 60 + i) * 0.6) / 9.0)
            x0, y0 = cx - 0.1 * r * s_, cy - 0.55 * r
            x1, y1 = cx + math.cos(a) * 0.98 * r - 0.25 * r * s_, cy + math.sin(a) * 0.95 * r + 0.25 * r
            R.line([(x0, y0), ((x0 + x1) / 2 - 0.1 * r * s_, (y0 + y1) / 2 - 0.12 * r), (x1, y1)], 0.14 * r,
                   dz=-0.03 * r, blur=0.04 * r)
    if look.style == "bun":
        with R.part(z + 0.3 * r):
            R.ball(cx - 0.86 * r * s_, cy - 0.5 * r, 0.36 * r, col=hair)
    if look.style == "curly":
        for i in range(12):
            a = math.pi * (1.0 + i / 11.0)
            R.dab(cx + math.cos(a) * 0.82 * r - 0.15 * r * s_, cy + math.sin(a) * 0.8 * r, 0.3 * r, 0.26 * r, 0.0, 0.1 * r)
    if look.cowlick:
        with R.part(z + 0.2 * r):
            bx0 = cx - 0.12 * r * s_
            R.limb([(bx0, cy - 0.96 * r), (bx0 + 0.06 * r, cy - 1.22 * r), (bx0 + 0.2 * r * (s_ if abs(s_) > 0.3 else 1.0), cy - 1.3 * r)],
                   [0.085 * r, 0.065 * r, 0.04 * r], hair)
    # the ear on our side, over the hair
    with R.part(z + 0.4 * r):
        for side in (-1.0, 1.0):
            a = th + side * HALF_PI
            if math.cos(a) > 0.35:
                R.ball(cx + 0.9 * r * math.sin(a), cy + 0.16 * r, 0.14 * r, 0.19 * r, shade(skin, -0.02), rz=0.08 * r)
    if look.hat == "straw" and P["hat"] > 0.5:
        hc, band = look.hat_col, look.band
        with R.part(z + 0.6 * r):
            R.ball(cx - 0.04 * r * s_, cy - 0.74 * r, 1.72 * r, 0.26 * r, hc, rz=0.2 * r)
        with R.part(z + 0.9 * r):
            R.ball(cx - 0.04 * r * s_, cy - 1.02 * r, 0.86 * r, 0.52 * r, shade(hc, 0.02), rz=0.7 * r)
        pb = skia.Paint(AntiAlias=True, Color=sk(band), StrokeWidth=0.13 * r)
        pb.setStyle(skia.Paint.kStroke_Style)
        pa = skia.Path()
        pa.moveTo(cx - 0.86 * r, cy - 0.86 * r)
        pa.quadTo(cx, cy - 0.7 * r, cx + 0.8 * r, cy - 0.86 * r)
        R.c.drawPath(pa, pb)
        for i in range(26):
            a = TAU * rnd(seed, 300 + i)
            rr = rnd(seed, 330 + i)
            R.dab(cx + math.cos(a) * 1.5 * r * rr, cy - 0.74 * r + math.sin(a) * 0.2 * r * rr, 0.22 * r, 0.03 * r, 0.0, 0.012 * r)


def figure(F, x: float, y: float, h: float, P: Pose, look: Look, light: Light | None = None, a: float = 1.0,
           shadow: float = 0.45, props=None, seed: int = 0, pad: float = 0.0, fog: float = 0.0,
           glow=None) -> dict:
    """Paint the figure standing at world (x, y) of the current layer, h world units tall.

    props: {"behind" | "hand_l" | "hand_r" | "front": fn(R, J)} painters that draw into the
    figure's relief (so a thing held is lit with the hand that holds it); J gives the joints in
    the relief's units (the origin is the ground point). pad: extra room round the figure in
    units of h for big props. glow: a colour for a soft light of his own round him.
    Returns the joints in WORLD units of the layer."""
    L = light or F.light
    B = build_of(look)
    J3 = solve(look, P)
    yaw = P["yaw"]
    sy, cy_ = math.sin(yaw), math.cos(yaw)

    def pr(v):
        f, u, l = v
        d = f * cy_ - l * sy
        return np.array([(f * sy + l * cy_) * h, (-u + d * ELEV) * h]), d * h
    J = {k: pr(v)[0] for k, v in J3.items() if isinstance(v, tuple)}
    D = {k: pr(v)[1] for k, v in J3.items() if isinstance(v, tuple)}
    m = (0.85 + pad) * h
    R = Relief(2 * m, (1.55 + pad) * h + 0.2 * h, F.dev, m, (1.5 + pad) * h)
    skin, top, bottom, shoe = look.skin, look.top, look.bottom, look.shoes
    wd = math.hypot(B.td * sy, B.tw * cy_) * h          # torso half width as seen
    wk = math.hypot(B.td * cy_, B.tw * sy) / max(1e-6, math.hypot(B.td * sy, B.tw * cy_))

    def leg(k):
        far = clamp(-D["hip" + k] / (B.hipW * h + 1e-6)) if abs(sy) > 0.3 else 0.0
        z = Z0 + D["hip" + k]
        hip, knee, ank = J["hip" + k], J["knee" + k], J["ank" + k]
        bcol, scol, shc = _dim(bottom, far), _dim(skin, far), _dim(shoe, far)
        with R.part(z):
            if look.skirt:
                R.limb([hip, knee, ank], [B.rt * h * 0.8, B.rk * h * 0.82, B.ra * h * 0.9], scol)
            elif look.shorts:
                R.limb([hip, knee, ank], [B.rt * h * 0.84, B.rk * h * 0.86, B.ra * h * 0.92], scol)
                mid = hip + (knee - hip) * 0.66
                R.limb([hip, mid], [B.rt * h * 1.14, B.rt * h * 1.2], bcol)
            else:
                R.limb([hip, knee, ank], [B.rt * h, B.rk * h, B.ra * h * 1.08], bcol)
            if look.socks is not None and (look.shorts or look.skirt):
                R.limb([ank + (knee - ank) * 0.3, ank], [B.ra * h * 1.02, B.ra * h * 1.04], _dim(look.socks, far))
            heel, toe = J["heel" + k], J["toe" + k]
            up = np.array([0.0, -B.ankle * h])
            R.limb([heel + up * 0.92, (heel + toe) / 2 + up * 1.0, toe + up * 0.78],
                   [B.ankle * h * 1.0, B.ankle * h * 1.04, B.ankle * h * 0.82], shc)
        if look.stripe is not None and not (look.shorts or look.skirt) and abs(sy) > 0.4:
            ps = skia.Paint(AntiAlias=True, Color=sk(_dim(look.stripe, far), 0.9), StrokeWidth=B.rk * h * 0.32)
            ps.setStyle(skia.Paint.kStroke_Style)
            pa = skia.Path()
            pa.moveTo(*(hip + (knee - hip) * 0.12))
            pa.lineTo(*knee)
            pa.lineTo(*(ank + (knee - ank) * 0.1))
            R.c.drawPath(pa, ps)

    def arm(k):
        far = clamp(-D["sh" + k] / (B.shW * h + 1e-6)) if abs(sy) > 0.3 else 0.0
        z = Z0 + (D["sh" + k] + D["wr" + k]) * 0.5 + (wd if D["sh" + k] >= 0 else -wd) * 0.5
        sh_, el, wr = J["sh" + k], J["elb" + k], J["wr" + k]
        tcol, scol = _dim(top, far), _dim(skin, far)
        with R.part(z):
            if look.sleeve >= 0.9:
                R.limb([sh_, el, wr], [B.ru * h * 1.12, B.rf * h * 1.1, B.rf * h * 0.98], tcol)
            else:
                R.limb([sh_, el, wr], [B.ru * h * 0.9, B.rf * h * 0.9, B.rf * h * 0.82], scol)
                mid = sh_ + (el - sh_) * (0.5 + 0.4 * look.sleeve)
                R.limb([sh_, mid], [B.ru * h * 1.2, B.ru * h * 1.12], tcol)
            d = wr - el
            u = d / (float(np.hypot(*d)) + 1e-9)
            hd = wr + u * B.rh * h * 0.7
            R.ball(float(hd[0]), float(hd[1]), B.rh * h, col=scol)
        if look.stripe is not None and look.sleeve >= 0.9 and abs(sy) > 0.4:
            ps = skia.Paint(AntiAlias=True, Color=sk(_dim(look.stripe, far), 0.9), StrokeWidth=B.rf * h * 0.36)
            ps.setStyle(skia.Paint.kStroke_Style)
            pa = skia.Path()
            pa.moveTo(*sh_)
            pa.lineTo(*el)
            pa.lineTo(*(wr + (el - wr) * 0.12))
            R.c.drawPath(pa, ps)
        J["hand" + k] = hd
        if props and ("hand_" + k) in props:
            props["hand_" + k](R, J)

    def torso():
        pel, waist, chest, neck = J["pel"], J["waist"], J["chest"], J["neck"]
        with R.part(Z0):
            # the hips in the trousers' colour, then the top over them down to its hem
            R.limb([pel + (pel - waist) * 0.3, pel], [wd * 0.96, wd * 1.0], bottom, k=wk)
            R.limb([pel + (waist - pel) * 0.25, waist, chest, chest + (neck - chest) * 0.7],
                   [wd * 1.04, wd * (1.02 + 0.5 * look.belly), wd * 1.0, wd * 0.8], top, k=wk)
            R.limb([neck + (J["head"] - neck) * 0.05, neck + (J["head"] - neck) * 0.45], [B.R * h * 0.3, B.R * h * 0.3],
                   shade(skin, -0.04))
        fr = np.array([sy, 0.0]) * wd                        # toward the figure's front, in the picture
        if look.open_top is not None and cy_ > -0.5:
            pa = [chest + (neck - chest) * 0.7 + fr * 0.2, chest + fr * 0.95, pel + (waist - pel) * 0.3 + fr * 1.0,
                  pel + (waist - pel) * 0.3 + fr * 0.25 - fr * 0.6 * abs(cy_), chest + (neck - chest) * 0.7 - fr * 0.5 * abs(cy_)]
            R.c.drawPath(_poly(pa), skia.Paint(AntiAlias=True, Color=sk(look.open_top)))
        if look.apron is not None and cy_ > -0.6:
            w2 = wd * (0.55 + 0.4 * abs(cy_))
            c0 = chest + fr * (1.0 - 0.6 * abs(cy_)) * 0.45
            c1 = pel + (pel - waist) * 0.9 + fr * (1.0 - 0.6 * abs(cy_)) * 0.5
            n = np.array([1.0, 0.0])
            R.slab(_poly([c0 - n * w2 * 0.7, c0 + n * w2 * 0.7, c1 + n * w2, c1 - n * w2]), look.apron, bevel=0.012 * h,
                   lift=0.004 * h, add=True)
        if look.lanyard is not None and cy_ > -0.3:
            pl = skia.Paint(AntiAlias=True, Color=sk(look.lanyard, 0.95), StrokeWidth=0.012 * h)
            pl.setStyle(skia.Paint.kStroke_Style)
            n0 = neck + fr * 0.3
            bd = waist + (chest - waist) * 0.3 + fr * 0.75
            R.c.drawLine(float(n0[0]), float(n0[1]), float(bd[0]), float(bd[1]), pl)
            R.c.drawRect(skia.Rect.MakeXYWH(float(bd[0]) - 0.014 * h, float(bd[1]), 0.028 * h, 0.04 * h),
                         skia.Paint(AntiAlias=True, Color=sk((0.95, 0.95, 0.92))))
        if look.hood:
            with R.part(Z0 + 2.0):
                hb = neck - fr * 0.75 + np.array([0.0, 0.02 * h])
                R.ball(float(hb[0]), float(hb[1]), wd * 0.62, wd * 0.5, shade(top, -0.03))
        if look.scarf is not None:
            with R.part(Z0 + wd * 0.9):
                R.limb([neck - fr * 0.55 + (0, 0.012 * h), neck + fr * 0.6 + (0, 0.02 * h)], [0.028 * h, 0.03 * h], look.scarf)

    def pack():
        if look.pack is None:
            return
        chest = J["chest"]
        back = np.array([-sy, 0.0]) * wd
        with R.part(Z0 - 1.0 if abs(sy) > 0.3 else Z0 - 20.0 * (1 if cy_ > 0 else -1)):
            if look.pack_style == "roll":
                c0 = chest + back * 1.45 + np.array([0.0, -0.03 * h])
                R.ball(float(c0[0]), float(c0[1]), 0.07 * h * (0.6 + 0.4 * abs(sy)) + 0.05 * h * abs(cy_), 0.115 * h, look.pack)
                R.c.drawLine(float(c0[0]) - 0.07 * h, float(c0[1]) - 0.04 * h, float(c0[0]) + 0.07 * h, float(c0[1]) - 0.04 * h,
                             skia.Paint(AntiAlias=True, Color=sk(shade(look.pack, -0.12)), StrokeWidth=0.012 * h))
            else:
                c0 = chest + back * 1.5 + np.array([0.0, 0.03 * h])
                R.box(float(c0[0]) - 0.065 * h, float(c0[1]) - 0.1 * h, float(c0[0]) + 0.065 * h, float(c0[1]) + 0.1 * h,
                      look.pack, bevel=0.04 * h, rad=0.04 * h)

    def head():
        hc = J["head"]
        _head(R, look, P, float(hc[0]), float(hc[1]), B.R * h, yaw + P["hy"], Z0 + wd * 0.4 + D["head"], seed)

    dl = {k: D["hip" + k] for k in "lr"}
    da = {k: (D["sh" + k] + D["wr" + k]) * 0.5 for k in "lr"}
    seq = []
    if props and "behind" in props:
        seq.append((-1e9, lambda: props["behind"](R, J)))
    for k in "lr":
        seq.append((dl[k] - 0.5, lambda k=k: leg(k)))
        seq.append((da[k] + (0.5 if da[k] >= 0 else -0.5) * wd, lambda k=k: arm(k)))
    back_first = cy_ > 0.0 or abs(sy) > 0.3
    seq.append((-wd * 0.9 if back_first else wd * 0.2, pack))
    seq.append((0.0, torso))
    seq.append((0.1, head))
    if props and "front" in props:
        seq.append((1e9, lambda: props["front"](R, J)))
    for _d, fn in sorted(seq, key=lambda q: q[0]):
        fn()
    # the shadow on the ground under the feet, then the lit figure
    if shadow > 0:
        c = F.c
        col = sk(shade(L.haze, -0.55, 0.7), shadow * a)
        off = -L.dir[0] * 0.1 * h
        for k in "lr":
            fx_ = float((J["heel" + k][0] + J["toe" + k][0]) / 2)
            lift = clamp(1.0 - (-(J["heel" + k][1] + J["toe" + k][1]) / 2) / (0.06 * h))
            pt = skia.Paint(AntiAlias=True, Color=col, Alphaf=shadow * a * (0.35 + 0.65 * lift))
            pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.012 * h + 0.5, False))
            c.drawOval(skia.Rect.MakeLTRB(x + fx_ + off * 0.3 - 0.085 * h, y - 0.012 * h, x + fx_ + off * 0.3 + 0.085 * h, y + 0.02 * h), pt)
        pt = skia.Paint(AntiAlias=True, Color=col, Alphaf=shadow * a * 0.5)
        pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.03 * h + 0.5, False))
        px = x + float(J["pel"][0])
        c.drawOval(skia.Rect.MakeLTRB(px + off - 0.2 * h, y - 0.016 * h, px + off + 0.2 * h, y + 0.03 * h), pt)
    if glow is not None:
        from .paint import glow as _glow
        ch = J["chest"]
        _glow(F.c, x + float(ch[0]), y + float(ch[1]) - 0.1 * h, h * 0.95, glow, 0.32 * a)
        _glow(F.c, x + float(ch[0]), y + float(ch[1]) - 0.1 * h, h * 0.45, glow, 0.25 * a)
    F.lit(R, x, y, L, a, fog=fog)
    out = {k: v + np.array([x, y]) for k, v in J.items()}
    out["R"] = B.R * h
    out["h"] = h
    out["top"] = out["head"] - np.array([0.0, B.R * h])
    return out


def _poly(P) -> skia.Path:
    pa = skia.Path()
    pa.addPoly([skia.Point(float(p[0]), float(p[1])) for p in P], True)
    return pa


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


def alive(P: Pose, t: float, seed: int = 0, amt: float = 1.0) -> Pose:
    """Breath (one every 3.6 s or so), a slow drift of the weight and of the head, blinks."""
    br = 0.5 + 0.5 * math.sin(t / 3.6 * TAU + seed * 1.7)
    d = float(vn(t * 0.3 + seed * 7.1, seed)) - 0.5
    e = float(vn(t * 0.45 + seed * 3.3, seed + 1)) - 0.5
    g = float(vn(t * 0.38 + seed * 5.9, seed + 2)) - 0.5
    lh, rh = P["lh"], P["rh"]
    return P.but(breath=P["breath"] + amt * br, lean=P["lean"] + amt * 0.012 * d, hy=P["hy"] + amt * 0.12 * e,
                 hp=P["hp"] + amt * 0.05 * g, lh=(lh[0] + amt * 0.015 * d, lh[1] + amt * 0.006 * br, lh[2]),
                 rh=(rh[0] - amt * 0.015 * d, rh[1] + amt * 0.006 * br, rh[2]), blink=max(P["blink"], blink(t, seed)))


def sit(look: Look, seat: float = 0.5, feet: float = 0.42, lean: float = 0.06, base: Pose | None = None,
        hands: str = "knees") -> Pose:
    """Sitting on a seat `seat` leg lengths high, the feet `feet` leg lengths ahead on the floor
    (dangling if the seat is higher than the legs are long). hands: 'knees' or 'lap'."""
    B = build_of(look)
    P = Pose(base or STAND, pu=seat + 0.09 - 1.0, lean=lean, lf=(feet, max(0.0, seat - 0.92)),
             rf=(feet - 0.04, max(0.0, seat - 0.92)), la=0.0, ra=0.0)
    J = solve(look, P)
    for k in "lr":
        kn, hp = J["knee" + k], J["hip" + k]
        u = 0.8 if hands == "knees" else 0.4
        P[k + "h"] = hand_at(look, P, k, hp[0] + (kn[0] - hp[0]) * u, hp[1] + (kn[1] - hp[1]) * u + B.rt * 0.9, 0.02)
    return P


def crouch(look: Look, k: float = 1.0, base: Pose | None = None) -> Pose:
    """Squatting down (k 0 standing ... 1 low on the heels), the hands toward the ground in front."""
    P = Pose(base or STAND)
    P.update(pu=-0.52 * k, lean=0.45 * k, lf=(0.14 * k + 0.02, 0.0), rf=(0.06 * k - 0.02, 0.0),
             lh=(0.04 + 0.5 * k, -0.97 + 0.35 * k, 0.06), rh=(0.02 + 0.5 * k, -0.97 + 0.35 * k, 0.06))
    return P


def wave(t: float, k: float = 1.0, big: bool = False, rate: float = 1.0) -> tuple:
    """A hand held up beside the head (k 0 hanging ... 1 raised), swaying if rate > 0; big: the
    whole arm high over the head."""
    s = math.sin(t * TAU * rate * 1.6) if rate > 0 else 0.0
    hand = (0.34 + 0.2 * s, 0.9, 0.1) if big else (0.62 + 0.08 * s, 0.66, 0.1)
    rest = (0.02, -0.97, 0.06)
    return tuple(lerp(r, q, k) for r, q in zip(rest, hand))


def look_toward(P: Pose, yaw_target: float, k: float = 1.0, limit: float = 1.35) -> Pose:
    """Turn the head (and a little of the shoulders) toward the yaw yaw_target (0 faces us)."""
    d = (yaw_target - P["yaw"] + math.pi) % TAU - math.pi
    d = clamp(d, -limit - 0.4, limit + 0.4) * k
    return P.but(tw=P["tw"] + clamp(d * 0.25, -0.4, 0.4), hy=P["hy"] + clamp(d, -limit, limit))
