"""bc.kit.dog: the village dog, painted like the people (soft lit volumes, no outlines).

    g = dog_gait(F.t, 300.0, dist, s=60.0, facing=1)        # trotting right, paws planted
    dog(F, g.x, ground_y, 60.0, g.pose, facing=1)
    dog(F, x, y, 60.0, dog_sit(), facing=-1)                # or a pose: sit, lie, stand

Side views only (facing +1 right, -1 left). Units are the dog's shoulder height s. A pose is a
dict: feet (front near, front far, hind near, hind far) as (x, y) from the ground point under the
middle of the body; the shoulder and hip joints' heights; the head's turn up (+) or down; mouth,
tail wag, ears, blink. The trot moves diagonal pairs together, a step on every beat; the bound
moves the front pair and the hind pair, two strides a beat. A paw that carries weight does not
move: it is planted where the body is at the middle of its stance.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .body import _pp, shaded_path, shadow_under, tube
from .core import TAU, clamp, hexc, lerp, shade, smooth, spline
from .light import atmo, lit
from .paint import fill
from .rig import BEAT0, BEAT_S

__all__ = ["dog", "dog_gait", "dog_stand", "dog_sit", "dog_lie", "dog_mix", "DogGait", "COAT"]

COAT = hexc("#D9A05A")
BELLY = hexc("#F1DDB4")
EAR = hexc("#A8743C")

_SH_X, _HIP_X = 0.36, -0.38      # the shoulder and hip joints along the body
_JOINT = 0.74                    # their height standing
_LEG = 0.77                      # joint to paw (the front leg)


def dog_stand(**kw) -> dict:
    P = dict(feet=((0.4, 0.0), (0.33, 0.0), (-0.34, 0.0), (-0.41, 0.0)), sh=_JOINT, hip=_JOINT,
             head=0.0, mouth=0.0, tongue=0.0, wag=0.6, wag_rate=2.2, ear=0.0, blink=0.0, fold=0.0,
             sit=0.0, lie=0.0, nod=0.0, lift=0.0)
    P.update(kw)
    return P


def dog_sit(**kw) -> dict:
    P = dog_stand(feet=((0.34, 0.0), (0.28, 0.0), (-0.05, 0.0), (-0.12, 0.0)), sh=0.8, hip=0.2,
                  sit=1.0, head=0.25, wag=0.3)
    P.update(kw)
    return P


def dog_lie(**kw) -> dict:
    P = dog_stand(feet=((0.78, 0.04), (0.72, 0.04), (-0.1, 0.03), (-0.18, 0.03)), sh=0.22, hip=0.2,
                  lie=1.0, head=-0.3, wag=0.15)
    P.update(kw)
    return P


def dog_mix(a: dict, b: dict, w: float) -> dict:
    w = clamp(w)
    out = {}
    for k, va in a.items():
        vb = b.get(k, va)
        if k == "feet":
            out[k] = tuple((lerp(p[0], q[0], w), lerp(p[1], q[1], w)) for p, q in zip(va, vb))
        else:
            out[k] = lerp(va, vb, w)
    return out


@dataclass
class DogGait:
    x: float
    v: float
    pose: dict


def dog_gait(t: float, x0: float, dist, s: float, facing: int = 1, run: float = 0.0,
             base: dict | None = None,
             phase: float = 0.0) -> DogGait:
    """The dog trotting (run 0) or bounding (run 1) along dist(t) world units from x0."""
    run = clamp(run)
    # a cycle: two beats trotting, half a beat bounding
    T = (2.0 if run < 0.5 else 0.5) * BEAT_S
    duty = lerp(0.55, 0.32, run)
    offs = (0.0, 0.5, 0.5, 0.0) if run < 0.5 else (0.0, 0.08, 0.5, 0.58)
    t_ph = BEAT0 + phase * BEAT_S
    ph = (t - t_ph) / T
    d = dist(t)
    v = (dist(t + 0.02) - dist(t - 0.02)) / 0.04
    P = dict(base or dog_stand())
    rest = dog_stand()["feet"]
    feet = []
    planted = []
    for i, o in enumerate(offs):
        bx = rest[i][0]
        p = ph - o
        k = math.floor(p)
        c = p - k

        def plant(j):
            return (dist(t_ph + (j + o + duty / 2) * T) - d) / s + bx
        if c < duty:
            feet.append((plant(k), 0.0))
            planted.append(True)
        else:
            u = (c - duty) / (1 - duty)
            a0, a1 = plant(k), plant(k + 1)
            step = abs(a1 - a0)
            e = smooth(u)
            hgt = lerp(0.12, 0.22, run) * clamp(step / 0.5)
            feet.append((lerp(a0, a1, e), math.sin(math.pi * u) * hgt))
            planted.append(False)
    big = clamp(abs(v) / (s * 2.0))
    bob = math.cos(4 * math.pi * ph) * lerp(0.015, 0.05, run) * big
    pitch = math.sin(TAU * ph) * 0.06 * run * big
    sh_h = _JOINT - 0.02 * big + bob + pitch
    hip_h = _JOINT - 0.02 * big + bob - pitch
    for i, (fxp, fyp) in enumerate(feet):
        if planted[i]:
            jx = _SH_X if i < 2 else _HIP_X
            lim = fyp + math.sqrt(max(1e-6, (_LEG * 0.985) ** 2 - (fxp - jx) ** 2))
            if i < 2:
                sh_h = 0.5 * (sh_h + lim - math.sqrt((sh_h - lim) ** 2 + 0.0004))
            else:
                hip_h = 0.5 * (hip_h + lim - math.sqrt((hip_h - lim) ** 2 + 0.0004))
    P.update(feet=tuple(feet), sh=sh_h, hip=hip_h,
             ear=P.get("ear", 0.0) + 0.6 * big, tongue=max(P.get("tongue", 0.0), 0.8 * run * big),
             mouth=max(P.get("mouth", 0.0), 0.35 * run * big), wag=P.get("wag", 0.6) + 0.3 * big,
             lift=run * big)
    return DogGait(x=x0 + facing * d, v=v, pose=P)


def _ik2(a, b, l1, l2, bend):
    """2-D two-bone chain from a to b; the middle joint on the side bend (+1: forward)."""
    d = b - a
    dist = float(np.hypot(*d))
    reach = (l1 + l2) * 0.999
    if dist > reach:
        b = a + d / dist * reach
        d, dist = b - a, reach
    if dist < 1e-6:
        return a + np.array([0.0, -l1]), b
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    hgt = math.sqrt(max(0.0, l1 * l1 - x * x))
    c = d / dist
    n = np.array([-c[1], c[0]]) * bend
    return a + c * x + n * hgt, b


def _blob(c, P, col, L, a, fogd, ny=-1.0, w=None):
    """Fill a closed outline shaded top (lit) to bottom (shadow)."""
    P = np.asarray(P)
    lo, hi = P.min(0), P.max(0)
    mid = (lo + hi) * 0.5
    shaded_path(c, _pp(P), col, L, 0.0, ny, w if w is not None else float(hi[1] - lo[1]),
                float(mid[0]), float(mid[1]), a, 1.0, fogd)


def dog(F, x: float, y: float, s: float, P: dict, facing: int = 1, a: float = 1.0,
        fog: float = 0.0, shadow_a: float = 0.3, seed: int = 37) -> dict:
    """Paint the dog standing at world (x, y) of the current layer, s its shoulder height."""
    L = F.light
    c = F.c
    fx = 1.0 if facing >= 0 else -1.0
    coat, belly, ear = COAT, BELLY, EAR
    far_coat = shade(coat, -0.12)
    t = F.t

    def W(px, py):                                   # dog units -> world
        return np.array([x + fx * px * s, y - py * s])

    sit, lie = P["sit"], P["lie"]
    sh_y, hip_y = P["sh"], P["hip"]
    sh = np.array([_SH_X, sh_y])
    hp = np.array([_HIP_X + 0.12 * sit, hip_y])
    if shadow_a > 0:
        shadow_under(F, x, y + 0.01 * s, s * 0.62, s * 0.07, shadow_a * a)

    def leg(i, col, near):
        joint = sh if i < 2 else hp
        foot = np.array(P["feet"][i]) + np.array([0.0, 0.035])
        k = max(sit, lie)
        if i >= 2:
            dx = foot[0] - joint[0]
            stifle = joint + np.array([lerp(0.1 + 0.25 * dx, 0.3, k), lerp(-0.3, -0.14, k)])
            hock, end = _ik2(stifle, foot, lerp(0.3, 0.2, k), lerp(0.24, 0.16, k), -1.0)
            chain = [joint + np.array([0.0, 0.06]), stifle, hock, end]
            wt, wb = s * 0.22, s * 0.08
        else:
            mid, end = _ik2(joint, foot, _LEG * 0.5, _LEG * 0.5, -1.0)
            chain = [joint + np.array([0.0, 0.08]), mid, end]
            wt, wb = s * 0.15, s * 0.08
        Wp = np.array([W(*q) for q in chain])
        tube(c, Wp, wt, wb, col, L, a, fog)
        pw = W(*(end + np.array([0.05, -0.01])))
        tube(c, np.array([pw - (fx * s * 0.06, 0.0), pw + (fx * s * 0.05, 0.0)]), s * 0.085,
             s * 0.075, col, L, a, fog)
        if i >= 2 and near and k > 0.01:
            c0 = W(*(joint + np.array([0.08, -0.06])))
            rx, ry = s * lerp(0.15, 0.22, k), s * lerp(0.16, 0.19, k)
            th = np.linspace(0, TAU, 28, endpoint=False)
            Hn = np.stack([c0[0] + rx * np.cos(th), c0[1] + ry * np.sin(th)], 1)
            _blob(c, Hn, coat, L, a * min(1.0, k * 3.0), fog)

    leg(1, far_coat, False)
    leg(3, far_coat, False)
    # the tail
    wag = math.sin(t * TAU * P["wag_rate"]) * P["wag"]
    base_ = hp + np.array([-0.1, 0.18])
    up = lerp(0.95, 0.35, lie)
    tail = np.array([base_, base_ + np.array([-0.18, 0.12 * up + 0.05]),
                     base_ + np.array([-0.2 + 0.12 * wag, 0.32 * up + 0.08]),
                     base_ + np.array([-0.08 + 0.2 * wag, 0.42 * up + 0.06])])
    tube(c, np.array([W(*p) for p in tail]), s * 0.13, s * 0.06, coat, L, a, fog)
    # the body: chest, back, rump, belly
    def back_y(u):
        return lerp(hip_y, sh_y, u) + 0.22
    pts = [hp + np.array([-0.14, 0.12]), np.array([_HIP_X - 0.02, back_y(0.0) - 0.02]),
           np.array([0.0, back_y(0.5) - 0.03]), np.array([_SH_X, back_y(1.0)]),
           sh + np.array([0.2, 0.08]), sh + np.array([0.18, -0.14]),
           np.array([_SH_X - 0.05, sh_y - 0.3]), np.array([0.0, lerp(hip_y, sh_y, 0.5) - 0.2]),
           hp + np.array([0.05, -0.18]), hp + np.array([-0.12, -0.08])]
    body = np.array([W(*p) for p in spline(np.array(pts), 44, closed=True)])
    _blob(c, body, coat, L, a, fog)
    bl = [np.array([_SH_X - 0.04, sh_y - 0.26]), np.array([0.0, lerp(hip_y, sh_y, 0.5) - 0.17]),
          hp + np.array([0.08, -0.13]), hp + np.array([0.1, -0.08]),
          np.array([0.0, lerp(hip_y, sh_y, 0.5) - 0.1]), np.array([_SH_X, sh_y - 0.14])]
    B = np.array([W(*p) for p in spline(np.array(bl), 24, closed=True)])
    fill(c, B, atmo(L, lit(L, belly, -0.2), fog), 0.55 * a, blur=s * 0.03)
    leg(2, coat, True)
    leg(0, coat, True)
    # the head
    hu = P["head"] + 0.05 * math.sin(t * 1.3 + seed) * (1 - P["lift"])
    nod = P["nod"]
    neck = sh + np.array([0.16, 0.18])
    hc = neck + np.array([0.2 + 0.06 * nod, 0.24 + 0.22 * hu - 0.25 * nod - 0.15 * lie])
    neckp = np.array([W(*p) for p in spline(np.array(
        [sh + np.array([0.05, 0.25]), hc + np.array([-0.12, 0.06]), hc + np.array([0.05, -0.16]),
         sh + np.array([0.24, -0.02])]), 20, closed=True)])
    _blob(c, neckp, coat, L, a, fog)
    ang = 0.35 * hu - 0.5 * nod
    ca, sa = math.cos(ang), math.sin(ang)

    def rot(v):
        return np.array([v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca])
    hd = [hc + rot(np.array(p)) for p in ((-0.2, 0.06), (-0.1, 0.19), (0.08, 0.2), (0.2, 0.1),
                                          (0.36, 0.06), (0.42, 0.0), (0.38, -0.08), (0.22, -0.12),
                                          (0.05, -0.16), (-0.14, -0.1))]
    mo = P["mouth"] * (0.5 + 0.5 * abs(math.sin(t * 9))) if P["mouth"] > 0.4 else P["mouth"]
    if mo > 0.05:
        hd[7] = hc + rot(np.array((0.22, -0.12 - 0.1 * mo)))
        hd[6] = hc + rot(np.array((0.36, -0.1 - 0.05 * mo)))
    Hp = np.array([W(*p) for p in spline(np.array(hd), 40, closed=True)])
    _blob(c, Hp, coat, L, a, fog)
    mz = np.array([W(*p) for p in spline(np.array([hc + rot(np.array(q)) for q in (
        (0.2, 0.02), (0.36, 0.03), (0.38, -0.06), (0.22, -0.09))]), 16, closed=True)])
    fill(c, mz, atmo(L, lit(L, belly, 0.1), fog), 0.7 * a, blur=s * 0.015)
    if P["tongue"] > 0.05:
        tg = P["tongue"] * (0.8 + 0.2 * math.sin(t * 14))
        tp = np.array([W(*(hc + rot(np.array(q)))) for q in (
            (0.18, -0.1), (0.24, -0.14 - 0.12 * tg), (0.3, -0.16 - 0.1 * tg), (0.31, -0.1))])
        fill(c, spline(tp, 14, closed=True), atmo(L, lit(L, hexc("#D9727A"), 0.2), fog), a)
    dark = atmo(L, hexc("#2E2624"), fog)
    nz = W(*(hc + rot(np.array((0.41, 0.02)))))
    c.drawCircle(float(nz[0]), float(nz[1]), s * 0.04, _paint(dark, a))
    ey = W(*(hc + rot(np.array((0.1, 0.06)))))
    if P["blink"] > 0.5:
        c.drawRect(_rect(ey, s * 0.035, s * 0.008), _paint(dark, a))
    else:
        c.drawCircle(float(ey[0]), float(ey[1]), s * 0.034, _paint(dark, a))
        c.drawCircle(float(ey[0] + fx * s * 0.01), float(ey[1] - s * 0.012), s * 0.01,
                     _paint((1.0, 0.98, 0.94), 0.85 * a))
    # the ear: a soft flap at the back of the head, lifting in the wind of a run
    ew = P["ear"] + 0.15 * math.sin(t * 3.1 + seed)
    e0 = hc + rot(np.array((-0.06, 0.16)))
    ep = np.array([W(*p) for p in (e0, e0 + rot(np.array((-0.12 - 0.08 * ew, 0.04 + 0.04 * ew))),
                                    e0 + rot(np.array((-0.16 - 0.06 * ew, -0.12 + 0.12 * ew))),
                                    e0 + rot(np.array((-0.02, -0.1))))])
    _blob(c, spline(ep, 18, closed=True), ear, L, a, fog)
    return {"head": W(*hc), "nose": nz, "back": W(0.0, back_y(0.5))}


def _paint(col, a):
    import skia
    from .core import sk
    return skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)))


def _rect(p, rx, ry):
    import skia
    return skia.Rect.MakeLTRB(float(p[0] - rx), float(p[1] - ry),
                              float(p[0] + rx), float(p[1] + ry))
