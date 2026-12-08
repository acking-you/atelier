"""What is in the air and what comes and goes in it: rain, snow, leaves and petals, a kite, a
dragonfly, birds, fireworks, sheets of paper that turn into birds, the lights of cars. All of it
is brush marks placed by the time alone (nothing is carried from frame to frame).
"""

from __future__ import annotations

import math

import numpy as np
import skia

from . import brush
from .world import CX, SKY, TAU, YH, Env, F, H, Marks, View, W, h01

PLUS = skia.BlendMode.kPlus


def falling(
    M: Marks,
    v: View,
    env: Env,
    n: int,
    cols,
    size: float = 12.0,
    fall: float = 5.0,
    sway: float = 30.0,
    seed: int = 0,
    turn: float = 2.0,
    round_: bool = False,
    alpha: float = 1.0,
    top: float = -60.0,
    drift: float | None = None,
) -> None:
    """Leaves, petals or snow coming down through the frame (screen px; they belong to the air
    near us, so the camera's travel carries them back). drift: px a second sideways."""
    t = env.t
    k = np.arange(n) + seed * 9973
    u, sp, st, big, hh = (h01(k, s) for s in (1, 2, 3, 4, 5))
    speed = 0.7 + 0.6 * sp
    tall = H - top + 80
    life = (t * speed / fall + st) % 1.0
    y = top + life * tall
    ph = t * (0.9 + 0.8 * u) + 9.0 * st
    dr = (40.0 + 260.0 * env.wind) if drift is None else drift
    x = (u * (W + 400) + dr * t * speed - v.x * 150.0 + sway * np.sin(ph)) % (W + 400) - 200
    s = size * (0.6 + 0.8 * big)
    cols = np.asarray(cols, np.float32).reshape(-1, 3)
    flat = np.ones(n) if round_ else 0.3 + 0.7 * np.abs(np.sin(ph * 1.7))
    # these are laid in screen px: undo the view so that they do not zoom or tilt with the land
    bx = CX + (x - CX) / v.zoom
    by = H / 2 + (y - H / 2) / v.zoom - v.tilt
    M.add(
        bx,
        by,
        turn * ph * (0 if round_ else 1),
        s * (1.0 if round_ else 1.5) / v.zoom,
        s * flat * 0.7 / v.zoom,
        cols[k % len(cols)],
        alpha * np.minimum(1, np.minimum(life, 1 - life) / 0.06),
        brush.SOFT if round_ else brush.TACHE,
        k,
    )


def rain(
    M: Marks,
    v: View,
    env: Env,
    n: int = 260,
    slant: float = 0.18,
    alpha: float = 0.4,
    seed: int = 0,
) -> None:
    t = env.t
    k = np.arange(n) + seed * 613
    u, w_, q = h01(k, 1), h01(k, 2), h01(k, 3)
    sp = 1900.0 * (0.7 + 0.6 * q)
    tall = H + 200.0
    y = -100 + (w_ * tall + t * sp) % tall
    x = (u * (W + 600) - slant * y) % (W + 600) - 300
    bx = CX + (x - CX) / v.zoom
    by = H / 2 + (y - H / 2) / v.zoom - v.tilt
    M.add(
        bx,
        by,
        math.atan2(1.0, -slant),
        (44 + 50 * q) / v.zoom,
        2.6 / v.zoom,
        (0.80, 0.86, 0.98),
        alpha * (0.4 + 0.6 * q),
        brush.DRY,
        k,
    )


def dragonfly(
    M: Marks, v: View, X: float, Z: float, Y: float, t: float, face: float = 1.0, key: int = 0
) -> None:
    k = F / Z
    x, y = float(v.bx(X, Z)), float(v.by(Y, Z))
    beat = 0.55 + 0.45 * math.sin(t * 46.0)
    s = 0.11 * k
    M.add(
        [x],
        [y],
        0.05 * face,
        1.5 * s,
        0.24 * s,
        (0.86, 0.22, 0.16),
        1.0,
        brush.TACHE,
        [key * 17 + 1],
    )
    for q, a in enumerate((-0.9, -1.3)):
        ax = x + (0.1 - 0.3 * q) * s * face
        for sg in (1, -1):
            M.add(
                [ax + math.cos(a) * 0.3 * s * face],
                [y + sg * math.sin(a) * 0.45 * s * beat],
                math.atan2(sg * math.sin(a) * beat, math.cos(a) * face),
                0.9 * s,
                0.26 * s,
                (0.96, 0.97, 1.0),
                0.6,
                brush.SOFT,
                [key * 17 + 2 + q * 2 + (sg > 0)],
            )


def birds(
    M: Marks, v: View, env: Env, x, y, span, phase, rgb=(0.26, 0.24, 0.38), alpha=1.0, key: int = 0
) -> None:
    """Far birds: two strokes each that beat (base px; arrays)."""
    x, y, span, phase = (np.atleast_1d(np.asarray(q, np.float32)) for q in (x, y, span, phase))
    n = len(x)
    span = np.broadcast_to(span, (n,))
    f = np.sin(np.broadcast_to(phase, (n,)) * TAU)
    for sg in (1, -1):
        dx, dy = sg * span / 2, -span * (0.14 + 0.26 * f)
        M.add(
            x + dx / 2,
            y + dy / 2,
            np.arctan2(dy, dx),
            span * 0.62,
            span * 0.16,
            rgb,
            alpha,
            brush.TACHE,
            np.arange(n) * 2 + (sg > 0) + key * 1000,
        )


def kite(
    M: Marks, v: View, env: Env, hand, t: float, up: float = 1.0, key: int = 0
) -> tuple[float, float]:
    """A red and yellow kite on its line from a hand (base px): it rides behind and above on
    the wind, swings a little, and its tail of ribbons follows it. up 0 (on the ground) to 1."""
    hx, hy = hand
    sw = math.sin(t * 1.3) * 0.5 + math.sin(t * 2.9 + 1) * 0.25
    kx = hx - (250 + 60 * sw) * up - 30
    ky = hy - (330 + 30 * math.sin(t * 1.7)) * up + 10 * (1 - up)
    n = 14
    q = (np.arange(n) + 0.5) / n
    sag = 60 * up * np.sin(q * math.pi)
    lx, ly = hx + (kx - hx) * q, hy + (ky - hy) * q + sag * (1 - q)
    M.add(
        lx,
        ly,
        np.arctan2(np.gradient(ly), np.gradient(lx)),
        np.hypot(kx - hx, ky - hy) / n * 1.3,
        1.6,
        (0.96, 0.95, 0.90),
        0.75,
        brush.DRY,
        np.arange(n) + key * 100,
    )
    a = 0.5 + 0.25 * sw
    for i, (dx, dy, col) in enumerate(
        (
            (-9, -10, (0.90, 0.26, 0.20)),
            (9, -10, (0.98, 0.80, 0.26)),
            (-9, 12, (0.98, 0.80, 0.26)),
            (9, 12, (0.90, 0.26, 0.20)),
        )
    ):
        c, s = math.cos(a), math.sin(a)
        M.add(
            [kx + dx * c - dy * s],
            [ky + dx * s + dy * c],
            a + 0.78 * (1 if dx * dy > 0 else -1),
            30,
            19,
            col,
            1.0,
            brush.TACHE,
            [key * 100 + 20 + i],
        )
    r = np.arange(9)
    tx = kx - 14 * r - 6 * np.sin(t * 6.0 - r * 0.9)
    ty = ky + 24 + 9 * r + 7 * np.sin(t * 5.0 - r * 0.8)
    M.add(
        tx,
        ty,
        np.arctan2(9 + 0 * r, -14 + 0 * r),
        17,
        5,
        np.where((r % 2 == 0)[:, None], (0.90, 0.26, 0.20), (0.98, 0.84, 0.30)),
        0.95,
        brush.TACHE,
        r + key * 100 + 40,
    )
    return kx, ky


def firework(
    M: Marks,
    t: float,
    t0: float,
    x: float,
    y: float,
    r: float,
    col,
    inner=None,
    n: int = 44,
    seed: int = 0,
    life: float = 2.4,
    water: float | None = None,
) -> float:
    """One burst (base px), opening at t0 to about r across: the rocket's climb, then comets
    of three touches that fly out, slow and sag, and gold points that wink as they fall. water:
    the base y of a horizon below which its light is mirrored on the paddies. Gives back how
    bright it is, for the light it throws."""
    age = t - t0
    col = np.asarray(col, np.float32)
    if -0.6 < age < 0:
        u = 1 + age / 0.6
        M.add(
            [x + 4 * math.sin(age * 31)],
            [y + 420 * (1 - u) ** 1.7 + 20],
            1.57,
            40,
            5,
            (1.0, 0.86, 0.6),
            0.8 * u,
            brush.TACHE,
            [seed * 1000],
            mode=PLUS,
        )
        return 0.0
    if age < 0 or age > life:
        return 0.0
    k = age / life
    fade = min(1.0, (1 - k) / 0.55) ** 1.2
    ids = np.arange(n) + seed * 211
    ang = TAU * (np.arange(n) + 0.7 * h01(ids, 1)) / n
    far = 0.58 + 0.42 * h01(ids, 2)
    wide = 0.75 + 0.5 * h01(ids, 3)
    size = r / 30.0

    def place(a, reach):
        a = max(0.0, a)
        return reach * (1 - math.exp(-3.1 * a)), 0.17 * r * a * a

    M.add(
        [x],
        [y],
        0.0,
        [r * 2.2],
        [r * 2.0],
        col,
        [0.20 * fade + 0.4 * max(0.0, 1 - age / 0.25)],
        brush.SOFT,
        [seed * 1000 + 1],
        mode=PLUS,
    )
    for ring, (tint, reach, every) in enumerate(((col, 1.0, 1), (inner, 0.5, 2))):
        if tint is None:
            continue
        tint = np.asarray(tint, np.float32)
        sel = np.arange(0, n, every)
        dx, dy = np.cos(ang[sel]) * far[sel], np.sin(ang[sel]) * far[sel]
        if k < 0.72:
            for j in (2, 1, 0):
                o0, s0 = place(age - 0.085 * (j + 1), reach)
                o1, s1 = place(age - 0.085 * j, reach)
                heat = min(1.0, (0.46, 0.14, 0.0)[j] + max(0.0, 0.45 - age))
                rgb = tint + (1.0 - tint) * heat
                a = fade * (1.0, 0.85, 0.6)[j] * min(1.0, (0.72 - k) / 0.12)
                ax, ay, bx, by = (
                    x + dx * r * o0,
                    y + dy * r * o0 + s0,
                    x + dx * r * o1,
                    y + dy * r * o1 + s1,
                )
                M.add(
                    (ax + bx) / 2,
                    (ay + by) / 2,
                    np.arctan2(by - ay, bx - ax),
                    np.hypot(bx - ax, by - ay) * 1.3 + 4,
                    size * wide[sel] * (1.0, 0.8, 0.55)[j] * (1.25 if ring == 0 else 0.9),
                    rgb,
                    a,
                    brush.TACHE,
                    sel * 3 + j + seed * 1000 + 10,
                    mode=PLUS,
                )
                if water is not None and j == 0 and ring == 0:  # the burst's light on the water
                    my = 2 * water - (ay + by) / 2
                    M.add(
                        (ax + bx) / 2,
                        water + (my - water) * 0.42,
                        0.0,
                        26.0,
                        4.0,
                        rgb,
                        a * 0.45,
                        brush.DRY,
                        sel + seed * 1000 + 500,
                        mode=PLUS,
                    )
        if k > 0.5 and ring == 0:
            o1, s1 = place(age, reach)
            on = h01(sel * 5 + math.floor(t * 12) * 13 + seed, 5) > 0.4
            a = min(1.0, (k - 0.5) / 0.1) * (1 - k) / 0.5 * np.where(on, 1.0, 0.25)
            M.add(
                x + dx * r * o1,
                y + dy * r * o1 + s1 + 40 * (k - 0.5),
                1.57,
                size * 0.9,
                size * 0.7,
                (1.0, 0.90, 0.62),
                a,
                brush.SOFT,
                sel + seed * 1000 + 300,
                mode=PLUS,
            )
    return max(max(0.0, 1 - age / 0.3), 0.6 * fade)


def sheets(
    M: Marks,
    v: View,
    env: Env,
    t0: float,
    mouths,
    n: int = 200,
    up: float = 420.0,
    seed: int = 0,
    wings: float = 2.4,
    col=(0.99, 0.98, 0.95),
    to=(1.0, -0.25),
) -> None:
    """Sheets of paper thrown from the mouths [(base x, base y), ...] at t0: they shoot up,
    slow, tumble; and after a while each one beats like a bird and flies off the way of to."""
    t = env.t
    if t < t0:
        return
    k = np.arange(n) + seed * 331
    late, h0, h1, h2, h3 = (h01(k, s) for s in (1, 2, 3, 4, 5))
    age = t - t0 - 0.9 * late
    ok = age > 0
    age = np.maximum(age, 0)
    mx = np.array([mouths[i % len(mouths)][0] for i in range(n)])
    my = np.array([mouths[i % len(mouths)][1] for i in range(n)])
    bird = np.clip((age - wings * (0.7 + 0.6 * h2)) / 0.6, 0, 1)
    fly = np.maximum(age - wings * (0.7 + 0.6 * h2), 0)
    rise = up * (0.5 + 0.7 * h0) * (1 - np.exp(-1.5 * age)) + 40.0 * (0.5 + h1) * age
    x = (
        mx
        + (h2 - 0.5) * 110
        + 50 * (h3 - 0.35) * age
        + 22 * np.sin(age * (1.4 + h1) + 6 * h3)
        + to[0] * 150 * fly * (0.7 + 0.6 * h1)
    )
    y = my - rise + to[1] * 150 * fly * (0.6 + 0.8 * h0)
    turn = age * (5 + 5 * h0) + TAU * h3
    flat = 0.25 + 0.75 * np.abs(np.sin(turn))
    s = 15.0 * (0.7 + 0.6 * h3)
    paper = ok & (bird < 1)
    M.add(
        x,
        y,
        0.9 * np.sin(turn * 0.43 + 6 * h2),
        s * 1.4,
        s * flat * 0.8,
        col,
        np.where(paper, 0.96 * (1 - bird), 0),
        brush.TACHE,
        k,
    )
    wing = ok & (bird > 0)
    if wing.any():
        birds(
            M,
            v,
            env,
            x[wing],
            y[wing],
            s[wing] * 1.5,
            fly[wing] * (2.2 + h1[wing]) + h3[wing],
            rgb=col,
            alpha=bird[wing],
            key=seed + 7,
        )


def headlights(
    M: Marks,
    v: View,
    env: Env,
    Z: float,
    y_up: float,
    n: int = 26,
    seed: int = 0,
    speed: float = 14.0,
    alpha: float = 1.0,
) -> None:
    """A road of cars beyond and below a bridge at night: white lights going one way, red the
    other, each drawn out a little by its speed."""
    a, b = v.span(Z, 20.0)
    for lane, (col, sg) in enumerate((((1.0, 0.95, 0.80), 1.0), ((1.0, 0.28, 0.20), -1.0))):
        gap = 17.0
        off = env.t * speed * sg
        k = np.arange(math.floor((a - off) / gap), math.ceil((b - off) / gap) + 1)
        ok = h01(k, 5 + lane + seed) < 0.7
        X = (k + 0.6 * h01(k, 6 + lane)) * gap + off
        bx = v.bx(X, Z)
        by = v.by(y_up - 0.5 * lane, Z)
        M.add(
            bx,
            by,
            0.0,
            46.0 * F / Z / 28.0 + 26,
            5.0,
            col,
            alpha * ok * 0.9,
            brush.TACHE,
            k + lane * 9999 + seed,
            mode=PLUS,
        )
        M.add(
            bx,
            by,
            0.0,
            120.0,
            30.0,
            col,
            alpha * ok * 0.16,
            brush.SOFT,
            k + lane * 9999 + seed + 5,
            mode=PLUS,
        )


def glow(
    M: Marks, v: View, X: float, Z: float, Y: float, size: float, col, alpha: float, key: int = 0
) -> None:
    """A soft light somewhere in the world (a lamp's halo, the child's light, the sun that takes
    him): size in metres."""
    k = F / Z
    M.add(
        [float(v.bx(X, Z))] * 2,
        [float(v.by(Y, Z))] * 2,
        0.0,
        [size * k, size * k * 0.5],
        [size * k, size * k * 0.5],
        col,
        [alpha * 0.5, alpha],
        brush.SOFT,
        [key * 3 + 1, key * 3 + 2],
        mode=PLUS,
    )


def sky_y(alt: float) -> float:
    """Base y of a height in the sky (0 the horizon, 1 the top of the level frame)."""
    return YH - alt * SKY
