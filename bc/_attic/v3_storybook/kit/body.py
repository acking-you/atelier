"""bc.kit.body: the people painted like the figures of a storybook game. Soft volumes, no
outlines: each limb is a tube filled with its colour, shaded across from its lit side to its shadow
side by the place's light, with a thin warm rim where the light grazes it; the torso is the same
from its cross-sections; the head (head.py) is a round painted head with a small face.

    J = figure(F, x, ground_y, h, P, BOY, seed=3)        # P a rig.Pose, BOY a rig.Look (cast.py)

The figure is drawn into the current layer at world (x, y), h world units tall. It takes the light
of the frame (F.light): colours are multiplied by the key light on their lit side and by the
ambient on their shadow side, so the same jumper is gold at dawn and blue at night. `fog` mixes it
toward the air for figures far off. Returns every joint in world units, like the v3 kit did.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import clamp, hexc, lerp, mix, shade
from .light import Light, atmo, lit
from .paint import glow, pnt
from .rig import HALF_PI, Look, Pose, View, build_of, solve

__all__ = ["figure", "PARTS", "shadow_under", "tube", "shaded_path"]

PARTS = ("glow", "shadow", "arm_l", "arm_r", "leg_l", "leg_r", "skirt", "pack", "neck", "torso",
         "head")


# ---------------------------------------------------------------------------------------------
# shading
# ---------------------------------------------------------------------------------------------
def _sk(col, a=1.0):
    from .core import sk
    return sk(col, clamp(a))


def shaded_path(c: skia.Canvas, pa: skia.Path, base, L: Light, nx: float, ny: float, w: float,
                cx: float, cy: float, a: float = 1.0, rim: float = 1.0, fogd: float = 0.0,
                soft: float = 0.0, ao: float = 0.0) -> None:
    """Fill a path with base, shaded across the axis normal (nx, ny) (a unit vector across the
    form, any sign): the side facing the light lit, the other in shadow, a rim of warm light at the
    lit edge. (cx, cy) its middle and w its width across."""
    # which side of the form faces the light
    lx, ly = L.side, -(0.25 + 0.75 * L.height)
    ln = math.hypot(lx, ly) or 1.0
    d = (nx * lx + ny * ly) / ln
    if d < 0:
        nx, ny, d = -nx, -ny, -d
    # a front-lit form shows mostly its lit tone; a side-lit one splits into light and shadow
    k_hi = lerp(0.25, 1.0, d)
    k_lo = lerp(0.1, -0.85, d)
    hi = atmo(L, lit(L, base, k_hi), fogd)
    mid = atmo(L, lit(L, base, (k_hi + k_lo) * 0.5 + 0.1), fogd)
    lo = atmo(L, lit(L, base, k_lo), fogd)
    hw = max(w * 0.5, 0.5)
    p0 = skia.Point(cx + nx * hw, cy + ny * hw)
    p1 = skia.Point(cx - nx * hw, cy - ny * hw)
    cols = [_sk(hi, a), _sk(hi, a), _sk(mid, a), _sk(lo, a), _sk(shade(lo, -0.03 - ao * 0.05), a)]
    sh = skia.GradientShader.MakeLinear([p0, p1], cols, [0.0, 0.12, 0.45, 0.85, 1.0])
    p = skia.Paint(AntiAlias=True, Shader=sh)
    if soft > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, soft))
    c.drawPath(pa, p)
    if rim > 0 and L.rim_k > 0.01:
        # the rim: the lit edge, a thin band of the light's rim colour
        rc = atmo(L, mix(L.rim, (1, 1, 1), 0.15), fogd)
        q0 = skia.Point(cx + nx * hw * 1.02, cy + ny * hw * 1.02)
        q1 = skia.Point(cx + nx * hw * 0.55, cy + ny * hw * 0.55)
        rs = skia.GradientShader.MakeLinear([q0, q1], [_sk(rc, 0.75 * a * L.rim_k * rim * (0.4 + 0.6 * d)),
                                                      _sk(rc, 0.0)], [0.0, 1.0])
        c.drawPath(pa, skia.Paint(AntiAlias=True, Shader=rs, BlendMode=skia.BlendMode.kScreen))


def _round_tube(A, wa, wb, n=10):
    """A tube along the polyline A, width wa to wb, with round ends: (outline, mid, normal)."""
    A = np.asarray(A, dtype=np.float64)
    if len(A) >= 3:
        from .core import spline
        C = spline(A, n)
    else:
        C = np.stack([np.linspace(A[0, 0], A[-1, 0], n), np.linspace(A[0, 1], A[-1, 1], n)], 1)
    d = np.gradient(C, axis=0)
    ln = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    nrm = np.stack([-d[:, 1] / ln, d[:, 0] / ln], axis=1)
    w = np.linspace(wa, wb, len(C))[:, None] * 0.5
    left, right = C + nrm * w, C - nrm * w
    t1, t0 = d[-1] / ln[-1], -d[0] / ln[0]
    a1 = np.linspace(-HALF_PI, HALF_PI, 7)
    cap1 = C[-1] + w[-1] * (np.outer(np.cos(a1), t1) + np.outer(np.sin(a1), nrm[-1]))
    cap0 = C[0] + w[0] * (np.outer(np.cos(a1), t0) - np.outer(np.sin(a1), nrm[0]))
    P = np.vstack([left, cap1[::-1], right[::-1], cap0[::-1]])
    mid = C[len(C) // 2]
    nm = nrm[len(C) // 2]
    return P, mid, nm


def _pp(P) -> skia.Path:
    pa = skia.Path()
    pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], True)
    return pa


def tube(c, A, wa, wb, base, L, a=1.0, fogd=0.0, rim=1.0, n=10, ao=0.0):
    P, mid, nm = _round_tube(A, wa, wb, n)
    shaded_path(c, _pp(P), base, L, float(nm[0]), float(nm[1]), max(wa, wb), float(mid[0]),
                float(mid[1]), a, rim, fogd, ao=ao)
    return P


def shadow_under(F, x: float, y: float, rx: float, ry: float, a: float = 0.35) -> None:
    """The soft contact shadow under a figure, cast a little away from the light."""
    L = F.light
    off = -L.side * rx * (1.0 - L.height) * 0.5
    col = shade(L.haze, -0.6, 0.6)
    c = F.c
    p = skia.Paint(AntiAlias=True, Color=_sk(col, a),
                   MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, ry * 0.9 + 0.5))
    c.drawOval(skia.Rect.MakeLTRB(x + off - rx, y - ry, x + off + rx, y + ry), p)
    p2 = skia.Paint(AntiAlias=True, Color=_sk(col, a * 0.8),
                    MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, ry * 0.35 + 0.3))
    c.drawOval(skia.Rect.MakeLTRB(x - rx * 0.45, y - ry * 0.45, x + rx * 0.45, y + ry * 0.45), p2)


# ---------------------------------------------------------------------------------------------
# the figure
# ---------------------------------------------------------------------------------------------
def figure(F, x: float, y: float, h: float, P: Pose, look: Look, seed: int = 0, a: float = 1.0,
           fog: float = 0.0, shadow_a: float = 0.32, props=None, parts=None, skip=(),
           light: Light | None = None) -> dict:
    """Paint the figure standing at world (x, y) of the current layer, h world units tall.

    props: callables fn(J) drawn at their depth: "behind" (before the figure), "hand_l" /
    "hand_r" (just after that arm: a thing held in that hand), "front" (after the figure).
    parts / skip: paint only these parts, or all but these (PARTS names them)."""
    from .head import draw_head

    L = light or F.light
    c = F.c
    B = build_of(look)
    J = solve(look, P)
    th = P["yaw"]
    tw = P["twist"]
    V = View(x, y, h, th)
    up = th + tw
    tint = look.tint
    L_ = L if tint else _own_light(L)
    skin, top, bottom, shoe = look.skin, look.top, look.bottom, look.shoes

    want = (lambda n: n in parts) if parts is not None else (lambda n: n not in skip)  # noqa: E731
    out = _joints(V, J, B, h, up)
    if look.glow > 0 and want("glow"):
        ch = V.pt(J["chest"], up)
        glow(c, float(ch[0]), float(ch[1]) - 0.05 * h, h * 0.9, hexc("#FFD58E"), 0.28 * look.glow * a)
        glow(c, float(ch[0]), float(ch[1]) - 0.05 * h, h * 0.4, hexc("#FFE9C0"), 0.22 * look.glow * a)
    if shadow_a > 0 and want("shadow"):
        shadow_under(F, x, y + 0.004 * h, h * 0.2, h * 0.03, shadow_a * a)

    def far(col, v3, yw):
        """Colours on the far side of the body a little darker (they are in its own shadow)."""
        d = V.depth(v3, yw) - V.depth(J["pel"], yw)
        k = clamp(-d / 0.06)
        return shade(col, -0.06 * k, 1.0 - 0.1 * k) if k > 0 else col

    def leg(k, side):
        hip, knee, ank = J["hip" + k], J["knee" + k], J["ank" + k]
        skin_, bottom_, shoe_ = (far(c_, hip, th) for c_ in (skin, bottom, shoe))
        pts = V.pts([hip + np.array([0, 0.03, 0]), knee, ank])
        wt = B.legw * h * (1.3 if not look.shorts else 1.0)
        wa = B.legw * h * (1.1 if not look.shorts else 0.85)
        if look.skirt:
            legc = far(look.under, hip, th) if look.under is not None else skin_
            tube(c, pts, wa * 0.92, wa * 0.84, legc, L_, a, fog)
        elif look.shorts:
            tube(c, pts, wa, wa * 0.92, skin_, L_, a, fog)
            m = pts[0] + (pts[1] - pts[0]) * 0.7
            tube(c, [pts[0] - (pts[1] - pts[0]) * 0.1, m], wt * 1.32, wt * 1.24, bottom_, L_, a, fog)
        else:
            tube(c, pts, wt * 1.04, wa * 0.92, bottom_, L_, a, fog)
            if look.stripe is not None:
                st = [pts[0] + (pts[1] - pts[0]) * 0.1, pts[1], pts[2] + (pts[1] - pts[2]) * 0.12]
                tube(c, st, wt * 0.16, wt * 0.14, look.stripe, L_, a, fog, rim=0.0)
        if look.socks is not None and (look.shorts or look.skirt):
            ankp = pts[2]
            tube(c, [ankp + (pts[1] - ankp) * 0.2, ankp], wa * 0.98, wa * 0.98, look.socks, L_, a, fog,
                 rim=0.4)
        _shoe(c, J, k, P, V, B, h, shoe_, L_, a, fog, look)
        out["foot" + k] = V.pt((J["heel" + k] + J["toe" + k]) / 2)
        out["toe" + k] = V.pt(J["toe" + k])

    def arm(k, side):
        sh, el, wr = J["sh" + k], J["elb" + k], J["wr" + k]
        top_, skin_ = far(top, sh, up), far(skin, sh, up)
        pts = V.pts([sh, el, wr], up)
        wa = B.armw * h
        p0 = pts[0] + (pts[0] - pts[1]) * 0.1
        sleeve = look.sleeve
        if sleeve >= 0.99:
            tube(c, [p0, pts[1], pts[2]], wa * 1.5, wa * 1.12, top_, L_, a, fog)
            if look.stripe is not None:
                tube(c, [pts[0], pts[1], pts[2]], wa * 0.22, wa * 0.2, look.stripe, L_, a, fog, rim=0.0)
            # the cuff
            cu = pts[2] + (pts[1] - pts[2]) * 0.1
            tube(c, [cu, pts[2] + (pts[2] - pts[1]) * 0.02], wa * 1.2, wa * 1.15, shade(top_, -0.06), L_,
                 a, fog, rim=0.3)
        else:
            tube(c, [p0, pts[1], pts[2]], wa * 1.08, wa * 0.84, skin_, L_, a, fog)
            m = pts[0] + (pts[1] - pts[0]) * (0.45 + 0.45 * sleeve)
            tube(c, [p0, m], wa * 1.8, wa * 1.62, top_, L_, a, fog)
        # the hand: a small rounded mitten along the forearm
        d = pts[2] - pts[1]
        dl = float(np.hypot(*d)) + 1e-9
        u = d / dl
        hr = B.hand * h * 1.18
        cc = pts[2] + u * hr * 0.5
        n = np.array([-u[1], u[0]])
        hp = np.array([cc - u * hr * 0.7 + n * hr * 0.66, cc + u * hr * 0.2 + n * hr * 0.8,
                       cc + u * hr * 0.95 + n * hr * 0.25, cc + u * hr * 0.8 - n * hr * 0.55,
                       cc - u * hr * 0.0 - n * hr * 0.9, cc - u * hr * 0.7 - n * hr * 0.6])
        from .paint import path as mkpath
        shaded_path(c, mkpath(hp, True, True), skin_, L_, float(n[0]), float(n[1]), hr * 1.6,
                    float(cc[0]), float(cc[1]), a, 0.6, fog)
        out["hand" + k] = cc

    def torso():
        PP = J["spine_pose"]
        from .rig import _spine
        _v0, ang0 = _spine(B, PP, 0.0)
        left, right, mids = [], [], []
        tu = np.array([0.0, -1.0])
        for s_, hw, hd, fo in B.levels:
            sv, ang = _spine(B, PP, max(0.0, s_))
            if s_ < 0:
                sv, ang = np.array([math.sin(ang0), math.cos(ang0), 0.0]) * s_ * B.torso, ang0
            fwd = np.array([math.cos(ang), -math.sin(ang), 0.0])
            c3 = J["pel"] + sv + fwd * fo
            yw = th + tw * clamp(s_)
            cp = V.pt(c3, yw)
            tan = V.pt(c3 + np.array([math.sin(ang), math.cos(ang), 0.0]) * 0.05, yw) - cp
            tu = tan / (float(np.hypot(*tan)) + 1e-9)
            nn = np.array([-tu[1], tu[0]])
            p1 = V.pt(c3 + np.array([0.0, 0.0, hw]), yw) - cp
            p2 = V.pt(c3 + fwd * hd, yw) - cp
            ext = math.hypot(float(p1 @ nn), float(p2 @ nn))
            left.append(cp - nn * ext)
            right.append(cp + nn * ext)
            mids.append((cp, nn, ext))
        Lp, Rp = np.asarray(left), np.asarray(right)
        top_c = (Lp[-1] + Rp[-1]) / 2
        outline = np.vstack([Lp, [top_c + tu * 0.004 * h], Rp[::-1]])
        from .core import spline
        S = spline(outline, 40, closed=True)
        cp, nn, ext = mids[3]
        shaded_path(c, _pp(S), top, L_, float(nn[0]), float(nn[1]), ext * 2.0, float(cp[0]),
                    float(cp[1]), a, 1.0, fog)
        # the hem's shadow and a fold or two: soft darker strokes across the lower body
        cpw, nnw, extw = mids[1]
        q = skia.Path()
        q.moveTo(*(cpw - nnw * extw * 0.9))
        q.quadTo(*(cpw + np.array([0.0, 0.012 * h])), *(cpw + nnw * extw * 0.9))
        c.save()
        c.clipPath(_pp(S), skia.ClipOp.kIntersect, True)
        pnt_ = pnt(atmo(L_, lit(L_, top, -0.9), fog), 0.35 * a, blur=0.01 * h, stroke_w=0.014 * h)
        c.drawPath(q, pnt_)
        c.restore()
        out["torso"] = S
        if look.apron is not None:
            A2 = np.array([mids[1][0] - mids[1][1] * mids[1][2] * 0.75, mids[3][0] - mids[3][1] * mids[3][2] * 0.6,
                           mids[3][0] + mids[3][1] * mids[3][2] * 0.6, mids[1][0] + mids[1][1] * mids[1][2] * 0.75,
                           mids[0][0] + mids[0][1] * mids[0][2] * 0.85 + np.array([0, 0.06 * h]),
                           mids[0][0] - mids[0][1] * mids[0][2] * 0.85 + np.array([0, 0.06 * h])])
            if abs(math.cos(up)) > 0.25 and math.cos(up) > 0:
                shaded_path(c, _pp(A2), look.apron, L_, float(nn[0]), float(nn[1]), ext * 1.6,
                            float(cp[0]), float(cp[1]), a, 0.5, fog)
        if look.collar in ("shirt", "hood", "round"):
            cpn, nnn, extn = mids[-1]
            col = shade(top, 0.06) if look.collar == "shirt" else shade(top, -0.05)
            wdt = extn * (1.6 if look.collar == "hood" else 1.1)
            cl = np.array([cpn - nnn * wdt, cpn + nnn * wdt, cpn + nnn * wdt * 0.6 + np.array([0, 0.02 * h]),
                           cpn - nnn * wdt * 0.6 + np.array([0, 0.02 * h])])
            from .paint import path as mkpath
            shaded_path(c, mkpath(cl, True, True), col, L_, float(nnn[0]), float(nnn[1]), wdt * 2,
                        float(cpn[0]), float(cpn[1]), a, 0.8, fog)

    def skirt():
        PP = J["spine_pose"]
        from .rig import _spine
        _s, hw, hd, _fo = B.levels[1]
        cp = V.pt(J["pel"] + _spine(B, PP, 0.06)[0], th)
        ext = math.hypot(hw * math.cos(th), hd * math.sin(th)) * h * 1.04

        def along(k_, u_):
            hp_, kn_, an_ = V.pt(J["hip" + k_]), V.pt(J["knee" + k_]), V.pt(J["ank" + k_])
            return hp_ + (kn_ - hp_) * u_ if u_ <= 1 else kn_ + (an_ - kn_) * (u_ - 1)
        pl, pr = along("l", look.hem), along("r", look.hem)
        hem = max(pl[1], pr[1])
        xs = (pl[0], pr[0], cp[0] - ext, cp[0] + ext)
        l_, r_ = min(xs) - 0.04 * h, max(xs) + 0.04 * h
        sw = 0.01 * h * P["sway"]
        from .core import spline
        Q = np.array([[cp[0] - ext, cp[1] - 0.01 * h], [l_ - sw, hem], [(l_ + r_) / 2 - sw, hem + 0.012 * h],
                      [r_ - sw, hem], [cp[0] + ext, cp[1] - 0.01 * h]])
        if look.hem > 1.0:
            from .rig import _hull
            kw = B.legw * h * 0.8
            pts = [Q[0], Q[4], Q[2]]
            for k_ in "lr":
                for q in (V.pt(J["knee" + k_]), along(k_, look.hem)):
                    pts += [[q[0] - kw, q[1]], [q[0] + kw, q[1]]]
            pts += [[l_ - sw, hem], [r_ - sw, hem]]
            S = _hull(np.array(pts, dtype=np.float64))
        else:
            S = spline(Q, 30, closed=True)
        shaded_path(c, _pp(S), bottom, L_, 1.0, 0.0, r_ - l_, (l_ + r_) / 2, (cp[1] + hem) / 2, a, 1.0, fog)

    def neck():
        d = J["head"] - J["neck"]
        d = d / (float(np.linalg.norm(d)) + 1e-9)
        n0 = V.pt(J["neck"] - d * 0.01, up)
        n1 = V.pt(J["head"] - d * B.R * 0.6, up)
        tube(c, [n0, n1], B.R * h * 0.62, B.R * h * 0.62, shade(skin, -0.05), L_, a, fog, rim=0.4)

    def head():
        out.update(draw_head(F, look, P, V, J, up, L_, a, fog, seed * 101))

    dl_leg = {k: V.depth(J["hip" + k]) for k in "lr"}
    dl_arm = {k: V.depth((J["sh" + k] + J["wr" + k]) / 2, up) for k in "lr"}
    sides = {"l": 1.0, "r": -1.0}
    behind_arms = sorted((k for k in "lr" if dl_arm[k] < -0.012), key=lambda k: dl_arm[k])
    front_arms = sorted((k for k in "lr" if dl_arm[k] >= -0.012), key=lambda k: dl_arm[k])
    pack_front = look.pack is not None and V.depth(np.array([-0.08, 0.6, 0.0]), up) >= 0
    seq = []
    if props and "behind" in props:
        seq.append(("prop", "behind"))
    seq += [("arm", k) for k in behind_arms]
    seq += [("leg", k) for k in sorted("lr", key=lambda k: dl_leg[k])]
    if look.skirt:
        seq.append(("skirt", None))
    if look.pack is not None and not pack_front:
        seq.append(("pack", None))
    seq += [("neck", None), ("torso", None)]
    if pack_front:
        seq.append(("pack", None))
    seq.append(("head", None))
    seq += [("arm", k) for k in front_arms]
    if props and "front" in props:
        seq.append(("prop", "front"))
    for kind, k in seq:
        if kind != "prop" and not want(kind + ("_" + k if k else "")):
            continue
        if kind == "leg":
            leg(k, sides[k])
        elif kind == "arm":
            arm(k, sides[k])
            if props and "hand_" + k in props:
                props["hand_" + k](out)
        elif kind == "skirt":
            skirt()
        elif kind == "torso":
            torso()
        elif kind == "neck":
            neck()
        elif kind == "head":
            head()
        elif kind == "pack":
            _pack(c, look, J, V, up, h, L_, a, fog)
        elif kind == "prop":
            props[k](out)
    return out


def _own_light(L: Light) -> Light:
    """The child self's own summer light: warm and clear wherever he stands."""
    from dataclasses import replace
    return replace(L, key=(1.14, 1.04, 0.86), amb=(0.62, 0.62, 0.74), rim=hexc("#FFE2A8"), rim_k=0.55,
                   haze=L.haze)


def _shoe(c, J, k, P, V, B, h, col, L, a, fog, look):
    """A small rigid shoe in 3-D: the hull of points round the heel-toe line, projected."""
    from .rig import _hull
    heel3, toe3 = J["heel" + k], J["toe" + k]
    p = P[k + "a"]
    upv = np.array([-math.sin(p), math.cos(p), 0.0])
    lat = np.array([0.0, 0.0, 1.0])
    wf = B.legw * (0.64 if look.shorts else 0.68)
    pts3 = []
    for s_, top_h, wk in ((0.0, 0.9, 0.8), (0.12, 1.55, 0.95), (0.4, 1.7, 1.0), (0.7, 1.05, 1.0),
                          (0.92, 0.7, 0.85), (1.0, 0.45, 0.6)):
        base = heel3 + (toe3 - heel3) * s_
        for sg in (-1.0, 1.0):
            pts3.append(base + lat * sg * wf * wk)
            pts3.append(base + lat * sg * wf * wk * 0.8 + upv * B.ankle * top_h)
    S = _hull(V.pts(pts3))
    from .core import spline
    S = spline(S, max(18, 3 * len(S)), closed=True)
    mid = S.mean(axis=0)
    shaded_path(c, _pp(S), col, L, 0.0, -1.0, B.ankle * h * 2.0, float(mid[0]), float(mid[1]), a, 0.7, fog)
    # the sole: a lighter thin band under it
    sole = V.pts([heel3 + lat * 0.0, toe3])
    from .paint import stroke
    stroke(c, sole + np.array([0.0, B.ankle * h * 0.15]), B.ankle * h * 0.5, shade(col, 0.25, 0.6), 0.6 * a)


def _pack(c, look, J, V, up, h, L, a, fog):
    """A school backpack on the back, or a bedroll strapped across the shoulders."""
    from .core import spline
    B = build_of(look)
    col = look.pack
    if look.pack_style == "roll":
        r3 = J["pel"] + (J["chest"] - J["pel"]) * 1.02 + np.array([-B.levels[3][2] - 0.05, 0.0, 0.0])
        cc = V.pt(r3, up)
        ext = math.hypot(0.13 * math.cos(up), 0.05 * math.sin(up)) * h + 0.035 * h
        rr = 0.034 * h
        S = spline(np.array([cc + (-ext, -rr), cc + (ext, -rr), cc + (ext + rr * 0.6, 0.0), cc + (ext, rr),
                             cc + (-ext, rr), cc + (-ext - rr * 0.6, 0.0)]), 28, closed=True)
        shaded_path(c, _pp(S), col, L, 0.0, -1.0, rr * 2, float(cc[0]), float(cc[1]), a, 0.8, fog)
        return
    c3 = J["pel"] + (J["chest"] - J["pel"]) * 0.72 + np.array([-B.levels[3][2] - 0.035, 0.0, 0.0])
    cc = V.pt(c3, up)
    ext = math.hypot(0.075 * math.cos(up), 0.045 * math.sin(up)) * h
    hh = B.torso * 0.36 * h
    Q = np.array([cc + (-ext, -hh), cc + (ext, -hh), cc + (ext * 1.08, hh), cc + (-ext * 1.08, hh)])
    from .paint import path as mkpath
    shaded_path(c, mkpath(Q, True, True), col, L, 1.0, 0.0, ext * 2, float(cc[0]), float(cc[1]), a, 1.0, fog)
    # its flap
    F2 = np.array([cc + (-ext * 0.9, -hh * 0.9), cc + (ext * 0.9, -hh * 0.9), cc + (ext * 0.95, -hh * 0.1),
                   cc + (-ext * 0.95, -hh * 0.1)])
    shaded_path(c, mkpath(F2, True, True), shade(col, 0.05), L, 1.0, 0.0, ext * 2, float(cc[0]),
                float(cc[1]) - hh * 0.5, a, 0.6, fog)


def _joints(V, J, B, h, up) -> dict:
    """Every joint of the solved pose in world units, before any painting."""
    out = {"R": B.R * h, "h": h}
    for k in "lr":
        sh, el, wr = V.pts([J["sh" + k], J["elb" + k], J["wr" + k]], up)
        d = wr - el
        u = d / (float(np.hypot(*d)) + 1e-9)
        out["hand" + k] = wr + u * B.hand * h * 0.55
        out["wr" + k], out["elb" + k], out["sh" + k] = wr, el, sh
        out["knee" + k] = V.pt(J["knee" + k])
        out["ank" + k] = V.pt(J["ank" + k])
        out["foot" + k] = V.pt((J["heel" + k] + J["toe" + k]) / 2)
        out["toe" + k] = V.pt(J["toe" + k])
        out["hip" + k] = V.pt(J["hip" + k])
    for k in ("chest", "neck", "head", "waist"):
        out[k] = V.pt(J[k], up)
    out["pel"] = V.pt(J["pel"])
    out["top"] = out["head"] - np.array([0.0, B.R * h])
    return out
