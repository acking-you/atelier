"""bc.book.gait: walks and runs whose planted foot never slides and whose arms always swing
against the legs.

    d = speed_keys([(10.0, 0.0), (11.0, 120.0), (16.0, 120.0), (17.5, 0.0)])   # world units / s
    g = gait(F.t, 300.0, d, BOY, 380.0)                                         # from x 300, facing right
    figure(F, g.x, ground_y, 380.0, g.pose, BOY, seed=3)

Cadence comes from the beat (a walk steps on every beat, a run on every half beat), phase-locked
to the measured grid; the distance comes from the speed. A foot's stance is planted where the hip
has travelled at the middle of that stance, and it does not move while it carries weight: it lands
on the heel and rocks onto the sole about the heel, stands flat, then peels off about the toe (the
heel, the sole and the toe are each fixed while they are the contact). In its swing it travels to
its next plant. A figure that slows takes shorter steps until both feet stand side by side, and its
lift and arm swing shrink with the step, so standing still is standing still.

A foot lands a little nearer the hip than it leaves behind it, as in a real stride. The hip is as
high as the planted legs can reach (a smooth minimum, so a long stride drops the hip instead of
dragging a foot), and the trailing foot lets go of it as it peels off its toe; the hip takes the
lowest of that a moment either side and smooths it, so it lowers into each landing instead of
dropping at the heel strike. Each arm swings back as its own leg swings forward. Pure function of
t: the distance is integrated from its start on a fixed grid every call.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .core import clamp, lerp, smooth
from .figure import ELEV, HALF_PI, Look, Pose, arm_to, build_of

__all__ = ["speed_keys", "dist_keys", "const_speed", "gait", "Gait", "BEAT0", "BEAT_S"]

BEAT0, BEAT_S = 0.305, 60.0 / 108.0
HIP_W = 0.07                       # cycles: the window the hip looks ahead and back over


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
    el = lerp(0.22, 1.45, run)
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
