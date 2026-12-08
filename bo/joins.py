"""How one shot goes over into the next, when it is not a cut.

Version 8 cut, or wiped the new canvas over the old from one side, between pictures that stood
still: slides. Here a join is something the camera or the world does, on pictures that go on
living under it. Each works on the picture band of the two shots' frames of the same moment
(old, new: (h, w, 3) uint8) and u, 0 at the join's first frame to 1 at its last; cut is where in
u the old shot's time ends.

    whip    the camera swings away from the old place and onto the new one
    push    it goes into the old picture, and the new one is already there
    pull    it draws back, and the new picture is the wider view
    flash   a light in the old picture fills the frame, and clears on the new one
    post    something upright close to the lens passes, and behind it is the new place
    over    the new picture is painted over the old, stroke by stroke, all over at once

(A page turned is bo/book.py; the canvas laid over the old one dab by dab is in the film.)
"""

from __future__ import annotations

from functools import cache

import cv2
import numpy as np
import skia

from .dabs import dab


def _ease(u: float) -> float:
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def whip(old, new, u: float, cut: float, way=(1.0, 0.0), du: float = 0.1) -> np.ndarray:
    """The camera swings toward way (x right, y down): the old picture leaves against it, faster
    and faster and smeared along it, and the new one arrives the same way and comes to rest."""
    h, w = old.shape[:2]
    far = 0.85 * (w if way[0] else h)

    def gone(q):  # how far the camera has swung at q, in px: all the way at the cut, then back
        return far * (q / cut) ** 2 if q < cut else -far * ((1 - q) / (1 - cut)) ** 2

    src = old if u < cut else new
    s, s0 = gone(u), gone(max(0.0, u - du)) if (u - du < cut) == (u < cut) else gone(u)
    m = np.float32([[1, 0, -s * way[0]], [0, 1, -s * way[1]]])
    # (what the swing uncovers beyond the picture is the picture's own edge drawn out: a smear)
    out = cv2.warpAffine(src, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    blur = int(min(0.25 * far, abs(s - s0) * 0.8 + (abs(s) > 1) * 6))
    if blur > 2:
        out = cv2.blur(out, (blur, 1) if way[0] else (1, blur))
        # the drawn-out edge would be hard stripes: at speed nothing is that sharp either way
        soft = cv2.GaussianBlur(out, (0, 0), 0.012 * (w + h))
        k = min(1.0, abs(s) / (0.35 * far)) * 0.75
        out = cv2.addWeighted(out, 1 - k, soft, k, 0)
    return out


def push(old, new, u: float, cut: float, at=(0.5, 0.5), du: float = 0.1) -> np.ndarray:
    """The camera goes into the old picture toward a place of it (parts of the band), and the
    new picture is what it comes to: it arrives still going forward and settles."""
    h, w = old.shape[:2]
    cx, cy = at[0] * w, at[1] * h
    if u < cut:
        src, k = old, 1.0 + 1.1 * (u / cut) ** 2.2
    else:
        src, k = new, 1.0 + 0.45 * ((1 - u) / (1 - cut)) ** 2.2
        cx, cy = w / 2, h / 2
    out = np.zeros(old.shape, np.float32)
    steps = (1.0, 0.985, 0.97, 0.955) if abs(k - 1) > 0.02 else (1.0,)
    for q in steps:  # a few sizes laid together: the smear of going forward
        z = 1.0 + (k - 1.0) * q
        m = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
        out += cv2.warpAffine(
            src, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101
        )
    return (out / len(steps)).astype(np.uint8)


def pull(old, new, u: float, cut: float, at=(0.5, 0.5), du: float = 0.1) -> np.ndarray:
    """The camera draws back: the old picture starts to shrink away, and the new one is the wider
    view, arriving large about a place of it (parts of the band) and settling to its size."""
    h, w = old.shape[:2]
    if u < cut:
        src, k, cx, cy = old, 1.0 - 0.10 * (u / cut) ** 2, w / 2, h / 2
    else:
        src, k = new, 1.0 + 0.9 * ((1 - u) / (1 - cut)) ** 2.2
        cx, cy = at[0] * w, at[1] * h
    out = np.zeros(old.shape, np.float32)
    steps = (1.0, 0.985, 0.97, 0.955) if abs(k - 1) > 0.02 else (1.0,)
    for q in steps:
        z = 1.0 + (k - 1.0) * q
        m = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
        out += cv2.warpAffine(
            src, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101
        )
    return (out / len(steps)).astype(np.uint8)


def flash(old, new, u: float, cut: float, rgb=(1.0, 0.96, 0.88), du: float = 0.1) -> np.ndarray:
    """A light fills the frame at the join and clears on the new shot."""
    if u < cut:
        src, k = old, 0.9 * (u / cut) ** 2
    else:
        src, k = new, 0.9 * ((1 - u) / (1 - cut)) ** 1.6
    col = np.float32(rgb) * 255
    return (src * (1 - k) + col * k).astype(np.uint8)


@cache
def _post(h: int, wide: int, dark: bool) -> np.ndarray:
    """A trunk or a post seen close: a tall dark shape painted in upright strokes."""
    s = skia.Surface(wide, h)
    c = s.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    rng = np.random.default_rng(5)
    base = np.array([0.20, 0.16, 0.26] if dark else [0.36, 0.25, 0.18])
    for i in range(160):
        y = h * rng.random()
        lean = 0.05 * np.sin(y / h * 5.0 + 1.0)  # it is not ruled: it leans and swells
        x = wide * (0.5 + lean + (0.30 + 0.05 * np.sin(y / h * 11.0)) * (2 * rng.random() - 1))
        edge = abs(x / wide - 0.5 - lean) / 0.35
        col = base * (1.25 - 0.55 * edge) + rng.normal(0, 0.03, 3)
        dab(c, x, y - 60, x + rng.normal(0, 5), y + 60, wide * 0.15, tuple(col), i)
    out = np.asarray(
        s.makeImageSnapshot().toarray(
            colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType
        )
    ).copy()
    return cv2.blur(out, (max(3, wide // 4) | 1, 1))  # it passes close and fast: smeared


def post(old, new, u: float, cut: float, way: float = 1.0, dark: bool = False, even: bool = False,
         du: float = 0.1):  # fmt: skip
    """Something upright close to the lens passes (way +1: from the left to the right, as when
    the camera travels to the left), and what it has passed is the new place. even: it passes at
    one speed, as a post does past a camera that travels at one speed (the run home)."""
    h, w = old.shape[:2]
    wide = int(0.26 * w)
    e = u if even else _ease(u)
    x = (-wide + (w + wide) * e) if way > 0 else (w - (w + wide) * e)
    out = old.copy()
    mid = int(min(max(x + wide / 2, 0), w))
    if way > 0:
        out[:, :mid] = new[:, :mid]
    else:
        out[:, mid:] = new[:, mid:]
    p = _post(h, wide, dark)
    x0, x1 = int(max(x, 0)), int(min(x + wide, w))
    if x1 > x0:
        part = p[:, x0 - int(x) : x1 - int(x)].astype(np.float32)
        a = part[..., 3:] / 255
        out[:, x0:x1] = (out[:, x0:x1] * (1 - a) + part[..., :3]).astype(np.uint8)
    return out


@cache
def _moments(h: int, w: int, seed: int, at: tuple | None) -> np.ndarray:
    """When each place of the band is painted over, 0..1: the band is covered with the short
    strokes of a loaded brush, each with its own moment, and a place takes the moment of the
    first stroke that reaches it. With `at` (parts of the band) the strokes begin round that
    place and work outward."""
    rng = np.random.default_rng(100 + seed)
    k = w / 1920.0
    n = 14000
    xs, ys = rng.uniform(-40, w + 40, n), rng.uniform(-40, h + 40, n)
    # the strokes follow a slow flow, as the painter's do
    gy, gx = np.mgrid[0:6, 0:11].astype(np.float32)
    lean = cv2.resize(rng.normal(0, 0.55, gx.shape).astype(np.float32), (w, h))
    when = rng.random(n)
    if at is not None:
        d = np.hypot(xs - at[0] * w, (ys - at[1] * h) * 1.4)
        when = 0.55 * when + 0.45 * d / d.max()
    field = np.full((h, w), 2.0, np.float32)
    for i in np.argsort(-when):  # the earliest stroke over a place is drawn last: it wins
        x, y = int(xs[i]), int(ys[i])
        a = float(lean[min(h - 1, max(0, y)), min(w - 1, max(0, x))]) + rng.normal(0, 0.25)
        size = (int((20 + 18 * rng.random()) * k) + 1, int((7 + 5 * rng.random()) * k) + 1)
        cv2.ellipse(field, (x, y), size, np.degrees(a), 0, 360, float(when[i]), -1, cv2.LINE_AA)
    # every moment of the join sees the same share of the band arrive
    order = np.argsort(field, axis=None, kind="stable")
    rank = np.empty(order.size, np.float32)
    rank[order] = np.linspace(0.0, 1.0, order.size, dtype=np.float32)
    return rank.reshape(h, w)


def over(old, new, u: float, cut: float, seed: int = 0, at=None, du: float = 0.1) -> np.ndarray:
    """The new picture is painted over the old one, stroke by stroke, all over the canvas at
    once: no page is turned, and what is under the paint is gone. Nothing travels across the
    frame; each stroke comes up softly in its own place."""
    h, w = old.shape[:2]
    soft = 0.30
    a = np.clip((u * (1.0 + soft) - _moments(h, w, seed, at)) / soft, 0.0, 1.0)
    a = (a * a * (3.0 - 2.0 * a))[..., None]
    return (old * (1.0 - a) + new * a + 0.5).astype(np.uint8)


KINDS = {"whip": whip, "push": push, "pull": pull, "flash": flash, "post": post, "over": over}
TIMES = {  # how long before the shot's own time a join begins, and how long after it is done
    "whip": (0.14, 0.17),
    "push": (0.17, 0.20),
    "pull": (0.10, 0.30),
    "flash": (0.10, 0.34),
    "post": (0.20, 0.20),
}
