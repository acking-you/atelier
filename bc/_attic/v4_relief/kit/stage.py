"""bc.kit.stage: the camera, the parallax layers, the sprites and the finish of one frame.

    F.cam = Cam(1400.0, 540.0, 1.0)            # the camera first
    F.light = LIGHTS["dawn"]                   # then the light of the place
    with F.layer(0.3):                         # a far layer: it pans 0.3 as far as the camera
        F.blit(hills_sprite, 800.0, 700.0)     # a cached painting at world (800, 700) of the layer
    with F.layer(1.0):                         # the plane the people walk on
        figure(F, ...)                         # lit live, in world units
    with F.screen():                           # 1920x1080 screen units (a glow on the lens)
        ...

World units are the pixels of the 1920x1080 frame at zoom 1 on the subject's plane (parallax 1).
A layer of parallax p pans p times as far as the camera and zooms zoom ** p (0 the sky, 0.1 far
mountains, 1 the path, above 1 the foreground). Inside a layer the skia canvas carries the layer's
matrix, so painters draw in world units.

A sprite is a painting made once and kept: F.sprite() for one painted straight with skia,
F.relief() for one painted as a relief and lit (bc.kit.relief). The static parts of a place are
painted at the output scale the first time a frame needs them and then only placed, so a frame is
mostly compositing. A sprite is a pure function of its key (put the light in it), so the cache
never changes a picture. band() paints a strip wider than any sprite in chunks that join.

The finish grades the picture (the light's warmth, saturation and contrast), lets its bright parts
bloom at three sizes, darkens the corners a little and applies the fades.
"""
from __future__ import annotations

import math
import os
from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass

import numpy as np
import skia

from .core import CX, CY, H, W, clamp, ease, lerp, seg, sk
from .light import LIGHTS, Light
from .relief import Relief

__all__ = ["Cam", "Post", "Sprite", "sprite", "Frame", "band", "LINEAR", "MIPMAP"]

LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
MIPMAP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
APRON = 24.0


# ---------------------------------------------------------------------------------------------
# the camera
# ---------------------------------------------------------------------------------------------
class Cam:
    """A camera over the world: it shows world point (cx, cy) at the frame's centre, zoomed; ty is
    a tilt in screen px added to every layer alike."""
    __slots__ = ("cx", "cy", "zoom", "rot", "ty")

    def __init__(self, cx: float = CX, cy: float = CY, zoom: float = 1.0, rot: float = 0.0,
                 ty: float = 0.0):
        self.cx, self.cy, self.zoom = float(cx), float(cy), float(zoom)
        self.rot, self.ty = float(rot), float(ty)

    def __repr__(self) -> str:
        return f"Cam({self.cx:.1f}, {self.cy:.1f}, {self.zoom:.3f}, rot={self.rot:.3f}, ty={self.ty:.1f})"

    @staticmethod
    def at(x: float, y: float, zoom: float = 1.0, sx: float = CX, sy: float = CY) -> "Cam":
        """The camera that shows world point (x, y) at screen point (sx, sy)."""
        return Cam(x - (sx - CX) / zoom, y - (sy - CY) / zoom, zoom)

    def depth(self, p: float) -> "Cam":
        """The camera of a layer of parallax p."""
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

    def drift(self, t: float, amp: float = 3.0, seed: int = 0, speed: float = 0.35) -> "Cam":
        """The same camera breathing a little, as if carried: a slow drift, a function of t."""
        def n(k):
            return (math.sin(t * speed * (1.3 + k * 0.37) + seed * 3.1 + k * 1.7)
                    + 0.5 * math.sin(t * speed * (2.9 + k * 0.21) + seed * 1.3 + k))
        return Cam(self.cx + n(0) * amp / self.zoom, self.cy + n(1) * amp * 0.6 / self.zoom,
                   self.zoom, self.rot, self.ty)


# ---------------------------------------------------------------------------------------------
# sprites
# ---------------------------------------------------------------------------------------------
@dataclass
class Sprite:
    img: skia.Image
    mip: skia.Image | None
    ox: float          # the anchor inside the painting, world units from its top left
    oy: float
    w: float           # world units
    h: float
    dev: float         # device px per world unit it was painted at


class _Cache:
    """Sprites by key, the least recently used dropped beyond a budget of bytes."""

    def __init__(self, mb: float):
        self.limit = int(mb * 1e6)
        self.used = 0
        self.d: OrderedDict = OrderedDict()

    def get(self, key):
        v = self.d.get(key)
        if v is not None:
            self.d.move_to_end(key)
        return v

    def put(self, key, spr: Sprite) -> None:
        n = spr.img.width() * spr.img.height() * 4
        self.d[key] = spr
        self.used += n
        while self.used > self.limit and len(self.d) > 1:
            _k, old = self.d.popitem(last=False)
            self.used -= old.img.width() * old.img.height() * 4


SPRITES = _Cache(float(os.environ.get("BC_SPRITE_MB", "1400")))


def sprite(key, w: float, h: float, paint, scale: float, ox: float = 0.0, oy: float = 0.0,
           res: float = 1.0) -> Sprite:
    """The painting `paint(c)` of a w x h world-unit picture, painted once per key and output
    scale and kept. paint draws in world units with (0, 0) at the anchor, which lies (ox, oy) from
    the painting's top left; res > 1 paints it finer for a camera that will push in on it."""
    full = (key, round(scale, 4), round(res, 3))
    spr = SPRITES.get(full)
    if spr is not None:
        return spr
    dev = scale * res
    pw, ph = max(1, int(math.ceil(w * dev))), max(1, int(math.ceil(h * dev)))
    surf = skia.Surface(pw, ph)
    c = surf.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    c.scale(dev, dev)
    c.translate(ox, oy)
    paint(c)
    img = surf.makeImageSnapshot()
    spr = Sprite(img, None, ox, oy, w, h, dev)
    SPRITES.put(full, spr)
    return spr



# ---------------------------------------------------------------------------------------------
# the finish
# ---------------------------------------------------------------------------------------------
@dataclass
class Post:
    fade: float = 0.0                      # 0..1 toward fade_col (black: the opening and the end)
    fade_col: tuple = (0.0, 0.0, 0.0)
    wash: float = 0.0                      # 0..1 a glow toward wash_col
    wash_col: tuple = (1.0, 0.96, 0.86)
    bloom: float | None = None             # None: the light's
    vignette: float | None = None
    grade: bool = True


_SPARE: dict = {}
_FX: dict = {}


def _spare(w: int, h: int, tag: str) -> skia.Surface:
    key = (w, h, tag)
    s = _SPARE.get(key)
    if s is None:
        s = _SPARE[key] = skia.Surface(w, h)
    return s


def _grade_filter(L: Light) -> skia.ColorFilter:
    key = ("grade", round(L.warm, 3), round(L.sat, 3), round(L.contrast, 3))
    f = _FX.get(key)
    if f is None:
        s = L.sat
        lr, lg, lb = 0.2126, 0.7152, 0.0722
        sat = np.array([[lr + (1 - lr) * s, lg - lg * s, lb - lb * s],
                        [lr - lr * s, lg + (1 - lg) * s, lb - lb * s],
                        [lr - lr * s, lg - lg * s, lb + (1 - lb) * s]])
        w = L.warm
        warm = np.diag([1.0 + 0.45 * w, 1.0 + 0.08 * w, 1.0 - 0.5 * w])
        k = L.contrast
        M = (warm @ sat) * k
        off = 0.5 * (1.0 - k)
        rows = []
        for i in range(3):
            rows += [float(M[i, 0]), float(M[i, 1]), float(M[i, 2]), 0.0, off]
        rows += [0.0, 0.0, 0.0, 1.0, 0.0]
        f = _FX[key] = skia.ColorFilters.Matrix(rows)
    return f


def _bright_filter(thr: float) -> skia.ColorFilter:
    key = ("bright", round(thr, 3))
    f = _FX.get(key)
    if f is None:
        g = 1.0 / max(1e-3, 1.0 - thr)
        rows = [g, 0, 0, 0, -thr * g, 0, g, 0, 0, -thr * g, 0, 0, g, 0, -thr * g, 0, 0, 0, 1, 0]
        f = _FX[key] = skia.ColorFilters.Matrix([float(v) for v in rows])
    return f


def _vignette_shader(w: int, h: int) -> skia.Shader:
    key = ("vig", w, h)
    s = _FX.get(key)
    if s is None:
        r = math.hypot(w, h) * 0.5
        s = _FX[key] = skia.GradientShader.MakeRadial(
            skia.Point(w * 0.5, h * 0.46), r,
            [sk((0, 0, 0), 0.0), sk((0, 0, 0), 0.0), sk((0.05, 0.03, 0.08), 0.5), sk((0.03, 0.02, 0.05), 0.95)],
            [0.0, 0.5, 0.86, 1.0])
    return s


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
        self.p: float | None = 1.0
        self.light: Light = LIGHTS["morning"]
        self.post = Post()
        self.overlays: list = []
        self.c.resetMatrix()
        self.c.clear(sk((0.0, 0.0, 0.0)))

    # ---- layers -------------------------------------------------------------------------------
    def lc(self, p: float | None = None) -> Cam:
        """The camera of the current layer (or of parallax p)."""
        p = self.p if p is None else p
        return Cam() if p is None else self.cam.depth(p)

    def _matrix(self, p: float | None) -> None:
        c = self.c
        c.resetMatrix()
        c.scale(self.scale, self.scale)
        if p is None:
            return
        k = self.cam.depth(p)
        c.translate(CX, CY + k.ty)
        if k.rot:
            c.rotate(math.degrees(k.rot))
        c.scale(k.zoom, k.zoom)
        c.translate(-k.cx, -k.cy)

    @contextmanager
    def layer(self, p: float):
        old = self.p
        self.p = float(p)
        self.c.save()
        self._matrix(self.p)
        try:
            yield self
        finally:
            self.c.restore()
            self.p = old

    @contextmanager
    def screen(self):
        old = self.p
        self.p = None
        self.c.save()
        self._matrix(None)
        try:
            yield self
        finally:
            self.c.restore()
            self.p = old

    @property
    def z(self) -> float:
        """Screen px (of 1080p) per world unit in the current layer."""
        return 1.0 if self.p is None else self.cam.zoom ** self.p

    @property
    def dev(self) -> float:
        """Device px per world unit in the current layer (what a live relief is painted at)."""
        return self.scale * self.z

    def view(self, margin: float = 60.0) -> tuple[float, float, float, float]:
        """The world rectangle the current layer shows (margin in screen px)."""
        if self.p is None:
            return -margin, -margin, W + margin, H + margin
        return self.lc().view(margin)

    def to_screen(self, P, p: float | None = None) -> np.ndarray:
        """World points of a layer -> 1080p screen points."""
        p = self.p if p is None else p
        if p is None:
            return np.asarray(P, dtype=np.float64)
        return self.cam.depth(p).to_screen(P)

    # ---- sprites ------------------------------------------------------------------------------
    def sprite(self, key, w: float, h: float, paint, ox: float = 0.0, oy: float = 0.0,
               res: float = 1.0) -> Sprite:
        return sprite(key, w, h, paint, self.scale, ox, oy, res)

    def relief(self, key, w: float, h: float, build, L: Light | None = None, ox: float = 0.0,
               oy: float = 0.0, res: float = 1.0, anchor=None, **shade) -> Sprite:
        """A sprite painted as a relief and lit: build(R) paints into a Relief of w x h world
        units whose origin lies (ox, oy) from its top left; shade: Relief.shade's arguments. The
        key must name everything build depends on; the light is added to it."""
        L = L or self.light
        full = ("relief", key, L, round(self.scale, 4), round(res, 3), tuple(sorted(shade.items())))
        spr = SPRITES.get(full)
        if spr is None:
            dev = self.scale * res
            R = Relief(w, h, dev, ox, oy)
            build(R)
            ax, ay = (ox, oy) if anchor is None else anchor     # where blit() holds it (default: its origin)
            spr = Sprite(R.shade(L, **shade), None, ax, ay, w, h, dev)
            SPRITES.put(full, spr)
        return spr

    def lit(self, R: Relief, x: float, y: float, L: Light | None = None, a: float = 1.0, **shade) -> None:
        """Light a relief painted this frame (a figure) and lay it with its origin at world (x, y)
        of the current layer."""
        img = R.shade(L or self.light, **shade)
        c = self.c
        dst = skia.Rect.MakeXYWH(x - R.ox, y - R.oy, R.pw / R.dev, R.ph / R.dev)
        c.drawImageRect(img, dst, LINEAR, skia.Paint(Alphaf=clamp(a)))

    def blit(self, spr: Sprite, x: float, y: float, a: float = 1.0, sx: float = 1.0, sy: float = 1.0,
             rot: float = 0.0, skew: float = 0.0, blend=None, cf=None, blur: float = 0.0) -> None:
        """Place a sprite with its anchor at world (x, y) of the current layer; skew leans its top
        (wind in a tree), rot turns it about the anchor, blur softens it (a thing out of focus)."""
        if a <= 0.002:
            return
        l, t, r, b = self.view(40.0)
        ext = max(spr.w, spr.h) * max(abs(sx), abs(sy)) * 1.5
        if x + ext < l or x - ext > r or y + ext < t or y - ext > b:
            return
        c = self.c
        c.save()
        c.translate(x, y)
        if rot:
            c.rotate(math.degrees(rot))
        if skew:
            c.skew(skew, 0.0)
        if sx != 1.0 or sy != 1.0:
            c.scale(sx, sy)
        inv = 1.0 / spr.dev
        c.scale(inv, inv)
        paint = skia.Paint(Alphaf=clamp(a))
        if blend is not None:
            paint.setBlendMode(blend)
        if cf is not None:
            paint.setColorFilter(cf)
        if blur > 0:
            s = blur * spr.dev
            paint.setImageFilter(skia.ImageFilters.Blur(s, s))
        mag = self.z * self.scale * abs(sx) / spr.dev
        if mag < 0.7:
            if spr.mip is None:
                spr.mip = spr.img.withDefaultMipmaps()
            c.drawImage(spr.mip, -spr.ox * spr.dev, -spr.oy * spr.dev, MIPMAP, paint)
        else:
            c.drawImage(spr.img, -spr.ox * spr.dev, -spr.oy * spr.dev, LINEAR, paint)
        c.restore()

    # ---- the song's clock ---------------------------------------------------------------------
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

    # ---- compositing --------------------------------------------------------------------------
    def sub(self, draw, t: float | None = None, alpha: float = 1.0, finish: bool = False) -> "Frame":
        """Draw `draw(G)` into a spare frame of the same size and lay it over this one with alpha
        (a dissolve). G starts with this frame's camera and light; finish=True lets G finish
        itself (its own grade and bloom) before it is laid over."""
        info = self.surf.imageInfo()
        pool = _SPARE.setdefault(("pool", info.width(), info.height()), [])
        surf = pool.pop() if pool else skia.Surface(info.width(), info.height())
        G = Frame(self.t if t is None else t, self.tl, surf, self.scale)
        G.cam, G.light = self.cam, self.light
        draw(G)
        if finish:
            G.finish()
        img = surf.makeImageSnapshot()
        c = self.c
        c.save()
        c.resetMatrix()
        c.drawImage(img, 0, 0, LINEAR, skia.Paint(Alphaf=clamp(alpha)))
        c.restore()
        pool.append(surf)
        return G

    def finish(self) -> None:
        """Grade, bloom, vignette and fades. Call once, last."""
        c = self.c
        p = self.post
        L = self.light
        info = self.surf.imageInfo()
        w, h = info.width(), info.height()
        c.save()
        c.resetMatrix()
        if p.grade and (abs(L.warm) > 1e-3 or abs(L.sat - 1.0) > 1e-3 or abs(L.contrast - 1.0) > 1e-3):
            img = self.surf.makeImageSnapshot()
            c.drawImage(img, 0, 0, LINEAR, skia.Paint(ColorFilter=_grade_filter(L),
                                                      BlendMode=skia.BlendMode.kSrc))
        bloom = L.bloom if p.bloom is None else p.bloom
        if bloom > 0.01:
            self._bloom(bloom, w, h)
        vig = L.vignette if p.vignette is None else p.vignette
        if vig > 0.01:
            c.drawPaint(skia.Paint(Shader=_vignette_shader(w, h), Alphaf=clamp(vig)))
        if p.wash > 0.0:
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=sk(p.wash_col, clamp(p.wash)),
                                                          BlendMode=skia.BlendMode.kScreen))
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=sk(p.wash_col, clamp(p.wash) ** 2)))
        c.restore()
        for fn in self.overlays:
            fn(self)
        if p.fade > 0.0:
            c.save()
            c.resetMatrix()
            c.drawRect(skia.Rect.MakeWH(w, h), skia.Paint(Color=sk(p.fade_col, clamp(p.fade))))
            c.restore()

    def _bloom(self, k: float, w: int, h: int) -> None:
        """The bright parts of the picture glow: thresholded, blurred at three sizes and screened
        back over the picture (a tight glow, a halo and a wide warm haze)."""
        img = self.surf.makeImageSnapshot()
        c = self.c
        for div, sig, thr, amt in ((4, 2.5, 0.66, 0.5), (8, 4.5, 0.56, 0.42), (16, 7.0, 0.46, 0.34)):
            sw, sh = max(2, w // div), max(2, h // div)
            a = _spare(sw, sh, f"b{div}a")
            ca = a.getCanvas()
            ca.clear(skia.ColorBLACK)
            ca.drawImageRect(img, skia.Rect.MakeWH(sw, sh), LINEAR,
                             skia.Paint(ColorFilter=_bright_filter(thr)))
            b = _spare(sw, sh, f"b{div}b")
            cb = b.getCanvas()
            cb.clear(skia.ColorBLACK)
            s = sig * self.scale
            cb.drawImage(a.makeImageSnapshot(), 0, 0, LINEAR,
                         skia.Paint(ImageFilter=skia.ImageFilters.Blur(s, s, skia.TileMode.kClamp)))
            c.drawImageRect(b.makeImageSnapshot(), skia.Rect.MakeWH(w, h), LINEAR,
                            skia.Paint(BlendMode=skia.BlendMode.kScreen, Alphaf=clamp(k * amt * 1.5)))

    def pixels(self) -> np.ndarray:
        """The picture as an (h, w, 4) uint8 RGBA array."""
        img = self.surf.makeImageSnapshot()
        return img.toarray(colorType=skia.kRGBA_8888_ColorType)


# ---------------------------------------------------------------------------------------------
# wide strips
# ---------------------------------------------------------------------------------------------
def band(F: Frame, key, x0: float, x1: float, top: float, bottom: float, painter, chunk: float = 1024.0,
         res: float = 1.0, a: float = 1.0, L: Light | None = None, relief: bool = False, **shade) -> None:
    """A strip of the current layer from world x0 to x1, top to bottom, painted in chunks that
    join without seams. painter(c, xa, xb) paints world x from xa to xb (and a little beyond) with
    skia in world coordinates; with relief=True it is painter(R, xa, xb) painting into a Relief
    whose world coordinates are the layer's (lit with L or the frame's light; shade: the
    arguments of Relief.shade). Painters place things by world position with per-thing seeds, so
    neighbouring chunks agree. Each chunk is laid under a hard clip of exactly its own range."""
    l, _t, r, _b = F.view(80.0)
    lo, hi = max(l, x0), min(r, x1)
    if hi <= lo:
        return
    i0 = int(math.floor((lo - x0) / chunk))
    i1 = int(math.floor((hi - x0) / chunk))
    h = bottom - top
    L = L or F.light
    for i in range(i0, i1 + 1):
        xa = x0 + i * chunk
        xb = min(xa + chunk, x1)
        k = ("band", key, i, round(chunk), round(top), round(bottom))
        if relief:
            spr = F.relief(k, xb - xa + 2 * APRON, h, lambda R, xa=xa, xb=xb: painter(R, xa - APRON, xb + APRON),
                           L, ox=-(xa - APRON), oy=-top, res=res, anchor=(0.0, 0.0), **shade)
            ax, ay = xa - APRON, top
        else:
            def paint(c, xa=xa, xb=xb):
                c.translate(-(xa - APRON), -top)
                c.clipRect(skia.Rect.MakeLTRB(xa - APRON, top, xb + APRON, bottom))
                painter(c, xa - APRON, xb + APRON)
            spr = F.sprite(k, xb - xa + 2 * APRON, h, paint, res=res)
            ax, ay = xa - APRON, top
        c = F.c
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(xa, top - 1.0, xb, bottom + 1.0), False)
        F.blit(spr, ax, ay, a)
        c.restore()
