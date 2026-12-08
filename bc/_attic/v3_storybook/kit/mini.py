"""bc.kit.mini: the many. A person far off or in a crowd, painted in a few soft strokes on the
same rig and poses as figure() (so a crowd walks and moves like people), without a face, at a
tenth of the cost.

    mini(F, x, ground_y, 90.0, pose, crowd_look(i))
"""
from __future__ import annotations

import numpy as np
import skia

from .body import shadow_under
from .core import hexc, sk
from .light import Light, atmo, lit
from .rig import Look, Pose, View, build_of, solve

__all__ = ["mini"]


def _line(c, P, w, col, a):
    p = skia.Paint(AntiAlias=True, Color=sk(col, a), StrokeWidth=float(w))
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeCap(skia.Paint.kRound_Cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    pa = skia.Path()
    pa.moveTo(float(P[0][0]), float(P[0][1]))
    for q in P[1:]:
        pa.lineTo(float(q[0]), float(q[1]))
    c.drawPath(pa, p)


def mini(F, x: float, y: float, h: float, P: Pose, look: Look, a: float = 1.0, fog: float = 0.0,
         light: Light | None = None, shadow_a: float = 0.25, cap=None) -> dict:
    """A small figure standing at world (x, y), h tall. cap: a colour for a graduation cap or a
    hat on the head. Returns the head, hands and feet in world units."""
    L = light or F.light
    c = F.c
    B = build_of(look)
    J = solve(look, P)
    th = P["yaw"]
    up = th + P["twist"]
    V = View(x, y, h, th)
    lx = L.side

    def tone(col, k):
        return atmo(L, lit(L, col, k), fog)

    def stroke2(pts, w, col):
        _line(c, pts, w, tone(col, -0.25), a)
        off = np.array([lx * w * 0.18, -w * 0.18])
        _line(c, pts + off, w * 0.5, tone(col, 0.65), a * 0.55)

    if shadow_a > 0:
        shadow_under(F, x, y + 0.004 * h, h * 0.18, h * 0.028, shadow_a * a)
    depth = {k: V.depth(J["sh" + k], up) for k in "lr"}
    far, near = ("l", "r") if depth["l"] < depth["r"] else ("r", "l")
    legc = look.skin if look.shorts else look.bottom

    def leg(k):
        pts = V.pts([J["hip" + k], J["knee" + k], J["ank" + k]])
        stroke2(pts, B.legw * h * 1.15, legc)
        toe = V.pt(J["toe" + k])
        _line(c, np.array([pts[2], toe]), B.legw * h * 0.9, tone(look.shoes, 0.0), a)

    def arm(k):
        pts = V.pts([J["sh" + k], J["elb" + k], J["wr" + k]], up)
        col = look.top if look.sleeve > 0.5 else look.skin
        stroke2(pts, B.armw * h * 1.25, col)
        c.drawCircle(float(pts[2][0]), float(pts[2][1]), float(B.hand * h * 0.9),
                     skia.Paint(AntiAlias=True, Color=sk(tone(look.skin, 0.2), a)))

    leg(far)
    arm(far)
    if look.skirt:
        hp = V.pts([J["hipl"], J["hipr"]])
        kn = V.pts([J["kneel"], J["kneer"]])
        Q = np.array([hp[0], hp[1], kn[1] + (kn[1] - hp[1]) * 0.1, kn[0] + (kn[0] - hp[0]) * 0.1])
        pa = skia.Path()
        pa.addPoly([skia.Point(float(px), float(py)) for px, py in Q], True)
        c.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(tone(look.bottom, 0.1), a)))
    # the torso: a soft quad from the hips to the shoulders
    sh = V.pts([J["shl"], J["shr"]], up)
    hp = V.pts([J["hipl"], J["hipr"]])
    ch = V.pt(J["chest"], up)
    pel = V.pt(J["pel"])
    tw = max(float(np.hypot(*(sh[0] - sh[1]))), B.levels[2][2] * 2 * h) + B.armw * h * 0.6
    pts = np.array([pel, ch, (sh[0] + sh[1]) / 2])
    _line(c, pts, tw, tone(look.top, -0.2), a)
    _line(c, pts + np.array([lx * tw * 0.15, -tw * 0.05]), tw * 0.55, tone(look.top, 0.55), a * 0.5)
    if not look.skirt:
        _line(c, np.array([pel, (hp[0] + hp[1]) / 2]), tw * 0.95, tone(look.bottom, 0.0), a)
    leg(near)
    arm(near)
    # the head
    hd = V.pt(J["head"], up)
    R = B.R * h
    c.drawCircle(float(hd[0]), float(hd[1]), float(R), skia.Paint(AntiAlias=True, Color=sk(tone(look.skin, 0.1), a)))
    c.drawCircle(float(hd[0] + lx * R * 0.25), float(hd[1] - R * 0.2), float(R * 0.6),
                 skia.Paint(AntiAlias=True, Color=sk(tone(look.skin, 0.7), a * 0.4)))
    # hair: the top and the back of the head, by the way it faces
    import math
    back = -math.sin(up) * R * 0.35
    hc = tone(look.hair, 0.0)
    pa = skia.Path()
    pa.addArc(skia.Rect.MakeLTRB(float(hd[0] - R * 1.04 + back * 0.3), float(hd[1] - R * 1.06),
                                 float(hd[0] + R * 1.04 + back * 0.3), float(hd[1] + R * 0.9)), 180, 180)
    pa.close()
    c.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(hc, a)))
    c.drawCircle(float(hd[0] + back), float(hd[1] - R * 0.15), float(R * 0.85),
                 skia.Paint(AntiAlias=True, Color=sk(hc, a * (0.9 if math.cos(up) < -0.2 else 0.6))))
    if cap is not None:
        cc = tone(hexc(cap), 0.1)
        pa = skia.Path()
        pa.addPoly([skia.Point(float(hd[0] - R * 1.5), float(hd[1] - R * 1.05)),
                    skia.Point(float(hd[0] + R * 1.5), float(hd[1] - R * 1.05)),
                    skia.Point(float(hd[0] + R * 1.1), float(hd[1] - R * 1.35)),
                    skia.Point(float(hd[0] - R * 1.1), float(hd[1] - R * 1.35))], True)
        c.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(cc, a)))
    return {"head": hd, "handl": V.pt(J["wrl"], up), "handr": V.pt(J["wrr"], up),
            "footl": V.pt(J["ankl"]), "footr": V.pt(J["ankr"]), "R": R}
