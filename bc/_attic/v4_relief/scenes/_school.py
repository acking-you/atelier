"""Sets, props and helpers of the county school and the station (P14 to P23, bc/STORY_v4.md).

Everything here paints into a Relief (cached with F.relief) or draws live on the frame; the shots
in p2_school.py and p3_station.py place them. No letters or numerals anywhere: boards, the
calendar and papers carry abstract marks.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.kit import props
from bc.kit.build import wall_texture as wall_texture_
from bc.kit.cast import HEIGHT, crowd_look, him
from bc.kit.core import TAU, clamp, hexc, lerp, mix, rnd, shade, sk, smooth
from bc.kit.figure import ELEV, Pose, build_of, figure, hand_at, solve
from bc.kit.paint import ADD, SCREEN, glow
from bc.kit.relief import Relief

TRACK = hexc("#4F74B4")
WHITE = hexc("#F2F0E8")

T13 = him(13, pack=True)                     # off the bus: the bedroll on his back
T13N = replace(him(13), name="teen13n", shoes=hexc("#DCD8CC"))     # in the dorm, in socks
T17 = him(17)
# at the train: ordinary clothes, a pale shirt and dark trousers
T18 = replace(him(17), name="teen18", heads=4.65, top=hexc("#E9E3D3"), bottom=hexc("#3A4862"), stripe=None,
              shoes=hexc("#5E4A3C"))
H13, H17, H18 = HEIGHT["teen13"], HEIGHT["teen17"], HEIGHT["teen17"] + 2.0
HP13, HP17 = HEIGHT["pal13"], HEIGHT["pal17"]


def classmate(i: int, young: bool = False):
    """A classmate in the school's tracksuit (i picks face, hair and build)."""
    lk = crowd_look(i + 40, tops=("#4F74B4",), bottoms=("#4F74B4",), heads=4.05 if young else 4.45,
                    stripe=WHITE)
    return replace(lk, name=f"class{i}", shoes=hexc("#ECEAE2"), skirt=False, glasses=rnd(i, 9) < 0.35,
                   blush=0.35)


# ---------------------------------------------------------------------------------------------
# figures off their feet
# ---------------------------------------------------------------------------------------------
def _proj(look, P, h: float, key: str) -> tuple:
    """Joint `key` of pose P in the figure's picture units (origin the ground point)."""
    J3 = solve(look, P)
    yaw = P["yaw"]
    sy, cy = math.sin(yaw), math.cos(yaw)
    f, u, l = J3[key]
    d = f * cy - l * sy
    return (f * sy + l * cy) * h, (-u + d * ELEV) * h


def joint(x: float, y: float, h: float, P, look, key: str) -> np.ndarray:
    """Where joint key of a figure standing at (x, y) is, without painting it."""
    px, py = _proj(look, P, h, key)
    return np.array([x + px, y + py])


def turned(F, x: float, y: float, h: float, P, look, ang: float, pivot: str = "pel", light=None, **kw) -> dict:
    """A figure turned by ang (radians, + clockwise) about its joint `pivot`, which lands at world
    (x, y): lying down is ang = -pi/2 (head to the left) with the standing pose. The light is
    turned against it so that the figure is lit from where the room's light is."""
    L = light or F.light
    ca, sa = math.cos(-ang), math.sin(-ang)
    dx, dy, dz = L.dir
    rx, ry = L.rim_dir
    L2 = L.but(dir=(dx * ca - dy * sa, dx * sa + dy * ca, dz), rim_dir=(rx * ca - ry * sa, rx * sa + ry * ca))
    px, py = _proj(look, P, h, pivot)
    c = F.c
    c.save()
    c.translate(x, y)
    c.rotate(math.degrees(ang))
    c.translate(-px, -py)
    kw.setdefault("shadow", 0.0)
    J = figure(F, 0.0, 0.0, h, P, look, light=L2, **kw)
    c.restore()
    cA, sA = math.cos(ang), math.sin(ang)
    out = {}
    for k, v in J.items():
        if isinstance(v, np.ndarray) and v.shape == (2,):
            qx, qy = float(v[0]) - px, float(v[1]) - py
            out[k] = np.array([x + qx * cA - qy * sA, y + qx * sA + qy * cA])
        else:
            out[k] = v
    return out


def reach(look, P, k: str, h: float, x: float, y: float, target, iters: int = 24):
    """Pose P with hand k moved so that its wrist comes as near world point target as it can
    (the figure stands at (x, y)); a small search over the hand value."""
    tx, ty = float(target[0]), float(target[1])
    best = P[k + "h"]

    def err(hv):
        q = P.but(**{k + "h": hv})
        jx, jy = _proj(look, q, h, "wr" + k)
        return (x + jx - tx) ** 2 + (y + jy - ty) ** 2
    e = err(best)
    step = 0.25
    for _ in range(iters):
        moved = False
        for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
            hv = (best[0] + dx, best[1] + dy, best[2])
            if hv[0] ** 2 + hv[1] ** 2 > 1.0:
                continue
            ev = err(hv)
            if ev < e:
                best, e, moved = hv, ev, True
        if not moved:
            step *= 0.5
    return P.but(**{k + "h": best})


def egg_at(R: Relief, x: float, y: float, s: float, rot: float = 0.0, z: float = 96.0) -> None:
    """A whole boiled egg s long, turned rot."""
    with R.part(z):
        R.ball(x, y, s * 0.4, s * 0.5, hexc("#F4E8D2"), rz=s * 0.4, rot=rot)


def half_egg(R: Relief, x: float, y: float, s: float, rot: float = 0.0, z: float = 96.0) -> None:
    """Half a peeled egg, its cut face (white and a yellow heart) toward us."""
    with R.part(z):
        R.ball(x, y, s * 0.42, s * 0.34, hexc("#F7F2E6"), rz=s * 0.3, rot=rot)
    with R.part(z + s * 0.3):
        R.ball(x, y - s * 0.02, s * 0.18, s * 0.15, hexc("#F2B43A"), rz=s * 0.08, rot=rot)


# ---------------------------------------------------------------------------------------------
# a bicycle (drawn live: it rolls) and the one who rides or pushes it
# ---------------------------------------------------------------------------------------------
def bike_geom(x: float, y: float, r: float, roll: float, face: int = 1) -> dict:
    """Points of a bicycle on ground y, its middle at x, wheel radius r; roll turns the cranks."""
    f = face
    g = {"rear": (x - f * 1.3 * r, y - r), "front": (x + f * 1.3 * r, y - r), "crank": (x - f * 0.12 * r, y - 0.98 * r),
         "seat": (x - f * 0.55 * r, y - 2.2 * r), "bar": (x + f * 1.02 * r, y - 2.45 * r),
         "head": (x + f * 0.92 * r, y - 2.05 * r)}
    a = roll * 0.55
    for k, s in (("pl", 0.0), ("pr", math.pi)):
        g[k] = (g["crank"][0] + f * math.cos(a + s) * 0.42 * r, g["crank"][1] + math.sin(a + s) * 0.42 * r)
    return g


def bicycle(F, x: float, y: float, r: float, roll: float, face: int = 1, col="#2E6A5C", L=None, a: float = 1.0) -> dict:
    """Paint a bicycle side on (thin tubes, two spoked wheels) lit flatly by the light's colour."""
    L = L or F.light
    g = bike_geom(x, y, r, roll, face)
    lum = np.clip(np.asarray(L.key) * 0.42 + np.asarray(L.amb) * 0.62, 0.0, 1.4)
    col = hexc(col)

    def lit(cc, k=1.0):
        return tuple(float(min(1.0, q * w * k)) for q, w in zip(cc, lum))
    c = F.c
    dark = lit((0.16, 0.16, 0.18))

    def line(p, q, w, cc):
        pt = skia.Paint(AntiAlias=True, Color=sk(cc, a), StrokeWidth=w)
        pt.setStrokeCap(skia.Paint.kRound_Cap)
        c.drawLine(float(p[0]), float(p[1]), float(q[0]), float(q[1]), pt)
    for k in ("rear", "front"):
        cx, cy = g[k]
        p = skia.Paint(AntiAlias=True, Color=sk(dark, a), StrokeWidth=r * 0.13)
        p.setStyle(skia.Paint.kStroke_Style)
        c.drawCircle(cx, cy, r * 0.93, p)
        p2 = skia.Paint(AntiAlias=True, Color=sk(lit((0.75, 0.76, 0.78)), a * 0.9), StrokeWidth=max(1.0, r * 0.035))
        p2.setStyle(skia.Paint.kStroke_Style)
        c.drawCircle(cx, cy, r * 0.82, p2)
        for i in range(12):
            an = roll + TAU * i / 12
            line((cx, cy), (cx + math.cos(an) * r * 0.82, cy + math.sin(an) * r * 0.82), max(0.7, r * 0.018),
                 lit((0.7, 0.72, 0.74), 0.9))
        c.drawCircle(cx, cy, r * 0.07, skia.Paint(AntiAlias=True, Color=sk(lit((0.7, 0.7, 0.72)), a)))
    fc = lit(col)
    w = r * 0.075
    line(g["rear"], g["crank"], w, fc)
    line(g["crank"], g["seat"], w, fc)
    line(g["rear"], (g["seat"][0] + face * 0.08 * r, g["seat"][1] + 0.18 * r), w * 0.85, fc)
    line(g["seat"], g["head"], w, fc)
    line(g["crank"], g["head"], w, fc)
    line(g["head"], g["front"], w * 0.9, fc)
    line(g["head"], g["bar"], w * 0.8, lit((0.55, 0.56, 0.58)))
    bx, by = g["bar"]
    line((bx - face * 0.25 * r, by + 0.02 * r), (bx + face * 0.12 * r, by - 0.04 * r), w * 1.1, dark)
    sx, sy_ = g["seat"]
    c.drawOval(skia.Rect.MakeLTRB(sx - 0.24 * r, sy_ - 0.1 * r, sx + 0.22 * r, sy_ + 0.05 * r),
               skia.Paint(AntiAlias=True, Color=sk(dark, a)))
    # mudguard over the rear wheel and a small carrier
    pa = skia.Path()
    rx, ry = g["rear"]
    pa.addArc(skia.Rect.MakeLTRB(rx - r * 1.02, ry - r * 1.02, rx + r * 1.02, ry + r * 1.02), 200 if face > 0 else -20, 140)
    p = skia.Paint(AntiAlias=True, Color=sk(fc, a), StrokeWidth=w * 0.8)
    p.setStyle(skia.Paint.kStroke_Style)
    c.drawPath(pa, p)
    cr = g["crank"]
    pc = skia.Paint(AntiAlias=True, Color=sk(lit((0.62, 0.62, 0.64)), a), StrokeWidth=max(1.0, r * 0.05))
    pc.setStyle(skia.Paint.kStroke_Style)
    c.drawCircle(cr[0], cr[1], r * 0.2, pc)
    for k in ("pl", "pr"):
        line(cr, g[k], w * 0.8, lit((0.5, 0.5, 0.52)))
        line((g[k][0] - 0.09 * r, g[k][1]), (g[k][0] + 0.09 * r, g[k][1]), w * 1.1, dark)
    return g


def ride_pose(look, h: float, x: float, y: float, g: dict, face: int = 1, lean: float = 0.32,
              foot_down: float = 0.0) -> Pose:
    """A rider on bicycle g (bike_geom), the figure standing at (x, y): the pelvis on the saddle,
    the feet on the pedals (foot_down 0..1 puts the left foot on the ground), the hands on the bar."""
    B = build_of(look)
    L = B.leg * h
    sx, sy_ = g["seat"]
    pu = ((y - sy_) - 0.02 * h) / L - 1.0
    pf = face * (sx - x) / L
    P = Pose(yaw=face * math.pi / 2, pu=pu, pf=pf, lean=lean, hp=-0.1)

    def foot(pt):
        return (face * (pt[0] - x) / L, max(0.0, (y - pt[1]) / L - B.ankle * h / L))
    lf, rf = foot(g["pl"]), foot(g["pr"])
    gd = (face * 0.05, 0.0)
    lf = tuple(lerp(p, q, foot_down) for p, q in zip(lf, gd))
    P = P.but(lf=lf, rf=rf, la=0.1, ra=0.1)
    bx, by = g["bar"]
    for k in "lr":
        P[k + "h"] = hand_at(look, P, k, face * (bx - x) / h, (y - by) / h, 0.08)
    return P


# ---------------------------------------------------------------------------------------------
# small live things
# ---------------------------------------------------------------------------------------------
def dragonfly(F, x: float, y: float, s: float, t: float, face: int = 1, col=(0.78, 0.3, 0.22), a: float = 1.0) -> None:
    """A dragonfly hanging in the air at (x, y), s long: a thin body, four glassy wings beating."""
    if a <= 0.01:
        return
    c = F.c
    f = face
    p = skia.Paint(AntiAlias=True, Color=sk(col, a), StrokeWidth=s * 0.12)
    p.setStrokeCap(skia.Paint.kRound_Cap)
    c.drawLine(x - f * s * 0.62, y + s * 0.03, x + f * s * 0.3, y, p)
    c.drawCircle(x + f * s * 0.36, y - s * 0.01, s * 0.1, skia.Paint(AntiAlias=True, Color=sk(shade(col, -0.1), a)))
    fl = 0.55 + 0.45 * math.sin(t * 70.0)
    wing = skia.Paint(AntiAlias=True, Color=sk((0.96, 0.98, 1.0), 0.5 * a))
    edge = skia.Paint(AntiAlias=True, Color=sk((1.0, 1.0, 1.0), 0.6 * a), StrokeWidth=max(0.6, s * 0.02))
    edge.setStyle(skia.Paint.kStroke_Style)
    for dx, ln in ((0.12, 0.62), (-0.08, 0.56)):
        for sg in (-1.0, 1.0):
            c.save()
            c.translate(x + f * s * dx, y - s * 0.02)
            c.rotate(math.degrees(sg * (0.25 + 0.5 * fl) * -1.0 - (0.0 if f > 0 else 0.0)))
            rc = skia.Rect.MakeLTRB(-s * 0.08, -s * ln * 0.5 - s * ln * 0.5 * (sg > 0), s * 0.08, s * ln * 0.5 - s * ln * 0.5 * (sg > 0))
            rc = skia.Rect.MakeLTRB(-s * 0.09, -s * ln if sg < 0 else 0.0, s * 0.09, 0.0 if sg < 0 else s * ln)
            c.drawOval(rc, wing)
            c.drawOval(rc, edge)
            c.restore()
    glow(c, x, y, s * 1.2, (1.0, 0.95, 0.85), 0.25 * a, SCREEN, 2.0)


def sheet(F, x: float, y: float, w: float, hgt: float, flip: float, L, marks: bool = True, a: float = 1.0,
          rot: float = 0.0) -> None:
    """An exam paper lying on a desk seen from a little above: a thin quad x..x+w at y, hgt deep;
    flip 0..1 turns it over (face down -> face up) as a wave of white."""
    k = math.cos(math.pi * clamp(flip))
    wx = w * abs(k)
    lift = math.sin(math.pi * clamp(flip)) * w * 0.22
    lum = np.clip(np.asarray(L.key) * 0.5 + np.asarray(L.amb) * 0.62, 0.0, 1.5)
    face = (0.98, 0.97, 0.93) if k < 0 else (0.86, 0.86, 0.84)
    col = tuple(float(min(1.0, q * w_)) for q, w_ in zip(face, lum))
    c = F.c
    c.save()
    c.translate(x + w / 2, y)
    if rot:
        c.rotate(math.degrees(rot))
    pa = skia.Path()
    pa.addPoly([skia.Point(-wx / 2 - hgt * 0.25, -lift), skia.Point(wx / 2 - hgt * 0.25, -lift),
                skia.Point(wx / 2, hgt - lift * 0.3), skia.Point(-wx / 2, hgt - lift * 0.3)], True)
    c.drawPath(pa, skia.Paint(AntiAlias=True, Color=sk(col, a)))
    if k < -0.3 and marks:
        pm = skia.Paint(AntiAlias=True, Color=sk((0.3, 0.32, 0.4), 0.35 * a), StrokeWidth=max(0.6, hgt * 0.09))
        for i in range(3):
            yy = hgt * (0.25 + 0.25 * i)
            c.drawLine(-wx * 0.36, yy, -wx * 0.36 + wx * (0.5 + 0.2 * rnd(int(x), i)), yy, pm)
    c.restore()


# ---------------------------------------------------------------------------------------------
# pieces of sets
# ---------------------------------------------------------------------------------------------
def street(top: float, curb: float, bottom: float, seed: int = 0, road="#8C8276", pave="#BCA98C"):
    """A band painter (relief=True) for a town street side on: the road from top to the curb, a
    kerb, then the pavement of uneven flagstones toward us."""
    road, pave = hexc(road), hexc(pave)

    def painter(R: Relief, xa: float, xb: float):
        with R.part(0.0):
            R.box(xa, top, xb, curb, road, bevel=0.0)
        c = R.c
        sh = skia.GradientShader.MakeLinear([skia.Point(0, top), skia.Point(0, curb)],
                                            [sk(shade(road, 0.05), 0.6), sk(road, 0.0), sk(shade(road, -0.06), 0.5)],
                                            [0.0, 0.5, 1.0])
        c.drawRect(skia.Rect.MakeLTRB(xa, top, xb, curb), skia.Paint(Shader=sh))
        for i in range(int((xb - xa) / 30)):
            gx = math.floor(xa / 30) * 30 + i * 30
            sd = int(gx) * 7 + seed
            x = gx + 30 * rnd(sd, 1)
            yy = top + (curb - top) * rnd(sd, 2)
            R.dab(x, yy, 10 + 30 * rnd(sd, 3), 2 + 3 * rnd(sd, 4), 0.0, -0.4 + 0.6 * rnd(sd, 5))
            if rnd(sd, 6) < 0.25:
                c.drawOval(skia.Rect.MakeLTRB(x - 20, yy - 2, x + 20, yy + 2),
                           skia.Paint(AntiAlias=True, Color=sk(shade(road, -0.08), 0.35)))
        with R.part(5.0):
            R.box(xa, curb - 5, xb, curb + 9, hexc("#CFC8B8"), bevel=3.0)
        with R.part(3.0):
            R.box(xa, curb + 9, xb, bottom, pave, bevel=0.0)
        X, Y = R.grid()
        R.field(np.where(Y > curb + 9, (Y - curb - 9) * 0.9, 0.0).astype(np.float32))
        # flagstones: rows that widen toward us, joints staggered and uneven
        y0 = curb + 9
        row = 0
        while y0 < bottom:
            rh = 14.0 + row * 9.0
            y1 = y0 + rh
            R.line([(xa, y1), (xb, y1)], 1.6 + 0.4 * row, dz=-1.0, blur=0.6)
            pitch = 70.0 + row * 34.0
            k0 = int(math.floor(xa / pitch)) - 1
            for k in range(k0, k0 + int((xb - xa) / pitch) + 3):
                xx = k * pitch + pitch * 0.5 * (row % 2) + pitch * 0.2 * (rnd(seed + row, k) - 0.5)
                R.line([(xx, y0 + 1), (xx + 3 * (rnd(seed + row, k + 99) - 0.5), y1 - 1)], 1.4 + 0.3 * row, dz=-1.0)
                tone = 0.05 * (rnd(seed + row, k + 500) - 0.5)
                c.drawRect(skia.Rect.MakeLTRB(xx + 1, y0 + 1, xx + pitch - 1, y1 - 1),
                           skia.Paint(Color=sk(shade(pave, tone), 0.5)))
            y0 = y1
            row += 1
    return painter


def yard(top: float, bottom: float, seed: int = 0, col="#C2A982", grass="#6E8E48"):
    """A band painter (relief=True) for a school yard of beaten earth, grass at its back edge."""
    col = hexc(col)

    def painter(R: Relief, xa: float, xb: float):
        from bc.kit.nature import grass_tufts
        with R.part(0.0):
            R.box(xa, top, xb, bottom, col, bevel=0.0)
        R.ramp(0.9, top)
        c = R.c
        for i in range(int((xb - xa) / 22)):
            gx = math.floor(xa / 22) * 22 + i * 22
            sd = int(gx) * 13 + seed
            x, yy = gx + 22 * rnd(sd, 1), top + (bottom - top) * rnd(sd, 2) ** 1.4
            s = 4 + 14 * rnd(sd, 3) * (0.4 + (yy - top) / (bottom - top))
            R.dab(x, yy, s * 1.8, s * 0.5, 0.0, 0.5 * (rnd(sd, 4) - 0.5))
            if rnd(sd, 5) < 0.3:
                c.drawOval(skia.Rect.MakeLTRB(x - s * 2, yy - s * 0.4, x + s * 2, yy + s * 0.4),
                           skia.Paint(AntiAlias=True, Color=sk(shade(col, 0.06 * (rnd(sd, 6) - 0.5)), 0.6)))
        grass_tufts(R, xa, xb, top + 4, seed + 3, grass, hgt=14.0, per=0.16, z=4.0)
    return painter


def calendar(F, L, left: int, key: str = "cal"):
    """A tear-off calendar hanging on a nail: a card back with a red head and a pad of `left`
    pages, the top one carrying a large soft mark (no numerals). Anchor: the nail."""
    def build(R: Relief):
        with R.part(3.0):
            R.box(-34, 6, 34, 104, hexc("#C9B48E"), bevel=2.5, rad=2.0)
        with R.part(5.0):
            R.box(-30, 12, 30, 28, hexc("#C8362E"), bevel=2.0, rad=1.5)
        th = 2.0 + 0.6 * left
        with R.part(5.0 + th):
            R.box(-27, 30, 27, 98, hexc("#F3EFE4"), bevel=1.2, lift=0.0)
        c = R.c
        c.drawCircle(0, 58, 13, skia.Paint(AntiAlias=True, Color=sk(hexc("#B8463C"), 0.75)))
        pm = skia.Paint(AntiAlias=True, Color=sk((0.4, 0.4, 0.45), 0.5), StrokeWidth=2.0)
        for i in range(3):
            c.drawLine(-16, 80 + i * 5, -16 + 32 * (0.5 + 0.5 * rnd(left, i)), 80 + i * 5, pm)
        for i in range(left):
            R.line([(-27, 98 + 0.6 * i), (27, 98 + 0.6 * i)], 0.8, dz=-0.3)
        with R.part(9.0):
            R.ball(0, 2, 3.0, col=hexc("#8A8A8E"))
    return F.relief((key, left), 90, 120, build, L, ox=45, oy=8, paint=0.4)


def quilt(F, w: float, L, col="#7FA0C6", seed: int = 0, key: str = "quilt", thick: float = 1.0):
    """A quilt lying over someone in bed, w long, a soft lump (thick scales it); anchor: the middle
    of its foot."""
    cc = hexc(col)
    k_ = thick

    def build(R: Relief):
        with R.part(10.0):
            R.limb([(-w * 0.47, -12 * k_), (-w * 0.1, -22 * k_), (w * 0.3, -18 * k_), (w * 0.48, -11 * k_)],
                   [13.0 * k_, 21.0 * k_, 18.0 * k_, 12.0 * k_], cc, k=0.7)
        for i in range(5):
            x = -w * 0.38 + w * 0.19 * i + 6 * rnd(seed, i)
            R.line([(x, -34), (x + 8, -2)], 5.0, dz=-1.4, blur=2.0)
        c = R.c
        for i in range(7):
            x = -w * 0.42 + w * 0.13 * i
            c.drawCircle(x, -14 + 6 * rnd(seed, 20 + i), 3.0, skia.Paint(AntiAlias=True, Color=sk(shade(cc, 0.12), 0.55)))
    return F.relief((key, round(w), cc, seed, thick), w + 40, 60 * thick + 10, build, L, ox=w / 2 + 20, oy=46 * thick + 6,
                    paint=0.5)


def hero_bunk(F, w: float, h: float, L, frame="#5E6E7E", key: str = "herobunk"):
    """The bunk of P15 side on: posts, two mattresses with pillows at the LEFT end, the ladder at
    the left end too, no quilts (they are laid over the sleepers). Anchor: the middle of its foot.
    Returns (sprite, upper mattress top y, lower mattress top y, ladder x) relative to the anchor."""
    fr = hexc(frame)
    tops = (-h * 0.24, -h * 0.72)

    def build(R: Relief):
        l, r = -w / 2, w / 2
        with R.part(2.0):
            for x in (l, r):
                R.limb([(x, 0), (x, -h)], [4.5, 4.5], fr)
        for k, top in enumerate(tops):
            with R.part(6.0 + k):
                R.box(l, top, r, top + 12, shade(fr, -0.04), bevel=3.0)
                R.box(l + 6, top - 20, r - 6, top, hexc("#E9E3D6"), bevel=7.0, rad=6.0)
                R.box(l + 6, top - 21, r - 6, top - 17, hexc("#C9D3DE"), bevel=1.0, rad=2.0)
            with R.part(10.0 + k):
                R.ball(l + w * 0.1, top - 26, w * 0.085, 10.0, hexc("#F3EFE6"), rz=8.0)
            with R.part(12.0 + k):
                R.limb([(r - w * 0.45, top - 42), (r, top - 42)], [2.6, 2.6], fr)
        with R.part(16.0):
            x0 = l + w * 0.03
            R.limb([(x0, 0), (x0, -h * 0.86)], [2.6, 2.6], fr)
            R.limb([(x0 + 26, 0), (x0 + 26, -h * 0.86)], [2.6, 2.6], fr)
            for i in range(1, 6):
                yy = -h * 0.86 * i / 6
                R.limb([(x0, yy), (x0 + 26, yy)], [2.2, 2.2], fr)
    spr = F.relief((key, round(w), round(h), fr), w * 1.2 + 20, h * 1.15 + 20, build, L, ox=w * 0.6 + 10,
                   oy=h * 1.1 + 12, paint=0.6)
    return spr, tops[1] - 20, tops[0] - 20, -w / 2 + w * 0.03 + 13


def head_on_pillow(F, L, hair="#2B2321", skin="#F0CFAE", key: str = "sleeper"):
    """A sleeper's head on a pillow (anchor: the head's middle), for the other bunks."""
    def build(R: Relief):
        with R.part(14.0):
            R.ball(0, 0, 13, 13, hexc(skin))
        R.slab([(-14, 2), (-12, -10), (0, -15), (10, -10), (6, -3), (-6, 0)], hexc(hair), bevel=2.0, lift=1.0, add=True)
    return F.relief((key, hair, skin), 40, 40, build, L, ox=20, oy=20, paint=0.4)


def window_glows(F, x0: float, y0: float, w: float, h: float, floors: int, bays: int, t: float, t0: float, t1: float,
                 seed: int = 0, share: float = 0.8, door: float | None = 0.5) -> None:
    """The small lights of torches and phones under quilts, one in window after window of a
    build.block (anchored at (x0, y0), flat roof, ground 1): each comes on between t0 and t1."""
    top_h = h * 0.1
    body = h - top_h
    fh = body / floors
    bw = w / bays
    c = F.c
    for f in range(floors):
        y1 = -fh * f if f else 0.0
        y_top = y1 - fh
        for b in range(bays):
            if f == 0 and door is not None and b == int(door * (bays - 1) + 0.5):
                continue
            sd = seed * 977 + f * 131 + b
            if rnd(sd, 7) > share:
                continue
            ton = t0 + (t1 - t0) * rnd(sd, 8)
            k = smooth((t - ton) / 1.2)
            if k <= 0.01:
                continue
            cx = x0 - w / 2 + bw * (b + 0.5) + bw * 0.16 * (rnd(sd, 9) - 0.5)
            wy = y0 + y_top + fh * 0.2
            wh = fh * 0.56
            cy = wy + wh * (0.62 + 0.15 * rnd(sd, 10))
            warm = rnd(sd, 11) < 0.45
            col = (1.0, 0.82, 0.52) if warm else (0.72, 0.86, 1.0)
            fl = 0.85 + 0.15 * math.sin(t * (0.7 + rnd(sd, 12)) + sd)
            wx0 = x0 - w / 2 + bw * (b + 0.5)
            ww = bw * 0.52
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(wx0 - ww / 2, wy, wx0 + ww / 2, wy + wh), skia.ClipOp.kIntersect, True)
            glow(c, cx, cy, ww * 0.95, col, 0.55 * k * fl, SCREEN, 1.3, sy=0.7)
            glow(c, cx, cy + fh * 0.03, ww * 0.3, mix(col, (1, 1, 1), 0.3), 0.5 * k * fl, ADD, 1.5, sy=0.6)
            c.restore()
            glow(c, cx, cy, bw * 0.45, col, 0.18 * k * fl, ADD, 1.4, sy=0.6)


def wall_things(F, L):
    """What hangs on the dorm's wall: towels and a jacket on hooks, a shelf with thermos flasks,
    mugs and basins, a mirror. World coordinates of P15's room (anchor 0, 0)."""
    def build(R: Relief):
        cols = ("#C9D6C2", "#E2C6A8", "#B8C8DC", "#E8DCC8", "#D9A890")
        for i, x in enumerate((340.0, 700.0, 1100.0, 1690.0)):
            with R.part(4.0):
                R.limb([(x - 60, 560), (x + 60, 560)], [2.2, 2.2], hexc("#7A7E86"))
            for j in range(3):
                xx = x - 46 + 40 * j + 8 * rnd(i, j)
                ln = 50 + 30 * rnd(i, 10 + j)
                with R.part(6.0 + j):
                    R.box(xx - 13, 560, xx + 13, 560 + ln, hexc(cols[(i * 3 + j) % 5]), bevel=3.0, rad=3.0)
                R.line([(xx - 12, 560 + ln * 0.8), (xx + 12, 560 + ln * 0.8)], 2.0, dz=0.8)
        # a shelf over the left bunks: flasks, mugs, a basin
        with R.part(5.0):
            R.box(250, 470, 620, 480, hexc("#8A6A4C"), bevel=2.5)
        for i, x in enumerate((280.0, 330.0, 470.0, 560.0)):
            with R.part(10.0):
                if i % 2 == 0:
                    R.box(x - 11, 404, x + 11, 470, hexc(("#C8553D", "#4F7A9A")[i // 2]), bevel=5.0, rad=6.0)
                    R.box(x - 7, 396, x + 7, 406, hexc("#D9D6CE"), bevel=2.0, rad=2.0)
                else:
                    R.box(x - 9, 450, x + 9, 470, hexc("#EDE8DC"), bevel=3.0, rad=2.0)
        props.basin(R, 410, 452, 54, z=8.0)
        # a small mirror by the door
        with R.part(4.0):
            R.box(1610, 640, 1680, 730, hexc("#9A7A5A"), bevel=2.5, rad=3.0)
        with R.part(5.0):
            R.box(1616, 646, 1674, 724, hexc("#8FA2B8"), bevel=1.0, rad=2.0)
    return F.relief(("dorm_wall", 1), 2000, 900, build, L, ox=0, oy=0, paint=0.6)


def front_things(F, L):
    """Dark things nearer than the bunks of P15 (layer 1.25): a stool with a thermos and a basin
    at the left, a chair with a jacket over it at the right."""
    def build(R: Relief):
        dk = hexc("#3A3440")
        with R.part(4.0):
            R.limb([(120, 1180), (126, 1060)], [5, 5], dk)
            R.limb([(230, 1180), (224, 1060)], [5, 5], dk)
            R.box(100, 1050, 250, 1064, shade(dk, 0.05), bevel=4.0)
        with R.part(12.0):
            R.box(150, 960, 186, 1050, hexc("#5A3A3A"), bevel=8.0, rad=10.0)
            R.box(156, 950, 180, 962, hexc("#6A6A70"), bevel=3.0, rad=3.0)
        with R.part(6.0):
            R.limb([(1700, 1180), (1706, 980)], [5, 5], dk)
            R.limb([(1820, 1180), (1816, 1070)], [5, 5], dk)
            R.box(1690, 1060, 1835, 1074, shade(dk, 0.05), bevel=4.0)
        with R.part(14.0):
            R.slab([(1688, 980), (1722, 975), (1740, 1100), (1710, 1140), (1680, 1120)], hexc("#3E5680"), bevel=10.0)
    return F.relief(("dorm_front", 1), 2200, 1300, build, L, ox=100, oy=0, paint=0.8)


def roof_edge(F, L):
    """The dorm's flat roof seen from the side at the height of its edge (P16): the roof ends at
    x 1130 and the town lies far below to its right. Behind the ledge a water tank, an aerial and
    a washing line; the ledge they sit on (its top at y 694); the top floors' wall below it. World
    coordinates."""
    def build(R: Relief):
        wall = hexc("#E4D9C4")
        with R.part(6.0):
            for x in (180.0, 300.0):
                R.limb([(x, 690), (x, 600)], [4.0, 4.0], hexc("#6A6E76"))
            R.box(130, 500, 350, 604, hexc("#8E9AA2"), bevel=10.0, rad=12.0)
            R.limb([(560, 690), (560, 380)], [2.6, 2.0], hexc("#7A7E86"))
            for i, yy in enumerate((400.0, 430.0, 460.0)):
                w = 60.0 - 12.0 * i
                R.limb([(560 - w, yy), (560 + w, yy)], [1.6, 1.6], hexc("#7A7E86"))
            R.limb([(700, 690), (700, 560)], [3.0, 3.0], hexc("#7A6A5A"))
            R.limb([(900, 690), (900, 560)], [3.0, 3.0], hexc("#7A6A5A"))
        with R.part(8.0):
            R.limb([(700, 566), (800, 578), (900, 566)], [1.2, 1.2, 1.2], hexc("#E8E4DA"))
            R.slab([(730, 572), (770, 574), (774, 636), (726, 634)], hexc("#D9E2EA"), bevel=4.0)
            R.slab([(810, 578), (850, 576), (854, 622), (808, 624)], hexc("#E0A890"), bevel=4.0)
        with R.part(14.0):
            R.box(-500, 698, 1130, 1400, wall, bevel=3.0)
        wall_texture_(R, -500, 710, 1130, 1400, wall, 17)
        with R.part(20.0):
            R.box(-510, 682, 1142, 712, hexc("#EFE8DA"), bevel=5.0)
        for f, (y0, y1) in enumerate(((790.0, 930.0), (1050.0, 1190.0))):
            for i in range(5):
                x = -400.0 + i * 310.0
                with R.part(8.0):
                    R.box(x, y0, x + 150, y1, hexc("#56687E"), bevel=0.0)
                with R.part(16.0):
                    R.box(x - 8, y0 - 8, x + 158, y0 + 2, hexc("#F2EEE6"), bevel=3.0)
                    R.box(x - 8, y1, x + 158, y1 + 12, hexc("#F2EEE6"), bevel=3.0)
                    R.box(x + 70, y0, x + 80, y1, hexc("#F2EEE6"), bevel=2.0)
                if rnd(17, 40 + i + 7 * f) < 0.5:
                    R.e.drawRect(skia.Rect.MakeLTRB(x, y0, x + 70, y1), skia.Paint(Color=sk(hexc("#FFD08A"), 0.5)))
    return F.relief(("roof_edge", 3), 1800, 1100, build, L, ox=560, oy=-330, paint=0.8)


def crowd_teacher():
    """The proctor: a quiet grown-up in a cardigan."""
    return replace(crowd_look(7, style="bob"), name="proctor", top=hexc("#8E6E5A"), bottom=hexc("#4A4A56"), skirt=False,
                   glasses=True)


def field_band(top: float, bottom: float, seed: int = 0):
    """A band painter (relief=True) for a school sports field seen from a little above: a red
    running track at the back, the grass with faded white lines (no marks of any writing)."""
    track, grass = hexc("#C0644A"), hexc("#7EA850")

    def painter(R: Relief, xa: float, xb: float):
        with R.part(0.0):
            R.box(xa, top, xb, top + 34, track, bevel=0.0)
            R.box(xa, top + 34, xb, bottom, grass, bevel=0.0)
        R.ramp(0.8, top)
        c = R.c
        for k in range(1, 4):
            yy = top + 34.0 * k / 4
            c.drawLine(xa, yy, xb, yy, skia.Paint(AntiAlias=True, Color=sk((0.96, 0.92, 0.86), 0.55), StrokeWidth=1.4))
        for k in range(int(math.floor(xa / 40)) - 1, int(math.ceil(xb / 40)) + 1):
            x = k * 40.0
            sh = shade(grass, 0.035 * (1 if k % 2 else -1))
            c.drawRect(skia.Rect.MakeLTRB(x, top + 36, x + 40, bottom), skia.Paint(Color=sk(sh, 0.6)))
        c.drawLine(xa, top + 80, xb, top + 80, skia.Paint(AntiAlias=True, Color=sk((0.96, 0.96, 0.9), 0.5), StrokeWidth=2.0))
        for i in range(int((xb - xa) / 18)):
            gx = math.floor(xa / 18) * 18 + i * 18
            sd = int(gx) * 3 + seed
            R.dab(gx + 18 * rnd(sd, 1), top + 40 + (bottom - top - 40) * rnd(sd, 2), 8, 3, 0.0, 0.6)
    return painter


def goal(F, L):
    """A football goal on the field (white posts, a sagging net), anchored at its foot's middle."""
    def build(R: Relief):
        w = hexc("#F4F2EC")
        with R.part(6.0):
            R.limb([(-70, 0), (-70, -62)], [2.6, 2.6], w)
            R.limb([(70, 0), (70, -62)], [2.6, 2.6], w)
            R.limb([(-72, -62), (72, -62)], [2.6, 2.6], w)
        c = R.c
        pn = skia.Paint(AntiAlias=True, Color=sk((1, 1, 1), 0.3), StrokeWidth=0.8)
        for i in range(1, 12):
            x = -70 + 140 * i / 12
            c.drawLine(x, -60, x + 6, -2, pn)
        for j in range(1, 6):
            y = -60 + 58 * j / 6
            c.drawLine(-70, y, 70, y + 2, pn)
    return F.relief(("goal", 1), 180, 90, build, L, ox=90, oy=80, paint=0.3)


def hedge(y: float, seed: int = 0, col="#4E7A42"):
    """A band painter (relief=True) for a clipped hedge along a yard, its foot at y."""
    col = hexc(col)

    def painter(R: Relief, xa: float, xb: float):
        k0 = int(math.floor(xa / 30.0)) - 2
        with R.part(4.0):
            for k in range(k0, k0 + int((xb - xa) / 30.0) + 5):
                x = k * 30.0 + 10 * rnd(seed, k)
                R.ball(x, y - 34 - 8 * rnd(seed, k + 50), 24 + 8 * rnd(seed, k + 90), 30, shade(col, 0.05 * (rnd(seed, k + 7) - 0.5)),
                       rz=18)
        for i in range(int((xb - xa) / 10)):
            x = xa + i * 10 + 8 * rnd(seed, 300 + i)
            R.dab(x, y - 20 - 50 * rnd(seed, 400 + i), 7, 5, 0.0, 1.6)
    return painter


def school_gate(F, L):
    """The school's gate in its wall, side on, world coordinates: a low wall with railings either
    side, two square pillars (x 760 and 1180) with caps and a plaque of abstract marks, the iron
    sliding gate folded against the left pillar."""
    def build(R: Relief):
        wall, cap = hexc("#D9CDB8"), hexc("#EFE8DA")
        iron = hexc("#3E4A48")
        for (a, b) in ((-600.0, 720.0), (1220.0, 2600.0)):
            with R.part(4.0):
                R.box(a, 760, b, 858, wall, bevel=3.0)
            wall_texture_(R, a, 760, b, 858, wall, 21, stains=0.5)
            with R.part(8.0):
                R.box(a - 4, 750, b + 4, 764, cap, bevel=3.0)
            with R.part(6.0):
                R.limb([(a, 640), (b, 640)], [2.4, 2.4], iron)
                k0 = int(a / 22.0)
                for k in range(k0, int(b / 22.0) + 1):
                    x = k * 22.0
                    R.limb([(x, 752), (x, 628)], [1.8, 1.8], iron)
                    R.ball(x, 626, 3.2, col=iron)
        for x in (740.0, 1200.0):
            with R.part(10.0):
                R.box(x - 40, 500, x + 40, 860, hexc("#E2D6C2"), bevel=5.0)
            wall_texture_(R, x - 40, 500, x + 40, 860, hexc("#E2D6C2"), 22, stains=0.4)
            with R.part(16.0):
                R.box(x - 50, 482, x + 50, 506, cap, bevel=5.0)
        with R.part(14.0):
            R.box(1170, 600, 1230, 690, hexc("#B88A4A"), bevel=2.5, rad=2.0)
        pm = skia.Paint(AntiAlias=True, Color=sk((0.25, 0.2, 0.15), 0.6), StrokeWidth=3.0)
        for i in range(4):
            R.c.drawLine(1184, 616 + i * 18, 1216 - 10 * rnd(23, i), 616 + i * 18, pm)
        with R.part(7.0):
            for k in range(8):
                x = 600 + k * 14.0
                R.limb([(x, 852), (x, 640)], [2.0, 2.0], iron)
            R.limb([(596, 650), (706, 650)], [2.6, 2.6], iron)
            R.limb([(596, 846), (706, 846)], [2.6, 2.6], iron)
    return F.relief(("gate", 1), 3400, 500, build, L, ox=800, oy=-440, paint=0.7)
