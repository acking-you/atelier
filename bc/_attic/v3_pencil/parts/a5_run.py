"""Part 5a, the run back (278.083 to 288.36).

  278.083  the hit: the overpass from the side; the Boy turns from the Man and runs off LEFT,
           laughing; a beat later the Man runs after him with the hat held to his chest; the
           camera follows them and comes down to them
  280.86   the road runs backward: a ginkgo trunk passes close to the lens and behind it the
           campus avenue at dusk, going gold, leaves blowing
  283.08   the green train sweeps across the foreground and leaves behind the school in the
           afternoon, the exam papers flying back up into its windows, which close after them
  285.31   a concrete pole passes close to the lens: the village road in the morning, the sun low
           ahead of them; it carries on into a5_field without a cut

The light runs back through the day. The places are drawn side by side, each clipped to its side
of the thing passing the lens (its middle crosses the frame's middle on the bar); the runners
are drawn in each place, in that place's light, at the same screen place.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import skia

from bc.book import world as w
from bc.book.act import Persp
from bc.book.canvas import Cam, MOODS, mix_mood
from bc.book.compose import keep
from bc.book.core import A, BAND_BOT, BAND_TOP, H, W, clamp, ease, ease_io, ease_out, ellipse, hexc, lerp, mix, \
    rnd, seg, shade, smooth
from bc.book.pencil import fill, glow, line, loop, wash

from . import _campus as cmp
from . import _city as cty
from . import _run as run
from . import _school as sch

SPAN = (278.083, 288.36)

T_TRUNK, T_TRAIN, T_POLE = 280.8606, 283.0828, 285.305
NEAR = 4.0                                 # the parallax of the things passing the lens
TRAIN_V, TRAIN_L = 4000.0, 2600.0          # the train's speed over the screen, its length (px)
Z1 = run.K / cty.OV_S                      # the push in on the overpass, to the run's scale
ZC = (cty.OV_Y * Z1 - run.RUN_Y) / (Z1 - 1.0)
NIGHT = replace(MOODS["night"], tint=hexc("#CBC4CA"))      # the lamps light them


def _near_x(t: float, t_mid: float) -> float:
    """Screen x of a thing on the near layer whose middle crosses the frame's middle at t_mid."""
    return 960.0 - NEAR * (run.cam_x(t) - run.cam_x(t_mid))


def _zoom(t: float) -> float:
    return lerp(1.0, Z1, ease_io(seg(t, 278.35, 279.75), 2.0))


# ---------------------------------------------------------------------------------------------
# the places
# ---------------------------------------------------------------------------------------------
def overpass(F, t: float) -> None:
    F.mood = NIGHT
    F.cam = Cam()
    with F.screen():
        # the sky above the band's top, which the push in brings down into the picture
        wash(F, A((-60, -60), (W + 60, -60), (W + 60, H + 60), (-60, H + 60)), F.mood.sky0, 1.0, seed=1, edge=0.0,
             inset=0, tex=0.0)
    pr = Persp(cty.OV.horizon, cty.OV.cam_h, cty.OV.f, ox=run.cam(t))
    S = cty.OV_S

    def people(G):
        run.runners(G, t, lambda x: 960.0 + (x - run.cam(t)) * S, cty.OV_Y, S, shadow_a=0.18)
    with F.screen(), cty.zoom_about(F, _zoom(t), 960.0, ZC):
        cty.overpass_side(F, t, people, bloom=0.8 * (1.0 - smooth(seg(t, 278.3, 279.4))), pr=pr)


GOLD_DUSK = mix_mood(MOODS["golden"], MOODS["dusk"], 0.3)


def avenue(F, t: float) -> None:
    """The campus ginkgo avenue at dusk: the gold trees in a row, the buildings behind them, the
    paving carpeted in leaves, more leaves blowing past."""
    F.mood = GOLD_DUSK
    F.cam = Cam(run.cam_x(t), 540.0, 1.0)
    w.sky(F)
    with F.layer(0.0):
        w.sun(F, 380.0, 520.0, 32.0)
        w.clouds(F, (900.0, 1600.0), 230.0, 70.0, seed=81, drift=3.0, a=0.8)
    with F.layer(0.3):
        l, tp, r, b = F.view(60)
        for k in range(int(l // 1500) - 1, int(r // 1500) + 1):
            x0 = 1500.0 * k
            sch.building(F, x0 + 60.0, 770.0, x0 + 900.0, 400.0 + 40.0 * rnd(k, 1), floors=4, cols=8, seed=82 + k % 3,
                         col=hexc("#E2D6C2"), door=False, line_a=0.5)
    with F.layer(0.65):
        l, tp, r, b = F.view(60)
        for j in range(int(l // 360) - 1, int(r // 360) + 2):
            w.tree(F, j * 360.0 + 60.0 * rnd(j, 3), 790.0, 430.0 + 60.0 * rnd(j, 4), kind="ginkgo", seed=30 + j % 9)
    with F.layer(1.0):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 790), (r, 790), (r, 1000), (l, 1000)), cmp.PAVE, 1.0, seed=84, edge=0.0, grad=0.05, inset=0,
             tex=0.8)
        line(F, A((l, 790), (r, 790)), 1.4, a=0.5, seed=85)
        cmp.leaf_carpet(F, 795.0, 990.0, seed=86)
        run.runners(F, t, run.X1, run.RUN_Y, run.K)
    cmp.leaves(F, t, n=40, seed=87, gusts=(280.86, 281.97), size=14.0, wind=900.0)


AFTERNOON = mix_mood(MOODS["noon"], MOODS["golden"], 0.3)
SCH_L, SCH_R, SCH_B, SCH_T, FLOORS, COLS = 300.0, 1900.0, 760.0, 250.0, 4, 12


def _paper_flights() -> list:
    """The papers flying back: each from somewhere over the playground up into a window, landing
    at its own time; each window closes once its papers are in."""
    out = []
    for k in range(40):
        i, j = int(rnd(k, 1) * FLOORS), int(rnd(k, 2) * COLS)
        t1 = 283.25 + 1.6 * rnd(k, 3)
        dur = 0.75 + 0.5 * rnd(k, 4)
        out.append(dict(i=i, j=j, t0=t1 - dur, t1=t1, dx=(rnd(k, 5) - 0.5) * 900.0, dy=260.0 + 380.0 * rnd(k, 6),
                        s=16.0 + 10.0 * rnd(k, 7), k=k))
    return out


FLIGHTS = _paper_flights()
SHUT = {}
for _f in FLIGHTS:
    SHUT[(_f["i"], _f["j"])] = max(SHUT.get((_f["i"], _f["j"]), 0.0), _f["t1"])


def school(F, t: float) -> None:
    """The school in the afternoon: the building behind the running track; the exam papers fly
    back up into its open windows, which shut behind them."""
    F.mood = AFTERNOON
    F.cam = Cam(run.cam_x(t), 540.0, 1.0)
    w.sky(F)
    with F.layer(0.0):
        w.clouds(F, (300.0, 1100.0, 1700.0), 220.0, 80.0, seed=91, drift=4.0)
    with F.layer(0.35):
        def opened(i, j):
            return 1.0 - smooth(seg(t, SHUT.get((i, j), 0.0) + 0.05, SHUT.get((i, j), 0.0) + 0.4)) \
                if (i, j) in SHUT else 0.0
        x0 = 960.0 + (run.cam_x(283.9) - 960.0) * 0.35 - 800.0
        rects = sch.building(F, x0, SCH_B, x0 + (SCH_R - SCH_L), SCH_T, floors=FLOORS, cols=COLS, seed=92,
                             opened=opened)
        sch.flag(F, x0 + (SCH_R - SCH_L) + 140.0, SCH_B, 560.0, seed=93)
        win = {(i, j): F.S(A(((rc[0] + rc[2]) / 2, (rc[1] + rc[3]) / 2)))[0] / F.scale for i, j, rc in rects}
    with F.layer(0.6):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 770), (r, 770), (r, 800), (l, 800)), hexc("#9AA88A"), 1.0, seed=94, edge=0.0, inset=0, tex=0.7)
        for j in range(int(l // 300) - 1, int(r // 300) + 2):
            w.tree(F, j * 300.0 + 80.0 * rnd(j, 5), 790.0, 300.0 + 60.0 * rnd(j, 6), kind="camphor", seed=40 + j % 7)
    with F.layer(1.0):
        l, tp, r, b = F.view(60)
        wash(F, A((l, 800), (r, 800), (r, 1000), (l, 1000)), hexc("#C8705A"), 1.0, seed=95, edge=0.0, grad=0.05,
             light=(0, -1), inset=0, tex=0.8)
        for yy in (806.0, 870.0, 940.0):
            line(F, A((l, yy), (r, yy)), 3.0, hexc("#F4EEE2"), 0.8, seed=int(yy), wob=0.3, twice=0)
        run.runners(F, t, run.X1, run.RUN_Y, run.K)
    # the papers, in screen units, home into their windows
    with F.screen():
        for f in FLIGHTS:
            if not f["t0"] <= t < f["t1"]:
                continue
            tgt = win.get((f["i"], f["j"]))
            if tgt is None:
                continue
            u = (t - f["t0"]) / (f["t1"] - f["t0"])
            e = ease_out(u, 2.4)
            x = tgt[0] + f["dx"] * (1.0 - e) + 40.0 * math.sin(u * 7.0 + f["k"]) * (1.0 - e)
            y = tgt[1] + f["dy"] * (1.0 - e)
            s = f["s"] * (1.0 - 0.6 * e)
            ang = (1.0 - u) * (4.0 + 3.0 * rnd(f["k"], 8)) + f["k"]
            fl = 0.25 + 0.75 * abs(math.cos(ang))
            Q = np.array([[-s, -s * 0.7 * fl], [s, -s * 0.7 * fl], [s, s * 0.7 * fl], [-s, s * 0.7 * fl]])
            c, sn = math.cos(ang * 0.4), math.sin(ang * 0.4)
            Q = Q @ np.array([[c, sn], [-sn, c]]) + (x, y)
            wash(F, Q, hexc("#FBF8F0"), 1.0, seed=f["k"], edge=0.1, tex=0)
            loop(F, Q, 1.0, a=0.5, seed=f["k"], twice=0)


def village(F, t: float) -> None:
    run.village(F, t, runners_fn=lambda G: run.runners(G, t, run.X1, run.RUN_Y, run.K))


# ---------------------------------------------------------------------------------------------
# the things passing the lens
# ---------------------------------------------------------------------------------------------
def _trunk(F, x: float) -> None:
    """A ginkgo trunk right at the lens, dark against the gold, a few leaves at its top."""
    col = hexc("#4A3A30")
    P = A((x - 150, BAND_TOP - 60), (x + 135, BAND_TOP - 60), (x + 160, BAND_BOT + 60), (x - 170, BAND_BOT + 60))
    wash(F, P, col, 1.0, seed=1, edge=0.05, grad=0.25, light=(-1, 0), inset=0, tex=0.8)
    for k in range(7):
        bx = x - 110.0 + 36.0 * k + 10.0 * rnd(k, 1)
        line(F, A((bx, BAND_TOP - 40), (bx + 8.0 * (rnd(k, 2) - 0.5), BAND_BOT + 40)), 3.0, shade(col, -0.2), 0.6,
             seed=k, wob=1.5, twice=0)
    line(F, A((x - 150, BAND_TOP - 60), (x - 170, BAND_BOT + 60)), 6.0, hexc("#E9B949"), 0.5, seed=9, wob=0.6,
         twice=0)
    for k in range(9):
        lx = x - 200.0 + 400.0 * rnd(k, 3)
        ly = BAND_TOP + 10.0 + 60.0 * rnd(k, 4)
        fill(F, cmp.leaf_shape(lx, ly, 30.0 + 14.0 * rnd(k, 5), rnd(k, 6) * 6.28), mix(cmp.GOLD, cmp.GOLD_DARK,
                                                                                         rnd(k, 7)), 1.0)


def _train(F, tail: float) -> None:
    """The green train right at the lens, rushing right: two cars of windows streaming light."""
    g = hexc("#4F7D5C")
    for c in range(2):
        l = tail + c * (TRAIN_L / 2.0)
        r = l + TRAIN_L / 2.0 - 24.0
        if r < -100 or l > W + 100:
            continue
        body = A((l, 170), (r - 120, 170), (r, 260), (r, 1010), (l, 1010))
        wash(F, body, g, 1.0, seed=c, edge=0.05, grad=0.1, light=(0, -1), inset=0, tex=0.6)
        wash(F, A((l, 720), (r, 720), (r, 760), (l, 760)), hexc("#E9D9A6"), 1.0, seed=c + 2, edge=0.0, inset=0,
             tex=0.4)
        for j in range(4):
            wl = l + 60.0 + j * (TRAIN_L / 2.0 - 140.0) / 4.0
            wr = wl + (TRAIN_L / 2.0 - 140.0) / 4.0 - 70.0
            Wq = A((wl, 300), (wr, 300), (wr, 620), (wl, 620))
            wash(F, Wq, hexc("#FFE9B8"), 1.0, seed=c * 10 + j, edge=0.02, tex=0.2)
            for q in range(3):
                yy = 360.0 + 100.0 * q
                line(F, A((wl + 20, yy), (wr - 20, yy)), 26.0, hexc("#E7C890"), 0.5, seed=c * 30 + j * 3 + q,
                     wob=0.1, taper=0.9, twice=0)
            loop(F, Wq, 3.0, a=0.6, seed=c * 10 + j, twice=0)
        loop(F, body, 3.0, a=0.7, seed=c + 5, twice=0)
        for k in range(10):
            yy = 200.0 + 80.0 * k + 30.0 * rnd(c * 10 + k, 1)
            line(F, A((l - 300.0 * rnd(k, 2) - 100, yy), (l + 200, yy)), 2.0, hexc("#FFFFFF"), 0.3, seed=k, wob=0.0,
                 taper=0.2, twice=0)


def _pole(F, x: float) -> None:
    """A concrete pole right at the lens."""
    col = hexc("#B7B1A6")
    P = A((x - 120, BAND_TOP - 60), (x + 112, BAND_TOP - 60), (x + 118, BAND_BOT + 60), (x - 126, BAND_BOT + 60))
    wash(F, P, col, 1.0, seed=3, edge=0.05, grad=0.3, light=(-1, 0), inset=0, tex=0.9)
    loop(F, P, 3.0, a=0.6, seed=3, twice=0)
    for k in range(5):
        yy = BAND_TOP + 120.0 + 160.0 * k
        line(F, A((x - 40, yy), (x + 30, yy + 4)), 2.4, shade(col, -0.25), 0.7, seed=k, wob=0.4, twice=0)
    wash(F, A((x + 60, 380), (x + 150, 380), (x + 150, 400), (x + 60, 400)), hexc("#6E6A66"), 1.0, seed=4,
         edge=0.1)


# ---------------------------------------------------------------------------------------------
# the frame: each place on its side of the things passing
# ---------------------------------------------------------------------------------------------
def _clipped(F, x0: float, x1: float, fn, t: float) -> None:
    if x1 <= x0 or x1 < -10.0 or x0 > W + 10.0:
        return
    with keep(F):
        F.c.save()
        F.c.clipRect(skia.Rect.MakeLTRB(max(-10.0, x0) * F.scale, -10.0, min(W + 10.0, x1) * F.scale,
                                        (H + 10.0) * F.scale))
        fn(F, t)
        F.c.restore()


def draw(F) -> None:
    t = F.t
    c1 = _near_x(t, T_TRUNK) if t > 279.0 else -1e9
    c2 = 960.0 + TRAIN_V * (t - T_TRAIN)
    c3 = _near_x(t, T_POLE) if t > 283.5 else -1e9
    inf = 1e9
    _clipped(F, c1, inf, overpass, t)
    _clipped(F, max(c2 + TRAIN_L, c3), c1, avenue, t)
    _clipped(F, c3, min(c2, c1), school, t)
    _clipped(F, -inf, c3, village, t)
    with F.screen():
        if -400.0 < c1 < W + 400.0:
            with keep(F):
                F.mood = GOLD_DUSK
                _trunk(F, c1)
        if c2 < W + 100.0 and c2 + TRAIN_L > -100.0:
            with keep(F):
                F.mood = AFTERNOON
                _train(F, c2)
        if -400.0 < c3 < W + 400.0:
            with keep(F):
                F.mood = run.MORNING
                _pole(F, c3)
        k = smooth(seg(t, 280.0, 281.0))
        if k > 0:
            w.speed_lines(F, dirx=1.0, n=22, a=0.22 * k, seed=5)
