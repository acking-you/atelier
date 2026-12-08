"""The words in the picture, written as a scroll's inscriptions: columns of brush script read from
the right, a red seal under them. The title and artist come from reference/buchongfeng/meta.json;
the three lines of the theme are the owner's own sentences. None of them is a lyric line, and
nothing else in the picture is ever a letter or a numeral.
"""
from __future__ import annotations

import json
from pathlib import Path

import skia

from mv.engine import prims
from mv.engine.palette import sk

from bc.ink.brush import INK, blur
from bc.ink.core import clamp, ease
from bc.ink.gait import BEAT_S
from bc.ink.things import seal

META = Path(__file__).resolve().parent.parent.parent / "reference" / "buchongfeng" / "meta.json"
FAMILIES = ("Kaiti SC", "STKaiti", "Songti SC", "STSong")
PALE = (0.98, 0.95, 0.88)
_CACHE: dict = {}

TITLE = (3.08, 4.8, 7.6, 9.2)          # in from, in to, out from, out to

# (columns read right to left, start, seconds between characters, fade from, fade to, x of the
# first column, y of its top, size)
LINES = (
    (("人生就是", "一个不断告别的过程"), 149.75, BEAT_S, 158.64, 160.86, 1560.0, 150.0, 58.0),
    (("每个人生阶段", "都有自己的苦与乐"), 203.64, BEAT_S * 0.5, 210.6, 212.6, 470.0, 96.0, 50.0),
    (("长大是一件", "无人生还的事情"), 318.64, BEAT_S, 329.75, 332.4, 1180.0, 150.0, 62.0),
)


def _font(text: str, size: float):
    key = round(size, 1)
    if key not in _CACHE:
        f = skia.Font(prims.resolve_typeface(FAMILIES, text, weight=400), size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _CACHE[key] = f
    return _CACHE[key]


def _meta():
    if "meta" not in _CACHE:
        _CACHE["meta"] = json.loads(META.read_text(encoding="utf-8"))
    return _CACHE["meta"]


def _char(c, ch: str, x: float, y: float, font, col, a: float, wet: float, scale: float) -> None:
    """One character, centred on x with its top at y; wet 1..0: the ink still spreading."""
    if a <= 0.004:
        return
    w = font.getWidths(font.textToGlyphs(ch))[0]
    p = skia.Paint(AntiAlias=True, Color=sk(col, clamp(a)))
    if wet > 0.02:
        p.setMaskFilter(blur(wet * 3.5))
    c.drawString(ch, x - w / 2, y + font.getSize() * 0.86, font, p)


def draw(F, dark: float) -> None:
    """Title and inscriptions at the frame's time, in 1080p screen units."""
    t = F.t
    col = PALE if dark > 0.5 else INK
    with F.screen() as c:
        if TITLE[0] <= t <= TITLE[3]:
            m = _meta()
            out = 1.0 - ease(clamp((t - TITLE[2]) / (TITLE[3] - TITLE[2])))
            f1, f2 = _font(m["title"], 96.0), _font(m["artist"], 30.0)
            for i, ch in enumerate(m["title"]):
                u = clamp((t - TITLE[0] - i * 0.5) / 1.1)
                _char(c, ch, 300.0, 150.0 + i * 118.0, f1, col, 0.9 * ease(u) * out, 1.0 - u,
                      F.scale)
            for i, ch in enumerate(m["artist"]):
                u = clamp((t - TITLE[0] - 1.6 - i * 0.25) / 0.9)
                _char(c, ch, 212.0, 168.0 + i * 40.0, f2, col, 0.8 * ease(u) * out, 1.0 - u,
                      F.scale)
            us = clamp((t - TITLE[0] - 2.6) / 0.8)
            seal(c, 194.0, 168.0 + len(m["artist"]) * 40.0 + 14.0, 36.0, a=0.92 * ease(us) * out)
        for cols, t0, dt, f0, f1_, x0, y0, size in LINES:
            if t < t0 - 0.1 or t > f1_:
                continue
            out = 1.0 - ease(clamp((t - f0) / (f1_ - f0)))
            font = _font("".join(cols), size)
            k = 0
            lh = size * 1.22
            for j, colm in enumerate(cols):
                for i, ch in enumerate(colm):
                    u = clamp((t - t0 - k * dt) / 0.8)
                    _char(c, ch, x0 - j * size * 1.5, y0 + (0.0 if j == 0 else size * 0.9) + i * lh,
                          font, col, 0.88 * ease(u) * out, 1.0 - u, F.scale)
                    k += 1
                k += 1
            us = clamp((t - t0 - k * dt) / 0.8)
            last = cols[-1]
            seal(c, x0 - (len(cols) - 1) * size * 1.5 - size * 0.3,
                 y0 + size * 0.9 + len(last) * lh + 10.0, size * 0.6, a=0.92 * ease(us) * out)
