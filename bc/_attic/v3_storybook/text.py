"""Words in the picture: the title and artist over the opening sky (read from
reference/buchongfeng/meta.json at render time) and the owner's caption in the outro (story.py),
appearing one character a beat. Light letters with a soft shadow, set like a storybook's chapter
title. Nothing else in the picture is ever a letter or a numeral."""
from __future__ import annotations

import json
from pathlib import Path

import skia

from mv.engine import prims
from mv.engine.palette import sk

from .kit.canvas import Frame
from .kit.core import W, clamp, ease
from .story import CAPTION, CAPTION_FADE, CAPTION_T0, TITLE_IN, TITLE_OUT

META = Path(__file__).resolve().parent.parent / "reference" / "buchongfeng" / "meta.json"
TITLE_FAMILIES = ("Songti SC", "STSong", "Kaiti SC")
CAPTION_FAMILIES = ("Songti SC", "STSong", "Kaiti SC")
LIGHT = (1.0, 0.97, 0.9)
SHADOW = (0.08, 0.05, 0.12)
_CACHE: dict = {}


def _font(families, text, size, weight=400):
    key = (families, size, weight)
    if key not in _CACHE:
        f = skia.Font(prims.resolve_typeface(families, text, weight=weight), size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _CACHE[key] = f
    return _CACHE[key]


def _meta():
    if "meta" not in _CACHE:
        _CACHE["meta"] = json.loads(META.read_text(encoding="utf-8"))
    return _CACHE["meta"]


def _spaced(c, s, cx, y, font, track, paint, shadow=None):
    ws = font.getWidths(font.textToGlyphs(s))
    size = font.getSize()
    total = sum(ws) + size * track * (len(s) - 1)
    x = cx - total / 2
    for ch, w in zip(s, ws):
        if shadow is not None:
            c.drawString(ch, x, y + size * 0.04, font, shadow)
        c.drawString(ch, x, y, font, paint)
        x += w + size * track


def _shadow_paint(a: float, size: float, scale: float) -> skia.Paint:
    p = skia.Paint(AntiAlias=True, Color=sk(SHADOW, 0.45 * a))
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.5, size * 0.08 * scale)))
    return p


def draw_title(F: Frame, y: float = 430.0, col=LIGHT) -> None:
    """The song's title and artist over the dawn sky, fading in and out."""
    t = F.t
    if t < TITLE_IN[0] or t > TITLE_OUT[1]:
        return
    a = min(ease((t - TITLE_IN[0]) / (TITLE_IN[1] - TITLE_IN[0])),
            1 - ease((t - TITLE_OUT[0]) / (TITLE_OUT[1] - TITLE_OUT[0])))
    if a <= 0:
        return
    m = _meta()
    c = F.c
    c.save()
    c.resetMatrix()
    c.scale(F.scale, F.scale)
    rise = 6.0 * (1.0 - ease((t - TITLE_IN[0]) / 2.0))
    p = skia.Paint(AntiAlias=True, Color=sk(col, 0.95 * a))
    _spaced(c, m["title"], W / 2, y + rise, _font(TITLE_FAMILIES, m["title"], 92), 0.5, p,
            _shadow_paint(a, 92, F.scale))
    p2 = skia.Paint(AntiAlias=True, Color=sk(col, 0.8 * a))
    _spaced(c, m["artist"], W / 2, y + 70 + rise, _font(TITLE_FAMILIES, m["artist"], 30), 0.9, p2,
            _shadow_paint(a, 30, F.scale))
    c.restore()


def draw_caption(F: Frame, y: float = 352.0, col=LIGHT, beat_s: float = 60.0 / 108.0) -> None:
    """The owner's caption: one character a beat from CAPTION_T0 (a beat's pause after the first
    phrase), held, then faded."""
    t = F.t
    if t < CAPTION_T0 - 0.1 or t > CAPTION_FADE[1]:
        return
    chars = list(CAPTION)
    font = _font(CAPTION_FAMILIES, CAPTION, 62)
    ws = font.getWidths(font.textToGlyphs(CAPTION))
    size, track, pause_after = 62.0, 0.28, 4
    pause = size * 0.55
    total = sum(ws) + size * track * (len(chars) - 1) + pause
    x = (W - total) / 2
    out = 1 - ease((t - CAPTION_FADE[0]) / (CAPTION_FADE[1] - CAPTION_FADE[0]))
    c = F.c
    c.save()
    c.resetMatrix()
    c.scale(F.scale, F.scale)
    for i, (ch, w) in enumerate(zip(chars, ws)):
        beat = i + (1 if i > pause_after else 0)
        t0 = CAPTION_T0 + beat * beat_s
        u = clamp((t - t0) / 0.6)
        a = ease(u) * out
        if a > 0.003:
            yy = y - 6 * (1 - ease(u))
            c.drawString(ch, x, yy + size * 0.04, font, _shadow_paint(a, size, F.scale))
            p = skia.Paint(AntiAlias=True, Color=sk(col, 0.95 * a))
            if u < 1:
                p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,
                                                         max(0.01, (1 - u) * 3.0 * F.scale)))
            c.drawString(ch, x, yy, font, p)
        x += w + size * track + (pause if i == pause_after else 0)
    c.restore()
