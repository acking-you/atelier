"""bc.kit.build: buildings painted like the sets of a storybook game. No outlines: walls are
filled with their colour in the place's light (lighter toward the sun, darker at the foot),
mottled with a paint grain; windows are recessed (a shadowed reveal, glass that reflects the sky
by day and glows by night), floors and cornices throw soft shadows.

    spr = block(F, 900, 520, L, floors=4, bays=10, seed=3)      # a sprite, anchor at its foot
    F.blit(spr, x, ground_y)

Every painter returns a sprite keyed by all of its arguments (the light included), so a building
is painted once per light and placed every frame for nothing. Signs and boards carry abstract
marks only, never letters or numerals.
"""
from __future__ import annotations

import math

import numpy as np
import skia

from .core import clamp, hexc, lerp, mix, rnd, shade, sk
from .light import Light, atmo, lit
from .paint import SCREEN, fill, glow, lin, path

__all__ = ["grain", "block", "house", "tower", "rail", "wall_face", "window", "roof_tiles",
           "SOFT", "LIT_WARM", "LIT_COOL"]

SOFT = skia.BlendMode.kSoftLight
LIT_WARM = hexc("#FFD48C")
LIT_COOL = hexc("#E2ECFF")
_GRAIN: dict = {}


def _grain_img(seed: int) -> skia.Image:
    img = _GRAIN.get(seed)
    if img is None:
        from .raster import fbm, rgba_image
        n = 384
        Y, X = np.mgrid[0:n, 0:n].astype(np.float32)
        v = 0.65 * fbm(X / 30.0, Y / 30.0, seed + 1, 4) + 0.35 * fbm(X / 4.0, Y / 7.0, seed + 2, 2)
        v = np.clip((v - float(v.mean())) * 2.4 + 0.5, 0.0, 1.0)
        img = rgba_image(np.repeat(v[..., None], 3, 2), np.ones_like(v))
        _GRAIN[seed] = img
    return img


def grain(c: skia.Canvas, P, a: float = 0.2, size: float = 0.7, seed: int = 0, blend=SOFT) -> None:
    """Paint mottling over the shape P (a path, a rect or points): a grey noise laid over it in
    soft light, its features about 20 x size world units."""
    if a <= 0.003:
        return
    m = skia.Matrix.Scale(size, size)
    m.postTranslate(float((seed * 97) % 300), float((seed * 61) % 300))
    sh = _grain_img(seed % 3).makeShader(skia.TileMode.kMirror, skia.TileMode.kMirror,
                                         skia.SamplingOptions(skia.FilterMode.kLinear), m)
    p = skia.Paint(AntiAlias=True, Shader=sh, BlendMode=blend, Alphaf=clamp(a))
    if isinstance(P, skia.Rect):
        c.drawRect(P, p)
    else:
        c.drawPath(P if isinstance(P, skia.Path) else path(P), p)


def _rect(l, t, r, b) -> skia.Rect:
    return skia.Rect.MakeLTRB(float(l), float(t), float(r), float(b))


def _soft_rect(c, l, t, r, b, col, a, blur):
    if a <= 0.003:
        return
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)))
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawRect(_rect(l, t, r, b), p)


def wall_face(c, l, t, r, b, col, L: Light, seed: int = 0, sunline: float | None = None,
              k: float = 0.3, fog: float = 0.0, stains: float = 1.0, foot_ao: float = 1.0) -> None:
    """A flat wall facing us from (l, t) to (r, b): its colour in the light, lighter toward the
    sun's side, darker at its foot; sunline (0 the foot .. 1 the top) is where the sun's light
    on it begins (the shadow of things in front below it)."""
    w, h = r - l, b - t
    s = L.side
    k = lerp(k, -0.5, L.night)
    col = shade(col, -0.22 * L.night)
    k_sun, k_away = k + 0.12 * abs(s), k - 0.12 * abs(s)
    c0 = atmo(L, lit(L, col, k_sun if s < 0 else k_away), fog)
    c1 = atmo(L, lit(L, col, k_away if s < 0 else k_sun), fog)
    lin(c, _rect(l, t, r, b), (l, 0), (r, 0), [c0, mix(c0, c1, 0.5), c1], [0.0, 0.5, 1.0])
    if sunline is not None and L.rim_k > 0.05:
        y = b - h * sunline
        hi = atmo(L, lit(L, col, 0.95), fog)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, y + h * 0.04), skia.Point(0, y - h * 0.04)],
                                            [sk(hi, 0.0), sk(hi, 0.75)], [0.0, 1.0])
        c.drawRect(_rect(l, t, r, min(b, y + h * 0.04)), skia.Paint(AntiAlias=True, Shader=sh))
    dark = atmo(L, lit(L, shade(col, -0.25), -0.8), fog)
    if foot_ao > 0:
        sh = skia.GradientShader.MakeLinear([skia.Point(0, b), skia.Point(0, b - min(h * 0.3, 90.0))],
                                            [sk(dark, 0.45 * foot_ao), sk(dark, 0.0)], [0.0, 1.0])
        c.drawRect(_rect(l, t, r, b), skia.Paint(AntiAlias=True, Shader=sh))
    if stains > 0:
        # repainted patches: broad soft areas a little lighter or darker than the wall
        n = int(max(2, w / 160.0))
        for i in range(n):
            x = l + w * rnd(seed, 200 + i)
            y = t + h * rnd(seed, 230 + i)
            rx = w * (0.08 + 0.15 * rnd(seed, 260 + i))
            ry = h * (0.1 + 0.25 * rnd(seed, 280 + i))
            pc = atmo(L, lit(L, shade(col, 0.06 if rnd(seed, 290 + i) < 0.5 else -0.06), k), fog)
            p = skia.Paint(AntiAlias=True, Color=sk(pc, 0.35 * stains),
                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, rx * 0.5))
            c.drawRect(_rect(x - rx, y - ry, x + rx, y + ry), p)
        # weather: a few soft stains and streaks, hashed along the wall
        n = int(max(2, w / 120.0))
        for i in range(n):
            x = l + w * rnd(seed, 300 + i)
            y = t + h * (0.2 + 0.75 * rnd(seed, 340 + i))
            rx = 20.0 + 70.0 * rnd(seed, 380 + i)
            ry = rx * (0.5 + 1.4 * rnd(seed, 420 + i))
            p = skia.Paint(AntiAlias=True, Color=sk(dark, 0.06 * stains),
                           MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, rx * 0.6))
            c.drawOval(_rect(x - rx, y - ry, x + rx, y + ry), p)
    grain(c, _rect(l, t, r, b), 0.22, 0.6, seed)


def window(c, l, t, r, b, L: Light, seed: int = 0, frame="#E9E4DA", lit_k: float = 0.0,
           lit_col=LIT_WARM, bars: int = 1, fog: float = 0.0, curtain: float = 0.0,
           reveal: float = 1.0, sill: bool = True, shutters=None, curtain_col=None) -> None:
    """A window from (l, t) to (r, b): the reveal's shadow, the glass (the sky reflected by day,
    the room's light by night when lit_k > 0), the frame and its bars, the sill."""
    w, h = r - l, b - t
    sky_hi = atmo(L, mix(L.sky[1], L.sky[2], 0.4), fog)
    deep = atmo(L, lit(L, hexc("#2C3444"), -0.4), fog)
    if lit_k > 0.01:
        room = atmo(L, lit_col, fog * 0.5)
        top = mix(deep, mix(room, (1, 1, 1), 0.25), lit_k)
        bot = mix(deep, shade(room, -0.12), lit_k)
        lin(c, _rect(l, t, r, b), (0, t), (0, b), [top, bot], [0.0, 1.0])
        if curtain > 0:
            cw = w * 0.32 * curtain
            base_c = hexc(curtain_col) if curtain_col is not None else shade(room, -0.25, 0.9)
            cc = mix(deep, mix(base_c, room, 0.45), lit_k)
            fill(c, _rect(l, t, l + cw, b), cc, 0.9)
            fill(c, _rect(r - cw * 0.6, t, r, b), cc, 0.9)
    else:
        # by day the glass is a darker mirror of the sky, a pale streak across it
        lin(c, _rect(l, t, r, b), (0, t), (0, b), [mix(sky_hi, deep, 0.35), mix(sky_hi, deep, 0.72),
                                                   deep], [0.0, 0.55, 1.0])
        if curtain > 0:
            cc = atmo(L, lit(L, hexc(curtain_col or "#E8DCC6"), -0.2), fog)
            fill(c, _rect(l + w * 0.05, t + h * 0.04, l + w * 0.05 + w * 0.3 * curtain, b), cc, 0.75)
            fill(c, _rect(r - w * 0.05 - w * 0.18 * curtain, t + h * 0.04, r - w * 0.05, b), cc, 0.6)
        sk_ = mix(sky_hi, (1, 1, 1), 0.4)
        P = np.array([[l + w * 0.15, t], [l + w * 0.42, t], [l + w * 0.02, b], [l - w * 0.25, b]])
        with _clip(c, _rect(l, t, r, b)):
            fill(c, P, sk_, 0.16 * (1.0 - L.night * 0.8))
    # the reveal: the wall's thickness throws a shadow on the glass from the top and the side away
    # from the sun
    if reveal > 0:
        sd = atmo(L, hexc("#1A1C26"), fog)
        d = max(1.0, min(w, h) * 0.14) * reveal
        sx = -1.0 if L.side > 0 else 1.0
        with _clip(c, _rect(l, t, r, b)):
            _soft_rect(c, l - d, t - d, r + d, t + d * 0.9, sd, 0.4 * (1 - lit_k * 0.6), d * 0.6)
            if sx > 0:
                _soft_rect(c, l - d, t, l + d * 0.8, b, sd, 0.3 * (1 - lit_k * 0.6), d * 0.5)
            else:
                _soft_rect(c, r - d * 0.8, t, r + d, b, sd, 0.3 * (1 - lit_k * 0.6), d * 0.5)
    fc = atmo(L, lit(L, hexc(frame), 0.3), fog)
    fw = max(0.8, min(w, h) * 0.06)
    if bars >= 1:
        mx = (l + r) * 0.5
        fill(c, _rect(mx - fw * 0.5, t, mx + fw * 0.5, b), fc, 0.95)
    if bars >= 2:
        my = t + h * 0.38
        fill(c, _rect(l, my - fw * 0.5, r, my + fw * 0.5), fc, 0.95)
    if shutters is not None:
        sc = hexc(shutters)
        for x0, x1, kk in ((l - w * 0.42, l - w * 0.04, 0.2), (r + w * 0.04, r + w * 0.42, 0.35)):
            fill(c, _rect(x0, t, x1, b), atmo(L, lit(L, sc, kk), fog))
            for j in range(int(h / max(3.0, w * 0.12))):
                y = t + (j + 0.5) * max(3.0, w * 0.12)
                fill(c, _rect(x0, y, x1, y + max(0.6, w * 0.03)),
                     atmo(L, lit(L, sc, -0.4), fog), 0.6)
    if sill:
        sc = atmo(L, lit(L, hexc(frame), 0.6), fog)
        fill(c, _rect(l - w * 0.08, b, r + w * 0.08, b + max(1.0, h * 0.06)), sc)
        _soft_rect(c, l - w * 0.06, b + h * 0.06, r + w * 0.06, b + h * 0.16,
                   atmo(L, hexc("#1A1C26"), fog), 0.22, h * 0.04 + 0.5)


_CURTAINS = ("#E8DCC6", "#D9B48A", "#A9C2C9", "#C98E7A", "#E3D2A0", "#9FAE8C", "#F0EBE0")


def _sill_things(c, cx, ww, sill_y, fh, L, seed, fog):
    """What lives on and under a window sill: a pot of plants, an air conditioner, nothing."""
    u = rnd(seed, 1)
    if u < 0.22:
        # a pot with a round green plant
        pc = atmo(L, lit(L, hexc("#B5653E"), 0.2), fog)
        px = cx + ww * (rnd(seed, 2) - 0.5) * 0.6
        pw = ww * 0.22
        fill(c, _rect(px - pw * 0.5, sill_y - pw * 0.7, px + pw * 0.5, sill_y), pc)
        gc = hexc(("#5E8A48", "#6E9A52", "#4E7A44")[int(rnd(seed, 3) * 3)])
        for k in range(5):
            ox = (rnd(seed, 10 + k) - 0.5) * pw * 1.6
            oy = -pw * (0.9 + 0.6 * rnd(seed, 20 + k))
            r = pw * (0.35 + 0.25 * rnd(seed, 30 + k))
            kk = 0.6 if (ox < 0) == (L.side < 0) else -0.1
            c.drawCircle(float(px + ox), float(sill_y + oy), float(r),
                         skia.Paint(AntiAlias=True, Color=sk(atmo(L, lit(L, gc, kk), fog))))
        if rnd(seed, 4) < 0.5:
            fc = hexc(("#E05A6A", "#F2C14E", "#F4F0E8")[int(rnd(seed, 5) * 3)])
            for k in range(3):
                c.drawCircle(float(px + (rnd(seed, 40 + k) - 0.5) * pw * 1.4),
                             float(sill_y - pw * (1.0 + 0.6 * rnd(seed, 50 + k))), float(pw * 0.12),
                             skia.Paint(AntiAlias=True, Color=sk(atmo(L, lit(L, fc, 0.5), fog))))
    elif u < 0.4:
        # an air conditioner hung under the window
        aw, ah = ww * 0.62, fh * 0.16
        ax = cx + (ww * 0.15 if rnd(seed, 6) < 0.5 else -ww * 0.15)
        ay = sill_y + fh * 0.1
        ac = atmo(L, lit(L, hexc("#E4E2DC"), 0.3), fog)
        fill(c, _rect(ax - aw * 0.5, ay, ax + aw * 0.5, ay + ah), ac)
        dk = atmo(L, lit(L, hexc("#8E8C88"), -0.3), fog)
        c.drawCircle(float(ax + aw * 0.18), float(ay + ah * 0.5), float(ah * 0.34),
                     skia.Paint(AntiAlias=True, Color=sk(dk, 0.8)))
        _soft_rect(c, ax - aw * 0.5, ay + ah, ax + aw * 0.5, ay + ah * 1.5,
                   atmo(L, hexc("#1A1C26"), fog), 0.25, ah * 0.2)
        # the drip streak below it
        _soft_rect(c, ax - aw * 0.05, ay + ah, ax + aw * 0.02, ay + ah + fh * 0.6,
                   atmo(L, hexc("#3A3630"), fog), 0.08, 1.5)


class _clip:
    def __init__(self, c, r):
        self.c, self.r = c, r

    def __enter__(self):
        self.c.save()
        self.c.clipRect(self.r, skia.ClipOp.kIntersect, True)

    def __exit__(self, *a):
        self.c.restore()


def roof_tiles(c, P, col, L: Light, seed: int = 0, rows: float = 9.0, fog: float = 0.0,
               channel: float = 14.0, snow: float = 0.0) -> None:
    """A tiled roof slope (polygon P, seen from the eave side): bands of tiles, light toward
    the ridge, the channels between tile rows as fine vertical shadows."""
    P = np.asarray(P, dtype=np.float64)
    l, t = P.min(0)
    r, b = P.max(0)
    hi = atmo(L, lit(L, col, 0.55), fog)
    lo = atmo(L, lit(L, col, -0.3), fog)
    lin(c, P, (0, t), (0, b), [hi, mix(hi, lo, 0.5), lo], [0.0, 0.6, 1.0])
    c.save()
    c.clipPath(path(P), skia.ClipOp.kIntersect, True)
    dark = atmo(L, lit(L, shade(col, -0.2), -0.8), fog)
    light = atmo(L, lit(L, shade(col, 0.12), 0.9), fog)
    n = int(max(2, rows))
    for i in range(n):
        y = t + (b - t) * (i + 1) / (n + 0.4)
        _soft_rect(c, l, y - 0.8, r, y + (b - t) / n * 0.25, dark, 0.35, 0.8)
        _soft_rect(c, l, y - (b - t) / n * 0.5, r, y - 0.6, light, 0.12, 1.0)
    x = l + channel * rnd(seed, 2)
    p = skia.Paint(AntiAlias=True, Color=sk(dark, 0.22), StrokeWidth=max(0.6, channel * 0.12))
    p.setStyle(skia.Paint.kStroke_Style)
    while x < r:
        c.drawLine(float(x), float(t), float(x + (b - t) * 0.02), float(b), p)
        x += channel * (0.85 + 0.3 * rnd(seed, int(x)))
    if snow > 0:
        sc = atmo(L, lit(L, hexc("#F4F6FA"), 0.6), fog)
        for i in range(n):
            y = t + (b - t) * (i + 0.6) / (n + 0.4)
            _soft_rect(c, l, y - (b - t) / n * 0.3, r, y + 0.5, sc, 0.7 * snow, 1.2)
    grain(c, path(P), 0.25, 0.5, seed + 5)
    c.restore()


def rail(c, x0, x1, y, h, col, L: Light, step: float = 9.0, fog: float = 0.0, w: float = 1.6,
         a: float = 1.0) -> None:
    """A railing from x0 to x1, its top at y, h tall: a top rail and balusters."""
    cc = atmo(L, lit(L, col, 0.3), fog)
    fill(c, _rect(x0, y, x1, y + max(1.0, w * 1.3)), cc, a)
    fill(c, _rect(x0, y + h - w, x1, y + h), cc, a * 0.9)
    x = x0 + step * 0.5
    while x < x1:
        fill(c, _rect(x - w * 0.4, y, x + w * 0.4, y + h), cc, a * 0.9)
        x += step


# ---------------------------------------------------------------------------------------------
# a block: houses in a row, shops, the school, dorms, offices
# ---------------------------------------------------------------------------------------------
def block(F, w: float, h: float, L: Light | None = None, floors: int = 4, bays: int = 8,
          seed: int = 0, wall="#E6DCCB", trim="#F2EEE6", frame="#E9E4DA", roof: str = "flat",
          roof_col="#5A5E68", ground: float = 1.0, shop: bool = False, awning=None,
          corridor: bool = False, rail_col="#E8ECEE", win=(0.5, 0.56), lights: float = 0.0,
          lit_col=LIT_WARM, cool: float = 0.0, sunline: float | None = None, fog: float = 0.0,
          shutters=None, balcony: float = 0.0, tiles=None, sign=None, res: float = 1.0,
          stains: float = 1.0, door: float | None = None, curtains: float = 0.4):
    """A building w by h world units seen from the front, its anchor the middle of its foot.

    floors x bays windows; ground: the ground floor's height in floors; shop: the ground floor a
    row of shop fronts (awning a colour for striped awnings); corridor: open corridors along
    every floor (a school); lit: the share of windows lit at night (lit_col; cool the share of
    those in a colder light); sunline: where the sun's light on the wall begins (0 .. 1); tiles:
    the colour of a tiled facade's fine grid; sign: a board colour over the shops; door: x of a
    door (0 .. 1 along the wall)."""
    L = L or F.light
    wall, trim, roof_col = hexc(wall), hexc(trim), hexc(roof_col)
    roof_h = {"flat": h * 0.035 + 6.0, "tile": min(h * 0.35, w * 0.22), "none": 0.0}[roof]
    over = w * 0.04 if roof == "tile" else 0.0
    l, r, t, b = -w * 0.5, w * 0.5, -h, 0.0

    def paint(c):
        wall_face(c, l, t, r, b, wall, L, seed, sunline, fog=fog, stains=stains)
        if tiles is not None:
            tc = atmo(L, lit(L, hexc(tiles), 0.0), fog)
            p = skia.Paint(AntiAlias=True, Color=sk(tc, 0.12), StrokeWidth=0.6)
            p.setStyle(skia.Paint.kStroke_Style)
            y = t + 6.0
            while y < b:
                c.drawLine(float(l), float(y), float(r), float(y), p)
                y += 6.0
        fh = h / (floors - 1 + ground)
        bw = w / bays
        trim_c = atmo(L, lit(L, trim, 0.45), fog)
        sd = atmo(L, hexc("#1A1C26"), fog)
        # floor bands with their shadows
        for f in range(1, floors):
            yb = b - fh * ground - fh * (f - 1)
            fill(c, _rect(l, yb - fh * 0.05, r, yb), trim_c, 0.9)
            _soft_rect(c, l, yb, r, yb + fh * 0.06, sd, 0.22, fh * 0.03)
        # windows
        for f in range(floors):
            if f == 0:
                y0, y1 = b - fh * ground, b
            else:
                y1 = b - fh * ground - fh * (f - 1)
                y0 = y1 - fh
            if f == 0 and shop:
                _shops(c, l, r, y0, y1, bays, L, seed, awning, sign, lit_col, fog)
                continue
            if corridor and f > 0:
                # the open corridor: a shadowed strip, the windows set back in it, the railing
                _soft_rect(c, l, y0, r, y1, sd, 0.18, 0.0)
                _soft_rect(c, l, y0, r, y0 + fh * 0.18, sd, 0.3, fh * 0.06)
            for j in range(bays):
                if door is not None and f == 0 and abs((j + 0.5) / bays - door) < 0.5 / bays:
                    dc = atmo(L, lit(L, hexc("#6B4A36"), 0.0), fog)
                    dl, dr = l + bw * (j + 0.18), l + bw * (j + 0.82)
                    fill(c, _rect(dl, y0 + fh * 0.12, dr, y1), dc)
                    _soft_rect(c, dl, y0 + fh * 0.12, dr, y0 + fh * 0.22, sd, 0.4, fh * 0.03)
                    continue
                ww, wh = bw * win[0], fh * win[1]
                cx = l + bw * (j + 0.5)
                wy0 = y0 + fh * (0.5 - win[1] * 0.5) - fh * 0.04
                u = rnd(seed * 131 + f, j + 7)
                lk = (1.0 if u < lights else 0.0) * L.night
                lc = LIT_COOL if rnd(seed * 17 + f, j + 3) < cool else lit_col
                lc = mix(lc, (1, 1, 1), 0.1 * rnd(seed + f, j + 11))
                v = rnd(seed * 7 + f, j + 101)
                lk *= 0.6 + 0.4 * rnd(seed * 3 + f, j + 41)
                window(c, cx - ww * 0.5, wy0, cx + ww * 0.5, wy0 + wh, L, seed + f * 31 + j,
                       frame, lk, lc, bars=2 if wh > ww * 1.2 else 1, fog=fog,
                       curtain=curtains * (0.5 + rnd(seed, j * 5 + f)) if v < 0.55 else 0.0,
                       sill=not corridor, shutters=shutters if v > 0.25 else None,
                       curtain_col=_CURTAINS[int(rnd(seed + f, j + 77) * len(_CURTAINS))])
                if lk > 0:
                    glow(c, cx, wy0 + wh * 0.5, max(ww, wh) * 1.1, lc, 0.12 * lk, SCREEN, 1.8)
                if not corridor and f > 0:
                    _sill_things(c, cx, ww, wy0 + wh, fh, L, seed * 11 + f * 13 + j, fog)
            if corridor and f > 0:
                rail(c, l, r, y1 - fh * 0.34, fh * 0.34, hexc(rail_col), L, step=fh * 0.12,
                     fog=fog, w=max(1.0, fh * 0.03))
            if balcony > 0 and f > 0:
                for j in range(bays):
                    if rnd(seed + 9 * f, j + 21) < balcony:
                        cx = l + bw * (j + 0.5)
                        bl, br = cx - bw * 0.42, cx + bw * 0.42
                        fill(c, _rect(bl, y1 - fh * 0.08, br, y1), trim_c)
                        rail(c, bl, br, y1 - fh * 0.36, fh * 0.28, hexc(rail_col), L,
                             step=fh * 0.1, fog=fog, w=max(0.8, fh * 0.025))
                        _soft_rect(c, bl, y1, br, y1 + fh * 0.07, sd, 0.25, fh * 0.03)
        # the roof
        if roof == "flat":
            pc = atmo(L, lit(L, shade(wall, -0.05), 0.5), fog)
            fill(c, _rect(l - 2, t - roof_h, r + 2, t + 2), pc)
            _soft_rect(c, l, t + 2, r, t + 2 + roof_h * 0.6, sd, 0.25, roof_h * 0.3)
            for i in range(int(rnd(seed, 900) * 3) + 1):
                bx = l + w * (0.15 + 0.7 * rnd(seed, 910 + i))
                bw_, bh_ = w * 0.05 + 10.0 * rnd(seed, 920 + i), 8.0 + 18.0 * rnd(seed, 930 + i)
                cc = atmo(L, lit(L, hexc("#B8B4AC"), 0.2 + 0.3 * rnd(seed, 940 + i)), fog)
                fill(c, _rect(bx, t - roof_h - bh_, bx + bw_, t - roof_h), cc)
        elif roof == "tile":
            P = np.array([[l - over, t + 2], [r + over, t + 2], [r - w * 0.06, t - roof_h],
                          [l + w * 0.06, t - roof_h]])
            roof_tiles(c, P, roof_col, L, seed, rows=max(4.0, roof_h / 9.0), fog=fog)
            ec = atmo(L, lit(L, shade(roof_col, -0.1), -0.5), fog)
            fill(c, _rect(l - over, t, r + over, t + 3.5), ec)
            _soft_rect(c, l, t + 3, r, t + 3 + max(4.0, h * 0.05), sd, 0.35, max(2.0, h * 0.02))
            rc = atmo(L, lit(L, shade(roof_col, -0.08), 0.2), fog)
            fill(c, _rect(l + w * 0.05, t - roof_h - 3.0, r - w * 0.05, t - roof_h + 1.0), rc)

    pad = 40.0
    top = h + roof_h + 40.0
    key = ("block", round(w), round(h), L, floors, bays, seed, wall, trim, hexc(frame), roof,
           roof_col, ground, shop, awning, corridor, rail_col, win, round(lights, 3), lit_col,
           round(cool, 3), sunline, round(fog, 3), shutters, balcony, tiles, sign, stains, door,
           curtains)
    return F.sprite(key, w + 2 * (pad + over), top + 20.0, paint, ox=w * 0.5 + pad + over, oy=top,
                    res=res)


def _shops(c, l, r, y0, y1, bays, L, seed, awning, sign, lit_col, fog):
    """A row of shop fronts in the ground floor: glass, the warm inside, awnings, a sign board."""
    w = r - l
    n = max(1, bays // 2)
    sw = w / n
    fh = y1 - y0
    sd = atmo(L, hexc("#1A1C26"), fog)
    for i in range(n):
        sl, sr = l + sw * i + sw * 0.06, l + sw * (i + 1) - sw * 0.06
        gt = y0 + fh * 0.3
        inside = atmo(L, mix(hexc("#3A3436"), lit_col, 0.25 + 0.6 * L.night), fog)
        lin(c, _rect(sl, gt, sr, y1), (0, gt), (0, y1), [mix(inside, (1, 1, 1), 0.15), inside],
            [0.0, 1.0])
        # goods on shelves inside: soft coloured blocks
        for k in range(6):
            bx = sl + (sr - sl) * (0.08 + 0.15 * k)
            by = gt + fh * (0.18 + 0.25 * rnd(seed + i, k))
            col = hexc(("#C9654E", "#E2B04C", "#6E9A6A", "#5C7FA6", "#D9D2C2", "#A46A8C")[
                int(rnd(seed + i, k + 9) * 6)])
            fill(c, _rect(bx, by, bx + (sr - sl) * 0.1, by + fh * 0.12),
                 atmo(L, lit(L, col, 0.1), fog), 0.55)
        if L.night > 0.3:
            glow(c, (sl + sr) * 0.5, y1 - fh * 0.2, sw * 0.6, lit_col, 0.25 * L.night, SCREEN, 1.6)
        fc = atmo(L, lit(L, hexc("#4A4642"), 0.1), fog)
        for x in (sl, sr):
            fill(c, _rect(x - 2, gt, x + 2, y1), fc)
        if sign is not None:
            sc = hexc(sign) if rnd(seed, i + 70) < 0.6 else shade(hexc(sign), 0.1, 1.0, 0.8)
            st, sb = y0 + fh * 0.05, y0 + fh * 0.24
            fill(c, _rect(sl, st, sr, sb), atmo(L, lit(L, sc, 0.35), fog))
            # abstract marks: a few pale blocks
            mk = atmo(L, lit(L, hexc("#F4EEDC"), 0.6), fog)
            nm = 2 + int(rnd(seed, i + 80) * 3)
            for k in range(nm):
                mw = (sr - sl) * 0.6 / nm
                mx = (sl + sr) * 0.5 - (sr - sl) * 0.3 + k * mw + mw * 0.15
                fill(c, _rect(mx, st + (sb - st) * 0.28, mx + mw * 0.7, sb - (sb - st) * 0.28), mk, 0.85)
        if awning is not None:
            ac = hexc(awning)
            at, ab = gt - fh * 0.04, gt + fh * 0.12
            P = np.array([[sl - 4, at], [sr + 4, at], [sr + 10, ab], [sl - 10, ab]])
            hi = atmo(L, lit(L, ac, 0.6), fog)
            lo = atmo(L, lit(L, ac, -0.2), fog)
            lin(c, P, (0, at), (0, ab), [lo, hi], [0.0, 1.0])
            stripes = atmo(L, lit(L, hexc("#F3EDE0"), 0.4), fog)
            k = 0
            x = sl - 10
            while x < sr + 10:
                if k % 2 == 0:
                    Q = np.array([[x + 3, at], [x + 3 + 9, at], [x + 9, ab], [x, ab]])
                    with _clipP(c, P):
                        fill(c, Q, stripes, 0.8)
                x += 9
                k += 1
            _soft_rect(c, sl - 6, ab, sr + 6, ab + fh * 0.12, sd, 0.3, fh * 0.04)


class _clipP:
    def __init__(self, c, P):
        self.c, self.P = c, P

    def __enter__(self):
        self.c.save()
        self.c.clipPath(path(self.P), skia.ClipOp.kIntersect, True)

    def __exit__(self, *a):
        self.c.restore()


# ---------------------------------------------------------------------------------------------
# the village house
# ---------------------------------------------------------------------------------------------
def house(F, w: float, h: float, L: Light | None = None, seed: int = 0, wall="#EDE6D8",
          base="#8E8A84", roof_col="#4C505A", door: float = 0.5, windows: int = 2,
          lights: float = 0.0, couplets: bool = False, lanterns: bool = False,
          chimney: float | None = 0.78, fog: float = 0.0, snow: float = 0.0, res: float = 1.0,
          open_door: float = 0.0, sunline: float | None = None):
    """A village house seen from its long side, its anchor the middle of its foot: a whitewashed
    wall over a stone base, a grey tiled roof with a ridge, a wooden door (open_door 0..1 shows
    the lit room behind it), small windows, at New Year red couplets by the door and lanterns."""
    L = L or F.light
    wall, base, roof_col = hexc(wall), hexc(base), hexc(roof_col)
    roof_h = h * 0.62
    over = w * 0.06
    l, r, t, b = -w * 0.5, w * 0.5, -h, 0.0
    warm = LIT_WARM

    def paint(c):
        wall_face(c, l, t, r, b, wall, L, seed, sunline, k=0.32, fog=fog, stains=1.6)
        bc = atmo(L, lit(L, base, 0.1), fog)
        fill(c, _rect(l, b - h * 0.16, r, b), bc)
        grain(c, _rect(l, b - h * 0.16, r, b), 0.4, 0.35, seed + 3)
        sd = atmo(L, hexc("#1A1C26"), fog)
        # the door
        dw, dh = w * 0.13, h * 0.68
        dx = l + w * door
        dl, dr, dt = dx - dw * 0.5, dx + dw * 0.5, b - dh
        fill(c, _rect(dl - 3, dt - 3, dr + 3, b), atmo(L, lit(L, hexc("#B9AE9C"), 0.2), fog))
        if open_door > 0:
            room = atmo(L, mix(warm, (1, 1, 1), 0.1), fog * 0.5)
            lin(c, _rect(dl, dt, dr, b), (0, dt), (0, b), [room, shade(room, -0.15)], [0.0, 1.0])
            leaf = atmo(L, lit(L, hexc("#6E4630"), -0.2), fog)
            fill(c, _rect(dl, dt, dl + dw * 0.5 * (1 - open_door) + 1, b), leaf)
            fill(c, _rect(dr - dw * 0.5 * (1 - open_door) - 1, dt, dr, b), leaf)
        else:
            dc = atmo(L, lit(L, hexc("#6E4630"), 0.0), fog)
            fill(c, _rect(dl, dt, dr, b), dc)
            fill(c, _rect(dx - 0.8, dt, dx + 0.8, b), atmo(L, hexc("#3A2418"), fog), 0.7)
            grain(c, _rect(dl, dt, dr, b), 0.3, 0.3, seed + 4)
        _soft_rect(c, dl, dt, dr, dt + dh * 0.08, sd, 0.4, dh * 0.03)
        if couplets:
            red = atmo(L, lit(L, hexc("#C8362E"), 0.3), fog)
            for x0 in (dl - dw * 0.42, dr + dw * 0.12):
                fill(c, _rect(x0, dt + dh * 0.05, x0 + dw * 0.3, b - dh * 0.12), red)
            fill(c, _rect(dl - dw * 0.1, dt - dh * 0.16, dr + dw * 0.1, dt - dh * 0.04), red)
            # a red diamond on each door leaf
            for xx in (dx - dw * 0.25, dx + dw * 0.25):
                y = dt + dh * 0.35
                s_ = dw * 0.17
                fill(c, np.array([[xx, y - s_], [xx + s_, y], [xx, y + s_], [xx - s_, y]]), red)
        # windows: small, with a wooden lattice
        for i in range(windows):
            u = (i + 0.5) / windows
            cx = l + w * (u * 0.8 + 0.1)
            if abs(cx - dx) < dw * 1.3:
                cx += dw * 1.6 * (1 if cx >= dx else -1)
            ww, wh = w * 0.11, h * 0.26
            wy = t + h * 0.3
            lk = lights * L.night
            window(c, cx - ww * 0.5, wy, cx + ww * 0.5, wy + wh, L, seed + i, "#8A6A50", lk, warm,
                   bars=2, fog=fog, curtain=0.0, sill=True)
            lc = atmo(L, lit(L, hexc("#7A5A42"), 0.0), fog)
            for k in range(1, 3):
                fill(c, _rect(cx - ww * 0.5 + ww * k / 3 - 0.6, wy, cx - ww * 0.5 + ww * k / 3 + 0.6,
                              wy + wh), lc, 0.8)
            if lk > 0:
                glow(c, cx, wy + wh * 0.5, ww * 1.6, warm, 0.25 * lk, SCREEN, 1.8)
        # the roof
        P = np.array([[l - over, t + 4], [r + over, t + 4], [r - w * 0.12, t - roof_h],
                      [l + w * 0.12, t - roof_h]])
        roof_tiles(c, P, roof_col, L, seed, rows=max(5.0, roof_h / 7.0), fog=fog,
                   channel=max(6.0, w * 0.018), snow=snow)
        ec = atmo(L, lit(L, shade(roof_col, -0.1), -0.6), fog)
        fill(c, np.array([[l - over - 6, t + 6], [r + over + 6, t + 6], [r + over, t - 2],
                          [l - over, t - 2]]), ec)
        _soft_rect(c, l, t + 6, r, t + 6 + h * 0.08, sd, 0.4, h * 0.03)
        # the ridge, its ends turned up
        rc = atmo(L, lit(L, shade(roof_col, -0.12), 0.1), fog)
        rt = t - roof_h
        R = np.array([[l + w * 0.1 - 10, rt - 9], [l + w * 0.12, rt - 3], [r - w * 0.12, rt - 3],
                      [r - w * 0.1 + 10, rt - 9], [r - w * 0.1 + 6, rt + 3], [l + w * 0.1 - 6, rt + 3]])
        fill(c, R, rc, smooth=True)
        if chimney is not None:
            cx = l + w * chimney
            cc = atmo(L, lit(L, hexc("#B7B0A4"), 0.3), fog)
            fill(c, _rect(cx - w * 0.025, rt - h * 0.18, cx + w * 0.025, rt + roof_h * 0.3), cc)
            fill(c, _rect(cx - w * 0.032, rt - h * 0.2, cx + w * 0.032, rt - h * 0.16),
                 atmo(L, lit(L, hexc("#8E877C"), 0.1), fog))
        if lanterns:
            for xx in (dl - dw * 0.3, dr + dw * 0.3):
                _lantern(c, xx, t + 10.0, h * 0.11, L, fog)

    pad = 50.0
    top = h + roof_h + h * 0.25 + 30.0
    key = ("house", round(w), round(h), L, seed, wall, base, roof_col, round(door, 3), windows,
           round(lights, 3), couplets, lanterns, chimney, round(fog, 3), round(snow, 2),
           round(open_door, 2), sunline)
    return F.sprite(key, w + 2 * (pad + over), top + 20.0, paint, ox=w * 0.5 + pad + over, oy=top,
                    res=res)


def _lantern(c, x, y, s, L, fog):
    """A red paper lantern hanging from (x, y), s tall, glowing."""
    red = hexc("#E0402E")
    fill(c, _rect(x - 0.6, y, x + 0.6, y + s * 0.25), atmo(L, hexc("#3A2A20"), fog))
    cy = y + s * 0.25 + s * 0.45
    rx, ry = s * 0.5, s * 0.42
    P = np.stack([x + rx * np.cos(np.linspace(0, 2 * math.pi, 28)),
                  cy + ry * np.sin(np.linspace(0, 2 * math.pi, 28))], 1)
    k = 0.6 + 0.4 * L.night
    hi = mix(lit(L, red, 0.5), hexc("#FF9A5A"), 0.5 * L.night)
    lin(c, P, (x - rx, 0), (x + rx, 0), [shade(hi, -0.1), hi, shade(hi, -0.15)], [0.0, 0.45, 1.0], a=k)
    gold = hexc("#E9B44C")
    fill(c, _rect(x - rx * 0.5, cy - ry - 1, x + rx * 0.5, cy - ry + s * 0.06), gold)
    fill(c, _rect(x - rx * 0.5, cy + ry - s * 0.06, x + rx * 0.5, cy + ry + 1), gold)
    fill(c, _rect(x - 0.8, cy + ry, x + 0.8, cy + ry + s * 0.3), gold, 0.9)
    if L.night > 0.2:
        glow(c, x, cy, s * 2.2, hexc("#FF7A3A"), 0.35 * L.night, SCREEN, 1.6)


# ---------------------------------------------------------------------------------------------
# city towers
# ---------------------------------------------------------------------------------------------
def tower(F, w: float, h: float, L: Light | None = None, seed: int = 0, glass="#7F97B2",
          frame="#C9CED4", floors: int | None = None, bays: int | None = None, lights: float = 0.0,
          cool: float = 0.75, fog: float = 0.0, crown: bool = True, res: float = 1.0,
          sunline: float | None = None, kind: str = "glass"):
    """A city tower seen from the front, its anchor the middle of its foot: a curtain wall of
    glass (kind 'glass') or a concrete grid of windows (kind 'grid'), the sky reflected down it by
    day, its windows lit by night (lit the share; cool the share of white office light)."""
    L = L or F.light
    glass, frame = hexc(glass), hexc(frame)
    floors = floors or max(6, int(h / 26.0))
    bays = bays or max(3, int(w / 22.0))
    l, r, t, b = -w * 0.5, w * 0.5, -h, 0.0

    def paint(c):
        sd = atmo(L, hexc("#1A1C26"), fog)
        if kind == "glass":
            sky_t = atmo(L, mix(L.sky[0], glass, 0.45), fog)
            sky_b = atmo(L, mix(L.sky[2], glass, 0.55), fog)
            deep = atmo(L, lit(L, shade(glass, -0.25), -0.5), fog)
            lin(c, _rect(l, t, r, b), (0, t), (0, b), [sky_t, mix(sky_t, sky_b, 0.5), sky_b, deep],
                [0.0, 0.4, 0.8, 1.0])
            s = L.side
            c0 = sk(atmo(L, lit(L, glass, 0.6), fog), 0.25 if s < 0 else 0.0)
            c1 = sk(atmo(L, lit(L, glass, 0.6), fog), 0.0 if s < 0 else 0.25)
            sh = skia.GradientShader.MakeLinear([skia.Point(l, 0), skia.Point(r, 0)], [c0, c1])
            c.drawRect(_rect(l, t, r, b), skia.Paint(AntiAlias=True, Shader=sh, BlendMode=SCREEN))
        else:
            wall_face(c, l, t, r, b, frame, L, seed, sunline, k=0.25, fog=fog, stains=0.6)
        fh = h / floors
        bw = w / bays
        fc = atmo(L, lit(L, frame, 0.25), fog)
        night = L.night
        for f in range(floors):
            y0 = t + f * fh
            for j in range(bays):
                x0 = l + j * bw
                u = rnd(seed * 977 + f, j)
                lk = night * (1.0 if u < lights else 0.0)
                if kind == "grid" or lk > 0:
                    lc = LIT_COOL if rnd(seed * 31 + f, j + 5) < cool else LIT_WARM
                    if lk > 0:
                        g = mix(lc, (1, 1, 1), 0.15 * rnd(seed + f, j + 9))
                        fill(c, _rect(x0 + bw * 0.12, y0 + fh * 0.18, x0 + bw * 0.88, y0 + fh * 0.86),
                             atmo(L, g, fog * 0.6), 0.9)
                    elif kind == "grid":
                        window(c, x0 + bw * 0.16, y0 + fh * 0.2, x0 + bw * 0.84, y0 + fh * 0.82, L,
                               seed + f * 7 + j, frame, 0.0, bars=0, fog=fog, sill=False,
                               reveal=0.6)
            fill(c, _rect(l, y0 + fh * 0.86, r, y0 + fh), fc, 0.55 if kind == "glass" else 0.0)
        if kind == "glass":
            for j in range(bays + 1):
                x = l + j * bw
                fill(c, _rect(x - 0.6, t, x + 0.6, b), fc, 0.45)
        if night > 0.3:
            # the lit floors glow a little into the dark
            glow(c, 0.0, t + h * 0.5, w * 0.8, LIT_COOL, 0.05 * night * lights, SCREEN, 1.4)
        if crown:
            cc = atmo(L, lit(L, shade(frame, -0.1), 0.4), fog)
            fill(c, _rect(l - 2, t - 8, r + 2, t), cc)
            fill(c, _rect(-w * 0.22, t - 8 - h * 0.025, w * 0.22, t - 8), cc)
            if night > 0.3:
                glow(c, 0.0, t - 8 - h * 0.025 - 6, 10.0, hexc("#FF5A4A"), 0.8 * night, SCREEN, 1.5)
        sh = skia.GradientShader.MakeLinear([skia.Point(0, b), skia.Point(0, b - h * 0.25)],
                                            [sk(sd, 0.35), sk(sd, 0.0)], [0.0, 1.0])
        c.drawRect(_rect(l, t, r, b), skia.Paint(AntiAlias=True, Shader=sh))
        grain(c, _rect(l, t, r, b), 0.12, 0.8, seed)

    pad = 30.0
    top = h + h * 0.05 + 40.0
    key = ("tower", round(w), round(h), L, seed, glass, frame, floors, bays, round(lights, 3),
           round(cool, 3), round(fog, 3), crown, sunline, kind)
    return F.sprite(key, w + 2 * pad, top + 10.0, paint, ox=w * 0.5 + pad, oy=top, res=res)
