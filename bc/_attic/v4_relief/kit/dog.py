"""bc.kit.dog: the village dog, a small ginger dog seen side on, modelled and lit like the people.

    g = dog_gait(F.t, 300.0, dist, s=46.0, face=1)        # trotting right, paws planted
    dog(F, g.x, ground_y, 46.0, g.pose, face=1)
    dog(F, x, y, 46.0, dog_sit(), face=-1)                # or a pose: stand, sit, lie

Units are the dog's shoulder height s. A pose is a dict: "paws": four (x, y) from the ground point
under the middle of the body (front near, front far, hind near, hind far; y up), "sh" and "hip":
the heights of the shoulder and hip, "head": the head's lift (+ up), "tail": its wag (-1..1),
"sit": 0..1. The trot moves diagonal pairs together, one pair to a half beat; a paw that carries
weight does not move.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import skia

from .core import clamp, hexc, lerp, shade, sk, smooth
from .gait import BEAT0, BEAT_S
from .light import Light
from .relief import Relief

__all__ = ["dog", "dog_gait", "dog_stand", "dog_sit", "dog_lie", "dog_mix", "DogGait"]

COAT, BELLY, EAR = hexc("#D99A44"), hexc("#F1DDB4"), hexc("#A8703A")


def dog_stand(**kw) -> dict:
    P = dict(paws=((0.42, 0.0), (0.5, 0.0), (-0.5, 0.0), (-0.42, 0.0)), sh=1.0, hip=0.96, head=0.0, tail=0.0, sit=0.0,
             lie=0.0, blink=0.0)
    P.update(kw)
    return P


def dog_sit(**kw) -> dict:
    return dog_stand(paws=((0.4, 0.0), (0.46, 0.0), (-0.3, 0.0), (-0.24, 0.0)), sh=1.02, hip=0.42, head=0.1, sit=1.0, **kw)


def dog_lie(**kw) -> dict:
    return dog_stand(paws=((0.75, 0.0), (0.8, 0.0), (-0.35, 0.0), (-0.3, 0.0)), sh=0.42, hip=0.36, head=-0.35, lie=1.0, **kw)


def dog_mix(a: dict, b: dict, w: float) -> dict:
    w = clamp(w)
    out = {}
    for k in a:
        if k == "paws":
            out[k] = tuple((p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w) for p, q in zip(a[k], b[k]))
        else:
            out[k] = a[k] + (b[k] - a[k]) * w
    return out


@dataclass
class DogGait:
    x: float
    d: float
    pose: dict


def dog_gait(t: float, x0: float, dist, s: float, face: int = 1, cadence: float = 1.0, base: dict | None = None) -> DogGait:
    """The dog trotting along dist(t) world units from x0 (cadence: cycles a beat; 2 keeps up with
    a running child)."""
    T = BEAT_S / cadence
    duty = 0.56
    d = dist(t)
    ph = (t - BEAT0) / T
    paws = []
    rest = ((0.42, 0.0), (0.5, 0.0), (-0.5, 0.0), (-0.42, 0.0))
    stp = abs(dist(t + T * 0.5) - dist(t - T * 0.5)) * 2.0
    big = clamp(stp / (1.2 * s))
    for i, (rx, _ry) in enumerate(rest):
        off = 0.0 if i in (0, 3) else 0.5                 # diagonal pairs
        p = ph - off
        k = math.floor(p)
        c = p - k

        def plant(j, rx=rx, off=off):
            return dist(BEAT0 + (j + off + duty * 0.5) * T) + rx * s
        if c < duty:
            px, py = plant(k), 0.0
        else:
            u = (c - duty) / (1.0 - duty)
            e = smooth(u)
            px = lerp(plant(k), plant(k + 1), e)
            py = 0.22 * s * big * math.sin(math.pi * u)
        paws.append(((px - d) / s, py / s))
    bob = 0.03 * big * math.sin(2 * math.pi * ph * 2.0)
    P = dog_stand(**(base or {}))
    P.update(paws=tuple(paws), sh=1.0 + bob, hip=0.96 - bob, tail=math.sin(t * 9.0) * big, head=P["head"] + 0.04 * big)
    return DogGait(x=x0 + face * d, d=d, pose=P)


def _leg(R: Relief, top, paw, s: float, bend: float, col, z: float) -> None:
    ax, ay = top
    bx, by = paw
    l1 = l2 = max(0.02, math.hypot(bx - ax, by - ay) * 0.5 + 0.12 * s)
    dx, dy = bx - ax, by - ay
    dd = math.hypot(dx, dy) or 1e-6
    if dd > (l1 + l2) * 0.999:
        l1 = l2 = dd * 0.5005
    xm = dd / 2
    hh = math.sqrt(max(0.0, l1 * l1 - xm * xm))
    ux, uy = dx / dd, dy / dd
    kx, ky = ax + ux * xm - uy * hh * bend, ay + uy * xm + ux * hh * bend
    with R.part(z):
        R.limb([(ax, ay), (kx, ky), (bx, by - 0.05 * s)], [0.12 * s, 0.085 * s, 0.07 * s], col)
        R.ball(bx + 0.04 * s, by - 0.05 * s, 0.1 * s, 0.065 * s, col)


def dog(F, x: float, y: float, s: float, P: dict, face: int = 1, L: Light | None = None, a: float = 1.0, shadow: float = 0.4,
        fog: float = 0.0) -> dict:
    """Paint the dog standing at world (x, y) of the current layer, s its shoulder height. Returns
    its head's centre in world units."""
    L = L or F.light
    m = 1.9 * s
    R = Relief(2 * m, 2.6 * s, F.dev, m, 2.3 * s)
    f = float(face)

    def pt(u, v):                                   # dog units (x forward, y up) -> relief
        return (u * s * f, -v * s)
    sh = pt(0.42, P["sh"] * 0.82)
    hp = pt(-0.45, P["hip"] * 0.8)
    far = shade(COAT, -0.08, 0.92)
    paws = [pt(px, py) for px, py in P["paws"]]
    sit, lie = P["sit"], P["lie"]
    # far legs
    _leg(R, (sh[0], sh[1] + 0.1 * s), paws[1], s, -f * (0.3 + 0.5 * lie), far, 20.0)
    _leg(R, (hp[0], hp[1] + 0.1 * s), paws[3], s, f * (0.8 + 0.8 * sit), far, 20.0)
    # the tail
    tw = P["tail"]
    with R.part(26.0):
        t0 = (hp[0] - f * 0.22 * s, hp[1] - 0.12 * s)
        t1 = (t0[0] - f * 0.26 * s, t0[1] - (0.32 + 0.06 * tw) * s)
        t2 = (t1[0] + f * (0.1 + 0.08 * tw) * s, t1[1] - 0.22 * s)
        R.limb([t0, t1, t2], [0.085 * s, 0.075 * s, 0.05 * s], COAT)
    # the body, the neck and the head
    hd = (sh[0] + f * 0.36 * s, sh[1] - (0.42 + 0.3 * P["head"]) * s)
    with R.part(30.0):
        R.limb([hp, ((hp[0] + sh[0]) / 2, (hp[1] + sh[1]) / 2 + 0.04 * s), sh], [0.27 * s, 0.25 * s, 0.28 * s], COAT)
        R.limb([sh, hd], [0.22 * s, 0.17 * s], COAT)
    c = R.c
    pb = skia.Paint(AntiAlias=True, Color=sk(BELLY, 0.95))
    pb.setBlendMode(skia.BlendMode.kSrcATop)
    pb.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.05 * s, False))
    c.drawOval(skia.Rect.MakeLTRB(min(hp[0], sh[0]) - 0.1 * s, (hp[1] + sh[1]) / 2 + 0.1 * s, max(hp[0], sh[0]) + 0.15 * s,
                                  (hp[1] + sh[1]) / 2 + 0.42 * s), pb)
    with R.part(36.0):
        R.ball(hd[0], hd[1], 0.24 * s, 0.22 * s, COAT)
        mz = (hd[0] + f * 0.26 * s, hd[1] + 0.07 * s)
        R.limb([(hd[0] + f * 0.08 * s, hd[1] + 0.05 * s), mz], [0.14 * s, 0.1 * s], BELLY)
        R.ball(mz[0] + f * 0.08 * s, mz[1] - 0.03 * s, 0.045 * s, col=hexc("#2A2020"))
    with R.part(40.0):
        e0 = (hd[0] - f * 0.1 * s, hd[1] - 0.16 * s)
        R.limb([e0, (e0[0] - f * 0.1 * s, e0[1] - 0.2 * s)], [0.09 * s, 0.04 * s], EAR)
    ex, ey = hd[0] + f * 0.1 * s, hd[1] - 0.04 * s
    eh = 0.045 * s * (1.0 - 0.9 * P["blink"])
    c.drawOval(skia.Rect.MakeLTRB(ex - 0.035 * s, ey - eh, ex + 0.035 * s, ey + eh), skia.Paint(AntiAlias=True, Color=sk(hexc("#231A1A"))))
    # near legs
    _leg(R, (sh[0], sh[1] + 0.1 * s), paws[0], s, -f * (0.3 + 0.5 * lie), COAT, 44.0)
    _leg(R, (hp[0], hp[1] + 0.1 * s), paws[2], s, f * (0.8 + 0.8 * sit), COAT, 44.0)
    if shadow > 0:
        p = skia.Paint(AntiAlias=True, Color=sk(shade(L.haze, -0.55, 0.7), shadow * a))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 0.05 * s + 0.5, False))
        F.c.drawOval(skia.Rect.MakeLTRB(x - 0.7 * s, y - 0.04 * s, x + 0.75 * s, y + 0.08 * s), p)
    F.lit(R, x, y, L, a, fog=fog)
    return {"head": np.array([x + hd[0], y + hd[1]])}
