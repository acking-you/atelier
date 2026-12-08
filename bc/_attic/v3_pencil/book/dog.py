"""bc.book.dog: 大黄, the village dog, drawn like the people (a pencil line over a wash).

    g = dog_gait(F.t, 300.0, dist, s=150.0, facing=1)        # trotting right, paws planted
    dog(F, g.x, ground_y, 150.0, g.pose, facing=1)
    dog(F, x, y, 150.0, dog_sit(), facing=-1)                # or a pose: sit, lie, stand

Side views only (facing +1 right, -1 left). Units are the dog's shoulder height s. A pose is a
dict: feet (front near, front far, hind near, hind far) as (x, y) from the ground point under the
middle of the body; the shoulder and hip joints' heights; the head's turn up (+) or down; mouth,
tail wag, ears, blink. The trot moves diagonal pairs together, a step on every beat; the bound
(running) moves the front pair and the hind pair, two strides a beat. A paw that carries weight
does not move: it is planted where the body is at the middle of its stance.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .canvas import Frame
from .core import TAU, clamp, ellipse, hexc, lerp, mix, shade, smooth, spline
from .gait import BEAT0, BEAT_S
from .pencil import dot, line, loop, shadow, wash

__all__ = ["dog", "dog_gait", "dog_stand", "dog_sit", "dog_lie", "dog_mix", "DogGait", "COAT", "dog_back"]

COAT = hexc("#D9A456")
BELLY = hexc("#F1DDB4")
EAR = hexc("#B9803E")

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


def dog_gait(t: float, x0: float, dist, s: float, facing: int = 1, run: float = 0.0, base: dict | None = None,
             phase: float = 0.0) -> DogGait:
    """The dog trotting (run 0) or bounding (run 1) along dist(t) world units from x0."""
    run = clamp(run)
    T = (2.0 if run < 0.5 else 0.5) * BEAT_S          # a cycle: two beats trotting, half a beat bounding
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
    """2-D two-bone chain from a to b; the middle joint on the side `bend` (+1 forward of the line)."""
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


def dog(F: Frame, x: float, y: float, s: float, P: dict, facing: int = 1, seed: int = 37, a: float = 1.0,
        boil: float = 0.8, shadow_a: float = 0.18, tint: bool = True) -> dict:
    """Draw the dog standing at world (x, y) of the current layer, s its shoulder height."""
    fx = 1.0 if facing >= 0 else -1.0
    T = (lambda c: tuple(c[i] * F.mood.tint[i] for i in range(3))) if tint else (lambda c: c)
    coat, belly, ear = T(COAT), T(BELLY), T(EAR)
    far_coat = shade(coat, -0.08)
    ink = F.mood.ink
    zf = max(F.z, 1e-6)
    wpx = clamp(s * zf * 0.013, 1.0, 2.6) / zf
    sd = seed * 53
    t = F.t

    def W(px, py):                                   # dog units -> world
        return np.array([x + fx * px * s, y - py * s])

    sit, lie = P["sit"], P["lie"]
    sh_y, hip_y = P["sh"], P["hip"]
    sh = np.array([_SH_X, sh_y])
    hp = np.array([_HIP_X + 0.12 * sit, hip_y])
    if shadow_a > 0:
        shadow(F, x, y + 0.01 * s, s * 0.62, s * 0.06, shadow_a)

    def leg(i, col, near):
        joint = sh if i < 2 else hp
        foot = np.array(P["feet"][i]) + np.array([0.0, 0.035])
        k = max(sit, lie)
        if i >= 2:
            # the hind leg: the thigh forward and down to the stifle, then shin and hock to the paw
            dx = foot[0] - joint[0]
            stifle = joint + np.array([lerp(0.1 + 0.25 * dx, 0.3, k), lerp(-0.3, -0.14, k)])
            hock, end = _ik2(stifle, foot, lerp(0.3, 0.2, k), lerp(0.24, 0.16, k), -1.0)
            chain = [joint + np.array([0.0, 0.06]), stifle, hock, end]
            wt, wb = s * 0.2, s * 0.075
        else:
            mid, end = _ik2(joint, foot, _LEG * 0.5, _LEG * 0.5, -1.0)
            chain = [joint + np.array([0.0, 0.08]), mid, end]
            wt, wb = s * 0.13, s * 0.075
        Wp = np.array([W(*q) for q in chain])
        C = spline(Wp, 12)
        dd = np.gradient(C, axis=0)
        ln = np.hypot(dd[:, 0], dd[:, 1]) + 1e-9
        nrm = np.stack([-dd[:, 1] / ln, dd[:, 0] / ln], 1)
        wv = np.linspace(wt, wb, len(C))[:, None] * 0.5
        outline = np.vstack([C + nrm * wv, (C - nrm * wv)[::-1]])
        wash(F, outline, col, a, sd + i, edge=0.15, inset=0.3)
        line(F, C + nrm * wv, wpx * 0.9, ink, 0.85 * a, sd + i * 3, 0.6, 0.5, boil)
        line(F, (C - nrm * wv), wpx * 0.9, ink, 0.85 * a, sd + i * 3 + 1, 0.6, 0.5, boil)
        pw = W(*(end + np.array([0.05, -0.02])))
        Pw = ellipse(pw[0], pw[1], s * 0.075, s * 0.045, 14)
        wash(F, Pw, col, a, sd + i + 9, edge=0.1, inset=0.2)
        loop(F, Pw, wpx * 0.85, ink, 0.85 * a, sd + i + 9, boil=boil)
        if i >= 2 and near and k > 0.01:
            # the haunch of a dog sitting or lying: a round thigh over the folded leg
            c0 = W(*(joint + np.array([0.08, -0.06])))
            Hn = ellipse(c0[0], c0[1], s * lerp(0.15, 0.22, k), s * lerp(0.16, 0.19, k), 24, rot=-0.4 * fx)
            wash(F, Hn, col, a, sd + i + 60, edge=0.15, inset=0.3)
            line(F, Hn[4:20], wpx * 0.9, ink, 0.85 * a, sd + i + 60, 0.5, 0.5, boil)

    # the far legs first, a little darker
    leg(1, far_coat, False)
    leg(3, far_coat, False)
    # the tail
    wag = math.sin(t * TAU * P["wag_rate"]) * P["wag"]
    base_ = hp + np.array([-0.1, 0.18])
    up = lerp(0.95, 0.35, lie)
    tail = np.array([base_, base_ + np.array([-0.18, 0.12 * up + 0.05]),
                     base_ + np.array([-0.2 + 0.12 * wag, 0.32 * up + 0.08]),
                     base_ + np.array([-0.08 + 0.2 * wag, 0.42 * up + 0.06])])
    C = np.array([W(*p) for p in spline(tail, 14)])
    line(F, C, s * 0.1, coat, a, sd + 20, 0.4, 0.55, boil, grain=0.1, twice=0)
    line(F, C + np.array([0.0, -s * 0.03]), wpx * 0.85, ink, 0.8 * a, sd + 21, 0.4, 0.5, boil)
    # the body: chest, back, rump, belly
    back_y = lambda u: lerp(hip_y, sh_y, u) + 0.22                     # noqa: E731
    pts = [hp + np.array([-0.14, 0.12]), np.array([_HIP_X - 0.02, back_y(0.0) - 0.02]),
           np.array([0.0, back_y(0.5) - 0.03]), np.array([_SH_X, back_y(1.0)]),
           sh + np.array([0.2, 0.08]), sh + np.array([0.18, -0.14]), np.array([_SH_X - 0.05, sh_y - 0.3]),
           np.array([0.0, lerp(hip_y, sh_y, 0.5) - 0.2]), hp + np.array([0.05, -0.18]),
           hp + np.array([-0.12, -0.08])]
    body = np.array([W(*p) for p in spline(np.array(pts), 44, closed=True)])
    wash(F, body, coat, a, sd + 30, edge=0.2, inset=0.5, grad=0.06)
    bl = np.array([W(*p) for p in [np.array([_SH_X - 0.04, sh_y - 0.26]), np.array([0.0, lerp(hip_y, sh_y, 0.5) - 0.17]),
                                   hp + np.array([0.08, -0.13]), hp + np.array([0.1, -0.06]),
                                   np.array([0.0, lerp(hip_y, sh_y, 0.5) - 0.06]), np.array([_SH_X, sh_y - 0.12])]])
    wash(F, spline(bl, 24, closed=True), belly, a * 0.9, sd + 31, edge=0.05, inset=0.3, tex=0.4)
    loop(F, body, wpx, ink, 0.9 * a, sd + 30, boil=boil)
    # the near legs
    leg(2, coat, True)
    leg(0, coat, True)
    # the head
    hu = P["head"] + 0.05 * math.sin(t * 1.3 + seed) * (1 - P["lift"])
    nod = P["nod"]
    neck = sh + np.array([0.16, 0.18])
    hc = neck + np.array([0.2 + 0.06 * nod, 0.24 + 0.22 * hu - 0.25 * nod - 0.15 * lie])
    R = 0.2
    neckp = np.array([W(*p) for p in [sh + np.array([0.05, 0.25]), hc + np.array([-0.12, 0.06]),
                                      hc + np.array([0.05, -0.16]), sh + np.array([0.24, -0.02])]])
    wash(F, spline(neckp, 20, closed=True), coat, a, sd + 40, edge=0.12, inset=0.3)
    ang = 0.35 * hu - 0.5 * nod
    ca, sa = math.cos(ang), math.sin(ang)
    rot = lambda v: np.array([v[0] * ca - v[1] * sa, v[0] * sa + v[1] * ca])  # noqa: E731
    head = [hc + rot(np.array(p)) for p in ((-0.2, 0.06), (-0.1, 0.19), (0.08, 0.2), (0.2, 0.1), (0.36, 0.06),
                                             (0.42, 0.0), (0.38, -0.08), (0.22, -0.12), (0.05, -0.16),
                                             (-0.14, -0.1))]
    mo = P["mouth"] * (0.5 + 0.5 * abs(math.sin(t * 9))) if P["mouth"] > 0.4 else P["mouth"]
    if mo > 0.05:
        head[7] = hc + rot(np.array((0.22, -0.12 - 0.1 * mo)))
        head[6] = hc + rot(np.array((0.36, -0.1 - 0.05 * mo)))
    Hp = np.array([W(*p) for p in spline(np.array(head), 40, closed=True)])
    wash(F, Hp, coat, a, sd + 41, edge=0.15, inset=0.4, grad=0.05)
    loop(F, Hp, wpx, ink, 0.9 * a, sd + 41, boil=boil)
    # the muzzle's pale patch, the nose, the eye, the mouth
    mz = np.array([W(*p) for p in [hc + rot(np.array(q)) for q in ((0.2, 0.02), (0.36, 0.03), (0.38, -0.06),
                                                                     (0.22, -0.09))]])
    wash(F, spline(mz, 16, closed=True), belly, a * 0.9, sd + 42, edge=0.05, inset=0.2, tex=0.3)
    nz = W(*(hc + rot(np.array((0.41, 0.02)))))
    dot(F, nz[0], nz[1], s * 0.04, hexc("#3A2E2A"), a)
    ey = W(*(hc + rot(np.array((0.1, 0.06)))))
    if P["blink"] > 0.5:
        line(F, np.array([ey - (s * 0.035, 0), ey + (s * 0.035, 0)]), wpx, ink, a, sd + 43, 0.2, 0.7, boil)
    else:
        dot(F, ey[0], ey[1], s * 0.035, ink, a)
        dot(F, ey[0] - fx * s * 0.01, ey[1] - s * 0.012, s * 0.011, hexc("#FFFDF8"), 0.9 * a)
    if mo > 0.05 or P["tongue"] > 0.05:
        tg = P["tongue"] * (0.8 + 0.2 * math.sin(t * 14))
        tp = np.array([W(*(hc + rot(np.array(q)))) for q in ((0.18, -0.1), (0.24, -0.14 - 0.12 * tg),
                                                             (0.3, -0.16 - 0.1 * tg), (0.31, -0.1))])
        if tg > 0.05:
            wash(F, spline(tp, 14, closed=True), hexc("#D9727A"), a, sd + 44, edge=0.1, inset=0.1)
    # the ear: a soft flap at the back of the head, lifting in the wind of a run
    ew = P["ear"] + 0.15 * math.sin(t * 3.1 + seed)
    e0 = hc + rot(np.array((-0.06, 0.16)))
    ep = np.array([W(*p) for p in (e0, e0 + rot(np.array((-0.12 - 0.08 * ew, 0.04 + 0.04 * ew))),
                                    e0 + rot(np.array((-0.16 - 0.06 * ew, -0.12 + 0.12 * ew))),
                                    e0 + rot(np.array((-0.02, -0.1))))])
    E = spline(ep, 18, closed=True)
    wash(F, E, ear, a, sd + 45, edge=0.15, inset=0.2)
    loop(F, E, wpx * 0.9, ink, 0.85 * a, sd + 45, boil=boil)
    return {"head": W(*hc), "nose": nz, "back": W(0.0, back_y(0.5))}


def dog_back(F: Frame, x: float, y: float, s: float, t: float, trot: float = 1.0, a: float = 1.0, seed: int = 37,
             tint: bool = True) -> None:
    """The dog seen from behind, trotting away (trot 1) or standing (0): the hind legs stepping in
    turn on the beat, the rump, the tail wagging high, the back of the head and its ears. s is its
    shoulder height in world units; (x, y) the ground under it."""
    T = (lambda c: tuple(c[i] * F.mood.tint[i] for i in range(3))) if tint else (lambda c: c)
    coat, ear = T(COAT), T(EAR)
    ink = F.mood.ink
    zf = max(F.z, 1e-6)
    wpx = clamp(s * zf * 0.013, 0.9, 2.4) / zf
    ph = (t - BEAT0) / (2.0 * BEAT_S)
    shadow(F, x, y, s * 0.3, s * 0.05, 0.18 * a)
    for side in (-1.0, 1.0):
        lift = trot * max(0.0, math.sin(TAU * ph + (0.0 if side < 0 else math.pi))) * 0.12
        lx = x + side * s * 0.12
        P = np.array([[lx - s * 0.07, y - s * 0.62], [lx + s * 0.07, y - s * 0.62], [lx + s * 0.05, y - lift * s],
                      [lx - s * 0.05, y - lift * s]])
        wash(F, P, shade(coat, -0.05), a, seed + int(side), edge=0.1)
        loop(F, P, wpx, ink, 0.85 * a, seed + int(side) + 3, boil=0.6)
    bob = trot * 0.015 * math.cos(2 * TAU * ph) * s
    body = ellipse(x, y - s * 0.78 + bob, s * 0.24, s * 0.26, 28)
    wash(F, body, coat, a, seed + 5, edge=0.2, grad=0.08)
    loop(F, body, wpx, ink, 0.88 * a, seed + 5, boil=0.6)
    hc = (x + s * 0.02, y - s * 1.12 + bob)
    H = ellipse(hc[0], hc[1], s * 0.17, s * 0.16, 24)
    wash(F, H, coat, a, seed + 6, edge=0.15)
    loop(F, H, wpx, ink, 0.88 * a, seed + 6, boil=0.6)
    for side in (-1.0, 1.0):
        E = np.array([[hc[0] + side * s * 0.1, hc[1] - s * 0.08], [hc[0] + side * s * 0.26, hc[1] - s * 0.02],
                      [hc[0] + side * s * 0.2, hc[1] + s * 0.12]])
        E = spline(E, 12, closed=True)
        wash(F, E, ear, a, seed + 7 + int(side), edge=0.1)
        loop(F, E, wpx * 0.9, ink, 0.85 * a, seed + 9 + int(side), boil=0.6)
    wag = math.sin(t * TAU * 2.4) * 0.12
    tail = np.array([[x, y - s * 0.95 + bob], [x + wag * s, y - s * 1.15 + bob],
                     [x + wag * s * 1.8, y - s * 1.32 + bob]])
    line(F, spline(tail, 10), s * 0.07, coat, a, seed=seed + 12, wob=0.3, taper=0.6, grain=0.1, twice=0)
    line(F, spline(tail, 10) + (s * 0.03, 0.0), wpx * 0.8, ink, 0.7 * a, seed=seed + 13, wob=0.3, twice=0)
