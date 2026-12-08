"""bc.kit.nature: the open air, painted as reliefs and lit: sky and sun, clouds, mountains, trees,
bushes, fields, the ground people walk on and the dark grass in front of the lens.

Skies are painted straight (a wash, a sun and its halo, stars). Everything else returns a Sprite
(painted once per light and kept) or a painter for stage.band (a strip that can be as wide as a
walk), and is placed with F.blit. Colours passed in are the things' own colours in white light:
the Light does the rest.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import TAU, clamp, fbm2, hexc, htab, lerp, mix, rnd, shade, sk, vn
from .light import Light
from .paint import ADD, SCREEN, glow, lin
from .relief import Relief

__all__ = ["sky", "sun", "moon", "stars", "cloud", "clouds", "mountains", "hills", "tree", "bush", "sway", "ground",
           "paddies", "fringe", "mist", "grass_tufts"]


# ---------------------------------------------------------------------------------------------
# sky
# ---------------------------------------------------------------------------------------------
def sky(F, top: float = -400.0, horizon: float = 660.0, L: Light | None = None, x0: float = -4000.0,
        x1: float = 6000.0) -> None:
    """The sky's wash from its top colour to the horizon's, in the current layer."""
    L = L or F.light
    P = np.array([[x0, top - 3000.0], [x1, top - 3000.0], [x1, horizon + 900.0], [x0, horizon + 900.0]])
    lin(F.c, P, (0.0, top), (0.0, horizon), [L.sky[0], L.sky[0], L.sky[1], L.sky[2], L.sky[3], L.sky[3]],
        [0.0, 0.02, 0.38, 0.74, 0.985, 1.0])


def sun(F, x: float, y: float, r: float, L: Light | None = None, a: float = 1.0, disc: float = 1.0) -> None:
    """The sun: a disc of radius r and its halo at three sizes."""
    L = L or F.light
    c = F.c
    col = L.sun
    glow(c, x, y, r * 30.0, mix(col, L.sky[3], 0.35), 0.34 * a, SCREEN, 1.7)
    glow(c, x, y, r * 11.0, col, 0.5 * a, SCREEN, 2.0)
    glow(c, x, y, r * 3.4, mix(col, (1, 1, 1), 0.45), 0.8 * a, SCREEN, 1.5)
    if disc > 0:
        p = skia.Paint(AntiAlias=True, Color=sk(mix(col, (1, 1, 1), 0.7), a * disc))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.1))
        c.drawCircle(x, y, r, p)


def moon(F, x: float, y: float, r: float, a: float = 1.0, col=(0.98, 0.96, 0.88)) -> None:
    c = F.c
    glow(c, x, y, r * 10.0, mix(col, (0.55, 0.68, 1.0), 0.45), 0.26 * a, SCREEN, 2.0)
    glow(c, x, y, r * 2.6, col, 0.4 * a, SCREEN, 1.6)
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=sk(col, a)))
    c.drawCircle(x + r * 0.28, y - r * 0.18, r * 0.2, skia.Paint(AntiAlias=True, Color=sk((0.8, 0.8, 0.76), 0.35 * a)))
    c.drawCircle(x - r * 0.3, y + r * 0.3, r * 0.14, skia.Paint(AntiAlias=True, Color=sk((0.8, 0.8, 0.76), 0.3 * a)))


def stars(F, n: int, x0: float, x1: float, y0: float, y1: float, a: float = 1.0, seed: int = 0,
          col=(1.0, 0.98, 0.92)) -> None:
    """Stars twinkling slowly; a few bigger ones with a soft halo."""
    if a <= 0.01:
        return
    c = F.c
    i = np.arange(n)
    X = x0 + htab(i, 73, seed) * (x1 - x0)
    Y = y0 + htab(i, 151, seed + 1) ** 1.3 * (y1 - y0)
    big = htab(i, 211, seed + 2)
    tw = 0.7 + 0.3 * np.sin(F.t * (0.6 + 1.5 * htab(i, 97, seed + 3)) + TAU * htab(i, 31, seed + 4))
    for j in range(n):
        r = 0.7 + 1.8 * float(big[j]) ** 6
        al = a * float(tw[j]) * (0.35 + 0.65 * float(big[j]) ** 2)
        c.drawCircle(float(X[j]), float(Y[j]), r, skia.Paint(AntiAlias=True, Color=sk(col, clamp(al))))
        if big[j] > 0.965:
            glow(c, float(X[j]), float(Y[j]), 16.0, col, 0.4 * a * float(tw[j]), ADD, 2.5)


# ---------------------------------------------------------------------------------------------
# clouds
# ---------------------------------------------------------------------------------------------
def cloud(F, w: float, h: float, seed: int = 0, L: Light | None = None, kind: str = "cumulus", body=None,
          under=None, res: float = 1.0):
    """A cloud sprite, its masses within w x h world units, its anchor at the middle of its base.
    kind: 'cumulus' (a heap with a flat base) or 'bank' (a long low bar). body / under: its colour
    in the light and on its shadowed underside (default from the sky)."""
    L = L or F.light
    body = body or mix((1.0, 1.0, 1.0), L.sky[2], 0.12)
    under = under or mix(L.sky[1], L.sky[2], 0.45)
    pad = h * 0.35

    def build(R: Relief):
        n = (16 if kind == "cumulus" else 22) + int(rnd(seed, 1) * 8)
        lobes = []
        for i in range(n):
            u = 0.1 + 0.8 * rnd(seed, 10 + i)
            env = math.sin(math.pi * u) ** (1.0 if kind == "cumulus" else 0.6)
            if kind == "cumulus":
                r = h * (0.16 + 0.24 * env) * (0.6 + 0.6 * rnd(seed, 20 + i))
                cy = -r * 0.75 - h * 0.52 * env * rnd(seed, 30 + i) ** 0.7
                rx = r * 1.15
            else:
                r = h * (0.2 + 0.26 * env) * (0.6 + 0.6 * rnd(seed, 50 + i))
                cy = -r * 0.8 - h * 0.25 * env * rnd(seed, 60 + i)
                rx = r * (1.6 + 1.4 * rnd(seed, 70 + i))
            lobes.append(((u - 0.5) * w, cy, rx, r))
        # colours: the body's white above, the underside's cool tone below
        c = R.c
        with R.part(0.0):
            for x, y, rx, r in sorted(lobes, key=lambda q: -q[1]):
                R.ball(x, y, rx, r, body, rz=r * 0.9)
        c.save()
        sh = skia.GradientShader.MakeLinear([skia.Point(0, -h * 0.55), skia.Point(0, 0.0)],
                                            [sk(under, 0.0), sk(under, 0.85)], None)
        p = skia.Paint(Shader=sh)
        p.setBlendMode(skia.BlendMode.kSrcATop)
        c.drawRect(skia.Rect.MakeLTRB(-w, -h * 2, w, h), p)
        c.restore()
        for i in range(int(n * 2.5)):
            j = int(rnd(seed, 200 + i) * n)
            x, y, rx, r = lobes[j]
            a = TAU * rnd(seed, 300 + i)
            q = 0.7 * rnd(seed, 400 + i) ** 0.5
            R.dab(x + math.cos(a) * rx * q, y + math.sin(a) * r * q - r * 0.2, r * 0.5, r * 0.42, 0.0, r * 0.1)

    return F.relief(("cloud", kind, seed, round(w), round(h), body, under), w + 2 * pad, h + pad * 1.6, build, L,
                    ox=w / 2 + pad, oy=h + pad, res=res, ao=0.3, shadow=0.3, rim=1.5, wrap=0.6, soft=h * 0.02,
                    feather=h * 0.03, paint=1.2)


def clouds(F, items, L: Light | None = None, drift: float = 4.0, a: float = 1.0, **kw) -> None:
    """Several clouds [(x, y, w, h, kind, seed)] drifting `drift` world units a second."""
    for x, y, w, h, kind, seed in items:
        F.blit(cloud(F, w, h, seed, L, kind, **kw), x + drift * F.t, y, a)


# ---------------------------------------------------------------------------------------------
# far land
# ---------------------------------------------------------------------------------------------
def _ridge(xs, seed: int, wl: float, sharp: float):
    v = np.zeros_like(xs, dtype=np.float64)
    amp, tot, f = 1.0, 0.0, 1.0 / wl
    for o in range(5):
        n = vn(xs * f + seed * 17.31 + o * 3.7, seed * 7 + o)
        r = 1.0 - np.abs(2.0 * n - 1.0)
        v += amp * ((1.0 - sharp) * n + sharp * r * r)
        tot += amp
        amp *= 0.46
        f *= 2.1
    return v / tot


def mountains(L: Light, base: float, height: float, seed: int, col, wl: float = 900.0, sharp: float = 0.6,
              foot=None, relief: float = 1.0, snow: float = 0.0):
    """A band painter (relief=True) for a range of mountains: its ridge up to `height` above
    `base`, faces turned to and from the light, the air gathering toward its foot."""
    foot = foot if foot is not None else mix(col, L.haze, 0.6)

    def painter(R: Relief, xa: float, xb: float):
        xs = np.arange(xa - 6.0, xb + 6.0, 3.0)
        hgt = np.clip((_ridge(xs, seed, wl, sharp) - 0.14) / 0.76, 0.0, 1.0) ** 1.1
        ys = base - height * (0.14 + 0.86 * hgt)
        P = np.vstack([[[xs[0], base + 60.0]], np.stack([xs, ys], 1), [[xs[-1], base + 60.0]]])
        pa = skia.Path()
        pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], True)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, base - height), skia.Point(0, base + 20.0)],
                                            [sk(col), sk(mix(col, foot, 0.55)), sk(foot)], [0.0, 0.6, 1.0])
        R.c.drawPath(pa, skia.Paint(AntiAlias=True, Shader=sh))
        X, Y = R.grid()
        rid = np.interp(R.xs, xs, ys)[None, :]
        down = np.clip((Y - rid) / (height * 0.9), 0.0, 1.5)
        # spurs falling from the ridge: creases that fan downward
        f1 = fbm2(X / (wl * 0.14), (Y - rid) / (height * 0.9) * 0.9 + X / (wl * 0.5), seed + 5, 4, ridged=True)
        f2 = fbm2(X / (wl * 0.05), Y / (height * 0.35), seed + 9, 3)
        Hf = (f1 * 18.0 + f2 * 3.0) * (0.35 + 0.65 * np.clip(1.2 - down, 0.0, 1.0)) * relief
        R.field(Hf.astype(np.float32))
        if snow > 0:
            m = np.clip((f1 - 0.45) / 0.2, 0.0, 1.0) * np.clip(1.0 - down * 2.2, 0.0, 1.0) * snow
            img = np.zeros(m.shape + (4,), dtype=np.uint8)
            img[..., :3] = 245
            img[..., 3] = (m * 235).astype(np.uint8)
            img[..., :3] = (img[..., :3].astype(np.float32) * (img[..., 3:4] / 255.0)).astype(np.uint8)
            im = skia.Image.fromarray(img, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
            c = R.c
            c.save()
            c.clipPath(pa, skia.ClipOp.kIntersect, True)
            c.drawImageRect(im, skia.Rect.MakeXYWH(-R.ox, -R.oy, R.w, R.h), skia.SamplingOptions(skia.FilterMode.kLinear))
            c.restore()

    return painter


def hills(L: Light, base: float, height: float, seed: int, col, wl: float = 600.0, wood=None, wood_r: float = 14.0,
          foot=None):
    """A band painter (relief=True) for low rounded hills covered in trees (wood: the leaf colour;
    None: bare grass)."""
    foot = foot if foot is not None else mix(col, L.haze, 0.35)

    def painter(R: Relief, xa: float, xb: float):
        xs = np.arange(xa - 6.0, xb + 6.0, 3.0)
        prof = _ridge(xs, seed, wl, 0.0)
        ys = base - height * (0.3 + 0.7 * prof)
        P = np.vstack([[[xs[0], base + 60.0]], np.stack([xs, ys], 1), [[xs[-1], base + 60.0]]])
        pa = skia.Path()
        pa.addPoly([skia.Point(float(x), float(y)) for x, y in P], True)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, base - height), skia.Point(0, base + 10.0)],
                                            [sk(col), sk(foot)], None)
        R.slab(pa, None, bevel=height * 0.5, paint=skia.Paint(AntiAlias=True, Shader=sh))
        if wood is not None:
            g0, g1 = int(math.floor((xa - 60.0) / (wood_r * 1.1))), int(math.ceil((xb + 60.0) / (wood_r * 1.1)))
            for row in range(4):
                for g in range(g0, g1):
                    sd = g * 7 + row * 131 + seed * 977
                    if rnd(sd, 1) > 0.86:
                        continue
                    x = g * wood_r * 1.1 + wood_r * (rnd(sd, 2) - 0.5)
                    top = float(np.interp(x, xs, ys))
                    y = top + row * wood_r * 1.05 + wood_r * (0.2 + 0.5 * rnd(sd, 3))
                    if y > base + 10:
                        continue
                    r = wood_r * (0.7 + 0.6 * rnd(sd, 4))
                    cc = shade(mix(wood, shade(wood, 0.1, 1.1, 0.25), rnd(sd, 5)), 0.05 * (1.5 - row))
                    with R.part(8.0 + row * 9.0 + 6.0 * rnd(sd, 6)):
                        R.ball(x, y, r * 1.1, r, cc, rz=r * 0.9)
                    for q in range(5):
                        a = TAU * rnd(sd, 10 + q)
                        R.dab(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.45, r * 0.42, r * 0.34, 0.0, r * 0.22)

    return painter


# ---------------------------------------------------------------------------------------------
# trees
# ---------------------------------------------------------------------------------------------
def sway(t: float, seed: int, amp: float = 0.012, rate: float = 0.6) -> float:
    """The skew of a tree's sprite in the wind (a function of t)."""
    return amp * (math.sin(t * rate + seed * 1.7) + 0.5 * math.sin(t * rate * 2.3 + seed * 0.9))


_TREES = {
    # crown: centre height, half width, half height (units of H); trunk: width, how tall bare
    "camphor": dict(cy=0.66, rx=0.62, ry=0.36, tw=0.055, bare=0.38, n=46, cr=(0.1, 0.17), leaf="#4F8A46"),
    "round": dict(cy=0.66, rx=0.36, ry=0.34, tw=0.04, bare=0.36, n=22, cr=(0.11, 0.18), leaf="#5E9648"),
    "ginkgo": dict(cy=0.62, rx=0.3, ry=0.4, tw=0.038, bare=0.3, n=30, cr=(0.09, 0.15), leaf="#E8B93C"),
    "plane": dict(cy=0.68, rx=0.44, ry=0.3, tw=0.045, bare=0.42, n=30, cr=(0.1, 0.16), leaf="#6E9A4C"),
    "poplar": dict(cy=0.58, rx=0.16, ry=0.42, tw=0.03, bare=0.2, n=22, cr=(0.07, 0.11), leaf="#5C9450"),
}


def tree(F, kind: str = "round", H: float = 300.0, seed: int = 0, L: Light | None = None, leaf=None, bark="#6A5244",
         bare: bool = False, blossom=None, res: float = 1.0, fog: float = 0.0, cover: float = 1.0):
    """A tree sprite about H world units tall, its anchor at the foot of the trunk. leaf: the
    colour of its leaves (default the kind's); bare: winter branches only; blossom: a colour of
    flowers scattered through the crown; cover < 1 thins the leaves (autumn's end)."""
    L = L or F.light
    T = _TREES[kind]
    leaf = hexc(leaf) if leaf is not None else hexc(T["leaf"])
    bark = hexc(bark)
    Wd = H * (T["rx"] * 2 + 0.3)

    def build(R: Relief):
        # the wood: a trunk and a few boughs into the crown
        tw = T["tw"] * H
        top = -T["bare"] * H
        lean = (rnd(seed, 3) - 0.5) * 0.08 * H
        tips = []
        with R.part(20.0):
            R.limb([(0.0, 6.0), (lean * 0.3, top * 0.5), (lean, top)], [tw * 1.25, tw, tw * 0.8], bark)
            nb = 4 if kind != "poplar" else 2
            for i in range(nb):
                a = -HALF_PI_ + (i - (nb - 1) / 2) * (0.62 if kind != "poplar" else 0.2) + (rnd(seed, 40 + i) - 0.5) * 0.3
                ln = H * (0.26 + 0.14 * rnd(seed, 50 + i))
                ex, ey = lean + math.cos(a) * ln, top + math.sin(a) * ln * 0.9
                R.limb([(lean, top + tw), ((lean + ex) / 2, (top + ey) / 2 - ln * 0.08), (ex, ey)],
                       [tw * 0.62, tw * 0.42, tw * 0.2], bark)
                tips.append((ex, ey))
                if bare:
                    for j in range(3):
                        b = a + (j - 1) * 0.5 + (rnd(seed, 70 + i * 3 + j) - 0.5) * 0.4
                        l2 = ln * (0.45 + 0.3 * rnd(seed, 90 + i * 3 + j))
                        R.limb([(ex, ey), (ex + math.cos(b) * l2, ey + math.sin(b) * l2)], [tw * 0.2, tw * 0.06], bark)
        for i in range(14):
            yy = top * rnd(seed, 110 + i)
            R.line([(lean * 0.3 - tw * 0.6 + tw * 1.2 * rnd(seed, 130 + i), yy),
                    (lean * 0.3 - tw * 0.5 + tw * 1.2 * rnd(seed, 130 + i), yy - 0.06 * H)], tw * 0.18, dz=-tw * 0.1, blur=tw * 0.05)
        if bare:
            return
        # the crown: a lumpy dome (a few big masses merged), smaller masses along its outline, then
        # clumps as swellings on it and leaves as small bumps and flecks of paint
        cy, rx, ry = -T["cy"] * H, T["rx"] * H, T["ry"] * H
        lo, hi = shade(leaf, -0.1, 1.0, -0.14), shade(leaf, 0.08, 1.1, 0.12)
        rm = min(rx, ry)
        with R.part(34.0):
            R.ball(lean, cy, rx * 0.72, ry * 0.74, leaf, rz=rm * 0.7)
            ne = 9
            for i in range(ne):
                a = TAU * (i + 0.5 * rnd(seed, 200 + i)) / ne
                q = 0.5 + 0.2 * rnd(seed, 220 + i)
                r = rm * (0.42 + 0.22 * rnd(seed, 240 + i))
                R.ball(lean + math.cos(a) * rx * q, cy + math.sin(a) * ry * q, r * 1.2, r, leaf, rz=r * 0.75)
            for i in range(int(30 * cover)):
                a = TAU * rnd(seed, 260 + i)
                r = H * lerp(T["cr"][0], T["cr"][1], rnd(seed, 300 + i)) * 0.62
                q = 0.9 + 0.1 * rnd(seed, 280 + i)
                R.ball(lean + math.cos(a) * (rx - r * 0.5) * q, cy + math.sin(a) * (ry - r * 0.5) * q, r * 1.15, r, leaf, rz=r * 0.8)
            for ex, ey in tips:
                R.ball(ex, ey, H * T["cr"][0], H * T["cr"][0] * 0.9, leaf)
        c = R.c
        atop = skia.BlendMode.kSrcATop
        # broad tone: lighter toward the top, deeper below (the light itself comes from the relief)
        shg = skia.GradientShader.MakeLinear([skia.Point(0, cy - ry), skia.Point(0, cy + ry)],
                                             [sk(hi, 0.55), sk(leaf, 0.0), sk(lo, 0.7)], [0.0, 0.5, 1.0])
        pg = skia.Paint(Shader=shg)
        pg.setBlendMode(atop)
        c.drawRect(skia.Rect.MakeLTRB(lean - rx * 1.3, cy - ry * 1.3, lean + rx * 1.3, cy + ry * 1.3), pg)
        nc = int(T["n"] * cover)
        for j in range(nc):
            a = TAU * rnd(seed, 400 + j)
            q = rnd(seed, 420 + j) ** 0.55
            x, y = lean + math.cos(a) * rx * q * 0.86, cy + math.sin(a) * ry * q * 0.86
            r = H * lerp(T["cr"][0], T["cr"][1], rnd(seed, 440 + j))
            R.dab(x, y, r * 1.3, r * 1.05, 0.0, r * 0.62)
            light_one = rnd(seed, 460 + j) > 0.45
            pc = skia.Paint(AntiAlias=True, Color=sk(hi if light_one else lo, 0.42 if light_one else 0.22))
            pc.setBlendMode(atop)
            pc.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * (0.3 if light_one else 0.55), False))
            c.drawOval(skia.Rect.MakeLTRB(x - r, y - r * 1.0, x + r, y + r * 0.5), pc)
        # a leafy edge: small masses all along the outline
        with R.part(34.0):
            for i in range(int(70 * cover)):
                a = TAU * rnd(seed, 600 + i)
                r = H * (0.018 + 0.022 * rnd(seed, 700 + i))
                q = 0.97 + 0.12 * rnd(seed, 800 + i)
                R.ball(lean + math.cos(a) * rx * 0.8 * q, cy + math.sin(a) * ry * 0.82 * q, r * 1.3, r, leaf, rz=r)
        nl = int(H * 3.2 * cover)
        for q_ in range(nl):
            lx = lean + (2.0 * rnd(seed, 1000 + q_) - 1.0) * rx * 1.08
            ly = cy + (2.0 * rnd(seed, 3000 + q_) - 1.0) * ry * 1.08
            q = math.hypot((lx - lean) / rx, (ly - cy) / ry)
            if q > 1.12:
                continue
            s = H * (0.012 + 0.012 * rnd(seed, 5000 + q_))
            ang = TAU * rnd(seed, 7000 + q_)
            R.dab(lx, ly, s * 1.6, s * 1.0, ang, s * 0.42)
            k = rnd(seed, 9000 + q_)
            fc = mix(leaf, hi if k > 0.42 else lo, 0.75)
            if blossom is not None and k > 0.8:
                fc = hexc(blossom)
            pf = skia.Paint(AntiAlias=True, Color=sk(fc, 0.7))
            pf.setBlendMode(atop)
            c.save()
            c.translate(lx, ly)
            c.rotate(math.degrees(ang))
            c.drawOval(skia.Rect.MakeLTRB(-s * 1.3, -s * 0.6, s * 1.3, s * 0.6), pf)
            c.restore()

    return F.relief(("tree", kind, round(H), seed, leaf, bark, bare, blossom, round(cover, 2)), Wd, H * 1.12, build, L,
                    ox=Wd / 2, oy=H * 1.08, res=res, ao=0.9, shadow=0.8, rim=1.2, paint=max(1.4, H * 0.0045), fog=fog)


HALF_PI_ = math.pi / 2


def bush(F, w: float, h: float, seed: int = 0, L: Light | None = None, leaf="#4E8A48", flowers=None, res: float = 1.0,
         fog: float = 0.0):
    """A low bush sprite w wide and h tall, its anchor at the middle of its foot."""
    L = L or F.light
    leaf = hexc(leaf)

    def build(R: Relief):
        n = 9 + int(w / 26)
        lo, hi = shade(leaf, -0.09, 1.0, -0.1), shade(leaf, 0.08, 1.06, 0.1)
        items = []
        for i in range(n):
            u = rnd(seed, 10 + i)
            x = (u - 0.5) * w * 0.86
            env = math.sin(math.pi * (0.08 + 0.84 * u)) ** 0.6
            r = h * (0.26 + 0.2 * rnd(seed, 20 + i)) * (0.6 + 0.4 * env)
            y = -r * 0.8 - h * 0.45 * env * rnd(seed, 30 + i)
            items.append((x, y, r))
        for j, (x, y, r) in enumerate(sorted(items, key=lambda q: q[1])):
            col = mix(lo, hi, clamp(0.3 + 0.6 * (-y / h)))
            with R.part(10.0 + 6.0 * j):
                R.ball(x, y, r * 1.15, r, col, rz=r * 0.9)
            for q in range(9):
                a = TAU * rnd(seed * 7 + j, 100 + q)
                rr = r * 0.8 * rnd(seed * 7 + j, 200 + q) ** 0.6
                s = r * (0.16 + 0.12 * rnd(seed * 7 + j, 300 + q))
                lx, ly = x + math.cos(a) * rr, y + math.sin(a) * rr
                R.dab(lx, ly, s * 1.3, s * 0.8, a, s * 0.7)
                fc = hexc(flowers) if (flowers is not None and rnd(seed * 7 + j, 400 + q) > 0.6) else mix(col, hi, 0.5)
                R.c.drawOval(skia.Rect.MakeLTRB(lx - s * 0.8, ly - s * 0.5, lx + s * 0.8, ly + s * 0.5),
                             skia.Paint(AntiAlias=True, Color=sk(fc, 0.85)))

    return F.relief(("bush", round(w), round(h), seed, leaf, flowers), w * 1.2, h * 1.25, build, L, ox=w * 0.6, oy=h * 1.2,
                    res=res, ao=0.85, shadow=0.7, rim=1.2, paint=1.2, fog=fog)


# ---------------------------------------------------------------------------------------------
# the ground
# ---------------------------------------------------------------------------------------------
def _blade(R: Relief, x: float, y: float, hgt: float, lean: float, w: float, col, tip) -> None:
    """A blade of grass from (x, y) up hgt, leaning; a thin tapering tube, lighter at its tip."""
    p0 = (x, y)
    p1 = (x + lean * hgt * 0.35, y - hgt * 0.55)
    p2 = (x + lean * hgt, y - hgt)
    R.limb([p0, p1], [w, w * 0.7], col)
    R.limb([p1, p2], [w * 0.7, w * 0.15], tip)


def grass_tufts(R: Relief, x0: float, x1: float, y: float, seed: int, col, hgt: float = 16.0, per: float = 0.22,
                jitter: float = 3.0, z: float = 6.0, flowers=None, wind: float = 0.0) -> None:
    """Tufts of grass along a line: blades in clumps, the odd flower."""
    col = hexc(col)
    tip = shade(col, 0.12, 1.1, 0.12)
    g0, g1 = int(math.floor(x0 / 12.0)), int(math.ceil(x1 / 12.0))
    with R.part(z):
        for g in range(g0, g1):
            sd = g * 31 + seed * 7919
            if rnd(sd, 1) > per * 3.2:
                continue
            cx = g * 12.0 + 10.0 * rnd(sd, 2)
            big = 0.5 + rnd(sd, 3) ** 2 * 1.1
            for b in range(3 + int(rnd(sd, 4) * 5)):
                x = cx + (rnd(sd, 10 + b) - 0.5) * 12.0
                hh = hgt * big * (0.5 + 0.7 * rnd(sd, 20 + b))
                _blade(R, x, y + jitter * (rnd(sd, 30 + b) - 0.5), hh, (rnd(sd, 40 + b) - 0.5) * 0.9 + wind,
                       0.9 + 0.9 * rnd(sd, 50 + b), shade(col, -0.05 * rnd(sd, 60 + b)), tip)
            if flowers is not None and rnd(sd, 5) > 0.72:
                fx_, fy_ = cx + 6.0 * (rnd(sd, 6) - 0.5), y - hgt * big * (0.5 + 0.4 * rnd(sd, 7))
                fc = hexc(flowers[int(rnd(sd, 8) * len(flowers))])
                R.ball(fx_, fy_, 2.6, col=fc)


def ground(L: Light, y: float, depth: float, seed: int, earth="#9A7A5C", grass="#5E8C40", below: float = 190.0,
           stones: float = 0.3, flowers=("#F4EFE0", "#F2C94C", "#E88A6A"), wet: float = 0.0, snow: float = 0.0,
           kind: str = "path"):
    """A band painter (relief=True) for the ground people walk on, seen from a little above: its
    back edge at y, the walked surface `depth` deep, then the bank in front falling away for
    `below` under grass. kind: 'path' (trodden earth), 'road' (packed, wider ruts), 'stone'
    (flagstones), 'floor' (plain: a platform, a yard)."""
    earth, grass = hexc(earth), hexc(grass)

    def painter(R: Relief, xa: float, xb: float):
        c = R.c
        xs = np.arange(xa - 8.0, xb + 9.0, 8.0)
        back = y + 2.5 * (vn(xs / 60.0, seed) - 0.5) * (0.0 if kind == "floor" else 1.0)
        front = y + depth + 5.0 * (vn(xs / 90.0, seed + 1) - 0.5) * (0.0 if kind == "floor" else 1.0)
        top = np.stack([xs, back], 1)
        bot = np.stack([xs, front], 1)
        surf = np.vstack([top, bot[::-1]])
        pa = skia.Path()
        pa.addPoly([skia.Point(float(a), float(b)) for a, b in surf], True)
        worn = mix(earth, (0.96, 0.9, 0.78), 0.3)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, y), skia.Point(0, y + depth)],
                                            [sk(shade(earth, 0.02)), sk(worn), sk(shade(earth, -0.05))], [0.0, 0.45, 1.0])
        # the bank in front, in earth, then grass over it
        bank = np.vstack([bot, [[xs[-1], y + depth + below], [xs[0], y + depth + below]]])
        pb = skia.Path()
        pb.addPoly([skia.Point(float(a), float(b)) for a, b in bank], True)
        with R.part(0.0):
            R.slab(pb, shade(mix(earth, grass, 0.6), -0.1), bevel=0.0, lift=0.0)
        with R.part(2.0):
            R.slab(pa, None, bevel=3.0, lift=4.0, paint=skia.Paint(AntiAlias=True, Shader=sh))
        X, Y = R.grid()
        on = (Y > y - 4) & (Y < y + depth + 6)
        # the surface faces the sky; the bank faces us and falls away
        tilt = np.where(Y < y + depth, (Y - y) * 1.5, depth * 1.5 - (Y - y - depth) * 0.25)
        R.field(tilt.astype(np.float32))
        rough = (fbm2(X / 70.0, Y / 16.0, seed + 2, 4) - 0.5) * (5.0 if kind in ("path", "road") else 1.5)
        R.field((rough * on).astype(np.float32))
        if kind in ("path", "road"):
            # ruts: two long shallow grooves
            for k, v in enumerate((0.36, 0.7) if kind == "path" else (0.3, 0.5, 0.74)):
                yy = y + depth * v + 2.0 * (vn(xs / 120.0, seed + 5 + k) - 0.5)
                R.line(np.stack([xs, yy], 1), depth * 0.12, dz=-1.6, blur=depth * 0.05)
                pr = skia.Paint(AntiAlias=True, Color=sk(shade(earth, -0.07), 0.5), StrokeWidth=depth * 0.1)
                pr.setStyle(skia.Paint.kStroke_Style)
                pr.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, depth * 0.05))
                q = skia.Path()
                q.addPoly([skia.Point(float(a), float(b)) for a, b in np.stack([xs, yy], 1)], False)
                c.drawPath(q, pr)
        if kind == "stone":
            g0, g1 = int(math.floor(xa / 46.0)) - 1, int(math.ceil(xb / 46.0)) + 1
            rows = 3
            for row in range(rows):
                for g in range(g0, g1):
                    sd = g * 17 + row * 101 + seed * 31
                    x0_ = g * 46.0 + (23.0 if row % 2 else 0.0)
                    y0_ = y + depth * row / rows
                    cc = shade(mix(earth, (0.8, 0.78, 0.74), 0.55), 0.06 * (rnd(sd, 1) - 0.5))
                    with R.part(3.0):
                        R.box(x0_ + 1.5, y0_ + 1.5, x0_ + 44.5, y0_ + depth / rows - 1.0, cc, bevel=2.2, lift=2.0, rad=3.0)
        if stones > 0:
            g0, g1 = int(math.floor(xa / 34.0)) - 1, int(math.ceil(xb / 34.0)) + 1
            for g in range(g0, g1):
                sd = g * 53 + seed * 211
                if rnd(sd, 1) > stones:
                    continue
                sx = g * 34.0 + 30.0 * rnd(sd, 2)
                sy_ = y + depth * (0.12 + 0.8 * rnd(sd, 3))
                r = 2.0 + 5.0 * rnd(sd, 4) ** 2
                with R.part(4.0 + depth * 1.5 * (sy_ - y) / depth):
                    R.ball(sx, sy_, r * 1.4, r * 0.8, shade(mix(earth, (0.78, 0.76, 0.72), 0.6), 0.05 * rnd(sd, 5)), rz=r * 0.9)
        if wet > 0:
            pud = np.clip((fbm2(X / 140.0, Y / 12.0, seed + 6, 3) - (0.62 - 0.1 * wet)) / 0.05, 0.0, 1.0) * on
            img = np.zeros(pud.shape + (4,), dtype=np.float32)
            skc = np.asarray(mix(L.sky[2], L.sky[1], 0.4), dtype=np.float32)
            img[..., :3] = skc * pud[..., None] * 0.9
            img[..., 3] = pud * 0.9
            im = skia.Image.fromarray((img * 255).astype(np.uint8), colorType=skia.kRGBA_8888_ColorType,
                                      alphaType=skia.kPremul_AlphaType)
            R.e.drawImageRect(im, skia.Rect.MakeXYWH(-R.ox, -R.oy, R.w, R.h), skia.SamplingOptions(skia.FilterMode.kLinear))
        if snow > 0:
            sn = np.clip((fbm2(X / 90.0, Y / 20.0, seed + 8, 3) - (0.75 - 0.6 * snow)) / 0.12, 0.0, 1.0)
            img = np.zeros(sn.shape + (4,), dtype=np.uint8)
            a8 = (sn * 240).astype(np.uint8)
            img[..., :3] = (245 * (a8[..., None] / 255.0)).astype(np.uint8)
            img[..., 3] = a8
            im = skia.Image.fromarray(img, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(xa - 10, y - 2, xb + 10, y + depth + below))
            c.drawImageRect(im, skia.Rect.MakeXYWH(-R.ox, -R.oy, R.w, R.h), skia.SamplingOptions(skia.FilterMode.kLinear))
            c.restore()
        if kind != "floor":
            # grass: along the back of the path, over its front edge, and down the bank in rows
            grass_tufts(R, xa, xb, y + 2.0, seed + 11, shade(grass, -0.02), hgt=18.0, per=0.3, z=3.0)
            grass_tufts(R, xa, xb, y + depth + 4.0, seed + 12, grass, hgt=20.0, per=0.3, z=depth * 1.5 + 6.0, flowers=flowers)
            for row in range(1, 7):
                yy = y + depth + 4.0 + below * (row / 7.0) ** 1.2
                grass_tufts(R, xa, xb, yy, seed + 13 + row, shade(grass, -0.03 * row), hgt=22.0 + 5.0 * row, per=0.3,
                            jitter=10.0, z=depth * 1.5 + 6.0 + row * 9.0, flowers=flowers if row < 3 else None)

    return painter


def paddies(L: Light, top: float, bottom: float, seed: int, rice="#6A9A48", rows: int = 9, gold: float = 0.0,
            wet: float = 0.5, bund="#7A7446", water=None, bare: bool = False):
    """A band painter (relief=True) for terraced rice fields seen from a little above: row behind
    row, thin far off and wide near, each a bank of rice standing in water that mirrors the sky,
    divided by low grassy bunds. gold: 0 green ... 1 ripe; wet: how much open water shows; bare:
    stubble and mud (winter)."""
    rice, bund = hexc(rice), hexc(bund)
    rice = mix(rice, hexc("#D9B04C"), gold * 0.85)

    def painter(R: Relief, xa: float, xb: float):
        c = R.c
        e = R.e
        edges = [top + (bottom - top) * ((i / rows) ** 1.7) for i in range(rows + 1)]
        far_w = np.asarray(water if water is not None else mix(L.sky[3], L.sky[2], 0.4), dtype=np.float64)
        near_w = np.asarray(mix(L.sky[1], L.sky[0], 0.3), dtype=np.float64)
        R.ramp(1.3, top)
        for i in range(rows):
            y0, y1 = edges[i], edges[i + 1]
            hh = y1 - y0
            v = i / max(1, rows - 1)
            # the water of this terrace: the sky seen in it
            wc = tuple(float(q) for q in (far_w * (1 - v ** 0.8) + near_w * v ** 0.8) * (0.86 if not bare else 0.7))
            shw = skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)],
                                                 [sk(mix(wc, (1, 1, 1), 0.2)), sk(wc), sk(shade(wc, -0.05))], [0.0, 0.5, 1.0])
            e.drawRect(skia.Rect.MakeLTRB(xa - 10, y0, xb + 10, y1), skia.Paint(Shader=shw))
            c.drawRect(skia.Rect.MakeLTRB(xa - 10, y0, xb + 10, y1), skia.Paint(Color=sk(wc)))
            # plots along the terrace: some open water, some young rice, some grown over
            seg = 260.0 + 420.0 * rnd(seed, 40 + i)
            g0, g1 = int(math.floor((xa - seg) / seg)), int(math.ceil((xb + seg) / seg))
            for g in range(g0, g1 + 1):
                sd = g * 131 + i * 977 + seed * 13
                x0_, x1_ = g * seg + seg * 0.5 * rnd(seed, 60 + i), (g + 1) * seg + seg * 0.5 * rnd(seed, 60 + i)
                cover = 1.0 if rnd(sd, 1) > wet * 1.1 else (0.5 if rnd(sd, 2) > 0.4 else 0.12)
                if bare:
                    cover = 0.25
                col = shade(rice, 0.05 * (rnd(sd, 3) - 0.5), 1.0, 0.1 * (rnd(sd, 4) - 0.5))
                if bare:
                    col = hexc("#8A7A5A")
                # the standing rice: an opaque bank at the back of the plot, rows of clumps in front
                if cover > 0.9:
                    rb = skia.Rect.MakeLTRB(x0_ + 2, y0 + hh * 0.12, x1_ - 2, y1 - hh * 0.06)
                    c.drawRect(rb, skia.Paint(Color=sk(col)))
                    e.save()
                    pcl = skia.Paint(Color=skia.ColorTRANSPARENT)
                    pcl.setBlendMode(skia.BlendMode.kClear)
                    e.drawRect(rb, pcl)
                    e.restore()
                step = max(2.6, 3.4 + 7.0 * v)
                n = int((x1_ - x0_) / step)
                lines = max(1, int(hh / max(4.0, step * 0.8)))
                for ln in range(lines):
                    yy = y0 + hh * (0.2 + 0.72 * (ln + 0.5) / lines)
                    for q in range(n):
                        if rnd(sd + ln * 7, 100 + q) > cover:
                            continue
                        x = x0_ + (q + 0.3 + 0.4 * rnd(sd + ln * 7, 300 + q)) * step
                        if x < xa - 20 or x > xb + 20:
                            continue
                        r = step * (0.55 + 0.3 * rnd(sd + ln * 7, 500 + q))
                        cc = shade(col, 0.06 * (rnd(sd + ln * 7, 700 + q) - 0.5) + (0.03 if ln == 0 else 0.0))
                        c.drawOval(skia.Rect.MakeLTRB(x - r * 0.62, yy - r * 1.5, x + r * 0.62, yy + r * 0.35),
                                   skia.Paint(AntiAlias=True, Color=sk(cc)))
                        pe = skia.Paint(AntiAlias=True, Color=skia.ColorTRANSPARENT)
                        pe.setBlendMode(skia.BlendMode.kClear)
                        e.drawOval(skia.Rect.MakeLTRB(x - r * 0.62, yy - r * 1.5, x + r * 0.62, yy + r * 0.35), pe)
                        R.dab(x, yy - r * 0.5, r * 0.7, r * 1.2, 0.0, r * 0.6)
                # a bund between plots
                bx = x1_
                with R.part(3.0 + i):
                    R.box(bx - 2.0 - 1.5 * v, y0 + hh * 0.1, bx + 2.0 + 1.5 * v, y1, shade(bund, -0.04), bevel=2.0 + 2.0 * v, lift=1.0)
                pe = skia.Paint(Color=skia.ColorTRANSPARENT)
                pe.setBlendMode(skia.BlendMode.kClear)
                e.drawRect(skia.Rect.MakeLTRB(bx - 2.0 - 1.5 * v, y0 + hh * 0.1, bx + 2.0 + 1.5 * v, y1), pe)
            # the bund along the front of the terrace, with grass on it
            bh = 2.5 + 5.0 * v
            with R.part(4.0 + i):
                R.box(xa - 30, y1 - bh, xb + 30, y1 + bh * 0.6, bund, bevel=bh * 0.8, lift=1.5, rad=bh * 0.5)
            pe = skia.Paint(Color=skia.ColorTRANSPARENT)
            pe.setBlendMode(skia.BlendMode.kClear)
            e.drawRect(skia.Rect.MakeLTRB(xa - 30, y1 - bh, xb + 30, y1 + bh * 0.6), pe)
            if v > 0.25 and not bare:
                grass_tufts(R, xa, xb, y1, seed + 300 + i, shade(mix(bund, rice, 0.5), 0.02), hgt=5.0 + 9.0 * v, per=0.2, z=5.0 + i)

    return painter


def fringe(L: Light, ybase: float, height: float, seed: int, col="#2F5A32", gap=None, ferns: float = 0.5):
    """A band painter (relief=True) for the dark growth in front of the lens along the bottom of
    the picture: tall blades, broad leaves and fronds, in shadow against the light, their edges
    catching it. gap: (x0, x1) where it stays low so that a figure behind it shows."""
    col = hexc(col)
    dark = shade(col, -0.1, 0.9)
    tip = shade(col, 0.1, 1.15, 0.12)

    def painter(R: Relief, xa: float, xb: float):
        # a dark mass at the very bottom
        with R.part(0.0):
            xs = np.arange(xa - 10.0, xb + 11.0, 10.0)
            ys = ybase - height * 0.25 * (0.5 + vn(xs / 90.0, seed + 3))
            P = np.vstack([np.stack([xs, ys], 1), [[xs[-1], ybase + 260.0], [xs[0], ybase + 260.0]]])
            R.slab(P, dark, bevel=6.0)
        g0, g1 = int(math.floor((xa - 80) / 9.0)), int(math.ceil((xb + 80) / 9.0))
        for g in range(g0, g1):
            sd = g * 41 + seed * 577
            if rnd(sd, 1) > 0.72:
                continue
            bx = g * 9.0 + 8.0 * rnd(sd, 2)
            clump = 0.45 + 0.75 * float(vn(bx / 170.0, seed + 9))
            hb = height * (0.3 + 0.7 * rnd(sd, 3) ** 1.3) * clump
            if gap is not None and gap[0] < bx < gap[1]:
                hb *= 0.35
            lean = (rnd(sd, 4) - 0.5) * 1.3
            w = 2.5 + 4.5 * rnd(sd, 5)
            z = 10.0 + 60.0 * rnd(sd, 6)
            with R.part(z):
                if rnd(sd, 7) < ferns and hb > height * 0.4:
                    # a frond: a rib with leaflets down both sides
                    pts = [(bx + lean * hb * u * u, ybase - hb * u) for u in np.linspace(0.0, 1.0, 9)]
                    R.limb(pts, np.linspace(w * 0.6, 0.6, 9), dark)
                    for j, (px, py) in enumerate(pts[2:-1]):
                        u = (j + 2) / 8.0
                        ll = hb * 0.26 * (1.0 - u * 0.75)
                        for sgn in (-1.0, 1.0):
                            ex = px + sgn * ll * 0.9 + lean * ll * 0.3
                            ey = py - ll * 0.35
                            R.limb([(px, py), ((px + ex) / 2, (py + ey) / 2 - ll * 0.1), (ex, ey)],
                                   [w * 0.6, w * 0.55, 0.5], mix(col, tip, 0.3 * u))
                else:
                    _blade(R, bx, ybase, hb, lean, w, mix(dark, col, rnd(sd, 8)), tip)

    return painter


def mist(F, y: float, h: float, col=None, a: float = 0.5, drift: float = 6.0, seed: int = 0) -> None:
    """A long soft band of mist lying at y in the current layer, drifting."""
    L = F.light
    col = col if col is not None else mix(L.haze, (1, 1, 1), 0.25)
    l, _t, r, _b = F.view(300.0)
    c = F.c
    P = np.array([[l, y - h], [r, y - h], [r, y + h], [l, y + h]])
    lin(c, P, (0.0, y - h), (0.0, y + h), [col, col, col], [0.0, 0.5, 1.0], [0.0, a * 0.8, 0.0])
    off = (drift * F.t) % 700.0
    k0 = int(math.floor((l - off) / 350.0)) - 1
    for k in range(k0, k0 + int((r - l) / 350.0) + 4):
        cx = k * 350.0 + off + 140.0 * rnd(seed, k)
        w_ = 280.0 + 220.0 * rnd(seed, k + 50)
        p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a * 0.5 * (0.5 + 0.5 * rnd(seed, k + 90)))))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, h * 0.5))
        c.drawOval(skia.Rect.MakeLTRB(cx - w_, y - h * 0.5, cx + w_, y + h * 0.4), p)
