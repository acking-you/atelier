"""Sets of the village (part 1, and the run's end): the valley and its mountains, the ridges
between the paddies, the camphor tree at the village entrance, far roofs, the village road.

All of them draw into the frame's current camera; each takes the layer (parallax) it lives in so
that a shot that pans gets its depth for free.
"""
from __future__ import annotations

import math

import numpy as np

from bc.book.act import wave_arm
from bc.book.cast import GRANDMA
from bc.book.compose import clip
from bc.book.core import A, blob, clamp, ellipse, hexc, lerp, mix, rnd, shade, vn
from bc.book.figure import ELEV, STAND, figure, solve
from bc.book.pencil import glow, line, loop, shadow, wash
from bc.book import world as w
from bc.story import SEED

EARTH = hexc("#CDB48A")
EARTH_DARK = hexc("#A98F68")
WATER = hexc("#A9C9D2")


def valley(F, horizon: float, seed: int = 0, gold: float = 0.0, haze: float = 0.5, mtn: float = 0.1,
           hill: float = 0.25, far: float = 0.45, far_to: float | None = None, mtn_amp: float = 150.0,
           roofs: float = 0.0, roofs_x: float = 1300.0) -> None:
    """The valley seen across the fields: blue mountains, nearer hills in the mist, far paddies (and
    a few far roofs of the village among trees when roofs > 0)."""
    m = F.mood
    with F.layer(mtn):
        w.hills(F, horizon, mtn_amp, col=mix(m.far, m.sky1, 0.3), seed=seed + 1, freq=1 / 700.0, line_a=0.3)
    with F.layer(hill):
        w.hills(F, horizon + 30, 55, col=mix(m.far, m.mid, 0.5), seed=seed + 2, freq=1 / 380.0, line_a=0.35)
        w.mist(F, horizon + 34, 60, a=0.5 * haze, seed=seed + 3)
    with F.layer(far):
        if roofs > 0:
            far_village(F, roofs_x, horizon + 52, seed=seed + 5, a=roofs)
        w.paddies(F, horizon + 45, far_to or horizon + 150, rows=4, seed=seed + 4, gold=gold)


def far_village(F, x: float, y: float, seed: int = 0, a: float = 1.0, n: int = 6) -> None:
    """A cluster of far roofs and round trees: small and light, a few lines only."""
    m = F.mood
    for i in range(n):
        cx = x + (i - n / 2) * 70 + 25 * rnd(seed + i, 1)
        cy = y + 6 * rnd(seed + i, 2)
        if i % 3 == 1:
            P = blob(cx, cy - 34, 40, 34, seed + i, 0.12)
            wash(F, P, mix(m.mid, hexc("#5F7F55"), 0.5), a, seed=seed + i, edge=0.1)
            continue
        ww, hh = 52 + 20 * rnd(seed + i, 3), 26
        wash(F, A((cx - ww / 2, cy), (cx - ww / 2, cy - hh), (cx + ww / 2, cy - hh), (cx + ww / 2, cy)),
             mix(hexc("#EDE3D2"), m.far, 0.25), a, seed=seed + i + 20, edge=0.1)
        R = A((cx - ww / 2 - 6, cy - hh), (cx - ww * 0.3, cy - hh - 16), (cx + ww * 0.3, cy - hh - 16),
              (cx + ww / 2 + 6, cy - hh))
        wash(F, R, mix(hexc("#5E6470"), m.far, 0.3), a, seed=seed + i + 40, edge=0.1)
        line(F, R[:, :], 1.0, a=0.35 * a, seed=seed + i, wob=0.3, twice=0)


def ridge_path(F, y: float, x0: float, x1: float, depth: float = 34.0, seed: int = 0, gaps=(), col=EARTH,
               grass_a: float = 0.7) -> None:
    """The earth ridge the boy runs along, seen side on: its top from y - depth / 2 to y + depth / 2,
    with gaps (x, half width) where a ditch cuts through it."""
    l, t, r, b = F.view(60)
    x0, x1 = max(x0, l), min(x1, r)
    if x1 <= x0:
        return
    cuts = sorted(gaps)
    spans = []
    a = x0
    for gx, gw in cuts:
        if gx + gw < a or gx - gw > x1:
            continue
        spans.append((a, gx - gw))
        a = gx + gw
    spans.append((a, x1))
    top, bot = y - depth * 0.5, y + depth * 0.5
    for gx, gw in cuts:
        if x0 - gw < gx < x1 + gw:
            P = A((gx - gw - 4, top + 4), (gx + gw + 4, top + 4), (gx + gw + 10, bot + 26), (gx - gw - 10, bot + 26))
            wash(F, P, mix(WATER, F.mood.sky0, 0.3), 1.0, seed=seed + 77, edge=0.2, grad=0.1)
            for k in range(3):
                yy = top + 10 + k * 12
                line(F, A((gx - gw * 0.6, yy), (gx + gw * 0.6, yy + 1)), 1.0, hexc("#EEF6F8"), 0.6, seed=seed + k,
                     wob=0.2, twice=0)
    for i, (a, b_) in enumerate(spans):
        if b_ - a < 2:
            continue
        xs = np.linspace(a, b_, max(4, int((b_ - a) / 40)))
        tp = np.stack([xs, top + 3 * (vn(xs / 80.0, seed + 1) - 0.5)], 1)
        bt = np.stack([xs[::-1], bot + 6 + 4 * (vn(xs[::-1] / 60.0, seed + 2) - 0.5)], 1)
        P = np.vstack([tp, bt])
        wash(F, P, col, 1.0, seed=seed + i, edge=0.15, grad=0.08, light=(0, -1), tex=0.9)
        line(F, tp, 1.5, mix(F.mood.ink, col, 0.3), 0.6, seed=seed + i, boil=0.3)
        line(F, bt[::-1], 1.6, mix(F.mood.ink, col, 0.25), 0.55, seed=seed + i + 3, boil=0.3)
        w.grass(F, top + 2, a, b_, h=18, gap=11, col=shade(F.mood.near, -0.18), seed=seed + i * 7, a=0.75 * grass_a)
        w.grass(F, bot + 8, a, b_, h=26, gap=13, col=shade(F.mood.near, -0.22), seed=seed + i * 9 + 1,
                a=0.8 * grass_a)


def rice_band(F, y0: float, y1: float, col=None, seed: int = 0, gold: float = 0.0, rows: int = 3, water: float = 0.3,
              a: float = 1.0) -> None:
    """A band of paddy between y0 and y1 of the current layer: water showing between rows of rice."""
    col = F.mood.mid if col is None else col
    col = mix(col, hexc("#E1BE5E"), gold)
    l, t, r, b = F.view(60)
    wash(F, A((l, y0), (r, y0), (r, y1), (l, y1)), mix(col, mix(WATER, F.mood.sky1, 0.4), water), a, seed=seed,
         edge=0.0, grad=0.05, inset=0, tex=0.7)
    for i in range(rows):
        yy = y0 + (y1 - y0) * (i + 0.6) / rows
        k = (yy - y0) / max(1.0, y1 - y0)
        gap = 30 + 14 * k
        hh = (y1 - y0) / rows * (1.1 + 0.3 * k)
        x = math.floor(l / gap) * gap
        cc = mix(shade(col, -0.1), F.mood.ink, 0.12)
        sway = 3.0 * math.sin(F.t * 1.3 + i + seed)
        j = 0
        while x < r + gap:
            xx = x + gap * 0.4 * rnd(int(x / gap) * 3 + i, seed)
            line(F, A((xx, yy), (xx - 3 + sway, yy - hh)), 1.4, cc, a * 0.55, seed=j + i * 31, wob=0.3, twice=0,
                 taper=0.85)
            line(F, A((xx + 4, yy), (xx + 9 + sway, yy - hh * 0.8)), 1.3, cc, a * 0.45, seed=j + i * 37, wob=0.3,
                 twice=0, taper=0.85)
            line(F, A((xx - 3, yy), (xx - 9 + sway, yy - hh * 0.75)), 1.2, shade(cc, 0.08), a * 0.4,
                 seed=j + i * 41, wob=0.3, twice=0, taper=0.85)
            x += gap
            j += 1


def camphor(F, x: float, y: float, h: float, season: str = "summer", seed: int = 21, a: float = 1.0,
            snow_k: float = 0.0, seat: bool = True) -> None:
    """The great camphor tree at the village entrance with its stone seat."""
    kind = {"summer": "camphor", "autumn": "autumn", "winter": "bare", "spring": "camphor"}[season]
    w.tree(F, x, y, h, kind=kind, seed=seed, a=a, wind=0.6, snow=snow_k)
    if seat:
        sx = x + h * 0.2
        top = y - h * 0.09
        P = A((sx - h * 0.13, top), (sx + h * 0.13, top), (sx + h * 0.12, top + h * 0.03), (sx - h * 0.12, top + h * 0.03))
        wash(F, P, hexc("#B8B2A6"), a, seed=seed + 3, edge=0.2)
        loop(F, P, 1.6, a=0.8 * a, seed=seed + 3)
        for lx in (sx - h * 0.09, sx + h * 0.09):
            L = A((lx - h * 0.02, top + h * 0.03), (lx + h * 0.02, top + h * 0.03), (lx + h * 0.02, y), (lx - h * 0.02, y))
            wash(F, L, hexc("#A59F93"), a, seed=seed + 4, edge=0.2)
            loop(F, L, 1.4, a=0.7 * a, seed=seed + 5)
        if snow_k > 0:
            wash(F, A((sx - h * 0.13, top + 1), (sx + h * 0.13, top + 1), (sx + h * 0.12, top - 6), (sx - h * 0.12, top - 6)),
                 hexc("#FBFBFA"), a * snow_k, seed=seed + 6, edge=0.05)
    shadow(F, x, y + 4, h * 0.35, h * 0.03, 0.22 * a)


def seat_top(x: float, y: float, h: float) -> tuple:
    """The stone seat's top (x centre, y) of camphor(x, y, h)."""
    return x + h * 0.2, y - h * 0.09


def red_paper(F, x0: float, x1: float, y: float, seed: int = 0, n: int = 40, a: float = 1.0) -> None:
    """Spent firecracker paper on the ground: small red curls."""
    for i in range(n):
        x = x0 + (x1 - x0) * rnd(seed + i, 1)
        yy = y + 40 * (rnd(seed + i, 2) - 0.3)
        s = 4 + 6 * rnd(seed + i, 3)
        P = ellipse(x, yy, s, s * 0.45, 8, rot=rnd(seed + i, 4) * 3)
        wash(F, P, hexc(("#C8463C", "#D9553F", "#B53A33")[i % 3]), a, seed=seed + i, edge=0.05, tex=0)


def frost(F, y0: float, y1: float, seed: int = 0, a: float = 0.7) -> None:
    """Frost on the winter ground: pale patches."""
    l, t, r, b = F.view(60)
    for i in range(16):
        x = l + (r - l) * rnd(seed + i, 1)
        yy = y0 + (y1 - y0) * rnd(seed + i, 2)
        P = blob(x, yy, 120 + 100 * rnd(seed + i, 3), 14 + 10 * rnd(seed + i, 4), seed + i, 0.2)
        wash(F, P, hexc("#F2F4F5"), a * (0.4 + 0.5 * rnd(seed + i, 5)), seed=seed + i, edge=0.0, tex=0.3)


def stop_sign(F, x: float, y: float, h: float = 260.0, seed: int = 0, a: float = 1.0) -> None:
    """The bus stop at the village road: a pole and a round sign (no letters)."""
    line(F, A((x, y), (x, y - h)), 3.0, hexc("#77706A"), a, seed=seed, wob=0.2)
    P = ellipse(x, y - h, 26, 26, 24)
    wash(F, P, hexc("#3E6E9E"), a, seed=seed + 1, edge=0.2)
    loop(F, P, 1.6, a=0.85 * a, seed=seed + 1)
    wash(F, ellipse(x, y - h, 12, 12, 16), hexc("#F2EFE6"), a, seed=seed + 2, edge=0.05)


def sun_glow(F, x: float, y: float, r: float, a: float = 1.0, col=None) -> None:
    col = col or F.mood.light
    glow(F, x, y, r * 8.0, col, 0.45 * a, 1.5)
    glow(F, x, y, r * 2.4, hexc("#FFF6E0"), 0.6 * a, 1.8)
    wash(F, ellipse(x, y, r, r, 36), mix(col, hexc("#FFFBEF"), 0.7), a, seed=5, edge=0.05, grad=0.0, tex=0.2)


def grandma_screen(F, S, wave: float = 0.0) -> None:
    """Grandma on a phone's screen (the quad S), smiling, waving by wave (0..1): their calls."""
    with clip(F, S):
        c = S.mean(axis=0)
        wash(F, S, hexc("#BFD8C8"), 1.0, seed=3, edge=0.0, tex=0.0)
        sh = float(np.ptp(S[:, 1]))                 # the screen's height: her head and shoulders fill it
        h = 2.44 * sh
        hu = float(solve(GRANDMA, STAND)["head"][1])
        P = STAND.but(yaw=0.0, joy=0.8, mouth=0.6)
        if wave > 0:
            P["rh"] = wave_arm(F.t, wave)
        figure(F, c[0], c[1] + hu * h * math.cos(ELEV) - 0.1 * sh, h, P, GRANDMA, seed=SEED["grandma"])


def dawn_cloud(F, x: float, y: float, s: float, seed: int, a: float = 1.0) -> None:
    """A dawn cloud: lobes on a flat base, lit pink and gold from below."""
    lobes = 4 + int(rnd(seed, 3) * 3)
    P = []
    for k in range(lobes):
        u = (k + 0.5) / lobes
        r = s * (0.32 + 0.3 * math.sin(math.pi * u)) * (0.8 + 0.4 * rnd(seed, 10 + k))
        P.append((x + (u - 0.5) * s * 2.4, y - r * 0.45, r))
    xs = np.linspace(x - s * 1.5, x + s * 1.5, 70)
    top = []
    for xx in xs:
        best = y
        for cx, cy, r in P:
            d = xx - cx
            if abs(d) < r:
                best = min(best, cy - math.sqrt(r * r - d * d))
        top.append((xx, best))
    top = np.asarray(top)
    top = top[top[:, 1] < y - 1]
    if len(top) < 4:
        return
    base = np.array([[top[-1, 0], y], [x + s * 0.4, y + s * 0.08], [x - s * 0.5, y + s * 0.06], [top[0, 0], y]])
    poly = np.vstack([top, base])
    m = F.mood
    body = mix(m.sky0, hexc("#F3E6EE"), 0.55)
    wash(F, poly, body, a, seed=seed, edge=0.12, grad=0.0, tex=0.5)
    lit = np.vstack([np.array([[px, py + (y - py) * 0.55] for px, py in top]), base])
    wash(F, lit, mix(hexc("#F7C7B5"), m.light, 0.4), a * 0.85, seed=seed + 1, edge=0.05, grad=0.12,
         light=(0.2, 1.0), inset=0.5, tex=0.4)
    line(F, top, 1.3, mix(m.ink, body, 0.6), a * 0.5, seed=seed, boil=0.3)
