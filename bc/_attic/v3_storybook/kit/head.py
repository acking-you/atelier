"""bc.kit.head: the painted head. A round head shaded like a ball in the place's light, a
small face (dark eyes with a catch light, short brows, a small mouth, ears, blush) placed on the
sphere and seen at the head's turn, the hair as a painted cap on that sphere bounded by its hairline
(so it reads at every turn: from behind the head is all hair), hats and glasses.

Head space: f the way the face looks, u up, l to the figure's left, units of the head radius. The
head is turned by its yaw (the body's yaw + twist + hy), nodded by hp (+ down) and tilted by hr.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import TAU, clamp, ellipse, hexc, lerp, mix, shade, smooth, spline
from .light import Light, atmo, lit

__all__ = ["draw_head", "HAIR", "straw_hat", "grad_cap", "Head"]

_E = 0.10
_CE, _SE = math.cos(_E), math.sin(_E)
_HAT_E = 0.24                      # hats are seen a little more from above: a brim reads as a brim
_CAP_E = 0.2                       # a mortarboard less so, or its board stands up like a slab

# hairline elevation (radians above the head's equator) at |azimuth| 0 (the brow), 0.9 (the
# temple), 1.6 (over the ear), 2.4 and pi (the nape); shell: the hair's radius; fringe: how jagged
HAIR = {
    "boy": dict(e=(0.40, 0.22, 0.06, -0.62, -1.12), shell=1.075, fringe=0.07, flare=0.0),
    "short": dict(e=(0.46, 0.26, 0.10, -0.60, -1.08), shell=1.065, fringe=0.04, flare=0.0),
    "parted": dict(e=(0.40, 0.18, 0.02, -0.64, -1.12), shell=1.08, fringe=0.0, flare=0.0, part=0.5),
    "buzz": dict(e=(0.58, 0.36, 0.16, -0.50, -0.98), shell=1.035, fringe=0.0, flare=0.0),
    "grandma": dict(e=(0.50, 0.30, 0.06, -0.50, -0.92), shell=1.06, fringe=0.0, flare=0.0, bun=1.0, part=0.0),
    "mom": dict(e=(0.44, 0.18, -0.30, -0.95, -1.35), shell=1.085, fringe=0.0, flare=0.04, long=1.0, part=0.4),
    "bob": dict(e=(0.16, -0.05, -0.62, -0.85, -1.05), shell=1.10, fringe=0.03, flare=0.13, curtain=0.8),
    "pony": dict(e=(0.44, 0.2, -0.05, -0.62, -1.08), shell=1.07, fringe=0.0, flare=0.0, pony=1.0, part=0.3),
    "curly": dict(e=(0.36, 0.16, 0.0, -0.64, -1.12), shell=1.13, fringe=0.0, flare=0.0, curly=1.0),
}


class Head:
    """Head space -> world for one head."""

    def __init__(self, cx, cy, R, yaw, pitch, roll):
        self.cx, self.cy, self.R = cx, cy, R
        self.yaw, self.pitch, self.roll = yaw, pitch, roll

    def rot(self, f, u, l):
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        f, u = f * cp + u * sp, u * cp - f * sp
        cr, sr = math.cos(self.roll), math.sin(self.roll)
        l, u = l * cr - u * sr, u * cr + l * sr
        return f, u, l

    def proj(self, f, u, l, elev=_E):
        """Head-space points (arrays) -> (world x, world y, depth toward us)."""
        f, u, l = self.rot(np.asarray(f, float), np.asarray(u, float), np.asarray(l, float))
        th = self.yaw
        X = f * math.sin(th) + l * math.cos(th)
        D = f * math.cos(th) - l * math.sin(th)
        ce, se = math.cos(elev), math.sin(elev)
        Y = -u * ce + D * se
        return self.cx + X * self.R, self.cy + Y * self.R, D * ce + u * se

    def sph(self, az, el, r=1.0, elev=_E):
        az, el = np.asarray(az, float), np.asarray(el, float)
        return self.proj(r * np.cos(el) * np.cos(az), r * np.sin(el), r * np.cos(el) * np.sin(az), elev)


def _hairline(style: dict, az):
    """Hairline elevation at azimuths az (radians, 0 the brow, + toward the figure's left)."""
    e = style["e"]
    a = np.abs((np.asarray(az) + math.pi) % TAU - math.pi)
    v = np.interp(a, [0.0, 0.9, 1.6, 2.4, math.pi], e)
    fr = style.get("fringe", 0.0)
    if fr > 0:
        saw = np.abs(((np.asarray(az) * 5.2 / math.pi + 0.35) % 1.0) - 0.5) * 2.0 - 0.5
        v = v - fr * saw * smooth((1.05 - a) / 0.4)
    part = style.get("part", None)
    if part is not None and part > 0:
        v = v + 0.12 * np.exp(-((np.asarray(az) - part) / 0.1) ** 2)
    return v


def _cap(Hd: Head, style: dict):
    """The visible part of the hair cap as a closed world polygon (or None)."""
    n = 160
    az = np.linspace(-math.pi, math.pi, n, endpoint=False)
    el = _hairline(style, az)
    sh = style["shell"]
    X, Y, D = Hd.sph(az, el, sh * 0.985)
    vis = D > 0
    if vis.all() or not vis.any():
        if not vis.any():
            # the hairline is all behind: the hair covers the whole of the head we see
            return _rim(Hd, style, 0.0, TAU, full=True)
        return np.stack([X, Y], 1)
    # the crossings of the hairline through the outline (depth 0), in order round the hairline
    idx = np.nonzero(vis != np.roll(vis, -1))[0]
    pts = []
    for i in idx:
        j = (i + 1) % n
        w = D[i] / (D[i] - D[j])
        pts.append((i, j, X[i] + (X[j] - X[i]) * w, Y[i] + (Y[j] - Y[i]) * w, vis[j]))
    # take the longest visible run (a hairline seen from a level camera crosses the outline twice)
    runs = []
    for k, (i, j, x0, y0, enter) in enumerate(pts):
        if not enter:
            continue
        nxt = pts[(k + 1) % len(pts)]
        seq = []
        m = j
        while True:
            seq.append(m)
            if m == nxt[0]:
                break
            m = (m + 1) % n
        runs.append(((x0, y0), seq, (nxt[2], nxt[3])))
    if not runs:
        return None
    start, seq, end = max(runs, key=lambda r: len(r[1]))
    front = np.vstack([[start], np.stack([X[seq], Y[seq]], 1), [end]])
    # back over the top from the end of the visible hairline to its start, along the outline
    a_end = math.atan2(end[1] - Hd.cy, end[0] - Hd.cx)
    a_start = math.atan2(start[1] - Hd.cy, start[0] - Hd.cx)
    top = _crown_angle(Hd)

    def through_top(a0, a1, sgn):
        span = ((a1 - a0) * sgn) % TAU
        t = ((top - a0) * sgn) % TAU
        return t <= span
    sgn = 1.0 if through_top(a_end, a_start, 1.0) else -1.0
    span = ((a_start - a_end) * sgn) % TAU
    rim = _rim(Hd, style, a_end, a_end + sgn * span)
    return np.vstack([front, rim])


def _crown_angle(Hd: Head) -> float:
    """The screen angle (y down) from the head's centre toward its crown: straight up unless the
    head is nodded far over (a figure lying down)."""
    x, y, _d = Hd.proj(0.0, 1.0, 0.0)
    dx, dy = float(x) - Hd.cx, float(y) - Hd.cy
    if math.hypot(dx, dy) < 0.25 * Hd.R:
        return -math.pi / 2
    return math.atan2(dy, dx)


def _rim(Hd: Head, style: dict, a0: float, a1: float, full: bool = False):
    """The hair's outline in the picture between screen angles a0 and a1 (y down)."""
    n = max(8, int(abs(a1 - a0) / TAU * 72))
    a = np.linspace(a0, a1, n)
    sh = style["shell"]
    fl = style.get("flare", 0.0)
    down = -np.cos(a - _crown_angle(Hd))               # +1 at the bottom of the head
    r = sh + fl * smooth((down + 0.1) / 0.8)
    if style.get("curly", 0.0):
        r = r + 0.05 * np.abs(np.sin(a * 6.5))
    return np.stack([Hd.cx + np.cos(a) * r * Hd.R, Hd.cy + np.sin(a) * r * Hd.R], 1)




def _sk(col, a=1.0):
    from .core import sk
    return sk(col, clamp(a))


def _pp(P, closed=True) -> skia.Path:
    pa = skia.Path()
    pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], closed)
    return pa


def _ball(c, cx, cy, rx, ry, base, L: Light, a, fogd, rim=1.0, path=None, soft=0.0):
    """Fill an ellipse (or a path inside it) as a lit ball: the light's side bright, a soft core
    shadow away from it, a rim of light on the edge."""
    lx, ly = L.side, -(0.3 + 0.7 * L.height)
    n = math.hypot(lx, ly) or 1.0
    lx, ly = lx / n, ly / n
    hi = atmo(L, lit(L, base, 0.95), fogd)
    mid = atmo(L, lit(L, base, 0.25), fogd)
    lo = atmo(L, lit(L, base, -0.7), fogd)
    r = max(rx, ry)
    pa = path
    if pa is None:
        pa = skia.Path()
        pa.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    sh = skia.GradientShader.MakeRadial(skia.Point(cx + lx * r * 0.45, cy + ly * r * 0.45), r * 1.75,
                                        [_sk(hi, a), _sk(mid, a), _sk(lo, a), _sk(shade(lo, -0.04), a)],
                                        [0.0, 0.42, 0.85, 1.0])
    p = skia.Paint(AntiAlias=True, Shader=sh)
    if soft > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, soft))
    c.drawPath(pa, p)
    if rim > 0 and L.rim_k > 0.01:
        rc = atmo(L, mix(L.rim, (1, 1, 1), 0.2), fogd)
        rs = skia.GradientShader.MakeRadial(skia.Point(cx - lx * r * 0.25, cy - ly * r * 0.25), r * 1.28,
                                            [_sk(rc, 0.0), _sk(rc, 0.0), _sk(rc, 0.8 * a * L.rim_k * rim)],
                                            [0.0, 0.82, 1.0])
        c.drawPath(pa, skia.Paint(AntiAlias=True, Shader=rs, BlendMode=skia.BlendMode.kScreen))


def _flat(c, P, col, a, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=_sk(col, a))
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawPath(_pp(P), p)


def _stroke(c, P, w, col, a, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color=_sk(col, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawPath(_pp(P, False), p)


def straw_hat(c, cx, cy, R, yaw, L: Light, pitch=0.0, roll=0.0, a=1.0, fogd=0.0, col=None,
              band=hexc("#C8553D")):
    """His straw hat, R the head radius it fits; (cx, cy) the head centre it sits on."""
    col = col or hexc("#E9C46A")
    Hd = Head(cx, cy, R, yaw, pitch, roll)
    az = np.linspace(0, TAU, 49)
    bx, by, bd = Hd.proj(np.cos(az) * 1.5, np.full_like(az, 0.52), np.sin(az) * 1.5, _HAT_E)
    brim = np.stack([bx, by], 1)
    cxp, cyp, _ = Hd.proj(0.0, 0.52, 0.0, _HAT_E)
    tx, ty, _ = Hd.proj(0.0, 1.3, 0.0, _HAT_E)
    ang = math.atan2(ty - cyp, tx - cxp)
    hgt = math.hypot(tx - cxp, ty - cyp)
    dome = []
    for u in np.linspace(0, math.pi, 21):
        rr = 0.9 * R
        x = -math.cos(u) * rr
        y = -math.sin(u) ** 0.8 * hgt
        dome.append((cxp + x * math.cos(ang + math.pi / 2) - y * math.cos(ang),
                     cyp + x * math.sin(ang + math.pi / 2) - y * math.sin(ang)))
    dome = np.asarray(dome)
    # the brim: lit from above, its far half (behind the crown) a little darker
    hi = atmo(L, lit(L, col, 0.95), fogd)
    lo = atmo(L, lit(L, col, -0.3), fogd)
    sh = skia.GradientShader.MakeLinear([skia.Point(float(brim[:, 0].min()), float(cyp)),
                                         skia.Point(float(brim[:, 0].max()), float(cyp))],
                                        [_sk(hi if L.side < 0 else lo, a), _sk(mix(hi, lo, 0.5), a),
                                         _sk(lo if L.side < 0 else hi, a)], [0.0, 0.5, 1.0])
    c.drawPath(_pp(brim), skia.Paint(AntiAlias=True, Shader=sh))
    # straw weave: a few concentric soft rings on the brim
    for k_ in (1.25, 0.95):
        rx_, ry_, _ = Hd.proj(np.cos(az) * k_, np.full_like(az, 0.52), np.sin(az) * k_, _HAT_E)
        _stroke(c, np.stack([rx_, ry_], 1), R * 0.05, shade(col, -0.18), 0.28 * a, blur=R * 0.02)
    # the brim's shadow on the head's top half, then the crown
    crown = np.vstack([dome, dome[:1]])
    _ball(c, cxp, cyp - hgt * 0.45, 0.9 * R, hgt * 0.6, col, L, a, fogd, 0.8, path=_pp(crown))
    # the band round the crown's foot
    base = dome[[0, -1]]
    mid = (base[0] + base[1]) / 2
    lift = (dome[10] - mid) * 0.24
    bl = np.array([base[0] + lift * 0.4, mid + lift * 1.0, base[1] + lift * 0.4])
    _stroke(c, spline(bl, 10), max(1.0, R * 0.16), atmo(L, lit(L, band, 0.4), fogd), 0.95 * a)
    return np.array([cxp, cyp]), dome


def grad_cap(c, Hd: Head, L: Light, a=1.0, fogd=0.0, col=None, t=0.0, seed=0) -> None:
    """A mortarboard: a dark skull cap and the square board over it, its gold tassel."""
    col = col or hexc("#2B2A33")
    az = np.linspace(-math.pi, math.pi, 41)
    X, Y, _D = Hd.sph(az, np.full_like(az, 0.42), 1.06, _HAT_E)
    tx, ty, _ = Hd.proj(0.0, 1.12, 0.0, _HAT_E)
    dome = np.vstack([np.stack([X, Y], 1)[np.argsort(X)], [[tx, ty]]])
    from .rig import _hull
    D = _hull(dome)
    _ball(c, Hd.cx, Hd.cy - Hd.R * 0.6, Hd.R, Hd.R * 0.6, col, L, a, fogd, 0.6, path=_pp(D))
    hd = 1.75
    cs = [(hd, 0.0), (0.0, hd), (-hd, 0.0), (0.0, -hd)]
    bx, by, _ = Hd.proj(np.array([q[0] for q in cs]), np.full(4, 1.1), np.array([q[1] for q in cs]), _CAP_E)
    board = np.stack([bx, by], 1)
    _flat(c, board + (0.0, 0.1 * Hd.R), atmo(L, lit(L, col, -0.8), fogd), a)
    _ball(c, float(board[:, 0].mean()), float(board[:, 1].mean()), Hd.R * 1.6, Hd.R * 0.4, shade(col, 0.06), L,
          a, fogd, 0.7, path=_pp(board))
    tx, ty, _ = Hd.proj(0.0, 1.1, 0.0, _CAP_E)
    fwd = (hd, 0.0, -hd, 0.0)
    score = [abs(bx[i] - Hd.cx) / Hd.R - 1.5 * max(0.0, fwd[i]) / hd - 0.2 * fwd[i] / hd + 0.01 * (i == 3)
             for i in range(4)]
    k = int(np.argmax(score))
    sw = 0.15 * math.sin(t * 2.3 + seed)
    cx_, cy_ = board[k]
    tl = np.array([[tx, ty], [(cx_ + tx) / 2, (cy_ + ty) / 2], [cx_ + sw * Hd.R * 0.3, cy_ + 0.05 * Hd.R],
                   [cx_ + sw * Hd.R, cy_ + 0.85 * Hd.R]])
    gold = atmo(L, lit(L, hexc("#E2B84A"), 0.8), fogd)
    _stroke(c, tl, max(1.0, Hd.R * 0.09), gold, 0.95 * a)


def draw_head(F, look, P, V, J, up_yaw, L: Light, a, fogd, sd) -> dict:
    from .rig import build_of
    c = F.c
    B = build_of(look)
    h = V.h
    R = B.R * h
    cc = V.pt(J["head"], up_yaw)
    Hd = Head(float(cc[0]), float(cc[1]), R, up_yaw + P["hy"], P["hp"] + P["hpd"], P["hr"])
    st = HAIR.get(look.style, HAIR["short"])
    skin, hair = look.skin, look.hair
    sway = P["sway"]
    out = {}
    side_x = math.sin(Hd.yaw)
    back_shift = -side_x * 0.32
    hair_hi = atmo(L, mix(lit(L, hair, 1.0), L.rim, 0.18), fogd)

    # ---- hair behind the head: a bun, long hair, a bob's curtain, a ponytail
    pieces_behind = []
    if st.get("long"):
        k = st["long"]
        w = 1.25 - 0.25 * abs(side_x)
        cxb = Hd.cx + (back_shift * 1.2 - sway * 0.08 * side_x) * R
        P0 = np.array([[cxb - w * R, Hd.cy - 0.1 * R], [cxb - (w + 0.08) * R, Hd.cy + (0.9 + 0.9 * k) * R],
                       [cxb - 0.2 * R, Hd.cy + (1.15 + 0.95 * k) * R], [cxb + 0.25 * R, Hd.cy + (1.1 + 0.95 * k) * R],
                       [cxb + (w + 0.08) * R, Hd.cy + (0.9 + 0.9 * k) * R], [cxb + w * R, Hd.cy - 0.1 * R],
                       [cxb, Hd.cy - 1.0 * R]])
        pieces_behind.append(spline(P0, 36, closed=True))
    if st.get("curtain"):
        k = st["curtain"]
        w = 1.17 - 0.12 * abs(side_x)
        cxb = Hd.cx + back_shift * 0.75 * R
        P0 = np.array([[cxb - w * R, Hd.cy - 0.2 * R], [cxb - (w + 0.06) * R, Hd.cy + 0.55 * k * R],
                       [cxb - 0.85 * R, Hd.cy + 0.86 * k * R], [cxb, Hd.cy + 0.9 * k * R],
                       [cxb + 0.85 * R, Hd.cy + 0.86 * k * R], [cxb + (w + 0.06) * R, Hd.cy + 0.55 * k * R],
                       [cxb + w * R, Hd.cy - 0.2 * R], [cxb, Hd.cy - 1.0 * R]])
        pieces_behind.append(spline(P0, 36, closed=True))
    bun = None
    if st.get("bun"):
        bx, by, bd = Hd.sph(math.pi, 0.62, 1.22)
        bun = (float(bx), float(by), float(bd))
        if bd < 0:
            pieces_behind.append(ellipse(bun[0], bun[1], 0.42 * R, 0.38 * R, 28))
    if st.get("pony"):
        bx, by, bd = Hd.sph(math.pi, 0.2, 1.1)
        tail = np.array([[bx, by], [bx - side_x * 0.35 * R, by + 0.5 * R],
                         [bx - side_x * 0.25 * R - sway * 0.2 * R, by + 1.2 * R]])
        pieces_behind.append(_tail_shape(spline(tail, 10), 0.32 * R, 0.1 * R))
    for Pb in pieces_behind:
        m = Pb.mean(axis=0)
        _ball(c, float(m[0]), float(m[1]), R * 1.2, R * 1.3, shade(hair, -0.03), L, a, fogd, 0.6, path=_pp(Pb))

    # ---- ears on the far side, then the head
    ears = []
    for side in (1.0, -1.0):
        ex, ey, ed = Hd.sph(side * 1.52, -0.12, 0.98)
        ears.append((side, float(ex), float(ey), float(ed)))
    for side, ex, ey, ed in ears:
        if -0.25 <= ed < 0.3:
            d = np.array([ex - Hd.cx, ey - Hd.cy])
            dn = float(np.hypot(*d)) + 1e-9
            p = np.array([Hd.cx, Hd.cy]) + d / dn * R * 0.97
            _ball(c, float(p[0]), float(p[1]), 0.17 * R, 0.25 * R, shade(skin, -0.03), L, a, fogd, 0.5)
    _ball(c, Hd.cx, Hd.cy, R * 0.97, R, skin, L, a, fogd)
    for side, ex, ey, ed in ears:
        if ed >= 0.3:
            fx = clamp((1.0 - ed) * 1.6, 0.35, 1.0)
            _ball(c, ex, ey, 0.15 * R * fx, 0.24 * R, shade(skin, -0.02), L, a, fogd, 0.4)
            _flat(c, ellipse(ex, ey, 0.06 * R * fx, 0.12 * R, 12), atmo(L, lit(L, shade(skin, -0.12), -0.4), fogd),
                  0.6 * a, blur=R * 0.03)

    # ---- the face
    g = clamp((look.heads - 4.0) / 2.6)
    eye_el = lerp(-0.08, 0.0, g)
    er = R * lerp(0.12, 0.085, g)
    face_d = float(Hd.sph(0.0, -0.1, 1.0)[2])
    eyes = []
    for side in (1.0, -1.0):
        ex, ey, ed = Hd.sph(side * 0.42, eye_el, 1.0)
        eyes.append((side, float(ex), float(ey), float(ed)))
    gx, gy = P["gaze"]
    shut = clamp(1.0 - P["eye"] + P["blink"])
    joy = P["joy"]
    ink = atmo(L, hexc("#2A2026"), fogd * 0.6)
    bl = look.blush + P["blush"]
    if bl > 0.01:
        for side in (1.0, -1.0):
            cx_, cy_, cd = Hd.sph(side * 0.7, -0.3, 1.0)
            if cd > 0.2:
                E = ellipse(float(cx_), float(cy_), 0.22 * R * clamp(cd, 0.4, 1.0), 0.13 * R, 16)
                _flat(c, E, hexc("#F09A8A"), 0.5 * clamp(bl) * smooth((cd - 0.2) / 0.2) * a, blur=R * 0.08)
    for side, ex, ey, ed in eyes:
        if ed < 0.12:
            continue
        fade = smooth((ed - 0.12) / 0.2) * a
        fx = clamp(ed, 0.35, 1.0)
        px = ex + gx * er * 0.5 * fx
        py = ey - gy * er * 0.4
        if shut > 0.55 or joy > 0.6:
            k = 1.0 if joy > 0.6 else -0.5
            arcp = np.array([[px - er * 1.2 * fx, py + 0.15 * er * k], [px, py - 0.85 * er * k],
                             [px + er * 1.2 * fx, py + 0.15 * er * k]])
            _stroke(c, spline(arcp, 9), max(0.8, er * 0.42), ink, 0.92 * fade)
        else:
            ry = er * (1.15 - 0.9 * shut / 0.55) * (1.0 - 0.25 * joy)
            E = ellipse(px, py, er * fx * 0.88, max(er * 0.25, ry), 18)
            _flat(c, E, ink, fade)
            _flat(c, ellipse(px - er * 0.28 * fx, py - ry * 0.38, er * 0.3, er * 0.3, 10), hexc("#FFFDF6"),
                  0.95 * fade)
        bx, by, bd = Hd.sph(side * 0.42, eye_el + 0.38 + 0.06 * max(0, P["brow"]), 1.0)
        if bd > 0.15:
            tilt = P["brow"] * 0.35
            inner = -side * math.cos(Hd.yaw)
            dx = er * 1.2 * clamp(bd, 0.4, 1.0)
            sgn = 1 if inner < 0 else -1
            q = np.array([[bx - dx, by + tilt * er * sgn], [bx + dx, by - tilt * er * sgn]])
            _stroke(c, q, max(0.7, er * 0.32), atmo(L, lit(L, hair, -0.2), fogd), 0.8 * smooth((bd - 0.15) / 0.2) * a)
    nx, ny, nd = Hd.sph(0.0, -0.22, 1.0)
    if 0.05 < nd < 0.95:
        _flat(c, ellipse(float(nx) + math.sin(Hd.yaw) * 0.05 * R, float(ny) + 0.04 * R, 0.07 * R, 0.05 * R, 10),
              atmo(L, lit(L, shade(skin, -0.12), -0.6), fogd), 0.55 * a, blur=R * 0.03)
    mx, my, md = Hd.sph(0.0, lerp(-0.44, -0.48, g), 1.0)
    if md > 0.1:
        fade = smooth((md - 0.1) / 0.2) * a
        fx = clamp(md, 0.4, 1.0)
        mw = R * 0.18 * fx * (1.0 + 0.3 * max(0.0, P["mouth"]))
        cur = P["mouth"] * R * 0.1
        if P["mopen"] > 0.15:
            oh = R * 0.16 * P["mopen"]
            M = np.array([[mx - mw, my - cur * 0.3], [mx, my + cur * 0.4 - oh * 0.2], [mx + mw, my - cur * 0.3],
                          [mx + mw * 0.5, my + oh], [mx - mw * 0.5, my + oh]])
            _flat(c, spline(M, 20, closed=True), atmo(L, hexc("#8E3B3E"), fogd), fade)
        else:
            M = np.array([[mx - mw, my - cur], [mx, my + cur], [mx + mw, my - cur]])
            _stroke(c, spline(M, 10), max(0.7, R * 0.06), atmo(L, hexc("#7A3A38"), fogd), 0.85 * fade)

    # ---- the hair cap: shaded like the head, darker, with a few lit strands on the light's side
    capP = _cap(Hd, st)
    if capP is not None and len(capP) > 3:
        Cs = np.vstack([capP, capP[:1]])
        cpath = _pp(Cs)
        _ball(c, Hd.cx, Hd.cy - R * 0.25, R * 1.05, R * 0.95, hair, L, a, fogd, 1.0, path=cpath)
        c.save()
        c.clipPath(cpath, skia.ClipOp.kIntersect, True)
        lx = 1.0 if L.side >= 0 else -1.0
        for i in range(5):
            u = (i + 0.5) / 5
            sx_ = Hd.cx + (u - 0.5) * 1.6 * R + lx * 0.25 * R
            q = np.array([[sx_ - 0.1 * R, Hd.cy - 1.05 * R], [sx_ + lx * 0.12 * R, Hd.cy - 0.6 * R],
                          [sx_ + lx * 0.3 * R, Hd.cy - 0.15 * R]])
            _stroke(c, spline(q, 8), R * 0.07, hair_hi, 0.22 * a * (0.5 + 0.5 * math.sin(i * 2.1 + 1)), blur=R * 0.04)
        c.restore()
    if bun is not None and bun[2] >= 0:
        _ball(c, bun[0], bun[1], 0.42 * R, 0.38 * R, hair, L, a, fogd, 0.8)
    if look.cowlick:
        bx, by, bd = Hd.sph(-0.35, 1.2, st["shell"] * 0.98)
        s = 1.0 if side_x >= 0 else -1.0
        if abs(side_x) < 0.3:
            s = 1.0
        sw = clamp(sway, -1.2, 1.2)
        q = np.array([[bx, by], [bx + s * 0.05 * R - sw * 0.1 * R, by - 0.35 * R],
                      [bx + s * 0.28 * R - sw * 0.25 * R, by - 0.52 * R], [bx + s * 0.4 * R - sw * 0.35 * R, by - 0.38 * R]])
        _stroke(c, spline(q, 14), max(0.8, R * 0.11), atmo(L, lit(L, hair, 0.3), fogd), 0.95 * a)
    if look.glasses:
        lens = []
        for side, ex, ey, ed in eyes:
            if ed < 0.02:
                continue
            fx = clamp(ed, 0.25, 1.0)
            E = ellipse(ex, ey + 0.02 * R, 0.25 * R * fx, 0.22 * R, 22)
            _flat(c, E, mix(L.sky[2], (1, 1, 1), 0.5), 0.12 * a)
            _stroke(c, E, max(0.6, R * 0.05), ink, 0.75 * a)
            lens.append((ex, ey, fx, side, ed))
        if len(lens) == 2:
            l0, l1 = lens
            o = 1.0 if l1[0] > l0[0] else -1.0
            _stroke(c, np.array([[l0[0] + o * 0.25 * R * l0[2], l0[1]], [l1[0] - o * 0.25 * R * l1[2], l1[1]]]),
                    max(0.6, R * 0.045), ink, 0.75 * a)
        for side, ex, ey, ed in ears:
            if ed >= 0.3 and lens:
                ln = min(lens, key=lambda q: abs(q[0] - ex))
                o = 1.0 if ex > ln[0] else -1.0
                _stroke(c, np.array([[ln[0] + o * 0.25 * R * ln[2], ln[1] - 0.02 * R], [ex, ey - 0.12 * R]]),
                        max(0.6, R * 0.045), ink, 0.7 * a)
    if look.hat == "straw" and P["hat"] > 0.5:
        straw_hat(c, Hd.cx, Hd.cy, R, Hd.yaw, L, Hd.pitch, Hd.roll, a, fogd)
    elif look.hat == "grad" and P["hat"] > 0.5:
        grad_cap(c, Hd, L, a, fogd, t=F.t, seed=sd)
    out["face"] = face_d
    out["head_c"] = np.array([Hd.cx, Hd.cy])
    return out


def _tail_shape(C, w0, w1):
    d = np.gradient(C, axis=0)
    ln = np.hypot(d[:, 0], d[:, 1]) + 1e-9
    nrm = np.stack([-d[:, 1] / ln, d[:, 0] / ln], 1)
    w = np.linspace(w0, w1, len(C))[:, None]
    return np.vstack([C + nrm * w, (C - nrm * w)[::-1], (C + nrm * w)[:1]])
