"""bc.book.canvas: the camera, the moods, the Frame and the page it is painted on.

    F.cam = Cam.at(1200, 600, 1.2)             # camera first
    F.mood = MOODS["golden"]                   # then the light of the page
    with F.layer(0.3):                         # a far layer: world coordinates of parallax 0.3
        hills(F, ...)
    with F.layer(1.0):                         # the subject's plane
        figure(F, ...)
    with F.screen():                           # 1920x1080 screen units (rain in front, a flash)
        ...

World units are the pixels of the 1920x1080 frame at the rest camera on the subject's plane
(parallax 1). A layer of parallax p pans p times as far as the camera and zooms zoom ** p (0 the
sky, 0.3 far hills, 1 the road the people walk on, above 1 the foreground). Drawing functions take
world points of the current layer and map them with F.S (to device pixels: the output scale is
folded in, so a draft draws at 960x540 directly). Sizes on screen: F.s(world size).

The page: the picture is painted inside a band of 2.35:1 on cream paper; above and below it the
paper stays bare (the lyric line is printed in the lower margin). The band's edge is the painted
edge of a wash, not a ruled line. The paper's tooth is fixed to the screen (the page never moves).
"""
from __future__ import annotations

import math
from contextlib import contextmanager
from dataclasses import dataclass, field, replace

import numpy as np
import skia
from scipy.ndimage import gaussian_filter

from mv.engine.prims import hash01

from .core import BAND_BOT, BAND_TOP, CX, CY, FPS, H, W, clamp, ease, hexc, lerp, lowfreq, mix, seg, sk, smooth

__all__ = ["Cam", "Mood", "MOODS", "mix_mood", "mood_path", "Post", "Frame", "PAPER", "INK"]

PAPER = hexc("#F3EBDC")          # the page
INK = hexc("#3B3330")            # the pencil


# ---------------------------------------------------------------------------------------------
# the camera
# ---------------------------------------------------------------------------------------------
class Cam:
    """A camera over the drawing: it shows world point (cx, cy) at the frame's centre, zoomed.
    ty: a tilt in screen px added to every layer alike (a camera tilting up moves sky and ground by
    the same amount, unlike a crane, whose pan is scaled by each parallax)."""
    __slots__ = ("cx", "cy", "zoom", "rot", "ty")

    def __init__(self, cx: float = CX, cy: float = CY, zoom: float = 1.0, rot: float = 0.0, ty: float = 0.0):
        self.cx, self.cy, self.zoom, self.rot, self.ty = float(cx), float(cy), float(zoom), float(rot), float(ty)

    def __repr__(self) -> str:
        return f"Cam({self.cx:.1f}, {self.cy:.1f}, {self.zoom:.3f}, rot={self.rot:.3f}, ty={self.ty:.1f})"

    @staticmethod
    def at(x: float, y: float, zoom: float = 1.0, sx: float = CX, sy: float = CY, rot: float = 0.0) -> "Cam":
        """The camera that shows world point (x, y) at screen point (sx, sy)."""
        return Cam(x - (sx - CX) / zoom, y - (sy - CY) / zoom, zoom, rot)

    def tilt(self, ty: float) -> "Cam":
        return Cam(self.cx, self.cy, self.zoom, self.rot, ty)

    def depth(self, p: float) -> "Cam":
        """The camera of a layer of parallax p: pan scaled by p, zoom ** p, the same tilt."""
        return Cam(CX + (self.cx - CX) * p, CY + (self.cy - CY) * p, self.zoom ** p, self.rot, self.ty)

    def to_screen(self, P) -> np.ndarray:
        P = np.asarray(P, dtype=np.float64)
        dx = (P[..., 0] - self.cx) * self.zoom
        dy = (P[..., 1] - self.cy) * self.zoom
        if self.rot:
            c, s = math.cos(self.rot), math.sin(self.rot)
            dx, dy = dx * c - dy * s, dx * s + dy * c
        return np.stack([CX + dx, CY + self.ty + dy], axis=-1)

    def to_world(self, sx: float, sy: float) -> tuple[float, float]:
        dx, dy = sx - CX, sy - CY - self.ty
        if self.rot:
            c, s = math.cos(-self.rot), math.sin(-self.rot)
            dx, dy = dx * c - dy * s, dx * s + dy * c
        return dx / self.zoom + self.cx, dy / self.zoom + self.cy

    def view(self, margin: float = 0.0) -> tuple[float, float, float, float]:
        """The world rectangle (l, t, r, b) on screen, grown by margin screen px."""
        ext = abs(math.cos(self.rot)) + abs(math.sin(self.rot))
        hw = (CX + margin) * ext / self.zoom
        hh = (CY + margin) * ext / self.zoom
        cy = self.cy - self.ty / self.zoom
        return self.cx - hw, cy - hh, self.cx + hw, cy + hh

    @staticmethod
    def lerp(a: "Cam", b: "Cam", w: float) -> "Cam":
        """Between a and b: zoom geometric, the point both views share stays put."""
        w = clamp(float(w))
        rot, ty = lerp(a.rot, b.rot, w), lerp(a.ty, b.ty, w)
        if abs(a.zoom - b.zoom) < 1e-9 * a.zoom:
            return Cam(lerp(a.cx, b.cx, w), lerp(a.cy, b.cy, w), a.zoom, rot, ty)
        z = a.zoom * (b.zoom / a.zoom) ** w
        fx = (a.cx * a.zoom - b.cx * b.zoom) / (a.zoom - b.zoom)
        fy = (a.cy * a.zoom - b.cy * b.zoom) / (a.zoom - b.zoom)
        return Cam(fx - (fx - a.cx) * a.zoom / z, fy - (fy - a.cy) * a.zoom / z, z, rot, ty)

    @staticmethod
    def ease(a: "Cam", b: "Cam", w: float) -> "Cam":
        return Cam.lerp(a, b, ease(w))

    @staticmethod
    def path(t: float, keys, ease_fn=ease) -> "Cam":
        """A move through keyframes [(t, cam), ...], eased between each pair."""
        if t <= keys[0][0]:
            return keys[0][1]
        for i in range(1, len(keys)):
            if t < keys[i][0]:
                t0, a = keys[i - 1]
                t1, b = keys[i]
                return Cam.lerp(a, b, ease_fn((t - t0) / (t1 - t0)))
        return keys[-1][1]

    def shake(self, t: float, amp: float = 2.0, seed: int = 0, speed: float = 0.6) -> "Cam":
        """The same camera held by a hand: a slow drift that is a function of time only."""
        def n(k):
            return (math.sin(t * speed * (1.3 + k * 0.37) + seed * 3.1 + k * 1.7)
                    + 0.5 * math.sin(t * speed * (2.9 + k * 0.21) + seed * 1.3 + k))
        return Cam(self.cx + n(0) * amp / self.zoom, self.cy + n(1) * amp * 0.7 / self.zoom, self.zoom,
                   self.rot + n(2) * amp * 0.00025, self.ty)


# ---------------------------------------------------------------------------------------------
# moods: the colours of a page
# ---------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Mood:
    sky0: tuple            # the sky wash at the top
    sky1: tuple            # ... at the horizon
    far: tuple             # far hills
    mid: tuple             # middle ground
    near: tuple            # the ground the figures stand on
    light: tuple           # the light's colour (tints the lit side, sun halos, lamp pools)
    shade: tuple           # the shadow's colour
    tint: tuple            # what the figures' colours are multiplied by (the light they stand in)
    ink: tuple = INK       # the line
    night: float = 0.0     # 0 day ... 1 night (lit windows, stars)
    glow: float = 0.0      # how much the light glows (sun discs, lamps)


def _m(s0, s1, far, mid, near, light, shade, tint, ink="#3B3330", night=0.0, glow=0.0) -> Mood:
    return Mood(hexc(s0), hexc(s1), hexc(far), hexc(mid), hexc(near), hexc(light), hexc(shade), hexc(tint),
                hexc(ink), night, glow)


MOODS = {
    "dawn": _m("#AEB9DA", "#F6D2BC", "#C5BCD3", "#B7C9AE", "#A3C08E", "#FFD7AE", "#8C86A8", "#F4E2DA", glow=0.6),
    "morning": _m("#A9CFEA", "#EFEBDA", "#BFD0D6", "#AFCE95", "#9DC27E", "#FFF0CC", "#8D9BB0", "#FFFBF2"),
    "noon": _m("#86BFE8", "#E2EFF0", "#B2CCD6", "#9FCB80", "#8DBF6C", "#FFF7DC", "#8496AE", "#FFFFFF"),
    "golden": _m("#B9A7C9", "#F9C893", "#CDA9A6", "#C3B57E", "#B5A964", "#FFC67C", "#8A7290", "#FFE9CC", glow=0.8),
    "dusk": _m("#7E7BA8", "#EEAF95", "#9E8FAB", "#8C9A84", "#7B8E74", "#F7A982", "#5E5A7E", "#E8D2D2", glow=0.4),
    "night": _m("#1E2645", "#3A4672", "#2C365C", "#26304F", "#202943", "#FFD98C", "#141A30", "#7C86AE",
                night=1.0, glow=1.0),
    "newyear": _m("#191632", "#3B2D52", "#2D2740", "#2A2438", "#28223A", "#FFB45E", "#120F22", "#8C7FA0",
                  night=1.0, glow=1.0),
    "winter": _m("#BCC8D6", "#ECEEEF", "#C9D1DA", "#D9DFE3", "#E2E6E8", "#FFFFFF", "#9AA6B8", "#F2F4F8"),
    "autumn": _m("#AFCAE4", "#F3E2C0", "#CFC4B4", "#DDBF72", "#D1AE58", "#FFE6B4", "#9C8B86", "#FFF4E4"),
    "spring": _m("#B4D5EE", "#F2EEE2", "#C6D5DA", "#B7D69E", "#A9CF8C", "#FFF2D6", "#8E9DB4", "#FFFBF4"),
    "rain": _m("#A7B0BA", "#D2D7DB", "#B4BCC4", "#A6B3AA", "#9AA69F", "#EEF0F0", "#7A8590", "#D8DEE4"),
    "indoor": _m("#E6DCC8", "#EFE6D6", "#D9CEBA", "#D2C5AD", "#CABBA0", "#FFEFD0", "#9A8E88", "#FFF8EE"),
    "lamp": _m("#2A2534", "#3A3242", "#3A3242", "#3A3141", "#342B3A", "#FFD08A", "#1E1824", "#B8A898",
               night=1.0, glow=1.0),
    "subway": _m("#D3DAD3", "#E2E7DF", "#C6CEC8", "#BCC6BF", "#B3BDB6", "#F1F7EE", "#8A968F", "#E8EEE8"),
    "city": _m("#C3CAD3", "#E5E3DF", "#C4C7CC", "#B6BAC0", "#AAAFB6", "#F2F2F2", "#8A909A", "#F4F4F6"),
}


def mix_mood(a: Mood, b: Mood, w: float) -> Mood:
    w = clamp(float(w))
    if w <= 0.0:
        return a
    if w >= 1.0:
        return b
    out = {}
    for k in a.__dataclass_fields__:
        x, y = getattr(a, k), getattr(b, k)
        out[k] = mix(x, y, w) if isinstance(x, tuple) else lerp(x, y, w)
    return Mood(**out)


def mood_path(t: float, keys) -> Mood:
    """A mood through keyframes [(t, mood)], eased between each pair."""
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1, len(keys)):
        if t < keys[i][0]:
            return mix_mood(keys[i - 1][1], keys[i][1], ease((t - keys[i - 1][0]) / (keys[i][0] - keys[i - 1][0])))
    return keys[-1][1]


# ---------------------------------------------------------------------------------------------
# the finish
# ---------------------------------------------------------------------------------------------
@dataclass
class Post:
    fade: float = 0.0                       # 0..1 toward fade_col, the whole picture (the page stays)
    fade_col: tuple = (0.0, 0.0, 0.0)
    page_fade: float = 0.0                  # 0..1 the whole frame, page and all, toward page_col
    page_col: tuple = (0.0, 0.0, 0.0)
    tooth: float = 1.0                      # the paper's texture
    band: float = 1.0                       # 1 the picture in its band; 0 full frame (no margins)
    blank: float = 0.0                      # 0..1 the picture fades to the bare paper of its band


_CACHE: dict = {}


def _rgb_image(img01: np.ndarray, alpha: np.ndarray | None = None) -> skia.Image:
    h, w = img01.shape[:2]
    a = np.empty((h, w, 4), dtype=np.uint8)
    if alpha is None:
        a[..., :3] = np.clip(img01 * 255.0 + 0.5, 0, 255).astype(np.uint8)
        a[..., 3] = 255
    else:
        al = np.clip(alpha, 0.0, 1.0)
        a[..., :3] = np.clip(img01 * al[..., None] * 255.0 + 0.5, 0, 255).astype(np.uint8)   # premultiplied
        a[..., 3] = np.clip(al * 255.0 + 0.5, 0, 255).astype(np.uint8)
    return skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType, copy=True)


def _tooth(w: int, h: int) -> skia.Image:
    """The paper's texture as a multiply image (about 0.93 .. 1.0): fine grain, a soft mottle and the
    faint long fibres of cold-pressed paper. Fixed to the screen, made once per output size."""
    key = ("tooth", w, h)
    if key not in _CACHE:
        s = w / W
        g = gaussian_filter(hash01(np.arange(w * h), 71).reshape(h, w), 0.55 * max(s, 0.5)) - 0.5
        g /= g.std() + 1e-9
        mott = lowfreq(w, h, 140 * s, 72) - 0.5
        fib = lowfreq(w, h, 3.5 * s, 73, aniso=7.0) - 0.5
        v = 1.0 - 0.012 - 0.009 * g + 0.012 * mott + 0.016 * fib
        v = np.clip(v, 0.9, 1.0)
        img = np.stack([v, v * 0.998, v * 0.993], axis=-1)
        _CACHE[key] = _rgb_image(img)
    return _CACHE[key]


def _margins(w: int, h: int) -> tuple[skia.Image, skia.Image]:
    """The page round the picture: (pool, paper). pool darkens the picture a little along its
    painted edge (pigment gathers where a wash dries); paper is the bare page above and below the
    band, with the wash's wobbling edge."""
    key = ("margins", w, h)
    if key not in _CACHE:
        s = w / W
        xs = np.arange(w, dtype=np.float64) / s
        ys = (np.arange(h, dtype=np.float64) + 0.5) / s

        def edge(salt):
            n1 = np.interp(xs, np.linspace(0, W, 60), hash01(np.arange(60), salt))
            n2 = np.interp(xs, np.linspace(0, W, 400), hash01(np.arange(400), salt + 1))
            return 4.0 + 6.0 * gaussian_filter(n1, 9 * s) + 1.6 * gaussian_filter(n2, 1.2 * s)
        top = BAND_TOP + edge(81)[None, :]
        bot = BAND_BOT - edge(83)[None, :]
        Y = ys[:, None]
        inside = np.minimum(Y - top, bot - Y)                    # px (1080p) inside the band
        a = np.clip(inside * s / 1.2 + 0.5, 0.0, 1.0)            # a crisp but soft edge
        pool = 1.0 - 0.10 * np.exp(-np.maximum(inside, 0.0) / 3.5) * a
        _CACHE[key] = (_rgb_image(np.repeat(pool[..., None], 3, axis=-1)),
                       _rgb_image(np.broadcast_to(np.array(PAPER), (h, w, 3)).copy(), 1.0 - a))
    return _CACHE[key]


# ---------------------------------------------------------------------------------------------
# the Frame
# ---------------------------------------------------------------------------------------------
class Frame:
    """One picture of the film at the recording's time t."""

    def __init__(self, t: float, tl, surface: skia.Surface, scale: float = 1.0):
        self.t = float(t)
        self.tl = tl
        self.surf = surface
        self.c: skia.Canvas = surface.getCanvas()
        self.scale = float(scale)
        self.cam = Cam()
        self.p: float | None = 1.0                   # the parallax being drawn (None: screen units)
        self.mood: Mood = MOODS["morning"]
        self.post = Post()
        self.k = int(math.floor(self.t * 15.0 + 1e-6))   # the boil index: lines are redrawn on twos
        self.overlays: list = []
        self.c.resetMatrix()
        self.c.clear(sk(PAPER))

    # ---- layers and mapping -----------------------------------------------------------------
    def lc(self, p: float | None = None) -> Cam:
        """The camera of the current layer (or of parallax p)."""
        p = self.p if p is None else p
        return Cam() if p is None else self.cam.depth(p)

    @contextmanager
    def layer(self, p: float):
        old = self.p
        self.p = float(p)
        try:
            yield self
        finally:
            self.p = old

    @contextmanager
    def screen(self):
        old = self.p
        self.p = None
        try:
            yield self
        finally:
            self.p = old

    @property
    def z(self) -> float:
        """Screen px (of 1080p) per world unit in the current layer."""
        return 1.0 if self.p is None else self.cam.zoom ** self.p

    def S(self, P) -> np.ndarray:
        """World points of the current layer -> device pixels."""
        if self.p is None:
            return np.asarray(P, dtype=np.float64) * self.scale
        return self.lc().to_screen(P) * self.scale

    def s(self, size: float) -> float:
        """A world size of the current layer in device pixels."""
        return float(size) * self.z * self.scale

    def view(self, margin: float = 60.0) -> tuple[float, float, float, float]:
        """The world rectangle the current layer shows."""
        if self.p is None:
            return -margin, -margin, W + margin, H + margin
        return self.lc().view(margin)

    def path(self, P, close: bool = False) -> skia.Path:
        return dev_path(self.S(P), close)

    # ---- the song's clock -------------------------------------------------------------------
    @property
    def sec(self):
        return self.tl.section_at(self.t)

    def since(self, lrc: int) -> float:
        return self.t - self.tl.line_t(lrc)

    def seg(self, a: float, b: float) -> float:
        return seg(self.t, a, b)

    def ramp(self, a: float, b: float) -> float:
        return ease(seg(self.t, a, b))

    def pulse(self, every: int = 1, tau: float = 0.18, phase: int = 0) -> float:
        return self.tl.pulse(self.t, every, tau, phase)

    def curve(self, name: str) -> float:
        return self.tl.curve(name, self.t)

    # ---- compositing ------------------------------------------------------------------------
    def sub(self, draw, t: float | None = None, alpha: float = 1.0) -> "Frame":
        """Draw `draw(G)` into a spare frame of the same size and composite it with alpha (a
        cross-dissolve, a picture in a panel). Returns the spare Frame (for its post)."""
        info = self.surf.imageInfo()
        key = ("spare", info.width(), info.height())
        pool = _CACHE.setdefault(key, [])
        surf = pool.pop() if pool else skia.Surface(info.width(), info.height())
        G = Frame(self.t if t is None else t, self.tl, surf, self.scale)
        G.cam, G.mood = self.cam, self.mood
        draw(G)
        img = surf.makeImageSnapshot()
        p = skia.Paint(Alphaf=clamp(alpha))
        self.c.drawImage(img, 0, 0, skia.SamplingOptions(), p)
        pool.append(surf)
        return G

    def finish(self) -> None:
        """Fade, the page round the picture and the paper's tooth. Call once, last."""
        c = self.c
        p = self.post
        info = self.surf.imageInfo()
        w, h = info.width(), info.height()
        c.resetMatrix()
        if p.blank > 0.0:
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=sk(PAPER, clamp(p.blank))))
        if p.fade > 0.0:
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=sk(p.fade_col, clamp(p.fade))))
        if p.band > 0.0:
            pool, paper = _margins(w, h)
            c.drawImage(pool, 0, 0, skia.SamplingOptions(), skia.Paint(BlendMode=skia.BlendMode.kMultiply,
                                                                       Alphaf=clamp(p.band)))
            c.drawImage(paper, 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=clamp(p.band)))
        for fn in self.overlays:
            fn(self)
        if p.tooth > 0.0:
            c.drawImage(_tooth(w, h), 0, 0, skia.SamplingOptions(),
                        skia.Paint(BlendMode=skia.BlendMode.kMultiply, Alphaf=clamp(p.tooth)))
        if p.page_fade > 0.0:
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=sk(p.page_col, clamp(p.page_fade))))

    def pixels(self) -> np.ndarray:
        """The picture as an (h, w, 4) uint8 RGBA array."""
        img = self.surf.makeImageSnapshot()
        return img.toarray(colorType=skia.kRGBA_8888_ColorType)


def dev_path(P, close: bool = False) -> skia.Path:
    """A skia path through device points."""
    P = np.asarray(P, dtype=np.float64)
    path = skia.Path()
    if len(P) == 0:
        return path
    path.addPoly([skia.Point(float(x), float(y)) for x, y in P], close)
    return path
