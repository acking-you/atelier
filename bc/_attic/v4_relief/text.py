"""Words in the picture: the title and artist over the opening sky (read from
reference/buchongfeng/meta.json at render time) and the five lines that state the theme
(bc/story.py WORDS: the owner's sentences and two lines drafted for the owner). Light letters with
a soft shadow, set like a storybook's chapter title. Nothing else in the picture is ever a letter
or a numeral, and none of these is a lyric line."""
from __future__ import annotations

import json
from pathlib import Path

import skia

from mv.engine import prims
from mv.engine.palette import sk

from .kit.core import W, clamp, ease
from .kit.gait import BEAT_S
from .story import TITLE_IN, TITLE_OUT, WORDS

META = Path(__file__).resolve().parent.parent / "reference" / "buchongfeng" / "meta.json"
FAMILIES = ("Songti SC", "STSong", "Kaiti SC")
LIGHT = (1.0, 0.97, 0.9)
SHADOW = (0.08, 0.05, 0.12)
_CACHE: dict = {}


def _font(text, size, weight=400):
    key = (size, weight)
    if key not in _CACHE:
        f = skia.Font(prims.resolve_typeface(FAMILIES, text, weight=weight), size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _CACHE[key] = f
    return _CACHE[key]


def _meta():
    if "meta" not in _CACHE:
        _CACHE["meta"] = json.loads(META.read_text(encoding="utf-8"))
    return _CACHE["meta"]


def _shadow_paint(a: float, size: float, scale: float) -> skia.Paint:
    p = skia.Paint(AntiAlias=True, Color=sk(SHADOW, 0.5 * a))
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.5, size * 0.09 * scale)))
    return p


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


def draw_title(F, y: float = 400.0) -> None:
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
    p = skia.Paint(AntiAlias=True, Color=sk(LIGHT, 0.95 * a))
    _spaced(c, m["title"], W / 2, y + rise, _font(m["title"], 92), 0.5, p, _shadow_paint(a, 92, F.scale))
    p2 = skia.Paint(AntiAlias=True, Color=sk(LIGHT, 0.8 * a))
    _spaced(c, m["artist"], W / 2, y + 70 + rise, _font(m["artist"], 30), 0.9, p2, _shadow_paint(a, 30, F.scale))
    c.restore()


def char_times(phrases, starts) -> list:
    """The time each character of a line appears: a phrase on a bar line arrives whole over a
    beat (its characters a twelfth of a beat apart); None after the first start: one character a
    beat from the first, with a beat's pause between phrases."""
    out = []
    if starts[1] is None:
        k = 0
        for i, ph in enumerate(phrases):
            for _ch in ph:
                out.append(starts[0] + k * BEAT_S)
                k += 1
            k += 1
        return out
    for ph, t0 in zip(phrases, starts):
        out += [t0 + j * BEAT_S / 6.0 for j in range(len(ph))]
    return out


def draw_words(F) -> None:
    """The five lines of the theme, each at its time."""
    t = F.t
    size, track = 60.0, 0.3
    for phrases, starts, (f0, f1), y, cx in WORDS:
        if t < starts[0] - 0.1 or t > f1:
            continue
        text = "".join(phrases)
        times = char_times(phrases, starts)
        font = _font(text, size)
        ws = font.getWidths(font.textToGlyphs(text))
        gap = size * 0.7
        total = sum(ws) + size * track * (len(text) - 1) + gap * (len(phrases) - 1)
        x = cx - total / 2
        out = 1 - ease((t - f0) / (f1 - f0))
        c = F.c
        c.save()
        c.resetMatrix()
        c.scale(F.scale, F.scale)
        i = 0
        for pi, ph in enumerate(phrases):
            for ch in ph:
                u = clamp((t - times[i]) / 0.7)
                a = ease(u) * out
                if a > 0.003:
                    yy = y - 5 * (1 - ease(u))
                    c.drawString(ch, x, yy + size * 0.04, font, _shadow_paint(a, size, F.scale))
                    p = skia.Paint(AntiAlias=True, Color=sk(LIGHT, 0.95 * a))
                    if u < 1:
                        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(0.01, (1 - u) * 3.0 * F.scale)))
                    c.drawString(ch, x, yy, font, p)
                x += ws[i] + size * track
                i += 1
            x += gap
        c.restore()
