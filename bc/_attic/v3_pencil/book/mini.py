"""bc.book.mini: the many. A person far off or in a crowd, drawn in a few strokes and without a
face, on the same rig and poses as figure(), so a crowd moves like people at a fraction of the
cost (about fifteen strokes instead of a hundred).

    mini(F, x, ground_y, h, pose, crowd_look(i), seed=i)
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .canvas import Frame
from .core import clamp, hexc, lerp, shade, sk
from .figure import Look, Pose, _View, build_of, solve
from .pencil import fill, line

__all__ = ["mini", "stick"]


def mini(F: Frame, x: float, y: float, h: float, P: Pose, look: Look, seed: int = 0, a: float = 1.0,
         boil: float = 0.0, face: bool = False, ink_a: float = 0.85) -> dict:
    """Draw a small figure standing at world (x, y), h tall. Returns head, hands and feet."""
    B = build_of(look)
    J = solve(look, P)
    th = P["yaw"]
    up = th + P["twist"]
    V = _View(x, y, h, th)
    tint = F.mood.tint if look.tint else (1.0, 1.0, 1.0)
    T = lambda c: (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2])        # noqa: E731
    top, bottom, skin, hair = T(look.top), T(look.bottom), T(look.skin), T(look.hair)
    ink = F.mood.ink
    zf = max(F.z, 1e-6)
    ew = clamp(h * zf * 0.006, 0.8, 1.8) / zf            # the ink edge round each part
    sd = seed * 37

    def part(pts, w, col, k):
        line(F, pts, w + 2 * ew, ink, a * ink_a, seed=sd + k, wob=0.25, taper=0.9, boil=boil, var=0.08,
             grain=0.25, twice=0)
        line(F, pts, w, col, a, seed=sd + k + 50, wob=0.25, taper=0.95, boil=boil, var=0.06, grain=0.1,
             twice=0)

    lw = B.legw * h * (1.15 if not look.shorts else 0.9)
    aw = B.armw * h * (1.3 if look.sleeve > 0.5 else 0.95)
    legs = sorted(((V.depth(J["hip" + k]), k) for k in "lr"))
    arms = sorted(((V.depth((J["sh" + k] + J["wr" + k]) / 2, up), k) for k in "lr"))
    out = {}

    def leg(k):
        pts = V.pts([J["hip" + k] + np.array([0.0, 0.03, 0.0]), J["knee" + k], J["ank" + k]])
        col = skin if look.shorts or look.skirt else bottom
        if look.skirt and look.under is not None:
            col = T(look.under)
        part(pts, lw, col if not look.shorts else skin, 1 if k == "l" else 2)
        if look.shorts:
            m = pts[0] + (pts[1] - pts[0]) * 0.65
            line(F, np.array([pts[0], m]), lw * 1.35, bottom, a, seed=sd + 7, wob=0.2, taper=1.0, twice=0)
        toe = V.pt(J["toe" + k])
        heel = V.pt(J["heel" + k])
        line(F, np.array([heel, toe]), B.ankle * h * 2.2, T(look.shoes), a, seed=sd + 9, wob=0.1, taper=0.9,
             twice=0)
        out["foot" + k] = (heel + toe) / 2

    def arm(k):
        pts = V.pts([J["sh" + k], J["elb" + k], J["wr" + k]], up)
        part(pts, aw, top if look.sleeve > 0.5 else skin, 3 if k == "l" else 4)
        if look.sleeve <= 0.5:
            m = pts[0] + (pts[1] - pts[0]) * 0.55
            line(F, np.array([pts[0], m]), aw * 1.5, top, a, seed=sd + 8, wob=0.2, taper=1.0, twice=0)
        d = pts[2] - pts[1]
        hc = pts[2] + d / (float(np.hypot(*d)) + 1e-9) * B.hand * h * 0.5
        line(F, np.array([pts[2], hc]), B.hand * h * 2.0, skin, a, seed=sd + 10, wob=0.0, taper=1.0, twice=0)
        out["hand" + k] = hc

    def torso():
        PP = J["spine_pose"]
        pts = V.pts([J["pel"] + np.array([0.0, -0.02, 0.0]), J["waist"], J["chest"],
                     J["neck"] - (J["neck"] - J["chest"]) * 0.35], up)
        _s, hw, hd, _f = B.levels[3]
        wv = 2.0 * math.hypot(hw * math.cos(up), hd * math.sin(up)) * h
        part(pts, wv, top, 5)
        if look.skirt:
            hip = V.pt(J["pel"])
            kn = (V.pt(J["kneel"]) + V.pt(J["kneer"])) / 2
            an = (V.pt(J["ankl"]) + V.pt(J["ankr"])) / 2
            end = hip + (kn - hip) * look.hem if look.hem <= 1.0 else kn + (an - kn) * (look.hem - 1.0)
            # the skirt (or gown) as one opaque shape, flaring a little to its hem
            ax = end - hip
            nrm = np.array([-ax[1], ax[0]]) / (float(np.hypot(*ax)) + 1e-9)
            top_w, hem_w = wv * 0.56, wv * (0.62 + 0.1 * min(1.0, look.hem))
            S = np.array([hip - nrm * top_w - ax * 0.12, hip + nrm * top_w - ax * 0.12, end + nrm * hem_w,
                          end - nrm * hem_w])
            line(F, np.vstack([S, S[:1]]), 2 * ew, ink, a * ink_a, seed=sd + 11, wob=0.2, taper=1.0, twice=0)
            fill(F, S, bottom, a)
        _ = PP

    def head():
        c = V.pt(J["head"], up)
        R = B.R * h
        line(F, np.array([c - (0.0, R * 0.02), c + (0.0, R * 0.02)]), 2 * R + 2 * ew, ink, a * ink_a,
             seed=sd + 12, wob=0.0, taper=1.0, twice=0)
        line(F, np.array([c - (0.0, R * 0.02), c + (0.0, R * 0.02)]), 2 * R, skin, a, seed=sd + 13, wob=0.0,
             taper=1.0, twice=0)
        yaw = up + P["hy"]
        back = (1.0 - math.cos(yaw)) / 2.0                 # 0 facing us ... 1 the back of the head
        e = lerp(0.15, 1.35, back)
        ang = np.linspace(-math.pi - e, e, 18)
        sh = 1.06 if look.style not in ("mom", "bob", "grandma") else 1.1
        cap = np.stack([c[0] + np.cos(ang) * R * sh, c[1] + np.sin(ang) * R * sh - R * 0.04], 1)
        if look.style in ("mom", "bob", "pony"):
            # longer hair hangs behind
            cap = np.vstack([cap, [[c[0] + R * 1.05, c[1] + R * 0.9], [c[0] - R * 1.05, c[1] + R * 0.9]]])
        fill(F, cap, hair, a)
        if look.style == "grandma":
            bx = c[0] - math.sin(yaw) * R * 0.9
            line(F, np.array([[bx, c[1] - R * 0.85], [bx, c[1] - R * 0.84]]), R * 0.8, hair, a, seed=sd + 14,
                 wob=0.0, taper=1.0, twice=0)
        if face and back < 0.55:
            for side in (1.0, -1.0):
                ex = c[0] + R * (0.42 * side * math.cos(yaw) + 0.55 * math.sin(yaw))
                if abs(math.sin(yaw)) > 0.6 and side * math.sin(yaw) * math.cos(yaw) < -0.05:
                    continue
                from .pencil import dot
                dot(F, ex, c[1] + R * 0.05, R * 0.11, ink, a)
        if look.hat == "grad" and P["hat"] > 0.5:
            sq = np.array([[-1.5, 0.0], [0.0, -0.45], [1.5, 0.0], [0.0, 0.45]]) * R + c + (0.0, -R * 0.95)
            fill(F, sq, T(hexc("#2B2A33")), a)
            line(F, np.vstack([sq, sq[:1]]), ew, ink, a * ink_a, seed=sd + 15, wob=0.0, twice=0)
        out["head"] = c
        out["R"] = R

    arm(arms[0][1]) if arms[0][0] < -0.012 else None
    for _d, k in legs:
        leg(k)
    torso()
    head()
    for d, k in arms:
        if d >= -0.012 or k != arms[0][1]:
            arm(k)
    _ = shade
    return out


def stick(F: Frame, x: float, y: float, h: float, P: Pose, look: Look, a: float = 1.0, ink_a: float = 0.7) -> None:
    """A figure far off (under about 70 px): its limbs as plain round strokes on the rig, an ink edge
    under each, no wobble. Cheap enough for a playground of hundreds."""
    B = build_of(look)
    J = solve(look, P)
    th = P["yaw"]
    up = th + P["twist"]
    V = _View(x, y, h, th)
    tint = F.mood.tint if look.tint else (1.0, 1.0, 1.0)
    T = lambda c: (c[0] * tint[0], c[1] * tint[1], c[2] * tint[2])        # noqa: E731
    zs = F.s(1.0)
    edge = max(0.8 * F.scale, 0.006 * h * zs)

    def stroke(pts, w, col):
        D = F.S(pts)
        pth = skia.Path()
        pth.moveTo(*D[0])
        for q in D[1:]:
            pth.lineTo(*q)
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeCap=skia.Paint.kRound_Cap,
                       StrokeJoin=skia.Paint.kRound_Join)
        p.setStrokeWidth(w * zs + 2 * edge)
        p.setColor(sk(F.mood.ink, a * ink_a))
        F.c.drawPath(pth, p)
        p.setStrokeWidth(w * zs)
        p.setColor(sk(T(col), a))
        F.c.drawPath(pth, p)

    lw = B.legw * h * 1.1
    aw = B.armw * h * 1.25
    order = sorted("lr", key=lambda k: V.depth(J["hip" + k]))
    arm_d = {k: V.depth((J["sh" + k] + J["wr" + k]) / 2, up) for k in "lr"}
    back = [k for k in "lr" if arm_d[k] < -0.012]
    for k in back:
        stroke(V.pts([J["sh" + k], J["elb" + k], J["wr" + k]], up), aw, look.top if look.sleeve > 0.5 else look.skin)
    for k in order:
        stroke(V.pts([J["hip" + k], J["knee" + k], J["ank" + k]]), lw,
               look.skin if (look.shorts or look.skirt) else look.bottom)
    _s, hw, hd, _f = B.levels[3]
    tw = 2.0 * math.hypot(hw * math.cos(up), hd * math.sin(up)) * h
    stroke(V.pts([J["pel"], J["chest"], J["neck"] - (J["neck"] - J["chest"]) * 0.3], up), tw, look.top)
    c = V.pt(J["head"], up)
    R = B.R * h
    stroke(np.array([c, c + (0.0, 0.01)]), 2 * R, look.skin)
    yaw = up + P["hy"]
    back_k = (1.0 - math.cos(yaw)) / 2.0
    hp = skia.Paint(AntiAlias=True, Color=sk(T(look.hair), a))
    D = F.S(np.array([c + (0.0, -R * lerp(0.35, 0.05, back_k))]))[0]
    F.c.drawCircle(float(D[0]), float(D[1]), R * lerp(0.82, 1.02, back_k) * zs, hp)
    for k in "lr":
        if k not in back:
            stroke(V.pts([J["sh" + k], J["elb" + k], J["wr" + k]], up), aw,
                   look.top if look.sleeve > 0.5 else look.skin)
