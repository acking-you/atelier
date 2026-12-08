"""bc.ink.gait: how the people walk and run. Feet that carry weight do not move; each arm swings
with the opposite leg; steps land on the beat.

    d = speed_keys([(19.9, 0.0), (21.2, 80.0)])          # distance travelled, a function of t
    g = gait(t, x0, d, BOY, h, face=1)                   # g.x the pelvis, g.pose the Pose
    figure(F, g.x, ground_y, h, g.pose, BOY)

The walk is built from where the feet stand, not from the hips. Step k lands at the time
t_k = BEAT0 + (k / cadence + phase) * BEAT_S and its foot stands with the ankle where the pelvis
will be in the middle of that stance, so a faster walk takes longer steps and a figure that slows
takes shorter ones until its feet stand together. While a foot stands, the point it stands ON is
fixed in the world: it lands on the heel and rocks down flat about the heel; when the leg has
no more length left behind, the heel lifts and the foot turns about its toe; only then does it
leave the ground and swing to the next stance. The pelvis rides over the standing leg, and the
knees take up the difference, so the picture never slides a foot to keep a leg straight.
Everything is a pure function of t.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .core import clamp, lerp, smooth
from .figure import HALF_PI, Look, Pose, arm_to, build_of

__all__ = ["gait", "Gait", "speed_keys", "dist_keys", "const_speed", "BEAT0", "BEAT_S"]

BEAT0, BEAT_S = 0.305, 60.0 / 108.0


# ---------------------------------------------------------------------------------------------
# distance travelled
# ---------------------------------------------------------------------------------------------
def speed_keys(keys, t0: float | None = None):
    """Distance since t0 (world units) for speed keys [(t, v)], eased between keys, held outside."""
    keys = [(float(a), float(b)) for a, b in keys]
    t0 = keys[0][0] if t0 is None else float(t0)

    def seg_int(i, t):
        (ta, va), (tb, vb) = keys[i - 1], keys[i]
        u = (t - ta) / (tb - ta)
        return (tb - ta) * (va * u + (vb - va) * (u ** 3 - 0.5 * u ** 4))
    cum = [0.0]
    for i in range(1, len(keys)):
        cum.append(cum[-1] + seg_int(i, keys[i][0]))

    def S(t):
        if t <= keys[0][0]:
            return keys[0][1] * (t - keys[0][0])
        for i in range(1, len(keys)):
            if t < keys[i][0]:
                return cum[i - 1] + seg_int(i, t)
        return cum[-1] + keys[-1][1] * (t - keys[-1][0])
    base = S(t0)
    return lambda t: S(float(t)) - base


def const_speed(v: float, t0: float = 0.0):
    return lambda t: v * (float(t) - t0)


def dist_keys(keys):
    """Distance through position keys [(t, d)], smooth through every key, at rest at both ends."""
    keys = [(float(a), float(b)) for a, b in keys]
    ts = np.array([k[0] for k in keys])
    ds = np.array([k[1] for k in keys])
    n = len(keys)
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
        hh = ts[i + 1] - ts[i]
        u = (t - ts[i]) / hh
        return float((2 * u ** 3 - 3 * u ** 2 + 1) * ds[i] + (u ** 3 - 2 * u ** 2 + u) * hh * m[i]
                     + (-2 * u ** 3 + 3 * u ** 2) * ds[i + 1] + (u ** 3 - u ** 2) * hh * m[i + 1])
    return dist


# ---------------------------------------------------------------------------------------------
# the gait
# ---------------------------------------------------------------------------------------------
@dataclass
class Gait:
    x: float                  # world x of the ground point under the pelvis
    d: float                  # distance travelled
    v: float                  # speed now (world units a second)
    pose: Pose
    contact: tuple            # per foot (left, right): world x of the point it stands on, or None
    step: float               # the current step length (world units)
    k: int                    # the index of the last step landed


def _circle_hit(cx, cy, r, px, py, R, up: bool):
    """A point at distance r from (cx, cy) and R from (px, py): of the two, the higher (up) one;
    None if the circles do not meet."""
    dx, dy = px - cx, py - cy
    d = math.hypot(dx, dy)
    if d > r + R or d < abs(r - R) or d < 1e-9:
        return None
    a = (r * r - R * R + d * d) / (2 * d)
    hh = math.sqrt(max(0.0, r * r - a * a))
    mx, my = cx + dx * a / d, cy + dy * a / d
    p1 = (mx - dy * hh / d, my + dx * hh / d)
    p2 = (mx + dy * hh / d, my - dx * hh / d)
    return p1 if (p1[1] > p2[1]) == up else p2


def gait(t: float, x0: float, dist, look: Look, h: float, *, face: int = 1, cadence: float = 1.0,
         run: float = 0.0, phase: float = 0.0, arms: float = 1.0, hold: str = "",
         base: Pose | None = None, high: float = 1.0, lean: float = 0.0,
         arc: bool = False) -> Gait:
    """The walk (run 0) or the run (run 1) at time t along dist(t) from x0. face: +1 walking to
    screen right, -1 to the left. cadence: steps a beat (1 a walk on the beat, 1.5 the hurried
    walk, 2 a run). phase: beats by which the left foot's landings are late. arms: swing scale.
    hold: the arms that do not swing ("l", "r", "lr": they carry something; pose them through
    base). high: how tall the walk stands (lower: flatter feet and shorter-looking steps, an old
    walk). base: the pose of whatever the gait does not drive. arc: the pelvis rides over each
    standing leg as on an arc, as low at every landing as the leg in front needs to reach its
    place (without it a long step asks more than the leg has for an instant after each landing,
    and a frame that falls there shows the hips drop and the toe flick up); the same for
    a run."""
    B = build_of(look)
    base = base or Pose()
    L = B.leg * h                                    # hip height standing
    bone = (B.leg - B.ankle) * h                     # hip to ankle at full stretch
    an = B.ankle * h
    hb, tf = B.foot * 0.3 * h, B.foot * 0.7 * h
    T = BEAT_S / cadence                             # a step
    # walk: both feet down this share; run: a flight
    dsup = lerp(0.2, -0.36, run)
    Dst = T * (1.0 + dsup)                           # how long a foot stands
    t_ref = BEAT0 + phase * BEAT_S
    d_now = dist(t)
    v = (dist(t + 0.02) - dist(t - 0.02)) / 0.04
    kf = (t - t_ref) / T
    k0 = math.floor(kf)

    def t_land(k):
        return t_ref + k * T

    def plant(k):
        """Where the ankle of step k stands (flat)."""
        base_x = dist(t_land(k) + Dst * 0.5)
        stp = dist(t_land(k) + T * 0.5) - dist(t_land(k) - T * 0.5)
        idle = 1.0 - clamp(abs(stp) / (0.25 * L))
        return base_x + (0.04 * L * idle if k % 2 == 0 else -0.04 * L * idle)

    def step_len(k):
        return abs(plant(k) - plant(k - 1))

    def pelvis(tq):
        """Pelvis (x, height) at tq."""
        kq = math.floor((tq - t_ref) / T)
        u = (tq - t_land(kq)) / T
        stp = abs(dist(tq + T * 0.5) - dist(tq - T * 0.5))
        r = clamp(stp / L, 0.0, 1.3)
        if run < 0.5 and arc:
            # where the ankle of the foot that has just landed is (on its heel, toe up), and how
            # high the hips can be for that leg to be all but straight
            p0 = 0.34 * clamp(step_len(kq) / (0.3 * L)) * clamp(abs(v) / (0.2 * L) + 0.2)
            ax = plant(kq) - hb + hb * math.cos(p0) - an * math.sin(p0)
            ay = hb * math.sin(p0) + an * math.cos(p0)
            ahead = ax - dist(t_land(kq))
            low = ay + math.sqrt(max((0.3 * bone) ** 2, (0.992 * bone) ** 2 - ahead * ahead))
            top = max(low, an + 0.988 * bone * (0.985 + 0.015 * high))
            y = low + (top - low) * (0.5 - 0.5 * math.cos(TAU_ * (u - 0.02)))
        elif run < 0.5:
            mid = (bone * (1.0 - 0.012 - 0.035 * r * r) * (0.985 + 0.015 * high)
                   - (1.0 - high) * 0.05 * L)
            amp = (0.006 + 0.02 * r) * L * high
            y = mid + an - amp * math.cos(TAU_ * (u - 0.08))
        elif arc:
            # a run: lowest in the middle of each stance, highest in flight, and at every landing
            # and take-off just low enough for the leg to reach its foot (else the hips are
            # pulled down in one frame when the foot lands)
            half = abs(dist(t_land(kq) + Dst * 0.5) - dist(t_land(kq))) + 0.05 * L
            lim = an + math.sqrt(max((0.35 * bone) ** 2, (0.98 * bone) ** 2 - half * half))
            amp = 0.03 * L
            mid_st = 0.5 * (1.0 + dsup)
            at_land = -math.cos(TAU_ * mid_st)
            y = lim - 0.006 * L - amp * at_land - amp * math.cos(TAU_ * (u - mid_st))
        else:
            mid = bone * (0.93 - 0.05 * r)
            amp = (0.012 + 0.03 * r) * L
            y = mid + an - amp * math.cos(TAU_ * (u - (0.5 + dsup * 0.5)))
        return dist(tq), y

    px, py = pelvis(t)

    def stance(k, tq, hx, hy):
        """The foot of step k standing at time tq with the hip at (hx, hy): (ankle x, ankle y,
        pitch, contact x)."""
        ax = plant(k)
        u = (tq - t_land(k)) / Dst
        big = clamp(step_len(k) / (0.3 * L)) * clamp(abs(v) / (0.2 * L) + 0.2)
        # the scheduled roll: toe up at the landing, heel up toward the end
        p = 0.0
        if u < 0.16:
            p = lerp(0.34, 0.12, run) * big * (1.0 - smooth(u / 0.16))
        elif u > 0.62:
            p = -lerp(0.5, 0.8, run) * big * smooth((u - 0.62) / 0.38)
        pivot = None
        if p > 0:
            pivot = ("heel", ax - hb)
        elif p < 0:
            pivot = ("toe", ax + tf)

        def ankle(pv, pp):
            cp, sp = math.cos(pp), math.sin(pp)
            if pv is None:
                return ax, an
            if pv[0] == "heel":
                return pv[1] + hb * cp - an * sp, hb * sp + an * cp
            return pv[1] - tf * cp - an * sp, an * cp - tf * sp
        x_, y_ = ankle(pivot, p)
        reach = bone * 0.998
        if math.hypot(hx - x_, hy - y_) > reach:
            # not enough leg: turn the foot about the toe (behind the hip) or the heel (ahead)
            if hx > ax:
                cxp, rr, up = ax + tf, math.hypot(tf, an), True
                hit = _circle_hit(cxp, 0.0, rr, hx, hy, reach, up)
                if hit is not None and hit[0] < cxp:
                    x_, y_ = hit
                    p = -(math.atan2(y_, cxp - x_) - math.atan2(an, tf))
                    pivot = ("toe", cxp)
            else:
                cxp, rr = ax - hb, math.hypot(hb, an)
                hit = _circle_hit(cxp, 0.0, rr, hx, hy, reach, True)
                if hit is not None and hit[0] > cxp - 1e-6:
                    x_, y_ = hit
                    p = math.atan2(y_, x_ - cxp) - math.atan2(an, hb)
                    pivot = ("heel", cxp)
        return x_, y_, p, (pivot[1] if pivot else ax)

    def foot(par):
        """The foot of parity par (0 left, 1 right) now: (ankle x, y, pitch, contact x or None)."""
        k = k0 if (k0 - par) % 2 == 0 else k0 - 1          # its last landing
        if t < t_land(k) + Dst:
            return stance(k, t, px, py)
        # in the air between the end of stance k and the landing of step k + 2
        ta, tb = t_land(k) + Dst, t_land(k + 2)
        pa = pelvis(ta)
        pb = pelvis(tb)
        x0_, y0_, p0, _c0 = stance(k, ta - 1e-4, *pa)
        x1_, y1_, p1, _c1 = stance(k + 2, tb, *pb)
        u = clamp((t - ta) / max(1e-6, tb - ta))
        e = u * u * u * (u * (u * 6 - 15) + 10)
        stp = abs(plant(k + 2) - plant(k))
        big = clamp(stp / (0.9 * L))
        clear = lerp(0.07, 0.2, run) * L * big
        y = lerp(y0_, y1_, e) + clear * math.sin(math.pi * u) ** 1.15 + lerp(0.0, 0.1,
                run) * L * big * math.sin(math.pi * clamp(u * 1.6)) ** 2
        pitch = lerp(p0, p1, smooth(clamp((u - 0.2) / 0.7))) - lerp(0.0, 0.5,
                run) * big * math.sin(math.pi * clamp(u * 1.5)) ** 2
        return lerp(x0_, x1_, e), y, pitch, None

    Lf, Rf = foot(0), foot(1)
    stp = max(abs(dist(t + T * 0.5) - dist(t - T * 0.5)), 1e-6)
    big = clamp(stp / (0.5 * L))
    # the pelvis never further from a standing ankle than the leg is long
    for f in (Lf, Rf):
        if f[3] is not None:
            dx = f[0] - px
            lim = f[1] + math.sqrt(max(1e-6, (bone * 0.999) ** 2 - dx * dx))
            py = min(py, lim)
    pu = (py - L) / L
    lf = ((Lf[0] - px) / L, (Lf[1] - an) / L)
    rf = ((Rf[0] - px) / L, (Rf[1] - an) / L)
    # arms: each swings with the OPPOSITE leg (the left hand forward when the right foot is)
    sep = clamp((Rf[0] - Lf[0]) / (0.85 * L), -1.3, 1.3)
    amp = arms * lerp(0.5, 0.95, run) * clamp(stp / (0.75 * L), 0.0, 1.2)
    el = lerp(0.25, 1.35, run)
    sw_l, sw_r = amp * sep, -amp * sep
    lh = arm_to(sw_l + 0.03, el * (0.8 + 0.35 * clamp(sw_l + 0.5)))
    rh = arm_to(sw_r + 0.03, el * (0.8 + 0.35 * clamp(sw_r + 0.5)))
    if "l" in hold:
        lh = base["lh"]
    if "r" in hold:
        rh = base["rh"]
    sp_lean = clamp(abs(v) / (L * 3.0))
    P = Pose(base, face=float(face), pf=0.0, pu=pu, lf=lf, rf=rf, la=Lf[2], ra=Rf[2], lh=lh, rh=rh,
             lean=base["lean"] + lean + lerp(0.035, 0.2, run) * sp_lean + 0.02 * big,
             tw=base["tw"] + 0.5 * sep * big * (1.0 - 0.3 * run),
             hp=base["hp"] + 0.025 * big * math.sin(TAU_ * kf * 2.0 + 0.6))
    con = tuple(None if f[3] is None else x0 + face * f[3] for f in (Lf, Rf))
    return Gait(x=x0 + face * d_now, d=d_now, v=v, pose=P, contact=con, step=stp, k=k0)


TAU_ = 2.0 * math.pi
