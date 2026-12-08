"""The lyric line, printed in the page's lower margin from the LRC stamps.

Off unless the environment variable BC_LYRICS is set (`--lyrics` on bc.still and bc.render):

    BC_LYRICS=<path to the .lrc file>   line text is read from that file at render time
    BC_LYRICS=placeholder               layout test: counting numerals of the same length

No line text lives in this package: a line is addressed by its 0-based LRC index, and the timeline
carries only stamps and character counts. A voice sings the whole line, so the line appears whole:
it fades in just before its stamp and leaves before the next line. It is set low over the water:
ink with a pale halo by day, pale with a dark shadow at night. The film's nearest layer (the reeds
at the bottom edge) makes room for it (rooms()), so the words always stand on open water.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import skia

from mv.engine import prims
from mv.engine.palette import sk

from .ink.core import H, W

ENV = "BC_LYRICS"
PLACEHOLDER = "placeholder"
_FILL = "一二三四五六七八九十"
FAMILIES = ("Songti SC", "STSong", "Kaiti SC")
LIGHT = (0.98, 0.95, 0.88)      # on the dark of a night
INK = (0.13, 0.11, 0.11)        # on the paper of a day
SIZE = 40.0            # px at 1080p
TRACKING = 0.14        # em between characters
GROUP_GAP = 0.8        # em between the phrase groups of a line
BASELINE = H - 74.0
LEAD_S = 0.30          # the fade-in ends on the stamp
FADE_S = 0.45
GAP_S = 0.12
# the nearest layer of the picture makes room this long before and after a line
ROOM_S = 0.6


def source() -> str | None:
    return os.environ.get(ENV) or None


def _read_groups(path: Path) -> dict[int, list[str]]:
    out = {}
    for i, raw in enumerate(path.read_text(encoding="utf-8").splitlines()):
        m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\](.*)", raw)
        if m and m.group(3).split():
            out[i] = m.group(3).split()
    return out


class Lyrics:
    def __init__(self, tl, src: str):
        text = None if src == PLACEHOLDER else _read_groups(Path(src))
        self.rows = []
        for k, c in enumerate(tl.cues):
            if text is None:
                it = iter(_FILL[i % len(_FILL)] for i in range(c.n_chars))
                groups = ["".join(next(it) for _ in range(n)) for n in c.groups]
            else:
                groups = text.get(c.lrc, [])
            t_out = c.t_end + 0.25
            if k + 1 < len(tl.cues):
                t_out = min(t_out, tl.cues[k + 1].t - LEAD_S - GAP_S)
            self.rows.append((c.t - LEAD_S, max(t_out, c.t + 1.0), groups))
        chars = "".join("".join(g) for _a, _b, g in self.rows) or "0"
        self.font = skia.Font(prims.resolve_typeface(FAMILIES, chars, weight=400), SIZE)
        self.font.setSubpixel(True)
        self.font.setEdging(skia.Font.Edging.kAntiAlias)
        self.rows = [(t_in, t_out, *self._layout(groups)) for t_in, t_out, groups in self.rows]

    def _layout(self, groups) -> tuple:
        """(characters, their x from the line's left end, the line's width) at 1080p."""
        xs, chars, x = [], [], 0.0
        for gi, g in enumerate(groups):
            if gi:
                x += SIZE * (GROUP_GAP - TRACKING)
            for ch, w in zip(g, self.font.getWidths(self.font.textToGlyphs(g))):
                xs.append(x)
                chars.append(ch)
                x += w + SIZE * TRACKING
        return chars, xs, max(0.0, x - SIZE * TRACKING)

    def active(self, t: float):
        return [r for r in self.rows if r[0] <= t < r[1]]

    def rooms(self, t: float) -> list:
        """[(left, right, presence 0..1)] of the lines up at, or close to, time t (1080p x)."""
        out = []
        for t_in, t_out, _chars, _xs, width in self.rows:
            k = min(1.0, (t - t_in + ROOM_S) / ROOM_S, (t_out + ROOM_S - t) / ROOM_S)
            if k > 0.0 and width > 0.0:
                out.append(((W - width) / 2.0, (W + width) / 2.0, k * k * (3.0 - 2.0 * k)))
        return out

    def draw(self, canvas: skia.Canvas, t: float, dark: float = 0.0) -> None:
        for t_in, t_out, chars, xs, width in self.active(t):
            a_in = min(1.0, (t - t_in) / LEAD_S)
            fade = min(a_in, max(0.0, (t_out - t) / FADE_S))
            if fade <= 0.0:
                continue
            fade = fade * fade * (3.0 - 2.0 * fade)
            x0 = (W - width) / 2.0
            y = BASELINE + 3.0 * (1.0 - a_in) ** 2
            night = dark > 0.5
            paint = skia.Paint(AntiAlias=True, Color=sk(LIGHT if night else INK,
                                                        (0.95 if night else 0.86) * fade))
            shadow = skia.Paint(AntiAlias=True, Color=sk((0.04, 0.05, 0.1) if night else (0.96,
                    0.93, 0.86), 0.6 * fade))
            shadow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,
                                                          SIZE * (0.09 if night else 0.16)))
            for ch, cx in zip(chars, xs):
                canvas.drawString(ch, x0 + cx, y + SIZE * 0.05, self.font, shadow)
            for ch, cx in zip(chars, xs):
                canvas.drawString(ch, x0 + cx, y, self.font, paint)


_CACHE: dict = {}


def _subs(tl) -> Lyrics | None:
    src = source()
    if not src:
        return None
    subs = _CACHE.get(src)
    if subs is None:
        subs = _CACHE[src] = Lyrics(tl, src)
    return subs


def rooms(tl, t: float) -> list:
    """Where the film should leave the bottom of the picture bare for the line of time t:
    [(left, right, presence 0..1)] in 1080p x; empty when lyrics are off or no line is near."""
    subs = _subs(tl)
    return subs.rooms(t) if subs else []


def draw(canvas: skia.Canvas, tl, t: float, scale: float, dark: float = 0.0) -> None:
    """The lyric line of time t on a finished frame's canvas (device px), if lyrics are on: ink on
    the paper of a day, pale on the dark of a night (dark: 0 day ... 1 night)."""
    subs = _subs(tl)
    if subs is None or not subs.active(t):
        return
    canvas.save()
    canvas.resetMatrix()
    canvas.scale(scale, scale)
    subs.draw(canvas, t, dark)
    canvas.restore()
