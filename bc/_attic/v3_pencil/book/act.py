"""bc.book.act: acting. What the people do besides walking.

    P = alive(sit(BOY), F.t, seed=3)                  # sitting, breathing, blinking
    P = turn(F.t, 40.0, 40.8, HALF_PI, -HALF_PI, BOY) # turns round on the spot, stepping
    P = P.but(rh=hand_at(BOY, P, "r", tgt))           # a hand to a point of its body space

Poses are plain Pose dicts (figure.py), so any two blend (mixp). Body space: f the way the figure
faces, u up, l to its left, in units of its height; feet (lf, rf) are (forward, up, out) in leg
lengths from the ground point under the hip, hands (lh, rh) (forward, up, out) in arm lengths from
the shoulder. A figure that stands still is never frozen: alive() breathes it, shifts its weight a
little, wanders its head and blinks it, all from hashes of t, so any frame renders alone.
"""
from __future__ import annotations

import math

import numpy as np

from .core import TAU, clamp, ease, lerp, rnd, smooth, vn
from .figure import ELEV, HALF_PI, STAND, Look, Pose, build_of, solve

__all__ = ["blink", "alive", "sit", "sit_ground", "lie_back", "kneel", "crouch", "slump", "hand_at",
           "turn", "Persp", "wave_arm", "bump", "body_pt", "seat_y", "foot_at", "persp_walk", "leap",
           "breathe_hard", "look_at"]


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
