"""The film: 《不重逢》 version 5, an ink handscroll in one take (bc/STORY.md, bc/DESIGN.md).

draw(F) paints the whole frame for the recording's time: the sheet; the layers of the scroll, far
to near, with the people and the boats among them; the soft margins; the colour of the hour; then
everything that gives light or keeps its own colour (the sun and moon, lanterns and windows, the
red kite); the inscriptions. It returns how dark the hour is (for the lyric line's colour).
"""
from __future__ import annotations

import math

import skia

from bc import lyrics
from bc.ink import air, things
from bc.ink.brush import GAMBOGE, INDIGO, INK, PAPER, VERMILION, WHITE, blur, hair
from bc.ink.core import CX, CY, H, W, clamp, ease, hexc, lerp, mix, rnd, sk, smooth
from bc.ink.figure import BOY, STAND, figure
from bc.ink.paper import grade, paper, veil

from . import acts, words
from .journey import (BANK, BANK2, BOAT_X, BOAT_Y, BP, CITY, END, FAR, FAR2, HILL, MID, NEAR,
                      SHORE_Y, SKYLINE, TILT, WATER, WATER_Y, X, ZOOM, hour, keys, speed, track)
from .scenery import HERON_X, LIGHTS, SPECK

LAYERS = {"skyline": SKYLINE, "city": CITY, "bank": BANK, "bank2": BANK2}
COOL = (0.86, 0.93, 1.0)                    # a window lit by a screen
LAMP = hexc("#F2A04A")
GOLD = hexc("#FFD98A")

# the sun (a flat red disc) and the moon: (time, x, y, alpha) in screen units
SUN = [(0.0, 1500.0, 372.0, 0.0), (2.0, 1500.0, 366.0, 0.9), (16.0, 1505.0, 330.0, 0.9),
       (30.0, 1530.0, 215.0, 0.85), (60.0, 1560.0, 120.0, 0.8),
       (80.0, 1580.0, 20.0, 0.6), (92.0, 1590.0, -80.0, 0.0), (148.0, 330.0, 150.0, 0.0),
       (153.0, 320.0, 190.0, 0.85), (176.0, 250.0, 420.0, 0.85),
       (181.0, 240.0, 470.0, 0.0), (276.6, 1490.0, 668.0, 0.0), (278.3, 1490.0, 640.0, 0.95),
       (300.0, 1490.0, 440.0, 0.95), (316.0, 1490.0, 400.0, 0.9), (END, 1490.0, 392.0, 0.9)]
MOON = [(237.0, 1480.0, 300.0, 0.0), (243.0, 1470.0, 260.0, 0.9), (259.0, 1380.0, 215.0, 0.95),
        (272.0, 1280.0, 220.0, 0.95), (278.2, 1240.0, 230.0, 0.0)]
# the kite, free at the end: (time, x, y, size, turn) in screen units
FREE = [(279.0, -120.0, 300.0, 56.0, 0.9), (282.0, 330.0, 205.0, 80.0, 0.6),
        (285.2, 820.0, 250.0, 96.0, 0.45), (289.0, 1180.0, 290.0, 76.0, 0.5),
        (296.0, 1400.0, 340.0, 50.0, 0.55), (304.0, 1478.0, 410.0, 28.0, 0.6),
        (311.0, 1490.0, 428.0, 14.0, 0.6)]


def cuts() -> list:
    """The film has no cuts."""
    return []


def free_kite(t: float) -> tuple:
    """The kite with nobody holding it (279 to 312): x, y, size, turn in screen units."""
    kx, ky, ks, kr = track(t, FREE)
    # it bobs on the wind, less as it goes far
    bob = ks / 80.0
    kx += 10.0 * bob * math.sin(t * 1.3)
    ky += 12.0 * bob * math.sin(t * 0.9 + 1.0)
    return kx, ky, ks, kr + 0.1 * math.sin(t * 1.7)


def tracks() -> list:
    """Everything that moves along keys, for bc.checks --tracks: (name, t0, t1, fn(t) -> (x, y) in
    1080p px). The camera's zoom and lift are given as the move they make at the frame's edge."""
    out = [("camera zoom", 0.0, END, lambda t: (keys(t, ZOOM) * 960.0, 0.0)),
           ("camera lift", 0.0, END, lambda t: (0.0, keys(t, TILT))),
           ("the boat", 19.9, END, lambda t: acts.boat_frame(t)[:2]),
           ("the sun, morning", 2.0, 92.0, lambda t: track(t, SUN)[:2]),
           ("the sun, evening", 153.0, 181.0, lambda t: track(t, SUN)[:2]),
           ("the sun, last", 278.3, END, lambda t: track(t, SUN)[:2]),
           ("the moon", 243.0, 278.0, lambda t: track(t, MOON)[:2]),
           ("the free kite", 279.0, 311.0, lambda t: free_kite(t)[:2])]
    for seed, _rider, k in acts.FLEET:
        out.append((f"boat {seed} of the others", k[0][0], k[-1][0], lambda t,
                    k=k: acts.fleet_at(k, t)[:2]))
    return out


def _lights(F, t: float, alpha: dict) -> None:
    """Lanterns and windows along the scroll, each lit at its moment. A light on a far layer is
    hidden by what stands in front of it: the layers nearer than its own are cut out of it.
    alpha: how present each layer is now (name -> 0..1)."""
    order = list(LAYERS)
    for n, name in enumerate(order):
        L = LAYERS[name]
        l, r = F.span(L.p, 40.0)
        front = [m for m in order[n + 1:] if m != "bank2" and alpha.get(m,
                0.0) > 0.01] if name in ("skyline", "city") else []
        lit = [q for q in LIGHTS if q[0] == name and l <= q[1] <= r and q[5] <= t <= q[6] + 1.5]
        if not lit:
            continue
        if front:
            F.c.saveLayer(None, None)
        with F.layer(L.p, L.py) as c:
            for _lay, x, y, kind, size, t_on, t_off in lit:
                k = smooth(clamp((t - t_on) / 0.7)) * (1.0 - smooth(clamp((t - t_off) / 1.0)))
                if k <= 0.01:
                    continue
                fl = 0.9 + 0.1 * math.sin(t * 5.0 + x * 0.37)
                if kind == "lantern":
                    c.drawOval(skia.Rect.MakeLTRB(x - size * 0.36, y, x + size * 0.36, y + size),
                               skia.Paint(AntiAlias=True, Color=sk(LAMP, k)))
                    things.glow(c, x, y + size * 0.5, size * 4.2, LAMP, 0.42 * k * fl)
                    things.glow(c, x, y + size * 0.5, size * 1.5, GOLD, 0.55 * k)
                    if name == "bank":
                        ry = WATER_Y + (WATER_Y - y) * 0.5
                        things.glow(c, x + 2.0 * math.sin(t * 1.7 + x), ry, size * 3.4, LAMP,
                                    0.22 * k * fl, sy=2.4)
                # a lit block's light lying on the water, wavering
                elif kind == "shine":
                    things.glow(c, x + 4.0 * math.sin(t * 1.3 + x * 0.05), 770.0, size * 0.85, GOLD,
                                0.13 * k * fl, sy=3.2)
                else:
                    w_, h_ = size
                    ix, iy = int(x * 3.1), int(y * 1.7)
                    v = rnd(ix, iy)
                    # someone puts a light out for a while, and on again
                    if rnd(ix + 5, iy) < 0.16:
                        ta = t_on + 2.5 + 9.0 * rnd(ix + 6, iy)
                        tb = ta + 1.5 + 5.0 * rnd(ix + 7, iy)
                        dark = smooth(clamp((t - ta) / 0.3)) * (1.0 - smooth(clamp((t - tb) / 0.3)))
                        k *= 1.0 - dark
                    c.drawRect(skia.Rect.MakeXYWH(x, y, w_, h_),
                               skia.Paint(AntiAlias=True, Color=sk(COOL if v > 0.88 else mix(GOLD,
                                   LAMP, 0.55 * v), (0.6 + 0.35 * rnd(ix + 3, iy)) * k)))
                    if name == "bank":
                        things.glow(c, x + w_ / 2, y + h_ / 2, 26.0, GOLD, 0.3 * k)
                        ry = WATER_Y + (WATER_Y - y) * 0.5
                        things.glow(c, x + w_ / 2, ry, 22.0, GOLD, 0.12 * k, sy=2.6)
        if front:
            for m in front:                                   # what stands nearer hides them
                M = LAYERS[m]
                ml, mr = F.span(M.p, 60.0)
                with F.layer(M.p, M.py) as c:
                    c.clipRect(skia.Rect.MakeLTRB(ml, -5000.0, mr, WATER_Y))
                    M.lay(c, ml, mr, F.scale, skia.Paint(Alphaf=clamp(alpha[m]),
                                                         BlendMode=skia.BlendMode.kDstOut))
            F.c.restore()


def draw(F) -> float:
    t = F.t
    hr = hour(t)
    F.cam_x, F.cam_y, F.zoom = X(t), keys(t, TILT), keys(t, ZOOM)
    sheet = paper(F.w, F.h)
    with F.device() as c:
        c.drawImage(sheet, 0, 0)

    def up(a, b):
        return smooth(clamp((t - a) / (b - a)))
    # the opening comes up out of the bare sheet, far things first; the rain washes the far away;
    # at the drop the city goes back into the mist and the marsh comes out of it
    a_far, a_mid, a_bank, a_water = up(0.4, 4.0), up(2.0, 5.6), up(3.8, 7.8), up(5.5, 9.0)
    washed = 1.0 - up(178.4, 183.0)
    a_hill = a_bank * washed
    a_blocks = up(233.5, 239.0) * (1.0 - up(259.2, 262.0))
    a_city = 1.0 - up(259.3, 262.4)
    a_marsh = up(260.6, 264.8)
    light: list = []
    FAR.draw(F, a=a_far * washed, soft=(1.0 - a_far) * 7.0 + (1.0 - washed) * 5.0)
    FAR2.draw(F, a=up(261.0, 266.0) * (1.0 - up(300.0, 312.0)))
    with F.layer(MID.p, MID.py) as c:
        l, r = F.span(MID.p, 300.0)
        air.mist(c, t, l, r, 584.0, 60.0, a=0.42 * hr.mist * a_mid, seed=2, drift=3.0)
    MID.draw(F, a=a_mid * washed, soft=(1.0 - a_mid) * 7.0 + (1.0 - washed) * 5.0)
    a_sky = up(234.5, 240.5) * (1.0 - up(259.2, 262.0))
    SKYLINE.draw(F, a=a_sky, soft=1.0 + (1.0 - a_sky) * 4.0)
    if a_sky > 0.01:
        with F.layer(SKYLINE.p, SKYLINE.py) as c:
            l, r = F.span(SKYLINE.p, 300.0)
            air.mist(c, t, l, r, 600.0, 70.0, a=0.34 * a_sky, seed=8, drift=2.0)
    HILL.draw(F, a=a_hill * 0.95, soft=(1.0 - a_bank) * 6.0)
    CITY.draw(F, a=a_blocks * 0.95, soft=(1.0 - a_blocks) * 3.0)
    with F.layer(HILL.p, HILL.py) as c:
        l, r = F.span(HILL.p, 300.0)
        air.mist(c, t, l, r, 612.0, 34.0, a=0.5 * hr.mist * a_bank, seed=5, drift=5.0)
    BANK.draw(F, a=a_bank * a_city, soft=(1.0 - a_bank) * 6.0 + (1.0 - a_city) * 4.0)
    BANK2.draw(F, a=a_marsh, soft=(1.0 - a_marsh) * 4.0)
    with F.layer(BANK.p) as c:
        if 9.0 < t < 40.0:
            air.smoke(c, t, 596.0, SHORE_Y - 100.0, 120.0, a=0.3 * a_bank, seed=3)
        acts.grandmother(c, t)
        acts.others(F, c, t, light)
        acts.he(F, c, t, light)
        acts.boarding(c, t)
        acts.petals(c, t)
        acts.harvesters(c, t)
        acts.on_bridges(F, c, t)
    acts.apparition(F, t, light)
    # the far shore again, in the water: nearly a mirror when the river is slow, broken when it runs
    # or rains
    rain = up(178.1, 181.5) * (1.0 - up(198.5, 203.5))
    rough = 0.3 + 0.7 * clamp(speed(t) / 95.0) + 0.7 * rain
    BANK.mirror(F, WATER_Y, 460.0, a=0.24 * a_bank * a_city, rough=rough, seed=1.0)
    BANK2.mirror(F, WATER_Y, 300.0, a=0.24 * a_marsh, rough=rough, seed=2.0)
    WATER.draw(F, a=a_water)
    with F.layer(0.0) as c:
        # the sea: one long line where the water ends
        if t > 279.0:
            a_sea = up(279.5, 284.0)
            for i in range(9):
                xa = -700.0 + 400.0 * i + 60.0 * rnd(7, i)
                hair(c, [(xa, 640.0 + 1.5 * rnd(8, i)), (xa + 250.0 + 110.0 * rnd(9, i),
                                                         640.0 + 1.5 * rnd(10, i))], 1.3,
                                                         mix(INDIGO, INK, 0.4),
                     0.4 * a_sea)
        air.ripples(c, t, (-300, 690, 2220, 1060), 26, seed=6, a=0.24 * a_water,
                    drift=speed(t) * 0.9)
        acts.fleet(c, t, rough)
        if t >= 3.5:
            c.saveLayer(None, skia.Paint(Alphaf=float(a_bank)))
            acts.boat(F, c, t, rough)
            c.restore()
        if 22.0 < t < 86.0:
            air.swallows(c, t, (300, 430, 1750, 760), n=4, s=8.0, a=0.75 * up(22.0,
                    26.0) * (1.0 - up(80.0, 86.0)), seed=3)
        if 146.0 < t < 181.0:
            air.skein(c, t, 380.0 + 14.0 * (t - 146.0), 250.0 + 2.0 * (t - 146.0), n=11, s=8.0,
                      a=0.6 * up(146.0, 150.0) * (1.0 - up(176.0, 181.0)), seed=5)
        if rain > 0.01:
            air.rings(c, t, (-200, 690, 2120, 1080), int(60 * rain), seed=4, a=0.34 * rain)
    rooms = lyrics.rooms(F.tl, t)
    # the nearest reeds leave the lyric line open water to stand on
    if rooms:
        F.c.saveLayer(None, None)
    NEAR.draw(F, a=0.9, soft=1.2)
    if rooms:
        with F.screen() as c:
            for l, r, k in rooms:
                gone = skia.Paint(AntiAlias=True, Color=sk((0.0, 0.0, 0.0), k),
                                  BlendMode=skia.BlendMode.kDstOut)
                gone.setMaskFilter(blur(36.0))
                c.drawRect(skia.Rect.MakeLTRB(l - 36.0, 760.0, r + 36.0, H + 240.0), gone)
        F.c.restore()
    with F.screen() as c:
        if rain > 0.01:
            air.rain(c, t, (-100, -40, 2020, 1120), int(240 * rain), seed=3, a=0.34 * rain)
    with F.device() as c:
        veil(c, sheet, F.w, F.h, left=150.0 * F.scale, right=230.0 * F.scale)
        grade(c, F.w, F.h, hr)
    # ---- what gives light, or keeps its own colour whatever the hour ----------------------------
    with F.screen() as c:
        if hr.night > 0.3:
            air.stars(c, t, 70, (0, 0, 1920, 520),
                      a=0.75 * clamp((hr.night - 0.3) / 0.6) * up(238.0,
                          244.0) * (1.0 - up(274.0, 278.0)), seed=4)
        sx, sy, sa = track(t, SUN)
        if sa > 0.01:
            c.save()
            # it rises out of the sea: the water's edge hides the rest of it
            if t > 270.0:
                c.clipRect(skia.Rect.MakeLTRB(0, 0, W, CY + (640.0 - CY) * F.zoom))
            things.sun(c, sx, sy, 36.0, a=sa * up(1.0, 4.5))
            c.restore()
        mx, my, ma = track(t, MOON)
        if ma > 0.01:
            things.moon(c, mx, my, 30.0, a=ma)
            with F.layer(0.0) as c2:                       # the moon on the water
                things.glow(c2, mx, 800.0, 150.0, (0.98, 0.96, 0.88), 0.2 * ma, sy=3.2)
    glow_k = up(239.0, 247.0) * (1.0 - up(259.05, 261.5))
    # the city's own light on the air above it
    if glow_k > 0.01:
        with F.screen() as c:
            things.glow(c, 1000.0, 640.0, 1100.0, LAMP, 0.11 * glow_k, sy=0.36)
    _lights(F, t, {"skyline": a_sky, "city": a_blocks * 0.95, "bank": a_bank * a_city,
                   "bank2": a_marsh})
    with F.layer(0.0) as c:
        lx, ly, lk = acts.boat_lamp(t)
        if lk > 0.01:
            things.lantern(c, lx - 5.0, ly, 16.0, lit=lk)
            things.glow(c, lx, ly + 70.0, 60.0, LAMP, 0.2 * lk, sy=2.2)
    for kind, p, x, y, s, rot, hand, a, col, wd in light:
        with F.layer(p) as c:
            if kind == "kite":
                things.string(c, hand, (x, y), 0.07, a=0.5 * a,
                              col=INK if hr.night < 0.5 else WHITE)
                things.kite(c, x, y, s, rot, t, col=col, a=a, wind=(wd if abs(wd) > 0.15 else 0.15,
                        0.12))
            # he, on the bridge in the city: white, his kite held to him
            else:
                things.glow(c, x, y - s * 0.6, s * 1.8, (1.0, 0.96, 0.9), 0.28 * a)
                P = STAND.but(face=-1.0, lh=(0.55, -0.35, 0.0), rh=(0.5, -0.3, 0.0))
                J = figure(c, x, y, s, P, BOY, col=WHITE, a=a, face_col=(1.0, 0.98, 0.94), seed=2)
                things.kite(c, float(J["hand"][0]) - 8.0, float(J["hand"][1]) - 10.0, 30.0,
                            0.1 * math.sin(t * 0.8), t, a=a, wind=(-0.35, 1.0), flutter=0.5,
                            tail=0.4)
    # far behind over the mountains, his kite still shows: a red point in the sky, until the rain
    if 140.0 < t < 184.0:
        a_sp = up(141.0, 147.0) * (1.0 - up(178.3, 182.6))
        with F.layer(FAR.p, FAR.py) as c:
            dx, dy = -70.0 * up(163.08, 178.0), -46.0 * up(163.08, 178.0)
            x, y = SPECK[0] + dx + 5.0 * math.sin(t * 0.6), SPECK[1] + dy + 4.0 * math.sin(t * 0.9)
            things.glow(c, x, y, 26.0, VERMILION, 0.3 * a_sp)
            things.kite(c, x, y, 13.0, -0.4, t, a=a_sp, wind=(-1.0, 0.2))
    # the white birds of the marsh: one stands in the reeds; at the sunrise they rise
    if 262.0 < t < 300.0:
        with F.layer(BP) as c:
            a_h = up(263.0, 266.0)
            for i in range(3):
                hx0 = HERON_X + (0.0, 230.0, -330.0)[i]
                u = clamp((t - 278.1 - 0.5 * i) / 14.0)
                if u <= 0:
                    hair(c, [(hx0, SHORE_Y + 4), (hx0 + 1, SHORE_Y - 20)], 1.1, WHITE, 0.9 * a_h)
                    c.drawOval(skia.Rect.MakeLTRB(hx0 - 9, SHORE_Y - 34, hx0 + 9, SHORE_Y - 18),
                               skia.Paint(AntiAlias=True, Color=sk(WHITE, 0.95 * a_h)))
                    hair(c, [(hx0 + 6, SHORE_Y - 30), (hx0 + 10,
                                                       SHORE_Y - 46 + 2 * math.sin(t * 0.7 + i)),
                                                       (hx0 + 18, SHORE_Y - 46)], 1.6, WHITE,
                                                       0.95 * a_h, curve=True)
                else:
                    bx_ = hx0 + 760.0 * u ** 1.2
                    by_ = SHORE_Y - 30 - 330.0 * u ** 0.8
                    things.bird(c, bx_, by_, 20.0 - 8.0 * u, math.sin(t * 6.5 + i), WHITE,
                                0.95 * (1.0 - smooth(clamp((u - 0.75) / 0.25))))
    with F.screen() as c:
        if 280.5 < t < 306.0:
            air.skein(c, t, -160.0 + 78.0 * (t - 280.5), 150.0 + 4.0 * (t - 280.5), n=9, s=9.0,
                      a=0.6 * (1.0 - up(300.0, 306.0)), seed=9)
        # his kite, free, goes over the boat on the wind and into the sun
        if 279.0 < t < 312.0:
            kx, ky, ks, kr = free_kite(t)
            ka = up(279.2, 280.6) * (1.0 - up(307.5, 311.5))
            things.kite(c, kx, ky, ks, kr, t, a=ka, wind=(-0.55, 0.7), flutter=1.3)
            # its string, loose, trailing under it
            P = [(kx, ky), (kx - ks * 0.9, ky + ks * 1.6),
                 (kx - ks * 0.5 + ks * 0.5 * math.sin(t * 1.4), ky + ks * 3.3),
                 (kx - ks * 1.3, ky + ks * 4.6 + ks * 0.3 * math.sin(t * 2.0))]
            hair(c, P, 1.0, INK, 0.5 * ka, curve=True)
    words.draw(F, hr.night)
    # the scroll's end: the picture goes back into the sheet
    out = up(330.2, 334.8)
    if out > 0:
        with F.device() as c:
            c.drawImage(sheet, 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=float(out)))
    return hr.night
